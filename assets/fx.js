/* 절제된 인터랙션. 마크업은 클래스·data 속성만: .fx-hl · [data-count] · .fx-swipe · .fx-lift · .fx-ba[data-variant]. */
(function () {
  'use strict';
  if (window.__fxLoaded) return; window.__fxLoaded = true;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $$(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }

  /* 1. 상단 읽기 진행 바 */
  (function () {
    var bar = document.createElement('div');
    bar.className = 'fx-progress'; bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<i></i>';
    document.body.appendChild(bar);
    var i = bar.firstChild, tick = false;
    function upd() {
      tick = false;
      var h = document.documentElement.scrollHeight - window.innerHeight;
      var r = h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0;
      i.style.transform = 'scaleX(' + r + ')';
    }
    function req() { if (!tick) { tick = true; requestAnimationFrame(upd); } }
    window.addEventListener('scroll', req, { passive: true });
    window.addEventListener('resize', req);
    upd();
  })();

  /* 2·3. 화면에 들어올 때 1회: 형광펜 / 숫자 카운트업 */
  var io = ('IntersectionObserver' in window) ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      if (e.target.classList.contains('fx-hl')) e.target.classList.add('fx-in');
      if (e.target.hasAttribute('data-count')) countUp(e.target);
    });
  }, { threshold: 0.45 }) : null;

  function countUp(el) {
    var full = el.getAttribute('data-fx-final') || el.textContent;
    var m = full.match(/(\d[\d,]*(?:\.\d+)?)/);
    if (!m || reduce) return;
    var raw = m[1], dec = (raw.split('.')[1] || '').length, comma = raw.indexOf(',') > -1;
    var to = parseFloat(raw.replace(/,/g, ''));
    if (!(to > 0)) return;
    var pre = full.slice(0, m.index), post = full.slice(m.index + raw.length);
    var t0 = null, dur = 1100;
    function fmt(v) {
      var s = dec ? v.toFixed(dec) : String(Math.round(v));
      if (comma) { var p = s.split('.'); p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ','); s = p.join('.'); }
      return s;
    }
    el.classList.add('fx-num');
    function step(ts) {
      if (t0 === null) t0 = ts;
      var k = Math.min(1, (ts - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = pre + (k < 1 ? fmt(to * e) : raw) + post;
      if (k < 1) requestAnimationFrame(step);
    }
    el.textContent = pre + fmt(0) + post;
    requestAnimationFrame(step);
  }

  function arm() {
    $$('.fx-hl:not([data-fx])').forEach(function (el) {
      el.setAttribute('data-fx', '1');
      if (io && !reduce) io.observe(el); else el.classList.add('fx-in');
    });
    $$('[data-count]:not([data-fx])').forEach(function (el) {
      el.setAttribute('data-fx', '1');
      /* 거래 조건 숫자(가격·최소수량·기준·할인율)는 처음부터 최종값으로 고정 */
      if (/원|이상|이하|최소|\/건|\+|%|시간/.test(el.textContent)) return;
      el.setAttribute('data-fx-final', el.textContent);
      if (io && !reduce) io.observe(el);
    });
  }

  /* 4. 최우선 CTA 빛 스침 */
  function shimmer() {
    $$('a[href*="tally.so"]').forEach(function (a) {
      if (a.classList.contains('fx-cta')) return;
      if (!/무료\s*(샘플|기획안)|30초\s*신청/.test(a.textContent)) return;
      if (a.closest('.fx-ba')) return;
      a.classList.add('fx-cta');
      var s = document.createElement('span'); s.className = 'fx-shine'; s.setAttribute('aria-hidden', 'true');
      a.appendChild(s);
    });
  }

  /* 6. 모바일 스와이프 위치 표시 (1/10) */
  function swipes() {
    $$('.fx-swipe:not([data-fx])').forEach(function (box) {
      box.setAttribute('data-fx', '1');
      var pos = document.createElement('div');
      pos.className = 'fx-pos'; pos.setAttribute('aria-live', 'polite');
      box.parentNode.insertBefore(pos, box.nextSibling);
      function kids() { return [].slice.call(box.children).filter(function (c) { return c.offsetParent !== null; }); }
      function upd() {
        var k = kids(); if (!k.length) { pos.textContent = ''; return; }
        var mid = box.scrollLeft + box.clientWidth / 2, best = 0, bd = 1e9;
        k.forEach(function (c, i) { var d = Math.abs(c.offsetLeft + c.offsetWidth / 2 - mid); if (d < bd) { bd = d; best = i; } });
        pos.innerHTML = '<b>' + (best + 1) + '</b> / ' + k.length;
      }
      box.addEventListener('scroll', function () { requestAnimationFrame(upd); }, { passive: true });
      window.addEventListener('resize', upd);
      upd();
    });
  }

  /* 7. 집행 전/후 비교 슬라이더 (예시 화면: 실제 업체 아님) */
  var VAR = {
    base: {
      q: '내 브랜드명 후기',
      items: [['카페', '실사용자 질문글에 달린 후기 (예시)'], ['블로그', '구매 링크를 정리한 글 (예시)'], ['기사', '브랜드 소개 기사 (예시)']],
      beforeNote: '후기·기사 0건'
    },
    clinic: {
      q: '○○의원 위치 진료시간',
      items: [['안내글', '병원 위치·진료 안내 (광고 표시 포함, 예시)'], ['블로그', '진료 과목·예약 방법 안내 (예시)'], ['기사', '병원 소개 기사 (예시)']],
      beforeNote: '안내글·기사 0건'
    }
  };
  function buildBA(box) {
    var v = VAR[box.getAttribute('data-variant')] || VAR.base;
    var items = v.items.map(function (x) { return '<div class="fx-ba-item"><i>' + x[0] + '</i><span>' + x[1] + '</span></div>'; }).join('');
    box.innerHTML =
      '<div class="fx-ba-cap"><span>예시 화면 · 실제 업체가 아닙니다</span><span>가운데 바를 좌우로 밀어 보십시오</span></div>' +
      '<div class="fx-ba-stage">' +
        '<div class="fx-ba-pane b"><span class="fx-ba-tag">진행 후</span><div class="fx-ba-q">🔍 ' + v.q + '</div>' + items + '</div>' +
        '<div class="fx-ba-pane a"><span class="fx-ba-tag">진행 전</span><div class="fx-ba-q">🔍 ' + v.q + '</div>' +
          '<div class="fx-ba-empty"><b>' + v.beforeNote + '</b>검색해도 볼 글이 없습니다</div></div>' +
        '<div class="fx-ba-bar" role="slider" tabindex="0" aria-label="진행 전후 비교" aria-valuemin="0" aria-valuemax="100" aria-valuenow="32"></div>' +
      '</div>';
    var stage = box.querySelector('.fx-ba-stage'), bar = box.querySelector('.fx-ba-bar'), drag = false;
    function set(p) { p = Math.max(4, Math.min(96, p)); box.style.setProperty('--p', p + '%'); bar.setAttribute('aria-valuenow', Math.round(p)); }
    function at(e) { var r = stage.getBoundingClientRect(); set((e.clientX - r.left) / r.width * 100); }
    stage.addEventListener('pointerdown', function (e) { drag = true; try { stage.setPointerCapture(e.pointerId); } catch (x) {} at(e); });
    stage.addEventListener('pointermove', function (e) { if (drag) at(e); });
    ['pointerup', 'pointercancel'].forEach(function (n) { stage.addEventListener(n, function () { drag = false; }); });
    bar.addEventListener('keydown', function (e) {
      var cur = parseFloat(bar.getAttribute('aria-valuenow')) || 32;
      if (e.key === 'ArrowLeft') { set(cur - 5); e.preventDefault(); }
      if (e.key === 'ArrowRight') { set(cur + 5); e.preventDefault(); }
    });
    // 처음 한 번만 살짝 보여 줘서 밀 수 있다는 걸 알린다(모션 줄임 설정이면 생략)
    if (!reduce && io === null) return;
    var done = false;
    var bi = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting || done) return; done = true; bi.disconnect();
        if (reduce) return;
        var t0 = null;
        (function step(ts) {
          if (t0 === null) t0 = ts; var k = Math.min(1, (ts - t0) / 1200);
          set(32 + Math.sin(k * Math.PI * 2) * 12 * (1 - k)); if (k < 1) requestAnimationFrame(step); else set(32);
        })(performance.now());
      });
    }, { threshold: 0.6 });
    bi.observe(box);
  }
  function bas() { $$('.fx-ba:not([data-fx])').forEach(function (b) { b.setAttribute('data-fx', '1'); buildBA(b); }); }

  function all() { arm(); shimmer(); swipes(); bas(); }
  window.fxArm = all;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
  // 끝 CTA·퀵 바처럼 나중에 만들어지는 요소를 위해 짧게 몇 번 더 훑는다
  setTimeout(all, 600); setTimeout(all, 1800);
})();
