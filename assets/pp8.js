/* 12차: 대표 파워페이지 8 카드(products 06 · sns-products 공용). */
(function () {
  var A = [
    ['일상의 모든것', 'daily.all_', '64.6만', 50, '생활 정보·쇼핑 큐레이션 · 최대 도달', '정보·일상', 'info'],
    ['남녀생활백서', 'menwgirl', '39.4만', 40, '비교·공감형 릴스 · 밈 · 저장·공유', '정보·공감', 'info'],
    ['여행, 여기서 행복할 것', 'travel_behappyhere', '33.2만', 60, '국내 여행·숙소·핫플 정보', '여행·핫플', 'travel'],
    ['이슈포인트', 'issue__point', '25.3만', 30, '이슈·트렌드 뉴스 톤 소식', '이슈·연예', 'enter'],
    ['오늘밥뭐먹을래', '5neul.bab', '18.9만', 40, '푸드·레시피·신상 먹거리', '푸드', 'food'],
    ['일상기록', 'rest_behappyhere', '16.7만', 40, '감성 텍스트 카드 · 높은 저장률', '감성·일상', 'travel'],
    ['꽃분이', 'kkotbun_beauty', '13.7만', 40, '뷰티·제품 집중 소개', '뷰티', 'beauty'],
    ['먹을까', 'meogeulkka', '9.2만', 30, '카페·디저트·신상', '푸드', 'food']
  ];
  var CLQ = new URLSearchParams(location.search).get('client') === '1' ? 'client=1' : '';
  function man(n) { return n >= 10000 ? (Math.round(n / 1000) / 10) + '만' : n.toLocaleString('ko-KR'); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function card(a, i, o) {
    var th = ((window.PowerThreads && window.PowerThreads.list) || []).filter(function (t) { return t[2] === a[1]; })[0];
    return '<article class="pp8-card" data-h="' + a[1] + '">'
      + '<div class="pp8-l1">'
      + '<span class="pp8-no">0' + (i + 1) + '</span><div class="pp8-id"><h3 class="pp8-n"><a href="./instagram.html?tier=power' + (CLQ ? '&' + CLQ : '') + '">' + esc(a[0]) + '</a></h3>'
      + (window.PowerThreads ? window.PowerThreads.icons(a[1], esc(a[0]), !!th) : '') + '</div>'
      + '<div class="pp8-num1"><span class="pp8-fr"><small>팔로워</small> <span class="pp8-f">' + a[2] + '</span></span><span class="pp8-p">' + (a[3] * 10000).toLocaleString('ko-KR') + '원</span></div></div>'
      + '<div class="pp8-l2"><p class="pp8-d">' + esc(a[4]) + '</p><span class="pp8-story">스토리/하이라이트 1종 무료</span>'
      + '</div>'
      + '<div class="pp8-l3">'
      + (o.link
        ? '<a class="pp8-btn" href="./sns-products.html?' + (CLQ ? CLQ : '') + '#powerpage">상세·단가</a>'
        : '<button class="pp8-btn" type="button" data-explore="' + a[6] + '" data-q="' + esc(a[0]) + '">상세·단가</button>')
      + '</div></article>';
  }
  function html(o) { o = o || {}; return '<div class="pp8-grid">' + A.map(function (a, i) { return card(a, i, o); }).join('') + '</div>'; }
  function enhance(root) {
    var cards = [].slice.call((root || document).querySelectorAll('.pp8-card'));
    if (!cards.length) return;
    fetch('./followers.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(function (d) {
      cards.forEach(function (c) { var x = d.accounts[c.dataset.h]; if (x && x.followers) c.querySelector('.pp8-f').textContent = (Math.round(x.followers / 1000) / 10) + '만'; });
    }).catch(function () {});
  }
  window.PP8 = {
    html: html, enhance: enhance,
    mount: function (box, o) { box.innerHTML = html(o); enhance(box); }
  };
})();
