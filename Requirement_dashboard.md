# ĐẶC TẢ PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ DASHBOARD POWER BI
## Đề tài: Phân Tích Hoạt Động Khai Thác Chuyến Bay, Sân Bay, Hãng Hàng Không, Tuyến Bay Và Nguyên Nhân Chậm/Hủy Chuyến

---

## I. TỪ ĐIỂN DỮ LIỆU NGUỒN & PHÂN LOẠI THUỘC TÍNH (DATA DICTIONARY)

| Thuộc tính | Nhóm | Mô tả nghiệp vụ |
|---|---|---|
| Year | Dimension | Năm thực hiện chuyến bay (số nguyên 4 chữ số, ví dụ: 2023, 2024) |
| Quarter | Dimension | Quý trong năm (1 đến 4) |
| Month | Dimension | Tháng trong năm (1 đến 12) |
| DayofMonth | Dimension | Ngày trong tháng (1 đến 31) |
| DayOfWeek | Dimension | Ngày trong tuần (1 đến 7 hoặc Thứ 2 đến Chủ Nhật) |
| FlightDate | Date | Ngày bay (cột ngày chính để sinh bảng `Dim_Date` và đồng bộ thời gian) |
| Reporting_Airline | Dimension | Mã hãng hàng không thực hiện chuyến bay (tạo `Dim_Reporting_Airline` + Pareto ABC) |
| Flight_Number_Reporting_Airline | Dimension | Số hiệu chuyến bay thuộc hãng hàng không báo cáo |
| Origin | Dimension | Mã sân bay khởi hành (tạo `Dim_Origin` + Pareto ABC) |
| OriginCityName | Dimension | Tên thành phố có sân bay khởi hành |
| OriginState | Dimension | Bang / khu vực hành chính nơi sân bay khởi hành tọa lạc |
| Dest | Dimension | Mã sân bay đến dự kiến (tạo `Dim_Dest` + Pareto ABC) |
| DestCityName | Dimension | Tên thành phố có sân bay đến |
| DestState | Dimension | Bang / khu vực hành chính nơi sân bay đến tọa lạc |
| CRSDepTime | Dimension | Giờ khởi hành dự kiến theo lịch trình (định dạng HHMM hoặc HH:MM, dùng trích xuất khung giờ `DepHour`) |
| DepTime | Dimension | Thời điểm chuyến bay thực tế khởi hành |
| DepDelay | Measure | Độ trễ khởi hành (phút; có thể âm nếu khởi hành sớm hơn lịch trình) |
| DepDelayMinutes | Measure | Số phút trễ khởi hành so với lịch trình (thường chuẩn hóa >= 0 khi trễ) |
| DepDel15 | Flag | Cờ đánh dấu khởi hành trễ từ 15 phút trở lên (1: Có, 0: Không) |
| TaxiOut | Measure | Thời gian máy bay lăn bánh từ vị trí đỗ đến khi cất cánh (phút) |
| WheelsOff | Dimension | Thời điểm bánh máy bay rời mặt đất (cất cánh) |
| WheelsOn | Dimension | Thời điểm bánh máy bay chạm mặt đất khi hạ cánh |
| TaxiIn | Measure | Thời gian máy bay lăn bánh từ đường băng đến vị trí đỗ sau hạ cánh (phút) |
| CRSArrTime | Dimension | Giờ đến dự kiến theo lịch trình (định dạng HHMM hoặc HH:MM) |
| ArrTime | Dimension | Thời điểm chuyến bay thực tế đến nơi |
| ArrDelay | Measure | Độ trễ đến (phút; chênh lệch giữa giờ đến thực tế và giờ đến dự kiến) |
| ArrDelayMinutes | Measure | Số phút trễ đến so với lịch trình |
| ArrDel15 | Flag | Cờ đánh dấu chuyến bay đến trễ từ 15 phút trở lên (1: Có, 0: Không) |
| Cancelled | Flag | Trạng thái hủy chuyến (1: Bị hủy, 0: Không hủy) |
| CancellationCode | Dimension | Mã nguyên nhân hủy chuyến (A: Hãng hàng không, B: Thời tiết, C: Hệ thống hàng không quốc gia NAS, D: An ninh) |
| Diverted | Flag | Trạng thái chuyển hướng đến sân bay khác kế hoạch (1: Có, 0: Không) |
| CRSElapsedTime | Measure | Tổng thời gian chuyến bay dự kiến theo lịch trình (phút) |
| ActualElapsedTime | Measure | Tổng thời gian bay thực tế từ khi khởi hành đến khi đến nơi (phút) |
| AirTime | Measure | Thời gian máy bay thực sự ở trên không, không gồm thời gian lăn bánh (phút) |
| Distance | Measure | Khoảng cách giữa sân bay khởi hành và sân bay đến (dặm) |
| CarrierDelay | Measure | Thời gian trễ do nguyên nhân thuộc hãng hàng không (phút) |
| WeatherDelay | Measure | Thời gian trễ do điều kiện thời tiết (phút) |
| NASDelay | Measure | Thời gian trễ do hệ thống hàng không quốc gia / điều phối không lưu (phút) |
| SecurityDelay | Measure | Thời gian trễ do an ninh (phút) |
| LateAircraftDelay | Measure | Thời gian trễ do tàu bay thực hiện chuyến bay trước đến muộn ảnh hưởng chuyến sau (phút) |

---

## II. QUY TẮC LÀM SẠCH DỮ LIỆU (ETL CLEANING)

### 1. Xử lý định dạng kiểu dữ liệu (Data Type Standardization)
- **Ngày tháng (`FlightDate`)**: Ép kiểu chuẩn `Date` (`YYYY-MM-DD`). Nếu `FlightDate` trống nhưng có đủ `Year`, `Month`, `DayofMonth`, ghép thành ngày hợp lệ; nếu không thể tạo ngày hợp lệ thì loại bỏ bản ghi. Kiểm tra tính nhất quán giữa `FlightDate` và các cột `Year`, `Quarter`, `Month`, `DayofMonth`, `DayOfWeek`.
- **Giờ dạng số/chuỗi (`CRSDepTime`, `DepTime`, `WheelsOff`, `WheelsOn`, `TaxiOut`, `TaxiIn`, `CRSArrTime`, `ArrTime`)**: Chuẩn hóa chuỗi giờ 4 chữ số (ví dụ `530` -> `0530`, `2400` -> `0000` hoặc giờ hợp lệ `0000`–`2359`). Trích xuất 2 chữ số đầu (hoặc 1–2 chữ số đầu khi chuẩn hóa) làm khung giờ `DepHour` (`00`–`23`).
- **Mã định danh & địa danh (`Reporting_Airline`, `Origin`, `Dest`, `OriginCityName`, `OriginState`, `DestCityName`, `DestState`, `CancellationCode`)**: Trim khoảng trắng thừa, chuẩn hóa chữ hoa đối với mã sân bay/hãng/mã hủy (`UPPER(TRIM(...))`), chuẩn hóa tên thành phố/bang (`Title Case` / `TRIM`).
- **Cờ nhị phân (`DepDel15`, `ArrDel15`, `Cancelled`, `Diverted`)**: Ép kiểu số nguyên `0` hoặc `1`. Nếu giá trị là `True/False` hoặc `Y/N`, ánh xạ về `1/0`; nếu giá trị khác `{0, 1}` hoặc `NULL`, chuẩn hóa `0` khi không có sự kiện hoặc xử lý theo quy tắc thiếu dữ liệu bên dưới.
- **Các cột thời gian & khoảng cách (`DepDelay`, `DepDelayMinutes`, `ArrDelay`, `ArrDelayMinutes`, `TaxiOut`, `TaxiIn`, `CRSElapsedTime`, `ActualElapsedTime`, `AirTime`, `Distance`, `CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`)**: Ép kiểu số thực/số nguyên (`Numeric`), loại bỏ ký tự lạ, dấu phẩy phân cách hàng nghìn sai định dạng hoặc chuỗi văn bản lỗi.

### 2. Các dòng thông tin lỗi & dữ liệu vô lý cần xóa bỏ (Invalid / Impossible Records to Remove)
Cần loại bỏ hoặc cô lập vào bảng log lỗi trước khi nạp vào `Fact_Main` các dòng dữ liệu có tính chất vô lý vật lý/nghiệp vụ sau:
1. **Thiếu khóa/thông tin định danh cốt lõi**: Thiếu `FlightDate`, thiếu `Reporting_Airline`, thiếu `Origin` hoặc thiếu `Dest`, hoặc `Origin = Dest` (sân bay đi trùng sân bay đến trên cùng một chuyến bay hợp lệ).
2. **Dòng trùng lặp hoàn toàn (Exact Duplicates)**: Các bản ghi trùng 100% toàn bộ các trường (`FlightDate`, `Reporting_Airline`, `Flight_Number_Reporting_Airline`, `Origin`, `Dest`, `CRSDepTime`, `DepTime`, `ArrTime`...) do lỗi xuất/nạp dữ liệu nhiều lần.
3. **Giá trị âm ở các thuộc tính không thể âm**:
   - Xóa dòng nếu `Distance <= 0` hoặc `Distance > 15000` (dặm — vượt quá tầm bay thương mại thông thường/lỗi nhập liệu).
   - Xóa dòng nếu `CRSElapsedTime <= 0`, `ActualElapsedTime < 0`, `AirTime < 0`, `TaxiOut < 0`, `TaxiIn < 0`.
   - Xóa dòng nếu `DepDelayMinutes < 0` hoặc `ArrDelayMinutes < 0` (vì `*DelayMinutes` là số phút trễ dương, không có giá trị âm).
   - Xóa dòng nếu bất kỳ cột nguyên nhân trễ nào (`CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`) có giá trị `< 0`.
4. **Mâu thuẫn thời gian bay & lăn bánh vô lý**:
   - Xóa dòng nếu `AirTime > ActualElapsedTime` (thời gian ở trên không không thể lớn hơn tổng thời gian từ lúc khởi hành đến lúc đến nơi của cùng một chuyến bay khi không có sai lệch múi giờ/lỗi ghi nhận bất thường).
   - Xóa dòng nếu `(TaxiOut + TaxiIn) > ActualElapsedTime` (tổng thời gian lăn bánh không thể lớn hơn tổng thời gian hành trình).
5. **Mâu thuẫn trạng thái Hủy chuyến (`Cancelled`) & Chuyển hướng (`Diverted`)**:
   - Xóa hoặc sửa lỗi dòng vừa có `Cancelled = 1` vừa có `Diverted = 1` nếu quy tắc dữ liệu quy định hai trạng thái loại trừ nhau, hoặc dòng có `Cancelled = 1` nhưng lại có `ActualElapsedTime > 0` và `AirTime > 0` bất thường do lỗi gán cờ.
   - Với chuyến bay không bị hủy (`Cancelled = 0`), xóa bỏ giá trị `CancellationCode` rác/không hợp lệ (chỉ giữ mã hợp lệ `A`, `B`, `C`, `D` khi `Cancelled = 1`; nếu `Cancelled = 1` mà `CancellationCode` rỗng thì gán `"Unknown"` để thống kê).
6. **Giá trị ngoại lai cực đoan bất thường (Extreme Outliers / Corruption)**:
   - Xóa các dòng có độ trễ (`DepDelayMinutes`, `ArrDelayMinutes`) hoặc thời lượng (`ActualElapsedTime`, `TaxiOut`, `TaxiIn`) lớn hơn ngưỡng cực đoan phi thực tế (ví dụ > 4320 phút / 3 ngày liên tục) do lỗi nối chuỗi số hoặc lỗi timestamp.

### 3. Xử lý giá trị trống (`NULL` / `NaN`) còn lại sau khi lọc dòng lỗi
- Với các cột nguyên nhân trễ (`CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`): nếu chuyến bay không bị trễ (`ArrDel15 = 0` hoặc `ArrDelayMinutes <= 0`), điền `0` thay vì `NULL` để biểu đồ xếp chồng không bị đứt gãy.
- Với các cột địa danh (`OriginCityName`, `OriginState`, `DestCityName`, `DestState`): điền `"Unknown"` nếu thiếu để giữ nguyên số lượng chuyến bay khi lọc theo địa lý.
- Các phép tính tổng hợp kết hợp nhiều cột hoặc tính theo ngữ cảnh lọc động (như chênh lệch thời gian bay, tỷ lệ trễ, tỷ lệ hủy, tỷ lệ bù giờ) được định nghĩa bằng **DAX Measures** ở Mục III.

---

## III. DANH MỤC KPI & CÔNG THỨC DAX (KPIs & DAX MEASURES)

| KPI | Công thức đề xuất | Đơn vị |
|---|---|---|
| Total Flights | COUNTROWS(Fact_Main) | Chuyến |
| On-Time Departure Rate | DIVIDE(COUNTROWS(FILTER(Fact_Main, Fact_Main[DepDel15] = 0 && Fact_Main[Cancelled] = 0)), [Total Flights]) | % |
| On-Time Arrival Rate | DIVIDE(COUNTROWS(FILTER(Fact_Main, Fact_Main[ArrDel15] = 0 && Fact_Main[Cancelled] = 0 && Fact_Main[Diverted] = 0)), [Total Flights]) | % |
| Cancellation Rate | DIVIDE(SUM(Fact_Main[Cancelled]), [Total Flights]) | % |
| Diversion Rate | DIVIDE(SUM(Fact_Main[Diverted]), [Total Flights]) | % |
| Total Distance | SUM(Distance) | Miles |
| Avg Taxi Out | AVG(TaxiOut) | Phút |
| Avg Taxi In | AVG(TaxiIn) | Phút |
| Avg Total Taxi Time | DIVIDE(SUM(Fact_Main[TaxiOut]) + SUM(Fact_Main[TaxiIn]), [Total Flights]) | Phút |
| Avg Dep Delay Minutes | AVG(DepDelayMinutes) | Phút |
| Avg Arr Delay Minutes | AVG(ArrDelayMinutes) | Phút |
| Total Arr Delay Minutes | SUM(ArrDelayMinutes) | Phút |
| Total Dep Delay Minutes | SUM(DepDelayMinutes) | Phút |
| Avg Distance | AVG(Distance) | Miles |
| Avg Air Time | AVG(AirTime) | Phút |
| Avg CRS Elapsed Time | AVG(CRSElapsedTime) | Phút |
| Avg Actual Elapsed Time | AVG(ActualElapsedTime) | Phút |
| Avg Elapsed Time Diff | AVERAGE('Fact_Main'[ActualElapsedTime]) - AVERAGE('Fact_Main'[CRSElapsedTime]) | Phút |
| Total Carrier Delay | SUM(CarrierDelay) | Phút |
| Total Weather Delay | SUM(WeatherDelay) | Phút |
| Total NAS Delay | SUM(NASDelay) | Phút |
| Total Security Delay | SUM(SecurityDelay) | Phút |
| Total Late Aircraft Delay | SUM(LateAircraftDelay) | Phút |

```DAX
Net Delay Recovery (Min) =
AVERAGE('Fact_Main'[DepDelay]) - AVERAGE('Fact_Main'[ArrDelay])

Total Cause Delay Minutes =
SUM('Fact_Main'[CarrierDelay])
    + SUM('Fact_Main'[WeatherDelay])
    + SUM('Fact_Main'[NASDelay])
    + SUM('Fact_Main'[SecurityDelay])
    + SUM('Fact_Main'[LateAircraftDelay])

Carrier Cancellation Share % =
DIVIDE(
    CALCULATE(COUNTROWS('Fact_Main'), 'Fact_Main'[Cancelled] = 1, 'Fact_Main'[CancellationCode] = "A"),
    CALCULATE(COUNTROWS('Fact_Main'), 'Fact_Main'[Cancelled] = 1)
)
```

---

## IV. ĐẶC TẢ TỪNG TRANG DASHBOARD, SLICER, KPI CARDS & BIỂU ĐỒ

### # DASHBOARD 01: FL-01 – CHUYẾN BAY (FLIGHT OPERATIONS OVERVIEW)

#### Slicer
| Slicer | Thuộc tính | Kiểu |
|---|---|---|
| Flight Date | FlightDate | Between |
| Year | Year | Dropdown |
| Quarter | Quarter | Dropdown |
| Month | Month | Dropdown |
| Day of Week | DayOfWeek | Dropdown |
| Airline | Reporting_Airline | Dropdown |
| Cancelled Status | Cancelled | Dropdown |

#### KPI Cards
| KPI | Nội dung |
|---|---|
| Total Flights | Tổng số chuyến bay khai thác |
| On-Time Arrival Rate | Tỷ lệ hạ cánh đúng giờ (%) |
| On-Time Departure Rate | Tỷ lệ khởi hành đúng giờ (%) |
| Cancellation Rate | Tỷ lệ hủy chuyến (%) |
| Diversion Rate | Tỷ lệ chuyển hướng (%) |
| Total Distance | Tổng quãng đường bay (dặm) |

#### Danh sách biểu đồ

##### FL01-01 – Xu hướng số lượng chuyến bay và tỷ lệ hạ cánh đúng giờ theo thời gian
Loại: Line and clustered column
- Category: FlightDate
- Y: Total Flights
- Y2: On-Time Arrival Rate

##### FL01-02 – Cơ cấu trạng thái chuyến bay (Đúng giờ, Hủy, Chuyển hướng)
Loại: Donut chart
- Category: Cancelled
- Values: Total Flights

##### FL01-03 – Phân bổ chuyến bay theo ngày trong tuần
Loại: Clustered column
- Category: DayOfWeek
- Y: Total Flights

##### FL01-04 – Mật độ chuyến bay theo giờ khởi hành dự kiến
Loại: Area chart
- Category: CRSDepTime
- Y: Total Flights

---

### # DASHBOARD 02: AP-02 – SÂN BAY (AIRPORT PERFORMANCE & GROUND OPERATIONS)

#### Slicer
| Slicer | Thuộc tính | Kiểu |
|---|---|---|
| Flight Date | FlightDate | Between |
| Origin State | OriginState | Dropdown |
| Origin City | OriginCityName | Dropdown |
| Origin Airport | Origin | Dropdown |
| Dest State | DestState | Dropdown |
| Dest Airport | Dest | Dropdown |
| Airline | Reporting_Airline | Dropdown |

#### KPI Cards
| KPI | Nội dung |
|---|---|
| Total Flights | Tổng số chuyến bay |
| Avg Taxi Out | Thời gian lăn bánh ra đường băng TB (phút) |
| Avg Taxi In | Thời gian lăn bánh vào bãi đỗ TB (phút) |
| Avg Total Taxi Time | Tổng thời gian lăn bánh TB (phút) |
| Avg Dep Delay Minutes | Độ trễ khởi hành TB (phút) |
| Avg Arr Delay Minutes | Độ trễ hạ cánh TB (phút) |

#### Danh sách biểu đồ

##### AP02-01 – Bản đồ phân bổ chuyến bay theo bang khởi hành
Loại: Filled map
- Category: OriginState
- Y: Total Flights

##### AP02-02 – Top 10 sân bay khởi hành có lưu lượng lớn nhất (Top N Filter = 10)
Loại: Clustered bar
- Category: Origin
- Y: Total Flights

##### AP02-03 – Thời gian lăn bánh ra đường băng (TaxiOut) trung bình theo sân bay khởi hành (Top N Filter = 10)
Loại: Clustered bar
- Category: Origin
- Y: Avg Taxi Out

##### AP02-04 – Thời gian lăn bánh vào sân đỗ (TaxiIn) trung bình theo sân bay đến (Top N Filter = 10)
Loại: Clustered bar
- Category: Dest
- Y: Avg Taxi In

##### AP02-05 – Tương quan giữa độ trễ khởi hành và thời gian lăn bánh ra đường băng
Loại: Scatter / Bubble / Dot Plot
- X: Avg Taxi Out
- Y: Avg Dep Delay Minutes
- Series: Origin

---

### # DASHBOARD 03: AL-03 – HÃNG HÀNG KHÔNG (AIRLINE PERFORMANCE ANALYSIS)

#### Slicer
| Slicer | Thuộc tính | Kiểu |
|---|---|---|
| Flight Date | FlightDate | Between |
| Airline | Reporting_Airline | Dropdown |
| Year | Year | Dropdown |
| Quarter | Quarter | Dropdown |
| Month | Month | Dropdown |

#### KPI Cards
| KPI | Nội dung |
|---|---|
| Total Flights | Tổng số chuyến bay |
| On-Time Arrival Rate | Tỷ lệ hạ cánh đúng giờ (%) |
| Avg Arr Delay Minutes | Độ trễ đến trung bình (phút) |
| Net Delay Recovery (Min) | Mức bù giờ trung bình trên không (phút) |
| Total Carrier Delay | Tổng thời gian trễ do lỗi hãng (phút) |
| Carrier Cancellation Share % | Tỷ trọng hủy chuyến do lỗi hãng (%) |

#### Danh sách biểu đồ

##### AL03-01 – Thị phần tổng quãng đường bay theo hãng hàng không
Loại: Treemap
- Category: Reporting_Airline
- Y: Total Distance

##### AL03-02 – So sánh độ trễ khởi hành trung bình và độ trễ đến trung bình theo hãng
Loại: Clustered column
- Category: Reporting_Airline
- Y: Avg Dep Delay Minutes

##### AL03-03 – Mức bù giờ trung bình của từng hãng hàng không
Loại: Clustered bar
- Category: Reporting_Airline
- Y: Net Delay Recovery (Min)

##### AL03-04 – Bảng tổng hợp hiệu suất khai thác theo hãng hàng không
Loại: Matrix
- Rows: Reporting_Airline
- Values: Total Flights, On-Time Arrival Rate, Avg Dep Delay Minutes, Avg Arr Delay Minutes, Total Carrier Delay, Cancellation Rate

---

### # DASHBOARD 04: RT-04 – TUYẾN BAY (ROUTE NETWORK & DISTANCE ANALYSIS)

#### Slicer
| Slicer | Thuộc tính | Kiểu |
|---|---|---|
| Flight Date | FlightDate | Between |
| Origin Airport | Origin | Dropdown |
| Dest Airport | Dest | Dropdown |
| Origin State | OriginState | Dropdown |
| Dest State | DestState | Dropdown |
| Airline | Reporting_Airline | Dropdown |

#### KPI Cards
| KPI | Nội dung |
|---|---|
| Total Flights | Tổng số chuyến bay |
| Avg Distance | Cự ly bay trung bình (dặm) |
| Avg Air Time | Thời gian bay trên không TB (phút) |
| Avg CRS Elapsed Time | Thời gian bay dự kiến TB (phút) |
| Avg Actual Elapsed Time | Thời gian bay thực tế TB (phút) |
| Avg Elapsed Time Diff | Chênh lệch thời gian bay Thực tế - Dự kiến (phút) |

#### Danh sách biểu đồ

##### RT04-01 – Top 15 sân bay đi có lưu lượng cao nhất theo tuyến (Top N Filter = 15)
Loại: Clustered bar
- Category: Origin
- Y: Total Flights

##### RT04-02 – Tương quan giữa khoảng cách bay và thời gian bay trên không
Loại: Scatter / Bubble / Dot Plot
- X: Distance
- Y: AirTime
- Series: Reporting_Airline

##### RT04-03 – So sánh thời gian bay thực tế và thời gian bay dự kiến theo hãng
Loại: Clustered column
- Category: Reporting_Airline
- Y: Avg Actual Elapsed Time

##### RT04-04 – Bảng chi tiết tuyến bay (Điểm đi, Điểm đến, Cự ly và Thời gian bay)
Loại: Table
- Rows: Origin, OriginCityName, Dest, DestCityName
- Values: Total Flights, Avg Distance, Avg Air Time, Avg CRS Elapsed Time, Avg Actual Elapsed Time, Avg Elapsed Time Diff

---

### # DASHBOARD 05: DL-05 – PHÂN TÍCH ĐIỂM TRỄ & NGUYÊN NHÂN CHẬM/HỦY CHUYẾN (DELAY ROOT-CAUSE & BOTTLENECK ANALYSIS)

#### Slicer
| Slicer | Thuộc tính | Kiểu |
|---|---|---|
| Flight Date | FlightDate | Between |
| Year | Year | Dropdown |
| Month | Month | Dropdown |
| Airline | Reporting_Airline | Dropdown |
| Origin Airport | Origin | Dropdown |
| Dest Airport | Dest | Dropdown |
| Cancellation Code | CancellationCode | Dropdown |

#### KPI Cards
| KPI | Nội dung |
|---|---|
| Total Arr Delay Minutes | Tổng số phút trễ đến |
| Total Dep Delay Minutes | Tổng số phút trễ khởi hành |
| Avg Elapsed Time Diff | Thời gian hành trình kéo dài thêm TB (phút) |
| Total Cause Delay Minutes | Tổng số phút trễ theo 5 nhóm nguyên nhân |
| Total Late Aircraft Delay | Tổng số phút trễ dây chuyền do tàu bay trước |
| Total Weather Delay | Tổng số phút trễ do thời tiết |

#### Danh sách biểu đồ

##### DL05-01 – Phân rã cấu trúc thời gian hành trình và độ trễ (Waterfall)
Loại: Waterfall chart
- Category: Reporting_Airline
- Y: Avg Elapsed Time Diff

##### DL05-02 – Cơ cấu thời gian trễ tích lũy theo tháng (Hãng, Thời tiết, NAS, An ninh, Tàu bay trước)
Loại: Stacked column
- Category: Month
- Y: Total Cause Delay Minutes

##### DL05-03 – Diễn biến trễ dây chuyền do tàu bay về muộn theo khung giờ khởi hành
Loại: Line chart
- Category: CRSDepTime
- Y: Total Late Aircraft Delay

##### DL05-04 – Phân bổ số chuyến hủy theo mã nguyên nhân hủy (CancellationCode)
Loại: Clustered bar
- Category: CancellationCode
- Y: Total Flights

##### DL05-05 – Đối chiếu độ trễ khởi hành và độ trễ đến theo sân bay khởi hành
Loại: Scatter / Bubble / Dot Plot
- X: Avg Dep Delay Minutes
- Y: Avg Arr Delay Minutes
- Series: Origin