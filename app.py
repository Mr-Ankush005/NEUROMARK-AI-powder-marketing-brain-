
import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "Dataset" / "marketing_campaign_dataset.csv"

st.set_page_config(
    page_title="AI Marketing Campaign Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🚀 AI Marketing Campaign Generator")

st.caption(
    "AI-assisted campaign strategy, content creation and performance intelligence"
)


# ============================================================
# 2. DATASET LOADER
# ============================================================

@st.cache_data
def load_dataset():

    if DATASET_PATH.exists():

        try:
            return pd.read_csv(DATASET_PATH)

        except Exception as error:
            st.error(f"Dataset loading failed: {error}")
            return None

    return None


# ============================================================
# 3. DYNAMIC MODULE LOADER
# ============================================================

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


# ============================================================
# 4. LOAD ACTIVE DATASET
# ============================================================

df = load_dataset()


# ============================================================
# 5. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("🚀 Navigation")

page = st.sidebar.radio(
    "Select Module",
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


# ============================================================
# 6. DASHBOARD
# ============================================================

if page == "Dashboard":

    st.header("📊 Project Dashboard")

    st.markdown(
        """
        Welcome to the AI Marketing Campaign Generator.

        This application helps businesses:

        - Create AI-powered marketing campaign strategies.
        - Generate brand-compliant marketing content.
        - Plan content calendars.
        - Create KPI plans.
        - Analyze historical marketing performance.
        """
    )

    if df is not None:

        st.divider()

        st.subheader("Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Total Records",
                f"{len(df):,}"
            )

        with col2:

            st.metric(
                "Total Columns",
                len(df.columns)
            )

        with col3:

            if "Channel_Used" in df.columns:

                st.metric(
                    "Marketing Channels",
                    df["Channel_Used"].nunique()
                )

            else:

                st.metric("Marketing Channels", "N/A")

        with col4:

            if "Campaign_Type" in df.columns:

                st.metric(
                    "Campaign Types",
                    df["Campaign_Type"].nunique()
                )

            else:

                st.metric("Campaign Types", "N/A")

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

            st.dataframe(
                df.isnull().sum().rename("Missing Values"),
                use_container_width=True
            )

    else:

        st.warning(
            "No active dataset found. "
            "Go to Dataset Manager and upload a CSV dataset."
        )


# ============================================================
# 7. DATASET MANAGER
# ============================================================

elif page == "Dataset Manager":

    load_and_render_page(
        "dataset_uploader",
        "007_dataset_Upload.py"
    )


# ============================================================
# 8. BRAND PROFILE
# ============================================================

elif page == "Brand Profile":

    load_and_render_page(
        "brand_profile_page",
        "02_Brand_Profile.py"
    )


# ============================================================
# 9. CAMPAIGN BRIEF
# ============================================================

elif page == "Campaign Brief":

    load_and_render_page(
        "campaign_brief_page",
        "03_Campaign_Brief.py"
    )


# ============================================================
# 10. CAMPAIGN STRATEGY
# ============================================================

elif page == "Campaign Strategy":

    load_and_render_page(
        "strategy_page",
        "04_Strategy.py"
    )


# ============================================================
# 11. CONTENT GENERATOR
# ============================================================

elif page == "Content Generator":

    load_and_render_page(
        "content_generator_page",
        "05_Content_Generator.py"
    )


# ============================================================
# 12. CONTENT CALENDAR
# ============================================================

elif page == "Content Calendar":

    load_and_render_page(
        "calendar_page",
        "06_Content_Calendar.py"
    )


# ============================================================
# 13. KPI PLANNER
# ============================================================

elif page == "KPI Planner":

    st.header("📈 KPI Planner")

    st.info(
        "KPI Planning module. Set 6."
    )

    st.caption(
        "KPI planning functionality will be connected here."
    )


# ============================================================
# 14. PERFORMANCE ANALYTICS
# ============================================================

elif page == "Performance Analytics":

    st.header("📊 Performance Analytics")

    if df is not None:

        st.subheader("Historical Campaign Dataset")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )

    else:

        st.warning(
            "No active dataset found. "
            "Upload a dataset through Dataset Manager."
        )

    st.info(
        "Full Analytics module will be connected here."
    )


# ============================================================
# 15. REVIEW AND EXPORT
# ============================================================

elif page == "Review & Export":

    st.header("📦 Review & Export")

    st.info(
        "Review and Export modules will be implemented in Set 8 and Set 9."
    )


# ============================================================
# 16. SIDEBAR FOOTER
# ============================================================

st.sidebar.divider()

st.sidebar.caption(
    "AI Marketing Campaign Generator"
)

st.sidebar.caption(
    "Human review required before publication."
)
