# Mô tả module scraper bất động sản Việt Nam

Ngày test: 2026-05-20

Module được tạo để lấy mẫu dữ liệu tin rao từ các website bất động sản trong file `danh_sach_5_san_bds_viet_nam.md` và các nguồn public bổ sung đã kiểm tra được.

## Vị trí module

```text
bds_scraper/
├── __init__.py
├── scraper.py      # Logic scraper, parser, ghi CSV/JSON
└── sources.py      # Cấu hình nguồn dữ liệu

run_bds_scraper.py  # CLI chạy scraper
```

Chạy lại scraper:

```bash
python run_bds_scraper.py --limit 50 --output-dir data/bds_scraper_samples
```

## Kết quả test lấy dữ liệu

| Nguồn | Phương thức | Kết quả | Ghi chú |
|---|---|---:|---|
| Batdongsan.com.vn | Direct request + fallback `r.jina.ai` Markdown | 45/50 | Request trực tiếp bị Cloudflare 403; fallback đọc được nội dung công khai và parser lấy từ Markdown. |
| Nhà Tốt | API công khai `gateway.chotot.com/v1/public/ad-listing?cg=1000` | 50/50 | Category `cg=1000` trả dữ liệu bất động sản từ hệ sinh thái Chợ Tốt/Nhà Tốt. |
| Alonhadat | HTML parser | 50/50 | Trang trả HTML trực tiếp, có `article.property-item` và schema.org fields. |
| Muaban.net | HTML/API thử nghiệm + fallback `r.jina.ai` | 0/50 | Direct request và API candidate bị Cloudflare 403; fallback chỉ trả nội dung category/article, không có listing card. Module không tạo dữ liệu giả. |
| Mogi.vn | HTML parser | 50/50 | Trang trả HTML trực tiếp, parser đọc `div.prop-info`. |
| Homedy | HTML parser | 144/150 | Trang trả HTML trực tiếp, parser đọc `div.product-item`, có `data-id`, giá, diện tích, địa chỉ và thời gian đăng dạng tương đối. |

Tổng dữ liệu thực lấy được trong lần chạy 2026-05-20T15:35Z: 195 bản ghi. Dedupe không phát hiện trùng `listing_id` hoặc `content_hash`.

## File dữ liệu mẫu đã lưu

```text
data/bds_scraper_samples/
├── all_sources_sample.csv
├── all_sources_sample.json
├── batdongsan_sample.csv
├── batdongsan_sample.json
├── nhatot_sample.csv
├── nhatot_sample.json
├── alonhadat_sample.csv
├── alonhadat_sample.json
├── muaban_sample.csv
├── muaban_sample.json
├── mogi_sample.csv
├── mogi_sample.json
└── test_results.json
```

`test_results.json` lưu trạng thái HTTP, URL đã thử, số byte response, method và ghi chú lỗi/chặn cho từng nguồn.

## Schema dữ liệu chung

Mỗi bản ghi được chuẩn hóa về các trường:

| Trường | Ý nghĩa |
|---|---|
| `listing_id` | Mã phân biệt tin rao ổn định theo nguồn: ưu tiên ID trích từ URL/API, fallback sang hash URL/nội dung. |
| `content_hash` | Hash nội dung chuẩn hóa từ source, title, giá, diện tích và khu vực; dùng để phát hiện tin trùng khi URL thay đổi. |
| `source` | Mã nguồn dữ liệu: `batdongsan`, `nhatot`, `alonhadat`, `muaban`, `mogi`, `homedy`. |
| `title` | Tiêu đề tin rao. |
| `price_text` | Giá dạng text gốc trên website/API. |
| `price_vnd` | Giá quy đổi sơ bộ sang VND nếu parser đọc được. |
| `area_m2` | Diện tích m2 nếu parser đọc được. |
| `address` | Địa chỉ hoặc khu vực hiển thị. |
| `province` | Tỉnh/thành phố nếu tách được. |
| `district` | Quận/huyện nếu tách được. |
| `property_type` | Loại tin/loại bất động sản nếu xác định được. |
| `posted_at` | Ngày đăng hoặc timestamp gốc nếu có. |
| `posted_date` | Ngày đăng chuẩn hóa dạng `YYYY-MM-DD` nếu nguồn cung cấp đủ dữ liệu; dùng để gom nhóm theo tuần/thời gian. |
| `posted_week` | Tuần ISO dạng `YYYY-Www`, dùng trực tiếp cho phân tích giá theo khu vực theo tuần. |
| `url` | URL chi tiết tin rao. |
| `description` | Mô tả ngắn/body nếu nguồn trả về. |
| `scraped_at` | Thời điểm scraper ghi nhận dữ liệu theo UTC. |

## Cách xử lý từng trang

### 1. Batdongsan.com.vn

URL mẫu:

```text
https://batdongsan.com.vn/nha-dat-ban
https://batdongsan.com.vn/nha-dat-ban/p2
...
```

Kết quả khảo sát:

- `requests.get()` trực tiếp trả 403 Cloudflare trong môi trường hiện tại.
- `robots.txt` đọc được và không chặn toàn site.
- Fallback `r.jina.ai` đọc được Markdown công khai từ một số trang danh sách.

Cách parser xử lý:

- Gọi URL gốc trước để ghi nhận status.
- Nếu gặp 403 hoặc trang "Just a moment", chuyển sang fallback Markdown.
- Tìm các dòng Markdown có link `https://batdongsan.com.vn/...` và marker `###`.
- Lấy title từ `title` attribute của link để tránh nhiễu mô tả.
- Tách `price_text`, `area_m2`, `province/address` từ cụm text quanh dấu phân cách `·`.

Hạn chế:

- Fallback Markdown có thể gộp mô tả vào cùng dòng, nên một số trường giá/khu vực chỉ là best-effort.
- Nếu cần chất lượng cao hơn, nên dùng trình duyệt thật/Playwright/Scrapling có session hợp lệ và selector HTML gốc.

### 2. Nhà Tốt

Endpoint mẫu:

```text
https://gateway.chotot.com/v1/public/ad-listing?cg=1000&limit=20&o=0&st=s,k
```

Kết quả khảo sát:

- Trang HTML `nhatot.com` bị Cloudflare 403 khi dùng request trực tiếp.
- API gateway Chợ Tốt trả JSON 200 và có đủ trường dữ liệu tin rao.

Cách parser xử lý:

- Gọi API theo offset `o=0,20,40...` đến khi đủ limit.
- Map các trường:
  - `subject` -> `title`
  - `price_string`/`price` -> `price_text`, `price_vnd`
  - `size` -> `area_m2`
  - `ward_name`, `area_name`, `region_name` -> `address`, `district`, `province`
  - `category_name` -> `property_type`
  - `body` -> `description`
  - `date`/`list_time` -> `posted_at`

Hạn chế:

- URL chi tiết được dựng theo `ad_id`; nếu cần URL canonical đầy đủ cần kiểm tra thêm field hoặc gọi detail API.
- API public có thể thay đổi tham số/category theo thời gian.

### 3. Alonhadat

URL mẫu:

```text
https://alonhadat.com.vn/can-ban-nha-dat
https://alonhadat.com.vn/can-ban-nha-dat/trang-2
```

Kết quả khảo sát:

- Trang trả HTML 200.
- Mỗi tin nằm trong `article.property-item`.
- Nhiều trường có `itemprop` theo schema.org.

Cách parser xử lý:

- Lặp các trang danh sách.
- Với mỗi `article.property-item`, lấy:
  - `.property-title` -> `title`
  - `.price [itemprop=price]` -> `price_text`, `price_vnd`
  - `.area [itemprop=value]` -> `area_m2`
  - `.old-address span` hoặc `.new-address` -> `address`
  - `[itemprop=addressRegion]` -> `province`
  - `[itemprop=addressLocality]` -> `district`
  - `time[datetime]` -> `posted_at`
  - `.brief` -> `description`

Hạn chế:

- Một số text mô tả bị rút gọn bằng `...`.
- Cần kiểm tra lại robots/điều khoản trước khi crawl quy mô lớn.

### 4. Muaban.net

URL/API đã thử:

```text
https://muaban.net/bat-dong-san
https://muaban.net/bat-dong-san/ban-nha
https://api.muaban.net/v1/listing?limit=20
https://muaban.net/api/listing?limit=20
```

Kết quả khảo sát:

- Request trực tiếp tới trang chính và API candidate đều bị Cloudflare 403.
- Fallback `r.jina.ai` với trang category chỉ trả trang xác minh hoặc nội dung bài viết/category, không có listing card đủ để trích xuất tin rao.

Cách module xử lý hiện tại:

- Ghi lại các URL đã thử, status code, số byte response vào `test_results.json`.
- Không ghi dữ liệu giả vào sample.
- File `muaban_sample.json` là mảng rỗng, `muaban_sample.csv` chỉ có header schema.

Hướng xử lý tiếp theo:

- Dùng Playwright/Scrapling với browser session thật để render sau lớp xác minh nếu được phép.
- Tìm endpoint public chính xác từ DevTools Network trong phiên browser hợp lệ.
- Hoặc lấy dữ liệu qua nguồn sitemap/API chính thức nếu Muaban công bố.

### 5. Mogi.vn

URL mẫu:

```text
https://mogi.vn/mua-nha-dat
https://mogi.vn/mua-nha-dat?cp=2
```

Kết quả khảo sát:

- Trang trả HTML 200.
- Mỗi tin có block `div.prop-info`.
- Phân trang dùng query `?cp=2`, `?cp=3`, ...

Cách parser xử lý:

- Lặp các trang `cp`.
- Với mỗi `div.prop-info`, lấy:
  - `.prop-title` -> `title`
  - `a.link-overlay[href]` -> `url`
  - `.prop-addr` -> `address`, tách sơ bộ thành `district`, `province`
  - `.prop-attr li` -> diện tích, số phòng ngủ, WC; hiện schema chỉ lưu `area_m2`
  - `.price` -> `price_text`, `price_vnd`
  - loại tin suy ra từ URL, ví dụ `mua-dat-tho-cu`, `mua-can-ho-chung-cu`

Hạn chế:

- Ngày đăng không có ngay trong card danh sách.
- Muốn thêm phòng ngủ/WC nên mở rộng schema hoặc lưu `raw_attrs`.

## Ghi chú vận hành

- Module hiện đặt delay mặc định 0.7 giây/request để tránh request quá dày.
- Dữ liệu chỉ là mẫu khảo sát, không nên xem là dataset sản xuất.
- Trước khi crawl quy mô lớn cần kiểm tra `robots.txt`, điều khoản sử dụng, giới hạn tần suất và quyền sử dụng dữ liệu của từng website.
- Với các trang có chống bot hoặc render JS, nên dùng Scrapling/Playwright, lưu HTML mẫu, cache response, retry có giới hạn và không vượt rào xác minh.
