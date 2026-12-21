/* 파워 스레드(팔로워 1만+) 6개 계정 클릭 리스트 — [data-power-threads] 자리에 그리고, window.PowerThreads.html()로도 쓴다 */
(function () {
  var A = [
    ['여행, 여기서 행복할 것', '4.7만', 'travel_behappyhere', '33.2만'],
    ['일상기록', '2.7만', 'rest_behappyhere', '16.7만'],
    ['오늘밥뭐먹을래', '1.6만', '5neul.bab', '18.9만'],
    ['이슈포인트', '1.5만', 'issue__point', '25.3만'],
    ['일상의 모든것', '1.5만', 'daily.all_', '64.6만'],
    ['남녀생활백서', '1만', 'menwgirl', '39.4만']
  ];
  var CSS = '.pwt{margin:24px 0;padding:24px;line-height:1.7;border:1px solid var(--line,#ddd);border-radius:14px;background:var(--paper-2,#f5f5f5)}'
    + '.pwt-h{margin:0 0 6px;font-size:19px;font-weight:900;letter-spacing:-.02em;color:var(--ink,#111)}'
    + '.pwt-s{margin:0 0 18px;font-size:12px;line-height:1.55;color:var(--ink-3,#777)}'
    + '.pwt-l{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}'
    + '.pwt-l li{display:flex;flex-direction:column;gap:10px;padding:18px 20px;border-radius:10px;background:var(--paper,#fff);border:1px solid var(--line,#ddd);min-width:0}'
    + '.pwt-n{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:13.5px;font-weight:800;color:var(--ink,#111)}'
    + '.pwt-n i{font-style:normal;font-size:10px;font-weight:800;color:#fff;background:var(--accent,#1E6C78);border-radius:5px;padding:2px 6px}'
    + '.snsic{display:inline-flex;flex:none;gap:4px}'
    + '.snsic a{display:inline-flex;align-items:center;justify-content:center;gap:2px;min-width:38px;min-height:32px;border:1px solid var(--line,#ccc);border-radius:8px;background:var(--paper,#fff);color:var(--accent-ink,#155059);font-size:11px;font-weight:800;text-decoration:none}'
    + '.snsic a:hover{border-color:#8FCBD2}'
    + '.pwt-c{display:flex;flex-wrap:wrap;gap:8px}.pwt-c a{display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:0 12px;border-radius:8px;font-size:13px;text-decoration:none;font-variant-numeric:tabular-nums}.pwt-c a.th{background:#111;border:1px solid #111;color:#fff}.pwt-c a.ig{background:#fff;border:1px solid #D6297B;color:#A01D5C}'
    + '.pwt-f{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.pwt-f select,.pwt-f input{min-height:40px;padding:6px 10px;border:1px solid var(--line,#ccc);border-radius:8px;background:var(--paper,#fff);color:var(--ink,#111);font:inherit;font-size:13px;max-width:100%}.pwt-f select{flex:1 1 260px;min-width:0}.pwt-f label{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:700}.pwt-f input{width:90px}'
    + '.pwt-o{margin:6px 0 0;display:flex;flex-direction:column;gap:2px;font-size:13px;line-height:1.5;color:var(--ink-2,#444)}.pwt-o b{font-size:14px;color:var(--accent-ink,#155059)}'
    + '@media (max-width:640px){.pwt{padding:16px}.pwt-l{grid-template-columns:1fr;gap:14px}.pwt-l li{padding:14px}}';
  var IG = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.2" cy="6.8" r="1.3" fill="currentColor" stroke="none"/></svg>';
  var IG_C = IG.replace('stroke="currentColor"', 'stroke="url(#pwt-ig)"').replace('fill="currentColor"', 'fill="#D6297B"').replace('aria-hidden="true">', 'aria-hidden="true"><defs><linearGradient id="pwt-ig" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FA7E1E"/><stop offset=".5" stop-color="#D6297B"/><stop offset="1" stop-color="#962FBF"/></linearGradient></defs>');
  var TH = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3.8"/><path d="M15.8 8.4v5.4a2.6 2.6 0 0 0 5.2 0V12a9 9 0 1 0-4 7.5"/></svg>';
  /* 파워 스레드 목록: 채널별 아이콘 + 팔로워 수 */
  function chips(a) {
    var one = function (cls, href, label, svg, n) { return '<a class="' + cls + '" href="' + href + '" target="_blank" rel="noopener" aria-label="' + a[0] + ' ' + label + ' 팔로워 ' + n + ' 새 창" title="' + label + '">' + svg + '<b>' + n + '</b><span aria-hidden="true">↗</span></a>'; };
    return '<span class="pwt-c">' + one('th', 'https://www.threads.com/@' + a[2], '스레드', TH, a[1]) + one('ig', 'https://www.instagram.com/' + a[2] + '/', '인스타그램', IG_C, a[3]) + '</span>';
  }
  /* 계정명 옆 아이콘 링크(pp8 카드 공용) */
  function icons(handle, name, threads) {
    ensureCss();
    var a = function (href, label, svg) { return '<a href="' + href + '" target="_blank" rel="noopener" aria-label="' + name + ' ' + label + ' 새 창" title="' + label + '">' + svg + '<span aria-hidden="true">↗</span></a>'; };
    return '<span class="snsic">' + (threads ? a('https://www.threads.com/@' + handle, '스레드', TH) : '') + a('https://www.instagram.com/' + handle + '/', '인스타그램', IG) + '</span>';
  }
  function ensureCss() {
    if (document.getElementById('pwt-css')) return;
    var st = document.createElement('style'); st.id = 'pwt-css'; st.textContent = CSS;
    (document.head || document.documentElement).appendChild(st);
  }
  function html() {
    ensureCss();
    return '<div class="pwt"><p class="pwt-h">파워 스레드 계정 6곳 · 팔로워 1만+ · 눌러서 직접 확인</p>'
      + '<p class="pwt-s">3단계 파워 스레드 150,000원 · 일반 스레드 1건 무료. 같은 지면의 인스타 계정도 바로 열어볼 수 있습니다. 도달수·조회수는 보장하지 않습니다.</p>'
      + '<ul class="pwt-l">' + A.map(function (a, i) {
        return '<li><span class="pwt-n"><i>' + (i + 1) + '</i>' + a[0] + '</span>' + chips(a) + '</li>';
      }).join('') + '</ul></div>';
  }
  window.PowerThreads = { html: html, list: A, icons: icons };
  var fill = function () {
    var n = document.querySelectorAll('[data-power-threads]');
    for (var i = 0; i < n.length; i++) if (!n[i].firstChild) n[i].innerHTML = n[i].hasAttribute('data-calc') ? calcHtml() : html();
  };

  /* ── 스레드 견적 계산기: 기본 N건 + 무료 1+1 N건 = 총 2N건 ── */
  var T = [
    ['t1a', '1단계 · 일반 단순 배포 (원고 직접 제공)', 20000, 0, 1],
    ['t1b', '1단계 · 일반 단순 배포 (원고 작성 포함)', 23000, 0, 1],
    ['t2', '2단계 · 팔로워 2,000명 이상', 80000, 0, 0],
    ['t3', '3단계 · 파워 스레드 (팔로워 1만+) — 일반 1건 무료', 150000, 1, 0],
    ['ag', '대행사 전용 스레드 — 1+1 (최소 10건)', 18000, 1, 0, 10]
  ];
  function nf(n) { return Number(n || 0).toLocaleString('ko-KR'); }
  function calc(id, qty) {
    var t = null, i; for (i = 0; i < T.length; i++) if (T[i][0] === id) t = T[i];
    var n = Math.max(0, Math.min(9999, Math.floor(Number(qty)) || 0));
    if (!t || !n) return { ok: false, msg: '건수를 입력하면 총 발행 건수가 표시됩니다.' };
    if (t[5] && n < t[5]) return { ok: false, msg: '최소 ' + t[5] + '건부터 진행합니다.' };
    var rate = t[4] ? (n >= 100 ? 20 : n >= 50 ? 15 : n >= 30 ? 10 : 0) : 0;
    var total = Math.round(n * t[2] * (100 - rate) / 100);
    var free = t[3] ? n : 0, all = n + free;
    var txt = free
      ? '기본 ' + nf(n) + '건 + 무료 1+1 ' + nf(free) + '건 = 총 ' + nf(all) + '건'
      : '기본 ' + nf(n) + '건 = 총 ' + nf(all) + '건';
    return { ok: true, txt: txt, total: total, rate: rate, free: free };
  }
  function calcHtml() {
    ensureCss();
    return '<div class="pwt pwt-calc" data-pwt-calc><p class="pwt-h">스레드 견적 계산기 · 총 발행 건수</p>'
      + '<div class="pwt-f"><select aria-label="스레드 단계">' + T.map(function (t) { return '<option value="' + t[0] + '">' + t[1] + ' · ' + nf(t[2]) + '원</option>'; }).join('') + '</select>'
      + '<label>건수 <input type="number" inputmode="numeric" min="1" max="9999" value="10" aria-label="건수"></label></div>'
      + '<p class="pwt-o" aria-live="polite">' + outHtml(calc('t1a', 10)) + '</p></div>';
  }
  function outHtml(r) {
    return r.ok
      ? '<b>' + r.txt + '</b><span>합계 ' + nf(r.total) + '원 (VAT 별도)' + (r.rate ? ' · 다량 할인 ' + r.rate + '% 반영' : '') + '</span>'
      : '<span>' + r.msg + '</span>';
  }
  function paint(box) {
    var sel = box.querySelector('select'), inp = box.querySelector('input'), o = box.querySelector('.pwt-o');
    var r = calc(sel.value, inp.value);
    o.innerHTML = outHtml(r);
  }
  document.addEventListener('input', function (e) { var b = e.target.closest && e.target.closest('[data-pwt-calc]'); if (b) paint(b); });
  document.addEventListener('change', function (e) { var b = e.target.closest && e.target.closest('[data-pwt-calc]'); if (b) paint(b); });
  function paintAll() { var n = document.querySelectorAll('[data-pwt-calc]'); for (var i = 0; i < n.length; i++) paint(n[i]); }
  window.PowerThreads.calcHtml = calcHtml; window.PowerThreads.calc = calc; window.PowerThreads.paintAll = paintAll;
  var _fill = fill; fill = function () { _fill(); paintAll(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { fill(); }); else fill();
})();
