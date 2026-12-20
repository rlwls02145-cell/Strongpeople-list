# 강한사람들 마케팅 자료 웹 (GitHub Pages)

(주)강한사람들의 단가표·채널 리스트·상품 안내·레퍼런스·가이드를 **고정 링크 웹페이지**로 배포하는 저장소입니다.
원본 시트·노션은 내부에서 계속 쓰고, 고객·아웃바운드에 보내는 링크는 이 저장소의 페이지만 씁니다.

- 배포 주소: <https://rlwls02145-cell.github.io/Strongpeople-list/>
- 배포: `main` 브랜치에 push → GitHub Pages 자동 빌드(보통 1분 이내)
- 저장소: `rlwls02145-cell/Strongpeople-list` (PUBLIC)

---

## 1. 페이지 목록

| 페이지 | 역할 | 주요 내용 |
| --- | --- | --- |
| `products.html` | **전체상품 안내 카탈로그** | 상단 강점 3 · 주력 6종 · 추가 상품 18종 · 패키지 4종 · 진행 안내/정책 |
| `index.html` | **핫딜·커뮤니티 단가표** | 카페 핫딜 49 + 커뮤니티 핫딜 81 + 일반배포 39 = 총 169채널 |
| `press.html` | **언론사 매체 단가표** | 11개 업종 · 116개 매체(264개 지면) |
| `cafe.html` | **카페 총정리 리스트** | 3,000개+ · 업종 11분류 · VIP/VVIP/핫딜 탭 · 발행 가능 여부 |
| `sns-products.html` | **SNS 상품 안내** | 파워페이지 8종 · 188개 채널 탐색기 · SNS 상품 13종 |
| `references.html` | **대표 레퍼런스** | 카페 346 · 핫딜 112 · 스레드 15 (업종별·글 유형별 필터) |
| `guide.html` | 하위 자료 — **가이드·양식·예시** | 카페 일반형/SNS확장형, 상위노출·블로그, 체험단, 보도자료 양식과 실제 예시, 원고 예시, 보고 양식, 핫딜 예시, 당근 가능지역 173곳, 제안서 PDF 3종 |
| `references-extra.html` | 하위 자료 — **상위노출·블로그·언론 레퍼런스** | 블로그 배포 30건·언론 기사 22건 실제 링크, 지식인/블로그 상위노출 사례 |
| `package-hotdeal.html` | 하위 자료 — **핫딜 패키지 안내** | 리뷰 작업 + 사전 배포 구성, 서비스 조건, 진행 조건 |
| `proposal.html` | **아웃바운드 맞춤 제안서 5종** | `?type=1` 통합 · `2` 핫딜 특가 · `3` 병의원 · `4` 대행사 · `5` 인스타·SNS (기본값 `1`) |

> `_unified_index.html`은 과거 통합 시안 백업입니다. **수정·삭제·링크 연결 금지.**

---

## 2. 하위 자료 링크 매핑 (옛 시트·노션 → 웹)

`products.html` 안의 버튼은 아래 웹페이지로 연결됩니다. 옛 `docs.google.com` / `notion.site` 링크는 남아 있지 않습니다.

| 원본 | 지금 연결되는 곳 |
| --- | --- |
| 카페 리스트 시트 | `cafe.html` |
| VIP / VVIP 카페 리스트 시트 | `cafe.html?tab=vip` · `cafe.html?tab=vvip` |
| 커뮤니티 단가 시트 | `index.html` |
| 언론사 가격안내·매체 리스트 시트 | `press.html` |
| 인스타 채널리스트 노션 | `sns-products.html` |
| SNS 상품 상세의 노션 원본(카페바이럴 레퍼런스·지면 인사이트·패키지/운영/상위노출/체험단 안내 등) | `references.html?tab=cafe` · `references.html?tab=thread` · `products.html` · `products.html#options` · `guide.html#rank` · `guide.html#blog` |
| 카페 바이럴 레퍼런스 노션 | `references.html?tab=cafe` |
| 카페 핫딜 / 커뮤니티 핫딜 레퍼런스 노션 | `references.html?tab=hotdeal` |
| 지식인 상위노출 레퍼런스 노션 | `references-extra.html?tab=jisin` |
| 블로그 상위노출 레퍼런스 노션 | `references-extra.html?tab=blogrank` |
| 블로그 일반배포 레퍼런스 노션 | `references-extra.html?tab=blogdist` |
| 언론홍보 레퍼런스 노션 | `references-extra.html?tab=press` |
| 당근 레퍼런스 노션 | `references-extra.html?tab=danggeun` (원본이 비어 있어 사유 안내) |
| 카페 가이드라인 시트 2종 | `guide.html#cafe` · `guide.html#cafe-sns` |
| 상위노출/블로그 가이드라인 시트 | `guide.html#rank` · `guide.html#blog` |
| 보도자료 작성 요청서 시트 | `guide.html#press` |
| 원고 예시본 문서 3종 | `guide.html#copy` |
| 보고서 양식 문서 | `guide.html#report` |
| 핫딜 가이드라인 작성예시 노션 | `guide.html#hotdeal` |
| 당근 가능지역 문서 | `guide.html#danggeun` |
| 제안서 문서 3종 (폐지) | 옛 PDF 카드는 `guide.html`에서 삭제함(2026-12-14). 제안서는 `proposal.html?type=1~5`를 쓴다. `assets/proposals/*.pdf`는 이미 공유된 링크용으로 파일만 둔다 |
| 핫딜 패키지 노션 | `package-hotdeal.html` |

---

## 3. 공통 규칙

- **주소**: 서울 영등포구 당산로 49길 22 현대리버사이드 2층 (당산역 도보 3분)만 표기. 김포 본사 주소는 쓰지 않음.
- **이메일**: `@strongpeople.co.kr`만 사용. `@strongpeople-ad.com` 표기 금지.
- **대표번호**: 1800-9014.
- **고객용 모드**: `?client=1`로 열면 배지가 붙고, 상단 네비·본문 링크에 `client=1`이 전파됩니다. 새 페이지를 추가하면 각 페이지 하단 `PAGE` 정규식에 파일명을 추가해야 전파됩니다.
- **디자인 톤**: 다크 네이비(`#07172A`) + 아이보리(`#F7F4EE`) + 액센트 블루(`#1E4FD8`). 다크 모드 자동 대응.
- **문장**: `word-break: keep-all` 유지. 줄바꿈은 의미 단위로만. (자세한 기준은 `CLAUDE.md`)

---

## 3-1. 공통 자산

`assets/site.css` · `assets/cta.js`(9개 페이지), `assets/editorial.css`(소개서·하위 6종). 설명은 `CLAUDE.md` 3-0.

## 4. 데이터와 갱신

- **자동 반영**: GitHub Actions `sync-sheets`(매일 12:00 KST, Actions 탭에서 수동 실행 가능). 시트에서 바뀐 칸만 웹에 옮긴다.
- **시트 수정 즉시 반영**: 두 시트(`카페리스트`·`언론사`)를 고치면 Apps Script(`apps_script_Code.gs`, 독립형 프로젝트 「강한사람들 단가표 자동 동기화」)의 installable `onEdit` 트리거가 90초 디바운스 후 `sync-sheets.yml`을 `workflow_dispatch`로 실행한다. 토큰은 그 프로젝트의 스크립트 속성 `GH_TOKEN`(대상 저장소 한정 fine-grained PAT, Actions: Read and write)에만 둔다.
- **카페 발행 피드(2026-12-15)**: `data/cafe_feed.json` — 주간 `발행이력` + 야간 담당자 8탭에서 최근 30일 유효 URL을 뽑아 3개월 창으로 유지한다. 앱스크립트 `CafeFeed.gs`(같은 프로젝트)의 `syncCafeFeedToGitHub`가 **매주 월요일 09시대**에 돌며 Contents API로 직접 커밋한다(변경 없으면 커밋 안 함, 기존 건수의 75% 미만이면 중단). 이 경로 때문에 그 프로젝트의 `GH_TOKEN`은 **Contents: Read and write**까지 갖고 있다.
- **추천 자동 집계**: 실집행 시트 2종(카페 `발행이력` D열 · 핫딜 `핫딜 일자별 정리` L열)에서 **누적 20건 이상** 채널을 같은 Apps Script가 집계해 `sync-recommended.yml`을 부르고, 워크플로가 `assets/recommended.json`에 **추가만** 한다(한 번 들어간 추천은 빠지지 않음). 카페→`cafe.html` `⭐ 자주 쓰는 카페`(`cafeList`), 핫딜→`index.html` 추천 뱃지(`cafe`·`commHotdeal`·`commGeneral`). 앱스크립트가 90초 디바운스 `onEdit` + **매일 12:20 KST**에 돌린다(패킷 소모 0원).
- **인스타 팔로워**: 같은 워크플로가 `followers.json`을 갱신. 저장소 Settings → Secrets에 `IG_ACCESS_TOKEN`, `IG_USER_ID`를 넣어야 동작(없으면 건너뜀).
- **레퍼런스**: `references_data.json` (자동 동기화 대상 아님, 새 건은 덧붙이기만).

| 파일 | 쓰는 페이지 | 갱신 방법 |
| --- | --- | --- |
| `data.json` | `index.html` | `tools/refresh.py` (sync-sheets 워크플로) |
| `press_data.json` | `press.html` | `tools/refresh.py` |
| `cafe_data.json` | `cafe.html` | `tools/refresh.py` |
| `assets/recommended.json` | `index.html`·`cafe.html` | `tools/sync_recommended.py` (sync-recommended 워크플로, 앱스크립트 집계) |
| `data/cafe_feed.json` | (레퍼런스 동기화용 데이터) | 앱스크립트 `CafeFeed.gs`의 `syncCafeFeedToGitHub` (매주 월요일 09시대, 발행이력 3개월) |

```bash
python3 tools/refresh.py          # press_data.json / cafe_data.json 재생성
python3 tools/refresh.py --push   # 재생성 후 GitHub 반영
```

- 시트는 공개 읽기(`gviz` CSV / `htmlview`)로 수집합니다. 분당 호출 제한(429)에 걸리면 잠시 뒤 다시 실행하세요.
- `cafe_data.json`의 발행 가능 여부는 원본 시트에서 매일 11:30 갱신됩니다. 그 뒤에 `refresh.py`를 돌리면 최신 상태가 반영됩니다.
- `cafe_data.json` 구조: `cafes`는 배열의 배열입니다. `[0]` 카페명 · `[1]` URL · `[2]` 업종 인덱스(`c1s`) · `[3]` 2차 분류 · `[4]` 지역 · `[6]` 회원수 · `[7]` 랭킹 인덱스(`ranks`) · `[8]` 활성화 · `[9]` 발행 가능 · `[10]` 핫딜 게시판 · `[11]` 새싹 가능 · `[12]` VIP · `[13]` VVIP · `[14]` 금지 사항 · `[15]` 진입 불가 · `[17]` 비실명 · `[18]` 링크 삽입 · `[20]` 탭 인덱스 배열.

---

## 5. 검수

- PC 1440×900 / 모바일 390×844에서 콘솔 에러 0, 가로 넘침 0, 어색한 줄바꿈 0을 확인합니다.
- `products.html`은 주력 6종 카드·추가 상품 18종·패키지 4종·상세 시트의 모든 버튼과 하위 링크를 전수 클릭해 404·오매칭이 없는지 봅니다.
- `cafe.html`은 PC 표 렌더, 더 보기 버튼이 없는지, 업종 탭과 VIP/VVIP 중복 노출, `?tab=vip`·`?tab=vvip` 동작을 확인합니다.
- 검수 스크린샷은 `work/shots_products_v8/`, `work/shots_cafe_v8/`에 저장합니다.
