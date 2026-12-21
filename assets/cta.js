/* 담당자별 전화·카톡 분기(?m=)와 직원용 링크 모음(?staff=1) */
(function () {
  if (document.querySelector('script[src*="assets/member.js"]')) return;
  var s = document.createElement('script'); s.src = './assets/member.js?v=1'; document.head.appendChild(s);
})();

/* 무료 샘플 신청 모달(Tally 임베드). ?apply=1 또는 #sample-form 으로 바로 열린다. */
(function () {
  if (window.SPApply || document.querySelector('script[src*="assets/apply.js"]')) return;
  var s = document.createElement('script'); s.src = './assets/apply.js?v=2'; document.head.appendChild(s);
})();

/* 절제된 인터랙션(읽기 진행 바·형광펜·카운트업·스와이프·빛 스침·비포애프터) 공통 파일을 한 번만 불러온다. */
(function () {
  if (document.getElementById('fx-css') || document.querySelector('link[href*="assets/fx.css"]')) return;
  var l = document.createElement('link'); l.id = 'fx-css'; l.rel = 'stylesheet'; l.href = './assets/fx.css?v=4'; document.head.appendChild(l);
  var s = document.createElement('script'); s.src = './assets/fx.js?v=4'; s.defer = true; if (!document.querySelector('script[src*="assets/fx.js"]')) document.head.appendChild(s);
})();

/* 가상 검색화면(.mk)이 있는 페이지에서만 mock.css/js 를 불러온다. */
(function () {
  function load() {
    if (!document.querySelector('.mk')) return;
    if (!document.querySelector('link[href*="assets/mock.css"]')) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = './assets/mock.css?v=3'; document.head.appendChild(l); }
    if (!document.querySelector('script[src*="assets/mock.js"]')) { var s = document.createElement('script'); s.src = './assets/mock.js?v=3'; s.defer = true; document.head.appendChild(s); }
    else if (window.mkArm) window.mkArm();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load); else load();
  addEventListener('load', load);
})();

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
    ['#bdChips', '금액대 고르기'], ['.chapbar-in', '바로가기'], ['.mobtoc-in', '바로가기'], ['.chx-groups', '분류 고르기'],
    ['#priceChips', '단가대 고르기'], ['#dtabs', '보고 싶은 항목'], ['.tabs', '분류 고르기'], ['#indchips', '업종 고르기'], ['.mtabs', '분류 고르기'],
    ['.modal-tabs', '보기 고르기'], ['.hero-chips', '바로가기'], ['#pbChips', '담은 상품 (고르면 빠집니다)']];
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
      items = [].slice.call(box.querySelectorAll('button, a')).filter(function (it) { return getComputedStyle(it).display !== 'none'; });
      var on = -1;
      items.forEach(function (it, i) {
        if (it.classList.contains('on') || it.classList.contains('active') || it.getAttribute('aria-selected') === 'true' || it.getAttribute('aria-pressed') === 'true') on = i;
      });
      head = on < 0 ? 1 : 0;
      sel.innerHTML = '';
      sel.hidden = !items.length;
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
  var TALLY = 'https://tally.so/r/GezMLZ' + (/proposal-in-/.test(location.pathname) ? '?source=inbound' : /proposal/.test(location.pathname) ? '?source=outbound' : '');
  var file = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  document.body.classList.add('p-' + file);
  var TEL = file === 'instagram' ? 'tel:01028784616' : 'tel:18009014';
  var KAKAO = (file === 'sns-products' || file === 'instagram') ? 'https://pf.kakao.com/_xezeMn' : 'https://pf.kakao.com/_dMQyG';
  var COPY = {
    'index': ['어떤 채널부터 할지\n같이 정합니다.', '업종과 예산만 적어 주십시오.'],
    'press': ['업종에 맞는 매체부터\n먼저 추립니다.', '업종과 예산만 적어 주십시오.'],
    'cafe': ['어느 카페에 올려야 할지 모르겠으면\n업종·지역만 보내 주십시오.', '카톡에 한 줄이면 됩니다.']
  };
  var c = COPY[file];
  /* 대행사 제안서(type=4)는 무료 샘플 대신 전화·카톡 직통 */
  var agency = /^proposal(-in-[24])?$/.test(file) && document.body.getAttribute('data-type') === '4';
  

  function a(href, label, cls) {
    return '<a class="' + (cls || '') + '" href="' + href + '"' + (/^tel:/.test(href) ? '' : ' target="_blank" rel="noopener"') + '>' + label + '</a>';
  }
  var own = document.querySelector('section.cta');   // 이미 끝 CTA 가 있으면 새로 넣지 않는다
  var end = own || document.createElement('section');
  if (!own) {
  if (!c) return;
  end.className = 'spcta';
  end.setAttribute('aria-label', '무료 샘플 · 상담');
  end.innerHTML = '<p class="spcta-k">FREE SAMPLE</p><h2>' + c[0].replace('\n', ' <br>') + '</h2>'
    + '<p class="spcta-s">' + c[1] + '</p>'
    + '<div class="spcta-btns">' + a(TALLY, /proposal/.test(location.pathname) ? '30초 신청' : '무료 샘플 받기', 'p') + a(KAKAO, '카톡으로 물어보기') + '</div>'
    + '<p class="spcta-n">신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음</p>';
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

  if (file === 'guide') return;   // 가이드는 자체 [작성 내용 복사] 바를 쓴다(카톡 채널 버튼 없음)
  var fab = document.createElement('div');
  fab.className = 'spfab off';
  fab.innerHTML = agency ? a(TEL, '전화 상담', 't') + a(KAKAO, '단가 비교 카톡', 'k') : a(TEL, '전화 상담', 't') + a(KAKAO, '카톡 상담', 'k') + a(TALLY, /proposal/.test(location.pathname) ? '30초 신청' : '무료 샘플 받기', 'p');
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
    fab.classList.toggle('off', endSeen || bottomBusy());
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  addEventListener('scroll', queue, { passive: true, capture: true });
  addEventListener('resize', queue);
  document.addEventListener('click', function () { setTimeout(queue, 60); });
  update();
  addEventListener('load', function () { setTimeout(update, 200); });
})();

/* 하단 담당자 명함 2장(전 페이지 공통). proposal.html 은 유형별로 숨기는 자체 .bc 가 있어 건너뛴다. */
(function () {
  if (document.querySelector('.bc, .spcards')) return;
  var sec = document.createElement('section');
  sec.className = 'spcards';
  sec.setAttribute('aria-label', '담당자 명함');
  function fig(img, alt, cap) {
    return '<figure><a href="' + img + '" target="_blank" rel="noopener" title="명함 크게 보기"><img src="' + img +
      '" width="1000" height="1250" loading="lazy" alt="' + alt + '"></a><figcaption>' + cap + '</figcaption></figure>';
  }
  sec.innerHTML =
    fig('./assets/img/cards/card-jang.jpg', '강한사람들 장지선 팀장 명함. 대표번호 1800-9014, 휴대전화 010-9284-9609', '네이버·검색·언론 담당 · 장지선 팀장') +
    fig('./assets/img/cards/card-park.jpg', '그느드컴퍼니 박지현 팀장 명함. 대표번호 1800-9014, 휴대전화 010-2878-4616', '인스타·SNS 담당 · 박지현 팀장');
  var foot = document.querySelector('footer');
  if (foot && foot.parentNode) foot.parentNode.insertBefore(sec, foot);
  else document.body.appendChild(sec);
  /* 목차 옆 좁은 본문 칸 안이면 칸 밖(전체 폭)으로 뺀다 */
  var shell = sec.closest('.shell');
  if (shell && shell.tagName !== 'MAIN' && shell.parentNode) shell.parentNode.insertBefore(sec, shell.nextSibling);
  /* 회사 푸터는 항상 맨 아래: 끝 CTA → 담당자 명함 → 푸터 */
  var last = document.querySelector('footer.foot');
  if (!last || /guide\.html$/.test(location.pathname)) return;
  var band = document.querySelector('.spband');
  if (band && (sec.compareDocumentPosition(band) & Node.DOCUMENT_POSITION_FOLLOWING)) band.parentNode.insertBefore(sec, band.nextSibling);
  sec.parentNode.insertBefore(last, sec.nextSibling);
})();

/* 제안서 모바일(768px 이하) 하단 고정 퀵 바: 카톡 상담 · 전체 단가표. 유형별로 도착 링크를 바꾼다. */
(function () {
  var isProp = /proposal/.test(location.pathname);
  if (/guide\.html/.test(location.pathname) || document.querySelector('.gbar')) return;
  if (!isProp && document.querySelector('.spquick')) return;   // products·sns-products·references 는 자체 하단 바가 있다
  if (!isProp) {
    /* 그 밖의 모든 페이지: 제안서와 같은 하단 바 (전화 상담 · 카톡 상담 · 신청) — 모바일 768px 이하에서 늘 보인다 */
    var gf = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
    var gb = document.createElement('nav');
    gb.className = 'spquick';
    gb.setAttribute('aria-label', '빠른 문의');
    var gk = (gf === 'sns-products' || gf === 'instagram') ? 'https://pf.kakao.com/_xezeMn' : 'https://pf.kakao.com/_dMQyG';
    gb.innerHTML = '<a class="t" href="' + (gf === 'instagram' ? 'tel:01028784616' : 'tel:18009014') + '">전화 상담</a><a class="k" href="' + gk + '" target="_blank" rel="noopener">카톡 상담</a>' +
      '<a class="p" href="https://tally.so/r/GezMLZ" target="_blank" rel="noopener">무료 샘플 받기</a>';
    document.body.appendChild(gb);
    document.body.classList.add('has-spquick');
    return;
  }
  var bar = document.createElement('nav');
  bar.className = 'spquick';
  bar.setAttribute('aria-label', '빠른 문의');
  var KAK = { 5: 'https://pf.kakao.com/_xezeMn' }, DEF_K = 'https://pf.kakao.com/_dMQyG';
  var PRICE = { 1: ['products.html', '전체 단가표'], 2: ['index.html', '핫딜 단가표'], 3: ['products.html', '전체 상품'], 4: ['products.html', '공급 단가표'], 5: ['sns-products.html', 'SNS 상품'] };
  function client() { return '?client=1'; }
  function render() {
    var t = +(document.body.getAttribute('data-type') || 1), pr = PRICE[t] || PRICE[1];
    bar.innerHTML = '<a class="t" href="tel:18009014">전화 상담</a><a class="k" href="' + (KAK[t] || DEF_K) + '" target="_blank" rel="noopener">카톡 상담</a>' +
      '<a class="p" href="./' + pr[0] + client() + '">' + pr[1] + ' 보기</a>';
  }
  render();
  new MutationObserver(render).observe(document.body, { attributes: true, attributeFilter: ['data-type'] });
  document.body.appendChild(bar);
  document.body.classList.add('has-spquick');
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
    [].forEach.call(document.querySelectorAll('.spfab:not(.off), .spquick, .mob-cta, .pickbar, .dock, .cartbar, .quote-bar, .gbar, #selBar, #cartBar'), function (e) {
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
    b.style.bottom = (base + (innerWidth <= 768 ? 40 : 0)) + 'px';
  }
  var queued = false;
  function queue() { if (!queued) { queued = true; setTimeout(place, 80); } }
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', queue);
  addEventListener('transitionend', queue);
  document.addEventListener('click', function () { setTimeout(queue, 300); });
  place();
})();

/* 유입 구분 이어받기: 주소에 ?source=inbound|outbound 가 붙어 오면 탈리 버튼과 내부 페이지 링크가 그대로 이어받는다.
   값이 없거나 다른 값이면 각 링크의 기본값(proposal.html 은 outbound)을 그대로 둔다. */
(function () {
  var src = new URLSearchParams(location.search).get('source');
  if (src !== 'inbound' && src !== 'outbound') return;
  function patch(a) {
    var raw = a.getAttribute('href') || '';
    var tally = /^https:\/\/tally\.so\/r\/GezMLZ/.test(raw);
    if (!tally && !/^(\.\/)?[\w-]+\.html([?#]|$)/.test(raw)) return;
    var u = new URL(raw, location.href);
    if (u.searchParams.get('source') === src) return;
    u.searchParams.set('source', src);
    a.setAttribute('href', tally ? u.href : './' + u.pathname.split('/').pop() + u.search + u.hash);
  }
  function run() { Array.prototype.forEach.call(document.querySelectorAll('a[href]'), patch); }
  run();
  addEventListener('load', run);
  ['click', 'auxclick', 'contextmenu'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (a) patch(a);
    }, true);
  });
})();
