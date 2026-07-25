# LLM Wiki DART tracer bullet contract

Status: active
Date: 2026-07-25
Goal: Official DART evidence can traverse a policy-bound, raw-content-free source manifest and produce a claim candidate suitable for later LLM review.
Baseline / rollback SHA: 90d4e6dbb24d6b7bd04297731b2cc5fe68fdd800

## Required changes

- Add a small domain module for immutable policy snapshots, source manifest entries, and claim candidates.
- Admit official DART evidence only when an approved DART policy snapshot is supplied.
- Preserve source ID, source revision ID, event ID, retrieval time, fingerprint, and exact policy snapshot binding without storing raw payload/text.
- Reject unapproved sources or mismatched policy/source bindings.
- Persist source+claim ties into an append-only, verifiable `ClaimLedger` payload for replay/review tracing.
- Prove one realistic path with the existing DART fixture/collector shape through focused tests.

## Must preserve

- Existing deterministic harness, collectors, KIS/KRX/NXT/KIND behavior, schedules, and public Wiki output.
- Deny-by-default rule for all news publisher/routes.
- No raw source bodies, prompt traces, review payloads, credentials, or LLM calls in Git artifacts.

## Non-goals

- LLM provider/model selection or invocation.
- News route approval or ingestion.
- Scheduled workflow activation/change.
- Claim review orchestration, private storage integration, or public page publication.

## Acceptance criteria

1. A test first fails for a DART evidence record with an approved immutable policy snapshot, then passes after implementation.
2. The manifest/claim objects contain source-to-policy binding and no raw payload field.
3. An unapproved or wrong-source policy is rejected.
4. Focused tests, the project full test suite, Wiki lint, and diff check pass.
5. A stable commit is independently reviewed at its exact SHA before push.

Current next action: tracer pass is complete and approved; await user direction for next tracer bullet or closeout.
