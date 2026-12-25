  /* 첫 화면 미리보기 탭. 네이버 칸은 열렸을 때부터 채워지기 시작한다 */
  var sts = $('.st [role=tab]');
  sts.forEach(function (t, i) {
    function open(x) {
      sts.forEach(function (y) { var on = y === x; y.setAttribute('aria-selected', String(on)); y.tabIndex = on ? 0 : -1; id(y.getAttribute('aria-controls')).hidden = !on; });
    }
    t.addEventListener('click', function () { open(t); });
    t.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); open(sts[1 - i]); sts[1 - i].focus(); } });
  });

  /* 인스타 검색 시뮬레이션. 네이버 칸(.sw·.slot)과 섞이지 않게 is- 클래스만 쓴다. 누르기 전에는 빈 칸 */
  var ib = id('ib'), ireal = id('ireal'), iegs = $('.is-eg button'), isws = $('.is-sw');
  function iname() { return ib.value.trim(); }
  function itag() { return iname().replace(/[^0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ_]/g, ''); }
  function ipaint() {
    var n = iname();
    $('[data-ib]').forEach(function (e) { e.textContent = n || '우리 브랜드'; });
    $('[data-it]').forEach(function (e) { e.textContent = itag() || '우리브랜드'; });
    iegs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.textContent === n)); });
    ireal.href = 'https://www.instagram.com/' + (itag() ? 'explore/tags/' + encodeURIComponent(itag()) + '/' : '');
    if (brand && brand.value !== ib.value) { brand.value = ib.value; paint(); } /* 네이버 탭에도 같은 이름 */
  }
  function iset(key, on) {
    document.querySelector('.is-c[data-s="' + key + '"]').classList.toggle('on', on);
    document.querySelector('.is-sw[data-c="' + key + '"]').setAttribute('aria-pressed', String(on));
  }
  function iall(on) { isws.forEach(function (b) { iset(b.dataset.c, on); }); }
  ib.addEventListener('input', ipaint);
  ib.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.keyCode === 13) { e.preventDefault(); setTimeout(function () { ipaint(); iall(true); show(); ib.blur(); }, 0); } });
  iegs.forEach(function (b) { b.addEventListener('click', function () { ib.value = b.textContent; ipaint(); iall(true); show(); }); });
  /* 네이버 탭에서 적거나 예시를 누르면 인스타 탭에도 넣는다. Enter·예시는 양쪽 칸을 모두 채운다 */
  function from() { ib.value = brand.value; ipaint(); }
  hear(brand, 'input', from);
  hear(brand, 'keydown', function (e) { if (e.key === 'Enter' || e.keyCode === 13) setTimeout(function () { from(); iall(true); }, 0); });
  egs.forEach(function (b) { b.addEventListener('click', function () { from(); iall(true); }); });
  isws.forEach(function (b) { b.addEventListener('click', function () { iset(b.dataset.c, b.getAttribute('aria-pressed') !== 'true'); }); });
  id('ire').addEventListener('click', function () { ib.value = ''; ipaint(); iall(false); });
  ireal.addEventListener('click', function (e) { if (!itag()) { e.preventDefault(); ib.focus(); say('브랜드명을 먼저 적어주세요.'); } });
  ipaint();

