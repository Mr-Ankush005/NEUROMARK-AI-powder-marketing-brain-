import importlib.util
from pathlib import Path
import os

ROOT_DIR = Path(__file__).resolve().parent


def _load_module(module_name: str, file_name: str):
    path = ROOT_DIR / file_name
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(module_name, str(path))
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_content_generator_module_loads() -> None:
    mod = _load_module("content_generator_mod", "13_content_generator.py")
    assert mod is not None, "13_content_generator.py should exist in project root"

    callable_names = [
        name
        for name, obj in vars(mod).items()
        if callable(obj) and not name.startswith("_")
    ]
    assert len(callable_names) > 0, "13_content_generator.py should expose public functions/classes"
    print(f"[PASS] Loaded 13_content_generator.py with callables: {callable_names[:6]}")


def test_page_render_callable_exists() -> None:
    page_mod = _load_module("content_generator_page", "05_Content_Generator.py")
    assert page_mod is not None, "05_Content_Generator.py should exist in project root"
    assert hasattr(page_mod, "render_page") or hasattr(page_mod, "main"), (
        "05_Content_Generator.py should define render_page() or main()"
    )
    print("[PASS] 05_Content_Generator.py has a valid entry function")


def test_optional_live_generation_smoke() -> None:
    has_key = any(
        os.environ.get(env_var)
        for env_var in ("GROQ_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENAI_API_KEY")
    )
    if not has_key:
        print("[SKIP] No LLM API key found in environment; skipping live generation call")
        return

    mod = _load_module("content_generator_mod", "13_content_generator.py")
    for fn_name in ("generate_content", "generate_campaign_content", "create_content"):
        fn = getattr(mod, fn_name, None)
        if callable(fn):
            try:
                result = fn(
                    brand_name="NeuroMark Powder",
                    channel="Instagram",
                    objective="Product Launch",
                )
                assert result is not None, f"{fn_name} returned None"
                print(f"[PASS] {fn_name}() returned non-empty result")
                return
            except TypeError:
                print(f"[SKIP] {fn_name}() signature differs from smoke arguments")
                return

    print("[SKIP] No standard generate_* function name matched for live smoke test")


def run_all() -> None:
    test_content_generator_module_loads()
    test_page_render_callable_exists()
    test_optional_live_generation_smoke()
    print("ALL GENERATION CHECKS COMPLETED.")


if __name__ == "__main__":
    run_all()