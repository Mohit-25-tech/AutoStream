"""CLI entrypoint for the AutoStream assignment project."""

from __future__ import annotations

from dotenv import load_dotenv

from autostream_agent.agent import AutoStreamAgent


def main() -> None:
    load_dotenv()
    agent = AutoStreamAgent()
    thread_id = "autostream-cli-demo"

    print("AutoStream Agent")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Session ended.")
            break
        if not user_input:
            continue

        response = agent.invoke(user_input, thread_id=thread_id)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()
