"""TPT Analyser — Core Scoring Algorithms"""


# ═══════════════════════════════════════
# PRODUCT INDICATORS
# ═══════════════════════════════════════

def calculate_market_proof(reviews, rating, favorites):
    return (reviews * rating) + (favorites * 2)


def calculate_total_sales(reviews, favorites, is_bestseller, age_months):
    base = (reviews * 12) + (favorites * 3)
    bestseller_bonus = 1.3 if is_bestseller else 1.0
    if age_months < 6:
        age_correction = 1.4
    elif age_months <= 24:
        age_correction = 1.0
    else:
        age_correction = 0.85
    return base * bestseller_bonus * age_correction


def calculate_monthly_revenue(total_sales, age_months, price):
    if age_months == 0:
        age_months = 1
    monthly_sales = total_sales / age_months
    if 3 <= price <= 15:
        price_multiplier = 1.2
    elif price < 3:
        price_multiplier = 0.7
    elif price > 30:
        price_multiplier = 0.8
    else:
        price_multiplier = 1.0
    return monthly_sales * price * 0.55 * price_multiplier


def calculate_momentum(reviews_today, reviews_yesterday, reviews_total, days_since_update):
    if reviews_total == 0:
        return {"score": 0, "status": "declining", "emoji": "📉"}
    reviews_gained = reviews_today - reviews_yesterday
    momentum = (reviews_gained / reviews_total) * 100
    if days_since_update < 30:
        momentum *= 1.2
    if momentum > 0.5:
        status = "exploding"
        emoji = "🔥"
    elif momentum > 0.2:
        status = "growing"
        emoji = "📈"
    elif momentum > 0.05:
        status = "stable"
        emoji = "➡️"
    else:
        status = "declining"
        emoji = "📉"
    return {"score": round(momentum, 3), "status": status, "emoji": emoji}


def calculate_quality_score(rating, reviews, description_length,
                             has_common_core, preview_count, is_bestseller):
    score = 0
    if rating > 4.5:
        score += 25
    elif rating > 4.0:
        score += 15
    if reviews > 100:
        score += 20
    elif reviews > 50:
        score += 10
    if description_length > 500:
        score += 15
    elif description_length > 200:
        score += 8
    if has_common_core:
        score += 15
    if preview_count >= 3:
        score += 15
    elif preview_count >= 1:
        score += 8
    if is_bestseller:
        score += 10
    return min(score, 100)


def calculate_opportunity_score(momentum_score, monthly_revenue, quality_score,
                                 age_months, max_momentum, max_revenue):
    momentum_norm = (momentum_score / max_momentum) * 100 if max_momentum > 0 else 0
    revenue_norm = (monthly_revenue / max_revenue) * 100 if max_revenue > 0 else 0
    if age_months < 6:
        freshness = 100
    elif age_months < 12:
        freshness = 75
    elif age_months < 24:
        freshness = 50
    else:
        freshness = 25
    score = (
        momentum_norm * 0.35 +
        revenue_norm * 0.30 +
        quality_score * 0.20 +
        freshness * 0.15
    )
    return round(min(score, 100), 1)


# ═══════════════════════════════════════
# STORE INDICATORS
# ═══════════════════════════════════════

def calculate_store_authority(store_reviews, store_rating, followers, nb_bestsellers):
    return ((store_reviews * store_rating) + (followers * 3) + (nb_bestsellers * 50))


def calculate_store_productivity(nb_products, store_age_months, days_since_last_product):
    if store_age_months == 0:
        store_age_months = 1
    products_per_month = nb_products / store_age_months
    productivity = products_per_month * 10
    if days_since_last_product < 30:
        productivity += 20
    elif days_since_last_product < 90:
        productivity += 10
    return round(productivity, 1)


def calculate_store_consistency(main_category_pct, store_rating):
    if main_category_pct > 70:
        consistency = 100
    elif main_category_pct > 50:
        consistency = 70
    else:
        consistency = 40
    if store_rating > 4.5:
        consistency += 10
    elif store_rating > 4.0:
        consistency += 5
    return min(consistency, 100)


def calculate_store_score(authority, productivity, consistency, store_rating,
                           max_authority, max_productivity):
    auth_norm = (authority / max_authority) * 100 if max_authority > 0 else 0
    prod_norm = (productivity / max_productivity) * 100 if max_productivity > 0 else 0
    score = (
        auth_norm * 0.40 +
        prod_norm * 0.30 +
        consistency * 0.20 +
        (store_rating * 25) * 0.10
    )
    score = round(min(score, 100), 1)
    if score > 80:
        badge = "👑 Dominant"
    elif score > 60:
        badge = "✅ Solide"
    elif score > 40:
        badge = "⚠️ Moyen"
    else:
        badge = "🌱 Débutant"
    return {"score": score, "badge": badge}


def calculate_final_opportunity(product_opportunity, store_score):
    return round(product_opportunity * 0.70 + store_score * 0.30, 1)


# ═══════════════════════════════════════
# BATCH ENRICHMENT
# ═══════════════════════════════════════

def enrich_product_full(product: dict, keyword: str = "",
                         max_momentum: float = 1.0, max_revenue: float = 1000.0) -> dict:
    """Enrich a product with all indicators."""
    from calculator import calc_age_mois

    age_months = calc_age_mois(product.get("date_published", ""))
    reviews = int(product.get("reviews_total") or 0)
    reviews_30j = int(product.get("reviews_30j") or 0)
    favorites = int(product.get("favoris") or 0)
    is_bestseller = bool(product.get("has_bestseller"))
    has_image = bool(product.get("has_image", True))
    desc_words = int(product.get("desc_words") or 0)
    price = float(product.get("price") or 0)
    rating = float(product.get("rating") or 0)
    title = product.get("title", "")
    has_common_core = bool(product.get("has_common_core"))
    preview_count = int(product.get("preview_count") or (1 if has_image else 0))
    days_since_update = int(product.get("days_since_update") or 999)

    # reviews_today approximated as reviews_total, reviews_yesterday as reviews_total - reviews_30j
    reviews_yesterday = max(reviews - reviews_30j, 0)

    total_sales = calculate_total_sales(reviews, favorites, is_bestseller, age_months)
    monthly_sales = total_sales / max(age_months, 1)
    monthly_revenue = calculate_monthly_revenue(total_sales, age_months, price)
    total_revenue = total_sales * price * 0.55
    market_proof = calculate_market_proof(reviews, rating, favorites)
    momentum_data = calculate_momentum(reviews, reviews_yesterday, reviews, days_since_update)
    momentum_score = momentum_data["score"]
    quality_score = calculate_quality_score(rating, reviews, desc_words, has_common_core, preview_count, is_bestseller)
    opportunity_score = calculate_opportunity_score(momentum_score, monthly_revenue, quality_score, age_months, max_momentum, max_revenue)

    # Store score (estimated from product data)
    store_authority = calculate_store_authority(reviews, rating, favorites, 1 if is_bestseller else 0)
    store_productivity = calculate_store_productivity(1, max(age_months, 1), days_since_update)
    store_consistency = calculate_store_consistency(70, rating)
    store_data = calculate_store_score(store_authority, store_productivity, store_consistency, rating, max(store_authority, 1), max(store_productivity, 1))
    final_opportunity = calculate_final_opportunity(opportunity_score, store_data["score"])

    # Optim score (SEO)
    optim_score = 0
    if keyword and keyword.lower() in title.lower():
        optim_score += 25
    if rating > 3.8:
        optim_score += 20
    if 3 <= price <= 15:
        optim_score += 20
    if is_bestseller:
        optim_score += 15
    if has_image:
        optim_score += 10
    if desc_words > 200:
        optim_score += 10
    optim_score = min(optim_score, 100)

    product["age_mois"] = age_months
    product["total_sales"] = round(total_sales, 1)
    product["monthly_sales"] = round(monthly_sales, 1)
    product["monthly_revenue"] = round(monthly_revenue, 2)
    product["total_revenue"] = round(total_revenue, 2)
    product["market_proof"] = round(market_proof, 1)
    product["quality_score"] = quality_score
    product["opportunity_score"] = opportunity_score
    product["optim_score"] = optim_score
    product["momentum"] = momentum_score
    product["momentum_label"] = momentum_data["emoji"]
    product["momentum_status"] = momentum_data["status"]
    product["final_opportunity_score"] = final_opportunity
    product["store_score"] = store_data["score"]
    product["store_badge"] = store_data["badge"]

    product["indicators"] = {
        "market_proof": round(market_proof, 1),
        "total_sales_est": round(total_sales, 1),
        "monthly_revenue_est": round(monthly_revenue, 2),
        "momentum": momentum_data,
        "quality_score": quality_score,
        "opportunity_score": opportunity_score,
        "final_opportunity_score": final_opportunity,
    }
    product["store"] = {
        "name": product.get("shop_name", ""),
        "score": store_data["score"],
        "badge": store_data["badge"],
        "products_per_month": round(1 / max(age_months, 1), 2),
        "days_since_last_product": days_since_update,
    }

    return product


def enrich_batch(products: list, keyword: str = "") -> list:
    """Enrich a list with normalized max values for opportunity score."""
    # First pass: get raw values
    partial = []
    for p in products:
        from calculator import calc_age_mois
        age = calc_age_mois(p.get("date_published", ""))
        reviews = int(p.get("reviews_total") or 0)
        reviews_30j = int(p.get("reviews_30j") or 0)
        reviews_yesterday = max(reviews - reviews_30j, 0)
        favorites = int(p.get("favoris") or 0)
        is_bestseller = bool(p.get("has_bestseller"))
        price = float(p.get("price") or 0)
        total_sales = calculate_total_sales(reviews, favorites, is_bestseller, age)
        monthly_revenue = calculate_monthly_revenue(total_sales, age, price)
        m = calculate_momentum(reviews, reviews_yesterday, reviews, int(p.get("days_since_update") or 999))
        partial.append((p, monthly_revenue, m["score"]))

    max_revenue = max((r for _, r, _ in partial), default=1.0) or 1.0
    max_momentum = max((m for _, _, m in partial), default=1.0) or 1.0

    return [enrich_product_full(p, keyword, max_momentum, max_revenue) for p, _, _ in partial]
