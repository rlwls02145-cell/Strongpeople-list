# PR-FINAL-APPLY-1 통합·핫딜 제안서 반영 결과 (2026-12-26)

**70개 항목을 모두 반영했다. 혜택률은 통합 42.9 → 49.7 → 54.0 → 57.1%, 핫딜 42.9 → 48.8 → 53.5 → 56.3%다.**
핫딜 500만 원은 지정한 구성대로 계산하면 56.3%라 예상한 57~58%에 못 미친다. 숫자를 맞추지 않고 그대로 적었다.
할 일: 핫딜 막대를 정가 기준으로 그린 것(아래 1번)이 괜찮은지 확인.

## 단가 검산표 (만 원, VAT 별도)

| 패키지 | 구성(신청 = 1+1 무료 같은 건수) | 신청 정가 | 1+1 무료 | 대량 보너스 | 합계 정가 | 혜택률 | 건수(신청+1+1+보너스) |
|---|---|---|---|---|---|---|---|
| 통합 50 | 카페 10 · 카페핫딜 5 · 스레드 5(1+1 없음) | 52 | 35.5 | 0 | 87.5 | 42.9% | 20+15+0=35 |
| 통합 150 | 카페 50 · 카페핫딜 5 · 블로그 10 · 스레드 10(1+1 없음) | 152.5 | 122.5 | 23 | 298 | 49.7% | 75+65+10=150 |
| 통합 200 | 카페 55 · 카페핫딜 5 · 블로그 35 | 200 | 188 | 47 | 435 | 54.0% | 95+95+25=215 |
| 통합 500 | 카페 235 · 카페핫딜 10 · 블로그 30 | 500 | 484 | 181 | 1,165 | 57.1% | 275+275+100=650 |
| 핫딜 50 | 카페핫딜 5 · 카페 10 · 스레드 5(1+1 없음) | 52 | 35.5 | 0 | 87.5 | 42.9% | 20+15+0=35 |
| 핫딜 150 | 카페핫딜 5 · 커뮤니티 10 · 카페 25 · 블로그 5 · 스레드 10(1+1 없음) | 150 | 120 | 23 | 293 | 48.8% | 55+45+10=110 |
| 핫딜 200 | 카페핫딜 15 · 커뮤니티 10 · 카페 40 · 블로그 5 | 200 | 183 | 47 | 430 | 53.5% | 70+70+25=165 |
| 핫딜 500 | 카페핫딜 35 · 커뮤니티 20 · 카페 135 · 블로그 5 | 500 | 462 | 181 | 1,143 | 56.3% | 195+195+100=490 |

- 혜택률 = 1 − 예산 ÷ 합계 정가. 단가: 카페 디럭스 1.6 · 카페핫딜 디럭스 4.9 · 커뮤니티 핫딜 5 · 블로그 2단계 2.5 · 스레드 1단계 2.3.
- 1+1 무료분: 카페 1.6 · 스탠다드 핫딜 3.9 · 디럭스 핫딜 4.9 · 스레드 2.3.
- 50만 원과 통합 150만 원은 신청 정가가 예산보다 2만 · 2.5만 원 많다. 그만큼 깎아준 값이다.

## 알아둘 점

1. **핫딜 막대는 정가 기준이다.** 확정된 A안 구성은 건수로 세면 카페가 핫딜보다 길다(500만 원: 카페 270건, 핫딜 110건). 구성을 바꾸지 않고 핫딜 막대를 가장 길게 하려고 1칸을 정가 2만 원으로 잡고, 카페·커뮤니티 핫딜을 한 막대로 합쳤다. 화면에도 "막대는 건수가 아니라 정가로 그렸습니다. 1칸이 2만 원입니다."라고 적었다. 칸 수는 반올림이다.
2. **50만 원은 통합과 핫딜 구성이 같다.** 보고서 A안 그대로다.
3. **하단 안내를 지우면서 "수량 할인 중복 안 됨"이 화면에서 사라졌다.** 할인 중복 문의에는 상담에서 답해야 한다. "등급별 단가 보기" 링크도 함께 빠졌다.
4. **일정표 예시는 160건 그대로다.** 150만 원 구성이 150건으로 바뀌어 "150만 원 구성"이라는 말만 뺐다.
5. **[미확인]** 카톡방에 매건 공유하는지, 대량 보너스 글도 A/S 제외인지. 화면에는 둘 다 적지 않았다.

## 화면 확인

- PC 1440px·모바일 390px에서 두 파일의 예산 탭 4개를 모두 눌렀다. 가로 넘침 0, 스크립트 오류 0, 옛 문구 잔존 0.
- 상담 버튼을 누르면 1+1과 대량 보너스가 나뉜 문구가 복사된다.
- 배포본(proposal.strongpeople-ad.com)도 비로그인 브라우저로 같은 검사를 통과했다. `live_check.py --render`는 PASS(페이지 20개, 파일 31개).

## 교차 비평 (GPT·제미나이, 핫딜 제안서 앞부분 약 9천 자)

- 반영: "막대 1칸은 정가 2만 원"이 직관적이지 않다 → 건수가 아니라 정가 기준이라고 풀어 씀.
- 보류(대표 확정 문구): 첫 화면 제목·부제, "7일 뒤 추천 글로 고칩니다".
- 보류(이번 범위 밖): 팔로워 집계 기준일, 패키지 스레드 5건과 단품 최소 10건의 차이, 상위노출 환불 규정, 크몽 실적을 위로 올리기, 채널 선택표, 버튼 문구 통일, 부가세 포함 금액, 그 밖의 근거 자료 보강.

## ID별 결과

| ID | 상태 | 파일:줄번호 | 커밋 SHA | 실측 숫자/주석 |
|---|---|---|---|---|
| AIT-01 | [O] | proposal-opus-final.html:8,13 | 6801901 | 검색 설명·카톡 미리보기 2곳, 핫딜은 AIT-54로 대체 |
| AIT-02 | [O] | proposal-opus-final.html:411 | 6801901 | 핫딜은 A안 부제로 대체 |
| AIT-03 | [O] | proposal-opus-final.html:420<br>proposal-opus-hotdeal.html:420 | 6801901 |  |
| AIT-04 | [O] | proposal-opus-final.html:421<br>proposal-opus-hotdeal.html:421 | 6801901 |  |
| AIT-05 | [O] | proposal-opus-final.html:429<br>proposal-opus-hotdeal.html:428 | 6801901 |  |
| AIT-06 | [O] | proposal-opus-final.html:432<br>proposal-opus-hotdeal.html:432 | 6801901 |  |
| AIT-07 | [O] | proposal-opus-final.html:432<br>proposal-opus-hotdeal.html:432 | 6801901 |  |
| AIT-08 | [O] | proposal-opus-final.html:432<br>proposal-opus-hotdeal.html:432 | 6801901 |  |
| AIT-09 | [O] | proposal-opus-final.html:433<br>proposal-opus-hotdeal.html:431 | 6801901 |  |
| AIT-10 | [O] | proposal-opus-final.html:433<br>proposal-opus-hotdeal.html:431 | 6801901 |  |
| AIT-11 | [O] | proposal-opus-final.html:433<br>proposal-opus-hotdeal.html:431 | 6801901 |  |
| AIT-12 | [O] | proposal-opus-final.html:434<br>proposal-opus-hotdeal.html:433 | 6801901 |  |
| AIT-13 | [O] | proposal-opus-final.html:434<br>proposal-opus-hotdeal.html:433 | 6801901 | 2곳 |
| AIT-14 | [O] | proposal-opus-final.html:434<br>proposal-opus-hotdeal.html:433 | 6801901 |  |
| AIT-15 | [O] | proposal-opus-final.html:434<br>proposal-opus-hotdeal.html:433 | 6801901 |  |
| AIT-16 | [O] | proposal-opus-final.html:434<br>proposal-opus-hotdeal.html:433 | 6801901 |  |
| AIT-17 | [O] | proposal-opus-final.html:435<br>proposal-opus-hotdeal.html:434 | 6801901 |  |
| AIT-18 | [O] | proposal-opus-final.html:435<br>proposal-opus-hotdeal.html:434 | 6801901 |  |
| AIT-19 | [O] | proposal-opus-final.html:436<br>proposal-opus-hotdeal.html:435 | 6801901 |  |
| AIT-20 | [O] | proposal-opus-final.html:437<br>proposal-opus-hotdeal.html:436 | 6801901 |  |
| AIT-21 | [O] | proposal-opus-final.html:438<br>proposal-opus-hotdeal.html:437 | 6801901 |  |
| AIT-22 | [O] | proposal-opus-final.html:439<br>proposal-opus-hotdeal.html:438 | 6801901 |  |
| AIT-23 | [O] | proposal-opus-final.html:440<br>proposal-opus-hotdeal.html:439 | 6801901 |  |
| AIT-24 | [O] | proposal-opus-final.html:441<br>proposal-opus-hotdeal.html:440 | 6801901 |  |
| AIT-25 | [O] | proposal-opus-final.html:442<br>proposal-opus-hotdeal.html:441 | 6801901 |  |
| AIT-26 | [O] | proposal-opus-final.html:447<br>proposal-opus-hotdeal.html:498 | 6801901 |  |
| AIT-27 | [O] | proposal-opus-final.html:449<br>proposal-opus-hotdeal.html:500 | 6801901 |  |
| AIT-28 | [O] | proposal-opus-final.html:451<br>proposal-opus-hotdeal.html:502 | 6801901 |  |
| AIT-29 | [O] | proposal-opus-final.html:456<br>proposal-opus-hotdeal.html:507 | 6801901 |  |
| AIT-30 | [O] | proposal-opus-final.html:457<br>proposal-opus-hotdeal.html:508 | 6801901 |  |
| AIT-31 | [O] | proposal-opus-final.html:459<br>proposal-opus-hotdeal.html:510 | 6801901 |  |
| AIT-32 | [O] | proposal-opus-final.html:465<br>proposal-opus-hotdeal.html:516 | 6801901 |  |
| AIT-33 | [O] | proposal-opus-final.html:466<br>proposal-opus-hotdeal.html:517 | 6801901 |  |
| AIT-34 | [O] | proposal-opus-final.html:466<br>proposal-opus-hotdeal.html:517 | 6801901 |  |
| AIT-35 | [O] | proposal-opus-final.html:467<br>proposal-opus-hotdeal.html:518 | 6801901 |  |
| AIT-36 | [O] | proposal-opus-final.html:468,544<br>proposal-opus-hotdeal.html:519,542 | 6801901 | 2곳 |
| AIT-37 | [O] | proposal-opus-final.html:473<br>proposal-opus-hotdeal.html:446 | 6801901 |  |
| AIT-38 | [O] | proposal-opus-final.html:503<br>proposal-opus-hotdeal.html:476 | 6801901 |  |
| AIT-39 | [O] | proposal-opus-final.html:540<br>proposal-opus-hotdeal.html:537 | 6801901 |  |
| AIT-40 | [O*] | proposal-opus-final.html:540<br>proposal-opus-hotdeal.html:537 | 6801901 | 매건 공유 여부 미확인이라 "올릴 때마다"는 안 씀 |
| AIT-41 | [O] | proposal-opus-final.html:540<br>proposal-opus-hotdeal.html:537 | 6801901 |  |
| AIT-42 | [O] | proposal-opus-final.html:543<br>proposal-opus-hotdeal.html:541 | 6801901 | 일정 예시 160건은 150만 원 구성(이제 150건)과 분리해 제목에서 "150만 원 구성" 삭제 |
| AIT-43 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-44 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-45 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-46 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-47 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-48 | [O] | proposal-opus-final.html:544<br>proposal-opus-hotdeal.html:542 | 6801901 |  |
| AIT-49 | [O] | proposal-opus-final.html:547<br>proposal-opus-hotdeal.html:545 | 6801901 |  |
| AIT-50 | [O] | proposal-opus-final.html:547<br>proposal-opus-hotdeal.html:545 | 6801901 |  |
| AIT-51 | [O] | proposal-opus-final.html:547<br>proposal-opus-hotdeal.html:545 | 6801901 |  |
| AIT-52 | [O*] | proposal-opus-final.html:547<br>proposal-opus-hotdeal.html:545 | 6801901 | 안 받는 업종 문장을 합침. 근거 proposal-v2.html |
| AIT-53 | [O] | proposal-opus-final.html:550<br>proposal-opus-hotdeal.html:548 | 6801901 |  |
| AIT-54 | [O] | proposal-opus-hotdeal.html:9,14 | 6801901 |  |
| AIT-55 | [O] | proposal-opus-hotdeal.html:446 | 6801901 |  |
| AIT-56 | [O] | proposal-opus-hotdeal.html:539 | 6801901 |  |
| FACT-1 | [O] | proposal-opus-final.html:430<br>proposal-opus-hotdeal.html:429 | 6801901 | 1+1 없는 등급과 맞춤 |
| FACT-2 | [O] | proposal-opus-final.html:547<br>proposal-opus-hotdeal.html:545 | 6801901 | AIT-52와 같은 줄 |
| HERO-1 제목 | [O] | proposal-opus-hotdeal.html:8,13,410 | 6801901 | 브라우저 제목·og:title·첫 화면 모두 |
| HERO-2 부제·미리보기 | [O] | proposal-opus-hotdeal.html:9,14,411 | 6801901 | 설명·og:description·부제 |
| HERO-3 단가 제목 | [O] | proposal-opus-hotdeal.html:427 | 6801901 |  |
| TEXT-1 복사 안내 추가줄 | [O] | proposal-opus-final.html:691<br>proposal-opus-hotdeal.html:697 | 6801901 | 담당자 링크(?m=)에서도 노출 확인 |
| TEXT-2 하단 안내 삭제 | [O] | proposal-opus-final.html:472~<br>proposal-opus-hotdeal.html:445~ | 6801901 | 삭제 문구 잔존 0건. 옛 문구가 다시 들어오면 빌드가 멈춤 |
| BUDGET-50 | [O] | proposal-opus-final.html:475<br>proposal-opus-hotdeal.html:449 | 6801901 | 통합·핫딜 42.9% |
| BUDGET-150 | [O] | proposal-opus-final.html:480<br>proposal-opus-hotdeal.html:454 | 6801901 | 통합 49.7% · 핫딜 48.8% |
| BUDGET-200 | [O] | proposal-opus-final.html:487<br>proposal-opus-hotdeal.html:461 | 6801901 | 통합 54.0% · 핫딜 53.5% |
| BUDGET-500 | [O*] | proposal-opus-final.html:493<br>proposal-opus-hotdeal.html:467 | 6801901 | 통합 57.1% · 핫딜 **56.3%**. 핫딜은 예상 57~58%보다 낮지만 계산값 그대로 적음 |
| BAR-통합 카페 최장 | [O] | proposal-opus-final.html:493 | 6801901 | 1칸 = 1건. 카페 20·100·110·470칸 |
| BAR-핫딜 핫딜 최장 | [O*] | proposal-opus-hotdeal.html:448 | 6801901 | 1칸 = 정가 2만 원, 카페·커뮤니티 핫딜 합산 22·71·116·253칸 |
| CHECK 자동 검산 | [O] | tools/build_proposals.py:80 | 6801901 | 두 파일 8개 구성 PASS. 틀린 값 2종(혜택률 58.0%, 정가 1,250만)을 넣으면 빌드가 멈추는 것 확인 |

**합계: 70개 = [O] 66 + [O*] 4 + [△] 0 + [X] 0 + [-] 0** (AIT 56 + 사실 교정 2 + 첫 화면 3 + 공통 문구 2 + 패키지 4 + 막대 2 + 검산 1)

[O*]는 반영했지만 사실 확인이나 계산 결과 때문에 조건이 붙은 항목이다.

## 바뀐 내용 · 클로드 판단의 추가 업그레이드 점검

- 바뀐 내용: 제안서 2개, 빌드 도구와 핫딜 원본 3개, `CLAUDE.md`·`DECISIONS.md`. `proposal.html`·`references.html`·`hotdeal-*.html`·`index.html`은 건드리지 않았다.
- 추가 제안(미반영): 패키지 스레드 5건이 단품 최소 10건보다 적은 이유를 상담 답변으로 정해두면 좋다.
