
"""
18_campaign_schema.py

Central schema definitions and validation utilities
for NEUROMARK AI Marketing Campaign Generator.
"""

from typing import Any, Dict, List, Optional


# ============================================================
# 1. BRAND PROFILE SCHEMA
# ============================================================

BRAND_PROFILE_SCHEMA = {
    "brand_name": str,
    "industry": str,
    "website": str,
    "product_service": str,
    "product_facts": str,
    "differentiators": str,
    "target_geography": str,
    "brand_tone": str,
    "language": str,
    "preferred_terminology": str,
    "approved_claims": str,
    "prohibited_phrases": str,
    "disclaimers": str,
    "brand_guidelines": str,
}


# ============================================================
# 2. CAMPAIGN BRIEF SCHEMA
# ============================================================

CAMPAIGN_BRIEF_SCHEMA = {
    "campaign_name": str,
    "objective": str,
    "product_service": str,
    "offer": str,
    "target_audience": str,
    "geography": str,
    "channels": str,
    "start_date": str,
    "end_date": str,
    "budget_range": str,
    "language": str,
    "call_to_action": str,
    "landing_page": str,
    "benefits": str,
    "proof_points": str,
    "restrictions": str,
    "success_metrics": str,
}


# ============================================================
# 3. CAMPAIGN STRATEGY SCHEMA
# ============================================================

CAMPAIGN_STRATEGY_SCHEMA = {
    "campaign_summary": str,
    "campaign_positioning": str,
    "strategic_approach": str,
    "audience_segments": list,
    "messaging_angles": list,
    "key_message": str,
    "supporting_messages": list,
    "channel_strategy": list,
    "execution_recommendations": list,
    "assumptions": list,
    "review_flags": list,
    "success_metrics": list,
}


# ============================================================
# 4. GENERATED CONTENT SCHEMA
# ============================================================

GENERATED_CONTENT_SCHEMA = {
    "campaign_name": str,
    "channel": str,
    "content_format": str,
    "headline": str,
    "primary_text": str,
    "caption": str,
    "subject_line": str,
    "preview_text": str,
    "email_body": str,
    "call_to_action": str,
    "hashtags": list,
    "creative_direction": str,
    "compliance_notes": list,
    "human_review_required": bool,
}


# ============================================================
# 5. CONTENT CALENDAR SCHEMA
# ============================================================

CONTENT_CALENDAR_SCHEMA = {
    "campaign_name": str,
    "content_title": str,
    "channel": str,
    "content_type": str,
    "scheduled_date": str,
    "scheduled_time": str,
    "content_description": str,
    "status": str,
}


# ============================================================
# 6. KPI PLAN SCHEMA
# ============================================================

KPI_PLAN_SCHEMA = {
    "campaign_name": str,
    "primary_objective": str,
    "target_ctr": (int, float),
    "target_conversion_rate": (int, float),
    "target_cpa": (int, float),
    "target_roas": (int, float),
    "target_engagement_rate": (int, float),
    "target_leads": int,
    "target_revenue": (int, float),
}


# ============================================================
# 7. ANALYTICS INPUT SCHEMA
# ============================================================

ANALYTICS_SCHEMA = {
    "clicks": (int, float),
    "impressions": (int, float),
    "ad_spend": (int, float),
    "conversions": (int, float),
    "attributed_revenue": (int, float),
    "engagements": (int, float),
    "reach": (int, float),
    "qualified_leads": (int, float),
    "landing_page_sessions": (int, float),
}


# ============================================================
# 8. SCHEMA VALIDATION ENGINE
# ============================================================

def validate_schema(
    data: Dict[str, Any],
    schema: Dict[str, Any],
    required_fields: Optional[List[str]] = None,
    allow_extra_fields: bool = True,
) -> List[str]:

    errors = []

    if not isinstance(data, dict):
        return ["Input data must be a dictionary."]

    if required_fields is None:
        required_fields = []

    # Check required fields
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
        elif data[field] is None or (
            isinstance(data[field], str) and not data[field].strip()
        ):
            errors.append(f"Required field '{field}' cannot be empty.")

    # Validate field types
    for field, expected_type in schema.items():

        if field not in data or data[field] is None:
            continue

        value = data[field]

        if expected_type is str:
            if not isinstance(value, str):
                errors.append(f"'{field}' must be a string.")

        elif expected_type is int:
            if isinstance(value, bool) or not isinstance(value, int):
                errors.append(f"'{field}' must be an integer.")

        elif expected_type is float:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"'{field}' must be a number.")

        elif isinstance(expected_type, tuple):
            if isinstance(value, bool) or not isinstance(value, expected_type):
                errors.append(
                    f"'{field}' has an invalid data type."
                )

        elif not isinstance(value, expected_type):
            errors.append(
                f"'{field}' must be of type {expected_type.__name__}."
            )

    # Check unexpected fields
    if not allow_extra_fields:
        for field in data:
            if field not in schema:
                errors.append(f"Unexpected field: {field}")

    return errors


# ============================================================
# 9. CAMPAIGN VALIDATION FUNCTIONS
# ============================================================

def validate_brand_profile(data):
    return validate_schema(
        data,
        BRAND_PROFILE_SCHEMA,
        required_fields=["brand_name", "product_service"],
    )


def validate_campaign_brief(data):
    return validate_schema(
        data,
        CAMPAIGN_BRIEF_SCHEMA,
        required_fields=[
            "campaign_name",
            "objective",
            "target_audience",
        ],
    )


def validate_campaign_strategy(data):
    return validate_schema(
        data,
        CAMPAIGN_STRATEGY_SCHEMA,
        required_fields=[
            "campaign_summary",
            "key_message",
            "channel_strategy",
        ],
    )


def validate_generated_content(data):
    return validate_schema(
        data,
        GENERATED_CONTENT_SCHEMA,
        required_fields=[
            "campaign_name",
            "channel",
            "content_format",
        ],
    )


def validate_content_calendar(data):
    return validate_schema(
        data,
        CONTENT_CALENDAR_SCHEMA,
        required_fields=[
            "campaign_name",
            "content_title",
            "channel",
            "scheduled_date",
        ],
    )


def validate_kpi_plan(data):
    errors = validate_schema(
        data,
        KPI_PLAN_SCHEMA,
        required_fields=[
            "campaign_name",
            "primary_objective",
        ],
    )

    for field, value in data.items():
        if field in KPI_PLAN_SCHEMA and field not in [
            "campaign_name",
            "primary_objective",
        ]:
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float)) and value < 0:
                errors.append(f"'{field}' cannot be negative.")

    return errors


def validate_analytics_data(data):
    errors = validate_schema(
        data,
        ANALYTICS_SCHEMA,
        required_fields=list(ANALYTICS_SCHEMA.keys()),
    )

    for field, value in data.items():
        if field in ANALYTICS_SCHEMA:
            if isinstance(value, (int, float)) and value < 0:
                errors.append(f"'{field}' cannot be negative.")

    return errors


# ============================================================
# 10. GENERAL VALIDATION HELPER
# ============================================================

def validate_campaign_data(
    data: Dict[str, Any],
    schema_name: str,
) -> Dict[str, Any]:

    validators = {
        "brand_profile": validate_brand_profile,
        "campaign_brief": validate_campaign_brief,
        "campaign_strategy": validate_campaign_strategy,
        "generated_content": validate_generated_content,
        "content_calendar": validate_content_calendar,
        "kpi_plan": validate_kpi_plan,
        "analytics": validate_analytics_data,
    }

    if schema_name not in validators:
        raise ValueError(
            f"Unknown schema: {schema_name}. "
            f"Available schemas: {list(validators.keys())}"
        )

    errors = validators[schema_name](data)

    return {
        "valid": len(errors) == 0,
        "schema": schema_name,
        "errors": errors,
        "error_count": len(errors),
    }


# ============================================================
# 11. SCHEMA INFORMATION
# ============================================================

def get_available_schemas():

    return {
        "brand_profile": BRAND_PROFILE_SCHEMA,
        "campaign_brief": CAMPAIGN_BRIEF_SCHEMA,
        "campaign_strategy": CAMPAIGN_STRATEGY_SCHEMA,
        "generated_content": GENERATED_CONTENT_SCHEMA,
        "content_calendar": CONTENT_CALENDAR_SCHEMA,
        "kpi_plan": KPI_PLAN_SCHEMA,
        "analytics": ANALYTICS_SCHEMA,
    }


def get_schema_fields(schema_name):

    schemas = get_available_schemas()

    if schema_name not in schemas:
        raise ValueError(f"Unknown schema: {schema_name}")

    return list(schemas[schema_name].keys())
