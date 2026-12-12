/* 끝 지점 CTA + 떠 있는 상담 버튼. 문구는 페이지별로 COPY 에서만 고친다. */
/* '카페·핫딜' 가운뎃점 앞뒤에서 줄이 갈라지지 않게 앞뒤를 붙여 둔다(화면 글자에만 적용). */
(function () {
  function glue(root) {
    [].forEach.call(root.querySelectorAll('h1,h2,h3,h4,p,li,.tagline,.sec-lede'), function (el) {
      var w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), t;
      while ((t = w.nextNode())) {
        var v = t.nodeValue.replace(/([^\s\u2060])·(?=[^\s\u2060])/g, '$1\u2060·\u2060');
        if (v !== t.nodeValue) t.nodeValue = v;
      }
    });
  }
  glue(document.body);
  document.addEventListener('click', function () { setTimeout(function () { glue(document.body); }, 120); });
})();

(function () {
  var TALLY = 'https://tally.so/r/GezMLZ';
  var file = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  document.body.classList.add('p-' + file);
  var KAKAO = file === 'sns-products' ? 'https://pf.kakao.com/_xezeMn' : 'https://pf.kakao.com/_dMQyG';
  var COPY = {
    'index': ['어디부터 걸지\n모르겠죠?', '업종이랑 예산만 적어 주세요.\n걸 채널부터 추려서 보냅니다.'],
    'press': ['브랜드명 검색하면\n기사 한 줄 뜨나요?', '비어 있으면 거기부터입니다.\n맞는 매체부터 골라 봅니다.'],
    'cafe': ['3,000곳 넘게\n다 볼 필요 없습니다.', '업종이랑 지역만 주세요.\n먹히는 카페부터 추립니다.']
  };
  var c = COPY[file];
  

  function a(href, label, cls) {
    return '<a class="' + (cls || '') + '" href="' + href + '" target="_blank" rel="noopener">' + label + '</a>';
  }
  var own = document.querySelector('section.cta');   // 이미 끝 CTA 가 있으면 새로 넣지 않는다
  var end = own || document.createElement('section');
  if (!own) {
  if (!c) return;
  end.className = 'spcta';
  end.setAttribute('aria-label', '무료 기획안 · 상담');
  end.innerHTML = '<p class="spcta-k">FREE PLAN</p><h2>' + c[0].replace('\n', '<br>') + '</h2>'
    + '<p class="spcta-s">' + c[1] + '</p>'
    + '<div class="spcta-btns">' + a(TALLY, '무료 기획안 받기', 'p') + a(KAKAO, '카톡으로 물어보기') + '</div>'
    + '<p class="spcta-n">적는 데 1분 · 기획안은 비용 없음 · 안 맞으면 안 하셔도 됩니다</p>';
  var foot = document.querySelector('footer');
  if (foot && foot.parentNode) foot.parentNode.insertBefore(end, foot);
  else document.body.appendChild(end);
  }

  if (document.querySelector('.mob-cta')) return;   // 자체 하단 바가 있는 페이지
  var fab = document.createElement('div');
  fab.className = 'spfab off';
  fab.innerHTML = a(TALLY, '무료 기획안 받기', 'p') + a(KAKAO, '카톡 상담');
  document.body.appendChild(fab);

  // 견적함 바·모달처럼 바닥에 붙은 것이 있으면 비켜 준다.
  function bottomBusy() {
    var els = document.elementsFromPoint(innerWidth / 2, innerHeight - 8);
    for (var i = 0; i < els.length; i++) {
      for (var e = els[i]; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
        if (e === fab) break;
        if (getComputedStyle(e).position === 'fixed') return true;
      }
    }
    return false;
  }
  var queued = false;
  function update() {
    queued = false;
    var r = end.getBoundingClientRect();
    var endSeen = r.top < innerHeight && r.bottom > 0;
    var scroller = [].some.call(document.querySelectorAll('*[data-spscroll]'), function (s) { return s.scrollTop > 500; });
    fab.classList.toggle('off', !(scrollY > 500 || scroller) || endSeen || bottomBusy());
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  addEventListener('scroll', queue, { passive: true, capture: true });
  addEventListener('resize', queue);
  document.addEventListener('click', function () { setTimeout(queue, 60); });
})();
