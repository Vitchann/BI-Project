# Olist — Decision Tree V02 (Đinh Hoàng Việt)

## Chạy trên máy nhóm
Giải nén ZIP ở thư mục gốc Olist_DecisionSupport. ZIP chỉ chứa `data_mining/decision_tree/v02/`, không thay đổi V01, K-Means, SQL, SSIS, SSAS, Excel hoặc file CSV nguồn. Giữ `data/processed/olist_prepared.csv` (phân cách chấm phẩy, UTF-8, có thể dùng dấu phẩy hoặc dấu chấm thập phân). Không cần 9 CSV raw.
Chọn kernel .venv trong VS Code. Từ thư mục gốc:
```powershell
python -m pip install -r data_mining/decision_tree/v02/requirements.txt
```
Run All lần lượt 01 → 08. Mỗi notebook có sẵn kết quả chạy thật bằng Python theo từng code cell; chưa thử trên VS Code của Việt. Thư viện và đường dẫn dùng chung ở dt_utils.py. Không xóa file này. Nếu chỉ cần xem kết quả, mở notebook 07, 08 và results/summary.md.

## Mục tiêu
Một dòng/một đơn hàng, từ 112.650 dòng mặt hàng và 98.666 đơn có mặt hàng; tập có nhãn là 96.470 đơn delivered đủ ngày. Binary: 0 đúng/sớm hạn, 1 trễ. Multiclass: 0 đúng/sớm hạn, 1 trễ 1–3, 2 trễ 4–7, 3 trễ từ 8 ngày. Trễ theo ngày lịch. Không đưa ngày giao thực tế, trạng thái cuối, delay_days, mã ID hoặc nhãn vào đặc trưng.

## Notebook
1. 01_data_preparation: đọc một CSV, kiểm tra tổng giá trị, gộp cấp đơn, nhãn.
2. 02_feature_engineering: 43 feature (16 base, thêm 28 và bỏ same_state vì trùng ý nghĩa is_interstate), kiểm tra point-in-time.
3. 03_exploratory_data_analysis: EDA train, phân chia và báo cáo số lượng.
4. 04_binary_classification: baseline, feature ablation, trọng số lớp, lấy mẫu lại.
5. 05_multiclass_classification: tương tự cho 4 lớp.
6. 06_hyperparameter_tuning: 24 cấu hình tree nâng cao mỗi bài toán (depth 4/8/12, min leaf 20/80, weight None/balanced, criterion gini/entropy), cộng 7 baseline/biến thể, chọn theo trung bình macro F1 từng tháng validation; binary chọn cả ngưỡng (0.05–0.95).
7. 07_model_evaluation: fit lại cấu hình đã chọn trên final_fit, đánh giá hồi cứu, so sánh baseline; lưu model joblib, confusion matrix, biểu đồ PR, importance, cây và luật.
8. 08_business_recommendations: tóm tắt kết quả, số cảnh báo đúng/sai, so sánh V01, hạn chế.

## Feature và bảo vệ chống leakage
Các thống kê lịch sử theo seller/category/route/customer_state/toàn sàn chỉ lấy những đơn delivered có actual_delivery < purchase_timestamp của đơn cần dự đoán; 30d là theo thời điểm giao thực tế. Các đếm order 7/30/90 ngày chỉ lấy timestamp mua trước thời điểm dự báo, gồm cả đơn không đủ nhãn. Tỷ lệ trễ/average delivery chưa có lịch sử giữ NaN rồi impute median (có cờ missing) từ train; count=0. Với nhiều mặt hàng, seller/category đại diện là mặt hàng giá cao nhất, hòa thì item_id nhỏ nhất. Đây là giả định phân tích; không đại diện đầy đủ mọi seller. Feature cùng bang và liên bang trùng ý nghĩa nên loại một cột khỏi enhanced. Không dùng ID vào model. Không tự sinh key cho DW. Feature engineering chỉ áp dụng cho mining, không sửa nguồn.

## Thiết kế kiểm chứng
Giữ mốc chia V01 để so sánh: Train trước 01/12/2017, giao trước 01/01/2018 (37.865); Validation 01–02/2018, giao trước 01/06/2018 (13.619); Final fit mua trước 01/05/2018 và giao trước 01/06/2018 (71.023); hồi cứu mua từ 01/06/2018 (18.603). Chọn config bằng trung bình macro F1 của hai tháng validation, tiếp theo macro F1 gộp, balanced accuracy, tên. Binary chọn ngưỡng trên validation rồi cố định khi refit. Mọi preprocessing, trọng số/cân bằng được fit trong train/final_fit tương ứng. Under/oversampling chỉ là lấy mẫu ngẫu nhiên một phần (không SMOTENC); không dùng dữ liệu đánh giá để cân bằng train. V2 không tuyên bố là kiểm thử độc lập vì holdout V1 đã được xem khi định hướng V2. Tập hồi cứu giữ nguyên, không được chọn lại config từ đó. Các outcome của đơn trước đã giao được dùng cập nhật feature theo thời gian (mô phỏng online); model không học lại từ nhãn holdout.

## Hạn chế
Không có dữ liệu khoảng cách/khối lượng/chi tiết logistics trong CSV này. Lịch sử chỉ bao phủ đơn có mặt hàng; không có timestamp hệ thống ghi nhận trạng thái. Giả định giá, phí, seller/category và cam kết giao có tại lúc mua. Loại các đơn chưa đủ label khỏi học có thể gây thiên lệch. AP (average precision) được dùng làm tóm tắt đường precision-recall, không phải tích phân hình thang. Binary và multiclass khác mục tiêu nên không so trực tiếp macro F1. Cần dữ liệu mới hoàn toàn và đánh giá chi phí cảnh báo trước triển khai.

Môi trường chạy: Python 3.12, scikit-learn 1.8.0, pandas 2.2.3, numpy 2.3.5, matplotlib 3.10.8, joblib 1.5.3. Nếu dùng Python 3.14 và khác phiên bản, chạy lại notebook để tạo model tương thích.

## Nếu muốn chạy lại V01 sau khi chuyển vào v01/
Trong v01/dt_utils.py, thay `ROOT = DIR.parent.parent` bằng `ROOT = next(p for p in DIR.parents if (p / 'data' / 'processed').is_dir())` để tìm gốc project. Mở notebook từ thư mục v01 (hoặc chỉnh danh sách tìm thư mục notebook lên v01 nếu VS Code chạy từ root). V02 không cần sửa gì bên V01.

## Kết luận thực nghiệm
Xem results/summary.md. Binary V02 không vượt Dummy trên hồi cứu (macro F1 0.4686 vs 0.4908; AP 0.0341 vs 0.0361). Multiclass V02 tăng recall trễ nặng từ 3.13% lên 41.88%, nhưng macro F1 giảm từ 0.2496 xuống 0.2041. Vì vậy V02 chưa phải cải thiện tổng thể và chưa phù hợp triển khai. Báo cáo trung thực trade-off và drift; giữ V01 làm đối chứng, không chọn lại trên holdout. Một hướng tương lai là loại đặc trưng số lượng tích lũy dễ đại diện cho thời gian và kiểm tra trên dữ liệu mới.
