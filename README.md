# Olist Business Intelligence & Decision Support System

## 1. Tổng quan dự án

Olist Decision Support System là hệ thống Business Intelligence (BI) và Decision Support System (DSS) được xây dựng trên bộ dữ liệu thương mại điện tử của Olist tại Brazil.

Dự án được thực hiện nhằm chuyển đổi dữ liệu giao dịch thành thông tin có giá trị, hỗ trợ doanh nghiệp phân tích hoạt động kinh doanh, đánh giá hiệu suất và đưa ra quyết định dựa trên dữ liệu.

Hệ thống kết hợp Data Engineering, Data Warehouse, ETL, OLAP, Business Intelligence và Data Mining.

### Thành viên thực hiện

| Thành viên | Trách nhiệm chính |
|---|---|
| Việt | Data Preparation, Data Warehouse, SQL Server, SSIS, Decision Tree |
| Phong | SSAS, MDX, Power BI, Excel, K-means |
| Cả hai | Business Requirements, System Integration, Validation, Report, Presentation |

### Trạng thái dự án

- [x] Data Preparation.
- [x] Data Warehouse Design.
- [x] SQL Server Implementation.
- [x] SSIS ETL Implementation.
- [x] ETL End-to-End Rerun.
- [x] Data Warehouse Validation.
- [x] Database Backup.
- [x] Backup Verification.
- [x] Decision Tree Preliminary Experiments.
- [ ] Decision Tree Extended Experiments.
- [ ] SSAS Multidimensional Cube.
- [ ] MDX Queries.
- [ ] Power BI Dashboard.
- [ ] Excel OLAP Analysis.
- [ ] K-means Customer Segmentation.
- [ ] System Integration.
- [ ] Final Report and Presentation.

## 2. Mục tiêu nghiệp vụ

Dự án hướng đến các mục tiêu:

- Phân tích hiệu suất bán hàng theo thời gian, khu vực và danh mục sản phẩm.
- Xác định các thị trường và nhóm khách hàng tiềm năng.
- Đánh giá hiệu suất của các nhà bán hàng.
- Phân tích thời gian giao hàng, tỷ lệ giao trễ và phí vận chuyển.
- Phân tích mức độ hài lòng của khách hàng.
- Phân tích hành vi thanh toán và tình trạng hủy đơn hàng.
- Ứng dụng Decision Tree để nghiên cứu khả năng dự đoán rủi ro giao hàng.
- Ứng dụng K-means để phân khúc khách hàng dựa trên RFM.

## 3. Dataset

### 3.1. Nguồn dữ liệu

Brazilian E-Commerce Public Dataset by Olist.

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

### 3.2. Phạm vi dữ liệu

- Ngày bắt đầu: 01/07/2017.
- Ngày kết thúc: 31/12/2017.
- Điều kiện lọc: Order Purchase Timestamp.
- Đơn vị tiền tệ: BRL.
- Giữ lại tất cả trạng thái đơn hàng.
- Giữ lại các bản ghi liên quan đến đơn hàng trong phạm vi nghiên cứu, kể cả sự kiện giao hàng và đánh giá phát sinh sau ngày kết thúc.

### 3.3. Dữ liệu nguồn

| Dataset | Nội dung |
|---|---|
| olist_orders_dataset.csv | Thông tin đơn hàng và vòng đời đơn hàng |
| olist_order_items_dataset.csv | Sản phẩm, nhà bán hàng, giá và phí vận chuyển |
| olist_customers_dataset.csv | Thông tin khách hàng |
| olist_products_dataset.csv | Thông tin sản phẩm |
| olist_sellers_dataset.csv | Thông tin nhà bán hàng |
| olist_order_payments_dataset.csv | Thông tin thanh toán |
| olist_order_reviews_dataset.csv | Đánh giá của khách hàng |
| olist_geolocation_dataset.csv | Thông tin địa lý |
| product_category_name_translation.csv | Bản dịch danh mục sản phẩm |

## 4. Technology Stack

| Layer | Technology |
|---|---|
| Data Preparation | Python, pandas, NumPy, Matplotlib, Jupyter Notebook |
| Database | Microsoft SQL Server 2025, T-SQL |
| Database Management | SQL Server Management Studio |
| ETL | SQL Server Integration Services (SSIS) |
| OLAP | SQL Server Analysis Services (SSAS Multidimensional) |
| OLAP Query | MDX |
| Business Intelligence | Power BI Desktop |
| OLAP Reporting | Microsoft Excel, PivotTable, PivotChart |
| Data Mining | scikit-learn, Decision Tree, K-means |
| Development Environment | Visual Studio, VS Code |
| Version Control | Git, GitHub |

## 5. System Architecture

Hệ thống được triển khai theo hai nhánh chính: Business Intelligence và Data Mining.

**Business Intelligence Pipeline:**

CSV Dataset → Data Preparation → Processed Dataset → SSIS → Staging Database → Data Warehouse → SSAS OLAP Cube → MDX, Power BI, Excel → Decision Support.

**Data Mining Pipeline:**

Processed Dataset → Feature Engineering → Model Training → Model Evaluation → Business Recommendations.

Hai nhánh sử dụng chung phạm vi dữ liệu và các định nghĩa nghiệp vụ nhằm đảm bảo tính nhất quán của kết quả phân tích.

## 6. Business Questions

| ID | Business Area | Business Question |
|---|---|---|
| BQ01 | Sales Trend | Giá trị bán hàng và số lượng đơn hàng thay đổi như thế nào theo tháng và quý? |
| BQ02 | Product Category | Danh mục sản phẩm nào đóng góp nhiều nhất vào giá trị và số lượng hàng bán? |
| BQ03 | Geographical Market | Bang và thành phố nào có nhu cầu mua hàng và giá trị bán hàng cao nhất? |
| BQ04 | Customer Behavior | Khách hàng khác nhau như thế nào về tần suất mua, giá trị đơn hàng và hành vi mua lại? |
| BQ05 | Seller Performance | Nhà bán hàng nào có hiệu suất tốt nhất về giá trị bán hàng, sản lượng và giá bán trung bình? |
| BQ06 | Delivery Performance | Thời gian giao hàng và tỷ lệ giao hàng trễ thay đổi như thế nào theo khu vực và thời gian? |
| BQ07 | Freight Analysis | Phí vận chuyển thay đổi như thế nào theo danh mục sản phẩm và khu vực khách hàng? |
| BQ08 | Customer Satisfaction | Mức độ hài lòng của khách hàng thay đổi như thế nào theo thời gian và khu vực? |
| BQ09 | Payment Behavior | Phương thức thanh toán và hình thức trả góp nào được khách hàng ưu tiên? |
| BQ10 | Order Cancellation | Tỷ lệ hủy đơn hàng thay đổi như thế nào theo thời gian và khu vực? |

## 7. Key Performance Indicators

| KPI | Định nghĩa |
|---|---|
| GMV | Tổng giá trị sản phẩm của các đơn hàng đã giao, không bao gồm Freight Value |
| Total Orders | Số OrderID duy nhất thuộc tất cả trạng thái |
| Delivered Orders | Số đơn hàng đã giao thành công |
| Items Sold | Số dòng sản phẩm thuộc các đơn hàng đã giao |
| Average Order Value (AOV) | GMV / Delivered Orders |
| Average Selling Price (ASP) | GMV / Items Sold |
| Sales Share | GMV của nhóm / Tổng GMV trong phạm vi so sánh |
| Month-over-Month Growth (MoM) | Tỷ lệ thay đổi GMV so với tháng trước |
| Quarter-over-Quarter Growth (QoQ) | Tỷ lệ thay đổi GMV so với quý trước |
| Unique Customers | Số customer_unique_id duy nhất trong các đơn đã giao |
| Purchase Frequency | Delivered Orders / Unique Customers |
| Repeat Customer Rate | Số khách hàng có ít nhất hai đơn đã giao / Unique Customers |
| Average Delivery Days | Thời gian giao hàng trung bình của các đơn có thời gian giao hợp lệ |
| Late Delivery Rate | Số đơn giao trễ / Số đơn đủ điều kiện đánh giá giao hàng |
| On-time Delivery Rate | Số đơn giao đúng hạn / Số đơn đủ điều kiện đánh giá giao hàng |
| Average Delay Days | Số ngày trễ trung bình của các đơn giao trễ đủ điều kiện |
| Freight-to-sales Ratio | Freight Value của đơn đã giao / GMV |
| Average Review Score | Tổng điểm đánh giá / Số bản ghi đánh giá |
| Positive Review Rate | Số đánh giá 4–5 sao / Tổng số đánh giá |
| Negative Review Rate | Số đánh giá 1–2 sao / Tổng số đánh giá |
| Payment Method Share | Giá trị thanh toán theo phương thức / Tổng giá trị thanh toán |
| Cancellation Rate | Số đơn hàng bị hủy / Total Orders |

### Quy ước nghiệp vụ

- GMV không đại diện cho Net Revenue hoặc Profit của Olist.
- Freight Value là khoản phí được ghi nhận, không nhất thiết là chi phí logistics thực tế.
- DelayDays được tính theo ngày lịch, không tính theo giờ.
- Đơn hàng giao đúng ngày cam kết được xem là On Time.
- Các tỷ lệ không xác định được phải trả về NULL hoặc N/A.
- Payment Analysis sử dụng Purchase Date do không có Payment Timestamp thực tế.
- Repeat Customer Rate chỉ phản ánh hành vi trong phạm vi sáu tháng quan sát.
- Không tính Year-over-Year Growth vì phạm vi dữ liệu không đủ một năm.

## 8. Data Preparation

Quy trình Data Preparation được triển khai bằng bốn Jupyter Notebook.

| Notebook | Chức năng | Trạng thái |
|---|---|---|
| 01_data_understanding.ipynb | Khám phá dữ liệu, thống kê và xác định vấn đề chất lượng | Completed |
| 02_data_filtering.ipynb | Lọc dữ liệu theo thời gian và các khóa liên quan | Completed |
| 03_data_cleaning.ipynb | Làm sạch, chuẩn hóa và xử lý dữ liệu | Completed |
| 04_data_validation.ipynb | Kiểm tra chất lượng và tính toàn vẹn dữ liệu | Completed |

Dữ liệu được tổ chức thành ba tầng:

- Raw Data: dữ liệu nguồn nguyên bản.
- Filtered Data: dữ liệu đã lọc theo phạm vi nghiên cứu.
- Processed Data: dữ liệu đã làm sạch và kiểm định, sử dụng cho ETL và Data Mining.

### Kết quả Staging

| Table | Số bản ghi |
|---|---:|
| StgCustomers | 30.490 |
| StgGeolocation | 10.653 |
| StgOrders | 30.490 |
| StgOrderItems | 34.555 |
| StgOrderPayments | 32.001 |
| StgOrderReviews | 30.448 |
| StgProducts | 12.895 |
| StgSellers | 1.484 |
| StgCategoryTranslation | 72 |
| Tổng cộng | 183.088 |

Dữ liệu địa lý được tổng hợp thành một bản ghi trên mỗi ZIP Prefix. Các vấn đề liên quan đến tọa độ và thời gian được xử lý hoặc đánh dấu mà không tự ý loại bỏ giao dịch nghiệp vụ.

## 9. Data Warehouse Design

Data Warehouse được xây dựng theo kiến trúc Kimball, sử dụng Galaxy Schema (Fact Constellation Schema).

### 9.1. Database Architecture

| Database | Chức năng |
|---|---|
| Olist_Staging | Lưu dữ liệu nguồn và dữ liệu trung gian phục vụ ETL |
| Olist_DW | Lưu dữ liệu đã được tổ chức theo Dimensional Modeling |

### 9.2. Fact Tables

| Fact Table | Grain | Business Key |
|---|---|---|
| FactSales | Một Order Item | OrderID + OrderItemID |
| FactOrder | Một Order | OrderID |
| FactPayment | Một Payment Record | OrderID + PaymentSequential |
| FactReview | Một Review Record | ReviewID + OrderID |

### 9.3. Dimension Tables

| Dimension | Chức năng |
|---|---|
| DimDate | Phân tích theo ngày, tháng, quý và năm |
| DimCustomer | Phân tích khách hàng và khu vực địa lý |
| DimProduct | Phân tích sản phẩm và danh mục |
| DimSeller | Phân tích nhà bán hàng |
| DimOrderStatus | Phân tích trạng thái đơn hàng |
| DimPaymentType | Phân tích phương thức thanh toán |

### 9.4. Reference Table

RefGeography cung cấp thông tin tọa độ theo ZIP Prefix và được sử dụng trong quá trình ETL để bổ sung dữ liệu địa lý cho DimCustomer và DimSeller.

### 9.5. Design Principles

- Sử dụng Surrogate Key cho các Dimension.
- Giữ lại Business Key phục vụ đối soát với Source Data.
- Sử dụng Conformed Dimensions giữa các Fact Table.
- Sử dụng Role-playing Date Dimensions.
- Áp dụng Slowly Changing Dimension Type 1.
- Sử dụng Unknown Member với khóa 0.
- Không kết nối trực tiếp các Fact Table ở Grain chi tiết.
- Tổng hợp Order Item về cấp độ Order trước khi nạp FactOrder.
- Đảm bảo Referential Integrity và tránh Data Fan-out.

### 9.6. Kết quả Data Warehouse

| Table | Số bản ghi |
|---|---:|
| RefGeography | 10.653 |
| DimDate | 1.462 |
| DimCustomer | 30.491 |
| DimProduct | 12.896 |
| DimSeller | 1.485 |
| DimOrderStatus | 8 |
| DimPaymentType | 5 |
| FactSales | 34.555 |
| FactOrder | 30.490 |
| FactPayment | 32.001 |
| FactReview | 30.448 |
| Tổng Dimension | 46.347 |
| Tổng Fact | 127.494 |
| Tổng Data Warehouse | 184.494 |

## 10. SQL Server Implementation

| SQL Script | Chức năng | Trạng thái |
|---|---|---|
| 01_create_databases.sql | Khởi tạo Database | Completed |
| 02_create_staging_tables.sql | Tạo chín bảng Staging và bốn bảng trung gian Fact | Completed |
| 03_create_reference_tables.sql | Tạo Reference Table | Completed |
| 04_create_dimension_tables.sql | Tạo Dimension Tables | Completed |
| 05_create_fact_tables.sql | Tạo Fact Tables | Completed |
| 06_seed_dimensions.sql | Khởi tạo DimDate và Unknown Members | Completed |
| 07_validate_data_warehouse.sql | Kiểm định Data Warehouse | Completed |

Các SQL Script đã được đồng bộ với cấu trúc SSIS Package hiện tại.

## 11. SSIS ETL Implementation

Quy trình ETL được triển khai bằng SQL Server Integration Services với ba Package chạy theo thứ tự phụ thuộc.

### 11.1. Package 01 — Load Staging

File: `01_Load_Staging.dtsx`

Control Flow:

SQL_TruncateStaging → SEQ_LoadStaging → SQL_ValidateStaging.

Chức năng:

- Làm mới dữ liệu trong chín bảng Staging.
- Đọc dữ liệu từ Processed CSV.
- Chuyển đổi kiểu dữ liệu.
- Nạp dữ liệu vào Olist_Staging.
- Kiểm tra số lượng bản ghi và các khóa liên quan.

Các Component chính:

- Flat File Source.
- Data Conversion.
- Derived Column.
- OLE DB Destination.
- Execute SQL Task.
- Sequence Container.

Trạng thái: **Completed and Tested.**

### 11.2. Package 02 — Load Dimensions

File: `02_Load_Dimensions.dtsx`

Chức năng:

- Nạp RefGeography.
- Nạp DimCustomer.
- Nạp DimSeller.
- Nạp DimProduct.
- Nạp DimOrderStatus.
- Nạp DimPaymentType.
- Kiểm định các bảng Dimension.

DimDate được khởi tạo bằng SQL Script 06.

Các Component chính:

- OLE DB Source.
- Lookup Transformation.
- OLE DB Command.
- OLE DB Destination.
- Execute SQL Task.

Áp dụng SCD Type 1 thông qua Lookup để phân biệt bản ghi đã tồn tại và bản ghi mới.

Trạng thái: **Completed and Tested.**

### 11.3. Package 03 — Load Facts

File: `03_Load_Facts.dtsx`

Chức năng:

- Nạp FactSales.
- Nạp FactOrder.
- Nạp FactPayment.
- Nạp FactReview.
- Kiểm định số lượng bản ghi, Measure và các mối quan hệ.

Mỗi Fact được xử lý qua ba bước:

1. Prepare Fact Loading Table.
2. Data Flow Transformation.
3. Transactional Fact Publishing.

Các bảng trung gian:

- Load_FactSales.
- Load_FactOrder.
- Load_FactPayment.
- Load_FactReview.

Các Component chính:

- OLE DB Source.
- Lookup Transformation.
- Derived Column.
- OLE DB Destination.
- Execute SQL Task.
- Sequence Container.

Mỗi Fact Table được Publish trong một SQL Transaction riêng. Toàn bộ bốn Fact không sử dụng chung một Atomic Transaction.

Trạng thái: **Completed and Tested.**

### 11.4. ETL Execution

Thứ tự thực thi:

1. 01_Load_Staging.dtsx.
2. 02_Load_Dimensions.dtsx.
3. 03_Load_Facts.dtsx.
4. 07_validate_data_warehouse.sql.

Cả ba SSIS Package đã được chạy lại thành công trên môi trường phát triển hiện tại.

Master ETL Package không thuộc phạm vi dự án.

## 12. Data Warehouse Validation

Quá trình kiểm định cuối cùng được thực hiện bằng SQL Server Management Studio vào ngày 14/12/2026.

### 12.1. Source-to-Target Reconciliation

| Fact Table | Source Rows | DW Rows | Difference |
|---|---:|---:|---:|
| FactSales | 34.555 | 34.555 | 0 |
| FactOrder | 30.490 | 30.490 | 0 |
| FactPayment | 32.001 | 32.001 | 0 |
| FactReview | 30.448 | 30.448 | 0 |
| Tổng cộng | 127.494 | 127.494 | 0 |

Kết quả: PASS đối với kiểm định số lượng bản ghi của cả bốn Fact Table.

### 12.2. Order Status

| Status | Orders |
|---|---:|
| delivered | 29.495 |
| unavailable | 306 |
| shipped | 297 |
| canceled | 149 |
| processing | 131 |
| invoiced | 108 |
| created | 4 |
| Tổng cộng | 30.490 |

### 12.3. Business Metrics

| Metric | Value |
|---|---:|
| Total Orders | 30.490 |
| Delivered Orders | 29.495 |
| GMV | 4.005.750,10 BRL |
| Total Product Value — All Statuses | 4.114.809,82 BRL |
| Total Freight Value — All Statuses | 670.768,68 BRL |
| Total Payment Value | 4.847.503,85 BRL |
| Delivery Eligible Orders | 29.494 |
| On-time Orders | 27.580 |
| Late Orders | 1.914 |
| Ineligible Orders | 996 |
| Late Delivery Rate | 6,49% |
| Average Review Score | 4,083322 |

Các số liệu về Fact Row Count, Order Status, GMV và Delivery Eligibility đã được xác nhận trong lần chạy Script 07 cuối cùng. Những Measure còn lại được ghi nhận từ các lần đối soát trước đó.

## 13. Database Backup and Handover

Database được sao lưu:

`Olist_DW`

Vị trí lưu trữ:

`backup/Olist_DW.bak`

### Backup Status

- [x] Tạo Database Backup mới.
- [x] Kiểm tra Backup bằng RESTORE VERIFYONLY.
- [x] Kiểm tra WITH CHECKSUM.
- [x] Xác nhận file Backup hợp lệ.
- [x] Xác nhận Backup không được Git theo dõi.
- [ ] Xác nhận bàn giao file Backup cho Phong.
- [ ] Xác nhận Restore thành công trên máy Phong.

Thông báo kiểm định:

`The backup set on file 1 is valid.`

Thành viên tiếp nhận sử dụng SQL Server 2025 hoặc phiên bản mới hơn tương thích để Restore Data Warehouse.

Script 07 yêu cầu cả Olist_Staging và Olist_DW. Nếu chỉ Restore Olist_DW, có thể đối chiếu số lượng bảng và các Business Metrics trực tiếp trên Data Warehouse.

Không commit file .bak lên GitHub.

RESTORE VERIFYONLY xác nhận tính hợp lệ của bản Backup nhưng không thay thế việc Restore thực tế.

## 14. SSAS and OLAP

Người phụ trách: Phong.

Xây dựng SSAS Multidimensional Cube với tên dự kiến `OlistCube`.

### Measure Groups

- Sales.
- Order.
- Payment.
- Review.

### Hierarchies

| Hierarchy | Levels |
|---|---|
| Date | Year → Quarter → Month → Day |
| Customer Geography | State → City |
| Seller Geography | State → City |
| Product | Category → Product |

### Công việc

- Restore Data Warehouse.
- Configure Data Source.
- Create Data Source View.
- Configure Dimensions.
- Configure Attribute Relationships.
- Build OLAP Cube.
- Configure Measure Groups.
- Create Calculated Measures.
- Deploy and Process Cube.
- Validate Cube.

Trạng thái: Chờ xác nhận tiến độ từ Phong.

## 15. MDX and Business Intelligence Reporting

### 15.1. MDX Queries

Xây dựng các MDX Query trả lời toàn bộ mười Business Questions.

Kết quả MDX cần được đối chiếu với SQL Query độc lập.

### 15.2. Power BI Dashboard

| Dashboard Page | Business Questions |
|---|---|
| Executive Sales Overview | BQ01, BQ02 |
| Customer and Market Analysis | BQ03, BQ04 |
| Seller Performance | BQ05 |
| Logistics Performance | BQ06, BQ07 |
| Operational Analytics | BQ08, BQ09, BQ10 |

### 15.3. Excel OLAP Analysis

Sử dụng Excel PivotTable và PivotChart để phân tích dữ liệu đa chiều thông qua OLAP Cube.

Trạng thái: Chờ xác nhận tiến độ từ Phong.

## 16. Data Mining

Dự án sử dụng hai thuật toán Data Mining:

| Algorithm | Business Problem | Owner |
|---|---|---|
| Decision Tree | Delivery Risk Prediction | Việt |
| K-means | RFM Customer Segmentation | Phong |

### 16.1. Decision Tree — Delivery Risk Prediction

Tên bài toán đề xuất:

**Decision Tree-Based Delivery Risk Prediction at Different Order Lifecycle Stages.**

Mục tiêu là nghiên cứu khả năng dự đoán rủi ro giao hàng tại các giai đoạn khác nhau trong vòng đời đơn hàng.

#### A. Preliminary Experiments

Các thực nghiệm trước đây đã thực hiện phân loại nhị phân và phân loại đa lớp.

Biến mục tiêu của thực nghiệm đa lớp được xây dựng từ DelayDays.

| Class | Severity | DelayDays | Orders |
|---|---|---|---:|
| 0 | On Time | 0 | 27.580 |
| 1 | Minor Delay | 1–3 | 557 |
| 2 | Moderate Delay | 4–7 | 503 |
| 3 | Severe Delay | ≥ 8 | 854 |
| Tổng cộng | | | 29.494 |

Các ngưỡng này là quy ước thực nghiệm của dự án, không phải chính sách Service Level chính thức của Olist.

Thực nghiệm sử dụng 19 Feature dự kiến có sẵn tại thời điểm đặt hàng, đồng thời loại bỏ các Feature gây Data Leakage.

Ba phương pháp đánh giá đã thực hiện:

- E01: Stratified Random Split.
- E02: Retrospective Temporal Split.
- E03: Availability-aware Temporal Split.

So sánh DummyClassifier, Default Decision Tree và Tuned Decision Tree.

#### B. Preliminary Results

Kết quả mô hình được lựa chọn trên E03:

| Metric | Result |
|---|---:|
| Decision Tree Accuracy | 91,80% |
| Majority Baseline Accuracy | 92,54% |
| Macro-F1 | 0,2502 |
| Severe Delay Recall | 0% |
| Severe Delay Detected | 0/174 |

Kết quả cho thấy Accuracy cao không đồng nghĩa với khả năng phát hiện tốt các đơn hàng giao trễ.

Các hạn chế được ghi nhận:

- Severe Class Imbalance.
- Temporal Distribution Shift.
- Limited Feature Availability.
- Delayed Label Availability.
- Overfitting của Default Decision Tree.

Các thực nghiệm sơ bộ đã hoàn thành nhưng mô hình hiện tại không phù hợp để triển khai cảnh báo giao hàng trễ.

#### C. Extended Experiments

Nghiên cứu bổ sung ba Prediction Stages.

| Stage | Prediction Point |
|---|---|
| T01 | Order Purchase |
| T02 | Order Approval |
| T03 | Carrier Handover |

Ba hướng xây dựng Target:

| Method | Algorithm | Target |
|---|---|---|
| M01 | Decision Tree Classifier | On Time / Late |
| M02 | Decision Tree Classifier | Four Delay Severity Classes |
| M03 | Decision Tree Regressor | Delivery Duration |

Experiment Matrix:

| Method | T01 | T02 | T03 |
|---|---|---|---|
| Binary Classification | EXP01 | EXP02 | EXP03 |
| Multiclass Classification | EXP04 | EXP05 | EXP06 |
| Regression | EXP07 | EXP08 | EXP09 |

Mỗi kịch bản dự kiến so sánh:

- Dummy Model.
- Default Decision Tree.
- Tuned Decision Tree.

Tổng cộng chín kịch bản và 27 cấu hình mô hình chính.

#### D. Feature Engineering

Các Feature dự kiến được khảo sát:

- Purchase Time.
- Product Category.
- Order Value.
- Freight Value.
- Product Quantity.
- Seller Quantity.
- Product Weight and Dimensions.
- Customer Geography.
- Seller Geography.
- Geographical Distance.
- Estimated Delivery Duration.
- Historical Seller Performance.
- Historical Seller Late Delivery Rate.
- Order Approval Duration.
- Carrier Handover Duration.
- Remaining Time to Estimated Delivery.

Các Historical Feature chỉ được tính từ dữ liệu thực sự khả dụng trước thời điểm dự đoán.

Các Prediction Stage chỉ sử dụng thông tin đã xuất hiện tại Stage tương ứng.

#### E. Evaluation Strategy

Sử dụng Availability-aware Temporal Evaluation làm phương pháp đánh giá chính.

So sánh các Prediction Stage trên một Common Eligible Cohort để đảm bảo tính công bằng.

Đối với T02 và T03, cần xác định rõ điều kiện đơn hàng đã đến Stage tương ứng. Các đơn đã quá hạn giao trước thời điểm dự đoán phải được phân tích riêng, tránh làm tăng hiệu suất mô hình một cách thiếu thực tế.

| Classification Metrics | Regression Metrics |
|---|---|
| Accuracy | MAE |
| Balanced Accuracy | RMSE |
| Precision | R² |
| Recall | Ordinal Error sau khi chuyển đổi |
| Macro-F1 | Severe Delay Recall sau khi chuyển đổi |
| Average Precision | |
| Confusion Matrix | |

Việc lựa chọn bài toán cuối cùng phải dựa trên Model Performance, khả năng diễn giải và giá trị hỗ trợ ra quyết định.

Không sử dụng Test Set để tinh chỉnh Hyperparameter hoặc lựa chọn cấu hình.

#### F. Research Questions

- RQ01: Decision Tree có thể dự đoán rủi ro giao hàng tại thời điểm đặt hàng không?
- RQ02: Thông tin tại Order Approval và Carrier Handover có cải thiện khả năng dự đoán không?
- RQ03: Binary Classification, Multiclass Classification hay Regression phù hợp hơn với mục tiêu quản trị logistics?
- RQ04: Những Feature nào đóng góp quan trọng vào khả năng dự đoán?

#### G. Notebook Structure

| Notebook | Chức năng |
|---|---|
| 01_data_preparation.ipynb | EDA, Feature Engineering, Target Construction |
| 02_model_training.ipynb | Baseline, Decision Tree Training, Hyperparameter Tuning |
| 03_model_evaluation.ipynb | Model Comparison, Visualization, Business Recommendations |

Trạng thái:

- [x] Preliminary Binary Classification.
- [x] Preliminary Multiclass Classification.
- [x] Preliminary Model Evaluation.
- [x] Identification of Model Limitations.
- [ ] Extended Feature Engineering.
- [ ] Nine Experimental Scenarios.
- [ ] Final Model Selection.
- [ ] Final Business Recommendations.

### 16.2. K-means — RFM Customer Segmentation

Người phụ trách: Phong.

Mục tiêu: Phân khúc khách hàng dựa trên hành vi mua hàng.

Sử dụng customer_unique_id và các đơn hàng đã giao thành công.

| Feature | Definition |
|---|---|
| Recency | Số ngày kể từ lần mua hàng gần nhất đến 01/01/2018 |
| Frequency | Số đơn hàng đã giao duy nhất |
| Monetary | Tổng giá trị sản phẩm đã mua, không bao gồm Freight Value |

Quy trình dự kiến:

1. RFM Feature Engineering.
2. Exploratory Data Analysis.
3. Outlier Analysis.
4. Feature Scaling.
5. Optimal K Selection.
6. K-means Training.
7. Cluster Evaluation.
8. Customer Profiling.
9. Business Recommendations.

Evaluation Metrics:

- Silhouette Score.
- Davies–Bouldin Index.
- Inertia.
- Cluster Size.
- Cluster Stability.
- Business Interpretability.

Không sử dụng Cluster để khẳng định trực tiếp khả năng Churn hoặc hành vi mua hàng trong tương lai.

Trạng thái: Chờ xác nhận tiến độ từ Phong.

## 17. Repository Structure

- `data/raw/`: Raw Dataset.
- `data/filtered/`: Filtered Dataset.
- `data/processed/`: Processed Dataset.
- `notebook/`: Data Preparation Notebooks.
- `docs/`: Business Requirements và Warehouse Documentation.
- `sql/`: Database Creation và Validation Scripts.
- `ssis/`: SSIS Project và ETL Packages.
- `ssas/`: SSAS Multidimensional Project.
- `mdx/`: MDX Queries.
- `powerbi/`: Power BI Reports.
- `excel/`: Excel OLAP Workbooks.
- `data_mining/decision_tree/`: Decision Tree Experiments.
- `data_mining/kmeans/`: K-means Experiments.
- `backup/`: Local Database Backup.
- `reports/`: Final Report.
- `README.md`: Project Documentation.
- `TASK_DECOMPOSITION.md`: Task Management.
- `PROMPT_LOG.md`: Prompt History.

Đây là cấu trúc dự kiến của toàn bộ dự án. Các thư mục chưa có chỉ được tạo khi cần thiết.

## 18. Getting Started

### Step 1 — Data Preparation

Tải Dataset từ Kaggle vào data/raw/ và chạy bốn Notebook theo thứ tự.

Cài đặt các thư viện Python cần thiết:

`python -m pip install pandas numpy matplotlib jupyter ipykernel scikit-learn`

### Step 2 — Database Setup

Thực thi SQL Script 01–06 theo thứ tự trên SQL Server.

### Step 3 — SSIS Configuration

Mở `ssis/Olist_ETL/Olist_ETL.slnx` bằng Visual Studio có SSIS Extension.

Cập nhật:

- Flat File Connection Managers đến các CSV trong data/processed/.
- Cả FF_StgProducts và FF_StgProducts_Source đến file sản phẩm.
- OLE DB Connection Managers đến SQL Server Instance tương ứng.

Kiểm tra Provider, Authentication, File Encoding và Column Metadata trước khi thực thi.

### Step 4 — ETL Execution

Chạy ba SSIS Package theo thứ tự 01 → 02 → 03.

### Step 5 — Warehouse Validation

Thực thi 07_validate_data_warehouse.sql.

### Step 6 — Alternative Database Restore

Restore Olist_DW.bak nếu chỉ cần sử dụng Data Warehouse để xây dựng SSAS và Reporting.

### Step 7 — OLAP and Reporting

Xây dựng, Deploy và Process SSAS Cube, sau đó triển khai MDX, Power BI và Excel.

### Step 8 — Data Mining

Chạy các Notebook Decision Tree và K-means theo thứ tự.

## 19. Version Control

- Sử dụng Git và GitHub để quản lý Source Code.
- Branch phát triển hiện tại: dev.
- Mỗi Commit tập trung vào một nhóm thay đổi có liên quan.
- Không commit Database Backup, Credentials, Virtual Environment, Cache và Temporary Files.
- Không tự động Push hoặc Merge nếu chưa được nhóm xác nhận.
- Các thực nghiệm Data Mining cũ được lưu trong Git History.

## 20. Project Limitations

- Phạm vi dữ liệu chỉ bao gồm sáu tháng đặt hàng.
- Không đủ dữ liệu để phân tích Year-over-Year Growth hoặc Annual Seasonality.
- Không có đầy đủ Cost of Goods Sold, Profit và Inventory Data.
- Không có Payment Timestamp thực tế.
- Dữ liệu địa lý và đánh giá có một số vấn đề về chất lượng.
- Delivery Delay Classification bị mất cân bằng lớp nghiêm trọng.
- Mô hình Decision Tree sơ bộ chưa đạt khả năng phát hiện Severe Delay phù hợp.
- Các Extended Experiments chưa được thực hiện.
- ETL đã chạy thành công trên môi trường hiện tại nhưng chưa được kiểm thử đầy đủ trên một môi trường mới.
- Backup đã được kiểm định nhưng chưa xác nhận Restore trên máy tiếp nhận.
- Tiến độ SSAS, MDX, Power BI, Excel và K-means đang chờ xác nhận.

## 21. Next Steps

1. Hoàn thiện Warehouse Documentation.
2. Hoàn thiện Git Commit và Push.
3. Bàn giao Data Warehouse cho Phong.
4. Thực hiện Extended Decision Tree Experiments.
5. Hoàn thiện SSAS, MDX, Power BI và Excel.
6. Hoàn thiện K-means Customer Segmentation.
7. System Integration and Validation.
8. Final Report, Presentation and Demo.