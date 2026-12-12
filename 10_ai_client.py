"""
Unified AI Client Module for NEUROMARK-AI
Supports multiple AI providers and curated free Strategy Agents with a consistent interface.
"""

import os
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH, override=True)


# ============================================================
# Curated Free Strategy Agents (5 Verified Free Options)
# ============================================================

FREE_STRATEGY_AGENTS: List[Dict[str, str]] = [
    {
        "id": "groq_deep_strategist",
        "name": "1. Deep Marketing Strategist (Groq · GPT-OSS 120B)",
        "provider": "Groq",
        "model": "openai/gpt-oss-120b",
        "badge": "Best Overall · Free on Groq",
        "specialty": "Full-funnel positioning, detailed audience personas, and structured channel plans.",
    },
    {
        "id": "groq_qwen_strategist",
        "name": "2. Creative & Analytical Strategist (Groq · Qwen 3.8 27B)",
        "provider": "Groq",
        "model": "qwen/qwen3.8-27b",
        "badge": "Strong Reasoning · Free on Groq",
        "specialty": "Sharp audience insights, differentiated messaging angles, and structured execution.",
    },
    {
        "id": "groq_balanced_planner",
        "name": "3. Fast Campaign Planner (Groq · GPT-OSS 20B)",
        "provider": "Groq",
        "model": "openai/gpt-oss-20b",
        "badge": "Ultra-Fast · Free on Groq",
        "specialty": "Rapid strategy drafts for quick brief testing and fast iterations.",
    },
    {
        "id": "gemini_flash_strategist",
        "name": "4. Google Gemini Strategist (Gemini · 2.5 Flash)",
        "provider": "Gemini",
        "model": "gemini-2.5-flash",
        "badge": "Free Tier · Google AI Studio",
        "specialty": "Strong multi-segment synthesis and creative campaign positioning.",
    },
    {
        "id": "openrouter_free_router",
        "name": "5. OpenRouter Community Strategist (Llama 3.3 70B Free)",
        "provider": "OpenRouter",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "badge": "Free Tier · OpenRouter",
        "specialty": "Open-weight 70B reasoning via OpenRouter's zero-cost endpoint.",
    },
]


# ============================================================
# Provider Configuration
# ============================================================

AVAILABLE_PROVIDERS: Dict[str, Dict[str, Any]] = {
    "Groq": {
        "models": [
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-20b",
            "openai/gpt-oss-safeguard-20b",
            "allam-2-7b",
        ],
        "env_key": "GROQ_API_KEY",
        "default_model": "openai/gpt-oss-120b",
        "description": "Ultra-fast inference with generous free tier (single GROQ_API_KEY unlocks Agents 1–3)",
    },
    "Gemini": {
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite",
            "gemini-2.5-pro",
        ],
        "env_key": "GEMINI_API_KEY",
        "default_model": "gemini-2.5-flash",
        "description": "Google AI Studio free tier with strong reasoning",
    },
    "OpenRouter": {
        "models": [
            "meta-llama/llama-3.3-70b-instruct:free",
            "google/gemma-3-27b-it:free",
            "mistralai/mistral-small-3.1-24b-instruct:free",
            "qwen/qwen3-32b:free",
        ],
        "env_key": "OPENROUTER_API_KEY",
        "default_model": "meta-llama/llama-3.3-70b-instruct:free",
        "description": "Free community endpoints (:free models) via single OpenRouter key",
    },
    "Together AI": {
        "models": [
            "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
            "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
            "Qwen/Qwen2.5-72B-Instruct-Turbo",
        ],
        "env_key": "TOGETHER_API_KEY",
        "default_model": "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        "description": "Open-source models via Together AI",
    },
    "Hugging Face": {
        "models": [
            "meta-llama/Meta-Llama-3.1-70B-Instruct",
            "Qwen/Qwen2.5-72B-Instruct",
            "microsoft/Phi-3.5-mini-instruct",
        ],
        "env_key": "HF_API_KEY",
        "default_model": "meta-llama/Meta-Llama-3.1-70B-Instruct",
        "description": "Hugging Face Serverless Inference API",
    },
}


# ============================================================
# Base Provider Class
# ============================================================

class AIProvider(ABC):
    """Abstract base class for AI providers."""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """Generate a response from the AI provider."""
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """Return the actual model name used."""
        pass


# ============================================================
# Groq Provider
# ============================================================

class GroqProvider(AIProvider):
    """Groq API provider."""

    def __init__(self, api_key: str, model: str = "openai/gpt-oss-120b"):
        super().__init__(api_key, model)
        from groq import Groq
        self.client = Groq(api_key=api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_completion_tokens": max_tokens,
        }
        if response_format:
            kwargs["response_format"] = response_format

        try:
            response = self.client.chat.completions.create(**kwargs)
        except Exception as exc:
            # Some Groq models reject strict json_object mode; retry without response_format
            if response_format and "response_format" in str(exc).lower():
                kwargs.pop("response_format", None)
                response = self.client.chat.completions.create(**kwargs)
            else:
                raise

        return {
            "content": response.choices[0].message.content,
            "model": response.model or self.model,
            "provider": "Groq",
        }

    def get_model_name(self) -> str:
        return self.model


# ============================================================
# Gemini Provider
# ============================================================

class GeminiProvider(AIProvider):
    """Google Gemini API provider."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        super().__init__(api_key, model)
        from google import genai
        from google.genai import types
        self.client = genai.Client(api_key=api_key)
        self.types = types

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        combined_prompt = f"{system_prompt}\n\n{user_prompt}"

        config = self.types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        if response_format and response_format.get("type") == "json_object":
            config.response_mime_type = "application/json"

        response = self.client.models.generate_content(
            model=self.model,
            contents=combined_prompt,
            config=config,
        )

        return {
            "content": response.text,
            "model": self.model,
            "provider": "Gemini",
        }

    def get_model_name(self) -> str:
        return self.model


# ============================================================
# Together AI Provider
# ============================================================

class TogetherProvider(AIProvider):
    """Together AI API provider (OpenAI-compatible)."""

    def __init__(self, api_key: str, model: str = "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"):
        super().__init__(api_key, model)
        from openai import OpenAI
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.together.xyz/v1",
        )

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format:
            kwargs["response_format"] = response_format

        response = self.client.chat.completions.create(**kwargs)
        return {
            "content": response.choices[0].message.content,
            "model": response.model or self.model,
            "provider": "Together AI",
        }

    def get_model_name(self) -> str:
        return self.model


# ============================================================
# OpenRouter Provider
# ============================================================

class OpenRouterProvider(AIProvider):
    """OpenRouter API provider (OpenAI-compatible)."""

    def __init__(self, api_key: str, model: str = "meta-llama/llama-3.3-70b-instruct:free"):
        super().__init__(api_key, model)
        from openai import OpenAI
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
        )

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format:
            kwargs["response_format"] = response_format

        try:
            response = self.client.chat.completions.create(**kwargs)
        except Exception as exc:
            if response_format and "response_format" in str(exc).lower():
                kwargs.pop("response_format", None)
                response = self.client.chat.completions.create(**kwargs)
            else:
                raise

        return {
            "content": response.choices[0].message.content,
            "model": response.model or self.model,
            "provider": "OpenRouter",
        }

    def get_model_name(self) -> str:
        return self.model


# ============================================================
# Hugging Face Provider
# ============================================================

class HuggingFaceProvider(AIProvider):
    """Hugging Face Inference API provider."""

    def __init__(self, api_key: str, model: str = "meta-llama/Meta-Llama-3.1-70B-Instruct"):
        super().__init__(api_key, model)
        self.api_url = f"https://api-inference.huggingface.co/models/{model}"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        import requests

        combined = f"<|system|>\n{system_prompt}\n<|user|>\n{user_prompt}\n<|assistant|>"

        payload = {
            "inputs": combined,
            "parameters": {
                "temperature": temperature,
                "max_new_tokens": max_tokens,
                "return_full_text": False,
            },
        }

        response = requests.post(
            self.api_url,
            headers=self.headers,
            json=payload,
            timeout=120,
        )

        if response.status_code != 200:
            raise RuntimeError(f"HF API error: {response.status_code} - {response.text}")

        result = response.json()
        if isinstance(result, list) and result:
            content = result[0].get("generated_text", "")
        else:
            content = str(result)

        return {
            "content": content,
            "model": self.model,
            "provider": "Hugging Face",
        }

    def get_model_name(self) -> str:
        return self.model


# ============================================================
# Provider Factory
# ============================================================

class AIClient:
    """Unified AI client that manages multiple providers."""

    PROVIDER_CLASSES = {
        "Groq": GroqProvider,
        "Gemini": GeminiProvider,
        "Together AI": TogetherProvider,
        "OpenRouter": OpenRouterProvider,
        "Hugging Face": HuggingFaceProvider,
    }

    def __init__(self):
        self._providers: Dict[str, AIProvider] = {}
        self._current_provider: Optional[str] = None
        self._current_model: Optional[str] = None

    def _reload_env(self) -> None:
        if ENV_PATH.exists():
            load_dotenv(ENV_PATH, override=True)

    def get_available_providers(self) -> Dict[str, Dict]:
        """Return dict of available providers with their config."""
        self._reload_env()
        result = {}
        for name, config in AVAILABLE_PROVIDERS.items():
            env_key = config["env_key"]
            api_key = os.getenv(env_key, "").strip()
            result[name] = {
                **config,
                "configured": bool(api_key),
                "api_key_env": env_key,
            }
        return result

    def get_configured_providers(self) -> List[str]:
        """Return list of provider names that have API keys set."""
        return [
            name for name, info in self.get_available_providers().items()
            if info["configured"]
        ]

    def get_provider_models(self, provider_name: str) -> List[str]:
        """Get available models for a provider."""
        if provider_name in AVAILABLE_PROVIDERS:
            return AVAILABLE_PROVIDERS[provider_name]["models"]
        return []

    def get_default_model(self, provider_name: str) -> str:
        """Get default model for a provider."""
        if provider_name in AVAILABLE_PROVIDERS:
            return AVAILABLE_PROVIDERS[provider_name]["default_model"]
        return ""

    def set_provider(self, provider_name: str, model: Optional[str] = None) -> None:
        """Set the active provider and model."""
        self._reload_env()
        if provider_name not in self.PROVIDER_CLASSES:
            raise ValueError(f"Unknown provider: {provider_name}")

        env_key = AVAILABLE_PROVIDERS[provider_name]["env_key"]
        api_key = os.getenv(env_key, "").strip()

        if not api_key:
            raise RuntimeError(
                f"{env_key} is not set in .env. "
                f"Add your {provider_name} API key to use this provider."
            )

        model = model or self.get_default_model(provider_name)
        provider_class = self.PROVIDER_CLASSES[provider_name]
        self._providers[provider_name] = provider_class(api_key, model)
        self._current_provider = provider_name
        self._current_model = model

    def get_current_provider(self) -> Optional[str]:
        return self._current_provider

    def get_current_model(self) -> Optional[str]:
        return self._current_model

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 6000,
        response_format: Optional[Dict] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate a response using the specified or current provider."""
        target_provider = provider or self._current_provider
        target_model = model or self._current_model

        if not target_provider:
            configured = self.get_configured_providers()
            if not configured:
                raise RuntimeError(
                    "No AI providers configured. Add at least one API key to .env "
                    "(GROQ_API_KEY, GEMINI_API_KEY, TOGETHER_API_KEY, OPENROUTER_API_KEY, or HF_API_KEY)"
                )
            target_provider = configured[0]
            target_model = self.get_default_model(target_provider)

        if (
            target_provider not in self._providers
            or target_provider != self._current_provider
            or (target_model and target_model != self._current_model)
        ):
            self.set_provider(target_provider, target_model)

        provider_instance = self._providers[target_provider]

        last_error = None
        for attempt in range(3):
            try:
                return provider_instance.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    response_format=response_format,
                )
            except Exception as exc:
                last_error = exc
                status_code = getattr(exc, "status_code", None)
                if status_code in (429, 500, 502, 503, 504):
                    if attempt < 2:
                        time.sleep((attempt + 1) * 2)
                        continue
                raise RuntimeError(
                    f"{target_provider} generation failed: {exc}"
                ) from exc

        raise RuntimeError(
            f"{target_provider} failed after retries. Last error: {last_error}"
        )


# ============================================================
# Convenience Functions
# ============================================================

_default_client: Optional[AIClient] = None


def get_ai_client() -> AIClient:
    """Get or create the default AI client singleton."""
    global _default_client
    if _default_client is None:
        _default_client = AIClient()
    return _default_client


def generate_with_ai(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 6000,
    response_format: Optional[Dict] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Convenience function for one-off generation."""
    client = get_ai_client()
    return client.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format=response_format,
        provider=provider,
        model=model,
    )


def get_provider_options_for_ui() -> Dict[str, Dict]:
    """Get provider info formatted for Streamlit UI."""
    client = get_ai_client()
    providers = client.get_available_providers()
    configured = client.get_configured_providers()

    result = {}
    for name, info in providers.items():
        result[name] = {
            "models": info["models"],
            "default_model": info["default_model"],
            "description": info["description"],
            "configured": info["configured"],
            "env_key": info["api_key_env"],
            "enabled": name in configured,
        }
    return result


def get_strategy_agents_for_ui() -> List[Dict[str, Any]]:
    """Return the 5 curated free Strategy Agents with live readiness status."""
    provider_options = get_provider_options_for_ui()
    agents: List[Dict[str, Any]] = []

    for agent in FREE_STRATEGY_AGENTS:
        prov_info = provider_options.get(agent["provider"], {})
        enabled = bool(prov_info.get("enabled", False))
        env_key = prov_info.get("env_key", "")
        agents.append({
            **agent,
            "enabled": enabled,
            "env_key": env_key,
            "status_label": (
                f"{agent['name']}  ✅ Ready"
                if enabled
                else f"{agent['name']}  🔑 Add {env_key}"
            ),
        })

    return agents


# ============================================================
# Campaign-Specific Provider Storage
# ============================================================

def save_campaign_ai_config(
    campaign_brief_id: int,
    provider: str,
    model: str,
) -> None:
    """Save AI provider/model config for a campaign brief."""
    import sqlite3

    DB_PATH = BASE_DIR / "marketing_generator.db"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("PRAGMA table_info(campaign_briefs)")
        columns = [row[1] for row in cursor.fetchall()]

        if "ai_provider" not in columns:
            conn.execute("ALTER TABLE campaign_briefs ADD COLUMN ai_provider TEXT")
        if "ai_model" not in columns:
            conn.execute("ALTER TABLE campaign_briefs ADD COLUMN ai_model TEXT")

        conn.execute(
            "UPDATE campaign_briefs SET ai_provider = ?, ai_model = ? WHERE id = ?",
            (provider, model, campaign_brief_id),
        )


def get_campaign_ai_config(campaign_brief_id: int) -> Optional[Dict[str, str]]:
    """Get saved AI provider/model config for a campaign brief."""
    import sqlite3

    DB_PATH = BASE_DIR / "marketing_generator.db"

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("PRAGMA table_info(campaign_briefs)")
        columns = [row[1] for row in cursor.fetchall()]

        if "ai_provider" not in columns or "ai_model" not in columns:
            return None

        row = conn.execute(
            "SELECT ai_provider, ai_model FROM campaign_briefs WHERE id = ?",
            (campaign_brief_id,),
        ).fetchone()

        if row and row["ai_provider"] and row["ai_model"]:
            return {"provider": row["ai_provider"], "model": row["ai_model"]}
        return None


if __name__ == "__main__":
    client = AIClient()
    print("Configured providers:", client.get_configured_providers())
    print("\n5 Free Strategy Agents:")
    for ag in get_strategy_agents_for_ui():
        print(" -", ag["status_label"])