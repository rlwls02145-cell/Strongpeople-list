/* 카페 수·언론 매체 수는 데이터 파일에서 읽어 화면 숫자를 맞춘다. */
(function () {
  var b = document.body, f = (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '');
  if (!/\bp-/.test(b.className)) b.classList.add('p-' + f);
  // 모바일 상단 메뉴가 가로 스크롤일 때 현재 페이지(.on)가 보이게 맞춘다
  var on = document.querySelector('.spnav a.on'), nv = on && on.parentNode;
  if (nv && nv.scrollWidth > nv.clientWidth) nv.scrollLeft = Math.max(0, on.offsetLeft - (nv.clientWidth - on.offsetWidth) / 2);
  var cafes, media, spots;
  function fix(s) {
    // 카페 수는 2026-12-20 대표 지시로 '3,000개+' 고정(데이터 건수로 덮어쓰지 않는다)
    if (media) s = s.replace(/\b1\d\d(?=개 (?:제휴 )?매체)/g, media);
    if (spots) s = s.replace(/\b2\d\d(?=개? ?지면)/g, spots);
    return s;
  }
  function walk(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())) {
      if (/SCRIPT|STYLE|TEXTAREA/.test(n.parentNode.nodeName)) continue;
      var t = fix(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t;
    }
  }
  function get(u) { return fetch(u, {cache: 'no-cache'}).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); }
  Promise.all([get('../cafe_data.json'), get('../press_data.json')]).then(function (d) {
    if (d[0] && d[0].cafes) cafes = d[0].cafes.length.toLocaleString('ko-KR');
    if (d[1] && d[1].rows) {
      var rows = d[1].rows.filter(function (r) { return !/\(중단\)\s*$/.test(r[1]); });
      media = String(new Set(rows.map(function (r) { return r[1]; })).size); spots = String(rows.length);
    }
    walk(b);
    new MutationObserver(function (m) {
      m.forEach(function (x) { x.addedNodes.forEach(function (n) {
        if (n.nodeType === 1) walk(n); else if (n.nodeType === 3) { var t = fix(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; }
      }); });
    }).observe(b, {childList: true, subtree: true});
  });
})();
