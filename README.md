# Olist — Business Intelligence & Decision Support System (BI-DSS)

Đồ án môn Ứng dụng thông minh hỗ trợ ra quyết định. Phân tích hoạt động bán hàng và giao hàng của sàn thương mại điện tử Olist bằng Data Warehouse, OLAP, Business Intelligence và Data Mining.

## 1. Thành viên

| Họ và tên | Trách nhiệm chính |
|---|---|
| Đinh Hoàng Việt | Data Engineering, Data Preparation, Data Warehouse, SSIS, Power BI, Decision Tree |
| Đặng Như Phong | SSAS, OLAP, MDX, Excel Pivot Table, K-means |
| Cả hai | Chốt yêu cầu, kiểm tra KPI, đối chiếu kết quả, báo cáo và thuyết trình |

### Hiện trạng triển khai

Việt đã hoàn thành Data Preparation, Star Schema trên SQL Server, `01_Load_Dimensions.dtsx`, `02_Load_Facts.dtsx`, Data Warehouse Validation và tạo backup `backup/Olist_DW_Course.bak`. Nguồn SSIS là `data/processed/olist_prepared.csv`; chạy Dimensions trước FactSales. Phần SSAS, MDX, Excel Pivot Table, Power BI, Data Mining và báo cáo cuối kỳ chưa được đánh dấu hoàn thành.

| Kết quả Data Warehouse Validation | Giá trị |
|---|---:|
| Dimension vật lý | 5 |
| Fact Table | 1 (`FactSales`) |
| Dòng mặt hàng trong FactSales | 112.650 |
| Đơn hàng duy nhất | 98.666 |
| Tổng giá trị hàng hóa, mọi trạng thái | 13.591.643,70 BRL |
| Tổng phí vận chuyển, mọi trạng thái | 2.251.909,54 BRL |
| Trùng khóa `(order_id, order_item_id)` | 0 |
| Orphan Foreign Key | 0 |
| Sai công thức `delay_days` | 0 |

Các số đếm, tổng tiền, khóa ghép và công thức `delay_days` được đối chiếu lại trực tiếp trên CSV đã chuẩn hóa. Kết quả kiểm tra trong SQL Server và file backup do nhóm thực hiện; phiên review tài liệu này không truy vấn lại được SQL Server cục bộ. Truy vấn kiểm chứng nằm trong `sql/04_validate_data_warehouse.sql`.

## 2. Mục tiêu

- Xây dựng Data Warehouse theo Star Schema với một Fact Table và nhiều Dimension Table.
- Trả lời 10 Business Questions giúp đánh giá hiệu quả bán hàng, danh mục sản phẩm, thị trường, người bán và Logistics.
- Sử dụng SSAS để xây dựng OLAP Cube; phân tích thủ công và truy vấn MDX.
- Trực quan hóa kết quả bằng Power BI và Excel Pivot Table.
- Thực nghiệm Decision Tree để dự đoán mức độ giao trễ và K-means để phân cụm khách hàng.

## 3. Dataset và phạm vi

Nguồn: [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Sử dụng **toàn bộ dữ liệu đặt hàng từ 04/09/2016 đến 17/10/2018**, không giới hạn sáu tháng như phiên bản cũ. Ngày giao thực tế có thể nằm ngoài khoảng ngày đặt hàng.

Từ 9 CSV gốc, sử dụng 6 bảng để tổng hợp một CSV phục vụ BI:

| Bảng nguồn | Vai trò |
|---|---|
| Orders | Đơn hàng, trạng thái và mốc thời gian |
| Order Items | Mặt hàng, giá và phí vận chuyển |
| Customers | Khách hàng, khu vực |
| Products | Danh mục sản phẩm |
| Sellers | Người bán, khu vực |
| Product Category Name Translation | Tên danh mục bằng tiếng Anh |

Không join Payments, Reviews hoặc Geolocation vào nguồn BI vì không cần cho 10 câu hỏi hiện tại và có thể gây nhân bản giao dịch nếu join sai Grain. Các file gốc được giữ nguyên. Việc dùng các bảng khác cho Data Mining cần thống nhất với giảng viên.

### Số liệu đối chiếu trước Excel Preprocessing

| Chỉ số | Giá trị |
|---|---:|
| Đơn hàng trong Orders gốc | 99.441 |
| Đơn hàng có Order Item | 98.666 |
| Dòng mặt hàng trong CSV tổng hợp | 112.650 |
| Số cột của CSV/XLSX tổng hợp | 18 |
| Khóa ghép trùng | 0 |
| Tổng giá trị hàng (mọi trạng thái) | 13.591.643,70 BRL |
| Tổng phí vận chuyển (mọi trạng thái) | 2.251.909,54 BRL |
| Đơn giao thành công | 96.478 |
| Mặt hàng giao thành công | 110.197 |
| Giá trị hàng giao thành công | 13.221.498,11 BRL |
| Phí vận chuyển của đơn giao thành công | 2.198.275,64 BRL |
| Đơn đủ điều kiện đánh giá giao trễ | 96.470 |
| Đơn giao trễ | 6.534 |
| Tỷ lệ giao trễ | 6,77% |

Các chỉ số trên cũng là mốc đối chiếu cho FactSales đã nạp vào Data Warehouse; đây chưa phải kết quả từ Cube.

**Giới hạn:** 775 đơn không có Order Item không nằm trong FactSales. Tất cả 96.478 đơn giao thành công vẫn có mặt trong nguồn tổng hợp. Có 1.603 dòng thiếu danh mục gốc, 1.627 dòng thiếu bản dịch và 2.454 dòng thiếu ngày giao thực tế. Các giá trị thiếu được giữ lại để nhóm xử lý và ghi nhận trên Excel.

## 4. Công nghệ

| Công đoạn | Công nghệ |
|---|---|
| Kiểm tra và hợp nhất nguồn | Python, pandas, NumPy, Jupyter Notebook, openpyxl |
| Data Preparation | Microsoft Excel (Sort, Remove Duplicates, công thức, tách sheet, Pivot Table) |
| Data Warehouse | SQL Server, SQL Server Management Studio (SSMS) |
| ETL | SQL Server Integration Services (SSIS), Visual Studio |
| OLAP | SQL Server Analysis Services (SSAS Multidimensional), MDX |
| Reporting | Power BI, Excel Pivot Table |
| Data Mining | Python, scikit-learn (dự kiến), Decision Tree, K-means |
| Quản lý phiên bản | Git, GitHub, VS Code |

## 5. Quy trình thực hiện

```mermaid
flowchart TD
    A[9 CSV gốc Olist] --> B[Notebook: kiểm tra và ghép 6 nguồn]
    B --> C[1 CSV tổng hợp]
    C --> D[XLSX: SourceData]
    D --> E[Excel: chuẩn hóa, Sort, Remove Duplicates]
    E --> F[Tách các sheet Fact và Dimension]
    F --> G[Kiểm tra bằng Pivot Table]
    E --> H[1 CSV đã chuẩn hóa]
    H --> I[SSIS: Flat File Source - Multicast - Sort - OLE DB Destination]
    I --> J[SQL Server: Star Schema]
    J --> K[SSAS OLAP Cube]
    K --> L[SSAS Manual Analysis + MDX]
    K --> M[Power BI + Excel OLAP Pivot]
    E --> N[Data Mining: Decision Tree và K-means]
```

### Ràng buộc theo yêu cầu giảng viên

- Chỉ dùng một CSV chính thức làm nguồn SSIS: CSV được xuất từ sheet PreparedData đã thống nhất xử lý.
- Tiền xử lý, sắp xếp, kiểm tra trùng và tách các sheet trên Excel; giữ SourceData nguyên vẹn để đối chiếu.
- SSIS bám video: Flat File Source, Multicast, Sort, OLE DB Destination; không sử dụng Derived Column.
- Không tự sinh Surrogate Key (ProductKey, CustomerKey, SellerKey, DateKey...). Sử dụng Natural Key hoặc khóa ghép từ dữ liệu.
- Một Fact Table và nhiều Dimension Table; không tái sử dụng mô hình bốn Fact cũ.
- Cần xác nhận cô cho phép ghép các CSV gốc bằng Python trước khi đưa nguồn duy nhất vào đồ án. Nếu không, phải điều chỉnh lựa chọn nguồn.
- Final Report tối đa 100 trang.

## 6. Star Schema đã triển khai

**Grain:** một mặt hàng trong một đơn hàng (Order Item). Primary Key của FactSales là (order_id, order_item_id).

| Bảng | Natural Key / Primary Key | Nội dung |
|---|---|---|
| FactSales | order_id + order_item_id | 5 Foreign Key, price, freight_value, ngày giao thực tế và dự kiến, delay_days, delivery_outcome |
| DimCustomer | customer_id | customer_unique_id, customer_city, customer_state |
| DimProduct | product_id | product_category_name, product_category_name_english |
| DimSeller | seller_id | seller_city, seller_state |
| DimDate | order_date | year, month, year_month |
| DimOrderStatus | order_status | Trạng thái đơn |

`order_date` là ngày lịch lấy từ `order_purchase_timestamp`, không phải ID tự sinh. `delay_days` và `delivery_outcome` được chuẩn bị trước SSIS. `sql/01_create_database.sql` đến `sql/03_create_fact.sql` tạo database, 5 Dimension và FactSales; `sql/04_validate_data_warehouse.sql` kiểm tra dữ liệu sau khi chạy hai package.

## 7. Mười Business Questions

| ID | Câu hỏi nghiệp vụ | KPI / phân tích |
|---|---|---|
| BQ01 | Tổng giá trị hàng bán, số đơn và số mặt hàng giao thành công là bao nhiêu? | Tổng price, Distinct Count order_id, Item Count |
| BQ02 | Giá trị hàng bán và số đơn thay đổi theo tháng như thế nào? | Tổng price, số đơn theo Year-Month |
| BQ03 | Top 10 danh mục có giá trị hàng bán cao nhất? | Tổng price theo Category |
| BQ04 | Bang khách hàng nào có giá trị mua hàng cao nhất? | Tổng price theo Customer State |
| BQ05 | Top 10 người bán có giá trị hàng bán cao nhất? | Tổng price theo Seller |
| BQ06 | Danh mục nào có số mặt hàng giao thành công nhiều nhất? | Item Count theo Category |
| BQ07 | Giá trị hàng trung bình mỗi đơn theo bang khách hàng là bao nhiêu? | Tổng price / số đơn duy nhất |
| BQ08 | Tổng phí vận chuyển theo bang khách hàng là bao nhiêu? | Tổng freight_value; có thể bổ sung tỷ lệ phí/giá trị hàng |
| BQ09 | Tỷ lệ giao hàng trễ biến động theo tháng đặt hàng ra sao? | Số đơn trễ duy nhất / số đơn đủ điều kiện |
| BQ10 | Bang khách hàng nào có tỷ lệ giao hàng trễ cao nhất? | Tỷ lệ giao trễ và số đơn đủ điều kiện theo bang |

### Quy tắc KPI

- BQ01–08: phân tích các đơn có order_status = delivered; giá trị hàng là tổng price (BRL), không gọi là doanh thu thuần của Olist. Phí vận chuyển tách riêng.
- Không dùng COUNT số dòng để đếm đơn hàng. Dùng Distinct Count order_id khi cần số đơn. Khi dùng SSAS/Excel, xác nhận khả năng hỗ trợ Distinct Count theo quy định cô; nếu không hỗ trợ thì điều chỉnh KPI hoặc Grain trước khi xây dựng Cube.
- BQ09–10: chỉ xét đơn delivered có đủ ngày giao thực tế và dự kiến; trễ khi ngày lịch thực tế > ngày lịch dự kiến. Cùng ngày tính đúng hạn. Không cộng tỷ lệ giữa các nhóm.
- Dùng Year-Month để phân biệt năm; kỳ đầu/cuối rất ít giao dịch, cần lưu ý khi diễn giải.
- Dùng cùng định nghĩa, bộ lọc, mẫu số và mốc dữ liệu trên SSAS, MDX, Power BI và Excel.

## 8. Data Mining

### Decision Tree — Đinh Hoàng Việt

Dự đoán mức độ trễ giao hàng tại thời điểm đặt hàng: đúng hạn, trễ 1–3 ngày, 4–7 ngày, từ 8 ngày trở lên. Xây dựng dữ liệu cấp order_id; chỉ sử dụng feature có sẵn tại thời điểm dự đoán. Chia dữ liệu theo thời gian và thời điểm nhãn khả dụng; so sánh Dummy và các Decision Tree, đánh giá Macro F1, recall từng lớp, confusion matrix và giới hạn. Thực nghiệm sáu tháng cũ chỉ là baseline tham khảo; chưa có kết quả mô hình trên toàn bộ dữ liệu.

### K-means — Đặng Như Phong

Phân nhóm khách hàng theo RFM (Recency, Frequency, Monetary). Sử dụng customer_unique_id, ngày đặt hàng và giá trị hàng của đơn delivered. Frequency đếm đơn duy nhất; Monetary cộng price đúng Grain. Chốt mốc Recency (đề xuất 18/10/2018, cần xác nhận), chuẩn hóa feature, khảo sát K bằng Elbow và Silhouette, mô tả cụm và đề xuất chiến lược. Chưa có xác nhận hoàn thành trên dữ liệu mới.

## 9. Cấu trúc thư mục

```text
Olist_DecisionSupport/
├── data/
│   ├── raw/                  # 9 CSV Olist gốc
│   └── processed/
│       ├── olist.xlsx        # workbook Data Preparation
│       ├── olist_consolidated.csv
│       ├── olist_consolidated.xlsx
│       └── olist_prepared.csv          # nguồn SSIS đã validation
├── notebook/
│   ├── 01_dataset_review.ipynb
│   ├── 02_data_integration.ipynb
│   ├── 03_data_validation.ipynb
│   ├── 04_business_question_checks.ipynb
│   ├── 05_export_excel.ipynb
│   └── 06_chuan_hoa.ipynb
├── sql/                      # schema, validation, 10 Business Questions
├── ssis/Olist_ETL/           # hai package và project SSIS
├── backup/                   # backup SQL Server, không đưa lên Git
├── README.md
└── TASK_DECOMPOSITION.md
```

Các thư mục `ssas/`, `powerbi/`, `data_mining/`, `docs/` và `reports/` hiện chưa có deliverable hoàn thành. Cấu trúc trên chỉ liệt kê các file liên quan trực tiếp đến pipeline đã triển khai.

## 10. Tái tạo và kiểm tra Data Warehouse

1. Dùng `data/processed/olist_prepared.csv` làm nguồn duy nhất cho SSIS. File dùng dấu `;`, UTF-8 BOM và 24 cột. Không chạy lại notebook chuẩn hóa trên dữ liệu đã validation nếu chưa cần tái tạo từ nguồn.
2. Chạy lần lượt `sql/01_create_database.sql`, `sql/02_create_dimensions.sql` và `sql/03_create_fact.sql` trên SQL Server. Các script tạo database `Olist_DW_Course` và dùng Natural Key.
3. Mở `ssis/Olist_ETL/Olist_ETL.slnx`, cấu hình lại đường dẫn CSV và kết nối SQL Server theo máy chạy, rồi chạy `01_Load_Dimensions.dtsx` trước `02_Load_Facts.dtsx`. Package đang lưu đường dẫn CSV tuyệt đối theo máy của Việt.
4. Chạy `sql/04_validate_data_warehouse.sql` để kiểm tra row count, tổng tiền, khóa trùng, Orphan Foreign Key, ngày và `delay_days`. Chỉ dùng `sql/05_business_questions.sql` cho phân tích sau khi validation đạt.
5. Backup hiện có ở `backup/Olist_DW_Course.bak` và được loại khỏi Git. Việc restore và xác nhận độc lập của Phong vẫn là nhiệm vụ chưa hoàn thành.

## 11. Tiến độ và quản lý phiên bản

- [x] Thu thập 9 CSV gốc, thống nhất sử dụng toàn bộ lịch sử.
- [x] Viết và kiểm thử 4 notebook tổng hợp dữ liệu.
- [x] Tạo CSV/XLSX 112.650 dòng, 18 cột và đối chiếu kết quả.
- [ ] Chốt chính thức 10 Business Questions, KPI và Grain với nhóm/giảng viên.
- [x] Data Preparation, tách workbook và xuất CSV nguồn SSIS.
- [x] Star Schema trên SQL Server: 5 Dimension, 1 FactSales.
- [x] Chạy `01_Load_Dimensions.dtsx` và `02_Load_Facts.dtsx`.
- [x] Data Warehouse Validation và tạo backup.
- [ ] SSAS, MDX, Power BI, Pivot Table.
- [ ] Data Mining trên toàn bộ lịch sử.
- [ ] Báo cáo và thuyết trình.

Không ghi đè dữ liệu đã validation khi chỉ làm tài liệu. Không đưa file log, build, cache, mật khẩu hoặc backup lên Git. Xem `TASK_DECOMPOSITION.md` để biết mã nhiệm vụ, người phụ trách và tiêu chí nghiệm thu.
