/* 카톡 상담 버튼: 보던 상품·담은 채널을 상담 문구로 복사한다(카톡 링크는 문구를 미리 채울 수 없다). */
(function () {
  var shown = function (el) { return el && !el.hidden && el.getClientRects().length > 0; };
  function copy(text) {
    var done = function () {
      var t = document.getElementById('toast');
      if (!t) return;
      t.textContent = '상담 문구를 복사했습니다. 카톡 대화창에 붙여넣어 주십시오.';
      t.classList.add('on', 'show');
      setTimeout(function () { t.classList.remove('on', 'show'); }, 3200);
    };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function () {}); return; }
    var ta = document.createElement('textarea'); ta.value = text; ta.style.cssText = 'position:fixed;left:-9999px';
    document.body.appendChild(ta); ta.select();
    try { if (document.execCommand('copy')) done(); } catch (e) {}
    ta.remove();
  }
  /* 담은 목록이 있으면 그 페이지의 복사 버튼 문구를 그대로 쓴다 */
  function picked() {
    var ig = document.querySelector('#sel.on #selCp');
    if (ig) return ig;
    var pb = document.getElementById('pbCopy');
    return pb && shown(document.getElementById('pickBar')) ? pb : null;
  }
  function viewing() {
    var sheet = document.getElementById('sheetRoot');
    if (sheet && !sheet.inert) return document.getElementById('sheetTitle').textContent.trim();
    var mdl = document.getElementById('mdlRoot');
    if (mdl && !mdl.inert) return (document.getElementById('mdl').getAttribute('aria-label') || '').replace(/ 상세$/, '');
    var card = document.querySelector('#main-products .mc.mc-on h3');
    if (shown(card)) return card.textContent.trim();
    var tab = document.querySelector('.chtab-in a.on, .toc-link.on');
    if (shown(tab)) return tab.textContent.replace(/^[★R0-9]+/, '').trim();
    return /instagram/.test(location.pathname) ? '인스타 채널 리스트' : /sns-products/.test(location.pathname) ? 'SNS 상품' : '상품 안내';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="pf.kakao.com"]');
    if (!a || a.hasAttribute('data-plan')) return;
    var btn = picked();
    if (btn) { btn.click(); return; }
    var card = a.closest('.pk'), name = card ? card.querySelector('h3').textContent.trim() : viewing();
    copy('[강한사람들 상담 문의]\n보고 있던 상품: ' + name + '\n업종 / 브랜드:\n문의 내용:');
  }, true);
})();
