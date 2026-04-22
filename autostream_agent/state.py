"""State definitions for the AutoStream LangGraph agent."""

from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langgraph.graph.message import add_messages


IntentType = Literal["greeting", "inquiry", "high_intent", "other"]


class LeadInfo(TypedDict):
    name: str | None
    email: str | None
    platform: str | None


class AgentState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    intent: IntentType
    lead_info: LeadInfo
    awaiting_lead_capture: bool
    retrieved_context: str
    last_tool_result: str | None

