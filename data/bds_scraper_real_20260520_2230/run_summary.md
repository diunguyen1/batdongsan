# BDS Scraper Run Summary

Generated at: `2026-05-20T15:36:55.678109+00:00`
Total records: `195`

| Source | Status | Method | Records | Tested URLs | Notes |
|---|---|---|---:|---:|---|
| `batdongsan` | `partial` | `jina_markdown_fallback` | 45 | 12 | Direct requests returned Cloudflare 403 in this workspace. Use r.jina.ai Markdown fallback to collect public listing snippets. |
| `nhatot` | `ok` | `chotot_public_api` | 50 | 3 | Use public Chotot/Nha Tot JSON API; category cg=1000 is real estate. |
| `alonhadat` | `ok` | `html` | 50 | 3 | Parse HTML article.property-item; source exposes schema.org fields. Numeric pagination may trigger user verification, so the module samples public regional listing pages. |
| `muaban` | `blocked_or_no_records` | `html_or_jina_if_available` | 0 | 6 | Direct HTML and candidate API endpoints returned Cloudflare 403 in this workspace. r.jina.ai fallback returned only category/article text for tested URLs, not listing cards. Module keeps Muaban source configured, but does not fabricate records when public listing data is blocked. |
| `mogi` | `ok` | `html` | 50 | 4 | Parse HTML div.prop-info; fields available: title, address, attrs, price. |

## Field Fill Rate

| Source | Field | Filled | Rate |
|---|---|---:|---:|
| `batdongsan` | `title` | 45 | 1.0 |
| `batdongsan` | `price_text` | 35 | 0.7778 |
| `batdongsan` | `price_vnd` | 31 | 0.6889 |
| `batdongsan` | `area_m2` | 40 | 0.8889 |
| `batdongsan` | `address` | 7 | 0.1556 |
| `batdongsan` | `province` | 7 | 0.1556 |
| `batdongsan` | `district` | 0 | 0.0 |
| `batdongsan` | `property_type` | 0 | 0.0 |
| `batdongsan` | `posted_at` | 0 | 0.0 |
| `batdongsan` | `posted_date` | 0 | 0.0 |
| `batdongsan` | `url` | 45 | 1.0 |
| `batdongsan` | `description` | 0 | 0.0 |
| `nhatot` | `title` | 50 | 1.0 |
| `nhatot` | `price_text` | 50 | 1.0 |
| `nhatot` | `price_vnd` | 50 | 1.0 |
| `nhatot` | `area_m2` | 50 | 1.0 |
| `nhatot` | `address` | 50 | 1.0 |
| `nhatot` | `province` | 50 | 1.0 |
| `nhatot` | `district` | 50 | 1.0 |
| `nhatot` | `property_type` | 50 | 1.0 |
| `nhatot` | `posted_at` | 50 | 1.0 |
| `nhatot` | `posted_date` | 50 | 1.0 |
| `nhatot` | `url` | 50 | 1.0 |
| `nhatot` | `description` | 50 | 1.0 |
| `alonhadat` | `title` | 50 | 1.0 |
| `alonhadat` | `price_text` | 50 | 1.0 |
| `alonhadat` | `price_vnd` | 50 | 1.0 |
| `alonhadat` | `area_m2` | 0 | 0.0 |
| `alonhadat` | `address` | 50 | 1.0 |
| `alonhadat` | `province` | 50 | 1.0 |
| `alonhadat` | `district` | 50 | 1.0 |
| `alonhadat` | `property_type` | 50 | 1.0 |
| `alonhadat` | `posted_at` | 50 | 1.0 |
| `alonhadat` | `posted_date` | 50 | 1.0 |
| `alonhadat` | `url` | 50 | 1.0 |
| `alonhadat` | `description` | 50 | 1.0 |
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
| `mogi` | `title` | 50 | 1.0 |
| `mogi` | `price_text` | 50 | 1.0 |
| `mogi` | `price_vnd` | 50 | 1.0 |
| `mogi` | `area_m2` | 50 | 1.0 |
| `mogi` | `address` | 50 | 1.0 |
| `mogi` | `province` | 50 | 1.0 |
| `mogi` | `district` | 50 | 1.0 |
| `mogi` | `property_type` | 50 | 1.0 |
| `mogi` | `posted_at` | 0 | 0.0 |
| `mogi` | `posted_date` | 0 | 0.0 |
| `mogi` | `url` | 50 | 1.0 |
| `mogi` | `description` | 0 | 0.0 |
