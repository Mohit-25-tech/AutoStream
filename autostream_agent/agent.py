"""LangGraph workflow for the AutoStream conversational AI agent."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .intent import classify_intent, extract_lead_info, invalid_lead_fields, missing_lead_fields
from .rag import LocalKnowledgeBase
from .state import AgentState, LeadInfo
from .tools import mock_lead_capture

try:
    from langchain_openai import ChatOpenAI
except ImportError:  # pragma: no cover - handled at runtime if dependency is missing.
    ChatOpenAI = None

try:
    from openai import APIConnectionError, AuthenticationError, RateLimitError
except ImportError:  # pragma: no cover - handled at runtime if dependency is missing.
    APIConnectionError = AuthenticationError = RateLimitError = tuple()


logger = logging.getLogger(__name__)


class AutoStreamAgent:
    def __init__(self) -> None:
        kb_path = Path(__file__).with_name("knowledge_base.json")
        self.knowledge_base = LocalKnowledgeBase(kb_path)
        self.llm = self._build_llm()
        self.graph = self._build_graph()

    def _build_llm(self) -> Any:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here" or ChatOpenAI is None:
            return None
        return ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    def _build_graph(self):
        builder = StateGraph(AgentState)
        builder.add_node("classify", self.classify_node)
        builder.add_node("greet", self.greet_node)
        builder.add_node("retrieve", self.retrieve_node)
        builder.add_node("capture_lead", self.capture_lead_node)
        builder.add_node("fallback", self.fallback_node)

        builder.add_edge(START, "classify")
        builder.add_conditional_edges(
            "classify",
            self.route_intent,
            {
                "greet": "greet",
                "retrieve": "retrieve",
                "capture_lead": "capture_lead",
                "fallback": "fallback",
            },
        )
        builder.add_edge("greet", END)
        builder.add_edge("retrieve", END)
        builder.add_edge("capture_lead", END)
        builder.add_edge("fallback", END)
        return builder.compile(checkpointer=MemorySaver())

    def invoke(self, user_message: str, thread_id: str = "autostream-demo") -> str:
        result = self.graph.invoke(
            {"messages": [("user", user_message)]},
            config={"configurable": {"thread_id": thread_id}},
        )
        messages = result["messages"]
        return messages[-1].content if messages else ""

    def classify_node(self, state: AgentState) -> AgentState:
        last_user_message = self._last_user_message(state["messages"])
        current_info = state.get(
            "lead_info",
            {"name": None, "email": None, "platform": None},
        )
        awaiting = state.get("awaiting_lead_capture", False)
        expect_name = awaiting and not current_info.get("name")
        intent = classify_intent(last_user_message, awaiting_lead_capture=awaiting)

        return {
            "intent": intent,
            "lead_info": extract_lead_info(
                last_user_message,
                current_info,
                expect_name=expect_name,
            ),
        }

    def route_intent(self, state: AgentState) -> str:
        intent = state.get("intent", "other")
        if intent == "greeting":
            return "greet"
        if intent == "inquiry":
            return "retrieve"
        if intent == "high_intent":
            return "capture_lead"
        return "fallback"

    def greet_node(self, state: AgentState) -> AgentState:
        response = (
            "Hi! I can help with AutoStream pricing, features, refunds, and support. "
            "If you're ready to try a plan, I can also get your signup details."
        )
        return {"messages": [AIMessage(content=response)]}

    def retrieve_node(self, state: AgentState) -> AgentState:
        question = self._last_user_message(state["messages"])
        context = self.knowledge_base.format_context(question)
        response = self._generate_rag_answer(question, context)
        return {
            "retrieved_context": context,
            "awaiting_lead_capture": False,
            "messages": [AIMessage(content=response)],
        }

    def capture_lead_node(self, state: AgentState) -> AgentState:
        info: LeadInfo = state.get(
            "lead_info",
            {"name": None, "email": None, "platform": None},
        )
        invalid = invalid_lead_fields(info)
        if invalid:
            field_text = ", ".join(invalid)
            response = (
                f"I want to make sure I capture accurate lead details. "
                f"Could you please re-share your {field_text}?"
            )
            for field in invalid:
                info[field] = None
            return {
                "lead_info": info,
                "awaiting_lead_capture": True,
                "messages": [AIMessage(content=response)],
            }

        missing = missing_lead_fields(info)

        if missing:
            prompt_parts = {
                "name": "your name",
                "email": "your email",
                "platform": "the creator platform you use (YouTube, Instagram, etc.)",
            }
            missing_text = ", ".join(prompt_parts[field] for field in missing)
            response = (
                "Great choice. To create your lead record, please share "
                f"{missing_text}."
            )
            return {
                "awaiting_lead_capture": True,
                "messages": [AIMessage(content=response)],
            }

        tool_result = mock_lead_capture(
            info["name"] or "",
            info["email"] or "",
            info["platform"] or "",
        )
        response = (
            f"{tool_result}\n"
            "Thanks! Our team can now follow up with your AutoStream signup."
        )
        return {
            "awaiting_lead_capture": False,
            "last_tool_result": tool_result,
            "messages": [AIMessage(content=response)],
        }

    def fallback_node(self, state: AgentState) -> AgentState:
        response = (
            "I can help with AutoStream pricing, product features, refund policy, "
            "support availability, or starting a signup for you."
        )
        return {"messages": [AIMessage(content=response)]}

    def _generate_rag_answer(self, question: str, context: str) -> str:
        if self.llm is None:
            return self._offline_rag_answer(context)

        prompt = (
            "You are a helpful SaaS sales assistant for AutoStream.\n"
            "Answer only using the provided knowledge base context.\n"
            "Be concise, accurate, and helpful.\n\n"
            f"Question: {question}\n"
            f"Knowledge Base Context:\n{context}"
        )
        try:
            response = self.llm.invoke(prompt)
            return response.content
        except (RateLimitError, AuthenticationError, APIConnectionError) as exc:
            logger.warning("Falling back to offline RAG response: %s", exc)
            return self._offline_rag_answer(context)

    @staticmethod
    def _offline_rag_answer(context: str) -> str:
        return (
            "Here's what I found from the AutoStream knowledge base:\n"
            f"{context}\n"
            "If you'd like, I can also help you choose between Basic and Pro."
        )

    @staticmethod
    def _last_user_message(messages: list[BaseMessage] | list) -> str:
        for message in reversed(messages):
            msg_type = getattr(message, "type", None)
            if msg_type == "human":
                return message.content
            if isinstance(message, tuple) and message[0] == "user":
                return message[1]
        return ""
