---
title: LLM Wiki 기술 설계 문서
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://github.com/gwkang/kr-stock-wiki, https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f]
as_of: 2026-07-25T12:26:11+09:00
confidence: high
---
# LLM Wiki 기술 설계 문서

> **목표 설계 — 아직 구현되지 않음.** 이 문서는 LLM Wiki subsystem의 구현 계약이다. 현재의 결정론적 `ResearchHarness`, `config/watchlist.json`, KIS/KRX/NXT/KIND workflow는 별도 기준선이며 이 문서가 즉시 바꾸지 않는다.

## 1. 현재 기준선과 목표 경계

| 구분 | 현재 | 목표 LLM Wiki |
|---|---|---|
| 분석 | 규칙 기반 후보·고정 템플릿 | 실제 source를 읽는 역할별 LLM 분석 |
| 대상 | 기존 watchlist 경로 | KOSPI/KOSDAQ 보통주 전체; NXT는 data overlay |
| 뉴스 | 연합뉴스 RSS collector 존재, LLM-Wiki 승인 source 아님 | publisher/route rights record가 `approved`인 source만 |
| 공개 | `wiki/` source commit → exact-SHA GitHub Wiki sync | claim ledger·이중 review·run status를 거친 같은 publish 경로 |
| private state | `.hermes/agent-wiki/`는 운영 문서 | raw source/trace/review record는 repository 밖 access-controlled storage |

현재 stack은 Python 3.12+, `uv`, `hatchling`, `kr-stock-wiki` CLI, pytest/coverage/Wiki lint/actionlint과 07:30·20:45 KST workflow다. 기존 KIS migration은 이 subsystem과 별도이며 계속 `paused-for-harness-bootstrap` 상태다.

## 2. 목표 아키텍처

```text
공식·publisher-approved source
→ access/rights validator
→ immutable source manifest
→ event reconciliation
→ LLM analysis roles
→ claim ledger
→ evidence audit + counter review
→ staged Wiki diff
→ provenance/schema/link/safe-output validator
→ git commit
→ exact-SHA GitHub Wiki publish
→ public run status
```

### 신뢰 경계

| 계층 | 허용 | 금지 |
|---|---|---|
| source adapter | 승인 route의 metadata/허용 representation 수집·검증 | 접근 제한 우회, 원문 변조 |
| manifest | ID·URL·시각·rights·fingerprint·lineage 보존 | LLM이 source 사실을 생성 |
| LLM role | 승인 representation에 대한 해석·질문·claim 제안 | source보다 강한 사실, URL/시각 발명 |
| reviewer | 같은 권한의 representation으로 claim entailment·독립성 검증 | 직접 Wiki 편집 |
| editor | 승인 claim revision으로 staged diff 작성 | 새 사실·새 source 추가 |
| publisher | 검증된 Wiki·Run status만 공개 | raw source, credential, prompt/trace/review record 공개 |

## 3. private operational storage

- repository, GitHub Wiki, public artifact에는 raw source, license-derived text, prompt trace, agent output, review record를 저장하지 않는다.
- minimal run metadata만 **repository-external, access-controlled storage**에 단기 보관한다. 구현 계약에서 retention 값을 명시하며 기본 제안은 7일이다.
- private record는 `run_id`, status transition, source IDs/fingerprints, model/prompt configuration digest, review IDs, publication SHA만 보관한다. 허용되지 않은 raw source body는 보관하지 않는다.
- `.hermes/agent-wiki/`는 계약·결정·실행 요약용이다. raw source, prompt, trace, review payload 저장소가 아니다.

## 4. versioned source rights policy

`PublisherRoutePolicy`는 allowlist의 최소 단위다. 각 승인 상태는 immutable `policy_snapshot_id`로 freeze되며, display용 `policy_version`만으로 권한을 비교하지 않는다.

```yaml
PolicySnapshot:
  policy_snapshot_id: sha256 canonical policy record
  policy_version: YYYY-MM-DD.N
  publisher_id: stable-id
  route_id: official-rss-or-api-id
  official_domains: [example.com]
  content_classes: [markets]
  status: pending_review | approved | suspended | retired
  effective_at: ISO-8601 | null
  review_at: ISO-8601 | null
  approver: string | null
  rights_evidence_url: HTTPS URL | null
  permissions:
    retrieval: deny | approve
    metadata_retention: deny | approve
    fingerprint: deny | approve
    third_party_llm_transfer: deny | approve
    internal_analysis: deny | approve
    public_independent_summary: deny | approve
    quotation: deny | approve
  retention_days: integer | null
```

Validator rules:

- policy snapshots are append-only. `status=approved` and every required permission in the exact `policy_snapshot_id` are required for `analysis_evidence`.
- `lead_only` is source discovery metadata only; it cannot enter LLM text input or public fact claims.
- expiry/suspension creates a new snapshot; it does not mutate earlier snapshots. New analysis uses the new snapshot and can become `withheld`.
- every SourceRecord, ClaimRevision, ClaimReview, and RunRecord stores exact source-to-policy snapshot bindings; validator compares bindings, not display version strings.

## 5. canonical source·event·claim contracts

### 5.1 SourceRecord

```yaml
SourceRecord:
  source_id: stable publisher/article-or-filing ID
  source_revision_id: stable revision ID
  publisher_id: approved publisher
  route_id: approved route
  source_type: dart | approved_news | kis | nxt | kind | krx
  canonical_url: HTTPS URL
  published_at: timezone-aware | date-only
  updated_at: timezone-aware | null
  retrieved_at: timezone-aware
  access_class: structured_official_data | approved_representation
  policy_snapshot_id: exact immutable policy snapshot ID
  content_fingerprint: permitted-representation hash
  lineage: original | syndicated | correction | withdrawal | mirror
  canonical_event_id: event:<stable-id>
```

### 5.2 Event identity and reconciliation

- DART origin is `dart:<receipt-number>` and creates/anchors `event:<stable-id>`.
- news origin is `news:<publisher-id>:<article-id>` and links to an existing/new `event:<stable-id>`.
- reconciliation persists `event_link_id`, confidence, rationale, owner, time, and source lineage.
- merge/split never deletes previous identity. It creates a relation (`merged_into`, `split_from`, `corrects`, `withdraws`) and triggers affected-claim reverse lookup.

### 5.3 Claim and immutable ledger

```yaml
ClaimRevision:
  claim_id: stable logical claim ID
  revision_id: immutable claim revision ID
  analysis_id: immutable analysis ID
  run_id: stable run ID
  statement: one typed fact | interpretation | calculation | inference
  source_revision_ids: non-empty list
  source_policy_bindings: exact list of {source_revision_id, policy_snapshot_id}
  source_fingerprints: exact reviewed list
  event_ids: non-empty list
  lineage_independence: independent | same_event | single_source | unknown
  status: proposed | verified | contested | superseded | retracted | held
  valid_as_of: timezone-aware | null
  limitations: list
  created_at: timezone-aware
```

The durable claim ledger and reverse index are private minimal metadata stores:

```text
source_revision_id → claim_id/revision_id → wiki paths
canonical_event_id → source IDs + claim revisions + wiki paths
claim revision → reviews + publication status + replacement revision
```

No raw source body is required in the ledger. Public pages show stable `Sources/<source-id>` links, source time, claim ID/revision, and current status.

## 6. analysis and review contracts

```yaml
AgentAnalysis:
  analysis_id: immutable ID
  analysis_revision_id: immutable ID
  run_id: stable run ID
  role: director | disclosure | news_theme | market_reaction | company | risk
  input_source_revision_ids: bounded list
  input_fingerprints: bounded list
  claim_revision_ids: list
  model_config_digest: non-secret digest
  prompt_version: stable version
  created_at: timezone-aware

ReviewerExecution:
  reviewer_execution_id: immutable ID issued by trusted orchestrator
  reviewer_agent_id: stable registered agent identity
  reviewer_role: evidence_auditor | counter_reviewer
  parent_execution_id: null | immutable ID
  lineage_root_execution_id: immutable ID
  model_config_digest: non-secret digest
  prompt_version: stable version
  execution_status: issued | completed | invalidated
  completed_at: null | timezone-aware
  attestation_signature: trusted orchestrator signature over immutable execution record
  issued_at: timezone-aware

ClaimReview:
  review_id: immutable ID issued by trusted orchestrator
  review_sequence: monotonic integer per claim_revision_id + review_type
  review_status: active | superseded | invalidated
  superseded_by_review_id: null | immutable review ID
  review_type: evidence | counter
  claim_id: stable ID
  claim_revision_id: exact immutable revision
  reviewer_execution_id: exact ReviewerExecution ID
  reviewer_agent_id: copied from ReviewerExecution
  reviewer_role: copied from ReviewerExecution
  reviewer_model_config_digest: copied from ReviewerExecution
  reviewer_prompt_version: copied from ReviewerExecution
  source_policy_bindings: exact list of {source_revision_id, policy_snapshot_id}
  reviewed_source_revision_ids: exact list
  reviewed_fingerprints: exact list
  verdict: approve | revise | reject | contested | hold
  rationale: bounded record
  reviewed_at: timezone-aware
```

### reviewer independence

- `ReviewerExecution` and `ClaimReview` IDs are minted and signed by the trusted orchestrator; callers cannot self-assign them. A review is usable only when its execution has a valid attestation signature, `execution_status=completed`, and non-null `completed_at`.
- evidence and counter reviews must resolve to distinct trusted executions, distinct registered agent identities, and unrelated execution ancestry (neither `parent_execution_id` may be an ancestor of the other).
- each reviewer receives the authorized source representation or permitted immutable excerpt necessary to test the claim; metadata alone is insufficient.
- `lineage_independence` is checked by the auditor. A single-source counterargument is labeled as such and never presented as independent corroboration.
- a **current review** is exactly one `review_status=active` review for the exact claim revision, source-policy bindings, and fingerprints. Its `review_sequence` is highest among active candidates; validators reject zero or multiple active records. Policy/source/claim changes explicitly set previous reviews to `invalidated` or `superseded`.

### publication invariant

A `WikiChange` is valid only when every referenced `claim_revision_id` has:

1. one current evidence `approve`; and
2. one current counter `approve` or `contested`; and
3. evidence/counter reviews resolving to distinct trusted, completed, non-invalidated, attested executions, distinct agent identities, and unrelated execution ancestry; and
4. exact matching source fingerprints and source-policy bindings; and
5. no later correction, rights hold, retraction, or superseding revision.

`revise`, `reject`, and `hold` block publication. Any change creates a new immutable claim revision and repeats both reviews.

## 7. Wiki contract

Canonical paths are case-sensitive. The existing `wiki/log.md` is the only append-only change-log path; **do not introduce `Log.md`**. `Index.md` is not created until an explicit schema migration updates inbound links.

Source namespace is exactly `Sources/` (capital `S`, remaining lowercase). `source_id` is lowercase ASCII matching `[a-z0-9][a-z0-9:._-]{0,127}` and the only valid public path is `Sources/<source_id>.md`; `Source/`, `sources/`, `SOURCES/`, uppercase IDs, path separators, percent-encoding, and normalization collisions are rejected.

All target LLM pages require frontmatter:

```yaml
---
title: string
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: market | theme | event | stock | source | run | policy
tags: [string]
sources: [canonical HTTPS URL]
as_of: ISO-8601 timezone-aware
claim_status: verified | contested | superseded | retracted | held
policy_version: YYYY-MM-DD.N
---
```

Required public claim representation:

```markdown
- `C-<claim-id>@<revision>` — status: `verified`
  - evidence: `Sources/<source-id>` · published: `ISO-8601`
  - review: evidence `approved`, counter `approved|contested`
```

`Sources/<source-id>` displays only publisher, route, canonical URL, article/filing ID, timestamps, lineage, current rights/access status, and affected public claim links. It never copies raw source text.

## 8. scheduled run and public status

A run record begins **before collection**, moves through immutable transitions, and is finalized on every success/failure path.

```yaml
RunRecord:
  run_id: immutable UUID
  slot_id: YYYY-MM-DD-pre-market | YYYY-MM-DD-post-market
  attempt_id: <slot_id>:attempt-<n>
  attempt_number: positive integer
  retry_of_attempt_id: null | earlier attempt ID
  scheduled_at: timezone-aware
  started_at: timezone-aware
  source_cutoff_at: immutable timezone-aware
  source_policy_bindings: exact sorted list of {source_revision_id, policy_snapshot_id}
  manifest_id: immutable ID | null
  manifest_finalized_at: timezone-aware | null
  state: created | collecting | manifest_finalized | analyzing | reviewing | staged | validating | committing | publishing | terminal
  terminal_status: null | published | no-material-update | withheld | failed
  terminal_at: null | timezone-aware
  transition_timestamps: ordered list of {sequence, state, at}
  coverage_watermark: expected/received source classes + latest permitted source times
  reason_category: null | source_access | rights | review | validation | commit | wiki_publish
  source_commit_sha: null | exact Git SHA
  wiki_publication_sha: null | exact Git SHA
```

```text
created → collecting → manifest_finalized → analyzing → reviewing
→ staged → validating → committing → publishing → terminal
```

### cutoff and attempts

- `slot_id` is KST date plus `pre-market` or `post-market`. The immutable cutoff is that date `07:20:00+09:00` for pre-market and `20:35:00+09:00` for post-market.
- `effective_at` is `updated_at`, otherwise `published_at`, otherwise structured collector source-as-of. A revision is eligible only when both `effective_at` and `retrieved_at` are at or before the immutable cutoff.
- the cutoff and exact `source_policy_bindings` are recorded when `RunRecord` is created, before collection. Manifest finalisation must bind the same source revisions/policy snapshots; it cannot move either. A retry cannot add a revision first retrieved after cutoff.
- `Runs/<slot-id>/attempt-<n>` is the immutable public attempt page. `Runs/<slot-id>` is a slot summary that links every attempt and identifies the latest terminal attempt.
- transitions follow the listed state order, start with `created`, and use strictly increasing `sequence` and timestamps. Only `state=terminal` may set non-null `terminal_status`/`terminal_at`; terminal attempts are immutable.
- `attempt_id` is unique. `attempt_number=1` requires null `retry_of_attempt_id`; `attempt_number>1` must reference an immediately preceding **terminal** attempt for the same `slot_id`, same cutoff, and same source-policy bindings. At most one non-terminal attempt exists per `slot_id`; only the selected current attempt may commit/publish.

### public outcome

- `coverage_watermark` names expected source classes, received classes, and latest permitted source times without exposing credentials or raw content.
- late/corrected evidence becomes a new source/claim revision in the next eligible slot; correction links and affected pages are updated through the reverse index.
- `failed`/`withheld` disclose only non-sensitive `reason_category` and source/publication SHA where available.
- a failed attempt never overwrites the last validated analysis.

## 9. correction and takedown

| event | action |
|---|---|
| factual correction | create source revision → supersede/contest affected claim revision → re-review → update public pages |
| withdrawal/retraction | mark source/claim `retracted`, add public status, update affected pages |
| rights/takedown | immediate publication hold; remove/retain public summary, source metadata, private metadata according to policy; record handler/time/category; do not expose request details |

The implementation contract must define responsible operator, emergency hold path, review SLA, and retention/deletion actions before enabling news sources.

## 10. validation and tests

Unit/integration tests must cover:

- deny-by-default route and permission matrix
- source-policy expiry/suspension and run `withheld`
- claim revision cannot publish without both matching review records
- reviewer source fingerprint mismatch, stale review, partial revision, and same-event duplicate rejection
- event merge/split/correction/withdrawal reverse-index propagation
- `Sources/<source-id>` namespace/path/ID normalization and claim citation completeness; reject every alternate spelling/case
- KST cutoff, late arrival, and public run status for every terminal outcome
- path traversal, symlink, canonical casing, raw-content/credential/trace leak scan
- rights takedown hold/removal behavior

End-to-end gates:

1. fixture DART event → manifest → roles → two reviews → ledger → Event/Stock/Market/Run pages → lint
2. source correction and rights-takedown fixtures → reverse-index update/hold
3. actual permitted source tracer bullet → private minimal metadata only → source Wiki commit → exact GitHub Wiki SHA
4. failure at every stage → public `Runs/<slot-id>` plus last validated research unchanged

## 11. migration sequence

1. Finish the documentation/governance remediation contract and exact-SHA review.
2. Create a separate implementation contract with provider, retention, rollback, and acceptance choices.
3. Normalize existing KIS pre/post-market operational path independently.
4. Implement source policy, manifest, ledger, validator, event reconciliation, and run status without LLM provider calls.
5. Prove one DART tracer bullet with fixture data.
6. Add actual LLM roles, evidence audit, and counter review.
7. Add an individually rights-approved news route.
8. Transition 07:30/20:45 only after real source smoke, review, CI, source Wiki commit, and exact GitHub Wiki publication.

## 12. remaining implementation decisions

The following are intentionally not selected by this document:

- concrete LLM provider/model, location of processing, budget, concurrency, retry policy
- exact repository-external storage provider and final short retention value
- individual publisher/route/content-class rights approvals
- depth/budget rule after broad event triage
- emergency takedown operator and SLA

Related documents: [[Home]], [[LLM-Wiki-Product-Spec]], [[News-Source-Candidates]], [[LLM-Wiki-Document-Review]], [[LLM-Wiki-Plan]], [[Methodology]], [[SCHEMA]], [[log]].
