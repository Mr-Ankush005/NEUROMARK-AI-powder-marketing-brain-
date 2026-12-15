from datetime import datetime, timezone
import json
import re
from typing import Any
import pandas as pd
import streamlit as st


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def slugify(text: str, fallback: str = "item") -> str:
    """Convert text into a clean lowercase underscore identifier."""
    if not text:
        return fallback
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return cleaned or fallback


def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert numbers or formatted currency/percent strings to float."""
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return float(value) if pd.notna(value) else default
    text = str(value).strip().replace(",", "")
    text = re.sub(r"[^0-9.\-]", "", text)
    if not text or text in {".", "-", "-."}:
        return default
    try:
        return float(text)
    except ValueError:
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert a value to an integer."""
    return int(round(safe_float(value, default=float(default))))


def find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    """Find the first matching column name (exact case-insensitive first, then substring)."""
    if df is None or df.empty:
        return None
    lower_map = {str(col).lower(): str(col) for col in df.columns}
    for cand in candidates:
        c_low = cand.lower()
        if c_low in lower_map:
            return lower_map[c_low]
    for col in df.columns:
        col_str = str(col)
        col_low = col_str.lower()
        for cand in candidates:
            if cand.lower() in col_low:
                return col_str
    return None


def get_session_value(keys: list[str], default: Any = None) -> Any:
    """Return the first non-empty value found across candidate Streamlit session keys."""
    for key in keys:
        if key in st.session_state and st.session_state[key] is not None:
            val = st.session_state[key]
            if isinstance(val, (dict, list, str)) and len(val) == 0:
                continue
            if isinstance(val, pd.DataFrame) and val.empty:
                continue
            return val
    return default


def serialize_for_json(value: Any) -> Any:
    """Convert DataFrames, sets, datetimes, and nested structures into JSON-safe types."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, pd.DataFrame):
        return value.to_dict(orient="records")
    if isinstance(value, pd.Series):
        return value.to_dict()
    if isinstance(value, (list, tuple, set)):
        return [serialize_for_json(item) for item in value]
    if isinstance(value, dict):
        return {str(k): serialize_for_json(v) for k, v in value.items()}
    return str(value)


def to_pretty_json(data: Any) -> str:
    """Serialize data to indented JSON string."""
    return json.dumps(serialize_for_json(data), indent=2, default=str)


def format_currency(amount: Any, symbol: str = "₹", decimals: int = 2) -> str:
    """Format a numeric amount with thousands separators and currency symbol."""
    num = safe_float(amount, default=0.0)
    return f"{symbol}{num:,.{decimals}f}"