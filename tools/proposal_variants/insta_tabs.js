  /* 첫 화면 미리보기 탭. 네이버 칸은 열렸을 때부터 채워지기 시작한다 */
  var sts = $('.st [role=tab]');
  sts.forEach(function (t, i) {
    function open(x) {
      sts.forEach(function (y) { var on = y === x; y.setAttribute('aria-selected', String(on)); y.tabIndex = on ? 0 : -1; id(y.getAttribute('aria-controls')).hidden = !on; });
    }
    t.addEventListener('click', function () { open(t); });
    t.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); open(sts[1 - i]); sts[1 - i].focus(); } });
  });

