# Hướng dẫn triển khai module scraper BĐS

Tài liệu này mô tả cách cài đặt, chạy, kiểm tra và vận hành module `bds_scraper` trong workspace `DinhGiaBatDongSan`.

## 1. Mục tiêu

Module dùng để lấy mẫu tin rao bất động sản từ các website:

- `batdongsan`
- `nhatot`
- `alonhadat`
- `muaban`
- `mogi`
- `homedy`

Dữ liệu được chuẩn hóa về cùng schema và xuất ra CSV/JSON để dùng cho phân tích, huấn luyện mô hình hoặc kiểm tra cấu trúc dữ liệu crawler.

## 2. Cấu trúc file

```text
bds_scraper/
├── __init__.py
├── scraper.py      # scraper, parser, writer, CLI
└── sources.py      # cấu hình URL/API từng nguồn

run_bds_scraper.py
requirements-bds-scraper.txt
data/bds_scraper_samples/
```

## 3. Cài đặt môi trường

Yêu cầu Python 3.9+.

Nếu dùng môi trường Python hiện tại đã có `requests` và `beautifulsoup4`, có thể chạy ngay. Nếu cần cài lại:

```bash
pip install -r requirements-bds-scraper.txt
```

Trong repo hiện tại, môi trường đã test được với:

```text
Python 3.9.7
requests
beautifulsoup4
```

## 4. Các lệnh chạy chính

Liệt kê nguồn hỗ trợ:

```bash
python run_bds_scraper.py --list-sources
```

Quét mặc định 50 bản ghi mỗi nguồn:

```bash
python run_bds_scraper.py --limit 50 --output-dir data/bds_scraper_samples
```

Quét một vài nguồn cụ thể:

```bash
python run_bds_scraper.py --sources alonhadat mogi nhatot --limit 50
```

Tăng delay nếu muốn chạy nhẹ nhàng hơn:

```bash
python run_bds_scraper.py --limit 50 --delay 1.5 --retries 2
```

## 5. Output sau khi chạy

Thư mục output mặc định:

```text
data/bds_scraper_samples/
```

Các file quan trọng:

| File | Mục đích |
|---|---|
| `all_sources_sample.csv` | CSV gộp tất cả nguồn lấy được. |
| `all_sources_sample.json` | JSON gộp tất cả nguồn lấy được. |
| `<source>_sample.csv` | CSV riêng từng nguồn. |
| `<source>_sample.json` | JSON riêng từng nguồn. |
| `test_results.json` | Log kỹ thuật: status code, URL đã thử, method, ghi chú lỗi/chặn. |
| `run_manifest.json` | Tóm tắt chất lượng dữ liệu: số bản ghi, tỷ lệ điền từng field. |
| `run_summary.md` | Báo cáo chạy quét dạng Markdown dễ đọc. |

## 6. Schema dữ liệu chuẩn

Mỗi bản ghi có các trường:

```text
listing_id
content_hash
source
title
price_text
price_vnd
area_m2
address
province
district
property_type
posted_at
posted_date
posted_week
url
description
scraped_at
```

Ý nghĩa:

- `listing_id`: khóa phân biệt tin rao ổn định, ưu tiên ID từ URL/API và fallback sang hash.
- `content_hash`: hash nội dung chuẩn hóa để phát hiện trùng khi URL hoặc ID nguồn thay đổi.
- `price_text`: giữ nguyên giá dạng text gốc.
- `price_vnd`: giá quy đổi sơ bộ sang VND nếu parser đọc được.
- `area_m2`: diện tích mét vuông nếu parser đọc được.
- `posted_at`: thời điểm đăng gốc đã chuẩn hóa nếu nguồn trả timestamp, hoặc chuỗi gốc nếu chỉ có text.
- `posted_date`: ngày đăng dạng `YYYY-MM-DD`, dùng để gom dữ liệu theo tuần/thời gian.
- `posted_week`: tuần ISO dạng `YYYY-Www`, dùng trực tiếp cho phân tích giá theo tuần.
- `scraped_at`: thời điểm lấy dữ liệu theo UTC.

## 7. Cơ chế từng nguồn

### Batdongsan

- Request trực tiếp thường bị Cloudflare `403`.
- Module tự fallback sang `r.jina.ai` Markdown reader.
- Parser lấy title, URL, giá/diện tích/khu vực ở mức best-effort.

Khuyến nghị production:

- Nếu cần dữ liệu sạch hơn, dùng browser automation như Scrapling/Playwright với session hợp lệ.
- Lưu HTML mẫu để khóa selector theo từng phiên bản giao diện.

### Nhà Tốt

- Dùng API public của hệ sinh thái Chợ Tốt:

```text
https://gateway.chotot.com/v1/public/ad-listing?cg=1000&limit=20&o=0&st=s,k
```

- `cg=1000` là nhóm bất động sản.
- Offset tăng theo `o=0,20,40,...`.

Khuyến nghị production:

- Cần kiểm tra lại category nếu muốn lọc nhà, đất, căn hộ riêng.
- Nên lưu thêm raw JSON nếu cần trace dữ liệu.

### Alonhadat

- Parse HTML trực tiếp.
- Tin rao nằm trong `article.property-item`.
- Nhiều trường có schema.org `itemprop`.

Khuyến nghị production:

- Đây là nguồn dễ lấy nhất hiện tại.
- Có thể mở rộng parser detail page để lấy số tầng, số phòng, liên hệ, pháp lý.

### Muaban

- Request trực tiếp và API candidate hiện bị Cloudflare `403`.
- Fallback reader không trả listing card đủ dùng.
- Module giữ cấu hình nguồn nhưng không tạo dữ liệu giả.

Khuyến nghị production:

- Dùng trình duyệt thật/Scrapling/Playwright nếu được phép.
- Mở DevTools Network để tìm endpoint public chính xác trong session hợp lệ.
- Nếu vẫn bị CAPTCHA hoặc điều khoản không cho phép, nên loại khỏi pipeline tự động.

### Mogi

- Parse HTML trực tiếp.
- Tin rao nằm trong `div.prop-info`.
- Phân trang bằng `?cp=2`, `?cp=3`, ...

Khuyến nghị production:

- Có thể mở rộng parser detail page để lấy ngày đăng, mô tả đầy đủ, pháp lý.
- Schema hiện chỉ lưu diện tích từ `prop-attr`; phòng ngủ/WC chưa lưu riêng.

## 8. Kiểm tra sau triển khai

Chạy compile:

```bash
python -m compileall bds_scraper run_bds_scraper.py
```

Chạy smoke test mỗi nguồn ít bản ghi:

```bash
python run_bds_scraper.py --limit 5 --output-dir data/bds_scraper_smoke
```

Kiểm tra số bản ghi:

```bash
python -c "import json, pathlib; d=pathlib.Path('data/bds_scraper_smoke'); [print(p.name, len(json.loads(p.read_text(encoding='utf-8')))) for p in sorted(d.glob('*_sample.json'))]"
```

## 9. Lưu ý pháp lý và vận hành

- Chỉ crawl dữ liệu công khai và tuân thủ `robots.txt`, điều khoản sử dụng của từng website.
- Không vượt qua CAPTCHA, đăng nhập, paywall hoặc cơ chế chống bot nếu không có quyền.
- Luôn đặt delay request, retry có giới hạn và cache dữ liệu khi chạy lớn.
- Không dùng dữ liệu mẫu này làm dữ liệu định giá chính thức nếu chưa kiểm chứng chất lượng và quyền sử dụng.

## 10. Hướng phát triển tiếp

- Thêm `raw_html/raw_json` cache theo source để debug parser.
- Thêm parser trang chi tiết cho Alonhadat/Mogi.
- Tách riêng `bedrooms`, `bathrooms`, `legal_status`, `seller_type`.
- Tích hợp Scrapling/Playwright cho nguồn render JS hoặc có anti-bot mềm.
- Tạo job định kỳ bằng Task Scheduler/cron và lưu output theo ngày.
