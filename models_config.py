# models_config.py

from google.genai import types
from google.adk.models.google_llm import Gemini

# Shared retry configuration for all agents
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)


def light_model() -> Gemini:
    """Lightweight model (will use Vertex AI if configured)."""
    return Gemini(
        model="gemini-2.5-flash",
        retry_options=retry_config
    )


def medium_model() -> Gemini:
    """Medium-complexity model (will use Vertex AI if configured)."""
    return Gemini(
        model="gemini-2.5-flash",
        retry_options=retry_config
    )


def heavy_model() -> Gemini:
    """Heavier reasoning model (will use Vertex AI if configured)."""
    return Gemini(
        model="gemini-2.5-pro",
        retry_options=retry_config
    )

# --- AFC Disabled Models ---


def light_model_no_afc() -> Gemini:
    """Lightweight model with native function calling DISABLED."""
    tool_config = {"function_calling_config": {"mode": "NONE"}}
    return Gemini(
        model="gemini-2.5-flash",
        retry_options=retry_config,
        tool_config=tool_config,
    )


def medium_model_no_afc() -> Gemini:
    """Medium-complexity model with native function calling DISABLED."""
    tool_config = {"function_calling_config": {"mode": "NONE"}}
    return Gemini(
        model="gemini-2.5-flash",
        retry_options=retry_config,
        tool_config=tool_config,
    )


def heavy_model_no_afc() -> Gemini:
    """Heavier reasoning model with native function calling DISABLED."""
    tool_config = {"function_calling_config": {"mode": "NONE"}}
    return Gemini(
        model="gemini-2.5-pro",
        retry_options=retry_config,
        tool_config=tool_config,
    )
