# proposal-v2 비교용 프리뷰 결과 (2026-12-25)

## 결론 3줄
1. 비교용 신버전을 배포했다. 라이브 10개 화면 상태 × 390px·1440px = 20회 점검 전부 통과. 원본 `proposal.html`·`proposal-1~5.html` 수정 0줄.
2. 카톡·전화 클릭이 기록된다. 첫 화면에 상품별 시작 금액이 나오고, 모바일 길이는 타입 1·2가 6.3화면, 대행사 4.7, 인스타 5.5화면이다.
3. 할 일: 아래 링크를 휴대폰으로 열어 현행과 비교하고, 메일 일부에 연결할지 정한다.

## 비교 링크
| 용도 | 신버전 | 현행 |
|---|---|---|
| 통합 | https://proposal.strongpeople-ad.com/proposal-v2?type=1&client=1 | https://proposal.strongpeople-ad.com/proposal?type=1&client=1 |
| 핫딜 | https://proposal.strongpeople-ad.com/proposal-v2?type=2&client=1 | https://proposal.strongpeople-ad.com/proposal?type=2&client=1 |
| 대행사 | https://proposal.strongpeople-ad.com/proposal-v2?type=4&client=1 | https://proposal.strongpeople-ad.com/proposal?type=4&client=1 |
| 인스타 | https://proposal.strongpeople-ad.com/proposal-v2?type=5&client=1 | https://proposal.strongpeople-ad.com/proposal?type=5&client=1 |
| 재거래 일반 | https://proposal.strongpeople-ad.com/proposal-v2?type=1&source=inbound&client=1 | |
| 재거래 대행사 | https://proposal.strongpeople-ad.com/proposal-v2?type=4&source=inbound&client=1 | |

## 체크리스트 (라이브 · 비로그인 실측)
| 항목 | 모바일 390×844 | PC 1440×900 |
|---|---|---|
| 길이(화면 수) 타입 1 / 2 / 4 / 5 | 6.3 / 6.3 / 4.7 / 5.5 | 4.3 / 4.3 / 3.4 / 4.1 |
| 재거래 길이 타입 1 / 2 / 4 / 5 | 6.5 / 6.5 / 4.8 / 5.7 | 4.4 / 4.4 / 3.6 / 4.2 |
| 첫 화면 버튼 아래 끝 | 570~594px, 재거래 692~714px (844px 안) | 449~576px (900px 안) |
| 탭·토글 | 0개 | 0개 |
| 가로 넘침 · 글자 잘림 · 스크립트 오류 | 0 · 0 · 0 | 0 · 0 · 0 |
| 대행사 화면의 무료 샘플 버튼 | 0개 (`?apply=1`로 와도 안 열림) | 0개 |
| 인스타 카톡 | 그느드 `_xezeMn`만 | 그느드만 |
| 비노출 문구(무제한 재발행·24시간 A/S·제휴·직영·보유 계정·담당자 이름) | 0건 | 0건 |

- 카톡·전화 클릭: 타입별 모바일 화면에서 각각 1회씩 신호 확인. 현행 `proposal` 대행사 화면도 카톡·전화 신호 확인.
- 신청 창 `새 창으로 열기`: v2에서 `source=outbound`·`source=inbound` 유지 확인.
- 외부 링크 15개: 200이 14개, 스레드 1개는 301(이동). 스레드 글이 최종 화면까지 열리는지는 따로 보지 않았다.
- `kmong/` 8종: 모두 200으로 열리고 `noindex, nofollow` 확인.
- 정본 페이지 회귀: `live_check.py --render` PASS(페이지 20개·파일 31개). `check_v2_copy.py` PASS.

## 바뀐 내용
| 파일 | 내용 |
|---|---|
| `proposal-v2.html` (신규) | 뼈대 1개. 첫 화면 금액 타일 → 목적별 한 줄 → 실제 글·캡처 → 단가 → 예산 구성 → A/S표 → 신청. 대행사는 A/S표가 두 번째, 인스타는 지면 단가표가 두 번째 |
| `assets/track.js` | 카톡·전화 클릭 추가. 시트가 `view`·`cta`만 받으므로 `cta`로 보내고 주소 끝에 `#kakao`·`#tel`을 붙임 |
| `assets/apply.js` | 새 창 열기 링크에 `source` 유지 |
| `kmong/*.html.html` 8개 | `noindex, nofollow` 1줄씩 추가 |
| `robots.txt` | `/kmong/`, `/proposal-v2.html` 수집 차단 |
| `CLAUDE.md`, `DECISIONS.md` | 위 기준 기록 |

## 알아둘 점
- 발송 시트에서는 카톡·전화 클릭도 `신청클릭`으로 표시된다. 시트에서 카톡·전화·신청서를 나눠 보려면 허브 쪽 Apps Script를 고쳐야 한다(이번 범위 밖).
- 기록되는 것은 `?r=` 추적번호가 붙은 방문뿐이다. 인바운드 메일에는 이 번호가 없어 재거래 화면의 클릭은 아직 안 잡힌다.
- 현행 페이지들의 신청 창은 서버에 옛 파일이 남아 있어 `source` 유지가 최대 4시간 뒤 적용된다. v2는 바로 적용됐다.
- `robots.txt`로 수집을 막으면 검색봇이 페이지 안의 `noindex`를 읽지 못한다. 이미 검색에 잡힌 주소가 있으면 제목 없이 주소만 남을 수 있다.
- 담당자 명함은 `실명 0건` 지시에 따라 뺐고 대표번호·이메일만 뒀다. 예산 구성 카드는 정본에 있는 타입 1·2에만 있다.
- 대행사·인스타는 6화면보다 짧다. 길이를 맞추려고 내용을 늘리지 않았다.
- 재거래 첫 화면의 `달라진 것 3줄`은 기존 `proposal-in-1·4` 문구와 12-24 확정한 대행사 1+1에서 가져왔다.
- 추적 서버 규격 확인용으로 없는 번호(`r_00000000`) 신호 2건을 보냈다. 맞는 행이 없어 시트에는 안 남는 구조다.
- 전환율이 오른다는 근거는 아직 없다. 메일 일부에 연결해 비교해야 알 수 있다.

## 교차 비평 (GPT·제미나이 각 1회)
- 반영: `거기서 나갑니다`의 모호함, `스레드가 생겼습니다`·`전환형이 생겼습니다` 반복, 221만 노출 오해 소지, 2단계 전환형 설명 부족.
- 미반영: 대행사 첫 문장(정본 문구라 유지), 삭제율·평균 조회수 추가(확인된 수치 없음), 검색 차단 해제(지시 사항), 질문형 첫 줄(결론·손실 먼저 기준과 다름).
- 제미나이의 `금액 누락·코드 잘림` 지적은 비평 도구가 금액을 가리고 뒷부분을 잘라 보낸 탓이라 해당 없음. 두 비평 모두 예산 구성·A/S표는 보지 못했다.

## 클로드 판단의 추가 업그레이드 점검 (승인 전 미반영)
1. 인바운드 메일에도 `?r=` 추적번호를 붙인다(허브 작업).
2. 발송 시트에 카톡·전화·신청서 구분 열을 추가한다(허브 작업).
3. 일반 스레드 1+1이 메일 문구와 웹에서 다르다. v2는 웹 정본대로 파워 스레드만 1+1로 적었다. 어느 쪽으로 맞출지 결정이 필요하다.
