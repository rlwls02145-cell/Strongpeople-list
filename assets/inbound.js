/* tools/build_proposals.py 가 variants.json 의 inbound 문구로 만든다. 직접 고치지 않는다. */
(function () {
  if (new URLSearchParams(location.search).get('source') !== 'inbound') return;
  var m = /proposal(?:-opus)?-(final|hotdeal|agency|insta)(?:\.html)?\/?$/.exec(location.pathname);
  if (!m) return;
  var v = {
 "final": {
  "title": "다시 인사드립니다. 검색하면 후기부터 나오게 | 강한사람들",
  "from": "검색까지 한 분을 놓치면 아깝습니다.",
  "to": "다시 인사드립니다, 강한사람들입니다. 요즘도 이런 말 들으시나요?"
 },
 "hotdeal": {
  "title": "이번 핫딜에는 후기 글도 같이 올려보시죠 | 강한사람들",
  "from": "가격 보고 바로 사는 사람, 생각보다 적습니다.",
  "to": "전에 맡겨주셔서 고마웠습니다. 이번 핫딜에는 후기 글도 같이 올려보시죠."
 },
 "agency": {
  "title": "고객사 글, 다시 맡겨보시죠. 대행사용 채널·단가 | 강한사람들",
  "from": "고객사가 이렇게 물으면 난감합니다.",
  "to": "전에 같이 일했던 강한사람들입니다. 고객사가 이렇게 물으면 난감하시죠."
 },
 "insta": {
  "title": "요즘 인스타 반응은 어떠세요? 다시 인사드립니다 | 강한사람들",
  "from": "팔로워가 적으면 잘 만든 카드뉴스도 몇 명 못 봅니다.",
  "to": "전에 함께해 주셔서 감사했습니다. 요즘 인스타 반응은 어떠신가요?"
 }
}[m[1]];
  window.SPIN = true;   // 카톡 복사 첫 줄에 '다시' 를 넣는다
  document.title = v.title;
  var p = document.querySelector('p.lead');
  if (p && p.firstChild && p.firstChild.nodeValue.indexOf(v.from) === 0) p.firstChild.nodeValue = p.firstChild.nodeValue.replace(v.from, v.to);
  [].forEach.call(document.querySelectorAll('a[href]'), function (a) {
    var h = a.getAttribute('href');
    if (h.indexOf('tally.so/r/GezMLZ') > -1) a.setAttribute('href', h.replace('source=outbound', 'source=inbound'));
    else if (h.indexOf('?client=1') > -1 && h.indexOf('source=') < 0) a.setAttribute('href', h.replace('?client=1', '?client=1&source=inbound'));
  });
})();
