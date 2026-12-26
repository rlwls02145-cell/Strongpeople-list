# 인스타 제안서 위치·문구 수정 3건 (2026-12-26) · 커밋 6cb0f93

1. [O] 목차 "인스타 8곳" → "인스타 채널": proposal-opus-insta.html:436 · tools/proposal_variants/variants.json:374 · 6cb0f93
2. [O] "제작 예시" 칸 삭제, 예시 링크를 스탠다드(카드뉴스·릴스)/디럭스(카드뉴스)/프리미엄(릴스) 행에 배치, "제작 등급·진행 단계"는 카톡 문의 옆: proposal-opus-insta.html:487 · 6cb0f93
3. [O] "기타 상품 14종"을 "카페 글에 붙이기 좋은 3가지" 아래로 이동: proposal-opus-insta.html:507 · variants.json:343 · tools/build_proposals.py:192 · 6cb0f93

## 바뀐 내용
- 위 3건. /proposal-insta, /proposal-inbound-insta 재빌드. 다른 제안서 내용 변화 없음.
- build_proposals.py 에 블록 이동(`move`) 기능 추가.

## 알아둘 점
- live_check --wait 15 --render PASS. 390·1440px 가로 넘침 0, 스크립트 에러 0(로컬 파일 실측).
- 첫 화면·본문 제목의 "인스타 8곳" 문구는 지시 범위(목차) 밖이라 그대로입니다.

## 클로드 판단의 추가 업그레이드 점검
- 없음
