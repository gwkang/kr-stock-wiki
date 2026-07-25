---
title: LLM Wiki 기술 설계 문서
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://github.com/gwkang/kr-stock-wiki, https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f]
as_of: 2026-07-25T11:40:07+09:00
confidence: high
---
# LLM Wiki 기술 설계 문서

## 1. 문서 목적과 상태 표기

이 문서는 LLM Wiki를 구현하기 위한 기술 기준이다.

- **현재 구현**: repository `main`에 실제 존재하는 기능
- **목표 설계**: 제품 기획에 따라 새로 구현할 기능
- **미결정**: 사용자 승인 없이는 구현 선택을 하지 않는 항목

현재 시스템의 결정론적 `ResearchHarness`와 이 문서의 **LLM Wiki 하네스**는 다르다. 전자는 기존 후보·리포트 검증 코드이고, 후자는 LLM 분석·근거 감사·Wiki 변경을 운영하는 새 계층이다.

## 2. 현재 기술 기준선

| 항목 | 현재 상태 |
|---|---|
| 언어·패키지 | Python 3.12 이상, 현재 GitHub Actions Python 3.13.5, `uv`와 `hatchling` |
| CLI | `kr-stock-wiki` (`kr_stock_wiki.cli:main`) |
| 근거 모델 | `EvidenceRecord`: source, evidence ID, canonical event ID, URL, 날짜, 수집 시각, ticker, 정정/철회 상태, metrics, raw |
| 수집기 | OpenDART, KIS, KRX, NXT, KIND, KRX calendar·시장운영 공지, 연합뉴스 RSS |
| 기존 분석 | 규칙 기반 후보 입력·`ResearchHarness`·고정 문장 역할 템플릿 |
| 공개 | `wiki/`가 source of truth이며 GitHub Actions가 GitHub Wiki로 동기화 |
| 일정 | 장전 07:30 KST, 장후 20:45 KST; 장중은 비대상 |
| 검증 | pytest/coverage, Wiki lint, actionlint, exact-SHA GitHub Wiki 배포 |

현재 `config/watchlist.json`은 기존 규칙 기반 경로의 입력이다. 목표 LLM Wiki는 고정 관심종목을 후보 범위로 사용하지 않는다. 기존 watchlist를 제거할지, 과도기 호환 입력으로 둘지는 구현 시 별도 migration으로 다룬다.

## 3. 목표 아키텍처

```text
공식·승인 원본
  └─ collector / licensed source adapter
       └─ immutable source manifest
            └─ LLM Wiki orchestrator
                 ├─ research director
                 ├─ disclosure analyst
                 ├─ news & theme analyst
                 ├─ market-reaction analyst
                 ├─ company analyst
                 ├─ risk & counter-thesis analyst
                 ├─ evidence auditor
                 └─ editor
                      └─ staged Wiki diff
                           └─ provenance / schema / link validation
                                └─ git commit
                                     └─ GitHub Wiki publication
```

### 3.1 신뢰 경계

| 경계 | 입력 | 허용 동작 | 금지 동작 |
|---|---|---|---|
| 원본 수집 | API/RSS/공식 페이지/라이선스 feed | 형식·도메인·시각 검증, metadata 기록 | 원문 변조, 접근 제한 우회 |
| source manifest | 검증된 source record | hash, canonical URL, access class, event 연결 | LLM이 URL·시간·본문을 발명 |
| LLM 분석 | manifest가 가리키는 접근 허용 원문 | 해석, 비교, 질문, 반대 논지, Wiki 변경 제안 | 출처 없는 사실, 원문보다 강한 주장 |
| 증거 감사 | agent output + manifest | 인용·독립성·시간·상충 검증 | 투자 의견 생성 |
| Wiki 편집 | 감사 통과 output | Markdown page·link·log 생성 | 새 근거 또는 새 사실 추가 |
| 배포 | lint 통과 Wiki diff | exact SHA publish | raw 원문·secret·내부 하네스 기록 공개 |

## 4. 디렉터리와 데이터 모델

### 4.1 목표 디렉터리

```text
src/kr_stock_wiki/llm_wiki/
  models.py           # source, claim, analysis, review, wiki-change typed model
  sources.py          # source manifest 생성·검증·deduplication
  access.py           # publisher allowlist, rights/access classification
  roles.py            # 역할별 agent contract와 runner interface
  prompts.py          # versioned role prompts; source text is runtime input only
  orchestrator.py     # 한 run의 역할 순서·실패·review queue 제어
  reconcile.py        # 기존 Wiki 주장과 새 claim의 strengthen/contest/supersede 판정
  writer.py            # staged Wiki Markdown 생성
  validator.py         # provenance, claim, link, frontmatter, safe-output validation
  health.py            # stale claim, orphan page, conflict health check
  runlog.py            # append-only private execution log

.hermes/llm-wiki/
  schema.md
  state.yaml
  decisions/
  source-manifest/
  runs/
  review-queue/
  templates/

wiki/
  Home.md
  Index.md
  Log.md
  Market/
  Themes/
  Events/
  Stocks/
  Sources/
```

`wiki/`는 공개 결과물이다. `.hermes/llm-wiki/`에는 원본 storage reference, agent trace, 내부 review queue 등 공개하면 안 되는 운영 기록을 둔다.

### 4.2 핵심 레코드

모든 모델은 JSON 직렬화 가능하고 timezone-aware 시각을 사용한다.

```yaml
SourceRecord:
  source_id: publisher:article-or-filing-id
  publisher_id: approved-publisher-id
  source_type: dart | official-news | kis | nxt | kind | krx
  canonical_url: https URL
  published_at: timezone-aware | date-only | unavailable
  updated_at: timezone-aware | null
  retrieved_at: timezone-aware
  access_class: full_text_public | full_text_licensed | structured_official_data | partial_or_preview | metadata_only | unavailable
  rights_status: approved | pending_review | suspended | retired
  content_fingerprint: sha256 of permitted stored representation
  event_id: optional canonical event identity
  lineage: original | syndicated | summary | mirror

Claim:
  claim_id: stable ID
  statement: one claim; fact, interpretation, calculation, or inference type
  source_ids: non-empty list
  status: verified | needs_review | contested | superseded | retracted
  confidence: high | medium | low
  valid_as_of: timezone-aware | null
  limitations: list

AgentAnalysis:
  run_id: stable ID
  role: enumerated role
  source_ids: bounded input evidence
  claims: structured Claim list
  open_questions: list
  counterarguments: list
  recommendation: propose_update | hold | reject

ReviewDecision:
  review_id: stable ID
  target_analysis_id: stable ID
  verdict: approve | revise | reject
  findings: source/citation/independence/overclaim/timing findings
  reviewed_at: timezone-aware

WikiChange:
  page_path: path under wiki only
  operation: create | update | supersede | mark_contested | no_change
  claim_ids: non-empty list
  source_ids: non-empty list
  diff_reason: short text
```

### 4.3 검증 불변 조건

- `SourceRecord`가 없는 `Claim`은 공개 불가
- `metadata_only`, `partial_or_preview`, `unavailable` source는 공개 사실 주장 근거로 사용 불가
- `published_at`과 `retrieved_at`을 혼동하지 않음
- 같은 `event_id`의 반복 보도는 독립 근거 수를 늘리지 않음
- editor의 `WikiChange`는 review-approved claim만 참조
- 모든 page path는 `wiki/` 하위이고 symlink·경로 이탈을 거부
- Wiki 공개 문서는 raw 본문, secret, 내부 trace를 포함하지 않음

## 5. 뉴스 source adapter

### 5.1 allowlist 정책

매체는 코드에 하드코딩하지 않고 versioned source policy로 관리한다.

```yaml
PublisherProfile:
  publisher_id: e.g. reuters
  display_name: Reuters
  official_domains: [reuters.com]
  approved_routes: []
  allowed_content_classes: []
  rights_status: pending_review
  allowed_use: none | lead_only | analysis_evidence
  retrieval_mode: manual | licensed_api | approved_public_feed
  review_date: null
```

승인되지 않은 route는 수집·분석 input에서 거부한다. 허용 목록은 사용자가 결정하고, publisher별 이용 권한을 확인한 뒤 `approved`로 바꾼다.

### 5.2 원문과 저작권

- 실제 관련 본문에 적법하게 접근할 수 있을 때만 분석 근거로 사용한다.
- Wiki에는 원문 전문, 대량 인용, 표·이미지·차트 복제, 유료벽 회피 결과를 넣지 않는다.
- 공개 내용은 발행사명, 정확한 URL·시각·식별자, 짧은 독립 요약, LLM 해석, 상태다.
- 정정·삭제·takedown 요청은 source ID를 기준으로 영향을 받은 Claim·Wiki page를 찾아 `superseded` 또는 `retracted` 처리한다.

## 6. 에이전트 실행 계약

### 6.1 공통 입력

각 agent는 전체 raw corpus가 아니라 다음을 받는다.

- run metadata: mode, as_of, target market, source policy version
- 제한된 `SourceRecord` 목록과 접근 허용 원문/structured data
- 관련 기존 Wiki page의 검증된 claims
- 역할별 질문과 출력 JSON schema

### 6.2 역할별 출력

| 역할 | 필수 출력 | 특별 검증 |
|---|---|---|
| 리서치 디렉터 | 조사 우선순위, 질문, source 묶음 | source ID 없는 종목 지명 금지 |
| 공시 분석가 | 공시 사실·정정/철회·영향 경로 | DART ID/URL 필수 |
| 뉴스·산업 분석가 | 테마, 긍정·부정 논리, 반증 조건 | publisher·article ID·시각 필수 |
| 시장 반응 분석가 | KIS/NXT 반응과 해석의 지지·반증 | price source/date/time 필수 |
| 기업 분석가 | 기존 논지의 강화·약화·보류 | 기존 Claim/source 참조 필수 |
| 리스크 분석가 | counter-thesis, risk, invalidation | 긍정 claim과 독립 근거 여부 표시 |
| 증거 감사관 | approve/revise/reject와 finding | 직접 편집 금지 |
| 편집자 | `WikiChange` 목록 | audit-approved Claim만 사용 |

### 6.3 실행 순서

1. source manifest를 생성하고 rights/access validation을 통과시킨다.
2. 리서치 디렉터가 사건·테마 조사 브리프를 만든다.
3. 공시·뉴스·시장·기업·리스크 agent를 병렬 실행한다.
4. evidence auditor가 모든 claim과 source lineage를 검토한다.
5. 반려된 output은 review queue로 보내며 Wiki에 쓰지 않는다.
6. editor가 통과 claim으로 staged Wiki diff를 만든다.
7. validator가 diff를 검증한다.
8. 통과하면 Git commit, GitHub Wiki publish, runlog append 순서로 실행한다.

## 7. Wiki Markdown contract

모든 LLM 생성 페이지에는 표준 frontmatter와 본문 구획이 필요하다.

```yaml
---
title: string
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: market | theme | event | stock | source | policy
tags: [string]
sources: [https URL]
as_of: ISO-8601 timezone-aware
confidence: high | medium | low
claim_status: verified | contested | needs_review | superseded
---
```

### 7.1 종목 페이지 최소 구조

```markdown
# 회사명 (ticker)

## 현재 논지
## 최신 변화
## 긍정 근거
## 반대 근거와 위험
## 무효화 조건
## 관련 사건·테마
## 출처와 검증 상태
## 변경 이력
```

### 7.2 테마 페이지 최소 구조

```markdown
# 테마명

## 테마 정의와 범위
## 긍정 논리
## 부정 논리
## 반증 조건
## 관련 사건
## 관련 종목
## 출처와 검증 상태
## 변경 이력
```

모든 링크는 path-aware Wikilink이고, `sources`에는 원본 HTTPS URL만 넣는다.

## 8. 스케줄러와 운영

### 8.1 현재 workflow

- `pre-market-report.yml`: UTC 일–목 22:30 = KST 월–금 07:30
- `daily-report.yml`: UTC 월–금 11:45 = KST 월–금 20:45
- 두 workflow는 공통 concurrency group으로 Wiki publish를 직렬화한다.
- 현재 workflow는 기존 규칙 기반 input과 `config/watchlist.json`을 사용한다.

### 8.2 목표 workflow

목표 workflow는 기존 수집과 LLM Wiki run을 단계적으로 추가한다.

```text
collect official/approved sources
→ source manifest
→ LLM Wiki run
→ audit + staged Wiki validation
→ commit wiki only
→ dispatch wiki-sync with exact source SHA
```

원본 수집, source access, LLM analysis, audit, Wiki validation 중 하나라도 실패하면 마지막 정상 Wiki를 유지한다. 실패 원인과 공개하지 않은 이유는 private runlog에 남긴다.

## 9. 보안·안전

- API key, token, license credential은 GitHub Secret/environment에서만 읽고 source artifact·prompt·Wiki·log에 기록하지 않는다.
- source URL은 HTTPS와 publisher allowlist를 모두 검증한다.
- raw source는 Markdown/YAML/파일 경로/command로 직접 보간하지 않는다.
- LLM output은 untrusted input으로 취급한다. URL, path, frontmatter, control character, links, identifiers를 validator가 검증한다.
- user/content prompt injection은 evidence가 아니며 agent instruction을 바꾸지 못한다.
- 투자 권유처럼 보일 수 있는 표현, 확정적 가격 전망, 출처 없는 수치는 게시하지 않는다.

## 10. 테스트와 운영 검증

### 10.1 단위·통합 테스트

- publisher allowlist 밖 URL 거부
- source access class별 claim eligibility
- 동일 사건의 syndication/duplicate deduplication
- timezone, future/stale timestamp 거부
- citation 없는 claim·과장 claim·editor 자체 사실 추가 거부
- correction/retraction이 기존 claim을 supersede
- staged Wiki path escape/symlink/frontmatter/link 검증
- raw source/credential leak scan

### 10.2 end-to-end smoke

1. 허용된 fixture source → manifest → 역할별 output → audit → Wiki diff → lint
2. 실제 권한 있는 source → 동일 pipeline → private artifact/runlog → GitHub Wiki page
3. source 실패·audit reject → public Wiki unchanged 확인
4. GitHub Wiki remote SHA가 source `wiki/` commit에서 파생됐는지 확인

## 11. migration 순서

1. 기존 수집·장전/장후 운영 실패를 분리해 정상화한다.
2. LLM Wiki models, manifest, access policy, validator를 구현한다.
3. 한 개의 DART 또는 승인 뉴스 사건으로 end-to-end tracer bullet을 만든다.
4. 역할별 실제 LLM execution과 evidence auditor를 연결한다.
5. 종목·사건·테마·시장 페이지의 누적 갱신을 추가한다.
6. 07:30·20:45 workflow를 LLM Wiki run으로 전환한다.
7. 실제 예약 실행·GitHub Wiki 게시·health check를 확인한다.

각 단계는 exact-SHA review와 실데이터 smoke를 통과한 뒤 다음 단계로 진행한다.

## 12. 미결정 기술 항목

다음은 사용자 승인 후에만 선택한다.

- 분석 시장 범위: KOSPI/KOSDAQ, KONEX, ETF/ETN, NXT 전용 종목 포함 여부
- 승인 뉴스 발행사와 publisher별 `allowed_use`
- 라이선스가 필요한 원문 접근 방식
- LLM provider/model, 1회 실행 예산, concurrency, 재시도 정책
- 모든 새 사건의 넓은 LLM triage 후 심층 분석할 대상 수
- raw source의 보관 위치·보존 기간·공개 가능 metadata 범위

관련 문서: [[Home]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Plan]], [[News-Source-Candidates]], [[Methodology]], [[SCHEMA]], [[log]].
