import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)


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


def _clean_json_text(raw_text: str) -> str:
    """Strip reasoning tags or markdown code fences before json.loads."""
    text = raw_text.strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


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
    selected_brief: Optional[Dict[str, Any]] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    agent_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a structured marketing strategy using the selected AI agent/provider."""
    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")
    ai_client = ai_client_module.get_ai_client()

    if not provider or not model:
        if selected_brief and selected_brief.get("id"):
            saved_config = ai_client_module.get_campaign_ai_config(selected_brief["id"])
            if saved_config:
                provider = provider or saved_config.get("provider")
                model = model or saved_config.get("model")

    inputs = get_campaign_inputs(selected_brief=selected_brief)

    prompt = build_strategy_prompt(
        brand_profile=inputs["brand_profile"],
        campaign_brief=inputs["campaign_brief"],
    )

    system_prompt = (
        "You are a senior marketing strategist. "
        "Return valid JSON only. Follow the exact "
        "requested output structure. Do not include "
        "Markdown or explanations outside the JSON."
    )

    response_data = ai_client.generate(
        system_prompt=system_prompt,
        user_prompt=prompt,
        temperature=0.3,
        max_tokens=6000,
        response_format={"type": "json_object"},
        provider=provider,
        model=model,
    )

    response_text = response_data["content"]
    actual_model = response_data["model"]
    actual_provider = response_data["provider"]

    if not response_text:
        raise RuntimeError(
            f"{actual_provider} returned an empty strategy response."
        )

    cleaned_text = _clean_json_text(response_text)

    try:
        strategy_data = json.loads(cleaned_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{actual_provider} returned invalid strategy JSON. "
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
        "agent_name": agent_name or f"{actual_provider} ({actual_model})",
        "model_used": actual_model,
        "provider": actual_provider,
        "brand_name": inputs["brand_profile"].get(
            "brand_name", "Unknown Brand"
        ),
        "campaign_name": inputs["campaign_brief"].get(
            "campaign_name", "Unnamed Campaign"
        ),
    }

    if selected_brief and selected_brief.get("id"):
        ai_client_module.save_campaign_ai_config(
            selected_brief["id"],
            actual_provider,
            actual_model,
        )

    return strategy_data


if __name__ == "__main__":
    try:
        result = generate_strategy()
        print(json.dumps(result, indent=2, default=str))
    except Exception as e:
        print(f"Error: {e}")