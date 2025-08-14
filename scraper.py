import argparse
import os
import sys
import time
import pathlib
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

"""
Simple image scraper scaffold.
- Provide a file containing image page URLs or direct image URLs (one per line).
- This script will try to download the images to an output folder.

USAGE:
    python scraper.py --urls image_urls.txt --out dataset/raw --max 200

TIPS:
- Prefer sources that permit reuse (e.g., your own photos, open licenses).
- Respect robots.txt and website terms; throttle requests with --delay.
- For complex sources (e.g., search engines), use their official APIs instead of scraping.
"""

def is_image_url(url: str) -> bool:
    return any(url.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp"])

def filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    name = os.path.basename(parsed.path) or "image"
    return name

def fetch_direct_image(url: str, out_dir: str, timeout: int = 20):
    resp = requests.get(url, timeout=timeout, headers={"User-Agent":"Mozilla/5.0"})
    resp.raise_for_status()
    fname = filename_from_url(url)
    path = os.path.join(out_dir, fname)
    with open(path, "wb") as f:
        f.write(resp.content)
    return path

def fetch_from_html(url: str, out_dir: str, timeout: int = 20):
    resp = requests.get(url, timeout=timeout, headers={"User-Agent":"Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    # Naive heuristic: pick the largest <img> by area if width/height present, otherwise first with src
    candidates = []
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue
        w = int(img.get("width") or 0)
        h = int(img.get("height") or 0)
        area = w * h
        candidates.append((area, src))
    candidates.sort(reverse=True)
    if not candidates:
        raise RuntimeError("No <img> tags found")
    img_url = candidates[0][1]
    # Resolve relative URLs
    if img_url.startswith("//"):
        img_url = "https:" + img_url
    elif img_url.startswith("/"):
        from urllib.parse import urlparse
        parsed = urlparse(url)
        img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
    return fetch_direct_image(img_url, out_dir, timeout=timeout)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--urls", required=True, help="Path to file with URLs (one per line)")
    p.add_argument("--out", default="dataset/raw", help="Output directory")
    p.add_argument("--max", type=int, default=100, help="Max images to download")
    p.add_argument("--delay", type=float, default=0.5, help="Delay between requests (seconds)")
    args = p.parse_args()

    os.makedirs(args.out, exist_ok=True)

    with open(args.urls, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]

    count = 0
    for url in lines:
        if count >= args.max:
            break
        try:
            if is_image_url(url):
                path = fetch_direct_image(url, args.out)
            else:
                path = fetch_from_html(url, args.out)
            print("Downloaded:", path)
            count += 1
            time.sleep(args.delay)
        except Exception as e:
            print("Failed:", url, "->", e, file=sys.stderr)
            continue

if __name__ == "__main__":
    main()
