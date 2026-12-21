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
    var n = ('0' + (art.getAttribute('data-cover') || art.getAttribute('data-type') || '')).slice(-2);
    var title = '';
    [].forEach.call(h1.childNodes, function (c) { title += c.nodeName === 'BR' ? ' \n' : c.textContent; });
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
  var SEL = '.tiermx,.tblwrap,.tabs,.chips,.filter-row,.catbar-in,.chx-groups,.hero-chips,.flow,.fx-swipe,.rg-list,.rg-shots,.preset-list,.mtabs,.modal-tabs,.mobtoc-in,.chapbar-in,.jump,#catTabs';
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
      out.push(m ? {l: m[1].trim(), v: m[2] + '건'} : {l: p, v: /협의/.test(p) ? '협의' : '●'});
    });
    return out;
  }
  function goBtn(c) {
    return '<a class="pk-go" href="https://pf.kakao.com/_dMQyG" target="_blank" rel="noopener" data-plan="' + esc(c.n + '만 원 구성|' + (c.list || '')) + '">이 구성 그대로 상담</a>';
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
    h += '</tr><tr class="tmx-go"><td></td>';
    cols.forEach(function (c) { h += '<td class="' + (c.rec ? 'tmx-rec' : '') + '">' + goBtn(c) + '</td>'; });
    h += '</tr></tfoot></table></div>';
    ladder.insertAdjacentHTML('beforebegin', h + '<div class="tmx-tabs" role="tablist" aria-label="패키지 금액 선택">' + cols.map(function (c, i) {
      return '<button type="button" role="tab" class="tmx-tab' + (c.rec ? ' rec' : '') + '" data-i="' + i + '" aria-selected="false">' + esc(c.n) + '만' + (c.rec ? '<em>추천</em>' : '') + '</button>';
    }).join('') + '</div><div class="tmx-pane" role="tabpanel" aria-live="polite"></div>');
    var tb = sec.querySelector('.tmx-tabs'), pane = sec.querySelector('.tmx-pane');
    function paneHTML(c) {
      var p = '<div class="tmx-ph"><b>' + esc(c.n) + '<small>' + esc(c.u) + '</small></b>' + (c.d ? '<span>' + esc(c.d) + '</span>' : '') + '</div><ul>';
      rows.forEach(function (r) { var v = c.items[r.k]; p += '<li' + (v ? '' : ' class="no"') + '><span>' + esc(r.l) + '</span><b>' + (v ? esc(v) : '—') + '</b></li>'; });
      return p + '</ul>' + (c.list0 ? '<p class="tmx-pf">' + esc(c.list0) + '</p>' : '') + goBtn(c);
    }
    function pick(i) {
      [].forEach.call(tb.children, function (b, j) { b.setAttribute('aria-selected', String(j === i)); });
      pane.innerHTML = paneHTML(cols[i]);
    }
    tb.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) pick(+b.getAttribute('data-i')); });
    var ri = 0; cols.forEach(function (c, i) { if (c.rec) ri = i; }); pick(ri);
    var recTag = cols.filter(function (c) { return c.rec; })[0];
    if (recTag) { var t = sec.querySelector('.tiermx .tmx-r'); if (t) t.textContent = recTag.tag; }
    sec.classList.add('tiermx-on');
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function init() { [].forEach.call(document.querySelectorAll('article.type .sec'), build); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

/* 대표 파워페이지: 행마다 '대표 게시물 4건' 펼침 (링크는 지정된 게시물 그대로) */
(function () {
  var D = {
    'daily.all_': [['p/DgCU9OZmC16/', '카드뉴스 · 좋아요 1.4천'], ['p/DgeHSTwgQQa/', '카드뉴스 · 좋아요 796'], ['reel/DgMoIRoinXh/', '릴스 · 조회 1.4천'], ['reel/Dgy7dCrj0Lr/', '릴스 · 조회 1.2천']],
    'menwgirl': [['p/DfT3tEaj16i/', '카드뉴스 · 좋아요 1.7천'], ['p/Des0UU-gQLX/', '카드뉴스 · 좋아요 1.5천 · 댓글 38'], ['p/DgzklAii9ZF/', '카드뉴스 · 좋아요 720'], ['reel/DcSpRFqjlJ8/', '릴스 · 조회 5.4만']],
    'travel_behappyhere': [['p/Df6mfWWiaBM/', '카드뉴스 · 좋아요 726'], ['p/DguUIlbgvlG/', '카드뉴스 · 좋아요 427'], ['reel/DAvHUUgyztI/', '릴스 · 조회 422만 · 댓글 1.2천'], ['reel/DAQXxdEybHB/', '릴스 · 조회 225만 · 댓글 980']],
    'issue__point': [['p/DfbmEuWgMbq/', '카드뉴스 · 좋아요 605'], ['p/DgzW6jmEsx4/', '카드뉴스 · 좋아요 461'], ['reel/DaWuhtCDB3q/', '릴스 · 조회 30.5만'], ['reel/DgwrS1IEdJ0/', '릴스 · 조회 2천']],
    '5neul.bab': [['p/Dg7MFm0kQll/', '카드뉴스 · 좋아요 259'], ['p/DfbfNmpAZoH/', '카드뉴스 · 좋아요 243'], ['reel/DgwrOedjOt4/', '릴스 · 조회 1.8천'], ['reel/Dgy7fDkj-OJ/', '릴스 · 조회 1.7천']],
    'rest_behappyhere': [['p/DfO1CWtFCqy/', '카드뉴스 · 좋아요 521'], ['p/DfWqOumFFwK/', '카드뉴스 · 좋아요 327'], ['p/Dg64IiaFPpE/', '카드뉴스 · 좋아요 256'], ['p/Dg1Sg6ClN0M/', '카드뉴스 · 좋아요 235']],
    'kkotbun_beauty': [['p/DcNLBZhDdoE/', '카드뉴스 · 좋아요 4.9천'], ['p/DgMFtvcP8o_/', '카드뉴스 · 좋아요 3.6천'], ['p/Dg1SceCtZpA/', '카드뉴스 · 좋아요 1천'], ['reel/Dfq8DtHDwQ1/', '릴스 · 조회 5.8만']],
    'meogeulkka': [['p/Df3fZAYGkPq/', '카드뉴스 · 좋아요 2.7천'], ['p/DghZPUeD2JN/', '카드뉴스 · 좋아요 404'], ['p/Dg7MGckmq0q/', '카드뉴스 · 좋아요 256'], ['reel/Dgy7gPGhGmh/', '릴스 · 조회 772']]
  };
  window.SP_IG_POSTS = D;
  function init() {
    [].forEach.call(document.querySelectorAll('.pp8-card'), function (card) {
      var a = card.querySelector('.pp8-h a'); if (!a || card.querySelector('.pp8-posts')) return;
      var m = a.getAttribute('href').match(/instagram\.com\/([^\/?]+)/); var list = m && D[m[1].toLowerCase()]; if (!list) return;
      var d = document.createElement('details'); d.className = 'pp8-posts';
      var s = document.createElement('summary'); s.textContent = '대표 게시물 4건'; d.appendChild(s);
      var box = document.createElement('div'); box.className = 'pp8-pl';
      list.forEach(function (x, i) {
        var l = document.createElement('a'); l.href = 'https://www.instagram.com/' + x[0]; l.target = '_blank'; l.rel = 'noopener';
        l.textContent = x[1] || ((x[0].indexOf('reel/') === 0 ? '릴스 ' : '게시물 ') + (i + 1));
        l.innerHTML = l.textContent.replace(/(조회 계정|조회|좋아요|저장|공유|댓글) ([0-9.,]+[만천]?)/, '<b class="pp8-num">$1 $2</b>');
        box.appendChild(l);
      });
      d.appendChild(box); card.appendChild(d);
      /* 토글 버튼은 카드 셋째 줄(성과·상세 옆)에 둔다 (펼침 목록은 아래 전체 폭) */
      var hd = card.querySelector('.pp8-l3');
      if (hd) {
        var bt = document.createElement('button'); bt.type = 'button'; bt.className = 'pp8-pt';
        bt.setAttribute('aria-expanded', 'false'); bt.innerHTML = '게시물 4건<i aria-hidden="true">▾</i>';
        bt.addEventListener('click', function () { d.open = !d.open; });
        d.addEventListener('toggle', function () { bt.setAttribute('aria-expanded', d.open ? 'true' : 'false'); });
        hd.insertBefore(bt, hd.querySelector('.pp8-btn')); d.classList.add('pp8-posts-x');
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

/* 표 가로 스크롤 안내(모바일) · 진행 구조 01번 토글 모바일 기본 펼침(사용자가 직접 연 상태는 존중) */
(function () {
  function hints() {
    [].forEach.call(document.querySelectorAll('.tblwrap'), function (w) {
      var n = w.nextElementSibling; if (n && n.classList.contains('tmx-hint')) return;
      var p = document.createElement('p'); p.className = 'tmx-hint'; p.hidden = true; p.textContent = '← 좌우로 밀어 보십시오';
      w.parentNode.insertBefore(p, w.nextSibling);
    });
  }
  function firstOpen() {
    if (!matchMedia('(max-width:899px)').matches) return;
    [].forEach.call(document.querySelectorAll('article.type [id$="-flow"]'), function (sec) {
      var d = sec.querySelector('details.tg'); if (d && d.getAttribute('data-user') !== '1') d.open = true;
    });
  }
  function init() { hints(); firstOpen(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
