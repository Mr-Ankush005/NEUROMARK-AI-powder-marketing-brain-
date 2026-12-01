
import streamlit as st
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "Dataset" / "marketing_campaign_dataset.csv"

st.set_page_config(
    page_title="AI Marketing Campaign Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🚀 AI Marketing Campaign Generator")
st.caption("AI-assisted campaign strategy, content creation and performance intelligence")

@st.cache_data
def load_dataset():
    if DATASET_PATH.exists():
        return pd.read_csv(DATASET_PATH)
    return None

df = load_dataset()

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Brand Profile",
        "Campaign Brief",
        "Campaign Strategy",
        "Content Generator",
        "Content Calendar",
        "KPI Planner",
        "Performance Analytics",
        "Review & Export"
    ]
)

if page == "Dashboard":

    st.header("Project Dashboard")

    st.markdown(
        """
        Welcome to the AI Marketing Campaign Generator.

        This application is designed to help businesses create marketing
        campaign strategies, generate content, plan campaigns and analyze
        historical marketing performance.
        """
    )

    if df is not None:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Records", f"{len(df):,}")

        with col2:
            st.metric("Total Columns", len(df.columns))

        with col3:
            st.metric(
                "Marketing Channels",
                df["Channel_Used"].nunique()
            )

        with col4:
            st.metric(
                "Campaign Types",
                df["Campaign_Type"].nunique()
            )

        st.divider()

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )

        st.subheader("Dataset Information")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Dataset Columns**")
            st.write(list(df.columns))

        with col2:
            st.write("**Missing Values**")
            st.write(df.isnull().sum())

    else:
        st.warning(
            "Dataset not found. Place "
            "marketing_campaign_dataset.csv "
            "beside app.py."
        )

elif page == "Brand Profile":

    import importlib.util

    module_path = BASE_DIR / "02_Brand_Profile.py"

    spec = importlib.util.spec_from_file_location(
        "brand_profile_page",
        module_path
    )

    brand_page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(brand_page)

    brand_page.render_page()

elif page == "Campaign Brief":

    import importlib.util

    module_path = BASE_DIR / "03_Campaign_Brief.py"

    spec = importlib.util.spec_from_file_location(
        "campaign_brief_page",
        module_path
    )

    campaign_page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(campaign_page)

    campaign_page.render_page()

elif page == "Campaign Strategy":

    st.header("Campaign Strategy")
    st.info("AI Strategy module will be implemented in SET 3.")

elif page == "Content Generator":

    st.header("Content Generator")
    st.info("Content Generation module will be implemented in SET 4.")

elif page == "Content Calendar":

    st.header("Content Calendar")
    st.info("Content Calendar module will be implemented in SET 5.")

elif page == "KPI Planner":

    st.header("KPI Planner")
    st.info("KPI Planning module will be implemented in SET 6.")

elif page == "Performance Analytics":

    st.header("Performance Analytics")

    if df is not None:
        st.subheader("Historical Campaign Dataset")
        st.dataframe(df.head(10), use_container_width=True)
    else:
        st.warning("Dataset not found.")

    st.info("Full Analytics module will be implemented in SET 6.")

elif page == "Review & Export":

    st.header("Review & Export")
    st.info("Review and Export modules will be implemented in SET 8 and SET 9.")

st.sidebar.divider()
st.sidebar.caption("AI Marketing Campaign Generator")
st.sidebar.caption("Human review required before publication.")
