# WEB-SOURCE-INBOUND-FIX-1227 결과

**결론: 수리·배포 완료. 실서버 32개 조합 FAIL 0건(390px·1440px). 대표가 따로 할 일은 없습니다.**
`?source=inbound`로 열면 첫 인사가 재거래용으로 바뀌고 버튼·신청폼·카톡 첫 줄까지 inbound로 전달됩니다. 파라미터가 없거나 outbound면 그대로입니다.

## 바뀐 내용 (코드 커밋 ea53979)
| ID | 내용 | 위치 |
|---|---|---|
| 1-a | 첫 인사·title·버튼·내부 링크 전환 | `tools/build_proposals.py:331`(생성기) → `assets/inbound.js`, `proposal-opus-final.html:934` |
| 1-b | 주소의 inbound가 링크의 outbound보다 우선 | `assets/apply.js:9` |
| 1-c | 카톡 복사 첫 줄 `다시 문의드립니다` | `proposal-opus-final.html:880` |
| 2 | 옛 `proposal-inbound-*`·`proposal-opus-inbound-*` 8개 200·inbound 유지 | 아래 표 |

opus 4종 외에 고객에게 보내는 정식 주소(`proposal-final|hotdeal|agency|insta`)도 같은 빌드라 함께 고쳐졌습니다.

## 실서버 비교 (proposal.strongpeople-ad.com)
`?client=1`에 source를 붙여 측정. apply 값은 버튼을 눌러 뜬 Tally iframe 주소에서 읽었습니다(Tally 요청은 차단해 실제 접수 없음).
인바운드 주소 행의 '버튼' 칸 앞 숫자는 HTTP 상태입니다. 표의 첫 문구는 앞부분만 잘라 적었습니다.

| 주소 | source | 버튼 href | apply.js | 첫 문구 | 카톡 첫 줄 | 판정 |
|---|---|---|---|---|---|---|
| proposal-opus-final | inbound | 9개 inbound | inbound | 다시 인사드립니다, 강한사람들입니다. 요즘도 이런 말 들으시나요? 카페 글, 블로 | 통합 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-final | outbound | 9개 outbound | outbound | 검색까지 한 분을 놓치면 아깝습니다. 카페 글, 블로그, 기사는 저희가 쓰고 올립 | 통합 제안서 보고 문의드립니다. | PASS |
| proposal-opus-final | (없음) | 9개 outbound | outbound | 검색까지 한 분을 놓치면 아깝습니다. 카페 글, 블로그, 기사는 저희가 쓰고 올립 | 통합 제안서 보고 문의드립니다. | PASS |
| proposal-opus-hotdeal | inbound | 9개 inbound | inbound | 전에 맡겨주셔서 고마웠습니다. 이번 핫딜에는 후기 글도 같이 올려보시죠. | 핫딜 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-hotdeal | outbound | 9개 outbound | outbound | 가격 보고 바로 사는 사람, 생각보다 적습니다. | 핫딜 제안서 보고 문의드립니다. | PASS |
| proposal-opus-hotdeal | (없음) | 9개 outbound | outbound | 가격 보고 바로 사는 사람, 생각보다 적습니다. | 핫딜 제안서 보고 문의드립니다. | PASS |
| proposal-opus-agency | inbound | 10개 inbound | inbound | 전에 같이 일했던 강한사람들입니다. 고객사가 이렇게 물으면 난감하시죠. 지워진 카 | 대행사 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-agency | outbound | 10개 outbound | outbound | 고객사가 이렇게 물으면 난감합니다. 지워진 카페 글은 1개월 동안 무료 재발행. | 대행사 제안서 보고 문의드립니다. | PASS |
| proposal-opus-agency | (없음) | 10개 outbound | outbound | 고객사가 이렇게 물으면 난감합니다. 지워진 카페 글은 1개월 동안 무료 재발행. | 대행사 제안서 보고 문의드립니다. | PASS |
| proposal-opus-insta | inbound | 12개 inbound | inbound | 전에 함께해 주셔서 감사했습니다. 요즘 인스타 반응은 어떠신가요? 팔로워 합쳐 2 | 인스타 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-insta | outbound | 12개 outbound | outbound | 팔로워가 적으면 잘 만든 카드뉴스도 몇 명 못 봅니다. 팔로워 합쳐 221만, 인 | 인스타 제안서 보고 문의드립니다. | PASS |
| proposal-opus-insta | (없음) | 12개 outbound | outbound | 팔로워가 적으면 잘 만든 카드뉴스도 몇 명 못 봅니다. 팔로워 합쳐 221만, 인 | 인스타 제안서 보고 문의드립니다. | PASS |
| proposal-final | inbound | 9개 inbound | inbound | 다시 인사드립니다, 강한사람들입니다. 요즘도 이런 말 들으시나요? 카페 글, 블로 | 통합 제안서 보고 다시 문의드립니다. | PASS |
| proposal-final | outbound | 9개 outbound | outbound | 검색까지 한 분을 놓치면 아깝습니다. 카페 글, 블로그, 기사는 저희가 쓰고 올립 | 통합 제안서 보고 문의드립니다. | PASS |
| proposal-final | (없음) | 9개 outbound | outbound | 검색까지 한 분을 놓치면 아깝습니다. 카페 글, 블로그, 기사는 저희가 쓰고 올립 | 통합 제안서 보고 문의드립니다. | PASS |
| proposal-hotdeal | inbound | 9개 inbound | inbound | 전에 맡겨주셔서 고마웠습니다. 이번 핫딜에는 후기 글도 같이 올려보시죠. | 핫딜 제안서 보고 다시 문의드립니다. | PASS |
| proposal-hotdeal | outbound | 9개 outbound | outbound | 가격 보고 바로 사는 사람, 생각보다 적습니다. | 핫딜 제안서 보고 문의드립니다. | PASS |
| proposal-hotdeal | (없음) | 9개 outbound | outbound | 가격 보고 바로 사는 사람, 생각보다 적습니다. | 핫딜 제안서 보고 문의드립니다. | PASS |
| proposal-agency | inbound | 10개 inbound | inbound | 전에 같이 일했던 강한사람들입니다. 고객사가 이렇게 물으면 난감하시죠. 지워진 카 | 대행사 제안서 보고 다시 문의드립니다. | PASS |
| proposal-agency | outbound | 10개 outbound | outbound | 고객사가 이렇게 물으면 난감합니다. 지워진 카페 글은 1개월 동안 무료 재발행. | 대행사 제안서 보고 문의드립니다. | PASS |
| proposal-agency | (없음) | 10개 outbound | outbound | 고객사가 이렇게 물으면 난감합니다. 지워진 카페 글은 1개월 동안 무료 재발행. | 대행사 제안서 보고 문의드립니다. | PASS |
| proposal-insta | inbound | 12개 inbound | inbound | 전에 함께해 주셔서 감사했습니다. 요즘 인스타 반응은 어떠신가요? 팔로워 합쳐 2 | 인스타 제안서 보고 다시 문의드립니다. | PASS |
| proposal-insta | outbound | 12개 outbound | outbound | 팔로워가 적으면 잘 만든 카드뉴스도 몇 명 못 봅니다. 팔로워 합쳐 221만, 인 | 인스타 제안서 보고 문의드립니다. | PASS |
| proposal-insta | (없음) | 12개 outbound | outbound | 팔로워가 적으면 잘 만든 카드뉴스도 몇 명 못 봅니다. 팔로워 합쳐 221만, 인 | 인스타 제안서 보고 문의드립니다. | PASS |
| proposal-opus-inbound-final | (옛·인바운드 주소) | 200 · 9개 inbound | inbound | 다시 인사드립니다, 강한사람들입니다. 요즘도 이런 말 들으시나요? 카페 글, 블로 | 통합 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-inbound-hotdeal | (옛·인바운드 주소) | 200 · 9개 inbound | inbound | 전에 맡겨주셔서 고마웠습니다. 이번 핫딜에는 후기 글도 같이 올려보시죠. | 핫딜 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-inbound-agency | (옛·인바운드 주소) | 200 · 10개 inbound | inbound | 전에 같이 일했던 강한사람들입니다. 고객사가 이렇게 물으면 난감하시죠. 지워진 카 | 대행사 제안서 보고 다시 문의드립니다. | PASS |
| proposal-opus-inbound-insta | (옛·인바운드 주소) | 200 · 12개 inbound | inbound | 전에 함께해 주셔서 감사했습니다. 요즘 인스타 반응은 어떠신가요? 팔로워 합쳐 2 | 인스타 제안서 보고 다시 문의드립니다. | PASS |
| proposal-inbound-final | (옛·인바운드 주소) | 200 · 9개 inbound | inbound | 다시 인사드립니다, 강한사람들입니다. 요즘도 이런 말 들으시나요? 카페 글, 블로 | 통합 제안서 보고 다시 문의드립니다. | PASS |
| proposal-inbound-hotdeal | (옛·인바운드 주소) | 200 · 9개 inbound | inbound | 전에 맡겨주셔서 고마웠습니다. 이번 핫딜에는 후기 글도 같이 올려보시죠. | 핫딜 제안서 보고 다시 문의드립니다. | PASS |
| proposal-inbound-agency | (옛·인바운드 주소) | 200 · 10개 inbound | inbound | 전에 같이 일했던 강한사람들입니다. 고객사가 이렇게 물으면 난감하시죠. 지워진 카 | 대행사 제안서 보고 다시 문의드립니다. | PASS |
| proposal-inbound-insta | (옛·인바운드 주소) | 200 · 12개 inbound | inbound | 전에 함께해 주셔서 감사했습니다. 요즘 인스타 반응은 어떠신가요? 팔로워 합쳐 2 | 인스타 제안서 보고 다시 문의드립니다. | PASS |

## 알아둘 점
- 카톡·메일 링크 미리보기(og:title·설명)는 `?source=inbound`를 붙여도 첫 연락용 그대로입니다. 미리보기 봇이 스크립트를 실행하지 않기 때문이며, 미리보기까지 재거래용이어야 하면 `proposal-inbound-*` 주소를 보내야 합니다.
- Tally 실제 접수 1건의 source 값은 확인하지 않았습니다(폼에 전달되는 주소까지만 확인).
- 문구는 기존 인바운드 정본(`variants.json`)을 그대로 썼고 새 카피는 없습니다.

## 클로드 판단의 추가 업그레이드 점검
없음
