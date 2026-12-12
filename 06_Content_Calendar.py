
import importlib.util
from datetime import date, time
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
MANAGER_FILE = BASE_DIR / "14_calendar_manager.py"

st.set_page_config(
    page_title="Content Calendar",
    page_icon="📅",
    layout="wide"
)


def load_manager():
    spec = importlib.util.spec_from_file_location(
        "calendar_manager_module",
        MANAGER_FILE
    )

    if spec is None or spec.loader is None:
        raise ImportError("Could not load 14_calendar_manager.py")

    manager = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(manager)

    return manager


def get_manager():
    return load_manager()


def get_export_dataframe(items):
    columns = [
        "id",
        "campaign_name",
        "scheduled_date",
        "scheduled_time",
        "channel",
        "theme",
        "content_format",
        "content_summary",
        "call_to_action",
        "approval_status",
        "display_order",
    ]

    rows = []

    for item in items:
        rows.append({
            column: item.get(column, "")
            for column in columns
        })

    return pd.DataFrame(rows, columns=columns)


def make_excel_file(dataframe):
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Content Calendar"
        )

    output.seek(0)
    return output.getvalue()


def make_pdf_file(items):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Content Calendar", styles["Title"])
    )
    elements.append(Spacer(1, 15))

    table_data = [[
        "Date",
        "Time",
        "Campaign",
        "Channel",
        "Format",
        "Theme",
        "Status",
    ]]

    for item in items:
        table_data.append([
            str(item.get("scheduled_date", "")),
            str(item.get("scheduled_time", "")),
            str(item.get("campaign_name", "")),
            str(item.get("channel", "")),
            str(item.get("content_format", "")),
            str(item.get("theme", "")),
            str(item.get("approval_status", "")),
        ])

    table = Table(
        table_data,
        repeatRows=1,
        colWidths=[65, 45, 115, 75, 65, 150, 85],
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263746")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F4F7"),
        ]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    elements.append(table)
    document.build(elements)

    output.seek(0)
    return output.getvalue()


def render_page():
    st.title("📅 Content Calendar")
    st.write(
        "Plan, schedule, review, and manage your campaign content."
    )

    manager = get_manager()

    st.divider()

    # Schedule a generated draft
    st.subheader("Schedule Generated Content")

    drafts = manager.get_available_content_drafts()

    if not drafts:
        st.info(
            "No generated content drafts were found. "
            "Generate content first in the Content Generator module."
        )
    else:
        draft_options = {
            (
                f"ID {draft['id']} | "
                f"{draft['campaign_name']} | "
                f"{draft['channel']} | "
                f"{draft['content_format']}"
            ): draft
            for draft in drafts
        }

        with st.form("schedule_content_form"):
            selected_label = st.selectbox(
                "Select a generated content draft",
                options=list(draft_options.keys())
            )

            col1, col2 = st.columns(2)

            with col1:
                scheduled_date = st.date_input(
                    "Schedule Date",
                    value=date.today()
                )

            with col2:
                scheduled_time = st.time_input(
                    "Schedule Time",
                    value=time(10, 0)
                )

            theme = st.text_input(
                "Content Theme",
                placeholder="Example: Product awareness"
            )

            submitted = st.form_submit_button(
                "Add to Calendar",
                type="primary"
            )

            if submitted:
                selected_draft = draft_options[selected_label]

                try:
                    new_id = manager.create_calendar_entry(
                        generated_content_id=selected_draft["id"],
                        scheduled_date=scheduled_date.isoformat(),
                        scheduled_time=scheduled_time.strftime("%H:%M"),
                        theme=theme.strip(),
                    )

                    st.success(
                        f"Content successfully scheduled. Calendar ID: {new_id}"
                    )
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not schedule content: {error}")

    st.divider()

    # Load calendar entries
    st.subheader("Scheduled Content")

    all_items = manager.get_calendar_items()

    if not all_items:
        st.info("Your content calendar is currently empty.")
        return

    # Filters
    filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

    channels = sorted({
        item.get("channel", "")
        for item in all_items
        if item.get("channel")
    })

    campaigns = sorted({
        item.get("campaign_name", "")
        for item in all_items
        if item.get("campaign_name")
    })

    formats = sorted({
        item.get("content_format", "")
        for item in all_items
        if item.get("content_format")
    })

    statuses = sorted({
        item.get("approval_status", "Draft")
        for item in all_items
    })

    with filter_col1:
        selected_channel = st.selectbox(
            "Channel",
            ["All"] + channels
        )

    with filter_col2:
        selected_campaign = st.selectbox(
            "Campaign",
            ["All"] + campaigns
        )

    with filter_col3:
        selected_format = st.selectbox(
            "Content Format",
            ["All"] + formats
        )

    with filter_col4:
        selected_status = st.selectbox(
            "Approval Status",
            ["All"] + statuses
        )

    filtered_items = manager.filter_calendar_items(
        channel=None if selected_channel == "All" else selected_channel,
        campaign_name=None if selected_campaign == "All" else selected_campaign,
        content_format=None if selected_format == "All" else selected_format,
        approval_status=None if selected_status == "All" else selected_status,
    )

    st.caption(
        f"Showing {len(filtered_items)} of {len(all_items)} scheduled entries."
    )

    if not filtered_items:
        st.warning("No calendar entries match the selected filters.")
    else:
        # Calendar display
        for item in filtered_items:
            scheduled_date_text = item.get("scheduled_date", "No date")
            scheduled_time_text = item.get("scheduled_time", "")

            with st.expander(
                f"{scheduled_date_text} {scheduled_time_text} | "
                f"{item.get('channel', '')} | "
                f"{item.get('campaign_name', '')}"
            ):
                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:
                    st.write("**Content Format:**", item.get("content_format", ""))
                    st.write("**Theme:**", item.get("theme", ""))
                    st.write("**Approval Status:**", item.get("approval_status", ""))

                with detail_col2:
                    st.write("**Call to Action:**", item.get("call_to_action", ""))
                    st.write("**Calendar ID:**", item.get("id", ""))
                    st.write(
                        "**Generated Content ID:**",
                        item.get("generated_content_id", "")
                    )

                st.write("**Content Summary:**")
                st.write(item.get("content_summary", ""))

        st.divider()

        # Edit and delete
        st.subheader("Edit or Delete Calendar Entry")

        item_options = {
            (
                f"ID {item['id']} | "
                f"{item.get('scheduled_date', '')} | "
                f"{item.get('campaign_name', '')}"
            ): item
            for item in filtered_items
        }

        selected_item_label = st.selectbox(
            "Select an entry to manage",
            options=list(item_options.keys())
        )

        selected_item = item_options[selected_item_label]

        with st.form("edit_calendar_form"):
            st.write(f"Editing Calendar Entry #{selected_item['id']}")

            edit_col1, edit_col2 = st.columns(2)

            try:
                current_date = date.fromisoformat(
                    selected_item.get("scheduled_date", "")
                )
            except ValueError:
                current_date = date.today()

            try:
                current_time = time.fromisoformat(
                    selected_item.get("scheduled_time") or "10:00"
                )
            except ValueError:
                current_time = time(10, 0)

            with edit_col1:
                edited_date = st.date_input(
                    "Scheduled Date",
                    value=current_date
                )

                edited_time = st.time_input(
                    "Scheduled Time",
                    value=current_time
                )

                edited_theme = st.text_input(
                    "Theme",
                    value=selected_item.get("theme", "")
                )

                edited_channel = st.text_input(
                    "Channel",
                    value=selected_item.get("channel", "")
                )

                edited_order = st.number_input(
                    "Display Order",
                    min_value=0,
                    value=int(selected_item.get("display_order") or 0),
                    step=1
                )

            with edit_col2:
                edited_format = st.text_input(
                    "Content Format",
                    value=selected_item.get("content_format", "")
                )

                edited_status = st.selectbox(
                    "Approval Status",
                    [
                        "Draft",
                        "In Review",
                        "Changes Requested",
                        "Approved",
                        "Rejected",
                    ],
                    index=[
                        "Draft",
                        "In Review",
                        "Changes Requested",
                        "Approved",
                        "Rejected",
                    ].index(
                        selected_item.get("approval_status", "Draft")
                        if selected_item.get("approval_status", "Draft") in [
                            "Draft",
                            "In Review",
                            "Changes Requested",
                            "Approved",
                            "Rejected",
                        ]
                        else "Draft"
                    )
                )

                edited_summary = st.text_area(
                    "Content Summary",
                    value=selected_item.get("content_summary", ""),
                    height=150
                )

                edited_cta = st.text_input(
                    "Call to Action",
                    value=selected_item.get("call_to_action", "")
                )

            save_changes = st.form_submit_button(
                "Save Changes",
                type="primary"
            )

            if save_changes:
                updates = {
                    "scheduled_date": edited_date.isoformat(),
                    "scheduled_time": edited_time.strftime("%H:%M"),
                    "theme": edited_theme,
                    "channel": edited_channel,
                    "content_format": edited_format,
                    "approval_status": edited_status,
                    "content_summary": edited_summary,
                    "call_to_action": edited_cta,
                    "display_order": int(edited_order),
                }

                try:
                    updated = manager.update_calendar_entry(
                        selected_item["id"],
                        updates
                    )

                    if updated:
                        st.success("Calendar entry updated successfully.")
                        st.rerun()
                    else:
                        st.warning("No calendar entry was updated.")

                except Exception as error:
                    st.error(f"Update failed: {error}")

        with st.expander("Delete Calendar Entry"):
            st.warning(
                "Deleting an entry removes it from the calendar. "
                "The original generated content draft will remain saved."
            )

            confirm_delete = st.checkbox(
                f"I confirm deletion of calendar entry #{selected_item['id']}"
            )

            if st.button(
                "Delete Selected Entry",
                type="secondary",
                disabled=not confirm_delete
            ):
                try:
                    deleted = manager.delete_calendar_entry(
                        selected_item["id"]
                    )

                    if deleted:
                        st.success("Calendar entry deleted.")
                        st.rerun()
                    else:
                        st.warning("Calendar entry was not found.")

                except Exception as error:
                    st.error(f"Deletion failed: {error}")

    st.divider()

    # Export
    st.subheader("Export Content Calendar")

    export_items = filtered_items
    export_dataframe = get_export_dataframe(export_items)

    if export_dataframe.empty:
        st.info("There are no entries available to export.")
    else:
        export_col1, export_col2, export_col3 = st.columns(3)

        with export_col1:
            csv_data = export_dataframe.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download CSV",
                data=csv_data,
                file_name="content_calendar.csv",
                mime="text/csv",
                use_container_width=True
            )

        with export_col2:
            try:
                excel_data = make_excel_file(export_dataframe)

                st.download_button(
                    "Download Excel",
                    data=excel_data,
                    file_name="content_calendar.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            except ImportError:
                st.warning(
                    "Excel export requires openpyxl. "
                    "Install it using: pip install openpyxl"
                )

        with export_col3:
            try:
                pdf_data = make_pdf_file(export_items)

                st.download_button(
                    "Download PDF",
                    data=pdf_data,
                    file_name="content_calendar.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except ImportError:
                st.warning(
                    "PDF export requires reportlab. "
                    "Install it using: pip install reportlab"
                )


if __name__ == "__main__":
    render_page()
