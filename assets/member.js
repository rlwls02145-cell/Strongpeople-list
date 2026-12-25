/* 담당자별 분기(?client=1&m=코드)와 직원용 링크 복사 패널(?staff=1).
   - m 이 없으면 아무것도 바꾸지 않는다(대표번호 1800-9014 · 공식 카톡 채널 그대로).
   - m 이 있으면 카톡 채널 버튼을 숨기고 전화 버튼을 담당자 번호로 바꾼다. 같은 탭에서는 sessionStorage 로 유지하고,
     새 창으로 열리는 내부 링크에는 m= 을 붙여 넘긴다. */
(function () {
  var TEAM = {
    kimsimyeong: ['김시명', '010-5503-1918'],
    jangheeseon: ['장희선', '010-2758-0364'],
    shinyunsang: ['신윤상', '010-2796-0364'],
    kimjooyeop: ['김주엽', '010-2718-0364']
  };
  var KEY = 'sp.member';
  var q = new URLSearchParams(location.search);
  var staff = q.get('staff') === '1' && q.get('client') !== '1';
  var code = String(q.get('m') || '').toLowerCase();
  try {
    if (TEAM.hasOwnProperty(code)) sessionStorage.setItem(KEY, code);
    else if (staff) sessionStorage.removeItem(KEY);
    else code = sessionStorage.getItem(KEY) || '';
  } catch (e) {}
  if (staff) buildStaffPanel();
  if (staff || !TEAM.hasOwnProperty(code)) return;

  var name = TEAM[code][0], phone = TEAM[code][1], tel = 'tel:' + phone.replace(/-/g, '');
  document.documentElement.classList.add('sp-member');
  var css = document.createElement('style');
  css.textContent = 'html.sp-member a[href*="pf.kakao.com"],html.sp-member .spcards,html.sp-member figure.bc-j,html.sp-member figure.bc-p{display:none !important}';
  document.head.appendChild(css);

  function each(sel, fn) { [].forEach.call(document.querySelectorAll(sel), fn); }
  function swapStaffText() {
    /* 다른 담당자의 이름·번호가 글자로 남으면 고객이 누구에게 전화할지 헷갈린다 */
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), t;
    while ((t = w.nextNode())) {
      if (!/010-9284-9609|010-2878-4616|(장지선|박지현) 팀장/.test(t.nodeValue)) continue;
      t.nodeValue = t.nodeValue.replace(/010-9284-9609|010-2878-4616/g, phone).replace(/(장지선|박지현) 팀장/g, name + ' 담당');
    }
  }
  function apply() {
    swapStaffText();
    /* 상단 메뉴의 카톡 칸은 비우지 않고 담당자 전화로 바꾼다(전화 버튼이 없는 화면이 생기지 않게) */
    each('.spnav a[href*="pf.kakao.com"], .topbar a.kakao[href*="pf.kakao.com"]', function (a) {
      a.setAttribute('href', tel); a.removeAttribute('target'); a.textContent = '전화 상담';
    });
    each('a[href^="tel:"]', function (a) {
      if (a.getAttribute('href') !== tel) a.setAttribute('href', tel);
      if (/1800-9014|010-\d{4}-\d{4}/.test(a.textContent) && a.textContent.indexOf(phone) < 0) {
        var w = document.createTreeWalker(a, NodeFilter.SHOW_TEXT), t;
        while ((t = w.nextNode())) t.nodeValue = t.nodeValue.replace(/1800-9014|010-\d{4}-\d{4}/g, phone);
      }
      a.title = name + ' ' + phone;
    });
    each('a[href^="./"], a[href*=".html"]', function (a) {
      var raw = a.getAttribute('href') || '';
      if (!/^(\.\/[\w-]*|[\w-]+(\.html)?)([?#]|$)/.test(raw) || raw.indexOf('m=' + code) > -1) return;
      var hash = raw.indexOf('#') > -1 ? raw.slice(raw.indexOf('#')) : '';
      var base = raw.split('#')[0].replace(/([?&])m=[^&]*&?/, '$1').replace(/[?&]$/, '');
      a.setAttribute('href', base + (base.indexOf('?') > -1 ? '&' : '?') + 'm=' + code + hash);
    });
  }
  var queued = false;
  function queue() { if (!queued) { queued = true; setTimeout(function () { queued = false; apply(); }, 30); } }
  apply();
  new MutationObserver(queue).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
  document.addEventListener('DOMContentLoaded', apply);
  addEventListener('load', apply);
  document.addEventListener('click', apply, true);

  function buildStaffPanel() {
    var base = new URL('./', location.href).href;
    var box = document.createElement('section');
    box.id = 'spStaff';
    box.setAttribute('aria-label', '직원용 고객 링크 복사');
    var st = document.createElement('style');
    st.textContent = '#spStaff{background:#FFF7D6;color:#111;border-bottom:2px solid #E8B800;padding:12px 16px;font-size:13px;line-height:1.5;position:relative;z-index:200}'
      + '#spStaff b.h{display:block;margin-bottom:8px}'
      + '#spStaff .g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;max-width:1240px}'
      + '#spStaff .c{background:#fff;border:1px solid #E3D9A8;border-radius:10px;padding:8px}'
      + '#spStaff .c span{display:block;font-weight:700;margin-bottom:6px}'
      + '#spStaff button{display:block;width:100%;min-height:40px;margin-top:6px;border:1px solid #111;border-radius:8px;background:#111;color:#fff;font:inherit;font-weight:700;cursor:pointer}'
      + '#spStaff button+button{background:#fff;color:#111}'
      + '@media (max-width:760px){#spStaff .g{grid-template-columns:repeat(2,minmax(0,1fr))}}';
    document.head.appendChild(st);
    box.innerHTML = '<b class="h">직원용 · 내 이름의 버튼을 눌러 복사한 뒤 고객에게 보내십시오 (이 칸은 고객 링크에 보이지 않습니다)</b><div class="g">'
      + Object.keys(TEAM).map(function (k) {
        return '<div class="c"><span>' + TEAM[k][0] + ' · ' + TEAM[k][1] + '</span>'
          + '<button type="button" data-u="products?client=1&m=' + k + '">단가표 링크 복사</button>'
          + '<button type="button" data-u="guide?client=1&m=' + k + '">가이드 링크 복사</button></div>';
      }).join('') + '</div>';
    document.body.insertBefore(box, document.body.firstChild);
    box.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-u]');
      if (!b) return;
      var url = base + b.getAttribute('data-u'), old = b.textContent;
      function done() { b.textContent = '✅ 복사됨'; setTimeout(function () { b.textContent = old; }, 1600); }
      function fallback() {
        var t = document.createElement('textarea'); t.value = url; t.style.position = 'fixed'; t.style.opacity = '0';
        document.body.appendChild(t); t.select();
        try { if (document.execCommand('copy')) done(); else prompt('길게 눌러 복사하면 됩니다', url); } catch (x) { prompt('길게 눌러 복사하면 됩니다', url); }
        t.remove();
      }
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(url).then(done, fallback); else fallback();
    });
  }
})();
