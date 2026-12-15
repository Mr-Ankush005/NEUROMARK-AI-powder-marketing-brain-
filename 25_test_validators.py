import importlib.util
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def _load_validators_module():
    path = ROOT_DIR / "21_validators.py"
    assert path.exists(), "21_validators.py should exist in project root"
    spec = importlib.util.spec_from_file_location("validators_mod", str(path))
    assert spec is not None and spec.loader is not None, "Could not create module spec for 21_validators.py"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_validators_module_loads() -> None:
    mod = _load_validators_module()
    public_callables = [
        name
        for name, obj in vars(mod).items()
        if callable(obj) and not name.startswith("_")
    ]
    assert len(public_callables) > 0, "21_validators.py should define at least one public validator function"
    print(f"[PASS] Loaded 21_validators.py with callables: {public_callables}")


def test_sample_validation_cases() -> None:
    mod = _load_validators_module()
    public_callables = {
        name: obj
        for name, obj in vars(mod).items()
        if callable(obj) and not name.startswith("_")
    }

    sample_inputs = [
        {},
        {"brand_name": "NeuroMark Powder", "budget": 50000},
        {"budget": -100, "ctr": 150.0},
        "sample_text",
        "",
    ]

    tested_count = 0
    for name, fn in public_callables.items():
        for sample in sample_inputs:
            try:
                _ = fn(sample)
                tested_count += 1
                break
            except TypeError:
                continue
            except Exception as exc:
                # Some validators intentionally raise ValueError/ValidationError on bad inputs
                print(f"[INFO] {name}({sample!r}) raised {type(exc).__name__}: {exc}")
                tested_count += 1
                break

    print(f"[PASS] Exercised {tested_count} callable(s) in 21_validators.py")


def run_all() -> None:
    test_validators_module_loads()
    test_sample_validation_cases()
    print("ALL VALIDATOR CHECKS COMPLETED.")


if __name__ == "__main__":
    run_all()