# Olist — Business Intelligence & Decision Support System (BI-DSS)

Đồ án môn Ứng dụng thông minh hỗ trợ ra quyết định. Nhóm xây dựng Data Warehouse từ dữ liệu thương mại điện tử Olist, phân tích bằng SSAS/MDX và Excel, đồng thời thử nghiệm hai thuật toán Data Mining. Phần mô tả kết quả bên dưới phân biệt **đã chạy**, **đang đối chiếu** và **chưa có xác nhận hoàn thành**.

## 1. Kết quả đã có

### 1.1. Data Warehouse và ETL

Việt đã chuẩn bị dữ liệu, tạo Star Schema trên SQL Server, chạy `01_Load_Dimensions.dtsx` trước `02_Load_Facts.dtsx`, kiểm tra dữ liệu và tạo backup `backup/Olist_DW_Course.bak`. Nguồn duy nhất của hai package SSIS là `data/processed/olist_prepared.csv` (112.650 dòng mặt hàng, 24 cột, dấu phân tách `;`, UTF-8 BOM).

| Chỉ số kiểm tra | Kết quả |
|---|---:|
| Dimension vật lý / Fact Table | 5 / 1 (`FactSales`) |
| Dòng mặt hàng trong FactSales | 112.650 |
| Đơn hàng duy nhất | 98.666 |
| Tổng `price`, mọi trạng thái | 13.591.643,70 BRL |
| Tổng `freight_value`, mọi trạng thái | 2.251.909,54 BRL |
| Trùng khóa `(order_id, order_item_id)` | 0 |
| Orphan Foreign Key | 0 |
| Sai công thức `delay_days` | 0 |

Các số đếm, tổng tiền, khóa ghép và công thức đã được đối chiếu trên CSV đã chuẩn hóa. Kết quả chạy SQL Server và backup do nhóm thực hiện; khi viết bản README này, chưa truy vấn lại được SQL Server trên máy của Việt. Script kiểm tra: `sql/04_validate_data_warehouse.sql`. Ảnh Object Explorer trong SSMS xác nhận `Olist_DW_Course` có đúng sáu bảng người dùng: `dbo.DimCustomer`, `dbo.DimDate`, `dbo.DimOrderStatus`, `dbo.DimProduct`, `dbo.DimSeller` và `dbo.FactSales`. Ảnh danh sách bảng chưa thể hiện các ràng buộc FK; xem script tạo bảng hoặc Database Diagram để kiểm tra đường nối vật lý.

![Sáu bảng vật lý trong Olist_DW_Course](docs/images/dw_tables.png)

*Hình 1. Năm bảng Dimension và một bảng FactSales trong SQL Server Object Explorer.*

### 1.2. Cube SSAS đã deploy và kiểm tra

Việt đã trực tiếp triển khai và xử lý thành công database Analysis Services `Olist_OLAP` trên `localhost`, cube **`Olist Sales`**. Ảnh triển khai cho thấy database, cube và hai measure group `Fact Sales`, `Fact Sales 1` đều xử lý hoàn tất. `Fact Sales 1` là nhóm measure dùng cho Order Count và các phép tính liên quan; không có nghĩa Data Warehouse đã thêm một Fact Table vật lý.

Cube đã có các chiều Date, Seller, Customer, Product, Order Status và Delivery Outcome. Các measure cơ bản gồm Merchandise Value, Total Freight, Item Count và Order Count. Script tính toán gồm Average Order Value, Average Item Price, Items per Order, Freight Ratio, Average Freight per Order, Delivered Orders, Late Orders, On Time Orders, On Time Delivery Rate, Late Delivery Rate và Cancellation Rate.

| Kiểm tra trên Cube Browser | Kết quả quan sát |
|---|---:|
| Late Orders | 6.534 |
| On Time Orders | 89.936 |
| On Time Delivery Rate | khoảng 93,23% |
| Late Delivery Rate | khoảng 6,77% |
| Delivered Orders | 96.478 |
| Cancellation Rate | khoảng 0,467% |
| Average Order Value trên phạm vi đang duyệt | khoảng 137,75 BRL |
| Average Item Price trên phạm vi đang duyệt | khoảng 120,65 BRL |
| Items per Order trên phạm vi đang duyệt | khoảng 1,142 |
| Freight Ratio trên phạm vi đang duyệt | khoảng 16,57% |
| Average Freight per Order trên phạm vi đang duyệt | khoảng 22,82 BRL |

Các tỷ lệ trong Cube Browser có thể hiện dưới dạng số thập phân, ví dụ 0,9323 tương ứng 93,23%. Những giá trị trung bình/tỷ lệ ở bảng trên là kết quả trên phạm vi Browser trong ảnh, **không tự suy ra là KPI của riêng các đơn delivered**. Việc Phong rà soát, ghi lại Manual Analysis cho đủ 10 BQ và xác nhận bàn giao vẫn chờ nghiệm thu theo phân công.

![Thiết kế Data Source View của cube Olist Sales](docs/images/ssas_data_source_view.png)

*Hình 2. Cube Olist Sales với hai measure group và sáu chiều trong Data Source View.*

### 1.3. MDX và Excel kết nối Cube

Việt đã tạo 10 truy vấn MDX trên **toàn bộ dữ liệu**, không cố định giai đoạn 07–12/2017. Các truy vấn đã được lưu riêng theo chủ đề trong `mdx_queries/`. Một số truy vấn đã chạy và trả kết quả trong SSMS, gồm doanh số/đơn theo tháng, doanh số theo danh mục và theo bang người bán. Chưa có bảng đối chiếu chứng minh toàn bộ 10 truy vấn tương ứng một-một với BQ01–BQ10 ở mục 6.

Việt đã thử kết nối Excel tới Analysis Services, dựng PivotTable/PivotChart để xem các measure trong cube. **Workbook thử nghiệm này chưa được lưu**, nên không có file Excel OLAP để bàn giao hoặc tái mở. Biểu đồ trong ảnh còn lọc 07–12/2017, chỉ minh chứng thao tác thử. Đầu ra `olist_pivot.xlsx` lập trực tiếp từ `olist.xlsx` vẫn do Phong chủ trì và chưa được xác nhận hoàn thành.

### 1.4. Decision Tree — Việt

`data_mining/decision_tree/` giữ các phiên bản `v01`, `v02`, `v03` để so sánh. Từ 112.650 dòng mặt hàng, dữ liệu được tổng hợp về 98.666 đơn; 96.470 đơn delivered đủ hai ngày có thể gán nhãn, trong đó 6.534 đơn giao trễ. Bài toán gồm dự đoán **hai lớp** (đúng hạn/trễ) và **bốn lớp** (đúng hạn, trễ 1–3 ngày, 4–7 ngày, từ 8 ngày). Feature chỉ dùng thông tin có thể biết tại thời điểm dự đoán, không lấy ngày giao thực tế hay nhãn kết quả làm đầu vào.

V03 chọn cấu hình bằng validation theo thời gian rồi đánh giá trên 18.603 đơn mua từ 01/06 đến 29/08/2018, trong đó có 672 đơn trễ. Vì cùng tập đánh giá đã được xem khi phát triển v01/v02, đây là **so sánh hồi cứu**, không phải kiểm thử độc lập trên dữ liệu hoàn toàn mới.

| Bài toán hai lớp | Macro F1 | Precision trễ | Recall trễ | Cảnh báo đúng | Cảnh báo sai |
|---|---:|---:|---:|---:|---:|
| Dummy | 0,4908 | 0% | 0% | 0 | 0 |
| V01, gộp nhãn trễ | 0,5074 | 4,97% | 5,65% | 38 | 727 |
| V02 | 0,4686 | 1,95% | 7,59% | 51 | 2.561 |
| **V03** | **0,5288** | **11,01%** | **6,99%** | **47** | **380** |

V03 hai lớp dùng 28 feature và cây `max_depth=4`. Trên tập hồi cứu, 47/427 cảnh báo là đúng; mô hình bỏ sót 625/672 đơn trễ. Accuracy của V03 là 94,60%, thấp hơn Dummy luôn đoán đúng hạn (96,39%); vì vậy không dùng Accuracy làm bằng chứng mô hình phát hiện trễ tốt. Chỉ đề xuất V03 hai lớp như thử nghiệm **xếp ưu tiên kiểm tra thủ công**, chưa triển khai tự động.

| Bài toán bốn lớp | Macro F1 | Recall trễ nặng | Cảnh báo trễ sai |
|---|---:|---:|---:|
| Dummy | 0,2454 | 0% | 0 |
| V01 | 0,2496 | 3,13% | 727 |
| V02 | 0,2041 | 41,88% | 6.016 |
| V03 | 0,2097 | 1,25% | 5.796 |

V03 bốn lớp chỉ nhận đúng 2/160 đơn trễ nặng, nên chưa chọn để sử dụng. Thiếu biến logistics trực tiếp, tỷ lệ trễ thay đổi theo thời gian và tập đánh giá chưa độc lập là các giới hạn chính. Tài liệu và bảng metric chi tiết ở `data_mining/decision_tree/v03/README.md` và `data_mining/decision_tree/v03/results/` theo báo cáo thử nghiệm của Việt.

## 2. Thành viên và phạm vi bàn giao

| Thành viên | Chủ trì | Tiến độ cần xác nhận |
|---|---|---|
| Đinh Hoàng Việt | Data Preparation, Data Warehouse, SSIS, Power BI, Decision Tree | Hoàn thiện Power BI, minh chứng và báo cáo phần mình |
| Đặng Như Phong | Excel PivotTable trực tiếp từ dữ liệu, SSAS/OLAP, MDX, K-means | Rà soát phần SSAS/MDX đã cùng triển khai; hoàn thiện Pivot Excel, K-means và báo cáo phần mình |
| Cả hai | Chốt 10 BQ, định nghĩa KPI, đối chiếu kết quả, báo cáo và demo | Thống nhất đầu ra cuối cùng |

Việt đã trực tiếp thực hiện một số thao tác SSAS, MDX và thử Excel nối Cube (không lưu workbook). Việc đó được ghi nhận là tiến độ chung, **không tự chuyển nhiệm vụ chủ trì của Phong** hoặc đánh dấu phần của Phong hoàn thành khi chưa có xác nhận. Xem `TASK_DECOMPOSITION.md` để biết mã nhiệm vụ và điều kiện nghiệm thu.

## 3. Dataset và phạm vi

Nguồn: [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Đồ án sử dụng **toàn bộ lịch sử ngày đặt hàng 04/09/2016–17/10/2018**; ngày giao thực tế có thể nằm ngoài khoảng này. Từ 9 CSV gốc, nguồn BI tổng hợp 6 bảng: Orders, Order Items, Customers, Products, Sellers và Product Category Name Translation. Không join Payments, Reviews hay Geolocation vào FactSales hiện tại vì có thể làm nhân bản giao dịch khi sai grain.

| Mốc đối chiếu trên nguồn tổng hợp | Giá trị |
|---|---:|
| Đơn trong Orders gốc | 99.441 |
| Đơn có Order Item | 98.666 |
| Dòng mặt hàng trong CSV tổng hợp | 112.650 |
| Cột của CSV/XLSX tổng hợp | 18 |
| Đơn delivered / dòng delivered | 96.478 / 110.197 |
| Giá trị hàng delivered | 13.221.498,11 BRL |
| Phí vận chuyển delivered | 2.198.275,64 BRL |
| Đơn delivered đủ ngày / đơn giao trễ | 96.470 / 6.534 |
| Tỷ lệ trễ trên đơn delivered đủ ngày | 6,77% |

775 đơn không có Order Item không nằm trong FactSales. Có 1.603 dòng thiếu danh mục gốc, 1.627 dòng thiếu bản dịch và 2.454 dòng thiếu ngày giao thực tế trong nguồn tổng hợp. **Dòng mặt hàng không phải số đơn**; khi đếm đơn phải dùng distinct `order_id`.

## 4. Kiến trúc và công nghệ

```mermaid
flowchart TD
    A[9 CSV gốc] --> B[Notebook hợp nhất và kiểm tra]
    B --> C[Excel chuẩn hóa và xuất CSV]
    C --> D[SSIS nạp Star Schema]
    D --> E[SSAS Cube]
    E --> F[Browser và MDX]
    E --> G[Excel nối Cube: đã thử, chưa lưu]
    C --> H[Excel Pivot từ XLSX]
    C --> I[Decision Tree và K-means]
    D --> J[Power BI]
```

| Công đoạn | Công nghệ |
|---|---|
| Hợp nhất, kiểm tra nguồn | Python, pandas, NumPy, Jupyter Notebook, openpyxl |
| Chuẩn hóa, Pivot | Microsoft Excel |
| Data Warehouse, ETL | SQL Server, SSMS, SSIS, Visual Studio |
| OLAP | SSAS Multidimensional, MDX |
| Báo cáo | Power BI, Excel PivotTable/PivotChart |
| Data Mining | Python, scikit-learn, Decision Tree; K-means do Phong phụ trách |
| Phiên bản | Git, GitHub, VS Code |

## 5. Star Schema và quy trình nạp

**Grain:** một dòng FactSales ứng với một mặt hàng trong một đơn; Primary Key `(order_id, order_item_id)`.

| Bảng | Khóa tự nhiên | Nội dung chính |
|---|---|---|
| FactSales | `order_id` + `order_item_id` | 5 Foreign Key, `price`, `freight_value`, ngày giao, `delay_days`, `delivery_outcome` |
| DimCustomer | `customer_id` | `customer_unique_id`, city, state |
| DimProduct | `product_id` | danh mục gốc và bản dịch tiếng Anh |
| DimSeller | `seller_id` | seller city/state |
| DimDate | `order_date` | year, month, year_month |
| DimOrderStatus | `order_status` | trạng thái đơn |

`order_date` là ngày lịch từ thời điểm mua. `delay_days` và `delivery_outcome` đã chuẩn bị trước SSIS. Ảnh SSMS xác nhận Data Warehouse có **5 bảng Dimension vật lý và 1 FactSales**. Ảnh Data Source View của SSAS cho thấy cube có thêm chiều `DimDeliveryOutcome` nối với FactSales; chiều này không xuất hiện trong danh sách bảng vật lý của `Olist_DW_Course`. Cube có hai measure group để xử lý các kiểu measure khác nhau, không phải hai Fact Table vật lý.

Ràng buộc triển khai: một CSV nguồn SSIS; nạp Dimension trước Fact; dùng Natural Key, không tự tạo Surrogate Key; Data Flow sử dụng Flat File Source, Multicast, Sort và OLE DB Destination, không dùng Derived Column. Việc dùng Python hợp nhất CSV trước Excel và cách minh chứng thao tác Excel vẫn cần xác nhận theo yêu cầu giảng viên.

### Tái tạo Data Warehouse

1. Chuẩn bị `data/processed/olist_prepared.csv` và điều chỉnh đường dẫn nguồn trên máy chạy.
2. Chạy lần lượt `sql/01_create_database.sql`, `sql/02_create_dimensions.sql`, `sql/03_create_fact.sql`.
3. Mở project `ssis/Olist_ETL/`, cấu hình kết nối SQL Server; chạy `01_Load_Dimensions.dtsx` rồi `02_Load_Facts.dtsx`.
4. Chạy `sql/04_validate_data_warehouse.sql` và so sánh với bảng kết quả ở mục 1. Chỉ phân tích bằng `sql/05_business_questions.sql` sau khi validation đạt.
5. Backup `backup/Olist_DW_Course.bak` được chia sẻ riêng ngoài Git. Việc Phong restore và xác nhận trên môi trường độc lập chưa được ghi nhận hoàn tất.

Để tái tạo OLAP, mở project `ssas/Olist_OLAP/`, kiểm tra Data Source trỏ đúng `Olist_DW_Course`, cấu hình server triển khai theo máy chạy, rồi deploy/process cube `Olist Sales`. Chạy lại Browser và các file MDX sau khi process. Server `localhost` là cấu hình trên máy Việt, không mặc định dùng được trên máy khác.

## 6. Mười Business Questions đã lên kế hoạch

| ID | Câu hỏi | KPI / chiều phân tích |
|---|---|---|
| BQ01 | Tổng giá trị hàng, số đơn và số mặt hàng delivered? | SUM(price), distinct order_id, Item Count |
| BQ02 | Giá trị hàng và số đơn thay đổi theo tháng thế nào? | Year-Month, SUM(price), distinct order_id |
| BQ03 | Top 10 danh mục theo giá trị hàng? | Category, SUM(price) |
| BQ04 | Bang khách hàng nào mua nhiều nhất theo giá trị? | Customer State, SUM(price) |
| BQ05 | Top 10 người bán theo giá trị hàng? | Seller, SUM(price) |
| BQ06 | Danh mục nào có nhiều mặt hàng delivered nhất? | Category, Item Count |
| BQ07 | Giá trị hàng trung bình mỗi đơn theo bang khách hàng? | SUM(price) / distinct order_id |
| BQ08 | Phí vận chuyển theo bang khách hàng? | Customer State, SUM(freight_value) |
| BQ09 | Tỷ lệ giao trễ theo tháng đặt hàng? | Distinct đơn Late / distinct đơn delivered đủ ngày |
| BQ10 | Bang khách hàng nào có tỷ lệ giao trễ cao nhất? | Customer State, cùng mẫu số hợp lệ |

**Quy tắc chung:** BQ01–08 chỉ tính đơn `delivered`; `price` là giá trị hàng hóa bằng BRL, không phải doanh thu ròng của Olist. BQ09–10 chỉ xét delivered đủ ngày giao thực tế và dự kiến. Trễ khi ngày lịch thực tế sau ngày lịch dự kiến; cùng ngày là đúng hạn. Không cộng tỷ lệ hoặc AOV giữa các nhóm. Excel Pivot cần Data Model nếu dùng Distinct Count.

**Chưa khớp đầu ra:** danh sách 10 file MDX hiện đã viết theo các chủ đề như monthly sales, category sales, seller state, delivery rates, cancellation, freight, seller cities và order status; không tương ứng đầy đủ với 10 BQ ở bảng trên. Một số truy vấn MDX cũng chưa lọc `delivered` như quy tắc BQ01–08. Việt và Phong cần thống nhất danh sách 10 BQ cuối cùng, điều chỉnh/đối chiếu MDX, Excel và Power BI theo **cùng grain, filter và mẫu số** trước khi báo cáo “đã hoàn thành 10/10 BQ”.

## 7. Cấu trúc thư mục liên quan

```text
Olist_DecisionSupport/
├── data/
│   ├── raw/
│   └── processed/
│       ├── olist.xlsx
│       ├── olist_consolidated.csv
│       ├── olist_consolidated.xlsx
│       └── olist_prepared.csv
├── notebook/                    # kiểm tra, hợp nhất, chuẩn hóa và xuất dữ liệu
├── sql/                         # schema, validation và SQL phân tích
├── ssis/Olist_ETL/              # project và hai package SSIS
├── ssas/Olist_OLAP/             # project SSAS Multidimensional
├── mdx_queries/                 # truy vấn MDX theo chủ đề
├── data_mining/decision_tree/   # v01, v02, v03 và kết quả
├── powerbi/                     # sản phẩm Power BI khi hoàn thiện
├── reports/                     # báo cáo, minh chứng khi hoàn thiện
├── backup/                      # file .bak chia sẻ ngoài Git
├── README.md
└── TASK_DECOMPOSITION.md
```

Đây là cấu trúc tham chiếu theo các thư mục đã thấy và đầu ra dự kiến; không mặc định rằng mọi thư mục đều đã có sản phẩm hoàn thành. `olist.xlsx` là workbook Data Preparation; cần kiểm tra sheet/cột trước khi dùng làm nguồn Pivot cuối. Phần Excel Pivot trực tiếp từ XLSX do Phong chủ trì, lưu sản phẩm riêng `olist_pivot.xlsx`.

## 8. Việc còn lại và nghiệm thu

- [x] Chuẩn bị dữ liệu, xây dựng SQL Data Warehouse, chạy SSIS, validation và backup.
- [x] Triển khai, process và kiểm tra một số measure của cube `Olist Sales` trên máy Việt.
- [x] Thử nghiệm Decision Tree v01–v03; có so sánh hai lớp/bốn lớp và ghi giới hạn đánh giá hồi cứu.
- [ ] Phong xác nhận restore, rà soát cube và hoàn thiện minh chứng SSAS Manual Analysis cho đủ 10 BQ.
- [ ] Hai người chốt một bộ 10 BQ; kiểm tra từng file MDX và đối chiếu SQL, Cube, Excel, Power BI trên cùng bộ lọc.
- [ ] Phong hoàn thiện PivotTable trực tiếp từ `olist.xlsx` và K-means RFM, có kết quả thật.
- [ ] Việt hoàn thiện Power BI, ERD, hình minh chứng, hướng dẫn bàn giao DW và báo cáo phần mình.
- [ ] Hoàn thiện báo cáo chung tối đa 100 trang, slide, demo và danh sách file nộp.

Không commit `.venv`, `bin`, `obj`, `.vs`, cache, log, mật khẩu hoặc backup lớn. Xem thay đổi với `git status` và `git diff` trước khi stage; giữ các notebook/kết quả nhỏ cần cho việc tái lập thí nghiệm. Kiểm tra `.gitignore` vì file đã được Git theo dõi sẽ không tự biến mất khỏi danh sách thay đổi khi thêm quy tắc ignore.
