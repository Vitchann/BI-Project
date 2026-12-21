# Excel • Đối chiếu 10 PivotTable của Phong

Mở [BQ_Comparison.xlsx](BQ_Comparison.xlsx) và chọn trang BQ01–BQ10 tương ứng để đối chiếu kết quả giữa các công cụ.

## 1. Kiểm tra dữ liệu và lưu minh chứng

Giữ nguyên [olist_pivot.xlsx](olist_pivot.xlsx) đã có 10 PivotTable. Dùng một bản sao tạm của `data/processed/olist.xlsx` để kiểm tra dữ liệu. Giữ nguyên SourceData. Trên bản sao tạm của FactSales, chọn toàn bộ bảng và vào **Data → Sort**. Sắp xếp theo order_id, thêm cấp order_item_id. Chọn **Data → Remove Duplicates**, bật tiêu đề và chỉ đánh dấu hai cột trên cùng lúc. Chụp hộp thoại và thông báo kết quả. Đúng dữ liệu sẽ có 112.650 dòng, không có khóa ghép trùng. Chỉ chọn order_id sẽ làm mất mặt hàng của đơn nhiều sản phẩm.

Ở PreparedData, chụp thanh công thức các ô S2, T2, U2. Kiểm tra ngày lịch, dấu của số ngày giao trễ và trường hợp thiếu ngày. Chụp một dòng Late và một dòng Not eligible. Lưu ảnh thật theo từng bước, ví dụ `docs/screenshots/01_excel_validation/02_Sort_Configuration.png`.

## 2. Tạo Data Model trên bản sao mới (chỉ khi cần dựng lại)

1. Trong PreparedData, nếu đã có bảng thì dùng lại bảng đó và thay `Sales` trong các công thức bằng tên bảng thực tế. Chỉ khi vùng A1:U112651 chưa có bảng mới dùng **Ctrl+T**, bật hàng tiêu đề và đặt tên **Sales** ở Table Design.
2. Thêm cột V có tiêu đề `year_month`, nhập `=TEXT([@order_date],"yyyy-mm")`. Kiểm tra công thức được điền hết bảng. Nếu Excel dùng dấu phân cách đối số khác, thay dấu phẩy cho phù hợp.
3. Chọn **Insert → PivotTable → From Table/Range**. Bật **Add this data to the Data Model**, chọn worksheet mới, đặt tên BQ01. Chụp hộp thoại trước khi bấm OK. Cách này dùng một bảng phẳng đã có tên danh mục và bang khách hàng nên không cần nối lại các Dim.
4. Trong Power Pivot, tạo lần lượt các measure dưới đây trên bảng Sales. Mỗi khối gồm tên measure đứng trước `:=` và biểu thức đứng sau. Nếu dùng cửa sổ **New Measure**, nhập tên riêng và bắt đầu ô Formula bằng `=`. Các measure tự giới hạn trạng thái delivered. Giữ bộ lọc delivery_outcome ở All khi tính tỷ lệ.

```dax
Sales BRL := CALCULATE(SUM(Sales[price]), Sales[order_status] = "delivered")
Orders := CALCULATE(DISTINCTCOUNT(Sales[order_id]), Sales[order_status] = "delivered")
Items := CALCULATE(COUNTROWS(Sales), Sales[order_status] = "delivered")
Freight BRL := CALCULATE(SUM(Sales[freight_value]), Sales[order_status] = "delivered")
AOV BRL := DIVIDE([Sales BRL], [Orders])
Eligible Orders := CALCULATE([Orders], FILTER(ALL(Sales[delivery_outcome]), Sales[delivery_outcome] = "Late" || Sales[delivery_outcome] = "On time"))
Late Orders := CALCULATE([Orders], Sales[delivery_outcome] = "Late") + 0
Late Rate := DIVIDE([Late Orders], [Eligible Orders])
```

Đặt tiền tệ BRL với 2 số thập phân, số đếm là số nguyên và Late Rate ở định dạng phần trăm. Với tháng không có đơn trễ nhưng vẫn có đơn đủ điều kiện, tỷ lệ là 0%. Nếu không có mẫu số thì để trống. Không nhân thêm 100 khi đã đặt định dạng phần trăm.

## 3. Bố trí từng PivotTable

Sao chép sheet BQ01 thành BQ02 đến BQ10 để dùng lại Data Model. Xóa trường của câu trước khỏi bố cục rồi kéo các trường sau vào Rows và Values. Dùng **Value Filters → Top 10** theo Sales BRL ở BQ03 và BQ05. Các câu xếp hạng sắp giảm dần theo chỉ tiêu chính.

| Sheet và bảng đối chiếu | Rows | Values | Thứ tự |
|---|---|---|---|
| [BQ01](BQ_Comparison.xlsx) | Trống | Sales BRL, Orders, Items | Tổng |
| [BQ02](BQ_Comparison.xlsx) | year_month | Sales BRL, Orders | Tháng tăng dần |
| [BQ03](BQ_Comparison.xlsx) | product_category_name_english | Sales BRL | Top 10 |
| [BQ04](BQ_Comparison.xlsx) | customer_state | Sales BRL | Sales BRL |
| [BQ05](BQ_Comparison.xlsx) | seller_id | Sales BRL | Top 10 |
| [BQ06](BQ_Comparison.xlsx) | product_category_name_english | Items | Items |
| [BQ07](BQ_Comparison.xlsx) | customer_state | Sales BRL, Orders, AOV BRL | AOV BRL |
| [BQ08](BQ_Comparison.xlsx) | customer_state | Freight BRL | Freight BRL |
| [BQ09](BQ_Comparison.xlsx) | year_month | Late Orders, Eligible Orders, Late Rate | Tháng tăng dần |
| [BQ10](BQ_Comparison.xlsx) | customer_state | Late Orders, Eligible Orders, Late Rate | Late Rate |

Để minh chứng Distinct Count trong giao diện, ở BQ01 tạm lọc order_status = delivered, kéo order_id vào Values, chọn **Value Field Settings → Distinct Count**. Chụp kết quả 96.478, so với Items bằng 110.197. Sau đó bỏ trường đếm tạm. Chụp mỗi sheet cùng PivotTable Fields, bộ lọc và kết quả. Chụp thêm hộp thoại Top 10 và công thức AOV, Late Rate. Không dùng ảnh bảng CSV thay ảnh PivotTable.

## 4. Kiểm tra kết quả

[validation.csv](checks/validation.csv) liệt kê kết quả so với mục 2 của TASK_DECOMPOSITION và các phép so sánh dữ liệu. Nhập tỷ lệ trong Excel dưới dạng phần trăm, chẳng hạn 6,77%. Đối chiếu tổng bằng tỷ số của hai số đếm riêng biệt, không cộng hoặc lấy trung bình tỷ lệ giữa các bang.
