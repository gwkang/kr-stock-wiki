# Run — 2026-07-25 DART claim-ledger tracer extension

- **Timestamp:** 2026-07-25T14:14:03+09:00
- **Contract:** `contracts/llm-wiki-dart-tracer-bullet.md`
- **Baseline:** `6e15c16`
- **Prior SHA:** `6e15c16`

## Observed state

- Extended `src/kr_stock_wiki/llm_wiki.py` with `ClaimRecord` and `ClaimLedger`.
- `ClaimRecord` supports `to_dict`/`from_dict` JSON-serializable payloads (no raw body fields).
- `ClaimLedger` added as frozen append-style container with constructor validation and `to_jsonl`/`from_jsonl` round-trip.
- Extended `tests/test_llm_wiki.py` with replay and bad-binding rejection tests.

## Commands and observed results

- `uv run pytest tests/test_llm_wiki.py -q`
  - Pass
- `uv run pytest -q`
  - Pass
- `uv run kr-stock-wiki lint --wiki wiki && git diff --check`
  - Pass

## Decision

- DART tracer bullet now includes a minimal, integrity-checked claim ledger representation suitable for persistence.
- `SourceManifestEntry` remains raw-free; policy/source binding is enforced at both candidate and ledger construction.
