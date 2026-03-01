import html as html_lib
import json
import random
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

with open("raw.txt", "r", encoding="utf-8") as file:
    data = file.read()

data2 = json.loads(data)

ids = []
for i in data2["body"]["works"]:
    ids.append(i["id"])
    print(str(i["id"]))

wayback_base = "https://web.archive.org/web/"
wayback_cdx = "https://web.archive.org/cdx/search/cdx"
wayback_urls = []
img_master = []

# Tuning knobs for Wayback rate limiting
REQUEST_GAP_SECONDS = 1.2
REQUEST_TIMEOUT = 30
MAX_RETRIES = 5
BACKOFF_BASE_SECONDS = 1.5

session = requests.Session()
session.headers.update({"User-Agent": "PixArchive/2.0 (+https://github.com/Zeesat/Pix-Archive)"})
_last_request_at = 0.0


class NonRetriableRequestError(Exception):
    def __init__(self, status_code, url):
        self.status_code = status_code
        self.url = url
        super().__init__(f"HTTP {status_code} for {url}")


def _throttle():
    global _last_request_at
    now = time.monotonic()
    elapsed = now - _last_request_at
    if elapsed < REQUEST_GAP_SECONDS:
        time.sleep(REQUEST_GAP_SECONDS - elapsed)
    _last_request_at = time.monotonic()


def _retry_delay(attempt, response=None):
    if response is not None:
        retry_after = response.headers.get("Retry-After")
        if retry_after and retry_after.isdigit():
            return max(float(retry_after), 1.0)
    return BACKOFF_BASE_SECONDS * (2 ** (attempt - 1)) + random.uniform(0.0, 0.5)


def request_with_retry(url, params=None, timeout=REQUEST_TIMEOUT, expect_json=False):
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        response = None
        try:
            _throttle()
            response = session.get(url, params=params, timeout=timeout)

            if 400 <= response.status_code < 500 and response.status_code != 429:
                raise NonRetriableRequestError(response.status_code, url)

            if response.status_code == 429 or 500 <= response.status_code < 600:
                delay = _retry_delay(attempt, response=response)
                print(
                    f"[retry {attempt}/{MAX_RETRIES}] {response.status_code} from {url}. "
                    f"Sleeping {delay:.1f}s"
                )
                time.sleep(delay)
                continue

            response.raise_for_status()
            return response.json() if expect_json else response.text

        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt == MAX_RETRIES:
                break
            delay = _retry_delay(attempt, response=response)
            print(
                f"[retry {attempt}/{MAX_RETRIES}] Request error for {url}: {exc}. "
                f"Sleeping {delay:.1f}s"
            )
            time.sleep(delay)

    raise RuntimeError(f"Request failed after {MAX_RETRIES} retries for {url}: {last_error}")


def build_wayback_url(target_url, timestamp=None):
    if timestamp:
        return f"{wayback_base}{timestamp}/{target_url}"
    return f"{wayback_base}{target_url}"


def find_snapshot_via_cdx(target_url):
    data = request_with_retry(
        wayback_cdx,
        params={
            "url": target_url,
            "output": "json",
            "fl": "timestamp,original,statuscode",
            "filter": "statuscode:200",
            "limit": "1",
            "sort": "reverse",
        },
        timeout=60,
        expect_json=True,
    )

    if not isinstance(data, list) or len(data) < 2:
        return None

    row = data[1]
    if not row or len(row) < 1:
        return None

    timestamp = str(row[0]).strip()
    if not timestamp or not timestamp.isdigit():
        return None

    return build_wayback_url(target_url, timestamp=timestamp)


def extract_pximg_urls(html):
    # Normalize escaped JSON/HTML entities before regex matching.
    normalized_text = html.replace("\\/", "/")
    normalized_text = html_lib.unescape(normalized_text)
    raw_urls = re.findall(r"https?://i\.pximg\.net[^\s\"'<>]+", normalized_text)
    normalized = set()

    for raw in raw_urls:
        # Clean trailing punctuation/separators from inline JSON text.
        url = raw.rstrip(",;)]}")
        if "&" in url:
            url = url.split("&", 1)[0]
        normalized.add(url)

    return sorted(normalized)


def filter_urls_by_artwork_code(urls, artwork_id):
    code = str(artwork_id)
    return [url for url in urls if code in url]


def pick_best_url(artwork_id, extracted_urls, illust_urls=None):
    code = str(artwork_id)
    illust_urls = illust_urls or {}

    original_url = illust_urls.get("original")
    if original_url and code in original_url:
        return original_url, "Original"

    regular_url = illust_urls.get("regular")
    if regular_url and code in regular_url:
        return regular_url, "Regular"

    if not extracted_urls:
        return None, "No Match"

    def rank(url):
        if "img-original" in url:
            return (0, len(url), url)
        if "master1200" in url:
            return (1, len(url), url)
        return (2, len(url), url)

    return min(extracted_urls, key=rank), "Fallback"


def get_snapshot():
    for artwork_id in ids:
        url = f"https://www.pixiv.net/en/artworks/{artwork_id}"
        try:
            wayback_urls.append([build_wayback_url(url), artwork_id, url])
        except Exception as exc:
            print(f"Failed to build wayback URL for {artwork_id}: {exc}")
            wayback_urls.append([build_wayback_url(url), artwork_id, url])


def cek_wayback():
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    summary_path = output_dir / "data_read.txt"
    summary_path.touch(exist_ok=True)

    def append_summary(item):
        with open(summary_path, "a", encoding="utf-8") as file:
            file.write(f"{item[0]} - {item[1]} - {item[2]} - {item[3]} - {item[4]}\n")
            file.flush()

    for index, snapshot in enumerate(wayback_urls):
        artwork_id = snapshot[1]
        snapshot_url = snapshot[0]
        source_url = snapshot[2]
        pagecount = 0

        try:
            print(snapshot_url)
            html = request_with_retry(snapshot_url, timeout=REQUEST_TIMEOUT, expect_json=False)
            soup = BeautifulSoup(html, "html.parser")
            illust_urls = {}

            try:
                meta_tag = soup.find("meta", id="meta-preload-data")
                if meta_tag and "content" in meta_tag.attrs:
                    meta = json.loads(meta_tag["content"])
                    illust = meta.get("illust", {}).get(str(artwork_id), {})
                    pagecount = illust.get("pageCount", 0)
                    illust_urls = illust.get("urls", {})
            except Exception:
                pagecount = 0

            pximg_urls = extract_pximg_urls(html)
            pximg_urls = filter_urls_by_artwork_code(pximg_urls, artwork_id)

            best_url, selected_as = pick_best_url(artwork_id, pximg_urls, illust_urls)

            if best_url:
                with open(output_dir / f"{artwork_id}.txt", "w", encoding="utf-8") as file:
                    file.write("\n".join(pximg_urls))
                item = [ids[index], best_url, pagecount, True, f"{selected_as}; Found {len(pximg_urls)} i.pximg URLs"]
                img_master.append(item)
                append_summary(item)
            else:
                item = [ids[index], None, pagecount, False, "No matching i.pximg URL for artwork code"]
                img_master.append(item)
                append_summary(item)

        except NonRetriableRequestError as exc:
            if exc.status_code == 404:
                fallback_url = find_snapshot_via_cdx(source_url)
                if fallback_url:
                    try:
                        print(f"[{artwork_id}] Retry with CDX snapshot: {fallback_url}")
                        print(fallback_url)
                        html = request_with_retry(fallback_url, timeout=REQUEST_TIMEOUT, expect_json=False)
                        soup = BeautifulSoup(html, "html.parser")
                        illust_urls = {}

                        try:
                            meta_tag = soup.find("meta", id="meta-preload-data")
                            if meta_tag and "content" in meta_tag.attrs:
                                meta = json.loads(meta_tag["content"])
                                illust = meta.get("illust", {}).get(str(artwork_id), {})
                                pagecount = illust.get("pageCount", 0)
                                illust_urls = illust.get("urls", {})
                        except Exception:
                            pagecount = 0

                        pximg_urls = extract_pximg_urls(html)
                        pximg_urls = filter_urls_by_artwork_code(pximg_urls, artwork_id)
                        best_url, selected_as = pick_best_url(artwork_id, pximg_urls, illust_urls)

                        if best_url:
                            with open(output_dir / f"{artwork_id}.txt", "w", encoding="utf-8") as file:
                                file.write("\n".join(pximg_urls))
                            item = [ids[index], best_url, pagecount, True, f"{selected_as}; Found {len(pximg_urls)} i.pximg URLs"]
                        else:
                            item = [ids[index], None, pagecount, False, "No matching i.pximg URL for artwork code"]
                        img_master.append(item)
                        append_summary(item)
                        continue
                    except Exception:
                        pass

            with open(output_dir / f"snapshot_error_{index}.txt", "w", encoding="utf-8") as file:
                file.write(str(snapshot_url))
            item = [ids[index], None, pagecount, False, "No Snapshot 2"]
            img_master.append(item)
            append_summary(item)
        except Exception:
            try:
                html = request_with_retry(snapshot_url, timeout=REQUEST_TIMEOUT, expect_json=False)
                soup = BeautifulSoup(html, "html.parser")

                print(snapshot_url)
                with open(output_dir / f"soup_error_{index}.txt", "w", encoding="utf-8") as file:
                    file.write(str(soup))
                item = [ids[index], None, pagecount, False, "No Snapshot 1"]
                img_master.append(item)
                append_summary(item)
            except Exception:
                with open(output_dir / f"snapshot_error_{index}.txt", "w", encoding="utf-8") as file:
                    file.write(str(snapshot_url))
                item = [ids[index], None, pagecount, False, "No Snapshot 2"]
                img_master.append(item)
                append_summary(item)

    print(img_master)
    with open(output_dir / "data.txt", "w", encoding="utf-8") as file:
        file.write(str(img_master))


get_snapshot()
print(wayback_urls)

cek_wayback()
