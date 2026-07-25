---
title: 변경 이력
created: 2026-07-18
updated: 2026-07-25
type: log
tags: [methodology]
sources: [https://github.com/gwkang/kr-stock-wiki]
as_of: 2026-07-25T12:26:11+09:00
confidence: high
---
# 변경 이력

## 2026-07-25 — LLM Wiki 기획·기술문서 개선안 반영

- 초기 대상은 KOSPI·KOSDAQ 보통주로 고정하고, NXT는 시장 반응 overlay로 정의
- 뉴스는 publisher·route별 rights approval 전까지 deny-by-default로 명시
- claim별 evidence/counter review gate, source·claim reverse tracing, event 정정 전파, simple public run status를 계약에 추가
- raw source·prompt trace·review payload는 Git/public artifact가 아닌 repository-external private storage에 단기 보관하도록 경계 설정
- [[LLM-Wiki-Plan]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]], [[News-Source-Candidates]] 갱신

## 2026-07-25 — LLM Wiki 기획·기술문서 독립 리뷰 공개

- exact SHA `bc897c9` 기준 제품·기술·운영 독립 리뷰를 기록
- 구현 시작 전 해결할 High/Medium 계약 지적과 사용자 결정 항목을 분리
- [[LLM-Wiki-Document-Review]]에서 전체 리뷰와 다음 단계를 확인

## 2026-07-25 — LLM Wiki 기술 설계 문서 공개

- 현재 구현 기준선과 목표 LLM Wiki 아키텍처를 분리해 기록
- source manifest, 에이전트 계약, evidence audit, Wiki contract, 보안·테스트·migration 기준을 정의
- 사용자 승인 전 선택하지 않을 기술 항목을 명시
- [[LLM-Wiki-Technical-Design]]에서 전체 기술 설계를 확인

## 2026-07-25 — LLM Wiki 멀티에이전트 리서치 기획서 공개

- 제품 목표, 사용자 경험, 원본 근거·Wiki·하네스 구조를 구체화
- 전문 LLM 에이전트의 고유 책임, 테마·종목 분석 흐름, 공개 품질 기준을 정의
- 실제 운영 기준선의 남은 과제와 사용자 결정 항목을 분리
- [[LLM-Wiki-Product-Spec]]에서 전체 기획서를 확인

## 2026-07-25 — 뉴스 출처 후보와 승인 기준 공개

- 미국·국내 경제 뉴스 매체 후보, 공식 접근 경로, 자동 수집 제약을 기록
- 기술적으로 RSS가 있어도 권한 확인 전에는 자동 수집·분석에 사용하지 않는 기준을 명시
- [[News-Source-Candidates]]에서 후보별 승인 상태를 관리

## 2026-07-25 — LLM Wiki 구축 계획 공개

- LLM Wiki의 원본 근거·누적 Wiki·프로젝트 전용 하네스 구조를 공개 계획으로 기록
- 공시·뉴스·시장 분석·리스크·증거 감사를 맡는 전문 에이전트 역할을 정의
- 정확한 출처·링크·요약·분석 리뷰를 통과한 결과만 자동 공개하는 기준을 기록
- [[LLM-Wiki-Plan]]에서 확정된 기준과 남은 사용자 결정을 확인

## 2026-07-18 — 하네스 초기화

- 복합 신호 스캐너와 7개 분석 역할 구현
- Wiki 검증 및 동기화 엔진 구현
- 테스트용 모의 데이터와 실제 데이터의 경계를 명시

관련 문서: [[Home]], [[SCHEMA]], [[Methodology]].
