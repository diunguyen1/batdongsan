# 🏢 AI Định Giá Bất Động Sản Toàn Diện

Một ứng dụng Web tương tác được xây dựng bằng **Streamlit** và **Python**, ứng dụng mô hình Học máy (Machine Learning) để dự báo giá trị bất động sản tại Việt Nam. Dự án nổi bật với giao diện Dark Mode / Cyber Tech hiện đại và hệ thống trực quan hóa dữ liệu chuyên sâu.

## ✨ Tính năng nổi bật

* **Tự động hóa Dữ liệu Hành chính:** Tích hợp API mã nguồn mở để truy xuất thời gian thực danh mục Tỉnh/Thành phố, Quận/Huyện, Phường/Xã toàn quốc.
* **Mô hình cốt lõi - Linear Regression:** Sử dụng thuật toán Hồi quy tuyến tính từ `scikit-learn` để huấn luyện trên tập dữ liệu giả lập sát thực tế (5000+ mẫu), tối ưu hóa độ hội tụ R² ở mức ~75-80%.
* **Hệ thống Đánh giá Đa biến:** Khớp trọng số dựa trên các biến số: Vị trí, Loại hình (Nhà phố, Chung cư, Đất nền...), Thông số kiến trúc (Diện tích, Phòng ngủ, WC...) và Điểm tiện ích đô thị bán kính 2km.
* **Trung tâm Chỉ huy Dữ liệu (Dashboard):** * Giao diện tối ưu UI/UX với dải màu sắc công nghệ (Glow effect).
    * **Phân tích Phân khúc:** Biểu đồ Boxplot thể hiện biên độ dao động giá.
    * **Không gian Biến số:** Biểu đồ Scatterplot phân tích mối quan hệ giữa sinh thái tiện ích và giá trị tài sản.
    * **Ma trận Tương quan:** Heatmap phân kỳ (diverging) trực quan hóa hệ số Pearson giữa các biến số.

## 🛠️ Yêu cầu hệ thống (Prerequisites)

Đảm bảo bạn đã cài đặt Python 3.8 trở lên. Cài đặt các thư viện cần thiết bằng lệnh sau:

```bash
pip install streamlit pandas numpy scikit-learn requests plotly