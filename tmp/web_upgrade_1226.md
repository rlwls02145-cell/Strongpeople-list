# 웹 업그레이드 5건 결과 (2026-12-26)

5건 모두 반영하고 배포했습니다. 앞으로 고객에게는 `opus` 없는 아래 정식 주소를 보내시면 됩니다.
실제 주소 검사 292건 통과·실패 0, 하단 바 겹침 0, `live_check.py --render` PASS.
대표 결정 필요 1건: 허브의 대행사 메일은 "카페 최소 30건·30건 비용으로 60건·대행사 전용 단가"인데, 이제 연결되는 화면은 "최소 10건·13,000원 상품은 1+1 없음·일반 단가"입니다.

작업 커밋: `66918c8` (아래 표의 모든 줄)

## 체크리스트
| ID | 판정 | 내용 | 파일:줄 | 커밋 |
|---|---|---|---|---|
| WEB-1 | [O] | 정식 주소 8개 생성. 기존 opus 주소 8개도 같은 내용으로 계속 열림 | tools/build_proposals.py:246 · proposal-final.html:1 외 7개 | 66918c8 |
| WEB-2 | [O*] | `proposal.html?type=4`·`proposal-4.html`·`v2/proposal-4.html`이 새 대행사 제안서로 이동. 웹의 옛 type 4 화면 충돌은 해소, 메일·다른 옛 화면은 남음(알아둘 점 1·2) | proposal.html:6, 14 · proposal-4.html:39 · tools/build_inbound.py:326 | 66918c8 |
| WEB-3 | [O] | 인바운드 4종 내부 링크 전부(49·49·49·53개)에 `source=inbound`. 넘어간 페이지의 신청 링크·신청 창까지 이어짐 | tools/build_proposals.py:223, 224 · assets/apply.js:12 · cafe.html:2093 · assets/guidepick.js:131 · assets/quote-guide.js:32 | 66918c8 |
| WEB-4 | [O] | `#내돈내산` 그대로, `사용후기` 0건. 문구 수정 없음(확인만), 바꾸지 않는다는 결정은 규칙에 기록 | proposal-insta.html:449 · proposal-inbound-insta.html:449 · proposal-opus-insta.html:449 · proposal-opus-inbound-insta.html:449 · CLAUDE.md:327 | 66918c8 |
| WEB-5 | [O] | 327줄 구절 추가, 285·326줄을 "대행사도 무료 샘플 허용"으로 통일. 같은 옛 규칙이 있던 14·95·255·260줄과 보관 문서도 같이 고침 | CLAUDE.md:285, 326, 327 · docs/root-overhaul-archive.md:35 · DECISIONS.md:82 | 66918c8 |

합계 5 = [O] 4 + [O*] 1 + [△] 0 + [X] 0 + [-] 0

## 정식 주소 (고객에게 보낼 주소)
| 구분 | 상품 | 정식 주소 | 기존 주소(계속 열림) |
|---|---|---|---|
| 처음 연락하는 고객 | 통합 | https://proposal.strongpeople-ad.com/proposal-final | /proposal-opus-final |
| | 핫딜 | https://proposal.strongpeople-ad.com/proposal-hotdeal | /proposal-opus-hotdeal |
| | 대행사 | https://proposal.strongpeople-ad.com/proposal-agency | /proposal-opus-agency |
| | 인스타 | https://proposal.strongpeople-ad.com/proposal-insta | /proposal-opus-insta |
| 예전 거래처 | 통합 | https://proposal.strongpeople-ad.com/proposal-inbound-final | /proposal-opus-inbound-final |
| | 핫딜 | https://proposal.strongpeople-ad.com/proposal-inbound-hotdeal | /proposal-opus-inbound-hotdeal |
| | 대행사 | https://proposal.strongpeople-ad.com/proposal-inbound-agency | /proposal-opus-inbound-agency |
| | 인스타 | https://proposal.strongpeople-ad.com/proposal-inbound-insta | /proposal-opus-inbound-insta |

끝에 `.html`을 붙여도 열립니다. 16개 모두 비로그인 접속 200입니다. 정식 주소와 기존 주소는 같은 빌드가 함께 만들어 내용이 어긋나지 않습니다.

## 옛 대행사 주소 이동 (실제 주소, 1440·390 각각)
| 들어온 주소 | 도착 |
|---|---|
| proposal.html?type=4 | /proposal-agency?client=1 |
| proposal.html?type=4&client=1&r=…&apply=1 | /proposal-agency (r 유지, 신청 창 바로 열림) |
| proposal.html?client=1&source=inbound&type=4 | /proposal-inbound-agency (source=inbound 유지) |
| proposal-4.html?r=… | /proposal-agency (r 유지) |
| proposal-4.html?client=1&source=inbound | /proposal-inbound-agency |
| v2/proposal-4.html | /proposal-agency |

방문 기록은 도착한 화면에서 1번만 남습니다(이중 집계 없음). `proposal-4`의 링크 미리보기 제목·설명도 새 대행사 제안서와 같게 바꿨습니다.

## 실측
- `tmp/wu_chk.py` 실제 주소(1440·390): 제안서 16종 200건 + 인바운드로 넘어간 페이지 74건 + 이동 18건 = 292건 통과, 실패 0. 가로 넘침 0·JS 오류 0(예산 탭 4개와 접힌 칸을 모두 연 상태 포함)
- 인바운드로 넘어가 본 페이지: 병의원 제안서·상품·SNS 상품·카페·언론·레퍼런스·인스타·핫딜 단가표·작성 가이드. 일반 방문(`source` 없음)은 inbound로 잡히지 않는 것도 확인
- 하단 바 겹침(`tmp/wu_sticky.py`, 로컬, 정식 주소 8종 × 화면 2종 × 예산 4개 = 64조합): 0
- `live_check.py --wait 15 --render`: PASS(페이지 28개 + 파일 31개 · 렌더 점검 통과, 1440·820·390)
- 점검 도구에 정식 주소 8개와 옛 대행사 주소 이동 3건을 추가(tools/live_check.py:29, 223). 옛 type 4의 "떠 있는 버튼 2개" 검사는 화면이 없어져 뺐습니다.
- `build_proposals.py --check` PASS 15개, `build_inbound.py --check` OK 4개, `check_guide.py`·`test_channel_names.py` PASS
- 로컬 첫 측정에서 8건 안팎이 실패했으나 간이 서버의 연결 거부였고, 서버를 바꾼 재측정과 실제 주소에서는 0건입니다.

## 알아둘 점
1. **대행사 메일과 화면 조건이 다릅니다.** 허브 `scripts/outbound_daily.py:392~394, 1015`와 `outbound_v2_Code.gs`는 옛 type 4 기준입니다. 이 저장소 밖이라 고치지 않았습니다.
   | 항목 | 대행사 메일 | 새 대행사 제안서 |
   |---|---|---|
   | 카페 최소 수량 | 30건 | 10건 |
   | 카페 1+1 | 30건 비용으로 60건 | 원고 포함 16,000원(디럭스)부터. 13,000원 상품은 없음 |
   | 스레드 1+1 | 10건 비용으로 20건 | 파워 스레드만. 일반 스레드는 없음 |
   | 핫딜 최소 수량 | 10건 | 1건 |
   | 단가 | "대행사 전용 파트너 단가" | 일반 고객과 같은 단가 |
2. `proposal-in-2`·`proposal-in-4`(예전 대행사용)는 옛 조건(최소 30건·1+1 포함)으로 그대로 열립니다. 비교용 `proposal-v2.html?type=4`에는 폐지한 10,000원·18,000원이 남아 있습니다. 두 곳 모두 지시 범위 밖이라 두었습니다.
3. `proposal.html` 안의 type 4 본문은 지우지 않았습니다. `proposal-in-2·4`를 만드는 원본이고, 고객 화면에는 나오지 않습니다.
4. `tools/check_v2_copy.py`는 FAIL입니다. opus 계열 화면의 "~요" 말투를 잡는 것으로 이번 작업 전부터 있었고, 내용이 같은 정식 주소 8개가 더해져 건수가 늘었습니다.
5. 타 AI 교차 비평은 건너뜀: 새로 쓴 고객 문구가 없습니다(`proposal-4` 미리보기는 기존 대행사 제안서 문구를 가져옴).

## 추가 업그레이드 점검 (승인 전 미반영)
1. 허브 대행사 메일 조건을 새 제안서에 맞추기. 맞추기 전에는 대행사 메일이 화면과 다른 조건으로 나갑니다.
2. `proposal-in-2`·`proposal-in-4`도 `proposal-inbound-agency`로 넘기고, `proposal-v2.html?type=4`도 같이 넘기기
3. 허브 메일·포털 바로가기 링크를 정식 주소로 바꾸기(1·2·5번 메일은 아직 `proposal.html?type=N`을 보냄)
