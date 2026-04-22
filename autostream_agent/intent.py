"""Intent detection and lightweight entity extraction helpers."""

from __future__ import annotations

import re
from typing import Iterable

from .state import IntentType, LeadInfo

GREETING_WORDS = {
    "hello",
    "hi",
    "hey",
    "good morning",
    "good afternoon",
    "good evening",
}

INQUIRY_HINTS = {
    "price",
    "pricing",
    "cost",
    "plan",
    "plans",
    "feature",
    "features",
    "refund",
    "refunds",
    "support",
    "resolution",
    "caption",
    "captions",
}

HIGH_INTENT_HINTS = {
    "sign up",
    "signup",
    "register",
    "buy",
    "subscribe",
    "get started",
    "start trial",
    "try",
    "i want",
    "i'd like",
    "interested",
    "ready",
}

PLATFORMS = [
    "youtube",
    "instagram",
    "tiktok",
    "linkedin",
    "facebook",
    "twitch",
    "x",
    "twitter",
]

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
EXPLICIT_NAME_RE = re.compile(
    r"(?:my name is|this is|call me|i'm called)\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,2})",
    re.IGNORECASE,
)
STANDALONE_NAME_RE = re.compile(r"^[A-Za-z]+(?:\s+[A-Za-z]+){0,2}$")
NON_NAME_TOKENS = {
    "interested",
    "product",
    "pricing",
    "plan",
    "plans",
    "youtube",
    "instagram",
    "tiktok",
    "linkedin",
    "facebook",
    "twitter",
    "trial",
    "signup",
    "sign",
    "register",
    "want",
    "ready",
    "reels",
    "channel",
    "basic",
    "pro",
    "captions",
    "support",
    "refund",
    "video",
    "videos",
}


def _contains_any(text: str, phrases: Iterable[str]) -> bool:
    return any(phrase in text for phrase in phrases)


def classify_intent(user_message: str, awaiting_lead_capture: bool = False) -> IntentType:
    text = user_message.strip().lower()
    if not text:
        return "other"

    if awaiting_lead_capture:
        return "high_intent"

    if text in GREETING_WORDS or _contains_any(text, GREETING_WORDS):
        if _contains_any(text, INQUIRY_HINTS):
            return "inquiry"
        return "greeting"

    if _contains_any(text, HIGH_INTENT_HINTS):
        return "high_intent"

    if _contains_any(text, INQUIRY_HINTS):
        return "inquiry"

    return "other"


def extract_lead_info(
    user_message: str,
    current: LeadInfo | None = None,
    expect_name: bool = False,
) -> LeadInfo:
    info: LeadInfo = {
        "name": None,
        "email": None,
        "platform": None,
    }
    if current:
        info.update(current)

    email_match = EMAIL_RE.search(user_message)
    if email_match:
        info["email"] = email_match.group(0)

    name_match = EXPLICIT_NAME_RE.search(user_message)
    if name_match:
        info["name"] = name_match.group(1).strip()
    elif expect_name:
        maybe_name = user_message.strip()
        if is_valid_name(maybe_name):
            info["name"] = maybe_name

    lowered = user_message.lower()
    for platform in PLATFORMS:
        if platform in lowered:
            info["platform"] = "X" if platform == "x" else platform.title()
            break

    return info


def missing_lead_fields(info: LeadInfo) -> list[str]:
    missing: list[str] = []
    for field in ("name", "email", "platform"):
        if not info.get(field):
            missing.append(field)
    return missing


def invalid_lead_fields(info: LeadInfo) -> list[str]:
    invalid: list[str] = []
    if info.get("name") and not is_valid_name(info["name"] or ""):
        invalid.append("name")
    if info.get("email") and not EMAIL_RE.fullmatch(info["email"] or ""):
        invalid.append("email")
    if info.get("platform") and info["platform"].lower() not in {item.lower() for item in PLATFORMS + ["X"]}:
        invalid.append("platform")
    return invalid


def is_valid_name(name: str) -> bool:
    cleaned = re.sub(r"\s+", " ", name.strip())
    if not cleaned or not STANDALONE_NAME_RE.fullmatch(cleaned):
        return False

    tokens = [token.lower() for token in cleaned.split()]
    if any(token in NON_NAME_TOKENS for token in tokens):
        return False
    return True
