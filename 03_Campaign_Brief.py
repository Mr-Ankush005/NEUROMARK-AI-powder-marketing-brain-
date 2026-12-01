import importlib.util
from pathlib import Path
from datetime import date
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent


def load_module(filename, module_name):
    path = BASE_DIR / filename

    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


manager = load_module(
    "12_campaign_generator.py",
    "campaign_manager_module"
)


def render_page():

    st.header("📋 Campaign Brief Builder")
    st.caption("Define the objectives and requirements of your campaign.")

    objectives = [
        "Brand Awareness",
        "Engagement",
        "Website Traffic",
        "Lead Generation",
        "Sales Support",
        "Event Registration",
        "Customer Retention"
    ]

    channels_list = [
        "Instagram",
        "Facebook",
        "LinkedIn",
        "X",
        "YouTube",
        "Email",
        "Blog",
        "Google Search Ads"
    ]

    with st.form("campaign_brief_form"):

        st.subheader("Campaign Information")

        campaign_name = st.text_input("Campaign Name *")

        objective = st.selectbox(
            "Campaign Objective *",
            objectives
        )

        product_service = st.text_area(
            "Product / Service to Promote *"
        )

        offer = st.text_area(
            "Offer or Promotion"
        )

        st.subheader("Audience")

        target_audience = st.text_area(
            "Target Audience *",
            help="Describe broad audiences using needs, interests and context."
        )

        geography = st.text_input(
            "Target Geography *"
        )

        st.subheader("Channels and Schedule")

        channels = st.multiselect(
            "Marketing Channels *",
            channels_list
        )

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Campaign Start Date",
                value=date.today()
            )

        with col2:
            end_date = st.date_input(
                "Campaign End Date",
                value=date.today()
            )

        budget_range = st.selectbox(
            "Estimated Budget Range",
            [
                "Not specified",
                "Under ₹10,000",
                "₹10,000 - ₹25,000",
                "₹25,000 - ₹50,000",
                "₹50,000 - ₹1,00,000",
                "₹1,00,000+",
                "Custom"
            ]
        )

        st.subheader("Campaign Messaging")

        language = st.selectbox(
            "Campaign Language",
            [
                "English",
                "Hindi",
                "Bengali",
                "English and Hindi",
                "English and Bengali",
                "Other"
            ]
        )

        call_to_action = st.text_input(
            "Call to Action *",
            placeholder="Example: Register Now, Learn More"
        )

        landing_page = st.text_input(
            "Landing Page URL"
        )

        benefits = st.text_area(
            "Product / Service Benefits"
        )

        proof_points = st.text_area(
            "Proof Points or Supporting Evidence"
        )

        restrictions = st.text_area(
            "Campaign Restrictions"
        )

        success_metrics = st.text_area(
            "Campaign Success Metrics",
            placeholder="Example: clicks, leads, registrations"
        )

        submitted = st.form_submit_button(
            "💾 Save Campaign Brief",
            use_container_width=True
        )

    if submitted:

        data = {
            "campaign_name": campaign_name,
            "objective": objective,
            "product_service": product_service,
            "offer": offer,
            "target_audience": target_audience,
            "geography": geography,
            "channels": channels,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "budget_range": budget_range,
            "language": language,
            "call_to_action": call_to_action,
            "landing_page": landing_page,
            "benefits": benefits,
            "proof_points": proof_points,
            "restrictions": restrictions,
            "success_metrics": success_metrics
        }

        success, errors = manager.save_brief(data)

        if success:
            st.success("Campaign brief saved successfully!")
            st.rerun()
        else:
            for error in errors:
                st.error(error)

    st.divider()

    st.subheader("Saved Campaign Briefs")

    saved_briefs = manager.get_briefs()

    if saved_briefs:

        for brief in saved_briefs:

            with st.expander(
                f"{brief['campaign_name']} — {brief['objective']}"
            ):

                st.write("**Audience:**", brief["target_audience"])
                st.write("**Geography:**", brief["geography"])
                st.write("**Channels:**", brief["channels"])
                st.write("**Budget:**", brief["budget_range"])
                st.write("**Timeline:**",
                         brief["start_date"], "to", brief["end_date"])
                st.write("**CTA:**", brief["call_to_action"])
                st.write("**Success Metrics:**", brief["success_metrics"])

    else:
        st.info("No campaign briefs have been saved yet.")


if __name__ == "__main__":
    render_page()