import json
import pandas as pd
import streamlit as st


def calculate_kpis(
    budget: float,
    target_cpm: float,
    target_ctr_pct: float,
    target_conv_rate_pct: float,
    avg_order_value: float,
) -> dict:
    impressions = (budget / target_cpm) * 1000 if target_cpm > 0 else 0.0
    clicks = impressions * (target_ctr_pct / 100.0)
    conversions = clicks * (target_conv_rate_pct / 100.0)
    projected_revenue = conversions * avg_order_value
    roas = projected_revenue / budget if budget > 0 else 0.0
    cpa = budget / conversions if conversions > 0 else 0.0

    return {
        "budget": round(budget, 2),
        "impressions": int(round(impressions)),
        "clicks": int(round(clicks)),
        "conversions": int(round(conversions)),
        "projected_revenue": round(projected_revenue, 2),
        "roas": round(roas, 2),
        "cpa": round(cpa, 2),
    }


def render_page() -> None:
    st.header("📈 KPI Planner")
    st.caption(
        "Set campaign targets, model funnel metrics, and save a KPI plan for your workflow."
    )

    active_campaign = st.session_state.get("active_campaign", {})
    default_budget = float(active_campaign.get("budget", 50000.0))
    default_campaign_name = active_campaign.get("name", "Powder Marketing Campaign")

    with st.form("kpi_planner_form"):
        col1, col2 = st.columns(2)

        with col1:
            campaign_name = st.text_input("Campaign Name", value=default_campaign_name)
            objective = st.selectbox(
                "Primary Objective",
                [
                    "Brand Awareness",
                    "Traffic & Engagement",
                    "Leads / Signups",
                    "Direct Sales / ROAS",
                ],
            )
            budget = st.number_input(
                "Total Budget (₹ / $)",
                min_value=0.0,
                value=default_budget,
                step=1000.0,
            )
            avg_order_value = st.number_input(
                "Average Order / Lead Value",
                min_value=0.0,
                value=1200.0,
                step=50.0,
            )

        with col2:
            target_cpm = st.number_input(
                "Target CPM (cost per 1,000 impressions)",
                min_value=1.0,
                value=250.0,
                step=10.0,
            )
            target_ctr_pct = st.number_input(
                "Target CTR (%)",
                min_value=0.01,
                value=1.8,
                step=0.1,
                format="%.2f",
            )
            target_conv_rate_pct = st.number_input(
                "Target Conversion Rate (%)",
                min_value=0.01,
                value=2.5,
                step=0.1,
                format="%.2f",
            )
            reporting_cadence = st.selectbox(
                "Tracking Cadence",
                ["Daily", "Weekly", "Bi-Weekly", "Monthly"],
            )

        submitted = st.form_submit_button("Calculate & Save KPI Plan")

    kpis = calculate_kpis(
        budget=budget,
        target_cpm=target_cpm,
        target_ctr_pct=target_ctr_pct,
        target_conv_rate_pct=target_conv_rate_pct,
        avg_order_value=avg_order_value,
    )

    st.divider()
    st.subheader("Projected Funnel & KPI Targets")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Est. Impressions", f"{kpis['impressions']:,}")
    m2.metric("Est. Clicks", f"{kpis['clicks']:,}")
    m3.metric("Est. Conversions", f"{kpis['conversions']:,}")
    m4.metric("Projected ROAS", f"{kpis['roas']:.2f}x")

    m5, m6 = st.columns(2)
    m5.metric("Estimated CPA", f"{kpis['cpa']:,.2f}")
    m6.metric("Projected Revenue", f"{kpis['projected_revenue']:,.2f}")

    plan_payload = {
        "campaign_name": campaign_name,
        "objective": objective,
        "reporting_cadence": reporting_cadence,
        "inputs": {
            "budget": budget,
            "target_cpm": target_cpm,
            "target_ctr_pct": target_ctr_pct,
            "target_conv_rate_pct": target_conv_rate_pct,
            "avg_order_value": avg_order_value,
        },
        "targets": kpis,
    }

    if submitted:
        st.session_state["kpi_plan"] = plan_payload
        st.success("KPI plan saved to session state (`st.session_state['kpi_plan']`).")

    with st.expander("View KPI Plan JSON & Table"):
        df = pd.DataFrame([kpis])
        st.dataframe(df, use_container_width=True)
        st.json(plan_payload)
        st.download_button(
            label="Download KPI Plan (JSON)",
            data=json.dumps(plan_payload, indent=2),
            file_name="kpi_plan.json",
            mime="application/json",
        )


if __name__ == "__main__":
    st.set_page_config(page_title="KPI Planner", layout="wide")
    render_page()