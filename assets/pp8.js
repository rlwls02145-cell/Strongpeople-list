/* 12차: 대표 파워페이지 8 카드(products 06 · sns-products 공용). calc 옵션이면 2곳 이상 체크 시 크로스 할인 바를 띄운다. */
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
  var CROSS = { 2: [10, 1], 3: [15, 2], 4: [20, 4] };
  var CLQ = new URLSearchParams(location.search).get('client') === '1' ? 'client=1' : '';
  function man(n) { return n >= 10000 ? (Math.round(n / 1000) / 10) + '만' : n.toLocaleString('ko-KR'); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function card(a, i, o) {
    var th = ((window.PowerThreads && window.PowerThreads.list) || []).filter(function (t) { return t[2] === a[1]; })[0];
    return '<article class="pp8-card" data-h="' + a[1] + '">'
      + '<div class="pp8-l1">'
      + (o.calc ? '<label class="pp8-ck"><input type="checkbox" value="' + i + '" aria-label="' + esc(a[0]) + ' 묶음에 담기"></label>' : '')
      + '<span class="pp8-no">0' + (i + 1) + '</span><div class="pp8-id"><h3 class="pp8-n"><a href="./instagram.html?tier=power' + (CLQ ? '&' + CLQ : '') + '">' + esc(a[0]) + '</a></h3>'
      + '<p class="pp8-h"><a href="https://www.instagram.com/' + a[1] + '/" target="_blank" rel="noopener">@' + a[1] + ' ↗</a></p></div>'
      + '<div class="pp8-num1"><span class="pp8-f">' + a[2] + '</span><span class="pp8-p">건당 ' + a[3] + '만원</span></div></div>'
      + '<div class="pp8-l2"><p class="pp8-d">' + esc(a[4]) + '</p><span class="pp8-story">스토리/하이라이트 1종 무료</span>'
      + (th ? '<a class="pp8-th" href="https://www.threads.com/@' + a[1] + '" target="_blank" rel="noopener">스레드 ' + th[1] + ' ↗</a>' : '') + '</div>'
      + '<div class="pp8-l3"><p class="pp8-perf"></p>'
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
    fetch('./data/insta_posts.json').then(function (r) { return r.json(); }).then(function (d) {
      cards.forEach(function (c) {
        var a = (d.accounts || []).filter(function (x) { return x.h === c.dataset.h; })[0];
        if (!a) return;
        var best = function (k) { return a.posts.filter(function (p) { return p[k]; }).sort(function (x, y) { return y[k] - x[k]; })[0]; };
        var v = best('views'), l = best('likes'), p = v || l;
        if (!p) return;
        c.querySelector('.pp8-perf').innerHTML = '<a href="https://www.instagram.com/' + esc(p.u) + '" target="_blank" rel="noopener">'
          + (v ? '릴스 조회 ' + man(v.views) : '') + (v && l ? ' · ' : '') + (l ? '좋아요 ' + man(l.likes) : '') + ' ↗</a>';
      });
    }).catch(function () {});
  }
  function calcBar(box) {
    var bar = document.createElement('div');
    bar.className = 'ig-sel pp8-bar'; bar.hidden = true;
    bar.innerHTML = '<p aria-live="polite"></p><button type="button" class="pp8-copy">카톡 복사</button><button type="button" class="pp8-clear">해제</button>';
    document.body.appendChild(bar);
    var text = '';
    function paint() {
      var sel = [].slice.call(box.querySelectorAll('.pp8-ck input:checked')).map(function (x) { return A[+x.value]; });
      var n = sel.length, sum = sel.reduce(function (s, a) { return s + a[3]; }, 0), r = CROSS[Math.min(n, 4)];
      /* 다른 섹션을 보는 동안에는 바를 숨긴다 */
      bar.hidden = !n || !box.offsetParent;
      bar.classList.toggle('on', !bar.hidden);
      if (!n) return;
      var p = bar.querySelector('p');
      if (!r) { p.innerHTML = '<b>1곳 선택</b> 1곳 더 고르면 10% 할인 + 스토리 1회'; text = ''; bar.querySelector('.pp8-copy').disabled = true; return; }
      var pay = sum * (100 - r[0]) / 100;
      bar.querySelector('.pp8-copy').disabled = false;
      p.innerHTML = '<b>' + n + '곳</b> <s>' + sum + '만원</s> <strong>' + pay + '만원</strong> <em>' + r[0] + '%↓ · 스토리 ' + r[1] + '회 무료</em>';
      text = '[파워페이지 묶음 문의] ' + sel.map(function (a) { return a[0]; }).join(', ') + ' · ' + n + '곳 ' + sum + '만원 → ' + pay + '만원 (' + r[0] + '% 할인 · 스토리 ' + r[1] + '회, VAT 별도)';
    }
    box.addEventListener('change', paint);
    addEventListener('resize', paint);
    bar.querySelector('.pp8-clear').addEventListener('click', function () {
      [].forEach.call(box.querySelectorAll('.pp8-ck input'), function (x) { x.checked = false; }); paint();
    });
    bar.querySelector('.pp8-copy').addEventListener('click', function () {
      var b = this, done = function () { b.textContent = '복사됨'; setTimeout(function () { b.textContent = '카톡 복사'; }, 1500); };
      navigator.clipboard.writeText(text).then(done, function () { window.prompt('아래 문구를 복사하십시오', text); });
    });
  }
  window.PP8 = {
    html: html, enhance: enhance,
    mount: function (box, o) { box.innerHTML = html(o); enhance(box); if (o && o.calc) calcBar(box); }
  };
})();
