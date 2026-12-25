/* 유입 확인: ?r=r_xxxxxxxx 로 들어온 방문만 보낸다. 쿠키·저장소·개인정보 없음. */
(function () {
  try {
    var loc = window.location;
    if (loc.hostname === 'localhost' || loc.hostname === '127.0.0.1') return;
    if (/[?&](preview|staff)=1(&|$)/.test(loc.search) || loc.pathname.indexOf('staff-') > -1) return;
    var r = new URLSearchParams(loc.search).get('r');
    if (!/^r_[a-z0-9]{8}$/.test(r || '')) return;
    var URL_T = 'https://strongpeople-track.yckang91.workers.dev/t';
    var send = function (kind, mark) {
      try {
        var path = loc.pathname;
        if (/\/proposal(-v2)?(\.html)?$/.test(path)) {
          var type = new URLSearchParams(loc.search).get('type');
          if (/^[1-5]$/.test(type || '')) path += '?type=' + type;
        }
        if (mark) path += '#' + mark;
        var body = JSON.stringify({ r_id: r, kind: kind, path: path });
        try {
          if (navigator.sendBeacon && navigator.sendBeacon(URL_T, new Blob([body], { type: 'application/json' }))) return;
        } catch (e) {}
        fetch(URL_T, { method: 'POST', keepalive: true, credentials: 'omit', headers: { 'Content-Type': 'application/json' }, body: body }).catch(function () {});
      } catch (e) {}
    };
    send('view');
    // 10초 이상 열람: 화면에 보이는 시간만 합산해 1회. kind 는 view 그대로, path 끝 #10s
    var left = 10000, since = 0, timer = null;
    var watch = function () {
      if (document.visibilityState === 'visible') {
        if (timer || left <= 0) return;
        since = Date.now();
        timer = setTimeout(function () {
          left = 0; timer = null;
          document.removeEventListener('visibilitychange', watch);
          send('view', '10s');
        }, left);
      } else if (timer) {
        clearTimeout(timer); timer = null;
        left -= Date.now() - since;
      }
    };
    document.addEventListener('visibilitychange', watch);
    watch();
    document.addEventListener('click', function (e) {
      try {
        var a = e.target.closest('a[href]');
        var h = a ? a.getAttribute('href') : '';
        // guide 는 페이지 이동만 센다(#guide 같은 내부 앵커 제외)
        if (h.indexOf('tally.so') > -1 || /(^|\/)guide(\.html)?([?#]|$)/.test(h)) send('cta');
        // 카톡·전화: 수신 쪽이 view|cta 만 받으므로 cta 로 보내고 path 끝 #kakao·#tel 로 구분한다
        else if (h.indexOf('pf.kakao.com') > -1) send('cta', 'kakao');
        else if (/^tel:/.test(h)) send('cta', 'tel');
      } catch (x) {}
    }, true);
  } catch (e) {}
})();
