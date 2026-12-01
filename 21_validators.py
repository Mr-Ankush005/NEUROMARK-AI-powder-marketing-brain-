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