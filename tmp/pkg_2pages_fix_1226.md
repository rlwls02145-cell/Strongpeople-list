# 인스타 카테고리 패키지 기준 표기 교정 (2026-12-26)

결론: `페이지 1개 기준`을 `2곳 묶음 기준`으로 교정했고 배포까지 끝냈습니다. 커밋 4153cb6, live_check --render PASS, 화면·코드의 옛 문구 0건. 대표님이 하실 일은 없습니다.

## 체크리스트
| ID | 항목 | 파일:줄번호 | SHA | 판정 |
|---|---|---|---|---|
| 1 | SNS 상품 안내 문구 | sns-products.html:1426 | 4153cb6 | [O] |
| 2 | 인스타 제안서 #budget 화면 문구 | tools/proposal_variants/insta_budget.html:5 | 4153cb6 | [O] |
| 2 | 카톡 복사 문구 생성 | tools/build_proposals.py:188 | 4153cb6 | [O] |
| 2 | 생성본 4종(각 18곳) | proposal-insta.html · proposal-inbound-insta.html · proposal-opus-insta.html · proposal-opus-inbound-insta.html : 576, 581-585, 587, 591-595, 597, 601-604, 606 (b8361e5 반영 후 줄번호) | 4153cb6 | [O] |
| 3 | 전수 검색(1개 기준·1개 페이지 기준) | 화면·코드 0건 (DECISIONS.md의 폐지 기록 1줄만 남음) | 4153cb6 | [O] |
| 4 | 재빌드·build_proposals --check·live_check --render·main 푸시 | - | 4153cb6 | [O] |
| 5 | 결과표 | tmp/pkg_2pages_fix_1226.md | 다음 커밋 | [O] |

## 라이브 실측 (새 문구 / 옛 문구 건수)
| 페이지 | 2곳 묶음 기준 | 옛 문구 |
|---|---|---|
| proposal-insta.html | 18 | 0 |
| proposal-inbound-insta.html | 18 | 0 |
| proposal-opus-insta.html | 18 | 0 |
| proposal-opus-inbound-insta.html | 18 | 0 |
| sns-products.html | 1 | 0 |

## 바뀐 내용
- 위 표의 문구만 바꿨고 금액은 그대로입니다. DECISIONS.md에 결정 1줄을 추가했습니다.
- build_inbound.py도 돌렸습니다. proposal-in-1·3은 내용 변화가 없어 커밋하지 않았습니다.
- 작업 중 다른 창의 커밋 b8361e5(묶음 계산기)가 올라와 그 위에 얹었습니다. 합친 상태로 live_check --render PASS, build_proposals --check 종료 코드 0을 확인했습니다.

## 알아둘 점
- sns-products.html:1426은 "2곳 묶음 기준이며, 2개 이상 묶으면 크로스 할인"으로 읽힙니다. 고객이 패키지 값에서 추가 할인이 또 되는 것으로 볼 수 있습니다. 지시 범위 밖이라 고치지 않았습니다.

## 클로드 판단의 추가 업그레이드 점검 (승인 전 미반영)
- 위 문장을 "가격은 2곳 묶음 기준입니다. 낱개 페이지를 2곳 이상 묶을 때는 크로스 할인이 적용됩니다."처럼 나누는 안. 실제 할인 적용 조건 확인이 먼저입니다.
