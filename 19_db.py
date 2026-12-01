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