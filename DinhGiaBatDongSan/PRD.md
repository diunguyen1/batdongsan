# PRD: AI Định Giá Bất Động Sản

## Mục tiêu
Xây dựng một ứng dụng web tương tác giúp người dùng ước lượng giá bán bất động sản tại Việt Nam dựa trên các yếu tố vị trí, loại hình, diện tích và tiện ích.

## Mô tả tổng quan
Ứng dụng là một dashboard Streamlit cho phép người dùng chọn tỉnh thành, quận/huyện, phường/xã, loại bất động sản, diện tích và cấu trúc phòng. Hệ thống sử dụng dữ liệu hành chính từ API và một bộ dữ liệu huấn luyện giả lập để huấn luyện mô hình Linear Regression, sau đó dự đoán giá bán theo tỷ lệ.

## Người dùng mục tiêu
- Nhà đầu tư bất động sản muốn có ước lượng giá nhanh.
- Người định giá, môi giới hoặc sinh viên nghiên cứu thị trường.
- Người dùng Việt Nam cần so sánh phân khúc đất nền, căn hộ, nhà phố, văn phòng, kho xưởng.

## Tính năng chính

### 1. Giao diện người dùng
- Thanh điều khiển bên trái với các mục chọn:
  - Tỉnh/thành phố
  - Quận/huyện
  - Phường/xã
  - Loại hình BĐS
  - Diện tích sử dụng (m²)
  - Số phòng ngủ, phòng khách, bếp, WC
  - Chọn tiện ích khu vực (giáo dục, y tế, mua sắm, giải trí, an ninh)
- Nút khởi động dự đoán giá: `KÍCH HOẠT LÕI AI ĐỊNH GIÁ`

### 2. Tạo và lưu dataset huấn luyện
- Tự động tạo dataset giả lập dựa trên API địa phương nếu file dữ liệu chưa tồn tại.
- Lưu trữ dataset cục bộ dưới tên `dataset_bds_r2_75_heatmap.csv`.
- Dữ liệu bao gồm thành phố, quận/huyện, phường/xã, loại hình, diện tích, số phòng và giá bán.

### 3. Huấn luyện mô hình ML
- Sử dụng `LinearRegression` của scikit-learn.
- Mã hóa biến phân loại với `get_dummies`.
- Tách tập train/test với tỷ lệ 80/20.
- Tính toán chỉ số MAE và R² để hiển thị độ chính xác.

### 4. Dự đoán và trình bày kết quả
- Nhập giá trị đầu vào từ UI vào model đã huấn luyện.
- Dự đoán giá bán theo tỷ lệ `Tỷ VNĐ`.
- Hiển thị giá dự báo, vị trí, nguồn dữ liệu tham chiếu và sai số MAE.

### 5. Dashboard phân tích dữ liệu
- Thẻ hiển thị tổng mẫu học, thuật toán, R², MAE.
- Tab phân tích:
  - Phân khúc giá theo loại hình bằng biểu đồ box.
  - Biểu đồ phân tán giá vs tiện ích.
  - Ma trận tương quan Pearson giữa các biến số.
  - Bảng dữ liệu thô.

## Yêu cầu kỹ thuật
- Ứng dụng cần chạy bằng `streamlit run`.
- Sử dụng các thư viện:
  - `streamlit`
  - `pandas`
  - `numpy`
  - `scikit-learn`
  - `plotly`
  - `requests`
- Phải có kết nối internet để gọi API `https://provinces.open-api.vn/api/?depth=3`.

## Ràng buộc và giả định
- Dữ liệu giá đấu giá được mô phỏng và chỉ mang tính chất tham khảo.
- Mô hình Linear Regression cho mục tiêu giáo dục và phân tích nhanh.
- Tiện ích khu vực được chuyển đổi thành điểm số đơn giản theo số lượng tính năng.

## Tiêu chí nghiệm thu
- Người dùng có thể chọn đầy đủ vị trí và thông số BĐS.
- Mô hình tạo và lưu dataset nếu chưa có file.
- Ứng dụng hiển thị dự đoán giá và các chỉ số MAE/R².
- Biểu đồ phân tích dữ liệu hoạt động và có thể hiển thị trong tab.
- Chạy được bằng lệnh:

```bash
streamlit run "d:\D1\AnhPT\AnhPT GGDrive\Lập trình\Python\DinhGiaBatDongSan\btapcuoiky_nhóm7.py"
```
