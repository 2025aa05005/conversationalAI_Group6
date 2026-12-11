# Evaluation protocol

## Task-oriented metrics
- **Slot completion accuracy:** correctly populated required slots / required slots across test runs.
- **Clarification accuracy:** cases where the assistant asks for a missing required slot / test cases with a missing slot.
- **Validation accuracy:** invalid or reversed date ranges correctly rejected / invalid date-range cases.
- **Correction preservation:** correction turns that update only the intended field while preserving other completed fields / correction turns.
- **Task completion rate:** test sessions producing a complete draft when all valid required inputs are supplied / valid complete sessions.

These metrics are more meaningful for a bounded form-filling task than BLEU or generic text similarity. Report numerator, denominator, test-set version and execution date. Do not invent performance numbers.

## Reproducibility record
Record Python version, OS/runtime (including BITS Prayogshala image), Streamlit version, repository commit and tag, test command, number of tests, output, test inputs, and date of execution. This Phase I baseline has no LLM, model identifier, quantization, inference framework or batch size; mark those as not applicable rather than inventing them.

## Manual scenario matrix
1. Complete request (lab reports + valid date range + portal).
2. Missing record category (dates first); assistant asks for category.
3. Missing delivery preference; assistant asks for preference.
4. Record-category correction; dates, delivery and reference retained.
5. Invalid calendar date (2024-02-30); rejected.
6. Reversed range; rejected.
7. Future end date; rejected.
8. Unrecognized text; no slot silently filled.
9. Reset; state cleared.
10. Empty input; safe clarification.

For each manual run capture a genuine screenshot and record expected output, actual output, pass/fail, environment and tester. Do not label an unexecuted case as passed.
