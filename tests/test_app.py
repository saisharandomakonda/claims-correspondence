import os

os.environ["AGENT_MODE"] = "stub"

from fastapi.testclient import TestClient

from claims_correspondence.app import app
from claims_correspondence.tools import get_claim_details, get_claim_status, list_claim_ids


client = TestClient(app)


def test_synthetic_claim_count():
    assert len(list_claim_ids()) == 15


def test_claim_status_tool():
    result = get_claim_status("CLM-001")
    assert result["status"] == "In review"


def test_claim_details_tool_missing_documents():
    result = get_claim_details("CLM-003")
    assert "itemized invoice" in result["missing_documents"]


def test_ask_endpoint_status():
    response = client.post("/ask", json={"question": "What is the status of my claim CLM-001?"})
    assert response.status_code == 200
    body = response.json()
    assert "CLM-001 is currently In review" in body["answer"]
    assert body["tool_calls"][0]["tool"] == "get_claim_status"


def test_ask_endpoint_missing_claim_id():
    response = client.post("/ask", json={"question": "What is my claim status?"})
    assert response.status_code == 200
    assert "Please include" in response.json()["answer"]
