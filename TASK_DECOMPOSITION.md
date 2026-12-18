# TASK DECOMPOSITION — Olist BI-DSS

**Thành viên:** Đinh Hoàng Việt và Đặng Như Phong  
**Phạm vi:** Toàn bộ dữ liệu Olist, ngày đặt hàng 04/09/2016–17/10/2018.  
**Cập nhật ngày 18/12/2026** — Phong đã hoàn thành 10 PivotTable (P03) và K-means RFM (P04). Phần đối chiếu giữa các công cụ và bàn giao chung vẫn đang thực hiện.

**Nguồn làm việc:** `data/processed/olist.xlsx`; CSV duy nhất cho SSIS là `data/processed/olist_prepared.csv`.

## 1. Quy tắc chung

- [x] biểu thị công việc đã hoàn thành theo tiến độ xác nhận; [ ] biểu thị chưa nghiệm thu.
- Sử dụng một CSV duy nhất xuất từ Excel để nạp bằng SSIS; giữ dữ liệu raw và CSV tổng hợp ban đầu để đối chiếu, không đưa các file raw riêng lẻ vào SSIS.
- Lưu ảnh thao tác Sort, Remove Duplicates và công thức trên bản sao của workbook nguồn. Với PivotTable, chụp cả cách bố trí trường, bộ lọc và kết quả trên từng sheet BQ01–BQ10.
- SSIS theo video: Flat File Source, Multicast, Sort, OLE DB Destination; không sử dụng Derived Column. Nạp Dimension trước Fact để đảm bảo Foreign Key.
- Một FactSales ở grain Order Item (order_id + order_item_id), sử dụng Natural Key; không tự sinh ProductKey, CustomerKey, SellerKey, DateKey hay IDENTITY key.
- Cùng 10 Business Questions (BQ) cho Excel PivotTable, SSAS Manual Analysis, MDX và Power BI. Data Mining có Decision Tree và K-means.
- Báo cáo cuối kỳ không quá 100 trang. Chụp màn hình thao tác và lưu kết quả thật ngay khi làm, không đợi đến cuối.
- Xác nhận với cô việc cho phép hợp nhất các CSV gốc bằng Python, xử lý bằng Excel, dùng Distinct Count và cách phân tích trên Cube; nếu có yêu cầu khác, hai người thống nhất sửa thiết kế trước khi nạp.

## 2. Hiện trạng dữ liệu

| Sheet | Dòng dữ liệu (không gồm header) | Khóa tự nhiên / Grain |
|---|---:|---|
| SourceData | 112.650 | Nguồn gốc, không sửa |
| PreparedData | 112.650 | order_id + order_item_id |
| DimCustomer | 98.666 | customer_id |
| DimProduct | 32.951 | product_id |
| DimSeller | 3.095 | seller_id |
| DimDate | 616 | order_date |
| DimOrderStatus | 7 | order_status |
| FactSales | 112.650 | order_id + order_item_id |

Công thức đã có: order_date, delay_days, delivery_outcome trong PreparedData và FactSales; year, month, year_month trong DimDate. Ngày giao thiếu để trống; category thiếu được ghi Unknown trên bản xử lý. Workbook giữ toàn bộ 112.650 dòng mặt hàng và không có khóa ghép trùng. Có 775 đơn trong bảng orders gốc không có item, không xuất hiện trong nguồn grain Order Item. Không coi 112.650 dòng là 112.650 đơn.

**Data Warehouse đã triển khai:** `Olist_DW_Course` có 5 Dimension vật lý (`DimCustomer`, `DimProduct`, `DimSeller`, `DimDate`, `DimOrderStatus`) và 1 `FactSales`. Việt đã chạy `01_Load_Dimensions.dtsx`, rồi `02_Load_Facts.dtsx`, thực hiện Data Warehouse Validation và tạo `backup/Olist_DW_Course.bak`. Kết quả validation: 112.650 dòng mặt hàng, 98.666 đơn hàng duy nhất, tổng giá trị hàng hóa 13.591.643,70 BRL, tổng phí vận chuyển 2.251.909,54 BRL; 0 khóa `(order_id, order_item_id)` trùng, 0 Orphan Foreign Key và 0 dòng sai công thức `delay_days`. Các số đếm, tổng tiền, khóa và công thức đã được đối chiếu độc lập trên CSV; phiên cập nhật tài liệu này chưa truy vấn lại được SQL Server cục bộ.

### Mốc chuẩn để kiểm tra chéo

| Chỉ số | Giá trị |
|---|---:|
| Dòng nguồn (mọi trạng thái) | 112.650 |
| Đơn có mặt hàng (Distinct order_id) | 98.666 |
| Tổng price (mọi trạng thái, BRL) | 13.591.643,70 |
| Tổng freight_value (mọi trạng thái, BRL) | 2.251.909,54 |
| Đơn delivered | 96.478 |
| Dòng delivered | 110.197 |
| Tổng price delivered (BRL) | 13.221.498,11 |
| Tổng freight_value delivered (BRL) | 2.198.275,64 |
| Đơn delivered có đủ 2 ngày giao | 96.470 |
| Đơn giao trễ | 6.534 |
| Tỷ lệ giao trễ | 6,77% |

## 3. Phân công tổng quan

| Công việc | Đinh Hoàng Việt | Đặng Như Phong |
|---|---|---|
| Data Preparation, CSV chính thức | Chủ trì | Kiểm tra độc lập |
| SQL Server, Star Schema, SSIS, validation, backup | Chủ trì | Review, restore |
| Excel PivotTable cho 10 BQ | Hỗ trợ đối chiếu | Chủ trì |
| SSAS, Cube, Manual Analysis cho 10 BQ | Hỗ trợ mô hình | Chủ trì |
| MDX cho 10 BQ | Hỗ trợ đối chiếu | Chủ trì |
| Power BI cho 10 BQ | Chủ trì | Hỗ trợ kết nối Cube |
| Decision Tree | Chủ trì | Review |
| K-means | Review | Chủ trì |
| Report, slides, demo | Phần mình phụ trách | Phần mình phụ trách |

**Điều chỉnh phân công:** Việt chủ trì Power BI; Phong tiếp tục chủ trì Excel PivotTable, SSAS, MDX và K-means như trong bảng. Trong quá trình triển khai, Việt đã trực tiếp dựng và kiểm tra Cube, viết bản truy vấn MDX và thử PivotTable kết nối Cube để kiểm tra measure; workbook thử nghiệm không được lưu. Đây là phần triển khai và đối chiếu chung, không chuyển quyền phụ trách các nhiệm vụ P03, P06–P10 từ Phong sang Việt. Phong tiếp tục rà soát, bổ sung minh chứng, hoàn thiện sản phẩm được giao và xác nhận kết quả trước khi đưa vào báo cáo.

## 4. Đinh Hoàng Việt

| ID | Done | Ưu tiên | Nhiệm vụ | Deliverable / nghiệm thu |
|---|---|---|---|---|
| V01 | [x] | — | Thu thập 9 CSV raw, review toàn bộ dữ liệu | data/raw; lấy tất cả thời gian |
| V02 | [x] | — | Hợp nhất, validate nguồn | 4 notebooks, 112.650 dòng, 18 cột, không trùng khóa ghép |
| V03 | [x] | — | Chuyển CSV sang Excel | SourceData |
| V04 | [x] | — | Chuẩn bị workbook, tách 1 Fact và 5 Dim, bổ sung công thức | olist.xlsx; 8 sheet, tiêu đề in đậm, không nền màu |
| V05 | [x] | — | Data Preparation và xuất CSV dành cho SSIS | `olist_prepared.csv`, 24 cột, 112.650 dòng; tổng tiền và công thức đã đối chiếu |
| V06 | [x] | — | Chốt Star Schema và mapping trong SQL | 5 Natural PK của Dimension, khóa ghép FactSales, 5 Foreign Key, grain Order Item |
| V07 | [x] | — | Tạo database và bảng SQL Server | `Olist_DW_Course`; `sql/01_create_database.sql` đến `03_create_fact.sql` |
| V08 | [x] | — | SSIS nạp Dimension | `01_Load_Dimensions.dtsx`: một CSV, Flat File Source → Multicast → Sort → 5 Destination |
| V09 | [x] | — | SSIS nạp FactSales | `02_Load_Facts.dtsx`: chạy sau Dimensions, nạp 112.650 dòng theo khóa ghép |
| V10 | [x] | — | Data Warehouse Validation và tạo backup | `sql/04_validate_data_warehouse.sql`; số dòng/tổng tiền khớp, 0 duplicate, 0 orphan, 0 sai `delay_days`; `backup/Olist_DW_Course.bak` |
| V11 | [x] | P1 | Decision Tree dự đoán giao hàng trễ: hai lớp và bốn lớp | `data_mining/decision_tree/` (`v01`, `v02`, `v03`); notebook, so sánh phiên bản, metric và confusion matrix. V03 hai lớp là kết quả thử nghiệm hồi cứu; kết quả bốn lớp chưa đạt để đề xuất sử dụng. |
| V12 | [ ] | P0 | Power BI: BQ01–10 | PBIX, 2–3 trang báo cáo; KPI, slicers, biểu đồ, distinct count; đối chiếu Excel/SQL/MDX |
| V13 | [ ] | P0 | Báo cáo và slide phần mình | Excel preparation, Star Schema, SSIS, validation, Power BI, Decision Tree; hình thật và kết luận |
| V14 | [ ] | P0 | Hoàn tất minh chứng và bàn giao DW cho Phong | ERD riêng, ảnh thao tác/chạy, hướng dẫn restore và xác nhận Phong đã nhận backup |

**V05–V11 đã có sản phẩm và kết quả thử nghiệm.** Việt tiếp tục V12–V14 theo bảng. Việc đánh dấu V11 hoàn thành chỉ xác nhận phần thực nghiệm và báo cáo kết quả Decision Tree, không có nghĩa mô hình đã đủ điều kiện áp dụng thực tế. V14 chỉ hoàn thành khi có minh chứng bàn giao và xác nhận từ Phong.

### Lưu ý triển khai SSIS

- CSV chính thức đã có 24 cột, gồm `year`, `month`, `year_month`; dùng delimiter `;` và UTF-8 BOM. Giữ SourceData và bản CSV đã validation khi làm việc tiếp.
- Sort loại trùng đúng Natural Key của từng Dim, sau khi kiểm tra cùng key không có thông tin xung đột. Không loại trùng Fact theo riêng order_id.
- Hai package cùng đọc một CSV: `01_Load_Dimensions.dtsx` dùng Multicast và 5 nhánh Dimension; `02_Load_Facts.dtsx` nạp FactSales. Chạy theo thứ tự này; không có Derived Column trong Data Flow.
- Chạy lại có kiểm soát: xóa/nạp lại Fact trước khi xóa Dimension nếu cần full reload; không tự xóa database cũ. Lưu kết quả kiểm tra lần chạy cuối.
- Với BQ09–10, cần lọc theo delivery_outcome trong Cube. Giữ 5 bảng Dim vật lý của workbook; đề xuất Phong tạo Dimension outcome qua DSV named query SELECT DISTINCT delivery_outcome FROM dbo.FactSales, liên kết Natural Key delivery_outcome. Đây là một Dimension logic bổ sung, không thêm Fact hoặc khóa tự sinh. Nếu cô không cho phép named query, hai người chốt cách biểu diễn outcome (ví dụ Dimension vật lý nhỏ dùng lại các giá trị trong CSV) trước khi hoàn tất Cube.

## 5. Đặng Như Phong

| ID | Done | Ưu tiên | Nhiệm vụ | Deliverable / nghiệm thu |
|---|---|---|---|---|
| P01 | [ ] | P0 | Nhận olist.xlsx, chuẩn bị môi trường | Đã có dữ liệu, Excel Data Model, SQL Server, SSMS và Visual Studio với SSAS Multidimensional. Còn kiểm tra phiên bản SQL Server có thể restore bản backup. |
| P02 | [ ] | P0 | Review và đối chiếu Excel | Đã đạt 85/85 kiểm tra dữ liệu, gồm ID, khóa tự nhiên, số dòng và tổng tiền. Còn lưu ảnh Sort và Remove Duplicates trên bản sao. |
| P03 | [x] | P0 | Excel PivotTable cho 10 BQ | [olist_pivot.xlsx](excel/olist_pivot.xlsx) có 10 PivotTable trên BQ01–BQ10 từ dữ liệu Excel, dùng Data Model và Distinct Count. Đã đối chiếu 426/426 giá trị theo mục 6. |
| P04 | [x] | P1 | K-means RFM | Đã chạy notebook cho 93.358 khách hàng, đánh giá Elbow và Silhouette, lập hồ sơ cụm và đề xuất hành động. Kết quả ở `feature/phong-analysis`, commit `9725bdf`. |
| P05 | [ ] | P0 | Restore DW và kiểm tra | Backup từ Việt, chạy validation, xác nhận kết quả; nếu không tương thích version thì tái tạo bằng scripts và CSV |
| P06 | [ ] | P0 | Tạo SSAS Cube | DSV, Dimensions, hierarchy thời gian, Dimension Usage, một Fact; deploy và process thành công |
| P07 | [ ] | P0 | Measures và calculated measures | Sum price/freight, Item Count, Distinct Order Count, AOV và Late Rate; kiểm thử các filter delivered/outcome |
| P08 | [ ] | P0 | SSAS Manual Analysis 10 BQ | Cube Browser, thao tác và ảnh kết quả cho từng câu |
| P09 | [ ] | P0 | Viết 10 truy vấn MDX | File .mdx, kết quả, giải thích KPI; đối chiếu bảng Pivot và SQL |
| P10 | [ ] | P0 | Bàn giao Cube và hỗ trợ Power BI | Server/database/cube, connection instructions, project SSAS; Việt kiểm tra truy cập hoặc dùng bản restore cục bộ |
| P11 | [ ] | P0 | Báo cáo và slide phần mình | Excel PivotTable, Cube, Manual Analysis, MDX, K-means; ảnh thao tác và kết quả thật |

### Minh chứng và phạm vi đã kiểm tra

- [x] P03 có workbook trên `feature/phong-integration` tại commit `75c55b4`. Kết quả đã lưu khớp với dữ liệu tham chiếu từ Excel và CSV dùng cho SSIS. Bản thử kết nối Cube của Việt là phiên kiểm tra riêng.
- [x] P04 có notebook `data_mining/kmeans/kmeans_rfm.ipynb`, bảng kết quả, 4 biểu đồ và nhận xét trong `docs/phong/kmeans_rfm.md` tại `9725bdf`. Kết quả kiểm tra P02 nằm ở `excel/checks/validation.csv` trong cùng commit.
- [x] Bản gộp của Phong có [notebook K-means](data_mining/kmeans/kmeans_rfm.ipynb), [hồ sơ cụm](docs/phong/kmeans_rfm.md), [kết quả kiểm tra](excel/checks/validation.csv) và hai workbook Excel. Giữ nguyên danh sách BQ ở mục 6.
- [ ] P11 cần ảnh Excel thực tế, kết quả Cube, Manual Analysis, MDX và slide. Điền các cột G–K của [BQ_Comparison.xlsx](excel/BQ_Comparison.xlsx) bằng kết quả từng công cụ trước khi nghiệm thu chung.

## 6. 10 Business Questions và quy tắc KPI

Phân tích doanh số và số lượng dùng phạm vi delivered. Tiền tệ BRL. Price là giá trị hàng hóa, không phải doanh thu ròng của Olist.

| BQ | Câu hỏi | Measure / Dimension |
|---|---|---|
| 01 | Tổng giá trị hàng bán, số đơn và số mặt hàng? | SUM(price), distinct order_id, count dòng |
| 02 | Doanh số và số đơn thay đổi theo tháng như thế nào? | year_month; SUM(price), distinct order_id |
| 03 | Top 10 danh mục có giá trị bán cao nhất? | category English; SUM(price) |
| 04 | Bang khách hàng nào có giá trị bán cao nhất? | customer_state; SUM(price) |
| 05 | Top 10 seller có giá trị bán cao nhất? | seller_id; SUM(price) |
| 06 | Danh mục nào bán nhiều mặt hàng nhất? | category English; count dòng |
| 07 | Giá trị đơn hàng trung bình theo bang khách hàng? | SUM(price) / distinct order_id |
| 08 | Phí vận chuyển theo bang khách hàng? | SUM(freight_value); tùy chọn tỷ lệ freight/price |
| 09 | Tỷ lệ giao trễ thay đổi theo tháng như thế nào? | year_month; distinct đơn Late / distinct đơn đủ điều kiện |
| 10 | Bang khách hàng nào có tỷ lệ giao trễ cao nhất? | customer_state; distinct đơn Late / distinct đơn đủ điều kiện |

- Đủ điều kiện: status delivered và có cả ngày giao thực tế lẫn dự kiến. Late khi ngày lịch giao thực tế > ngày lịch dự kiến; cùng ngày là On time.
- Không đếm trực tiếp số dòng Late để tính tỷ lệ đơn trễ vì một đơn có nhiều item. AOV và Late Rate không được cộng dồn theo nhóm. Mẫu số 0 để trống/không áp dụng.
- Trong PivotTable, Distinct Count cần Data Model. Có thể dùng DAX Measures trong Excel để tính AOV và Late Rate, hoặc Pivot riêng theo outcome và lấy distinct orders đúng mẫu số. Với Cube, sử dụng distinct count trên order_id và lọc trạng thái/outcome bằng dimension; một Fact có thể có nhóm measure distinct count nếu engine yêu cầu.
- Lưu một bảng kết quả 10 BQ thống nhất làm chuẩn đối chiếu. Phong phụ trách Excel, SSAS và MDX; Việt phụ trách Power BI.

## 7. Hai thuật toán Data Mining

### Việt — Decision Tree
- Dữ liệu học máy được tổng hợp về một dòng trên mỗi đơn đã giao và đủ ngày. Nhãn hai lớp gồm On time/Late; nhãn bốn lớp gồm On time, trễ 1–3 ngày, 4–7 ngày và từ 8 ngày.
- Giữ v01, v02 và v03 để thể hiện quá trình thử nghiệm, so sánh; v03 là phiên bản chính để trình bày bài toán hai lớp.
- Chỉ sử dụng đặc trưng có thể biết tại thời điểm dự đoán; không đưa delay_days, delivery_outcome, ngày giao thực tế hoặc trạng thái cuối vào feature. Không để một order_id xuất hiện ở nhiều tập.
- Chọn mô hình bằng validation theo thời gian. Tập đánh giá 01/06–29/08/2018 đã được xem trong quá trình phát triển v01/v02, nên kết quả v03 trên tập này là đánh giá hồi cứu, không phải kiểm thử độc lập.
- V03 hai lớp đạt Macro F1 0,5288, precision lớp trễ 11,01% và recall lớp trễ 6,99%; có 47 cảnh báo đúng, 380 cảnh báo sai và bỏ sót 625 đơn trễ. Chỉ đề xuất dùng như mô hình thử nghiệm để ưu tiên kiểm tra thủ công.
- Kết quả bốn lớp chưa đạt yêu cầu; không chọn mô hình này để áp dụng.

### Phong — K-means
- RFM: customer_unique_id (không dùng customer_id làm ID khách hàng lặp); Recency từ ngày mua cuối đến mốc sau ngày mua cuối toàn bộ tập delivered; Frequency = distinct order_id; Monetary = SUM(price).
- Đã biến đổi `log1p` cho Frequency và Monetary, chuẩn hóa bằng StandardScaler, so sánh Elbow và Silhouette. Chọn K = 2 với Silhouette trung bình 0,7092. K = 4 dùng để tham khảo.
- Trong 93.358 khách, 90.557 khách mua một lần và 2.801 khách mua lại. Hai cụm chủ yếu phản ánh tần suất mua trong giai đoạn quan sát. Khi báo cáo, nêu rõ giới hạn này khi đề xuất chiến dịch giữ chân khách hàng.

## 8. Việc tiếp theo

| Thứ tự | Việt | Phong | Điều kiện xác nhận |
|---|---|---|---|
| 1 | Chốt BQ và KPI cùng Phong, hoàn thiện V14 | Bổ sung ảnh P02 và P03. So sánh phiên bản SQL Server với backup (P01). | Có ảnh thao tác, kết quả và xác nhận phiên bản phù hợp |
| 2 | Hỗ trợ nếu gặp lỗi restore | Restore `backup/Olist_DW_Course.bak` thành `Olist_DW_Course`. Chạy [04_validate_data_warehouse.sql](sql/04_validate_data_warehouse.sql), rồi [05_business_questions.sql](sql/05_business_questions.sql) (P05). | Khớp mục 2, không có khóa trùng, khóa ngoại mồ côi hoặc lỗi delay_days |
| 3 | Hỗ trợ cấu hình Cube | Mở [Olist_OLAP.slnx](ssas/Olist_OLAP/Olist_OLAP.slnx), chỉnh Data Source và máy chủ đích, kiểm tra DSV và Dimension Usage, deploy rồi Process Full. Thử các measure với bộ lọc delivered và delivery_outcome (P06–P07). | Cube Olist Sales xử lý thành công, kiểm tra được BQ01, AOV và tỷ lệ trễ |
| 4 | Kiểm tra kết nối và làm Power BI (V12) | Chạy BQ01–BQ10 trong Cube Browser (P08), rà và chạy từng truy vấn MDX tương ứng (P09). Bàn giao kết nối và dự án Cube cho Việt (P10). | Mỗi BQ có ảnh Browser, tệp MDX, kết quả và giải thích. Việt xác nhận kết nối. |
| 5 | Bổ sung Power BI, Decision Tree, báo cáo và slide | Hoàn thiện bảng so sánh, đưa Excel, SSAS, MDX, K-means vào báo cáo và slide (P11) | Hai người kiểm tra sai lệch, file nộp và chạy thử demo |

Các công việc do Phong chủ trì chỉ được đánh dấu hoàn thành sau khi Phong xác nhận deliverable. Bản triển khai của Việt được ghi nhận là tiến độ chung và tài liệu đối chiếu.

**Cần chốt phạm vi đối chiếu chung.** P03 đã hoàn thành theo mục 6 và bộ câu hỏi SQL. Hai người cần thống nhất cách ghép từng truy vấn MDX với BQ trước khi nghiệm thu liên công cụ. Ví dụ, [10_Top_10_Late_Order_States.mdx](mdx_queries/10_Top_10_Late_Order_States.mdx) đang xếp hạng theo số đơn trễ. BQ10 yêu cầu xếp hạng theo tỷ lệ trễ. Mốc kiểm tra từ Excel là bang AL với 85/397 đơn, tương ứng 21,41%.

## 9. Bàn giao và nghiệm thu chung

- [x] Có dữ liệu tổng hợp và workbook 8 sheet, có công thức.
- [ ] Xác nhận cô chấp nhận pipeline và chốt 10 BQ/KPI/Natural Key; chụp ảnh Excel thực tế.
- [x] Việt đã tạo CSV chính thức, SQL scripts, hai package SSIS, chạy validation và tạo backup.
- [ ] Việt hoàn tất ERD riêng, ảnh thao tác/chạy, hướng dẫn restore và xác nhận bàn giao cho Phong.
- [x] Phong đã tạo và kiểm tra 10 PivotTable từ dữ liệu Excel (P03).
- [ ] Phong xác nhận restore, kiểm tra Cube, hoàn thành Manual Analysis, MDX và bàn giao workbook, Cube cùng ảnh minh chứng (P05–P10, P11).
- [ ] Cả hai so sánh 10 BQ giữa SQL, Excel, SSAS, MDX và Power BI; giải thích sai lệch nếu có (filter, grain, denominator).
- [x] Decision Tree v01–v03 đã có kết quả thực nghiệm và nêu rõ giới hạn.
- [x] Phong đã hoàn thành thực nghiệm K-means RFM, hồ sơ cụm và khuyến nghị (P04).
- [ ] Hai người ghép kết quả, giới hạn và khuyến nghị của cả hai thuật toán vào báo cáo.
- [ ] Tổng hợp report <= 100 trang (SSIS; schema/Cube; Manual Analysis/Power BI; MDX; Excel PivotTable; 2 Mining), slides, demo và quy trình chạy lại.
- [ ] Kiểm tra file nộp, không đưa .bak lớn, .venv, bin, obj, log hoặc output rác lên Git nếu không cần; chia sẻ backup/dataset ngoài Git.

## 10. Cấu trúc bàn giao đề xuất

- `data/raw/`: CSV gốc.
- `data/processed/olist.xlsx`: workbook chung; không sửa SourceData.
- `data/processed/olist_prepared.csv`: CSV duy nhất nạp SSIS.
- `notebook/`: notebook Data Integration và chuẩn hóa CSV đã làm.
- `sql/`, `ssis/`, `ssas/`, `mdx_queries/`, `powerbi/`, `excel/`: sản phẩm triển khai.
- `data_mining/decision_tree/`, `data_mining/kmeans/`: notebook, kết quả và README riêng.
- `docs/`, `reports/`: ERD, KPI Dictionary, mapping, validation, ảnh, báo cáo và slide.
- `backup/`: DW backup bàn giao riêng.

Không ghi đè kết quả cũ nếu chưa backup; mỗi người lưu sản phẩm vào thư mục riêng hoặc nhánh Git riêng, tránh sửa chung một PBIX/XLSX. Cập nhật checkbox theo deliverable đã chạy thực tế.
