---
title: 뉴스 출처 후보와 승인 기준
created: 2026-07-25
updated: 2026-07-25
type: policy
tags: [methodology, policy]
sources: [https://www.yna.co.kr/rss/index, https://www.hankyung.com/feed/economy, https://www.mk.co.kr/rss, https://www.sedaily.com/rss, https://www.ft.com/rss/home/international, https://developer.ap.org/, https://reutersagency.com/content-delivery-platforms/reuters-connect/]
as_of: 2026-07-25T11:12:30+09:00
confidence: high
---
# 뉴스 출처 후보와 승인 기준

이 페이지는 LLM Wiki의 뉴스 분석에 사용할 수 있는 매체 **후보**와 확인 결과입니다. 아래 목록은 아직 자동 수집 허용 목록이 아닙니다.

## 현재 원칙

- 뉴스 분석 에이전트는 신뢰 가능한 미국·국내 경제 뉴스를 읽어 유망 테마, 긍정·부정 논리, 반증 조건을 분석합니다.
- Wiki에는 기사 원문을 복제하지 않고, 정확한 출처·URL·발행 시각·원본 식별자·독립 요약·LLM 해석을 남깁니다.
- 기사 해석은 증거 감사와 반대 논지 리뷰를 통과해야 합니다.
- 공개 RSS나 기사 페이지가 존재한다는 사실만으로 자동 분석·저장·공개 권한이 생기는 것은 아닙니다.
- 허용 목록 승인 전에는 어떤 뉴스 매체도 자동 수집에 연결하지 않습니다.

## 미국 경제·금융 뉴스 후보

| 매체 | 확인된 공식 경로 | 상태와 제약 |
|---|---|---|
| Reuters | [Markets](https://www.reuters.com/markets/), [Reuters Connect](https://reutersagency.com/content-delivery-platforms/reuters-connect/) | 시장·경제 속보 후보입니다. 공개 페이지의 자동 접근은 차단됐고, 안정적 자동 수집은 Reuters Connect 등 라이선스 경로가 필요합니다. |
| Bloomberg | [Markets](https://www.bloomberg.com/markets), [Bloomberg API](https://www.bloomberg.com/professional/product/bloomberg-api/) | 강력한 후보이지만 공개 자동 수집 경로를 확인하지 못했습니다. 라이선스·접근 권한이 있을 때만 사용합니다. |
| Financial Times | [Markets](https://www.ft.com/markets), [공식 RSS](https://www.ft.com/rss/home/international), [Developer Portal](https://developer.ft.com/portal) | 공식 RSS의 시각·canonical URL은 확인했습니다. 다만 RSS가 원문 재사용 권한을 뜻하지 않으며, 유료 기사·API는 이용 약관과 권한 확인이 필요합니다. |
| Wall Street Journal / Dow Jones | [Markets](https://www.wsj.com/news/markets), [Developer Platform](https://developer.dowjones.com/) | 라이선스 기반 데이터·API 후보입니다. 공개로 보이는 RSS는 2025-01-27 이후 갱신되지 않아 자동 운영에 사용하지 않습니다. |
| Associated Press | [Business](https://apnews.com/business), [Developer Portal](https://developer.ap.org/) | 경제·정책·금융시장 보완 후보입니다. 자동 API는 인증·라이선스가 필요한 경로로 취급합니다. |

## 국내 경제 뉴스 후보

| 매체 | 확인된 공식 경로 | 상태와 제약 |
|---|---|---|
| 연합뉴스 | [RSS 안내](https://www.yna.co.kr/rss/index), [경제 RSS](https://www.yna.co.kr/rss/economy.xml), [마켓 RSS](https://www.yna.co.kr/rss/market.xml), [산업 RSS](https://www.yna.co.kr/rss/industry.xml) | 공식 RSS, 기사 URL, 시각, 기자 정보를 확인했습니다. RSS 안내에는 상업적 이용에 사전 서면 허가가 필요하다고 명시돼 있어, 권한 확인 전 자동 운영에 사용하지 않습니다. |
| 한국경제 | [경제](https://www.hankyung.com/economy), [경제 RSS](https://www.hankyung.com/feed/economy) | 공식 경제 RSS를 확인했습니다. RSS·기사 이용 권한은 별도 검토가 필요합니다. |
| 매일경제 | [Business](https://www.mk.co.kr/news/business/), [RSS](https://www.mk.co.kr/rss) | 공식 RSS와 기사 식별 정보를 확인했습니다. 확인한 RSS는 전체 뉴스이므로 섹션 필터와 이용 권한 검토가 필요합니다. |
| 서울경제 | [RSS](https://www.sedaily.com/rss), [경제 RSS](https://www.sedaily.com/rss/economy), [금융 RSS](https://www.sedaily.com/rss/finance) | 기술적으로 안정적인 섹션 RSS를 확인했습니다. RSS 안내는 개인·비상업적 사용만 허용하고 상업적 사용·AI 학습을 금지한다고 명시하므로, 명시적 권한 전에는 자동 사용하지 않습니다. |
| 이데일리 | [공식 사이트](https://www.edaily.co.kr/) | 공식 도메인은 확인했지만 안정적인 경제/시장 RSS·API는 아직 확인하지 못했습니다. 추가 조사 전에는 수동 후보로만 둡니다. |

## 허용 전 필수 조건

매체 하나마다 다음을 확인·기록해야 합니다.

1. 발행사 이름, 공식 도메인, 허용된 RSS/API/정식 접근 경로
2. 해당 기사 유형의 허용 목적: 사실 근거, 해설, 조사 단서 중 무엇인지
3. 정확한 원문 URL, canonical URL, 발행·수정·수집 시각, 기자·섹션·기사 ID
4. 실제 본문 접근 상태: 공개 전문, 라이선스 전문, 미리보기, 메타데이터만 제공 중 어느 상태인지
5. 원문 복제·대량 저장·임베딩·AI 처리·공개 요약에 대한 이용 권한
6. 정정·삭제·반론 요청 시 Wiki의 수정·삭제 절차

## Wiki의 뉴스 인용 규칙

- 제목·검색 미리보기만으로 사실 주장을 확정하지 않습니다.
- 접근 권한이 있는 실제 관련 본문을 읽은 경우만 분석 근거로 사용합니다.
- 하나의 사건을 여러 매체가 반복 보도해도 독립 근거 여러 개로 계산하지 않습니다.
- LLM은 기사 표현보다 강한 결론을 쓰지 않으며, 사실·해석·추론을 구분합니다.
- 유료벽·접근 차단을 우회하지 않습니다.
- 공개 Wiki는 원문을 대체하지 않는 짧은 독립 요약과 링크만 제공합니다.

## 다음 사용자 결정

각 후보를 다음 중 하나로 승인해야 합니다.

- **사실·분석 근거로 허용**: 적법한 본문 접근과 분석·요약 권한이 확인된 경우
- **조사 단서로만 허용**: 사건 탐색은 가능하지만 공개 Wiki의 사실 근거로는 쓰지 않는 경우
- **보류**: 권한·접근·신뢰 기준을 더 확인할 때까지 사용하지 않는 경우

관련 문서: [[Home]], [[LLM-Wiki-Plan]], [[Methodology]], [[SCHEMA]], [[log]].
