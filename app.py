import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "Dataset" / "marketing_campaign_dataset.csv"

st.set_page_config(
    page_title="AI Marketing Campaign Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🚀 AI Marketing Campaign Generator")
st.caption("AI-assisted campaign strategy, content creation and performance intelligence")


@st.cache_data
def load_dataset():
    if DATASET_PATH.exists():
        return pd.read_csv(DATASET_PATH)
    return None


def load_and_render_page(module_name: str, file_name: str) -> None:
    module_path = BASE_DIR / file_name
    if not module_path.exists():
        st.error(f"Module file not found: `{file_name}`")
        return

    spec = importlib.util.spec_from_file_location(module_name, str(module_path))
    if spec is None or spec.loader is None:
        st.error(f"Unable to load module: `{file_name}`")
        return

    page_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(page_module)

    if hasattr(page_module, "render_page"):
        page_module.render_page()
    else:
        st.error(f"`{file_name}` does not define a `render_page()` function.")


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
        "Review & Export",
    ],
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
            st.metric("Marketing Channels", df["Channel_Used"].nunique())

        with col4:
            st.metric("Campaign Types", df["Campaign_Type"].nunique())

        st.divider()

        st.subheader("Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)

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
            "Dataset not found. Place `marketing_campaign_dataset.csv` inside the `Dataset` folder."
        )

elif page == "Brand Profile":
    load_and_render_page("brand_profile_page", "02_Brand_Profile.py")

elif page == "Campaign Brief":
    load_and_render_page("campaign_brief_page", "03_Campaign_Brief.py")

elif page == "Campaign Strategy":
    load_and_render_page("strategy_page", "04_Strategy.py")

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

    st.info("Full Analytics module will be implemented in SET 7.")

elif page == "Review & Export":
    st.header("Review & Export")
    st.info("Review and Export modules will be implemented in SET 8 and SET 9.")

st.sidebar.divider()
st.sidebar.caption("AI Marketing Campaign Generator")
st.sidebar.caption("Human review required before publication.")