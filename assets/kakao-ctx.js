/* 카톡 상담 버튼(전 페이지): 보던 상품·담은 채널·견적 문구를 복사한다(카톡 링크는 문구를 미리 채울 수 없다). cta.js 가 불러온다. */
(function () {
  if (window.SPKakaoCtx) return;
  window.SPKakaoCtx = true;
  var shown = function (el) { return el && !el.hidden && el.getClientRects().length > 0; };
  var $ = function (s) { return document.querySelector(s); };
  function toast() {
    var t = document.getElementById('toast');
    if (!t) { t = document.createElement('div'); t.id = 'toast'; t.setAttribute('role', 'status'); t.style.cssText = 'position:fixed;left:50%;top:72px;transform:translateX(-50%);z-index:400;max-width:92vw;padding:10px 16px;border-radius:10px;background:#12233D;color:#fff;font-size:13px;font-weight:700;display:none'; document.body.appendChild(t); }
    t.textContent = '상담 문구를 복사했습니다. 카톡 대화창에 붙여넣어 주십시오.';
    var own = t.style.display === 'none';
    if (own) t.style.display = 'block';
    t.classList.add('on', 'show');
    setTimeout(function () { t.classList.remove('on', 'show'); if (own) t.style.display = 'none'; }, 3200);
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(toast, function () {}); return; }
    var ta = document.createElement('textarea'); ta.value = text; ta.style.cssText = 'position:fixed;left:-9999px';
    document.body.appendChild(ta); ta.select();
    try { if (document.execCommand('copy')) toast(); } catch (e) {}
    ta.remove();
  }
  /* 담은 목록이 있으면 그 페이지의 복사 버튼·견적 함수를 그대로 쓴다 */
  function picked() {
    var b = $('#sel.on #selCp');
    if (b) return function () { b.click(); };
    var pb = $('#pbCopy');
    if (pb && shown($('#pickBar'))) return function () { pb.click(); };
    var sc = $('#selCopy');
    if (sc && shown($('#selBar'))) return function () { sc.click(); };
    /* 핫딜(#qbar)·언론(#cartBar): 페이지의 견적 문구 함수 */
    if ($('#qbar.on, #cartBar.show') && typeof quoteText === 'function' && typeof SQ !== 'undefined') {
      return function () { copy(quoteText(SQ.all(), '')); };
    }
    return null;
  }
  function text(el) { return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function viewing() {
    var sheet = $('#sheetRoot');
    if (sheet && !sheet.inert) return text($('#sheetTitle'));
    var mdl = $('#mdlRoot');
    if (mdl && !mdl.inert) return ($('#mdl').getAttribute('aria-label') || '').replace(/ 상세$/, '');
    /* 사이드바·탭에서 지금 켜진 칸 */
    var on = $('.sprail a.on') || $('nav[role=tablist] [aria-selected=true], [role=tab][aria-selected=true]') || $('.rtab.on, .tab.on, .toc-link.on');
    if (shown(on)) {
      var name = text(on).replace(/\s*(1\+1|1:1)$/, '').replace(/^[★R0-9]+/, '').trim();
      return document.title.split('|')[0].trim() + ' · ' + name;
    }
    return document.title.split('|')[0].trim();
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="pf.kakao.com"]');
    if (!a || a.hasAttribute('data-plan') || a.classList.contains('pk-go')) return;
    var run = picked();
    if (run) { run(); return; }
    var card = a.closest('.pk, .mc'), name = card && card.querySelector('h3') ? text(card.querySelector('h3')) : viewing();
    copy('[강한사람들 상담 문의]\n보고 있던 상품: ' + name + '\n업종 / 브랜드:\n문의 내용:');
  }, true);
})();
