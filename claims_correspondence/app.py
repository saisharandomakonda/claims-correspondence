from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from .agent import ask_agent
from .tools import list_claim_ids

app = FastAPI(title="Claims Correspondence")


class AskRequest(BaseModel):
    question: str


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    ids = ", ".join(list_claim_ids())
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Claims Correspondence</title>
  <style>
    body {{ margin: 0; font-family: Arial, sans-serif; background: #f6f8fb; color: #172033; }}
    main {{ max-width: 780px; margin: 40px auto; padding: 0 20px; }}
    h1 {{ font-size: 28px; margin: 0 0 8px; }}
    p {{ color: #526070; line-height: 1.5; }}
    form {{ display: flex; gap: 8px; margin: 24px 0; }}
    input {{ flex: 1; padding: 12px 14px; border: 1px solid #cbd3df; border-radius: 6px; font-size: 15px; }}
    button {{ padding: 12px 18px; border: 0; border-radius: 6px; background: #1769aa; color: white; font-weight: 700; cursor: pointer; }}
    pre {{ white-space: pre-wrap; background: white; border: 1px solid #dce3ec; border-radius: 6px; padding: 16px; min-height: 90px; }}
    code {{ color: #1769aa; }}
  </style>
</head>
<body>
  <main>
    <h1>Claims Correspondence</h1>
    <p>Toy Google ADK workflow with synthetic claims and OpenTelemetry tracing.</p>
    <p>Try <code>What is the status of my claim CLM-001?</code></p>
    <form id="ask-form">
      <input id="question" value="What is the status of my claim CLM-001?" autocomplete="off">
      <button>Ask</button>
    </form>
    <pre id="answer">Available synthetic claims: {ids}</pre>
  </main>
  <script>
    const form = document.querySelector("#ask-form");
    const input = document.querySelector("#question");
    const answer = document.querySelector("#answer");
    form.addEventListener("submit", async (event) => {{
      event.preventDefault();
      answer.textContent = "Running...";
      const response = await fetch("/ask", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ question: input.value }})
      }});
      const data = await response.json();
      answer.textContent = data.answer + "\\n\\nMode: " + data.mode + "\\nTool calls: " + data.tool_calls.map(t => t.tool).join(", ");
    }});
  </script>
</body>
</html>"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/claims")
def claims() -> dict[str, list[str]]:
    return {"claim_ids": list_claim_ids()}


@app.post("/ask")
async def ask(request: AskRequest) -> dict[str, object]:
    result = await ask_agent(request.question)
    return {
        "answer": result.answer,
        "mode": result.mode,
        "tool_calls": result.tool_calls,
    }
