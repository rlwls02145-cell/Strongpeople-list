# 웹 마무리 2건 (2026-12-26)

**WC-1·WC-2 완료·배포.** 라이브 `live_check.py --wait 15 --render` PASS(페이지 28개 + 파일 31개), 추가 실측 PASS.
할 일: 없음.

| ID | 판정 | 내용 | 파일:줄번호 | 커밋 |
| --- | --- | --- | --- | --- |
| WC-1 | [O] | `proposal-in-2·4` → `proposal-inbound-agency`, `proposal-v2?type=4` → `proposal-agency`(`source=inbound`면 인바운드) | `proposal-in-2.html:11` · `proposal-in-4.html:11` · `proposal-v2.html:14` · `tools/build_inbound.py:256,383` · `tools/live_check.py:226` | 26d0bf7 |
| WC-2 | [O] | 대행사 4종 맨 아래(회사 정보 위) `무료 샘플 받기` | `proposal-agency.html:567` · `proposal-inbound-agency.html:567` · `proposal-opus-agency.html:567` · `proposal-opus-inbound-agency.html:567` · `tools/proposal_variants/variants.json:244,473` | 26d0bf7 |

개수: [O] 2 + [O*] 0 + [△] 0 + [X] 0 + [-] 0 = 2

## 실측 (라이브)
- 이동 5경로(`in-2.html`, `in-4.html`, `in-4`, `v2?type=4`, `v2?type=4&source=inbound`): `r`·`client=1` 유지, 인바운드는 `source=inbound`, 방문 기록은 도착 화면 1회씩(추적 서버 전송은 가로채서 실제 집계에 안 남김), `10,000원`·`최소 30건` 문구 0
- 대행사 4종 × PC 1440·모바일 390: 가로 넘침 0, 하단 바와 겹침 0(회사 정보와 여유 61~65px), 스크립트 에러 0, 신청 창의 `source`가 outbound/inbound 로 맞게 열림
- `#내돈내산` 문구는 손대지 않음

## 바뀐 내용
- 옛 `proposal-in-2·4` 본문(각 약 1,400줄)을 없애고 이동만 하는 페이지로 교체. 링크 미리보기 제목·설명은 새 인바운드 대행사 제안서와 같음
- 인바운드 빌드의 신청 링크 개수 검사: 대행사만 10곳(`variants.json` `apply`)
- `CLAUDE.md`·`DECISIONS.md` 반영

## 알아둘 점
- 파란 상담 구역에는 원래 샘플 버튼(`고객사 원고 1건 먼저 받기`)이 있었음. 그래서 빠져 있던 페이지 맨 끝에 추가함
- 새 대행사 제안서의 `18,000원`은 현행 프리미엄 카페 단가와 VIP 추가금이라 그대로 둠(폐지된 옛 스레드 단가와 금액만 같음)

## 추가 업그레이드 점검 (승인 전 미반영)
- 화면에 안 나오는 옛 대행사 코드가 소스에는 남아 있음: `proposal.html` type=4 본문, `proposal-v2.html`의 대행사 단가 분기, `tools/build_inbound.py`의 대행사 분기. 소스까지 지우려면 별도 작업
