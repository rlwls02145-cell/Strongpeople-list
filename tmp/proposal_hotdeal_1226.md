# PR-HOTDEAL-1 핫딜 제안서 시범 빌드 (2026-12-26)

핫딜 제안서 1개를 만들어 배포했다: https://proposal.strongpeople-ad.com/proposal-opus-hotdeal?client=1
로컬·배포본 모두 1440·390px에서 콘솔 오류 0, 가로 넘침 0, 검사 실패 0.
할 일: 아래 "알아둘 점" 1번(패키지 건수 차이)을 확인하고 나머지 제안서로 넓힐지 정한다.

[O] 완료·실측 / [O*] 완료, 해석해서 정한 부분 있음 / [△] 일부 / [X] 못 함 / [-] 해당 없음

| ID | 항목 | 판정 | 파일:줄번호 | 커밋 |
|---|---|---|---|---|
| HD-01 | 빌드 스크립트, 정확히 1개가 아니면 중단, --check, 머리 주석 | [O] | tools/build_proposals.py:31, :137, :147 / proposal-opus-hotdeal.html:2 | a275129 |
| HD-02 | variants.json·hotdeal_hero.html·hotdeal_budget.html 분리 | [O] | tools/proposal_variants/ 3개 파일 :1 | a275129 |
| HD-03 | title·og:title·첫 화면 제목·버튼·대면 미팅 1줄 | [O*] | proposal-opus-hotdeal.html:8, :13, :408, :411 | a275129 |
| HD-04 | 구역 순서 ①②⑤⑥③④⑦⑧⑨ | [O] | proposal-opus-hotdeal.html:408, :427, :443, :476, :498, :517, :524, :536, :548 | a275129 |
| HD-05 | 핫딜을 맨 위에 펼침 | [O] | proposal-opus-hotdeal.html:429 | a275129 |
| HD-06 | 핫딜 중심 예산 패키지 4종 | [O*] | tools/proposal_variants/hotdeal_budget.html:1 / proposal-opus-hotdeal.html:443 | a275129 |
| HD-07 | 진행 사례 핫딜 글 먼저 | [O] | proposal-opus-hotdeal.html:476 | a275129 |
| HD-08 | 카톡 복사 첫 줄 | [O] | proposal-opus-hotdeal.html:700 | a275129 |
| HD-09 | track path, track·apply v=6, source=outbound | [O] | proposal-opus-hotdeal.html:754, :755 | a275129 |
| HD-10 | 스크립트 null-safety | [O] | proposal-opus-hotdeal.html:574 | a275129 |
| HD-11 | 1+1 노란 칸·핫딜 조건을 확정본과 일치 | [O] | proposal-opus-hotdeal.html:427, :429 | a275129 |
| HD-12 | 로컬·배포본 1440·390px 실측 | [O] | tmp/ck_hd1.py:1 | 이 문서와 같은 커밋 |
| HD-13 | 확정본·proposal·hotdeal·references diff 0줄 | [O] | git diff 887fa5f HEAD 결과 0줄 | a275129 |

합계 13건 = [O] 11 + [O*] 2 + [△] 0 + [X] 0 + [-] 0

## 실측
- 화면 검사(로컬·배포본, 1440·390): 펼침/접힘 35개, 예산 탭 4개, 사례 업종 버튼 5개, 카톡 복사 문구 모두 통과. 모두 펼친 상태에서도 넘침 0.
- 응답 확인: 200과 함께 title·첫 화면 제목·패키지 제목의 고유 문구를 대조했다.
- 배포본과 로컬의 차이는 Cloudflare가 메일 주소 2개를 자동으로 가리고 스크립트 1개를 넣은 것뿐이다.
- track: 배포본에서 path "/proposal-opus-hotdeal" 확인(전송은 가로채서 실제 기록은 남기지 않음).
- null-safety: 요소 22종을 하나씩 지워도 오류 0, 카톡 복사 정상.
- 빌드 중단 시험 5종(원문 0회·2회, 폐지 문구, 구역 추가, 정가 불일치) 모두 멈춤.
- 내부 링크·이미지 40개 모두 200. live_check.py --wait 15 --render PASS(이 검사 목록에는 새 페이지가 없다).

## 바뀐 내용
- 새 파일: proposal-opus-hotdeal.html, tools/build_proposals.py, tools/proposal_variants/ 3개
- CLAUDE.md·DECISIONS.md에 빌드 규칙 기록

## 알아둘 점
1. 같은 예산인데 통합 제안서와 건수가 다르다. 150만 원이 통합 160건(혜택 56%), 핫딜 110건(44%). 핫딜 쪽은 proposal.html type 2의 4구성을 그대로 옮겼고 정가·혜택률은 단가로 다시 계산해 맞는 것을 확인했다. 두 제안서를 같이 받은 고객은 물어볼 수 있다.
2. 4주 일정표·보고서 견본은 확정본의 160건 예시 그대로다. 핫딜 150만 원(110건)과 달라서 "카페 비중이 높은 160건 구성으로 잡은 예시" 안내를 붙였다.
3. 미리보기 설명은 옛 문구에서 "16~31% 낮습니다"만 빼고 썼다.
4. 단가 구역 제목은 "핫딜 글 한 건에 39,000원부터입니다."로, 사례 버튼은 핫딜 사례 탭으로 바꿨다. 목차에는 "인스타·촬영"을 넣었다(순서가 바뀌어 기존 목차로는 위치 표시가 틀어짐).
5. 첫 화면의 "최저가를 걸어도"는 지시대로 옮긴 제목이다. 진행 조건이 아니며, 단가 칸에 "네이버 쇼핑 최저가가 아니어도 됩니다"가 있다.
6. 핫딜 화면용 결정(12-26)의 "일반배포 제외"는 확정본에 없어 넣지 않았다.
7. 교차 비평(GPT·제미나이 각 15개)은 반영하지 않았다. 대부분 지시로 고정된 제목·설명을 바꾸자는 의견이거나 없는 성과 수치를 넣자는 의견이었다.

## 미확인
- 실제 휴대폰 기기, 카톡 앱에서 붙여넣기, Tally 신청 제출, 시트에 열람 기록이 쌓이는지
- 외부 링크(네이버 카페·에펨코리아·뽐뿌·인스타·스레드)의 현재 열림 여부. 확정본과 같은 링크다.

## 클로드 판단의 추가 업그레이드 점검 (승인 전 미반영)
1. 4주 일정표를 핫딜 150만 원 구성(110건)으로 새로 만들기
2. FAQ 첫 질문을 "핫딜 글이 삭제되면요?"로 올리기
3. live_check.py 점검 목록에 새 페이지 추가
