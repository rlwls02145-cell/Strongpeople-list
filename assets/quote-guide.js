/* 견적함(sp_shared_quote_v1) → 작성 가이드 희망 매체·카페 칸 1클릭 연결 */
(function () {
  var Q = 'sp_shared_quote_v1';
  var CFG = {
    hot: { key: 'sp_guide_hotdeal_v1', product: 'hotdeal', from: 'hotdeal', noun: '채널' },
    press: { key: 'sp_guide_press_v1', product: 'press', from: 'press', noun: '매체' },
    cafe: { key: 'sp_guide_cafes_v1', product: 'cafe', from: 'cafe', noun: '카페' }
  };
  function all() { try { return JSON.parse(localStorage.getItem(Q) || '[]') || []; } catch (e) { return []; } }
  function plain(s) { return String(s || '').replace(/\s*·.*$/, '').replace(/\s*\(.*?\)\s*$/, '').trim(); }
  function list(src) {
    var out = [], seen = {};
    function add(o) { var id = o.u || o.k || o.n; if (!o.n || seen[id]) return; seen[id] = 1; out.push(o); }
    all().filter(function (x) { return x && x.src === src; }).forEach(function (it) {
      if (src === 'hot') { var p = String(it.sub || '').split(' · '); add({ k: it.key, n: it.name, t: p[0] || '', b: p[1] || '', p: it.price }); }
      else if (src === 'press') add({ k: it.key, n: it.media || plain(it.name) });
      else (it.links || []).forEach(function (l) { var m = /^(.*?)\s*\((https?:\/\/[^)]+)\)\s*$/.exec(l); if (m) add({ n: m[1], u: m[2] }); else add({ n: String(l) }); });
    });
    return out;
  }
  function pick(pref) {
    var order = [pref].concat(['hot', 'press', 'cafe']).filter(function (s, i, a) { return s && a.indexOf(s) === i; });
    for (var i = 0; i < order.length; i++) if (list(order[i]).length) return order[i];
    return null;
  }
  function go(pref) {
    var src = pick(pref); if (!src) return false;
    var c = CFG[src], payload = JSON.stringify({ t: Date.now(), list: list(src) });
    try { sessionStorage.setItem(c.key, payload); } catch (e) {}
    try { localStorage.setItem(c.key, payload); } catch (e) {}
    var cl = new URLSearchParams(location.search).get('client') === '1' ? '&client=1' : '';
    location.href = './guide?product=' + c.product + cl + (/[?&]source=inbound(&|$)/.test(location.search) ? '&source=inbound' : '') + '&from=' + c.from;
    return true;
  }
  window.SPQG = { go: go, has: function (pref) { return !!pick(pref); }, list: list };
})();
