/* 왼쪽 사이드바(모바일 칩) 현재 섹션 표시. 링크 대상에 data-rail 을 붙여 스크롤 여백을 맞춘다. */
(function () {
  var rail = document.querySelector('.sprail');
  if (!rail) return;
  var links = [].slice.call(rail.querySelectorAll('a[href^="#"]'));
  var current = null, lock = 0, queued = false;
  function target(a) { return document.getElementById(a.getAttribute('href').slice(1)); }
  function mark() { links.forEach(function (a) { var t = target(a); if (t) t.setAttribute('data-rail', ''); }); }
  function set(a) {
    if (!a || a === current) return;
    current = a;
    links.forEach(function (x) {
      x.classList.toggle('on', x === a);
      if (x === a) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current');
    });
    if (rail.scrollWidth > rail.clientWidth) rail.scrollTo({ left: Math.max(0, a.offsetLeft - (rail.clientWidth - a.offsetWidth) / 2), behavior: 'smooth' });
  }
  function spy() {
    queued = false;
    if (Date.now() < lock) return;
    var line = rail.getBoundingClientRect().top + (innerWidth <= 900 ? rail.offsetHeight : 0) + 120;
    var best = links[0];
    links.forEach(function (a) { var t = target(a); if (t && t.getClientRects().length && t.getBoundingClientRect().top <= line) best = a; });
    if (scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) best = links[links.length - 1];
    set(best);
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(spy); } }
  function height() {
    var h = document.querySelector('header.topbar, header.spbar');
    if (h) document.documentElement.style.setProperty('--nav-h', h.offsetHeight + 'px');
  }
  rail.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (a) { lock = Date.now() + 900; set(a); }
  });
  height(); mark(); spy();
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', function () { height(); queue(); });
  /* 주소에 #섹션 이 붙어 오면, 늦게 채워지는 내용만큼 한 번 더 맞춘다 */
  addEventListener('load', function () {
    mark();
    var t = location.hash && document.getElementById(location.hash.slice(1));
    if (t) setTimeout(function () { t.scrollIntoView(); spy(); }, 700); else spy();
  });
})();
