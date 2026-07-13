import os
from pathlib import Path

from dotenv import load_dotenv

from .base_provider import BaseProvider
from .claude_provider import ClaudeProvider
from .ollama_provider import OllamaProvider

load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")


def get_provider() -> BaseProvider:
    """
    Reads the LLM_PROVIDER environment variable and returns
    the appropriate provider instance.
    
    Usage:
      LLM_PROVIDER=ollama  → local Llama for development
      LLM_PROVIDER=claude  → Anthropic Claude for production
    
    Interview point: This is a factory function. The entire rest of
    the application is decoupled from this decision. You can add a
    GeminiProvider, GPT4Provider, or BedrockProvider here and nothing
    else in the codebase changes.
    """
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()

    if provider == "claude":
        return ClaudeProvider()
    elif provider == "ollama":
        return OllamaProvider()
    else:
        raise ValueError(
            f"Unknown provider: '{provider}'. "
            f"Set LLM_PROVIDER to 'claude' or 'ollama'."
        )