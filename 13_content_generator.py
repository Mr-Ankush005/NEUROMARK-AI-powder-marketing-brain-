
import importlib.util
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_MODEL = "gemini-3.8-flash"


def load_module(filename: str, module_name: str) -> Any:
    path = BASE_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    spec = importlib.util.spec_from_file_location(module_name, path)

    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load module: {filename}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def get_campaign_inputs() -> Dict[str, Any]:
    db = load_module("19_db.py", "content_database_module")

    brand = db.get_brand_profile()
    brief = db.get_latest_campaign_brief()

    if not brand:
        raise ValueError(
            "No Brand Profile found. Complete Set 2A first."
        )

    if not brief:
        raise ValueError(
            "No Campaign Brief found. Complete Set 2B first."
        )

    return {
        "brand_profile": dict(brand),
        "campaign_brief": dict(brief),
    }


def validate_strategy(strategy: Dict[str, Any]) -> None:
    if not isinstance(strategy, dict) or not strategy:
        raise ValueError("A generated campaign strategy is required.")

    required_fields = [
        "campaign_summary",
        "key_message",
        "channel_strategy",
    ]

    missing = [
        field for field in required_fields
        if not strategy.get(field)
    ]

    if missing:
        raise ValueError(
            f"Strategy is incomplete. Missing fields: {missing}"
        )


def get_available_channels(brief: Dict[str, Any]) -> List[str]:
    channels = brief.get("channels", [])

    if isinstance(channels, str):
        channels = [
            item.strip()
            for item in channels.replace(";", ",").split(",")
            if item.strip()
        ]

    if not isinstance(channels, list):
        return []

    return [str(channel).strip() for channel in channels if str(channel).strip()]


def build_content_prompt(
    brand: Dict[str, Any],
    brief: Dict[str, Any],
    strategy: Dict[str, Any],
    channel: str,
    content_format: str,
    tone_override: str = "",
    additional_instructions: str = "",
) -> str:

    output_schema = {
        "campaign_name": "string",
        "channel": "string",
        "content_format": "string",
        "headline": "string",
        "primary_text": "string",
        "caption": "string",
        "subject_line": "string",
        "preview_text": "string",
        "email_body": "string",
        "call_to_action": "string",
        "hashtags": ["string"],
        "creative_direction": "string",
        "compliance_notes": ["string"],
        "human_review_required": True,
    }

    return f"""
You are a professional marketing copywriter.

Create one high-quality marketing content draft using ONLY
the supplied Brand Profile, Campaign Brief, and Campaign Strategy.

SELECTED CHANNEL:
{channel}

CONTENT FORMAT:
{content_format}

TONE OVERRIDE:
{tone_override or "Use the saved brand tone."}

ADDITIONAL USER INSTRUCTIONS:
{additional_instructions or "No additional instructions."}

STRICT CONTENT RULES:
1. Do not invent product features, prices, discounts, statistics,
   awards, certifications, testimonials, guarantees, or results.
2. Use only claims supported by the supplied brand and campaign data.
3. Never use phrases listed in prohibited_phrases.
4. Respect campaign restrictions and required disclaimers.
5. Follow the selected channel and content format.
6. Use the campaign CTA where appropriate.
7. Do not create fake urgency or misleading statements.
8. Do not use sensitive personal attributes for targeting.
9. Do not claim that content has been published or approved.
10. If information is missing, avoid inventing it and add a note
    under compliance_notes.
11. Keep the copy natural, clear, persuasive, and brand-consistent.
12. Return valid JSON only. Do not include Markdown code fences.

FORMAT GUIDANCE:
- Social Media Post: write primary_text and caption; include
  relevant hashtags when appropriate.
- Advertisement Copy: write a concise headline, primary_text,
  and call_to_action.
- Email Marketing: write subject_line, preview_text, and email_body.
- Blog/Website Copy: write headline and primary_text.
- Creative Brief: describe the visual concept in creative_direction.

BRAND PROFILE:
{json.dumps(brand, ensure_ascii=False, indent=2, default=str)}

CAMPAIGN BRIEF:
{json.dumps(brief, ensure_ascii=False, indent=2, default=str)}

CAMPAIGN STRATEGY:
{json.dumps(strategy, ensure_ascii=False, indent=2, default=str)}

REQUIRED OUTPUT STRUCTURE:
{json.dumps(output_schema, ensure_ascii=False, indent=2)}
""".strip()


def generate_content(
    strategy: Dict[str, Any],
    channel: str,
    content_format: str,
    tone_override: str = "",
    additional_instructions: str = "",
    model_name: str = DEFAULT_MODEL,
) -> Dict[str, Any]:

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "your_actual_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add your key to the .env file."
        )

    if not channel.strip():
        raise ValueError("Please select a marketing channel.")

    if not content_format.strip():
        raise ValueError("Please select a content format.")

    validate_strategy(strategy)

    inputs = get_campaign_inputs()
    brand = inputs["brand_profile"]
    brief = inputs["campaign_brief"]

    available_channels = get_available_channels(brief)

    if available_channels and channel not in available_channels:
        raise ValueError(
            f"'{channel}' is not in the saved campaign channels: "
            f"{', '.join(available_channels)}"
        )

    prompt = build_content_prompt(
        brand=brand,
        brief=brief,
        strategy=strategy,
        channel=channel,
        content_format=content_format,
        tone_override=tone_override,
        additional_instructions=additional_instructions,
    )

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.5,
        ),
    )

    if not response or not response.text:
        raise RuntimeError("Gemini returned an empty content response.")

    try:
        content = json.loads(response.text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Gemini returned invalid JSON. Please try generating again."
        ) from exc

    required_keys = [
        "campaign_name",
        "channel",
        "content_format",
        "headline",
        "primary_text",
        "caption",
        "subject_line",
        "preview_text",
        "email_body",
        "call_to_action",
        "hashtags",
        "creative_direction",
        "compliance_notes",
        "human_review_required",
    ]

    missing_keys = [
        key for key in required_keys
        if key not in content
    ]

    if missing_keys:
        raise ValueError(
            f"Generated content is missing fields: {missing_keys}"
        )

    content["human_review_required"] = True
    content["_meta"] = {
        "model_used": model_name,
        "brand_name": brand.get("brand_name", ""),
        "campaign_name": brief.get("campaign_name", ""),
        "status": "Draft - Pending Human Review",
    }

    return content
