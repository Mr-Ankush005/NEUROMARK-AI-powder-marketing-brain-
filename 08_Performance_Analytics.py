from pathlib import Path
import pandas as pd
import streamlit as st

DEFAULT_DATASET_PATH = Path(__file__).resolve().parent / "Dataset" / "marketing_campaign_dataset.csv"


@st.cache_data
def _load_fallback_dataset(csv_path: Path) -> pd.DataFrame | None:
    if not csv_path.exists():
        return None
    try:
        return pd.read_csv(csv_path)
    except Exception as exc:
        st.error(f"Could not read dataset: {exc}")
        return None


def _get_dataset() -> pd.DataFrame | None:
    for key in ("dataset", "uploaded_df", "active_dataset", "df"):
        val = st.session_state.get(key)
        if isinstance(val, pd.DataFrame) and not val.empty:
            return val.copy()
    return _load_fallback_dataset(DEFAULT_DATASET_PATH)


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    lower_map = {col.lower(): col for col in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    for col in df.columns:
        c_low = col.lower()
        for cand in candidates:
            if cand.lower() in c_low:
                return col
    return None


def _to_numeric_series(df: pd.DataFrame, col_name: str | None) -> pd.Series | None:
    if not col_name or col_name not in df.columns:
        return None
    cleaned = df[col_name].astype(str).str.replace(r"[^0-9.\-]", "", regex=True)
    series = pd.to_numeric(cleaned, errors="coerce")
    return series if series.notna().any() else None


def render_page() -> None:
    st.header("📊 Performance Analytics")
    st.caption(
        "Analyze historical campaign performance, channel breakdowns, and KPI plan targets."
    )

    df = _get_dataset()
    if df is None or df.empty:
        st.warning(
            "No dataset available. Upload a CSV in **Dataset Manager** or place it at "
            "`Dataset/marketing_campaign_dataset.csv`."
        )
        return

    # Optional filters based on common categorical columns
    channel_col = _find_column(df, ["Channel_Used", "channel", "platform", "source"])
    type_col = _find_column(df, ["Campaign_Type", "campaign_type", "type", "objective"])

    filtered_df = df.copy()
    filter_cols = st.columns(2)

    if channel_col:
        channels = ["All"] + sorted(filtered_df[channel_col].dropna().astype(str).unique().tolist())
        selected_channel = filter_cols[0].selectbox(f"Filter by {channel_col}", channels)
        if selected_channel != "All":
            filtered_df = filtered_df[filtered_df[channel_col].astype(str) == selected_channel]

    if type_col:
        types = ["All"] + sorted(filtered_df[type_col].dropna().astype(str).unique().tolist())
        selected_type = filter_cols[1].selectbox(f"Filter by {type_col}", types)
        if selected_type != "All":
            filtered_df = filtered_df[filtered_df[type_col].astype(str) == selected_type]

    # Detect common numeric campaign metrics if present
    spend_col = _find_column(filtered_df, ["Acquisition_Cost", "spend", "cost", "budget"])
    impr_col = _find_column(filtered_df, ["Impressions", "impressions", "views"])
    clicks_col = _find_column(filtered_df, ["Clicks", "clicks"])
    conv_col = _find_column(filtered_df, ["Conversions", "conversions", "leads", "sales"])
    rev_col = _find_column(filtered_df, ["Revenue", "revenue", "roi_value"])

    spend_s = _to_numeric_series(filtered_df, spend_col)
    impr_s = _to_numeric_series(filtered_df, impr_col)
    clicks_s = _to_numeric_series(filtered_df, clicks_col)
    conv_s = _to_numeric_series(filtered_df, conv_col)
    rev_s = _to_numeric_series(filtered_df, rev_col)

    st.divider()
    st.subheader("Key Performance Summary")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Filtered Records", f"{len(filtered_df):,}")
    m2.metric(
        f"Total {impr_col or 'Impressions'}",
        f"{int(impr_s.sum()):,}" if impr_s is not None else "N/A",
    )
    m3.metric(
        f"Total {clicks_col or 'Clicks'}",
        f"{int(clicks_s.sum()):,}" if clicks_s is not None else "N/A",
    )
    m4.metric(
        f"Total {conv_col or 'Conversions'}",
        f"{int(conv_s.sum()):,}" if conv_s is not None else "N/A",
    )

    m5, m6, m7, m8 = st.columns(4)
    m5.metric(
        f"Total {spend_col or 'Spend'}",
        f"{spend_s.sum():,.2f}" if spend_s is not None else "N/A",
    )
    m6.metric(
        f"Total {rev_col or 'Revenue'}",
        f"{rev_s.sum():,.2f}" if rev_s is not None else "N/A",
    )
    ctr_val = (
        (clicks_s.sum() / impr_s.sum()) * 100
        if impr_s is not None and clicks_s is not None and impr_s.sum() > 0
        else None
    )
    m7.metric("Overall CTR", f"{ctr_val:.2f}%" if ctr_val is not None else "N/A")

    roas_val = (
        (rev_s.sum() / spend_s.sum())
        if rev_s is not None and spend_s is not None and spend_s.sum() > 0
        else None
    )
    m8.metric("Overall ROAS", f"{roas_val:.2f}x" if roas_val is not None else "N/A")

    # Breakdown by channel or campaign type if available
    group_col = channel_col or type_col
    numeric_cols = [
        c for c in filtered_df.select_dtypes(include="number").columns.tolist()
    ]
    if group_col and numeric_cols:
        st.divider()
        st.subheader(f"Breakdown by {group_col}")
        chosen_metrics = st.multiselect(
            "Select metrics to aggregate (mean)",
            options=numeric_cols,
            default=numeric_cols[: min(4, len(numeric_cols))],
        )
        if chosen_metrics:
            grouped = (
                filtered_df.groupby(group_col, dropna=False)[chosen_metrics]
                .mean(numeric_only=True)
                .round(2)
            )
            st.dataframe(grouped, use_container_width=True)
            st.bar_chart(grouped[chosen_metrics[0]])

    # Optional comparison against KPI Plan from 07_KPI_Planner.py
    kpi_plan = st.session_state.get("kpi_plan")
    if isinstance(kpi_plan, dict) and "targets" in kpi_plan:
        st.divider()
        st.subheader("Comparison Against Saved KPI Plan")
        targets = kpi_plan["targets"]
        comp_rows = [
            {
                "Metric": "Impressions",
                "Planned Target": targets.get("impressions"),
                "Actual Total": int(impr_s.sum()) if impr_s is not None else None,
            },
            {
                "Metric": "Clicks",
                "Planned Target": targets.get("clicks"),
                "Actual Total": int(clicks_s.sum()) if clicks_s is not None else None,
            },
            {
                "Metric": "Conversions",
                "Planned Target": targets.get("conversions"),
                "Actual Total": int(conv_s.sum()) if conv_s is not None else None,
            },
            {
                "Metric": "ROAS",
                "Planned Target": targets.get("roas"),
                "Actual Overall": round(roas_val, 2) if roas_val is not None else None,
            },
        ]
        st.dataframe(pd.DataFrame(comp_rows), use_container_width=True)

    with st.expander("Preview Filtered Records"):
        st.dataframe(filtered_df.head(50), use_container_width=True)


if __name__ == "__main__":
    st.set_page_config(page_title="Performance Analytics", layout="wide")
    render_page()