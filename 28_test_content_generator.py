
import importlib.util
from pathlib import Path
from pprint import pprint

BASE_DIR = Path(__file__).resolve().parent


def load_module(filename, module_name):
    path = BASE_DIR / filename

    spec = importlib.util.spec_from_file_location(
        module_name,
        path,
    )

    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {filename}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


try:
    print("\nLoading content-generation engine...")

    content_engine = load_module(
        "13_content_generator.py",
        "content_generator_module",
    )

    inputs = content_engine.get_campaign_inputs()
    brief = inputs["campaign_brief"]

    channels = content_engine.get_available_channels(brief)

    if not channels:
        raise ValueError(
            "No campaign channels found. Check your saved Campaign Brief."
        )

    sample_strategy = {
        "campaign_summary": (
            f"Marketing campaign for {brief.get('product_service', '')} "
            f"with the objective of {brief.get('objective', '')}."
        ),
        "key_message": (
            f"Communicate the value of {brief.get('product_service', '')} "
            f"to the intended audience."
        ),
        "channel_strategy": [
            {
                "channel": channels[0],
                "channel_rationale": (
                    "This channel was selected in the saved Campaign Brief."
                ),
                "content_direction": (
                    "Create clear, audience-relevant campaign content."
                ),
            }
        ],
    }

    print(f"\nBrand: {inputs['brand_profile'].get('brand_name')}")
    print(f"Campaign: {brief.get('campaign_name')}")
    print(f"Testing channel: {channels[0]}")

    print("\nGenerating content with Gemini...\n")

    result = content_engine.generate_content(
        strategy=sample_strategy,
        channel=channels[0],
        content_format="Social Media Post",
    )

    print("CONTENT GENERATED SUCCESSFULLY\n")
    pprint(result, sort_dicts=False)

except Exception as exc:
    print("\nCONTENT GENERATION TEST FAILED")
    print(f"Error: {exc}")
