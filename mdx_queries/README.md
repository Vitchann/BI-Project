# P09 • Kết quả MDX trên Olist Sales

Trong SSMS, kết nối Analysis Services, chọn Olist_OLAP và chạy từng tệp MDX. Cả 10 câu lọc trạng thái delivered. Giá trị hàng tính bằng BRL và không gồm phí vận chuyển. Đơn trễ có ngày giao thực tế sau ngày dự kiến. Trong 96.478 đơn đã giao, 96.470 đơn đủ dữ liệu ngày để tính tỷ lệ. Có 6.534 đơn trễ (6,77%).

Đối chiếu với [SQL](../sql/05_business_questions.sql), [PivotTable](../excel/olist_pivot.xlsx) và [bảng tham chiếu](../excel/BQ_Comparison.xlsx). So tiền đến 0,01 BRL, tỷ lệ đến 0,01 điểm phần trăm và số đếm chính xác. Một số ảnh SSMS hiển thị tiền làm tròn hoặc chỉ hiện phần đầu bảng. Dùng truy vấn để xem đầy đủ.

| Truy vấn | Chỉ tiêu | Cách tính | Kết quả | Ảnh |
|---|---|---|---|---|
| [BQ01](BQ01.mdx) | Tổng giá trị hàng, số đơn và số mặt hàng|Cộng giá bán, đếm mã đơn duy nhất và đếm dòng mặt hàng.|13.221.498,11 BRL, 96.478 đơn, 110.197 mặt hàng. | [Xem](../docs/phong/screenshots/08_mdx/BQ01.png) |
| [BQ02](BQ02.mdx) | Doanh số theo tháng|Nhóm theo tháng đặt hàng, tính tổng giá bán và số đơn duy nhất.|23 tháng có giao dịch. Tháng 8/2018 đạt 838.576,64 BRL từ 6.351 đơn. | [Xem](../docs/phong/screenshots/08_mdx/BQ02.png) |
| [BQ03](BQ03.mdx) | Top 10 danh mục|Xếp theo tổng giá bán của từng danh mục tiếng Anh.|health_beauty dẫn đầu với 1.233.131,72 BRL. | [Xem](../docs/phong/screenshots/08_mdx/BQ03.png) |
| [BQ04](BQ04.mdx) | Doanh số theo bang|Cộng giá bán theo bang của khách hàng.|SP đứng đầu 27 bang với 5.067.633,16 BRL. | [Xem](../docs/phong/screenshots/08_mdx/BQ04.png) |
| [BQ05](BQ05.mdx) | Top 10 người bán|Nhóm theo Seller Id rồi lấy 10 tổng giá bán cao nhất.|Người bán 4869f7a5dfa277a7dca6462dcf3b52b2 dẫn đầu với 226.987,93 BRL. | [Xem](../docs/phong/screenshots/08_mdx/BQ05.png) |
| [BQ06](BQ06.mdx) | Số mặt hàng theo danh mục|Đếm dòng hàng, giữ cả nhóm Unknown.|72 danh mục, 110.197 mặt hàng. bed_bath_table đứng đầu với 10.953 mặt hàng. | [Xem](../docs/phong/screenshots/08_mdx/BQ06.png) |
| [BQ07](BQ07.mdx) | Giá trị đơn trung bình|Chia tổng giá bán cho số đơn duy nhất trong từng bang.|PB dẫn đầu với 112.586,82 BRL chia cho 517 đơn, đạt 217,77 BRL/đơn. | [Xem](../docs/phong/screenshots/08_mdx/BQ07.png) |
| [BQ08](BQ08.mdx) | Phí vận chuyển|Cộng freight_value theo bang khách hàng.|SP cao nhất với 702.069,99 BRL. Tổng phí là 2.198.275,64 BRL. | [Xem](../docs/phong/screenshots/08_mdx/BQ08.png) |
| [BQ09](BQ09.mdx) | Tỷ lệ trễ theo tháng|Chia số đơn trễ cho tổng số đơn trễ và đúng hạn theo tháng đặt hàng. Loại tháng có mẫu số bằng 0.|Tháng 12/2016 có 0/1 đơn trễ (0,00%). Tháng 3/2018 có 1.328/7.003 đơn trễ (18,96%). | [Xem](../docs/phong/screenshots/08_mdx/BQ09.png) |
| [BQ10](BQ10.mdx) | Tỷ lệ trễ theo bang|Tính tỷ lệ như BQ09 theo bang khách hàng và xếp giảm dần theo tỷ lệ.|AL dẫn đầu với 85/397 đơn (21,41%), tiếp theo là MA (17,43%) và SE (15,22%). | [Xem](../docs/phong/screenshots/08_mdx/BQ10.png) |
