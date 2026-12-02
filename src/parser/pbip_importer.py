"""Existing Power BI Project (.pbip) Importer & Dashboard Compiler (TMDL + model.bim).

Allows users who already have a cleaned/ETL'd Power BI model (saved as .pbip)
to skip CSV ETL completely, inspect its real tables/columns/measures, bind a
Requirement.md specification directly onto that model, inject new DAX measures
(preserving Power Query M, Relationships, and .pbi/cache.abf), and generate a
complete multi-page Power BI Dashboard (.pbip).
"""

from __future__ import annotations

import json
import re
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.parser.universal_compiler import (
    _extract_dax_code_blocks,
    _extract_kpi_table_measures,
    _extract_prop,
    _parse_markdown_tables,
    _resolve_measure_name,
    _compute_grid_slots,
    map_chart_type,
)


def _locate_semantic_model_dir(pbip_path: Path) -> Path:
    """Resolve the .SemanticModel directory from a .pbip file (or direct .SemanticModel folder)."""
    p = pbip_path.resolve()
    if p.is_dir():
        if p.name.endswith(".SemanticModel"):
            return p
        cands = list(p.glob("*.SemanticModel"))
        if cands:
            return cands[0]
        pbips = list(p.glob("*.pbip"))
        if pbips:
            p = pbips[0]

    if not p.is_file():
        raise FileNotFoundError(f"Không tìm thấy file .pbip: {pbip_path}")

    # 1. Read .pbip manifest -> Report -> definition.pbir -> byPath
    try:
        manifest = json.loads(p.read_text(encoding="utf-8-sig"))
        for art in manifest.get("artifacts", []):
            rep_rel = (art.get("report") or {}).get("path")
            if rep_rel:
                rep_dir = (p.parent / rep_rel).resolve()
                pbir = rep_dir / "definition.pbir"
                if pbir.is_file():
                    pbir_obj = json.loads(pbir.read_text(encoding="utf-8-sig"))
                    sm_rel = ((pbir_obj.get("datasetReference") or {}).get("byPath") or {}).get("path")
                    if sm_rel:
                        sm_dir = (rep_dir / sm_rel).resolve()
                        if sm_dir.is_dir():
                            return sm_dir
    except Exception:
        pass

    # 2. Fallback: sibling <stem>.SemanticModel or any *.SemanticModel
    sibling = p.parent / f"{p.stem}.SemanticModel"
    if sibling.is_dir():
        return sibling
    cands = list(p.parent.glob("*.SemanticModel"))
    if cands:
        return cands[0]
    raise FileNotFoundError(f"Không tìm thấy thư mục *.SemanticModel đi kèm với {p}")


def _unquote_tmdl(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


def _parse_tmdl_table_file(tmdl_path: Path) -> Optional[Dict[str, Any]]:
    """Parse a Power BI TMDL table file (.tmdl) -> {name, columns, measures, file} with full multi-line DAX support."""
    text = tmdl_path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    table_name = ""
    columns: List[Dict[str, Any]] = []
    measures: List[Dict[str, Any]] = []

    cur_kind = ""
    cur_obj: Optional[Dict[str, Any]] = None
    in_expr_block = False
    in_backtick_fence = False
    expr_lines: List[str] = []

    def _flush_expr() -> None:
        nonlocal in_expr_block, in_backtick_fence, expr_lines
        if cur_obj is not None and expr_lines:
            joined = "\n".join(expr_lines).strip()
            if joined:
                cur_obj["expression"] = (cur_obj.get("expression", "") + ("\n" if cur_obj.get("expression") else "") + joined).strip()
        in_expr_block = False
        in_backtick_fence = False
        expr_lines = []

    _PROP_PREFIXES = (
        "formatString:", "lineageTag:", "displayFolder:", "annotation ", "changedProperty",
        "description:", "dataType:", "summarizeBy:", "sourceColumn:", "sortByColumn:",
        "dataCategory:", "isHidden", "isNameInferred", "isDataTypeInferred", "isKey",
        "isAvailableInMdx", "isDefaultLabel", "isDefaultImage", "extendedProperty ",
    )

    for raw in lines:
        s = raw.strip()
        if not s:
            if in_expr_block and expr_lines:
                expr_lines.append("")
            continue
        if s.startswith("///"):
            continue
        indent = len(raw) - len(raw.lstrip("\t "))

        # Handle triple-backtick fenced multi-line DAX blocks inside TMDL
        if in_backtick_fence:
            if s.startswith("```"):
                _flush_expr()
            else:
                expr_lines.append(s)
            continue

        if indent == 0 and s.startswith("table "):
            _flush_expr()
            table_name = _unquote_tmdl(s[6:])
            continue

        # Level-1 declarations inside table
        if indent <= 4 and ((raw.startswith("\t") and not raw.startswith("\t\t")) or (raw.startswith("  ") and not raw.startswith("    "))):
            if s.startswith("column "):
                _flush_expr()
                rest = s[7:]
                cname = _unquote_tmdl(rest.split("=", 1)[0])
                rhs = rest.split("=", 1)[1].strip() if "=" in rest else ""
                cur_obj = {"name": cname, "dataType": "string", "isHidden": False}
                if "=" in rest:
                    if rhs.startswith("```"):
                        cur_obj["expression"] = ""
                        in_backtick_fence = True
                    elif rhs:
                        cur_obj["expression"] = rhs
                    else:
                        cur_obj["expression"] = ""
                        in_expr_block = True
                columns.append(cur_obj)
                cur_kind = "column"
                continue
            elif s.startswith("measure "):
                _flush_expr()
                rest = s[8:]
                m_name = _unquote_tmdl(rest.split("=", 1)[0])
                rhs = rest.split("=", 1)[1].strip() if "=" in rest else ""
                cur_obj = {"name": m_name, "expression": "", "formatString": "", "folder": "", "description": ""}
                if rhs.startswith("```"):
                    in_backtick_fence = True
                elif rhs:
                    cur_obj["expression"] = rhs
                    in_expr_block = True
                else:
                    in_expr_block = True
                measures.append(cur_obj)
                cur_kind = "measure"
                continue
            elif s.startswith(("partition ", "hierarchy ", "annotation ", "changedProperty")):
                _flush_expr()
                cur_kind = ""
                cur_obj = None
                continue

        # Properties & multi-line DAX body inside column / measure
        if cur_obj is not None:
            if s.startswith("```") and cur_kind in ("measure", "column"):
                in_backtick_fence = True
                in_expr_block = False
                continue
            if any(s.startswith(p) for p in _PROP_PREFIXES):
                _flush_expr()
                if cur_kind == "column":
                    if s.startswith("dataType:"):
                        cur_obj["dataType"] = s.split(":", 1)[1].strip()
                    elif s == "isHidden":
                        cur_obj["isHidden"] = True
                    elif s.startswith("description:"):
                        cur_obj["description"] = s.split(":", 1)[1].strip().strip('"')
                elif cur_kind == "measure":
                    if s.startswith("formatString:"):
                        cur_obj["formatString"] = s.split(":", 1)[1].strip().strip('"')
                    elif s.startswith("displayFolder:"):
                        cur_obj["folder"] = s.split(":", 1)[1].strip().strip('"')
                    elif s.startswith("description:"):
                        cur_obj["description"] = s.split(":", 1)[1].strip().strip('"')
            elif in_expr_block and cur_kind in ("measure", "column"):
                expr_lines.append(s)

    _flush_expr()
    if not table_name:
        return None
    if table_name.startswith(("LocalDateTable_", "DateTableTemplate_")):
        return None
    return {"name": table_name, "columns": columns, "measures": measures, "file": str(tmdl_path)}


def inspect_existing_pbip(pbip_path: Path) -> Dict[str, Any]:
    """Inspect an existing .pbip SemanticModel (TMDL or model.bim) and extract schema metadata."""
    sm_dir = _locate_semantic_model_dir(pbip_path)
    tmdl_tables_dir = sm_dir / "definition" / "tables"
    bim_path = sm_dir / "model.bim"

    tables: List[Dict[str, Any]] = []
    fmt = "tmdl"

    if tmdl_tables_dir.is_dir() and any(tmdl_tables_dir.glob("*.tmdl")):
        fmt = "tmdl"
        for tf in sorted(tmdl_tables_dir.glob("*.tmdl")):
            parsed = _parse_tmdl_table_file(tf)
            if parsed:
                tables.append(parsed)
    elif bim_path.is_file():
        fmt = "bim"
        bim = json.loads(bim_path.read_text(encoding="utf-8-sig"))
        for t in bim.get("model", {}).get("tables", []):
            tname = t.get("name", "")
            if tname.startswith(("LocalDateTable_", "DateTableTemplate_")):
                continue
            cols = [
                {"name": c["name"], "dataType": c.get("dataType", "string"), "isHidden": bool(c.get("isHidden"))}
                for c in t.get("columns", [])
            ]
            meas = [
                {
                    "name": m["name"],
                    "expression": "\n".join(m["expression"]) if isinstance(m.get("expression"), list) else str(m.get("expression", "")),
                    "formatString": m.get("formatString", ""),
                    "folder": m.get("displayFolder", ""),
                    "description": m.get("description", ""),
                }
                for m in t.get("measures", [])
            ]
            tables.append({"name": tname, "columns": cols, "measures": meas, "file": str(bim_path)})
    else:
        raise FileNotFoundError(f"Không tìm thấy model.bim hoặc definition/tables/*.tmdl trong {sm_dir}")

    if not tables:
        raise ValueError(f"Không đọc được bảng dữ liệu nào trong {sm_dir}")

    # Detect primary fact table (prefer name starting with fact*, most columns)
    fact_cands = [t for t in tables if t["name"].lower().startswith("fact")]
    if fact_cands:
        fact_tbl = max(fact_cands, key=lambda t: (1 if "flight" in t["name"].lower() or "main" in t["name"].lower() or "sales" in t["name"].lower() else 0, len(t["columns"])))
    else:
        fact_tbl = max(tables, key=lambda t: len(t["columns"]))

    # Detect primary date table & date column
    date_tbl = next((t for t in tables if "date" in t["name"].lower() and t["name"] != fact_tbl["name"]), None)
    primary_date_col = None
    if date_tbl:
        dt_cands = [c["name"] for c in date_tbl["columns"] if c["dataType"].lower() in ("datetime", "date") or c["name"].lower() in ("date", "full_date", "flightdate", "orderdate")]
        primary_date_col = dt_cands[0] if dt_cands else (date_tbl["columns"][0]["name"] if date_tbl["columns"] else None)

    schema_tables = {
        t["name"]: [c["name"] for c in t["columns"] if not c.get("isHidden")]
        for t in tables
        if any(not c.get("isHidden") for c in t["columns"])
    }
    all_existing_measures = [
        {
            "name": m["name"],
            "table": t["name"],
            "expression": m.get("expression", ""),
            "formatString": m.get("formatString") or "#,##0",
            "folder": m.get("folder") or t["name"],
            "description": m.get("description", ""),
        }
        for t in tables
        for m in t.get("measures", [])
    ]

    cache_abf = sm_dir / ".pbi" / "cache.abf"

    # Extract relationships (TMDL relationships.tmdl or model.bim)
    relationships: List[Dict[str, Any]] = []
    rel_tmdl = sm_dir / "definition" / "relationships.tmdl"
    if rel_tmdl.is_file():
        cur_rel: Dict[str, Any] = {}
        for raw in rel_tmdl.read_text(encoding="utf-8-sig").splitlines():
            s = raw.strip()
            if s.startswith("relationship "):
                if cur_rel.get("fromTable") and cur_rel.get("toTable"):
                    relationships.append(cur_rel)
                cur_rel = {"name": s[13:].strip()}
            elif s.startswith("fromColumn:"):
                fc = s.split(":", 1)[1].strip()
                if "." in fc:
                    ft, fcol = fc.split(".", 1)
                    cur_rel["fromTable"] = _unquote_tmdl(ft)
                    cur_rel["fromColumn"] = _unquote_tmdl(fcol)
            elif s.startswith("toColumn:"):
                tc = s.split(":", 1)[1].strip()
                if "." in tc:
                    tt, tcol = tc.split(".", 1)
                    cur_rel["toTable"] = _unquote_tmdl(tt)
                    cur_rel["toColumn"] = _unquote_tmdl(tcol)
        if cur_rel.get("fromTable") and cur_rel.get("toTable"):
            relationships.append(cur_rel)
    elif bim_path.is_file():
        try:
            bim_obj = json.loads(bim_path.read_text(encoding="utf-8-sig"))
            for r in bim_obj.get("model", {}).get("relationships", []):
                relationships.append({
                    "name": r.get("name", ""),
                    "fromTable": r.get("fromTable", ""),
                    "fromColumn": r.get("fromColumn", ""),
                    "toTable": r.get("toTable", ""),
                    "toColumn": r.get("toColumn", ""),
                })
        except Exception:
            pass

    # Tag each table with role (Fact vs Dim)
    for t in tables:
        t["role"] = "Fact" if (t["name"] == fact_tbl["name"] or t["name"].lower().startswith("fact")) else "Dim"

    return {
        "pbip_path": str(pbip_path.resolve()),
        "semantic_model_dir": str(sm_dir),
        "format": fmt,
        "has_cache_abf": cache_abf.is_file() and cache_abf.stat().st_size > 0,
        "cache_mb": round(cache_abf.stat().st_size / (1024 * 1024), 2) if cache_abf.is_file() else 0.0,
        "fact_table": fact_tbl["name"],
        "date_table": date_tbl["name"] if date_tbl else None,
        "primary_date_col": primary_date_col,
        "tables": tables,
        "relationships": relationships,
        "schema_tables": schema_tables,
        "existing_measures": all_existing_measures,
    }


def _resolve_pbip_field(
    raw_ref: str,
    schema: Dict[str, Any],
) -> Tuple[str, str]:
    """Resolve a column reference from Requirement.md against the real tables/columns in the imported .pbip."""
    fact_table = schema["fact_table"]
    date_table = schema.get("date_table")
    primary_date_col = schema.get("primary_date_col")
    tables = schema["tables"]

    clean = re.sub(r"\(.*?\)", "", raw_ref or "").strip().strip("`'\"* ")
    low = clean.lower()

    # 1. Explicit Table[Column] syntax
    m_tc = re.match(r"^'?([A-Za-z0-9_]+)'?\[([^\]]+)\]$", clean)
    if m_tc:
        t_req, c_req = m_tc.group(1).lower(), m_tc.group(2).lower()
        for t in tables:
            if t["name"].lower() == t_req:
                for c in t["columns"]:
                    if c["name"].lower() == c_req:
                        return t["name"], c["name"]

    # 2. Exact column match across dimension tables first, then fact table
    ordered_tables = [t for t in tables if t["name"] != fact_table] + [t for t in tables if t["name"] == fact_table]
    for t in ordered_tables:
        for c in t["columns"]:
            if not c.get("isHidden") and c["name"].lower() == low:
                return t["name"], c["name"]

    # 3. Snake_case / stripped-underscore match (e.g. FlightDate -> flight_date, OriginState -> origin_state)
    norm_low = re.sub(r"[^a-z0-9]", "", low)
    for t in ordered_tables:
        for c in t["columns"]:
            if not c.get("isHidden") and re.sub(r"[^a-z0-9]", "", c["name"].lower()) == norm_low:
                return t["name"], c["name"]

    # 4. Semantic hints for common BI dimensions (Date, Month, Quarter, Year, Airline, Origin, Dest, Cancellation, Time)
    if date_table:
        dt_cols = {c["name"].lower(): c["name"] for c in next(t for t in tables if t["name"] == date_table)["columns"]}
        if any(k in low for k in ("date", "ngày", "time trend")):
            if primary_date_col:
                return date_table, primary_date_col
        for hint, candidates in [
            ("month", ("month_name", "monthname", "month", "year_month", "yearmonth")),
            ("quarter", ("quarter_label", "quarterlabel", "quarter")),
            ("year", ("year",)),
            ("day", ("day_name", "dayname", "day_of_week", "dayofweek")),
        ]:
            if hint in low:
                for cand in candidates:
                    if cand in dt_cols:
                        return date_table, dt_cols[cand]

    for kw, tbl_hint in [
        ("airline", "airline"),
        ("origin", "origin"),
        ("dest", "dest"),
        ("cancel", "cancel"),
        ("cause", "cause"),
        ("bucket", "bucket"),
        ("distance", "distance"),
        ("time", "time"),
        ("hour", "time"),
        ("route", "route"),
    ]:
        if kw in low:
            for t in ordered_tables:
                if tbl_hint in t["name"].lower():
                    vis_cols = [c["name"] for c in t["columns"] if not c.get("isHidden") and not c["name"].lower().endswith(("_key", "key", "_id", "id"))]
                    if vis_cols:
                        return t["name"], vis_cols[0]

    # 5. Substring match on any visible column
    for t in ordered_tables:
        for c in t["columns"]:
            if not c.get("isHidden") and len(norm_low) >= 3 and norm_low in re.sub(r"[^a-z0-9]", "", c["name"].lower()):
                return t["name"], c["name"]

    # 6. Fallback to first visible column of first dim table or fact table
    for t in ordered_tables:
        vis_cols = [c["name"] for c in t["columns"] if not c.get("isHidden") and not c["name"].lower().endswith(("_key", "key"))]
        if vis_cols:
            return t["name"], vis_cols[0]
    return fact_table, tables[0]["columns"][0]["name"]


def _normalize_dax_for_pbip(expr: str, schema: Dict[str, Any]) -> str:
    """Rewrite generic Fact_Main / Fact_Flights / Fact_Flight, column names, and boolean comparisons to match actual PBIP schema."""
    fact_table = schema["fact_table"]
    out = re.sub(r"\b(Fact_Flight_Operations|Fact_Flights|Fact_Main|Fact_Flight)\b", fact_table, expr, flags=re.IGNORECASE)

    fact_obj = next(t for t in schema["tables"] if t["name"] == fact_table)
    col_exact = {c["name"].lower(): c["name"] for c in fact_obj["columns"]}
    col_norm = {re.sub(r"[^a-z0-9]", "", c["name"].lower()): c["name"] for c in fact_obj["columns"]}
    col_types = {c["name"].lower(): c.get("dataType", "").lower() for c in fact_obj["columns"]}

    # Also build cross-table lookup for columns that live in dimension tables (e.g. Reporting_Airline -> dim_airline[AirlineCode])
    all_col_exact: Dict[str, Tuple[str, str]] = {}
    all_col_norm: Dict[str, Tuple[str, str]] = {}
    for t in schema["tables"]:
        for c in t["columns"]:
            all_col_exact.setdefault(c["name"].lower(), (t["name"], c["name"]))
            all_col_norm.setdefault(re.sub(r"[^a-z0-9]", "", c["name"].lower()), (t["name"], c["name"]))

    def _map_col(m: re.Match[str]) -> str:
        tbl_part, col_raw = m.group(1), m.group(2)
        if col_raw.lower() in col_exact:
            return f"{tbl_part}[{col_exact[col_raw.lower()]}]"
        nkey = re.sub(r"[^a-z0-9]", "", col_raw.lower())
        if nkey in col_norm:
            return f"{tbl_part}[{col_norm[nkey]}]"
        for alias in (f"is{nkey}", nkey.replace("is", ""), f"is{nkey.replace('del', 'delay')}"):
            if alias in col_norm:
                return f"{tbl_part}[{col_norm[alias]}]"
        # Semantic fallback to dimension/key/equivalent column if column isn't in fact_table
        if nkey == "deptime":
            for k in ("depdelay", "depdelayminutes", "deptimekey"):
                if k in col_norm:
                    return f"{tbl_part}[{col_norm[k]}]"
        if nkey == "arrtime":
            for k in ("arrdelay", "arrdelayminutes", "arrtimekey"):
                if k in col_norm:
                    return f"{tbl_part}[{col_norm[k]}]"
        if "airline" in nkey:
            for k in ("airlinekey", "airlineid"):
                if k in col_norm:
                    return f"{tbl_part}[{col_norm[k]}]"
            for t in schema["tables"]:
                if "airline" in t["name"].lower():
                    vis = [c["name"] for c in t["columns"] if not c.get("isHidden")]
                    if vis:
                        return f"'{t['name']}'[{vis[0]}]"
        if col_raw.lower() in all_col_exact:
            rt, rc = all_col_exact[col_raw.lower()]
            return f"'{rt}'[{rc}]"
        if nkey in all_col_norm:
            rt, rc = all_col_norm[nkey]
            return f"'{rt}'[{rc}]"
        return m.group(0)

    out = re.sub(rf"('?{re.escape(fact_table)}'?)\[([^\]]+)\]", _map_col, out, flags=re.IGNORECASE)

    # Convert `col = 1 / 0 / <> 1 / <> 0` to `TRUE() / FALSE()` when the actual column in PBIP is boolean!
    for cname_low, dtype in col_types.items():
        if dtype == "boolean":
            real_c = col_exact[cname_low]
            pat_c = rf"('?{re.escape(fact_table)}'?\[{re.escape(real_c)}\])"
            out = re.sub(pat_c + r"\s*=\s*1\b", r"\1 = TRUE()", out, flags=re.IGNORECASE)
            out = re.sub(pat_c + r"\s*<>\s*0\b", r"\1 = TRUE()", out, flags=re.IGNORECASE)
            out = re.sub(pat_c + r"\s*=\s*0\b", r"\1 = FALSE()", out, flags=re.IGNORECASE)
            out = re.sub(pat_c + r"\s*<>\s*1\b", r"\1 = FALSE()", out, flags=re.IGNORECASE)

    # Upgrade AVERAGE/SUM/MIN/MAX(colA op colB) -> AVERAGEX/SUMX/MINX/MAXX
    out = re.sub(
        r"\b(AVERAGE|SUM|MIN|MAX)\(\s*('?[A-Za-z0-9_]+'?\[[^\]]+\]\s*[\+\-\*/]\s*'?[A-Za-z0-9_]+'?\[[^\]]+\])\s*\)",
        lambda m: f"{m.group(1).upper()}X('{fact_table}', {m.group(2)})",
        out,
        flags=re.IGNORECASE,
    )
    return out


def _dax_refs_valid_in_schema(expr: str, schema: Dict[str, Any]) -> bool:
    """Return True if all Table[Column] references in expr exist in the imported PBIP schema."""
    tbl_cols = {t["name"].lower(): {c["name"].lower() for c in t["columns"]} for t in schema["tables"]}
    for rt, rc in re.findall(r"'?([A-Za-z0-9_]+)'?\[([^\]]+)\]", expr):
        if rt.lower() not in tbl_cols or rc.lower() not in tbl_cols[rt.lower()]:
            return False
    return True


def compile_blueprint_from_existing_pbip(
    workspace_dir: str,
    pbip_path: str,
    req_md_path: Optional[str] = None,
    project_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Compile a full Auto-PBI Blueprint using an existing .pbip SemanticModel + optional Requirement.md."""
    root = Path(workspace_dir)
    p_path = Path(pbip_path) if Path(pbip_path).is_absolute() else (root / pbip_path)
    schema = inspect_existing_pbip(p_path)
    fact_table = schema["fact_table"]

    md_text = ""
    req_rel = ""
    if req_md_path:
        m_path = Path(req_md_path) if Path(req_md_path).is_absolute() else (root / req_md_path)
        if m_path.is_file():
            md_text = m_path.read_text(encoding="utf-8", errors="replace")
            req_rel = str(m_path.relative_to(root)) if m_path.is_relative_to(root) else str(m_path)

    doc_title = p_path.stem.replace("_", " ")
    m_title = re.search(r"^##\s*Đề tài:\s*(.+)$", md_text, re.MULTILINE | re.IGNORECASE)
    if m_title:
        doc_title = m_title.group(1).strip()

    proj_name = project_name or f"{p_path.stem}_Dashboard"
    proj_name = re.sub(r"[^A-Za-z0-9_]+", "_", proj_name).strip("_") or "PBIP_Dashboard"

    # 1. Start with existing measures from the .pbip model
    dax_measures: List[Dict[str, Any]] = []
    seen_m = set()
    for em in schema["existing_measures"]:
        dax_measures.append({
            "name": em["name"],
            "folder": "00. Existing Model Measures",
            "expression": em["expression"],
            "formatString": em.get("formatString") or "#,##0",
            "description": f"Có sẵn trong {em['table']}",
            "existing_in_model": True,
            "owner_table": em["table"],
        })
        seen_m.add(em["name"].lower())

    # Ensure at least Total Records / Total Flights baseline measure exists
    if not dax_measures:
        base_name = "Total Flights" if "flight" in fact_table.lower() else "Total Records"
        dax_measures.append({
            "name": base_name,
            "folder": "01. Base KPIs",
            "expression": f"COUNTROWS('{fact_table}')",
            "formatString": "#,##0",
            "description": f"Tổng số bản ghi trong {fact_table}",
        })
        seen_m.add(base_name.lower())

    # 2. Extract KPI table & DAX blocks from Requirement.md and normalize to actual fact_table/columns
    fact_obj = next(t for t in schema["tables"] if t["name"] == fact_table)
    col_lookup = {c["name"].lower(): c["name"] for c in fact_obj["columns"]}
    for c in fact_obj["columns"]:
        col_lookup[re.sub(r"[^a-z0-9]", "", c["name"].lower())] = c["name"]

    if md_text:
        for km in _extract_kpi_table_measures(md_text, fact_table, col_lookup):
            km["expression"] = _normalize_dax_for_pbip(km["expression"], schema)
            if km["name"].lower() not in seen_m and _dax_refs_valid_in_schema(km["expression"], schema):
                dax_measures.append(km)
                seen_m.add(km["name"].lower())
        for dm in _extract_dax_code_blocks(md_text, fact_table):
            dm["expression"] = _normalize_dax_for_pbip(dm["expression"], schema)
            if dm["name"].lower() not in seen_m and _dax_refs_valid_in_schema(dm["expression"], schema):
                dax_measures.append(dm)
                seen_m.add(dm["name"].lower())

    # Iterative fixed-point pruning: remove any new measure that references a missing/dropped [Measure]
    changed = True
    while changed:
        changed = False
        valid_names = {m["name"].lower() for m in dax_measures}
        kept = []
        for m in dax_measures:
            if m.get("existing_in_model"):
                kept.append(m)
                continue
            stripped = re.sub(r"'?[A-Za-z0-9_]+'?\[[^\]]+\]", "", m["expression"])
            ref_measures = re.findall(r"\[([^\]]+)\]", stripped)
            if all(rm.lower() in valid_names for rm in ref_measures):
                kept.append(m)
            else:
                changed = True
        dax_measures = kept

    # Prioritize primary count measure (Total Flights / Ntotal / Total Records) at index 0 so fallbacks never pick Cause Share
    dax_measures.sort(
        key=lambda m: (
            0 if m["name"].lower() in ("total flights", "ntotal", "total records", "scheduled flights") else
            (1 if m.get("owner_table", fact_table) == fact_table else 2)
        )
    )

    # 3. Parse Dashboards from Requirement.md (or generate a smart Overview page if no Requirement.md)
    dashboards = _parse_dashboards_for_pbip(md_text, schema, dax_measures, doc_title)

    return {
        "project": {
            "name": proj_name,
            "title": doc_title,
            "version": "2.0",
            "platform": "Power BI Desktop",
            "dataset_mode": "existing_pbip",
            "source_pbip": str(p_path.resolve()),
            "source_semantic_model": schema["semantic_model_dir"],
            "source_format": schema["format"],
            "source_csv": "",
            "requirement_doc": req_rel,
            "output_pbi_dir": "output_pbi",
            "primary_date_col": schema.get("primary_date_col"),
            "fact_table_name": fact_table,
            "canvas": {"width": 1280, "height": 720, "aspect_ratio": "16:9"},
        },
        "pbip_schema": {
            "schema_tables": schema["schema_tables"],
            "tables": schema["tables"],
            "relationships": schema.get("relationships", []),
            "date_table": schema.get("date_table"),
            "has_cache_abf": schema["has_cache_abf"],
            "cache_mb": schema["cache_mb"],
        },
        "dax_measures": dax_measures,
        "dashboards": dashboards,
    }


def _parse_dashboards_for_pbip(
    md_text: str,
    schema: Dict[str, Any],
    dax_measures: List[Dict[str, Any]],
    doc_title: str,
) -> List[Dict[str, Any]]:
    fact_table = schema["fact_table"]
    dash_pattern = re.compile(r"^#{1,4}\s+(?:#\s+)?DASHBOARD\s*\d*\s*[:–-]+\s*(.+)$", re.MULTILINE | re.IGNORECASE)
    matches = list(dash_pattern.finditer(md_text or ""))
    if not matches:
        # Build 1 default overview dashboard directly from the PBIP schema
        dim_tables = [t for t in schema["tables"] if t["name"] != fact_table]
        slicers = []
        if schema.get("date_table") and schema.get("primary_date_col"):
            slicers.append({"id": "S_DATE", "title": "Date Range", "table": schema["date_table"], "column": schema["primary_date_col"], "mode": "Between", "sync_group": "Sync_Date"})
        for i, dt in enumerate(dim_tables[:4]):
            vis_cols = [c["name"] for c in dt["columns"] if not c.get("isHidden") and not c["name"].lower().endswith(("_key", "key"))]
            if vis_cols and dt["name"] != schema.get("date_table"):
                slicers.append({"id": f"S_DIM_{i+1}", "title": dt["name"], "table": dt["name"], "column": vis_cols[0], "mode": "Dropdown", "sync_group": f"Sync_{dt['name']}"})
        kpis = [{"id": f"KPI_{i+1}", "title": m["name"], "measure": m["name"], "tooltip_measures": []} for i, m in enumerate(dax_measures[:6])]
        slots = _compute_grid_slots(4)
        c1 = (schema["date_table"], schema["primary_date_col"]) if (schema.get("date_table") and schema.get("primary_date_col")) else _resolve_pbip_field("Date", schema)
        d1 = _resolve_pbip_field(dim_tables[0]["name"], schema) if dim_tables else (fact_table, schema["tables"][0]["columns"][0]["name"])
        d2 = _resolve_pbip_field(dim_tables[1]["name"], schema) if len(dim_tables) > 1 else d1
        m1 = dax_measures[0]["name"]
        m2 = dax_measures[1]["name"] if len(dax_measures) > 1 else m1
        return [{
            "id": "DB-01",
            "name": "01 Executive Overview",
            "title": f"01: EXECUTIVE OVERVIEW – {doc_title.upper()}",
            "subtitle": f"Xây dựng trực tiếp từ mô hình Power BI có sẵn ({fact_table})",
            "slicers": slicers,
            "kpis": kpis,
            "visuals": [
                {"id": "DB01-01", "title": f"Xu hướng {m1}", "type": "lineChart", "x": slots[0][0], "y": slots[0][1], "w": slots[0][2], "h": slots[0][3], "category": {"table": c1[0], "column": c1[1]}, "values": [{"table": fact_table, "measure": m1}]},
                {"id": "DB01-02", "title": f"Cơ cấu {m1} theo {d1[1]}", "type": "donutChart", "x": slots[1][0], "y": slots[1][1], "w": slots[1][2], "h": slots[1][3], "category": {"table": d1[0], "column": d1[1]}, "values": [{"table": fact_table, "measure": m1}]},
                {"id": "DB01-03", "title": f"So sánh {m2} theo {d2[1]}", "type": "clusteredBarChart", "x": slots[2][0], "y": slots[2][1], "w": slots[2][2], "h": slots[2][3], "category": {"table": d2[0], "column": d2[1]}, "values": [{"table": fact_table, "measure": m2}]},
                {"id": "DB01-04", "title": f"Bảng tổng hợp theo {d1[1]}", "type": "tableEx", "x": slots[3][0], "y": slots[3][1], "w": slots[3][2], "h": slots[3][3], "columns": [{"table": d1[0], "column": d1[1]}, {"table": fact_table, "measure": m1}, {"table": fact_table, "measure": m2}]},
            ],
        }]

    parsed_dashboards = []
    for idx, m in enumerate(matches):
        header_text = m.group(1).strip()
        start_pos = m.end()
        end_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(md_text)
        section_text = md_text[start_pos:end_pos]
        next_h1 = re.search(r"^#\s+(?!DASHBOARD)(.+)$", section_text, re.MULTILINE)
        if next_h1:
            section_text = section_text[:next_h1.start()]

        id_parts = re.split(r"\s+(?:--|–|-)\s+", header_text, maxsplit=1)
        dash_id = id_parts[0].strip() if len(id_parts) > 1 else f"DB-0{idx+1}"
        dash_title_short = id_parts[1].strip() if len(id_parts) > 1 else header_text
        dash_tab_name = f"{dash_id} {dash_title_short}"[:30]

        # Slicers
        slicers = []
        for tbl in _parse_markdown_tables(section_text):
            k_low = {k.lower(): k for k in tbl[0].keys()}
            if "slicer" in k_low and any(w in k_low for w in ["thuộc tính", "column", "trường", "field"]):
                col_k = next(k_low[w] for w in ["thuộc tính", "column", "trường", "field"] if w in k_low)
                mode_k = next((k_low[w] for w in ["kiểu", "mode", "type"] if w in k_low), None)
                for s_idx, r in enumerate(tbl[:6]):
                    s_title = r[k_low["slicer"]].strip().strip("*`")
                    stbl, scol = _resolve_pbip_field(r[col_k].strip(), schema)
                    raw_mode = r.get(mode_k, "Dropdown").strip() if mode_k else ""
                    smode = "Between" if ("between" in raw_mode.lower() or (stbl == schema.get("date_table") and scol == schema.get("primary_date_col"))) else "Dropdown"
                    slicers.append({"id": f"S_{dash_id.replace('-','')}_{s_idx+1}", "title": s_title, "table": stbl, "column": scol, "mode": smode, "sync_group": f"Sync_{stbl}_{scol}"})
                break

        # KPI Cards
        kpis = []
        kpi_sec = re.search(r"^#{2,4}\s+[\d.]*\s*KPI\s*Cards?[^\n]*\n(.*?)(?=\n#{2,4}\s+|\Z)", section_text, re.DOTALL | re.IGNORECASE | re.MULTILINE)
        if kpi_sec:
            ktbls = _parse_markdown_tables(kpi_sec.group(1))
            if ktbls:
                k_low = {k.lower(): k for k in ktbls[0][0].keys()}
                k_col = k_low.get("kpi", list(ktbls[0][0].keys())[0])
                for k_i, r in enumerate(ktbls[0][:6]):
                    raw_k = r[k_col].strip().strip("*`")
                    kpis.append({"id": f"KPI_{dash_id.replace('-','')}_{k_i+1}", "title": raw_k, "measure": _resolve_measure_name(raw_k, dax_measures), "tooltip_measures": []})
        if not kpis:
            kpis = [{"id": f"KPI_{dash_id.replace('-','')}_{i+1}", "title": mo["name"], "measure": mo["name"], "tooltip_measures": []} for i, mo in enumerate(dax_measures[:6])]

        # Charts
        chart_pattern = re.compile(r"^#{3,5}\s+([A-Z]{2,4}\d{2}-\d{2}\s+(?:--|–|-)\s+.+)$", re.MULTILINE)
        chart_matches = list(chart_pattern.finditer(section_text))
        c_text_base = section_text
        if not chart_matches:
            charts_sec = re.search(r"^#{2,4}\s+[\d.]*\s*Danh sách biểu đồ[^\n]*\n(.*?)(?=\n#{1,3}\s+|\Z)", section_text, re.DOTALL | re.IGNORECASE | re.MULTILINE)
            if charts_sec:
                chart_matches = list(re.finditer(r"^#{3,5}\s+(.+)$", charts_sec.group(1), re.MULTILINE))
                c_text_base = charts_sec.group(1)

        slots = _compute_grid_slots(min(len(chart_matches), 8))
        visuals = []
        for c_i, cm in enumerate(chart_matches[:8]):
            c_title = cm.group(1).strip()
            c_start = cm.end()
            c_end = chart_matches[c_i + 1].start() if c_i + 1 < len(chart_matches) else len(c_text_base)
            c_body = c_text_base[c_start:c_end]

            cid_m = re.match(r"^([A-Z]{2,4}\d{2}-\d{2})", c_title)
            cid = cid_m.group(1) if cid_m else f"{dash_id.replace('-','')}-{c_i+1:02d}"
            raw_type = _extract_prop(c_body, ["Loại", "Type", "Chart", "Visual"]) or "Clustered Bar Chart"
            pbi_vtype = map_chart_type(raw_type)

            raw_x = _extract_prop(c_body, ["X-axis / Columns", "X-axis", "Axis", "Category", "Group", "Location", "X"])
            raw_y = _extract_prop(c_body, ["Values / Color", "Y-axis", "Values", "Value", "Y", "Indicator"])
            raw_y2 = _extract_prop(c_body, ["Y2", "Line Y-axis", "Line values", "Secondary Y-axis"])
            raw_rows = _extract_prop(c_body, ["Y-axis / Rows", "Rows"])
            raw_cols = _extract_prop(c_body, ["X-axis / Columns", "Columns"])
            raw_series = _extract_prop(c_body, ["Series", "Legend"])

            is_heatmap = "heatmap" in raw_type.lower() or "heatmap" in c_title.lower() or "seasonality" in c_title.lower()
            x, y, w, h = slots[c_i]
            fmt: Dict[str, Any] = {"title_show": True, "legend_show": True, "legend_position": "Top", "bg_color": "#FFFFFF", "border_show": True, "border_color": "#CBD5E1", "border_radius": 6}
            if is_heatmap:
                fmt["is_heatmap"] = True
            top_m = re.search(r"Top\s*N\s*(?:Filter\s*)?=?\s*(\d+)", f"{c_title} {c_body}", re.I)
            if top_m:
                fmt["top_n"] = int(top_m.group(1))
                fmt["top_n_direction"] = "Top"

            vis_obj: Dict[str, Any] = {"id": cid, "title": c_title, "type": pbi_vtype, "x": x, "y": y, "w": w, "h": h, "format": fmt}
            if pbi_vtype in ("tableEx", "matrix"):
                rt, rc = _resolve_pbip_field(raw_rows or ("DayOfWeek" if is_heatmap else (raw_x or "Airline")), schema)
                val_src = _extract_prop(c_body, ["Values / Color", "Values", "Value"]) or raw_y or dax_measures[0]["name"]
                vals = [{"table": fact_table, "measure": _resolve_measure_name(tok, dax_measures)} for tok in re.split(r"[,;]| hoặc | và ", val_src) if tok.strip()]
                if pbi_vtype == "matrix":
                    vis_obj["rows"] = [{"table": rt, "column": rc}]
                    col_src = raw_cols or ("Month" if is_heatmap else None)
                    if col_src:
                        ct, cc = _resolve_pbip_field(col_src, schema)
                        if (ct, cc) != (rt, rc):
                            vis_obj["columns"] = [{"table": ct, "column": cc}]
                    vis_obj["values"] = vals[:1] if is_heatmap else vals[:5]
                else:
                    vis_obj["columns"] = [{"table": rt, "column": rc}] + vals[:5]
            elif pbi_vtype in ("lineStackedColumnComboChart", "lineClusteredColumnComboChart"):
                ct, cc = _resolve_pbip_field(raw_x or "Date", schema)
                vis_obj["category"] = {"table": ct, "column": cc}
                vis_obj["column_values"] = [{"table": fact_table, "measure": _resolve_measure_name(raw_y or dax_measures[0]["name"], dax_measures)}]
                vis_obj["line_values"] = [{"table": fact_table, "measure": _resolve_measure_name(raw_y2 or (dax_measures[1]["name"] if len(dax_measures) > 1 else dax_measures[0]["name"]), dax_measures)}]
            elif pbi_vtype == "scatterChart":
                dt, dc = _resolve_pbip_field(raw_series or "Airline", schema)
                vis_obj["details"] = {"table": dt, "column": dc}
                vis_obj["x_axis"] = {"table": fact_table, "measure": _resolve_measure_name(raw_x or dax_measures[0]["name"], dax_measures)}
                vis_obj["y_axis"] = {"table": fact_table, "measure": _resolve_measure_name(raw_y or (dax_measures[1]["name"] if len(dax_measures) > 1 else dax_measures[0]["name"]), dax_measures)}
            else:
                ct, cc = _resolve_pbip_field(raw_x or "Date", schema)
                vis_obj["category"] = {"table": ct, "column": cc}
                vals = [{"table": fact_table, "measure": _resolve_measure_name(tok, dax_measures)} for tok in (raw_y or dax_measures[0]["name"]).split(",") if tok.strip()]
                vis_obj["values"] = vals[:4] if vals else [{"table": fact_table, "measure": dax_measures[0]["name"]}]

            visuals.append(vis_obj)

        parsed_dashboards.append({
            "id": dash_id,
            "name": dash_tab_name,
            "title": f"{dash_id}: {dash_title_short.upper()}",
            "subtitle": f"Tạo từ mô hình Power BI có sẵn ({fact_table}) · {len(visuals)} biểu đồ",
            "slicers": slicers,
            "kpis": kpis,
            "visuals": visuals,
        })
    return parsed_dashboards


def _inject_measures_into_tmdl(sm_dir: Path, fact_table: str, new_measures: List[Dict[str, Any]]) -> int:
    """Append new DAX measures cleanly into the fact table's .tmdl file without touching partitions/ETL."""
    tmdl_dir = sm_dir / "definition" / "tables"
    target_file = None
    existing_names = set()
    for tf in tmdl_dir.glob("*.tmdl"):
        parsed = _parse_tmdl_table_file(tf)
        if not parsed:
            continue
        for m in parsed["measures"]:
            existing_names.add(m["name"].lower())
        if parsed["name"].lower() == fact_table.lower():
            target_file = tf

    if not target_file:
        return 0

    text = target_file.read_text(encoding="utf-8-sig")
    updated = 0
    to_add = []
    for m in new_measures:
        if m.get("existing_in_model"):
            continue
        raw_name = m["name"].strip()
        expr = " ".join(str(m.get("expression") or "").splitlines()).strip()
        # Strip accidental leading `Measure Name =` if user pasted full DAX declaration into expression box
        eq_m = re.match(r"^'?" + re.escape(raw_name) + r"'?\s*=\s*(.+)$", expr, re.IGNORECASE)
        if eq_m:
            expr = eq_m.group(1).strip()
        if raw_name.lower() in existing_names:
            # Update existing Web-managed measure expression in-place so edits on Web always take effect!
            m_esc = re.escape(raw_name.replace("'", "''"))
            pat = re.compile(rf"(^\tmeasure\s+(?:'{m_esc}'|{m_esc})\s*=\s*).*$", re.MULTILINE | re.IGNORECASE)
            new_text, cnt = pat.subn(lambda mo: mo.group(1) + expr, text, count=1)
            if cnt:
                text = new_text
                updated += 1
        else:
            to_add.append((raw_name, expr, m))

    if not to_add and not updated:
        return 0

    if to_add:
        blocks = []
        for raw_name, expr, m in to_add:
            m_name = raw_name.replace("'", "''")
            fmt = (m.get("formatString") or "#,##0").replace('"', '\\"')
            tag = str(uuid.uuid4())
            blocks.append(
                f"\tmeasure '{m_name}' = {expr}\n"
                f"\t\tformatString: {fmt}\n"
                f"\t\tlineageTag: {tag}\n"
            )
        snippet = "\n" + "\n".join(blocks) + "\n"
        part_m = re.search(r"^\tpartition\s+", text, re.MULTILINE)
        if part_m:
            text = text[:part_m.start()] + snippet + text[part_m.start():]
        else:
            text = text.rstrip() + "\n" + snippet
    target_file.write_text(text, encoding="utf-8")
    return len(to_add) + updated


def _inject_measures_into_bim(sm_dir: Path, fact_table: str, new_measures: List[Dict[str, Any]]) -> int:
    bim_path = sm_dir / "model.bim"
    if not bim_path.is_file():
        return 0
    bim = json.loads(bim_path.read_text(encoding="utf-8-sig"))
    existing_names = {m["name"].lower() for t in bim["model"]["tables"] for m in t.get("measures", [])}
    fact_tbl = next((t for t in bim["model"]["tables"] if t["name"].lower() == fact_table.lower()), None)
    if not fact_tbl:
        return 0
    fact_tbl.setdefault("measures", [])
    added = 0
    for m in new_measures:
        if m["name"].lower() in existing_names or m.get("existing_in_model"):
            continue
        fact_tbl["measures"].append({
            "name": m["name"],
            "expression": m["expression"],
            "formatString": m.get("formatString", "#,##0"),
            "displayFolder": m.get("folder", "KPIs"),
            "description": m.get("description", ""),
        })
        existing_names.add(m["name"].lower())
        added += 1
    bim_path.write_text(json.dumps(bim, indent=2, ensure_ascii=False), encoding="utf-8")
    return added


def _inject_calculated_columns_into_tmdl(sm_dir: Path, schema_tables: List[Dict[str, Any]]) -> int:
    """Inject user-defined Calculated Columns (columns with a DAX `expression`) into matching .tmdl table files."""
    tmdl_dir = sm_dir / "definition" / "tables"
    if not tmdl_dir.is_dir() or not schema_tables:
        return 0

    file_by_table: Dict[str, Tuple[Path, Set[str]]] = {}
    for tf in tmdl_dir.glob("*.tmdl"):
        parsed = _parse_tmdl_table_file(tf)
        if not parsed:
            continue
        existing_cols = {c["name"].lower() for c in parsed.get("columns", [])}
        file_by_table[parsed["name"].lower()] = (tf, existing_cols)

    total_added = 0
    for tbl in schema_tables:
        tname = (tbl.get("name") or "").strip().lower()
        if tname not in file_by_table:
            continue
        calc_cols = [c for c in tbl.get("columns", []) if (c.get("name") or "").strip() and (c.get("expression") or "").strip()]
        if not calc_cols:
            continue

        tf, existing_cols = file_by_table[tname]
        to_add = [c for c in calc_cols if c["name"].strip().lower() not in existing_cols]
        if not to_add:
            continue

        blocks = []
        for c in to_add:
            c_name = c["name"].strip().replace("'", "''")
            expr = " ".join(str(c["expression"]).splitlines()).strip()
            # Strip accidental leading `ColName =` if user pasted full DAX line
            eq_m = re.match(r"^'?" + re.escape(c["name"].strip()) + r"'?\s*=\s*(.+)$", expr, re.IGNORECASE)
            if eq_m:
                expr = eq_m.group(1).strip()
            dtype = (c.get("dataType") or "string").strip()
            tag = str(uuid.uuid4())
            blocks.append(
                f"\tcolumn '{c_name}' = {expr}\n"
                f"\t\tdataType: {dtype}\n"
                f"\t\tlineageTag: {tag}\n"
                f"\t\tsummarizeBy: none\n"
            )
            existing_cols.add(c["name"].strip().lower())
            total_added += 1

        snippet = "\n" + "\n".join(blocks) + "\n"
        text = tf.read_text(encoding="utf-8-sig")
        part_m = re.search(r"^\tpartition\s+", text, re.MULTILINE)
        if part_m:
            new_text = text[:part_m.start()] + snippet + text[part_m.start():]
        else:
            new_text = text.rstrip() + "\n" + snippet
        tf.write_text(new_text, encoding="utf-8")
    return total_added


def _inject_calculated_columns_into_bim(sm_dir: Path, schema_tables: List[Dict[str, Any]]) -> int:
    """Inject user-defined Calculated Columns (columns with a DAX `expression`) into model.bim."""
    bim_path = sm_dir / "model.bim"
    if not bim_path.is_file() or not schema_tables:
        return 0
    bim = json.loads(bim_path.read_text(encoding="utf-8-sig"))
    bim_by_name = {t["name"].lower(): t for t in bim.get("model", {}).get("tables", [])}
    added = 0
    for tbl in schema_tables:
        tname = (tbl.get("name") or "").strip().lower()
        if tname not in bim_by_name:
            continue
        bim_tbl = bim_by_name[tname]
        existing_cols = {c["name"].lower() for c in bim_tbl.get("columns", [])}
        bim_tbl.setdefault("columns", [])
        for c in tbl.get("columns", []):
            cname = (c.get("name") or "").strip()
            expr = " ".join(str(c.get("expression") or "").splitlines()).strip()
            if not cname or not expr or cname.lower() in existing_cols:
                continue
            eq_m = re.match(r"^'?" + re.escape(cname) + r"'?\s*=\s*(.+)$", expr, re.IGNORECASE)
            if eq_m:
                expr = eq_m.group(1).strip()
            bim_tbl["columns"].append({
                "type": "calculated",
                "name": cname,
                "dataType": (c.get("dataType") or "string").strip(),
                "expression": expr,
                "summarizeBy": "none",
            })
            existing_cols.add(cname.lower())
            added += 1
    if added:
        bim_path.write_text(json.dumps(bim, indent=2, ensure_ascii=False), encoding="utf-8")
    return added


def package_from_existing_pbip(workspace_dir: str, blueprint: Dict[str, Any], force_reset_sm: bool = False) -> Dict[str, Any]:
    """Copy or preserve the SemanticModel, inject new DAX measures & calculated columns, and merge Report + .pbip."""
    from src.pbi_generator.pbip_packager import BASE_THEME_JSON
    from src.pbi_generator.report_builder import ReportBuilder, merge_with_existing_report

    root = Path(workspace_dir)
    proj = blueprint["project"]
    proj_name = proj["name"]
    out_dir = root / proj.get("output_pbi_dir", "output_pbi")
    out_dir.mkdir(parents=True, exist_ok=True)

    src_sm = Path(proj["source_semantic_model"])
    if not src_sm.is_dir():
        raise FileNotFoundError(f"Không tìm thấy thư mục SemanticModel nguồn: {src_sm}")

    dst_sm = out_dir / f"{proj_name}.SemanticModel"
    # Preserve existing dst_sm if already present (keeps Power BI Desktop manual measures/columns/cache.abf intact!)
    if dst_sm.resolve() != src_sm.resolve():
        if force_reset_sm or not dst_sm.exists():
            if dst_sm.exists():
                shutil.rmtree(dst_sm)
            shutil.copytree(src_sm, dst_sm)

    # Inject new DAX measures & Calculated Columns without touching Power Query ETL or cache.abf
    fact_table = proj.get("fact_table_name", "Fact_Main")
    schema_tables_list = (blueprint.get("custom_schema") or {}).get("tables") or (blueprint.get("pbip_schema") or {}).get("tables") or []
    if proj.get("source_format") == "tmdl" or (dst_sm / "definition" / "tables").is_dir():
        added_m = _inject_measures_into_tmdl(dst_sm, fact_table, blueprint.get("dax_measures", []))
        added_cc = _inject_calculated_columns_into_tmdl(dst_sm, schema_tables_list)
    else:
        added_m = _inject_measures_into_bim(dst_sm, fact_table, blueprint.get("dax_measures", []))
        added_cc = _inject_calculated_columns_into_bim(dst_sm, schema_tables_list)

    # Build Report layout (report.json)
    rb = ReportBuilder(blueprint, workspace_dir=workspace_dir)
    for m in blueprint.get("dax_measures", []):
        if m.get("owner_table"):
            rb.measure_owner[m["name"]] = m["owner_table"]
    report_json = rb.build_report_json()

    pbip_file = out_dir / f"{proj_name}.pbip"
    rep_dir = out_dir / f"{proj_name}.Report"
    theme_dir = rep_dir / "StaticResources" / "SharedResources" / "BaseThemes"
    rep_dir.mkdir(parents=True, exist_ok=True)
    theme_dir.mkdir(parents=True, exist_ok=True)
    stale_def = rep_dir / "definition"
    if stale_def.exists():
        shutil.rmtree(stale_def, ignore_errors=True)

    pbip_file.write_text(
        json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{proj_name}.Report"}}], "settings": {"enableAutoRecovery": True}}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (rep_dir / "definition.pbir").write_text(
        json.dumps({"version": "1.0", "datasetReference": {"byPath": {"path": f"../{proj_name}.SemanticModel"}, "byConnection": None}}, indent=2),
        encoding="utf-8",
    )
    (rep_dir / ".platform").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "Report", "displayName": proj_name},
            "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
        }, indent=2),
        encoding="utf-8",
    )
    # Preserve manual pages (e.g. Report Page Tooltips), visuals, and formatting edited in Power BI Desktop
    report_json = merge_with_existing_report(report_json, rep_dir / "report.json")
    (rep_dir / "report.json").write_text(json.dumps(report_json, indent=2, ensure_ascii=False), encoding="utf-8")
    (theme_dir / "CY24SU06.json").write_text(json.dumps(BASE_THEME_JSON, indent=2, ensure_ascii=False), encoding="utf-8")

    # Copy any imported .pbiviz custom visuals (e.g. Sankey) into Report/CustomVisuals/<guid>/
    cv_src_dir = root / "custom_visuals"
    if cv_src_dir.exists() and report_json.get("publicCustomVisuals"):
        import zipfile
        cv_out_dir = rep_dir / "CustomVisuals"
        cv_out_dir.mkdir(parents=True, exist_ok=True)
        for pbiviz_file in cv_src_dir.glob("*.pbiviz"):
            try:
                with zipfile.ZipFile(pbiviz_file, "r") as czf:
                    pkg_name = next((n for n in czf.namelist() if n.endswith("package.json")), None)
                    if pkg_name:
                        pkg = json.loads(czf.read(pkg_name).decode("utf-8-sig"))
                        guid = pkg.get("visual", {}).get("guid")
                        if guid and guid in report_json["publicCustomVisuals"]:
                            target_cv = cv_out_dir / guid
                            target_cv.mkdir(parents=True, exist_ok=True)
                            czf.extractall(target_cv)
            except Exception:
                continue

    n_pages = len(report_json["sections"])
    n_visuals = sum(len(s["visualContainers"]) for s in report_json["sections"])
    return {
        "pbip_path": str(pbip_file),
        "pbit_path": "",
        "pages_count": n_pages,
        "visuals_count": n_visuals,
        "dax_measures_count": len(blueprint.get("dax_measures", [])),
        "injected_measures_count": added_m,
        "injected_calc_columns_count": added_cc,
        "source_format": proj.get("source_format", "tmdl"),
    }
