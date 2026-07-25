---
title: LLM Wiki 구축 계획
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://github.com/gwkang/kr-stock-wiki, https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f]
as_of: 2026-07-25T12:26:11+09:00
confidence: high
---
# LLM Wiki 구축 계획

> **목표 설계 — 아직 배포되지 않음.** 이 페이지는 공개 계획의 요약이다. 구현 계약과 검증 기준은 [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]]을 따른다.

## 목표

공시·승인 뉴스·시장 근거를 LLM이 분석하고, claim별 증거 감사·반대 논지 리뷰을 거친 결과를 종목·사건·테마·시장 Wiki에 누적한다.

## 승인된 운영 기준

- KOSPI·KOSDAQ 보통주 전체가 초기 대상이며 고정 관심종목은 두지 않는다.
- NXT는 대상 기업의 시장 반응 overlay다. NXT 전용 종목, KONEX, ETF, ETN은 초기 대상이 아니다.
- OpenDART, KIS, NXT, KIND, KRX calendar/시장운영 공지와 권한 승인된 뉴스만 근거로 쓴다.
- 뉴스 publisher·route는 deny-by-default다. 후보 목록은 승인 목록이 아니며, 권한 미확인 source는 LLM 입력·공개 claim에서 제외한다.
- 07:30·20:45 KST target slot마다 immutable cutoff(각각 07:20/20:35 KST)와 `published`, `no-material-update`, `withheld`, `failed` 중 하나의 단순 public status를 attempt history로 남긴다. 장중 리포트는 운영하지 않는다.
- private run metadata는 repository 밖 access-controlled storage에 단기 보관한다. raw source, prompt trace, review payload는 Git/public artifact에 넣지 않는다.

## 공개 전 gate

모든 claim은 다음을 충족해야 한다.

1. stable source ID·URL·발행/수집 시각·source fingerprint를 가진다.
2. 증거 감사관의 claim revision별 `approve`가 있다.
3. 반대 논지 리뷰어의 같은 revision별 `approve` 또는 명시적 `contested`가 있다.
4. 권한 정지, 정정, 철회, takedown, superseding revision이 없다.
5. Wiki validator가 claim→source→review→page 관계를 확인한다.

## 단계별 순서

1. **기존 운영 정상화:** 장후 KIS 시세 경로와 장전 KIS 예약 run을 실데이터 smoke로 확인한다.
2. **하네스 기반:** source rights policy, manifest, event identity, claim ledger, review gate, Run status validator를 만든다.
3. **DART tracer bullet:** 공시 한 건이 Event/Stock/Market/Run/`log.md`를 갱신하고 정정까지 처리하는지 검증한다.
4. **실제 LLM 역할:** 역할별 분석·증거 감사·반대 논지 리뷰를 연결한다.
5. **승인 뉴스 source:** publisher·route 권한 기록 후 뉴스 기반 테마 발굴을 추가한다.
6. **자동 운영:** 07:30·20:45 실제 예약 실행, CI, source Wiki commit, exact-SHA GitHub Wiki 게시까지 확인한다.

## 아직 구현 계약에서 정할 것

- LLM provider/model, 처리 위치, 예산, concurrency, retry
- private storage provider와 최종 단기 보존 기간
- publisher·route별 rights approval
- broad triage 이후 심층 분석의 규모
- rights takedown 담당자와 처리 기한

관련 문서: [[Home]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]], [[News-Source-Candidates]], [[LLM-Wiki-Document-Review]], [[Methodology]], [[SCHEMA]], [[log]].
