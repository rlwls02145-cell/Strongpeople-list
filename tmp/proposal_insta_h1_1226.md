# PR-INSTA-H1 결과 (2026-12-26)

인스타 제안서 첫 화면 제목을 "좋은 제품, 인스타에서 몇 명이나 봤나요?"로 교체했습니다.
1440px·390px 모두 2줄, 가로 넘침 0px, JS 오류 0건. 대표 할 일 없음.

## 바뀐 내용
| ID | 파일:줄 | 내용 |
|---|---|---|
| H1 | proposal-opus-insta.html:437 · tools/proposal_variants/insta_hero.html:1 | h1 교체 ("좋은 제품, 인스타에서 / 몇 명이나 봤나요?") |
| TITLE | proposal-opus-insta.html:8 · variants.json | title 교체 |
| OG | proposal-opus-insta.html:13 | og:title 교체 |
| DESC | proposal-opus-insta.html:14 | og:description·description 앞에 "잘 만든 카드뉴스도 팔로워가 적으면 몇 명 못 봅니다." 추가 |

## 실측
- `python tools/build_proposals.py` → `--check` PASS 3건, 인스타 8곳 221.0만 유지
- `python tmp/insta_h1_chk.py` (로컬) → 1440·390 각 2줄, 넘침 0, 오류 0

## 알아둘 점
- 기존 제목의 따옴표(“ ”)는 뺐습니다. 고객이 하는 말이 아니라 저희가 묻는 문장이기 때문입니다.
- build_proposals.py 검산 기준에는 제목 문구가 없어 수정하지 않았습니다.
- 다른 제안서 파일, 팔로워 221만, 좋아요 숫자는 바꾸지 않았습니다.
- 지정 문구 1건 교체라 타 AI 교차 비평은 돌리지 않았습니다.

## 추가 업그레이드 점검
없음
