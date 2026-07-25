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

2차 독립 리뷰 반영 후 `News-Source-Candidates` 기준 H1은 `approved`가 0개인 임시 잠금 상태입니다(모든 publisher/route는 deny-by-default). 사용자 권한 근거 URL이 제출되어 개별 route 승인 시 즉시 구현 계약(이행 인프라, provider/retention/Rollout)으로 넘어갑니다.
