# scraper.py
"""
Minimal Amazon-like scraper (for demo). Adjust selectors to the target pages.
Usage:
    python scraper.py --urls urls.txt --out sample_products.json
Notes:
 - Keep volumes small and respect robots.txt and ToS.
 - Amazon pages are dynamic / obfuscated; for real scraping use Playwright or official API.
"""

import requests
from bs4 import BeautifulSoup
import time
import random
import json
import argparse
from urllib.parse import urlparse, parse_qs

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def parse_price(text):
    if not text: return None
    text = text.replace('\n','').replace('\xa0','').strip()
    # remove currency symbols
    s = ''.join(ch for ch in text if (ch.isdigit() or ch in '.,'))
    s = s.replace(',','.') if s.count(',') and s.count('.')==0 else s.replace(',','')
    try:
        return float(s)
    except:
        return None

def extract_asin_from_url(url):
    # crude: ASIN often after /dp/ASIN or /gp/product/ASIN
    parts = url.split('/')
    for i,p in enumerate(parts):
        if p in ('dp','gp','product') and i+1 < len(parts):
            return parts[i+1]
    return url  # fallback

def scrape_product(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    if r.status_code != 200:
        print(f"Failed {url} status {r.status_code}")
        return None
    soup = BeautifulSoup(r.text, "html.parser")

    # THE SELECTORS BELOW ARE GENERIC and might need adjustments.
    title = soup.select_one("#productTitle")
    title = title.get_text(strip=True) if title else None

    brand = (soup.select_one("#bylineInfo") or soup.select_one(".brand")).get_text(strip=True) if soup.select_one("#bylineInfo") or soup.select_one(".brand") else None

    price = None
    # try various selectors
    for sel in ["#priceblock_ourprice", "#priceblock_dealprice", ".a-price .a-offscreen"]:
        el = soup.select_one(sel)
        if el:
            price = parse_price(el.get_text())
            break

    original_price = None
    orig_el = soup.select_one(".priceBlockStrikePriceString") or soup.select_one(".a-text-strike")
    if orig_el:
        original_price = parse_price(orig_el.get_text())

    rating = None
    rating_el = soup.select_one("span.a-icon-alt")
    if rating_el:
        try:
            rating = float(rating_el.get_text().split()[0].replace(',','.'))
        except:
            rating = None

    reviews_count = None
    rc = soup.select_one("#acrCustomerReviewText") or soup.select_one("#acrCustomerWriteReviewText") or soup.select_one("#acrCustomerReviewText")
    if rc:
        try:
            reviews_count = int(''.join(ch for ch in rc.get_text() if ch.isdigit()))
        except:
            reviews_count = None

    image = None
    img_el = soup.select_one("#imgTagWrapperId img") or soup.select_one(".a-dynamic-image")
    if img_el and img_el.has_attr("src"):
        image = img_el["src"]

    availability = soup.select_one("#availability") 
    availability = availability.get_text(strip=True) if availability else None

    category = None
    bc = soup.select_one("#wayfinding-breadcrumbs_container") or soup.select_one(".breadcrumb")
    if bc:
        category = ' > '.join([x.get_text(strip=True) for x in bc.select("li a")]) or bc.get_text(strip=True)

    asin = extract_asin_from_url(url)

    # compute discount %
    discount_pct = None
    if price and original_price:
        try:
            discount_pct = round((original_price - price) / original_price * 100, 2)
        except:
            discount_pct = None

    return {
        "product_id": asin,
        "category": category,
        "title": title,
        "brand": brand,
        "price": price,
        "original_price": original_price,
        "discount_pct": discount_pct,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_link": url,
        "image_url": image,
        "availability": availability,
        "scraped_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

def main(urls_file, out_file, delay_min=1.0, delay_max=3.0):
    results = []
    with open(urls_file, 'r', encoding='utf-8') as f:
        urls = [l.strip() for l in f if l.strip()]
    for i, url in enumerate(urls, start=1):
        print(f"[{i}/{len(urls)}] Scraping {url}")
        data = scrape_product(url)
        if data:
            results.append(data)
        sleep = random.uniform(delay_min, delay_max)
        print(f"Sleeping {sleep:.2f}s")
        time.sleep(sleep)
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(results)} products to {out_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--urls", required=True, help="file with one product url per line")
    parser.add_argument("--out", required=True, help="output json file")
    args = parser.parse_args()
    main(args.urls, args.out)
