  /* 인스타 8곳 묶음 계산기: 할인율은 빌드가 data-off 에 넣은 공식 표(1·2·3·4곳 이상)만 쓴다 */
  (function () {
    var c = id('calc'); if (!c) return;
    var box = $('input', c), off = c.dataset.off.split(',').map(Number), steps = $('.off li'), k = c.querySelector('a[data-k]');
    function won(n) { return n ? Math.round(n * 10) / 10 + '만 원' : '0원'; }
    function rate(n) { return n ? off[Math.min(n, off.length) - 1] : 0; }
    function pay(sum, n) { return sum * (100 - rate(n)) / 100; }
    function put(key, t) { c.querySelector('[data-c=' + key + ']').textContent = t; }
    function draw(from) {
      var on = box.filter(function (x) { return x.checked; }), n = on.length, r = rate(n), sum = 0, fans = 0;
      on.forEach(function (x) { sum += +x.dataset.p; fans += +x.dataset.f; });
      var now = pay(sum, n), cut = won(sum - now), f = fans / 10 + '만', next = off[n];
      box.forEach(function (x) {
        var p = +x.dataset.p, t = x.parentNode;
        t.querySelector('b').textContent = won(x.checked ? p * (100 - r) / 100 : p);
        t.querySelector('small').innerHTML = x.checked ? (r ? '<s>' + won(p) + '</s>' : '담았습니다') : n ? '담으면 +' + won(pay(sum + p, n + 1) - now) : '';
      });
      steps.forEach(function (e, j) { e.classList.toggle('on', j === Math.min(n, off.length) - 2); });
      put('n', n ? n + '곳 선택' : '고른 페이지 없음'); put('f', f); put('p', won(now)); put('o', won(sum)); put('r', r + '% 할인'); put('v', cut);
      c.querySelector('[data-c=o]').hidden = !r;
      put('s', n + '회' + (n >= off.length ? ' (채널당 1회)' : ''));
      put('g', !n ? '페이지를 눌러 담아 주세요. 2곳부터 ' + off[1] + '% 할인됩니다.' : next ? '1곳 더 담으면 ' + next + '% 할인됩니다.' :
        n < box.length ? '최대 할인 ' + r + '%가 적용됐습니다.' : '8곳 모두 ' + r + '% 할인된 금액입니다.');
      c.querySelector('.ic-b i').style.width = 100 - r + '%';
      k.dataset.k = n ? '대표 인스타 ' + n + '곳(' + on.map(function (x) { return x.value; }).join(' / ') + ') · 팔로워 합계 ' + f + ' · ' + won(now) +
        '(정가 ' + won(sum) + (r ? ', ' + r + '% 할인, ' + cut + ' 절감' : '') + ', 업로드비 기준, VAT 별도) · 스토리 ' + n + '회 무료' : '';
      if (!from) return;
      if (!n) { /* 업종 패키지를 고른 바는 그대로 두고, 이 계산기가 띄운 바만 닫는다 */
        if (last && c.contains(last)) { qb.hidden = true; document.documentElement.classList.remove('qb-on'); }
        return;
      }
      last = from; id('qbA').textContent = '인스타 ' + n + '곳'; id('qbN').textContent = (r ? r + '% 할인 ' : '') + won(now);
      id('qbD').textContent = (r ? '정가 ' + won(sum) + ' · ' + cut + ' 절감 · ' : '') + '팔로워 ' + f;
      var a = qb.querySelector('[data-k]'); a.dataset.k = k.dataset.k; a.href = k.href;
      qb.hidden = false; document.documentElement.classList.add('qb-on');
    }
    box.forEach(function (x) { x.addEventListener('change', function () { draw(x); }); });
    $('button[data-all]', c).forEach(function (b) {
      b.addEventListener('click', function () { box.forEach(function (x) { x.checked = b.dataset.all === '1'; }); draw(b); });
    });
    draw();
  })();
