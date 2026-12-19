# Phân cụm khách hàng Olist bằng K-means RFM

**Đặng Như Phong · Data Mining · P04**

Trong 93.358 khách có đơn đã giao, 90.557 khách chỉ đặt một đơn. K-means tách rõ nhóm mua một lần và nhóm mua lại. Để lựa chọn khách cho thử nghiệm khuyến khích mua lần hai, nhóm nghiên cứu xem thêm phương án bốn cụm. Một nhóm 32.388 khách mua một lần đóng góp tới 61,50% giá trị hàng hóa của toàn bộ mẫu.

## 1. Dữ liệu và đơn vị phân tích

Dữ liệu lấy từ sheet PreparedData trong [olist.xlsx](../../data/processed/olist.xlsx). Sau khi lọc trạng thái delivered, 110.197 dòng mặt hàng được tổng hợp thành 96.478 đơn. Mỗi đơn chỉ gắn với một khách và một ngày đặt. Tổng giá trị hàng hóa là **13.221.498,11 BRL**, khớp với [BQ01](../../excel/BQ_Comparison.xlsx). Mỗi khách được định danh bằng customer_unique_id để nối được các lần mua khác nhau.

| Biến | Cách tính cho một khách | Trung vị | Khoảng quan sát |
|---|---|---:|---:|
| Recency | Số ngày từ lần đặt cuối tới 30/08/2018, một ngày sau mốc mua cuối của tập đã giao | 219 ngày | 1–714 |
| Frequency | Số order_id khác nhau | 1 đơn | 1–15 |
| Monetary | Tổng price của các mặt hàng, không bao gồm phí vận chuyển | 89,73 BRL | 0,85–13.440 BRL |

![Phân phối RFM](../../data_mining/kmeans/figures/01_rfm.png)

*Hình 1. Các khách có rất nhiều đơn hoặc tổng tiền lớn chiếm phần nhỏ trong mẫu. Biểu đồ giữa dùng thang log cho số khách, biểu đồ bên phải dùng thang log cho giá trị hàng hóa.*

## 2. Xử lý dữ liệu và lựa chọn số cụm

Giữ toàn bộ khách hàng, áp dụng log(1 + x) với Frequency và Monetary để giảm tác động của đuôi phải, sau đó chuẩn hóa cả ba biến bằng StandardScaler. K-means sử dụng khoảng cách Euclid, thuật toán Lloyd, 20 lần khởi tạo cho mỗi K và seed chính bằng 42.

Huấn luyện trên toàn bộ 93.358 khách. Để ước tính Silhouette, chọn ba mẫu ngẫu nhiên, mỗi mẫu 4.000 khách không lặp trong mẫu. Dùng lại cùng ba mẫu với mọi phương án. K = 1 chỉ dùng làm mốc cho Elbow.

![Đối chiếu Elbow và Silhouette](../../data_mining/kmeans/figures/02_model_selection.png)

*Hình 2. Điểm màu cam đánh dấu mô hình chính. Thanh sai số biểu diễn một độ lệch chuẩn giữa ba mẫu.*

Theo [bảng so sánh K](../../data_mining/kmeans/outputs/k_selection.csv), K = 2 có Silhouette trung bình cao nhất trong dải 2–8, đạt **0,7092 ± 0,0026**. Đổi seed từ 42 sang 7 và 123 cho chỉ số Adjusted Rand Index (ARI) lần lượt bằng 1 và 1. Cả hai lần đều cho cùng phép chia khách hàng. Khi tăng K từ 3 lên 4, tổng bình phương khoảng cách trong cụm giảm 31,56%. Từ 4 lên 5 chỉ còn giảm 18,02%. Vì vậy, K = 4 được xem xét thêm như một phương án phân tích chi tiết.

## 3. Đặc điểm hai cụm chính

| Chỉ tiêu | C1 · Mua một lần | C2 · Mua lại |
|---|---:|---:|
| Khách hàng | 90.557 | 2.801 |
| Tỷ trọng khách | 97,00% | 3,00% |
| Số đơn | 90.557 | 5.921 |
| Recency trung vị | 220 ngày | 200 ngày |
| Frequency trung bình | 1,00 | 2,11 |
| Monetary trung vị | 86,96 BRL | 182,10 BRL |
| Tổng giá trị hàng | 12.493.089,36 BRL | 728.408,75 BRL |
| Tỷ trọng giá trị hàng | 94,49% | 5,51% |

![So sánh tỷ trọng và đặc điểm chuẩn hóa của các cụm](../../data_mining/kmeans/figures/03_profiles.png)

*Hình 3. Khác biệt lớn nhất nằm ở Frequency. Ô màu xanh đậm của C2 có giá trị trung bình chuẩn hóa +5,50.*

Kết quả đối chiếu với quy tắc Frequency ≥ 2 cho ARI = 1. Hai cụm trùng hoàn toàn với nhóm mua một lần và mua lại. Nếu chỉ cần nhận diện khách đã quay lại, nhóm vận hành có thể dùng trực tiếp số đơn. Khách C2 có tổng giá trị mua trung vị cao hơn một phần vì họ đã mua nhiều lần. Điều này chưa cho biết giá trị mỗi đơn của họ cao hơn.

![Khách hàng theo Recency và Monetary](../../data_mining/kmeans/figures/04_segments.png)

*Hình 4. Minh họa tối đa 1.300 khách mỗi cụm. Hai nhóm chồng lấn trên mặt phẳng Recency–Monetary. Số điểm hiển thị không thể hiện quy mô thực của từng cụm.*

## 4. Phương án bốn cụm và đề xuất thử nghiệm

Silhouette trung bình của K = 4 là 0,3706. Ranh giới giữa các nhóm kém rõ hơn K = 2. [Bảng phân tích bổ sung](../../data_mining/kmeans/outputs/alternative_k4.csv) cho thấy S4 trùng với C2, còn S1–S3 chia nhỏ C1. Các giá trị R và M dưới đây là trung vị của mỗi nhóm, không phải ngưỡng phân loại.

| Nhóm | Khách | R (ngày) | M (BRL) | Tỷ trọng giá trị hàng | Hành động đề xuất |
|---|---:|---:|---:|---:|---|
| S1 | 31.029 | 156 | 43,75 | 10,42% | Thử gợi ý sản phẩm bổ sung có giá thấp. |
| S2 | 27.140 | 420 | 82,00 | 22,57% | Thử chiến dịch thu hút trở lại trên một mẫu nhỏ. |
| S3 | 32.388 | 158 | 159,00 | 61,50% | Ưu tiên thử nghiệm mua lần hai theo danh mục đã mua. |
| S4 | 2.801 | 200 | 182,10 | 5,51% | Thử nhắc mua lại theo chu kỳ phù hợp với mặt hàng. |

S1 và S3 có thời gian từ lần mua cuối gần nhau nhưng giá trị trung vị chênh hơn ba lần. Khi thử nghiệm với S3, chia ngẫu nhiên khách đủ điều kiện thành nhóm nhận gợi ý và nhóm đối chứng. So sánh tỷ lệ có đơn thứ hai trong 60 ngày từ khi phân nhóm. Theo dõi thêm giá trị hàng hóa tăng thêm trên mỗi khách và chi phí ưu đãi. Mốc 60 ngày là đề xuất thiết kế thử nghiệm.

## 5. Hạn chế

Khách đặt hàng gần cuối kỳ có ít cơ hội được ghi nhận lần mua tiếp theo. Dữ liệu chỉ bao quát đơn đã giao trong giai đoạn quan sát. Vì thế chưa thể kết luận khách mua một lần đã rời bỏ nền tảng, cũng chưa thể suy ra lợi nhuận hoặc hiệu quả khuyến mãi từ các cụm. Khi kiểm định đề xuất, cần cùng thời lượng theo dõi và đủ dữ liệu sau thời điểm phân nhóm.

[Notebook đã chạy](../../data_mining/kmeans/kmeans_rfm.ipynb) · [Hướng dẫn tái lập](../../data_mining/kmeans/README.md) · [Bảng tổng hợp cụm](../../data_mining/kmeans/outputs/cluster_profile.csv)
