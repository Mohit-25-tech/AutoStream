"""Lightweight validation script for the AutoStream assignment project."""

from __future__ import annotations

from autostream_agent.agent import AutoStreamAgent


def run_case(agent: AutoStreamAgent, thread_id: str, user_message: str) -> str:
    response = agent.invoke(user_message, thread_id=thread_id)
    print(f"You: {user_message}")
    print(f"Agent: {response}\n")
    return response


def main() -> None:
    agent = AutoStreamAgent()

    print("Running validation checks...\n")

    run_case(agent, "pricing-check", "Hi, tell me about your pricing.")
    run_case(agent, "policy-check", "What is your refund policy?")

    run_case(
        agent,
        "lead-check",
        "That sounds good, I want to try the Pro plan for my YouTube channel.",
    )
    run_case(agent, "lead-check", "My name is Mohit")
    run_case(agent, "lead-check", "mohit@example.com")

    run_case(agent, "scope-check", "Who won the cricket match yesterday?")

    print("Validation run complete.")


if __name__ == "__main__":
    main()
