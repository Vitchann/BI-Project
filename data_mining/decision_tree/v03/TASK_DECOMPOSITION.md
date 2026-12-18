# TASK DECOMPOSITION — Decision Tree V03

**Phụ trách:** Đinh Hoàng Việt · **Review:** Đặng Như Phong · **Cập nhật:** 18/12/2026

**Mục tiêu:** cải thiện dự đoán đơn giao trễ bằng Decision Tree, đánh giá theo thời gian và báo cáo trung thực.
**Nguồn:** chỉ `data/processed/olist_prepared.csv`. Không sửa V01, V02, K-Means, SQL, SSIS, SSAS, Power BI hay dữ liệu raw.

| ID | Done | Công việc | Kết quả bàn giao | Tiêu chí nghiệm thu |
|---|---|---|---|---|
| T01 | [x] | Review V01, V02 | `01_review_previous_versions.ipynb` | Tái lập đúng ma trận nhầm lẫn đã lưu; giải thích được recall tăng, Macro F1 giảm |
| T02 | [x] | Kiểm tra `.venv`, cài thư viện thiếu | `requirements.txt` | SMOTENC chạy được, không đổi phiên bản thư viện đang có |
| T03 | [x] | Chuẩn bị dữ liệu cấp đơn | `02_data_preparation.ipynb`, `dataset/orders.csv` | 98.666 đơn, 96.470 nhãn, khớp `delay_days` của nguồn |
| T04 | [x] | Feature Engineering | `03_feature_engineering.ipynb`, `dataset/orders_features.csv.gz` | Khớp phép tính trực tiếp; không đổi khi xóa dữ liệu tương lai |
| T05 | [x] | Feature Selection | `04_feature_selection.ipynb` | Correlation, MI, permutation, ổn định; bộ chọn fit trong fold |
| T06 | [x] | Temporal Validation | `05_temporal_validation.ipynb` | Expanding và rolling; chỉ dùng nhãn đã biết |
| T07 | [x] | Model Experiments | `06_model_experiments.ipynb` | Đủ các phương pháp cho hai bài toán |
| T08 | [x] | Tuning, threshold, khóa mô hình | `07_hyperparameter_tuning.ipynb`, `frozen_selection.json` | Không đọc tập hồi cứu |
| T09 | [x] | Đánh giá hồi cứu | `08_model_evaluation.ipynb`, `models/` | Đủ metric, biểu đồ, luật quyết định |
| T10 | [x] | So sánh ba phiên bản | `09_version_comparison.ipynb` | Cùng bài toán, nhãn và tập đánh giá |
| T11 | [x] | Khuyến nghị nghiệp vụ | `10_business_recommendations.ipynb` | Gắn với số liệu thật |
| T12 | [x] | Kiểm tra tái lập | Chạy lại toàn bộ 01–10 | Kết quả trùng giữa hai lần chạy |
| T13 | [x] | README và tổng kết | `README.md`, `results/summary.md` | Tiếng Việt, khớp số liệu |
| T14 | [ ] | Việt kiểm tra, sau đó mới commit | — | Chưa commit/push tự động |

**Trạng thái:** T01–T13 hoàn thành. Kiểm tra tái lập: xóa `dataset/`, `models/`, `results/` rồi chạy lại 01–10; 61/62 file trùng từng byte, file còn lại là một ảnh khác do sửa vị trí nhãn biểu đồ giữa hai lần chạy. Còn lại T14: Việt kiểm tra trước khi commit.
