---
title: LLM Wiki 기획·기술문서 독립 리뷰
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://github.com/gwkang/kr-stock-wiki/commit/8ab8b26]
as_of: 2026-07-25T15:29:19+09:00
confidence: high
---
# LLM Wiki 기획·기술문서 독립 리뷰

## 리뷰 범위와 결론 (2차)

- **대상 SHA:** `8ab8b26`
- **대상 문서:** [[LLM-Wiki-Plan]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]], [[News-Source-Candidates]]
- **검토 관점:** 제품 일관성, 근거 연결성, 리뷰 gate 실행 가능성, 출처 권한·공개 안전성
- **형식 검증:** `uv run kr-stock-wiki lint --wiki wiki` + `git diff --check`
- **결론:** 구현 전 핵심 계약은 대부분 반영되었고, Critical은 없음. 남은 High는 뉴스 publisher/route 개별 승인 상태(`approved/suspended/retired`, 재검토 기한, 비인가 노출 금지) 운영 정책이 사용자 증빙 제출 전까지는 미결정입니다. 현재 문서 기준으로는 모든 후보가 `pending_review`이고 실제 허용 승인은 0건입니다.

### 남은 High / Medium

- **H1(운영 미결정):** 승인 news 출처의 실무 운영(`approved/suspended/retired`, 재검토 기한, 비인가 노출 금지) 운영 규칙을 사용자 승인으로 고정해야 함.
- **M1~M7:** Medium 항목은 구현 설계 단계에서 이벤트 merge/split, correction/takedown playbook, 재시도/성능, 독립 감사 근거 표준의 세부 구현에서 추가로 정제 필요.

## 리뷰 범위와 결론 (1차)

## High — 구현 전에 해결

### H1. 승인 뉴스 출처 경계가 아직 확정되지 않음

기획은 “승인된 신뢰 뉴스”를 입력으로 전제하지만, 실제 허용 발행사·도메인·공식 route·허용 목적·권한 상태는 아직 결정되지 않았다.

**영향:** 에이전트마다 다른 매체를 선택할 수 있고, 뉴스 분석·공개 요약 권한을 검증할 수 없다.

**필수 보완:** publisher별로 다음을 가진 versioned allowlist가 필요하다.

- 발행사·공식 도메인·허용 RSS/API/라이선스 route
- `lead_only` / `analysis_evidence` 등 허용 목적
- 원문 처리·보존·외부 LLM 전송·공개 요약 권한
- 승인자, 근거/약관 URL, 효력일, 재검토일, `approved/suspended/retired` 상태
- 권한 미확인·정지 시 해당 source를 fail-closed하고 Wiki에 상태만 남기는 규칙

이 항목은 사용자 승인 없이는 확정하지 않는다.

### H2. “반대 논지 리뷰”가 실제 공개 차단 gate로 정의되지 않음

현재 문서는 증거 감사와 반대 논지 분석을 요구하지만, 반대 논지 검토의 독립적인 approve/revise/reject 결과와 공개 차단 조건이 없다.

**영향:** 형식적인 bear case만 존재하고 실제로 반대 검토를 통과하지 않은 분석이 공개될 수 있다.

**필수 보완:** 공개 전에는 아래 두 결과가 모두 필요하다.

1. 증거 감사관의 claim별 승인
2. 반대 논지 리뷰어의 claim별 승인 또는 명시적 `contested/hold` 판정

반려 시 수정→재검토 상태 전이와 원래 근거·리뷰 이력을 보존해야 한다.

### H3. claim별 리뷰 연결이 기술적으로 검증 불가

기술문서의 `ReviewDecision.target_analysis_id`는 `AgentAnalysis`에 정의되지 않았고, 하나의 analysis 안 여러 claim 중 무엇이 승인·반려됐는지도 표현하지 못한다.

**영향:** editor가 “감사 통과 claim만 Wiki에 쓴다”는 규칙을 validator가 증명할 수 없다.

**필수 보완:** immutable `analysis_id`, `analysis_revision_id`, claim별 `ReviewFinding`, reviewed source ID/fingerprint, reviewer/model/prompt identity, 판정 시각·근거를 정의한다. `WikiChange.claim_ids`는 정확히 승인된 claim revision만 참조해야 한다.

### H4. 공개 Wiki의 claim→원본 추적과 정정 전파 계약이 부족함

현재 public frontmatter는 URL 목록만 남긴다. 개별 claim이 어느 source ID·발행 시각·상태에 연결되는지, 한 source가 정정·삭제될 때 어떤 Wiki 페이지를 갱신해야 하는지 역추적할 durable ledger가 없다.

**영향:** 독자가 특정 주장과 원본의 관계를 확인하기 어렵고, 정정·철회·takedown을 재현성 있게 반영할 수 없다.

**필수 보완:** immutable claim ledger와 reverse index를 두고, 공개 페이지의 각 핵심 claim이 stable source ID 또는 `Sources/<source-id>` 링크·상태·시각을 갖게 한다.

### H5. private 하네스 기록이 public repository에 새로 생길 위험

기술문서는 `.hermes/llm-wiki/`에 source reference, agent trace, review queue, run log를 둘 것을 제안하지만 현재 이 경로는 ignore 또는 공개 차단 정책에 포함되지 않는다.

**영향:** 넓은 `git add`, artifact upload, 잘못된 workflow로 라이선스 자료·prompt trace·내부 리뷰가 공개될 수 있다.

**필수 보완:** repository 밖의 access-controlled storage 또는 명시적 비공개 저장 경로·ignore·CI deny rule·보존 정책을 결정하고 검증한다. 저장 위치와 보존 기간은 사용자 결정이 필요하다.

### H6. 자동 공개 시 실패·보류 상태가 사용자에게 보이지 않음

현재 목표는 07:30/20:45 자동 공개이지만, source 부족·권한 보류·audit 반려·lint 실패·publish 실패를 Wiki에서 구분해 보여주는 public 상태 계약이 없다.

**영향:** 사용자는 “새 결과 없음”, “근거 부족으로 보류”, “실행 실패”, “Wiki publish 실패”를 구분할 수 없다.

**필수 보완:** 매 예약 slot마다 public run-status를 남긴다. 최소 항목은 run time(KST), source coverage/freshness watermark, 결과 상태(`published`, `withheld`, `failed`, `no-material-update`), 비밀값을 제외한 reason category, retry/publication SHA다.

실패·보류 상태의 공개 범위는 사용자 결정이 필요하다.

### H7. 목표 문서가 현재 운영 상태처럼 읽힘

기획서는 LLM 기반 뉴스·공시 분석과 자동 공개를 제품 원칙으로 적지만, 현재 실제 pipeline은 고정 템플릿·watchlist·규칙 기반이고, 뉴스·DART LLM 분석은 아직 연결되지 않았다.

**영향:** 사용자가 이미 운영 중인 기능으로 오해할 수 있다.

**필수 보완:** 기획서 상단에 **목표 설계 — 아직 배포되지 않음**을 명시하고, 모든 기능을 `현재`, `구축 예정`, `미결정`으로 표시한다. 기존 연합뉴스 collector는 승인된 LLM Wiki news input이 아니며, source policy 승인 전 public news analysis에 쓰지 않는다고 명시한다.

## Medium — 구현 설계에 반영

### M1. 장전·장후의 source cutoff와 late correction 정책이 없음

각 Market 페이지에 KST run time, source inclusion cutoff, publication/freshness watermark, 늦게 발견된 기사·정정이 다음 run에서 어떻게 반영되는지 표시해야 한다.

### M2. 사건 identity·병합·분할 규칙이 부족함

DART 접수번호, 뉴스 기사, 반복·syndication 보도가 하나의 event로 연결되는 규칙과 event merge/split 책임자가 필요하다. DART 정정·철회 및 뉴스 정정이 event/theme/stock page에 어떻게 `superseded/contested`로 전파되는지도 정의해야 한다.

### M3. 감사관의 원문 대조 권한이 모호함

auditor는 metadata만이 아니라, claim을 확인할 수 있는 동일한 권한의 source representation 또는 허용된 immutable excerpt를 받아야 한다. 어떤 representation을 읽었는지도 review record에 남겨야 한다.

### M4. 독립 근거와 단일-source 반대 의견을 구분하지 않음

counter-thesis claim은 source lineage와 independence 상태를 claim별로 기록하고, 감사관이 이를 검토해야 한다. 단일 source 기반 반대 의견은 독립 corroboration처럼 표현하지 않는다.

### M5. 정정과 rights takedown의 처리 범위를 분리하지 않음

사실 정정은 claim 상태 갱신 문제이고, rights/takedown은 공개 summary·source metadata·fingerprint·provider prompt·publication hold를 포함한 삭제/보존 정책 문제다. 책임자, 긴급 비공개, audit log 처리, 처리 기한을 분리해 정의한다.

### M6. 새 subsystem을 위한 프로젝트 계약이 없음

현재 활성 KIS migration 계약에는 repository-wide evidence model, 새 public schema, generalized provider framework가 범위 밖으로 적혀 있다. LLM Wiki 구현 전에는 별도 contract에 Goal, Required changes, Must preserve, Non-goals, Acceptance criteria, rollback SHA를 기록해야 한다.

### M7. `Index.md` / `Log.md`와 기존 `log.md`의 casing migration이 불명확함

case-sensitive 환경에서 `Log.md`를 추가하면 기존 `log.md`와 별개 페이지가 된다. canonical file casing, rename 순서, inbound Wikilink migration을 먼저 결정해야 한다.

## 긍정적 확인

- 원문 복제, 유료벽·접근 제한 우회, 출처 없는 사실, editor의 임의 사실 추가를 금지한 방향은 적절하다.
- current / target / undecided 구분을 기술문서에서 시작한 점은 좋다.
- source manifest → 역할별 분석 → 감사 → staged Wiki validation → exact-SHA publish 흐름은 유지할 가치가 있다.

## 다음 단계

1. 사용자 결정이 필요한 H1, H5, H6 및 시장 범위를 확인한다.
2. 사용자 결정이 필요 없는 H2~H4, H7, M1~M7은 기획·기술문서와 운영 런 로그로 반영 상태를 정리한다.
3. 신규 구현 트레이서 계약(`llm-wiki-implementation-tracer.md`)을 등록해 H1 승인 수령 즉시 1차 tracer bullet을 시작할 준비를 마쳤다.
4. 수정된 exact SHA를 다시 독립 리뷰하고, Critical/High가 0인 상태에서만 구현을 시작한다.

관련 문서: [[Home]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]], [[News-Source-Candidates]], [[log]].
