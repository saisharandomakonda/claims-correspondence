# Claims Correspondence

Toy agentic workflow for synthetic claims correspondence.

It follows the assignment source of truth:

- Google ADK agent for questions like `What is the status of my claim CLM-001?`
- 15 fake claims, no real Elevance/EHAP/member data
- 3 tools: claim status, processing time, claim details
- OpenTelemetry tracing
- Langfuse export when keys are configured
- Stub mode when LLM credentials are not available

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
copy .env.example .env
uvicorn claims_correspondence.app:app --reload
```

Open http://127.0.0.1:8000.

## Modes

Default mode is deterministic and works without external credentials:

```env
AGENT_MODE=stub
```

To use the real Google ADK LLM path:

```env
AGENT_MODE=adk
GOOGLE_API_KEY=your_google_ai_studio_key
```

To send traces to Langfuse:

```env
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

Without Langfuse keys, spans are printed to the server console.

## Test

```powershell
python -m pytest
```

## Demo Questions

- What is the status of my claim CLM-001?
- How long will CLM-002 take?
- What documents are missing for CLM-003?
- Give me details for CLM-011.
