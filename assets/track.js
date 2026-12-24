/* 유입 확인: ?r=r_xxxxxxxx 로 들어온 방문만 보낸다. 쿠키·저장소·개인정보 없음. */
(function () {
  try {
    var loc = window.location;
    if (loc.hostname === 'localhost' || loc.hostname === '127.0.0.1') return;
    if (/[?&](preview|staff)=1(&|$)/.test(loc.search) || loc.pathname.indexOf('staff-') > -1) return;
    var r = new URLSearchParams(loc.search).get('r');
    if (!/^r_[a-z0-9]{8}$/.test(r || '')) return;
    var URL_T = 'https://strongpeople-track.yckang91.workers.dev/t';
    var send = function (kind) {
      try {
        var path = loc.pathname;
        if (path.endsWith('/proposal.html')) {
          var type = new URLSearchParams(loc.search).get('type');
          if (/^[1-5]$/.test(type || '')) path += '?type=' + type;
        }
        var body = JSON.stringify({ r_id: r, kind: kind, path: path });
        try {
          if (navigator.sendBeacon && navigator.sendBeacon(URL_T, new Blob([body], { type: 'application/json' }))) return;
        } catch (e) {}
        fetch(URL_T, { method: 'POST', keepalive: true, credentials: 'omit', headers: { 'Content-Type': 'application/json' }, body: body }).catch(function () {});
      } catch (e) {}
    };
    send('view');
    document.addEventListener('click', function (e) {
      try {
        if (e.target.closest('a[href*="tally.so"], a[href*="guide.html"]')) send('cta');
      } catch (x) {}
    }, true);
  } catch (e) {}
})();
