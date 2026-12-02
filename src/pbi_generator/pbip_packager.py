"""
Phase 6 & 8: Power BI Project (.pbip) & Power BI Template (.pbit) Packager.
Generates:
1. Full Power BI Project (.pbip) folder structure:
   - output_pbi/US_Flight_Operations.pbip
   - output_pbi/US_Flight_Operations.SemanticModel/model.bim & definition.pbidataset
   - output_pbi/US_Flight_Operations.Report/report.json & definition.pbir & BaseThemes/CY24SU06.json
2. Standalone Power BI Template (.pbit) ZIP archive:
   - output_pbi/US_Flight_Operations.pbit (can also be double-clicked in Power BI Desktop!)
"""
import io
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any, Dict

from src.pbi_generator.bim_builder import build_model_bim
from src.pbi_generator.report_builder import ReportBuilder, merge_with_existing_report


BASE_THEME_JSON = {
    "name": "CY24SU06",
    "dataColors": [
        "#1D4ED8",
        "#0EA5E9",
        "#10B981",
        "#F59E0B",
        "#EF4444",
        "#8B5CF6",
        "#EC4899",
        "#64748B",
        "#14B8A6",
        "#F97316",
    ],
    "background": "#F1F5F9",
    "foreground": "#0F172A",
    "tableAccent": "#1D4ED8",
}


CONTENT_TYPES_XML = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="" />
  <Default Extension="xml" ContentType="" />
  <Override PartName="/Version" ContentType="" />
  <Override PartName="/DataModelSchema" ContentType="" />
  <Override PartName="/Report/Layout" ContentType="" />
  <Override PartName="/Settings" ContentType="" />
  <Override PartName="/Metadata" ContentType="" />
</Types>"""


def generate_pbi_artifacts(workspace_dir: str, blueprint: Dict[str, Any]) -> Dict[str, Any]:
    if blueprint.get("project", {}).get("dataset_mode") == "existing_pbip":
        from src.parser.pbip_importer import package_from_existing_pbip
        return package_from_existing_pbip(workspace_dir, blueprint)

    root = Path(workspace_dir)
    out_dir = root / blueprint["project"].get("output_pbi_dir", "output_pbi")
    proj_name = blueprint["project"]["name"]
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Build Semantic Model (model.bim) and Report Layout (report.json)
    model_bim = build_model_bim(workspace_dir, blueprint)
    # Inject any user-defined Calculated Columns (from Tab 6 DIM & Schema) into matching model.bim tables
    custom_tbls = (blueprint.get("custom_schema") or {}).get("tables") or []
    if custom_tbls:
        bim_by_name = {t["name"].lower(): t for t in model_bim.get("model", {}).get("tables", [])}
        for ct in custom_tbls:
            tname = (ct.get("name") or "").strip().lower()
            if tname not in bim_by_name:
                continue
            bt = bim_by_name[tname]
            existing_c = {c["name"].lower() for c in bt.get("columns", [])}
            for col in ct.get("columns", []):
                cname = (col.get("name") or "").strip()
                expr = " ".join(str(col.get("expression") or "").splitlines()).strip()
                if cname and expr and cname.lower() not in existing_c:
                    bt.setdefault("columns", []).append({
                        "type": "calculated",
                        "name": cname,
                        "dataType": (col.get("dataType") or "string").strip(),
                        "expression": expr,
                        "summarizeBy": "none",
                    })
                    existing_c.add(cname.lower())
    report_builder = ReportBuilder(blueprint, workspace_dir=workspace_dir)
    report_json = report_builder.build_report_json()

    # 2. Write Power BI Project (.pbip) Structure
    pbip_file = out_dir / f"{proj_name}.pbip"
    sm_dir = out_dir / f"{proj_name}.SemanticModel"
    rep_dir = out_dir / f"{proj_name}.Report"
    theme_dir = rep_dir / "StaticResources" / "SharedResources" / "BaseThemes"
    sm_dir.mkdir(parents=True, exist_ok=True)
    rep_dir.mkdir(parents=True, exist_ok=True)
    theme_dir.mkdir(parents=True, exist_ok=True)
    # Remove any stale PBIR definition/ folder left by Power BI Desktop so fresh report.json is always picked up
    stale_def = rep_dir / "definition"
    if stale_def.exists():
        shutil.rmtree(stale_def, ignore_errors=True)

    pbip_manifest = {
        "version": "1.0",
        "artifacts": [
            {
                "report": {
                    "path": f"{proj_name}.Report",
                }
            }
        ],
        "settings": {
            "enableAutoRecovery": True,
        },
    }
    pbip_file.write_text(json.dumps(pbip_manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # SemanticModel directory files
    (sm_dir / "definition.pbidataset").write_text(
        json.dumps({"version": "1.0", "settings": {}}, indent=2), encoding="utf-8"
    )
    (sm_dir / ".platform").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "SemanticModel", "displayName": proj_name},
            "config": {"version": "2.0", "logicalId": "9458a110-b60c-4fed-a22f-5a9445d28ed8"},
        }, indent=2),
        encoding="utf-8",
    )
    (sm_dir / "model.bim").write_text(
        json.dumps(model_bim, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Report directory files
    (rep_dir / "definition.pbir").write_text(
        json.dumps({
            "version": "1.0",
            "datasetReference": {
                "byPath": {"path": f"../{proj_name}.SemanticModel"},
                "byConnection": None,
            },
        }, indent=2),
        encoding="utf-8",
    )
    (rep_dir / ".platform").write_text(
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "Report", "displayName": proj_name},
            "config": {"version": "2.0", "logicalId": "8458a110-b60c-4fed-a22f-5a9445d28ed7"},
        }, indent=2),
        encoding="utf-8",
    )
    # Preserve manual pages, visuals, colors, and tooltip bindings edited in Power BI Desktop
    report_json = merge_with_existing_report(report_json, rep_dir / "report.json")
    (rep_dir / "report.json").write_text(
        json.dumps(report_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (theme_dir / "CY24SU06.json").write_text(
        json.dumps(BASE_THEME_JSON, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Copy any imported .pbiviz custom visuals into Report/CustomVisuals/<guid>/
    cv_src_dir = root / "custom_visuals"
    if cv_src_dir.exists() and report_json.get("publicCustomVisuals"):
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

    # 3. Also package a standalone .pbit (Power BI Template ZIP package)
    pbit_path = out_dir / f"{proj_name}.pbit"
    with zipfile.ZipFile(pbit_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML.encode("utf-8"))
        zf.writestr("Version", "1.28".encode("utf-16-le"))
        zf.writestr("DataModelSchema", json.dumps(model_bim, ensure_ascii=False).encode("utf-16-le"))
        zf.writestr("Report/Layout", json.dumps(report_json, ensure_ascii=False).encode("utf-16-le"))
        zf.writestr("Report/StaticResources/SharedResources/BaseThemes/CY24SU06.json", json.dumps(BASE_THEME_JSON).encode("utf-8"))
        zf.writestr("Settings", json.dumps({"Version": 4, "ReportSettings": {}}).encode("utf-16-le"))
        zf.writestr("Metadata", json.dumps({"Version": 5, "AutoCreatedRelationships": [], "CreatedFrom": "Cloud", "CreatedFromRelease": "2024.11"}).encode("utf-16-le"))

    n_pages = len(report_json["sections"])
    n_visuals = sum(len(s["visualContainers"]) for s in report_json["sections"])
    n_tables = len(model_bim["model"]["tables"])
    n_measures = sum(len(t.get("measures", [])) for t in model_bim["model"]["tables"])
    n_rels = len(model_bim["model"]["relationships"])

    summary = {
        "pbip_path": str(pbip_file),
        "pbit_path": str(pbit_path),
        "model_bim_path": str(sm_dir / "model.bim"),
        "report_json_path": str(rep_dir / "report.json"),
        "pages_count": n_pages,
        "visuals_count": n_visuals,
        "tables_count": n_tables,
        "dax_measures_count": n_measures,
        "relationships_count": n_rels,
    }
    print(
        f"[Phase 6] Generated Power BI Project (.pbip) & Template (.pbit): "
        f"{n_pages} pages, {n_visuals} visuals/slicers/cards, {n_tables} tables, {n_measures} DAX measures, {n_rels} Star Schema relationships."
    )
    return summary


if __name__ == "__main__":
    from src.parser.spec_parser import SpecParser
    root = Path(__file__).resolve().parents[2]
    bp = SpecParser(str(root)).load_blueprint()
    generate_pbi_artifacts(str(root), bp)
