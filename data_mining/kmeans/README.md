# K-means RFM • Đặng Như Phong

Mở [kmeans_rfm.ipynb](kmeans_rfm.ipynb) để xem quy trình, bảng và biểu đồ. [Phần viết cho báo cáo](../../docs/phong/kmeans_rfm.md) trình bày lựa chọn K, đặc điểm từng cụm, gợi ý thử nghiệm và hạn chế.

## Chạy lại

Dùng Python 3.12 và mở thư mục gốc BI-Project trong VS Code. Nếu chưa có môi trường phù hợp, tạo một môi trường riêng bằng PowerShell. Thay `python` ở dòng đầu bằng đường dẫn Python 3.12 trên máy nếu cần.

```powershell
python -m venv .venv/rfm
.\.venv\rfm\Scripts\python.exe -m pip install -r data_mining/kmeans/requirements.txt
```

Trong VS Code, mở notebook, chọn **Select Kernel → Python Environments** và trỏ tới `.venv/rfm/Scripts/python.exe`. Chọn **Restart Kernel → Run All**, đợi đến biểu đồ cuối và lưu notebook. Mọi đường dẫn được xác định từ thư mục dự án. Chạy lại sẽ thay thế các CSV và PNG do notebook sinh ra. Hai tệp chứa mã khách hàng chỉ phục vụ kiểm tra nội bộ, dùng bảng tổng hợp cho slide.

Nguồn duy nhất là [olist.xlsx](../../data/processed/olist.xlsx) trên nhánh main. Nếu chỉnh sửa công thức của PreparedData trong Excel, cần tính lại và lưu để cập nhật giá trị đã tính trước khi chạy Python. Notebook kiểm tra số dòng, số đơn và giá trị theo mốc của TASK_DECOMPOSITION ngày 17/12/2026. Nếu đổi bộ dữ liệu, kiểm tra lại các mốc và cập nhật phần diễn giải.

## Đầu ra

| Tệp | Nội dung |
|---|---|
| [rfm_data.csv](outputs/rfm_data.csv) | Một dòng mỗi customer_unique_id, chưa gán cụm |
| [customer_clusters.csv](outputs/customer_clusters.csv) | RFM gốc và mã cụm |
| [k_selection.csv](outputs/k_selection.csv) | Inertia, độ giảm, cỡ cụm nhỏ nhất và ba lần đo Silhouette |
| [cluster_profile.csv](outputs/cluster_profile.csv) | Số khách, số đơn, giá trị, tỷ trọng, trung bình, trung vị và tỷ lệ mua lại |
| [alternative_k4.csv](outputs/alternative_k4.csv) | Phương án tham khảo để phân tích sâu nhóm khách mua một lần |
| [01_rfm.png](figures/01_rfm.png) | Phân phối ba biến |
| [02_model_selection.png](figures/02_model_selection.png) | Elbow và Silhouette |
| [03_profiles.png](figures/03_profiles.png) | Tỷ trọng và đặc trưng chuẩn hóa |
| [04_segments.png](figures/04_segments.png) | Phân bố Recency và Monetary trên mẫu theo cụm |

Không cần SQL Server hoặc SSAS để chạy phần này. Để đối chiếu tổng số liệu với FactSales, chạy [script kiểm tra Excel](../../excel/check_olist.py) trong cùng môi trường.
