# Run — 2026-07-25 DART claim-ledger E2E smoke

- **Timestamp:** 2026-07-25T14:33:04+09:00
- **Contract:** `contracts/llm-wiki-dart-tracer-bullet.md`
- **Prior SHA:** `213cb28`

## Observed state

- Added a focused E2E-style tracer smoke in `tests/test_llm_wiki.py`:
  - `test_e2e_replay_smoke_from_collector_shape`
  - Builds collector-shaped DART JSON payload via `DartClient` transport stub
  - Builds policy-bound manifests + claims, writes/reads `ClaimLedger` via append-only JSONL
  - Asserts replayed claims and source revision set match collector output

## Commands and observed results

- `uv run pytest tests/test_llm_wiki.py::test_e2e_replay_smoke_from_collector_shape -q`
  - Pass
- `uv run pytest tests/test_llm_wiki.py::test_claim_ledger_append_only_jsonl_sink_smoke -q`
  - Pass
- `uv run pytest tests/test_llm_wiki.py::test_claim_ledger_replay_rejects_invalid_binding_entry -q`
  - Pass
- `uv run pytest tests/test_llm_wiki.py -q`
  - Pass
- `uv run pytest -q`
  - Pass
- `uv run kr-stock-wiki lint --wiki wiki && git diff --check`
  - Pass

## Decision

- Tracer pass now has an additional realistic collector-shape replay smoke covering write/append/reload behavior end-to-end for multiple DART evidence records.
- No behavior changes to production runtime surfaces were made in this run; test-only guardrails were strengthened.