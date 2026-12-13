# CLAUDE.md — 강한사람들 마케팅 자료 웹 작업 규칙서

이 문서는 이 저장소(`work/Strongpeople-list/`)를 이어서 작업하는 사람·AI(클로드 코드)가 **먼저 읽고 그대로 따라야 하는 정본 규칙**입니다.
규칙과 기존 코드가 충돌하면 이 문서를 기준으로 판단하고, 바꾼 내용은 이 문서에도 반영합니다.

---

## 0. 프로젝트 한 줄 요약

(주)강한사람들의 단가표·채널 리스트·상품 안내·레퍼런스·가이드를 **고정 링크 GitHub Pages 웹**으로 제공한다.
원본 구글시트·노션은 내부 관리용으로만 쓰고, **고객·아웃바운드에 보내는 링크는 이 저장소의 페이지만** 쓴다.

- 배포: `https://rlwls02145-cell.github.io/Strongpeople-list/`
- 브랜치: `main` push → Pages 자동 빌드

---

## 1. 절대 규칙 (어기면 되돌린다)

1. **주소는 당산역 사무실 하나만**
   - `서울 영등포구 당산로 49길 22 현대리버사이드 2층 (당산역 도보 3분)`
   - **김포 본사 주소 표기 금지**, 그 외 지사·옛 주소도 쓰지 않는다.
2. **이메일은 `@strongpeople.co.kr`만**
   - 담당: `wkdwltjs26@strongpeople.co.kr`(네이버·검색·언론), `qkrwl6309@strongpeople.co.kr`(인스타·SNS)
   - **`@strongpeople-ad.com` 표기 금지**(연결 계정에 남아 있어도 페이지에는 쓰지 않는다).
   - 대표번호 `1800-9014`, 카카오톡 채널 `https://pf.kakao.com/_dMQyG`.
3. **고객용 모드(`?client=1`)를 깨지 않는다**
   - `?client=1`이면 `html.client` 클래스가 붙고 배지가 보이며, 페이지 안의 내부 링크에 `client=1`이 자동 전파된다.
   - 각 페이지 하단 스크립트의 `PAGE` 정규식에 **모든 페이지 파일명**이 들어 있어야 한다.
     현재: `index|press|cafe|products|sns-products|references|references-extra|guide|package-hotdeal|proposal`
   - 새 페이지를 만들면 이 정규식을 **모든 페이지에서** 같이 고친다.
4. **`_unified_index.html`은 절대 건드리지 않는다** (과거 통합 시안 백업, 링크 연결 금지).
5. **옛 구글시트·구글문서·노션 링크를 새로 넣지 않는다**
   - 하위 자료는 이미 `guide.html` / `references-extra.html` / `package-hotdeal.html` / 기존 6종 페이지로 전환되어 있다. (`README.md`의 매핑표 참고)
   - 예외: 원본 노션은 내부 관리용으로만 존재하며 페이지에 링크하지 않는다.

---

## 2. 카피 규칙 (가장 중요)

### 2-1. AI 티(AIT) 금지 & 스레드 인기글 20개 실측 학습 (필수)

설명조·상투어·응대 문투를 쓰지 않는다. 카피를 새로 쓰거나 고칠 때는 **반드시 실제 스레드(`threads.com`) 인기글·바이럴 글 20개 이상을 먼저 검색·수집해 공통점(첫 줄에서 시선을 끄는 약간 자극적이고 도발적인 훅, 짧은 호흡, 구어체 + 약간의 공손함, AI 티 0%)을 추출한 뒤** 그 패턴대로 쓴다.

**금지 예시**
- `광고비만 태우고 남는 게 없다면, 대개 채널을 잘못 고른 탓입니다. 지금 실제로 매출이 나가는 것들만 단가 그대로 적었습니다.`
- `가격 깎으면 마진 날아갑니다. 지금 안 사면 손해 첫 3줄부터 잡아야 완판나요.`
- `목적만 알려주시면 어떤 걸 몇 건 해야 하는지까지 맞춰드립니다.`
- `~해드립니다`, `~하실 수 있습니다`, `전문가가 함께합니다`, `최상의 결과를 약속드립니다` 같은 응대 문투
- `단골 추천식 스토리`, `차별화된 시너지`, `원스톱 토털 솔루션` 같은 번역투·추상어

**좋은 예시 (실제 적용 중)**
- `상세페이지 다 읽고 사는 사람 없습니다.` / `결제 직전에 네이버 쳐보고, 댓글 세 개 보고 결정하죠.`
- `핫딜은 첫 세 줄에서 끝납니다.` / `가격표부터 붙이면 그냥 광고로 읽히고, '나 이거 사려고요'가 먼저 보여야 클릭이 붙습니다.`
- `돈 쓴 만큼 안 나오면, 대개 채널이 문제입니다.` / `지금 실제로 매출이 나가는 채널만 골라서, 단가 그대로 적었습니다.`
- `기획은 A사, 촬영은 B사, 광고 집행은 또 다른 곳.` / `중간에서 전달만 하다 일정이 먼저 밀립니다.`
- `담당자 한 명이 수십 곳을 맡으면 남는 건 빠른 답장뿐입니다.`

**쓸 때 판단 기준**
- 첫 문장은 결론·불편·손실 중 하나로 바로 들어간다. 인사말·배경 설명으로 시작하지 않는다.
- 한 문장은 20~40자 안쪽. 길어지면 끊는다.
- 고객이 실제로 하는 말(검색·댓글·가격·일정)을 소재로 쓴다. 추상 명사보다 장면.
- 공손함은 마지막 한 줄 정도만. 전체를 존댓말 설명문으로 만들지 않는다.

### 2-2. 의미 단위 줄바꿈 (필수)

- 금지: `지금 실제로 매출이 나가는 / 것들만 단가가 그대로 적었습니다`, `결제 직전 네이버에 쳐본 / 댓글 3개 보고 결정하죠`
- 허용: 문장 단위로 끊기
  ```
  상세페이지 다 읽고 사는 사람 없습니다.
  결제 직전에 네이버 쳐보고, 댓글 세 개 보고 결정하죠.
  ```
- 구현
  - 공통: `body { word-break: keep-all; overflow-wrap: break-word; }`
  - 카드형 카피: JS 문자열의 `\n`을 `<br>`로 변환해 렌더 (`esc(hook).replace(/\n/g,'<br>')`)
  - 폭이 좁은 카드에서 단어가 쪼개지면 `keep-all` 확인 + 카드 폭/폰트 크기 조정. `<br>`를 남발해 문장을 토막 내지 않는다.
  - 모바일(390px)·PC(1440px) 양쪽에서 실제 화면을 보고 판단한다.

---

## 3. 페이지 구조와 역할

| 파일 | 역할 | 구조 핵심 |
| --- | --- | --- |
| `products.html` | 전체상품 안내 카탈로그(브로셔) | 상단 **강점 3**(기획·촬영→확산 / 동시 100업체 정원제 / 실행팀 직접 대면) → **주력 6종** 카드 → **실전 옵션 17행** → **패키지 4종** → 진행 안내·정책 → 상세 시트(한 스크롤) |
| `index.html` | 핫딜·커뮤니티 단가표 | PC 3단 독립 스크롤(카페 핫딜/커뮤니티 핫딜/일반배포), 등급명 없이 **금액 배지 + 금액 버튼 필터**, `data.json` 사용 |
| `press.html` | 언론사 매체 단가표 | 11개 업종 탭, 원고 작성 요청 토글(+20,000원), 261개 매체, `press_data.json` 사용 |
| `cafe.html` | 카페 총정리 리스트 | **PC/모바일 레이아웃 분리**, **36개 제한·더 보기 없음(전체 청크 렌더)**, **업종 11탭 + VIP/VVIP/핫딜 탭(업종과 중복 노출)**, `?tab=vip` · `?tab=vvip` · `?tab=cat-N` 지원, `cafe_data.json` 사용 |
| `sns-products.html` | SNS 상품 안내 | 파워페이지 8종 · 188개 채널 탐색기 · SNS 상품 13종 |
| `references.html` | 대표 레퍼런스 | 카페 356 / 핫딜 124 / 스레드 15, `?tab=cafe|hotdeal|thread`, `?type=정보형|질문형|후기형`, `?group=병의원` |
| `guide.html` | 가이드·양식·예시 | `#cafe` `#cafe-sns` `#rank` `#blog` `#press` `#copy` `#report` `#hotdeal` `#danggeun` `#proposal` |
| `references-extra.html` | 상위노출·블로그·언론 레퍼런스 | `?tab=blogdist|press|jisin|blogrank|danggeun` |
| `package-hotdeal.html` | 핫딜 패키지 안내 | 리뷰 작업 + 사전 배포, 서비스 조건, 진행 조건 |
| `proposal.html` | 아웃바운드 맞춤 제안서 5종 | `?type=1` 통합 · `2` 핫딜 특가 · `3` 병의원 · `4` 대행사 · `5` 인스타·SNS(기본 `1`). 유형 전환은 `?preview=1`일 때만 **상단바 바로 아래 얇은 서브바**로 노출. 본문은 `<details>` 접이식 — 모바일(≤899px) 기본 접힘 / PC(≥900px) `data-pc-open`는 기본 펼침. 카드 안쪽 `.mini-tg`(자세히)는 PC·모바일 모두 기본 접힘. **사용자가 누른 토글 상태는 `localStorage`(`sp.proposal.toggles.v2`)에 유형별로 저장**해 새로고침·유형 이동 뒤에도 유지. 상단 점프 칩(`#t1-weapon` 등)은 접힌 토글을 열고 이동. 표지 바로 아래 `무료 샘플 1건 받기` 퀵 버튼(type=4는 대행사 테스트 물량 카톡) |
| `proposal-1~5.html` | 카톡·메일 링크 미리보기 진입점 | 유형별 `title`·`og:title`·`og:description`만 갖는 얇은 페이지. 접속하면 `?client=1`·`?preview=1` 등 쿼리를 그대로 넘겨 `proposal.html?type=N`으로 즉시 이동(JS `location.replace` + meta refresh 폴백). 본문은 갖지 않는다 |

### 3-0. 공통 자산 (`assets/`)

| 파일 | 연결 | 역할 |
| --- | --- | --- |
| `site.css` | 9개 페이지 전부 | 의미 단위 줄바꿈 보강, 끝 지점 CTA·떠 있는 상담 버튼 모양 |
| `grades.js` | `cafe`·`products` | 카페 등급 4종 구성 예시(○○ 표기, "실제 게시글 아님" 문구 유지) |
| `cta.js` | 9개 페이지 전부 | `index`·`press`·`cafe` 끝 CTA 삽입(문구는 파일 안 `COPY`), 하단 바 없는 페이지의 상담 버튼, 가운뎃점 뒤 줄바꿈 방지 |
| `editorial.css` | 소개서·하위 6종 | 샘플 홈페이지 톤(먹색·아이보리·명조 제목). `index`·`press`·`cafe`에는 연결하지 않는다 |
| `img/insights/` | `proposal.html` | 인스타 게시물 인사이트 실물 캡처 10장(`insight-01~10`). type=1·2·5·4 갤러리에서 쓰고 **type=3에는 넣지 않는다**. 캡처는 **하단 숫자 영역(조회·도달·좋아요·댓글·공유·저장·프로필 방문)을 자르지 않고**, 브랜드 로고·상호·계정 핸들 영역만 18px 블록 모자이크한다(`tools/mosaic_insights.py`로 좌표 관리(원본 덮어쓰기, 되돌리면 `git checkout -- assets/img/insights/`)). 제3자 댓글·핸들이 그대로 보이는 캡처는 넣지 않는다 |

- **상단 메뉴**: 9개 페이지 모두 `.spnav` 8칸(핫딜·커뮤니티/언론사/카페 총정리/전체상품/SNS 상품/레퍼런스/가이드/카톡 상담) 고정. 1100px 이하는 4×2. 항목을 바꾸면 9개 파일을 함께 고친다.

- **끝 CTA 는 화면 전체 폭 띠**(`.spband`, `cta.js`가 위치를 맞춘다).
- **목록을 자르지 않는다**: `더 보기` 버튼·접힌 목록·세로 스크롤 상자를 넣지 않는다. (예외: `proposal.html`의 편집 섹션은 위 표대로 `<details>` 접이식을 쓴다)
- **분류 줄은 PC·모바일 모두 드롭다운**: `cta.js`의 `TARGETS`에 컨테이너를 등록하면 `<select>`가 붙는다. 가로로 늘어놓는 분류 버튼 줄을 새로 만들면 반드시 등록한다.
- **카페 표기**: 3,076곳을 하나의 기준으로 보여 준다. `바로 발행`·`요청 시 진입` 같은 구분과 부분 개수(1,090 등)는 화면에 넣지 않는다. 새싹 배지·필터도 쓰지 않는다.
- **상품 상세 바로 열기**: `products.html#v=상품id` (예: `#v=up_convert`).

- **인스타 팔로워**: `followers.json`이 화면 값보다 우선한다(`sns-products.html`). `tools/update_followers.py`가 `sync-sheets` 워크플로에서 **인스타 공식 API**로만 갱신한다(프로필 화면 긁기 금지). Secrets `IG_ACCESS_TOKEN`·`IG_USER_ID`가 없거나 조회에 실패하면 기존 숫자를 유지한다. 계정 링크가 없는 채널(잇츠 23곳)은 갱신 대상이 아니다. 채널을 새로 넣으면 `followers.json`에도 추가한다.
- **맨 위로(↑) 버튼**은 `cta.js`가 9개 페이지에 붙인다.

- **문구 말투**: 담당 팀장이 고객에게 설명하듯 공손하고 담백하게, 사실·숫자·조건 위주로 쓴다. 훈계형("~하지 마세요"), 선언형("결국 ~"), 짧게 끊는 광고체, 추상어(전환율·최적화·인사이트·솔루션)는 쓰지 않는다.
- **레퍼런스 유형 바로 열기**: `references.html?tab=cafe&type=질문형|후기형|정보형`.

### 3-1. 하위 링크 매핑 (products.html → 웹)

| 원본 | 연결 |
| --- | --- |
| 카페 리스트 / VIP / VVIP | `cafe.html` · `cafe.html?tab=vip` · `cafe.html?tab=vvip` |
| 커뮤니티 단가 | `index.html` |
| 언론 가격안내 / 매체 리스트 | `press.html` |
| 인스타 채널리스트 | `sns-products.html` |
| 카페·핫딜 레퍼런스 | `references.html?tab=cafe` · `references.html?tab=hotdeal` |
| 정보공유형 레퍼런스 | `references.html?tab=cafe&type=정보형` |
| 전환형 레퍼런스 | `references.html?tab=cafe&type=질문형` |
| 고위험 업종 레퍼런스 | `references.html?tab=cafe&group=병의원` |
| 블로그 배포 / 언론 / 지식인 / 블로그 상위노출 | `references-extra.html?tab=blogdist|press|jisin|blogrank` |
| 가이드라인·작성예시·원고예시·보고서·핫딜예시·당근가능지역·제안서 | `guide.html#해당앵커` |
| 핫딜 패키지 | `package-hotdeal.html` |

> `products.html`의 `const L = {...}`가 이 매핑의 단일 출처다. 링크를 바꿀 때는 `L`만 고치고, 하드코딩된 URL을 새로 만들지 않는다.

---

## 4. 데이터 구조

### `cafe_data.json`
- `cafes`: 배열의 배열. `[0]` 카페명, `[1]` URL, `[2]` 업종 인덱스(`c1s`), `[3]` 2차 분류, `[4]` 지역, `[6]` 회원수, `[7]` 랭킹 인덱스(`ranks`), `[8]` 활성화, `[9]` 발행 가능, `[10]` 핫딜 게시판, `[11]` 새싹 가능, `[12]` VIP, `[13]` VVIP, `[14]` 금지, `[15]` 진입 불가, `[17]` 비실명, `[18]` 링크 삽입, `[20]` 탭 인덱스 배열
- `c1s`: 업종 11개 라벨, `ranks`: 랭킹 라벨, `tabs`: 원본 탭 목록
- `cafe.html`은 로드 시 `IDX`(카페 객체 → 원본 인덱스) 맵을 만들어 선택 상태를 관리한다.

### 그 외
- `data.json`: `cafe_hotdeal` 49 / `comm_hotdeal` 81 / `comm_general` 39 (합 169채널)
- `press_data.json`: `cats` 11 / `rows` 261
- `references_data.json`: `cafe` 356 · `hotdeal` 124 · `thread` 15 · `insta` 8. 새 건은 `tools/merge_references.py`로 **덧붙이기만** 한다.
- **시트 자동 반영**: `.github/workflows/sync-sheets.yml`(매일 12:00 KST + 수동)이 `tools/sync_sheets.py`를 실행한다. `tools/sheet_snapshot.json`과 비교해 시트에서 바뀐 칸만 반영하므로 웹에서 손으로 고친 값은 남는다.
- **시트 수정 즉시 실행**: 두 시트의 installable `onEdit` 트리거(Apps Script 독립형 「강한사람들 단가표 자동 동기화」, 코드는 `apps_script_Code.gs`)가 90초 디바운스 뒤 `sync-sheets.yml`을 `workflow_dispatch`로 부른다. 새 시트를 추가하거나 트리거를 다시 걸 때는 그 프로젝트에서 `setupTriggers()`를 실행한다.

---

## 5. 렌더·성능 규칙 (cafe.html)

- 목록은 **처음부터 끝까지 스크롤로 전부** 보여준다. `더 보기` 버튼·페이지 제한을 다시 넣지 않는다.
- 3,076행을 한 번에 붙이지 않는다. `CHUNK = 120` 단위로 `requestAnimationFrame`에서 이어 붙이고, 재렌더 시 `renderToken`으로 이전 작업을 취소한다.
- 표·카드는 동시에 만들지 않는다. 현재 보기 모드 하나만 렌더한다.
- `content-visibility: auto`를 행/카드에 적용해 스크롤 성능을 유지한다.
- PC(≥1024px)는 넓은 표, 모바일은 카드. `표/카드` 버튼으로 수동 전환.

---

## 6. 배포·검수 절차

1. 로컬에서 수정 → `git add` → `git commit` → `git push origin main`
2. 1분 뒤 Pages 반영 확인: 모든 페이지 HTTP 200
3. PC 1440×900 · 모바일 390×844에서 확인
   - 콘솔·페이지 에러 0
   - 가로 넘침 0 (`document.documentElement.scrollWidth <= innerWidth`)
   - 어색한 2줄 잘림·문장 중간 줄바꿈 0
4. `products.html`: 주력 6종 카드 / 옵션 17행 / 패키지 4탭 / 상세 시트의 모든 버튼·하위 링크 클릭 → 404·오매칭 확인
5. `cafe.html`: 표 렌더, 더 보기 없음, 업종 탭·VIP/VVIP 중복, `?tab=vip`·`?tab=vvip` 확인
6. 스크린샷: `work/shots_products_v8/`, `work/shots_cafe_v8/`
7. **완료 보고 필수 항목 (고정)**: 모든 검수·수정 작업이 끝날 때마다 사용자가 따로 묻지 않아도 마지막에 **"지금 상태에서 추가 업그레이드·개선할 부분이 더 없는지"**를 객관적으로 점검해, 있으면 우선순위별로 제안하고 없으면 "추가 업그레이드 필요 없음"으로 명시한다.

---

## 7. 자주 틀리는 것

- 새 페이지를 만들고 `PAGE` 정규식을 안 고쳐 `?client=1`이 끊기는 경우
- `products.html`의 `L`을 거치지 않고 URL을 직접 박아 넣는 경우
- 카피를 다듬다 문장을 `<br>`로 토막 내는 경우 (의미 단위인지 다시 확인)
- `cafe.html`에서 `D.flags.pub` 기본값(true) 때문에 VIP 탭이 비어 보이는 경우 → VIP/VVIP/핫딜 탭 선택 시 `pub`을 끄고, 업종/전체로 돌아오면 다시 켠다
- 김포 주소·`strongpeople-ad.com`이 템플릿에 남아 복사되는 경우

---

## 8. 원천 노션·구글시트 정본 주소 (내용 대조·누락 검수용)

클로드 코드에서 웹 페이지와 원본 노션·시트 내용을 1:1 대조할 때 아래 주소를 참고한다. (**단, 고객용 웹 HTML에는 이 링크를 직접 넣지 않는다.**)

### 강한사람들 아웃바운드 제안서 5종 & 공식 노션
- **1번 통합 제안서**: `https://succinct-day-961.notion.site/423285bacaf4816ea4a7c4380129bac2`
- **2번 핫딜 제안서**: `https://succinct-day-961.notion.site/424285bacaf481739e38d7deee8c0f2f`
- **3번 병의원 제안서**: `https://succinct-day-961.notion.site/423285bacaf48107826df821e387a1ea`
- **4번 대행사 제안서**: `https://succinct-day-961.notion.site/428285bacaf481fbb7e5f84d28b33acc`
- **5번 SNS/인스타 제안서**: `https://succinct-day-961.notion.site/SNS-428285bacaf4813bac2bc14da49fd8e9`
- **공식 진행상품 (강한사람들 마케팅 진행상품)**: `https://ripe-syrup-5b9.notion.site/1e5da38a536580f1896be99567804b09`
- **대표레퍼런스 통합 노션 (12/9)**: `https://succinct-day-961.notion.site/430285bacaf481daa410f9f597a31468`

### 그느드컴퍼니 SNS 상품 소개서 & 하위 노션
- **그느드 SNS 마케팅 상품 소개서 (메인)**: `https://app.notion.com/p/152f7e351e3a80ad8aacd8afe982634d`
- **카페 브랜드 맞춤형 SNS 바이럴 제안**: `https://app.notion.com/p/422f7e351e3a8044871ae33bc7dfc044`
- **콘텐츠 기획+촬영+제작**: `https://succinct-day-961.notion.site/326f7e351e3a80929d28ed64cd350e59`
- **패키지 상품**: `https://succinct-day-961.notion.site/326f7e351e3a804caa45fb740ba244a2`
- **인스타그램 체험단 진행**: `https://succinct-day-961.notion.site/327f7e351e3a81939f30de4195ee9cb6`
- **신규 / 스레드 마케팅**: `https://succinct-day-961.notion.site/415da38a536580b3a7c9f5db71761c45`

### 원본 구글 시트 (공개 읽기 / `tools/refresh.py` 연동)
- **강한사람들_카페리스트(총정리)** (핫딜·커뮤니티 단가표 + 카페 3,076곳): `https://docs.google.com/spreadsheets/d/1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE/edit`
- **SPA_언론사 매체 리스트2** (언론사 261지면 / 116개 매체): `https://docs.google.com/spreadsheets/d/1A3J-Kbp4Z2j4ImcpKTsHrp0Gs3JmL8BNmAENPCuzZpA/edit?gid=1027440759`

## 제안서(proposal) 고정 규칙 — 2026-12-13
- 인사이트 캡션은 원본 화면의 숫자만 쓴다(`조회 계정`·`광고 포함` 구분 유지). 캡처에 없는 합계·비율은 쓰지 않는다.
- 모자이크는 브랜드 단어·상호·계정·얼굴만. 숫자 영역은 손대지 않는다. `tools/mosaic_insights.py --src <원본폴더>` 로만 만들고 출력은 PNG. 원본(모자이크 전)은 저장소에 넣지 않는다.
- type=3(병의원): 병원 이름·광고 표시를 전제로 쓴다. 환자 후기·경험담·체험단·대가성 후기·전후 비교·효과 보장 문구 금지. 그느드·핫딜·인스타 노출 금지.
- 신청 링크는 `https://tally.so/r/GezMLZ?source=outbound`.
- 미팅 안내: "서울 당산역·수도권 방문 또는 비대면 줌(Zoom) 30분 미팅".
- type=1·2·5의 실제 게시물 링크(`.live`)는 토글 밖에 둔다. type=3에는 넣지 않는다.
- 첫 화면: 유형별 큰 숫자 4개(`.nums`) + 노랑(#FFD23F) "30초 신청" 버튼. 숫자는 그 유형 본문에 근거가 있는 것만. type=3에 221만·인스타 금지, type=5 할인은 20%.
- 카피는 직설 훅 + "왜" 3문답(`.why`). 확인 안 된 실적·후기 거절 범위를 지어내지 않는다.
- 이 제안서는 1차 맞춤 메일(업체·경쟁사 실측)을 읽고 클릭한 고객이 보는 2단계 상세 제안서다. type=4는 대행사·실행사 전용(화이트라벨).
- 고객 화면에 작업 은어 금지: 핵심 무기→제안 포인트, 확장 무기→확장 옵션, 강후킹→스레드 후킹 글, 침투형→자연 후기형, 댓글은 '실사용자 톤'.
- 뒷받침 없는 문구("드뭅니다", "수천~수만 조회", 거절 기준) 금지. 상한 문구는 "왜 월 100곳까지만 받나".
