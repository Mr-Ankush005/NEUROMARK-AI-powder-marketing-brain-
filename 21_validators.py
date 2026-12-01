def validate_brand_profile(data):
    errors = []

    if not data.get("brand_name", "").strip():
        errors.append("Brand name is required.")

    if not data.get("industry", "").strip():
        errors.append("Industry is required.")

    if not data.get("product_service", "").strip():
        errors.append("Product or service description is required.")

    if not data.get("brand_tone", "").strip():
        errors.append("Brand tone must be selected.")

    return errors
def validate_campaign_brief(data):
    errors = []

    required_fields = {
        "campaign_name": "Campaign name",
        "objective": "Campaign objective",
        "product_service": "Product or service",
        "target_audience": "Target audience",
        "geography": "Target geography",
        "channels": "At least one marketing channel",
        "call_to_action": "Call to action"
    }

    for field, label in required_fields.items():

        value = data.get(field)

        if not value:
            errors.append(f"{label} is required.")

        elif isinstance(value, str) and not value.strip():
            errors.append(f"{label} is required.")

    if data.get("start_date") and data.get("end_date"):

        if data["end_date"] < data["start_date"]:
            errors.append("End date cannot be earlier than start date.")

    return errors