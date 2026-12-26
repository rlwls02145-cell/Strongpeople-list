# 레퍼런스 전수조사 트랙 C: 소비 페이지 13개 (2026-12-26)

**결론: 19개 주소를 PC 1440·모바일 390으로 38회 열었고 페이지 오류·4xx·깨진 이미지·가로 넘침은 0건입니다(staff-cafe는 외부 호출을 막고 확인).**
**고칠 것은 6건입니다. 가장 급한 것은 ① 병의원 제안서 사례가 첫 화면 약속과 어긋남 ② 블로그 건수 61 대 41 ③ 블로그·언론 하드코딩 링크가 자동 점검 밖인 것입니다.**
**대표 사례 6건(`cases.js`)은 URL·수치가 `references_data.json`과 맞습니다(3.2만 건은 데이터 `m` 값). 운영 파일은 고치지 않았습니다.**

## 1. 기준 수치 (`references_data.json`, 배포본과 저장소 동일)

| 탭 | 데이터 행 | references.html 화면 | references-opus.html 화면 | 판정 |
|---|---|---|---|---|
| 카페 | 610 (19묶음) | 610 | 610 (질문 206·정보 220·후기 184) | 일치 |
| 핫딜 | 389 (11) | 389 | 389 | 일치 (CLAUDE.md §4의 "390"은 옛 값) |
| 스레드 | 63 (5) | 63 | 63 | 일치 |
| 당근 | 25 (1) | 25 | 25 | 화면 일치, 초기 HTML은 0 |
| 인스타 | 16 (3) | 탭 36 · 목록 12채널 | 36 | 초기 HTML은 8. 카드·릴스는 하드코딩 |
| 블로그 | 41 (블로그 40 + 언론 PR 1) | **61** | **41** | **불일치** |
| 언론 | `press_articles.json` | 150 | 150 | 일치 |

피드: `data/cafe_feed.json` 14,733건 + `cafe_feed_archive.json` 2,778건, URL 중복 제거 17,511건. `references.html:1242`의 "16,000건+"는 이 범위 안입니다.

## 2. 파일별 교차검증

| 파일 | 읽는 원본 | 하드코딩 수치 대조 | 실화면 |
|---|---|---|---|
| `assets/cases.js` | 없음(6건 내장) | URL 6/6 데이터에 있음, 수치 일치 | 페이지를 통해 렌더 확인 |
| `guide.html` | `references_data.json`/`press_articles.json`(`:1591`), `cases.js`(`:1676`) | 예시 1건(카페·스레드·핫딜) 일치 | 선택 화면 + cafe·thread·hotdeal 정상 |
| `hotdeal-opus-final.html` | `references_data.json`(`:793`), `data.json` | 167곳 = 49+80+38 일치. "129곳 1+1"은 산식 [미확인] | 정상, 분류 버튼 클릭 오류 0 |
| `products.html` | `references_data.json`(`:2607`), `cases.js`로 만든 카드 2건 | 3,000개+ (데이터 3,088), 언론 116, 상품 24 일치. 크몽 4,418·1,070·98%는 원본 대조 [미확인] | 정상 |
| `proposal-codex-t1.html` | `products.html`·`references_data.json`을 런타임에 읽음(`:1226`,`:1248`) | 3,000+, 221만 | 정상, 드롭다운 전환 오류 0 |
| `proposal-in-1.html` | `cases.js` | 사례 6건 동일, 49+118=167, 106곳, 221만 일치 | 정상. `#main` 대상 없음(F5) |
| `proposal-in-3.html` | `cases.js` | in-1과 게시물 URL 집합·사례 동일 | 정상. `#main` 대상 없음(F5) |
| `proposal-v2.html` | `cases.js` | 게시물 URL 4/4 데이터에 있음, 3,000개+·167곳 일치 | type=1 정상 |
| `proposal.html` | `references_data.json`(`:2355`), `cases.js` | 팔로워 8곳 = `followers.json`, 49+118=167 | type 1·2·3·5 사례 DOM 6건, 4는 `proposal-agency`로 이동 |
| `references-opus.html` | `references_data.json`·`press_articles.json`·`followers.json` | 합계 1,314 = 탭 합 | 7개 탭 전환 정상 |
| `references.html` | `references_data.json`·`data.json`·`press_articles.json` + 내장 `EXTRA`(`:730`) | 1번 표 참조 | 7개 탭 전환 정상 |
| `sns-products.html` | `references_data.json`, `cases.js`, `followers.json` | 221만·106곳·대표 8곳 일치. 게시물 URL 4건은 데이터 밖(인스타 4개) | 정상. 메뉴 뷰 전환 [미확인] |
| `staff-cafe.html` | `data/cafe_feed.json`+`references_data.json`(`:1589`), 버튼 시 archive(`:1615`), `cafe_data.json`, 사내 API | 레퍼런스 건수 하드코딩 없음 | 외부 호출 차단 상태로 화면만 확인 |

`proposal.html` ↔ `references.html` ↔ `proposal-in-1·3`: 대표 사례 6건의 URL·수치 불일치 0건입니다.
내부 링크: staff-cafe를 뺀 점검 대상 11개 주소에서 깨진 `.html` 경로 0건, `client=1` 누락 0건입니다(쿼리의 탭 값까지 전부 눌러 보지는 않았습니다).

## 3. 발견 사항

| ID | 심각도 | 내용 | 근거 | 제안 |
|---|---|---|---|---|
| F1 (type=3, 별도 승인) | 높음 | 첫 화면은 "병원 이름을 붙인 안내글만 올립니다"인데 바로 아래 "실제로 올라간 글" 3건은 자동차 선팅 질문글(그랜저), 당근 "출근길 신호대기중 추돌사고", 당근 "치과 추천좀해주세요"(데이터상 댓글 작업)입니다. 병원 안내글로 보이는 예시가 없고 첫 건은 병의원도 아닙니다(원문 본문은 열지 않음). | `proposal.html:1378`, `:2343`; `proposal_type3_cases_1440.jpg` | 병원명이 붙은 안내글 예시로 교체하거나 구역 설명을 수정 |
| F2 | 높음 | 블로그 배포가 `references.html` 61건, `references-opus.html` 41건입니다. 차이는 `references.html`에만 있는 `EXTRA` 링크입니다. | `references.html:636`, `:730`, `:794` | 정본을 하나로 정하고 `references_data.json`에 합치기 |
| F3 | 높음 | `EXTRA`의 블로그·언론 링크는 매일 도는 `check_links.py` 대상이 아닙니다(이 스크립트는 `references_data.json`을 검사). 삭제돼도 자동으로 빠지지 않습니다. | `references.html:728-730`, `tools/check_links.py:3,7` | F2와 함께 데이터 파일로 이동 |
| F4 | 중간 | 인스타 카드뉴스·릴스는 데이터에 4+4건이 있는데 `references.html`이 내장 2+2건으로 덮어씁니다. 데이터를 고쳐도 화면이 안 바뀝니다. | `references.html`의 `var CARD`/`var REEL` | 데이터와 화면 중 정본 지정 |
| F5 | 중간 | `proposal-in-1·3`에는 `<main id="main">`이 없어 "본문으로 바로가기"와 상단 로고 링크가 갈 곳이 없습니다. | `proposal-in-1.html:652,656`, `proposal-in-3.html:652,656` | `tools/build_inbound.py`에서 `main` 감싸기 유지 |
| F6 | 낮음 | 초기 HTML 숫자가 최종값과 다릅니다(당근 0→25, 인스타 8→36). CLAUDE.md §3의 깜빡임 방지 규칙과 어긋납니다. | `references.html:634-635` | 초기값 갱신 |

참고(결함 아님):
- `products.html:1429`의 블로그 예시 링크 1건은 `references_data.json`에 없어 자동 점검을 받지 않습니다.
- 배포본과 저장소 HEAD는 `cases.js`·`references_data.json`이 같습니다. HTML 크기 차이는 표본 5개 파일 비교에서 Cloudflare의 이메일 보호·분석 스크립트 삽입이었습니다(나머지 7개 HTML은 크기 차이만 확인).

## 4. 캡처
`tmp/audit_ref_shots/`
- 첫 화면: `<페이지>_1440.jpg`, `<페이지>_390.jpg`
- 탭: `references_tab_{hotdeal,thread,blog,press,danggeun,insta}_1440.jpg`
- 병의원: `proposal_type3_cases_1440.jpg`, `proposal_type3_full_1440.jpg`
- 원자료: `live_result.json` (로컬에만 있음. 웹 주소가 커밋 훅의 도메인 차단에 걸려 커밋에서 제외)

## 5. [미확인]
- 외부 원문 링크가 지금 열리는지(카페·핫딜·스레드·블로그·언론·인스타 전부). 이번에는 열지 않았습니다.
- `sns-products.html` 7개 메뉴 뷰, `products.html` 패키지 탭·상세 창, `guide.html` 작성 폼과 blog·press·cafe-sns·danggeun 상품.
- 모바일 390의 탭·드롭다운 조작(모바일은 로드·스크롤·접힘 펼침만 확인).
- `proposal-v2.html` type 2·4·5, `source=inbound` 변형.
- `staff-cafe.html`의 조회·검색·시트 반영·아카이브 버튼(사내 API를 일부러 차단, 콘솔의 ERR_FAILED는 그 차단 때문).
- 390 캡처를 전부 눈으로 보지는 않았습니다(수치 측정 + 일부 열람).

## 6. 완료 보고
- **바뀐 내용**: 이 보고서와 캡처 폴더만 추가했습니다. 운영 HTML·JS·CSS·JSON 수정은 없습니다.
- **알아둘 점**: F1은 병의원 화면이라 별도 승인이 필요합니다. 점검에 쓴 임시 `.py` 파일은 삭제 명령이 거부돼 `tmp/audit_ref_shots/`에 남아 있고 커밋에서는 뺐습니다.
- **클로드 판단의 추가 업그레이드 점검**(승인 전 미반영): `live_check.py`에 "탭 건수 = 데이터 건수" 검사를 넣으면 F2·F4·F6 같은 어긋남이 배포 직후 잡힙니다.
