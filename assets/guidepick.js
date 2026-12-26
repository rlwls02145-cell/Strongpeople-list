/* 리스트 페이지(index·press) ↔ guide.html 양방향 선택 연동.
   - 행마다 체크박스(GP.chk), 하단 선택 바(#selBar), [가이드 작성] 클릭 시 sp_guide_*_v1 저장 후 guide.html 이동
   - guide.html 에서 ?from=guide 로 돌아오면 저장된 선택을 그대로 복원
   - 저장 형식: {t:epoch ms, list:[{k,n,b,p,t}]}  (cafe.html 의 sp_guide_cafes_v1 과 같은 틀: t·list) */
(function () {
  var CSS = '' +
    '.gp-wrap{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;flex:none;cursor:pointer;margin:-4px 2px -4px -6px}' +
    '.gp-chk{width:18px;height:18px;margin:0;accent-color:var(--accent,#1E4FD8);cursor:pointer}' +
    '.gp-chk:disabled{opacity:.35;cursor:not-allowed}' +
    '#selBar{position:fixed;left:0;right:0;bottom:0;z-index:75;background:var(--paper,var(--surface,#fff));border-top:1px solid var(--line,#ddd);box-shadow:0 -10px 30px -22px rgba(12,26,43,.5);padding:10px clamp(14px,3.4vw,24px) calc(10px + env(safe-area-inset-bottom))}' +
    '#selBar[hidden]{display:none}' +
    '#selBar .gp-in{max-width:1240px;margin:0 auto;display:flex;align-items:center;gap:12px;flex-wrap:wrap}' +
    '#selBar .gp-sum{min-width:0;flex:1 1 220px}' +
    '#selBar .gp-top{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--ink,#111)}' +
    '#selBar .gp-top b{font-weight:800}' +
    '#selBar .gp-names{margin-top:2px;font-size:12px;line-height:1.4;color:var(--ink-2,#555);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    '#selBar .gp-clear{border:1px solid var(--line,#ddd);background:transparent;color:var(--ink-2,#555);border-radius:8px;min-height:36px;padding:0 12px;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer}' +
    '#selBar .gp-go{border:0;background:var(--accent,#1E4FD8);color:#fff;border-radius:10px;min-height:44px;padding:0 18px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;flex:0 0 auto}' +
    '@media (max-width:640px){#selBar .gp-go{flex:1 1 100%}}' +
    '#selBar .gp-tot{font-size:13px;color:var(--ink-2,#555);white-space:nowrap}#selBar .gp-tot b{color:var(--ink,#111);font-weight:800}' +
    '';

  var BCSS = '#gpBanner{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:10px 0;padding:10px 14px;border:1px solid var(--accent,#1E4FD8);background:var(--paper-2,#F6F8F8);border-radius:10px;font-size:13.5px;color:var(--ink,#111)}' +
    '#gpBanner b{font-weight:800}' +
    '#gpBanner a{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border-radius:8px;background:var(--accent,#1E4FD8);color:#fff;font-weight:800;font-size:13.5px;text-decoration:none}';
  function readRaw(key) {
    var raw = null;
    try { raw = sessionStorage.getItem(key); } catch (e) {}
    if (!raw) { try { raw = localStorage.getItem(key); } catch (e) {} }
    if (!raw) return null;
    try {
      var o = JSON.parse(raw);
      if (o && Array.isArray(o.list) && (Date.now() - (o.t || 0)) < 7 * 864e5) return o.list;
    } catch (e) {}
    return null;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  var cfg, sel = new Map(), bar, other;

  function save() {
    var payload = JSON.stringify({ t: Date.now(), list: Array.from(sel.values()) });
    try { sessionStorage.setItem(cfg.key, payload); } catch (e) {}
    try { localStorage.setItem(cfg.key, payload); } catch (e) {}
  }
  function toast(m) {
    var t = document.getElementById('gpToast');
    if (!t) { t = document.createElement('div'); t.id = 'gpToast'; t.setAttribute('role', 'status'); t.style.cssText = 'position:fixed;left:50%;bottom:150px;transform:translateX(-50%);z-index:90;background:#111;color:#fff;padding:10px 16px;border-radius:10px;font-size:13px;font-weight:700;max-width:88vw;text-align:center'; document.body.appendChild(t); }
    t.textContent = m; t.style.display = 'block';
    clearTimeout(toast.t); toast.t = setTimeout(function () { t.style.display = 'none'; }, 2600);
  }
  /* 페이지 자체 견적 바(other)가 화면에 떠 있으면 #selBar 는 숨겨 2줄 겹침을 막는다 */
  function place() {
    if (!bar) return;
    var st = other && getComputedStyle(other);
    bar.hidden = sel.size === 0 || !!(st && st.display !== 'none' && st.position === 'fixed');
    document.body.style.paddingBottom = bar.hidden ? '' : (bar.offsetHeight + 16) + 'px';
  }
  function paint() {
    var n = sel.size;
    document.getElementById('gpN').textContent = n;
    var names = Array.from(sel.values()).map(function (x) { return x.n; });
    document.getElementById('gpNames').textContent = names.length > 3 ? names.slice(0, 3).join(' · ') + ' 외 ' + (names.length - 3) + '곳' : names.join(' · ');
    var tot = document.getElementById('gpTot');
    if (tot) {
      var sum = 0; sel.forEach(function (x) { sum += Number(x.p) || 0; });
      tot.innerHTML = n && sum ? '예상 합계 <b>' + sum.toLocaleString('ko-KR') + '원</b>' : '';
    }
    bannerUpdate();
    Array.prototype.forEach.call(document.querySelectorAll('input.gp-chk'), function (c) { c.checked = sel.has(c.getAttribute('data-gp')); });
    place();
  }

  var FROM_GUIDE = new URLSearchParams(location.search).get('from') === 'guide';
  var ban = null, banCfg = null;
  /* 상단 복귀 배너: ?from=guide 로 들어오면 하단 선택 바가 숨겨져도 가이드로 돌아갈 수 있다 */
  function banner(o) {
    if (!FROM_GUIDE || ban) return;
    banCfg = o;
    var q = new URLSearchParams(location.search);
    var cl = q.get('client') === '1' ? '&client=1' : '';
    var prod = o.product + (o.backSuffix ? o.backSuffix() : '');
    ban = document.createElement('div'); ban.id = 'gpBanner'; ban.setAttribute('role', 'status');
    ban.innerHTML = '<span>작성 중인 가이드와 연결됨 · 현재 <b id="gpBanN">0</b>곳 선택</span>' +
      '<a href="./guide?product=' + encodeURIComponent(prod) + cl + '&from=' + encodeURIComponent(o.from) + '" id="gpBack">← 가이드로 돌아가기</a>';
    var a = document.querySelector(o.anchor);
    if (a && o.where === 'after') a.insertAdjacentElement('afterend', ban);
    else if (a) a.parentNode.insertBefore(ban, a);
    else document.body.insertBefore(ban, document.body.firstChild);
    var st = document.createElement('style'); st.textContent = BCSS; document.head.appendChild(st);
    document.getElementById('gpBack').addEventListener('click', function () { if (o.save) o.save(); });
    bannerUpdate();
  }
  function bannerUpdate() {
    var el = document.getElementById('gpBanN');
    if (el && banCfg) el.textContent = banCfg.getN();
  }

  var GP = {
    banner: banner, bannerUpdate: bannerUpdate, fromGuide: FROM_GUIDE,
    init: function (c) {
      cfg = c;
      var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
      bar = document.createElement('div'); bar.id = 'selBar'; bar.hidden = true;
      bar.innerHTML = '<div class="gp-in"><div class="gp-sum"><div class="gp-top"><b>선택한 ' + esc(cfg.noun) + ' <span id="gpN">0</span>곳</b>' + (cfg.showTotal ? '<span class="gp-tot" id="gpTot"></span>' : '') +
        '<button type="button" class="gp-clear" id="selClear">선택 비우기</button></div><div class="gp-names" id="gpNames"></div></div>' +
        '<button type="button" class="gp-go spdock-go" id="selGuide">선택한 ' + esc(cfg.noun) + '로 가이드 작성</button></div>';
      document.body.appendChild(bar);
      other = cfg.other ? document.querySelector(cfg.other) : null;
      if (other && window.MutationObserver) {
        var mo = new MutationObserver(place);
        mo.observe(other, { attributes: true, attributeFilter: ['class', 'style'] });
        mo.observe(document.body, { attributes: true, attributeFilter: ['class'] });
      }
      window.addEventListener('resize', place);

      document.addEventListener('change', function (e) {
        var c = e.target; if (!c.classList || !c.classList.contains('gp-chk')) return;
        var k = c.getAttribute('data-gp');
        if (c.checked) { var it = cfg.item(k); if (!it) { c.checked = false; return; } it.k = k; sel.set(k, it); }
        else sel.delete(k);
        paint();
        if (FROM_GUIDE) save();
      });
      document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('.gp-wrap')) e.stopPropagation(); }, true);
      document.getElementById('selClear').onclick = function () { sel.clear(); paint(); if (FROM_GUIDE) save(); };
      document.getElementById('selGuide').onclick = function () {
        if (!sel.size) { toast('가이드에 넣을 ' + cfg.noun + '을 먼저 체크하면 됩니다'); return; }
        save();
        var cl = new URLSearchParams(location.search).get('client') === '1' ? '&client=1' : '';
        location.href = './guide?product=' + cfg.product + cl + (/[?&]source=inbound(&|$)/.test(location.search) ? '&source=inbound' : '') + '&from=' + cfg.from;
      };
      banner({ product: cfg.product, from: cfg.from, anchor: cfg.bannerAnchor, where: cfg.bannerWhere, getN: function () { return sel.size; }, save: save });
      /* guide.html 에서 돌아온 경우: 저장된 선택을 그대로 복원 (guide 에서 × 로 지운 것은 이미 저장소에서 빠져 있다) */
      if (FROM_GUIDE) {
        var list = readRaw(cfg.key) || [];
        list.forEach(function (x) { if (x && x.n) { var k = (cfg.resolve ? cfg.resolve(x) : null) || x.k || x.n; x.k = k; sel.set(k, x); } });
      }
      paint();
    },
    /* 행에 넣는 체크박스 마크업. 선택 불가(발행 중단 등)이면 빈 문자열 */
    chk: function (key, label) {
      if (!cfg) return '';
      return '<label class="gp-wrap" title="가이드에 넣기"><input type="checkbox" class="gp-chk" data-gp="' + esc(key) + '" aria-label="' + esc(label || '가이드에 넣을 ' + cfg.noun + ' 선택') + '"' + (sel.has(key) ? ' checked' : '') + '></label>';
    },
    refresh: function () { if (bar) paint(); }
  };
  window.GP = GP;
})();
