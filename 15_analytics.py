
from typing import Optional


def safe_divide(numerator, denominator):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return numerator / denominator


def validate_non_negative(data):
    for key, value in data.items():
        if value is None:
            continue

        if not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be a number.")

        if value < 0:
            raise ValueError(f"{key} cannot be negative.")

    return True


def calculate_kpis(data):
    required_fields = [
        "clicks",
        "impressions",
        "ad_spend",
        "conversions",
        "attributed_revenue",
        "engagements",
        "reach",
        "qualified_leads",
        "landing_page_sessions"
    ]

    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")

    validate_non_negative(data)

    clicks = data["clicks"]
    impressions = data["impressions"]
    ad_spend = data["ad_spend"]
    conversions = data["conversions"]
    revenue = data["attributed_revenue"]
    engagements = data["engagements"]
    reach = data["reach"]
    leads = data["qualified_leads"]
    sessions = data["landing_page_sessions"]

    engagement_denominator = data.get("engagement_denominator", "reach")

    if engagement_denominator == "reach":
        engagement_base = reach
    elif engagement_denominator == "impressions":
        engagement_base = impressions
    else:
        raise ValueError(
            "engagement_denominator must be 'reach' or 'impressions'."
        )

    return {
        "CTR": {
            "value": (
                safe_divide(clicks, impressions) * 100
                if safe_divide(clicks, impressions) is not None
                else None
            ),
            "unit": "%"
        },
        "CPC": {
            "value": safe_divide(ad_spend, clicks),
            "unit": "currency per click"
        },
        "Conversion Rate": {
            "value": (
                safe_divide(conversions, clicks) * 100
                if safe_divide(conversions, clicks) is not None
                else None
            ),
            "unit": "%"
        },
        "CPA": {
            "value": safe_divide(ad_spend, conversions),
            "unit": "currency per conversion"
        },
        "ROAS": {
            "value": safe_divide(revenue, ad_spend),
            "unit": "x"
        },
        "Engagement Rate": {
            "value": (
                safe_divide(engagements, engagement_base) * 100
                if safe_divide(engagements, engagement_base) is not None
                else None
            ),
            "unit": "%",
            "denominator": engagement_denominator
        },
        "Lead Rate": {
            "value": (
                safe_divide(leads, sessions) * 100
                if safe_divide(leads, sessions) is not None
                else None
            ),
            "unit": "%"
        }
    }


def format_kpi_results(results):
    formatted = {}

    for name, details in results.items():
        value = details["value"]

        if value is None:
            formatted[name] = "Not available (zero or missing denominator)"
        elif details["unit"] == "x":
            formatted[name] = f"{value:.2f}x"
        elif details["unit"] == "%":
            formatted[name] = f"{value:.2f}%"
        else:
            formatted[name] = f"{value:.2f}"

    return formatted
