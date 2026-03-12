"""
nlp_entity_extractor.py
========================
Standalone NLP module for extracting Time, Region, and Metric entities
from natural language queries.

This file is 100% independent — it does NOT import or modify any ML file.
It is called by nlp_pipeline.py.

Place at: Project Phase 5/Project Phase/nlp/nlp_entity_extractor.py
"""

import re
from typing import Optional


# ─────────────────────────────────────────────────────────────────────────────
# TIME ENTITY
# ─────────────────────────────────────────────────────────────────────────────

TIME_PATTERNS = {
    "next_year":    [r"\bnext year\b", r"\bnext 12 months\b", r"\bcoming year\b"],
    "next_quarter": [r"\bnext quarter\b", r"\bnext 3 months\b", r"\bcoming quarter\b"],
    "next_month":   [r"\bnext month\b", r"\bnext 30 days\b", r"\bcoming month\b"],
    "last_year":    [r"\blast year\b", r"\bprevious year\b", r"\bpast year\b", r"\bover the year\b"],
    "last_quarter": [r"\blast quarter\b", r"\bprevious quarter\b", r"\bpast quarter\b"],
    "last_month":   [r"\blast month\b", r"\bprevious month\b", r"\bpast month\b"],
    "this_year":    [r"\bthis year\b", r"\bcurrent year\b", r"\bso far this year\b"],
    "this_quarter": [r"\bthis quarter\b", r"\bcurrent quarter\b"],
    "this_month":   [r"\bthis month\b", r"\bcurrent month\b"],
    "n_months":     [r"\b(\d+)\s+months?\b"],
    "n_years":      [r"\b(\d+)\s+years?\b"],
    "future":       [r"\bforecast\b", r"\bpredict\b", r"\bprojection\b",
                     r"\bwill be\b", r"\bexpected\b", r"\bfuture\b", r"\bgoing forward\b"],
}

TIME_LABELS = {
    "next_year":    "next year",
    "next_quarter": "next quarter",
    "next_month":   "next month",
    "last_year":    "last year",
    "last_quarter": "last quarter",
    "last_month":   "last month",
    "this_year":    "this year",
    "this_quarter": "this quarter",
    "this_month":   "this month",
    "n_months":     "{n} months",
    "n_years":      "{n} years",
    "future":       "the future",
}

TIME_CONTEXT_PHRASES = {
    "next_year":    "looking ahead to next year",
    "next_quarter": "for the coming quarter",
    "next_month":   "for next month",
    "last_year":    "over the past year",
    "last_quarter": "over the last quarter",
    "last_month":   "over the last month",
    "this_year":    "for this year so far",
    "this_quarter": "for this quarter",
    "this_month":   "for this month",
    "future":       "going forward",
    "n_months":     "over the next {n} months",
    "n_years":      "over the next {n} years",
}


def extract_time(query: str) -> dict:
    """
    Extract time entity from a natural language query.

    Returns:
        {
            "period":  str | None   e.g. "next_year", "last_month"
            "label":   str | None   e.g. "next year", "last month"
            "context": str | None   e.g. "looking ahead to next year"
            "n":       int | None   for n_months / n_years
        }
    """
    q = query.lower()
    for period, patterns in TIME_PATTERNS.items():
        for pattern in patterns:
            match = re.search(pattern, q)
            if match:
                n = None
                label   = TIME_LABELS[period]
                context = TIME_CONTEXT_PHRASES.get(period, "")
                if period in ("n_months", "n_years"):
                    try:
                        n       = int(match.group(1))
                        label   = label.format(n=n)
                        context = context.format(n=n)
                    except (IndexError, ValueError):
                        pass
                return {"period": period, "label": label, "context": context, "n": n}

    return {"period": None, "label": None, "context": None, "n": None}


# ─────────────────────────────────────────────────────────────────────────────
# REGION ENTITY
# ─────────────────────────────────────────────────────────────────────────────

REGION_PATTERNS = {
    "Tier 1": [
        r"\btier\s*1\b", r"\bmetro\b", r"\bmetropolitan\b",
        r"\bmajor cit\w*\b", r"\bbig cit\w*\b", r"\blarge cit\w*\b"
    ],
    "Tier 2": [
        r"\btier\s*2\b", r"\bsecond.tier\b", r"\bmid.tier\b",
        r"\bmedium cit\w*\b", r"\bsmaller cit\w*\b"
    ],
    "Tier 3": [
        r"\btier\s*3\b", r"\bsmall cit\w*\b", r"\btown\b",
        r"\brural\b", r"\bsemi.urban\b"
    ],
}

REGION_LABELS = {
    "Tier 1": "Tier 1 (Metro) cities",
    "Tier 2": "Tier 2 cities",
    "Tier 3": "Tier 3 (smaller) cities",
}


def extract_region(query: str) -> dict:
    """
    Extract city tier / region from a natural language query.

    Returns:
        {
            "city_tier": "Tier 1" | "Tier 2" | "Tier 3" | None
            "label":     str | None
        }
    """
    q = query.lower()
    for tier, patterns in REGION_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, q):
                return {"city_tier": tier, "label": REGION_LABELS[tier]}

    return {"city_tier": None, "label": None}


# ─────────────────────────────────────────────────────────────────────────────
# METRIC ENTITY
# ─────────────────────────────────────────────────────────────────────────────

# Natural language phrase → dataset column name
METRIC_MAP = {
    "monthly income":           "monthly_income",
    "income":                   "monthly_income",
    "salary":                   "monthly_income",
    "earnings":                 "monthly_income",
    "monthly online orders":    "monthly_online_orders",
    "online orders":            "monthly_online_orders",
    "monthly orders":           "monthly_online_orders",
    "orders":                   "monthly_online_orders",
    "store visits":             "monthly_store_visits",
    "monthly store visits":     "monthly_store_visits",
    "visits":                   "monthly_store_visits",
    "average online spend":     "avg_online_spend",
    "avg online spend":         "avg_online_spend",
    "online spend":             "avg_online_spend",
    "online spending":          "avg_online_spend",
    "average store spend":      "avg_store_spend",
    "avg store spend":          "avg_store_spend",
    "store spend":              "avg_store_spend",
    "store spending":           "avg_store_spend",
    "discount sensitivity":     "discount_sensitivity",
    "discounts":                "discount_sensitivity",
    "brand loyalty score":      "brand_loyalty_score",
    "brand loyalty":            "brand_loyalty_score",
    "loyalty":                  "brand_loyalty_score",
    "tech savvy score":         "tech_savvy_score",
    "tech savvy":               "tech_savvy_score",
    "tech savviness":           "tech_savvy_score",
    "social media hours":       "social_media_hours",
    "social media":             "social_media_hours",
    "daily internet hours":     "daily_internet_hours",
    "internet hours":           "daily_internet_hours",
    "internet usage":           "daily_internet_hours",
    "average delivery days":    "avg_delivery_days",
    "delivery days":            "avg_delivery_days",
    "delivery time":            "avg_delivery_days",
    "impulse buying score":     "impulse_buying_score",
    "impulse buying":           "impulse_buying_score",
    "environmental awareness":  "environmental_awareness",
    "return frequency":         "return_frequency",
    "returns":                  "return_frequency",
    "payment trust":            "online_payment_trust_score",
    "online payment trust":     "online_payment_trust_score",
    "trust score":              "online_payment_trust_score",
    "smartphone usage":         "smartphone_usage_years",
    "smartphone years":         "smartphone_usage_years",
    "time pressure":            "time_pressure_level",
    "free returns":             "free_return_importance",
    "product availability":     "product_availability_online",
    "touch feel":               "need_touch_feel_score",
    "age":                      "age",
    "shopping preference":      "shopping_preference",
    "spending":                 "avg_online_spend",
}

METRIC_DISPLAY = {
    "monthly_income":               "Monthly Income",
    "monthly_online_orders":        "Monthly Online Orders",
    "monthly_store_visits":         "Monthly Store Visits",
    "avg_online_spend":             "Average Online Spend",
    "avg_store_spend":              "Average Store Spend",
    "discount_sensitivity":         "Discount Sensitivity",
    "brand_loyalty_score":          "Brand Loyalty",
    "tech_savvy_score":             "Tech Savviness",
    "social_media_hours":           "Social Media Hours",
    "daily_internet_hours":         "Daily Internet Hours",
    "avg_delivery_days":            "Average Delivery Days",
    "impulse_buying_score":         "Impulse Buying Score",
    "environmental_awareness":      "Environmental Awareness",
    "return_frequency":             "Return Frequency",
    "online_payment_trust_score":   "Online Payment Trust",
    "smartphone_usage_years":       "Smartphone Usage",
    "time_pressure_level":          "Time Pressure Level",
    "free_return_importance":       "Free Return Importance",
    "product_availability_online":  "Product Availability Online",
    "need_touch_feel_score":        "Need Touch-Feel Score",
    "age":                          "Age",
    "shopping_preference":          "Shopping Preference",
}


def extract_metric(query: str) -> dict:
    """
    Extract the primary metric from a natural language query.
    Longer phrases match first to avoid partial matches.

    Returns:
        {
            "column":  str | None   dataset column name
            "label":   str | None   human-readable display name
        }
    """
    q = query.lower()
    for phrase, column in sorted(METRIC_MAP.items(), key=lambda x: -len(x[0])):
        if phrase in q:
            return {
                "column": column,
                "label":  METRIC_DISPLAY.get(column, column.replace("_", " ").title())
            }

    return {"column": None, "label": None}


# ─────────────────────────────────────────────────────────────────────────────
# COMBINED EXTRACTOR
# ─────────────────────────────────────────────────────────────────────────────

def extract_all_entities(query: str) -> dict:
    """
    Run all three extractors on a query and return combined result.

    Returns:
        {
            "time":      { period, label, context, n }
            "region":    { city_tier, label }
            "metric":    { column, label }
            "raw_query": original query string
        }
    """
    return {
        "time":      extract_time(query),
        "region":    extract_region(query),
        "metric":    extract_metric(query),
        "raw_query": query,
    }


# ─────────────────────────────────────────────────────────────────────────────
# SELF TEST
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    tests = [
        "Show the trend of monthly online orders this month",
        "Predict monthly income for next year in Tier 1 cities",
        "Compare discount sensitivity between genders in metro areas",
        "What will online spending look like in the next 6 months",
        "Give me an overview of brand loyalty last quarter",
        "How has tech savviness changed in Tier 3 cities over the last year",
    ]

    print("=" * 60)
    print("NLP ENTITY EXTRACTOR — SELF TEST")
    print("=" * 60)

    for q in tests:
        e = extract_all_entities(q)
        print(f"\nQuery  : {q}")
        print(f"  Time   → period={e['time']['period']!r:15}  label={e['time']['label']!r}")
        print(f"  Region → tier  ={e['region']['city_tier']!r:15}  label={e['region']['label']!r}")
        print(f"  Metric → col   ={e['metric']['column']!r:30}  label={e['metric']['label']!r}")
