# Decision Tree — Dự đoán mức độ giao hàng trễ (Olist)

## Mục tiêu
Dùng dữ liệu Olist toàn kỳ để dự đoán mức độ giao trễ của một đơn hàng tại thời điểm mua. Đây là phần Data Mining riêng, không thay đổi kho dữ liệu, SSIS, SSAS, Excel hoặc CSV nguồn của nhóm.

- Nguồn duy nhất: `data/processed/olist_prepared.csv` (112.650 dòng mặt hàng, 98.666 đơn).
- Đơn đã giao, đủ ngày mua, dự kiến và thực tế: 96.470 đơn.
- Một dòng học máy = một đơn hàng. Không dùng mã định danh làm feature.
- Nhãn: 0 = đúng/sớm hạn (delay_days ≤ 0); 1 = trễ 1–3 ngày; 2 = trễ 4–7 ngày; 3 = trễ ≥ 8 ngày.
- delay_days = ngày giao thực tế − ngày giao dự kiến (chỉ lấy phần ngày lịch). Ngày thực tế, kết quả giao hàng, trạng thái cuối và delay_days không được đưa vào feature.
- 16 feature gồm thời gian mua, giá, phí, tỷ lệ phí/giá, số mặt hàng/người bán/sản phẩm/nhóm hàng, số ngày dự kiến giao, bang khách hàng, bang người bán và nhóm sản phẩm đại diện. Với đơn nhiều mặt hàng, lấy mặt hàng giá cao nhất (nếu bằng nhau, lấy order_item_id nhỏ nhất) để xác định người bán/nhóm hàng đại diện. Đây là giả định mô hình, không phải quy tắc nghiệp vụ bắt buộc.

## Cách sử dụng trên máy Việt
1. Giải nén ZIP tại thư mục gốc `Olist_DecisionSupport`. Chỉ ghi đè phần Decision Tree nếu đã sao lưu notebook cũ cần giữ.
2. Giữ file `data/processed/olist_prepared.csv` hiện có. Notebook 01 hỗ trợ giá dùng dấu chấm hoặc dấu phẩy thập phân trong CSV phân cách chấm phẩy; các assert kiểm tra đúng bản dữ liệu đã đối chiếu với SQL.
3. Mở terminal VS Code ở gốc project, chọn đúng môi trường .venv, cài thư viện:
   ```powershell
   python -m pip install -r data_mining/decision_tree/requirements.txt
   ```
4. Mở mỗi notebook, chọn kernel .venv, bấm Run All theo thứ tự 01 → 05. Có thể mở và xem kết quả thực nghiệm đã lưu mà không phải chạy lại ngay.

| Notebook | Công việc |
|---|---|
| 01_data_preparation.ipynb | Kiểm tra nguồn, gộp về cấp đơn, tính nhãn, xuất dataset |
| 02_exploratory_data_analysis.ipynb | EDA trên train, chia dữ liệu theo thời gian, trực quan hóa mất cân bằng |
| 03_baseline_model.ipynb | Dummy baseline và Decision Tree mặc định, kiểm tra overfitting |
| 04_model_experiments.ipynb | So sánh trọng số lớp, lấy mẫu lại, dò 36 cấu hình cây; cố định lựa chọn theo validation macro F1 |
| 05_model_evaluation.ipynb | Huấn luyện lại trên tập final_fit, đánh giá holdout, lưu mô hình, ma trận nhầm lẫn, feature importance, biểu đồ cây |

`dt_utils.py` chứa hàm dùng chung; không xóa. Dataset và kết quả lưu trong `dataset/`, `results/`, `models/`.

## Thiết kế kiểm chứng
Chia theo thời gian thay vì trộn ngẫu nhiên; giữ nguyên phân bố tự nhiên của validation/test. Các mốc là lựa chọn thực nghiệm:
- Train: đơn mua trước 01/12/2017, đã giao trước 01/01/2018 — 37.865 đơn.
- Validation: đơn mua tháng 01–02/2018, đã giao trước 01/06/2018 — 13.619 đơn.
- Sau khi cố định mô hình, final_fit: đơn mua trước 01/05/2018, đã giao trước 01/06/2018 — 71.023 đơn.
- Holdout: đơn mua từ 01/06/2018 — 18.603 đơn. Không dùng để chọn lại mô hình.
- Khoảng trưởng thành 31 ngày giúp giảm việc sử dụng nhãn chưa biết tại mốc dự báo, nhưng không loại hết thiên lệch do đơn giao muộn bị loại khỏi tập đã có nhãn.

Dữ liệu mất cân bằng; accuracy không phải thước đo duy nhất. So sánh Dummy, cây mặc định, class_weight balanced, undersampling một phần, oversampling một phần, và cây tinh chỉnh. Xếp hạng bằng macro F1 trên validation, kế đến balanced accuracy; không lấy accuracy làm tiêu chí chính. Mọi thao tác cân bằng và fit bộ tiền xử lý chỉ thực hiện trên dữ liệu huấn luyện tương ứng.

## Kết quả chạy thật
Mô hình cố định từ validation: max_depth=12, min_samples_leaf=10, class_weight={0:1,1:4,2:6,3:8}.
Holdout:
- Accuracy: 92,53%; balanced accuracy: 25,35%; macro F1: 0,2496.
- Dummy accuracy: 96,39%; macro F1: 0,2454.
- Lớp trễ nặng: 160 đơn, nhận diện đúng 5 (recall 3,13%, precision 1,23%).
- Cây mặc định có macro F1 holdout 0,2652, cao hơn cây được chọn. Không đổi lựa chọn dựa trên holdout.
- Cây được chọn không đạt chất lượng đủ để triển khai thực tế. Mức tăng macro F1 so với Dummy nhỏ; không thể coi accuracy cao là dự báo tốt.

Xem `results/summary.md`, `test_metrics.csv`, `class_metrics.csv`, `confusion_matrix.csv`, `validation_metrics.csv` và `frozen_selection.json`. Kết quả xuất phát từ dữ liệu thật, không phải số minh họa. Notebook đã thực thi tuần tự từng code cell bằng Python, lưu stdout và hình vào ipynb; chưa chạy trên VS Code của Việt.

## Hạn chế
Mô hình chỉ học trên đơn đã giao có nhãn; chưa mô hình hóa hủy đơn và chưa giao. Giả định giá, phí, seller, nhóm hàng và thời gian giao dự kiến đều biết tại thời điểm dự báo. Phân bố mức trễ thay đổi theo thời gian; các feature hiện có chưa đủ tín hiệu. Không diễn giải feature importance thành quan hệ nhân quả. Mô hình joblib chỉ nên nạp trong môi trường tương thích, tốt nhất cùng phiên bản thư viện; nếu khác, chạy lại notebook.

Môi trường kiểm thử: Python 3.12, numpy 2.3.5, pandas 2.2.3, matplotlib 3.10.8, scikit-learn 1.8.0, joblib 1.5.3. Tệp requirements dùng ràng buộc tối thiểu thích hợp hơn cho môi trường Python 3.14 của nhóm; kết quả có thể hơi khác nếu đổi phiên bản.
