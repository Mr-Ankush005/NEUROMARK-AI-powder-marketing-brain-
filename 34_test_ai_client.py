
"""
Test script for multi-provider AI client functionality.
Run with: python 34_test_ai_client.py
"""

import sys
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Load the AI client module dynamically
import importlib.util

def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_provider_listing():
    """Test that all providers are listed correctly."""
    print("=" * 60)
    print("TEST 1: Provider Listing")
    print("=" * 60)

    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")
    client = ai_client_module.get_ai_client()

    providers = client.get_available_providers()
    print(f"\nTotal providers defined: {len(providers)}")

    for name, info in providers.items():
        status = "✅ CONFIGURED" if info["configured"] else "❌ NOT CONFIGURED"
        print(f"\n  {name}: {status}")
        print(f"    Description: {info['description']}")
        print(f"    Env key: {info['env_key']}")
        print(f"    Default model: {info['default_model']}")
        print(f"    Available models: {len(info['models'])}")
        for model in info['models']:
            print(f"      - {model}")

    configured = client.get_configured_providers()
    print(f"\n📋 Configured providers: {configured}")

    if not configured:
        print("\n⚠️  WARNING: No providers configured! Add at least one API key to .env")
        return False

    return True


def test_model_selection():
    """Test model selection for each configured provider."""
    print("\n" + "=" * 60)
    print("TEST 2: Model Selection")
    print("=" * 60)

    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")
    client = ai_client_module.get_ai_client()

    configured = client.get_configured_providers()

    for provider in configured:
        models = client.get_provider_models(provider)
        default = client.get_default_model(provider)
        print(f"\n  {provider}:")
        print(f"    Default: {default}")
        print(f"    Models ({len(models)}): {models}")

        # Test setting provider
        try:
            client.set_provider(provider)
            print(f"    ✅ Provider set successfully")
            print(f"    Current provider: {client.get_current_provider()}")
            print(f"    Current model: {client.get_current_model()}")
        except Exception as e:
            print(f"    ❌ Failed to set provider: {e}")
            return False

    return True


def test_generation():
    """Test basic generation with the first configured provider."""
    print("\n" + "=" * 60)
    print("TEST 3: Basic Generation")
    print("=" * 60)

    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")
    client = ai_client_module.get_ai_client()

    configured = client.get_configured_providers()
    if not configured:
        print("❌ No configured providers to test with")
        return False

    provider = configured[0]
    model = client.get_default_model(provider)

    print(f"\nTesting with: {provider} / {model}")

    system_prompt = "You are a helpful assistant. Respond with a single sentence."
    user_prompt = "Say hello and confirm you are working."

    try:
        result = client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=100,
            provider=provider,
            model=model,
        )

        print(f"✅ Generation successful!")
        print(f"   Provider: {result['provider']}")
        print(f"   Model: {result['model']}")
        print(f"   Response: {result['content'][:200]}...")

        return True

    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return False


def test_json_generation():
    """Test JSON-structured generation."""
    print("\n" + "=" * 60)
    print("TEST 4: JSON-Structured Generation")
    print("=" * 60)

    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")
    client = ai_client_module.get_ai_client()

    configured = client.get_configured_providers()
    if not configured:
        print("❌ No configured providers to test with")
        return False

    provider = configured[0]
    model = client.get_default_model(provider)

    print(f"\nTesting JSON generation with: {provider} / {model}")

    system_prompt = "You are a marketing strategist. Return only valid JSON."
    user_prompt = """Create a simple marketing strategy JSON with these fields:
- campaign_summary (string)
- key_message (string)
- channels (array of strings)"""

    try:
        result = client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=1000,
            response_format={"type": "json_object"},
            provider=provider,
            model=model,
        )

        print(f"✅ JSON generation successful!")
        print(f"   Provider: {result['provider']}")
        print(f"   Model: {result['model']}")

        # Try to parse the JSON
        import json
        parsed = json.loads(result['content'])
        print(f"   Parsed keys: {list(parsed.keys())}")
        print(f"   Content preview: {json.dumps(parsed, indent=2)[:500]}...")

        return True

    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON returned: {e}")
        print(f"   Raw response: {result['content'][:500]}")
        return False
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return False


def test_campaign_config_persistence():
    """Test saving and loading campaign AI config."""
    print("\n" + "=" * 60)
    print("TEST 5: Campaign AI Config Persistence")
    print("=" * 60)

    ai_client_module = load_module("ai_client_module", BASE_DIR / "10_ai_client.py")

    # Use a test campaign brief ID (99999 to avoid conflicts)
    test_brief_id = 99999
    test_provider = "Groq"
    test_model = "openai/gpt-oss-120b"

    print(f"\nTesting save/load for campaign brief ID: {test_brief_id}")

    try:
        # Save config
        ai_client_module.save_campaign_ai_config(test_brief_id, test_provider, test_model)
        print("✅ Config saved successfully")

        # Load config
        loaded = ai_client_module.get_campaign_ai_config(test_brief_id)
        if loaded:
            print(f"✅ Config loaded successfully:")
            print(f"   Provider: {loaded['provider']}")
            print(f"   Model: {loaded['model']}")

            if loaded['provider'] == test_provider and loaded['model'] == test_model:
                print("✅ Data matches!")
                return True
            else:
                print("❌ Data mismatch!")
                return False
        else:
            print("❌ Failed to load config")
            return False

    except Exception as e:
        print(f"❌ Persistence test failed: {e}")
        return False


def main():
    print("🧪 NEUROMARK-AI Multi-Provider AI Client Test Suite")
    print("=" * 60)

    all_passed = True

    # Run tests
    all_passed &= test_provider_listing()
    all_passed &= test_model_selection()
    all_passed &= test_generation()
    all_passed &= test_json_generation()
    all_passed &= test_campaign_config_persistence()

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    if all_passed:
        print("✅ ALL TESTS PASSED!")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())