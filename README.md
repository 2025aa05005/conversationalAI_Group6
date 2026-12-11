# Medical Records Request Assistant (MRRA) — Group 6

**Course:** S1-26_AIMLCZG521 — Conversational AI  
**Assessment:** Assignment 1, Phase I — Core Implementation  
**Members:** Deepak (2025AA05290), Goutam T. (2025AB05095), Ishneet Singh Bhatia (2024AA05787), Praveen Yadav (2025AA05005)

> **Safety notice:** Educational prototype only. Uses synthetic examples and a fictional sample policy. Do not enter real patient information. It does not authenticate users, contact a provider, access an EHR, submit a request, or transmit records.

## What it does
- Collects record category, start date, end date and delivery preference over multiple turns.
- Asks for the next missing required field instead of guessing.
- Validates ISO dates, impossible dates, reversed ranges and future end dates.
- Allows corrections while preserving unrelated fields and the draft reference.
- Generates a draft summary and illustrative checklist from `data/sample_policy.json`.

## Repository layout
```
app/assistant.py          Dialogue state, extraction, validation and draft generation
app/streamlit_app.py      Streamlit chat interface
data/sample_policy.json   Fictional checklist rules
tests/test_assistant.py   Automated unit and edge-case tests
docs/                     Architecture and evaluation notes
requirements.txt          Runtime dependency
.env.example              Empty configuration template
```

## Run locally
Python 3.10+ is recommended.
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app/streamlit_app.py
```
Open the local URL printed by Streamlit (normally `http://localhost:8501`).

## Example conversation
1. User: `lab reports`
2. Assistant asks for start date.
3. User: `2024-01-01 to 2024-02-15`
4. Assistant asks for delivery preference.
5. User: `patient portal`
6. Assistant returns a draft summary and checklist.
7. User: `change to imaging reports` — record category changes; date range and delivery choice are retained.

## Test suite
Run `python -m unittest discover -s tests -v`. The suite includes happy-path, missing-slot, correction, invalid calendar date, reversed range, future date, reset, empty input and unrecognized-input tests. Only report actual outcomes from your own execution environment.

## Design decisions
Phase I uses a deterministic Python dialogue manager rather than a hosted LLM. This makes state transitions, validation and checklist behavior inspectable and reproducible, and avoids transmitting input to a third-party model. Streamlit session state holds chat history in the UI; the assistant object holds one conversation's request state in memory. Neither is durable or suitable for production.

## Git and submission workflow
The ZIP contains a Git-initialized repository. After extracting:
```bash
git status
git log --oneline
git tag assignment-1
git remote add origin https://github.com/<your-org-or-user>/<repository>.git
git push -u origin main
git push origin assignment-1
```
Replace the remote placeholder with the group's approved repository URL. Do not overwrite an existing remote or tag without checking first. Keep actual member commits and review history; do not fabricate authorship.

## Before submission
- Execute the tests and Streamlit app in BITS Prayogshala; capture genuine screenshots.
- Verify all seven or more manual test cases and record actual outputs.
- Add genuine commit/PR links, member ownership, and video timestamps to the report.
- Record the 12–20 minute Microsoft Stream demonstration and verify faculty access.
- Check that the report, Git history and video agree.
- Replace the fictional checklist with an approved policy only if authorized; otherwise retain the explicit educational disclaimer.
