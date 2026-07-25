# Run — 2026-07-25 DART tracer bullet checkpoint

- **Timestamp:** 2026-07-25T13:45:40+09:00
- **Contract:** `contracts/llm-wiki-dart-tracer-bullet.md`
- **Baseline:** `90d4e6dbb24d6b7bd04297731b2cc5fe68fdd800`

## Observed state

- Added `src/kr_stock_wiki/llm_wiki.py` with `PolicySnapshot`, `SourceManifestEntry`, and `ClaimCandidate`.
- Added `tests/test_llm_wiki.py` tracer-bullet and rejection-path tests.
- Contract in `contracts/llm-wiki-dart-tracer-bullet.md` is active.
- `.hermes/plans/` remains untracked and intentionally excluded from commits.

## Commands and observed results

- `uv run pytest tests/test_llm_wiki.py -q`
  - Pass (`.....`)
- `uv run pytest -q`
  - Pass
- `uv run kr-stock-wiki lint --wiki wiki`
  - Pass (no wiki errors)
- `git diff --check`
  - Pass after test file cleanup
- `git commit -m 'test: harden DART tracer bullet policy enforcement'`
  - Created `9c8304ff8b4d5d00e372cf33094356e770192bbf`

## Decision

- tracer bullet passes focused and full test gates at implementation scope.
- This implementation is still `local-only`; not yet reviewed, not pushed.

## Next state

- Trigger exact-SHA review for `9c8304ff8b4d5d00e372cf33094356e770192bbf` before any push or workflow integration.
