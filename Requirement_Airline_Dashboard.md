# ĐẶC TẢ PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ DASHBOARD POWER BI

## Đề tài: Phân tích hiệu suất khai thác, chậm chuyến và hoạt động hàng không

-   **Tên dự án:** Airline Flight Operations & Delay Analytics
-   **Mục tiêu:** Xây dựng bộ Dashboard Power BI đa chiều để theo dõi
    quy mô khai thác chuyến bay, hiệu suất sân bay, hãng hàng không,
    tuyến bay, tình trạng đúng giờ, hủy chuyến, chuyển hướng và các
    nguyên nhân gây chậm chuyến.
-   **Nguồn dữ liệu:** Các file CSV có cấu trúc dữ liệu chuyến bay hàng
    không. Các tên thuộc tính được giữ nguyên theo header nguồn.
-   **Đơn vị phân tích chính:** Một bản ghi chuyến bay.
-   **Định hướng mô hình:** Star Schema với `Fact_Main`, `Dim_Date` và
    các bảng chiều hãng hàng không, sân bay, tuyến bay, trạng
    thái/nguyên nhân nếu bộ biên dịch hỗ trợ.
-   **Nguyên tắc:** Không tự suy diễn giá trị thiếu thành 0; không xem
    chuyến bay hủy hoặc chuyển hướng là chuyến bay đúng giờ; không cộng
    các thời lượng hoặc tỷ lệ theo cách gây sai lệch khi lọc.

------------------------------------------------------------------------

# I. TỪ ĐIỂN DỮ LIỆU NGUỒN & PHÂN LOẠI THUỘC TÍNH

## 1.1. Data Dictionary

Tên thuộc tính trong cột đầu tiên phải khớp chính xác với header CSV.
Nhóm chỉ sử dụng bốn giá trị `Date`, `Dimension`, `Measure`, `Flag` theo
quy ước của bộ biên dịch.

  ---------------------------------------------------------------------------------
  Thuộc tính                        Nhóm                    Mô tả nghiệp vụ
  --------------------------------- ----------------------- -----------------------
  Year                              Dimension               Năm khai thác chuyến
                                                            bay; đối chiếu với năm
                                                            trích xuất từ
                                                            FlightDate.

  Quarter                           Dimension               Quý khai thác, giá trị
                                                            kỳ vọng 1--4.

  Month                             Dimension               Tháng khai thác, giá
                                                            trị kỳ vọng 1--12.

  DayofMonth                        Dimension               Ngày trong tháng, giá
                                                            trị kỳ vọng phù hợp với
                                                            tháng/năm.

  DayOfWeek                         Dimension               Thứ trong tuần; kiểm
                                                            tra quy ước mã hóa của
                                                            nguồn trước khi gán
                                                            nhãn.

  FlightDate                        Date                    Ngày khai thác chuyến
                                                            bay; ngày chính để tạo
                                                            Dim_Date và lọc thời
                                                            gian.

  Reporting_Airline                 Dimension               Mã hãng hàng không báo
                                                            cáo/thực hiện chuyến
                                                            bay theo định nghĩa của
                                                            nguồn.

  Flight_Number_Reporting_Airline   Dimension               Số hiệu chuyến bay
                                                            thuộc hãng báo cáo.

  Origin                            Dimension               Mã sân bay khởi hành.

  OriginCityName                    Dimension               Thành phố của sân bay
                                                            khởi hành.

  OriginState                       Dimension               Bang/khu vực hành chính
                                                            của sân bay khởi hành.

  Dest                              Dimension               Mã sân bay đến theo kế
                                                            hoạch.

  DestCityName                      Dimension               Thành phố của sân bay
                                                            đến theo kế hoạch.

  DestState                         Dimension               Bang/khu vực hành chính
                                                            của sân bay đến theo kế
                                                            hoạch.

  CRSDepTime                        Measure                 Giờ khởi hành theo lịch
                                                            công bố, thường lưu
                                                            dạng HHMM số nguyên;
                                                            cần chuẩn hóa thành
                                                            giờ/phút.

  DepTime                           Measure                 Giờ khởi hành thực tế,
                                                            thường lưu dạng HHMM số
                                                            nguyên; có thể trống
                                                            với chuyến hủy/không
                                                            khai thác.

  DepDelay                          Measure                 Độ lệch khởi hành so
                                                            với lịch, phút; có thể
                                                            âm nếu khởi hành sớm.

  DepDelayMinutes                   Measure                 Số phút khởi hành trễ
                                                            theo định nghĩa nguồn;
                                                            không thay thế DepDelay
                                                            khi cần phân tích
                                                            sớm/trễ.

  DepDel15                          Flag                    Cờ khởi hành trễ từ 15
                                                            phút trở lên (1/0).

  TaxiOut                           Measure                 Số phút từ lúc rời vị
                                                            trí đỗ đến lúc cất
                                                            cánh.

  WheelsOff                         Measure                 Giờ máy bay rời mặt
                                                            đất, thường lưu dạng
                                                            HHMM số nguyên.

  WheelsOn                          Measure                 Giờ máy bay chạm đất,
                                                            thường lưu dạng HHMM số
                                                            nguyên.

  TaxiIn                            Measure                 Số phút từ lúc hạ cánh
                                                            đến lúc vào vị trí đỗ.

  CRSArrTime                        Measure                 Giờ đến theo lịch công
                                                            bố, thường lưu dạng
                                                            HHMM số nguyên.

  ArrTime                           Measure                 Giờ đến thực tế, thường
                                                            lưu dạng HHMM số
                                                            nguyên; có thể trống
                                                            với chuyến hủy/không
                                                            khai thác.

  ArrDelay                          Measure                 Độ lệch giờ đến thực tế
                                                            so với lịch, phút; có
                                                            thể âm nếu đến sớm.

  ArrDelayMinutes                   Measure                 Số phút đến trễ theo
                                                            định nghĩa nguồn.

  ArrDel15                          Flag                    Cờ đến trễ từ 15 phút
                                                            trở lên (1/0).

  Cancelled                         Flag                    Trạng thái hủy chuyến
                                                            (1/0).

  CancellationCode                  Dimension               Mã nguyên nhân hủy:
                                                            A=Carrier, B=Weather,
                                                            C=National Air System,
                                                            D=Security; chỉ có ý
                                                            nghĩa khi Cancelled=1.

  Diverted                          Flag                    Trạng thái chuyển hướng
                                                            khỏi sân bay đến theo
                                                            kế hoạch (1/0).

  CRSElapsedTime                    Measure                 Tổng thời gian bay dự
                                                            kiến theo lịch, phút.

  ActualElapsedTime                 Measure                 Tổng thời gian thực tế
                                                            từ khởi hành đến đến
                                                            nơi, phút; kiểm tra
                                                            cách nguồn định nghĩa
                                                            cho chuyến chuyển
                                                            hướng.

  AirTime                           Measure                 Thời gian máy bay thực
                                                            sự ở trên không, phút.

  Distance                          Measure                 Khoảng cách sân bay
                                                            khởi hành--đến theo kế
                                                            hoạch, dặm.

  CarrierDelay                      Measure                 Số phút trễ được quy
                                                            cho hãng hàng không.

  WeatherDelay                      Measure                 Số phút trễ được quy
                                                            cho thời tiết.

  NASDelay                          Measure                 Số phút trễ do National
                                                            Airspace System/hệ
                                                            thống hàng không quốc
                                                            gia.

  SecurityDelay                     Measure                 Số phút trễ do an ninh.

  LateAircraftDelay                 Measure                 Số phút trễ do máy bay
                                                            đến muộn từ chuyến
                                                            trước.
  ---------------------------------------------------------------------------------

### 1.2. Quy ước phân tích và mô hình dữ liệu

1.  `FlightDate` là ngày chính dùng cho quan hệ tới `Dim_Date`. `Year`,
    `Quarter`, `Month`, `DayofMonth`, `DayOfWeek` là thuộc tính lịch
    nguồn để kiểm tra chéo và hỗ trợ phân tích.
2.  `Origin` và `Dest` là mã sân bay; không gộp hai cột thành một chiều
    sân bay duy nhất nếu cần phân tích riêng vai trò sân bay đi và sân
    bay đến. Mô hình cần hỗ trợ hai vai trò (role-playing dimensions)
    `Dim_OriginAirport` và `Dim_DestAirport`, hoặc một `Dim_Airport` với
    hai quan hệ vai trò nếu bộ biên dịch hỗ trợ.
3.  Tuyến bay là tuyến có hướng: `Origin -> Dest`. Tuyến `JFK -> LAX`
    khác `LAX -> JFK`.
4.  `Reporting_Airline` là mã hãng. Không tự đổi sang tên thương mại nếu
    không có bảng ánh xạ đáng tin cậy.
5.  Một chuyến bay bị hủy không có hoạt động cất cánh/hạ cánh thực tế;
    không đưa vào mẫu số các KPI thời gian thực tế hoặc đúng giờ.
6.  Chuyến bay chuyển hướng vẫn là chuyến bay đã khai thác nhưng không
    đến đúng sân bay dự kiến. Phân tích đúng giờ đến cần hiển thị riêng
    hoặc loại khỏi mẫu số theo định nghĩa KPI, tuyệt đối không âm thầm
    xem là chuyến bay đến đúng điểm.
7.  Các cột nguyên nhân `CarrierDelay`, `WeatherDelay`, `NASDelay`,
    `SecurityDelay`, `LateAircraftDelay` thường chỉ được ghi nhận khi có
    chậm trễ đủ điều kiện theo quy trình nguồn. Giá trị trống không mặc
    nhiên đồng nghĩa 0 phút.
8.  Mỗi bản ghi được xem là một chuyến bay nguồn sau khi kiểm tra trùng
    lặp. Không tự loại bản ghi chỉ vì trùng
    `FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline + Origin + Dest`
    nếu chưa xác minh; có thể có bản ghi đặc biệt hoặc nhiều chặng/khác
    biệt nguồn.

------------------------------------------------------------------------

# II. QUY TẮC KIỂM TOÁN, LÀM SẠCH DỮ LIỆU & ETL

## 2.1. Đọc file và chuẩn hóa cấu trúc

-   Đọc tất cả CSV trong phạm vi người dùng nạp; kiểm tra encoding
    UTF-8, UTF-8-SIG, Windows-1252/Latin-1 nếu phát sinh lỗi giải mã.
    Không tự bỏ ký tự tiếng Anh hoặc dấu phân cách.
-   Tự nhận diện dấu phân cách `,`, `;`, tab; xác nhận số cột nhất quán
    giữa header và từng dòng.
-   Chuẩn hóa tên cột bằng cách bỏ khoảng trắng thừa ở đầu/cuối; không
    tự đổi tên các header nghiệp vụ đã khai báo.
-   Ghép file theo tên cột, không ghép theo vị trí cột. Nếu file thiếu
    cột hoặc thừa cột, ghi log tên file, cột thiếu/thừa và tỷ lệ bản ghi
    ảnh hưởng.
-   Không đưa dòng tiêu đề lặp lại ở giữa file vào dữ liệu. Nhận diện
    các dòng mà giá trị cột `FlightDate` bằng chuỗi header hoặc có
    `Year`, `Month` chứa tên cột; loại khỏi Fact và ghi số dòng bị loại.
-   Loại dòng hoàn toàn rỗng. Dòng lỗi số cột hoặc không parse được cấu
    trúc phải đưa vào bảng/quy trình quarantine nếu hệ thống hỗ trợ;
    không âm thầm ghép lệch cột.
-   Tạo trường lineage nếu có thể: `SourceFileName`, `SourceRowNumber`,
    `LoadBatch` để truy vết dữ liệu.

## 2.2. Chuẩn hóa kiểu dữ liệu

  ---------------------------------------------------------------------------------
  Thuộc tính                        Kiểu đích               Quy tắc chuyển đổi
  --------------------------------- ----------------------- -----------------------
  Year, Quarter, Month, DayofMonth, Whole Number            Parse số nguyên; không
  DayOfWeek                                                 chấp nhận chuỗi chứa ký
                                                            tự lạ.

  FlightDate                        Date                    Parse theo định dạng
                                                            nguồn; ưu tiên
                                                            YYYY-MM-DD hoặc định
                                                            dạng được xác nhận.
                                                            Không đoán ngày/tháng
                                                            khi mơ hồ.

  Reporting_Airline, Origin, Dest,  Text                    Trim khoảng trắng,
  CancellationCode, OriginCityName,                         chuẩn hóa mã dạng chữ
  OriginState, DestCityName,                                hoa; giữ tên thành phố
  DestState                                                 có khoảng trắng.

  Flight_Number_Reporting_Airline   Text                    Nên giữ dạng Text để
                                                            không mất số 0 đầu hoặc
                                                            biến thành số khoa học.

  CRSDepTime, DepTime, WheelsOff,   Whole Number (raw) +    Giữ giá trị HHMM gốc;
  WheelsOn, CRSArrTime, ArrTime     Time (derived)          tạo giờ dạng Time
                                                            riêng. Không hiểu HHMM
                                                            là số phút hoặc số thập
                                                            phân.

  DepDelay, DepDelayMinutes,        Decimal Number hoặc     Chuẩn hóa số phút/dặm;
  TaxiOut, TaxiIn, ArrDelay,        Whole Number            chấp nhận số âm chỉ ở
  ArrDelayMinutes, CRSElapsedTime,                          các trường độ lệch có
  ActualElapsedTime, AirTime,                               thể âm theo định nghĩa.
  Distance, CarrierDelay,                                   
  WeatherDelay, NASDelay,                                   
  SecurityDelay, LateAircraftDelay                          

  DepDel15, ArrDel15, Cancelled,    Whole Number / Boolean  Chỉ chấp nhận 0, 1,
  Diverted                                                  TRUE/FALSE nếu nguồn có
                                                            quy ước rõ; chuẩn hóa
                                                            về 0/1. Giá trị khác
                                                            đưa vào kiểm tra lỗi.
  ---------------------------------------------------------------------------------

### 2.2.1. Chuẩn hóa giờ HHMM

Các cột `CRSDepTime`, `DepTime`, `WheelsOff`, `WheelsOn`, `CRSArrTime`,
`ArrTime` là giờ dạng HHMM, không phải số phút kể từ nửa đêm.

-   Tạo các cột giờ dẫn xuất riêng, ví dụ `CRSDepTime_Time`,
    `DepTime_Time`, `WheelsOff_Time`, `WheelsOn_Time`,
    `CRSArrTime_Time`, `ArrTime_Time`.
-   Tách `Hour = INT(HHMM / 100)` và `Minute = MOD(HHMM, 100)`.
-   Hợp lệ khi Hour từ 0 đến 23 và Minute từ 0 đến 59; giá trị 2400 chỉ
    được chuyển thành 00:00 ngày kế tiếp nếu quy ước nguồn xác nhận. Nếu
    không, đưa vào quarantine.
-   Giá trị 5 phải được hiểu là 00:05 nếu nguồn xác nhận định dạng HHMM
    có thể bỏ số 0 đầu; không được hiểu là 05:00.
-   Không chuyển đổi giờ thành DateTime nếu chưa kết hợp với ngày bay và
    xử lý qua nửa đêm. Khi cần thời điểm thực tế, kết hợp FlightDate với
    giờ; với giờ đến qua nửa đêm, cần logic ngày đến kế tiếp dựa trên
    lịch và thời gian hành trình.
-   Không dùng trực tiếp trung bình số học của HHMM. KPI giờ phổ biến
    nên dùng phân bố theo giờ khởi hành/đến sau khi chuẩn hóa.

### 2.2.2. Chuẩn hóa ngày và lịch

-   `FlightDate` phải parse thành Date; loại/đưa quarantine nếu không
    thể parse.
-   So sánh `Year`, `Month`, `DayofMonth` với các thành phần của
    `FlightDate`. Nếu lệch, ưu tiên `FlightDate` làm ngày chuẩn và ghi
    cờ `CalendarAttributeMismatch`; không âm thầm sửa mà không log.
-   Kiểm tra `Quarter` theo tháng: tháng 1--3 là quý 1, 4--6 là quý 2,
    7--9 là quý 3, 10--12 là quý 4. Sai lệch được ghi log.
-   `DayOfWeek` có thể theo quy ước 1--7 khác nhau; xác định quy ước
    bằng dữ liệu/metadata trước khi sửa. Nếu không xác định được, giữ
    giá trị nguồn, không tự gán thứ.
-   Tạo `Dim_Date` liên tục từ ngày nhỏ nhất đến ngày lớn nhất trong dữ
    liệu, gồm Year, Quarter, Month Number, Month Name, Day, Day Name,
    DayOfWeek, Week, Weekend flag. Đánh dấu bảng ngày là Date Table nếu
    quy trình sinh model hỗ trợ.

## 2.3. Quy tắc NULL / giá trị thiếu

1.  Phân biệt NULL, chuỗi rỗng, `"NA"`, `"N/A"`, `"null"`, `"None"` và
    giá trị số 0. Chuẩn hóa các token thiếu đã xác nhận thành NULL.
2.  Không thay NULL trong `DepDelay`, `ArrDelay`, `TaxiOut`, `TaxiIn`,
    `AirTime`, `ActualElapsedTime`, `Distance` bằng 0 để tính trung
    bình.
3.  `CancellationCode` trống ở chuyến không hủy là hợp lệ. Nếu
    `Cancelled=1` nhưng `CancellationCode` trống, gắn
    `MissingCancellationCode=1`; không tự suy đoán mã.
4.  Các trường thời gian thực tế có thể trống khi chuyến bị hủy. Không
    đánh dấu lỗi chỉ vì `DepTime`, `ArrTime`, `WheelsOff`, `WheelsOn`
    trống ở chuyến hủy.
5.  Với chuyến không hủy, nếu thiếu các trường bắt buộc để tính KPI
    tương ứng, giữ bản ghi nhưng loại khỏi mẫu số KPI đó và hiển thị tỷ
    lệ thiếu dữ liệu.
6.  Với các trường nguyên nhân chậm trễ, NULL được giữ NULL ở tầng dữ
    liệu gốc. Chỉ được quy đổi NULL thành 0 trong measure khi nghiệp vụ
    và kiểm tra nguồn xác nhận NULL có nghĩa là không phát sinh nguyên
    nhân; nếu chưa xác nhận, measure nguyên nhân phải dùng tập bản ghi
    có dữ liệu nguyên nhân và công bố coverage.
7.  Không điền giá trị thiếu của mã hãng/sân bay bằng mode. Bản ghi
    thiếu khóa chiều được gắn `Unknown` ở dimension để không mất fact,
    đồng thời báo cáo tỷ lệ Unknown.

## 2.4. Kiểm tra miền giá trị và logic nghiệp vụ

  -----------------------------------------------------------------------------------------
  Thuộc tính / điều kiện            Kiểm tra                Cách xử lý
  --------------------------------- ----------------------- -------------------------------
  Year                              Nằm trong khoảng năm    Nếu sai hoặc lệch, gắn lỗi; chỉ
                                    được người dùng cung    loại nếu không xác định được
                                    cấp và khớp FlightDate  ngày hợp lệ.

  Quarter                           1--4 và khớp tháng      Gắn lỗi logic; ưu tiên suy ra
                                                            từ FlightDate cho Dim_Date, giữ
                                                            raw để truy vết.

  Month                             1--12 và khớp           Giá trị ngoài miền: quarantine;
                                    FlightDate              lệch: gắn cờ.

  DayofMonth                        1--31 và tồn tại trong  Ngày không tồn tại: quarantine;
                                    tháng/năm tương ứng     lệch FlightDate: gắn cờ.

  DayOfWeek                         Theo quy ước nguồn,     Ngoài miền: quarantine; không
                                    thường 1--7             tự đổi quy ước.

  Reporting_Airline                 Không NULL/blank sau    Thiếu mã: gắn Unknown và báo
                                    trim                    cáo; không tự xóa nếu các
                                                            trường khác còn dùng được.

  Flight_Number_Reporting_Airline   Không rỗng; lưu Text    Thiếu: gắn Unknown; không tự
                                                            tạo số hiệu.

  Origin, Dest                      Mã sân bay không rỗng;  Thiếu: gắn Unknown; Origin=Dest
                                    không giống nhau trong  cần gắn cờ kiểm tra, chỉ loại
                                    chuyến thông thường     nếu xác minh là lỗi.

  DepDel15, ArrDel15, Cancelled,    Chỉ 0/1                 Giá trị khác: quarantine hoặc
  Diverted                                                  NULL kèm lỗi, không ép về 0.

  CancellationCode                  Chỉ A/B/C/D khi         Mã khác: gắn
                                    Cancelled=1             InvalidCancellationCode; không
                                                            gán lại. Khi Cancelled=0 mà có
                                                            mã, gắn
                                                            InconsistentCancellationCode.

  DepDelay / DepDelayMinutes        Độ lệch có thể âm; số   DepDelay âm có thể hợp lệ.
                                    phút trễ không nên âm   DepDelayMinutes âm: kiểm tra,
                                    theo định nghĩa         không tự đổi dấu.

  ArrDelay / ArrDelayMinutes        Độ lệch có thể âm; số   ArrDelay âm có thể hợp lệ.
                                    phút trễ không nên âm   ArrDelayMinutes âm: kiểm tra,
                                    theo định nghĩa         không tự đổi dấu.

  TaxiOut, TaxiIn                   Không âm; kiểm tra      Giá trị âm: lỗi; giá trị quá
                                    ngưỡng cực lớn          lớn: outlier cần kiểm tra,
                                                            không tự cắt ngưỡng nếu chưa có
                                                            quy tắc.

  CRSElapsedTime,                   Thời lượng không âm;    Giá trị âm/0 bất thường: gắn
  ActualElapsedTime, AirTime        thông thường \>0 với    cờ; kiểm tra riêng chuyến
                                    chuyến khai thác        hủy/chuyển hướng.

  Distance                          Không âm; thường \>0    Âm hoặc bằng 0 với chuyến có
                                                            khai thác: gắn lỗi; không tự
                                                            suy ra khoảng cách.

  CarrierDelay, WeatherDelay,       Không âm nếu có giá trị Âm: lỗi; NULL không mặc nhiên
  NASDelay, SecurityDelay,                                  bằng 0.
  LateAircraftDelay                                         

  Cancelled=1                       Không nên có thời điểm  Nếu có, gắn
                                    khai thác thực tế hoặc  `CancelledWithOperationData`;
                                    thời lượng bay          giữ lại để kiểm tra, không tự
                                                            xóa.

  Cancelled=0                       Chuyến được báo cáo     Thiếu giờ thực tế không nhất
                                    không bị hủy            thiết là sai; gắn thiếu dữ liệu
                                                            theo từng KPI.

  Diverted=1                        Có chuyển hướng         Không tính là đến đúng sân bay
                                                            kế hoạch; tách khỏi KPI đúng
                                                            giờ đến thông thường.

  Diverted=1 và Cancelled=1         Trạng thái xung đột cần Gắn
                                    kiểm tra theo định      `CancelledDivertedConflict`;
                                    nghĩa nguồn             không tự chọn một trạng thái.

  DepDel15                          Phải tương thích với    Gắn cờ mismatch nếu không khớp;
                                    DepDelayMinutes \>= 15  giữ raw và báo cáo tỷ lệ
                                    theo định nghĩa nguồn   mismatch.

  ArrDel15                          Phải tương thích với    Gắn cờ mismatch nếu không khớp;
                                    ArrDelayMinutes \>= 15  giữ raw và báo cáo tỷ lệ
                                    theo định nghĩa nguồn   mismatch.

  ActualElapsedTime                 Đối chiếu gần đúng với  Sai khác lớn gắn cờ, không tự
                                    DepTime/ArrTime sau khi ghi đè.
                                    xử lý qua nửa đêm       

  AirTime                           Thường không lớn hơn    Nếu AirTime \>
                                    ActualElapsedTime       ActualElapsedTime hoặc lớn bất
                                                            thường, gắn cờ.

  CRSElapsedTime                    So sánh với             Chênh lệch âm/dương đều có thể
                                    ActualElapsedTime       xảy ra; không xóa chỉ vì vượt
                                                            kế hoạch.
  -----------------------------------------------------------------------------------------

## 2.5. Nhận diện bản ghi trùng lặp và dòng vô lý

### Dòng được phép loại

-   Dòng hoàn toàn rỗng.
-   Dòng header bị lặp giữa file.
-   Bản ghi trùng lặp hoàn toàn trên tất cả các cột nghiệp vụ sau chuẩn
    hóa, chỉ giữ một bản ghi và ghi số lượng loại.
-   Dòng hỏng cấu trúc không thể xác định đúng các trường do sai số
    cột/CSV quoting; đưa vào quarantine và báo cáo.

### Dòng không được tự động loại

-   Chuyến bay bị hủy (`Cancelled=1`): đây là dữ liệu nghiệp vụ quan
    trọng để phân tích tỷ lệ hủy và nguyên nhân.
-   Chuyến bay chuyển hướng (`Diverted=1`): phải giữ để phân tích chuyển
    hướng.
-   Chuyến bay trễ rất lâu, bay rất lâu hoặc có thời gian taxi lớn: đây
    có thể là sự kiện bất thường thật; chỉ gắn cờ outlier.
-   Chuyến bay có độ trễ âm: có thể là khởi hành/đến sớm.
-   Bản ghi có một số trường NULL nhưng vẫn có khóa và các trường khác
    hợp lệ.
-   Bản ghi trùng khóa tự nhiên nhưng khác một hoặc nhiều thuộc tính:
    đưa vào kiểm tra xung đột, không tự xóa.

### Khóa kiểm tra trùng đề xuất

-   Khóa nghi vấn:
    `FlightDate + Reporting_Airline + Flight_Number_Reporting_Airline + Origin + Dest`.
-   Nếu cùng khóa có nhiều bản ghi: so sánh toàn bộ thuộc tính, giờ
    lịch, trạng thái hủy/chuyển hướng và thời gian thực tế.
-   Chỉ loại khi toàn bộ các trường nghiệp vụ trùng nhau hoặc có bằng
    chứng rõ ràng đó là bản sao kỹ thuật.
-   Tạo `DuplicateExactFlag`, `DuplicateNaturalKeyFlag`,
    `DuplicateConflictFlag` nếu có thể.

## 2.6. Các cờ chất lượng dữ liệu cần tạo

  -----------------------------------------------------------------------
  Cờ / trường dẫn xuất                Ý nghĩa
  ----------------------------------- -----------------------------------
  DataQualityIssueFlag                Bản ghi có ít nhất một vấn đề chất
                                      lượng.

  CalendarAttributeMismatch           Năm/tháng/ngày/quý nguồn không khớp
                                      FlightDate.

  InvalidTimeFlag                     Một hoặc nhiều trường HHMM ngoài
                                      miền hợp lệ.

  MissingOperationalTimeFlag          Thiếu giờ thực tế ở chuyến không
                                      hủy.

  CancelledWithOperationData          Chuyến hủy nhưng có dữ liệu hoạt
                                      động thực tế.

  CancelledDivertedConflict           Đồng thời hủy và chuyển hướng.

  InvalidDelayFlag                    Giá trị độ trễ/phút trễ không hợp
                                      lệ theo định nghĩa trường.

  DelayFlagMismatch                   DepDel15/ArrDel15 không khớp với số
                                      phút trễ.

  DurationOutlierFlag                 Thời lượng taxi/elapsed/airtime bất
                                      thường theo ngưỡng kiểm tra.

  DistanceOutlierFlag                 Khoảng cách bằng 0, âm hoặc bất
                                      thường.

  DelayCauseQualityFlag               Có giá trị nguyên nhân âm, NULL bất
                                      thường hoặc tổng nguyên nhân không
                                      hợp lý.

  MissingCancellationCode             Chuyến bị hủy nhưng thiếu mã nguyên
                                      nhân.

  UnknownDimensionKeyFlag             Thiếu mã hãng/sân bay hoặc không
                                      ánh xạ được chiều.
  -----------------------------------------------------------------------

Ngưỡng outlier phải được cấu hình từ profiling dữ liệu (ví dụ phân vị
P99/P99.5 hoặc ngưỡng nghiệp vụ được xác nhận), không hard-code một
ngưỡng tùy ý rồi xóa bản ghi. Outlier mặc định chỉ được gắn cờ và hiển
thị trong trang Data Quality.

## 2.7. Data Quality Audit cần xuất

Báo cáo kiểm toán tối thiểu gồm: - Số file, số dòng đọc, số dòng hợp lệ,
số dòng quarantine, số dòng rỗng/header lặp. - Số bản ghi trùng hoàn
toàn đã loại; số khóa tự nhiên trùng; số khóa trùng có xung đột. - Tỷ lệ
NULL theo từng cột. - Tỷ lệ giá trị ngoài miền theo từng cột. - Số bản
ghi Cancelled, Diverted, DepDel15, ArrDel15. - Số trường hợp trạng thái
xung đột, giờ không hợp lệ, mismatch cờ trễ, thời lượng bất thường. - Số
lượng mã hãng, sân bay đi, sân bay đến, tuyến bay. - Min, Max, Average,
Median, P90, P95 cho các trường số quan trọng nếu hỗ trợ. - Bảng chi
tiết các dòng lỗi có `SourceFileName`, `SourceRowNumber`, tên cột, giá
trị gốc, loại lỗi và hành động xử lý.

------------------------------------------------------------------------

# III. MÔ HÌNH DỮ LIỆU & QUY ƯỚC KPI

## 3.1. Star Schema đề xuất

### Fact_Main

Grain: một bản ghi chuyến bay sau kiểm tra chất lượng và xử lý trùng lặp
chính xác.

Giữ các khóa chiều và các số đo gốc: - DateKey / FlightDate - AirlineKey
/ Reporting_Airline - OriginAirportKey / Origin - DestAirportKey /
Dest - RouteKey (Origin + Dest có hướng) -
Flight_Number_Reporting_Airline - Các measure thời gian, độ trễ, khoảng
cách, nguyên nhân, cờ trạng thái.

### Dimension đề xuất

  -----------------------------------------------------------------------
  Bảng                    Khóa / thuộc tính chính Mục đích
  ----------------------- ----------------------- -----------------------
  Dim_Date                DateKey, Date, Year,    Phân tích xu hướng thời
                          Quarter, Month,         gian.
                          MonthName, DayOfMonth,  
                          DayOfWeek, DayName,     
                          Weekend                 

  Dim_Airline             AirlineKey,             Phân tích hãng hàng
                          Reporting_Airline       không.

  Dim_OriginAirport       OriginAirportKey,       Vai trò sân bay khởi
                          Origin, OriginCityName, hành.
                          OriginState             

  Dim_DestAirport         DestAirportKey, Dest,   Vai trò sân bay đến.
                          DestCityName, DestState 

  Dim_Route               RouteKey, Origin, Dest, Phân tích tuyến bay có
                          RouteLabel              hướng.

  Dim_Cancellation        CancellationCode,       Phân tích nguyên nhân
                          CancellationReason      hủy.
  -----------------------------------------------------------------------

Nếu compiler chỉ hỗ trợ một bảng dimension sân bay, tạo `Dim_Airport`
duy nhất và hai quan hệ vai trò; nếu chỉ hỗ trợ quan hệ đơn, ưu tiên giữ
`Origin` và `Dest` là hai dimension độc lập để không làm sai vai trò
lọc.

## 3.2. Định nghĩa nghiệp vụ KPI

1.  **Total Flights:** số bản ghi chuyến bay sau khi loại bản sao hoàn
    toàn. Đây là số chuyến được báo cáo, bao gồm cả chuyến hủy.
2.  **Operated Flights:** chuyến không bị hủy (`Cancelled=0`). Chuyến
    chuyển hướng vẫn được tính là đã khai thác.
3.  **Cancelled Flights:** số chuyến `Cancelled=1`.
4.  **Diverted Flights:** số chuyến `Diverted=1`; tách biệt với hủy
    chuyến.
5.  **Departure Delay Flights:** số chuyến có `DepDel15=1`, trong tập
    chuyến không hủy và có cờ hợp lệ.
6.  **Arrival Delay Flights:** số chuyến có `ArrDel15=1`, trong tập
    chuyến không hủy, không chuyển hướng và có cờ hợp lệ (mặc định dùng
    tập này để đo đến đúng sân bay kế hoạch).
7.  **Departure On-Time Rate:** 1 - tỷ lệ chuyến khởi hành trễ từ 15
    phút, trên tập chuyến không hủy có `DepDel15` hợp lệ.
8.  **Arrival On-Time Rate:** 1 - tỷ lệ chuyến đến trễ từ 15 phút, trên
    tập chuyến không hủy, không chuyển hướng có `ArrDel15` hợp lệ.
9.  **Average Departure Delay:** trung bình `DepDelayMinutes` trên
    chuyến không hủy có giá trị hợp lệ. Nếu muốn đo cả chuyến khởi hành
    sớm, dùng `DepDelay` và đặt tên riêng.
10. **Average Arrival Delay:** trung bình `ArrDelayMinutes` trên chuyến
    không hủy, không chuyển hướng, có giá trị hợp lệ.
11. **Average Schedule Overrun:** trung bình
    `ActualElapsedTime - CRSElapsedTime` trên chuyến không hủy, không
    chuyển hướng, có đủ hai trường. Giá trị dương là lâu hơn lịch.
12. **Extended Flight Rate:** tỷ lệ chuyến có
    `ActualElapsedTime > CRSElapsedTime` trên tập chuyến có đủ hai
    trường và không hủy/chuyển hướng. Đây là tỷ lệ kéo dài so với lịch,
    không đồng nghĩa với tỷ lệ đến trễ.
13. **Average AirTime:** trung bình `AirTime` trên chuyến không hủy có
    dữ liệu hợp lệ.
14. **Average Taxi-Out / Taxi-In:** trung bình TaxiOut/TaxiIn trên
    chuyến không hủy có dữ liệu hợp lệ.
15. **Delay Cause Minutes:** tổng số phút theo từng trường nguyên nhân.
    Chỉ tính trên bản ghi có dữ liệu nguyên nhân; báo cáo coverage và
    không tự đổi NULL thành 0 nếu chưa xác nhận.
16. **Delay Cause Share:** phút của một nguyên nhân / tổng phút của các
    nguyên nhân có dữ liệu trong cùng tập lọc. Không khẳng định tổng
    nguyên nhân luôn bằng DepDelayMinutes hoặc ArrDelayMinutes.
17. **Cancellation Rate:** Cancelled Flights / Total Flights.
18. **Diversion Rate:** Diverted Flights / Operated Flights (nếu mẫu số
    bằng 0 thì BLANK).
19. **Average Distance:** trung bình Distance trên tập chuyến có khai
    thác và có khoảng cách hợp lệ.
20. **Flights per Route / Airline / Airport:** số chuyến trong ngữ cảnh
    chiều tương ứng.

Không cộng trung bình các tỷ lệ theo từng nhóm để ra tỷ lệ toàn hệ
thống. Luôn tính lại tử số / mẫu số trong filter context hiện tại.

## 3.3. KPI và DAX Measures đề xuất

Các công thức dưới đây giả định bảng fact tên `Fact_Main` và giữ tên cột
nguồn. Bộ biên dịch cần kiểm tra cú pháp, tên cột và khả năng hỗ trợ
CALCULATE/FILTER. Nếu không hỗ trợ measure nâng cao, ưu tiên sinh các
measure cơ bản và báo lỗi rõ ràng thay vì tự thay công thức.

``` dax
Total Flights =
COUNTROWS('Fact_Main')

Operated Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0
)

Cancelled Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 1
)

Diverted Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Diverted] = 1,
    'Fact_Main'[Cancelled] = 0
)

Cancellation Rate (%) =
DIVIDE([Cancelled Flights], [Total Flights])

Diversion Rate (%) =
DIVIDE([Diverted Flights], [Operated Flights])

Departure Delay Flights 15+ =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[DepDel15] = 1
)

Departure Delay Rate 15+ (%) =
DIVIDE([Departure Delay Flights 15+], [Operated Flights])

Departure On-Time Rate (%) =
1 - [Departure Delay Rate 15+ (%)]

Arrival Eligible Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0,
    NOT(ISBLANK('Fact_Main'[ArrDel15]))
)

Arrival Delay Flights 15+ =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0,
    'Fact_Main'[ArrDel15] = 1
)

Arrival Delay Rate 15+ (%) =
DIVIDE([Arrival Delay Flights 15+], [Arrival Eligible Flights])

Arrival On-Time Rate (%) =
1 - [Arrival Delay Rate 15+ (%)]

Average Departure Delay (min) =
CALCULATE(
    AVERAGE('Fact_Main'[DepDelayMinutes]),
    'Fact_Main'[Cancelled] = 0
)

Average Departure Schedule Deviation (min) =
CALCULATE(
    AVERAGE('Fact_Main'[DepDelay]),
    'Fact_Main'[Cancelled] = 0
)

Average Arrival Delay (min) =
CALCULATE(
    AVERAGE('Fact_Main'[ArrDelayMinutes]),
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0
)

Total Departure Delay Minutes =
CALCULATE(
    SUM('Fact_Main'[DepDelayMinutes]),
    'Fact_Main'[Cancelled] = 0
)

Total Arrival Delay Minutes =
CALCULATE(
    SUM('Fact_Main'[ArrDelayMinutes]),
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0
)

Average Taxi Out (min) =
CALCULATE(
    AVERAGE('Fact_Main'[TaxiOut]),
    'Fact_Main'[Cancelled] = 0
)

Average Taxi In (min) =
CALCULATE(
    AVERAGE('Fact_Main'[TaxiIn]),
    'Fact_Main'[Cancelled] = 0
)

Average Air Time (min) =
CALCULATE(
    AVERAGE('Fact_Main'[AirTime]),
    'Fact_Main'[Cancelled] = 0
)

Average Scheduled Elapsed Time (min) =
CALCULATE(
    AVERAGE('Fact_Main'[CRSElapsedTime]),
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0
)

Average Actual Elapsed Time (min) =
CALCULATE(
    AVERAGE('Fact_Main'[ActualElapsedTime]),
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0
)

Average Schedule Overrun (min) =
CALCULATE(
    AVERAGE('Fact_Main'[ActualElapsedTime] - 'Fact_Main'[CRSElapsedTime]),
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0
)

Extended Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0,
    FILTER(
        'Fact_Main',
        NOT(ISBLANK('Fact_Main'[ActualElapsedTime])) &&
        NOT(ISBLANK('Fact_Main'[CRSElapsedTime])) &&
        'Fact_Main'[ActualElapsedTime] > 'Fact_Main'[CRSElapsedTime]
    )
)

Elapsed Time Eligible Flights =
CALCULATE(
    [Total Flights],
    'Fact_Main'[Cancelled] = 0,
    'Fact_Main'[Diverted] = 0,
    FILTER(
        'Fact_Main',
        NOT(ISBLANK('Fact_Main'[ActualElapsedTime])) &&
        NOT(ISBLANK('Fact_Main'[CRSElapsedTime]))
    )
)

Extended Flight Rate (%) =
DIVIDE([Extended Flights], [Elapsed Time Eligible Flights])

Average Distance (miles) =
CALCULATE(
    AVERAGE('Fact_Main'[Distance]),
    'Fact_Main'[Cancelled] = 0
)

Carrier Delay Minutes =
SUM('Fact_Main'[CarrierDelay])

Weather Delay Minutes =
SUM('Fact_Main'[WeatherDelay])

NAS Delay Minutes =
SUM('Fact_Main'[NASDelay])

Security Delay Minutes =
SUM('Fact_Main'[SecurityDelay])

Late Aircraft Delay Minutes =
SUM('Fact_Main'[LateAircraftDelay])

Total Recorded Cause Minutes =
[Carrier Delay Minutes] +
[Weather Delay Minutes] +
[NAS Delay Minutes] +
[Security Delay Minutes] +
[Late Aircraft Delay Minutes]

Average Dep Delay P90 (min) =
PERCENTILEX.INC(
    FILTER(
        'Fact_Main',
        'Fact_Main'[Cancelled] = 0 &&
        NOT(ISBLANK('Fact_Main'[DepDelayMinutes]))
    ),
    'Fact_Main'[DepDelayMinutes],
    0.9
)

Average Arr Delay P90 (min) =
PERCENTILEX.INC(
    FILTER(
        'Fact_Main',
        'Fact_Main'[Cancelled] = 0 &&
        'Fact_Main'[Diverted] = 0 &&
        NOT(ISBLANK('Fact_Main'[ArrDelayMinutes]))
    ),
    'Fact_Main'[ArrDelayMinutes],
    0.9
)
```

**Lưu ý kỹ thuật DAX:** Một số engine/phiên bản không cho phép biểu thức
trừ trực tiếp trong AVERAGE. Nếu kiểm thử thất bại, tạo calculated
column `ElapsedTimeVariance = ActualElapsedTime - CRSElapsedTime` sau
ETL, rồi dùng `AVERAGE(Fact_Main[ElapsedTimeVariance])`. Các measure P90
dùng `PERCENTILEX.INC`; nếu compiler chưa hỗ trợ, bỏ measure P90 khỏi tự
động sinh và ghi nhận là measure cần bổ sung thủ công. Các measure
nguyên nhân chỉ được diễn giải khi xác nhận NULL/0 theo từ điển nguồn.

------------------------------------------------------------------------

# IV. DANH SÁCH DASHBOARD

## Nguyên tắc thiết kế chung

-   Tất cả trang dùng chung bộ lọc thời gian `FlightDate` và đồng bộ
    slicer phù hợp.
-   KPI Cards mỗi trang tối đa 6.
-   Có tooltip giải thích định nghĩa KPI, mẫu số và điều kiện loại trừ.
-   Mọi tỷ lệ phải hiển thị cả tử số/mẫu số trong tooltip hoặc bảng chi
    tiết.
-   Biểu đồ thời gian mặc định theo tháng; có drill-down Year \> Quarter
    \> Month \> Day.
-   Không hiển thị bản đồ nếu không có tọa độ địa lý hoặc mapping địa lý
    đáng tin cậy. Có thể dùng Filled Map theo State nếu dữ liệu địa lý
    được Power BI nhận diện đúng.
-   Các chart phải phản ứng theo slicer và cross-filter; trang có bảng
    chi tiết hỗ trợ drill-through nếu công cụ sinh được.

------------------------------------------------------------------------

# DASHBOARD 00: EX-00 -- EXECUTIVE OVERVIEW (TỔNG QUAN ĐIỀU HÀNH)

## 1. Mô tả Dashboard

Trang tổng quan dành cho quản lý, cung cấp bức tranh toàn cảnh về quy mô
khai thác, mức độ đúng giờ, chậm chuyến, hủy chuyến, chuyển hướng và xu
hướng biến động theo thời gian. Người dùng có thể nhanh chóng nhận biết
kỳ nào, hãng nào, sân bay nào hoặc tuyến nào đang có hiệu suất kém.

## 2. Nội dung tổng quan

-   Quy mô chuyến bay được báo cáo và số chuyến thực sự khai thác.
-   Tỷ lệ đúng giờ khởi hành và đến nơi.
-   Tỷ lệ hủy chuyến và chuyển hướng.
-   Mức độ chậm trung bình, tổng phút trễ và thời gian hành trình kéo
    dài.
-   Xu hướng theo tháng/quý và nhóm hãng/sân bay/tuyến có ảnh hưởng lớn.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Có bao nhiêu chuyến bay trong kỳ được chọn?
-   Bao nhiêu chuyến thực sự khai thác, bao nhiêu chuyến bị hủy hoặc
    chuyển hướng?
-   Tỷ lệ đúng giờ khởi hành và đến nơi là bao nhiêu?
-   Tình hình chậm chuyến đang cải thiện hay xấu đi theo thời gian?
-   Tổng số phút chậm và thời gian hành trình kéo dài so với lịch là bao
    nhiêu?
-   Hãng hàng không, sân bay và tuyến bay nào đóng góp nhiều chuyến trễ
    nhất?
-   Nguyên nhân chậm trễ nào có tổng số phút cao nhất?
-   Dữ liệu có đủ chất lượng để tin cậy các KPI hay không?

## 4. Slicer

  Slicer              Thuộc tính             Kiểu
  ------------------- ---------------------- -----------------------------
  Flight Date         FlightDate             Between
  Year                Year                   Dropdown
  Quarter             Quarter                Dropdown
  Month               Month                  Dropdown
  Airline             Reporting_Airline      Dropdown
  Origin State        OriginState            Dropdown
  Destination State   DestState              Dropdown
  Flight Status       Cancelled / Diverted   Dropdown hoặc Button Slicer

## 5. KPI Cards

  -----------------------------------------------------------------------
  KPI                                 Nội dung
  ----------------------------------- -----------------------------------
  Total Flights                       Tổng số chuyến bay nguồn

  Operated Flights                    Số chuyến không bị hủy

  Departure On-Time Rate (%)          Tỷ lệ khởi hành không trễ từ 15
                                      phút

  Arrival On-Time Rate (%)            Tỷ lệ đến không trễ từ 15 phút,
                                      loại chuyển hướng

  Cancellation Rate (%)               Tỷ lệ hủy chuyến

  Diversion Rate (%)                  Tỷ lệ chuyển hướng trên chuyến khai
                                      thác
  -----------------------------------------------------------------------

## 6. Danh sách biểu đồ

### EX00-01 -- Flight Volume Trend

Loại: Line chart

-   X-axis: FlightDate (Month/Year)
-   Y-axis: Total Flights
-   Tooltips: Operated Flights, Cancelled Flights, Diverted Flights
-   Drill-down: Year \> Quarter \> Month

### EX00-02 -- Operational Status Composition

Loại: Donut chart

-   Category: Flight Status (Operated, Cancelled)
-   Values: Total Flights
-   Tooltips: Total Flights, tỷ lệ %
-   Ghi chú: Diverted là trạng thái riêng của chuyến đã khai thác, không
    cộng thành một nhóm loại trừ lẫn nhau với Operated.

### EX00-03 -- On-Time Performance Trend

Loại: Line chart

-   X-axis: FlightDate (Month/Year)
-   Y-axis: Departure On-Time Rate (%), Arrival On-Time Rate (%)
-   Series: Loại KPI
-   Tooltips: số chuyến đủ điều kiện, số chuyến trễ 15+, tỷ lệ đúng giờ
-   Kèm Constant Line mục tiêu 80% (chỉ là ngưỡng tham chiếu mặc định;
    cho phép thay đổi).

### EX00-04 -- Delay Minutes by Cause

Loại: Stacked column

-   X-axis: FlightDate (Month)
-   Y-axis: Carrier Delay Minutes, Weather Delay Minutes, NAS Delay
    Minutes, Security Delay Minutes, Late Aircraft Delay Minutes
-   Tooltips: từng nguyên nhân, Total Recorded Cause Minutes
-   Không diễn giải đây là tổng toàn bộ delay nếu dữ liệu nguyên nhân
    không đầy đủ.

### EX00-05 -- Top 10 Airlines by Delayed Flights

Loại: Clustered bar (Top N Filter = 10)

-   Axis: Reporting_Airline
-   Values: Departure Delay Flights 15+ và Arrival Delay Flights 15+
-   Tooltips: Operated Flights, Departure Delay Rate, Arrival Delay Rate

### EX00-06 -- Top 10 Airports / Routes Requiring Attention

Loại: Matrix

-   Rows: Origin, Dest
-   Values: Total Flights, Departure Delay Rate, Arrival Delay Rate,
    Cancellation Rate, Diversion Rate, Average Schedule Overrun
-   Conditional formatting: tô nổi bật tỷ lệ trễ cao và số chuyến đủ
    lớn.

------------------------------------------------------------------------

# DASHBOARD 01: FL-01 -- FLIGHT PERFORMANCE (PHÂN TÍCH CHUYẾN BAY)

## 1. Mô tả Dashboard

Phân tích ở cấp độ chuyến bay, tập trung vào lịch trình, giờ khởi
hành/đến thực tế, độ trễ, thời gian taxi, thời gian bay và trạng thái
chuyến. Trang hỗ trợ tìm các chuyến có độ trễ cao, hành trình kéo dài
hoặc bất thường về thời gian khai thác.

## 2. Nội dung tổng quan

-   Số chuyến, số chuyến khai thác, số chuyến trễ và chuyến hủy.
-   Phân bố độ trễ khởi hành/đến.
-   So sánh giờ lịch với giờ thực tế.
-   So sánh thời gian bay dự kiến và thực tế.
-   Thời gian taxi-out, airtime, taxi-in.
-   Danh sách chuyến bay bất thường để điều tra.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Chuyến bay nào khởi hành trễ nhiều nhất và đến trễ nhiều nhất?
-   Chuyến nào có độ lệch thời gian bay thực tế so với lịch lớn nhất?
-   Chậm khởi hành có đi kèm chậm đến hay được bù lại trong hành trình?
-   Bao nhiêu phút bị tiêu tốn ở giai đoạn taxi-out, bay trên không và
    taxi-in?
-   Chậm chuyến tập trung vào khung giờ khởi hành nào?
-   Phân bố độ trễ có lệch mạnh do một nhóm chuyến cực đoan hay không?
-   Bao nhiêu chuyến có dữ liệu thời gian thiếu hoặc bất hợp lý?
-   Chuyến hủy/chuyển hướng có đặc điểm thời gian và thời điểm nào nổi
    bật?

## 4. Slicer

  Slicer                Thuộc tính                        Kiểu
  --------------------- --------------------------------- -------------
  Flight Date           FlightDate                        Between
  Airline               Reporting_Airline                 Dropdown
  Flight Number         Flight_Number_Reporting_Airline   Text Slicer
  Origin Airport        Origin                            Dropdown
  Destination Airport   Dest                              Dropdown
  Departure Delay 15+   DepDel15                          Dropdown
  Arrival Delay 15+     ArrDel15                          Dropdown
  Cancelled             Cancelled                         Dropdown
  Diverted              Diverted                          Dropdown
  Departure Hour        CRSDepTime_Time (derived hour)    Dropdown

## 5. KPI Cards

  -----------------------------------------------------------------------
  KPI                                 Nội dung
  ----------------------------------- -----------------------------------
  Total Flights                       Tổng số chuyến

  Departure Delay Flights 15+         Số chuyến khởi hành trễ từ 15 phút

  Arrival Delay Flights 15+           Số chuyến đến trễ từ 15 phút

  Average Departure Delay (min)       Trễ khởi hành trung bình

  Average Arrival Delay (min)         Trễ đến trung bình

  Average Schedule Overrun (min)      Thời gian thực tế vượt lịch trung
                                      bình
  -----------------------------------------------------------------------

## 6. Danh sách biểu đồ

### FL01-01 -- Scheduled vs Actual Departure Time

Loại: Line chart

-   X-axis: FlightDate hoặc CRSDepTime_Time (Hour)
-   Y-axis: số chuyến theo giờ
-   Series: lịch khởi hành / giờ khởi hành thực tế (nếu chuyển được về
    phân bố giờ)
-   Tooltips: Reporting_Airline, Origin, Dest, Flight Number
-   Ghi chú: không lấy trung bình trực tiếp của số HHMM.

### FL01-02 -- Departure Delay Distribution

Loại: Histogram

-   Category: DepDelayMinutes (bin)
-   Values: số chuyến
-   Filter: Cancelled = 0
-   Tooltips: số chuyến, tỷ lệ chuyến, P50/P90 nếu hỗ trợ.

### FL01-03 -- Arrival Delay Distribution

Loại: Histogram

-   Category: ArrDelayMinutes (bin)
-   Values: số chuyến
-   Filter: Cancelled = 0, Diverted = 0
-   Tooltips: số chuyến, tỷ lệ chuyến.

### FL01-04 -- Scheduled vs Actual Elapsed Time

Loại: Clustered column

-   X-axis: Route hoặc khoảng Distance (bin)
-   Y-axis: Average Scheduled Elapsed Time (min), Average Actual Elapsed
    Time (min)
-   Tooltips: Average Schedule Overrun, Total Flights
-   Filter: Cancelled = 0, Diverted = 0.

### FL01-05 -- Flight Time Components

Loại: Stacked column

-   X-axis: Reporting_Airline hoặc Route
-   Y-axis: Average Taxi Out (min), Average Air Time (min), Average Taxi
    In (min)
-   Tooltips: Total Flights, Average Actual Elapsed Time
-   Ghi chú: các thành phần thời gian không nhất thiết cộng khớp tuyệt
    đối do định nghĩa/thiếu dữ liệu.

### FL01-06 -- Flights with Highest Delay

Loại: Table

-   Columns: FlightDate, Reporting_Airline,
    Flight_Number_Reporting_Airline, Origin, Dest, CRSDepTime, DepTime,
    DepDelayMinutes, CRSArrTime, ArrTime, ArrDelayMinutes,
    CRSElapsedTime, ActualElapsedTime, Diverted
-   Sort: DepDelayMinutes Desc hoặc ArrDelayMinutes Desc
-   Filter: Cancelled = 0
-   Cho phép drill-through tới chi tiết chuyến bay.

### FL01-07 -- Delay vs Schedule Overrun

Loại: Scatter / Bubble / Dot Plot

-   X: DepDelayMinutes
-   Y: ArrDelayMinutes
-   Size: Distance
-   Series: Reporting_Airline
-   Tooltips: FlightDate, Flight Number, Origin, Dest,
    ActualElapsedTime, CRSElapsedTime
-   Filter: Cancelled = 0, Diverted = 0
-   Mục đích: nhận diện chuyến khởi hành trễ nhưng bù thời gian và
    chuyến tiếp tục trễ khi đến.

------------------------------------------------------------------------

# DASHBOARD 02: AP-02 -- AIRPORT PERFORMANCE (PHÂN TÍCH SÂN BAY)

## 1. Mô tả Dashboard

Đánh giá hiệu suất sân bay theo hai vai trò: sân bay khởi hành và sân
bay đến. Phân tích lưu lượng, chậm khởi hành, chậm đến, hủy chuyến,
chuyển hướng và thời gian taxi. Không gộp sân bay đi và sân bay đến
thành cùng một vai trò trong cùng phép đo.

## 2. Nội dung tổng quan

-   Sân bay có lưu lượng khai thác lớn.
-   Sân bay có tỷ lệ chậm khởi hành cao.
-   Sân bay có tỷ lệ chậm đến cao.
-   Sân bay có tỷ lệ hủy/chuyển hướng cao.
-   Taxi-out tại sân bay khởi hành và taxi-in tại sân bay đến.
-   Phân bố theo thành phố, bang và thời gian.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Sân bay nào có số chuyến khởi hành và đến lớn nhất?
-   Sân bay nào có tỷ lệ chậm khởi hành cao nhất?
-   Sân bay nào thường xuyên tiếp nhận chuyến đến trễ?
-   Sân bay nào có thời gian taxi-out trung bình cao?
-   Sân bay nào có tỷ lệ hủy hoặc chuyển hướng cao?
-   Hiệu suất sân bay thay đổi theo tháng, quý, ngày trong tuần và khung
    giờ ra sao?
-   Có sự khác biệt giữa sân bay có lưu lượng lớn và sân bay có tỷ lệ
    trễ cao không?
-   Những cặp sân bay nào đóng góp nhiều chuyến trễ nhất?

## 4. Slicer

  Slicer                   Thuộc tính               Kiểu
  ------------------------ ------------------------ ----------
  Flight Date              FlightDate               Between
  Year / Quarter / Month   Year / Quarter / Month   Dropdown
  Origin Airport           Origin                   Dropdown
  Origin City              OriginCityName           Dropdown
  Origin State             OriginState              Dropdown
  Destination Airport      Dest                     Dropdown
  Destination City         DestCityName             Dropdown
  Destination State        DestState                Dropdown
  Airline                  Reporting_Airline        Dropdown
  Day of Week              DayOfWeek                Dropdown

## 5. KPI Cards

  -----------------------------------------------------------------------
  KPI                                 Nội dung
  ----------------------------------- -----------------------------------
  Total Origin Flights                Số chuyến khởi hành từ sân bay đang
                                      chọn

  Total Destination Flights           Số chuyến có sân bay đến theo kế
                                      hoạch là sân bay đang chọn

  Departure Delay Rate 15+ (%)        Tỷ lệ chuyến khởi hành trễ

  Arrival Delay Rate 15+ (%)          Tỷ lệ chuyến đến trễ

  Average Taxi Out (min)              Taxi-out trung bình tại sân bay đi

  Cancellation Rate (%)               Tỷ lệ hủy chuyến trong ngữ cảnh sân
                                      bay
  -----------------------------------------------------------------------

## 6. Danh sách biểu đồ

### AP02-01 -- Top 10 Origin Airports by Flight Volume

Loại: Horizontal bar chart (Top N Filter = 10)

-   Axis: Origin
-   Values: Total Flights
-   Tooltips: OriginCityName, OriginState, Departure Delay Rate, Average
    Taxi Out.

### AP02-02 -- Top 10 Airports by Departure Delay Rate

Loại: Clustered bar (Top N Filter = 10)

-   Axis: Origin
-   Values: Departure Delay Rate 15+ (%)
-   Tooltips: Operated Flights, Departure Delay Flights 15+, Average
    Departure Delay
-   Áp dụng ngưỡng số chuyến tối thiểu để tránh xếp hạng sân bay ít
    chuyến thiếu ổn định.

### AP02-03 -- Top 10 Airports by Arrival Delay Rate

Loại: Clustered bar (Top N Filter = 10)

-   Axis: Dest
-   Values: Arrival Delay Rate 15+ (%)
-   Tooltips: Arrival Eligible Flights, Arrival Delay Flights 15+,
    Average Arrival Delay.

### AP02-04 -- Airport Taxi-Out Performance

Loại: Bar chart

-   Axis: Origin
-   Values: Average Taxi Out (min)
-   Tooltips: Total Flights, Departure Delay Rate
-   Filter: Cancelled = 0.

### AP02-05 -- Airport Delay Trend

Loại: Line chart

-   X-axis: FlightDate (Month)
-   Y-axis: Departure Delay Rate 15+ (%), Arrival Delay Rate 15+ (%)
-   Small multiples: OriginState hoặc Origin
-   Tooltips: số chuyến đủ điều kiện, số chuyến trễ.

### AP02-06 -- Airport Performance Matrix

Loại: Matrix

-   Rows: OriginState \> Origin \> OriginCityName
-   Values: Total Flights, Departure Delay Rate, Average Departure
    Delay, Average Taxi Out, Cancellation Rate
-   Conditional formatting: cảnh báo tỷ lệ trễ cao.

### AP02-07 -- Airport Network / Route Contribution

Loại: Matrix hoặc Sankey (nếu được hỗ trợ)

-   Source: Origin
-   Destination: Dest
-   Weight: Total Flights
-   Tooltips: Departure Delay Rate, Arrival Delay Rate, Diverted Flights
-   Nếu dùng Sankey, tuyến phải là hướng Origin -\> Dest.

------------------------------------------------------------------------

# DASHBOARD 03: AL-03 -- AIRLINE PERFORMANCE (PHÂN TÍCH HÃNG HÀNG KHÔNG)

## 1. Mô tả Dashboard

So sánh hiệu suất khai thác giữa các hãng hàng không theo quy mô, độ
đúng giờ, thời gian trễ, hủy chuyến, chuyển hướng, thời gian taxi và
nguyên nhân chậm. Mục tiêu là tìm hãng có hiệu suất tốt, hãng cần cải
thiện và yếu tố tác động.

## 2. Nội dung tổng quan

-   Số chuyến mỗi hãng.
-   Tỷ lệ đúng giờ khởi hành/đến.
-   Độ trễ trung bình và tổng phút trễ.
-   Tỷ lệ hủy/chuyển hướng.
-   Cơ cấu nguyên nhân trễ.
-   Xu hướng hiệu suất hãng theo thời gian.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Hãng nào khai thác nhiều chuyến nhất?
-   Hãng nào có tỷ lệ khởi hành đúng giờ cao nhất?
-   Hãng nào có tỷ lệ đến đúng giờ cao nhất?
-   Hãng nào có số phút trễ trung bình và P90 cao nhất?
-   Hãng nào có tỷ lệ hủy/chuyển hướng cao?
-   Nguyên nhân chậm trễ chủ yếu của từng hãng là gì?
-   Hiệu suất của mỗi hãng biến động ra sao theo tháng/quý?
-   Khi so sánh hãng, kết quả có bị ảnh hưởng bởi cơ cấu tuyến bay, sân
    bay và khoảng cách không?

## 4. Slicer

  Slicer                Thuộc tính             Kiểu
  --------------------- ---------------------- ----------
  Flight Date           FlightDate             Between
  Airline               Reporting_Airline      Dropdown
  Origin Airport        Origin                 Dropdown
  Destination Airport   Dest                   Dropdown
  Origin State          OriginState            Dropdown
  Destination State     DestState              Dropdown
  Route                 RouteLabel (derived)   Dropdown
  Cancelled             Cancelled              Dropdown
  Diverted              Diverted               Dropdown

## 5. KPI Cards

  KPI                             Nội dung
  ------------------------------- --------------------------
  Total Flights                   Tổng số chuyến hãng
  Operated Flights                Số chuyến khai thác
  Departure On-Time Rate (%)      Tỷ lệ đúng giờ khởi hành
  Arrival On-Time Rate (%)        Tỷ lệ đúng giờ đến
  Average Departure Delay (min)   Trễ khởi hành trung bình
  Cancellation Rate (%)           Tỷ lệ hủy chuyến

## 6. Danh sách biểu đồ

### AL03-01 -- Airline Flight Volume

Loại: Clustered bar chart

-   Axis: Reporting_Airline
-   Values: Total Flights, Operated Flights
-   Tooltips: Cancelled Flights, Diverted Flights.

### AL03-02 -- Airline On-Time Performance Comparison

Loại: Clustered column

-   X-axis: Reporting_Airline
-   Y-axis: Departure On-Time Rate (%), Arrival On-Time Rate (%)
-   Kèm Constant Line mục tiêu 80%.
-   Tooltips: số chuyến đủ điều kiện, số chuyến trễ.

### AL03-03 -- Airline Delay Severity

Loại: Scatter / Bubble / Dot Plot

-   X: Average Departure Delay (min)
-   Y: Average Arrival Delay (min)
-   Size: Operated Flights
-   Series: Reporting_Airline
-   Tooltips: P90 departure/arrival delay, cancellation rate, diversion
    rate.

### AL03-04 -- Delay Causes by Airline

Loại: Stacked bar chart

-   Axis: Reporting_Airline
-   Values: Carrier Delay Minutes, Weather Delay Minutes, NAS Delay
    Minutes, Security Delay Minutes, Late Aircraft Delay Minutes
-   Tooltips: Total Recorded Cause Minutes và tỷ trọng từng nguyên nhân.

### AL03-05 -- Airline Performance Trend

Loại: Line chart

-   X-axis: FlightDate (Month)
-   Y-axis: Departure On-Time Rate (%), Arrival On-Time Rate (%)
-   Series: Reporting_Airline
-   Small multiples hoặc bộ lọc hãng nếu quá nhiều đường.

### AL03-06 -- Airline Cancellation and Diversion

Loại: Clustered column

-   X-axis: Reporting_Airline
-   Y-axis: Cancellation Rate (%), Diversion Rate (%)
-   Tooltips: Cancelled Flights, Diverted Flights, Total Flights.

### AL03-07 -- Airline Performance Detail

Loại: Matrix

-   Rows: Reporting_Airline
-   Values: Total Flights, Operated Flights, Departure On-Time Rate,
    Arrival On-Time Rate, Average Departure Delay, Average Arrival
    Delay, Cancellation Rate, Diversion Rate, Average Taxi Out
-   Sort: Departure Delay Rate Desc hoặc Arrival Delay Rate Desc.

------------------------------------------------------------------------

# DASHBOARD 04: RT-04 -- ROUTE PERFORMANCE (PHÂN TÍCH TUYẾN BAY)

## 1. Mô tả Dashboard

Phân tích hiệu suất theo tuyến bay có hướng Origin -\> Dest. Tìm tuyến
có lưu lượng lớn, tuyến thường xuyên chậm, tuyến có thời gian bay thực
tế vượt lịch và tuyến có tỷ lệ hủy/chuyển hướng đáng chú ý.

## 2. Nội dung tổng quan

-   Số chuyến theo tuyến.
-   Tỷ lệ đúng giờ theo tuyến.
-   Thời gian bay dự kiến và thực tế.
-   Khoảng cách và hiệu suất theo nhóm khoảng cách.
-   Các tuyến có độ trễ cao, thời gian kéo dài hoặc chuyển hướng.
-   Ma trận luồng chuyến giữa sân bay đi và sân bay đến.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Tuyến bay nào có lưu lượng lớn nhất?
-   Tuyến nào có tỷ lệ chậm khởi hành/đến cao nhất?
-   Tuyến nào có thời gian thực tế vượt lịch nhiều nhất?
-   Tuyến dài có xu hướng trễ nhiều hơn tuyến ngắn không?
-   Có tuyến nào thường khởi hành trễ nhưng bù được thời gian trên
    không?
-   Tuyến nào có tỷ lệ hủy hoặc chuyển hướng cao?
-   Hiệu suất tuyến biến động theo mùa, tháng, ngày trong tuần và hãng
    như thế nào?
-   Một hãng có hiệu suất khác nhau ra sao trên cùng một tuyến?

## 4. Slicer

  Slicer              Thuộc tính          Kiểu
  ------------------- ------------------- ----------------------
  Flight Date         FlightDate          Between
  Origin              Origin              Dropdown
  Destination         Dest                Dropdown
  Origin State        OriginState         Dropdown
  Destination State   DestState           Dropdown
  Airline             Reporting_Airline   Dropdown
  Distance            Distance            Numeric range / bins
  Day of Week         DayOfWeek           Dropdown
  Diverted            Diverted            Dropdown

## 5. KPI Cards

  KPI                              Nội dung
  -------------------------------- --------------------------------
  Total Routes                     Số tuyến có hướng phân biệt
  Total Flights                    Tổng số chuyến
  Average Distance (miles)         Khoảng cách trung bình
  Departure Delay Rate 15+ (%)     Tỷ lệ khởi hành trễ
  Arrival Delay Rate 15+ (%)       Tỷ lệ đến trễ
  Average Schedule Overrun (min)   Thời gian vượt lịch trung bình

## 6. Danh sách biểu đồ

### RT04-01 -- Top 10 Routes by Flight Volume

Loại: Horizontal bar chart (Top N Filter = 10)

-   Axis: RouteLabel (Origin + " → " + Dest)
-   Values: Total Flights
-   Tooltips: Origin, Dest, Distance, Airline Count.

### RT04-02 -- Top 10 Routes by Arrival Delay Rate

Loại: Bar chart (Top N Filter = 10)

-   Axis: RouteLabel
-   Values: Arrival Delay Rate 15+ (%)
-   Tooltips: Arrival Eligible Flights, Arrival Delay Flights 15+,
    Average Arrival Delay
-   Chỉ xếp hạng tuyến đạt ngưỡng số chuyến tối thiểu.

### RT04-03 -- Route Scheduled vs Actual Duration

Loại: Clustered bar chart

-   Axis: RouteLabel
-   Values: Average Scheduled Elapsed Time (min), Average Actual Elapsed
    Time (min)
-   Tooltips: Average Schedule Overrun, Distance, Total Flights.

### RT04-04 -- Distance vs Schedule Overrun

Loại: Scatter / Bubble / Dot Plot

-   X: Distance
-   Y: Average Schedule Overrun (min)
-   Size: Total Flights
-   Series: RouteLabel hoặc Airline
-   Tooltips: Average Air Time, Average Taxi Out, Average Taxi In.

### RT04-05 -- Origin-Destination Flight Flow

Loại: Sankey

-   Source: Origin
-   Destination: Dest
-   Weight: Total Flights
-   Tooltips: Departure Delay Rate, Arrival Delay Rate, Diverted Flights
-   Nếu Sankey không được hỗ trợ, dùng Matrix với Rows=Origin,
    Columns=Dest, Values=Total Flights.

### RT04-06 -- Route Performance Heatmap

Loại: Matrix (Pivot / Heatmap)

-   Rows: Origin
-   Columns: Dest
-   Values: Arrival Delay Rate 15+ (%) hoặc Average Schedule Overrun
    (min)
-   Conditional formatting: màu theo mức độ trễ.
-   Tooltips: Total Flights, Average Distance, Cancellation Rate.

### RT04-07 -- Route Performance by Airline

Loại: Matrix

-   Rows: RouteLabel
-   Columns: Reporting_Airline
-   Values: Total Flights, Departure Delay Rate, Arrival Delay Rate,
    Average Schedule Overrun
-   Mục tiêu: so sánh hãng trên cùng tuyến.

------------------------------------------------------------------------

# DASHBOARD 05: DL-05 -- DELAY ANALYSIS & ROOT CAUSE (PHÂN TÍCH CHẬM CHUYẾN VÀ NGUYÊN NHÂN)

## 1. Mô tả Dashboard

Trang phân tích chuyên sâu các điểm phát sinh chậm trễ trong chuỗi khai
thác chuyến bay: chậm khởi hành, taxi-out kéo dài, thời gian bay vượt
lịch, taxi-in kéo dài và chậm đến. Đồng thời phân rã nguyên nhân được
ghi nhận gồm hãng hàng không, thời tiết, hệ thống hàng không quốc gia,
an ninh và máy bay đến muộn từ chuyến trước.

## 2. Nội dung tổng quan

-   Tỷ lệ và số chuyến chậm khởi hành/đến.
-   Tổng phút trễ và mức độ trễ trung bình/P90.
-   Phân tích chênh lệch `ActualElapsedTime - CRSElapsedTime`.
-   Phân rã thời gian taxi-out, airtime và taxi-in.
-   Cơ cấu số phút theo từng nguyên nhân chậm.
-   Phân tích nguyên nhân theo hãng, sân bay, tuyến, tháng, thứ và giờ.
-   Đánh giá tác động trễ dây chuyền qua `LateAircraftDelay`.
-   Phân biệt dữ liệu nguyên nhân thiếu với nguyên nhân bằng 0.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

### A. Chậm khởi hành

-   Có bao nhiêu chuyến khởi hành trễ từ 15 phút?
-   Trễ khởi hành trung bình và P90 là bao nhiêu phút?
-   Chậm khởi hành tập trung ở hãng, sân bay đi, tuyến và khung giờ nào?
-   Chậm khởi hành có tăng vào ngày trong tuần hoặc tháng cụ thể không?
-   Bao nhiêu chuyến khởi hành sớm, đúng giờ hoặc trễ?

### B. Chậm trong quá trình khai thác

-   Taxi-out trung bình ở sân bay nào cao nhất?
-   Thời gian bay thực tế có vượt thời gian dự kiến không?
-   Taxi-in có góp phần làm chậm thời điểm hoàn tất hành trình không?
-   Giai đoạn nào có mức chênh lệch thời gian lớn nhất: taxi-out, air
    time hay taxi-in?
-   Các chuyến khởi hành trễ có tiếp tục đến trễ hay có thể bù thời gian
    trên không?

### C. Chậm đến

-   Có bao nhiêu chuyến đến trễ từ 15 phút?
-   Trễ đến trung bình/P90 là bao nhiêu?
-   Sân bay đến và tuyến nào có tỷ lệ đến trễ cao?
-   Chậm khởi hành giải thích được bao nhiêu biến động chậm đến?
-   Có chuyến nào khởi hành đúng giờ nhưng vẫn đến trễ đáng kể?

### D. Nguyên nhân chậm trễ

-   Nguyên nhân nào có tổng số phút trễ được ghi nhận lớn nhất?
-   Nguyên nhân nào xuất hiện nhiều ở từng hãng/sân bay/tuyến?
-   WeatherDelay, NASDelay và SecurityDelay biến động theo mùa/tháng như
    thế nào?
-   CarrierDelay và LateAircraftDelay có tập trung ở một số hãng không?
-   Tỷ lệ dữ liệu nguyên nhân có giá trị là bao nhiêu? Bao nhiêu bản ghi
    bị thiếu?
-   Tổng phút theo các nguyên nhân có khác
    DepDelayMinutes/ArrDelayMinutes không? Nếu khác, chênh lệch là bao
    nhiêu và có phù hợp với định nghĩa nguồn không?

### E. Trễ dây chuyền

-   LateAircraftDelay chiếm bao nhiêu phần trăm tổng phút nguyên nhân
    được ghi nhận?
-   Hãng/sân bay/tuyến nào có LateAircraftDelay cao?
-   Trễ dây chuyền có tăng vào các khung giờ muộn trong ngày không?
-   Có mối liên hệ giữa LateAircraftDelay và DepDelayMinutes không?
-   Dữ liệu hiện tại có đủ để truy vết một máy bay cụ thể qua các chuyến
    liên tiếp không? Nếu không có Aircraft Tail Number/ID, chỉ được phân
    tích chỉ báo LateAircraftDelay, không khẳng định chuỗi máy bay cụ
    thể.

## 4. Slicer

  Slicer                Thuộc tính                             Kiểu
  --------------------- -------------------------------------- ----------
  Flight Date           FlightDate                             Between
  Airline               Reporting_Airline                      Dropdown
  Origin Airport        Origin                                 Dropdown
  Destination Airport   Dest                                   Dropdown
  Route                 RouteLabel (derived)                   Dropdown
  Day of Week           DayOfWeek                              Dropdown
  Departure Hour        CRSDepTime_Time (derived hour)         Dropdown
  DepDel15              DepDel15                               Dropdown
  ArrDel15              ArrDel15                               Dropdown
  Cancelled             Cancelled                              Dropdown
  Diverted              Diverted                               Dropdown
  Delay Cause           DelayCause (unpivoted derived table)   Dropdown

## 5. KPI Cards

  -----------------------------------------------------------------------
  KPI                                 Nội dung
  ----------------------------------- -----------------------------------
  Departure Delay Rate 15+ (%)        Tỷ lệ khởi hành trễ

  Arrival Delay Rate 15+ (%)          Tỷ lệ đến trễ

  Total Departure Delay Minutes       Tổng phút trễ khởi hành

  Total Arrival Delay Minutes         Tổng phút trễ đến

  Average Schedule Overrun (min)      Thời gian thực tế vượt lịch trung
                                      bình

  Total Recorded Cause Minutes        Tổng phút theo các nguyên nhân được
                                      ghi nhận
  -----------------------------------------------------------------------

## 6. Danh sách biểu đồ

### DL05-01 -- Departure Delay Trend

Loại: Line chart

-   X-axis: FlightDate (Month)
-   Y-axis: Departure Delay Rate 15+ (%), Average Departure Delay (min)
-   Y2: Average Departure Delay (min) nếu hỗ trợ Secondary Y-Axis
-   Tooltips: Operated Flights, Departure Delay Flights 15+, Total
    Departure Delay Minutes.

### DL05-02 -- Arrival Delay Trend

Loại: Line chart

-   X-axis: FlightDate (Month)
-   Y-axis: Arrival Delay Rate 15+ (%), Average Arrival Delay (min)
-   Filter: Cancelled=0, Diverted=0
-   Tooltips: Arrival Eligible Flights, Arrival Delay Flights 15+, Total
    Arrival Delay Minutes.

### DL05-03 -- Delay Cause Contribution

Loại: Donut chart

-   Category: DelayCause
-   Values: Delay Cause Minutes
-   Nhóm: CarrierDelay, WeatherDelay, NASDelay, SecurityDelay,
    LateAircraftDelay
-   Chỉ tính các giá trị nguyên nhân hợp lệ; hiển thị coverage dữ liệu
    nguyên nhân.

### DL05-04 -- Delay Cause by Month

Loại: Stacked column

-   X-axis: FlightDate (Month)
-   Y-axis: Delay Cause Minutes
-   Legend: DelayCause
-   Tooltips: từng nguyên nhân, tổng phút nguyên nhân, tỷ lệ coverage.

### DL05-05 -- Delay Cause by Airline

Loại: Stacked bar

-   Axis: Reporting_Airline
-   Values: Carrier Delay Minutes, Weather Delay Minutes, NAS Delay
    Minutes, Security Delay Minutes, Late Aircraft Delay Minutes
-   Tooltips: Total Flights, Departure Delay Rate, Arrival Delay Rate.

### DL05-06 -- Delay Propagation: Departure vs Arrival Delay

Loại: Scatter / Bubble / Dot Plot

-   X: DepDelayMinutes
-   Y: ArrDelayMinutes
-   Size: Distance
-   Series: Reporting_Airline
-   Tooltips: FlightDate, Origin, Dest, TaxiOut, AirTime, TaxiIn,
    ActualElapsedTime, CRSElapsedTime
-   Filter: Cancelled=0, Diverted=0
-   Mục đích: nhận diện quan hệ giữa trễ khởi hành và trễ đến, không suy
    diễn quan hệ nhân quả chỉ từ tương quan.

### DL05-07 -- Operational Delay Stages

Loại: Clustered column

-   X-axis: Reporting_Airline hoặc Origin
-   Y-axis: Average Taxi Out (min), Average Air Time (min), Average Taxi
    In (min)
-   Tooltips: Average Schedule Overrun, Departure Delay Rate, Arrival
    Delay Rate
-   Mục tiêu: tìm công đoạn có thời lượng bất thường.

### DL05-08 -- Schedule vs Actual Duration Variance

Loại: Waterfall chart

-   Category: các thành phần thời gian (TaxiOut, AirTime, TaxiIn) nếu
    được chuẩn hóa thành các measure tương thích
-   Y: chênh lệch thời gian so với lịch hoặc thời lượng thành phần
-   Ghi chú: chỉ dùng Waterfall khi có định nghĩa cộng trừ hợp lệ; nếu
    không, thay bằng Clustered column Actual vs Scheduled.

### DL05-09 -- Top 10 Airports by Total Delay Minutes

Loại: Horizontal bar chart (Top N Filter = 10)

-   Axis: Origin
-   Values: Total Departure Delay Minutes
-   Tooltips: Total Flights, Departure Delay Rate, Average Taxi Out.

### DL05-10 -- Top 10 Routes by Schedule Overrun

Loại: Horizontal bar chart (Top N Filter = 10)

-   Axis: RouteLabel
-   Values: Average Schedule Overrun (min)
-   Tooltips: Total Flights, Average Scheduled Elapsed Time, Average
    Actual Elapsed Time, Arrival Delay Rate.

### DL05-11 -- Delay Cause Pareto

Loại: Line and clustered column

-   X-axis: DelayCause
-   Column Y: Delay Cause Minutes
-   Line Y2: Cumulative Delay Cause Share (%)
-   Sort: Delay Cause Minutes Desc
-   Mục đích: xác định nhóm nguyên nhân đóng góp phần lớn số phút được
    ghi nhận.

### DL05-12 -- Delay Investigation Detail

Loại: Table

-   Columns: FlightDate, Reporting_Airline,
    Flight_Number_Reporting_Airline, Origin, Dest, CRSDepTime, DepTime,
    DepDelayMinutes, TaxiOut, WheelsOff, WheelsOn, TaxiIn, CRSArrTime,
    ArrTime, ArrDelayMinutes, CRSElapsedTime, ActualElapsedTime,
    AirTime, CarrierDelay, WeatherDelay, NASDelay, SecurityDelay,
    LateAircraftDelay
-   Sort: tổng độ trễ giảm dần
-   Filter mặc định: Cancelled=0
-   Cho phép lọc chuyến có độ trễ lớn, thời gian hành trình vượt lịch
    hoặc dữ liệu chất lượng thấp.

------------------------------------------------------------------------

# DASHBOARD 06: DQ-06 -- DATA QUALITY & EXCEPTIONS (CHẤT LƯỢNG DỮ LIỆU)

## 1. Mô tả Dashboard

Trang dành cho người quản trị dữ liệu/nhà phân tích để giám sát mức độ
đầy đủ, hợp lệ, nhất quán và khả năng sử dụng của dữ liệu CSV. Các KPI
nghiệp vụ cần đi kèm chỉ báo chất lượng để tránh kết luận sai do thiếu
hoặc sai dữ liệu.

## 2. Nội dung tổng quan

-   Số dòng đọc, hợp lệ, quarantine và loại bỏ.
-   Tỷ lệ NULL theo cột.
-   Trùng lặp hoàn toàn và trùng khóa tự nhiên.
-   Sai định dạng ngày/giờ, ngoài miền, trạng thái xung đột.
-   Cờ DepDel15/ArrDel15 không khớp số phút trễ.
-   Trường nguyên nhân chậm trễ thiếu hoặc âm.
-   Bảng chi tiết lỗi có nguồn file và số dòng.

## 3. Requirement / câu hỏi nghiệp vụ cần trả lời

-   Có bao nhiêu dòng dữ liệu được nạp từ các file CSV?
-   Bao nhiêu dòng bị loại và vì sao?
-   Cột nào có tỷ lệ thiếu dữ liệu cao nhất?
-   Có bao nhiêu giá trị giờ HHMM không hợp lệ?
-   Có bao nhiêu dòng Year/Month/Day/Quarter không khớp FlightDate?
-   Có bao nhiêu bản ghi trùng hoàn toàn và trùng khóa có xung đột?
-   Có bao nhiêu chuyến Cancelled=1 nhưng vẫn có giờ khai thác?
-   Có bao nhiêu cờ trễ không khớp với số phút trễ?
-   Các KPI nào bị ảnh hưởng bởi dữ liệu thiếu?

## 4. Slicer

  Slicer               Thuộc tính                   Kiểu
  -------------------- ---------------------------- ----------
  Flight Date          FlightDate                   Between
  Source File          SourceFileName (derived)     Dropdown
  Quality Issue Type   QualityIssueType (derived)   Dropdown
  Airline              Reporting_Airline            Dropdown
  Origin               Origin                       Dropdown
  Destination          Dest                         Dropdown

## 5. KPI Cards

  -----------------------------------------------------------------------
  KPI                                 Nội dung
  ----------------------------------- -----------------------------------
  Rows Read                           Tổng dòng đọc

  Valid Fact Rows                     Số dòng được nạp vào Fact_Main

  Quarantined Rows                    Số dòng bị cách ly

  Exact Duplicates Removed            Số bản sao hoàn toàn bị loại

  Rows with Quality Issues            Số dòng có ít nhất một lỗi/cảnh báo

  Average Column Completeness (%)     Mức đầy đủ trung bình của các cột
                                      được kiểm soát
  -----------------------------------------------------------------------

## 6. Danh sách biểu đồ

### DQ06-01 -- Data Load Reconciliation

Loại: Funnel chart

-   Category: Rows Read, Valid Fact Rows, Quarantined Rows, Removed Rows
-   Values: số dòng
-   Ghi chú: các nhóm phải được định nghĩa loại trừ lẫn nhau để không
    cộng trùng.

### DQ06-02 -- Missing Values by Column

Loại: Horizontal bar chart

-   Axis: Column Name
-   Values: Missing Count hoặc Missing Rate (%)
-   Sort: Missing Rate Desc.

### DQ06-03 -- Quality Issues by Type

Loại: Donut chart

-   Category: QualityIssueType
-   Values: số bản ghi lỗi/cảnh báo.

### DQ06-04 -- Data Quality Trend

Loại: Line chart

-   X-axis: LoadBatch hoặc FlightDate
-   Y-axis: Rows with Quality Issues, Valid Fact Rows
-   Tooltips: tỷ lệ lỗi.

### DQ06-05 -- Invalid Time and Calendar Records

Loại: Clustered bar

-   Axis: InvalidTimeFlag / CalendarAttributeMismatch /
    DelayFlagMismatch
-   Values: số bản ghi.

### DQ06-06 -- Exception Records

Loại: Table

-   Columns: SourceFileName, SourceRowNumber, FlightDate,
    Reporting_Airline, Flight_Number_Reporting_Airline, Origin, Dest,
    QualityIssueType, OriginalValue, ActionTaken
-   Mục tiêu: truy vết lỗi tới file và dòng nguồn.

------------------------------------------------------------------------

# V. QUY TẮC SLICER ĐỒNG BỘ, DRILL-THROUGH VÀ TƯƠNG TÁC

## 5.1. Sync Slicers

-   Đồng bộ `FlightDate` trên tất cả Dashboard.
-   Đồng bộ `Reporting_Airline` trên EX-00, FL-01, AP-02, RT-04, DL-05.
-   Đồng bộ `Origin` và `Dest` trên các trang có phân tích sân
    bay/tuyến.
-   Không đồng bộ slicer trạng thái nếu trang có định nghĩa mẫu số riêng
    và cần mặc định loại chuyến hủy/chuyển hướng.
-   Slicer trạng thái mặc định không chọn một trạng thái duy nhất; cần
    cho phép người dùng xem toàn bộ dữ liệu.

## 5.2. Drill-through

-   Từ hãng hàng không -\> trang Airline Performance với hãng được chọn.
-   Từ sân bay -\> trang Airport Performance với sân bay được chọn và
    đúng vai trò Origin/Dest.
-   Từ tuyến -\> trang Route Performance với Origin, Dest được chọn.
-   Từ điểm trên biểu đồ trễ -\> trang Flight Detail với FlightDate,
    Airline, Flight Number, Origin, Dest.
-   Từ KPI chất lượng -\> trang Data Quality với loại lỗi được chọn.

## 5.3. Tooltip

Tooltip của tỷ lệ phải bao gồm: - Tử số. - Mẫu số đủ điều kiện. - Tỷ lệ
phần trăm. - Số bản ghi bị thiếu dữ liệu của KPI. - Điều kiện loại trừ
Cancelled/Diverted (nếu có).

------------------------------------------------------------------------

# VI. YÊU CẦU ĐỊNH DẠNG & TRÌNH BÀY POWER BI

-   Khổ trang 16:9.
-   Tiêu đề trang thể hiện rõ đối tượng và mục đích.
-   KPI Cards tối đa 6 thẻ/trang.
-   Số chuyến: định dạng số nguyên có dấu phân cách hàng nghìn.
-   Tỷ lệ: phần trăm, mặc định 1 chữ số thập phân.
-   Thời lượng và độ trễ: phút, mặc định 1 chữ số thập phân.
-   Khoảng cách: miles, mặc định số nguyên.
-   Không hiển thị NULL như 0 nếu 0 mang ý nghĩa nghiệp vụ khác với
    thiếu dữ liệu.
-   Biểu đồ xếp hạng phải có ngưỡng số chuyến tối thiểu hoặc hiển thị số
    chuyến kèm theo.
-   Màu cảnh báo chỉ dùng nhất quán: đúng giờ/tốt, cần chú ý, nghiêm
    trọng; không phụ thuộc duy nhất vào màu để truyền đạt ý nghĩa.
-   Tên trường hiển thị bằng tiếng Việt; tên cột trong model giữ
    nguyên/chuẩn hóa theo compiler.
-   Tên trang ngắn gọn: Tổng quan, Chuyến bay, Sân bay, Hãng hàng không,
    Tuyến bay, Chậm chuyến, Chất lượng dữ liệu.

------------------------------------------------------------------------

# VII. CÁC ĐIỂM CẦN LƯU Ý VỀ PHẠM VI DỮ LIỆU

1.  Bộ thuộc tính hiện có không bao gồm mã đuôi máy bay (Aircraft Tail
    Number), loại máy bay, số ghế, số hành khách, doanh thu, chi phí,
    tọa độ sân bay, thời tiết chi tiết, lịch sử từng máy bay hoặc dữ
    liệu điều hành ATC. Vì vậy không được tạo KPI về hệ số sử dụng ghế,
    doanh thu, lợi nhuận, đội bay, tải hành khách hoặc kết luận thời
    tiết theo điều kiện khí tượng thực tế.
2.  `WeatherDelay` chỉ phản ánh số phút được ghi nhận là nguyên nhân
    thời tiết, không phải dữ liệu thời tiết đo được.
3.  `LateAircraftDelay` là chỉ báo phút trễ do máy bay đến muộn từ
    chuyến trước; không đủ để truy vết chính xác một máy bay hay chuỗi
    chuyến bay nếu thiếu Aircraft Tail Number/ID.
4.  `Diverted` chỉ cho biết có chuyển hướng; bộ cột được cung cấp không
    có sân bay chuyển hướng thực tế. Không thể xác định sân bay hạ cánh
    thay thế.
5.  `Origin`/`Dest` là sân bay theo hành trình dự kiến; không khẳng định
    `Dest` là sân bay thực tế của chuyến chuyển hướng.
6.  Không có dữ liệu tọa độ nên bản đồ điểm sân bay cần bảng bổ sung
    mapping ICAO/IATA -\> latitude/longitude hoặc dữ liệu địa lý tương
    đương.
7.  Không có trường giờ đóng/mở cửa, năng lực sân bay, thời tiết, lịch
    sử chuyến trước theo máy bay; không kết luận nguyên nhân gốc mang
    tính nhân quả chỉ từ tương quan.
8.  Định nghĩa chính xác của `DepDelayMinutes`, `ArrDelayMinutes`, các
    trường nguyên nhân và cách ghi NULL phải được xác nhận theo tài liệu
    của nguồn CSV trước khi phát hành báo cáo chính thức.

------------------------------------------------------------------------

# VIII. TIÊU CHÍ NGHIỆM THU

## 8.1. Data ingestion & ETL

-   Nạp được nhiều CSV và ghép theo tên cột.
-   Báo cáo được file lỗi, dòng lỗi, cột lỗi.
-   Không làm mất số 0 đầu của mã/số hiệu chuyến bay.
-   Chuẩn hóa đúng ngày và giờ HHMM.
-   Không tự đổi NULL thành 0 trái nghiệp vụ.
-   Có log số dòng đọc, loại, quarantine và nạp Fact.

## 8.2. Data Model

-   Fact_Main có grain một bản ghi chuyến bay.
-   Dim_Date liên kết đúng FlightDate.
-   Hãng, sân bay đi, sân bay đến và tuyến có chiều phân tích riêng.
-   Quan hệ không gây nhân bản dòng Fact khi lọc.
-   Route phân biệt chiều Origin -\> Dest.

## 8.3. KPI & DAX

-   Total Flights khớp số dòng Fact_Main.
-   Operated + Cancelled = Total Flights nếu Cancelled chỉ nhận 0/1 và
    không NULL.
-   Diverted Flights là tập con của Operated Flights, trừ trường hợp
    trạng thái xung đột được báo riêng.
-   Departure Delay Rate dùng đúng tập chuyến không hủy và cờ DepDel15
    hợp lệ.
-   Arrival Delay Rate loại chuyến hủy và chuyển hướng, dùng đúng tập có
    ArrDel15 hợp lệ.
-   Average Delay không đưa chuyến hủy vào phép tính.
-   Average Schedule Overrun chỉ tính chuyến có đủ ActualElapsedTime và
    CRSElapsedTime, không hủy/chuyển hướng.
-   Tỷ lệ nguyên nhân chậm có mẫu số rõ ràng và không coi NULL là 0 khi
    chưa xác nhận.

## 8.4. Dashboard

-   Đủ 7 trang: Tổng quan, Chuyến bay, Sân bay, Hãng hàng không, Tuyến
    bay, Chậm chuyến, Chất lượng dữ liệu.
-   Các slicer dùng chung đồng bộ đúng.
-   Mỗi chart có title, đơn vị, tooltip và định nghĩa.
-   Top N có ngưỡng số chuyến tối thiểu.
-   Các bảng chi tiết có thể lọc và sắp xếp.
-   Không có chart dùng trường không tồn tại trong CSV nếu chưa được
    đánh dấu là trường dẫn xuất.

## 8.5. Đối soát độc lập

-   Đối soát Total Flights với số dòng Fact_Main.
-   Đối soát Cancelled Flights, Diverted Flights, DepDel15, ArrDel15
    bằng truy vấn độc lập trên dữ liệu đã làm sạch.
-   Đối soát SUM/AVERAGE của các trường thời gian trên cùng tập điều
    kiện.
-   Đối soát các nguyên nhân chậm riêng từng cột và tổng.
-   Lưu kết quả kiểm thử, sai lệch, ngưỡng chấp nhận và trạng thái
    Pass/Fail cho từng measure.

------------------------------------------------------------------------

# IX. CÁC TRƯỜNG DẪN XUẤT KHUYẾN NGHỊ

Các trường dưới đây không có sẵn trong CSV, chỉ tạo sau ETL khi compiler
hỗ trợ. Không khai báo nhầm là cột nguồn.

  -----------------------------------------------------------------------
  Trường dẫn xuất         Công thức / quy tắc     Mục đích
  ----------------------- ----------------------- -----------------------
  RouteLabel              Origin + " → " + Dest   Nhãn tuyến có hướng.

  RouteKey                Origin + "              " + Dest

  CRSDepHour              Giờ từ CRSDepTime sau   Phân tích giờ lịch khởi
                          chuẩn hóa HHMM          hành.

  ActualDepHour           Giờ từ DepTime sau      Phân tích giờ khởi hành
                          chuẩn hóa HHMM          thực tế.

  CRSArrHour              Giờ từ CRSArrTime sau   Phân tích giờ lịch đến.
                          chuẩn hóa HHMM          

  ActualArrHour           Giờ từ ArrTime sau      Phân tích giờ đến thực
                          chuẩn hóa HHMM          tế.

  ElapsedTimeVariance     ActualElapsedTime -     Thời gian thực tế
                          CRSElapsedTime          vượt/nhanh hơn lịch.

  DelayCause              Unpivot năm cột nguyên  Phân tích linh hoạt
                          nhân thành các dòng     theo loại nguyên nhân.

  DelayCauseMinutes       Giá trị phút tương ứng  Tổng phút theo nguyên
                          với DelayCause          nhân.

  FlightStatus            Cancelled=1 -\>         Nhóm trạng thái khai
                          Cancelled; còn lại -\>  thác cơ bản.
                          Operated                

  DepartureDelayBand      Nhóm DepDelayMinutes:   Phân bố mức độ trễ.
                          Early/On time, 0--14,   
                          15--29, 30--59,         
                          60--119, 120+           

  ArrivalDelayBand        Nhóm ArrDelayMinutes    Phân bố mức độ trễ đến.
                          tương tự                

  DistanceBand            Nhóm khoảng cách theo   So sánh tuyến
                          phân vị hoặc ngưỡng     ngắn/trung bình/dài.
                          nghiệp vụ               

  QualityIssueType        Unpivot/chuẩn hóa các   Phân tích chất lượng dữ
                          cờ lỗi                  liệu.

  SourceFileName          Tên file đầu vào        Truy vết nguồn.

  SourceRowNumber         Số thứ tự dòng nguồn    Truy vết lỗi.
  -----------------------------------------------------------------------

**Quy tắc cuối:** Nếu Auto-PBI Dashboard Studio không hỗ trợ một visual,
một cú pháp DAX hoặc một trường dẫn xuất được mô tả, phải ghi rõ thành
phần chưa sinh được và lý do. Không được tự thay bằng biểu đồ/KPI khác
có ý nghĩa nghiệp vụ không tương đương.
