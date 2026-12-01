import importlib.util
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent


def load_module(filename, module_name):
    path = BASE_DIR / filename

    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


manager = load_module("11_brand_manager.py", "brand_manager_module")


def render_page():
    st.header("🏢 Brand Profile")
    st.caption("Configure your brand identity and content guidelines.")

    profile = manager.get_profile() or {}

    with st.form("brand_profile_form"):

        st.subheader("Basic Brand Information")

        brand_name = st.text_input(
            "Brand Name *",
            value=profile.get("brand_name", "")
        )

        industry = st.text_input(
            "Industry *",
            value=profile.get("industry", "")
        )

        website = st.text_input(
            "Website",
            value=profile.get("website", "")
        )

        product_service = st.text_area(
            "Product / Service Description *",
            value=profile.get("product_service", "")
        )

        st.subheader("Business Information")

        product_facts = st.text_area(
            "Verified Product Facts",
            value=profile.get("product_facts", ""),
            help="Only provide factual information that can be verified."
        )

        differentiators = st.text_area(
            "Unique Differentiators",
            value=profile.get("differentiators", "")
        )

        target_geography = st.text_input(
            "Target Geography",
            value=profile.get("target_geography", "")
        )

        st.subheader("Brand Voice")

        tone_options = [
            "Professional",
            "Friendly",
            "Premium",
            "Playful",
            "Educational",
            "Authoritative",
            "Minimalist",
            "Custom"
        ]

        current_tone = profile.get("brand_tone", "Professional")

        tone_index = (
            tone_options.index(current_tone)
            if current_tone in tone_options
            else 0
        )

        brand_tone = st.selectbox(
            "Brand Tone *",
            tone_options,
            index=tone_index
        )

        language_options = [
            "English",
            "Hindi",
            "Bengali",
            "English and Hindi",
            "English and Bengali",
            "Other"
        ]

        current_language = profile.get("language", "English")

        language_index = (
            language_options.index(current_language)
            if current_language in language_options
            else 0
        )

        language = st.selectbox(
            "Preferred Language",
            language_options,
            index=language_index
        )

        preferred_terminology = st.text_area(
            "Preferred Terminology",
            value=profile.get("preferred_terminology", ""),
            help="Words, phrases or naming conventions the brand prefers."
        )

        st.subheader("Marketing Controls")

        approved_claims = st.text_area(
            "Approved Claims",
            value=profile.get("approved_claims", ""),
            help="Claims supported by reliable business evidence."
        )

        prohibited_phrases = st.text_area(
            "Prohibited Claims or Phrases",
            value=profile.get("prohibited_phrases", ""),
            help="Words or claims that should not appear in generated content."
        )

        disclaimers = st.text_area(
            "Mandatory Disclaimers",
            value=profile.get("disclaimers", "")
        )

        brand_guidelines = st.text_area(
            "Additional Brand Guidelines",
            value=profile.get("brand_guidelines", "")
        )

        submitted = st.form_submit_button(
            "💾 Save Brand Profile",
            use_container_width=True
        )

    if submitted:

        data = {
            "brand_name": brand_name,
            "industry": industry,
            "website": website,
            "product_service": product_service,
            "product_facts": product_facts,
            "differentiators": differentiators,
            "target_geography": target_geography,
            "brand_tone": brand_tone,
            "language": language,
            "preferred_terminology": preferred_terminology,
            "approved_claims": approved_claims,
            "prohibited_phrases": prohibited_phrases,
            "disclaimers": disclaimers,
            "brand_guidelines": brand_guidelines
        }

        success, errors = manager.save_profile(data)

        if success:
            st.success("Brand profile saved successfully!")
            st.rerun()
        else:
            for error in errors:
                st.error(error)


if __name__ == "__main__":
    render_page()