from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    claim_id: str
    member_name: str
    claim_type: str
    status: str
    received_date: str
    estimated_completion: str
    processing_days_remaining: int
    amount: str
    missing_documents: tuple[str, ...]
    note: str


CLAIMS: dict[str, Claim] = {
    "CLM-001": Claim("CLM-001", "Aarav Mehta", "Medical", "In review", "2026-06-18", "2026-07-08", 6, "$1,240.00", (), "Clinical review is underway."),
    "CLM-002": Claim("CLM-002", "Maya Chen", "Dental", "Approved", "2026-06-10", "2026-07-02", 0, "$420.50", (), "Payment is queued for release."),
    "CLM-003": Claim("CLM-003", "Noah Patel", "Vision", "Pending documents", "2026-06-22", "2026-07-15", 13, "$310.00", ("itemized invoice", "provider signature"), "Waiting on documents from the member."),
    "CLM-004": Claim("CLM-004", "Sophia Rivera", "Pharmacy", "Denied", "2026-06-04", "2026-06-28", 0, "$88.75", (), "Medication requires prior authorization."),
    "CLM-005": Claim("CLM-005", "Ethan Brooks", "Medical", "In review", "2026-06-25", "2026-07-12", 10, "$2,780.00", (), "Coordination of benefits check is in progress."),
    "CLM-006": Claim("CLM-006", "Isha Nair", "Behavioral Health", "Pending documents", "2026-06-28", "2026-07-18", 16, "$960.00", ("treatment notes",), "Provider documentation is incomplete."),
    "CLM-007": Claim("CLM-007", "Liam Johnson", "Medical", "Approved", "2026-06-01", "2026-06-27", 0, "$1,110.20", (), "Explanation of benefits is ready."),
    "CLM-008": Claim("CLM-008", "Olivia Smith", "Dental", "In review", "2026-06-29", "2026-07-17", 15, "$735.00", (), "Claim is assigned to an examiner."),
    "CLM-009": Claim("CLM-009", "Rohan Gupta", "Pharmacy", "Paid", "2026-05-30", "2026-06-20", 0, "$54.25", (), "Payment was issued to the pharmacy."),
    "CLM-010": Claim("CLM-010", "Emma Wilson", "Vision", "In review", "2026-06-21", "2026-07-10", 8, "$265.00", (), "Eligibility validation is complete."),
    "CLM-011": Claim("CLM-011", "Kabir Sharma", "Medical", "Pending documents", "2026-06-26", "2026-07-20", 18, "$3,420.00", ("accident questionnaire", "medical records"), "Accident-related claim requires extra documentation."),
    "CLM-012": Claim("CLM-012", "Ava Thompson", "Behavioral Health", "Approved", "2026-06-12", "2026-07-03", 1, "$875.00", (), "Final payment validation is pending."),
    "CLM-013": Claim("CLM-013", "Nikhil Rao", "Medical", "Denied", "2026-06-08", "2026-07-01", 0, "$1,640.00", (), "Service is outside plan coverage."),
    "CLM-014": Claim("CLM-014", "Mia Garcia", "Dental", "Paid", "2026-06-03", "2026-06-24", 0, "$590.00", (), "Payment completed."),
    "CLM-015": Claim("CLM-015", "Lucas Brown", "Pharmacy", "In review", "2026-07-01", "2026-07-16", 14, "$128.40", (), "Price exception review is underway."),
}
