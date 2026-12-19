# v2 개편 19건 결과 (2026-12-19)

바뀐 내용
- instagram: 파워페이지 8곳 대표 게시물 4건 토글, 체크→카톡(_xezeMn) 문의 문구 복사+합계, 건당 예산 필터·가성비 순, 초기 HTML 164곳 고정
- references: 인스타 탭 카톡 3곳 박지현 팀장(_xezeMn), 그 밖 탭은 _dMQyG 유지, 당근마켓 미변경
- products: 목차 9칸(메인 6종 개별+추가 18종+패키지+진행), 패키지 취소선→↓→할인가+할인%·1+1 배지, 히어로 훅, 월 구독 독립 카드, WHY 압축, 담기 안내+상황별 조합 3종
- index: 1+1 쌍둥이 카드(신청 1건 + 무료 1건 0원·상당액·건당 체감), 행별 AS 가능/불가·제한 배지
- cafe 체감 건당 1줄, sns-products 스레드 3단계·15일 업로드 카드, guide ../press.html 문구 정리+안내 1줄
- tools/update_insta_followers.py(AI 크레딧 0, 공식 API·CSV 보정·--check)

알아둘 점
- 인스타 164곳 최저 단가가 15만 원이라 5·10만 원 이하 필터는 0건 → 20·30·50만 원 이하로 둠
- 팔로워 164곳 모두 미확인 상태: Secrets IG_ACCESS_TOKEN·IG_USER_ID가 없으면 숫자는 그대로
- v2에는 press.html이 없어 언론사 링크는 ../press.html(v1) 유지, 그 페이지의 가이드 복귀는 v1 guide로 감

클로드 판단의 추가 업그레이드 점검
- live_check.py는 v2 페이지를 보지 않음 → PAGES에 v2 추가 제안(승인 전 미반영)
