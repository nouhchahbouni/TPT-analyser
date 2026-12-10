"""TPT Analyzer — FastAPI Backend"""
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Query, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import io
import csv
import asyncio
import random
from typing import Optional, List
from datetime import datetime
import stripe

import database as db
import scraper as sc
from calculator import enrich_product, enrich_products_batch, get_momentum_label
from algorithms import enrich_batch
from models import SaveProductRequest, DashboardStats

# ─────────────────────────── Stripe setup ─────────────────────────────────────
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
STRIPE_PRO_PRICE_ID = os.getenv("STRIPE_PRO_PRICE_ID", "")
STRIPE_AGENCY_PRICE_ID = os.getenv("STRIPE_AGENCY_PRICE_ID", "")

# ─────────────────────── Auto-scraping state ──────────────────────────────────
_auto_scrape_status = {
    "running": False,
    "current_keyword": "",
    "done": 0,
    "total": 0,
    "new_products": 0,
    "updated_products": 0,
    "last_run": "",
    "next_run": "",
    "errors": 0,
}

# Keywords à scraper automatiquement toutes les 24h
AUTO_KEYWORDS = [
    "math", "reading", "science", "writing", "social studies",
    "kindergarten", "first grade", "second grade", "third grade",
    "fourth grade", "fifth grade", "middle school", "high school",
    "ela", "phonics", "sight words", "multiplication", "fractions",
    "geometry", "algebra", "biology", "chemistry", "physics",
    "history", "geography", "social emotional learning", "sel",
    "back to school", "classroom management", "teacher tools",
    "lesson plans", "worksheets", "task cards", "boom cards",
    "digital activities", "google slides", "distance learning",
    "special education", "speech therapy", "gifted", "esl",
    "centers", "morning work", "homework", "assessment",
    "graphic organizers", "anchor charts", "vocabulary",
    "comprehension", "fluency", "word problems", "number sense",
]

app = FastAPI(title="TPT Analyzer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _run_auto_scrape():
    """Scrape tous les keywords automatiquement et met à jour la DB."""
    global _auto_scrape_status
    if _auto_scrape_status["running"]:
        print("[auto-scrape] Already running, skipping.")
        return

    _auto_scrape_status["running"] = True
    _auto_scrape_status["done"] = 0
    _auto_scrape_status["total"] = len(AUTO_KEYWORDS)
    _auto_scrape_status["new_products"] = 0
    _auto_scrape_status["updated_products"] = 0
    _auto_scrape_status["errors"] = 0
    _auto_scrape_status["last_run"] = datetime.now().isoformat()

    print(f"[auto-scrape] Starting — {len(AUTO_KEYWORDS)} keywords to scrape")

    for keyword in AUTO_KEYWORDS:
        try:
            _auto_scrape_status["current_keyword"] = keyword
            print(f"[auto-scrape] Scraping keyword: {keyword}")

            loop = asyncio.get_event_loop()
            products = await loop.run_in_executor(None, sc.scrape_keyword_sync, keyword, 40)

            for p in products:
                try:
                    # Vérifie si le produit existe déjà
                    existing = await db.get_product_by_url(p.get("url", ""))
                    await db.upsert_product(p)
                    if existing:
                        _auto_scrape_status["updated_products"] += 1
                    else:
                        _auto_scrape_status["new_products"] += 1
                except Exception as e:
                    print(f"[auto-scrape] upsert error: {e}")
                    _auto_scrape_status["errors"] += 1

            _auto_scrape_status["done"] += 1

            # Délai aléatoire entre 3 et 8 secondes pour éviter la détection
            delay = random.uniform(3, 8)
            print(f"[auto-scrape] Done '{keyword}' ({len(products)} products) — waiting {delay:.1f}s")
            await asyncio.sleep(delay)

        except Exception as e:
            print(f"[auto-scrape] Error on keyword '{keyword}': {e}")
            _auto_scrape_status["errors"] += 1
            _auto_scrape_status["done"] += 1
            await asyncio.sleep(5)

    _auto_scrape_status["running"] = False
    _auto_scrape_status["current_keyword"] = ""
    print(f"[auto-scrape] Done — {_auto_scrape_status['new_products']} new, {_auto_scrape_status['updated_products']} updated")


async def _auto_scrape_loop():
    """Boucle infinie : scrape toutes les 24h."""
    # Vérifier si la DB est vide au démarrage
    await asyncio.sleep(10)
    try:
        stats = await db.get_db_stats()
        total = stats.get("total_products", 0)
        if total < 50:
            print(f"[auto-scrape-loop] DB has only {total} products — scraping immediately")
            await _run_auto_scrape()
        else:
            print(f"[auto-scrape-loop] DB has {total} products — waiting 24h for next scrape")
            await asyncio.sleep(24 * 3600)
    except Exception as e:
        print(f"[auto-scrape-loop] Startup check failed: {e}")
        await asyncio.sleep(30)
        await _run_auto_scrape()

    while True:
        try:
            await _run_auto_scrape()
        except Exception as e:
            print(f"[auto-scrape-loop] Unexpected error: {e}")
        next_run = datetime.now().isoformat()
        _auto_scrape_status["next_run"] = next_run
        print("[auto-scrape-loop] Next run in 24h")
        await asyncio.sleep(24 * 3600)


@app.on_event("startup")
async def startup():
    try:
        await db.init_db()
        print("[startup] DB initialized")
    except Exception as e:
        print(f"[startup] DB init failed: {e}")

    # Clean mock/fake products immediately on every startup
    try:
        deleted = await db.delete_mock_products()
        if deleted:
            print(f"[startup] Cleaned {deleted} mock products from DB")
    except Exception as e:
        print(f"[startup] Mock cleanup failed: {e}")

    asyncio.create_task(_auto_scrape_loop())
    print("[startup] Auto-scrape loop started")


# ─────────────────────────── Debug: raw Algolia fields ───────────────────────

@app.get("/api/debug/algolia")
async def debug_algolia(keyword: str = "christmas stem", count: int = 3):
    """Return raw Algolia hits for a keyword — for price field inspection."""
    import requests as req
    ALGOLIA_APP_ID = os.getenv("ALGOLIA_APP_ID", "FNSE9IYL6S")
    ALGOLIA_API_KEY = os.getenv("ALGOLIA_API_KEY", "")
    endpoint = f"https://{ALGOLIA_APP_ID.lower()}-dsn.algolia.net/1/indexes/production_resources/query"
    resp = req.post(
        endpoint,
        headers={"x-algolia-application-id": ALGOLIA_APP_ID,
                 "x-algolia-api-key": ALGOLIA_API_KEY,
                 "Content-Type": "application/json"},
        json={"query": keyword, "hitsPerPage": count},
        timeout=15,
    )
    hits = resp.json().get("hits", [])
    # Return only price-related + name fields
    price_fields = ["price", "salePrice", "originalPrice", "compareAtPrice",
                    "priceInCents", "listPrice", "discountedPrice", "msrp",
                    "currentPrice", "basePrice", "priceAfterDiscount"]
    result = []
    for h in hits:
        entry = {"name": h.get("name", ""), "id": h.get("id", "")}
        for f in price_fields:
            if f in h:
                entry[f] = h[f]
        entry["_all_keys"] = list(h.keys())
        result.append(entry)
    return result


# ─────────────────────────────── Products ─────────────────────────────────────

@app.get("/api/products")
async def get_products(
    q: str = "",
    limit: int = Query(50, le=200),
    offset: int = 0,
    category: str = "",
    shop_name: str = "",
    background_tasks: BackgroundTasks = None,
):
    keyword = q or category or shop_name or "math"

    # 1. Try the database (fast, cached results)
    try:
        products = await db.get_products(q=q, limit=limit, offset=offset,
                                         category=category, shop_name=shop_name)
        enriched = enrich_batch(products, keyword)
    except Exception as e:
        print(f"[products] DB error: {e}")
        enriched = []

    # 2. If DB empty, call Algolia live and cache results
    if not enriched:
        try:
            loop = asyncio.get_event_loop()
            live_products = await loop.run_in_executor(
                None, sc.scrape_keyword_sync, keyword, min(limit, 40)
            )
            if live_products:
                enriched = enrich_batch(live_products, keyword)
                async def _store(prods):
                    for p in prods:
                        try:
                            await db.upsert_product(p)
                        except Exception:
                            pass
                if background_tasks:
                    background_tasks.add_task(_store, live_products)
                print(f"[products] Live Algolia: {len(enriched)} results for '{keyword}'")
        except Exception as e:
            print(f"[products] Algolia live call failed: {e}")

    return enriched


@app.get("/api/product/{product_id}")
async def get_product(product_id: int):
    try:
        product = await db.get_product_by_id(product_id)
        if product:
            return enrich_product(product)
    except Exception as e:
        print(f"[product] DB error: {e}")
    raise HTTPException(status_code=404, detail="Product not found")


# ─────────────────────────────── Stores ───────────────────────────────────────

@app.get("/api/stores")
async def get_stores(name: str = ""):
    try:
        products = await db.get_products(shop_name=name, limit=100)
        enriched = [enrich_product(p, name) for p in products] if products else []
    except Exception as e:
        print(f"[stores] DB error: {e}")
        enriched = []

    store_name_display = name.replace("-", " ").title() if name else "Store"
    total_rev = sum(p.get("total_revenue", 0) for p in enriched)
    avg_momentum = sum(p.get("momentum", 0) for p in enriched) / max(len(enriched), 1)
    bs_count = sum(1 for p in enriched if p.get("has_bestseller"))

    return {
        "store_name": store_name_display,
        "shop_url": f"https://www.teacherspayteachers.com/Store/{name}",
        "product_count": len(enriched),
        "total_revenue": round(total_rev, 2),
        "avg_momentum": round(avg_momentum, 2),
        "avg_momentum_label": get_momentum_label(avg_momentum),
        "best_sellers_count": bs_count,
        "products": enriched,
    }


# ─────────────────────────────── Categories ───────────────────────────────────

@app.get("/api/categories")
async def get_categories():
    """Return full TPT category tree with real DB product counts."""
    try:
        db_cats = await db.get_categories()
        # Build a count map from DB: keyword → count
        count_map = {}
        for c in db_cats:
            cat_name = c.get("category", "").lower()
            count_map[cat_name] = c.get("product_count", 0)
    except Exception:
        count_map = {}

    result = []
    for cat in sc.CATEGORY_TREE:
        keyword = cat["keyword"].lower().split()[0]  # first word as key
        sub_total = 0
        subs = []
        for sub in cat.get("subcategories", []):
            kw = sub["keyword"].lower().split()[0]
            cnt = count_map.get(kw, count_map.get(sub["slug"], 0))
            subs.append({
                "slug": sub["slug"],
                "label": sub["label"],
                "icon": sub["icon"],
                "keyword": sub["keyword"],
                "product_count": cnt,
                "is_subcategory": True,
            })
            sub_total += cnt
        cnt_main = count_map.get(keyword, count_map.get(cat["slug"], 0))
        result.append({
            "slug": cat["slug"],
            "label": cat["label"],
            "icon": cat["icon"],
            "keyword": cat["keyword"],
            "product_count": max(cnt_main, sub_total),
            "subcategories": subs,
        })
    return result


@app.get("/api/top50")
async def get_top50(sort_by: str = "final_opportunity_score", limit: int = 300):
    """Top produits triés par score opportunité final."""
    try:
        products = await db.get_products(limit=1000)
        enriched = enrich_batch(products)
    except Exception as e:
        print(f"[top50] DB error: {e}")
        enriched = []

    valid_sorts = ["final_opportunity_score", "opportunity_score", "quality_score",
                   "monthly_revenue", "total_revenue", "monthly_sales", "total_sales",
                   "momentum", "optim_score", "reviews_total", "rating", "market_proof"]
    if sort_by not in valid_sorts:
        sort_by = "final_opportunity_score"

    enriched = [p for p in enriched if p.get(sort_by, 0) is not None]
    enriched.sort(key=lambda x: x.get(sort_by, 0) or 0, reverse=True)
    return enriched[:limit]


@app.get("/api/category/{slug}/products")
async def get_category_products(slug: str, limit: int = 100, offset: int = 0):
    # Find the matching category/subcategory keyword
    algolia_keyword = sc.CATEGORY_KEYWORDS.get(slug, slug.replace("-", " "))
    display = sc.CATEGORY_ICONS.get(slug, "") + " " + slug.replace("-", " ").title()
    short_kw = algolia_keyword.split()[0]  # first word for DB search
    products = []

    # 1. Try DB first
    try:
        products = await db.get_products(category=short_kw, limit=limit, offset=offset)
        if not products:
            products = await db.get_products(category=algolia_keyword, limit=limit, offset=offset)
    except Exception as e:
        print(f"[category products] DB error: {e}")

    # 2. If DB empty, scrape Algolia live with the proper keyword
    if not products:
        loop = asyncio.get_event_loop()
        try:
            live = await loop.run_in_executor(
                None, sc.scrape_keyword_real_only, algolia_keyword, min(limit, 40)
            )
            if live:
                for p in live:
                    p.setdefault("keyword_searched", algolia_keyword)
                    p.setdefault("category", slug.replace("-", " ").title())
                    try:
                        await db.upsert_product(p)
                    except Exception:
                        pass
                products = live
                print(f"[category] Live scraped {len(live)} for '{slug}' (kw: {algolia_keyword})")
        except Exception as e:
            print(f"[category] Live scrape failed for '{slug}': {e}")

    # 3. Enrich with scoring algorithm and sort by final_opportunity_score
    enriched = enrich_batch(products) if products else []
    enriched.sort(key=lambda x: x.get("final_opportunity_score", 0) or 0, reverse=True)
    return enriched[:limit]


# ─────────────────────────────── Saved ────────────────────────────────────────

@app.get("/api/saved")
async def get_saved():
    try:
        saved = await db.get_saved_products()
        return [enrich_product(p) for p in saved]
    except Exception as e:
        print(f"[saved] DB error: {e}")
        return []


@app.post("/api/saved")
async def save_product(body: SaveProductRequest):
    try:
        existing = await db.get_product_by_id(body.product_id) if body.product_id else None
        if not existing and body.url:
            product_data = {
                "url": body.url, "title": body.title or "Unknown",
                "price": 0.0, "rating": 0.0, "reviews_total": 0, "reviews_30j": 0,
                "favoris": 0, "downloads": 0, "has_bestseller": False, "has_image": True,
                "desc_words": 0, "category": "", "grade_level": "", "shop_name": "",
                "shop_url": "", "date_published": "", "thumbnail": "",
                "keyword_searched": "", "scraped_at": datetime.now().isoformat(),
            }
            product_id = await db.upsert_product(product_data)
        else:
            product_id = body.product_id or 0

        saved_id = await db.save_product(product_id, body.notes or "")
        return {"id": saved_id, "product_id": product_id, "status": "saved"}
    except Exception as e:
        print(f"[save] DB error: {e}")
        raise HTTPException(status_code=500, detail="Could not save product")


@app.delete("/api/saved/{saved_id}")
async def delete_saved(saved_id: int):
    try:
        await db.delete_saved_product(saved_id)
    except Exception as e:
        print(f"[delete saved] DB error: {e}")
    return {"status": "deleted", "id": saved_id}


# ─────────────────────────────── Scraping ─────────────────────────────────────

@app.get("/api/scrape/auto/status")
async def auto_scrape_status():
    """Statut du scraping automatique."""
    return {
        **_auto_scrape_status,
        "keywords_total": len(AUTO_KEYWORDS),
        "keywords_list": AUTO_KEYWORDS,
    }


@app.post("/api/scrape/auto/start")
async def auto_scrape_start():
    """Lancer manuellement un cycle de scraping."""
    if _auto_scrape_status["running"]:
        return {"status": "already_running", **_auto_scrape_status}
    asyncio.create_task(_run_auto_scrape())
    return {"status": "started", "keywords": len(AUTO_KEYWORDS)}


@app.post("/api/scrape/keyword")
async def scrape_keyword_endpoint(q: str, background_tasks: BackgroundTasks, sync: bool = False):
    if not q:
        raise HTTPException(status_code=400, detail="Keyword required")
    if sync:
        # Synchronous: run Algolia now and return results immediately
        loop = asyncio.get_event_loop()
        products = await loop.run_in_executor(None, sc.scrape_keyword_sync, q, 40)
        for p in products:
            try:
                pid = await db.upsert_product(p)
                p["id"] = pid
            except Exception:
                pass
        source = "algolia" if products and not products[0].get("_source") == "mock" else "mock"
        return {"status": "done", "keyword": q, "count": len(products), "source": source, "products": products}
    background_tasks.add_task(sc.scrape_keyword, q, use_cache=False)
    return {"status": "started", "keyword": q}


@app.post("/api/scrape/store")
async def scrape_store_endpoint(name: str, background_tasks: BackgroundTasks):
    if not name:
        raise HTTPException(status_code=400, detail="Store name required")
    background_tasks.add_task(sc.scrape_store, name)
    return {"status": "started", "store": name}


# ─────────────────────────────── Trending ─────────────────────────────────────

@app.get("/api/trending")
async def get_trending(limit: int = 10):
    try:
        products = await db.get_products(limit=500)
        enriched = [enrich_product(p) for p in products]
        trending = sorted([p for p in enriched if p.get("momentum", 0) > 15],
                          key=lambda x: x.get("momentum", 0), reverse=True)
    except Exception as e:
        print(f"[trending] DB error: {e}")
        trending = []

    return trending[:limit]


# ─────────────────────────────── Stats ────────────────────────────────────────

@app.get("/api/stats")
async def get_stats():
    try:
        db_stats = await db.get_db_stats()
        products = await db.get_products(limit=1000)
        enriched = [enrich_product(p) for p in products]
    except Exception as e:
        print(f"[stats] DB error: {e}")
        db_stats = {"total_products": 0, "total_stores": 0, "avg_rating": 0}
        enriched = []

    trending_count = sum(1 for p in enriched if p.get("momentum", 0) > 15)
    top_revenue = max((p.get("monthly_revenue", 0) for p in enriched), default=0)

    cat_reviews: dict = {}
    for p in enriched:
        cat = p.get("category", "Unknown")
        cat_reviews[cat] = cat_reviews.get(cat, 0) + p.get("reviews_total", 0)
    best_category = max(cat_reviews, key=cat_reviews.get) if cat_reviews else "Math"
    avg_optim = sum(p.get("optim_score", 0) for p in enriched) / max(len(enriched), 1)

    total = db_stats.get("total_products", 0) or len(enriched)

    return DashboardStats(
        total_products=total,
        trending_count=trending_count,
        top_revenue=round(top_revenue, 2),
        best_category=best_category,
        total_stores=db_stats.get("total_stores", 0),
        avg_optim_score=round(avg_optim, 1),
    )


# ─────────────────────────────── Export CSV ───────────────────────────────────

@app.get("/api/export/csv")
async def export_csv(q: str = "", category: str = ""):
    try:
        products = await db.get_products(q=q, category=category, limit=10000)
        enriched = [enrich_product(p, q or category) for p in products]
    except Exception:
        enriched = []

    output = io.StringIO()
    fieldnames = [
        "id", "title", "price", "rating", "reviews_total", "reviews_30j",
        "total_sales", "monthly_sales", "monthly_revenue", "total_revenue",
        "momentum", "momentum_label", "optim_score", "has_bestseller",
        "category", "grade_level", "shop_name", "url", "scraped_at"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for p in enriched:
        writer.writerow(p)

    output.seek(0)
    filename = f"tpt_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ─────────────────────────────── Health ───────────────────────────────────────

@app.get("/api/debug/algolia")
async def debug_algolia(q: str = "math"):
    """Test TPT's Algolia API connectivity. Shows exactly what's working or not."""
    import base64
    key = sc.ALGOLIA_API_KEY
    try:
        key_decoded = base64.b64decode(key).decode()
    except Exception:
        key_decoded = "(not base64)"
    try:
        products = sc._fetch_algolia(q, count=3)
        return {
            "status": "success",
            "products_count": len(products),
            "algolia_app_id": sc.ALGOLIA_APP_ID,
            "algolia_index": sc.ALGOLIA_INDEX,
            "key_preview": key[:20] + "...",
            "key_decoded_preview": key_decoded[:60] + "...",
            "sample_product": products[0] if products else None,
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "algolia_app_id": sc.ALGOLIA_APP_ID,
            "algolia_index": sc.ALGOLIA_INDEX,
            "key_preview": key[:20] + "...",
            "key_decoded_preview": key_decoded[:60] + "...",
            "fix": "Set TPT_ALGOLIA_KEY env var on Railway with a fresh key from Chrome DevTools → Network tab on teacherspayteachers.com",
        }

@app.get("/api/debug/scrape")
async def debug_scrape(q: str = "math"):
    import scraper as sc
    import re as _re
    url = f"https://www.teacherspayteachers.com/browse?search={q}&order=Most+Reviewed"
    try:
        html = sc._fetch_html(url)
        # Search for product-like patterns in raw HTML
        patterns = {
            "thumbnailUrl": len(_re.findall(r'thumbnailUrl', html)),
            "objectID": len(_re.findall(r'objectID', html)),
            "sellerName": len(_re.findall(r'sellerName', html)),
            "ratingCount": len(_re.findall(r'ratingCount', html)),
            "isBestSeller": len(_re.findall(r'isBestSeller', html)),
            "resourceId": len(_re.findall(r'resourceId', html)),
            "canonicalSlug": len(_re.findall(r'canonicalSlug', html)),
        }
        # Find context around first match
        sample = ""
        for key in ["thumbnailUrl", "sellerName", "canonicalSlug"]:
            m = _re.search(key, html)
            if m:
                sample = html[max(0, m.start()-100):m.start()+500]
                break
        return {
            "html_length": len(html),
            "patterns_found": patterns,
            "sample_context": sample[:800],
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/debug/env")
async def debug_env():
    key = os.getenv("SCRAPINGBEE_API_KEY", "")
    return {
        "key_set": bool(key),
        "key_length": len(key),
        "key_preview": key[:6] + "..." if key else "EMPTY",
        "port": os.getenv("PORT", "not set"),
        "all_env_keys": sorted(os.environ.keys()),
    }

@app.get("/api/health")
async def health():
    db_ok = False
    try:
        stats = await db.get_db_stats()
        db_ok = True
    except Exception:
        pass
    return {
        "status": "ok",
        "version": "1.0.0",
        "db_connected": db_ok,
        "has_neon": bool(os.getenv("DATABASE_URL")),
        "timestamp": datetime.now().isoformat(),
    }


# ─────────────────────────────── Admin ───────────────────────────────────────

@app.post("/api/admin/clean-mocks")
async def clean_mock_products():
    """Remove fake/mock products from the database (identified by picsum.photos thumbnails)."""
    try:
        deleted = await db.delete_mock_products()
        return {"deleted": deleted, "message": f"Supprimé {deleted} produits fictifs de la DB"}
    except Exception as e:
        return {"deleted": 0, "error": str(e)}


# ─────────────────────────────── Stripe ───────────────────────────────────────

@app.post("/api/stripe/create-checkout-session")
async def create_checkout_session(request: Request):
    body = await request.json()
    plan = body.get("plan", "pro")
    user_email = body.get("email", "")
    success_url = body.get("success_url", "https://tpt-analyser-production-7fbcc900.up.railway.app/dashboard?payment=success")
    cancel_url = body.get("cancel_url", "https://tpt-analyser-production-7fbcc900.up.railway.app/pricing?payment=cancelled")

    if not stripe.api_key:
        raise HTTPException(status_code=500, detail="Stripe not configured")

    price_id = STRIPE_PRO_PRICE_ID if plan == "pro" else STRIPE_AGENCY_PRICE_ID
    if not price_id:
        raise HTTPException(status_code=500, detail=f"Price ID for plan '{plan}' not configured")

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="subscription",
            customer_email=user_email or None,
            line_items=[{"price": price_id, "quantity": 1}],
            subscription_data={"trial_period_days": 15},
            success_url=success_url + "&session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            metadata={"plan": plan, "user_email": user_email},
        )
        return {"url": session.url, "session_id": session.id}
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/stripe/subscription-status")
async def subscription_status(email: str = ""):
    if not stripe.api_key or not email:
        return {"plan": "free", "status": "inactive"}
    try:
        customers = stripe.Customer.list(email=email, limit=1)
        if not customers.data:
            return {"plan": "free", "status": "inactive"}
        customer = customers.data[0]
        subscriptions = stripe.Subscription.list(customer=customer.id, status="active", limit=1)
        if not subscriptions.data:
            return {"plan": "free", "status": "inactive"}
        sub = subscriptions.data[0]
        price_id = sub["items"]["data"][0]["price"]["id"]
        plan = "agency" if price_id == STRIPE_AGENCY_PRICE_ID else "pro"
        return {
            "plan": plan,
            "status": "active",
            "current_period_end": sub["current_period_end"],
            "cancel_at_period_end": sub["cancel_at_period_end"],
        }
    except Exception as e:
        print(f"[stripe] subscription_status error: {e}")
        return {"plan": "free", "status": "error"}


@app.post("/api/stripe/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    if not STRIPE_WEBHOOK_SECRET:
        return {"status": "webhook_secret_not_configured"}
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        raise HTTPException(status_code=400, detail=str(e))

    event_type = event["type"]
    if event_type in ("customer.subscription.created", "customer.subscription.updated"):
        sub = event["data"]["object"]
        print(f"[stripe webhook] subscription {event_type}: {sub['id']} status={sub['status']}")
    elif event_type == "customer.subscription.deleted":
        sub = event["data"]["object"]
        print(f"[stripe webhook] subscription cancelled: {sub['id']}")
    elif event_type == "checkout.session.completed":
        session = event["data"]["object"]
        print(f"[stripe webhook] checkout completed: {session['id']} email={session.get('customer_email')}")

    return {"status": "ok"}


# ─────────────────────────────── Serve React SPA ──────────────────────────────

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

if os.path.isdir(STATIC_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        index = os.path.join(STATIC_DIR, "index.html")
        return FileResponse(index)
