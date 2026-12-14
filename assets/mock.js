/* 가상 검색화면 전후 비교(.mk). 마크업: <div class="mk" data-scene="general|hotdeal|clinic|insta" data-brand="가상 브랜드명"></div>
   모든 문구는 가상 예시이며 실제 업체·효능·수치를 쓰지 않는다. 진행 후 화면의 글 제목은 실제 레퍼런스 탭으로 연결한다. */
(function () {
  'use strict';
  var REF = { cafe: 'cafe', hot: 'hotdeal', blog: 'blog', press: 'press', insta: 'insta', thread: 'thread' };
  var REFNAME = { cafe: '카페', hot: '핫딜', blog: '블로그', press: '기사', insta: '인스타', thread: '스레드' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function href(k) { return './references.html?tab=' + REF[k] + '&client=1'; }

  /* 진행 후 화면의 가상 글. k = 연결할 레퍼런스 종류, ad = 광고 표시 */
  function item(k, title, snip, src, ad) {
    var label = esc(title) + ' - 가상 예시 ' + REFNAME[k] + ' 글, 누르면 실제 레퍼런스(' + REFNAME[k] + ') 탭으로 이동';
    return '<a class="mk-it" href="' + href(k) + '" aria-label="' + label + '">' +
      '<span class="mk-it-src">' + esc(src) + (ad ? '<em class="mk-ad">광고</em>' : '') + '</span>' +
      '<strong class="mk-it-t">' + esc(title) + '</strong>' +
      (snip ? '<span class="mk-it-s">' + esc(snip) + '</span>' : '') +
      '<span class="mk-ref">실제 레퍼런스 보기 ↗</span></a>';
  }

  function posts(B) {
    return {
      cafeQ: [
        item('cafe', B + ' 써보신 분 계신가요?', '요즘 자주 보여서 궁금해졌어요. 써보신 분들 이야기 듣고 싶습니다.', '○○ 카페 · 질문'),
        item('cafe', B + ' 살까 말까 고민 중인데 후기 부탁드려요', '비슷한 제품이랑 고민하고 있어요. 먼저 써보신 분 계시면 알려 주세요.', '○○ 카페 · 질문')
      ],
      cafeR: [item('cafe', B + ' 한 달 사용해 본 솔직 후기', '써보면서 느낀 점을 장점과 아쉬운 점으로 나눠 적었습니다.', '○○ 카페 · 후기', true)],
      blog: [
        item('blog', B + ' 사용 후기 | 장단점 정리', '처음 써본 느낌과 사용감 위주로 정리했습니다.', '○○ 블로그', true),
        item('blog', B + ' 구매 전에 알아둘 것 정리', '고르기 전에 비교해 본 기준을 순서대로 적어 봤습니다.', '○○ 블로그')
      ],
      press: [
        item('press', B + ' 성분과 사용법 정리', '', '○○뉴스'),
        item('press', B + ' 브랜드 이야기, 고객 질문에서 시작했다', '', '○○일보')
      ]
    };
  }

  /* 네이버형 검색 모형 */
  function naver(S, B, opts) {
    var tabs = opts.tabs || [], cur = Math.min(S.tab || 0, Math.max(tabs.length - 1, 0)), after = S.st === 'after';
    var h = '<div class="mk-nv"><div class="mk-nv-top"><span class="mk-nv-dot" aria-hidden="true"></span><div class="mk-nv-q"><b>' + esc(B) + '</b><i aria-hidden="true"></i></div></div>';
    if (!opts.mini) {
      h += '<div class="mk-nv-tabs" role="tablist" aria-label="검색 결과 탭">';
      tabs.forEach(function (t, i) {
        h += '<button type="button" class="mk-nv-tab" role="tab" aria-selected="' + (i === cur) + '" data-nt="' + i + '">' + t.n + '</button>';
      });
      h += '</div>';
    }
    h += '<div class="mk-nv-body" role="' + (opts.mini ? 'group' : 'tabpanel') + '">';
    if (!after) {
      h += '<div class="mk-empty"><b>검색 결과가 없습니다</b><span>‘' + esc(B) + '’에 대한 검색 결과가 없습니다.</span><small>광고 영역을 빼면 보이는 글이 없는 상태입니다.</small></div>';
    } else {
      h += (opts.mini ? opts.mini : tabs[cur].html);
    }
    return h + '</div></div>';
  }

  function general(S, B) {
    var p = posts(B);
    return naver(S, B, { tabs: [
      { n: '통합', html: '<div class="mk-sec">카페</div>' + p.cafeQ.join('') + p.cafeR.join('') + '<div class="mk-sec">뉴스</div>' + p.press.slice(0, 1).join('') },
      { n: 'VIEW', html: p.blog.join('') },
      { n: '카페', html: p.cafeQ.concat(p.cafeR).join('') },
      { n: '뉴스', html: p.press.join('') }
    ] });
  }

  function clinic(S, B) {
    var cafe = [
      item('cafe', B + ' 첫 방문 전에 확인할 것', '예약 방법과 진료 시간을 문의하는 글입니다. 병원 안내를 바탕으로 작성했습니다.', '○○ 카페 · 질문', true),
      item('cafe', B + ' 진료과목·진료시간 안내, 궁금한 점 물어보세요', '진료 전 문의가 많은 내용을 모았습니다. 병원 광고 글입니다.', '○○ 카페 · 안내', true)
    ];
    var news = [
      item('press', '[전문의 칼럼] 진료 전에 알아두면 좋은 상담 포인트', '', '○○메디컬뉴스'),
      item('press', B + ' 원장 칼럼 | 첫 진료 전에 준비할 것', '', '○○헬스')
    ];
    return naver(S, B, { tabs: [
      { n: '통합', html: '<div class="mk-sec">카페</div>' + cafe.join('') + '<div class="mk-sec">뉴스</div>' + news.slice(0, 1).join('') },
      { n: '카페', html: cafe.join('') },
      { n: '뉴스', html: news.join('') }
    ] });
  }

  function step(n, t) { return '<div class="mk-step"><b>' + n + '</b><span>' + t + '</span></div>'; }
  function miniNaver(S, B) {
    var p = posts(B);
    return naver(S, B, { mini: p.blog.slice(0, 1).join('') + p.press.slice(0, 1).join('') });
  }

  function hotdeal(S, B) {
    var after = S.st === 'after';
    var h = step(1, '핫딜 커뮤니티') + '<div class="mk-hd"><div class="mk-hd-head"><span>핫딜 게시판</span><div class="mk-hd-q">' + esc(B) + '</div></div>';
    if (!after) {
      h += '<div class="mk-empty"><b>검색된 게시글이 없습니다</b><span>‘' + esc(B) + '’ 핫딜 글이 올라와 있지 않은 상태입니다.</span></div></div>';
    } else {
      h += '<div class="mk-hd-row mk-sk" aria-hidden="true"><i></i><i></i></div>' +
        '<a class="mk-hd-row mk-hd-on" href="' + href('hot') + '" aria-label="' + esc('[핫딜] ' + B + ' - 가상 예시 핫딜 글, 누르면 실제 레퍼런스(핫딜) 탭으로 이동') + '">' +
        '<span class="mk-hd-tag">핫딜</span><strong class="mk-it-t">[핫딜] ' + esc(B) + ' 특가 <span class="mk-hd-price">○○,○○○원 · 무료배송</span></strong>' +
        '<span class="mk-ref">실제 레퍼런스 보기 ↗</span></a>' +
        '<div class="mk-hd-row mk-sk" aria-hidden="true"><i></i><i></i></div></div>';
    }
    return h + '<div class="mk-arrow" aria-hidden="true">↓</div>' + step(2, '이어서 네이버 검색') + miniNaver(S, B);
  }

  function insta(S, B) {
    var after = S.st === 'after';
    var h = step(1, '인스타그램 검색·태그') + '<div class="mk-ig"><div class="mk-ig-head"><b>#' + esc(B.replace(/\s+/g, '')) + '</b><span>' + '인기 게시물' + '</span></div>';
    if (!after) {
      h += '<div class="mk-empty"><b>아직 올라온 게시물이 거의 없습니다</b><span>태그와 피드에서 ‘' + esc(B) + '’ 게시물이 잘 보이지 않는 상태입니다.</span></div>';
    } else {
      var feed = [
        ['일상의 모든것', '@daily.all_', B + ' 요즘 다들 이거 쓰더라', 'a'],
        ['남녀생활백서', '@menwgirl', B + ' 쓰는 사람 vs 안 쓰는 사람', 'b'],
        ['꽃분이', '@kkotbun_beauty', B + ' 써본 사람만 아는 차이', 'c'],
        ['이슈포인트', '@issue__point', B + ' 요즘 검색 많이 한다는 그 제품', 'd'],
        ['일상기록', '@rest_behappyhere', B + ' 파우치에 넣고 다니는 것', 'b'],
        ['오늘밥뭐먹을래', '@5neul.bab', B + ' 한 줄 정리', 'a']
      ];
      h += '<div class="mk-ig-grid">';
      feed.forEach(function (f) {
        h += '<a class="mk-ig-p" href="' + href('insta') + '" aria-label="' + esc(f[2] + ' - ' + f[0] + ' 가상 예시 게시물, 누르면 실제 레퍼런스(인스타) 탭으로 이동') + '">' +
          '<span class="mk-ig-by"><i class="mk-g-' + f[3] + '" aria-hidden="true"></i><b>' + esc(f[0]) + '</b><em>' + esc(f[1]) + '</em></span>' +
          '<span class="mk-ig-img mk-g-' + f[3] + '" aria-hidden="true"></span>' +
          '<strong class="mk-it-t">' + esc(f[2]) + '</strong><span class="mk-ref">실제 레퍼런스 보기 ↗</span></a>';
      });
      h += '</div>';
    }
    return h + '</div><div class="mk-arrow" aria-hidden="true">↓</div>' + step(2, '이어서 네이버 브랜드 검색') + miniNaver(S, B);
  }

  var SCENES = { general: general, hotdeal: hotdeal, clinic: clinic, insta: insta };
  var URLS = { general: '검색 화면 · 일반 상품', hotdeal: '핫딜 커뮤니티 · 검색 화면', clinic: '검색 화면 · 병의원', insta: '인스타그램 · 검색 화면' };

  function render(el, anim) {
    var S = el.__mk, B = el.getAttribute('data-brand') || '○○ 브랜드', fn = SCENES[S.scene] || general;
    var body = el.querySelector('.mk-body');
    body.innerHTML = fn(S, B);
    el.setAttribute('data-st', S.st);
    [].forEach.call(el.querySelectorAll('.mk-sw'), function (b) { b.setAttribute('aria-selected', String(b.getAttribute('data-st') === S.st)); });
    if (anim) { body.classList.remove('mk-in'); void body.offsetWidth; body.classList.add('mk-in'); }
  }

  function init(el) {
    if (el.getAttribute('data-mk-ready')) return;
    el.setAttribute('data-mk-ready', '1');
    var scene = SCENES[el.getAttribute('data-scene')] ? el.getAttribute('data-scene') : 'general';
    el.__mk = { scene: scene, st: 'before', tab: 0 };
    el.setAttribute('data-scene', scene);
    el.innerHTML = '<div class="mk-win"><div class="mk-chrome"><i></i><i></i><i></i><span>' + URLS[scene] + '</span></div>' +
      '<div class="mk-sw-wrap"><div class="mk-sw-row" role="tablist" aria-label="진행 전후 화면 전환">' +
      '<button type="button" class="mk-sw" role="tab" data-st="before" aria-selected="true">진행 전</button>' +
      '<button type="button" class="mk-sw" role="tab" data-st="after" aria-selected="false">진행 후</button></div></div>' +
      '<div class="mk-body"></div>' +
      '<p class="mk-note">※ 이해를 돕기 위한 가상 예시 화면입니다</p></div>';
    el.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.mk-sw');
      if (b && el.contains(b)) { var s = b.getAttribute('data-st'); if (s !== el.__mk.st) { el.__mk.st = s; el.__mk.tab = 0; render(el, true); } return; }
      var t = e.target.closest && e.target.closest('.mk-nv-tab');
      if (t && el.contains(t)) { var n = +t.getAttribute('data-nt'); if (n !== el.__mk.tab) { el.__mk.tab = n; render(el, true); var nb = el.querySelector('.mk-nv-tab[data-nt="' + n + '"]'); if (nb) nb.focus({ preventScroll: true }); } }
    });
    el.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      var cur = e.target.closest && e.target.closest('[role="tab"]');
      if (!cur) return;
      var list = [].slice.call(cur.parentNode.querySelectorAll('[role="tab"]')), i = list.indexOf(cur) + (e.key === 'ArrowRight' ? 1 : -1);
      if (i < 0 || i >= list.length) return;
      e.preventDefault(); list[i].click();
      var nx = cur.parentNode.querySelectorAll('[role="tab"]')[i]; if (nx) nx.focus({ preventScroll: true });
    });
    render(el, false);
  }

  function arm() { [].forEach.call(document.querySelectorAll('.mk'), init); }
  window.mkArm = arm;
  document.addEventListener('toggle', function () { arm(); }, true);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arm); else arm();
})();
