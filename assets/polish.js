/* 18-1: 브랜드 워터마크 + PC(1520px 이상) 섹션 점프 바. cta.js 가 products·sns-products·proposal·press 에서만 불러온다.
   점프 바는 proposal·press 만(products·sns-products 는 왼쪽 목차와 겹친다). */
(function () {
  if (document.getElementById('sp-polish-css')) return;
  var css = document.createElement('style');
  css.id = 'sp-polish-css';
  css.textContent = '.spwm{pointer-events:none;-webkit-user-select:none;user-select:none;text-align:center;padding:10px 16px 14px;font-size:11px;font-weight:700;letter-spacing:.12em;color:#12233D;opacity:.22}'
    + '.spjump{display:none}'
    + '@media (min-width:1520px){'
    + '.spjump{position:fixed;right:6px;top:50%;transform:translateY(-50%);z-index:60;display:flex;flex-direction:column;align-items:flex-end;gap:2px}'
    + '.spjump button{all:unset;cursor:pointer;display:flex;align-items:center;justify-content:flex-end;gap:8px;min-height:24px;min-width:28px}'
    + '.spjump button i{display:block;width:14px;height:3px;border-radius:2px;background:#AEB7C4}'
    + '.spjump button span{display:none;padding:3px 8px;border-radius:6px;background:#12233D;color:#fff;font-size:11.5px;font-weight:700;line-height:1.4;white-space:nowrap}'
    + '.spjump button:hover span,.spjump button:focus-visible span{display:block}'
    + '.spjump button:hover i,.spjump button.on i{width:22px;background:#1E6C78}'
    + '.spjump button:focus-visible{outline:2px solid #1E6C78;border-radius:4px}'
    + '}'
    /* 바깥 여백이 넉넉하면 이름을 항상 보여 준다 */
    + '@media (min-width:1880px){.spjump button span{display:block;background:none;color:#4A5568;padding:0}.spjump button:hover span,.spjump button.on span{color:#155059}}'
    + '@media print{.spjump{display:none}.spwm{display:block;opacity:.35}}';
  document.head.appendChild(css);

  function init() {
    var wm = document.createElement('div');
    wm.className = 'spwm';
    wm.setAttribute('aria-hidden', 'true');
    wm.textContent = '(주)강한사람들 공식 자료';
    document.body.appendChild(wm);
    if (!/\/(proposal|press)[^\/]*$/.test(location.pathname)) return;

    var nav = document.createElement('nav');
    nav.className = 'spjump';
    nav.setAttribute('aria-label', '섹션 바로가기');
    var shown = '';

    function visible(el) { return !!el && el.getClientRects().length > 0; }
    function scrollTo(el) {
      var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
      var y = el === document.body ? 0 : el.getBoundingClientRect().top + window.scrollY - 70;
      window.scrollTo({ top: Math.max(0, y), behavior: calm ? 'auto' : 'smooth' });
    }
    /* 페이지에 이미 있는 목차(사이드바·제안서 목차)는 그 링크를 눌러 기존 동작을 그대로 쓴다. */
    function items() {
      var rail = [].slice.call(document.querySelectorAll('.sprail a[href^="#"]'));
      var toc = rail.length ? rail : [].slice.call(document.querySelectorAll('.jump a')).filter(visible);
      if (toc.length) return toc.map(function (a) {
        return { name: a.textContent.trim(), on: a.classList.contains('on'), go: function () { a.click(); } };
      });
      return [['맨 위', 'body'], ['매체 단가표', '.main-layout'], ['상담 안내', '.spband'], ['담당자', '.spcards']]
        .map(function (p) { return { name: p[0], el: document.querySelector(p[1]) }; })
        .filter(function (p) { return visible(p.el); })
        .map(function (p) { return { name: p.name, on: false, go: function () { scrollTo(p.el); } }; });
    }
    function draw() {
      var list = items();
      var sig = list.map(function (i) { return i.name + (i.on ? '*' : ''); }).join('|');
      if (sig === shown) return;
      shown = sig;
      nav.textContent = '';
      list.forEach(function (it) {
        var b = document.createElement('button');
        b.type = 'button';
        if (it.on) b.className = 'on';
        b.setAttribute('aria-label', it.name);
        var s = document.createElement('span');
        s.textContent = it.name;
        b.appendChild(s);
        b.appendChild(document.createElement('i'));
        b.addEventListener('click', it.go);
        nav.appendChild(b);
      });
    }
    document.body.appendChild(nav);
    draw();
    /* 유형 전환·뷰 전환·늦게 붙는 끝 CTA 를 따라간다 */
    var t;
    new MutationObserver(function (ms) {
      if (ms.every(function (m) { return nav.contains(m.target); })) return;
      clearTimeout(t);
      t = setTimeout(draw, 200);
    }).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ['class', 'hidden'] });
  }
  if (document.readyState === 'complete') init();
  else addEventListener('load', init);
})();
