
import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# PROJECT CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "Dataset" / "marketing_campaign_dataset.csv"

st.set_page_config(
    page_title="AI Marketing Campaign Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


# DARK SAAS DESIGN
st.markdown("""
<style>

/* MAIN APPLICATION */
.stApp {
    background: #0B0F19;
    color: #E2E8F0;
}

.block-container {
    padding: 2rem 2.5rem 3rem 2.5rem;
    max-width: 1500px;
}

/* TYPOGRAPHY */
h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 650 !important;
    letter-spacing: -0.5px;
}

p, label, .stMarkdown {
    color: #CBD5E1;
}

[data-testid="stCaptionContainer"] {
    color: #94A3B8;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #253047;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 2rem;
}

[data-testid="stSidebar"] h1 {
    font-size: 23px;
}

[data-testid="stSidebar"] hr {
    border-color: #263244;
}

/* SIDEBAR NAVIGATION */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    padding: 9px 12px;
    border-radius: 8px;
    transition: background 0.2s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #1E293B;
}

/* BUTTONS */
.stButton > button,
.stFormSubmitButton > button {
    background: #6366F1;
    color: white;
    border: 1px solid #6366F1;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #4F46E5;
    border-color: #818CF8;
    color: white;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background: #151E2E;
    border: 1px solid #273449;
    border-radius: 12px;
    padding: 18px;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

[data-testid="stMetricValue"] {
    color: #F8FAFC;
}

/* INPUT FIELDS */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: #151E2E !important;
    color: #F8FAFC !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #6366F1 !important;
}

/* SELECTBOX */
[data-baseweb="select"] > div {
    background: #151E2E;
    border-color: #334155;
    border-radius: 8px;
}

/* EXPANDERS */
[data-testid="stExpander"] {
    background: #121B2A;
    border: 1px solid #273449;
    border-radius: 10px;
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    border: 1px solid #273449;
    border-radius: 10px;
}

/* ALERTS */
[data-testid="stAlert"] {
    border-radius: 9px;
}

/* DIVIDERS */
hr {
    border-color: #263244;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: #151E2E;
    border: 1px dashed #475569;
    border-radius: 10px;
    padding: 12px;
}

/* DOWNLOAD BUTTON */
.stDownloadButton button {
    background: #1E293B;
    color: #E2E8F0;
    border: 1px solid #475569;
    border-radius: 8px;
}

.stDownloadButton button:hover {
    border-color: #818CF8;
    color: white;
}

/* HIDE STREAMLIT BRANDING */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# DATASET LOADER
@st.cache_data
def load_dataset():

    if DATASET_PATH.exists():

        try:
            return pd.read_csv(DATASET_PATH)

        except Exception as error:
            st.error(f"Dataset loading failed: {error}")
            return None

    return None


# DYNAMIC MODULE LOADER
def load_and_render_page(module_name: str, file_name: str) -> None:

    module_path = BASE_DIR / file_name

    if not module_path.exists():
        st.error(f"Module file not found: {file_name}")
        return

    try:

        spec = importlib.util.spec_from_file_location(
            module_name,
            str(module_path)
        )

        if spec is None or spec.loader is None:
            st.error(f"Unable to load module: {file_name}")
            return

        page_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(page_module)

        if hasattr(page_module, "render_page"):
            page_module.render_page()
        else:
            st.error(
                f"{file_name} does not define a render_page() function."
            )

    except Exception as error:
        st.error(f"Error loading {file_name}: {error}")


# LOAD ACTIVE DATASET
df = load_dataset()


# SIDEBAR NAVIGATION
st.sidebar.title("🚀 Neuromark AI")
st.sidebar.caption("MARKETING INTELLIGENCE PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Dashboard",
        "Dataset Manager",
        "Brand Profile",
        "Campaign Brief",
        "Campaign Strategy",
        "Content Generator",
        "Content Calendar",
        "KPI Planner",
        "Performance Analytics",
        "Review & Export",
    ]
)


# APPLICATION HEADER
st.title("🚀 AI Marketing Campaign Generator")

st.caption(
    "AI-assisted campaign strategy, content creation and performance intelligence"
)



# ============================================================
# 6. DASHBOARD - DYNAMIC ANALYTICS
# ============================================================

if page == "Dashboard":

    st.header("📊 Marketing Intelligence Dashboard")
    st.caption("Real-time insights from your active marketing dataset.")

    if df is not None and not df.empty:

        # KPI METRICS
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Records", f"{len(df):,}")

        with col2:
            st.metric("Total Features", len(df.columns))

        with col3:
            channel_count = (
                df["Channel_Used"].nunique()
                if "Channel_Used" in df.columns else 0
            )
            st.metric("Marketing Channels", channel_count)

        with col4:
            campaign_count = (
                df["Campaign_Type"].nunique()
                if "Campaign_Type" in df.columns else 0
            )
            st.metric("Campaign Types", campaign_count)

        st.divider()

        # IDENTIFY COLUMN TYPES
        numeric_cols = df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_cols = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        # CHART FILTERS
        st.subheader("Campaign Analytics")

        col1, col2 = st.columns(2)

        with col1:
            category_options = categorical_cols

            category_col = st.selectbox(
                "Group Analytics By",
                category_options,
                index=(
                    category_options.index("Channel_Used")
                    if "Channel_Used" in category_options else 0
                ) if category_options else 0,
                disabled=not category_options
            ) if category_options else None

        with col2:
            metric_col = st.selectbox(
                "Select Performance Metric",
                numeric_cols,
                index=(
                    numeric_cols.index("ROI")
                    if "ROI" in numeric_cols else 0
                ) if numeric_cols else 0,
                disabled=not numeric_cols
            ) if numeric_cols else None

        # DYNAMIC CHARTS
        if category_col:

            category_data = (
                df[category_col]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .head(15)
                .reset_index()
            )

            category_data.columns = [
                category_col, "Campaign Count"
            ]

            fig = px.bar(
                category_data,
                x=category_col,
                y="Campaign Count",
                color=category_col,
                title=f"Distribution by {category_col}",
                template="plotly_dark",
                text_auto=True
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title=category_col,
                yaxis_title="Number of Records"
            )

            st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:

            if category_col and metric_col:

                grouped = (
                    df.groupby(category_col, dropna=False)[metric_col]
                    .mean()
                    .reset_index()
                    .sort_values(metric_col, ascending=False)
                    .head(15)
                )

                fig = px.bar(
                    grouped,
                    x=category_col,
                    y=metric_col,
                    title=f"Average {metric_col} by {category_col}",
                    color=metric_col,
                    template="plotly_dark",
                    text_auto=".2f"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("Numeric and categorical columns are required.")

        with col2:

            if len(numeric_cols) >= 2:

                x_col = st.selectbox(
                    "X-Axis",
                    numeric_cols,
                    index=0,
                    key="dashboard_x"
                )

                y_col = st.selectbox(
                    "Y-Axis",
                    numeric_cols,
                    index=1,
                    key="dashboard_y"
                )

                fig = px.scatter(
                    df,
                    x=x_col,
                    y=y_col,
                    color=category_col if category_col else None,
                    title=f"{y_col} vs {x_col}",
                    template="plotly_dark",
                    opacity=0.7
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("At least two numeric columns are required.")

        st.divider()

        # CORRELATION HEATMAP
        st.subheader("Performance Correlation")

        if len(numeric_cols) >= 2:

            correlation = df[numeric_cols].corr()

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                color_continuous_scale="RdBu_r",
                title="Marketing Metrics Correlation",
                template="plotly_dark",
                aspect="auto"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Not enough numeric columns for correlation analysis.")

        # DATASET PREVIEW
        st.divider()

        with st.expander("Explore Dataset"):

            st.dataframe(
                df,
                use_container_width=True,
                height=350
            )

    else:

        st.warning(
            "No active dataset found. "
            "Go to Dataset Manager and upload a CSV dataset."
        )



# DATASET MANAGER
elif page == "Dataset Manager":

    load_and_render_page(
        "dataset_uploader",
        "07_dataset_upload.py"
    )


# BRAND PROFILE
elif page == "Brand Profile":

    load_and_render_page(
        "brand_profile_page",
        "02_Brand_Profile.py"
    )


# CAMPAIGN BRIEF
elif page == "Campaign Brief":

    load_and_render_page(
        "campaign_brief_page",
        "03_Campaign_Brief.py"
    )


# CAMPAIGN STRATEGY
elif page == "Campaign Strategy":

    load_and_render_page(
        "strategy_page",
        "04_Strategy.py"
    )


# CONTENT GENERATOR
elif page == "Content Generator":

    load_and_render_page(
        "content_generator_page",
        "05_Content_Generator.py"
    )


# CONTENT CALENDAR
elif page == "Content Calendar":

    load_and_render_page(
        "calendar_page",
        "06_Content_Calendar.py"
    )


# KPI PLANNER
elif page == "KPI Planner":

    load_and_render_page(
        "kpi_planner_page",
        "07_KPI_Planner.py"
    )


# PERFORMANCE ANALYTICS
elif page == "Performance Analytics":

    load_and_render_page(
        "performance_analytics_page",
        "08_Performance_Analytics.py"
    )


# REVIEW AND EXPORT
elif page == "Review & Export":

    load_and_render_page(
        "review_export_page",
        "09_Review_Export.py"
    )


# SIDEBAR FOOTER
st.sidebar.divider()

st.sidebar.caption("Neuromark AI")
st.sidebar.caption("Human review required before publication.")
