from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from .sources import SOURCES


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

SCHEMA_FIELDS = [
    "listing_id",
    "content_hash",
    "source",
    "title",
    "price_text",
    "price_vnd",
    "area_m2",
    "address",
    "province",
    "district",
    "property_type",
    "posted_at",
    "posted_date",
    "posted_week",
    "url",
    "description",
    "scraped_at",
]

QUALITY_FIELDS = [
    "title",
    "price_text",
    "price_vnd",
    "area_m2",
    "address",
    "province",
    "district",
    "property_type",
    "posted_at",
    "posted_date",
    "posted_week",
    "url",
    "description",
]


@dataclass
class Listing:
    source: str
    title: str
    listing_id: str = ""
    content_hash: str = ""
    price_text: str = ""
    price_vnd: Optional[int] = None
    area_m2: Optional[float] = None
    address: str = ""
    province: str = ""
    district: str = ""
    property_type: str = ""
    posted_at: str = ""
    posted_date: str = ""
    posted_week: str = ""
    url: str = ""
    description: str = ""
    scraped_at: str = ""


@dataclass
class SourceResult:
    source: str
    requested_limit: int
    collected: int
    status: str
    method: str
    urls_tested: List[Dict[str, object]]
    notes: List[str]
    started_at: str = ""
    finished_at: str = ""


def clean_text(value: object) -> str:
    text = "" if value is None else str(value)
    return re.sub(r"\s+", " ", text).strip()


def parse_area(text: str) -> Optional[float]:
    match = re.search(r"([\d]+(?:[,.]\d+)?)\s*(?:m²|m2|m\b)", text, re.I)
    if not match:
        return None
    return float(match.group(1).replace(",", "."))


def parse_vnd(text: str) -> Optional[int]:
    normalized = clean_text(text).lower().replace(",", ".")
    if not normalized or "thỏa thuận" in normalized or "thoả thuận" in normalized:
        return None

    total = 0.0
    ty = re.search(r"([\d]+(?:\.\d+)?)\s*tỷ", normalized)
    trieu = re.search(r"([\d]+(?:\.\d+)?)\s*triệu", normalized)
    if ty:
        total += float(ty.group(1)) * 1_000_000_000
    if trieu:
        total += float(trieu.group(1)) * 1_000_000
    if total:
        return int(total)

    digits = re.sub(r"\D", "", normalized)
    return int(digits) if digits else None


def stable_hash(*parts: object, length: int = 16) -> str:
    text = "|".join(clean_text(part).lower() for part in parts if part not in ("", None))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length]


def extract_listing_id(source: str, url: str, fallback_hash: str) -> str:
    if url:
        match = re.search(r"(?:id|[-/])(\d{5,})(?:\.html?|$|-)", url, re.I)
        if match:
            return f"{source}:{match.group(1)}"
        return f"{source}:{stable_hash(url)}"
    return f"{source}:{fallback_hash}"


def normalize_posted_at(value: object) -> Tuple[str, str]:
    if value in ("", None):
        return "", ""
    if isinstance(value, (int, float)):
        timestamp = float(value)
        if timestamp > 10_000_000_000:
            timestamp = timestamp / 1000
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        return dt.isoformat(), dt.date().isoformat()

    text = clean_text(value)
    lowered = text.lower()
    local_today = datetime.now(timezone(timedelta(hours=7))).date()
    if "hôm nay" in lowered or "hom nay" in lowered:
        return text, local_today.isoformat()
    if "hôm qua" in lowered or "hom qua" in lowered:
        return text, (local_today - timedelta(days=1)).isoformat()
    relative_days = re.search(r"(\d+)\s*ngày\s*trước", lowered)
    if relative_days:
        return text, (local_today - timedelta(days=int(relative_days.group(1)))).isoformat()
    relative_weeks = re.search(r"(\d+)\s*tuần\s*trước", lowered)
    if relative_weeks:
        return text, (local_today - timedelta(days=int(relative_weeks.group(1)) * 7)).isoformat()
    relative_months = re.search(r"(\d+)\s*tháng\s*trước", lowered)
    if relative_months:
        return text, (local_today - timedelta(days=int(relative_months.group(1)) * 30)).isoformat()
    date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    if date_match:
        return text, date_match.group(1)

    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return text, dt.date().isoformat()
    except ValueError:
        return text, ""


def iso_week_from_date(value: str) -> str:
    if not value:
        return ""
    try:
        year, week, _ = datetime.fromisoformat(value).date().isocalendar()
        return f"{year}-W{week:02d}"
    except ValueError:
        return ""


def enrich_listing(item: Listing) -> Listing:
    item.posted_at, item.posted_date = normalize_posted_at(item.posted_at)
    item.posted_week = iso_week_from_date(item.posted_date)
    item.content_hash = stable_hash(
        item.source,
        item.title,
        item.price_text,
        item.area_m2,
        item.address,
        item.province,
        item.district,
    )
    item.listing_id = item.listing_id or extract_listing_id(item.source, item.url, item.content_hash)
    return item


class HttpClient:
    def __init__(self, delay: float = 0.7, retries: int = 2) -> None:
        self.delay = delay
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json;q=0.8,*/*;q=0.7",
            }
        )

    def get(self, url: str, **kwargs) -> requests.Response:
        timeout = kwargs.pop("timeout", 25)
        last_error: Optional[Exception] = None
        for attempt in range(self.retries + 1):
            time.sleep(self.delay)
            try:
                response = self.session.get(url, timeout=timeout, **kwargs)
                if response.status_code < 500:
                    return response
            except requests.RequestException as exc:
                last_error = exc
            if attempt < self.retries:
                time.sleep(min(2.0, self.delay * (attempt + 1)))
        if last_error:
            raise last_error
        return response

    def get_jina_markdown(self, url: str) -> requests.Response:
        # Double r.jina.ai prefix works better for Cloudflare-protected public pages in this workspace test.
        fallback_url = f"https://r.jina.ai/http://r.jina.ai/http://{url}"
        return self.get(fallback_url, timeout=35)


class RealEstateScraper:
    def __init__(self, limit: int = 50, delay: float = 0.7, retries: int = 2) -> None:
        self.limit = limit
        self.client = HttpClient(delay=delay, retries=retries)
        self.scraped_at = datetime.now(timezone.utc).isoformat()

    def scrape(self, source_key: str) -> Tuple[List[Listing], SourceResult]:
        if source_key == "alonhadat":
            return self.scrape_alonhadat()
        if source_key == "mogi":
            return self.scrape_mogi()
        if source_key == "nhatot":
            return self.scrape_nhatot()
        if source_key == "batdongsan":
            return self.scrape_batdongsan()
        if source_key == "muaban":
            return self.scrape_muaban()
        if source_key == "homedy":
            return self.scrape_homedy()
        raise ValueError(f"Unknown source: {source_key}")

    def scrape_alonhadat(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["alonhadat"]
        listings: List[Listing] = []
        tested = []
        notes = [
            "Parse HTML article.property-item; source exposes schema.org fields.",
            "Numeric pagination may trigger user verification, so the module samples public regional listing pages.",
        ]

        for url in config["start_urls"]:
            response = self.client.get(url)
            tested.append({"url": url, "status_code": response.status_code, "bytes": len(response.text)})
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            for item in soup.select("article.property-item"):
                link = item.select_one("a.link[href]")
                title = clean_text(item.select_one(".property-title").get_text(" ", strip=True) if item.select_one(".property-title") else "")
                if not title or not link:
                    continue
                price_node = item.select_one(".price [itemprop=price]")
                area_node = item.select_one(".area [itemprop=value]")
                desc_node = item.select_one(".brief")
                old_addr = item.select_one(".old-address span")
                new_addr = item.select_one(".new-address")
                province = clean_text(item.select_one("[itemprop=addressRegion]").get_text(" ", strip=True) if item.select_one("[itemprop=addressRegion]") else "")
                district = clean_text(item.select_one("[itemprop=addressLocality]").get_text(" ", strip=True) if item.select_one("[itemprop=addressLocality]") else "")
                posted = item.select_one("time[datetime]")
                listings.append(
                    Listing(
                        source="alonhadat",
                        title=title,
                        price_text=clean_text(price_node.get_text(" ", strip=True) if price_node else ""),
                        price_vnd=parse_vnd(price_node.get("content") if price_node and price_node.get("content") else price_node.get_text(" ", strip=True) if price_node else ""),
                        area_m2=parse_area(area_node.get_text(" ", strip=True) if area_node else ""),
                        address=clean_text(old_addr.get_text(" ", strip=True) if old_addr else new_addr.get_text(" ", strip=True) if new_addr else ""),
                        province=province,
                        district=district,
                        property_type="can-ban-nha-dat",
                        posted_at=posted.get("datetime", "") if posted else "",
                        url=urljoin(config["base_url"], link["href"]),
                        description=clean_text(desc_node.get_text(" ", strip=True).replace("<< Xem chi tiết >>", "") if desc_node else ""),
                        scraped_at=self.scraped_at,
                    )
                )
                if len(dedupe_listings(listings)) >= self.limit:
                    break
            if len(dedupe_listings(listings)) >= self.limit:
                break

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("alonhadat", listings, tested, notes)

    def scrape_mogi(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["mogi"]
        listings: List[Listing] = []
        tested = []
        notes = ["Parse HTML div.prop-info; fields available: title, address, attrs, price."]

        for url in config["start_urls"]:
            response = self.client.get(url)
            tested.append({"url": url, "status_code": response.status_code, "bytes": len(response.text)})
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            for item in soup.select(".prop-info"):
                link = item.select_one("a.link-overlay[href]")
                title_node = item.select_one(".prop-title")
                if not link or not title_node:
                    continue
                attrs = [clean_text(li.get_text(" ", strip=True)) for li in item.select(".prop-attr li")]
                address = clean_text(item.select_one(".prop-addr").get_text(" ", strip=True) if item.select_one(".prop-addr") else "")
                posted_node = item.select_one("time[datetime], .prop-date, .prop-created, .date")
                district, province = self._split_address(address)
                url_abs = link["href"] if link["href"].startswith("http") else urljoin(config["base_url"], link["href"])
                listings.append(
                    Listing(
                        source="mogi",
                        title=clean_text(title_node.get_text(" ", strip=True)),
                        price_text=clean_text(item.select_one(".price").get_text(" ", strip=True) if item.select_one(".price") else ""),
                        price_vnd=parse_vnd(item.select_one(".price").get_text(" ", strip=True) if item.select_one(".price") else ""),
                        area_m2=parse_area(" ".join(attrs)),
                        address=address,
                        province=province,
                        district=district,
                        property_type=self._mogi_type_from_url(url_abs),
                        posted_at=posted_node.get("datetime", "") if posted_node and posted_node.get("datetime") else clean_text(posted_node.get_text(" ", strip=True) if posted_node else ""),
                        url=url_abs,
                        description="",
                        scraped_at=self.scraped_at,
                    )
                )
                if len(dedupe_listings(listings)) >= self.limit:
                    break
            if len(dedupe_listings(listings)) >= self.limit:
                break

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("mogi", listings, tested, notes)

    def scrape_nhatot(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["nhatot"]
        listings: List[Listing] = []
        tested = []
        notes = ["Use public Chotot/Nha Tot JSON API; category cg=1000 is real estate."]

        offset = 0
        while len(dedupe_listings(listings)) < self.limit and offset < 300:
            params = {"cg": "1000", "limit": "20", "o": str(offset), "st": "s,k"}
            response = self.client.get(config["api_url"], params=params, headers={"Accept": "application/json"})
            tested.append({"url": response.url, "status_code": response.status_code, "bytes": len(response.text)})
            if response.status_code != 200:
                notes.append(f"API returned {response.status_code} at offset {offset}.")
                break
            data = response.json()
            ads = data.get("ads", [])
            if not ads:
                break
            for ad in ads:
                title = clean_text(ad.get("subject"))
                if not title:
                    continue
                district = clean_text(ad.get("area_name"))
                province = clean_text(ad.get("region_name") or ad.get("region_name_v3"))
                ward = clean_text(ad.get("ward_name") or ad.get("ward_name_v3"))
                address = ", ".join(x for x in [ward, district, province] if x)
                ad_id = ad.get("ad_id") or ad.get("list_id")
                posted_value = ad.get("list_time") or ad.get("date")
                listings.append(
                    Listing(
                        source="nhatot",
                        title=title,
                        price_text=clean_text(ad.get("price_string") or ad.get("price")),
                        price_vnd=int(ad["price"]) if isinstance(ad.get("price"), int) else parse_vnd(str(ad.get("price_string", ""))),
                        area_m2=float(ad["size"]) if isinstance(ad.get("size"), (int, float)) else parse_area(str(ad.get("size", ""))),
                        address=address,
                        province=province,
                        district=district,
                        property_type=clean_text(ad.get("category_name") or ad.get("land_type")),
                        posted_at=posted_value,
                        url=f"https://www.nhatot.com/{ad_id}.htm" if ad_id else "",
                        description=clean_text(ad.get("body")),
                        scraped_at=self.scraped_at,
                    )
                )
                if len(dedupe_listings(listings)) >= self.limit:
                    break
            offset += 20

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("nhatot", listings, tested, notes)

    def scrape_batdongsan(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["batdongsan"]
        listings: List[Listing] = []
        tested = []
        notes = [
            "Direct requests returned Cloudflare 403 in this workspace.",
            "Use r.jina.ai Markdown fallback to collect public listing snippets.",
        ]
        seen = set()

        for original_url in config["start_urls"]:
            direct = self.client.get(original_url)
            tested.append({"url": original_url, "status_code": direct.status_code, "bytes": len(direct.text), "mode": "direct"})
            response = direct
            text = direct.text
            if direct.status_code == 403 or "Just a moment" in direct.text:
                response = self.client.get_jina_markdown(original_url)
                text = response.text
                tested.append({"url": response.url, "status_code": response.status_code, "bytes": len(text), "mode": "jina"})
            if response.status_code != 200:
                continue

            for line in text.splitlines():
                if "](https://batdongsan.com.vn/" not in line or "###" not in line:
                    continue
                parsed = self._parse_batdongsan_line(line)
                if not parsed or parsed.url in seen:
                    continue
                parsed.scraped_at = self.scraped_at
                listings.append(parsed)
                seen.add(parsed.url)
                if len(listings) >= self.limit:
                    break
            if len(listings) >= self.limit:
                break

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("batdongsan", listings, tested, notes)

    def scrape_muaban(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["muaban"]
        listings: List[Listing] = []
        tested = []
        notes = [
            "Direct HTML and candidate API endpoints returned Cloudflare 403 in this workspace.",
            "r.jina.ai fallback returned only category/article text for tested URLs, not listing cards.",
            "Module keeps Muaban source configured, but does not fabricate records when public listing data is blocked.",
        ]

        candidates = list(config["start_urls"]) + [
            "https://api.muaban.net/v1/listing?limit=20",
            "https://muaban.net/api/listing?limit=20",
        ]
        for url in candidates:
            response = self.client.get(url)
            tested.append({"url": url, "status_code": response.status_code, "bytes": len(response.text), "mode": "direct"})
            if response.status_code == 200 and "Just a moment" not in response.text:
                soup = BeautifulSoup(response.text, "html.parser")
                # Kept intentionally broad; currently no listing cards are visible from this environment.
                for link in soup.find_all("a", href=True):
                    title = clean_text(link.get_text(" ", strip=True))
                    href = link["href"]
                    if title and "/bat-dong-san/" in href:
                        listings.append(
                            Listing(
                                source="muaban",
                                title=title,
                                url=urljoin(config["base_url"], href),
                                scraped_at=self.scraped_at,
                            )
                        )
                    if len(listings) >= self.limit:
                        break
            if len(listings) >= self.limit:
                break

        for url in config["start_urls"]:
            response = self.client.get_jina_markdown(url)
            tested.append({"url": response.url, "status_code": response.status_code, "bytes": len(response.text), "mode": "jina"})

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("muaban", listings, tested, notes)

    def scrape_homedy(self) -> Tuple[List[Listing], SourceResult]:
        config = SOURCES["homedy"]
        listings: List[Listing] = []
        tested = []
        notes = ["Parse public HTML div.product-item; fields available: source id, title, price, area, address, posted time."]

        for url in config["start_urls"]:
            response = self.client.get(url)
            tested.append({"url": url, "status_code": response.status_code, "bytes": len(response.text)})
            if response.status_code != 200:
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            for item in soup.select("div.product-item"):
                link = item.select_one("a.title[href]") or item.select_one("a.thumb-image[href]")
                title = clean_text(link.get("title") if link and link.get("title") else link.get_text(" ", strip=True) if link else "")
                if not title or not link:
                    continue
                price_text = clean_text(item.select_one(".price").get_text(" ", strip=True) if item.select_one(".price") else "")
                area_text = clean_text(item.select_one(".acreage").get_text(" ", strip=True) if item.select_one(".acreage") else "")
                address_node = item.select_one(".address")
                address = clean_text(address_node.get("title") if address_node and address_node.get("title") else address_node.get_text(" ", strip=True) if address_node else "")
                district, province = self._split_address(address)
                posted_node = item.select_one(".time")
                save_node = item.select_one("[data-id]")
                homedy_id = clean_text(save_node.get("data-id") if save_node else "")
                url_abs = urljoin(config["base_url"], link["href"])
                listings.append(
                    Listing(
                        source="homedy",
                        title=title,
                        listing_id=f"homedy:{homedy_id}" if homedy_id else "",
                        price_text=price_text,
                        price_vnd=parse_vnd(price_text),
                        area_m2=parse_area(area_text),
                        address=address,
                        province=province,
                        district=district,
                        property_type=self._homedy_type_from_url(url_abs),
                        posted_at=clean_text(posted_node.get_text(" ", strip=True) if posted_node else ""),
                        url=url_abs,
                        description=clean_text(item.select_one(".description").get_text(" ", strip=True) if item.select_one(".description") else ""),
                        scraped_at=self.scraped_at,
                    )
                )
                if len(dedupe_listings(listings)) >= self.limit:
                    break
            if len(dedupe_listings(listings)) >= self.limit:
                break

        listings = dedupe_listings(listings)[: self.limit]
        return listings, self._result("homedy", listings, tested, notes)

    def _parse_batdongsan_line(self, line: str) -> Optional[Listing]:
        url_match = re.search(r"\]\((https://batdongsan\.com\.vn/[^)\s]+)(?:\s+\"([^\"]+)\")?", line)
        if not url_match:
            return None
        url = url_match.group(1).strip()
        title_attr = clean_text(url_match.group(2) or "")
        if "/nha-dat-ban" in url:
            return None
        title_match = re.search(r"###\s*(.*?)\]\(", line)
        if not title_match:
            return None
        text = re.sub(r"\[[^\]]*Image[^\]]*\]\([^)]*\)", " ", title_match.group(1))
        text = re.sub(r"\[[^\]]*Video[^\]]*\]\([^)]*\)", " ", text)
        text = clean_text(text)
        if not text:
            return None

        title = title_attr or text
        after_title = ""
        if title_attr and title_attr in text:
            after_title = text.split(title_attr, 1)[1]
        elif "###" in text:
            after_title = text.split("###", 1)[-1]

        area = parse_area(text)
        price_text = ""
        location = ""
        details = [clean_text(part) for part in after_title.split("·") if clean_text(part)]
        for part in details[:4]:
            if not price_text and ("tỷ" in part.lower() or "triệu" in part.lower() or "thỏa thuận" in part.lower() or "thoả thuận" in part.lower()):
                price_text = part
            if area is None:
                area = parse_area(part)
        for part in details:
            has_letters = re.search(r"[A-Za-zÀ-ỹ]", part) is not None
            looks_metric = bool(re.search(r"tr/m|tỷ|triệu|PN|WC|m²|m2", part, re.I))
            if has_letters and not looks_metric and len(part) <= 80:
                location = part
                break

        province = location
        return Listing(
            source="batdongsan",
            title=clean_text(title),
            price_text=price_text,
            price_vnd=parse_vnd(price_text),
            area_m2=area,
            address=location,
            province=province,
            property_type=self._mogi_type_from_url(url),
            url=url,
        )

    def _mogi_type_from_url(self, url: str) -> str:
        match = re.search(r"/(mua-[^/]+)/", url)
        return match.group(1) if match else ""

    def _homedy_type_from_url(self, url: str) -> str:
        match = re.search(r"/(ban-[^/]+?)(?:-[a-z]+-|/)", url)
        return match.group(1) if match else "ban-nha-dat"

    def _split_address(self, address: str) -> Tuple[str, str]:
        parts = [p.strip() for p in address.split(",") if p.strip()]
        if len(parts) >= 2:
            return parts[-2], parts[-1]
        if len(parts) == 1:
            return "", parts[0]
        return "", ""

    def _result(self, source_key: str, listings: List[Listing], tested: List[Dict[str, object]], notes: List[str]) -> SourceResult:
        config = SOURCES[source_key]
        return SourceResult(
            source=source_key,
            requested_limit=self.limit,
            collected=len(listings),
            status="ok" if len(listings) >= self.limit else "partial" if listings else "blocked_or_no_records",
            method=config["method"],
            urls_tested=tested,
            notes=notes,
            started_at=self.scraped_at,
            finished_at=datetime.now(timezone.utc).isoformat(),
        )


def dedupe_listings(listings: List[Listing]) -> List[Listing]:
    seen = set()
    unique: List[Listing] = []
    for item in listings:
        enrich_listing(item)
        key = item.listing_id or item.content_hash or item.url or f"{item.source}:{item.title}:{item.address}"
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def summarize_quality(listings_by_source: Dict[str, List[Listing]], results: List[SourceResult]) -> Dict[str, object]:
    summary: Dict[str, object] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": sum(len(items) for items in listings_by_source.values()),
        "sources": {},
    }
    result_by_source = {result.source: result for result in results}
    for source, listings in listings_by_source.items():
        rows = [asdict(item) for item in listings]
        filled = {}
        for field in QUALITY_FIELDS:
            if not rows:
                filled[field] = {"count": 0, "rate": 0.0}
                continue
            count = sum(1 for row in rows if row.get(field) not in ("", None))
            filled[field] = {"count": count, "rate": round(count / len(rows), 4)}
        summary["sources"][source] = {
            "records": len(rows),
            "status": result_by_source[source].status if source in result_by_source else "unknown",
            "method": result_by_source[source].method if source in result_by_source else "",
            "field_fill": filled,
        }
    return summary


def write_markdown_summary(output_dir: Path, summary: Dict[str, object], results: List[SourceResult]) -> None:
    lines = [
        "# BDS Scraper Run Summary",
        "",
        f"Generated at: `{summary['generated_at']}`",
        f"Total records: `{summary['total_records']}`",
        "",
        "| Source | Status | Method | Records | Tested URLs | Notes |",
        "|---|---|---|---:|---:|---|",
    ]
    source_summary = summary["sources"]
    for result in results:
        notes = " ".join(result.notes)
        records = source_summary.get(result.source, {}).get("records", result.collected)
        lines.append(
            f"| `{result.source}` | `{result.status}` | `{result.method}` | {records} | "
            f"{len(result.urls_tested)} | {notes} |"
        )
    lines.extend(
        [
            "",
            "## Field Fill Rate",
            "",
            "| Source | Field | Filled | Rate |",
            "|---|---|---:|---:|",
        ]
    )
    for source, item in source_summary.items():
        for field, stats in item["field_fill"].items():
            lines.append(f"| `{source}` | `{field}` | {stats['count']} | {stats['rate']} |")
    (output_dir / "run_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_outputs(output_dir: Path, listings_by_source: Dict[str, List[Listing]], results: List[SourceResult]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    all_rows: List[Dict[str, object]] = []

    for source, listings in listings_by_source.items():
        rows = [asdict(item) for item in listings]
        all_rows.extend(rows)
        (output_dir / f"{source}_sample.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        with (output_dir / f"{source}_sample.csv").open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=SCHEMA_FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    (output_dir / "all_sources_sample.json").write_text(json.dumps(all_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    with (output_dir / "all_sources_sample.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=SCHEMA_FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)

    (output_dir / "test_results.json").write_text(
        json.dumps([asdict(result) for result in results], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    summary = summarize_quality(listings_by_source, results)
    (output_dir / "run_manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown_summary(output_dir, summary, results)


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Scrape public Vietnamese real-estate listing samples.")
    parser.add_argument("--limit", type=int, default=50, help="Target records per source.")
    parser.add_argument("--output-dir", default="data/bds_scraper_samples", help="Directory for CSV/JSON outputs.")
    parser.add_argument("--sources", nargs="*", default=list(SOURCES.keys()), help="Source keys to scrape.")
    parser.add_argument("--delay", type=float, default=0.7, help="Delay between requests, in seconds.")
    parser.add_argument("--retries", type=int, default=2, help="Retry count for transient request failures.")
    parser.add_argument("--list-sources", action="store_true", help="Print available source keys and exit.")
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.list_sources:
        for key, config in SOURCES.items():
            print(f"{key}: {config['name']} ({config['method']})")
        return 0

    unknown_sources = [source for source in args.sources if source not in SOURCES]
    if unknown_sources:
        parser.error(f"Unknown source(s): {', '.join(unknown_sources)}")

    scraper = RealEstateScraper(limit=args.limit, delay=args.delay, retries=args.retries)
    listings_by_source: Dict[str, List[Listing]] = {}
    results: List[SourceResult] = []

    for source in args.sources:
        listings, result = scraper.scrape(source)
        listings_by_source[source] = listings
        results.append(result)
        print(f"{source}: collected {len(listings)}/{args.limit} ({result.status})")

    write_outputs(Path(args.output_dir), listings_by_source, results)
    print(f"Wrote outputs to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
