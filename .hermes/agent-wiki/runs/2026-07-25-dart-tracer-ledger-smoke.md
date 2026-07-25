# Run — 2026-07-25 DART claim-ledger sink smoke

- **Timestamp:** 2026-07-25T14:30:13+09:00
- **Contract:** `contracts/llm-wiki-dart-tracer-bullet.md`
- **Baseline:** `6b3a165`
- **Prior SHA:** `6b3a165`

## Observed state

- Added durable append sink methods to `ClaimLedger`:
  - `append_to_jsonl_file(path)` with parent-dir creation + fsync persistence.
  - `from_jsonl_file(path)` for replay/recovery.
- Added tracer smoke tests for append-only write, replay from file, and bad-binding rejection.
- Kept `ClaimRecord`/`SourceManifestEntry` raw-free and binding-enforced.

## Commands and observed results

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

- Claim-ledger persistence replay path is now exercised end-to-end in this step (serialize/append/replay + binding rejection).
- Next step remains user-directed (no additional tracer path changes committed in this run).