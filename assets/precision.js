/* 정밀 레이어: 섹션 번호 강조 + 제안서 3D 표지(순수 CSS 3D). 문구는 페이지 안의 글자에서만 가져온다. */
(function () {
  function kick() {
    [].forEach.call(document.querySelectorAll('.kicker b'), function (b) {
      if (/^\d{1,2}$/.test(b.textContent.trim())) b.classList.add('kn');
    });
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function book(art) {
    var hin = art.querySelector('.hero .hero-in'), h1 = art.querySelector('.hero h1');
    if (!hin || !h1 || hin.querySelector('.bk')) return;
    var n = ('0' + (art.getAttribute('data-type') || '')).slice(-2);
    var title = '';
    [].forEach.call(h1.childNodes, function (c) { title += c.nodeName === 'BR' ? '\n' : c.textContent; });
    var wrap = el('div', 'bk'); wrap.setAttribute('aria-hidden', 'true');
    var b3 = el('div', 'bk-3d'); wrap.appendChild(b3);
    var f = el('div', 'bk-f'); b3.appendChild(f);
    var top = el('div', 'bk-top'); top.appendChild(el('span', '', 'SP · Proposal')); top.appendChild(el('span', '', 'Type ' + n)); f.appendChild(top);
    f.appendChild(el('div', 'bk-no', n));
    f.appendChild(el('div', 'bk-t', title.trim()));
    var ul = el('ul', 'bk-c');
    [].slice.call(art.querySelectorAll('.jump a')).slice(0, 6).forEach(function (a, i) {
      var li = el('li'); li.appendChild(el('b', '', ('0' + (i + 1)).slice(-2))); li.appendChild(document.createTextNode(a.textContent.trim())); ul.appendChild(li);
    });
    f.appendChild(ul);
    f.appendChild(el('div', 'bk-by', '(주)강한사람들 × 그느드컴퍼니'));
    b3.appendChild(el('div', 'bk-k'));
    var s = el('div', 'bk-s'); s.appendChild(el('span', '', 'Proposal ' + n)); b3.appendChild(s);
    b3.appendChild(el('div', 'bk-p')); b3.appendChild(el('div', 'bk-tp'));
    hin.classList.add('has-bk'); hin.appendChild(wrap);
    if (matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference)').matches) {
      var hero = art.querySelector('.hero');
      hero.addEventListener('mousemove', function (e) {
        var r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        b3.classList.add('live'); b3.style.setProperty('--ry', (x * 16).toFixed(1) + 'deg'); b3.style.setProperty('--rx', (-y * 10).toFixed(1) + 'deg');
      });
      hero.addEventListener('mouseleave', function () { b3.classList.remove('live'); b3.style.setProperty('--ry', '0deg'); b3.style.setProperty('--rx', '0deg'); });
    }
  }
  function init() { kick(); [].forEach.call(document.querySelectorAll('article.type'), book); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  addEventListener('load', kick);
})();

/* 모바일: 가로로 밀리는 줄(탭·칩 등)의 오른쪽 끝을 흐리게 — 더 밀 수 있을 때만 */
(function () {
  var SEL = '.tabs,.chips,.filter-row,.catbar-in,.chx-groups,.hero-chips,.flow,.fx-swipe,.rg-list,.rg-shots,.preset-list,.mtabs,.modal-tabs,.mobtoc-in,.chapbar-in,.jump,#catTabs';
  var mq = matchMedia('(max-width:768px)');
  function upd() {
    [].forEach.call(document.querySelectorAll(SEL), function (e) {
      var on = mq.matches && e.offsetParent && /auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 4 && e.scrollLeft + e.clientWidth < e.scrollWidth - 4;
      e.classList.toggle('fade-r', !!on);
    });
  }
  var t;
  function soon() { clearTimeout(t); t = setTimeout(upd, 80); }
  document.addEventListener('scroll', soon, true);
  addEventListener('resize', soon);
  document.addEventListener('click', function () { setTimeout(upd, 200); });
  addEventListener('load', function () { upd(); setTimeout(upd, 1200); setTimeout(upd, 3000); });
})();
