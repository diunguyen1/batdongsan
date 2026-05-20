# Mô tả cơ chế định giá tự động

## Tổng quan
Cơ chế định giá tự động của chương trình dựa trên mô hình Linear Regression kết hợp dữ liệu mô phỏng và các yếu tố bất động sản thực tế. Mục tiêu là ước lượng giá bán trên đơn vị tỷ đồng (Tỷ VNĐ) bằng cách chuyển các thuộc tính đầu vào thành chỉ số ảnh hưởng và huấn luyện mô hình hồi quy tuyến tính.

## Các số liệu và biến đầu vào

### 1. Vị trí hành chính
- `Thanh_Pho` (Tỉnh/Thành phố)
- `Quan_Huyen` (Quận/Huyện)
- `Phuong_Xa` (Phường/Xã)

Chương trình lấy danh sách tỉnh/thành và phân cấp quận/huyện/phường/xã từ API `https://provinces.open-api.vn/api/?depth=3`.

### 2. Loại hình bất động sản
- `Loai_Hinh`

Danh mục loại hình được gán hệ số trọng số khác nhau để phản ánh đặc tính thị trường:
- Nhà mặt tiền: 2.5
- Nhà hàng, khách sạn: 2.2
- Biệt thự, nhà liền kề: 2.0
- Văn phòng: 1.8
- Shop, kiot, quán: 1.6
- Mặt bằng: 1.5
- Nhà trong hẻm: 1.2
- Căn hộ chung cư: 1.0
- Kho, xưởng: 0.8
- Đất thổ cư, đất ở: 0.7
- Đất nền, liền kề, đất dự án: 0.6
- Phòng trọ, nhà trọ: 0.4
- Trang trại: 0.2
- Đất nông, lâm nghiệp: 0.05
- Các loại khác: 0.5

### 3. Diện tích và cấu trúc
- `Dien_Tich_m2`: diện tích sử dụng (m²)
- `Phong_Ngu`: số phòng ngủ
- `Phong_Khach`: số phòng khách
- `Phong_Bep`: số phòng bếp
- `Phong_WC`: số phòng vệ sinh

### 4. Tiện ích khu vực
- Giáo dục
- Y tế
- Mua sắm
- Giải trí
- An ninh

Dữ liệu tiện ích được chuyển thành điểm số đơn giản: mỗi tiện ích được chọn cộng 2 điểm, tối đa 10 điểm.

## Cách tính giá mô phỏng

### 1. Giá cơ sở theo diện tích và vị trí chính
Giá cơ bản trên mét vuông (`base_price_m2`) được thiết lập theo nhóm thành phố:
- Hà Nội và Hồ Chí Minh: 0.08 tỷ/m²
- Đà Nẵng, Hải Phòng, Bình Dương: 0.04 tỷ/m²
- Các tỉnh khác: 0.02 tỷ/m²

### 2. Hệ số loại hình
Giá cơ sở được nhân với hệ số loại hình tương ứng để phản ánh độ hấp dẫn của phân khúc.

### 3. Các yếu tố cấu trúc
Các phòng ngủ, khách, bếp, WC được quy đổi thành `gia_kien_truc` bằng công thức:
- `Phong_Ngu * 0.2 + Phong_Khach * 0.1 + Phong_Bep * 0.1 + Phong_WC * 0.15`

### 4. Điểm tiện ích
Điểm tiện ích được nhân với tỷ lệ 0.02 trên giá đất cơ sở để tạo thành `gia_tien_ich`.

### 5. Giá lý thuyết và nhiễu thực tế
- `gia_ly_thuyet = gia_dat + gia_kien_truc + gia_tien_ich`
- `tong_gia = gia_ly_thuyet + nhiễu`

Trong đó, nhiễu (`noise`) xuất phát từ phân phối chuẩn với độ lệch chuẩn bằng 15% của `gia_ly_thuyet` để mô phỏng biến động thực tế.

### 6. Ràng buộc giá tối thiểu
- Nếu thuộc Hà Nội hoặc Hồ Chí Minh, giá tối thiểu là 1.5 tỷ.
- Các khu vực khác có giá tối thiểu là 0.2 tỷ.

## Mô hình học máy

### 1. Tiền xử lý dữ liệu
- Loại bỏ cột `Phuong_Xa` và `Quan_Huyen` khỏi tập huấn luyện.
- Mã hóa one-hot cho `Thanh_Pho` và `Loai_Hinh`.

### 2. Huấn luyện Linear Regression
- Mô hình `LinearRegression` được huấn luyện trên dữ liệu mô phỏng.
- Chia dữ liệu train/test với tỷ lệ 80/20.
- Tính toán `MAE` và `R²` để đánh giá mức độ chính xác.

### 3. Dự đoán giá
Khi người dùng nhập thông tin trên giao diện, chương trình tạo một bản ghi đầu vào, mã hóa theo cùng cấu trúc đặc trưng, rồi sử dụng mô hình đã huấn luyện để dự đoán giá bán.

## Dữ liệu sử dụng

- Dữ liệu hành chính từ API chính phủ Việt Nam (`provinces.open-api.vn`).
- Dữ liệu mô phỏng tự động tạo thành `dataset_bds_r2_75_heatmap.csv` khi cần.
- Các biến mô phỏng gồm:
  - `Thanh_Pho`, `Quan_Huyen`, `Phuong_Xa`
  - `Loai_Hinh`
  - `Dien_Tich_m2`, `Phong_Ngu`, `Phong_Khach`, `Phong_Bep`, `Phong_WC`
  - `Diem_Tien_Ich`
  - `Gia_Ban_Ty_VND`

## Mục đích của cơ chế
Cơ chế này nhằm cung cấp một công cụ định giá nhanh, trực quan và phù hợp cho mục đích tham khảo, giảng dạy hoặc đánh giá sơ bộ thị trường, chứ không thay thế báo giá chính thức từ chuyên gia định giá.
