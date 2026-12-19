# Olist • Kết quả đối chiếu 10 câu hỏi kinh doanh

**Đặng Như Phong · P02–P03 · Nguồn dữ liệu** [olist.xlsx](../../data/processed/olist.xlsx)

Phạm vi gồm các đơn có mặt hàng và trạng thái `delivered`. Tháng phân tích được xác định theo ngày đặt. Mỗi dòng FactSales là một mặt hàng trong đơn. Chỉ tiêu giá trị hàng bán dùng tổng price, chưa cộng phí vận chuyển hoặc trừ chi phí. Các kết quả dưới đây do Python tính độc lập để đối chiếu khi thực hiện PivotTable. Trong bảng đối chiếu, chọn trang có tên trùng với mã BQ.

## Kết quả kiểm tra dữ liệu

[85 phép kiểm tra](../../excel/checks/validation.csv) đều đạt. Bảng FactSales có 112.650 dòng tương ứng 98.666 đơn, không trùng cặp order_id và order_item_id. Cả năm Dimension đều có khóa duy nhất, không phát hiện khóa ngoại thiếu đối ứng. Đã đối chiếu dữ liệu ở cấp ngày lịch và tính lại delay_days, delivery_outcome từ ngày giao thực tế và ngày giao dự kiến. Trong 96.478 đơn đã giao, 8 đơn thiếu ngày cần thiết nên chỉ 96.470 đơn được dùng khi tính tỷ lệ giao trễ.

## Bán hàng và vận chuyển

| Câu hỏi | Kết quả | Diễn giải |
|---|---|---|
| [BQ01 · Tổng quan](../../excel/BQ_Comparison.xlsx) | 13.221.498,11 BRL từ 96.478 đơn và 110.197 mặt hàng | Bình quân khoảng 1,14 mặt hàng mỗi đơn. Dùng số dòng thay cho số đơn sẽ làm giảm AOV. |
| [BQ02 · Theo tháng](../../excel/BQ_Comparison.xlsx) | Tháng 11/2017 dẫn đầu với 987.765,37 BRL và 7.289 đơn | Tháng 05/2018 tiến gần mức này với 977.544,69 BRL và 6.749 đơn. Các tháng đầu kỳ có rất ít đơn. |
| [BQ03 · Top 10 danh mục](../../excel/BQ_Comparison.xlsx) | health_beauty đạt 1.233.131,72 BRL, tiếp đến watches_gifts đạt 1.166.176,98 BRL | Hai danh mục dẫn đầu về giá trị. Có thể ưu tiên đánh giá nguồn cung và biên lợi nhuận trước khi mở rộng. |
| [BQ04 · Giá trị theo bang](../../excel/BQ_Comparison.xlsx) | SP dẫn đầu với 5.067.633,16 BRL, khoảng 38,33% tổng giá trị | SP có 40.501 đơn. Quy mô thị trường lớn dù giá trị trung bình mỗi đơn thấp nhất trong các bang quan sát. |
| [BQ05 · Top 10 người bán](../../excel/BQ_Comparison.xlsx) | Seller `4869f7a5dfa277a7dca6462dcf3b52b2` đứng đầu với 226.987,93 BRL | Giá trị bán cao chưa cho biết chất lượng phục vụ. Có thể đối chiếu thêm mức độ giao đúng hạn. |
| [BQ06 · Số mặt hàng](../../excel/BQ_Comparison.xlsx) | bed_bath_table có 10.953 mặt hàng, health_beauty có 9.465 | bed_bath_table đứng thứ ba về giá trị nhưng đứng đầu về số lượng. Nên dùng số lượng khi lập kế hoạch xử lý hàng. |
| [BQ07 · AOV](../../excel/BQ_Comparison.xlsx) | PB dẫn đầu với 217,77 BRL/đơn trên 517 đơn. SP đạt 125,12 BRL/đơn | Khi so sánh giữa các bang, cần xem thêm số đơn để tránh đánh đồng giá trị trung bình với quy mô thị trường. |
| [BQ08 · Phí vận chuyển](../../excel/BQ_Comparison.xlsx) | SP đạt 702.069,99 BRL, RJ đạt 295.750,44 BRL | Tổng phí vận chuyển của SP lớn nhất. Để đánh giá chi phí tương đối, có thể xét thêm phí mỗi đơn hoặc tỷ lệ phí trên giá trị hàng. |

## Đơn giao trễ

Đơn trễ khi ngày giao thực tế muộn hơn ngày dự kiến, bỏ qua giờ. Tử số và mẫu số đều đếm mã đơn duy nhất. Tính trên toàn bộ thời gian, 6.534 / 96.470 đơn giao trễ, tương đương **6,77%**.

- [BQ09 · Thay đổi theo tháng](../../excel/BQ_Comparison.xlsx). Tháng 09/2016 có tỷ lệ 100% với đúng một đơn. Khi xem các tháng từ đầu 2017, tỷ lệ tăng từ 5,70% tháng 01/2018 lên 14,13% tháng 02 và 18,96% tháng 03 (1.328/7.003). Tháng 04 giảm còn 4,50%. Nên kiểm tra công suất xử lý và thời gian dự kiến trong giai đoạn này trước khi kết luận nguyên nhân.
- [BQ10 · Khác biệt giữa các bang](../../excel/BQ_Comparison.xlsx). AL có tỷ lệ cao nhất với 85/397 đơn (21,41%), tiếp đến MA với 125/717 đơn (17,43%). SP chỉ có 4,49% đơn trễ nhưng số đơn bị ảnh hưởng lên đến 1.820. Nếu mục tiêu là giảm tỷ lệ tại điểm yếu, ưu tiên tìm hiểu AL. Nếu mục tiêu là giảm tổng số đơn trễ, cần xem xét cả SP và RJ.

## Hoàn thiện minh chứng

Thực hiện [hướng dẫn PivotTable và DAX](../../excel/README.md), rồi chèn ảnh Excel thật theo từng câu. Ghi lại chênh lệch nếu có, kiểm tra lần lượt trạng thái đơn, kỳ đặt hàng, đơn vị đếm và điều kiện đủ hai ngày.
