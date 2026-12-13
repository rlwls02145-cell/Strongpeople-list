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

/* 모바일: 가로 스크롤 분류 줄 → 눌러서 내려 고르는 드롭다운 (원래 버튼을 대신 눌러 준다) */
(function () {
  var TARGETS = [['#catTabs', '업종 고르기'], ['#tabs', '분류 고르기'], ['#chips', '업종 고르기'], ['#chChips', '채널 고르기'],
    ['#bdChips', '금액대 고르기'], ['#goalTabs', '목적 고르기'], ['.chapbar-in', '바로가기'], ['.mobtoc-in', '바로가기'], ['.chx-groups', '분류 고르기']];
  function label(el) {
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label');
    var t = el.cloneNode(true);
    [].forEach.call(t.querySelectorAll('br'), function (b) { b.replaceWith(' '); });
    [].forEach.call(t.querySelectorAll('small,em,b,span,i'), function (n) { n.prepend(' '); });
    return t.textContent.replace(/\s+/g, ' ').trim();
  }
  function make(box, name) {
    if (box.__mdrop) return;
    box.__mdrop = true;
    var sel = document.createElement('select');
    sel.className = 'mdrop';
    sel.setAttribute('aria-label', name);
    box.parentNode.insertBefore(sel, box);
    box.classList.add('mdrop-src');
    var items = [], head = 0;
    function sync() {
      items = [].slice.call(box.querySelectorAll('button, a'));
      var on = -1;
      items.forEach(function (it, i) {
        if (it.classList.contains('on') || it.classList.contains('active') || it.getAttribute('aria-selected') === 'true' || it.getAttribute('aria-pressed') === 'true') on = i;
      });
      head = on < 0 ? 1 : 0;
      sel.innerHTML = '';
      if (head) sel.add(new Option(name, ''));
      items.forEach(function (it, i) { var o = new Option(label(it), i); o.disabled = !!it.disabled; sel.add(o); });
      sel.selectedIndex = on < 0 ? 0 : on;
    }
    sel.onchange = function () { var it = items[sel.selectedIndex - head]; if (it) it.click(); };
    new MutationObserver(sync).observe(box, { childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'aria-selected', 'aria-pressed'] });
    sync();
  }
  var queued = false;
  function scan() {
    queued = false;
    TARGETS.forEach(function (t) {
      [].forEach.call(document.querySelectorAll(t[0]), function (box) { make(box, t[1]); });
    });
  }
  scan();
  new MutationObserver(function () { if (!queued) { queued = true; requestAnimationFrame(scan); } })
    .observe(document.body, { childList: true, subtree: true });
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

  /* 끝 CTA 를 화면 전체 폭으로. 목차 옆 본문 칸에 있으면 칸 밖으로 뺀다 */
  end.classList.add('spband');
  var shell = end.closest('.shell');
  if (shell && shell.tagName !== 'MAIN') shell.parentNode.insertBefore(end, shell.nextSibling);
  function bleed() {
    end.style.marginLeft = end.style.marginRight = '0px';
    end.style.width = 'auto';
    var r = end.getBoundingClientRect(), w = document.documentElement.clientWidth;
    end.style.marginLeft = -r.left + 'px';
    end.style.marginRight = -(w - r.right) + 'px';
  }
  bleed();
  addEventListener('resize', bleed);
  addEventListener('load', bleed);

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

/* 맨 위로(↑): 9개 페이지 공통. 아래에 붙은 상담 버튼·견적함 바가 있으면 그 위에 올라선다. */
(function () {
  var b = document.createElement('button');
  b.type = 'button';
  b.className = 'sptop';
  b.setAttribute('aria-label', '맨 위로');
  b.textContent = '↑';
  document.body.appendChild(b);
  b.addEventListener('click', function () {
    var root = document.documentElement, prev = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    root.style.scrollBehavior = prev;
  });
  function place() {
    queued = false;
    b.classList.toggle('on', scrollY > 600);
    var base = 16;
    [].forEach.call(document.querySelectorAll('.spfab:not(.off), .mob-cta, .pickbar, .dock, .cartbar, .quote-bar, #selBar, #cartBar'), function (e) {
      var st = getComputedStyle(e), r = e.getBoundingClientRect();
      if (st.position !== 'fixed' || st.display === 'none' || st.visibility === 'hidden' || +st.opacity === 0) return;
      if (r.height && r.right > innerWidth - 64 && r.top < innerHeight && r.bottom > innerHeight - 140) base = Math.max(base, innerHeight - r.top + 10);
    });
    // 이름을 모르는 바닥 바도 비켜 간다.
    [].forEach.call(document.elementsFromPoint(innerWidth - 36, innerHeight - base - 4), function (e) {
      for (; e && e !== document.body && e !== document.documentElement && e !== b; e = e.parentElement) {
        var st = getComputedStyle(e), r = e.getBoundingClientRect();
        if (st.position === 'fixed' && r.height < 200) { base = Math.max(base, innerHeight - r.top + 10); break; }
      }
    });
    b.style.bottom = base + 'px';
  }
  var queued = false;
  function queue() { if (!queued) { queued = true; setTimeout(place, 80); } }
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', queue);
  addEventListener('transitionend', queue);
  document.addEventListener('click', function () { setTimeout(queue, 300); });
  place();
})();
