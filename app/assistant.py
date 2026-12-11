"""Deterministic multi-turn dialogue manager for the Medical Records Request Assistant.

Educational prototype only. Uses synthetic data and a fictional sample policy.
Never use this implementation to submit real medical-records requests.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import date
from typing import Optional, Dict, Any
import json
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "data" / "sample_policy.json"

RECORD_TYPES = {
    "lab reports": ["lab report", "lab reports", "laboratory", "test results", "blood test"],
    "clinical notes": ["clinical note", "clinical notes", "doctor notes", "progress notes"],
    "imaging reports": ["imaging", "radiology", "x-ray", "xray", "mri", "ct scan"],
    "discharge summaries": ["discharge summary", "discharge summaries", "discharge"],
    "complete medical record": ["complete record", "complete medical record", "all records", "entire record"],
}
DELIVERY = {
    "patient portal": ["portal", "patient portal", "online", "digital"],
    "encrypted email": ["email", "encrypted email"],
    "paper copy": ["paper", "printed", "mail", "postal"],
    "in-person pickup": ["pickup", "pick up", "collect", "in person"],
}

@dataclass
class RequestState:
    request_id: str
    record_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    delivery_preference: Optional[str] = None
    requester_role: Optional[str] = None
    status: str = "collecting"
    last_prompted_field: Optional[str] = None

    def required_missing(self):
        return [k for k in ("record_type", "start_date", "end_date", "delivery_preference") if not getattr(self, k)]

    def to_dict(self):
        return asdict(self)

class MedicalRecordsAssistant:
    """Rule-based stateful assistant; one instance represents one conversation."""
    def __init__(self, policy_path: Path | str = POLICY_PATH):
        self.policy = json.loads(Path(policy_path).read_text(encoding="utf-8"))
        self.state: Optional[RequestState] = None

    def start(self) -> str:
        self.state = RequestState(request_id="MR-" + uuid.uuid4().hex[:8].upper())
        return ("I can help prepare a draft medical-records request. This is an educational demo "
                "using synthetic data only; do not enter real patient information. "
                "Which record type do you need? Examples: lab reports, clinical notes, imaging reports, "
                "discharge summaries, or a complete medical record.")

    def reset(self) -> str:
        self.state = None
        return "The draft conversation has been reset. Select **Start a new request** to begin again."

    def respond(self, message: str) -> str:
        if not isinstance(message, str) or not message.strip():
            return "Please enter a response so I can continue the draft request."
        if self.state is None:
            self.start()
        msg = message.strip()
        low = msg.lower()

        if low in {"reset", "start over", "new request", "cancel request"}:
            return self.reset()

        # Parse any fields mentioned in the current turn; retain all other state.
        updates = []
        record = self._extract_choice(low, RECORD_TYPES)
        if record:
            self.state.record_type = record
            updates.append("record type")
        delivery = self._extract_choice(low, DELIVERY)
        if delivery:
            self.state.delivery_preference = delivery
            updates.append("delivery preference")

        date_pair = self._extract_dates(msg)
        if date_pair:
            start, end = date_pair
            error = self._validate_dates(start, end)
            if error:
                return error
            self.state.start_date, self.state.end_date = start, end
            updates.append("date range")
        elif re.search(r"\d{4}-\d{2}-\d{2}", msg):
            return "I couldn't validate that date range. Please provide both dates in YYYY-MM-DD format, for example 2025-01-01 to 2025-03-31."

        if updates:
            prefix = "Updated " + ", ".join(updates) + ". "
        else:
            prefix = ""

        missing = self.state.required_missing()
        if missing:
            field = missing[0]
            self.state.last_prompted_field = field
            prompts = {
                "record_type": "Which record type do you need? (lab reports, clinical notes, imaging reports, discharge summaries, complete medical record)",
                "start_date": "What is the start date? Use YYYY-MM-DD.",
                "end_date": "What is the end date? Use YYYY-MM-DD.",
                "delivery_preference": "What is your delivery preference? Choose patient portal, encrypted email, paper copy, or in-person pickup.",
            }
            if not updates and self.state.last_prompted_field:
                return "I did not recognize that as one of the required details. " + prompts[field]
            return prefix + prompts[field]

        self.state.status = "ready_for_review"
        return prefix + self._build_summary()

    @staticmethod
    def _extract_choice(text: str, mapping: Dict[str, list]) -> Optional[str]:
        # Prefer longest synonym to avoid matching a short term inside a longer one.
        candidates = []
        for canonical, synonyms in mapping.items():
            for synonym in synonyms:
                if synonym in text:
                    candidates.append((len(synonym), canonical))
        return max(candidates)[1] if candidates else None

    @staticmethod
    def _extract_dates(text: str):
        dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)
        return (dates[0], dates[1]) if len(dates) >= 2 else None

    @staticmethod
    def _validate_dates(start: str, end: str) -> Optional[str]:
        try:
            s, e = date.fromisoformat(start), date.fromisoformat(end)
        except ValueError:
            return "That date is not a valid calendar date. Please use YYYY-MM-DD and try again."
        if s > e:
            return "The start date must be on or before the end date. Please correct the date range."
        if e > date.today():
            return "The end date cannot be in the future for this demo. Please enter a date on or before today."
        return None

    def _build_summary(self) -> str:
        checklist = self.policy.get("checklist_by_record_type", {}).get(
            self.state.record_type, self.policy.get("default_checklist", [])
        )
        lines = [
            "**Draft request ready for review**",
            f"- Simulated draft reference: `{self.state.request_id}`",
            f"- Records requested: {self.state.record_type}",
            f"- Date range: {self.state.start_date} to {self.state.end_date}",
            f"- Delivery preference: {self.state.delivery_preference}",
            "",
            "**Sample-policy preparation checklist**",
        ]
        lines.extend([f"- [ ] {item}" for item in checklist])
        lines += [
            "",
            "**Important:** This is a draft only. It has not been submitted, verified, or sent to a provider. "
            "The checklist is fictional and must be replaced with the provider's approved requirements."
        ]
        return "\n".join(lines)

    def get_state(self) -> Optional[Dict[str, Any]]:
        return self.state.to_dict() if self.state else None
