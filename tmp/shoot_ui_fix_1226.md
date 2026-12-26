# 촬영·제작 UI 버그 수정 (2026-12-26)
결론: 촬영·제작 표는 고쳐 배포했습니다(커밋 9d03f51, live_check PASS). 제목 잘림은 재현하지 못해 원인 미확정입니다. 할 일: 잘려 보인 기기·브라우저 확인.

## 결과
| ID | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 제목 하단 잘림 원인 규명·수정 | [X] 원인 미확정 | 수정 전 실서버에서 Chromium·Chrome, 폭 360·768·1100·1280·1366·1440·1920 h1~h3 검사: 잘림 조상(overflow/clip-path) 0, 겹침 0. 예방 조치만 적용: proposal-opus-final.html:34 h2 line-height 1.16→1.24, padding-bottom .04em · 9d03f51 |
| 2 | 촬영·제작 표 3칸 정렬(390px 2줄) | [O] | tools/proposal_variants/variants.json:395, insta_style.css:21 · 9d03f51 |
| 3 | 하단 문의·등급 링크 왼쪽 정렬 | [O] | 캡처 확인(수정 전에도 왼쪽) · 9d03f51 |
| 4 | final·hotdeal·agency 같은 증상 점검 | [O*] | h1~h3 overflow 0·가로 넘침 0·스크립트 오류 0 (1440·390). 잘림 미재현, h2 여백은 공통 원본이라 함께 적용 |
| 5 | 재빌드·캡처·푸시 | [O] | build_proposals --check PASS 15, build_inbound 실행(proposal-in-* 변화 없음), tmp/shoot_fix_1440.png·shoot_fix_390.png, 9d03f51 |

## 원인
- 표: variants.json 치환이 `<div class="g3 g2 nb">` 래퍼를 지우면서 `.g3 th/td` 스타일(proposal-opus-final.html:212)도 함께 빠짐. 남은 2단 그리드 때문이 아니라 브라우저 기본 표 모양(th 가운데, 열 너비 자동)이었음.

## 바뀐 내용 · 알아둘 점 · 추가 업그레이드 점검
- 바뀐 내용: 인스타 촬영·제작 표(직접·인바운드), 제안서 섹션 제목 줄간격 소폭 확대.
- 알아둘 점: 작업 중 원격에 인스타 예산 패키지 커밋 3건이 올라와 그 위에 재적용 후 재빌드함(내용 보존).
- 추가 업그레이드: 없음.
