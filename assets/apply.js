/* 무료 샘플 신청(Tally GezMLZ)을 새 창 대신 페이지 안 모달로 연다.
   - 링크 클릭 가로채기: a[href*="tally.so/r/GezMLZ"] (Ctrl/⌘/휠클릭·우클릭은 원래대로 새 창)
   - 고정 진입: ?apply=1 또는 #sample-form 으로 들어오면 로드 직후 자동으로 열린다(1호기 메일 CTA용)
   - 스크립트·iframe 이 막히면 원래 링크로 그대로 이동한다 */
(function () {
  var FORM = 'GezMLZ', last = null, box = null;
  function srcOf(href) {
    var q = new URLSearchParams(location.search).get('source');
    if (q === 'inbound') return q;   // 예전 거래처 유입은 링크에 적힌 기본값(outbound)보다 먼저다
    var m = /[?&]source=([\w-]+)/.exec(href || '');
    if (m) return m[1];
    if (/^[\w-]+$/.test(q || '')) return q;
    if (/proposal-(in|inbound|opus-inbound)-/.test(location.pathname)) return 'inbound';
    if (/proposal/.test(location.pathname)) return 'outbound';
    return (location.pathname.split('/').pop() || 'index.html').replace(/\.html$/, '') || 'index';
  }
  function rOf() {
    var r = new URLSearchParams(location.search).get('r');
    return /^r_[a-z0-9]{8}$/.test(r || '') ? '&r=' + r : '';
  }
  function build() {
    if (box) return box;
    var st = document.createElement('style');
    st.textContent = '.apm{position:fixed;inset:0;z-index:2147483000;display:none;align-items:center;justify-content:center;background:rgba(11,11,11,.62);padding:16px}'
      + '.apm.on{display:flex}.apm-b{position:relative;width:min(640px,100%);height:min(92vh,860px);background:#fff;border-radius:16px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(0,0,0,.35)}'
      + '.apm-h{flex:none;display:flex;align-items:center;gap:10px;padding:10px 12px 10px 16px;border-bottom:1px solid #e8e6e0;background:#FFFFFF}'
      + '.apm-h b{font-size:14px;font-weight:800;letter-spacing:-.03em;color:#111}.apm-h span{font-size:11.5px;color:#666;min-width:0;flex:1}'
      + '.apm-h a{font-size:11.5px;color:#555;text-decoration:underline;white-space:nowrap}'
      + '.apm-x{flex:none;width:36px;height:36px;border:0;border-radius:50%;background:#111;color:#fff;font-size:18px;line-height:1;cursor:pointer}'
      + '.apm-f{flex:1;min-height:0;border:0;width:100%;background:#fff}'
      + '@media (max-width:640px){.apm{padding:0}.apm-b{width:100%;height:100%;border-radius:0}.apm-h span{display:none}}'
      + 'html.apm-lock,html.apm-lock body{overflow:hidden!important}';
    document.head.appendChild(st);
    box = document.createElement('div');
    box.className = 'apm'; box.id = 'sample-form'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', '무료 샘플 신청');
    box.innerHTML = '<div class="apm-b"><div class="apm-h"><b>무료 샘플 신청</b><span>신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음</span>'
      + '<a href="https://tally.so/r/' + FORM + '" target="_blank" rel="noopener">새 창으로 열기</a><button type="button" class="apm-x" aria-label="닫기">✕</button></div>'
      + '<iframe class="apm-f" title="무료 샘플 신청 폼" loading="lazy"></iframe></div>';
    document.body.appendChild(box);
    box.addEventListener('click', function (e) { if (e.target === box || e.target.closest('.apm-x')) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box.classList.contains('on')) close(); });
    return box;
  }
  function open(src) {
    var b = build(), f = b.querySelector('iframe');
    var url = 'https://tally.so/embed/' + FORM + '?hideTitle=1&alignLeft=1&transparentBackground=1&source=' + encodeURIComponent(src || 'outbound') + rOf();
    b.querySelector('.apm-h a').href = 'https://tally.so/r/' + FORM + '?source=' + encodeURIComponent(src || 'outbound') + rOf();
    if (f.getAttribute('data-u') !== url) { f.src = url; f.setAttribute('data-u', url); }
    last = document.activeElement;
    b.classList.add('on'); document.documentElement.classList.add('apm-lock');
    b.querySelector('.apm-x').focus();
    try { history.replaceState(null, '', location.pathname + location.search.replace(/([?&])apply=1&?/, '$1').replace(/[?&]$/, '') + '#sample-form'); } catch (e) {}
  }
  function close() {
    if (!box) return;
    box.classList.remove('on'); document.documentElement.classList.remove('apm-lock');
    try { if (location.hash === '#sample-form') history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    if (last && last.focus) last.focus();
  }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href*="tally.so/r/' + FORM + '"]');
    if (!a || a.closest('.apm')) return;
    e.preventDefault(); e.stopPropagation(); open(srcOf(a.getAttribute('href')));
  }, true);
  window.SPApply = { open: open, close: close };
  function auto() {
    if (/(^|[?&])apply=1(&|$)/.test(location.search) || location.hash === '#sample-form') open(srcOf(''));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})();
