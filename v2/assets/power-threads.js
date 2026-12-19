/* 파워 스레드(팔로워 1만+) 6개 계정 클릭 리스트 — [data-power-threads] 자리에 그리고, window.PowerThreads.html()로도 쓴다 */
(function () {
  var A = [
    ['여행여기서행복할것', '4.7만', 'travel_behappyhere', '33.2만'],
    ['일상기록', '2.7만', 'rest_behappyhere', '16.7만'],
    ['오늘밥뭐먹을래', '1.6만', '5neul.bab', '18.9만'],
    ['이슈포인트', '1.5만', 'issue__point', '25.3만'],
    ['일상의모든것', '1.5만', 'daily.all_', '64.6만'],
    ['남녀생활백서', '1만', 'menwgirl', '39.4만']
  ];
  var CSS = '.pwt{margin:16px 0;padding:14px 16px;border:1px solid var(--line,#ddd);border-radius:14px;background:var(--paper-2,#f5f5f5)}'
    + '.pwt-h{margin:0 0 4px;font-size:14px;font-weight:800;letter-spacing:-.02em;color:var(--ink,#111)}'
    + '.pwt-s{margin:0 0 10px;font-size:12px;line-height:1.55;color:var(--ink-3,#777)}'
    + '.pwt-l{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}'
    + '.pwt-l li{display:flex;flex-direction:column;gap:6px;padding:10px 12px;border-radius:10px;background:var(--paper,#fff);border:1px solid var(--line,#ddd);min-width:0}'
    + '.pwt-n{display:flex;align-items:center;gap:6px;font-size:13.5px;font-weight:800;color:var(--ink,#111)}'
    + '.pwt-n i{font-style:normal;font-size:10px;font-weight:800;color:#fff;background:var(--accent,#1E6C78);border-radius:5px;padding:2px 6px}'
    + '.pwt-r{display:flex;flex-wrap:wrap;gap:6px}'
    + '.pwt-r a{display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:5px 10px;border-radius:8px;font-size:12px;font-weight:700;line-height:1.2;text-decoration:none;color:var(--accent-ink,#155059);background:var(--accent-soft,#E7F0F1);border:1px solid rgba(30,108,120,.28)}'
    + '.pwt-r a b{font-weight:800;color:var(--ink,#111)}'
    + '.pwt-r a.ig{color:var(--ink-2,#444);background:transparent;border-color:var(--line,#ccc)}'
    + '.pwt-f{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.pwt-f select,.pwt-f input{min-height:40px;padding:6px 10px;border:1px solid var(--line,#ccc);border-radius:8px;background:var(--paper,#fff);color:var(--ink,#111);font:inherit;font-size:13px;max-width:100%}.pwt-f select{flex:1 1 260px;min-width:0}.pwt-f label{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:700}.pwt-f input{width:90px}'
    + '.pwt-o{margin:6px 0 0;display:flex;flex-direction:column;gap:2px;font-size:13px;line-height:1.5;color:var(--ink-2,#444)}.pwt-o b{font-size:14px;color:var(--accent-ink,#155059)}'
    + '@media (max-width:640px){.pwt{padding:12px}.pwt-l{grid-template-columns:1fr}}';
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
        return '<li><span class="pwt-n"><i>' + (i + 1) + '</i>' + a[0] + '</span><span class="pwt-r">'
          + '<a href="https://www.threads.com/@' + a[2] + '" target="_blank" rel="noopener">스레드 <b>' + a[1] + '</b> · 스레드 보기 ↗</a>'
          + '<a class="ig" href="https://www.instagram.com/' + a[2] + '/" target="_blank" rel="noopener">인스타 <b>' + a[3] + '</b> · 인스타 보기 ↗</a>'
          + '</span></li>';
      }).join('') + '</ul></div>';
  }
  window.PowerThreads = { html: html, list: A };
  var fill = function () {
    var n = document.querySelectorAll('[data-power-threads]');
    for (var i = 0; i < n.length; i++) if (!n[i].firstChild) n[i].innerHTML = n[i].hasAttribute('data-calc') ? calcHtml() : html();
  };

  /* ── 스레드 견적 계산기: 기본 N건 + 무료 1+1 N건 = 총 2N건 (체감 건당 ○○원) ── */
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
    if (!t || !n) return { ok: false, msg: '건수를 입력하면 총 발행 건수와 체감 단가가 표시됩니다.' };
    if (t[5] && n < t[5]) return { ok: false, msg: '최소 ' + t[5] + '건부터 진행합니다.' };
    var rate = t[4] ? (n >= 100 ? 20 : n >= 50 ? 15 : n >= 30 ? 10 : 0) : 0;
    var total = Math.round(n * t[2] * (100 - rate) / 100);
    var free = t[3] ? n : 0, all = n + free, per = Math.round(total / all);
    var txt = free
      ? '기본 ' + nf(n) + '건 + 무료 1+1 ' + nf(free) + '건 = 총 ' + nf(all) + '건 (체감 건당 ' + nf(per) + '원)'
      : '기본 ' + nf(n) + '건 = 총 ' + nf(all) + '건 (건당 ' + nf(per) + '원)';
    return { ok: true, txt: txt, total: total, rate: rate, free: free };
  }
  function calcHtml() {
    ensureCss();
    return '<div class="pwt pwt-calc" data-pwt-calc><p class="pwt-h">스레드 견적 계산기 · 총 발행 건수 + 체감 단가</p>'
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
