/* 대표 사례 6건(카페 2 · 핫딜 2 · 스레드 2) 단일 원본. URL·반응 수치는 references_data.json 의 값만 쓴다.
   data-spcase="cafe|hotdeal|thread|all"  data-n="건수"  data-fold="접힘 토글 제목" */
(function () {
  if (window.SPCases) return;
  var CH = { cafe: '카페', hotdeal: '핫딜', thread: '스레드' };
  var LIST = [
    { ch: 'cafe', s: '택배박스 홀더를 알리는 리빙 상품', p: '“신박하네요” 한마디로 여는 후기형 제목', r: '조회 4,186 · 댓글 44',
      u: 'https://cafe.naver.com/overseer/1398371' },
    { ch: 'cafe', s: '밀키트를 캠핑 카페에 알리는 식품', p: '“아침으로 뭐 드시나요?” 댓글 대화를 여는 질문형 제목', r: '조회 1,456 · 댓글 37',
      u: 'https://cafe.naver.com/campingfirst/3262164' },
    { ch: 'hotdeal', s: '패션 브랜드 기획세트 특가', p: '판매처 말머리 · 상품 구성 · 가격 · 무료배송을 제목 한 줄에 정리', r: '조회 19,869 · 댓글 13',
      u: 'https://www.fmkorea.com/9996435995' },
    { ch: 'hotdeal', s: '건강식품 판매처 특가', p: '맛 · 용량 · 수량 · 가격을 제목에 그대로 표기', r: '조회 16,000 · 댓글 19',
      u: 'https://www.fmkorea.com/9920696445' },
    { ch: 'thread', s: '대학 입학 옷 선물 시즌의 패션 수요', p: '“이거 공감함?” 질문으로 시작해 경험담으로 잇는 첫 줄', r: '조회 53만',
      u: 'https://www.threads.com/@hellohohogo/post/DgEI0k8k8Ju' },
    { ch: 'thread', s: '속건조 고민이 큰 뷰티 타깃', p: '“화장 어떻게 해..?” 고민을 그대로 묻는 첫 줄', r: '조회 3.2만',
      u: 'https://www.threads.com/@hn__gim/post/DYUIh_smO88' }
  ];
  var CSS = '.spc{margin:14px 0;min-width:0;text-align:left;word-break:keep-all;overflow-wrap:anywhere}'
    + '.spc>summary{cursor:pointer;padding:12px 14px;border:1px solid #DEE2E4;border-radius:10px;background:#F6F8F8;color:#12233D;font-size:14px;font-weight:800;line-height:1.5}'
    + '.spc>summary::-webkit-details-marker{display:none}.spc>summary{list-style:none}'
    + '.spc-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:10px}details.spc .spc-g{margin-top:10px}'
    + '.spc-g.spc-6{grid-template-columns:minmax(0,1fr)}'
    + '@media (min-width:640px){.spc-g.spc-6{grid-template-columns:repeat(2,minmax(0,1fr))}}'
    + '@media (min-width:900px){.spc-g.spc-6{grid-template-columns:repeat(3,minmax(0,1fr))}}'
    + '.spc-c{min-width:0;padding:14px 16px;border:1px solid #DEE2E4;border-left:3px solid #8FCBD2;border-radius:10px;background:#fff;color:#12233D;font-size:13.5px;line-height:1.65}'
    + '.spc-c b{display:block;margin-bottom:4px;font-size:12px;color:#1E6C78}.spc-c dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:2px 10px}'
    + '.spc-c dt{font-weight:800}.spc-c dd{margin:0}.spc-c a{display:inline-block;margin-top:8px;font-weight:800;color:#155059}';
  function card(c) {
    return '<div class="spc-c"><b>대표 사례 · ' + CH[c.ch] + '</b><dl><dt>상황</dt><dd>' + c.s + '</dd><dt>포인트</dt><dd>' + c.p
      + '</dd><dt>반응</dt><dd>' + c.r + '</dd></dl><a href="' + c.u.replace(/&/g, '&amp;') + '" target="_blank" rel="noopener">원문 보기 →</a></div>';
  }
  function html(ch, n, fold) {
    var rows = LIST.filter(function (c) { return ch === 'all' || c.ch === ch; }).slice(0, n || LIST.length);
    if (!rows.length) return '';
    var g = '<div class="spc-g' + (rows.length === 6 ? ' spc-6' : '') + '">' + rows.map(card).join('') + '</div>';
    return fold ? '<details class="spc"><summary>' + fold + '</summary>' + g + '</details>' : '<div class="spc">' + g + '</div>';
  }
  function fill(el) {
    el.innerHTML = html(el.getAttribute('data-spcase'), +el.getAttribute('data-n') || 0, el.getAttribute('data-fold'));
  }
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  window.SPCases = { list: LIST, html: html, fill: fill };
  [].forEach.call(document.querySelectorAll('[data-spcase]'), fill);
})();
