import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_module(filename, module_name):
    path = BASE_DIR / filename

    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


db = load_module("19_db.py", "database_module")
validators = load_module("21_validators.py", "validators_module")


def get_profile():
    return db.get_brand_profile()


def save_profile(data):
    errors = validators.validate_brand_profile(data)

    if errors:
        return False, errors

    db.save_brand_profile(data)
    return True, []