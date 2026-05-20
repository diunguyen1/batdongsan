# BDS Scraper Run Summary

Generated at: `2026-05-20T15:42:22.302840+00:00`
Total records: `380`

| Source | Status | Method | Records | Tested URLs | Notes |
|---|---|---|---:|---:|---|
| `batdongsan` | `partial` | `jina_markdown_fallback` | 90 | 12 | Direct requests returned Cloudflare 403 in this workspace. Use r.jina.ai Markdown fallback to collect public listing snippets. |
| `nhatot` | `ok` | `chotot_public_api` | 100 | 5 | Use public Chotot/Nha Tot JSON API; category cg=1000 is real estate. |
| `alonhadat` | `ok` | `html` | 100 | 6 | Parse HTML article.property-item; source exposes schema.org fields. Numeric pagination may trigger user verification, so the module samples public regional listing pages. |
| `muaban` | `blocked_or_no_records` | `html_or_jina_if_available` | 0 | 6 | Direct HTML and candidate API endpoints returned Cloudflare 403 in this workspace. r.jina.ai fallback returned only category/article text for tested URLs, not listing cards. Module keeps Muaban source configured, but does not fabricate records when public listing data is blocked. |
| `mogi` | `partial` | `html` | 90 | 6 | Parse HTML div.prop-info; fields available: title, address, attrs, price. |

## Field Fill Rate

| Source | Field | Filled | Rate |
|---|---|---:|---:|
| `batdongsan` | `title` | 90 | 1.0 |
| `batdongsan` | `price_text` | 77 | 0.8556 |
| `batdongsan` | `price_vnd` | 59 | 0.6556 |
| `batdongsan` | `area_m2` | 85 | 0.9444 |
| `batdongsan` | `address` | 24 | 0.2667 |
| `batdongsan` | `province` | 24 | 0.2667 |
| `batdongsan` | `district` | 0 | 0.0 |
| `batdongsan` | `property_type` | 0 | 0.0 |
| `batdongsan` | `posted_at` | 0 | 0.0 |
| `batdongsan` | `posted_date` | 0 | 0.0 |
| `batdongsan` | `url` | 90 | 1.0 |
| `batdongsan` | `description` | 0 | 0.0 |
| `nhatot` | `title` | 100 | 1.0 |
| `nhatot` | `price_text` | 100 | 1.0 |
| `nhatot` | `price_vnd` | 100 | 1.0 |
| `nhatot` | `area_m2` | 100 | 1.0 |
| `nhatot` | `address` | 100 | 1.0 |
| `nhatot` | `province` | 100 | 1.0 |
| `nhatot` | `district` | 100 | 1.0 |
| `nhatot` | `property_type` | 100 | 1.0 |
| `nhatot` | `posted_at` | 100 | 1.0 |
| `nhatot` | `posted_date` | 100 | 1.0 |
| `nhatot` | `url` | 100 | 1.0 |
| `nhatot` | `description` | 100 | 1.0 |
| `alonhadat` | `title` | 100 | 1.0 |
| `alonhadat` | `price_text` | 100 | 1.0 |
| `alonhadat` | `price_vnd` | 100 | 1.0 |
| `alonhadat` | `area_m2` | 0 | 0.0 |
| `alonhadat` | `address` | 100 | 1.0 |
| `alonhadat` | `province` | 100 | 1.0 |
| `alonhadat` | `district` | 100 | 1.0 |
| `alonhadat` | `property_type` | 100 | 1.0 |
| `alonhadat` | `posted_at` | 100 | 1.0 |
| `alonhadat` | `posted_date` | 100 | 1.0 |
| `alonhadat` | `url` | 100 | 1.0 |
| `alonhadat` | `description` | 100 | 1.0 |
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
| `mogi` | `title` | 90 | 1.0 |
| `mogi` | `price_text` | 90 | 1.0 |
| `mogi` | `price_vnd` | 90 | 1.0 |
| `mogi` | `area_m2` | 90 | 1.0 |
| `mogi` | `address` | 90 | 1.0 |
| `mogi` | `province` | 90 | 1.0 |
| `mogi` | `district` | 90 | 1.0 |
| `mogi` | `property_type` | 90 | 1.0 |
| `mogi` | `posted_at` | 0 | 0.0 |
| `mogi` | `posted_date` | 0 | 0.0 |
| `mogi` | `url` | 90 | 1.0 |
| `mogi` | `description` | 0 | 0.0 |
