# P10 • Khôi phục Olist Sales và kết nối Power BI

Việt cần nhận riêng tệp `Olist_OLAP.abf` (24.580.096 byte) vì Git bỏ qua thư mục `backup/`. Nếu bản sao có mã hóa, nhận mật khẩu qua kênh riêng. Không ghi mật khẩu vào dự án.

## Khôi phục trên máy Việt

1. Dùng SSMS kết nối **Analysis Services** ở chế độ Multidimensional. Bản gốc dùng SSAS 2022. Dùng `localhost` cho instance mặc định trên máy này hoặc tên instance thực tế.
2. Chép tệp .abf vào thư mục Backup của SSAS trên máy đích hoặc vị trí tài khoản dịch vụ đọc được. Tệp .bak dành cho Database Engine.
3. Nhấp phải **Databases → Restore**, chọn tệp .abf và nhập mật khẩu nếu cần. Dùng tên `Olist_OLAP` nếu còn trống. Nếu đã tồn tại, đặt tên mới như `Olist_OLAP_Phong` và giữ tùy chọn ghi đè tắt.
4. Mở database vừa khôi phục, kiểm tra **Cubes → Olist Sales**. Chạy thử BQ01 trước khi xử lý lại dữ liệu.

## Đối chiếu BQ01

Trong SSMS chọn database vừa khôi phục, mở **New Query → MDX** và chạy [BQ01](../../mdx_queries/BQ01.mdx). Với trạng thái `delivered`, kết quả cần có 96.478 đơn, 110.197 mặt hàng và 13.221.498,11 BRL. SSMS có thể hiển thị doanh số làm tròn đến đơn vị.

Trong Power BI Desktop chọn **Get Data → SQL Server Analysis Services database**, nhập máy chủ SSAS rồi chọn **Connect live**. Chọn database vừa khôi phục và Cube `Olist Sales`. Tạo bảng gồm Merchandise Value, Order Count và Item Count. Lọc Dim Order Status → Order Status bằng delivered và so với BQ01.

Gửi lại Phong ảnh kết quả cùng tên database đã dùng để xác nhận kết nối. Khi kết nối từ máy khác, thay localhost bằng tên máy chủ mà máy đó truy cập được.

## Khi cần cập nhật dữ liệu

Mở [dự án SSAS](../../ssas/Olist_OLAP/Olist_OLAP.slnx). Kiểm tra DS_Olist_DW trỏ đúng kho SQL Server `Olist_DW_Course`, tài khoản dịch vụ SSAS có quyền đọc và đích Deployment đúng với database đã chọn. Chỉ Process Full khi nguồn đã sẵn sàng. Xem [10 truy vấn và kết quả tham chiếu](../../mdx_queries/README.md).
