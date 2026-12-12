
import importlib.util
import json
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "19_db.py"


def load_database():
    spec = importlib.util.spec_from_file_location(
        "calendar_database_module",
        DB_FILE
    )

    if spec is None or spec.loader is None:
        raise ImportError("Could not load 19_db.py")

    db = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(db)

    return db


def parse_content_data(content_data):
    if isinstance(content_data, dict):
        return content_data

    if isinstance(content_data, str):
        try:
            return json.loads(content_data)
        except json.JSONDecodeError:
            return {}

    return {}


def get_available_content_drafts(limit=100):
    db = load_database()
    records = db.get_generated_contents(limit=limit)

    drafts = []

    for record in records:
        record = dict(record)
        content = parse_content_data(
            record.get("content_data", {})
        )

        campaign_name = (
            record.get("campaign_name")
            or content.get("campaign_name")
            or "Untitled Campaign"
        )

        channel = (
            record.get("channel")
            or content.get("channel")
            or ""
        )

        content_format = (
            record.get("content_format")
            or content.get("content_format")
            or ""
        )

        drafts.append({
            "id": record.get("id"),
            "campaign_name": campaign_name,
            "channel": channel,
            "content_format": content_format,
            "status": record.get("status", "Draft"),
            "created_at": record.get("created_at", ""),
            "headline": content.get("headline", ""),
            "caption": content.get("caption", ""),
            "primary_text": content.get("primary_text", ""),
            "call_to_action": content.get("call_to_action", ""),
            "content_data": content,
        })

    return drafts


def create_calendar_entry(
    generated_content_id,
    scheduled_date,
    scheduled_time="",
    theme=""
):
    db = load_database()

    content_record = db.get_generated_content(
        generated_content_id
    )

    if not content_record:
        raise ValueError("Selected content draft was not found.")

    content_record = dict(content_record)

    content = parse_content_data(
        content_record.get("content_data", {})
    )

    try:
        datetime.strptime(scheduled_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValueError("Date must use YYYY-MM-DD format.")

    if scheduled_time:
        try:
            datetime.strptime(scheduled_time, "%H:%M")
        except ValueError:
            raise ValueError("Time must use HH:MM format.")

    campaign_name = (
        content_record.get("campaign_name")
        or content.get("campaign_name")
        or "Untitled Campaign"
    )

    channel = (
        content_record.get("channel")
        or content.get("channel")
    )

    content_format = (
        content_record.get("content_format")
        or content.get("content_format")
        or ""
    )

    if not channel:
        raise ValueError("The selected draft has no channel.")

    content_summary = (
        content.get("caption")
        or content.get("primary_text")
        or content.get("headline")
        or content.get("email_body")
        or content.get("preview_text")
        or ""
    )

    call_to_action = content.get("call_to_action", "")

    calendar_data = {
        "generated_content_id": generated_content_id,
        "campaign_name": campaign_name,
        "scheduled_date": scheduled_date,
        "scheduled_time": scheduled_time,
        "channel": channel,
        "theme": theme,
        "content_format": content_format,
        "content_summary": content_summary,
        "call_to_action": call_to_action,
        "approval_status": "Draft",
        "display_order": 0,
    }

    return db.add_calendar_item(calendar_data)


def get_calendar_items():
    db = load_database()
    return db.get_calendar_items()


def get_calendar_entry(calendar_id):
    db = load_database()
    return db.get_calendar_item(calendar_id)


def update_calendar_entry(calendar_id, updates):
    db = load_database()

    allowed_statuses = [
        "Draft",
        "In Review",
        "Changes Requested",
        "Approved",
        "Rejected",
    ]

    if "approval_status" in updates:
        if updates["approval_status"] not in allowed_statuses:
            raise ValueError("Invalid approval status.")

    if "scheduled_date" in updates:
        try:
            datetime.strptime(
                updates["scheduled_date"],
                "%Y-%m-%d"
            )
        except (ValueError, TypeError):
            raise ValueError("Date must use YYYY-MM-DD format.")

    if updates.get("scheduled_time"):
        try:
            datetime.strptime(
                updates["scheduled_time"],
                "%H:%M"
            )
        except ValueError:
            raise ValueError("Time must use HH:MM format.")

    return db.update_calendar_item(
        calendar_id,
        updates
    )


def delete_calendar_entry(calendar_id):
    db = load_database()
    return db.delete_calendar_item(calendar_id)


def filter_calendar_items(
    channel=None,
    campaign_name=None,
    content_format=None,
    approval_status=None
):
    items = get_calendar_items()

    filtered = []

    for item in items:
        if channel and item.get("channel") != channel:
            continue

        if campaign_name and item.get("campaign_name") != campaign_name:
            continue

        if content_format and item.get("content_format") != content_format:
            continue

        if approval_status and item.get("approval_status") != approval_status:
            continue

        filtered.append(item)

    return filtered
