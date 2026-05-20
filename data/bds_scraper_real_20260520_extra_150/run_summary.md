# BDS Scraper Run Summary

Generated at: `2026-05-20T15:57:30.486436+00:00`
Total records: `588`

| Source | Status | Method | Records | Tested URLs | Notes |
|---|---|---|---:|---:|---|
| `batdongsan` | `partial` | `jina_markdown_fallback` | 138 | 24 | Direct requests returned Cloudflare 403 in this workspace. Use r.jina.ai Markdown fallback to collect public listing snippets. |
| `nhatot` | `ok` | `chotot_public_api` | 150 | 8 | Use public Chotot/Nha Tot JSON API; category cg=1000 is real estate. |
| `alonhadat` | `ok` | `html` | 150 | 9 | Parse HTML article.property-item; source exposes schema.org fields. Numeric pagination may trigger user verification, so the module samples public regional listing pages. |
| `muaban` | `blocked_or_no_records` | `html_or_jina_if_available` | 0 | 6 | Direct HTML and candidate API endpoints returned Cloudflare 403 in this workspace. r.jina.ai fallback returned only category/article text for tested URLs, not listing cards. Module keeps Muaban source configured, but does not fabricate records when public listing data is blocked. |
| `mogi` | `ok` | `html` | 150 | 10 | Parse HTML div.prop-info; fields available: title, address, attrs, price. |

## Field Fill Rate

| Source | Field | Filled | Rate |
|---|---|---:|---:|
| `batdongsan` | `title` | 138 | 1.0 |
| `batdongsan` | `price_text` | 121 | 0.8768 |
| `batdongsan` | `price_vnd` | 93 | 0.6739 |
| `batdongsan` | `area_m2` | 133 | 0.9638 |
| `batdongsan` | `address` | 43 | 0.3116 |
| `batdongsan` | `province` | 43 | 0.3116 |
| `batdongsan` | `district` | 0 | 0.0 |
| `batdongsan` | `property_type` | 0 | 0.0 |
| `batdongsan` | `posted_at` | 0 | 0.0 |
| `batdongsan` | `posted_date` | 0 | 0.0 |
| `batdongsan` | `url` | 138 | 1.0 |
| `batdongsan` | `description` | 0 | 0.0 |
| `nhatot` | `title` | 150 | 1.0 |
| `nhatot` | `price_text` | 150 | 1.0 |
| `nhatot` | `price_vnd` | 150 | 1.0 |
| `nhatot` | `area_m2` | 150 | 1.0 |
| `nhatot` | `address` | 150 | 1.0 |
| `nhatot` | `province` | 150 | 1.0 |
| `nhatot` | `district` | 150 | 1.0 |
| `nhatot` | `property_type` | 150 | 1.0 |
| `nhatot` | `posted_at` | 150 | 1.0 |
| `nhatot` | `posted_date` | 150 | 1.0 |
| `nhatot` | `url` | 150 | 1.0 |
| `nhatot` | `description` | 150 | 1.0 |
| `alonhadat` | `title` | 150 | 1.0 |
| `alonhadat` | `price_text` | 150 | 1.0 |
| `alonhadat` | `price_vnd` | 150 | 1.0 |
| `alonhadat` | `area_m2` | 0 | 0.0 |
| `alonhadat` | `address` | 150 | 1.0 |
| `alonhadat` | `province` | 150 | 1.0 |
| `alonhadat` | `district` | 150 | 1.0 |
| `alonhadat` | `property_type` | 150 | 1.0 |
| `alonhadat` | `posted_at` | 150 | 1.0 |
| `alonhadat` | `posted_date` | 150 | 1.0 |
| `alonhadat` | `url` | 150 | 1.0 |
| `alonhadat` | `description` | 150 | 1.0 |
| `muaban` | `title` | 0 | 0.0 |
| `muaban` | `price_text` | 0 | 0.0 |
| `muaban` | `price_vnd` | 0 | 0.0 |
| `muaban` | `area_m2` | 0 | 0.0 |
| `muaban` | `address` | 0 | 0.0 |
| `muaban` | `province` | 0 | 0.0 |
| `muaban` | `district` | 0 | 0.0 |
| `muaban` | `property_type` | 0 | 0.0 |
| `muaban` | `posted_at` | 0 | 0.0 |
| `muaban` | `posted_date` | 0 | 0.0 |
| `muaban` | `url` | 0 | 0.0 |
| `muaban` | `description` | 0 | 0.0 |
| `mogi` | `title` | 150 | 1.0 |
| `mogi` | `price_text` | 150 | 1.0 |
| `mogi` | `price_vnd` | 150 | 1.0 |
| `mogi` | `area_m2` | 150 | 1.0 |
| `mogi` | `address` | 150 | 1.0 |
| `mogi` | `province` | 150 | 1.0 |
| `mogi` | `district` | 150 | 1.0 |
| `mogi` | `property_type` | 150 | 1.0 |
| `mogi` | `posted_at` | 0 | 0.0 |
| `mogi` | `posted_date` | 0 | 0.0 |
| `mogi` | `url` | 150 | 1.0 |
| `mogi` | `description` | 0 | 0.0 |
