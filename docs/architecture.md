# Architecture and module interfaces

## High-level architecture
```text
Requester
   |
   v
Streamlit chat UI (app/streamlit_app.py)
   |  user utterance + session message history
   v
MedicalRecordsAssistant.respond(message)
   |-- normalize / recognize reset
   |-- extract record category and delivery preference
   |-- extract ISO date pair
   |-- validate calendar dates and range
   |-- update RequestState (conversation memory)
   |-- identify first missing required slot
   |       |-- missing -> ask one focused question
   |       `-- complete -> load local sample policy
   `-- render draft summary + checklist
```

## State model
`RequestState` stores a simulated draft reference, record type, start date, end date, delivery preference, status and last prompted field. Required slots are record type, start date, end date and delivery preference. A turn may update one or more recognized fields; all other values are retained. A correction does not create a new draft reference.

## Interfaces
- `MedicalRecordsAssistant.start() -> str`: creates a fresh request state and greeting.
- `MedicalRecordsAssistant.respond(message: str) -> str`: processes one user turn and returns a response.
- `MedicalRecordsAssistant.reset() -> str`: clears conversation state.
- `MedicalRecordsAssistant.get_state() -> dict | None`: exposes state for tests/debugging.
- `RequestState.required_missing() -> list[str]`: returns unfilled required slots in deterministic order.

## Data flow and trust boundaries
All input is handled locally by the Python process. Checklist rules are loaded from a local JSON file. No network call, external model, EHR, identity provider, email service or records provider is called. The UI displays a synthetic-data warning. In production, identity proofing, authorization, consent/authority checks, secure storage, audit logging, provider-specific policy retrieval, encryption, retention controls and human review would be mandatory design work.

## Component rationale
Python provides transparent parsing and validation; Streamlit provides a low-friction conversational UI; `unittest` provides a built-in repeatable test runner; JSON keeps the fictional policy separate from dialogue code. A deterministic baseline is appropriate for Phase I because the required fields and workflow are bounded and correctness is more important than open-ended generation.
