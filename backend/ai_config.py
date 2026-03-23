"""AI configuration for Strategy Canvas Generator.

Manages API keys, model selection, and feature flags for the AI orchestrator.
Values are read from environment at access time (not import time) so that
dotenv loading order doesn't matter.
"""

import os


def get_ai_enabled() -> bool:
    return os.environ.get("AI_ENABLED", "true").lower() == "true"


def get_api_key() -> str:
    return os.environ.get("ANTHROPIC_API_KEY", "")


def get_model() -> str:
    return os.environ.get("AI_MODEL", "claude-sonnet-4-6-20250514")


def get_max_tokens() -> int:
    return int(os.environ.get("AI_MAX_TOKENS", "4096"))


def get_temperature() -> float:
    return float(os.environ.get("AI_TEMPERATURE", "0.3"))
