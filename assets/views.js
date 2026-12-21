/* 12차: products·sns-products 뷰 전환. 사이드바(.sprail)가 가리키는 섹션 1개만 보이고, 아래에 '다음 보기' 버튼이 붙는다. */
(function () {
  var rail = document.querySelector('.sprail');
  if (!rail) return;
  var views = [].slice.call(rail.querySelectorAll('a[href^="#"]')).map(function (a) {
    return { a: a, el: document.getElementById(a.getAttribute('href').slice(1)) };
  }).filter(function (v) { return v.el; });
  if (!views.length) return;
  var cur = -1;
  var word = rail.getAttribute('data-next') || '다음 보기';
  views.forEach(function (v) { v.el.classList.add('sv'); });
  var wraps = [].slice.call(document.querySelectorAll('[data-sv-wrap]'));
  var host = views[0].el.closest('.content') || views[0].el.parentNode;
  var tail = views[views.length - 1].el;
  while (tail.parentNode !== host) tail = tail.parentNode;
  var next = document.createElement('div');
  next.className = 'sv-next';
  next.innerHTML = '<button type="button"></button>';
  host.insertBefore(next, tail.nextSibling);

  function label(a) { return a.textContent.trim(); }
  function navH() {
    var h = document.querySelector('header.topbar, header.spbar');
    var n = h ? h.offsetHeight : 60;
    document.documentElement.style.setProperty('--nav-h', n + 'px');
    return n;
  }
  function scrollToEl(el) {
    var off = navH() + (innerWidth <= 900 ? rail.offsetHeight : 0) + 10;
    window.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + scrollY - off), behavior: 'instant' });
  }
  function show(i) {
    cur = i;
    views.forEach(function (v, k) {
      v.el.classList.toggle('sv-off', k !== i);
      v.a.classList.toggle('on', k === i);
      if (k === i) v.a.setAttribute('aria-current', 'true'); else v.a.removeAttribute('aria-current');
    });
    wraps.forEach(function (w) { w.classList.toggle('sv-off', !w.contains(views[i].el)); });
    var a = views[i].a;
    if (rail.scrollWidth > rail.clientWidth) rail.scrollLeft = Math.max(0, a.offsetLeft - (rail.clientWidth - a.offsetWidth) / 2);
    var n = views[i + 1];
    next.hidden = !n;
    if (n) next.firstChild.textContent = word + ' → ' + label(n.a);
    dispatchEvent(new Event('resize'));
  }
  function resolve(hash) {
    if (!hash || hash.length < 2 || hash.indexOf('=') > -1) return null;
    var el = document.getElementById(hash.slice(1));
    if (!el) return null;
    var box = el.closest('.sv');
    for (var i = 0; i < views.length; i++) if (views[i].el === box) return { i: i, el: el };
    return null;
  }
  function open(r, push, hash) {
    show(r.i);
    if (push && location.hash !== hash) history.pushState(null, '', location.pathname + location.search + hash);
    if (r.el !== views[r.i].el) { r.el.dispatchEvent(new CustomEvent('sv-reveal', { bubbles: true })); scrollToEl(r.el); }
    else scrollToEl(r.el);
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.target === '_blank' || !a.hash || a.pathname !== location.pathname) return;
    var r = resolve(a.hash);
    if (!r) return;
    e.preventDefault();
    open(r, true, a.hash);
  });
  next.firstChild.addEventListener('click', function () {
    var v = views[cur + 1];
    if (v) open({ i: cur + 1, el: v.el }, true, '#' + v.el.id);
  });
  function fromHash() {
    var r = resolve(location.hash);
    if (r) { if (r.i !== cur || r.el !== views[r.i].el) open(r, false); }
    else if (!location.hash && cur !== 0) show(0);
  }
  addEventListener('hashchange', fromHash);
  addEventListener('popstate', fromHash);
  navH();
  var first = resolve(location.hash);
  show(first ? first.i : 0);
  if (first) addEventListener('load', function () { setTimeout(function () { open(first, false); }, 300); });
})();
