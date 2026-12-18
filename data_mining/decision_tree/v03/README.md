# Decision Tree V03 — Dự đoán đơn hàng giao trễ (Olist)

**Phụ trách:** Đinh Hoàng Việt · **Nguồn duy nhất:** `data/processed/olist_prepared.csv` (chỉ đọc)

## Tóm tắt kết quả

| Bài toán | Kết luận |
|---|---|
| **Hai lớp** (đúng hạn / trễ) | V03 tốt hơn V01, V02 và Dummy ở cả validation theo thời gian, ước lượng nested và tập hồi cứu. Mức cải thiện có thật nhưng nhỏ. **Mô hình đề xuất.** |
| **Bốn lớp** (đúng hạn / trễ 1–3 / 4–7 / ≥ 8 ngày) | V03 tốt nhất trên validation, nhưng **thua V01 và Dummy ở hồi cứu**. Không đề xuất triển khai mô hình bốn lớp nào. |

### So sánh trên cùng 18.603 đơn hồi cứu (mua 01/06–29/08/2018)

**Đây là kết quả hồi cứu, không phải test độc lập:** tập này đã được quan sát ở V01/V02. V03 khóa mô hình trước khi đọc tập này và không chọn lại sau đó.

**Hai lớp.** V01 chỉ dự báo bốn lớp; dòng V01 ở đây là kết quả gộp ba mức trễ thành "trễ".

| Phiên bản | Feature | Accuracy | Balanced Acc. | Precision trễ | Recall trễ | Macro F1 | AP | Báo đúng | Báo sai | Bỏ sót |
|---|---|---|---|---|---|---|---|---|---|---|
| Dummy | 0 | 0,9639 | 0,5000 | — | 0,0000 | 0,4908 | 0,0361 | 0 | 0 | 672 |
| V01 (gộp) | 16 | 0,9268 | 0,5080 | 0,0497 | 0,0565 | 0,5074 | 0,0443 | 38 | 727 | 634 |
| V02 | 43 | 0,8290 | 0,4665 | 0,0195 | 0,0759 | 0,4686 | 0,0341 | 51 | 2.561 | 621 |
| **V03** | 28 | 0,9460 | **0,5244** | **0,1101** | 0,0699 | **0,5288** | **0,0548** | 47 | **380** | 625 |

**Bốn lớp**

| Phiên bản | Feature | Accuracy | Balanced Acc. | Macro F1 | Weighted F1 | Recall trễ nặng | Dự đoán đúng | Dự đoán sai |
|---|---|---|---|---|---|---|---|---|
| Dummy | 0 | 0,9639 | 0,2500 | 0,2454 | 0,9461 | 0,0000 | 17.931 | 672 |
| V01 | 16 | 0,9253 | 0,2535 | **0,2496** | 0,9276 | 0,0312 | 17.214 | 1.389 |
| V02 | 43 | 0,6443 | **0,2743** | 0,2041 | 0,7576 | **0,4188** | 11.985 | 6.618 |
| V03 | 56 | 0,6559 | 0,2272 | 0,2097 | 0,7657 | 0,0125 | 12.202 | 6.401 |

### Validation theo thời gian — căn cứ chọn mô hình

Trung bình 6 tháng (11/2017–04/2018). V01/V02 được học lại với cấu hình đã khóa của chúng trên cùng các fold.

| Bài toán | Dummy | V01 | V02 | V03 | V03 nested (01–04/2018) | V01 cùng 4 tháng |
|---|---|---|---|---|---|---|
| Hai lớp, Macro F1 | 0,472 | 0,503 | 0,482 | **0,573** | 0,544 | 0,508 |
| Bốn lớp, Macro F1 | 0,236 | 0,249 | 0,221 | **0,271** | 0,250 | 0,249 |

Không so sánh Macro F1 giữa hai lớp và bốn lớp vì số lớp khác nhau.

## Review V01 và V02 (notebook 01)

1. **Thiên lệch nhãn.** Cả hai chỉ học trên đơn *đã giao* trước mốc huấn luyện, nên bỏ sót chính những đơn trễ. Với đơn tháng 11/2017, tỷ lệ trễ nặng trong train chỉ còn 2,48% so với 6,11% thực tế.
2. **Đặc trưng là đồng hồ thời gian.** V01 dựa nhiều vào `purchase_month` (23,6% importance). Ở V02, các cột đếm tích lũy chiếm khoảng 1/3 importance, và `global_known_count` của **100%** đơn hồi cứu vượt miền giá trị đã học.
3. **Chọn mô hình trên hai tháng bất thường.** Tháng 01–02/2018 có tỷ lệ trễ 9,7%, hồi cứu chỉ 3,6%. Ngưỡng 0,8 của V02 tối ưu cho giai đoạn đó.
4. **V02 tăng recall nhưng giảm Macro F1.** V02 báo "trễ nặng" cho 30% số đơn, nên recall 41,9% chỉ nhỉnh hơn báo ngẫu nhiên. F1 lớp đúng hạn giảm từ 0,962 xuống 0,786 và kéo Macro F1 giảm 0,044.
5. **Overfitting.** Cây mặc định đạt Macro F1 train 0,999 nhưng ngoài mẫu khoảng 0,25. V01 có khoảng cách train–test 0,14.

## Phương pháp V03

**Dữ liệu.** Mỗi đơn là một dòng: 98.666 đơn, trong đó 96.470 đơn có nhãn. Đơn không có nhãn vẫn được dùng để tính lịch sử.

**Feature (65 ứng viên), tính tại thời điểm mua và chỉ dùng sự kiện trước đó:**
- Rolling 30/60/90 ngày: tỷ lệ trễ và số ngày giao trung bình của seller, nhóm hàng, tuyến, bang khách.
- Smoothing với 20 đơn ảo kéo về mức toàn sàn.
- Chỉ báo sớm: tỷ lệ đơn qua 10 ngày mà chưa giao.
- Đặc trưng tương đối: chênh lệch so với toàn sàn, số ngày dư của cam kết so với thời gian giao thực tế của tuyến/seller.
- Khối lượng của seller: số đơn 7/30/90 ngày, số đơn đang mở, số đơn quá hạn.
- Không có cột đếm tích lũy.
- Đơn trễ được tính ngay khi quá hạn, không chờ ngày giao.

**Kiểm tra leakage:**
1. Tính lại trực tiếp 15 feature cho 60 đơn.
2. Xóa mọi dữ liệu sau ba mốc thời gian: cả 65 feature không đổi.

**Temporal validation.** Học lại đầu mỗi tháng từ 09/2017 đến 04/2018, so sánh hai cửa sổ expanding và rolling 180 ngày.
- Đơn được học khi nhãn đã biết: đến hạn (hai lớp) hoặc quá hạn 7 ngày (bốn lớp).
- Chỉ dùng nhãn biết trước 01/06/2018.
- Chọn feature, impute, encode và lấy mẫu lại đều fit trong train của từng fold.
- Ngưỡng của mỗi tháng chọn từ các tháng trước.
- Tiêu chí cố định trước: `Macro F1 trung bình − 0,5 × độ lệch chuẩn giữa các tháng`.

**Thực nghiệm:**
- Dummy; cây mặc định; feature selection (MI, MI + ổn định, permutation, đều fit trong fold).
- Class weight `balanced` và `sqrt`; random under/oversampling; SMOTENC (dùng SMOTE khi tập feature không có cột phân loại); cost complexity pruning.
- Random search 60 cấu hình cho mỗi bài toán trên `criterion`, `max_depth`, `min_samples_split`, `min_samples_leaf`, `max_features`, `class_weight`, `ccp_alpha`.
- Hai cách đặt ngưỡng cho bài toán hai lớp: ngưỡng xác suất cố định và quota cảnh báo.

**Mô hình đã khóa** (`results/frozen_selection.json`):
- **Hai lớp:** 28 feature (`relative_workload`), expanding, entropy, `max_depth=4`, `min_samples_leaf=25`, `class_weight='sqrt'`. Mỗi tháng cảnh báo 6% số đơn có điểm cao nhất; ngưỡng lấy từ phân bố điểm của 30 ngày trước, không cần nhãn.
- **Bốn lớp:** 56 feature (`no_platform`), rolling 180 ngày, `max_depth=6`, `min_samples_leaf=100`, SMOTENC.

## Vì sao kết quả còn hạn chế

- **Tín hiệu yếu.** Feature tốt nhất chỉ có ROC AUC đơn biến khoảng 0,63. Dữ liệu không có thông tin hãng vận chuyển, khoảng cách, khối lượng, thời điểm bàn giao cho vận chuyển hay thời tiết, vốn là những nguyên nhân trực tiếp của giao trễ.
- **Drift mạnh.** Tỷ lệ trễ dao động 1,2–19% theo tháng. Từ 06/2018, giao hàng nhanh hơn mọi giai đoạn trước và cam kết ngắn lại (từ 28 xuống 16 ngày). Hiệu quả của V03 hai lớp giảm dần theo tháng (ROC AUC 0,73 → 0,59 → 0,53) khi không học lại.
- **Bốn lớp thất bại vì SMOTENC gặp drift.** 97% cảnh báo đến từ các lá học trên dưới 100 đơn thật; phần còn lại của lá là đơn tổng hợp. Một lá có 33 đơn thật, không đơn nào trễ, nhưng dán nhãn "trễ 1–3 ngày" cho 3.668 đơn hồi cứu. Validation không phát hiện được vì sáu tháng validation đều thuộc giai đoạn giao chậm.
- **Lạc quan do chọn mô hình.** Ước lượng nested thấp hơn điểm validation của cấu hình đã chọn (0,544 so với 0,589 trên cùng bốn tháng). Con số nested vẫn còn lạc quan: một số nhóm feature (ví dụ tỷ lệ đơn chậm 10 ngày) được thêm sau khi thử nghiệm thăm dò trên chính các tháng validation trước 06/2018.

## Khuyến nghị cho Olist (chi tiết ở notebook 10)

1. Dùng mô hình hai lớp để **xếp ưu tiên kiểm tra** với danh sách ngắn (5–10% đơn), chỉ cho việc can thiệp rẻ: nhắc seller, theo dõi đơn, báo khách. Không phạt seller dựa trên dự báo.
2. Sửa nguyên nhân gốc: khi ngày cam kết không dư hơn thời gian giao thực tế của tuyến, **31,2%** đơn trễ; khi dư trên 15 ngày, chỉ 4,5%.
3. Rà soát trước các tuyến trễ nhiều: SP → RJ (17,3% trên 6.191 đơn), SP → CE, PR → RJ, SP → BA.
4. Học lại hằng tháng, theo dõi precision và số cảnh báo sai, kiểm tra trên dữ liệu sau 08/2018 và thử nghiệm A/B trước khi triển khai.

## Cấu trúc thư mục

| File | Nội dung |
|---|---|
| `01_review_previous_versions.ipynb` | Tái lập và phân tích V01, V02 |
| `02_data_preparation.ipynb` | Gộp cấp đơn, nhãn, phân bố lớp, data drift |
| `03_feature_engineering.ipynb` | 65 feature point-in-time và hai phép kiểm tra leakage |
| `04_feature_selection.ipynb` | Correlation, MI, ổn định theo thời gian, permutation, so sánh tập feature |
| `05_temporal_validation.ipynb` | Fold theo tháng, quy tắc nhãn, random so với temporal, learning curve |
| `06_model_experiments.ipynb` | Dummy, cây mặc định, class weight, sampling, SMOTENC, pruning |
| `07_hyperparameter_tuning.ipynb` | Random search, pruning path, ngưỡng, khóa mô hình, ước lượng nested |
| `08_model_evaluation.ipynb` | Đánh giá hồi cứu, PR curve, importance, cây, luật, chẩn đoán |
| `09_version_comparison.ipynb` | So sánh V01/V02/V03 trên hồi cứu và trên cùng fold |
| `10_business_recommendations.ipynb` | Công suất kiểm tra, hòa vốn, phân khúc rủi ro, `results/summary.md` |
| `dt_utils.py` | Hàm dùng chung |
| `dataset/` | `orders.csv` (cấp đơn), `orders_features.csv.gz` (feature) |
| `models/` | `binary_decision_tree.joblib`, `multi_decision_tree.joblib` (pipeline, feature, ngưỡng) |
| `results/` | Mọi bảng CSV, biểu đồ PNG, luật quyết định, `summary.md` |

## Cách chạy

```powershell
python -m pip install -r data_mining/decision_tree/v03/requirements.txt
```

1. Chọn kernel `.venv`.
2. Chạy lần lượt 01 → 10, vì notebook sau đọc kết quả của notebook trước. Toàn bộ mất khoảng 25–30 phút trên laptop 16 GB RAM, không cần GPU.
3. Notebook 01 và 09 chỉ **đọc** `v01/` và `v02/` qua `load_previous()`, không ghi gì vào hai thư mục đó.

Đã kiểm tra trên Python 3.14.6, numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, imbalanced-learn 0.14.2, matplotlib 3.11.2. File `.joblib` chỉ nên nạp với cùng phiên bản scikit-learn; nếu khác, chạy lại notebook 08. `random_state=42` được dùng ở mọi bước ngẫu nhiên.

## Hạn chế khác

- Chỉ dự báo đơn `delivered` có đủ ngày (giống V01/V02); đơn hủy và chưa giao không có nhãn. Đơn có nhiều seller được đại diện bằng mặt hàng đắt nhất.
- Giả định giá, phí, seller và ngày cam kết đã biết tại lúc mua. Không có timestamp hệ thống ghi nhận ngày giao, nên giả định ngày giao được biết ngay khi giao.
- Feature importance và các luật chỉ mô tả quan hệ thống kê, không chứng minh nhân quả.
- Tập hồi cứu đã được nhìn thấy từ V01; cần dữ liệu thực sự mới để đánh giá độc lập.
