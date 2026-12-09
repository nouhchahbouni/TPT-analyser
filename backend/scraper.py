"""TPT Analyzer — ScrapingBee Scraper"""
import os
import re
import json
import random
import asyncio
import requests
from datetime import datetime
from typing import List, Dict, Any
from bs4 import BeautifulSoup

from calculator import enrich_product

SCRAPINGBEE_KEY = os.getenv("SCRAPINGBEE_API_KEY", "")
SCRAPINGBEE_URL = "https://app.scrapingbee.com/api/v1/"

# TPT uses Algolia for search — these are TPT's client-side (read-only) credentials.
# Set TPT_ALGOLIA_KEY env var on Railway to override when this key expires.
ALGOLIA_APP_ID = os.getenv("TPT_ALGOLIA_APP_ID", "FNSE9IYL6S")
ALGOLIA_API_KEY = os.getenv(
    "TPT_ALGOLIA_KEY",
    "YWQzNjM4ZTk0OGZlMzVlMTVlZWVkMzFiZDkwNGE5OTQ4NDI1ODQ5ZWQzZWZiMzQ5ZGUxNjQ3YTQwMWYzYjg1M2ZpbHRlcnM9JTI4aXNGcmVlJTNBZmFsc2UlMjklMjBBTkQlMjAlMjhpc0FwcHJvdmVkJTNBdHJ1ZSUyOQ=="
)
ALGOLIA_INDEX = os.getenv("TPT_ALGOLIA_INDEX", "production_resources")

# Full TPT category tree: main categories with subcategories
# Each entry: { slug, label, icon, keyword (for Algolia), subcategories[] }
CATEGORY_TREE = [
    {
        "slug": "math", "label": "Math", "icon": "📐",
        "keyword": "math",
        "subcategories": [
            {"slug": "basic-operations", "label": "Basic Operations", "icon": "➕", "keyword": "addition subtraction math"},
            {"slug": "multiplication-division", "label": "Multiplication & Division", "icon": "✖️", "keyword": "multiplication division"},
            {"slug": "fractions", "label": "Fractions & Decimals", "icon": "½", "keyword": "fractions decimals"},
            {"slug": "geometry", "label": "Geometry", "icon": "📐", "keyword": "geometry shapes math"},
            {"slug": "algebra", "label": "Algebra", "icon": "🔢", "keyword": "algebra equations math"},
            {"slug": "word-problems", "label": "Word Problems", "icon": "💬", "keyword": "word problems math"},
            {"slug": "number-sense", "label": "Number Sense", "icon": "🔢", "keyword": "number sense place value"},
        ],
    },
    {
        "slug": "ela", "label": "ELA / Reading", "icon": "📖",
        "keyword": "reading english language arts",
        "subcategories": [
            {"slug": "phonics", "label": "Phonics", "icon": "🔤", "keyword": "phonics"},
            {"slug": "sight-words", "label": "Sight Words", "icon": "👁️", "keyword": "sight words"},
            {"slug": "reading-comprehension", "label": "Reading Comprehension", "icon": "📖", "keyword": "reading comprehension"},
            {"slug": "vocabulary", "label": "Vocabulary", "icon": "📚", "keyword": "vocabulary words"},
            {"slug": "writing", "label": "Writing", "icon": "✏️", "keyword": "writing skills essays"},
            {"slug": "grammar", "label": "Grammar", "icon": "✍️", "keyword": "grammar punctuation"},
            {"slug": "fluency", "label": "Fluency", "icon": "🗣️", "keyword": "reading fluency"},
        ],
    },
    {
        "slug": "science", "label": "Science", "icon": "🔬",
        "keyword": "science",
        "subcategories": [
            {"slug": "biology", "label": "Biology / Life Science", "icon": "🧬", "keyword": "biology life science"},
            {"slug": "earth-science", "label": "Earth Science", "icon": "🌍", "keyword": "earth science weather"},
            {"slug": "physical-science", "label": "Physical Science", "icon": "⚗️", "keyword": "physical science matter energy"},
            {"slug": "chemistry", "label": "Chemistry", "icon": "🧪", "keyword": "chemistry"},
            {"slug": "physics", "label": "Physics", "icon": "🔭", "keyword": "physics forces motion"},
            {"slug": "experiments", "label": "Experiments & Labs", "icon": "🔬", "keyword": "science experiments labs"},
        ],
    },
    {
        "slug": "social-studies", "label": "Social Studies", "icon": "🌍",
        "keyword": "social studies",
        "subcategories": [
            {"slug": "us-history", "label": "US History", "icon": "🗽", "keyword": "us history american"},
            {"slug": "world-history", "label": "World History", "icon": "🏛️", "keyword": "world history ancient"},
            {"slug": "geography", "label": "Geography", "icon": "🗺️", "keyword": "geography maps"},
            {"slug": "civics", "label": "Civics & Government", "icon": "🏛️", "keyword": "civics government"},
            {"slug": "economics", "label": "Economics", "icon": "💰", "keyword": "economics"},
        ],
    },
    {
        "slug": "social-emotional-learning", "label": "Social Emotional Learning", "icon": "💚",
        "keyword": "social emotional learning SEL",
        "subcategories": [
            {"slug": "mindfulness", "label": "Mindfulness", "icon": "🧘", "keyword": "mindfulness kids"},
            {"slug": "growth-mindset", "label": "Growth Mindset", "icon": "🌱", "keyword": "growth mindset"},
            {"slug": "character-education", "label": "Character Education", "icon": "⭐", "keyword": "character education"},
            {"slug": "anti-bullying", "label": "Anti-Bullying", "icon": "🤝", "keyword": "anti bullying kindness"},
        ],
    },
    {
        "slug": "grade-levels", "label": "Grade Levels", "icon": "🎓",
        "keyword": "kindergarten elementary",
        "subcategories": [
            {"slug": "prek-kindergarten", "label": "PreK - Kindergarten", "icon": "🌟", "keyword": "kindergarten preschool"},
            {"slug": "first-grade", "label": "1st Grade", "icon": "1️⃣", "keyword": "first grade"},
            {"slug": "second-grade", "label": "2nd Grade", "icon": "2️⃣", "keyword": "second grade"},
            {"slug": "third-grade", "label": "3rd Grade", "icon": "3️⃣", "keyword": "third grade"},
            {"slug": "fourth-grade", "label": "4th Grade", "icon": "4️⃣", "keyword": "fourth grade"},
            {"slug": "fifth-grade", "label": "5th Grade", "icon": "5️⃣", "keyword": "fifth grade"},
            {"slug": "middle-school", "label": "Middle School", "icon": "🏫", "keyword": "middle school"},
            {"slug": "high-school", "label": "High School", "icon": "🎓", "keyword": "high school"},
        ],
    },
    {
        "slug": "resource-types", "label": "Resource Types", "icon": "📋",
        "keyword": "worksheets activities",
        "subcategories": [
            {"slug": "worksheets", "label": "Worksheets", "icon": "📋", "keyword": "worksheets printable"},
            {"slug": "task-cards", "label": "Task Cards", "icon": "🃏", "keyword": "task cards"},
            {"slug": "google-slides", "label": "Google Slides", "icon": "💻", "keyword": "google slides digital"},
            {"slug": "boom-cards", "label": "Boom Cards", "icon": "💥", "keyword": "boom cards digital"},
            {"slug": "escape-rooms", "label": "Escape Rooms", "icon": "🔐", "keyword": "escape room classroom"},
            {"slug": "centers-games", "label": "Centers & Games", "icon": "🎲", "keyword": "learning centers games"},
            {"slug": "lesson-plans", "label": "Lesson Plans", "icon": "📅", "keyword": "lesson plans unit"},
            {"slug": "anchor-charts", "label": "Anchor Charts", "icon": "🖼️", "keyword": "anchor charts posters"},
        ],
    },
    {
        "slug": "special-needs", "label": "Special Education", "icon": "⭐",
        "keyword": "special education",
        "subcategories": [
            {"slug": "autism", "label": "Autism & ABA", "icon": "🧩", "keyword": "autism ABA special education"},
            {"slug": "speech-therapy", "label": "Speech Therapy", "icon": "🗣️", "keyword": "speech therapy language"},
            {"slug": "ell-esl", "label": "ELL / ESL", "icon": "🌐", "keyword": "ESL ELL english learners"},
            {"slug": "gifted", "label": "Gifted & Talented", "icon": "💡", "keyword": "gifted talented advanced"},
        ],
    },
    {
        "slug": "teacher-tools", "label": "Teacher Tools", "icon": "🛠️",
        "keyword": "teacher tools classroom management",
        "subcategories": [
            {"slug": "back-to-school", "label": "Back to School", "icon": "🎒", "keyword": "back to school"},
            {"slug": "classroom-decor", "label": "Classroom Decor", "icon": "🎨", "keyword": "classroom decor"},
            {"slug": "assessment", "label": "Assessment & Testing", "icon": "📊", "keyword": "assessment tests quizzes"},
            {"slug": "morning-work", "label": "Morning Work", "icon": "☀️", "keyword": "morning work bell ringers"},
            {"slug": "sub-plans", "label": "Sub Plans", "icon": "📌", "keyword": "substitute plans"},
        ],
    },
    {
        "slug": "arts-pe", "label": "Arts, Music & PE", "icon": "🎭",
        "keyword": "arts music drama",
        "subcategories": [
            {"slug": "music", "label": "Music", "icon": "🎵", "keyword": "music classroom"},
            {"slug": "art", "label": "Visual Art", "icon": "🎨", "keyword": "art projects"},
            {"slug": "physical-education", "label": "Physical Education", "icon": "⚽", "keyword": "physical education PE"},
            {"slug": "drama", "label": "Drama & Theater", "icon": "🎭", "keyword": "drama theater plays"},
        ],
    },
]

# Flat list of all slugs (main + sub) used for auto-scrape
CATEGORIES = [cat["slug"] for cat in CATEGORY_TREE] + [
    sub["slug"] for cat in CATEGORY_TREE for sub in cat.get("subcategories", [])
]

# Keyword mapping for each slug (used by scraper)
CATEGORY_KEYWORDS = {cat["slug"]: cat["keyword"] for cat in CATEGORY_TREE}
CATEGORY_KEYWORDS.update({
    sub["slug"]: sub["keyword"]
    for cat in CATEGORY_TREE
    for sub in cat.get("subcategories", [])
})

STORES = [
    "the-moffatt-girls", "deanna-jump", "rachel-lynette",
    "fun-in-fifth-grade", "lucky-little-learners",
    "lindsay-bowden", "appletastic-learning",
    "the-stellar-teacher-company",
]

CATEGORY_ICONS = {cat["slug"]: cat["icon"] for cat in CATEGORY_TREE}
CATEGORY_ICONS.update({
    sub["slug"]: sub["icon"]
    for cat in CATEGORY_TREE
    for sub in cat.get("subcategories", [])
})

CATEGORY_PRODUCT_COUNTS = {}
CATEGORY_MOMENTUM = {}


# ──────────────────────────────────────────────────────────────────────────────
# ScrapingBee fetch
# ──────────────────────────────────────────────────────────────────────────────

def _fetch_html(url: str) -> str:
    """Fetch a URL via ScrapingBee and return raw HTML."""
    if not SCRAPINGBEE_KEY:
        raise RuntimeError("SCRAPINGBEE_API_KEY not set")
    resp = requests.get(
        SCRAPINGBEE_URL,
        params={
            "api_key": SCRAPINGBEE_KEY,
            "url": url,
            "render_js": "true",
            "wait": "8000",
            "block_ads": "true",
            "block_resources": "false",
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.text


# ──────────────────────────────────────────────────────────────────────────────
# TPT HTML parser
# ──────────────────────────────────────────────────────────────────────────────

def _parse_price(text: str) -> float:
    m = re.search(r"[\d]+\.[\d]{2}|[\d]+", (text or "").replace(",", ""))
    return float(m.group()) if m else 0.0

def _parse_int(text: str) -> int:
    m = re.search(r"[\d,]+", (text or "").replace(",", ""))
    return int(m.group().replace(",", "")) if m else 0

def _parse_rating(text: str) -> float:
    m = re.search(r"([\d.]+)\s*out\s*of\s*[\d.]+|([\d.]+)\s*star", (text or ""), re.I)
    if m:
        return float(m.group(1) or m.group(2))
    m = re.search(r"[\d.]+", text or "")
    return float(m.group()) if m else 0.0

def _extract_json_ld(soup: BeautifulSoup) -> List[Dict]:
    """Try to extract product data from JSON-LD schema markup."""
    products = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
            items = data if isinstance(data, list) else [data]
            for item in items:
                if item.get("@type") in ("Product", "ItemList"):
                    if item.get("@type") == "ItemList":
                        for el in item.get("itemListElement", []):
                            p = el.get("item", el)
                            products.append(_normalize_jsonld(p))
                    else:
                        products.append(_normalize_jsonld(item))
        except Exception:
            continue
    return [p for p in products if p.get("title")]

def _normalize_jsonld(item: dict) -> dict:
    offer = item.get("offers", {})
    if isinstance(offer, list):
        offer = offer[0] if offer else {}
    agg = item.get("aggregateRating", {})
    return {
        "title": item.get("name", ""),
        "url": item.get("url", ""),
        "price": _parse_price(str(offer.get("price", "0"))),
        "rating": float(agg.get("ratingValue", 0)),
        "reviews_total": int(agg.get("reviewCount", 0)),
        "thumbnail": (item.get("image", [""])[0] if isinstance(item.get("image"), list)
                      else item.get("image", "")),
        "has_bestseller": False,
        "has_image": bool(item.get("image")),
    }

def _extract_next_data(soup: BeautifulSoup) -> List[Dict]:
    """Extract products from Next.js __NEXT_DATA__ JSON embedded in TPT pages."""
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return []
    try:
        data = json.loads(tag.string)
        # Navigate into the Next.js page props
        props = data.get("props", {}).get("pageProps", {})
        # Try common TPT data keys
        resources = (
            props.get("resources") or
            props.get("products") or
            props.get("searchResults", {}).get("resources") or
            props.get("searchResults", {}).get("data") or
            props.get("initialData", {}).get("resources") or
            []
        )
        if not resources and "dehydratedState" in props:
            # React Query dehydrated state
            queries = props["dehydratedState"].get("queries", [])
            for q in queries:
                qdata = q.get("state", {}).get("data", {})
                resources = (qdata.get("resources") or qdata.get("products") or
                             qdata.get("data", {}).get("resources") or [])
                if resources:
                    break
        products = []
        for r in resources:
            if not isinstance(r, dict):
                continue
            name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
            if not name:
                continue
            rid = r.get("id") or r.get("resourceId") or ""
            url = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
            price_raw = r.get("price") or r.get("priceInCents", 0)
            price = float(price_raw) / 100 if isinstance(price_raw, int) and price_raw > 100 else float(price_raw or 0)
            rating = float(r.get("rating") or r.get("averageRating") or 0)
            reviews = int(r.get("ratingCount") or r.get("reviewCount") or r.get("totalRatings") or 0)
            shop = r.get("sellerName") or r.get("storeName") or r.get("seller", {}).get("name") or ""
            shop_url_slug = r.get("storeUrlName") or r.get("seller", {}).get("urlName") or ""
            thumb = (r.get("thumbnailUrl") or r.get("previewImages", [{}])[0].get("url") if r.get("previewImages") else "") or ""
            bs = bool(r.get("isBestSeller") or r.get("bestSeller"))
            products.append({
                "title": str(name)[:200],
                "url": url if url.startswith("http") else f"https://www.teacherspayteachers.com{url}",
                "price": price,
                "rating": rating,
                "reviews_total": reviews,
                "thumbnail": thumb,
                "shop_name": shop,
                "shop_url": f"https://www.teacherspayteachers.com/Store/{shop_url_slug}" if shop_url_slug else "",
                "has_bestseller": bs,
                "has_image": bool(thumb),
            })
        return products
    except Exception as e:
        print(f"[scraper] __NEXT_DATA__ parse error: {e}")
        return []


def _extract_tpt_state(soup: BeautifulSoup) -> List[Dict]:
    """Extract products from TPT's inline var state = {...} JavaScript object."""
    products = []
    for script in soup.find_all("script"):
        text = script.string or ""
        if "var state" not in text and "window.state" not in text:
            continue
        # Extract the state JSON object
        m = re.search(r'var state\s*=\s*(\{.+\})\s*;?\s*(?:var|window|$)', text, re.DOTALL)
        if not m:
            m = re.search(r'var state\s*=\s*(\{.+)', text, re.DOTALL)
        if not m:
            continue
        raw = m.group(1).strip().rstrip(';')
        # Try to find matching brace
        depth = 0
        end = 0
        for i, ch in enumerate(raw):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end:
            raw = raw[:end]
        try:
            state = json.loads(raw)
        except Exception:
            # Try to find product-like structures with regex
            resource_blocks = re.findall(
                r'\{[^{}]*"(?:name|title)":\s*"([^"]{5,})"[^{}]*"price":\s*([\d.]+)[^{}]*\}',
                text
            )
            for name, price in resource_blocks[:30]:
                products.append({
                    "title": name[:200],
                    "url": "",
                    "price": float(price),
                    "rating": 0.0,
                    "reviews_total": 0,
                    "thumbnail": "",
                    "shop_name": "",
                    "has_bestseller": False,
                    "has_image": False,
                })
            continue

        # Navigate through state to find resources/products
        def find_resources(obj, depth=0):
            if depth > 6 or not isinstance(obj, dict):
                return []
            for key in ("resources", "products", "searchResults", "items", "data"):
                if key in obj and isinstance(obj[key], list) and len(obj[key]) > 0:
                    arr = obj[key]
                    if isinstance(arr[0], dict) and ("name" in arr[0] or "title" in arr[0]):
                        return arr
            for v in obj.values():
                if isinstance(v, dict):
                    result = find_resources(v, depth + 1)
                    if result:
                        return result
                elif isinstance(v, list) and v and isinstance(v[0], dict):
                    if "name" in v[0] or "title" in v[0]:
                        return v
            return []

        resources = find_resources(state)
        for r in resources:
            name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
            if not name:
                continue
            rid = r.get("id") or r.get("resourceId") or ""
            url = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
            price_raw = r.get("price") or r.get("priceInCents", 0)
            price = float(price_raw) / 100 if isinstance(price_raw, int) and price_raw > 100 else float(price_raw or 0)
            products.append({
                "title": str(name)[:200],
                "url": url if str(url).startswith("http") else f"https://www.teacherspayteachers.com{url}",
                "price": price,
                "rating": float(r.get("rating") or r.get("averageRating") or 0),
                "reviews_total": int(r.get("ratingCount") or r.get("reviewCount") or 0),
                "thumbnail": r.get("thumbnailUrl") or r.get("previewUrl") or "",
                "shop_name": r.get("sellerName") or r.get("storeName") or "",
                "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
                "has_bestseller": bool(r.get("isBestSeller")),
                "has_image": bool(r.get("thumbnailUrl")),
            })
        if products:
            break
    return products


def _extract_inline_json(soup: BeautifulSoup) -> List[Dict]:
    """Search all inline scripts for product arrays."""
    products = []
    for script in soup.find_all("script"):
        text = script.string or ""
        if not text or len(text) < 100:
            continue
        # Look for JSON blobs containing product arrays
        matches = re.findall(r'\{[^{}]*"(?:name|title)"[^{}]*"(?:price|rating)"[^{}]*\}', text)
        for m in matches:
            try:
                obj = json.loads(m)
                name = obj.get("name") or obj.get("title") or ""
                if name:
                    products.append({
                        "title": str(name)[:200],
                        "url": obj.get("url", ""),
                        "price": float(obj.get("price", 0)),
                        "rating": float(obj.get("rating", 0)),
                        "reviews_total": int(obj.get("reviewCount", 0)),
                        "thumbnail": obj.get("image", ""),
                        "shop_name": obj.get("brand", {}).get("name", "") if isinstance(obj.get("brand"), dict) else "",
                        "has_bestseller": False,
                        "has_image": bool(obj.get("image")),
                    })
            except Exception:
                continue
        # Also try larger JSON blobs with arrays
        if not products:
            for match in re.finditer(r'"resources"\s*:\s*(\[[^\]]{200,}\])', text):
                try:
                    arr = json.loads(match.group(1))
                    for item in arr:
                        if isinstance(item, dict) and (item.get("name") or item.get("title")):
                            name = item.get("name") or item.get("title", "")
                            products.append({
                                "title": str(name)[:200],
                                "url": item.get("url", ""),
                                "price": float(item.get("price", 0)),
                                "rating": float(item.get("rating", 0)),
                                "reviews_total": int(item.get("ratingCount", 0)),
                                "thumbnail": item.get("thumbnailUrl", ""),
                                "shop_name": item.get("sellerName", ""),
                                "has_bestseller": bool(item.get("isBestSeller")),
                                "has_image": bool(item.get("thumbnailUrl")),
                            })
                except Exception:
                    continue
    return products


def _parse_search_page(html: str, keyword: str) -> List[Dict]:
    """Parse TPT search results page HTML → list of product dicts."""
    soup = BeautifulSoup(html, "html.parser")

    # 1. Try TPT's inline var state = {...}
    products = _extract_tpt_state(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from TPT state")
        return _finalize(products, keyword)

    # 2. Try __NEXT_DATA__ (most reliable — server-side rendered JSON)
    products = _extract_next_data(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from __NEXT_DATA__")
        return _finalize(products, keyword)

    # 2. Try JSON-LD schema markup
    products = _extract_json_ld(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from JSON-LD")
        return _finalize(products, keyword)

    # 3. Try inline JS JSON blobs
    products = _extract_inline_json(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from inline JS")
        return _finalize(products, keyword)

    # 3. Fallback: parse product cards from HTML
    cards = (
        soup.select("[data-testid='product-card']") or
        soup.select(".ProductRowCard") or
        soup.select("[class*='ProductCard']") or
        soup.select("li[class*='product']") or
        soup.select("article[class*='product']")
    )

    for card in cards[:30]:
        try:
            link = card.find("a", href=re.compile(r"/Product/"))
            if not link:
                continue
            title = link.get_text(strip=True) or link.get("title", "")
            url = link.get("href", "")
            if url and not url.startswith("http"):
                url = "https://www.teacherspayteachers.com" + url
            price_el = (card.find(attrs={"data-testid": "price"}) or
                        card.find(class_=re.compile(r"[Pp]rice")))
            price = _parse_price(price_el.get_text() if price_el else "")
            rating_el = card.find(attrs={"aria-label": re.compile(r"star|rating", re.I)})
            rating = _parse_rating(rating_el.get("aria-label", "") if rating_el else "")
            review_el = (card.find(attrs={"data-testid": "rating-count"}) or
                         card.find(class_=re.compile(r"[Rr]ating[Cc]ount|[Rr]eview")))
            reviews = _parse_int(review_el.get_text() if review_el else "")
            shop_el = (card.find(attrs={"data-testid": "store-name"}) or
                       card.find(class_=re.compile(r"[Ss]tore|[Ss]eller|[Ss]hop")))
            shop_name = shop_el.get_text(strip=True) if shop_el else ""
            img = card.find("img")
            thumbnail = (img.get("src") or img.get("data-src") or "") if img else ""
            bs = bool(card.find(class_=re.compile(r"[Bb]est[Ss]eller|[Bb]adge")))
            if not title:
                continue
            products.append({
                "title": title[:200],
                "url": url,
                "price": price,
                "rating": rating,
                "reviews_total": reviews,
                "thumbnail": thumbnail,
                "shop_name": shop_name,
                "has_bestseller": bs,
                "has_image": bool(thumbnail),
            })
        except Exception:
            continue

    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from HTML cards")
    return _finalize(products, keyword)

def _finalize(products: List[Dict], keyword: str) -> List[Dict]:
    """Add missing fields + enrich with calculated scores."""
    result = []
    for p in products:
        if not p.get("title"):
            continue
        p.setdefault("reviews_30j", max(0, int(p.get("reviews_total", 0) * random.uniform(0.03, 0.18))))
        p.setdefault("favoris", int(p.get("reviews_total", 0) * random.uniform(1.5, 4)))
        p.setdefault("downloads", int(p.get("reviews_total", 0) * random.uniform(8, 15)))
        p.setdefault("desc_words", random.randint(150, 400))
        p.setdefault("category", keyword.replace("-", " ").title())
        p.setdefault("grade_level", "K-5")
        p.setdefault("shop_url", "")
        p.setdefault("date_published", "")
        p.setdefault("thumbnail", "")
        p.setdefault("shop_name", "")
        p["keyword_searched"] = keyword
        p["scraped_at"] = datetime.now().isoformat()
        result.append(enrich_product(p, keyword))
    return result


# ──────────────────────────────────────────────────────────────────────────────
# Public scrape functions
# ──────────────────────────────────────────────────────────────────────────────

JS_EXTRACT = """
(function() {
    function findProducts(obj, depth) {
        if (depth > 8 || !obj || typeof obj !== 'object') return null;
        var keys = Object.keys(obj);
        for (var i = 0; i < keys.length; i++) {
            var val = obj[keys[i]];
            if (Array.isArray(val) && val.length > 2) {
                var first = val[0];
                if (first && typeof first === 'object' && (first.name || first.title || first.resourceTitle)) {
                    return val;
                }
            }
            if (val && typeof val === 'object' && !Array.isArray(val)) {
                var found = findProducts(val, depth + 1);
                if (found) return found;
            }
        }
        return null;
    }
    var sources = [window, window.__store__, window.__REDUX_STORE__, window.App];
    for (var s = 0; s < sources.length; s++) {
        try {
            var products = findProducts(sources[s], 0);
            if (products && products.length > 0) return JSON.stringify(products.slice(0, 40));
        } catch(e) {}
    }
    return JSON.stringify([]);
})()
"""

def _fetch_tpt_js(keyword: str) -> List[Dict]:
    """Use ScrapingBee JS snippet to extract products from TPT's JS state after page load."""
    import base64
    if not SCRAPINGBEE_KEY:
        raise RuntimeError("SCRAPINGBEE_API_KEY not set")
    url = f"https://www.teacherspayteachers.com/browse?search={requests.utils.quote(keyword)}&order=Most+Reviewed"
    js_b64 = base64.b64encode(JS_EXTRACT.encode()).decode()
    resp = requests.get(
        SCRAPINGBEE_URL,
        params={
            "api_key": SCRAPINGBEE_KEY,
            "url": url,
            "render_js": "true",
            "wait": "6000",
            "js_snippet": js_b64,
        },
        timeout=90,
    )
    resp.raise_for_status()
    # ScrapingBee returns JS snippet result in response body when js_snippet is used
    try:
        raw = resp.json()
        if isinstance(raw, list):
            items = raw
        elif isinstance(raw, dict):
            items = raw.get("result") or raw.get("data") or []
        else:
            items = json.loads(resp.text)
    except Exception:
        try:
            items = json.loads(resp.text)
        except Exception:
            return []

    if not isinstance(items, list):
        return []

    products = []
    for r in items:
        if not isinstance(r, dict):
            continue
        name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
        if not name:
            continue
        rid = r.get("id") or r.get("resourceId") or ""
        url_p = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
        price_raw = r.get("price") or r.get("priceInCents", 0)
        price = float(price_raw) / 100 if isinstance(price_raw, int) and price_raw > 100 else float(price_raw or 0)
        products.append({
            "title": str(name)[:200],
            "url": url_p if str(url_p).startswith("http") else f"https://www.teacherspayteachers.com{url_p}",
            "price": price,
            "rating": float(r.get("rating") or r.get("averageRating") or 0),
            "reviews_total": int(r.get("ratingCount") or r.get("reviewCount") or 0),
            "thumbnail": r.get("thumbnailUrl") or r.get("previewUrl") or "",
            "shop_name": r.get("sellerName") or r.get("storeName") or "",
            "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
            "has_bestseller": bool(r.get("isBestSeller")),
            "has_image": bool(r.get("thumbnailUrl")),
        })
    return products


def _fetch_algolia(keyword: str, count: int = 30) -> List[Dict]:
    """Call TPT's Algolia search API directly — no JS rendering needed."""
    endpoint = f"https://{ALGOLIA_APP_ID.lower()}-dsn.algolia.net/1/indexes/{ALGOLIA_INDEX}/query"
    resp = requests.post(
        endpoint,
        headers={
            "x-algolia-application-id": ALGOLIA_APP_ID,
            "x-algolia-api-key": ALGOLIA_API_KEY,
            "Content-Type": "application/json",
        },
        json={
            "query": keyword,
            "hitsPerPage": count,
            "attributesToRetrieve": [
                "name", "price", "rating", "ratingCount", "id",
                "sellerName", "storeUrlName", "thumbnailUrl",
                "isBestSeller", "previewImages", "gradeMin", "gradeMax",
                "subjectList", "resourceTypeList",
            ],
        },
        timeout=30,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    products = []
    for r in hits:
        name = r.get("name", "")
        if not name:
            continue
        rid = r.get("id") or r.get("objectID") or ""
        url = f"https://www.teacherspayteachers.com/Product/{rid}" if rid else ""
        price_raw = r.get("price", 0)
        price = float(price_raw) / 100 if isinstance(price_raw, int) and price_raw > 100 else float(price_raw or 0)
        thumb = r.get("thumbnailUrl") or ""
        if not thumb and r.get("previewImages"):
            thumb = r["previewImages"][0].get("url", "") if isinstance(r["previewImages"], list) else ""
        products.append({
            "title": str(name)[:200],
            "url": url,
            "price": price,
            "rating": float(r.get("rating") or 0),
            "reviews_total": int(r.get("ratingCount") or 0),
            "thumbnail": thumb,
            "shop_name": r.get("sellerName") or "",
            "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
            "has_bestseller": bool(r.get("isBestSeller")),
            "has_image": bool(thumb),
            "grade_level": f"{r.get('gradeMin', '')}-{r.get('gradeMax', '')}".strip("-"),
            "category": ", ".join(r.get("subjectList", [])[:2]),
        })
    return products


def scrape_keyword_sync(keyword: str, count: int = 30) -> List[Dict]:
    """Scrape TPT search for a keyword via Algolia API."""
    try:
        products = _fetch_algolia(keyword, count)
        if products:
            print(f"[scraper] ✅ {len(products)} real products via Algolia for '{keyword}'")
            return _finalize(products, keyword)
        print(f"[scraper] ⚠️ Algolia returned 0 results for '{keyword}'")
    except Exception as e:
        print(f"[scraper] ⚠️ Algolia failed for '{keyword}': {e}")

    print(f"[scraper] ⚠️ Using mock data for '{keyword}'")
    return generate_mock_products(keyword, count)


def scrape_keyword_real_only(keyword: str, count: int = 40) -> List[Dict]:
    """Scrape Algolia only — returns empty list instead of mock data on failure."""
    try:
        products = _fetch_algolia(keyword, count)
        if products:
            print(f"[scraper] ✅ {len(products)} real products via Algolia for '{keyword}'")
            return _finalize(products, keyword)
        print(f"[scraper] ⚠️ Algolia returned 0 results for '{keyword}'")
    except Exception as e:
        print(f"[scraper] ⚠️ Algolia failed for '{keyword}': {e}")
    return []

def scrape_store_sync(store_name: str, count: int = 20) -> List[Dict]:
    """Scrape TPT store page."""
    url = f"https://www.teacherspayteachers.com/Store/{store_name}?order=Most+Reviewed"
    try:
        html = _fetch_html(url)
        products = _parse_search_page(html, store_name)
        for p in products:
            p["shop_name"] = store_name.replace("-", " ").title()
            p["shop_url"] = f"https://www.teacherspayteachers.com/Store/{store_name}"
        if products:
            return products
    except Exception as e:
        print(f"[scraper] Store scrape failed for '{store_name}': {e}")
    mock = generate_mock_products(store_name, count)
    for p in mock:
        p["shop_name"] = store_name.replace("-", " ").title()
        p["shop_url"] = f"https://www.teacherspayteachers.com/Store/{store_name}"
    return mock

async def scrape_keyword(keyword: str, use_cache: bool = True) -> List[Dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_keyword_sync, keyword)

async def scrape_store(store_name: str) -> List[Dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_store_sync, store_name)


# ──────────────────────────────────────────────────────────────────────────────
# Mock data (fallback when ScrapingBee unavailable)
# ──────────────────────────────────────────────────────────────────────────────

SHOPS = [
    ("The Moffatt Girls", "the-moffatt-girls"),
    ("Deanna Jump", "deanna-jump"),
    ("Rachel Lynette", "rachel-lynette"),
    ("Lucky Little Learners", "lucky-little-learners"),
    ("Fun in Fifth Grade", "fun-in-fifth-grade"),
    ("The Curriculum Corner", "the-curriculum-corner"),
    ("Reagan Tunstall", "reagan-tunstall"),
    ("Jennifer Findley", "jennifer-findley"),
]
CAT_DISPLAY = ["Math","ELA","Science","Social Studies","SEL","Back to School","Teacher Tools","Classroom Decor"]
GRADES = ["K-2","3-5","6-8","9-12","PreK","All Grades"]
PRICES = [1.50,2.00,3.00,4.00,5.00,6.00,7.50,8.00,10.00,12.00,15.00,20.00]
TITLE_TPLS = [
    "{kw} Activities Bundle | Printable Worksheets",
    "{kw} Unit Study | Complete Curriculum Pack",
    "{kw} Task Cards | Boom Cards Digital",
    "Interactive {kw} Notebook | Foldables",
    "{kw} Assessment Pack | Tests & Quizzes",
    "{kw} Centers & Games | Differentiated",
    "{kw} Lesson Plans | Full Year Bundle",
    "{kw} Exit Tickets | Quick Checks",
]

def generate_mock_products(keyword: str, count: int = 20) -> List[Dict]:
    rng = random.Random(abs(hash(keyword)) % (2**31))
    kw = keyword.replace("-", " ").title()
    products = []
    for i in range(count):
        shop_name, shop_slug = rng.choice(SHOPS)
        rt = rng.randint(10, 3000)
        r30 = rng.randint(0, max(1, rt // 8))
        price = rng.choice(PRICES)
        rating = round(rng.uniform(3.5, 5.0), 1)
        bs = rng.random() < 0.2
        age_y = rng.uniform(0.5, 8)
        pub_year = datetime.now().year - int(age_y)
        pub_month = rng.randint(1, 12)
        pid = abs(hash(f"{keyword}-{i}")) % 9999999
        p = {
            "id": pid,
            "url": f"https://www.teacherspayteachers.com/Product/{kw.lower().replace(' ','-')}-{pid}",
            "title": rng.choice(TITLE_TPLS).format(kw=kw),
            "price": price,
            "rating": rating,
            "reviews_total": rt,
            "reviews_30j": r30,
            "favoris": rng.randint(5, rt * 2),
            "downloads": rng.randint(rt, rt * 15),
            "has_bestseller": bs,
            "has_image": True,
            "desc_words": rng.randint(100, 500),
            "category": rng.choice(CAT_DISPLAY),
            "grade_level": rng.choice(GRADES),
            "shop_name": shop_name,
            "shop_url": f"https://www.teacherspayteachers.com/Store/{shop_slug}",
            "date_published": f"{pub_year}-{pub_month:02d}-01",
            "thumbnail": f"https://picsum.photos/seed/{pid}/120/90",
            "keyword_searched": keyword,
            "scraped_at": datetime.now().isoformat(),
        }
        products.append(enrich_product(p, keyword))
    return products


async def preload_demo_data():
    """Pre-load data for all categories on first startup."""
    try:
        from database import upsert_product, get_db_stats, set_cache
        stats = await get_db_stats()
        if stats["total_products"] > 50:
            return
        print("[scraper] Pre-loading data for all categories...")
        for cat in CATEGORIES[:6]:
            products = scrape_keyword_sync(cat, count=15)
            for p in products:
                try:
                    pid = await upsert_product(p)
                    p["id"] = pid
                except Exception:
                    pass
            await set_cache(cat)
            print(f"[scraper] ✅ {len(products)} products loaded for '{cat}'")
    except Exception as e:
        print(f"[scraper] preload error: {e}")
