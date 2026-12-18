# Kết quả Decision Tree — Olist
- Mô hình chọn trên validation: E06_d12_l10_w34.
- Holdout: 18,603 đơn; 160 trễ nặng.
- Accuracy: 0.9253; Macro F1: 0.2496; balanced accuracy: 0.2535.
- Dummy: accuracy 0.9639; Macro F1 0.2454.
- Severe recall: 0.0312; precision: 0.0123; F1: 0.0177.
- Phát hiện đúng 5 / 160 đơn trễ nặng; cảnh báo trễ nặng sai 401.
- Kết quả là thử nghiệm lịch sử, chưa đủ cơ sở triển khai thực tế; cần đánh giá chi phí, kiểm tra hiệu chuẩn và dữ liệu kỳ mới.
- Giới hạn: chỉ đơn delivered đủ ngày; nhãn xuất hiện muộn, thay đổi phân bố theo thời gian; khoảng trưởng thành 31 ngày không loại hết thiên lệch; feature đại diện là giả định; importance không chứng minh quan hệ nhân quả.
- Không chọn lại mô hình từ holdout. Không khẳng định cải thiện nếu chỉ số không hỗ trợ.
