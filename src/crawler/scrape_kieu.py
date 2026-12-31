import json
import re
import unicodedata
from pathlib import Path
import requests
from bs4 import BeautifulSoup

RAW_DIR = Path("data/raw")
OUTPUT_JSON = RAW_DIR / "truyen_kieu_raw.json"

URL = "https://vi.wikisource.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def normalize_text(s: str) -> str:
    """Normalize Unicode (NFC) and collapse all whitespace including non-breaking spaces."""
    s = unicodedata.normalize("NFC", s)
    s = s.replace("\xa0", " ").replace("\u200b", "")
    return " ".join(s.split()).strip()

def scrape_with_bs4(url: str) -> dict:
    """Scrape Truyện Kiều verse lines and footnotes from Wikisource using BeautifulSoup."""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    print(f"[DEBUG] HTTP Status: {resp.status_code} | HTML length: {len(resp.text)} chars")
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    # Pick the content div that actually contains the longest text
    candidates = soup.find_all("div", {"class": "mw-parser-output"})
    content_div = max(candidates, key=lambda d: len(d.get_text()), default=None)
    if not content_div:
        content_div = soup.find("div", {"id": "mw-content-text"})
    if not content_div:
        raise ValueError("Could not find main content container in HTML.")

    # Remove only inline noise tags (do NOT decompose ws-noexport/thumb containers)
    for tag in content_div.find_all(["sup", "style", "script"]):
        tag.decompose()

    # Extract footnotes before removing reference list from body text
    footnotes = []
    ref_list = content_div.find("ol", class_="references")
    if ref_list:
        for idx, li in enumerate(ref_list.find_all("li"), start=1):
            backlink = li.find("span", class_="mw-cite-backlink")
            if backlink:
                backlink.decompose()
            note_text = normalize_text(li.get_text(" "))
            if note_text:
                footnotes.append({"id": idx, "text": note_text})
        ref_list.decompose()

    # Extract all non-empty lines
    raw_lines = [normalize_text(line) for line in content_div.get_text("\n").splitlines()]
    raw_lines = [line for line in raw_lines if line]
    print(f"[DEBUG] Total raw text lines in page: {len(raw_lines)}")

    lines = []
    started = False

    for line in raw_lines:
        # Start collecting at the first verse line
        if not started:
            if re.search(r"trăm năm.*cõi người ta", line, flags=re.IGNORECASE):
                started = True
            else:
                continue

        # Strip leading margin line numbers (e.g., "5 ", "10 ")
        line = re.sub(r"^\d+[\.\)\s]+", "", line).strip()
        if not line or line.isdigit():
            continue

        # Keep valid lục bát lines (typically 4 to 12 words)
        if 4 <= len(line.split()) <= 12:
            lines.append(line)

    return {
        "source_url": url,
        "total_lines": len(lines),
        "total_footnotes": len(footnotes),
        "lines": lines,
        "footnotes": footnotes,
    }

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Scraping data from {URL} ...")
    data = scrape_with_bs4(URL)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(
        f"Done! Extracted {data['total_lines']} verse lines and "
        f"{data['total_footnotes']} footnotes -> Saved to: {OUTPUT_JSON}"
    )

if __name__ == "__main__":
    main()