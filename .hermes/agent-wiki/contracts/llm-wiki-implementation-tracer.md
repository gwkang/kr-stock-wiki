# Contract — LLM Wiki Implementation Tracer (Blocked)

## Status

`blocked-by-h1-approval` — documentation phase is complete for remediation scope; implementation entry contract is prepared but execution awaits 권한 근거 제출.

## Goal

When publisher/route approvals are provided, implement the first production tracer-bullet path for LLM Wiki:

- publisher-approved news source representation 수집
- claim-level immutable ledger 저장/재생
- evidence-audit + counter review의 claim 게이트 결합
- target slot public run status 갱신

## Baseline / rollback

- Branch: `main`
- Baseline / `origin/main`: `b5416423ddb061a1442bd315f3557659dc335a9f`
- Work currently tracked under `fix/kis-pre-market-live`.

## Required changes

1. Source manifest 및 policy snapshot 바인딩을 실제 수집/분석 엔트리에 연결한다.
2. `ClaimLedger` 바인딩 규칙(approval snapshot, source revision, review binding)을 검증하는 최소 tracer path를 구현한다.
3. 이중 리뷰 레코드(`evidence`/`counter`)가 동일 `claim_revision_id`에서 상호 독립 실행 기록을 가지는 것을 강제한다.
4. `Runs/<slot-id>/attempt-<n>` public status에서 `published|withheld|failed|no-material-update`를 정확히 기록한다.
5. `uv run pytest -q` + `uv run kr-stock-wiki lint --wiki wiki` + `git diff --check`를 통과한다.
6. 구현 SHA를 정확 SHA 리뷰하고, 사용자 승인 증빙 수령 후에만 deploy 단계로 넘긴다.

## Must preserve

- `.hermes/agent-wiki/`와 `wiki/`의 분리 원칙
- 기존 KIS/KRX/NXT/KIND 생산 경로와 07:30/20:45 슬롯 정책
- H1 미승인 상태에서의 deny-by-default 및 raw/source payload 비보관 규칙

## Non-goals

- 기존 KIS 가격 마이그레이션의 재작업
- KRX 정합성/일정 계산 전면 재설계
- 승인되지 않은 news collector/route의 무조건적 통합
- 장중 리포트 활성화

## Acceptance criteria

```text
publisher route approvals + policy snapshot(s) + manifest binding
→ claim-level claim ledger replay path (append-only + from_jsonl/ to_jsonl)
→ review gate invariant check
→ public run status output
→ full tests + lint + diff check
→ exact-SHA independent review
```

## Current next action

`approved` publisher/route와 근거 URL/권한 상태가 제출되는 즉시, 이 계약을 `in-progress`로 전환해 1차 tracer bullet 구현으로 넘어간다.
