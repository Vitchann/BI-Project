# Phân tích bán hàng và giao hàng trên Power BI

[Báo cáo Power BI](../powerbi/Olist_Dashboard_Final.pbix) kết nối trực tiếp với Cube Olist Sales trong Olist_OLAP. Cả ba trang chỉ xét đơn delivered. Người xem có thể chọn năm đặt hàng và bang của khách hàng trên từng trang. Giá trị hàng hóa tính bằng BRL và tách riêng phí vận chuyển. Order Count đếm mã đơn duy nhất, còn Item Count đếm dòng mặt hàng.

## Tổng quan bán hàng · BQ01, BQ02, BQ04, BQ07

[Trang Sales Overview](screenshots/10_powerbi/10_Sales_Overview.png) ghi nhận doanh thu khoảng 13,22 triệu BRL từ 96.478 đơn, với giá trị trung bình 137,04 BRL mỗi đơn. SP dẫn đầu về doanh thu, còn PB đứng đầu về giá trị trung bình mỗi đơn. Hai thứ hạng trả lời hai câu hỏi khác nhau về quy mô thị trường và mức chi tiêu mỗi lần mua.

[Khi chọn năm 2018 và bang SP](screenshots/10_powerbi/13_Slicer_Interaction.png), báo cáo hiển thị 23.335 đơn, khoảng 2,92 triệu BRL và trung bình 125,11 BRL mỗi đơn. Dữ liệu năm 2018 trên biểu đồ chỉ kéo dài đến tháng 8, nên cần so sánh cùng kỳ khi đánh giá tăng trưởng.

## Sản phẩm và người bán · BQ03, BQ05, BQ06

[Trang Product & Seller](screenshots/10_powerbi/11_Product_Seller.png) xếp hạng 10 danh mục và 10 người bán theo doanh thu. [Bộ lọc Top N](screenshots/10_powerbi/09_Top10_Filter.png) sử dụng Merchandise Value. Danh mục health_beauty dẫn đầu doanh thu, trong khi bed_bath_table đứng đầu về số dòng mặt hàng. Biểu đồ số dòng hàng giữ cả nhóm Unknown để tránh bỏ sót các sản phẩm chưa phân loại.

## Hiệu quả giao hàng · BQ08, BQ09, BQ10

[Trang Logistics Performance](screenshots/10_powerbi/12_Logistics.png) cho thấy SP có tổng phí vận chuyển cao nhất. Tỷ lệ giao trễ toàn bộ là 6,77%. Mẫu số chỉ gồm các đơn xác định được trạng thái trễ hoặc đúng hạn. Biểu đồ tháng nhóm theo tháng đặt hàng.

[Chi tiết bang AL](screenshots/10_powerbi/14_Delivery_Validation.png) ghi nhận 85 đơn trễ và 312 đơn đúng hạn. Tỷ lệ 85 / 397 = 21,41% cao hơn mức chung 14,64 điểm phần trăm. Nên xem xét cả số đơn trễ và tỷ lệ khi ưu tiên khu vực cần cải thiện.

## Kết quả đối chiếu

[Bảng so sánh](../excel/BQ_Comparison.xlsx) và [ảnh tổng hợp](screenshots/10_powerbi/15_BQ_Comparison.png) ghi nhận 426/426 giá trị khớp giữa Excel Pivot, SQL Server, SSAS, MDX và Power BI cho 10 câu hỏi. Tiền được so đến 0,01 BRL, tỷ lệ đến 0,01 điểm phần trăm và số đếm so chính xác.

Các [CSV xuất từ Power BI](../powerbi/exports/) cung cấp số liệu cho cột K. BQ02, BQ03, BQ05 và BQ07 dùng bản xuất có phần lẻ. BQ04 và BQ08 dùng doanh thu và phí vận chuyển theo bang từ BQ07. BQ01 cộng doanh thu và số đơn theo tháng từ BQ02 và số dòng hàng theo danh mục từ BQ06. Mỗi đơn thuộc duy nhất một tháng đặt hàng.

Doanh thu cộng theo tháng và theo bang cùng đạt 13.221.498,11 BRL từ 96.478 đơn. Tổng số dòng hàng là 110.197 và tổng phí vận chuyển là 2.198.275,64 BRL. BQ09 và BQ10 đều có 6.534 đơn trễ trong 96.470 đơn đủ dữ liệu. Tám đơn thiếu thông tin ngày không tham gia mẫu số. Khi một nhóm trễ hoặc đúng hạn trống, nhóm đó được tính bằng 0 sau khi kiểm tra với tỷ lệ xuất từ Power BI.
