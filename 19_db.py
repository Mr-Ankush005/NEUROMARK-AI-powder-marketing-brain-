import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "marketing_generator.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS brand_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand_name TEXT NOT NULL,
                industry TEXT,
                website TEXT,
                product_service TEXT,
                product_facts TEXT,
                differentiators TEXT,
                target_geography TEXT,
                brand_tone TEXT,
                language TEXT,
                preferred_terminology TEXT,
                approved_claims TEXT,
                prohibited_phrases TEXT,
                disclaimers TEXT,
                brand_guidelines TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_brand_profile(data):
    initialize_database()

    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM brand_profiles ORDER BY id DESC LIMIT 1"
        ).fetchone()

        if existing:
            conn.execute("""
                UPDATE brand_profiles SET
                    brand_name = ?,
                    industry = ?,
                    website = ?,
                    product_service = ?,
                    product_facts = ?,
                    differentiators = ?,
                    target_geography = ?,
                    brand_tone = ?,
                    language = ?,
                    preferred_terminology = ?,
                    approved_claims = ?,
                    prohibited_phrases = ?,
                    disclaimers = ?,
                    brand_guidelines = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                data["brand_name"],
                data["industry"],
                data["website"],
                data["product_service"],
                data["product_facts"],
                data["differentiators"],
                data["target_geography"],
                data["brand_tone"],
                data["language"],
                data["preferred_terminology"],
                data["approved_claims"],
                data["prohibited_phrases"],
                data["disclaimers"],
                data["brand_guidelines"],
                existing["id"]
            ))
        else:
            conn.execute("""
                INSERT INTO brand_profiles (
                    brand_name,
                    industry,
                    website,
                    product_service,
                    product_facts,
                    differentiators,
                    target_geography,
                    brand_tone,
                    language,
                    preferred_terminology,
                    approved_claims,
                    prohibited_phrases,
                    disclaimers,
                    brand_guidelines
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["brand_name"],
                data["industry"],
                data["website"],
                data["product_service"],
                data["product_facts"],
                data["differentiators"],
                data["target_geography"],
                data["brand_tone"],
                data["language"],
                data["preferred_terminology"],
                data["approved_claims"],
                data["prohibited_phrases"],
                data["disclaimers"],
                data["brand_guidelines"]
            ))


def get_brand_profile():
    initialize_database()

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM brand_profiles ORDER BY id DESC LIMIT 1"
        ).fetchone()

        return dict(row) if row else None

def initialize_campaign_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campaign_briefs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_name TEXT NOT NULL,
                objective TEXT,
                product_service TEXT,
                offer TEXT,
                target_audience TEXT,
                geography TEXT,
                channels TEXT,
                start_date TEXT,
                end_date TEXT,
                budget_range TEXT,
                language TEXT,
                call_to_action TEXT,
                landing_page TEXT,
                benefits TEXT,
                proof_points TEXT,
                restrictions TEXT,
                success_metrics TEXT,
                ai_provider TEXT,
                ai_model TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add columns if they don't exist (for existing databases)
        cursor = conn.execute("PRAGMA table_info(campaign_briefs)")
        columns = [row[1] for row in cursor.fetchall()]

        if "ai_provider" not in columns:
            conn.execute("ALTER TABLE campaign_briefs ADD COLUMN ai_provider TEXT")
        if "ai_model" not in columns:
            conn.execute("ALTER TABLE campaign_briefs ADD COLUMN ai_model TEXT")


def save_campaign_brief(data):
    initialize_campaign_table()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO campaign_briefs (
                campaign_name,
                objective,
                product_service,
                offer,
                target_audience,
                geography,
                channels,
                start_date,
                end_date,
                budget_range,
                language,
                call_to_action,
                landing_page,
                benefits,
                proof_points,
                restrictions,
                success_metrics,
                ai_provider,
                ai_model
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["campaign_name"],
            data["objective"],
            data["product_service"],
            data["offer"],
            data["target_audience"],
            data["geography"],
            data["channels"],
            data["start_date"],
            data["end_date"],
            data["budget_range"],
            data["language"],
            data["call_to_action"],
            data["landing_page"],
            data["benefits"],
            data["proof_points"],
            data["restrictions"],
            data["success_metrics"],
            data.get("ai_provider"),
            data.get("ai_model"),
        ))


def get_campaign_briefs():
    initialize_campaign_table()

    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM campaign_briefs ORDER BY id DESC"
        ).fetchall()

        return [dict(row) for row in rows]


def get_latest_campaign_brief():
    initialize_campaign_table()

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM campaign_briefs ORDER BY id DESC LIMIT 1"
        ).fetchone()

        return dict(row) if row else None


    
def initialize_content_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS generated_contents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_brief_id INTEGER,
                campaign_name TEXT NOT NULL,
                channel TEXT NOT NULL,
                content_format TEXT NOT NULL,
                content_data TEXT NOT NULL,
                status TEXT DEFAULT 'Draft',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_generated_content(
    campaign_name,
    channel,
    content_format,
    content_data,
    campaign_brief_id=None
):
    initialize_content_table()

    if not isinstance(content_data, dict):
        raise ValueError("Content data must be a dictionary.")

    serialized_content = json.dumps(
        content_data,
        ensure_ascii=False,
        default=str
    )

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO generated_contents (
                campaign_brief_id,
                campaign_name,
                channel,
                content_format,
                content_data,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            campaign_brief_id,
            campaign_name,
            channel,
            content_format,
            serialized_content,
            "Draft"
        ))

        return cursor.lastrowid


def get_generated_contents(limit=100):
    initialize_content_table()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, campaign_brief_id, campaign_name,
                   channel, content_format, status, created_at
            FROM generated_contents
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_generated_content(content_id):
    initialize_content_table()

    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM generated_contents
            WHERE id = ?
        """, (content_id,)).fetchone()

        if not row:
            return None

        result = dict(row)
        result["content_data"] = json.loads(
            result["content_data"]
        )

        return result


def update_content_status(content_id, status):
    allowed_statuses = [
        "Draft",
        "Approved",
        "Scheduled",
        "Published",
        "Rejected"
    ]

    if status not in allowed_statuses:
        raise ValueError(
            f"Invalid status. Allowed values: {allowed_statuses}"
        )

    initialize_content_table()

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE generated_contents
            SET status = ?
            WHERE id = ?
        """, (status, content_id))

        return cursor.rowcount > 0




def initialize_calendar_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS content_calendar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generated_content_id INTEGER,
                campaign_name TEXT NOT NULL,
                scheduled_date TEXT NOT NULL,
                scheduled_time TEXT,
                channel TEXT NOT NULL,
                theme TEXT,
                content_format TEXT,
                content_summary TEXT,
                call_to_action TEXT,
                approval_status TEXT DEFAULT 'Draft',
                display_order INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (generated_content_id)
                    REFERENCES generated_contents(id)
            )
        """)


def add_calendar_item(data):
    initialize_calendar_table()

    required_fields = [
        "campaign_name",
        "scheduled_date",
        "channel",
    ]

    for field in required_fields:
        if not data.get(field):
            raise ValueError(f"{field} is required.")

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO content_calendar (
                generated_content_id,
                campaign_name,
                scheduled_date,
                scheduled_time,
                channel,
                theme,
                content_format,
                content_summary,
                call_to_action,
                approval_status,
                display_order
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("generated_content_id"),
            data["campaign_name"],
            data["scheduled_date"],
            data.get("scheduled_time", ""),
            data["channel"],
            data.get("theme", ""),
            data.get("content_format", ""),
            data.get("content_summary", ""),
            data.get("call_to_action", ""),
            data.get("approval_status", "Draft"),
            data.get("display_order", 0),
        ))

        return cursor.lastrowid


def get_calendar_items():
    initialize_calendar_table()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM content_calendar
            ORDER BY scheduled_date ASC,
                     scheduled_time ASC,
                     display_order ASC,
                     id ASC
        """).fetchall()

        return [dict(row) for row in rows]


def get_calendar_item(calendar_id):
    initialize_calendar_table()

    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM content_calendar
            WHERE id = ?
        """, (calendar_id,)).fetchone()

        return dict(row) if row else None


def update_calendar_item(calendar_id, data):
    initialize_calendar_table()

    allowed_fields = [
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

    updates = {
        key: value
        for key, value in data.items()
        if key in allowed_fields
    }

    if not updates:
        raise ValueError("No valid calendar fields provided.")

    if "approval_status" in updates:
        allowed_statuses = [
            "Draft",
            "In Review",
            "Changes Requested",
            "Approved",
            "Rejected",
        ]

        if updates["approval_status"] not in allowed_statuses:
            raise ValueError("Invalid approval status.")

    updates["updated_at"] = __import__("datetime").datetime.now().isoformat(
        timespec="seconds"
    )

    set_clause = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(calendar_id)

    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE content_calendar SET {set_clause} WHERE id = ?",
            values
        )

        return cursor.rowcount > 0


def delete_calendar_item(calendar_id):
    initialize_calendar_table()

    with get_connection() as conn:
        cursor = conn.execute("""
            DELETE FROM content_calendar
            WHERE id = ?
        """, (calendar_id,))

        return cursor.rowcount > 0



def initialize_kpi_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kpi_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_name TEXT NOT NULL,
                kpi_name TEXT NOT NULL,
                target_value REAL,
                unit TEXT DEFAULT '',
                tracking_source TEXT DEFAULT '',
                tracking_frequency TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_kpi_plan(data):
    initialize_kpi_table()

    required_fields = ["campaign_name", "kpi_name"]

    for field in required_fields:
        if not data.get(field):
            raise ValueError(f"{field} is required.")

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO kpi_plans (
                campaign_name,
                kpi_name,
                target_value,
                unit,
                tracking_source,
                tracking_frequency,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["campaign_name"],
            data["kpi_name"],
            data.get("target_value"),
            data.get("unit", ""),
            data.get("tracking_source", ""),
            data.get("tracking_frequency", ""),
            data.get("notes", ""),
        ))

        return cursor.lastrowid


def get_kpi_plans(campaign_name=None):
    initialize_kpi_table()

    with get_connection() as conn:
        if campaign_name:
            rows = conn.execute("""
                SELECT *
                FROM kpi_plans
                WHERE campaign_name = ?
                ORDER BY id DESC
            """, (campaign_name,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT *
                FROM kpi_plans
                ORDER BY id DESC
            """).fetchall()

        return [dict(row) for row in rows]


def update_kpi_plan(kpi_id, data):
    initialize_kpi_table()

    allowed_fields = [
        "campaign_name",
        "kpi_name",
        "target_value",
        "unit",
        "tracking_source",
        "tracking_frequency",
        "notes",
    ]

    updates = {
        key: value
        for key, value in data.items()
        if key in allowed_fields
    }

    if not updates:
        raise ValueError("No valid KPI fields provided.")

    updates["updated_at"] = __import__("datetime").datetime.now().isoformat(
        timespec="seconds"
    )

    set_clause = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(kpi_id)

    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE kpi_plans SET {set_clause} WHERE id = ?",
            values
        )

        return cursor.rowcount > 0


def delete_kpi_plan(kpi_id):
    initialize_kpi_table()

    with get_connection() as conn:
        cursor = conn.execute("""
            DELETE FROM kpi_plans
            WHERE id = ?
        """, (kpi_id,))

        return cursor.rowcount > 0
