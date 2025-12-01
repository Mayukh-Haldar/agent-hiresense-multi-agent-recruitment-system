# src/a2a_skill_client.py

import os
from typing import Optional
from google.adk.agents.remote_a2a_agent import (
    RemoteA2aAgent,
    AGENT_CARD_WELL_KNOWN_PATH,
)


def get_remote_skill_agent() -> Optional[RemoteA2aAgent]:
    """
    Create a RemoteA2aAgent for an external skill-test agent if configured.

    Uses env:
      SKILL_AGENT_BASE_URL = "https://your-remote-agent.com"
    """
    base_url = os.environ.get("SKILL_AGENT_BASE_URL", "").strip()
    if not base_url:
        return None

    card_url = base_url.rstrip("/") + AGENT_CARD_WELL_KNOWN_PATH
    try:
        return RemoteA2aAgent.from_url(card_url)
    except Exception as e:
        print(f"⚠️ Failed to attach remote A2A skill agent: {e}")
        return None
