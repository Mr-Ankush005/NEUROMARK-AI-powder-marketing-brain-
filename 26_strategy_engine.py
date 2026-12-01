import importlib.util
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from google import genai  # type: ignore[import-untyped]
from google.genai import errors, types  # type: ignore[import-untyped]

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_MODEL = "gemini-3.8-flash"
PREFERRED_FALLBACKS = ["gemini-3.8-flash", "gemini-3.1-flash-lite", "gemini-3.8-pro"]


def load_module(module_name: str, file_path: Path) -> Any:
    """Dynamically load a numbered project module from disk."""
    if not file_path.exists():
        raise FileNotFoundError(f"Required module file not found: {file_path}")
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module spec from {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def get_all_briefs() -> List[Dict[str, Any]]:
    """Retrieve all saved Campaign Briefs from SQLite."""
    db = load_module("db_module", BASE_DIR / "19_db.py")
    if hasattr(db, "get_campaign_briefs"):
        briefs = db.get_campaign_briefs()
        return [dict(b) if not isinstance(b, dict) else b for b in (briefs or [])]
    if hasattr(db, "get_latest_campaign_brief"):
        latest = db.get_latest_campaign_brief()
        return [dict(latest) if not isinstance(latest, dict) else latest] if latest else []
    return []


def get_campaign_inputs(selected_brief: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Load the saved Brand Profile and Campaign Brief from SQLite."""
    db = load_module("db_module", BASE_DIR / "19_db.py")

    if hasattr(db, "get_brand_profile"):
        brand = db.get_brand_profile()
    elif hasattr(db, "get_all_brands"):
        brands = db.get_all_brands()
        brand = brands[-1] if brands else None
    else:
        raise AttributeError("19_db.py does not expose a brand retrieval function.")

    if not brand:
        raise ValueError(
            "No Brand Profile found in database. Please save a Brand Profile in Set 2A first."
        )

    if selected_brief is not None:
        brief = selected_brief
    elif hasattr(db, "get_latest_campaign_brief"):
        brief = db.get_latest_campaign_brief()
    elif hasattr(db, "get_campaign_briefs"):
        briefs = db.get_campaign_briefs()
        brief = briefs[-1] if briefs else None
    else:
        raise AttributeError("19_db.py does not expose a campaign brief retrieval function.")

    if not brief:
        raise ValueError(
            "No Campaign Brief found in database. Please save a Campaign Brief in Set 2B first."
        )

    return {
        "brand_profile": dict(brand) if not isinstance(brand, dict) else brand,
        "campaign_brief": dict(brief) if not isinstance(brief, dict) else brief,
    }


def get_candidate_models(client: Any, primary_model: str) -> List[str]:
    """Build an ordered list of fast, active Gemini text-generation models."""
    candidates: List[str] = [primary_model] + [
        m for m in PREFERRED_FALLBACKS if m != primary_model
    ]
    try:
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            short_name = name.replace("models/", "")
            methods = getattr(m, "supported_actions", None) or getattr(
                m, "supported_generation_methods", []
            )
            if (
                "gemini-3" in short_name.lower()
                and "embedding" not in short_name.lower()
                and "image" not in short_name.lower()
                and "veo" not in short_name.lower()
                and "tts" not in short_name.lower()
                and "live" not in short_name.lower()
                and (not methods or "generateContent" in methods)
                and short_name not in candidates
            ):
                candidates.append(short_name)
    except Exception:
        pass
    return candidates


def build_strategy_prompt(brand_profile: Dict[str, Any], campaign_brief: Dict[str, Any]) -> str:
    """Build a grounded prompt for structured marketing strategy generation."""
    required_schema = {
        "campaign_summary": "string",
        "campaign_positioning": "string",
        "strategic_approach": "string",
        "audience_segments": [
            {
                "segment_name": "string",
                "audience_description": "string",
                "audience_needs": ["string"],
                "audience_pain_points": ["string"],
                "audience_motivations": ["string"],
            }
        ],
        "messaging_angles": ["string"],
        "key_message": "string",
        "supporting_messages": ["string"],
        "channel_strategy": [
            {
                "channel": "string",
                "channel_rationale": "string",
                "content_direction": "string",
            }
        ],
        "execution_recommendations": ["string"],
        "assumptions": ["string"],
        "review_flags": ["string"],
        "success_metrics": ["string"],
    }

    return f"""
You are a senior marketing strategist. Generate a practical, grounded marketing campaign strategy using ONLY the provided Brand Profile and Campaign Brief.

STRICT RULES:
1. Do NOT invent product features, clinical/performance statistics, testimonials, certifications, or unapproved claims.
2. Strictly respect all prohibited phrases, restrictions, and required disclaimers from the Brand Profile and Campaign Brief.
3. Align channel recommendations with the channels, geography, budget range, and timeline specified in the Campaign Brief.
4. Keep human review in the loop: list any missing details, compliance checks, or approval items in "review_flags" and explicit planning premises in "assumptions".
5. Return ONLY valid JSON matching the exact schema structure below.

BRAND PROFILE:
{json.dumps(brand_profile, indent=2, default=str)}

CAMPAIGN BRIEF:
{json.dumps(campaign_brief, indent=2, default=str)}

REQUIRED OUTPUT JSON SCHEMA:
{json.dumps(required_schema, indent=2)}
""".strip()


def generate_strategy(
    model_name: str = DEFAULT_MODEL,
    selected_brief: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate a structured campaign strategy via the Gemini API with automatic model fallback."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_actual_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing or unset in .env. Add your Gemini API key before running."
        )

    inputs = get_campaign_inputs(selected_brief=selected_brief)
    prompt = build_strategy_prompt(
        brand_profile=inputs["brand_profile"],
        campaign_brief=inputs["campaign_brief"],
    )

    client = genai.Client(api_key=api_key)
    models_to_try = get_candidate_models(client, model_name)

    response = None
    last_error: Exception | None = None
    used_model = model_name

    for candidate_model in models_to_try:
        for attempt in range(1, 3):
            try:
                response = client.models.generate_content(
                    model=candidate_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )
                if response and response.text:
                    used_model = candidate_model
                    break
            except errors.ServerError as exc:
                last_error = exc
                time.sleep(attempt * 1.5)
            except errors.ClientError as exc:
                last_error = exc
                if exc.code == 429:
                    time.sleep(attempt * 2)
                else:
                    break

        if response and response.text:
            break

    if response is None or not response.text:
        raise RuntimeError(
            f"Gemini API failed across available models {models_to_try}. Last error: {last_error}"
        )

    strategy_data = json.loads(response.text)

    expected_keys = [
        "campaign_summary",
        "campaign_positioning",
        "strategic_approach",
        "audience_segments",
        "messaging_angles",
        "key_message",
        "supporting_messages",
        "channel_strategy",
        "execution_recommendations",
        "assumptions",
        "review_flags",
        "success_metrics",
    ]
    missing_keys = [k for k in expected_keys if k not in strategy_data]
    if missing_keys:
        raise ValueError(f"Generated strategy JSON is missing expected keys: {missing_keys}")

    strategy_data["_meta"] = {
        "model_used": used_model,
        "brand_name": inputs["brand_profile"].get("brand_name", "Unknown Brand"),
        "campaign_name": inputs["campaign_brief"].get("campaign_name", "Unnamed Campaign"),
    }

    return strategy_data