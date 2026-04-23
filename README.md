[Demo Video - Click here](https://drive.google.com/file/d/1IUr-t3CUyPaR7Q937kG3fubrQ1kDlm7Y/view?usp=drive_link)

# AutoStream Social-to-Lead Agent

This repository contains my submission for the ServiceHive `Inflx` Machine Learning Intern assignment. It implements a conversational AI agent for the fictional SaaS product `AutoStream`, which helps content creators with automated video editing.

The agent is designed to behave like a practical lead-generation assistant rather than a generic chatbot. It can classify user intent, answer product and policy questions from a local knowledge base, retain state across multiple turns, and trigger a mock lead capture tool only after collecting valid user details.

## Assignment Coverage

This submission implements all required capabilities from the PDF:

- Intent identification
  greeting, product or pricing inquiry, and high-intent lead detection
- RAG-powered local retrieval
  answers grounded in a local JSON knowledge base
- Tool execution
  lead capture runs only after `name`, `email`, and `platform` are all available
- Stateful conversation flow
  multi-turn memory handled with LangGraph and `MemorySaver`

## Tech Stack

- Python 3.9+
- LangGraph
- LangChain Core
- OpenAI via `gpt-4o-mini` when API access is available
- Local fallback mode for deterministic demo execution without API quota

## Project Structure

```text
.
|-- app.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- validate_agent.py
`-- autostream_agent
    |-- __init__.py
    |-- agent.py
    |-- intent.py
    |-- knowledge_base.json
    |-- rag.py
    |-- state.py
    `-- tools.py
```

## Quick Start

1. Create and activate a virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

3. Create your local environment file.

```powershell
Copy-Item .env.example .env
```

4. Put your OpenAI key in `.env` if you want LLM-backed answers.

```env
OPENAI_API_KEY=your_real_key_here
```

5. Run the chatbot.

```powershell
python app.py
```

If the OpenAI key is missing, invalid, or out of quota, the agent still works using the local knowledge base fallback. That makes the project easier to demo reliably.

## How To Validate The Project

Run the built-in validation script:

```powershell
python validate_agent.py
```

This checks the most important assignment paths:

- pricing retrieval
- refund or policy retrieval
- high-intent detection
- multi-turn lead collection
- guarded tool execution
- unrelated question fallback

## Recommended Demo Conversation

Use this flow during your 2-3 minute recording:

```text
Hi, tell me about your pricing.
That sounds good, I want to try the Pro plan for my YouTube channel.
My name is Mohit
mohit@example.com
What is your refund policy?
Who won the cricket match yesterday?
```

What this demonstrates:

- greeting and inquiry handling
- RAG response from the local knowledge base
- intent shift from inquiry to high-intent lead
- memory across multiple turns
- safe lead capture
- fallback on unrelated prompts

## Sample Expected Behavior

### Pricing Question

```text
You: Hi, tell me about your pricing.
Agent: Here's what I found from the AutoStream knowledge base:
- AutoStream Basic Plan: The Basic plan costs $29 per month. It includes up to 10 videos per month and exports at 720p resolution.
- AutoStream Pro Plan: The Pro plan costs $79 per month. It includes unlimited videos, 4K resolution, and AI captions.
```

### High-Intent Lead Flow

```text
You: That sounds good, I want to try the Pro plan for my YouTube channel.
Agent: Great choice. To create your lead record, please share your name, your email.

You: My name is Mohit
Agent: Great choice. To create your lead record, please share your email.

You: mohit@example.com
Agent: Lead captured successfully: Mohit, mohit@example.com, Youtube
Thanks! Our team can now follow up with your AutoStream signup.
```

## Architecture Explanation

I chose LangGraph because the assignment requires a controlled, stateful workflow rather than a single one-shot prompt. The conversation naturally breaks into stages: intent classification, retrieval, lead qualification, and tool execution. LangGraph makes those transitions explicit through graph nodes and routing logic, which improves clarity, debuggability, and safety. This is especially useful for guarding tool calls, since lead capture should only happen after the required fields are collected and validated.

State is managed through a typed `AgentState` object and LangGraph's `MemorySaver` checkpointing. The graph stores the running message history, the current intent, extracted lead details, whether the agent is currently waiting for signup information, the retrieved context used for the answer, and the last tool result. This lets the assistant retain context across multiple turns, ask only for missing information, and avoid premature tool execution. The retrieval layer uses a local JSON knowledge base and a lightweight lexical retriever so the project remains simple, transparent, and fully runnable locally.

## WhatsApp Deployment Using Webhooks

To deploy this for WhatsApp, I would expose a backend webhook endpoint such as `POST /webhook` using Flask or FastAPI. Incoming WhatsApp messages from Meta's WhatsApp Business API or a provider like Twilio would be validated, parsed, and mapped to a stable conversation identifier, such as the sender's phone number. That phone number would then be used as the LangGraph `thread_id`, allowing the agent to keep per-user conversational state across messages.

The agent response would be sent back through the provider's outbound messaging API. In production, I would replace in-memory checkpointing with a persistent store such as Redis or Postgres so that the system survives restarts and scales across instances. I would also replace the mock lead capture function with a CRM or internal lead service integration. To make the deployment robust, I would add webhook signature verification, retry handling, request logging, rate limiting, and alerting around tool failures.

## Design Decisions That Help This Submission Stand Out

- Clear graph-based flow instead of an opaque prompt chain
- Local RAG knowledge base for deterministic evaluation
- Graceful fallback when API quota is unavailable
- Validation to prevent bad lead data from being captured
- Out-of-scope handling that stays on domain instead of hallucinating

## Files To Review First

- [app.py](C:\Users\MOHIT\OneDrive\Desktop\personal_pro\RAG_based_agent\app.py)
- [autostream_agent/agent.py](C:\Users\MOHIT\OneDrive\Desktop\personal_pro\RAG_based_agent\autostream_agent\agent.py)
- [autostream_agent/intent.py](C:\Users\MOHIT\OneDrive\Desktop\personal_pro\RAG_based_agent\autostream_agent\intent.py)
- [autostream_agent/rag.py](C:\Users\MOHIT\OneDrive\Desktop\personal_pro\RAG_based_agent\autostream_agent\rag.py)
- [autostream_agent/knowledge_base.json](C:\Users\MOHIT\OneDrive\Desktop\personal_pro\RAG_based_agent\autostream_agent\knowledge_base.json)

## Submission Checklist

- Agent logic implemented
- Intent detection implemented
- RAG pipeline implemented
- Tool execution implemented
- `requirements.txt` included
- `README.md` included
- WhatsApp deployment explanation included
- Demo flow prepared

## Notes

- `.env` is ignored by Git so secrets are not committed.
- The demo video requested in the assignment still needs to be recorded separately.
