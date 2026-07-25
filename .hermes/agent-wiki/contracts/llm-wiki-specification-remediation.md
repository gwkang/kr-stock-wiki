# Contract — LLM Wiki Specification Remediation

## Status

`in-progress` — this contract authorizes documentation and governance remediation only. It does not authorize LLM runtime, provider, collector, workflow, or public-schema implementation.

## Goal

Turn the published LLM Wiki product and technical documents into an implementable, rights-safe, review-enforceable specification before any LLM Wiki code or scheduled publication is built.

## Baseline / rollback

- Branch: `main`
- Baseline / `origin/main`: `b5416423ddb061a1442bd315f3557659dc335a9f`
- Rollback: `b5416423ddb061a1442bd315f3557659dc335a9f`

## Required changes

1. State the approved initial market boundary: KOSPI/KOSDAQ common shares; NXT data is a market-data overlay, not eligibility for NXT-only instruments.
2. Define a deny-by-default, versioned news-source approval record. No candidate becomes an automated LLM-Wiki source without per-route rights approval.
3. Define claim-level provenance, two independent review decisions, and a validator-enforceable publication gate.
4. Define public scheduled-run status, KST cutoff/watermark, late-correction handling, and failure/withheld status without sensitive detail.
5. Define canonical event identity, source linkage, correction/retraction/takedown handling, and public claim citation representation.
6. Define repository-external/private operational storage and short-retention policy; do not create an in-repository raw-source, prompt-trace, or review-record store.
7. Correct target-versus-current labeling and canonical Wiki filename/casing rules.
8. Record the approved decisions and this contract in `.hermes/agent-wiki/`.
9. Complete exact-SHA independent review; no Critical or High finding may remain.

## Must preserve

- `wiki/` remains the public source of truth; `.hermes/agent-wiki/` remains internal operating documentation only.
- Existing KIS primary price-source migration remains `paused-for-harness-bootstrap` and unchanged.
- No news candidate receives an invented license or processing approval.
- No raw external content, credentials, tokens, prompts, agent traces, or private review records enter `wiki/`, Git, or public Action artifacts.
- 07:30 and 20:45 KST remain target slots; the user has not authorized a morning/intraday workflow.

## Non-goals

- Implementing LLM calls, model/provider selection, source collectors, source storage, or Actions changes.
- Changing KIS/KRX/NXT/KIND production behavior.
- Approving a publisher or licensing route without verifiable rights evidence.
- Enabling an automated report.

## Acceptance criteria

```text
revised product spec + revised technical design + revised source policy
+ contract/index/decision records
→ Wiki lint + diff check
→ exact-SHA independent review with Critical = 0 and High = 0
→ commit/push + CI + exact-SHA GitHub Wiki publication
```

## Next action

2차 독립 리뷰 반영 후, 뉴스 publisher/route 운영 정책(H1)에 대한 사용자 최종 승인 고정이 남았습니다. 승인 후 즉시 구현 계약(이행 인프라, provider/retention/Rollout)으로 넘어갑니다.
