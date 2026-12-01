import importlib.util
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_strategy_engine():
    file_path = BASE_DIR / "26_strategy_engine.py"
    spec = importlib.util.spec_from_file_location("strategy_engine", str(file_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    print("=== Set 3A Test: AI Strategy Engine (Gemini API) ===")
    engine = load_strategy_engine()

    print("1. Loading saved Brand Profile and Campaign Brief from SQLite...")
    inputs = engine.get_campaign_inputs()
    print(f"   - Brand loaded: {inputs['brand_profile'].get('brand_name', 'OK')}")
    print(f"   - Brief loaded: {inputs['campaign_brief'].get('campaign_name', 'OK')}")

    print("2. Calling Gemini API to generate structured campaign strategy...")
    strategy = engine.generate_strategy()

    print("3. Strategy generated successfully! Output:\n")
    print(json.dumps(strategy, indent=2, ensure_ascii=False))
    print("\n=== Set 3A Backend Test PASSED ===")


if __name__ == "__main__":
    main()