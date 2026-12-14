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
  var SEL = '.tiermx,.tabs,.chips,.filter-row,.catbar-in,.chx-groups,.hero-chips,.flow,.fx-swipe,.rg-list,.rg-shots,.preset-list,.mtabs,.modal-tabs,.mobtoc-in,.chapbar-in,.jump,#catTabs';
  var mq = matchMedia('(max-width:768px)');
  function upd() {
    [].forEach.call(document.querySelectorAll(SEL), function (e) {
      var on = mq.matches && e.offsetParent && /auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 4 && e.scrollLeft + e.clientWidth < e.scrollWidth - 4;
      e.classList.toggle('fade-r', !!on);
      var hn = e.nextElementSibling;
      if (hn && hn.classList.contains('tmx-hint')) hn.hidden = !(mq.matches && e.scrollWidth > e.clientWidth + 4);
    });
  }
  var t;
  function soon() { clearTimeout(t); t = setTimeout(upd, 80); }
  document.addEventListener('scroll', soon, true);
  addEventListener('resize', soon);
  document.addEventListener('click', function () { setTimeout(upd, 200); });
  addEventListener('load', function () { upd(); setTimeout(upd, 1200); setTimeout(upd, 3000); });
})();

/* 제안서 패키지: 기존 구성 문구를 읽어 티어 매트릭스로 다시 배치한다(문구는 새로 쓰지 않는다). 원본 줄은 숨김 처리만 한다. */
(function () {
  function txt(e) { return (e && e.textContent || '').replace(/\s+/g, ' ').trim(); }
  var ALIAS = {'커뮤니티': '커뮤니티핫딜', '당근': '당근동네생활'};
  function key(l) { var k = l.replace(/\s/g, '').replace('배포', '').replace(/^네이버/, '').replace(/^카페/, ''); return ALIAS[k] || k; }
  function parse(c) {
    var out = [];
    c.split(' · ').forEach(function (p) {
      p = p.trim(); if (!p) return;
      var m = p.match(/^(.*?)\s*(\d[\d,]*)\s*건$/);
      out.push(m ? {l: m[1].trim(), v: m[2] + '건'} : {l: p, v: '●'});
    });
    return out;
  }
  function build(sec) {
    var ladder = sec.querySelector('.ladder'); if (!ladder || sec.querySelector('.tiermx')) return;
    var cols = [];
    [].forEach.call(ladder.querySelectorAll('.row'), function (r) {
      var p = r.querySelector('.p'), c = r.querySelector('.c'); if (!p || !c) return;
      var span = c.querySelector('span'), list = '';
      [].forEach.call(c.childNodes, function (n) { if (n.nodeType === 3) list += n.nodeValue; });
      cols.push({n: txt(p.querySelector('b')), u: txt(p.querySelector('em')), d: txt(p.querySelector('i')), list: list.trim(), list0: txt(span), rec: false});
    });
    var reco = sec.querySelector('.reco');
    if (reco) {
      var rp = reco.querySelector('.reco-p'), rb = rp && rp.querySelector('b'), rs = rp && rp.querySelector('span');
      var parts = txt(rs).split(' · ');
      var m = txt(rb).match(/^(\d[\d,]*)\s*(.*)$/);
      cols.push({n: m ? m[1] : txt(rb), u: m ? m[2] : '', d: parts[1] || '', list: txt(reco.querySelector('.reco-d')), list0: parts[0] || '', rec: true, tag: txt(reco.querySelector('.reco-k'))});
    }
    if (cols.length < 2) return;
    cols.sort(function (a, b) { return parseInt(a.n.replace(/,/g, ''), 10) - parseInt(b.n.replace(/,/g, ''), 10); });
    var rows = [], idx = {};
    cols.forEach(function (c) {
      c.items = {};
      parse(c.list).forEach(function (it) {
        var k = key(it.l);
        if (!(k in idx)) { idx[k] = rows.length; rows.push({k: k, l: it.l}); }
        else if (it.l.length > rows[idx[k]].l.length) rows[idx[k]].l = it.l;
        c.items[k] = it.v;
      });
    });
    var ORDER = ['바이럴', '블로그', '핫딜', '스레드·당근'];
    rows.sort(function (a, b) {
      var x = ORDER.indexOf(a.k), y = ORDER.indexOf(b.k);
      return (x < 0 ? 99 : x) - (y < 0 ? 99 : y);
    });
    var h = '<div class="tiermx" role="region" aria-label="패키지 구성 비교" tabindex="0"><table><thead><tr><th scope="col"></th>';
    cols.forEach(function (c) {
      h += '<th scope="col" class="' + (c.rec ? 'tmx-rec' : '') + '">' + (c.rec ? '<span class="tmx-r"></span>' : '') + '<span class="tmx-p">' + esc(c.n) + '<small>' + esc(c.u) + '</small></span>' + (c.d ? '<span class="tmx-d">' + esc(c.d) + '</span>' : '') + '</th>';
    });
    h += '</tr></thead><tbody>';
    rows.forEach(function (r) {
      h += '<tr><td>' + esc(r.l) + '</td>';
      cols.forEach(function (c) {
        var v = c.items[r.k];
        h += '<td class="tmx-v' + (v ? '' : ' tmx-no') + (c.rec ? ' tmx-rec' : '') + '">' + (v ? esc(v) : '—') + '</td>';
      });
      h += '</tr>';
    });
    h += '</tbody><tfoot><tr><td></td>';
    cols.forEach(function (c) { h += '<td class="' + (c.rec ? 'tmx-rec' : '') + '">' + esc(c.list0) + '</td>'; });
    h += '</tr></tfoot></table></div>';
    ladder.insertAdjacentHTML('beforebegin', h + '<p class="tmx-hint" hidden>← 좌우로 밀어 비교 →</p>');
    var recTag = cols.filter(function (c) { return c.rec; })[0];
    if (recTag) { var t = sec.querySelector('.tiermx .tmx-r'); if (t) t.textContent = recTag.tag; }
    sec.classList.add('tiermx-on');
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function init() { [].forEach.call(document.querySelectorAll('article.type .sec'), build); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

/* 파워페이지 8개: 행마다 '대표 게시물 4건' 펼침 (링크는 지정된 게시물 그대로) */
(function () {
  var D = {
    'daily.all_': [['p/DgCU9OZmC16/', '좋아요 1.4천'], ['p/DgeHSTwgQQa/', '좋아요 790'], ['reel/DgMoIRoinXh/', '조회 1.6만'], ['reel/Dgy7dCrj0Lr/', '좋아요 529']],
    'menwgirl': [['p/DfT3tEaj16i/', '좋아요 1.7천'], ['p/Des0UU-gQLX/', '좋아요 1.5천'], ['reel/DcSpRFqjlJ8/', '좋아요 1.5천'], ['reel/DaxHrydgSdY/', '조회 34.7만']],
    'travel_behappyhere': [['reel/DAvHUUgyztI/', '조회 1007만'], ['reel/DAQXxdEybHB/', '조회 436만'], ['p/Df6mfWWiaBM/', ''], ['p/DfWH5D0j4-f/', '']],
    'issue__point': [['p/DfbmEuWgMbq/', ''], ['p/DgJg5-woHlX/', ''], ['reel/DaWuhtCDB3q/', ''], ['reel/DgwrS1IEdJ0/', '']],
    '5neul.bab': [['p/DfbfNmpAZoH/', ''], ['p/Dg7MFm0kQll/', ''], ['reel/Dgy7fDkj-OJ/', ''], ['reel/DgwrOedjOt4/', '']],
    'rest_behappyhere': [['p/DfWqOumFFwK/', ''], ['p/DfO1CWtFCqy/', ''], ['p/Dg64IiaFPpE/', ''], ['p/Dg1Sg6ClN0M/', '']],
    'kkotbun_beauty': [['p/DgMFtvcP8o_/', ''], ['reel/Dfq8DtHDwQ1/', ''], ['p/DcNLBZhDdoE/', ''], ['p/Dg1SceCtZpA/', '']],
    'meogeulkka': [['p/Df3fZAYGkPq/', ''], ['p/DghZPUeD2JN/', ''], ['reel/Dgy7gPGhGmh/', ''], ['reel/DgpKmU9pmTs/', '']]
  };
  function init() {
    [].forEach.call(document.querySelectorAll('.pp8-card'), function (card) {
      var a = card.querySelector('.pp8-h a'); if (!a || card.querySelector('.pp8-posts')) return;
      var m = a.getAttribute('href').match(/instagram\.com\/([^\/?]+)/); var list = m && D[m[1].toLowerCase()]; if (!list) return;
      var d = document.createElement('details'); d.className = 'pp8-posts';
      var s = document.createElement('summary'); s.textContent = '대표 게시물 4건'; d.appendChild(s);
      var box = document.createElement('div'); box.className = 'pp8-pl';
      list.forEach(function (x, i) {
        var l = document.createElement('a'); l.href = 'https://www.instagram.com/' + x[0]; l.target = '_blank'; l.rel = 'noopener';
        l.textContent = (x[0].indexOf('reel/') === 0 ? '릴스 ' : '게시물 ') + (i + 1);
        if (x[1]) { var sp = document.createElement('span'); sp.textContent = x[1]; l.appendChild(sp); }
        box.appendChild(l);
      });
      d.appendChild(box); card.appendChild(d);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
