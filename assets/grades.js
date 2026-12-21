/* 카페바이럴 등급 4종: 단가 · 구성 예시 (cafe.html · products.html 공용). ○○ 자리에 브랜드가 들어간다. */
window.GRADE_SAMPLES = {
  '스탠다드': {
    point: '원고는 주시고, 댓글 1 + 대댓글 1',
    title: '영양제 뭐 드세요?',
    body: '요즘 아침마다 너무 처져요ㅠ\n드시는 거 있으면 알려 주세요.',
    replies: [['댓글', '저는 ○○ 먹고 있어요.'], ['대댓글', '오 검색해 볼게요!']]
  },
  '디럭스': {
    point: '원고도 저희가 쓰고, 댓글 1 + 대댓글 1',
    title: '아침에 못 일어나는 분들 저만 그런가요',
    body: '알람 다섯 개 맞춰도 겨우 일어나던 사람이에요.\n커피로 버티다가 속만 버렸고요.\n언니가 ○○ 챙겨 먹으라길래 한 달째인데,\n일단 오전에 덜 멍해요.\n다들 뭐 드시는지도 궁금해요.',
    replies: [['댓글', '○○ 저도 들어봤어요. 맛은 어때요?'], ['대댓글', '알약이라 맛은 거의 없었어요.']]
  },
  '프리미엄': {
    point: '원고도 저희가 쓰고, 댓글 2 + 대댓글 2',
    title: '○○ 한 달 먹어 본 솔직 후기',
    body: '광고 보고는 안 샀는데, 동네 엄마가 먹길래 샀어요.\n좋았던 건 챙겨 먹기 편한 거,\n아쉬운 건 통이 생각보다 큰 거.\n재구매는 할 것 같아요.',
    replies: [['댓글', '가격대 어느 정도예요?'], ['대댓글', '공식몰 묶음이 제일 낫더라고요.'], ['댓글', '아이도 같이 먹어도 되나요?'], ['대댓글', '연령은 상세페이지에 나와 있어요. 꼭 확인하세요.']]
  },
  '로얄': {
    point: '원고도 저희가 쓰고, 댓글 5 + 대댓글 5 (대화가 길게 쌓입니다)',
    title: '영양제 유목민 끝낼 수 있을까요',
    body: '지금까지 산 것만 서랍 한 칸이에요.\n이번엔 성분표 보고 ○○로 정했는데,\n먼저 드신 분들 얘기 좀 듣고 싶어요.',
    replies: [['댓글', '저 두 통째요.'], ['대댓글', '오 계속 드시는 이유가 있어요?'], ['댓글', '성분 비교해 보고 저도 그걸로 갔어요.'], ['대댓글', '비교하신 거 조금만 알려 주세요!'], ['댓글', '할인은 언제 해요?'], ['대댓글', '월초에 한 번씩 뜨던데요.'], ['댓글', '속 불편하진 않았어요?'], ['대댓글', '저는 식후에 먹어서 괜찮았어요.'], ['댓글', '후기 또 남겨 주세요.'], ['대댓글', '한 달 뒤에 올릴게요.']]
  }
};
window.gradeSampleHTML = function (name) {
  var g = window.GRADE_SAMPLES[name];
  if (!g) return '';
  var e = function (s) { return String(s).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); };
  var lab = function (t) { return '<span class="gs-lab">[' + t + ']</span>'; };
  return '<details class="gsample"><summary>' + e(name) + ' 예시 보기</summary><div class="gs-body" tabindex="0" role="region" aria-label="' + e(name) + ' 구성 예시">'
    + '<p class="gs-point">' + e(g.point) + '</p>'
    + '<div class="gs-sec">' + lab('제목') + '<p class="gs-title">' + e(g.title) + '</p></div>'
    + '<div class="gs-sec">' + lab('내용') + '<p class="gs-text">' + e(g.body).replace(/\n/g, ' <br>') + '</p></div>'
    + '<ul>' + g.replies.map(function (r) { return '<li class="' + (r[0] === '대댓글' ? 're' : '') + '"><b>[' + r[0] + ']</b><span>' + e(r[1]) + '</span></li>'; }).join('') + '</ul></div></details>';
};
