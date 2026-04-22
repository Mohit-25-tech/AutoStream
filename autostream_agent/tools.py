"""Mock tool functions used by the agent."""

from __future__ import annotations


def mock_lead_capture(name: str, email: str, platform: str) -> str:
    result = f"Lead captured successfully: {name}, {email}, {platform}"
    print(result)
    return result

