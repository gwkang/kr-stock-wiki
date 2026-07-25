---
title: LLM Wiki 멀티에이전트 리서치 기획서
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://github.com/gwkang/kr-stock-wiki, https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f]
as_of: 2026-07-25T12:26:11+09:00
confidence: high
---
# LLM Wiki 멀티에이전트 리서치 기획서

> **목표 설계 — 아직 배포되지 않음.** 현재 운영은 규칙 기반 후보·고정 watchlist·고정 템플릿 경로다. 이 문서는 LLM 기반 공시·뉴스·시장 분석과 누적 Wiki 운영의 목표 계약이며, 구현·실데이터 smoke·독립 리뷰를 통과하기 전에는 운영 기능으로 주장하지 않는다.

## 1. 한 줄 정의

공시·승인 뉴스·시장 데이터를 여러 전문 LLM 에이전트가 읽고, claim별 증거 감사와 반대 논지 리뷰를 거쳐, 시간이 갈수록 종목·사건·테마 맥락이 축적되는 한국 주식 리서치 Wiki를 만든다.

## 2. 범위와 비범위

### 승인된 초기 범위

- **대상 기업:** KOSPI·KOSDAQ 보통주 전체. 고정 관심종목은 두지 않는다.
- **NXT:** 대상 기업의 프리·메인·애프터 세션 시장 반응을 확인하는 data overlay다. NXT 전용 종목을 새 분석 대상으로 추가하지 않는다.
- **근거:** OpenDART, KIS, NXT, KIND, KRX calendar/시장운영 공지와, publisher·route별 권한 승인을 받은 뉴스만 사용한다.
- **공개 시점:** 평일 07:30 KST 장전, 20:45 KST 장후. 장중 리포트는 운영하지 않는다.

### 비범위

- KONEX, ETF, ETN, NXT 전용 종목의 자동 분석
- 승인되지 않은 RSS·검색 미리보기·소셜 재게시·유료벽 우회 자료의 LLM 처리 또는 공개 분석
- 원문 전문·대량 인용·원본 표/이미지 복제
- 확정적 가격 전망 또는 투자 권유

## 3. 해결하려는 문제

단순 스크리너는 가격·거래량 규칙으로 종목을 나열하지만, 공시·뉴스가 같은 사건인지, 산업·정책 변화가 어떤 한국 기업과 연결되는지, 반대 근거와 선반영 가능성이 무엇인지, 새 근거가 기존 판단을 어떻게 바꾸는지는 누적해 다루기 어렵다.

제품은 이 판단을 일회성 채팅이 아닌, 출처와 수정 이력이 남는 Wiki로 만든다.

## 4. 사용자 경험

사용자는 GitHub Wiki에서 다음을 확인한다.

1. **Market 페이지:** 장전·장후의 기준 시각, source cutoff, coverage watermark, 새 사건·테마·종목, 공개 상태
2. **Theme 페이지:** 테마 정의, 긍정·부정 논리, 반증 조건, 관련 사건·종목
3. **Event 페이지:** 사건 사실, source·claim 연결, 정정/철회 상태, 영향 가설, 후속 확인
4. **Stock 페이지:** 누적 논지, 최신 변화, 시장 반응, 반대 근거, 위험, 무효화 조건
5. **Source 페이지:** 공개 가능한 발행사·URL·발행 시각·접근/권한 상태와 영향 claim
6. **Run status:** 모든 예약 slot의 `published`, `no-material-update`, `withheld`, `failed` 상태
7. **변경 이력:** claim이 강화·반박·정정·비공개 처리된 이유와 링크

Wiki는 원문을 복제하지 않는다. 독자는 각 claim의 stable source reference와 원문 URL을 따라 사실을 확인한다.

## 5. 제품 원칙

- 뉴스 후보 목록은 허용 목록이 아니다. **권한 미확인 publisher·route는 deny-by-default**다.
- DART 공시와 승인 뉴스는 모두 후보 발굴의 핵심 근거다. 어느 하나를 참고용으로 축소하지 않는다.
- LLM은 사건·테마·종목을 발굴하되, 발견 자체를 긍정 판단으로 표현하지 않는다.
- 모든 공개 claim에는 source ID, 원문 URL, 발행/수집 시각, claim 상태, review 결과가 있어야 한다.
- 증거 감사와 반대 논지 리뷰는 별도 role·별도 review record로 수행되며, 둘 중 하나라도 반려하면 공개하지 않는다.
- 동일 사건의 syndication·반복 보도는 독립 근거 수를 늘리지 않는다.
- 새 근거가 기존 판단을 약화·반박·정정하면 기존 페이지를 함께 갱신한다.
- 원문 전문, 비밀값, private run record, prompt trace는 공개하지 않는다.

## 6. 정보 구조와 공개 계약

| 페이지 | 반드시 표시할 내용 |
|---|---|
| `Market/<date>-pre-market` | KST run time, source cutoff, coverage watermark, 전일 이후 사건, 오늘의 관찰 조건, status |
| `Market/<date>-post-market` | KST run time, source cutoff, coverage watermark, 당일 시장 반응, 가설 강화/약화, status |
| `Themes/<theme>` | 테마 정의, claim별 긍정/부정 논리, 반증 조건, 관련 events/stocks |
| `Events/<event-id>` | canonical event ID, 사실 claim, source links, 정정/철회/병합 상태 |
| `Stocks/<ticker>` | claim별 누적 논지, 최신 event, 시장 반응, 반대 논지, 위험, 무효화 조건 |
| `Sources/<source-id>` | publisher, canonical URL, published/updated/retrieved time, access/rights status, 연결 claim |
| `Runs/<slot-id>` | slot summary와 immutable attempt page 링크 |
| `Runs/<slot-id>/attempt-<n>` | stable run/attempt ID, scheduled/run/cutoff time, coverage watermark, terminal outcome, non-sensitive reason, source commit/publication SHA, retry relation |
| `log.md` | append-only 공개 변경 이력; 이 파일명이 canonical이고 `Log.md`를 만들지 않는다 |

### claim 표시 규칙

공개 문서의 핵심 claim은 다음을 함께 표시한다.

```text
Claim: C-… / 상태: verified | contested | superseded | retracted
근거: Sources/<source-id> (발행 시각)
검토: evidence-approved + counter-review-approved
```

URL 목록만으로 claim과 근거의 관계를 대체하지 않는다.

## 7. 전문 LLM 에이전트와 두 단계 review

| 역할 | 책임 | 공개 gate 권한 |
|---|---|---|
| 리서치 디렉터 | 조사 우선순위·질문·source 묶음 | 없음 |
| 공시 분석가 | 공시 사실·정정/철회·영향 경로 | 없음 |
| 뉴스·산업 분석가 | 뉴스·정책·산업 테마와 불확실성 | 없음 |
| 시장 반응 분석가 | KIS/NXT 반응과 가설 지지·반증 | 없음 |
| 기업 분석가 | 기존 종목 논지 강화·약화·보류 | 없음 |
| 반대 논지 리뷰어 | 가장 강한 반대 해석·반증 조건·source independence 검토 | claim별 counter verdict |
| 증거 감사관 | source entailment·시각·인용·lineage·상충 검토 | claim별 evidence verdict |
| 편집자 | 승인 claim만 Wiki 변경안으로 구성 | 없음 |

### 필수 공개 gate

1. 각 claim은 정확한 source representation과 source fingerprint를 참조한다.
2. 증거 감사관은 claim별 `approve`, `revise`, `reject`를 기록한다.
3. 반대 논지 리뷰어는 독립된 역할 입력·prompt run에서 claim별 `approve`, `contested`, `hold`, `reject`를 기록한다.
4. `approve`된 evidence review와 `approve` 또는 명시적 `contested` counter review가 **같은 claim revision**을 가리킬 때만 공개 가능하다.
5. `hold`, `revise`, `reject`는 Wiki 변경을 차단한다. 수정 claim은 새 revision으로 재검토한다.

## 8. 사건·테마·종목 분석 흐름

```text
공식/승인 source 수집
→ source manifest 및 권한·시각 검증
→ canonical event identity·중복/lineage 판정
→ 역할별 분석
→ evidence audit + counter review
→ claim ledger·reverse index 갱신
→ staged Wiki diff
→ schema/provenance/link/safe-output validation
→ Git commit → exact-SHA GitHub Wiki publish
```

### 사건 identity

- DART 원본 사건은 `dart:<receipt-number>`가 canonical identity다.
- news source 자체는 `news:<publisher-id>:<article-id>`다.
- 여러 source가 같은 실세계 사건을 보도하면 event owner가 하나의 `event:<stable-id>`에 연결하고, source lineage를 기록한다.
- DART 정정/철회·뉴스 정정은 기존 event와 claim을 `superseded`, `retracted`, `contested` 중 적절한 상태로 바꾸고, 연결된 Theme/Stock/Market 페이지를 갱신한다.
- event merge/split은 history를 삭제하지 않고 이전 ID·사유·시각을 남긴다.

## 9. 뉴스 권한·저작권 원칙

- [뉴스 출처 후보와 승인 기준](https://github.com/gwkang/kr-stock-wiki/wiki/News-Source-Candidates)의 `approved` publisher·route·content class만 LLM input으로 허용한다.
- 공개 전문 여부는 처리 권한이 아니다. retrieval, short-term metadata retention, fingerprinting, third-party LLM transfer, internal analysis, public summary를 각각 승인해야 한다.
- `lead_only` source는 조사 단서일 뿐 공개 사실 claim의 근거가 될 수 없다.
- raw licensed content와 prompt trace는 Git·public artifact에 저장하지 않는다.
- 사실 정정과 rights takedown은 구분한다. takedown이면 즉시 publication hold를 걸고 공개 summary·source metadata·private metadata를 권한 정책에 따라 제거/보존한다.

## 10. 실행 시간·cutoff·공개 상태

| slot | 목적 | immutable eligibility cutoff | late evidence |
|---|---|---|---|
| 평일 07:30 KST | 장전 리서치 | 해당 KST 날짜 `07:20:00+09:00` | cutoff 뒤 원본·정정은 다음 적합 slot에서 새 event/claim revision으로 처리 |
| 평일 20:45 KST | 장후 리서치 | 해당 KST 날짜 `20:35:00+09:00` | 동일 |

`effective_at`은 `updated_at`이 있으면 그것, 없으면 `published_at`, structured official data면 collector의 source-as-of다. source revision은 `effective_at <= cutoff` **및** `retrieved_at <= cutoff`일 때만 eligible이다. cutoff는 run 시작 전에 `RunRecord`에 기록하며 manifest finalisation·재시도·운영자 판단으로 바뀌지 않는다. 재시도도 같은 slot cutoff와 같은 policy version을 사용하고, cutoff 뒤 처음 관측된 source를 추가할 수 없다.

모든 `Runs/<slot-id>/attempt-<n>`는 다음 네 상태 중 하나를 공개한다.

- `published`: 모든 gate 통과 후 새/갱신 Wiki가 게시됨
- `no-material-update`: 수집·검토는 성공했으나 공개할 중요 변경이 없음
- `withheld`: source coverage·권한·review 기준을 충족하지 못해 새 분석을 공개하지 않음
- `failed`: 수집·검증·commit·Wiki publish 중 실패. 비밀값·내부 stack trace는 공개하지 않음

`Runs/<slot-id>`는 attempt history를 보존하고 최신 terminal attempt를 가리킨다. 마지막 정상 분석은 삭제하지 않으며, 새 run status에서 최신성·실패 여부를 분명히 표시한다.

## 11. 현재 기준선과 선행 과제

### 현재

- 기존 장전/장후 workflow, KIS·KRX·NXT·KIND·calendar 수집, 규칙 기반 후보와 Wiki publish가 존재한다.
- 최근 장후 예약 run은 KRX 시세 수집에서 실패했다. 장후 시세 원천은 KIS 정책과 일치시켜야 한다.
- 연합뉴스 RSS collector가 존재하지만, 이는 **승인된 LLM Wiki news input이 아니다**. source policy 승인 전에는 LLM 분석/공개에 쓰지 않는다.

### 구축 전 선행 과제

1. 장후 KIS 시세 경로와 장전 KIS 실제 예약 run을 정상화·smoke한다.
2. 이 기획서의 claim ledger, 이중 review gate, source policy, public run status를 구현 계약으로 확정한다.
3. DART 한 건으로 end-to-end tracer bullet을 검증한다.
4. 권한이 승인된 뉴스 source를 추가한 뒤에만 뉴스 기반 테마 발굴을 켠다.

## 12. 완료 기준

- 한 DART event가 manifest → claim별 이중 review → Event/Stock/Market/`log.md` 갱신까지 통과한다.
- 모든 공개 claim은 Source page와 exact source metadata를 역추적할 수 있다.
- 정정·철회·takedown fixture가 관련 claim과 Wiki를 올바르게 갱신/hold한다.
- 매 07:30·20:45 target slot의 public run status를 확인할 수 있다.
- exact reviewed SHA가 CI, credential-backed workflow, source Wiki commit, GitHub Wiki publication까지 성공한다.

관련 문서: [[Home]], [[LLM-Wiki-Technical-Design]], [[LLM-Wiki-Plan]], [[News-Source-Candidates]], [[LLM-Wiki-Document-Review]], [[Methodology]], [[SCHEMA]], [[log]].
