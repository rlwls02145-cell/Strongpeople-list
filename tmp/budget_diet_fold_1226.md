# 제안서 `#budget` 다이어트 + 폴딩 (2026-12-26)

결론: 요청 4건 반영·배포 완료. 계산기 256개 조합 × 6페이지 오류 0, `live_check.py --render` PASS.
대표님이 하실 일: 없음.

| ID | 항목 | 판정 | 파일:줄 | SHA |
| --- | --- | --- | --- | --- |
| 1-1 | 인스타 "할인은 업로드비에만…눌러 보세요" 삭제 | [O] | tools/proposal_variants/insta_budget.html:1-3 | 20ce4d6 |
| 1-2 | "페이지별로 골라 담기" 소제목 삭제 | [O] | tools/build_proposals.py:164 (insta_calc) | 20ce4d6 |
| 1-3 | "모두 선택"·"비우기" 버튼 삭제, 기본 2곳 유지 | [O] | tools/build_proposals.py:164, tools/proposal_variants/insta_calc.js:29 | 20ce4d6 |
| 2 | `업종별 패키지 금액` 기본 접힘 | [O] | tools/proposal_variants/insta_budget.html:4, proposal-insta.html:572 | 20ce4d6 |
| 3 | 통합·핫딜·대행사(인바운드 포함) 계산기 접이식 | [O] | proposal-final.html:561, proposal-hotdeal.html:534, proposal-agency.html:567 (inbound 동일 줄), tools/build_proposals.py:203·266 | 20ce4d6 |
| 4-1 | 재빌드·`--check` 15개 PASS, `live_check --render` PASS | [O] | tools/build_proposals.py:340 (원본 대조 게이트) | 20ce4d6 |
| 4-2 | 1440·390 캡처 3종 | [O] | tmp/fold_{1_insta,2_pk,3_final}_{1440,390}.png | 20ce4d6 |
| 4-3 | `build_inbound.py` 실행 | [O*] | proposal-in-*은 이번 변경과 무관해 내용 변화 없음(줄바꿈 차이만, 되돌림) | - |

## 바뀐 내용
- 인스타 4개 파일: 설명 문장·소제목·버튼 2개 삭제, 업종별 패키지 접힘.
- 통합·핫딜·대행사(opus·정식·인바운드): `#budget` 맨 아래 `인스타 여러 곳에 같이 올릴 때` 접힘. 카톡은 본사 채널(`_dMQyG`), 인스타는 그느드 채널 유지.
- 계산기 CSS를 `tools/proposal_variants/calc.css`로 분리. 공통 원본이 단가·할인율·파일과 다르면 빌드가 멈춥니다.

## 알아둘 점
- `모두 선택`이 없어져 8곳 전부 담으려면 카드를 눌러야 합니다.
- 카드를 다 빼서 0곳이 되면 하단 바가 닫힙니다(전에는 업종 패키지를 고른 바가 남는 경우가 있었습니다).
- 인스타 계산기 아래 안내 "아래 업종별 패키지는 금액이 따로 정해져 있습니다"는 남겼습니다. 접힌 패키지와 금액이 다른 이유를 알려 주는 줄입니다.
- 교차 비평(codex·제미나이): 반영 0건. 빌드 전 템플릿 태그를 화면 글자로 읽었거나, 이번에 직접 지시하신 접힘·문구를 바꾸자는 의견입니다.

## 클로드 판단의 추가 업그레이드 점검
- 없음
