# WD-1 옛 대행사 죽은 코드 삭제 (2026-12-26)

결론: WD-1 [O] 1건. 코드 커밋 `df24b32`, main 푸시·배포 완료, `live_check.py --wait 15 --render` PASS.
대표가 할 일: 없음.

| ID | 판정 | 파일:줄 (df24b32 기준) | 커밋 |
|---|---|---|---|
| WD-1 | [O] | proposal.html:9 (이동 유지) · :1599 (type=4 본문 400줄 삭제 지점) · :2007 META · :2027 CTA · :2074 유형 1·2·3·5만 허용 · :2221 탭 스크립트 삭제 · :2296 PLAN / proposal-v2.html:9 (이동 유지) · :130 · :144~169 대행사 단가·문구 분기 삭제 / tools/build_inbound.py:70·77·98·113·244(이동 생성 유지)·279·344 / assets/space.css:19 · site.css · precision.css 전용 규칙 삭제 / proposal-in-1·3.html 재생성 / CLAUDE.md:285 · DECISIONS.md:84 | df24b32 |

| [O] | [O*] | [△] | [X] | [-] | 합계 |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 1 |

## 실측
- 수정 전/후 비교(로컬, 390·1440): 19개 화면 × 2폭 = 38건 모두 본문 글자·페이지 높이·폭 동일, 스크립트 오류 0, 가로 넘침 0
  - proposal type 1·2·3·5, proposal-v2 type 1·2·3·5와 source=inbound, proposal-in-1·3, 정식 8개
- 옛 주소 이동 7종 × 2폭 = 14건 통과 (r·source=inbound 유지)
- build_inbound.py --check 통과, build_proposals.py --check 통과
- 배포: CSS 3개는 HEAD와 동일. proposal·proposal-v2·proposal-in-1 은 Cloudflare 이메일 가림 처리 2곳만 다름
- #내돈내산 문구, 정식 8개 파일은 수정하지 않음

## 바뀐 내용
- 화면에 나오지 않던 대행사 본문·단가 분기·전용 CSS·JS를 삭제. 고객 화면 변화 없음.

## 알아둘 점
- tools/check_v2_copy.py 는 FAIL 930건. 이번에 수정한 파일은 걸린 줄에 없고, 관련 4줄은 손대지 않은 이동 화면 proposal-in-2·4 의 제목·설명 말투(~요체). 수정 전 총 건수와는 비교하지 않음.
- proposal.html?preview=1 유형 전환 바의 4번은 남겨 둠(누르면 새 대행사 제안서로 이동).

## 추가 업그레이드 점검 (승인 전 미반영)
- proposal.html 의 유형 5 업종 칩 코드·CSS(.t5-chips)도 폐지된 기능의 잔여 코드. 대행사 코드가 아니라 이번에는 두었음.
