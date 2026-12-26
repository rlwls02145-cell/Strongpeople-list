/* 담당자별 전화·카톡 분기(?m=)와 직원용 링크 모음(?staff=1) */
/* 18-1: 워터마크·PC 점프 바 */
(function () {
  if (!/\/(products|sns-products|proposal|press)(\.html)?$/.test(location.pathname)) return;
  var s = document.createElement('script'); s.src = './assets/polish.js?v=2'; document.head.appendChild(s);
})();
(function () {
  if (document.querySelector('script[src*="assets/member.js?v=2"]')) return;
  var s = document.createElement('script'); s.src = './assets/member.js?v=2'; document.head.appendChild(s);
})();

/* 카톡 상담 클릭 시 보던 상품·담은 채널 문구 복사(전 페이지) */
(function () {
  if (window.SPKakaoCtx || document.querySelector('script[src*="assets/kakao-ctx.js"]')) return;
  var s = document.createElement('script'); s.src = './assets/kakao-ctx.js?v=2'; document.head.appendChild(s);
})();

/* 무료 샘플 신청 모달(Tally 임베드). ?apply=1 또는 #sample-form 으로 바로 열린다. */
(function () {
  if (window.SPApply || document.querySelector('script[src*="assets/apply.js"]')) return;
  var s = document.createElement('script'); s.src = './assets/apply.js?v=8'; document.head.appendChild(s);
})();

/* 절제된 인터랙션(읽기 진행 바·형광펜·카운트업·스와이프·빛 스침·비포애프터) 공통 파일을 한 번만 불러온다. */
(function () {
  if (document.getElementById('fx-css') || document.querySelector('link[href*="assets/fx.css"]')) return;
  var l = document.createElement('link'); l.id = 'fx-css'; l.rel = 'stylesheet'; l.href = './assets/fx.css?v=6'; document.head.appendChild(l);
  var s = document.createElement('script'); s.src = './assets/fx.js?v=4'; s.defer = true; if (!document.querySelector('script[src*="assets/fx.js"]')) document.head.appendChild(s);
})();

/* 가상 검색화면(.mk)이 있는 페이지에서만 mock.css/js 를 불러온다. */
(function () {
  function load() {
    if (!document.querySelector('.mk')) return;
    if (!document.querySelector('link[href*="assets/mock.css"]')) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = './assets/mock.css?v=3'; document.head.appendChild(l); }
    if (!document.querySelector('script[src*="assets/mock.js?v=4"]')) { var s = document.createElement('script'); s.src = './assets/mock.js?v=4'; s.defer = true; document.head.appendChild(s); }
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
  var file = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  var TALLY = 'https://tally.so/r/GezMLZ' + (/proposal-in-/.test(location.pathname) ? '?source=inbound' : /proposal/.test(location.pathname) ? '?source=outbound' : '?source=' + file);
  document.body.classList.add('p-' + file);
  var KAKAO = (file === 'sns-products' || file === 'instagram') ? 'https://pf.kakao.com/_xezeMn' : 'https://pf.kakao.com/_dMQyG';
  var COPY = {
    'index': ['어떤 채널부터 할지\n같이 정합니다.', '업종과 예산만 적으면 됩니다.'],
    'press': ['업종에 맞는 매체부터\n먼저 추립니다.', '업종과 예산만 적으면 됩니다.'],
    'cafe': ['어느 카페에 올려야 할지 모르겠으면\n업종·지역만 보내면 됩니다.', '카톡에 한 줄이면 됩니다.']
  };
  var c = COPY[file];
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
    + '<div class="spcta-btns">' + a(TALLY, '무료 샘플 받기', 'p') + a(KAKAO, '카톡으로 물어보기') + '</div>'
    + '<p class="spcta-n">신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음</p>';
  var foot = document.querySelector('footer');
  if (foot && foot.parentNode) foot.parentNode.insertBefore(end, foot);
  else document.body.appendChild(end);
  }

  /* 끝 CTA 를 화면 전체 폭으로. 목차 옆 본문 칸에 있으면 칸 밖으로 뺀다 */
  end.classList.add('spband');
  var shell = end.closest('.shell');
  /* sp-wide 페이지는 본문·브릿지와 같은 폭의 상자(wide.css). 사이드바 페이지는 본문 칸 안에 그대로 둔다. */
  if (document.body.classList.contains('sp-wide')) {
    if (!document.body.classList.contains('has-rail') && shell && shell.tagName !== 'MAIN') shell.parentNode.insertBefore(end, shell.nextSibling);
    return;
  }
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

})();

/* 하단 담당자 명함 2장(전 페이지 공통). proposal.html 은 유형별로 숨기는 자체 .bc 가 있어 건너뛴다. */
(function () {
  if (document.querySelector('.bc, .spcards')) return;
  var sec = document.createElement('section');
  sec.className = 'spcards';
  sec.setAttribute('aria-label', '담당자 명함');
  function fig(img, alt, cap) {
    return '<figure><a href="' + img + '" target="_blank" rel="noopener" title="명함 크게 보기"><img src="' + img +
      '" width="1000" height="1250" loading="eager" decoding="sync" alt="' + alt + '"></a><figcaption>' + cap + '</figcaption></figure>';
  }
  sec.innerHTML =
    fig('./assets/img/cards/card-jang.jpg', '강한사람들 장지선 팀장 명함. 대표번호 1800-9014, 휴대전화 010-9284-9609', '네이버·검색·언론 담당 · 장지선 팀장') +
    fig('./assets/img/cards/card-park.jpg', '그느드컴퍼니 박지현 팀장 명함. 대표번호 1800-9014, 휴대전화 010-2878-4616', '인스타·SNS 담당 · 박지현 팀장');
  var foot = document.querySelector('footer');
  if (foot && foot.parentNode) foot.parentNode.insertBefore(sec, foot);
  else document.body.appendChild(sec);
  /* 목차 옆 좁은 본문 칸 안이면 칸 밖(전체 폭)으로 뺀다 */
  var shell = sec.closest('.shell');
  if (shell && shell.tagName !== 'MAIN' && shell.parentNode && !document.body.classList.contains('has-rail')) shell.parentNode.insertBefore(sec, shell.nextSibling);
  /* 회사 푸터는 항상 맨 아래: 끝 CTA → 담당자 명함 → 푸터 */
  var last = document.querySelector('footer.foot');
  if (!last || /\/guide(\.html)?$/.test(location.pathname)) return;
  var band = document.querySelector('.spband');
  if (band && (sec.compareDocumentPosition(band) & Node.DOCUMENT_POSITION_FOLLOWING)) band.parentNode.insertBefore(sec, band.nextSibling);
  sec.parentNode.insertBefore(last, sec.nextSibling);
})();

/* 우측 하단 세로 플로팅: 전화 · 카톡 · 무료 샘플. 전 페이지 공통. 하단 고정 바가 있으면 그 위로 올라선다. */
(function () {
  var file = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  var css = document.createElement('style');
  css.textContent = '.spfloat{position:fixed;right:14px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:72;display:flex;flex-direction:column;gap:10px;transition:opacity .2s,transform .2s}'
    + '.spfloat.off{opacity:0;transform:translateY(8px);pointer-events:none}'
    + '.spfloat a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:60px;height:60px;border-radius:50%!important;background:#fff;color:#12233D;border:1px solid #DDE2E9;box-shadow:0 6px 18px rgba(18,35,61,.18);font-size:10px;font-weight:800;line-height:1;letter-spacing:-.03em;text-decoration:none;white-space:nowrap}'
    + '.spfloat a svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}'
    + '.spfloat a.k{background:#12233D;border-color:#12233D;color:#fff}'
    + '.spfloat a.p{background:#8FCBD2;border-color:#8FCBD2;color:#08262B}'
    + '.spfloat a:hover{filter:brightness(.94)}'
    + '@media (max-width:768px){.spfloat{right:10px;gap:8px}.spfloat a{width:52px;height:52px;font-size:9px}.spfloat a svg{width:19px;height:19px}}'
    + '@media (max-width:700px){.spfloat a{width:42px;height:42px;gap:0}.spfloat a span{display:none}}'
    + '@media print{.spfloat{display:none}}';
  document.head.appendChild(css);
  var ICON = {
    t: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    k: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4c5 0 9 3.1 9 7s-4 7-9 7c-.8 0-1.6-.1-2.3-.2L5 21l1.2-4C4.2 15.7 3 13.5 3 11c0-3.9 4-7 9-7z"/></svg>',
    p: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11h16v9H4zM3 7h18v4H3zM12 7v13M12 7S10.5 3 8 4s0 3 4 3M12 7s1.5-4 4-3 0 3-4 3"/></svg>'
  };
  var nav = document.createElement('nav');
  nav.className = 'spfloat';
  nav.setAttribute('aria-label', '빠른 문의');
  function a(cls, href, label, aria) {
    return '<a class="' + cls + '" href="' + href + '" aria-label="' + aria + '"' + (/^tel:/.test(href) ? '' : ' target="_blank" rel="noopener"') + '>' + ICON[cls] + '<span>' + label + '</span></a>';
  }
  function render() {
    var type = +(document.body.getAttribute('data-type') || 0), prop = /^proposal/.test(file);
    var agency = prop && type === 4;
    var tel = file === 'instagram' ? 'tel:01028784616' : 'tel:18009014';
    var kakao = (file === 'sns-products' || file === 'instagram' || (prop && type === 5)) ? 'https://pf.kakao.com/_xezeMn' : 'https://pf.kakao.com/_dMQyG';
    var src = /proposal-in-/.test(location.pathname) ? '?source=inbound' : prop ? '?source=outbound' : '?source=' + file;
    nav.innerHTML = a('t', tel, '전화', '전화 상담') + a('k', kakao, '카톡', '카카오톡 상담')
      + (agency ? '' : a('p', 'https://tally.so/r/GezMLZ' + src, '무료 샘플', '무료 샘플 받기'));
  }
  render();
  new MutationObserver(render).observe(document.body, { attributes: true, attributeFilter: ['data-type'] });
  document.body.appendChild(nav);

  // 바닥 고정 바(견적·선택·작성 바)는 그 위로 올라서고, 모달이 덮거나 모바일에서 끝 CTA 가 보이면 비켜 준다.
  function busy() {
    var lift = 0, modal = false;
    function fit(e) {
      var st = getComputedStyle(e), r = e.getBoundingClientRect();
      if ((st.position !== 'fixed' && !(st.position === 'sticky' && e.classList.contains('ig-sel'))) || st.display === 'none' || st.visibility === 'hidden' || +st.opacity === 0) return;
      if (!r.height || r.top >= innerHeight || r.bottom < innerHeight - 24 || r.right < innerWidth - 80) return;
      if (r.height > innerHeight * 0.7) modal = true;
      else lift = Math.max(lift, innerHeight - r.top);
    }
    [].forEach.call(document.querySelectorAll('.qbar, .cart-bar, #selBar, .ig-sel, .pickbar, .gbar, .dock, .cartbar, .quote-bar, #cartBar'), fit);
    [innerWidth / 2, innerWidth - 40].forEach(function (x) {
      [].forEach.call(document.elementsFromPoint(x, innerHeight - 8), function (hit) {
        for (var e = hit; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
          if (e !== nav && !nav.contains(e) && !e.classList.contains('sptop')) fit(e);
        }
      });
    });
    var to = lift ? (lift + 10) + 'px' : '';
    if (nav.style.bottom !== to) { nav.style.bottom = to; setTimeout(function () { dispatchEvent(new Event('sp:dock')); }, 0); }
    if (modal) return true;
    var end = document.querySelector('.spband');
    if (end && innerWidth <= 768) { var r = end.getBoundingClientRect(); if (r.top < innerHeight - 120 && r.bottom > innerHeight - 200) return true; }
    return false;
  }
  var queued = false;
  function update() { queued = false; nav.classList.toggle('off', busy()); }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  addEventListener('scroll', queue, { passive: true, capture: true });
  addEventListener('resize', queue);
  document.addEventListener('click', function () { setTimeout(queue, 60); });
  document.addEventListener('change', function () { setTimeout(queue, 60); });
  document.addEventListener('transitionend', queue);
  update();
  addEventListener('load', function () { setTimeout(update, 200); });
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
    [].forEach.call(document.querySelectorAll('.spfloat:not(.off), .pickbar, .dock, .cartbar, .quote-bar, .gbar, #selBar, #cartBar'), function (e) {
      var st = getComputedStyle(e), r = e.getBoundingClientRect();
      if (st.position !== 'fixed' || st.display === 'none' || st.visibility === 'hidden' || +st.opacity === 0) return;
      if (r.height && r.right > innerWidth - 64 && r.top < innerHeight && (e.classList.contains('spfloat') || r.bottom > innerHeight - 140)) base = Math.max(base, innerHeight - r.top + 10);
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
  addEventListener('sp:dock', queue);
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
    if (!tally && !/^(\.\/[\w-]*|[\w-]+\.html)([?#]|$)/.test(raw)) return;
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

/* ? · ! 도움말 열고 닫기: 버튼 바로 다음(또는 data-qh 로 지정한) 패널 */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('.qh');
  [].forEach.call(document.querySelectorAll('.qh[aria-expanded="true"]'), function (x) {
    if (x === b || (e.target.closest && e.target.closest('.qh-pop'))) return;
    x.setAttribute('aria-expanded', 'false');
    var p = x.getAttribute('data-qh') ? document.getElementById(x.getAttribute('data-qh')) : x.nextElementSibling;
    if (p) p.hidden = true;
  });
  if (!b) return;
  var pop = b.getAttribute('data-qh') ? document.getElementById(b.getAttribute('data-qh')) : b.nextElementSibling;
  if (!pop) return;
  var open = pop.hidden;
  pop.hidden = !open;
  b.setAttribute('aria-expanded', String(open));
});

/* 15차: 하단 공통 브릿지 — 상품 → 채널 리스트 → 진행 사례 → 작성 가이드. 카드를 누르면 하위 목록이 펼쳐진다. 진행 사례·작성 가이드 페이지에는 두지 않는다. */
(function () {
  if (!document.body.classList.contains('sp-wide') || document.querySelector('.spbridge')) return;
  var file = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  if (file === 'references' || file === 'guide') return;
  var client = document.documentElement.classList.contains('client') || /[?&]client=1/.test(location.search);
  var STEPS = [
    ['상품', '무엇을 맡길지 고릅니다', ['products', 'sns-products'], [['products', '전체 상품'], ['sns-products', 'SNS 상품']]],
    ['채널 리스트', '올릴 곳과 단가를 봅니다', ['cafe', 'index', 'instagram', 'press'], [['cafe', '카페 리스트'], ['index', '핫딜 리스트'], ['instagram', '인스타 리스트'], ['press', '언론사 리스트']]],
    ['진행 사례', '실제 발행 글을 확인합니다', ['references'], [['references?tab=cafe', '카페'], ['references?tab=hotdeal', '핫딜'], ['references?tab=thread', '스레드'], ['references?tab=blog', '블로그'], ['references?tab=press', '언론 기사']]],
    ['작성 가이드', '원고 방향을 적어 보냅니다', ['guide'], [['guide?product=cafe', '카페 바이럴'], ['guide?product=cafe-sns', 'SNS 확산형'], ['guide?product=thread', '스레드'], ['guide?product=blog', '블로그'], ['guide?product=press', '언론'], ['guide?product=hotdeal', '핫딜'], ['guide?product=danggeun', '당근']]]
  ];
  function url(p) {
    var parts = p.split('?'), q = [parts[1], client ? 'client=1' : ''].filter(Boolean).join('&');
    return './' + (parts[0] === 'index' ? '' : parts[0]) + (q ? '?' + q : '');
  }
  var nav = document.createElement('nav');
  nav.className = 'spbridge';
  nav.setAttribute('aria-label', '다음 단계');
  nav.innerHTML = STEPS.map(function (s, i) {
    var here = s[2].indexOf(file) >= 0;
    return '<details name="spbridge"' + (here ? ' class="on"' : '') + '><summary><i>' + (i + 1) + '</i><b>' + s[0] + ' <em aria-hidden="true">▾</em></b><span>' + s[1] + '</span></summary><ul>'
      + s[3].map(function (l) { return '<li><a href="' + url(l[0]) + '"' + (l[0] === file ? ' aria-current="page"' : '') + '>' + l[1] + ' →</a></li>'; }).join('') + '</ul></details>';
  }).join('');
  var at = document.querySelector('.spband') || document.querySelector('.spcards') || document.querySelector('footer');
  if (at && at.parentNode) at.parentNode.insertBefore(nav, at);
  else document.body.appendChild(nav);
  var shell = nav.closest('.shell');
  if (shell && shell.tagName !== 'MAIN' && !document.body.classList.contains('has-rail')) shell.parentNode.insertBefore(nav, shell.nextSibling);
})();
