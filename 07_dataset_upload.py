
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import shutil

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "Dataset"
UPLOAD_DIR = DATASET_DIR / "user_uploads"
ACTIVE_DATASET = DATASET_DIR / "marketing_campaign_dataset.csv"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def render_page():

    st.title("📂 Dataset Manager")

    st.caption(
        "Upload, validate and manage your marketing campaign datasets."
    )

    st.divider()

    st.subheader("Upload Your Dataset")

    st.info(
        "Supported format: CSV (.csv). "
        "For compatibility with the existing dashboard, "
        "the dataset should contain Channel_Used and Campaign_Type columns."
    )

    uploaded_file = st.file_uploader(
        "Choose your marketing dataset",
        type=["csv"],
        help="Upload your marketing campaign CSV file."
    )

    if uploaded_file is not None:

        try:
            df = pd.read_csv(uploaded_file)

            st.success("Dataset uploaded and read successfully!")

            st.subheader("Dataset Preview")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Rows", f"{len(df):,}")

            with col2:
                st.metric("Total Columns", len(df.columns))

            with col3:
                st.metric(
                    "Missing Values",
                    f"{df.isnull().sum().sum():,}"
                )

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            st.divider()

            st.subheader("Dataset Information")

            tab1, tab2, tab3 = st.tabs([
                "Columns",
                "Missing Values",
                "Statistics"
            ])

            with tab1:
                st.write(list(df.columns))

                st.write("Data Types")
                st.dataframe(
                    df.dtypes.astype(str).rename("Data Type"),
                    use_container_width=True
                )

            with tab2:
                missing = pd.DataFrame({
                    "Column": df.columns,
                    "Missing Values": df.isnull().sum().values,
                    "Missing Percentage": (
                        df.isnull().mean().values * 100
                    ).round(2)
                })

                st.dataframe(
                    missing,
                    use_container_width=True
                )

            with tab3:
                st.dataframe(
                    df.describe(include="all").T,
                    use_container_width=True
                )

            st.divider()

            st.subheader("Activate Dataset")

            required_columns = [
                "Channel_Used",
                "Campaign_Type"
            ]

            missing_columns = [
                col for col in required_columns
                if col not in df.columns
            ]

            if missing_columns:

                st.warning(
                    "This dataset does not contain all columns "
                    "required by the existing dashboard."
                )

                st.write("Missing columns:", missing_columns)

                st.info(
                    "You can still inspect and download this dataset, "
                    "but it cannot be activated for the current dashboard."
                )

            else:

                st.success(
                    "Dataset passed the basic dashboard compatibility check."
                )

                if st.button(
                    "Activate This Dataset",
                    type="primary",
                    use_container_width=True
                ):

                    try:
                        # Keep a backup of the existing active dataset.
                        if ACTIVE_DATASET.exists():
                            backup_dir = DATASET_DIR / "backups"
                            backup_dir.mkdir(exist_ok=True)

                            backup_name = (
                                "marketing_campaign_dataset_"
                                + datetime.now().strftime("%Y%m%d_%H%M%S")
                                + ".csv"
                            )

                            shutil.copy2(
                                ACTIVE_DATASET,
                                backup_dir / backup_name
                            )

                        # Save uploaded dataset as the active dataset.
                        df.to_csv(
                            ACTIVE_DATASET,
                            index=False
                        )

                        st.cache_data.clear()

                        st.success(
                            "Dataset activated successfully!"
                        )

                        st.info(
                            "Your previous dataset has been backed up "
                            "if one existed. The Dashboard can now use "
                            "the new dataset."
                        )

                    except Exception as error:
                        st.error(
                            f"Unable to activate dataset: {error}"
                        )

            st.download_button(
                "⬇️ Download Uploaded Dataset",
                data=uploaded_file.getvalue(),
                file_name=uploaded_file.name,
                mime="text/csv",
                use_container_width=True
            )

        except Exception as error:

            st.error(
                f"Unable to read dataset: {error}"
            )

    else:

        st.info(
            "No dataset selected. Upload a CSV file to get started."
        )

    st.divider()

    st.subheader("Currently Active Dataset")

    if ACTIVE_DATASET.exists():

        try:
            active_df = pd.read_csv(ACTIVE_DATASET)

            st.success("An active dataset is available.")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Active Dataset Rows",
                    f"{len(active_df):,}"
                )

            with col2:
                st.metric(
                    "Active Dataset Columns",
                    len(active_df.columns)
                )

            st.caption(
                f"Location: {ACTIVE_DATASET}"
            )

        except Exception as error:
            st.error(f"Unable to load active dataset: {error}")

    else:
        st.warning("No active dataset found.")
