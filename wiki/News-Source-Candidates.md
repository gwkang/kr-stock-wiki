---
title: 뉴스 출처 후보와 승인 기준
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://www.yna.co.kr/rss/index, https://www.hankyung.com/feed/economy, https://www.mk.co.kr/rss, https://www.sedaily.com/rss, https://www.ft.com/rss/home/international, https://developer.ap.org/, https://reutersagency.com/content-delivery-platforms/reuters-connect/]
as_of: 2026-07-25T15:22:58+09:00
confidence: high
---
# 뉴스 출처 후보와 승인 기준

> **현재 자동 승인된 뉴스 publisher·route는 0개다.** 이 페이지의 매체는 조사 후보이며, 공개 RSS·기사 URL·실제 본문 접근은 LLM 처리 또는 공개 요약 권한을 의미하지 않는다.

## 1. deny-by-default 운영

- `pending_review`, `suspended`, `retired` source는 collector·LLM input·공개 사실 claim에서 거부한다.
- `lead_only` source는 사건 탐색만 가능하며, 기사 내용·요약을 LLM input이나 공개 claim 근거로 사용하지 않는다.
- `analysis_evidence`는 아래 권한 matrix가 해당 publisher·route·content class에 대해 모두 승인됐을 때만 가능하다.
- 후보에서 `approved`로 바꾸는 행위는 사용자/운영 승인과 검증 가능한 약관·계약 근거가 있어야 한다.

## 2. publisher approval record

각 publisher·route는 versioned record를 갖는다.

```yaml
publisher_id: stable-id
route_id: official-rss-or-api-id
official_domains: [example.com]
content_classes: [economy, markets]
status: pending_review | approved | suspended | retired
effective_at: ISO-8601 | null
review_at: ISO-8601 | null
approver: user/operator | null
rights_evidence_url: HTTPS URL | null
allowed_use:
  retrieval: deny | approve
  metadata_retention: deny | approve
  fingerprint: deny | approve
  third_party_llm_transfer: deny | approve
  internal_analysis: deny | approve
  public_independent_summary: deny | approve
  quotation: deny | approve
retention_days: integer | null
```

승인되지 않은 값은 모두 `deny`다. 권한이 만료·정지되면 새 분석은 즉시 `withheld`로 전환하고, 공개 status에 비밀값 없는 사유만 남긴다.

## 3. 후보 목록 — 모두 `pending_review`

### 미국 경제·금융

| 매체 | 확인된 공식 경로 | 현 상태 |
|---|---|---|
| Reuters | [Markets](https://www.reuters.com/markets/), [Reuters Connect](https://reutersagency.com/content-delivery-platforms/reuters-connect/) | 공개 자동 접근이 안정적이지 않음. Reuters Connect 등 라이선스·권한 확인 전에는 거부 |
| Bloomberg | [Markets](https://www.bloomberg.com/markets), [Bloomberg API](https://www.bloomberg.com/professional/product/bloomberg-api/) | 라이선스/접근 권한 확인 전 거부 |
| Financial Times | [Markets](https://www.ft.com/markets), [RSS](https://www.ft.com/rss/home/international), [Developer Portal](https://developer.ft.com/portal) | RSS 존재는 처리 권한이 아님. route별 확인 전 거부 |
| Wall Street Journal / Dow Jones | [Markets](https://www.wsj.com/news/markets), [Developer Platform](https://developer.dowjones.com/) | 라이선스 기반 후보. 확인한 공개 RSS는 stale이므로 자동 운영에 사용하지 않음 |
| Associated Press | [Business](https://apnews.com/business), [Developer Portal](https://developer.ap.org/) | API/라이선스 권한 확인 전 거부 |

### 국내 경제·금융

| 매체 | 확인된 공식 경로 | 현 상태 |
|---|---|---|
| 연합뉴스 | [RSS 안내](https://www.yna.co.kr/rss/index), [경제 RSS](https://www.yna.co.kr/rss/economy.xml), [마켓 RSS](https://www.yna.co.kr/rss/market.xml) | RSS 안내의 상업적 이용 제한을 확인. 명시적 처리 권한 전 거부 |
| 한국경제 | [경제](https://www.hankyung.com/economy), [경제 RSS](https://www.hankyung.com/feed/economy) | RSS·기사 이용 및 LLM 처리 권한 확인 전 거부 |
| 매일경제 | [Business](https://www.mk.co.kr/news/business/), [RSS](https://www.mk.co.kr/rss) | 공식 RSS 확인. 섹션·권한 확인 전 거부 |
| 서울경제 | [RSS](https://www.sedaily.com/rss), [경제 RSS](https://www.sedaily.com/rss/economy), [금융 RSS](https://www.sedaily.com/rss/finance) | 안내의 개인/비상업적·AI 제한을 확인. 명시적 권한 전 거부 |
| 이데일리 | [공식 사이트](https://www.edaily.co.kr/) | 안정적인 경제/시장 feed/API 추가 확인 전 거부 |

## 4. 공개 인용 규칙

- `analysis_evidence` 승인과 적법한 실제 본문 접근이 모두 있을 때만 사실 claim의 근거가 된다.
- Wiki는 발행사, canonical URL, 기사 ID, 발행/수정/수집 시각, access/rights 상태, 짧은 독립 요약, LLM 해석을 구분해 표시한다.
- 제목·검색 미리보기·소셜 재게시만으로 사실 claim을 만들지 않는다.
- syndication·반복 보도는 lineage를 기록하며 독립 corroboration으로 중복 계산하지 않는다.
- 유료벽·접근 제한을 우회하지 않는다. 원문 전문·대량 인용·차트/표 복제도 하지 않는다.

## 5. 정정·삭제·takedown

- **사실 정정:** source update → affected claim revision → event/theme/stock/market 상태 갱신
- **rights takedown:** 즉시 publication hold → 공개 summary/metadata·private metadata를 approval record의 범위에 따라 제거 또는 보존 → 처리 이력과 담당자 기록
- raw licensed content와 prompt trace는 Git이나 public artifact에 저장하지 않는다.

## 6. H1 임시 잠금(현재 상태)

- **현재 승인된 source/route:** 0개. 임시 운영 상태에서는 모든 후보가 `pending_review`이며 `approved`는 없다.
- 따라서 현재 구현·공개 파이프라인에서는 `analysis_evidence`/`public_independent_summary`/`third_party_llm_transfer` 모두 `deny`로 간주한다.
- 권한 근거 URL이 제출되면 개별 publisher-route 항목만 **해당 항목만** `approved`로 전환한다.

- 매체별 권한을 확인한 뒤에만 연결한다.
- 실패·보류는 public run status에 간단히 표시한다.
- 이 후보 페이지는 승인 목록이 아니라 권한 확인 대기 목록이다.

관련 문서: [[Home]], [[LLM-Wiki-Product-Spec]], [[LLM-Wiki-Technical-Design]], [[LLM-Wiki-Document-Review]], [[Methodology]], [[SCHEMA]], [[log]].
