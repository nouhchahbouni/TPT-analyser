"""TPT Analyzer — Score Calculation Algorithms"""


def calc_age_mois(date_published: str) -> int:
    if not date_published:
        return 12
    from datetime import datetime
    try:
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y", "%Y"):
            try:
                pub = datetime.strptime(date_published, fmt)
                now = datetime.now()
                diff = (now.year - pub.year) * 12 + (now.month - pub.month)
                return max(diff, 1)
            except ValueError:
                continue
        return 12
    except Exception:
        return 12


# ─────────────────────── 1. Preuve de marché ──────────────────────────────────

def calc_market_proof(reviews_total: int, rating: float, favoris: int) -> float:
    return (reviews_total * rating) + (favoris * 2)


# ─────────────────────── 2. Ventes totales estimées ───────────────────────────

def calc_total_sales(reviews_total: int, favoris: int, has_bestseller: bool, age_mois: int) -> float:
    base = (reviews_total * 12) + (favoris * 3)
    bonus_bestseller = 1.3 if has_bestseller else 1.0
    if age_mois < 6:
        correction_age = 1.4
    elif age_mois <= 24:
        correction_age = 1.0
    else:
        correction_age = 0.85
    return base * bonus_bestseller * correction_age


# ─────────────────────── 3. Revenue mensuel estimé ───────────────────────────

def calc_monthly_revenue(total_sales: float, age_mois: int, price: float) -> float:
    ventes_mensuelles = total_sales / max(age_mois, 1)
    if 3 <= price <= 15:
        mult_prix = 1.2
    elif 15 < price <= 30:
        mult_prix = 1.0
    elif price < 3:
        mult_prix = 0.7
    else:
        mult_prix = 0.8
    return ventes_mensuelles * price * 0.55 * mult_prix


def calc_total_revenue(total_sales: float, price: float) -> float:
    return total_sales * price * 0.55


def calc_monthly_sales(total_sales: float, age_mois: int) -> float:
    return total_sales / max(age_mois, 1)


# ─────────────────────── 4. Momentum Score ────────────────────────────────────

def calc_momentum(reviews_30j: int, reviews_total: int, last_updated_days: int = 999) -> float:
    if reviews_total == 0:
        return 0.0
    momentum = (reviews_30j / reviews_total) * 100
    if last_updated_days < 30:
        momentum *= 1.2
    return momentum


def get_momentum_label(momentum: float) -> str:
    if momentum > 0.5:
        return "🔥"
    elif momentum >= 0.2:
        return "📈"
    elif momentum >= 0.05:
        return "➡️"
    else:
        return "📉"


# ─────────────────────── 5. Score qualité /100 ────────────────────────────────

def calc_quality_score(
    rating: float,
    reviews_total: int,
    desc_words: int,
    has_common_core: bool,
    preview_count: int,
    has_bestseller: bool,
) -> int:
    score = 0
    if rating > 4.5:
        score += 25
    elif rating >= 4.0:
        score += 15

    if reviews_total > 100:
        score += 20
    elif reviews_total >= 50:
        score += 10

    if desc_words > 500:
        score += 15
    elif desc_words >= 200:
        score += 8

    if has_common_core:
        score += 15

    if preview_count >= 3:
        score += 15
    elif preview_count >= 1:
        score += 8

    if has_bestseller:
        score += 10

    return min(score, 100)


# ─────────────────────── 6. Score opportunité /100 ───────────────────────────

def calc_opportunity_score(
    momentum: float,
    max_momentum: float,
    monthly_revenue: float,
    max_revenue: float,
    quality_score: int,
    age_mois: int,
) -> float:
    momentum_norm = (momentum / max(max_momentum, 0.01)) * 100
    revenue_norm = (monthly_revenue / max(max_revenue, 0.01)) * 100

    if age_mois < 6:
        fraicheur = 100
    elif age_mois <= 12:
        fraicheur = 75
    elif age_mois <= 24:
        fraicheur = 50
    else:
        fraicheur = 25

    score = (
        momentum_norm * 0.35
        + revenue_norm * 0.30
        + quality_score * 0.20
        + fraicheur * 0.15
    )
    return min(round(score, 1), 100)


# ─────────────────────── Score optimisation SEO /100 ─────────────────────────

def calc_optim_score(title: str, keyword: str, rating: float, price: float,
                     has_bestseller: bool, has_image: bool, desc_words: int) -> int:
    score = 0
    if keyword and keyword.lower() in title.lower():
        score += 25
    if rating > 3.8:
        score += 20
    if 3 <= price <= 15:
        score += 20
    if has_bestseller:
        score += 15
    if has_image:
        score += 10
    if desc_words > 200:
        score += 10
    return min(score, 100)


# ─────────────────────── Enrich product ──────────────────────────────────────

def enrich_product(product: dict, keyword: str = "",
                   max_momentum: float = 1.0, max_revenue: float = 1000.0) -> dict:
    age_mois = calc_age_mois(product.get("date_published", ""))
    reviews_total = int(product.get("reviews_total") or 0)
    reviews_30j = int(product.get("reviews_30j") or 0)
    favoris = int(product.get("favoris") or 0)
    has_bestseller = bool(product.get("has_bestseller"))
    has_image = bool(product.get("has_image", True))
    desc_words = int(product.get("desc_words") or 0)
    price = float(product.get("price") or 0)
    rating = float(product.get("rating") or 0)
    title = product.get("title", "")
    has_common_core = bool(product.get("has_common_core"))
    preview_count = int(product.get("preview_count") or (1 if has_image else 0))
    last_updated_days = int(product.get("last_updated_days") or 999)

    total_sales = calc_total_sales(reviews_total, favoris, has_bestseller, age_mois)
    monthly_sales = calc_monthly_sales(total_sales, age_mois)
    monthly_revenue = calc_monthly_revenue(total_sales, age_mois, price)
    total_revenue = calc_total_revenue(total_sales, price)
    momentum = calc_momentum(reviews_30j, reviews_total, last_updated_days)
    market_proof = calc_market_proof(reviews_total, rating, favoris)
    quality_score = calc_quality_score(rating, reviews_total, desc_words, has_common_core, preview_count, has_bestseller)
    opportunity_score = calc_opportunity_score(momentum, max_momentum, monthly_revenue, max_revenue, quality_score, age_mois)
    optim_score = calc_optim_score(title, keyword, rating, price, has_bestseller, has_image, desc_words)

    product["age_mois"] = age_mois
    product["total_sales"] = round(total_sales, 1)
    product["monthly_sales"] = round(monthly_sales, 1)
    product["monthly_revenue"] = round(monthly_revenue, 2)
    product["total_revenue"] = round(total_revenue, 2)
    product["momentum"] = round(momentum, 4)
    product["momentum_label"] = get_momentum_label(momentum)
    product["market_proof"] = round(market_proof, 1)
    product["quality_score"] = quality_score
    product["opportunity_score"] = opportunity_score
    product["optim_score"] = optim_score

    return product


def enrich_products_batch(products: list, keyword: str = "") -> list:
    """Enrich a list of products with normalized scores (opportunity needs max values)."""
    enriched = [enrich_product(p, keyword) for p in products]
    max_momentum = max((p.get("momentum", 0) for p in enriched), default=1.0) or 1.0
    max_revenue = max((p.get("monthly_revenue", 0) for p in enriched), default=1.0) or 1.0
    for p in enriched:
        p["opportunity_score"] = calc_opportunity_score(
            p.get("momentum", 0), max_momentum,
            p.get("monthly_revenue", 0), max_revenue,
            p.get("quality_score", 0), p.get("age_mois", 12)
        )
    return enriched
