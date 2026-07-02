from __future__ import annotations

from .data import CLAIMS, Claim


def _claim_or_error(claim_id: str) -> Claim | str:
    normalized = claim_id.strip().upper()
    claim = CLAIMS.get(normalized)
    if claim is None:
        return f"No synthetic claim found for {normalized}."
    return claim


def get_claim_status(claim_id: str) -> dict[str, str]:
    """Return the current synthetic claim status."""
    claim = _claim_or_error(claim_id)
    if isinstance(claim, str):
        return {"claim_id": claim_id.upper(), "error": claim}
    return {
        "claim_id": claim.claim_id,
        "status": claim.status,
        "note": claim.note,
    }


def get_processing_time(claim_id: str) -> dict[str, str | int]:
    """Return the estimated completion date and remaining processing days."""
    claim = _claim_or_error(claim_id)
    if isinstance(claim, str):
        return {"claim_id": claim_id.upper(), "error": claim}
    return {
        "claim_id": claim.claim_id,
        "estimated_completion": claim.estimated_completion,
        "processing_days_remaining": claim.processing_days_remaining,
    }


def get_claim_details(claim_id: str) -> dict[str, object]:
    """Return basic synthetic claim details."""
    claim = _claim_or_error(claim_id)
    if isinstance(claim, str):
        return {"claim_id": claim_id.upper(), "error": claim}
    return {
        "claim_id": claim.claim_id,
        "member_name": claim.member_name,
        "claim_type": claim.claim_type,
        "status": claim.status,
        "received_date": claim.received_date,
        "estimated_completion": claim.estimated_completion,
        "amount": claim.amount,
        "missing_documents": list(claim.missing_documents),
        "note": claim.note,
    }


def list_claim_ids() -> list[str]:
    """Return the available synthetic claim ids."""
    return sorted(CLAIMS)
