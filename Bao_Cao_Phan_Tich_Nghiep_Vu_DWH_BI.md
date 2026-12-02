# BÁO CÁO PHÂN TÍCH NGHIỆP VỤ, THIẾT KẾ KHO DỮ LIỆU (DWH) & HỆ THỐNG BI PHÂN TÍCH HIỆU SUẤT KHAI THÁC CHUYẾN BAY

> **Dự án:** Hệ thống Data Warehouse & Business Intelligence Phân tích Hiệu suất Khai thác Chuyến bay Thương mại (`FlightDWH_Dashboard`)  
> **Phạm vi dữ liệu:** `01/07/2025 – 31/12/2025` (3.554.943 chuyến bay, 14 hãng hàng không, 351 sân bay, 6.695 tuyến bay)  
> **Mô hình dữ liệu:** Star Schema 11 bảng (2 Fact, 9 DIM), 77 DAX Measures, 13 Calculated Columns, 6 Dashboard (39 biểu đồ tương tác)

---

## PHẦN 1: TỔNG QUAN ĐỀ TÀI, MỤC TIÊU, PHẠM VI & CÔNG NGHỆ

### 1.1. Chốt đề tài và bối cảnh nghiệp vụ

* **Tên đề tài:** *Xây dựng Kho dữ liệu (Data Warehouse) và Hệ thống Báo cáo Quản trị (BI) Phân tích Hiệu suất Khai thác, Điểm nghẽn Chậm trễ và Rủi ro Gián đoạn Chuyến bay Thương mại.*
* **Đơn vị / Lĩnh vực ứng dụng:** Ngành Hàng không thương mại nội địa (dữ liệu chuẩn hóa theo hệ thống báo cáo hiệu suất đúng giờ của Cục Thống kê Giao thông Hoa Kỳ — *Bureau of Transportation Statistics / DOT*).
* **Vấn đề thực tế cần giải quyết:**
  * Hoạt động khai thác hàng không diễn ra với mật độ rất cao (3.554.943 chuyến bay chỉ trong 6 tháng cuối năm 2025 trên 351 sân bay và 6.695 tuyến bay), tạo ra khối lượng dữ liệu khổng lồ và phân mảnh giữa dữ liệu lịch bay, thời gian thực tế, lăn bánh mặt đất (`TaxiOut`/`TaxiIn`), nguyên nhân trễ và lý do hủy chuyến.
  * Tỷ lệ trễ hạ cánh (`Arrival Del15 Rate`) dao động khoảng `22%–23%`, kèm theo tỷ lệ hủy chuyến (~`1.44%`) và chuyển hướng (~`0.29%`) gây thiệt hại lớn về chi phí nhiên liệu, xoay vòng tàu bay, bồi thường hành khách và uy tín thương hiệu.
  * Các báo cáo rời rạc dạng bảng CSV/Excel không thể trả lời nhanh các câu hỏi đa chiều như: *Khung giờ nào và ngưỡng lưu lượng bao nhiêu chuyến/giờ thì sân bay bắt đầu tắc nghẽn Taxi-Out? Hãng nào bị trễ do lỗi nội bộ vs dây chuyền tàu bay đến muộn? Hành lang vùng nào đang quá tải? Khi độ trễ vượt ngưỡng bao nhiêu phút thì hãng bắt đầu hủy chuyến hàng loạt?*
* **Các đối tượng liên quan (Stakeholders):**
  1. **Ban Giám đốc Điều hành (Executive Management):** Cần cái nhìn tổng quan về sản lượng, tỷ lệ hoàn thành (`Completion Factor`), đúng giờ (`OTP`), rủi ro hủy/chuyển hướng theo thời gian.
  2. **Trung tâm Điều hành Khai thác (OCC – Operations Control Center):** Cần giám sát áp lực lưu lượng theo giờ tại sân bay, độ trễ theo điều kiện thời tiết, và ngưỡng cảnh báo hủy/chuyển hướng.
  3. **Bộ phận Kế hoạch Lịch bay & Mạng lưới (Network & Scheduling):** Cần tối ưu thời gian dự phòng (`Block Time / AirTime`), so sánh các nhóm cự ly, và nhận diện tuyến bay trọng điểm bị tắc nghẽn.
  4. **Bộ phận Quản trị Chất lượng & Đối sánh Hãng (Airline Performance & QA):** Cần đánh giá năng lực theo 3 nhóm mô hình hãng (`Mainline`, `Low-cost`, `Regional`), truy vết nguyên nhân trễ gốc (`Carrier`, `Late Aircraft`, `NAS`, `Weather`, `Security`) và lý do hủy chuyến.
* **Lý do cần hệ thống DWH & BI:** Chuẩn hóa dữ liệu đa nguồn về một nguồn sự thật duy nhất (*Single Source of Truth*), tách biệt lớp lưu trữ phân tích (Star Schema) khỏi dữ liệu thô, tính toán nhất quán các chỉ số chuẩn hàng không (DAX), và cung cấp khả năng lọc chéo/khoan sâu (*slice & dice, drill-down*) tức thời cho các cấp quản trị.

---

### 1.2. Xác định mục tiêu nghiên cứu và sản phẩm

#### Mục tiêu nghiên cứu
1. Mô phỏng trọn vẹn vòng đời xây dựng hệ thống **Data Warehouse & Business Intelligence** từ khảo sát dữ liệu thô, phân tích nghiệp vụ, thiết kế mô hình đa chiều (*Kimball Star Schema*), triển khai ETL đến trực quan hóa báo cáo ra quyết định.
2. Chuẩn hóa bộ chỉ số đo lường hiệu suất khai thác hàng không (*OTP, Completion Factor, Delay Recovery, Block Time Variance, AirTime Variance, Primary Delay Cause Share, Disrupted Flights*) không gây sai lệch logic hay đếm trùng.
3. Xây dựng hệ thống 6 Dashboard liên kết chặt chẽ từ tầng **Tổng quan (Executive)** → **Sân bay (Airport)** → **Hãng bay (Airline)** → **Mạng lưới (Network)** → **Điểm trễ (Delay Deep-Dive)** → **Hủy & Chuyển hướng (Disruption)**, đảm bảo mỗi biểu đồ trả lời một câu hỏi nghiệp vụ riêng biệt, không trùng lặp thông tin.

#### Danh mục sản phẩm đầu ra
| STT | Sản phẩm đầu ra | Mô tả cụ thể đã hoàn thiện |
|---|---|---|
| 1 | **Tài liệu Kiến trúc & Phân tích Nghiệp vụ** | Đặc tả quy trình nghiệp vụ, cây nghiệp vụ, Business Model Canvas, cây yêu cầu phân tích, từ điển KPI & thiết kế chi tiết 6 Dashboard. |
| 2 | **Dữ liệu đã xử lý & CSDL Data Warehouse** | CSDL SQL Server `FlightDWH` (schema `mart_perf`) đã làm sạch, chuẩn hóa kiểu dữ liệu, xử lý null/cờ hợp lệ (`IsDepOTPEligible`, `IsArrOTPEligible`, `DQIssueCount`) và tạo khóa thay thế (*Surrogate Keys*). |
| 3 | **Mô hình Dữ liệu Đa chiều (Semantic Model)** | Dự án Power BI `.pbip` (định dạng TMDL) gồm **11 bảng** (2 Fact: `fact_flight`, `fact_delay_cause`; 9 DIM), **13 quan hệ 1:\***, **77 DAX Measures** và **12 Calculated Columns**. |
| 4 | **Hệ thống 6 Dashboard Power BI tương tác** | File `FlightDWH_Dashboard.pbip` gồm **6 trang báo cáo**, **36 thẻ KPI**, **31 bộ lọc Slicer** đồng bộ và **39 biểu đồ** đa dạng (Combo, Stacked Area, Ribbon, Sankey, Treemap, Matrix Heatmap, Scatter, Decomposition Tree, Donut, Bar, Line). |

---

### 1.3. Xác định phạm vi và câu hỏi phân tích

#### Phạm vi nghiên cứu (Scope)
* **Quy trình khoanh vùng:** Chu trình vận hành khai thác chuyến bay từ lúc **lập lịch bay (`CRS`)** → **chuẩn bị & lăn bánh ra (`TaxiOut`)** → **cất cánh (`DepDelay`)** → **bay trên không (`AirTime`)** → **hạ cánh & lăn bánh vào (`TaxiIn`, `ArrDelay`)** → **xử lý sự cố (`Cancelled`, `Diverted`, `DelayCause`)**.
* **Khoảng thời gian:** 6 tháng cuối năm 2025 (`01/07/2025 – 31/12/2025`), bao trùm cả mùa cao điểm bão hè (Tháng 7–8), mùa thấp điểm thu (Tháng 9–10) và mùa cao điểm lễ/tuyết đông (Tháng 11–12: Thanksgiving, Christmas).
* **Đối tượng phân tích:** **3.554.943 chuyến bay** nội địa, **14 hãng hàng không** (3 nhóm `Mainline`, `Low-cost`, `Regional`), **351 sân bay** (theo Vùng/Bang), **6.695 tuyến bay**, **5 nguyên nhân trễ** (`Carrier`, `Late Aircraft`, `NAS`, `Weather`, `Security`) và **4 lý do hủy** (`Thời tiết`, `Hãng bay`, `Hệ thống không lưu`, `An ninh`).
* **Giới hạn ngoài phạm vi (Out-of-Scope — tránh ôm đồm):** Không phân tích doanh thu/giá vé, tải trọng hành khách/hàng hóa (Load Factor), định danh khách hàng cá nhân (CRM/RFM), chi phí nhiên liệu hay nhật ký bảo dưỡng kỹ thuật tàu bay.

#### Bộ câu hỏi kinh doanh trọng tâm (phân rã chi tiết theo từng Dashboard & nhóm vấn đề)

1. **Dashboard 1 (`EX-01`) — Tổng quan Hoạt động Chuyến bay (Executive Overview):**
   * **Quy mô khai thác:** Tổng sản lượng chuyến bay theo lịch (`3.554.943` chuyến) và tổng cự ly bay toàn mạng phân bổ theo từng tháng như thế nào? Tháng nào là cao điểm, tháng nào thấp điểm?
   * **Khai thác & Hoàn thành:** Tỷ lệ hoàn thành lịch bay (`Completion Factor`), số chuyến thực hiện vs số chuyến bị hủy và tỷ lệ hạ cánh đúng giờ (`Arrival OTP`) biến động đồng thời theo tháng ra sao?
   * **Cơ cấu thời gian & Hiệu suất bay:** Trong một chuyến bay, thời gian mặt đất (`TaxiOut`, `TaxiIn`) so với thời gian bay trên không (`AirTime`) chiếm tỷ trọng bao nhiêu ở từng nhóm cự ly? Thời gian bay thực tế đang nhanh hơn hay chậm hơn kế hoạch (`AirTime Variance`)?
   * **Chất lượng đúng giờ & Phân bố độ trễ:** Phân bố chuyến bay trên 5 mức độ trễ (`<0`, `0–14`, `15–45`, `46–120`, `>120` phút) ra sao? Tỷ lệ đúng giờ suy giảm mạnh nhất vào **thứ nào trong tuần** và **khung giờ nào trong ngày** (`Sáng sớm → Tối`)? Độ trễ khởi hành kéo theo độ trễ hạ cánh ở cấp từng ngày theo quy luật nào?
   * **Rủi ro gián đoạn (Chuyển hướng):** Số lượng và tỷ lệ chuyến bay phải chuyển hướng (`Diversion Rate`) tăng đột biến vào những tháng nào trong 6 tháng cuối năm?

2. **Dashboard 2 (`AP-02`) — Hiệu suất Khai thác Sân bay (Airport Operations):**
   * **Quy mô & Tập trung hóa (Phân hạng ABC):** Lưu lượng chuyến bay trên 351 sân bay (thuộc 52 bang/vùng lãnh thổ) tập trung theo quy luật 80/20 như thế nào? Top 15 sân bay đông nhất biến động sản lượng qua 6 tháng ra sao?
   * **Chất lượng đúng giờ tại sân bay:** Sân bay nào đạt `Departure OTP` / `Arrival OTP` cao nhất và thấp nhất? Có độ lệch đáng kể giữa đúng giờ cất cánh và đúng giờ hạ cánh không?
   * **Áp lực lưu lượng giờ & Tắc nghẽn đường lăn (Bin 10):** Khi số chuyến cùng cất cánh trong 1 giờ tăng theo từng nấc `+10 chuyến/giờ` (`1–10`, `11–20`, ..., `81+`), thời gian lăn bánh trung vị (`Median of AvgTaxiOut`) tại Top 5 Mega-hub tăng dốc ra sao và từ ngưỡng nào bắt đầu tắc nghẽn?
   * **Tác động thời tiết & Cân bằng đầu ra/đầu vào:** Trong cùng khung giờ, thời tiết xấu nhẹ và bão nặng làm tăng `Avg TaxiOut` thêm bao nhiêu phút so với trời tốt? Chênh lệch giữa thời gian lăn bánh rời cổng (`TaxiOut`) và vào cổng (`TaxiIn`) tại các sân bay lớn như thế nào?

3. **Dashboard 3 (`AL-03`) — Đánh giá Năng lực Hãng Hàng không (Airline Performance):**
   * **Cấu trúc thị phần:** 14 hãng hàng không được phân chia vào 3 mô hình kinh doanh (`Mainline`, `Low-cost`, `Regional`) với tỷ trọng sản lượng ra sao?
   * **Năng lực đúng giờ & Phân hóa nội bộ:** Trong từng nhóm mô hình, Top 3 hãng đúng giờ nhất là ai và chênh lệch bao nhiêu điểm `%` so với nhóm còn lại (`Others`)?
   * **Tính ổn định theo thời gian:** Phong độ `Arrival OTP (%)` của từng hãng có duy trì ổn định suốt 6 tháng hay sụt giảm mạnh vào các tháng cao điểm bão/lễ?
   * **Đặc thù đội bay (Tốc độ & Cự ly):** Tốc độ bay trung bình (`Avg Air Speed`) khác nhau thế nào giữa các hãng khi đặt cạnh cự ly bay trung bình (`Avg Distance`)?
   * **Kiểm soát rủi ro nội bộ:** Hãng nào có tỷ lệ hủy do **lỗi chủ quan của hãng** (`Carrier Cancellation Rate`) cao bất thường so với tổng tỷ lệ hủy? Hãng nào chịu tỷ lệ & số lượng chuyển hướng cao nhất?

4. **Dashboard 4 (`NW-04`) — Phân tích Mạng lưới Tuyến bay (Network Analysis):**
   * **Tuyến bay trục chính:** Top 5 tuyến bay có hướng (`RouteDirected`) đông nhất là những tuyến nào và thứ hạng giữa chúng thay đổi ra sao qua 6 tháng?
   * **Dòng chảy liên vùng:** Lưu lượng chuyến bay giữa 4 vùng địa lý Hoa Kỳ (`OriginRegion → DestRegion`) tập trung mạnh nhất ở hành lang nội vùng hay liên vùng nào?
   * **Chất lượng theo hành lang vùng:** Cặp vùng đi–đến nào có tỷ lệ đúng giờ `Arrival OTP` tốt nhất và cặp vùng nào nghẽn nhất?
   * **Cấu trúc cự ly & Rủi ro tuyến:** 6.695 tuyến bay phân bổ sản lượng và tỷ lệ trễ (`Arrival Del15 Rate`) khác nhau ra sao giữa chặng ngắn/trung/dài? Top 5 tuyến bay chịu nhiều gián đoạn (`Hủy + Chuyển hướng`) nhất bùng phát vào tháng nào?

5. **Dashboard 5 (`DL-05`) — Phân tích Chuyên sâu Điểm trễ (Delay Deep-Dive):**
   * **Ưu tiên Pareto theo tổng phút trễ:** Trong 5 nguyên nhân chậm chuyến, 2 nguyên nhân nào cộng gộp chiếm >70% tổng số phút trễ toàn hệ thống?
   * **Cơ cấu nguyên nhân chính theo thời gian:** Khi gán đúng **1 nguyên nhân chính** (`IsPrimaryCause`) cho mỗi chuyến trễ, tỷ trọng 5 nguyên nhân dịch chuyển theo mùa như thế nào?
   * **Ma trận Tần suất × Mức độ nghiêm trọng:** Nguyên nhân nào vừa xảy ra nhiều vừa gây trễ nặng (ưu tiên #1), nguyên nhân nào hiếm gặp nhưng cực nặng (đột biến)?
   * **Phân phối lệch phải & Khả năng bù giờ:** Độ chênh lệch giữa `Mean`, `Median` và `P95` độ trễ của từng hãng lớn đến mức nào? Điểm trễ nằm ở khâu khởi hành hay hạ cánh và khả năng bù giờ (`Delay Recovery`) giữa các vùng ra sao?
   * **Đào sâu từng nguyên nhân gốc:** Hãng nào bị `Carrier` & `Late Aircraft` nặng nhất? Sân bay đích nào là nút cổ chai `NAS` theo từng tháng? Trễ do `Weather` bùng phát ở vùng nào và tháng nào?

6. **Dashboard 6 (`DS-06`) — Dữ liệu Hủy chuyến và Chuyển hướng (Disruption & Resilience):**
   * **Cơ cấu & Xu hướng lý do hủy:** 4 lý do hủy (`Thời tiết`, `Hãng bay`, `Hệ thống không lưu`, `An ninh`) chiếm tỷ trọng bao nhiêu và biến động theo từng tháng như thế nào?
   * **Thời điểm nhạy cảm hủy chuyến:** Tỷ lệ hủy chuyến có bị dồn vào khung giờ tối muộn và tăng vọt vào **Ngày lễ / Cuối tuần** so với ngày thường không?
   * **Ngưỡng khủng hoảng cấp ngày:** Khi độ trễ trung bình toàn mạng vượt ngưỡng bao nhiêu phút/ngày thì cả tỷ lệ hủy lẫn số chuyến chuyển hướng cùng bùng nổ ("Black Swan Days")?
   * **Điểm nóng chuyển hướng & Truy vết gốc rễ:** Top 10 sân bay đích nào buộc máy bay phải chuyển hướng nhiều nhất? Làm sao khoan nhanh từ 1 lý do hủy xuống đúng Vùng → Nhóm hãng → Hãng → Sân bay chịu trách nhiệm lớn nhất?

---

### 1.4. Phương pháp và công nghệ dự kiến

#### Phương pháp thực hiện
1. **Khảo sát & Khám phá dữ liệu (EDA):** Sử dụng Python (`pandas`, `numpy`) đọc dữ liệu theo lô (*chunking 200.000 dòng/lô*) trên tệp `merged_flights.csv` để thống kê phân phối, phát hiện ngoại lệ và xác định độ rộng nhóm tối ưu (*chứng minh thực nghiệm Bin width = 10 chuyến/giờ, gom đuôi `81+` phù hợp thay cho Bin 100 vì 99.99% khung giờ ≤ 100 chuyến*).
2. **Thiết kế Kho dữ liệu theo phương pháp luận Kimball (Bottom-Up Star Schema):** Xác định quy trình nghiệp vụ → chọn mức chi tiết (*Grain*: 1 dòng = 1 chuyến bay ở `fact_flight`; 1 dòng = 1 chuyến bay × 1 nguyên nhân trễ ở `fact_delay_cause`) → thiết kế 9 bảng chiều (`dim_*`) dùng chung (*Conformed Dimensions*).
3. **Thiết kế BI hướng câu hỏi kinh doanh:** Xây dựng từ điển KPI & DAX chuẩn hóa trước, ánh xạ từng câu hỏi sang đúng loại biểu đồ (tránh lặp nội dung giữa 6 trang), kiểm thử đối soát số liệu và tinh chỉnh trải nghiệm tương tác.

#### Kiến trúc công nghệ sử dụng
| Tầng kiến trúc | Công nghệ / Công cụ | Vai trò cụ thể trong dự án |
|---|---|---|
| **Nguồn dữ liệu (Source)** | CSV (`merged_flights.csv` — dữ liệu BTS/DOT) | Dữ liệu giao dịch chuyến bay thô (3.554.943 bản ghi, 6 tháng cuối 2025). |
| **Khám phá & Thống kê (EDA)** | Python 3.14 (`pandas`, `numpy`) | Kiểm định chất lượng dữ liệu, thống kê phân vị (P25, Median, P75, P90, P95), tối ưu chia nhóm Bin 10. |
| **Lưu trữ DWH (DBMS)** | **Microsoft SQL Server** (`localhost\FlightDWH`, schema `mart_perf`) | Lưu trữ tập trung 2 bảng Fact và 9 bảng Dimension đã làm sạch và đánh chỉ mục khóa. |
| **ETL / Nạp dữ liệu** | SQL ETL + **Power Query (M)** (Import Mode) | Biến đổi, chuẩn hóa kiểu dữ liệu, xây dựng bảng chiều và nạp vào Semantic Model Power BI (`cache.abf`). |
| **Mô hình hóa & Trực quan hóa (BI)** | **Power BI Desktop** (`.pbip` / TMDL) + **AutoPBI Studio** | Định nghĩa 77 DAX Measures, 13 Calculated Columns, cài đặt Custom Visual chính chủ Microsoft (`Sankey Chart v3.4.5.0`) và xây dựng 6 Dashboard tương tác. |

---

## PHẦN 2: PHÂN TÍCH NGHIỆP VỤ & YÊU CẦU PHÂN TÍCH BI

### 2.1. Mô tả và vẽ quy trình nghiệp vụ

#### Sơ đồ quy trình khai thác chuyến bay và phát sinh dữ liệu
```mermaid
flowchart LR
    B1["1. Lập lịch bay\n(Network & Scheduling)"] --> B2["2. Khai thác mặt đất\n& Lăn bánh ra (TaxiOut)"]
    B2 --> B3{"Chuyến bay\ncó bị Hủy?"}
    B3 -- "Có (IsCancelled = TRUE)" --> E1["6A. Ghi nhận Hủy chuyến\n(dim_cancellation)"]
    B3 -- "Không" --> B4["3. Cất cánh\n(ActualDep & DepDelay)"]
    B4 --> B5["4. Bay hành trình\n(AirTime & Distance)"]
    B5 --> B6{"Có bị\nChuyển hướng?"}
    B6 -- "Có (IsDiverted = TRUE)" --> E2["6B. Ghi nhận Chuyển hướng\n(Diverted Flag)"]
    B6 -- "Không" --> B7["5. Hạ cánh & Lăn bánh vào\n(TaxiIn & ArrDelay)"]
    B7 --> B8{"Trễ hạ cánh\n>= 15 phút?"}
    B8 -- "Có (ArrDel15 = TRUE)" --> E3["6C. Phân bổ Nguyên nhân trễ\n(fact_delay_cause)"]
    B8 -- "Không (Đúng giờ OTP)" --> END["Hoàn thành đúng giờ\n(Arrival OTP = TRUE)"]
```

#### Bảng mô tả chi tiết các bước quy trình nghiệp vụ
| Bước | Tên bước nghiệp vụ | Tác nhân chính | Hệ thống ghi nhận | Đầu vào | Đầu ra & Dữ liệu phát sinh trong DWH |
|---|---|---|---|---|---|
| **B1** | Lập lịch bay & phân bổ tàu bay | Bộ phận Kế hoạch Lịch bay (Scheduling) | Hệ thống Lập lịch (SSIM / Flight Schedule) | Mạng lưới tuyến, đội bay, khung giờ | `FlightNumber`, `DateKey`, `AirlineKey`, `OriginAirportKey`, `DestAirportKey`, `DepTimeKey`, `ScheduledDepDateTime`, `CRSElapsedTime`, `Distance`, `DistanceGroupKey`. |
| **B2** | Chuẩn bị mặt đất & Lăn bánh ra cổng | Khai thác mặt đất, Kiểm soát không lưu (ATC) | Hệ thống Điều hành sân bay (AODB / ACARS) | Lịch khởi hành, tình trạng cửa ra tàu bay & đường băng | `TaxiOut`, `ActualDepDateTime`. |
| **B3** | Cất cánh / Hoặc quyết định Hủy chuyến | Trung tâm OCC, Hãng bay, ATC | Hệ thống Điều hành bay (OCC) | Thời tiết, kỹ thuật tàu bay, lệnh không lưu | `DepDelay`, `DepDelayMinutes`, `DepDel15`, `IsDepOTPEligible`; nếu hủy: `IsCancelled = TRUE`, `CancellationKey`. |
| **B4** | Bay hành trình trên không | Tổ bay, Kiểm soát không lưu vùng (FAA) | Radar / ACARS | Đường bay, điều kiện gió/không lưu | `AirTime`, `ActualElapsedTime`, tốc độ bay thực tế (`Distance / AirTime`). |
| **B5** | Hạ cánh & Lăn bánh vào cổng / Hoặc Chuyển hướng | Tổ bay, ATC sân bay đích, OCC | AODB sân bay đích | Năng lực đường băng đích, thời tiết đích | `TaxiIn`, `ArrDelay`, `ArrDelayMinutes`, `ArrDel15`, `IsArrOTPEligible`, `DelayBucketKey`; nếu chuyển hướng: `IsDiverted = TRUE`. |
| **B6** | Tổng hợp nguyên nhân chậm trễ (khi `ArrDel15 = TRUE`) | Bộ phận Báo cáo DOT / QA Hãng bay | Hệ thống Báo cáo Nguyên nhân Trễ | Nhật ký khai thác toàn chặng | Bản ghi chi tiết trong `fact_delay_cause`: `DelayCauseKey` (`Carrier`, `Late Aircraft`, `NAS`, `Weather`, `Security`), `DelayMinutes`. |

---

### 2.2. Đánh dấu các điểm cần phân tích trên quy trình

```mermaid
flowchart TD
    S1["B1: Lập lịch & Mạng lưới\n[Điểm phân tích P4: NW-04]"] --> S2["B2: Lăn bánh ra (TaxiOut)\n[Điểm phân tích P2: AP-02]"]
    S2 --> S3["B3: Cất cánh / Hủy chuyến\n[P1: EX-01 | P2: AP-02 | P6: DS-06]"]
    S3 --> S4["B4: Bay trên không (AirTime)\n[P1: EX-01 | P3: AL-03 | P4: NW-04]"]
    S4 --> S5["B5: Hạ cánh / Chuyển hướng\n[P1: EX-01 | P3: AL-03 | P6: DS-06]"]
    S5 --> S6["B6: Nguyên nhân Chậm trễ\n[Điểm phân tích P5: DL-05]"]
```

#### Bảng liên kết Điểm phân tích ↔ Câu hỏi ↔ KPI ↔ Dashboard
| Điểm | Bước trên quy trình | Câu hỏi nghiệp vụ cần trả lời | KPI / Chỉ số chính | Dashboard & Biểu đồ tương ứng |
|---|---|---|---|---|
| **P1** | Toàn chặng (B1 → B5) | Tổng sản lượng, tỷ lệ hoàn thành, cơ cấu thời gian và tương quan trễ đi–đến ra sao? | `Total Flights`, `Completion Factor (%)`, `Arrival OTP (%)`, `Avg TaxiOut/AirTime/TaxiIn` | **EX-01** (`EX01-01` → `EX01-06`) |
| **P2** | B2 – B3 (Mặt đất sân bay) | Áp lực lưu lượng giờ (`Bin 10`) và thời tiết làm tăng `TaxiOut` như thế nào tại các sân bay? | `Avg TaxiOut`, `Median of AvgTaxiOut`, `Avg TaxiIn`, `Departure OTP (%)` | **AP-02** (`AP02-01` → `AP02-05`) |
| **P3** | B3 – B5 (Năng lực Hãng) | 3 nhóm hãng (`Mainline/Low-cost/Regional`) khác biệt thế nào về OTP, tốc độ, hủy & chuyển hướng? | `Arrival OTP (%)`, `Avg Air Speed (mph)`, `Carrier Cancellation Rate (%)`, `Diversion Rate (%)` | **AL-03** (`AL03-01` → `AL03-06`) |
| **P4** | B1 & B4 (Mạng lưới & Cự ly) | Tuyến bay nào đông nhất, luồng liên vùng nào nghẽn, và cự ly ảnh hưởng gì đến độ trễ? | `Total Routes`, `Total Flights`, `Arrival OTP (%)`, `Arrival Del15 Rate (%)`, `Disrupted Flights` | **NW-04** (`NW04-01` → `NW04-05`) |
| **P5** | B6 (Phân bổ Nguyên nhân trễ) | Nguyên nhân chính nào gây trễ nhiều nhất và nặng nhất? Khác biệt giữa Carrier, Late Aircraft, NAS, Weather? | `Primary Cause Flights`, `Primary Cause Share (%)`, `Carrier/Late Aircraft/NAS/Weather Delay Minutes`, `Avg Delay Mins per Affected Flight` | **DL-05** (`DL05-01` → `DL05-06`) |
| **P6** | B3 & B5 (Ngoại lệ Hủy & Chuyển hướng) | Tại sao chuyến bị hủy? Khi nào xảy ra khủng hoảng hủy/chuyển hướng và sân bay đích nào chịu ảnh hưởng nặng? | `Cancelled Flights`, `Cancellation Rate (%)`, `Diverted Flights`, `Diversion Rate (%)`, `Carrier Cancellation Share (%)` | **DS-06** (`DS06-01` → `DS06-06`) |

---

### 2.3. Xây dựng cây nghiệp vụ và mô hình kinh doanh

#### Cây nghiệp vụ Khai thác Vận tải Hàng không
```mermaid
flowchart TD
    ROOT["QUẢN TRỊ HIỆU SUẤT KHAI THÁC CHUYẾN BAY"] --> M1["1. Quản trị Sản lượng\n& Mạng lưới Bay"]
    ROOT --> M2["2. Quản trị Chất lượng\nĐúng giờ (OTP)"]
    ROOT --> M3["3. Quản trị Hạ tầng\nSân bay & Mặt đất"]
    ROOT --> M4["4. Quản trị Rủi ro\nChậm trễ & Gián đoạn"]

    M1 --> M1a["Quy mô chuyến bay\n& Tỷ lệ hoàn thành"]
    M1 --> M1b["Cơ cấu 3 nhóm Hãng\n(Mainline/Low-cost/Regional)"]
    M1 --> M1c["Mạng lưới Tuyến,\nHành lang Vùng & Cự ly"]

    M2 --> M2a["Đúng giờ Khởi hành\n(Departure OTP)"]
    M2 --> M2b["Đúng giờ Hạ cánh\n(Arrival OTP)"]
    M2 --> M2c["Hiệu suất Thời gian bay\n(AirTime & Delay Recovery)"]

    M3 --> M3a["Áp lực lưu lượng\ncất cánh theo giờ"]
    M3 --> M3b["Thời gian lăn bánh\n(TaxiOut & TaxiIn)"]
    M3 --> M3c["Tắc nghẽn không lưu\n(NAS) tại sân bay đích"]

    M4 --> M4a["5 Nguyên nhân trễ chính\n(Primary Delay Cause)"]
    M4 --> M4b["Hủy chuyến theo Lý do\n& Khung giờ/Ngày lễ"]
    M4 --> M4c["Chuyển hướng & Ngưỡng\nkhủng hoảng theo ngày"]
```

#### Mô hình kinh doanh (Business Model Canvas – Vận hành Hãng Hàng không Thương mại)
| Thành phần BMC | Nội dung gắn với bối cảnh dữ liệu khai thác |
|---|---|
| **Đối tác chính (Key Partners)** | Cảng hàng không (`351 sân bay`), Cơ quan Kiểm soát Không lưu (`FAA / NAS`), đơn vị phục vụ mặt đất, nhà cung cấp dịch vụ dự báo thời tiết. |
| **Hoạt động chính (Key Activities)** | Lập lịch mạng bay (`6.695 tuyến`), điều hành mặt đất (`TaxiOut/TaxiIn`), khai thác bay hành trình (`AirTime`), điều phối xử lý chậm/hủy/chuyển hướng (`OCC`). |
| **Nguồn lực chính (Key Resources)** | Đội tàu bay theo phân khúc (`Mainline`, `Low-cost`, `Regional`), slot cất/hạ cánh tại các Hub lớn (`ORD`, `DFW`, `ATL`, `DEN`), hệ thống DWH & BI giám sát thời gian thực. |
| **Giải pháp giá trị (Value Propositions)** | Kết nối mạng lưới rộng khắp với **độ tin cậy đúng giờ cao (`Arrival OTP`)**, tỷ lệ hoàn thành sát `100%` (`Completion Factor`), và tối thiểu hóa gián đoạn cho hành khách. |
| **Quan hệ khách hàng (Customer Relationships)** | Duy trì niềm tin thông qua tỷ lệ đúng giờ ổn định qua các mùa, hạn chế hủy chuyến do lỗi chủ quan của hãng (`Carrier Cancellation`). |
| **Các kênh (Channels)** | Sân bay đi/đến (351 điểm chạm vật lý) và hệ thống thông báo trạng thái chuyến bay. |
| **Phân khúc khai thác (Operational Segments)** | 3 mô hình hãng (`Mainline`, `Low-cost`, `Regional`), 3 nhóm cự ly bay (Ngắn/Trung/Dài), các cụm Hub lớn vs sân bay địa phương. |
| **Cấu trúc chi phí (Cost Structure)** | Chi phí nhiên liệu tăng theo `TaxiOut`/`TaxiIn` và bay vòng chờ; chi phí xoay vòng tàu bay/tổ bay khi trễ dây chuyền (`Late Aircraft`); chi phí đền bù khi hủy/chuyển hướng. |
| **Dòng doanh thu (Revenue Streams)** | *(Ngoài phạm vi dữ liệu đo lường trực tiếp)* — được bảo vệ gián tiếp thông qua nâng cao `Completion Factor (%)` và giảm tỷ lệ mất khách do trễ/hủy. |

---

### 2.4. Thu thập yêu cầu phân tích theo chủ điểm

| Chủ điểm phân tích | Dashboard | Các khía cạnh / Chiều phân tích (Dimensions) cần quan tâm | Câu hỏi cốt lõi cần giải đáp |
|---|---|---|---|
| **1. Tổng quan điều hành chuyến bay** | `EX-01` | Thời gian (`YearMonth`, `FullDate`, `DayOfWeek`, `DayPart`), Nhóm cự ly (`GroupName`), Loại hãng (`CarrierType`), Hãng (`AirlineName`), Sân bay đi (`OriginCode`). | Tổng thể 6 tháng hoạt động ra sao? Tỷ lệ hoàn thành, cấu trúc thời gian bay, hiệu suất `AirTime` thực tế vs dự kiến và xu hướng chuyển hướng thế nào? |
| **2. Hiệu suất khai thác sân bay** | `AP-02` | Sân bay đi (`OriginCode`, `OriginRegion`, `OriginState`), Thời gian (`YearMonth`, `Day`, `DayPart`, `HourLabel`), Mức lưu lượng giờ (`OriginTrafficGroup` Bin 10), Điều kiện thời tiết (`WeatherCondition`). | Sân bay nào đông nhất và đúng giờ tốt nhất? Lưu lượng giờ và thời tiết xấu tác động lên `TaxiOut` mạnh đến đâu? |
| **3. Đánh giá năng lực hãng hàng không** | `AL-03` | Nhóm hãng (`CarrierType`), Hãng (`AirlineCode`, `AirlineName`, `AirlineLabeled`), Thứ hạng OTP trong nhóm (`CarrierOTPRankGroup`), Thời gian (`YearMonth`, `IsWeekend`). | 3 nhóm hãng chiếm thị phần thế nào? Top 3 hãng đúng giờ nhất từng nhóm? Phong độ theo tháng, tốc độ–cự ly, lỗi hủy chủ quan và chuyển hướng của từng hãng? |
| **4. Phân tích mạng lưới tuyến bay** | `NW-04` | Tuyến bay (`RouteDirected`), Hành lang vùng (`OriginRegion` × `DestRegion`), Nhóm cự ly (`GroupName`), Thời gian (`YearMonth`), Hãng bay. | Top 5 tuyến đông nhất thay đổi thứ hạng ra sao? Dòng chảy và OTP liên vùng thế nào? Tuyến nào hay gián đoạn nhất và đặc điểm từng nhóm cự ly? |
| **5. Phân tích chuyên sâu điểm trễ** | `DL-05` | Nguyên nhân trễ (`CauseNameVI`, `CauseGroupVI`, cờ `IsPrimaryCause`), Hãng (`AirlineCode`), Sân bay đích (`DestCode`), Vùng đi (`OriginRegion`), Thời gian (`YearMonth`, `Month`, `DayPart`). | Nguyên nhân trễ chính dịch chuyển thế nào? Trễ nằm ở khâu khởi hành hay hạ cánh? Tần suất vs mức độ nghiêm trọng của cả 5 nguyên nhân? |
| **6. Dữ liệu hủy chuyến & chuyển hướng** | `DS-06` | Lý do hủy (`ReasonNameVI`), Loại ngày (`DayType`, `IsHoliday`), Khung giờ (`DayPart`), Thời gian (`YearMonth`, `FullDate`, `MonthName`), Sân bay đích (`DestCode`), Hãng & Vùng. | Lý do nào gây hủy nhiều nhất? Hủy chuyến có dồn vào cuối ngày/ngày lễ không? Ngưỡng độ trễ nào kích hoạt hủy hàng loạt? Sân bay đích nào hay bị chuyển hướng? |

---

### 2.5. Cây yêu cầu phân tích tổng thể (Mindmap / Analytics Tree)

```mermaid
flowchart LR
    T["HỆ THỐNG BI KHAI THÁC CHUYẾN BAY\n(FlightDWH – 07/2025 đến 12/2025)"]

    T --> C1["Chủ điểm 1: Tổng quan (EX-01)"]
    T --> C2["Chủ điểm 2: Sân bay (AP-02)"]
    T --> C3["Chủ điểm 3: Hãng bay (AL-03)"]
    T --> C4["Chủ điểm 4: Mạng lưới (NW-04)"]
    T --> C5["Chủ điểm 5: Điểm trễ (DL-05)"]
    T --> C6["Chủ điểm 6: Hủy & Chuyển hướng (DS-06)"]

    C1 --> Q1["Sản lượng, Hoàn thành,\nCơ cấu giờ bay & AirTime"]
    Q1 --> K1["KPI: Total Flights, Completion Factor,\nOTP, AirTime Variance, Diversion Rate"]
    K1 --> D1["Chiều: YearMonth, FullDate,\nDayPart, DistanceGroup"]

    C2 --> Q2["Tải sân bay, Tắc nghẽn giờ\n& Ảnh hưởng Thời tiết lên TaxiOut"]
    Q2 --> K2["KPI: Avg TaxiOut/TaxiIn,\nMedian of AvgTaxiOut, Dep/Arr OTP"]
    K2 --> D2["Chiều: OriginCode, OriginTrafficGroup,\nWeatherCondition, DayPart"]

    C3 --> Q3["Thị phần 3 nhóm hãng, Top 3 OTP,\nTốc độ & Lỗi hủy chủ quan"]
    Q3 --> K3["KPI: Arrival OTP, Avg Air Speed,\nCarrier Cancel Rate, Diversion Rate"]
    K3 --> D3["Chiều: CarrierType, AirlineCode,\nCarrierOTPRankGroup, YearMonth"]

    C4 --> Q4["Top tuyến đông/gián đoạn,\nLuồng liên vùng & Nhóm cự ly"]
    Q4 --> K4["KPI: Total Routes, Total Flights,\nDisrupted Flights, Arrival Del15 Rate"]
    K4 --> D4["Chiều: RouteDirected, OriginRegion,\nDestRegion, DistanceGroup"]

    C5 --> Q5["Cơ cấu nguyên nhân chính,\nĐộ nặng 5 nguyên nhân & Điểm nghẽn"]
    Q5 --> K5["KPI: Primary Cause Share, Delay Recovery,\nCarrier/Late/NAS/Weather Mins"]
    K5 --> D5["Chiều: CauseNameVI, AirlineCode,\nDestCode, OriginRegion, YearMonth"]

    C6 --> Q6["Lý do hủy, Hủy dồn cuối ngày,\nNgưỡng khủng hoảng & Đích chuyển hướng"]
    Q6 --> K6["KPI: Cancelled/Diverted Flights,\nCancel/Diversion Rate, Carrier Share"]
    K6 --> D6["Chiều: ReasonNameVI, DayType,\nDayPart, FullDate, DestCode"]
```

---

### 2.6. Cây phân tích chi tiết cho từng Dashboard & Mối quan hệ giữa các Chart

> Phần dưới đây tổng hợp trực tiếp từ cấu hình thực tế của **6 Dashboard (39 biểu đồ)** trong `FlightDWH_Dashboard.pbip`, làm rõ **mục tiêu**, **luồng đọc & liên kết logic giữa các biểu đồ**, **câu hỏi đặt ra**, **câu trả lời / insight rút ra**, và **cách drill-down xuống chi tiết**.

---

#### Dashboard 1 (`EX-01`): Tổng quan Hoạt động Chuyến bay (Executive Overview)
* **Mục tiêu & Liên kết quy trình:** Cung cấp bức tranh toàn cảnh 360° về toàn bộ chu trình khai thác (B1 → B5) cho Ban lãnh đạo trong 6 tháng cuối năm 2025.
* **Bộ lọc Slicer (6):** `Thời gian (FullDate – Between)`, `Cuối tuần (IsWeekend)`, `Loại hãng (CarrierType)`, `Hãng hàng không (AirlineName)`, `Sân bay đi (OriginCode)`, `Khung giờ (DayPart)`.
* **Thẻ KPI (6):** `Total Flights`, `Departure OTP (%)`, `Arrival OTP (%)`, `Cancellation Rate (%)`, `Diversion Rate (%)`, `Total Distance`.

```mermaid
flowchart LR
    EX1["EX01-01: Sản lượng,\nHoàn thành & Arrival OTP"] --> EX3["EX01-03: Heatmap\nDep OTP theo Thứ × Giờ"]
    EX1 --> EX4["EX01-04: Số lượng &\nTỷ lệ chuyển hướng"]
    EX1 --> EX7["EX01-07: Phân bố 5 nhóm\nĐộ trễ (DimDelayBucket)"]
    EX3 --> EX8["EX01-08: Sản lượng &\nArrival OTP theo 4 Khung giờ"]
    EX6["EX01-06: Tỷ trọng\nTaxiOut / AirTime / TaxiIn"] --> EX2["EX01-02: AirTime Dự kiến\nvs Thực tế theo Cự ly"]
    EX3 --> EX5["EX01-05: Tương quan\nDepDelay vs ArrDelay theo Ngày"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`EX01-01`** | **Sản lượng chuyến bay, Tỷ lệ hoàn thành & Arrival OTP** *(Line & Stacked Column)* | X: `YearMonth` · Cột: `Non-Cancelled Flights`, `Cancelled Flights` · Đường: `Completion Factor (%)`, `Arrival OTP (%)` | • **Quy mô:** Mỗi tháng khai thác bao nhiêu chuyến thực hiện và bao nhiêu chuyến hủy?<br>• **Khai thác & Đúng giờ:** Tỷ lệ hoàn thành (`Completion Factor`) và đúng giờ (`Arrival OTP`) biến động đồng thời theo mùa ra sao?<br>• **Nội dung khai thác:** Xu hướng sản lượng 6 tháng kết hợp 2 chỉ số chất lượng cốt lõi trên cùng trục thời gian. | Quy mô ~580K–620K chuyến/tháng (tổng 3.554.943 chuyến), `Completion Factor` đạt 98,56%, `Arrival OTP` đạt 77,29% (cao nhất T9, thấp nhất T7/T11). | Là **biểu đồ neo (Anchor)** mở đầu toàn hệ thống (khớp Hình 8); dẫn sang `EX01-04` (chuyển hướng), `EX01-07` (phân bố trễ) và `DS-06` (hủy chuyến). |
| **`EX01-06`** | **Cơ cấu tỷ trọng thời gian trung bình trong một chuyến bay** *(100% Stacked Bar)* | Y: `dim_distance_group[GroupName]` · X: `Avg TaxiOut`, `Avg AirTime`, `Avg TaxiIn` | • **Cơ cấu thời gian:** Tỷ lệ % thời gian lăn bánh mặt đất (`TaxiOut`, `TaxiIn`) vs thời gian bay trên không (`AirTime`) thay đổi thế nào giữa chặng ngắn, trung và dài?<br>• **Nội dung khai thác:** Phân rã cấu phần tổng thời gian khai thác (`Elapsed Time`) theo nhóm cự ly để xác định khâu chiếm tỷ trọng lớn nhất. | Chặng ngắn tốn tới ~30–40% thời gian cho lăn bánh mặt đất (`TaxiOut + TaxiIn`), trong khi chặng dài `AirTime` chiếm ~85%+. | Giải thích cấu trúc thời gian của chuyến bay, mở đường trực tiếp cho `EX01-02` (so sánh `AirTime` dự kiến vs thực tế) và `AP-02` (tối ưu mặt đất). |
| **`EX01-03`** | **Biểu đồ nhiệt về độ trễ khởi hành theo thời gian** *(Matrix Heatmap)* | Rows: `DayOfWeek` · Cols: `DayPart` · Val: `Departure OTP (%)` | • **Thời điểm nhạy cảm:** Thứ nào trong tuần và khung giờ nào trong ngày có tỷ lệ khởi hành đúng giờ kém nhất?<br>• **Nội dung khai thác:** Ma trận 2 chiều `7 thứ × 4 khung giờ` phát hiện các vùng nóng trễ khởi hành mang tính chu kỳ tuần và ngày. | Dải màu Heatmap chỉ rõ khung giờ **Sáng sớm** có OTP cao nhất, còn khung giờ **Chiều – Tối** (đặc biệt Chủ Nhật/Thứ 6) sụt giảm mạnh do trễ tích tụ. | Xác định **thời điểm nhạy cảm**; bổ trợ trực tiếp bởi `EX01-08` (sản lượng & `Arrival OTP`) và dẫn sang `DL-05`. |
| **`EX01-02`** | **Phân tích thời gian bay và quãng đường bay** *(Line & Clustered Column)* | X: `dim_distance_group[GroupName]` · Cột: `Avg Scheduled AirTime (Est.)`, `Avg AirTime` · Đường: `AirTime Variance (min)` | • **Hiệu suất bay trên không:** Thời gian bay thực tế đang nhanh hơn hay chậm hơn kế hoạch bao nhiêu phút ở từng nhóm cự ly?<br>• **Nội dung khai thác:** Đối chiếu `Scheduled AirTime` vs `Actual AirTime` và đo biên độ bù giờ (`AirTime Variance`) theo độ dài hành trình. | Thấy rõ chặng dài có biên độ bù giờ trên không (`AirTime Variance` âm sâu hơn) tốt hơn hẳn chặng ngắn. | Nối tiếp `EX01-06` và giải thích cơ chế **bù giờ trên không** cho `EX01-05` và `AL03-02`. |
| **`EX01-05`** | **Tương quan độ trễ khởi hành và độ trễ hạ cánh theo ngày** *(Scatter Chart)* | Values: `FullDate` · X: `Avg DepDelay (Signed)` · Y: `Avg ArrDelay (Signed)` | • **Tương quan 2 đầu quy trình:** Độ trễ lúc cất cánh kéo theo độ trễ lúc hạ cánh mạnh cỡ nào ở cấp từng ngày?<br>• **Nội dung khai thác:** Phân tán 184 ngày khai thác để đo mức độ tuyến tính `DepDelay → ArrDelay` và phát hiện các ngày bất thường nằm trên/dưới đường cân bằng. | Các ngày nằm thành dải tương quan thuận rất chặt: ngày nào khởi hành trễ sâu thì hạ cánh cũng trễ theo, nhưng phần lớn nằm dưới đường $y=x$ nhờ bù giờ trên không. | Kết nối 2 đầu quy trình B3→B5; dẫn sang `DS06-04` (khi trễ ngày vượt ngưỡng sẽ bùng nổ hủy chuyến). |
| **`EX01-07`** | **Phân bố chuyến bay theo 5 nhóm độ trễ đến (`DimDelayBucket`)** *(Clustered Column)* | X: `dim_delay_bucket[BucketName]` · Y: `Eligible Arr OTP Flights` · Tooltips: `Delay Bucket Share (%)`, `Avg ArrDelay (Signed)` | • **Phân bố độ trễ:** Tỷ lệ chuyến đến sớm, đúng giờ, trễ nhẹ, trễ nặng và trễ nghiêm trọng phân bổ ra sao?<br>• **Nội dung khai thác:** Khai thác trực tiếp bảng `dim_delay_bucket` (5 nhóm `<0`, `0–14`, `15–45`, `46–120`, `>120` phút) để chứng minh tính lệch phải của dữ liệu. | 60,22% chuyến đến sớm (`<0` phút), 17,07% đúng giờ (`0–14` phút), và 22,71% trễ ≥15 phút có đuôi lệch phải kéo dài (`>120` phút). | Khớp trực tiếp **Hình 3** phân tích EDA; làm tiền đề giải thích phân phối lệch phải ở `DL05-08`. |
| **`EX01-08`** | **Sản lượng chuyến bay & `Arrival OTP (%)` theo 4 khung giờ khởi hành** *(Line & Clustered Column)* | X: `dim_time[DayPart]` · Cột: `Total Flights` · Đường: `Arrival OTP (%)` · Tooltips: `Avg ArrDelayMinutes`, `Departure OTP (%)` | • **Hiệu ứng dây chuyền trong ngày:** Lưu lượng chuyến bay và tỷ lệ hạ cánh đúng giờ thay đổi ngược chiều ra sao từ Sáng sớm đến Buổi tối?<br>• **Nội dung khai thác:** Kết hợp sản lượng (`Total Flights`) và chất lượng (`Arrival OTP`) theo 4 khối giờ `DimTimeBlock`. | Khung giờ Sáng sớm đạt `Arrival OTP` cao nhất (~91,12%), giảm liên tục qua Buổi sáng, Buổi chiều và rơi xuống thấp nhất vào Buổi tối (~68,17%). | Khớp trực tiếp **Hình 9** phân tích EDA; bổ sung chiều sản lượng & `Arrival OTP` cho Heatmap `EX01-03`. |
| **`EX01-04`** | **Tỷ lệ chuyến bay phải chuyển hướng** *(Line & Clustered Column)* | X: `YearMonth` · Cột: `Diverted Flights` · Đường: `Diversion Rate (%)` | • **Rủi ro chuyển hướng:** Số chuyến và tỷ lệ phải hạ cánh sân bay dự bị biến động theo mùa như thế nào?<br>• **Nội dung khai thác:** Theo dõi song song quy mô tuyệt đối (`Diverted Flights`) và tỷ lệ tương đối (`Diversion Rate`) theo tháng. | Tỷ lệ chuyển hướng nhỏ (0,29% tổng thể) nhưng tăng vọt vào các tháng có thời tiết cực đoan (Tháng 7 bão hè, Tháng 12 bão đông). | Hoàn thiện bức tranh gián đoạn bên cạnh `EX01-01` (Hủy chuyến) và dẫn sang `DS06-05` (Top sân bay đích chuyển hướng). |

* **Cách Drill-down:** Từ `EX-01`, lọc theo `CarrierType`/`OriginCode`/`DayPart` hoặc chuyển sang các trang chuyên đề `AP-02` (Sân bay), `AL-03` (Hãng), `NW-04` (Tuyến), `DL-05` (Trễ), `DS-06` (Hủy).

---

#### Dashboard 2 (`AP-02`): Hiệu suất Khai thác Sân bay (Airport Operations)
* **Mục tiêu & Liên kết quy trình:** Phân tích năng lực mặt đất tại 351 sân bay (Bước B2–B3), đo lường tác động của lưu lượng giờ và thời tiết lên thời gian lăn bánh (`TaxiOut`/`TaxiIn`).
* **Bộ lọc Slicer (5):** `Thời gian (FullDate)`, `Khung giờ (DayPart)`, `Vùng (OriginRegion)`, `Bang (OriginState)`, `Sân bay đi (OriginCode)`.
* **Thẻ KPI (6):** `Total Origin Airports` (`351`), `Total Origin States` (`52/53`), `Avg TaxiOut`, `Avg TaxiIn`, `Avg DepDelayMinutes`, `Avg ArrDelayMinutes`.

```mermaid
flowchart LR
    AP6["AP02-06: Phân hạng ABC\n351 Sân bay (80/20)"] --> AP1["AP02-01: Top 15 Sân bay\nLưu lượng theo Tháng"]
    AP1 --> AP2["AP02-02: So sánh\nDep OTP vs Arr OTP"]
    AP1 --> AP3["AP02-03: Tương quan Lưu lượng\nGiờ (Bin 10) vs Median TaxiOut"]
    AP3 --> AP4["AP02-04: Heatmap TaxiOut\ntheo WeatherCondition × DayPart"]
    AP2 --> AP5["AP02-05: So sánh TaxiOut\nvs TaxiIn & Lưu lượng"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`AP02-01`** | **Top 15 sân bay khởi hành theo lưu lượng chuyến bay** *(Line Chart)* | X: `YearMonth` · Y: `Total Flights` · Legend: `OriginCode` | • **Quy mô tải sân bay:** 15 sân bay Hub đông nhất là những cảng nào?<br>• **Biến động mùa:** Lưu lượng từng Hub thay đổi ra sao qua 6 tháng cuối năm?<br>• **Nội dung khai thác:** Xếp hạng & theo dõi xu hướng sản lượng cất cánh của các cảng trọng điểm. | Xác định rõ 4 Mega-hub dẫn đầu (`ATL`, `DFW`, `DEN`, `ORD`) cùng nhóm hub lớn (`CLT`, `LAX`, `LAS`, `PHX`) với biến động mùa rõ rệt. | Xác định đối tượng trọng tâm để đối chiếu chất lượng ở `AP02-02` và phân tích áp lực giờ ở `AP02-03`. |
| **`AP02-02`** | **So sánh tỷ lệ khởi hành và hạ cánh đúng giờ giữa các sân bay** *(Clustered Bar)* | Y: `OriginCode` · X: `Departure OTP (%)`, `Arrival OTP (%)` | • **Chất lượng đúng giờ:** Sân bay nào đạt hiệu suất đúng giờ cao/thấp nhất?<br>• **Độ lệch 2 đầu:** Có sự chênh lệch giữa tỷ lệ cất cánh đúng giờ và hạ cánh đúng giờ tại cùng sân bay không?<br>• **Nội dung khai thác:** Đối sánh song song `Dep OTP` vs `Arr OTP` theo từng mã sân bay. | Phân biệt rõ sân bay vận hành mặt đất tốt với sân bay hay gây trễ dây chuyền cho các chuyến xuất phát từ đó. | Đối chiếu trực tiếp quy mô (`AP02-01`) với chất lượng (`AP02-02`). |
| **`AP02-03`** | **Tương quan lưu lượng chuyến bay cất cánh theo giờ (Bin 10) và thời gian lăn bánh** *(Scatter + Per-Series Trend Line)* | Values: `OriginTrafficGroup` (`1-10`..`81+`) · X: `Origin Traffic Bin (X)` (`5..85`) · Y: `Median of AvgTaxiOut` · Legend: `OriginCode` *(Top 5 Hub)* | • **Áp lực công suất mặt đất:** Khi số chuyến cất cánh trong cùng 1 giờ tăng thêm mỗi +10 chuyến, thời gian lăn bánh trung vị (`Median of AvgTaxiOut`) tăng dốc bao nhiêu phút?<br>• **So sánh độ nhạy giữa các Hub:** Trong Top 5 Mega-hub, sân bay nào "vỡ trận" đường lăn sớm nhất khi tải tăng?<br>• **Nội dung khai thác:** Đường cong tắc nghẽn theo 9 mức tải giờ (`Bin 10`) kèm đường xu hướng riêng từng sân bay (`combineSeries: false`). | Cho thấy đường xu hướng tắc nghẽn đặc thù của từng Mega-hub (`ATL`, `DFW`, `DEN`, `ORD`, `CLT`): lưu lượng vượt 50–60 chuyến/giờ khiến `Median of AvgTaxiOut` tăng rõ rệt, đặc biệt dốc ở các sân bay hạn chế đường băng. | Lý giải **nguyên nhân lưu lượng** gây tăng `TaxiOut`; bổ trợ bởi `AP02-04` (nguyên nhân **thời tiết**). |
| **`AP02-04`** | **Bản đồ nhiệt thời gian lăn bánh theo thời gian và thời tiết** *(Matrix Heatmap)* | Rows: `WeatherCondition` → `Day` · Cols: `DayPart` · Val: `Avg TaxiOut` | • **Tác động thời tiết:** Trong cùng 1 khung giờ, thời tiết xấu nhẹ và bão nặng làm tăng `TaxiOut` bao nhiêu phút so với ngày trời tốt?<br>• **Truy vết cấp ngày:** Ngày cụ thể nào bị kẹt đường lăn nặng nhất?<br>• **Nội dung khai thác:** Soi chéo 3 tầng thời tiết × 4 khung giờ, hỗ trợ mở rộng xuống từng ngày (`Day`). | Đối chiếu trực tiếp 3 tầng `1. Thời tiết tốt` vs `2. Xấu nhẹ` vs `3. Xấu nặng/Bão` theo từng khung giờ; thấy rõ `TaxiOut` tăng vọt khi có bão. | Bổ sung yếu tố **thời tiết** cho `AP02-03`; cho phép bấm dấu `+` mở chi tiết xuống từng ngày (`Day`). |
| **`AP02-05`** | **So sánh thời gian chuẩn bị khởi hành (`TaxiOut`) và hạ cánh (`TaxiIn`)** *(Line & Clustered Column)* | X: `OriginCode` · Cột: `Avg TaxiIn`, `Avg TaxiOut` · Đường: `Total Flights` | • **Cân bằng đầu ra – đầu vào:** Sân bay nào có `TaxiOut` cao bất thường so với `TaxiIn`?<br>• **Liên hệ quy mô:** Độ chênh lệch này có tỷ lệ thuận với tổng sản lượng sân bay không?<br>• **Nội dung khai thác:** Đối chiếu song song năng lực giải tỏa đường băng cất cánh (`TaxiOut`) và năng lực tiếp nhận cổng (`TaxiIn`) theo quy mô sân bay. | `Avg TaxiOut` (~18.7p) cao hơn gấp đôi `Avg TaxiIn` (~8.7p), đặc biệt tại các sân bay đông đúc do xếp hàng chờ đường băng cất cánh. | Khép lại bức tranh mặt đất (cả đầu ra lẫn đầu vào) của từng sân bay. |
| **`AP02-06`** | **Phân hạng ABC 351 Sân bay Khởi hành (Tập trung hóa 80/20)** *(Line & Clustered Column)* | X: `dim_origin_airport[AirportABC]` · Cột: `Total Flights` · Đường: `Total Origin Airports` · Tooltips: `Arrival OTP (%)`, `Avg ArrDelayMinutes` | • **Tập trung hóa hạ tầng:** Bao nhiêu sân bay Nhóm A đang gánh 80% tổng chuyến bay toàn quốc?<br>• **Nội dung khai thác:** Phân tầng 351 sân bay thành 3 nhóm `A / B / C` dựa trên sản lượng tích lũy để định hướng ưu tiên đầu tư điều hành. | Quy luật 80/20 rõ rệt: Nhóm A chỉ gồm ~55 sân bay (15,67%) nhưng gánh tới ~80,24% tổng sản lượng chuyến bay toàn mạng lưới; Nhóm B (~80 sân bay, 14,81%); Nhóm C (~216 sân bay, 4,96%). | Khớp trực tiếp **Hình 5** phân tích EDA; giải thích cơ sở vì sao `AP02-01` & `AP02-03` tập trung vào các Hub Nhóm A. |

> [!NOTE]
> **Giải thích chi tiết cách chia nhóm (Bin 10) & cơ chế tính toán của biểu đồ `AP02-03` (Chart 3 – Dashboard 2):**
> 1. **Bước 1 — Đếm lưu lượng cất cánh trong cùng 1 khung giờ (`OriginHourlyFlightCount`):** Trên bảng `fact_flight`, với mỗi chuyến bay không bị hủy (`IsCancelled = FALSE()`), hệ thống gom theo khóa 3 chiều `(OriginAirportKey, DateKey, DepTimeKey)` dùng `REMOVEFILTERS('fact_flight')` để đếm chính xác tổng số chuyến bay cùng khởi hành tại **cùng sân bay, cùng ngày, cùng khung giờ**.
> 2. **Bước 2 — Chia thành 9 nhóm lưu lượng bước nhảy +10 chuyến/giờ (`OriginTrafficGroup` – Bin 10) & gán tâm điểm trục X (`OriginTrafficBin`):**
>    | Nhóm hiển thị (`OriginTrafficGroup`) | Phạm vi số chuyến / giờ (`c`) | Tâm điểm số trục X (`OriginTrafficBin`) | Lý do thiết kế |
>    |---|---:|---:|---|
>    | `1-10`, `11-20`, `21-30`, `31-40` | $1 \le c \le 40$ | `5`, `15`, `25`, `35` | Mức tải thấp – trung bình (sân bay vừa và giờ thấp điểm) |
>    | `41-50`, `51-60`, `61-70`, `71-80` | $41 \le c \le 80$ | `45`, `55`, `65`, `75` | Mức tải cao – bắt đầu xuất hiện xếp hàng chờ đường băng |
>    | `81+` | $c \ge 81$ | `85` | **Gom đuôi (tail binning):** Do 99,99% khung giờ thực tế $\le 100$ chuyến/giờ, việc gom toàn bộ khung giờ cực đại vào `81+` giúp đủ cỡ mẫu thống kê và tránh điểm nhiễu rời rạc |
> 3. **Bước 3 — Tính trục Y theo phương pháp tổng hợp 2 tầng (`Median of AvgTaxiOut`):**
>    * *Tầng 1 (Khung giờ):* Trong mỗi ô giờ thực tế `(OriginAirportKey, DateKey, DepTimeKey)` có `TaxiOut` hợp lệ, tính `AvgTaxiOut` trung bình của các chuyến cất cánh trong giờ đó.
>    * *Tầng 2 (Nhóm Bin 10):* Lấy **Trung vị (`MEDIANX`)** trên toàn bộ $n$ khung giờ rơi vào cùng 1 Bin của cùng 1 sân bay. **Vì sao dùng Trung vị của Trung bình giờ?** Nếu lấy Trung bình cộng thuần túy, chỉ vài giờ bão tuyết/đóng đường băng (`TaxiOut` 90–120 phút) sẽ kéo vọt cả điểm dữ liệu lên; dùng `MEDIANX` loại bỏ ngoại lệ thời tiết và phơi bày đúng **quy luật tắc nghẽn thuần túy do lưu lượng**.
> 4. **Bước 4 — Lọc Top 5 Mega-hub & Trend line tách chuỗi (`combineSeries = false`):** Biểu đồ lọc tự động **Top 5 sân bay đông nhất** (`TopN = 5` theo `Total Flights`: `ATL`, `DFW`, `DEN`, `ORD`, `CLT`) và bật **đường xu hướng riêng cho từng sân bay** để Ban điều hành so sánh trực tiếp **độ dốc tắc nghẽn** giữa 5 cảng trọng điểm trên cùng 1 hệ trục.

* **Cách Drill-down:** Lọc 1 sân bay cụ thể trên Slicer `Sân bay đi` → mở dấu `+` ở `AP02-04` từ `WeatherCondition` xuống từng ngày `Day` để soi chi tiết từng ngày tắc nghẽn.

---

#### Dashboard 3 (`AL-03`): Đánh giá Năng lực Hãng Hàng không (Airline Performance)
* **Mục tiêu & Liên kết quy trình:** So sánh toàn diện 14 hãng hàng không theo 3 mô hình kinh doanh (`Mainline`, `Low-cost`, `Regional`) trên cả 3 trục: Thị phần & Đúng giờ, Hiệu suất bay, và Rủi ro gián đoạn (B3–B5).
* **Bộ lọc Slicer (4):** `Thời gian (FullDate)`, `Cuối tuần (IsWeekend)`, `Loại hãng (CarrierType)`, `Hãng hàng không (AirlineName)`.
* **Thẻ KPI (6):** `Total Airlines`, `Top 1 OTP Airline`, `Avg ArrDelayMinutes`, `P95 ArrDelayMinutes`, `Carrier Cancellation Share (%)`, `Carrier Delay Share (%)`.

```mermaid
flowchart LR
    AL3["AL03-03: Treemap Thị phần\n3 Nhóm Hãng (Mainline/Low-cost/Regional)"] --> AL1["AL03-01: Top 3 OTP &\nOthers theo từng Nhóm Hãng"]
    AL1 --> AL5["AL03-05: Heatmap Arrival OTP\ntheo Nhóm × Hãng × Tháng"]
    AL3 --> AL2["AL03-02: Tốc độ bay TB\nvs Cự ly bay TB"]
    AL5 --> AL4["AL03-04: Tỷ lệ Hủy do Lỗi Hãng\nvs Tổng Tỷ lệ Hủy"]
    AL4 --> AL6["AL03-06: Tỷ lệ & Số chuyến\nChuyển hướng theo Hãng"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`AL03-03`** | **Cơ cấu thị phần các nhóm hãng hàng không** *(Treemap)* | Group: `CarrierType` · Details: `AirlineCode` · Val: `Total Flights` | • **Cấu trúc thị trường:** 3 nhóm mô hình `Mainline`, `Low-cost`, `Regional` gồm những hãng nào và chiếm tỷ trọng sản lượng bao nhiêu?<br>• **Nội dung khai thác:** Phân cấp 2 tầng thị phần theo diện tích, kèm Tooltip `Arrival OTP`, `Avg Distance`, `Carrier Cancellation Rate`. | Gom gọn thành 3 khối màu lớn (`Mainline`: DL, AA, UA, AS, B6, HA; `Low-cost`: WN, NK, F9, G4; `Regional`: OO, YX, MQ, OH), thấy ngay thị phần từng hãng. | Đóng vai trò **bộ lọc trực quan cấp nhóm** — click 1 khối trên Treemap sẽ lọc đồng bộ cả 5 biểu đồ còn lại. |
| **`AL03-01`** | **So sánh Arrival OTP giữa các nhóm hãng (Top 3 & Others)** *(Clustered Bar + Custom Label)* | Y: `CarrierType` · X: `Arrival OTP (%)` · Legend: `CarrierOTPRankGroup` · Custom Label: `OTP Bar Label` | • **Năng lực đúng giờ nội bộ:** Trong từng nhóm mô hình, Top 3 hãng dẫn đầu về `Arrival OTP` là ai và hơn nhóm còn lại bao nhiêu điểm `%`?<br>• **Nội dung khai thác:** Xếp hạng nội bộ từng nhóm hãng với đường chuẩn `80%`, kèm Tooltip so sánh `Mean / Median / P95`. | Hiện ngay mã hãng & % đúng giờ ở đầu mỗi thanh ngang cùng đường chuẩn `80%`, thấy rõ mức độ phân hóa nội bộ trong từng phân khúc. | Chuyển từ **Quy mô (`AL03-03`)** sang **Chất lượng đúng giờ (`AL03-01`)** theo đúng cấu trúc 3 nhóm. |
| **`AL03-05`** | **Bản đồ nhiệt: Biến động Arrival OTP (%) của các Hãng theo Tháng** *(Matrix Heatmap)* | Rows: `CarrierType` → `AirlineLabeled` (`🔵/🟣/🟠`) · Cols: `YearMonth` · Val: `Arrival OTP` | • **Tính ổn định phong độ:** Hãng nào duy trì tỷ lệ đúng giờ ổn định suốt 6 tháng, hãng nào sụt giảm mạnh theo mùa bão/lễ?<br>• **Nội dung khai thác:** Soi ma trận `Nhóm hãng / 14 Hãng × 6 Tháng` có mã hóa màu theo nhóm `🔵/🟣/🟠`. | Các hãng được gom cụm theo chấm màu `🔵/🟣/🟠`; nhận diện ngay hãng giữ màu xanh đậm ổn định (như Delta, Hawaiian) vs hãng sụt mạnh vào tháng 7 & 12. | Kiểm chứng **tính ổn định theo thời gian** cho kết quả tổng hợp ở `AL03-01`. |
| **`AL03-02`** | **So sánh tốc độ bay và cự ly bay trung bình theo hãng** *(Line & Clustered Column)* | X: `AirlineCode` · Cột: `Avg Air Speed (mph)` · Đường: `Avg Distance` | • **Đặc thù khai thác đội bay:** Tốc độ bay trung bình trên không tương quan thế nào với cự ly bay đặc trưng của từng hãng?<br>• **Nội dung khai thác:** Kết hợp `Avg Air Speed` (cột) và `Avg Distance` (đường) để phân biệt hãng bay chặng dài vs chặng ngắn. | Giải thích rõ vì sao nhóm Mainline/đường dài đạt tốc độ bay TB ~420–460 mph cao hơn nhóm Regional bay chặng ngắn (~340–380 mph). | Lý giải **đặc thù vận hành đội bay** giữa 3 nhóm ở `AL03-03`. |
| **`AL03-04`** | **Tỷ lệ hủy chuyến do lỗi hãng và Tổng tỷ lệ hủy theo Hãng** *(Clustered Bar)* | Y: `AirlineName` · X: `Carrier Cancellation Rate (%)`, `Cancellation Rate` | • **Kiểm soát rủi ro nội bộ:** Hãng nào có tỷ lệ hủy do lỗi chủ quan (`Code A`) cao bất thường so với tổng tỷ lệ hủy chung?<br>• **Nội dung khai thác:** Tách bạch phần hủy chủ quan có thể kiểm soát (`Carrier`) khỏi phần hủy tổng thể (gồm thời tiết/NAS). | Phân tách rõ hãng hủy nhiều do thời tiết địa bàn vs hãng gặp vấn đề kiểm soát vận hành nội bộ (`Carrier Cancellation Rate` chiếm tỷ trọng cao). | Chuyển từ **Đúng giờ** sang **Rủi ro gián đoạn chủ quan**; dẫn sang `DL05-02` (phút trễ do lỗi hãng). |
| **`AL03-06`** | **Tỷ lệ và số lượng chuyến bay chuyển hướng theo hãng** *(Line & Clustered Column)* | X: `AirlineCode` · Cột: `Diversion Rate` · Đường: `Diverted Flights` | • **Rủi ro chuyển hướng:** Hãng nào chịu tỷ lệ % và số lượng tuyệt đối chuyến bay chuyển hướng cao nhất?<br>• **Nội dung khai thác:** Xem đồng thời tỷ lệ (`Diversion Rate`) và quy mô (`Diverted Flights`) để tránh thiên lệch theo kích cỡ đội bay. | Tránh thiên lệch quy mô nhờ xem đồng thời cả % (`Diversion Rate`) và số chuyến tuyệt đối (`Diverted Flights`). | Khép lại đánh giá **độ tin cậy khai thác** của từng hãng bên cạnh `AL03-04`. |

* **Cách Drill-down:** Click 1 nhóm trên Treemap `AL03-03` (`Mainline` / `Low-cost` / `Regional`) → mở rộng phân cấp `CarrierType → AirlineLabeled` trên Heatmap `AL03-05` để so sánh chi tiết từng hãng qua 6 tháng.

---

#### Dashboard 4 (`NW-04`): Phân tích Mạng lưới Tuyến bay (Network Analysis)
* **Mục tiêu & Liên kết quy trình:** Phân tích cấu trúc 6.695 tuyến bay, dòng chảy liên vùng và hiệu suất theo nhóm cự ly (Bước B1 & B4).
* **Bộ lọc Slicer (5):** `Thời gian (FullDate)`, `Nhóm cự ly (GroupName)`, `Hãng hàng không (AirlineName)`, `Sân bay đi (OriginCode)`, `Sân bay đến (DestCode)`.
* **Thẻ KPI (6):** `Total Routes`, `Total Distance`, `Avg Distance`, `Avg AirTime`, `Avg Air Speed (mph)`, `Block Time Variance`.

```mermaid
flowchart LR
    NW2["NW04-02: Sankey\nLuồng tuyến bay Liên vùng"] --> NW3["NW04-03: Heatmap\nArrival OTP (Origin × Dest Region)"]
    NW2 --> NW1["NW04-01: Ribbon Chart\nTop 5 Tuyến đông nhất theo Tháng"]
    NW1 --> NW4["NW04-04: Stacked Area\nTop 5 Tuyến Gián đoạn (Hủy+Chuyển hướng)"]
    NW3 --> NW5["NW04-05: Combo Chart\nCơ cấu Tuyến & Tỷ lệ trễ theo Cự ly"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`NW04-01`** | **Top 5 tuyến bay có lưu lượng đông nhất theo thời gian** *(Ribbon Chart)* | X: `YearMonth` · Y: `Total Flights` · Legend: `RouteDirected` (Top 5) | • **Tuyến trục chính & Biến động thứ hạng:** 5 tuyến bay có hướng đông nhất là tuyến nào và vị trí Top 1–5 thay đổi ra sao qua 6 tháng?<br>• **Nội dung khai thác:** Theo dõi đồng thời quy mô chuyến bay và sự hoán đổi thứ hạng theo mùa của các tuyến xương sống. | Các tuyến trục lớn (`LGA ↔ ORD`, `JFK → LAX`, `LAX ↔ SFO`) luôn dẫn đầu; dải ruy-băng đan chéo cho thấy sự đổi ngôi vào tháng cao điểm cuối năm. | Đại diện cho **nhóm tuyến xương sống**; đối chiếu trực tiếp với `NW04-04` (tuyến gián đoạn nhất). |
| **`NW04-02`** | **Mật độ luồng tuyến bay liên vùng** *(Sankey Chart – Microsoft v3.4.5.0)* | Source: `OriginRegion` · Dest: `DestRegion` · Weight: `Total Flights` | • **Dòng chảy mạng lưới:** Lưu lượng chuyến bay tập trung vào các hành lang nội vùng hay liên vùng nào lớn nhất?<br>• **Nội dung khai thác:** Trực quan hóa hướng đi – đến giữa 4 vùng địa lý Hoa Kỳ theo trọng số tổng số chuyến. | Độ dày dải chảy trực quan hóa ngay quy mô lưu lượng giữa các vùng (*South, West, Midwest, Northeast*), thấy rõ các trục lưu thông chính. | Cặp bài trùng trực tiếp với `NW04-03`: `NW04-02` trả lời **"Đông ở đâu?"**, `NW04-03` trả lời **"Đúng giờ kém ở đâu?"**. |
| **`NW04-03`** | **Biểu đồ nhiệt tỷ lệ đúng giờ giữa các Vùng** *(Matrix Heatmap)* | Rows: `OriginRegion` · Cols: `DestRegion` · Val: `Arrival OTP` | • **Chất lượng theo hành lang:** Cặp vùng đi–đến nào có tỷ lệ đúng giờ cao nhất và cặp vùng nào bị nghẽn nhất?<br>• **Nội dung khai thác:** Ma trận `4 Vùng đi × 4 Vùng đến` đánh giá hiệu suất đúng giờ từng hành lang bay. | Ma trận màu sắc chỉ rõ cặp vùng xuất phát–đích có `Arrival OTP` thấp nhất (thường liên quan đến vùng *Northeast*). | Bổ sung chiều **chất lượng** cho bản đồ lưu lượng `NW04-02`. |
| **`NW04-04`** | **Theo dõi Top 5 tuyến bay có số chuyến hủy & chuyển hướng nhiều nhất** *(Stacked Area)* | X: `YearMonth` · Y: `Disrupted Flights` · Legend: `RouteDirected` (Top 5) | • **Tuyến rủi ro gián đoạn:** 5 tuyến bay nào chịu nhiều sự cố hủy + chuyển hướng nhất và bùng phát vào tháng nào?<br>• **Nội dung khai thác:** Cộng gộp `Cancelled + Diverted` theo từng tuyến có hướng và diễn biến theo tháng. | Khoanh vùng các tuyến dễ tổn thương nhất theo thời gian, giúp bộ phận Network bố trí lịch dự phòng hợp lý. | Liên kết trực tiếp giữa **Mạng lưới (`NW-04`)** và **Quản trị Gián đoạn (`DS-06`)**. |
| **`NW04-05`** | **Phân loại tuyến bay theo nhóm cự ly** *(Line & Clustered Column)* | X: `dim_distance_group[GroupName]` · Cột: `Total Flights` · Đường: `Arrival Del15 Rate (%)` · Tooltips: `Total Routes`, `Avg ArrDelayMinutes` | • **Cấu trúc theo cự ly:** Sản lượng chuyến, số lượng tuyến và tỷ lệ trễ ≥15 phút khác nhau ra sao giữa chặng ngắn, trung và dài?<br>• **Nội dung khai thác:** Đối sánh quy mô khai thác và rủi ro chậm chuyến theo 3 nhóm cự ly (`<500`, `500–1.500`, `>1.500` dặm). | Thấy ngay tỷ trọng sản lượng tập trung ở chặng ngắn–trung, đồng thời so sánh mức độ trễ (`Arrival Del15 Rate`) tăng/giảm theo độ dài tuyến. | Khớp nối chiều `dim_distance_group` với `EX01-02` & `EX01-06`. |

* **Cách Drill-down:** Lọc 1 vùng trên `Vùng khởi hành`/`Vùng điểm đến` hoặc chọn 1 `Nhóm cự ly` → toàn bộ Ribbon, Sankey, Heatmap và Stacked Area cập nhật tức thời cho đúng hành lang đó.

---

#### Dashboard 5 (`DL-05`): Phân tích Chuyên sâu Điểm trễ (Delay Deep-Dive)
* **Mục tiêu & Liên kết quy trình:** Giải phẫu toàn diện nguyên nhân chậm trễ ở Bước B6 (`fact_delay_cause`), tách đúng **1 nguyên nhân chính cho mỗi chuyến bay (`IsPrimaryCause`)** và đi sâu vào từng nhóm nguyên nhân.
* **Bộ lọc Slicer (6):** `Thời gian (FullDate)`, `Khung giờ (DayPart)`, `Nhóm nguyên nhân (CauseGroupVI)`, `Nguyên nhân trễ (CauseNameVI)`, `Hãng hàng không (AirlineName)`, `Sân bay đi (OriginCode)`.
* **Thẻ KPI (6):** `Delayed Flights (ArrDel15)`, `Arrival Del15 Rate (%)`, `Total Delay Cause Minutes`, `Late Aircraft Delay Minutes`, `Carrier Delay Share (%)`, `P95 ArrDelayMinutes`.

```mermaid
flowchart LR
    DL7["DL05-07: Pareto 5 Nguyên nhân\nTổng phút & % Lũy kế"] --> DL1["DL05-01: Stacked Area\nCơ cấu 5 Nguyên nhân chính theo Tháng"]
    DL1 --> DL6["DL05-06: Scatter Ma trận\nTần suất × Độ nặng 5 Nguyên nhân"]
    DL1 --> DL3["DL05-03: Trễ Khởi hành vs Hạ cánh\n& Bù giờ theo Vùng"]
    DL6 --> DL2["DL05-02: Chuyên sâu\nCarrier & Late Aircraft theo Hãng"]
    DL6 --> DL4["DL05-04: Heatmap Chuyên sâu\nNAS theo Sân bay Đích × Tháng"]
    DL6 --> DL5["DL05-05: Chuyên sâu\nWeather theo Vùng × Tháng"]
    DL6 --> DL8["DL05-08: Phân phối lệch phải\nMean vs Median vs P95 theo Hãng"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`DL05-01`** | **Cơ cấu tỷ lệ nguyên nhân trễ chính theo thời gian** *(Stacked Area)* | X: `YearMonth` · Y: `Primary Cause Share (%)` · Legend: `CauseNameVI` | • **Cơ cấu theo mùa:** Khi lọc đúng 1 nguyên nhân chính (`IsPrimaryCause`) cho mỗi chuyến trễ, tỷ trọng 5 nguyên nhân dịch chuyển ra sao qua 6 tháng?<br>• **Nội dung khai thác:** Tỷ trọng số chuyến trễ không đếm trùng (tổng = 100%) theo chuỗi thời gian. | `Late Aircraft` và `Carrier` luôn chiếm áp đảo (~60%+), trong khi `NAS` và `Weather` co giãn rõ rệt theo mùa bão/tuyết. | **Biểu đồ tổng quan nguyên nhân**, mở nhánh cho ma trận rủi ro `DL05-06` và 3 biểu đồ chuyên sâu `DL05-02/04/05`. |
| **`DL05-06`** | **Ma trận tần suất và mức độ nghiêm trọng của cả 5 nguyên nhân** *(Scatter + 4 góc phần tư)* | Values/Legend: `CauseNameVI` · X: `Primary Cause Flights` · Y: `Avg Delay Mins per Affected Flight` · Size: `Total Delay Cause Minutes` | • **Phân loại ưu tiên rủi ro:** Nguyên nhân nào vừa xảy ra nhiều vừa nặng? Nguyên nhân nào hiếm gặp nhưng gây trễ cực nặng?<br>• **Nội dung khai thác:** Định vị 5 nguyên nhân trên 2 trục Tần suất (`X`) × Độ nặng (`Y`) × Tổng phút (`Size`), chia 4 góc phần tư hành động. | Chia 4 góc phần tư rất rõ: **Late Aircraft** (nhiều + nặng nhất — ưu tiên #1); **Weather** (ít chuyến nhưng nặng nhất ~73p/chuyến); **Carrier & NAS** (xảy ra thường xuyên mức trung bình); **Security** (hiếm & nhẹ nhất). | Đóng vai trò **bản đồ ưu tiên hành động** dẫn thẳng sang 3 biểu đồ đào sâu từng nguyên nhân. |
| **`DL05-03`** | **So sánh độ trễ theo giai đoạn chuyến bay ở từng vùng** *(Line & Clustered Column)* | X: `OriginRegion` · Cột: `Avg DepDelayMinutes`, `Avg ArrDelayMinutes` · Đường: `Delay Recovery (Mins)` | • **Điểm phát sinh trễ & Bù giờ:** Độ trễ tập trung ở khâu khởi hành hay phát sinh thêm lúc hạ cánh tại từng vùng? Vùng nào bù giờ trên không tốt nhất?<br>• **Nội dung khai thác:** Đối chiếu `DepDelay` vs `ArrDelay` và đo mức thu hồi độ trễ (`Delay Recovery`) theo 4 vùng địa lý. | Thấy ngay vùng nào khởi hành trễ cao nhưng bay bù giờ tốt (`Delay Recovery > 0`) vs vùng trễ kéo dài tới tận lúc hạ cánh. | Nối giữa tổng quan trễ (`DL05-01`) với góc nhìn địa lý (`DL05-04`, `DL05-05`). |
| **`DL05-02`** | **Phân tích nguyên nhân trễ từ hãng hàng không** *(Clustered Bar)* | Y: `AirlineCode` · X: `Carrier Delay Minutes`, `Late Aircraft Delay Minutes` | • **Trễ nội bộ vs Trễ dây chuyền:** Hãng nào chịu tổng phút trễ do lỗi nội bộ (`Carrier`) và do tàu bay đến muộn (`Late Aircraft`) lớn nhất?<br>• **Nội dung khai thác:** So sánh 2 nguyên nhân chi phối nhất (72,41% tổng phút trễ) cho từng hãng bay. | Chỉ rõ các hãng lớn chịu áp lực dây chuyền xoay vòng tàu bay (`Late Aircraft`) lớn hơn cả lỗi nội bộ trực tiếp (`Carrier`). | Đào sâu **2 nguyên nhân lớn nhất** từ `DL05-06` & `DL05-07`; liên kết với `AL-03`. |
| **`DL05-04`** | **Phân tích tình trạng trễ do NAS** *(Matrix Heatmap)* | Rows: `DestCode` (Top 10) · Cols: `Month` · Val: `NAS Delay Minutes` | • **Nút cổ chai không lưu:** Top 10 sân bay đích nào bị trễ do hệ thống không lưu (`NAS` / Ground Delay Program) nặng nhất vào từng tháng?<br>• **Nội dung khai thác:** Ma trận `Sân bay đích × Tháng` định vị đúng nơi phát sinh trễ không lưu theo cơ chế FAA. | Tập trung đúng vào các sân bay đích nghẽn đường băng/sương mù hàng đầu (`EWR`, `LGA`, `JFK`, `ORD`, `SFO`) theo từng tháng cao điểm. | Đào sâu nguyên nhân **NAS** gắn đúng với **Sân bay Đích** theo cơ chế FAA. |
| **`DL05-05`** | **Phân tích độ trễ do thời tiết theo vùng & tháng** *(Line Chart)* | X: `YearMonth` · Y: `Weather Delay Minutes` · Legend: `OriginRegion` | • **Mùa vụ thời tiết cực đoan:** Tổng phút trễ do thời tiết bùng phát ở vùng địa lý nào và vào tháng nào?<br>• **Nội dung khai thác:** Tách xu hướng thời tiết theo 4 vùng để phân biệt bão mùa hè vs bão tuyết mùa đông. | Phân biệt rõ đỉnh bão hè (Tháng 7–8 ở *South/Northeast*) và đỉnh bão tuyết đông (Tháng 11–12 ở *Midwest/Northeast*). | Đào sâu nguyên nhân **Weather** (nhóm "Ít nhưng nặng nhất" từ `DL05-06`). |
| **`DL05-07`** | **Biểu đồ Pareto 5 nguyên nhân chậm chuyến (Tổng phút & % Lũy kế)** *(Line & Clustered Column)* | X: `dim_delay_cause[CauseNameVI]` · Cột: `Total Delay Cause Minutes` · Đường: `Cause Cumulative Share (%)` · Tooltips: `Cause Share`, `Primary Cause Flights` | • **Quy luật Pareto 80/20:** Hai nguyên nhân gốc nào đóng góp tỷ trọng lớn nhất vào tổng số phút chậm chuyến toàn hệ thống?<br>• **Nội dung khai thác:** Xếp hạng giảm dần tổng phút trễ kèm đường `% lũy kế` xác định nhóm nguyên nhân cần ưu tiên xử lý trước. | `Late Aircraft` (39,93%) + `Carrier` (32,48%) cộng gộp chiếm tới **72,41%** tổng phút trễ — ưu tiên số 1 để tối ưu quay đầu tàu bay. | Khớp trực tiếp **Hình 4** phân tích EDA; đóng vai trò biểu đồ định lượng tổng phút trễ bổ trợ cho `DL05-01` (theo số chuyến) và `DL05-06`. |
| **`DL05-08`** | **Phân phối lệch phải độ trễ đến: Mean vs Median vs P95 theo Hãng** *(Clustered Column)* | X: `dim_airline[AirlineCode]` · Y: `Avg ArrDelayMinutes`, `Median ArrDelayMinutes`, `P95 ArrDelayMinutes` · Tooltips: `Arrival OTP (%)`, `Total Flights` | • **Rủi ro đuôi lệch phải:** Khoảng cách giữa `Median`, `Mean` và `P95` độ trễ ở từng hãng lớn cỡ nào? Hãng nào có rủi ro trễ cực đoan (`P95`) cao nhất?<br>• **Nội dung khai thác:** Đặt cạnh 3 thước đo phân phối cho 14 hãng để tránh ngộ nhận khi chỉ đọc giá trị trung bình. | Trong khi `Median = 0` phút và `Mean ≈ 17,65` phút, ngưỡng `P95` lên tới `92` phút (nhiều hãng vượt 100+ phút) — khẳng định phân phối lệch phải mạnh. | Khớp trực tiếp **Mục 3.7** phân tích EDA; nối tiếp `EX01-07` (`DimDelayBucket`) để cảnh báo rủi ro đuôi trễ cho từng hãng. |

* **Cách Drill-down:** Click 1 nguyên nhân trên `DL05-01` hoặc `DL05-06` → lọc đồng bộ toàn trang; trên `DL05-04` có thể thêm `OriginCode` làm cấp 2 dưới `DestCode` để xem chi tiết sân bay đi bị kẹt.

---

#### Dashboard 6 (`DS-06`): Dữ liệu Hủy chuyến và Chuyển hướng (Disruption & Resilience)
* **Mục tiêu & Liên kết quy trình:** Phân tích chuyên sâu các sự cố gián đoạn nghiêm trọng nhất (Bước B3 – Hủy chuyến & Bước B5 – Chuyển hướng), khai thác bảng `dim_cancellation` chưa dùng ở 5 trang trước và xác định ngưỡng khủng hoảng.
* **Bộ lọc Slicer (5):** `Thời gian (FullDate)`, `Ngày lễ (IsHoliday)`, `Lý do hủy (ReasonNameVI)`, `Hãng hàng không (AirlineName)`, `Sân bay đi (OriginCode)`.
* **Thẻ KPI (6):** `Cancelled Flights`, `Cancellation Rate (%)`, `Diverted Flights`, `Diversion Rate (%)`, `Completion Factor (%)`, `Carrier Cancellation Share (%)`.

```mermaid
flowchart LR
    DS1["DS06-01: Donut\nCơ cấu Lý do Hủy chuyến"] --> DS2["DS06-02: Stacked Column\nDiễn biến Lý do Hủy theo Tháng"]
    DS1 --> DS6["DS06-06: Decomposition Tree\nKhoan sâu Gốc rễ Hủy chuyến"]
    DS2 --> DS3["DS06-03: Heatmap Tỷ lệ Hủy\ntheo DayType × DayPart"]
    DS2 --> DS4["DS06-04: Scatter Ngưỡng Khủng hoảng\nĐộ trễ vs Hủy & Chuyển hướng theo Ngày"]
    DS4 --> DS5["DS06-05: Bar Chart Top 10\nSân bay Đích bị Chuyển hướng"]
```

| Mã Chart | Tên Biểu đồ & Loại Chart | Trường / Measure sử dụng | Câu hỏi đặt ra & Nội dung khai thác cụ thể | Câu trả lời / Insight rút ra | Liên kết logic với các chart khác |
|---|---|---|---|---|---|
| **`DS06-01`** | **Cơ cấu lý do hủy chuyến** *(Donut Chart)* | Legend: `dim_cancellation[ReasonNameVI]` · Val: `Cancelled Flights` | • **Cơ cấu lý do hủy:** 4 lý do (`Thời tiết`, `Hãng bay`, `Không lưu NAS`, `An ninh`) chiếm tỷ trọng bao nhiêu trong 51.242 chuyến bị hủy?<br>• **Nội dung khai thác:** Tách nhanh tỷ lệ bất khả kháng (thời tiết) vs tỷ lệ có thể kiểm soát nội bộ (hãng bay). | Xác định ngay tỷ lệ bất khả kháng (*Thời tiết*) vs tỷ lệ có thể kiểm soát nội bộ (*Hãng bay*). | Điểm xuất phát của `DS-06`; dẫn sang diễn biến thời gian `DS06-02` và cây điều tra `DS06-06`. |
| **`DS06-02`** | **Diễn biến lý do hủy chuyến theo tháng** *(Stacked Column)* | X: `YearMonth` · Y: `Cancelled Flights` · Legend: `ReasonNameVI` | • **Mùa vụ hủy chuyến:** Tháng nào có số chuyến hủy tăng đột biến và do lý do cụ thể nào dẫn dắt?<br>• **Nội dung khai thác:** Phân rã tổng số hủy hàng tháng theo 4 nguyên nhân để phân biệt tháng bão vs tháng sự cố hãng. | Bóc tách rõ đỉnh hủy chuyến từng tháng do yếu tố nào dẫn dắt, tránh nhìn tổng số chung bị mơ hồ. | Giải thích chi tiết cho phần cột hủy màu đỏ trên `EX01-01`. |
| **`DS06-03`** | **Bản đồ nhiệt tỷ lệ hủy chuyến theo loại ngày và khung giờ** *(Matrix Heatmap)* | Rows: `dim_date[DayType]` · Cols: `dim_time[DayPart]` · Val: `Cancellation Rate (%)` | • **Thời điểm dễ hủy nhất:** Hủy chuyến có tập trung vào khung giờ tối muộn (hiệu ứng hủy dồn cuối ngày) và tăng mạnh vào ngày lễ/cuối tuần không?<br>• **Nội dung khai thác:** Ma trận `3 Loại ngày × 4 Khung giờ` soi tỷ lệ hủy chuyến. | Heatmap chỉ rõ sự chênh lệch tỷ lệ hủy giữa `Ngày lễ / Cuối tuần / Ngày thường` và giữa buổi sáng vs chiều–tối. | Bổ sung góc nhìn thời điểm cho `DS06-02` (tương ứng cặp `EX01-03` của OTP). |
| **`DS06-04`** | **Tương quan độ trễ TB và tỷ lệ hủy, chuyển hướng theo ngày** *(Scatter Chart)* | Values: `FullDate` · X: `Avg ArrDelayMinutes` · Y: `Cancellation Rate (%)` · Legend: `MonthName` · Tooltips: `Diversion Rate (%)`, `Cancelled Flights` | • **Ngưỡng khủng hoảng hệ thống:** Khi độ trễ trung bình toàn mạng vượt ngưỡng bao nhiêu phút/ngày thì tỷ lệ hủy và chuyển hướng bùng nổ theo?<br>• **Nội dung khai thác:** Phân tán 184 ngày để định vị các **"Black Swan Days"** phục vụ thiết lập ngưỡng cảnh báo sớm tại OCC. | Xác định rõ các **"Ngày bão / Black Swan Days"** ở góc trên-phải (cả Trễ + Hủy + Chuyển hướng cùng tăng vọt), giúp OCC đặt ngưỡng cảnh báo sớm. | Cầu nối kết hợp cả 3 hiện tượng **Trễ (`DL-05`) – Hủy – Chuyển hướng** ở cấp từng ngày. |
| **`DS06-05`** | **Top 10 sân bay đích bị chuyển hướng nhiều nhất** *(Clustered Bar)* | Y: `dim_dest_airport[DestCode]` (Top 10) · X: `Diverted Flights` · Tooltips: `DestCityState` | • **Điểm nóng chuyển hướng:** 10 sân bay đích nào thường xuyên buộc máy bay phải chuyển hướng sang sân bay dự bị nhất?<br>• **Nội dung khai thác:** Xếp hạng sân bay đích chịu rủi ro đóng đường băng/thời tiết cục bộ cao nhất. | Chỉ đích danh Top 10 sân bay đích có rủi ro thời tiết cục bộ/đóng đường băng cao nhất. | Lấp đúng khoảng trống về sân bay đích của `AP-02` và `EX01-04`. |
| **`DS06-06`** | **Cây phân tích nguyên nhân hủy chuyến** *(Decomposition Tree)* | Analyze: `Cancelled Flights` · Explain by: `ReasonNameVI` → `OriginRegion` → `CarrierType` → `AirlineName` → `OriginCode` | • **Truy vết gốc rễ đa chiều:** Từ một lý do hủy cụ thể, làm sao khoan nhanh xuống đúng Vùng → Nhóm hãng → Hãng → Sân bay chịu trách nhiệm lớn nhất?<br>• **Nội dung khai thác:** Cây phân rã tương tác 5 tầng hỗ trợ điều tra linh hoạt theo mọi nhánh. | Công cụ điều tra tương tác 5 tầng giúp người dùng tự bấm `+` tìm đúng điểm nóng chịu trách nhiệm lớn nhất. | **Chốt hạ toàn bộ 6 Dashboard** bằng khả năng khoan sâu đa chiều tự do. |

---

### 2.7. Xác định KPI / Chỉ số ở từng bước nghiệp vụ

#### A. Bảng từ điển KPI & DAX Measures chính theo từng bước quy trình
| Bước QT | Tên KPI / Measure | Ý nghĩa nghiệp vụ | Công thức DAX chuẩn hóa | Đơn vị | Góc nhìn phân tích chính |
|---|---|---|---|---|---|
| **B1** | `Total Flights` (`Ntotal`) | Tổng số chuyến bay theo lịch trình | `COUNTROWS('fact_flight')` | Chuyến | Thời gian, Hãng, Sân bay, Tuyến, Cự ly |
| **B1** | `Total Routes` | Tổng số cặp tuyến bay khai thác | `COUNTROWS(SUMMARIZE('fact_flight', 'fact_flight'[OriginAirportKey], 'fact_flight'[DestAirportKey]))` | Tuyến | Mạng lưới, Vùng, Nhóm cự ly |
| **B1** | `Total Distance` / `Avg Distance` | Tổng & TB quãng đường bay | `SUM('fact_flight'[Distance])` / `AVERAGE('fact_flight'[Distance])` | Dặm (miles) | Hãng, Nhóm cự ly, Tuyến |
| **B2** | `Avg TaxiOut` | Thời gian lăn bánh rời cổng TB | `CALCULATE(AVERAGE('fact_flight'[TaxiOut]), 'fact_flight'[IsCancelled] = FALSE())` | Phút | Sân bay đi, Khung giờ, Thời tiết, Cự ly |
| **B2** | `Median of AvgTaxiOut` | Trung vị của `AvgTaxiOut` trên $n$ khung giờ trong cùng nhóm lưu lượng | `MEDIANX(SUMMARIZE(FILTER('fact_flight', IsCancelled=FALSE() && NOT ISBLANK(TaxiOut)), OriginAirportKey, DateKey, DepTimeKey), CALCULATE(AVERAGE(TaxiOut), IsCancelled=FALSE()))` | Phút | Nhóm lưu lượng giờ (`Bin 10`) × Sân bay |
| **B3** | `Departure OTP (%)` | Tỷ lệ cất cánh đúng giờ (trễ < 15 phút) | `DIVIDE(CALCULATE([Total Flights], IsDepOTPEligible=TRUE(), DepDel15=FALSE()), [Eligible Dep OTP Flights])` | % | Sân bay đi, Thứ × Giờ, Hãng |
| **B3** | `Avg DepDelayMinutes` / `(Signed)` | Độ trễ khởi hành TB (không âm / có dấu) | `CALCULATE(AVERAGE('fact_flight'[DepDelayMinutes]), 'fact_flight'[IsCancelled] = FALSE())` | Phút | Thời gian, Sân bay, Hãng, Vùng |
| **B3** | `Cancelled Flights` & `Cancellation Rate (%)` | Số lượng & Tỷ lệ chuyến bay bị hủy | `CALCULATE([Total Flights], IsCancelled=TRUE())` / `DIVIDE([Cancelled Flights], [Total Flights])` | Chuyến / % | Lý do hủy, Loại ngày, Khung giờ, Hãng |
| **B3** | `Carrier Cancellation Rate (%)` & `Share (%)` | Tỷ lệ hủy do lỗi hãng trên tổng chuyến / trên tổng hủy | `DIVIDE([Carrier Cancelled Flights], [Total Flights])` / `DIVIDE([Carrier Cancelled Flights], [Cancelled Flights])` | % | Hãng hàng không, Nhóm hãng |
| **B3** | `Completion Factor (%)` | Tỷ lệ chuyến bay được thực hiện (không hủy) | `DIVIDE([Non-Cancelled Flights], [Total Flights])` | % | Tháng, Hãng, Toàn mạng |
| **B4** | `Avg AirTime` | Thời gian bay thực tế trên không TB | `CALCULATE(AVERAGE('fact_flight'[AirTime]), IsCancelled=FALSE(), IsDiverted=FALSE())` | Phút | Nhóm cự ly, Hãng, Tuyến |
| **B4** | `Avg Scheduled AirTime (Est.)` & `AirTime Variance (min)` | Thời gian bay trên không dự kiến ước tính & độ lệch thực tế − dự kiến | `AVERAGEX(FILTER(...), CRSElapsedTime - TaxiOut - TaxiIn)` và `[Avg AirTime] - [Avg Scheduled AirTime (Est.)]` | Phút | Nhóm cự ly (`dim_distance_group`) |
| **B4** | `Avg Air Speed (mph)` | Tốc độ bay trung bình trên không | `AVERAGEX(FILTER(..., AirTime > 0), DIVIDE(Distance * 60, AirTime))` | dặm/giờ (mph) | Hãng hàng không, Nhóm cự ly |
| **B4** | `Block Time Variance` | Chênh lệch tổng thời gian khai thác thực tế − kế hoạch | `AVERAGEX(FILTER(...), ActualElapsedTime - CRSElapsedTime)` | Phút | Mạng lưới, Hãng, Cự ly |
| **B5** | `Arrival OTP (%)` | Tỷ lệ hạ cánh đúng giờ chuẩn DOT (trễ < 15 phút) | `DIVIDE(CALCULATE([Total Flights], IsArrOTPEligible=TRUE(), ArrDel15=FALSE()), [Eligible Arr OTP Flights])` | % | Toàn mạng, Hãng, Nhóm hãng, Hành lang vùng |
| **B5** | `Arrival Del15 Rate (%)` & `P95 ArrDelayMinutes` | Tỷ lệ trễ hạ cánh ≥15 phút & phân vị 95 độ trễ | `DIVIDE([Delayed Flights (ArrDel15)], [Eligible Arr OTP Flights])` & `PERCENTILEX.INC(..., 0.95)` | % / Phút | Hãng, Nhóm cự ly, Điểm trễ |
| **B5** | `Delay Recovery (Mins)` | Mức bù giờ trên không (`DepDelay − ArrDelay`) | `[Avg DepDelay (Signed)] - [Avg ArrDelay (Signed)]` | Phút | Vùng, Hãng, Cự ly |
| **B5** | `Avg TaxiIn` | Thời gian lăn bánh vào cổng TB | `CALCULATE(AVERAGE('fact_flight'[TaxiIn]), IsCancelled=FALSE(), IsDiverted=FALSE())` | Phút | Sân bay, Nhóm cự ly |
| **B5** | `Diverted Flights` & `Diversion Rate (%)` | Số lượng & Tỷ lệ chuyến bị chuyển hướng | `CALCULATE([Total Flights], IsDiverted=TRUE())` / `DIVIDE([Diverted Flights], [Non-Cancelled Flights])` | Chuyến / % | Tháng, Hãng, Sân bay đích |
| **B5** | `Disrupted Flights` | Tổng chuyến gián đoạn (Hủy + Chuyển hướng) | `[Cancelled Flights] + [Diverted Flights]` | Chuyến | Top 5 Tuyến bay theo tháng |
| **B6** | `Primary Cause Flights` & `Primary Cause Share (%)` | Số chuyến & Tỷ trọng theo **đúng 1 nguyên nhân chính** | `CALCULATE(DISTINCTCOUNT(fact_delay_cause[FlightKey]), IsPrimaryCause=TRUE())` & `DIVIDE([Primary Cause Flights], CALCULATE(..., REMOVEFILTERS(dim_delay_cause)))` | Chuyến / % | 5 Nguyên nhân trễ × Tháng |
| **B6** | `Carrier / Late Aircraft / NAS / Weather Delay Minutes` | Tổng phút trễ phân tách riêng theo từng nguyên nhân | `CALCULATE([Total Delay Cause Minutes], 'dim_delay_cause'[CauseName] = "<Cause>")` | Phút | Hãng, Sân bay đích, Vùng × Tháng |
| **B6** | `Avg Delay Mins per Affected Flight` | Mức độ nặng trung bình của mỗi nguyên nhân khi xảy ra | `DIVIDE([Total Delay Cause Minutes], DISTINCTCOUNT('fact_delay_cause'[FlightKey]))` | Phút/chuyến | Ma trận 5 Nguyên nhân (`DL05-06`) |

#### B. Các cột tính toán bổ trợ (Calculated Columns) đã triển khai trong Semantic Model
| Bảng | Tên Cột | Mục đích phân tích |
|---|---|---|
| `fact_flight` | `OriginHourlyFlightCount`, `OriginTrafficGroup`, `OriginTrafficBin` | Đếm lưu lượng cất cánh theo từng `(Sân bay, Ngày, Giờ)` và phân nhóm **Bin 10 (`1-10` → `81+`)** với mốc trục X (`5..85`). |
| `fact_flight` | `DestHourlyFlightCount`, `DestTrafficGroup`, `DestTrafficBin` | Tương tự cho chiều hạ cánh (`TaxiIn`). |
| `fact_flight` | `WeatherCondition` | Gắn nhãn thời tiết theo tổng phút trễ `Weather` tại `(DateKey, OriginAirportKey)`: `1. Thời tiết tốt`, `2. Xấu nhẹ`, `3. Xấu nặng / Bão`. |
| `fact_flight` | `RouteDirected` | Tên tuyến 1 chiều `OriginCode → DestCode` (VD: `JFK → LAX`). |
| `fact_delay_cause` | `IsPrimaryCause` | Cờ `TRUE/FALSE` chọn duy nhất 1 nguyên nhân có `DelayMinutes` lớn nhất cho mỗi `FlightKey` (tránh đếm trùng). |
| `dim_date` | `DayType` | Phân loại 3 nhóm ngày: `Ngày lễ (Holiday)`, `Cuối tuần (Weekend)`, `Ngày thường (Weekday)`. |
| `dim_airline` | `CarrierOTPRankGroup`, `AirlineLabeled` | Xếp hạng Top 1–3 & Others trong từng `CarrierType`; gắn chấm màu `🔵/🟣/🟠` gom cụm trên Matrix Heatmap. |

---

### 2.8. Chọn phạm vi phân khúc / Nhóm đối tượng phân tích

> **Lý do không áp dụng phân khúc khách hàng cá nhân (RFM):** Tập dữ liệu khai thác chuyến bay BTS/DOT ghi nhận ở mức **chuyến bay vận hành** (*Operational Flight-level*), không chứa mã định danh hành khách hay giá trị vé, nên mô hình RFM cho khách hàng cá nhân không phù hợp. Thay vào đó, đề tài áp dụng **4 hệ phân khúc đối tượng vận hành chuyên ngành hàng không** đã được mã hóa trực tiếp vào Kho dữ liệu và 6 Dashboard:

| Trục phân khúc | Các phân khúc / Nhóm đối tượng | Tiêu chí phân chia | Ứng dụng trên Dashboard |
|---|---|---|---|
| **1. Phân khúc Hãng hàng không (Business Model & OTP Tier)** | • **`Mainline`** *(DL, AA, UA, AS, B6, HA)*<br>• **`Low-cost`** *(WN, NK, F9, G4)*<br>• **`Regional`** *(OO, YX, MQ, OH...)*<br>• Nội bộ từng nhóm chia **4 tầng:** `Top 1 OTP`, `Top 2 OTP`, `Top 3 OTP`, `Others` | Dựa trên cột `dim_airline[CarrierType]` và xếp hạng động `CarrierOTPRankGroup` theo `[Arrival OTP (%)]`. | `AL03-03` (Treemap), `AL03-01` (Bar Top 3 & Others), `AL03-05` (Heatmap theo cụm màu), `DS06-06`. |
| **2. Phân khúc Áp lực Lưu lượng Sân bay (Hourly Traffic Bin 10)** | • **9 nhóm lưu lượng giờ:** `1-10`, `11-20`, `21-30`, `31-40`, `41-50`, `51-60`, `61-70`, `71-80`, **`81+`**<br>• **Phân tầng quy mô Hub:** Mega-hub (`ORD`, `DFW`, `ATL`, `DEN` — Max 87–107 chuyến/giờ) vs Mid-hub (`CLT`, `PHX`, `LAX`, `LAS` — Max 50–70) vs Sân bay nhỏ. | Kiểm định thống kê thực nghiệm trên 521.529 khung giờ (`OriginHourlyFlightCount`): chọn bước nhảy 10 chuyến/giờ và gom đuôi `81+` để mọi nhóm đều đủ cỡ mẫu $n$. | `AP02-01` (Top 15 Hub), `AP02-03` (Tương quan Bin 10 vs `Median of AvgTaxiOut`). |
| **3. Phân khúc Cự ly Tuyến bay (Distance Group)** | • **Chặng ngắn (Short-haul)**<br>• **Chặng trung bình (Medium-haul)**<br>• **Chặng dài (Long-haul)** | Dựa trên bảng chiều `dim_distance_group` (`GroupName`, sắp xếp theo `MinMiles` → `MaxMiles`). | `EX01-06` (Tỷ trọng Taxi/AirTime), `EX01-02` (Hiệu suất AirTime), `NW04-05` (Cơ cấu tuyến & tỷ lệ trễ). |
| **4. Phân khúc Điều kiện Thời gian & Thời tiết** | • **Loại ngày (`DayType`):** `Ngày lễ`, `Cuối tuần`, `Ngày thường`<br>• **Khung giờ (`DayPart`):** Sáng sớm, Buổi sáng, Buổi chiều, Buổi tối<br>• **Thời tiết (`WeatherCondition`):** `1. Thời tiết tốt (0p)`, `2. Xấu nhẹ (1–120p)`, `3. Xấu nặng / Bão (>120p)` | Chuẩn hóa trên `dim_date`, `dim_time` và tổng hợp chéo `fact_delay_cause` (`CauseName = "Weather"`). | `EX01-03`, `AP02-04` (Heatmap Thời tiết × Khung giờ), `DS06-03` (Heatmap Tỷ lệ hủy Loại ngày × Khung giờ). |


---

## PHẦN 7: THIẾT KẾ CHI TIẾT, TRỰC QUAN HÓA, XUẤT BẢN & KIỂM THỬ HỆ THỐNG BI

### 7.1. Lập bảng KPI tổng hợp

Bảng dưới đây chuẩn hóa bộ KPI cốt lõi đã được cài đặt thực tế trong Semantic Model (`FlightDWH_Dashboard.SemanticModel`) và sử dụng xuyên suốt 6 Dashboard:

| STT | Tên KPI | Ý nghĩa nghiệp vụ | Công thức DAX | Đơn vị | Nguồn dữ liệu (Bảng / Cột) | Chiều phân tích chính |
|---|---|---|---|---|---|---|
| 1 | `Total Flights` | Tổng sản lượng chuyến bay theo lịch | `COUNTROWS('fact_flight')` | Chuyến | `fact_flight` | Thời gian, Hãng, Sân bay, Tuyến, Cự ly |
| 2 | `Non-Cancelled Flights` | Số chuyến bay thực tế được thực hiện | `CALCULATE([Total Flights], 'fact_flight'[IsCancelled] = FALSE())` | Chuyến | `fact_flight[IsCancelled]` | Tháng, Hãng, Sân bay |
| 3 | `Completion Factor (%)` | Tỷ lệ hoàn thành lịch bay (không bị hủy) | `DIVIDE([Non-Cancelled Flights], [Total Flights])` | `%` | `fact_flight[IsCancelled]` | Tháng, Hãng, Toàn mạng |
| 4 | `Departure OTP (%)` | Tỷ lệ khởi hành đúng giờ (trễ < 15 phút) | `DIVIDE(CALCULATE([Total Flights], 'fact_flight'[IsDepOTPEligible] = TRUE(), 'fact_flight'[DepDel15] = FALSE()), [Eligible Dep OTP Flights])` | `%` | `fact_flight[IsDepOTPEligible]`, `[DepDel15]` | Sân bay đi, Thứ × Khung giờ, Hãng |
| 5 | `Arrival OTP (%)` | Tỷ lệ hạ cánh đúng giờ chuẩn DOT (trễ < 15 phút) | `DIVIDE(CALCULATE([Total Flights], 'fact_flight'[IsArrOTPEligible] = TRUE(), 'fact_flight'[ArrDel15] = FALSE()), [Eligible Arr OTP Flights])` | `%` | `fact_flight[IsArrOTPEligible]`, `[ArrDel15]` | Toàn mạng, Nhóm hãng, Hãng, Hành lang vùng |
| 6 | `Arrival Del15 Rate (%)` | Tỷ lệ chuyến bay trễ hạ cánh ≥ 15 phút | `DIVIDE([Delayed Flights (ArrDel15)], [Eligible Arr OTP Flights])` | `%` | `fact_flight[ArrDel15]` | Nhóm cự ly, Hãng, Tháng |
| 7 | `Avg DepDelayMinutes` | Độ trễ khởi hành trung bình (không âm) | `CALCULATE(AVERAGE('fact_flight'[DepDelayMinutes]), 'fact_flight'[IsCancelled] = FALSE())` | Phút | `fact_flight[DepDelayMinutes]` | Vùng, Sân bay, Tháng |
| 8 | `Avg ArrDelayMinutes` | Độ trễ hạ cánh trung bình (không âm) | `CALCULATE(AVERAGE('fact_flight'[ArrDelayMinutes]), 'fact_flight'[IsArrOTPEligible] = TRUE())` | Phút | `fact_flight[ArrDelayMinutes]` | Ngày, Vùng, Hãng, Tuyến |
| 9 | `P95 ArrDelayMinutes` | Phân vị 95 độ trễ hạ cánh (đo độ nặng đuôi trễ) | `CALCULATE(PERCENTILEX.INC('fact_flight', 'fact_flight'[ArrDelayMinutes], 0.95), 'fact_flight'[IsArrOTPEligible] = TRUE())` | Phút | `fact_flight[ArrDelayMinutes]` | Hãng hàng không, Điểm trễ |
| 10 | `Delay Recovery (Mins)` | Khả năng bù giờ trên không (`DepDelay − ArrDelay`) | `[Avg DepDelay (Signed)] - [Avg ArrDelay (Signed)]` | Phút | `fact_flight[DepDelay]`, `[ArrDelay]` | Vùng, Hãng, Cự ly |
| 11 | `Avg TaxiOut` / `Avg TaxiIn` | Thời gian lăn bánh rời cổng / vào cổng TB | `CALCULATE(AVERAGE('fact_flight'[TaxiOut]), IsCancelled=FALSE())` / `TaxiIn` (loại `Diverted`) | Phút | `fact_flight[TaxiOut]`, `[TaxiIn]` | Sân bay, Khung giờ, Thời tiết, Cự ly |
| 12 | `Median of AvgTaxiOut` | Trung vị `AvgTaxiOut` trên $n$ khung giờ cùng mức lưu lượng | `MEDIANX(SUMMARIZE(FILTER('fact_flight', ...), OriginAirportKey, DateKey, DepTimeKey), CALCULATE(AVERAGE(TaxiOut), ...))` | Phút | `fact_flight[TaxiOut]`, `OriginTrafficGroup` | Nhóm lưu lượng giờ (`Bin 10`) × Sân bay |
| 13 | `Avg AirTime` & `AirTime Variance (min)` | Thời gian bay trên không thực tế & chênh lệch so với dự kiến | `AVERAGE(AirTime)` & `[Avg AirTime] - [Avg Scheduled AirTime (Est.)]` | Phút | `fact_flight[AirTime]`, `[CRSElapsedTime]`, `[TaxiOut]`, `[TaxiIn]` | Nhóm cự ly (`dim_distance_group`) |
| 14 | `Avg Air Speed (mph)` | Tốc độ bay trung bình trên không | `AVERAGEX(FILTER(..., AirTime > 0), DIVIDE(Distance * 60, AirTime))` | dặm/giờ | `fact_flight[Distance]`, `[AirTime]` | Hãng hàng không, Nhóm cự ly |
| 15 | `Total Routes` & `Total Distance` | Tổng số tuyến bay & tổng quãng đường khai thác | `COUNTROWS(SUMMARIZE(fact_flight, OriginAirportKey, DestAirportKey))` & `SUM(Distance)` | Tuyến / Dặm | `fact_flight[OriginAirportKey]`, `[DestAirportKey]`, `[Distance]` | Mạng lưới, Vùng, Cự ly |
| 16 | `Primary Cause Flights` & `Share (%)` | Số chuyến & tỷ trọng theo **đúng 1 nguyên nhân trễ chính** | `CALCULATE(DISTINCTCOUNT(fact_delay_cause[FlightKey]), IsPrimaryCause=TRUE())` & `DIVIDE(..., REMOVEFILTERS(dim_delay_cause))` | Chuyến / `%` | `fact_delay_cause[FlightKey]`, `[IsPrimaryCause]` | 5 Nguyên nhân (`dim_delay_cause`) × Tháng |
| 17 | `Carrier / Late Aircraft / NAS / Weather Delay Mins` | Tổng phút trễ theo từng nguyên nhân chuyên biệt | `CALCULATE([Total Delay Cause Minutes], 'dim_delay_cause'[CauseName] = "<Cause>")` | Phút | `fact_delay_cause[DelayMinutes]`, `dim_delay_cause[CauseName]` | Hãng, Sân bay đích, Vùng × Tháng |
| 18 | `Avg Delay Mins per Affected Flight` | Độ nặng trung bình mỗi chuyến bị ảnh hưởng | `DIVIDE([Total Delay Cause Minutes], DISTINCTCOUNT('fact_delay_cause'[FlightKey]))` | Phút/chuyến | `fact_delay_cause[DelayMinutes]`, `[FlightKey]` | Ma trận 5 Nguyên nhân (`DL05-06`) |
| 19 | `Cancelled Flights` & `Cancellation Rate (%)` | Số lượng & tỷ lệ chuyến bay bị hủy | `CALCULATE([Total Flights], IsCancelled=TRUE())` & `DIVIDE([Cancelled Flights], [Total Flights])` | Chuyến / `%` | `fact_flight[IsCancelled]`, `dim_cancellation` | Lý do hủy, Loại ngày, Khung giờ, Hãng |
| 20 | `Carrier Cancellation Rate (%)` & `Share (%)` | Tỷ lệ hủy do lỗi hãng trên tổng chuyến / tổng hủy | `DIVIDE([Carrier Cancelled Flights], [Total Flights])` & `DIVIDE(..., [Cancelled Flights])` | `%` | `fact_flight[CancellationKey] = "A"` | Hãng hàng không, Nhóm hãng |
| 21 | `Diverted Flights` & `Diversion Rate (%)` | Số lượng & tỷ lệ chuyến bay chuyển hướng | `CALCULATE([Total Flights], IsDiverted=TRUE())` & `DIVIDE([Diverted Flights], [Non-Cancelled Flights])` | Chuyến / `%` | `fact_flight[IsDiverted]` | Tháng, Hãng, Sân bay đích |
| 22 | `Disrupted Flights` | Tổng số chuyến bị gián đoạn (Hủy + Chuyển hướng) | `[Cancelled Flights] + [Diverted Flights]` | Chuyến | `fact_flight[IsCancelled]`, `[IsDiverted]` | Top 5 Tuyến bay theo tháng |
| 23 | `Total Origin Airports` & `Total Origin States` | Số sân bay khởi hành (`351`) và số bang/vùng lãnh thổ có chuyến bay | `DISTINCTCOUNT('fact_flight'[OriginAirportKey])` & `CALCULATE(DISTINCTCOUNT('dim_origin_airport'[OriginStateCode]), CROSSFILTER(..., Both))` | Sân bay / Bang | `fact_flight[OriginAirportKey]`, `dim_origin_airport` | Trang `AP-02`, Phân hạng `AirportABC` |
| 24 | `Delay Bucket Share (%)` | Tỷ trọng chuyến bay thuộc từng nhóm độ trễ đến (`DimDelayBucket`) | `DIVIDE([Eligible Arr OTP Flights], CALCULATE([Eligible Arr OTP Flights], ALLSELECTED('dim_delay_bucket'[BucketName])))` | `%` | `dim_delay_bucket[BucketName]`, `fact_flight` | Phân bố 5 mức độ trễ (`EX01-07`) |
| 25 | `Median ArrDelayMinutes` | Trung vị độ trễ hạ cánh (đối chiếu với Mean & P95 để thấy độ lệch phải) | `CALCULATE(MEDIAN('fact_flight'[ArrDelayMinutes]), 'fact_flight'[IsArrOTPEligible] = TRUE())` | Phút | `fact_flight[ArrDelayMinutes]` | Hãng hàng không (`DL05-08`, `AL03-01`) |
| 26 | `Cause Cumulative Share (%)` | Tỷ trọng % lũy kế của 5 nguyên nhân chậm chuyến theo tổng phút (Pareto) | `SUMX(FILTER(ALLSELECTED('dim_delay_cause'[CauseNameVI]), [Total Delay Cause Minutes] >= curMins), [Total Delay Cause Minutes]) / totalMins` | `%` | `fact_delay_cause[DelayMinutes]`, `dim_delay_cause` | Biểu đồ Pareto nguyên nhân (`DL05-07`) |

---

### 7.2. Chốt danh mục Dashboard

Hệ thống chốt gồm **6 Dashboard chuyên đề** (39 biểu đồ, 36 thẻ KPI, 31 Slicer). Việc chọn **6 trang** (thay vì chia nhỏ 8–10 trang) bám sát đúng 6 chủ điểm nghiệp vụ của dữ liệu khai thác chuyến bay, đảm bảo **mỗi trang giải quyết trọn vẹn 1 nhóm đối tượng/vấn đề mà không lặp lại biểu đồ giữa các trang**:

| STT | Mã & Tên Dashboard | Số KPI | Số Chart | Số Slicer | Mục đích cốt lõi | Nhóm người dùng mục tiêu |
|---|---|---:|---:|---:|---|---|
| 1 | **`EX-01`: Tổng quan Hoạt động Chuyến bay** *(1280×960)* | 6 | 8 | 6 | Theo dõi sức khỏe toàn mạng bay: sản lượng, hoàn thành & `Arrival OTP`, cơ cấu thời gian, hiệu suất `AirTime`, phân bố 5 mức trễ (`DimDelayBucket`), khung giờ (`DayPart`), tương quan trễ & chuyển hướng. | Ban Giám đốc Điều hành (C-Level / Executive) |
| 2 | **`AP-02`: Hiệu suất Khai thác Sân bay** *(1280×720)* | 6 | 6 | 5 | Đánh giá tải sân bay, phân hạng ABC 351 sân bay (80/20), điểm nghẽn mặt đất (`TaxiOut`/`TaxiIn`), áp lực lưu lượng giờ (`Bin 10`) và tác động thời tiết. | Trung tâm Điều hành Khai thác (OCC) & Quản lý Cảng |
| 3 | **`AL-03`: Đánh giá Năng lực Hãng Hàng không** *(1280×720)* | 6 | 6 | 4 | Đối sánh 14 hãng theo 3 nhóm (`Mainline / Low-cost / Regional`) về thị phần, Top 3 OTP, ổn định theo tháng, tốc độ & rủi ro lỗi hãng. | Quản trị Chất lượng (QA), Đối sánh Hãng & Điều hành |
| 4 | **`NW-04`: Phân tích Mạng lưới Tuyến bay** *(1280×720)* | 6 | 5 | 5 | Phân tích Top tuyến trục chính, dòng chảy liên vùng (`Sankey`), OTP liên vùng, tuyến gián đoạn và cấu trúc theo nhóm cự ly. | Bộ phận Kế hoạch Lịch bay & Mạng lưới (Network) |
| 5 | **`DL-05`: Phân tích Chuyên sâu Điểm trễ** *(1280×960)* | 6 | 8 | 6 | Giải phẫu 5 nguyên nhân trễ gốc (`Primary Cause`), Pareto tổng phút & % lũy kế, ma trận tần suất × độ nặng, phân phối lệch phải Mean/Median/P95 và đào sâu `Carrier/Late Aircraft`, `NAS`, `Weather`. | Chuyên viên Phân tích Vận hành & Kiểm soát Đúng giờ |
| 6 | **`DS-06`: Dữ liệu Hủy chuyến và Chuyển hướng** *(1280×720)* | 6 | 6 | 5 | Điều tra lý do hủy (`dim_cancellation`), hiệu ứng hủy dồn cuối ngày/ngày lễ, ngưỡng khủng hoảng theo ngày và sân bay đích chuyển hướng. | Quản trị Rủi ro Khai thác & Điều phối Khủng hoảng OCC |
| | **Tổng cộng (6 Dashboard)** | **36** | **39** | **31** | | |

---

### 7.3. Thiết kế Storytelling cho từng Dashboard

Toàn bộ hệ thống tuân thủ mạch kể chuyện **Top-Down 4 bước: Câu hỏi → Phát hiện → Giải thích → Hành động**:

```mermaid
flowchart LR
    Q["1. CÂU HỎI\n(Banner + KPI Cards)"] --> F["2. PHÁT HIỆN\n(Biểu đồ tổng quan / Xu hướng)"]
    F --> E["3. GIẢI THÍCH\n(Heatmap / Scatter / Phân tách nguyên nhân)"]
    E --> A["4. HÀNH ĐỘNG\n(Top điểm nghẽn / Cây điều tra Decomposition Tree)"]
```

| Dashboard | Mạch Storytelling: Câu hỏi → Phát hiện → Giải thích → Hành động |
|---|---|
| **`EX-01` (Tổng quan)** | **Câu hỏi:** Toàn mạng bay 6 tháng qua vận hành ổn định không? → **Phát hiện (`EX01-01`, `EX01-04`, `EX01-07`):** Hoàn thành 98,56%, `Arrival OTP` 77,29% (60,22% đến sớm, 22,71% trễ ≥15p), nhưng OTP rơi mạnh từ 91,12% sáng sớm xuống 68,17% buổi tối (`EX01-03`, `EX01-08`) → **Giải thích (`EX01-06`, `EX01-02`, `EX01-05`):** Chặng ngắn tốn 30–40% cho lăn bánh, chặng dài bù giờ tốt hơn, độ trễ đi kéo theo trễ đến → **Hành động:** Điều chỉnh giờ dự phòng (`Block Time`) cho chặng ngắn và khung chiều–tối. |
| **`AP-02` (Sân bay)** | **Câu hỏi:** Tắc nghẽn mặt đất xảy ra ở đâu và khi nào? → **Phát hiện (`AP02-06`, `AP02-01`, `AP02-02`):** Quy luật 80/20 (Nhóm A gồm ~55 sân bay gánh 80,24% lưu lượng, dẫn đầu bởi `ATL, DFW, DEN, ORD`), có độ lệch Dep/Arr OTP → **Giải thích (`AP02-03`, `AP02-04`, `AP02-05`):** Lưu lượng vượt 50–60 chuyến/giờ (Bin 10) và ngày thời tiết xấu làm `TaxiOut` tăng mạnh gấp đôi `TaxiIn` → **Hành động:** San tải khung giờ cao điểm (slot smoothing) tại các Hub Nhóm A và chuẩn bị phương án kéo đẩy khi có cảnh báo thời tiết. |
| **`AL-03` (Hãng bay)** | **Câu hỏi:** Nhóm hãng nào và hãng nào vận hành hiệu quả nhất? → **Phát hiện (`AL03-03`, `AL03-01`):** 3 nhóm `Mainline / Low-cost / Regional` phân hóa rõ rệt về thị phần và Top 3 OTP → **Giải thích (`AL03-05`, `AL03-02`):** Một số hãng ổn định cả 6 tháng, tốc độ bay phụ thuộc mạnh vào cự ly khai thác → **Hành động (`AL03-04`, `AL03-06`):** Tập trung cải thiện kiểm soát nội bộ với nhóm hãng có `Carrier Cancellation Rate` cao bất thường. |
| **`NW-04` (Mạng lưới)** | **Câu hỏi:** Dòng chảy mạng lưới tập trung ở đâu và tuyến nào dễ tắc? → **Phát hiện (`NW04-02`, `NW04-01`):** Lưu lượng liên vùng tập trung mạnh vào một số trục chính và Top 5 tuyến đổi thứ hạng vào mùa lễ → **Giải thích (`NW04-03`, `NW04-05`):** Hành lang gắn với vùng *Northeast* có OTP thấp hơn, tỷ lệ trễ khác biệt theo nhóm cự ly → **Hành động (`NW04-04`):** Bổ sung tàu bay dự bị cho Top 5 tuyến có `Disrupted Flights` cao nhất. |
| **`DL-05` (Điểm trễ)** | **Câu hỏi:** Đâu là nguyên nhân gốc gây trễ nhiều nhất và nặng nhất? → **Phát hiện (`DL05-07`, `DL05-01`, `DL05-06`):** Pareto khẳng định `Late Aircraft` (39,93%) + `Carrier` (32,48%) = **72,41%** tổng phút trễ; `Weather` hiếm nhưng nặng nhất (~73p/chuyến) → **Giải thích (`DL05-08`, `DL05-03`, `DL05-02`, `DL05-04`, `DL05-05`):** Phân phối lệch phải mạnh (`Median = 0` vs `Mean = 17,65` vs `P95 = 92p`), phân tách rõ lỗi dây chuyền theo hãng, nút cổ chai `NAS` ở sân bay đích (`EWR, LGA, JFK, SFO`) và mùa bão/tuyết → **Hành động:** Tăng thời gian quay đầu (*turnaround buffer*) để cắt đứt chuỗi `Late Aircraft`. |
| **`DS-06` (Hủy & Chuyển hướng)** | **Câu hỏi:** Khi nào và vì sao xảy ra hủy/chuyển hướng hàng loạt? → **Phát hiện (`DS06-01`, `DS06-02`, `DS06-03`):** Bóc tách tỷ trọng lý do hủy, phát hiện hiệu ứng hủy dồn vào khung giờ tối & ngày lễ → **Giải thích (`DS06-04`, `DS06-05`):** Khi độ trễ TB toàn mạng vượt ngưỡng ~20–25p/ngày, hủy & chuyển hướng cùng bùng nổ tại Top 10 sân bay đích → **Hành động (`DS06-06`):** Dùng Decomposition Tree truy vết tức thời từng sự cố và kích hoạt kịch bản ứng phó sớm tại OCC. |

---

### 7.4. Hoàn thiện tiêu đề và điều hướng

1. **Quy chuẩn đặt tiêu đề nhất quán:**
   * **Banner đầu trang (`1248 × 46 px`, nền `#0F172A`, chữ trắng bold `14 pt`):** Ghi rõ Mã trang + Tên chủ đề bằng tiếng Việt in hoa (VD: `EX-01: TỔNG QUAN HOẠT ĐỘNG CHUYẾN BAY`, `AL-03: ĐÁNH GIÁ NĂNG LỰC HÃNG HÀNG KHÔNG`).
   * **Tiêu đề từng biểu đồ (`fontSize: 10 pt`, nền `#F1F5F9`, căn trái):** Theo cú pháp `[Mã Chart] – [Nội dung trả lời câu hỏi]` (VD: `AP02-03 – Tương quan giữa lưu lượng chuyến bay cất cánh theo giờ và thời gian lăn bánh`), giúp người xem đọc lướt tiêu đề là hiểu ngay mục đích chart.
2. **Bố cục lưới đồng nhất trên cả 6 trang (4 trang chuẩn `1280 × 720 px`, 2 trang chuyên sâu `EX-01` & `DL-05` mở rộng dọc `1280 × 960 px` thêm hàng thứ 3):**
   * `Y = 8..54`: Thanh Banner tiêu đề trang.
   * `Y = 58..122`: Thanh **Slicer** bộ lọc ngang (riêng Slicer `Date Range Between` được tự động mở rộng để hiển thị trọn vẹn 2 ô `Từ ngày – Đến ngày` song song không bị cắt).
   * `Y = 128..204`: Hàng **6 Thẻ KPI Cards** tóm tắt chỉ số trọng yếu của trang.
   * `Y = 212..704`: Khu vực **Lưới biểu đồ 2×3** (mỗi ô `410 × 240 px`, khoảng cách đều `10 px`, bo góc `6 px`, viền `#CBD5E1`). Riêng `EX-01` và `DL-05` có thêm hàng 3 (`Y = 714..950`, 2 biểu đồ `618 × 236 px`).
3. **Điều hướng giữa các trang (Navigation):**
   * Thanh Tab trang phía dưới được mã hóa theo thứ tự luồng phân tích `EX-01 → AP-02 → AL-03 → NW-04 → DL-05 → DS-06`.
   * Có thể bổ sung **Page Navigator** (*Insert → Buttons → Navigator → Page navigator*) đặt gọn trên thanh Banner (ẩn trang Tooltip `TT_Daily_OTP`) và nút **Reset Filters** (Bookmark) để chuyển trang bằng 1 click như ứng dụng web.

---

### 7.5. Sử dụng biểu đồ đa dạng và đúng mục đích

Dự án sử dụng **15 loại trực quan khác nhau** (tránh đơn điệu, mỗi loại bám đúng bản chất dữ liệu và câu hỏi phân tích):

| Loại biểu đồ | Biểu đồ áp dụng | Lý do chọn đúng mục đích | Nhận xét ngắn tiêu biểu (Slide Takeaway) |
|---|---|---|---|
| **Line & Stacked Column** | `EX01-01` | Chồng 2 phần cộng gộp (`Thực hiện + Hủy = Tổng`) kèm 2 đường `%` (`Completion Factor` & `Arrival OTP`) trên trục phụ. | *Hoàn thành đạt 98,56%, `Arrival OTP` đạt 77,29%; tháng 9 cao nhất và tháng 7/11 giảm sâu.* |
| **Line & Clustered Column** | `EX01-02`, `EX01-04`, `EX01-08`, `AP02-05`, `AP02-06`, `AL03-02`, `AL03-06`, `NW04-05`, `DL05-03`, `DL05-07` | So sánh 1–2 chỉ số dạng cột với 1 chỉ số khác đơn vị (`%` lũy kế Pareto, `Arrival OTP`, số sân bay ABC, `AirTime Variance`) trên trục phải. | *Pareto `Late Aircraft + Carrier = 72,41%`; Nhóm A (~55 sân bay) chiếm 80,24% chuyến; OTP rơi từ 91,12% sáng sớm xuống 68,17% tối.* |
| **Clustered Column** | `EX01-07`, `DL05-08` | Biểu diễn phân bố rời rạc theo thứ tự mức độ (`DimDelayBucket`) và so sánh cụm 3 thống kê phân phối (`Mean / Median / P95`). | *60,22% chuyến đến sớm; `Median = 0` nhưng `P95 = 92` phút khẳng định đuôi trễ lệch phải mạnh.* |
| **100% Stacked Bar** | `EX01-06` | So sánh **tỷ trọng %** 3 cấu phần thời gian (`TaxiOut / AirTime / TaxiIn`) trên cùng thang 100%. | *Chặng ngắn tốn 30–40% thời gian cho lăn bánh mặt đất; chặng dài `AirTime` chiếm >85%.* |
| **Clustered Bar** | `AP02-02`, `AL03-01`, `AL03-04`, `DL05-02`, `DS06-05` | Xếp hạng và so sánh trực tiếp nhãn chữ dài (tên hãng, mã sân bay, nhóm hãng) dễ đọc theo chiều ngang. | *Trong mỗi nhóm hãng (`Mainline/Low-cost/Regional`), khoảng cách OTP giữa Top 1 và nhóm Others lên tới 6–8 điểm %.* |
| **Stacked Column** | `DS06-02` | So sánh quy mô tổng hủy qua từng tháng đồng thời thấy cấu phần 4 lý do hủy bên trong. | *Hủy do Thời tiết tăng đột biến vào các tháng bão, trong khi hủy do Hãng duy trì ổn định quanh năm.* |
| **Line Chart** | `AP02-01`, `DL05-05` | Theo dõi xu hướng liên tục qua thời gian cho nhiều chuỗi (Top sân bay, các vùng). | *4 Mega-hub (`ATL, DFW, DEN, ORD`) dẫn đầu áp đảo; trễ thời tiết dịch chuyển từ South (hè) sang Midwest/Northeast (đông).* |
| **Stacked Area** | `NW04-04`, `DL05-01` | Thể hiện sự dịch chuyển cơ cấu tỷ lệ 5 nguyên nhân trễ và tích lũy gián đoạn liên tục theo tháng. | *`Late Aircraft` và `Carrier` chiếm trên 60% tổng số chuyến trễ chính xuyên suốt 6 tháng.* |
| **Ribbon Chart** | `NW04-01` | Trực quan hóa sự **thay đổi thứ hạng (Ranking)** của Top 5 tuyến bay đông nhất qua từng tháng. | *Các tuyến trục `LGA ↔ ORD`, `JFK → LAX`, `LAX ↔ SFO` liên tục hoán đổi vị trí Top 1–5 theo mùa.* |
| **Sankey Chart (Microsoft)** | `NW04-02` | Biểu diễn **dòng chảy mạng lưới** (`OriginRegion → DestRegion`) với độ dày tỷ lệ lưu lượng. | *Dòng chảy nội vùng South và trục South ↔ Northeast chiếm tỷ trọng lớn nhất toàn mạng.* |
| **Treemap** | `AL03-03` | Hiển thị **phân cấp 2 tầng** (`CarrierType → AirlineCode`) và thị phần theo diện tích hình chữ nhật. | *Nhóm `Mainline` dẫn đầu thị phần, theo sau là `Low-cost` (dẫn dắt bởi `WN`) và `Regional` (`OO`).* |
| **Matrix (Heatmap)** | `EX01-03`, `AP02-04`, `AL03-05`, `NW04-03`, `DL05-04`, `DS06-03` | Soi điểm nóng 2 chiều (Thứ × Giờ, Thời tiết × Giờ, Hãng × Tháng, Vùng × Vùng) bằng dải màu chuyển sắc. | *Khung giờ chiều–tối và ngày thời tiết xấu/ngày lễ tạo ra các vùng màu đậm cảnh báo rõ rệt.* |
| **Scatter Chart** | `EX01-05`, `AP02-03`, `DL05-06`, `DS06-04` | Phân tích tương quan 2 biến số + kích thước biến thứ 3 (bong bóng) và ma trận 4 góc phần tư. | *`Weather` ít xảy ra nhưng nặng nhất (~73p/chuyến); ngày có `Avg ArrDelay > 20p` bùng nổ hủy & chuyển hướng.* |
| **Donut Chart** | `DS06-01` | Tóm tắt nhanh tỷ trọng 4 lý do hủy chuyến (ít nhóm, dễ nhìn tỷ lệ tức thì). | *Thời tiết và Lỗi hãng là 2 lý do hủy chi phối phần lớn tổng số chuyến hủy.* |
| **Decomposition Tree** | `DS06-06` | Cây phân rã AI tương tác 5 tầng giúp tự do truy vết nguyên nhân gốc. | *Cho phép khoan thẳng từ 1 lý do hủy → Vùng → Nhóm hãng → Hãng → Sân bay cụ thể trong 3 click.* |

---

### 7.6. Chuẩn hóa định dạng số liệu

Toàn bộ 77 DAX Measures và các visual trong `FlightDWH_Dashboard.pbip` được chuẩn hóa thống nhất theo bộ quy tắc sau:

| Nhóm chỉ số | Định dạng chuẩn (`formatString`) | Hiển thị trên KPI Card / Trục | Ví dụ hiển thị thực tế |
|---|---|---|---|
| **Số lượng đếm** (Chuyến bay, Tuyến, Hãng, Sân bay, Khung giờ $n$) | `#,##0` | Dùng dấu phẩy hàng nghìn; trên KPI Card & trục lớn rút gọn `K` (nghìn), `M` (triệu) | `4M` / `3,982,410` · `6,695` tuyến · `15` hãng |
| **Tổng khoảng cách & Tổng phút trễ lớn** | `#,##0` | Rút gọn `M` (triệu), `bn` (tỷ) trên thẻ KPI | `3bn` dặm · `12.4M` phút |
| **Tỷ lệ phần trăm (`OTP`, `Del15`, `Cancel`, `Diversion`, `Share`)** | `0.00%` *(hoặc `0.0%` trên Data Label nhỏ)* | Luôn có ký hiệu `%`, thống nhất 2 chữ số thập phân ở KPI/Bảng | `77.29%` · `1.44%` · `0.29%` |
| **Chỉ số trung bình & Trung vị** (`Avg TaxiOut`, `Avg Delay`, `Avg Speed`, `Variance`) | `0.0` | Thống nhất 1 chữ số thập phân, kèm đơn vị `(min)` / `(mph)` trong tiêu đề | `18.7` phút · `409.6` mph · `-4.9` phút |
| **Thời gian** | `dd/MM/yyyy` (Slicer ngày), `YYYY-MM` (Trục tháng) | Tránh nhầm lẫn ngày/tháng kiểu Mỹ; sắp xếp theo khóa số `DateKey` / `YearMonth` | `01/07/2025 – 31/12/2025` · `2025-07` |

---

### 7.7. Thêm cảnh báo và định dạng có điều kiện bằng DAX

Hệ thống áp dụng **4 cơ chế cảnh báo & định dạng có điều kiện trực quan**:

1. **Tô màu Heatmap tự động (`FillRule` – `linearGradient2`) trên 6 bảng Matrix:**
   * Tự động gắn dải màu chuyển sắc từ xanh nhạt (`#EFF6FF`) → xanh đậm (`#3B82F6`) theo từng ô giá trị (`dataViewWildcard: matchingOption = 1`, chỉ tô ô dữ liệu và giữ dòng Total sạch sẽ) cho các bảng `EX01-03`, `AP02-04`, `AL03-05`, `NW04-03`, `DL05-04`, `DS06-03`.
2. **Đường ngưỡng cảnh báo chuẩn (Target / Quadrant Lines):**
   * Đường mục tiêu đỏ nét đứt **`80%` (`0.8`)** trên biểu đồ OTP (`AL03-01`, `AP02-02`) → hãng/sân bay nằm bên trái đường đỏ lập tức bị nhận diện là **dưới chuẩn ngành**.
   * Cặp đường trung bình **Average Line (trục X & trục Y)** trên `DL05-06` chia 4 góc phần tư rủi ro (*Cấp bách / Đột biến / Thường xuyên / Thấp*).
3. **Nhãn phân nhóm & màu sắc có điều kiện bằng DAX (đã cài đặt trong mô hình):**
   * **Cảnh báo mức độ thời tiết (`WeatherCondition`):** Phân 3 ngưỡng `0 phút` (Tốt) / `1–120 phút` (Xấu nhẹ) / `> 120 phút` (Bão/Nghiêm trọng).
   * **Nhãn Custom Data Label (`OTP Bar Label`) & Chấm màu nhóm hãng (`AirlineLabeled`):** Hiển thị trực tiếp `DL (81.4%)`, `Others (73.5%)` trên đầu cột và chấm màu `🔵 Mainline / 🟣 Low-cost / 🟠 Regional` trên Matrix.
   * **Cảnh báo màu ngày lễ/cuối tuần (`DayType Color`):**
     ```DAX
     DayType Color =
     IF(
         HASONEVALUE('dim_date'[FullDate]),
         SWITCH(SELECTEDVALUE('dim_date'[DayType]),
             "Ngày lễ (Holiday)", "#EF4444",
             "Cuối tuần (Weekend)", "#F59E0B",
             "#3B82F6"),
         "#2563EB"
     )
     ```
4. **Measure cảnh báo ngưỡng OTP & biến động theo tháng (mở rộng gắn trực tiếp lên KPI Card / Bảng):**
   ```DAX
   OTP Alert Status =
   VAR otp = [Arrival OTP (%)]
   RETURN
   SWITCH(
       TRUE(),
       otp >= 0.80, "🟢 Đạt chuẩn (>= 80%)",
       otp >= 0.72, "🟡 Cảnh báo (72% - 80%)",
       "🔴 Nghiêm trọng (< 72%)"
   )
   ```
   ```DAX
   Arrival OTP MoM (pp) =
   VAR curOTP = [Arrival OTP (%)]
   VAR prevOTP = CALCULATE([Arrival OTP (%)], DATEADD('dim_date'[FullDate], -1, MONTH))
   RETURN IF(NOT ISBLANK(prevOTP), (curOTP - prevOTP) * 100)
   ```
   *(Giải thích: `OTP Alert Status` gắn màu/trạng thái cảnh báo theo chuẩn 80% DOT; `Arrival OTP MoM (pp)` đo mức tăng/giảm điểm phần trăm so với tháng liền trước để gắn mũi tên ▲ xanh / ▼ đỏ.)*

---

### 7.8. Tích hợp Slicer và Drill-down (Minh họa kịch bản OLAP)

#### Cấu trúc Slicer & Phân cấp Drill-down
* **31 Slicer đồng bộ (`Sync Slicers`):** Mọi trang đều có thanh Slicer `Thời gian (dim_date[FullDate] – Between)` đồng bộ xuyên suốt, kết hợp các Slicer đặc thù từng trang (`CarrierType`, `AirlineName`, `OriginCode`, `DestCode`, `DayPart`, `GroupName`, `CauseGroupVI`, `ReasonNameVI`, `IsHoliday`).
* **Các phân cấp Drill-down đã thiết kế:**
  * Thời gian: `YearMonth` → `FullDate` (trên `DS06-02` / `EX-01`).
  * Hãng bay: `CarrierType` → `AirlineLabeled` (trên Matrix `AL03-05`) và `CarrierType` → `AirlineCode` (trên Treemap `AL03-03`).
  * Thời tiết & Ngày: `WeatherCondition` → `Day` (trên Matrix `AP02-04`).
  * Phân rã đa chiều tự do: `Decomposition Tree` 5 tầng (`DS06-06`).

#### Minh họa kịch bản thao tác OLAP thực tế (5 bước)
1. **Roll-up (Tổng quan):** Mở `EX-01`, xem tổng thể 6 tháng thấy trên `EX01-01` & `EX01-04` tháng **`2025-07`** và **`2025-12`** có tỷ lệ hủy và chuyển hướng tăng cao nhất, còn `EX01-03` cho thấy khung **Chiều – Tối** có OTP thấp nhất.
2. **Slice (Cắt lát 1 chiều):** Chuyển sang `AL-03`, click vào khối **`Mainline`** trên Treemap `AL03-03` để lọc toàn trang chỉ còn nhóm hãng truyền thống.
3. **Dice (Cắt khối nhiều chiều):** Chuyển sang `AP-02`, chọn Slicer `Thời gian = 01/12/2025 – 31/12/2025` + `Sân bay đi = ORD` → đối chiếu trên `AP02-04` giữa `WeatherCondition = 3. Thời tiết xấu nặng / Bão` và `DayPart = Buổi tối`.
4. **Drill-down (Khoan sâu chi tiết):** Bấm dấu **`+`** ở dòng `3. Thời tiết xấu nặng / Bão` trên `AP02-04` để mở xuống từng ngày cụ thể (`Day`), hoặc chuyển sang `DS06-06` (**Decomposition Tree**) bấm `+` theo nhánh `Thời tiết → Midwest → Mainline → Hãng cụ thể → ORD`.
5. **Pivot (Xoay chiều):** Trên các bảng Matrix Heatmap (`AL03-05`, `DL05-04`, `NW04-03`), đổi góc nhìn chéo giữa *Hãng × Tháng*, *Sân bay Đích × Tháng*, và *Vùng Đi × Vùng Đến* để xác nhận điểm nghẽn có tính hệ thống hay cục bộ.

---

### 7.9. Bổ sung phân tích thời gian

1. **Phân tích Xu hướng (Trend Analysis):**
   * Theo dõi diễn biến liên tục 6 tháng (`2025-07 → 2025-12`) trên `EX01-01` (Sản lượng & Hoàn thành), `EX01-04` (Chuyển hướng), `AP02-01` (Top 15 Sân bay), `NW04-01` (Thứ hạng Top 5 tuyến), `NW04-04` (Tuyến gián đoạn), `DL05-01` (Cơ cấu 5 nguyên nhân trễ), `DL05-05` (Trễ thời tiết theo vùng), `DS06-02` (Lý do hủy).
2. **Phân tích Tính mùa vụ & Chu kỳ (Seasonality):**
   * **Chu kỳ mùa (6 tháng):** So sánh rõ 3 giai đoạn thời tiết/nhu cầu — **Cao điểm hè & bão dông (Tháng 7–8)** → **Mùa thu ổn định (Tháng 9–10, OTP đạt đỉnh ~83%)** → **Cao điểm lễ Thanksgiving/Christmas & bão tuyết (Tháng 11–12, OTP sụt và hủy tăng)**.
   * **Chu kỳ tuần & Ngày lễ:** Phân tích `DayOfWeek` (`EX01-03`) và `DayType` (`Ngày lễ / Cuối tuần / Ngày thường` trên `DS06-03`).
   * **Chu kỳ trong ngày (Intraday):** Phân tích `DayPart` (`Sáng sớm / Buổi sáng / Buổi chiều / Buổi tối`) và lưu lượng từng giờ (`OriginHourlyFlightCount` trên `AP02-03`), làm nổi bật hiệu ứng tích tụ trễ và hủy dồn vào buổi tối.
3. **Phân tích Tăng trưởng theo kỳ (MoM – Month-over-Month):**
   ```DAX
   Flights MoM (%) =
   VAR curF = [Total Flights]
   VAR prevF = CALCULATE([Total Flights], DATEADD('dim_date'[FullDate], -1, MONTH))
   RETURN DIVIDE(curF - prevF, prevF)
   ```
4. **Đánh giá về Dự báo (Forecasting):**
   * Trong phạm vi hiện tại, chuỗi dữ liệu bao phủ **6 tháng (`07/2025 – 12/2025`)** — chưa đủ chu kỳ tối thiểu 12–24 tháng để thuật toán *Exponential Smoothing* của Power BI nhận diện chính xác tính mùa vụ lặp lại theo năm (nếu ép bật Forecast trên 6 tháng sẽ dễ dự báo lệch xu hướng vào Tháng 1–2). Do đó dự án ưu tiên **phân tích xu hướng + ngưỡng cảnh báo thực tế**, và thiết kế sẵn trục thời gian `FullDate` (Continuous) để có thể bật ngay tính năng **Analytics → Forecast** của Power BI ngay khi Kho dữ liệu được nạp bổ sung đủ ≥ 2 năm dữ liệu.

---

### 7.10. Sử dụng Drill-through và Tooltip

Hệ thống tích hợp **2 lớp giải thích sâu** giúp giữ giao diện 6 trang gọn gàng nhưng vẫn giàu chi tiết khi cần tra cứu:

1. **Lớp 1 — Rich Tooltips & Report Page Tooltip (Giải thích tức thì khi rê chuột):**
   * **Rich Tooltips (đã tích hợp sẵn):** Mỗi biểu đồ đều bổ sung các chỉ số bối cảnh trong ô `Tooltips` (VD: `NW04-05` hiển thị thêm `Total Routes`, `Arrival OTP`, `Avg ArrDelay`, `Avg DepDelay`, `Avg Distance`; `AL03-01` hiển thị danh sách hãng `Airlines In Group`; `DS06-04` hiển thị `Cancelled Flights`, `Diversion Rate (%)`, `Non-Cancelled Flights`).
   * **Report Page Tooltip (`TT_Daily_OTP` — thiết kế mở rộng cho biểu đồ theo Tháng):**
     * Tạo trang ẩn `TT_Daily_OTP` (bật **Page information → Allow use as tooltip = On**, kích thước `480 × 260 px`), đặt biểu đồ `Clustered Column Chart` với `X = dim_date[Day]`, `Y = Arrival OTP (%)`, `Legend = dim_date[DayType]` (Đỏ = Ngày lễ, Cam = Cuối tuần, Xanh = Ngày thường).
     * Gắn vào biểu đồ chính (**General → Tooltips → Type: Report page → Page: `TT_Daily_OTP`**).
     * **Cách người xem truy cập:** Chỉ cần **rê chuột (hover)** lên bất kỳ cột tháng nào (VD: `2025-11` hoặc `2025-12`) → cửa sổ pop-up tự động bật ra cho thấy chi tiết đúng giờ của cả 30–31 ngày trong tháng đó cùng ngày lễ nổi bật.
2. **Lớp 2 — Trang Drill-through Chi tiết (`DT_Detail_Profile`):**
   * Tạo trang ẩn **Drill-through** kéo `dim_airline[AirlineName]` hoặc `dim_origin_airport[OriginCode]` vào mục **Add drill-through fields here** (tự sinh nút **Back ⬅** quay lại trang trước), hiển thị hồ sơ chi tiết gồm: bảng các chuyến/tuyến trọng điểm, cơ cấu 5 nguyên nhân trễ và 4 lý do hủy của riêng đối tượng đó.
   * **Cách người xem truy cập:** **Chuột phải** vào bất kỳ thanh hãng bay (trên `AL-03`) hoặc sân bay (trên `AP-02` / `DS06-05`) → chọn **Drill through → `DT_Detail_Profile`** để xem hồ sơ chi tiết, sau đó bấm **Ctrl + Click nút ⬅ Back** để quay lại.

---

### 7.11. Publish Dashboard lên Web (Power BI Service)

#### Quy trình xuất bản chuẩn
1. **Chuẩn bị trước khi Publish:**
   * Đảm bảo file `FlightDWH_Dashboard.pbip` đã lưu đầy đủ dữ liệu trong `cache.abf` (Import Mode), kiểm tra toàn bộ 39 biểu đồ hiển thị sạch không có lỗi.
   * Đăng nhập tài khoản tổ chức/trường học (*Microsoft 365 / Entra ID*) trên góc trên phải Power BI Desktop.
2. **Publish lên Power BI Service:**
   * Bấm **Home → Publish** → chọn Workspace đích (VD: `My Workspace` hoặc Workspace dự án) → chờ đồng bộ Semantic Model & Report lên `https://app.powerbi.com`.
3. **Chia sẻ & Nhúng Web (Publish to Web / Share Link):**
   * **Chia sẻ nội bộ có kiểm soát (khuyên dùng):** Mở Report trên Power BI Service → bấm **Share** → cấp quyền *Viewer* cho giảng viên / thành viên nhóm.
   * **Công khai dạng link web / nhúng slide (nếu Tenant Admin cho phép):** Vào **File → Embed report → Publish to web (public)** → sao chép đường link công khai hoặc mã `<iframe>` để trình chiếu trực tiếp trên trình duyệt.
4. **Kiểm tra quyền truy cập & An toàn dữ liệu:**
   * **Tuân thủ dữ liệu công khai:** Bộ dữ liệu chuyến bay BTS/DOT là dữ liệu thống kê hàng không công khai, **không chứa thông tin định danh cá nhân (PII)** hay dữ liệu tài chính nhạy cảm nên hoàn toàn an toàn khi trình chiếu/chia sẻ học thuật.
   * **Lưu ý làm mới dữ liệu (Refresh):** Vì dữ liệu đang nạp ở chế độ **Import Mode**, báo cáo đã mang sẵn ảnh chụp dữ liệu 6 tháng cuối 2025 khi Publish (xem được ngay trên web không cần mở SQL Server). Nếu muốn bật **Scheduled Refresh** tự động từ SQL Server nội bộ (`localhost\FlightDWH`), cần cài đặt thêm **On-premises Data Gateway**.

---

### 7.12. Kiểm thử Dashboard, Mã nguồn & Hướng dẫn Mở / Chạy

#### A. Bảng kết quả kiểm thử hệ thống (QA Checklist)
| Hạng mục kiểm thử | Nội dung kiểm tra thực tế | Kết quả & Xử lý |
|---|---|---|
| **1. Kiểm thử mô hình & DAX** | Kiểm tra cú pháp 77 DAX Measures & 13 Calculated Columns trên `.tmdl`; tránh vòng lặp phụ thuộc (circular dependency) và lỗi tham chiếu cột. | ✅ **Đạt:** Đã chuyển `OriginHourlyFlightCount` / `DestHourlyFlightCount` / `WeatherCondition` / `IsPrimaryCause` sang dùng `REMOVEFILTERS(...)` (0 vòng lặp); sửa triệt để lỗi tên cột và lỗi thừa dấu cách `"AirlineLabeled "`. |
| **2. Kiểm thử không đếm trùng (Data Integrity)** | Kiểm tra tổng cơ cấu 5 nguyên nhân trễ trên `DL05-01` và cộng gộp `Non-Cancelled + Cancelled = Total Flights` trên `EX01-01`. | ✅ **Đạt:** Dùng cờ `IsPrimaryCause` có tie-breaker `MIN(DelayCauseKey)` đảm bảo mỗi chuyến trễ chỉ đếm đúng 1 nguyên nhân chính (tổng = 100%). |
| **3. Kiểm thử Visual & Formatting** | Kiểm tra hiển thị đủ 39 biểu đồ, Heatmap `FillRule` (`dataViewWildcard`), Slicer `Between` 2 ô ngày, Custom Visual `Sankey v3.4.5.0`, chống trùng `config.name`. | ✅ **Đạt:** Đã chống trùng ID visual (`EX01-06 → EX01-02`), bật màu Heatmap chuẩn trên cả 6 Matrix, gom khít 3 khối Treemap (`Mainline/Low-cost/Regional`). |
| **4. Kiểm thử bộ lọc & tương tác** | Kiểm tra lọc chéo (Cross-filtering) giữa Treemap/Donut/Bar với các chart cùng trang và Slicer ngày đồng bộ qua 6 trang. | ✅ **Đạt:** Bộ lọc ngày, hãng, sân bay, lý do hoạt động chính xác; đã kiểm tra Top N áp đúng lên chiều `RouteDirected`/`DestCode`/`OriginCode`. |
| **5. Kiểm thử tốc độ tải & dung lượng** | Đánh giá thời gian mở `.pbip` (3.554.943 dòng) với `cache.abf` và kiểm thử độ mượt khi lọc. | ✅ **Đạt:** Mô hình Star Schema dùng khóa số `int64` giúp phản hồi lọc nhanh; các Measure phức tạp (`MEDIANX`/`SUMMARIZE`) chạy ổn định ở mức tổng hợp Bin 10. |
| **6. Kiểm thử đồng bộ Web ↔ Power BI** | Kiểm thử chỉnh sửa trên Power BI Desktop (`Ctrl+S`), cập nhật thêm từ AutoPBI Studio và mở lại không bị mất chỉnh sửa thủ công. | ✅ **Đạt:** Cơ chế **Deep Property Merge** (`merge_with_existing_report`) và bảo toàn `.SemanticModel` giữ nguyên chỉnh sửa thủ công & trang Tooltip. |

#### B. Danh mục tệp bàn giao & Hướng dẫn mở / chạy

* **Thư mục sản phẩm chính:**
  1. **Dự án Power BI hoàn chỉnh (PBIR + TMDL):** `FlightDWH_Dashboard.pbip` (đi kèm `FlightDWH_Dashboard.Report/` gồm 119 file JSON PBIR hợp lệ và `FlightDWH_Dashboard.SemanticModel/` gồm 11 bảng, 77 DAX Measures, 13 Calculated Columns).
  2. **Cấu hình Blueprint & Schema:** `dist/AutoPBI_Studio_App/config/project_blueprint.json`, `custom_schema.json`, `custom_dax.json`.
  3. **Công cụ AutoPBI Studio (Windows App):** `dist/AutoPBI_Studio_App/AutoPBI_Studio.exe` và mã nguồn Python tại `src/`.
  4. **Script Python khám phá & thống kê Bin lưu lượng giờ:** xuất kết quả tại `Hourly_Traffic_Analysis/` (`Overall_Traffic_Statistics.csv`, `Airport_Traffic_Statistics.csv`, `Departure_Bin25/50/100.csv`).
  5. **Tài liệu báo cáo phân tích đầy đủ:** `Bao_Cao_Phan_Tich_Nghiep_Vu_DWH_BI.md`.

* **Hướng dẫn mở & chạy (2 cách):**
  * **Cách 1 — Mở trực tiếp Dashboard trên Power BI Desktop (khuyên dùng khi chấm bài / trình chiếu):**
    1. Cài đặt **Power BI Desktop** phiên bản mới nhất (hỗ trợ `.pbip` / TMDL).
    2. Nhấp đúp mở tệp **`FlightDWH_Dashboard.pbip`**.
    3. Toàn bộ 6 trang Dashboard (39 biểu đồ) và dữ liệu trong `cache.abf` sẽ tải sẵn ngay mà **không cần kết nối lại SQL Server** (nếu cần lưu bản gọn độc lập để gửi đi, dùng tính năng **💾 Lưu Dashboard Độc Lập** trong AutoPBI Studio hoặc **File → Save As**).
  * **Cách 2 — Chỉnh sửa / mở rộng Dashboard bằng AutoPBI Studio:**
    1. Chạy **`AutoPBI_Studio.exe`** (tự mở giao diện Web cục bộ).
    2. Chỉnh sửa biểu đồ ở **Tab 1**, thêm/sửa DAX Measure ở **Tab 3** (`💾 Lưu DAX & Measures`), thêm Calculated Column ở **Tab 6** (`💾 Lưu & Cập Nhật Schema`).
    3. Bấm **`1. Lưu & Sinh File Power BI`** (hoặc **`3. Lưu Thay Đổi & Mở Lại Power BI Desktop`**) — hệ thống tự động gộp thông minh với các chỉnh sửa trước đó trên Power BI Desktop.
