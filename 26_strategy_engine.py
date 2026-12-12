
import importlib.util
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

DEFAULT_MODEL = "openai/gpt-oss-120b"


def load_module(module_name: str, file_path: Path) -> Any:
    """Dynamically load a numbered project module from disk."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required module file not found: {file_path}"
        )

    spec = importlib.util.spec_from_file_location(
        module_name, file_path
    )

    if spec is None or spec.loader is None:
        raise ImportError(
            f"Could not load module spec from {file_path}"
        )

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def get_all_briefs() -> List[Dict[str, Any]]:
    """Retrieve all saved Campaign Briefs from SQLite."""

    db = load_module("db_module", BASE_DIR / "19_db.py")

    if hasattr(db, "get_campaign_briefs"):
        briefs = db.get_campaign_briefs()

        return [
            dict(b) if not isinstance(b, dict) else b
            for b in (briefs or [])
        ]

    if hasattr(db, "get_latest_campaign_brief"):
        latest = db.get_latest_campaign_brief()

        return [
            dict(latest) if not isinstance(latest, dict) else latest
        ] if latest else []

    return []


def get_campaign_inputs(
    selected_brief: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Load the saved Brand Profile and Campaign Brief."""

    db = load_module("db_module", BASE_DIR / "19_db.py")

    if hasattr(db, "get_brand_profile"):
        brand = db.get_brand_profile()

    elif hasattr(db, "get_all_brands"):
        brands = db.get_all_brands()
        brand = brands[-1] if brands else None

    else:
        raise AttributeError(
            "19_db.py does not expose a brand retrieval function."
        )

    if not brand:
        raise ValueError(
            "No Brand Profile found. Complete Set 2A first."
        )

    if selected_brief is not None:
        brief = selected_brief

    elif hasattr(db, "get_latest_campaign_brief"):
        brief = db.get_latest_campaign_brief()

    elif hasattr(db, "get_campaign_briefs"):
        briefs = db.get_campaign_briefs()
        brief = briefs[-1] if briefs else None

    else:
        raise AttributeError(
            "19_db.py does not expose a campaign brief retrieval function."
        )

    if not brief:
        raise ValueError(
            "No Campaign Brief found. Complete Set 2B first."
        )

    return {
        "brand_profile": (
            dict(brand) if not isinstance(brand, dict) else brand
        ),
        "campaign_brief": (
            dict(brief) if not isinstance(brief, dict) else brief
        ),
    }


def build_strategy_prompt(
    brand_profile: Dict[str, Any],
    campaign_brief: Dict[str, Any]
) -> str:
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
You are a senior marketing strategist.

Generate a practical, grounded marketing campaign strategy
using ONLY the provided Brand Profile and Campaign Brief.

STRICT RULES:

1. Do NOT invent product features, clinical/performance statistics,
   testimonials, certifications, or unapproved claims.

2. Strictly respect all prohibited phrases, restrictions,
   and required disclaimers.

3. Align channel recommendations with the channels, geography,
   budget range, and timeline specified in the Campaign Brief.

4. Keep human review in the loop. List missing details,
   compliance checks, and approval items in review_flags.

5. List explicit planning premises in assumptions.

6. Return ONLY valid JSON matching the exact schema below.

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
    """Generate a structured marketing strategy using Groq."""

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing or unset in .env. "
            "Add your Groq API key before running."
        )

    inputs = get_campaign_inputs(
        selected_brief=selected_brief
    )

    prompt = build_strategy_prompt(
        brand_profile=inputs["brand_profile"],
        campaign_brief=inputs["campaign_brief"],
    )

    client = Groq(api_key=api_key)

    response = None
    last_error = None

    for attempt in range(1, 3):
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a senior marketing strategist. "
                            "Return valid JSON only. Follow the exact "
                            "requested output structure. Do not include "
                            "Markdown or explanations outside the JSON."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                temperature=0.3,
                max_completion_tokens=6000,
                response_format={
                    "type": "json_object"
                },
            )

            break

        except Exception as exc:
            last_error = exc

            status_code = getattr(exc, "status_code", None)

            if status_code in (429, 500, 502, 503, 504):
                if attempt < 2:
                    time.sleep(attempt * 2)
                    continue

            raise RuntimeError(
                f"Groq strategy generation failed: {exc}"
            ) from exc

    if response is None or not response.choices:
        raise RuntimeError(
            f"Groq returned no strategy response. "
            f"Last error: {last_error}"
        )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError(
            "Groq returned an empty strategy response."
        )

    try:
        strategy_data = json.loads(response_text)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "Groq returned invalid strategy JSON. "
            "Please try generating again."
        ) from exc

    if not isinstance(strategy_data, dict):
        raise ValueError(
            "Generated strategy must be a JSON object."
        )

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

    missing_keys = [
        key for key in expected_keys
        if key not in strategy_data
    ]

    if missing_keys:
        raise ValueError(
            f"Generated strategy JSON is missing expected keys: "
            f"{missing_keys}"
        )

    strategy_data["_meta"] = {
        "model_used": response.model or model_name,
        "provider": "Groq",
        "brand_name": inputs["brand_profile"].get(
            "brand_name", "Unknown Brand"
        ),
        "campaign_name": inputs["campaign_brief"].get(
            "campaign_name", "Unnamed Campaign"
        ),
    }

    return strategy_data
