
import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_module(filename, module_name):
    path = BASE_DIR / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


db = load_module("19_db.py", "campaign_database_module")
validators = load_module("21_validators.py", "campaign_validators_module")


def save_brief(data):
    errors = validators.validate_campaign_brief(data)

    if errors:
        return False, errors

    normalized_data = data.copy()
    normalized_data["channels"] = ", ".join(data["channels"])

    db.save_campaign_brief(normalized_data)
    return True, []


def get_briefs():
    return db.get_campaign_briefs()


def get_latest_brief():
    return db.get_latest_campaign_brief()
