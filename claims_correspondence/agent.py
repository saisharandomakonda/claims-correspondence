from __future__ import annotations

import os
import re
from dataclasses import dataclass

from dotenv import load_dotenv
from opentelemetry import trace

from .telemetry import setup_tracing, span
from .tools import get_claim_details, get_claim_status, get_processing_time, list_claim_ids

load_dotenv()
setup_tracing()

CLAIM_ID_PATTERN = re.compile(r"\bCLM-\d{3}\b", re.IGNORECASE)


@dataclass(frozen=True)
class AgentResult:
    answer: str
    mode: str
    tool_calls: list[dict[str, object]]


def _extract_claim_id(question: str) -> str | None:
    match = CLAIM_ID_PATTERN.search(question)
    return match.group(0).upper() if match else None


def _summarize_from_tools(question: str, claim_id: str) -> AgentResult:
    question_lower = question.lower()
    calls: list[dict[str, object]] = []

    def call(name: str, result: dict[str, object]) -> dict[str, object]:
        calls.append({"tool": name, "result": result})
        return result

    with span("tool.get_claim_status", claim_id=claim_id):
        status = call("get_claim_status", get_claim_status(claim_id))
    if "error" in status:
        return AgentResult(str(status["error"]), "stub", calls)

    needs_processing = any(word in question_lower for word in ("time", "long", "eta", "when", "complete", "processing"))
    needs_details = any(word in question_lower for word in ("detail", "document", "missing", "amount", "type", "received"))

    processing = None
    if needs_processing or not needs_details:
        with span("tool.get_processing_time", claim_id=claim_id):
            processing = call("get_processing_time", get_processing_time(claim_id))

    details = None
    if needs_details:
        with span("tool.get_claim_details", claim_id=claim_id):
            details = call("get_claim_details", get_claim_details(claim_id))

    answer_parts = [f"{claim_id} is currently {status['status']}."]
    if status.get("note"):
        answer_parts.append(str(status["note"]))
    if processing and "error" not in processing:
        answer_parts.append(
            f"Estimated completion is {processing['estimated_completion']} "
            f"with {processing['processing_days_remaining']} processing day(s) remaining."
        )
    if details and "error" not in details:
        missing = details.get("missing_documents") or []
        if missing:
            answer_parts.append("Missing documents: " + ", ".join(str(item) for item in missing) + ".")
        answer_parts.append(f"Claim type: {details['claim_type']}. Amount: {details['amount']}.")

    return AgentResult(" ".join(answer_parts), "stub", calls)


async def ask_agent(question: str) -> AgentResult:
    """Answer a claim question through ADK when configured, else deterministic stub mode."""
    with span("claims.agent_run", question=question):
        claim_id = _extract_claim_id(question)
        if not claim_id:
            return AgentResult(
                "Please include a synthetic claim id like CLM-001. Available ids: "
                + ", ".join(list_claim_ids()[:5])
                + ".",
                os.getenv("AGENT_MODE", "stub"),
                [],
            )

        mode = os.getenv("AGENT_MODE", "stub").lower()
        if mode != "adk":
            return _summarize_from_tools(question, claim_id)

        has_google_key = bool(os.getenv("GOOGLE_API_KEY"))
        uses_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() == "true"
        if not has_google_key and not uses_vertex:
            fallback = _summarize_from_tools(question, claim_id)
            return AgentResult(
                fallback.answer + " ADK mode needs GOOGLE_API_KEY or Vertex credentials, so this response used the stub fallback.",
                "stub-fallback",
                fallback.tool_calls,
            )

        try:
            return await _ask_adk(question)
        except Exception as exc:
            trace.get_current_span().record_exception(exc)
            fallback = _summarize_from_tools(question, claim_id)
            return AgentResult(
                fallback.answer + " ADK was unavailable, so this response used the stub fallback.",
                "stub-fallback",
                fallback.tool_calls,
            )


async def _ask_adk(question: str) -> AgentResult:
    from google.adk.agents import Agent
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
    from openinference.instrumentation.google_adk import GoogleADKInstrumentor

    GoogleADKInstrumentor().instrument()

    agent = Agent(
        name="claims_correspondence_agent",
        model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        instruction=(
            "You are a toy claims correspondence assistant. Use only the provided "
            "tools to answer questions about synthetic claims. If a claim id is "
            "missing, ask for one. Never mention real member data."
        ),
        tools=[get_claim_status, get_processing_time, get_claim_details],
    )

    session_service = InMemorySessionService()
    app_name = "claims_correspondence"
    user_id = "demo-user"
    session_id = "demo-session"

    create_session = session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
    )
    if hasattr(create_session, "__await__"):
        await create_session

    runner = Runner(agent=agent, app_name=app_name, session_service=session_service)
    message = types.Content(role="user", parts=[types.Part(text=question)])
    answer = ""

    async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
        if event.is_final_response() and event.content and event.content.parts:
            answer = event.content.parts[0].text or ""

    return AgentResult(answer or "No final response returned.", "adk", [])
