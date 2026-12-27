# -*- coding: utf-8 -*-
"""업종·상품별 웹 제안서 생성기. 공통 원본 1개(proposal-opus-final.html)에서 만든다.

    python tools/build_proposals.py          -> 제안서 생성(정식 주소 proposal-*.html 8개 + 기존 proposal-opus-*.html 7개)
    python tools/build_proposals.py --check  -> 저장된 파일이 최신인지만 확인(파일을 쓰지 않음)

만들어진 HTML 은 직접 고치지 않는다. 공통 내용은 proposal-opus-final.html 에서,
제안서마다 다른 내용은 tools/proposal_variants/ 에서 고치고 다시 실행한다.
바꿀 원문이 정해진 횟수만큼 없거나, 폐지 문구가 있거나, 패키지 합계가 틀리면 아무 파일도 쓰지 않고 멈춘다.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "proposal-opus-final.html"
PARTS = ROOT / "tools" / "proposal_variants"
SECTIONS = ["first", "price", "insta", "shoot", "budget", "cases", "facts", "terms", "faq", "contact", "cards"]  # 공통 원본의 순서
HEAD = "<!-- 자동 생성 파일. 직접 고치지 않는다. 원본 proposal-opus-final.html + tools/proposal_variants/ 를 고친 뒤 python tools/build_proposals.py -->\n"


def fail(msg):
    raise SystemExit("[build_proposals] 실패: " + msg)


def read(path):
    return path.read_text(encoding="utf-8")


def swap(html, old, new, count=1):
    n = html.count(old)
    if n != count:
        fail("원문 %d회(기대 %d회): %s" % (n, count, old[:80]))
    return html.replace(old, new)


def one(pattern, html, what):
    found = re.findall(pattern, html, re.S)
    if len(found) != 1:
        fail("%s %d개(기대 1개)" % (what, len(found)))
    return found[0]


def split_main(html):
    """<main> 안을 구역별로 나눈다. 구역이 늘거나 순서가 바뀌면 멈춘다."""
    main = one(r"<main>\n(.*?)</main>", html, "<main>")
    parts = re.findall(r"<section\b.*?</section>\n", main, re.S)
    rest = re.sub(r"<!--.*?-->", "", re.sub(r"<section\b.*?</section>\n", "", main, flags=re.S), flags=re.S)
    if rest.strip():
        fail("구역 밖에 남은 내용: " + rest.strip()[:80])
    if len(parts) != len(SECTIONS):
        fail("구역 %d개(기대 %d개)" % (len(parts), len(SECTIONS)))
    marks = {"shoot": "촬영부터", "facts": "크몽 거래 실적", "faq": "계약 전에"}
    for key, part in zip(SECTIONS, parts):
        if marks.get(key, ' id="%s"' % key) not in part:
            fail("구역 순서가 다름: " + key)
    return main, dict(zip(SECTIONS, parts))


def channel_first(part, cid):
    """상품·단가에서 고른 채널을 맨 위로 옮기고 펼친다."""
    row = one(r'<details class="fd ch" id="%s">.*?</div></details>(?=\n|</div>)' % cid, part, cid)
    part = swap(part, row + "\n", "")
    start = '<div class="fds chs">'
    return swap(part, start, start + row.replace("<details ", "<details open ", 1) + "\n")


def cases(part, first, top):
    """진행 사례에서 고른 채널 글을 앞으로 옮기고, 처음 보이는 글을 top 으로 바꾼다."""
    ul = one(r'<ul class="pf">\n(.*?) </ul>', part, "사례 목록")
    rows = [re.sub(r" (data-top|hidden)(?=>)", "", r, count=1) for r in ul.splitlines(True)]
    picked = [one(r"[^\n]*%s[^\n]*\n" % re.escape(k + '"'), "".join(rows), "사례 " + k) for k in top]
    others = [r for r in rows if r not in picked]
    others.sort(key=lambda r: 'class="%s"' % first not in r)
    out = [r.replace("><a", " data-top><a", 1) for r in picked] + [r.replace("><a", " hidden><a", 1) for r in others]
    return swap(part, ul, "".join(out))


def check_budget(part, common, first, unit):
    """예산별 건수·정가·혜택률·막대 칸 수를 단가로 다시 계산해 화면 글자와 대조한다.

    unit 0 이면 1칸 = 1건, 아니면 1칸 = 정가 unit 원. first 상품이 든 막대가 가장 길어야 한다.
    """
    price, pair = common["list_price"], common["free_pair"]
    packs = re.findall(r'<div class="pp".*?</ul></div>', part, re.S)
    if len(packs) != 4:
        fail("예산 구성 %d개(기대 4개)" % len(packs))
    out = []
    for p in packs:
        won = int(one(r"<h3>(\d+)만 원", p, "예산"))
        items, bonus, bars = [], [], []
        for cls, li in re.findall(r'<li( class="bn")?>(.*?)</li>', p, re.S):
            if cls:
                names, worth = one(r"<strong>대량 보너스</strong><span><b>(.*?)</b> · 정가&nbsp;(.*?)만&nbsp;원</span>", li, "대량 보너스")
                bonus = [(a, int(n)) for a, n in (re.fullmatch(r"(.+) (\d+)건", x).groups() for x in names.split(" + "))]
                money = [0, 0, sum(n * price[a] for a, n in bonus)]
                count = [0, 0, sum(n for _, n in bonus)]
                if worth != format(money[2] / 10000, ",g"):
                    fail("%d만 원 보너스 정가 불일치" % won)
            else:
                got = re.findall(r"<div><strong>(.*?)</strong><span>(\d+)건(?: <b>1\+1 무료 · (.*?) (\d+)건</b>)?</span></div>", li)
                if not got or len(got) != li.count("<strong>"):
                    fail("%d만 원 줄 형식 오류" % won)
                for a, n, f, m in got:
                    if (f, m) != ((pair[a], n) if a in pair else ("", "")):
                        fail("%d만 원 1+1 규칙과 다름: %s" % (won, a))
                line = [(a, int(n)) for a, n, _, _ in got]
                items += line
                money = [sum(n * price[a] for a, n in line), sum(n * price[pair[a]] for a, n in line if a in pair), 0]
                count = [sum(n for _, n in line), sum(n for a, n in line if a in pair), 0]
            cell = [li.count("<i></i>"), li.count("<i class=f></i>"), li.count("<i class=g></i>")]
            if cell != ([int(m / unit + 0.5) for m in money] if unit else count):
                fail("%d만 원 칸 수 불일치: %s" % (won, cell))
            bars.append((sum(cell), first in li and not cls))
        top = max(bars)
        if not top[1] or [b[0] for b in bars].count(top[0]) > 1:
            fail("%d만 원에서 %s 막대가 가장 길지 않음" % (won, first))
        if any(n % 5 for _, n in items + bonus):
            fail("%d만 원에 5단위가 아닌 건수" % won)
        paid, free, plus = sum(n for _, n in items), sum(n for a, n in items if a in pair), sum(n for _, n in bonus)
        w_paid = sum(n * price[a] for a, n in items)
        w_free = sum(n * price[pair[a]] for a, n in items if a in pair)
        w_plus = sum(n * price[a] for a, n in bonus)
        total = w_paid + w_free + w_plus
        rate = "%.1f" % (100 - won * 1000000 / total)
        text = " · ".join("%s %d건" % (a, n) + ("(1+1 무료 %s %d건)" % (pair[a], n) if a in pair else "") for a, n in items)
        text += " · 대량 보너스 " + " + ".join("%s %d건" % x for x in bonus) if bonus else ""
        for want in ["%d건 + <em>무료 %d건</em>" % (paid, free + plus), 'data-n="%d건"' % (paid + free + plus),
                     '<dt>신청 건수</dt><dd><i class="k"></i>%d건</dd>' % paid, '<dt>1+1 무료</dt><dd><i class="k f"></i>%d건</dd>' % free,
                     "<s>%s만 원</s>" % format(total / 10000, ",g"), "<dt>혜택률</dt><dd>%s%%</dd>" % rate,
                     'data-k="%d만 원 구성 · %s · 총 %d건"' % (won, text, paid + free + plus)]:
            if want not in p:
                fail("%d만 원 구성 계산값 불일치: %s" % (won, want))
        if ('<dt>대량 보너스</dt><dd><i class="k g"></i>%d건</dd>' % plus in p) != bool(plus) or p.count("대량 보너스</dt>") != bool(plus):
            fail("%d만 원 대량 보너스 표시 오류" % won)
        out.append("  %d만 | 신청 %g + 1+1 %g + 보너스 %g = 정가 %g만 | %s%% | %d+%d+%d건 | 막대 %s" % (
            won, w_paid / 1e4, w_free / 1e4, w_plus / 1e4, total / 1e4, rate, paid, free, plus, [b[0] for b in bars]))
    return "\n".join(out)


def check_insta(html, sim):
    """인스타 8곳 팔로워 합계·묶음 할인 예시를 다시 계산한다."""
    rows = {n: (f, int(p.replace(",", ""))) for n, f, p in re.findall(
        r'<strong>([^<]+) <em>\(팔로워 ([\d.]+)만\)</em>.*?class="ig-p">([\d,]+)원', html)}
    total = sum(round(float(f) * 10) for f, _ in rows.values()) / 10
    if len(rows) != 8 or total != 221.0 or "팔로워 합쳐 221만" not in html:
        fail("인스타 8곳 합계 불일치: %d곳 %s만" % (len(rows), total))
    if re.findall(r"<b>(\d+)%</b>", one(r'<ul class="cross".*?</ul>', html, "묶음 할인")) != ["10", "15", "20"]:
        fail("묶음 할인율 불일치")
    text = "  인스타 8곳 합계 %s만 | 할인 10/15/20%%" % total
    if sim:
        a, x, c, y, s, r = one(r'id="mix">예\) (\S+) ([\d,]+)원 \+ (\S+) ([\d,]+)원 = ([\d,]+)원\. 2곳을 같이 올리시면 10% 할인되어 ([\d,]+)원', html, "묶음 예시")
        x, y, s, r = (int(t.replace(",", "")) for t in (x, y, s, r))
        if (rows[a][1], rows[c][1], x + y, s * 9 // 10) != (x, y, s, r):
            fail("묶음 할인 예시 계산 불일치")
        low = format(min(p for _, p in rows.values()), ",")
        if html.count("1곳 %s원부터" % low) != 3:
            fail("최저 단가 문구 불일치: " + low)
        text += " | %s+%s %d → %d원 | 최저 %s원" % (a, c, s, r, low)
    print(text)


def insta_calc(html, offs, kakao, after=""):
    """인스타 8곳 묶음 계산기. 단가·팔로워는 #insta 표, 할인율은 공식 표에서 읽는다. 실시간 계산은 insta_calc.js."""
    rows = re.findall(r'<strong>([^<]+) <em>\(팔로워 ([\d.]+)만\)</em></strong><small>([^<]+)</small></span><span class="ig-p">(\d+)0,000원', html)
    if len(rows) != 8 or [n for n, _, _ in offs] != ["2개", "3개", "4개 이상"]:
        fail("묶음 계산기 원본 확인: %d곳 %s" % (len(rows), offs))
    rate = [0] + [int(r.rstrip("%")) for _, r, _ in offs]
    first = [r for r in rows if r[0] in ("꽃분이", "먹을까")]  # 처음 보이는 조합
    total, fans = sum(int(r[3]) for r in first), sum(round(float(r[1]) * 10) for r in first)
    pay = total * (100 - rate[1]) / 100
    if (total, pay, fans) != (70, 63, 229):
        fail("묶음 계산기 첫 조합 불일치: %s %s %s" % (total, pay, fans))
    print("  묶음 계산기 | %s | 할인 %s | %d만 → %d만" % (" · ".join("%s %s만 %s만원" % (n, f, p) for n, f, _, p in rows), rate, total, pay))
    tiles = "\n".join('   <label><input type="checkbox" autocomplete="off" value="%s" data-p="%s" data-f="%d"%s><span class="ic-n"><strong>%s</strong><span>(팔로워 %s만) %s</span></span><span class="ic-m"><b>%s만 원</b><small></small></span></label>' % (
        n, p, round(float(f) * 10), " checked" if (n, f, t, p) in first else "", n, f, t, p) for n, f, t, p in rows)
    return """ <div class="ic" id="calc" data-off="%s"><div>
  <p class="ic-g" data-c="g" aria-live="polite">1곳 더 담으면 %d%% 할인됩니다.</p>
  <div class="ic-l" role="group" aria-label="올릴 인스타 페이지 고르기">
%s
  </div></div>
  <div class="ic-r"><h3 data-c="n">2곳 선택</h3><p class="ic-w"><s data-c="o">%d만 원</s><mark data-c="r">%d%% 할인</mark></p><p class="ic-p" data-c="p">%d만 원</p><div class="ic-b" aria-hidden="true"><i style="width:%d%%"></i></div>
   <dl><div><dt>절감 금액</dt><dd class="y" data-c="v">%d만 원</dd></div><div><dt>팔로워 합계</dt><dd data-c="f">%s만</dd></div><div><dt>무료 스토리</dt><dd data-c="s">2회</dd></div></dl>
   <a class="b b2" data-k="" href="https://pf.kakao.com/%s" target="_blank" rel="noopener">이 조합으로 카톡 상담하기</a></div>
  <p class="note">묶음 할인이 적용된 업로드비이며 VAT 별도입니다. %s</p>
 </div>""" % (",".join(map(str, rate)), rate[2], tiles, total, rate[1], pay, 100 - rate[1], total - pay, fans / 10, kakao, after)


def bundle_offs(html):
    """2·3·4곳 이상 할인율. sns-products.html 의 공식 표를 읽고 #insta 구역과 같은지 본다."""
    pack = one(r"id:'pack-cross'(.*?)\n  \}", read(ROOT / "sns-products.html"), "카테고리 패키지")
    offs = re.findall(r"\['([^']+) 묶으면','(\d+%)','([^']+)'\]", one(r"off:\[(.*?)\]\],", pack, "묶음 할인") + "]")
    if [o[1] for o in offs] != re.findall(r"<b>(\d+%)</b>", one(r'<ul class="cross".*?</ul>', html, "묶음 할인")) or len(offs) != 3:
        fail("묶음 할인율이 인스타 구역과 다름: %s" % offs)
    return pack, offs


def off_list(offs):
    return "".join("<li><b>%s</b><strong>%s</strong><span>%s</span></li>" % (r, n.replace("개", "곳"), s) for n, r, s in offs)


def insta_fold(html):
    """통합·핫딜·대행사 #budget 맨 아래의 접힌 계산기. 카톡은 본사 채널."""
    offs = bundle_offs(html)[1]
    return (' <details class="bf" id="budget-insta"><summary><strong>인스타 여러 곳에 같이 올릴 때</strong><span>최대 20%% 할인 · 팔로워 221만</span></summary><div>\n'
            ' <ul class="off" aria-label="묶음 할인">%s</ul>\n%s\n </div></details>\n') % (off_list(offs), insta_calc(html, offs, "_dMQyG"))


def insta_budget(html, tabs):
    """인스타 업종별 패키지. 금액·할인율·안내문은 모두 sns-products.html 의 공식 표에서 읽고 화면에 손으로 적지 않는다."""
    pack, offs = bundle_offs(html)
    off = off_list(offs)
    btns, panels = [], []
    for i, t in enumerate(tabs):
        rows, note = one(r"\{title:'%s'.*?rows:\[(.*?)\n       \], note:'([^']+)'" % re.escape(t["title"]), pack, t["title"])
        rows = [re.findall(r"'([^']+)'", r) for r in rows.strip().splitlines()]
        if len(rows) != t["rows"]:
            fail("%s %d줄(기대 %d줄)" % (t["title"], len(rows), t["rows"]))
        labels = []
        for j, r in enumerate(rows):
            name, _, inside = r[0].partition(" (")
            what = inside.rstrip(")") if inside else r[1] if len(r) == 4 else "업로드만 진행"
            old, new = (int(one(r"^(\d+)만원$", x, r[0])) for x in r[-2:])
            if not 0 < new < old:
                fail("패키지 금액 확인: %s %s" % (t["title"], r[0]))
            name = name.replace("단순업로드", "단순 업로드").replace("뉴스 제작", "뉴스").replace("릴스 제작", "릴스")
            what += t.get("exception", {}).get(name, "")  # 아래 안내문의 예외 조건을 해당 줄에도 적는다
            d = {"n": name, "w": what, "o": "%d만 원" % old, "p": "%d만 원" % new, "v": "%d만 원" % (old - new)}
            d["t"] = "인스타 %s 패키지 · %s(%s) · %s(정가 %s, 2곳 묶음 기준, VAT 별도)" % (t["tab"], name, what, d["p"], d["o"])
            if j == 1:  # 카드뉴스 1 을 먼저 골라 둔다
                pick = d
            labels.append('   <label><input type="radio" name="ig%d" autocomplete="off"%s %s><span class="ip-n"><strong>%s</strong><small>%s</small></span><s>%s</s><b>%s</b><span class="sv">%s 절감</span></label>' % (
                i, " checked" if j == 1 else "", " ".join('data-%s="%s"' % x for x in d.items()), name, what, d["o"], d["p"], d["v"]))
            print("  %s | %s(%s) %d만 → %d만" % (t["tab"], name, what, old, new))
        btns.append('<button type="button" role="tab" id="it%d" aria-controls="ip%d" aria-selected="%s"%s>%s<i>%s</i></button>' % (
            i, i, "false" if i else "true", " tabindex=-1" if i else "", t["tab"], t["sub"]))
        panels.append(''' <div class="pp ip" role="tabpanel" id="ip%d" data-s="%s %s" data-d="정가 %s · %s 절감" aria-labelledby="it%d"%s><div>
  <div class="ip-l" role="radiogroup" aria-label="%s 패키지 구성 고르기">
   <p class="ip-h" aria-hidden="true"><span>구성</span><span>정가</span><span>패키지</span></p>
%s
  </div><p class="note">%s</p></div>
  <div class="ip-r"><h3 data-f="n">%s</h3><p data-f="w">%s</p><p class="ip-p" data-f="p">%s</p><dl><div><dt>정가</dt><dd><s data-f="o">%s</s></dd></div><div><dt>절감</dt><dd data-f="v">%s</dd></div></dl><div class="btns"><a class="b b2" data-k="%s" href="https://pf.kakao.com/_xezeMn" target="_blank" rel="noopener">이 구성 상담하기</a><a class="b b1" href="https://tally.so/r/GezMLZ?source=outbound" target="_blank" rel="noopener">무료 기획·원고 1건 먼저 받기</a></div></div></div>''' % (
            i, pick["n"], pick["p"], pick["o"], pick["v"], i, " hidden" if i else "", t["tab"], "\n".join(labels), note,
            pick["n"], pick["w"], pick["p"], pick["o"], pick["v"], pick["t"]))
    html = swap(html, "{{insta_off}}", off)
    html = swap(html, "{{insta_calc}}", insta_calc(html, offs, "_xezeMn", "<br>아래 업종별 패키지는 금액이 따로 정해져 있습니다."))
    return swap(html, "{{insta_packs}}", ' <div class="seg" role="tablist" aria-label="업종 고르기">%s</div>\n' % "".join(btns) + "\n".join(panels))


def cells(m):
    return '<p class="cells" aria-hidden="true">' + "<i></i>" * int(m[1]) + "<i class=f></i>" * int(m[2]) + "<i class=g></i>" * int(m[3]) + "</p>"


def build(src, common, v):
    main, sec = split_main(src)
    extra = v.get("extra", {})  # 공통 원본에 없는 구역. 이름은 order 에도 적는다
    if sorted(v["order"]) != sorted(SECTIONS + list(extra)):
        fail("order 에 빠지거나 겹친 구역이 있음")
    sec.update((key, read(PARTS / name)) for key, name in extra.items())
    for key, name in v["sections"].items():
        sec[key] = read(PARTS / name)
    sec["budget"] = re.sub(r"\{\{cells (\d+) (\d+) (\d+)\}\}", cells, sec["budget"])
    print("[검산] %s (1칸 = %s)\n%s" % (v["out"], "정가 %d원" % v["bar_won"] if v["bar_won"] else "1건", check_budget(sec["budget"], common, v["bar_first"], v["bar_won"])))
    if "insta_packs" not in v and 'id="calc"' not in sec["budget"]:  # 예산 구역을 따로 쓰는 제안서에도 같은 계산기
        sec["budget"] = swap(sec["budget"], "</div></section>", insta_fold(src) + "</div></section>")
    if "insta_packs" in v:  # 인스타는 자기 계산기를 위에 펼쳐 두므로 공통 접이식은 뺀다
        sec["budget"] = swap(sec["budget"], insta_fold(src), "")
    old_hero = one(r"  <h1>.*?</h1>\n  <p class=\"lead\">.*?</p>\n", sec["first"], "첫 화면 제목")
    sec["first"] = swap(sec["first"], old_hero, read(PARTS / v["hero"]))
    if v["channel_first"]:
        sec["price"] = channel_first(sec["price"], v["channel_first"])
    if "case_add" in v:
        sec["cases"] = swap(sec["cases"], '<ul class="pf">\n', '<ul class="pf">\n' + read(PARTS / v["case_add"]))
    if "cards_first" in v:
        fig = one(r' <figure class="%s">.*?</figure>\n' % v["cards_first"], sec["cards"], "명함")
        sec["cards"] = swap(sec["cards"], fig, "").replace(" <figure", fig + " <figure", 1)
    sec["cases"] = cases(sec["cases"], v["case_first"], v["case_top"])
    html = swap(src, main, "\n".join(sec[k] for k in v["order"]))
    for s in common["script_swaps"] + v["swaps"]:
        s = [s[0], re.sub(r"\{\{file:([\w.]+)\}\}", lambda m: read(PARTS / m[1]), s[1])] + s[2:]
        html = swap(html, *s)
    for what, after in v.get("move", []):  # 블록을 떼어 다른 블록 뒤로 옮긴다
        block = one("(%s)" % what, html, "옮길 블록")
        html = swap(html, "\n" + block, "")
        dest = one("(%s)" % after, html, "옮길 자리")
        html = swap(html, dest, dest + block + "\n")
    if "insta_packs" in v:
        html = insta_budget(html, v["insta_packs"])
    html = swap(html, "<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + HEAD)
    for w in common["banned"] + common["banned_all"]:
        if w in html:
            fail("폐지 문구: " + w)
    for w in common["require"]:
        if w not in html:
            fail("있어야 할 연결 없음: " + w)
    check_insta(html, v["out"] == "proposal-opus-insta.html")
    ids = re.findall(r'\sid="([^"]+)"', html)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup or "{{" in html:
        fail("겹친 id 또는 안 바뀐 자리: %s" % sorted(dup))
    return html


def inbound(html, v):
    """인바운드용 복제. 신청 링크·제목 3종·첫 인사 1줄·추적 구분만 바꾸고, 나머지 줄이 같은지 센다."""
    if re.search(r"\d", v["greet"][1] + v["title"] + v["desc"]) or "등급" in v["greet"][1]:
        fail("인바운드 인사·제목에 숫자나 등급명: " + v["out"])
    new = html if HEAD in html else swap(html, "<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + HEAD)
    base = new.split("\n")
    new = swap(new, "GezMLZ?source=outbound", "GezMLZ?source=inbound", v.get("apply", 9))
    for pat, text in ((r"<title>(.*?)</title>", v["title"] + " | 강한사람들"), (r'<meta property="og:title" content="(.*?)">', v["title"] + " | (주)강한사람들"),
                      (r'<meta property="og:description" content="(.*?)">', v["desc"]), (r'<meta name="description" content="(.*?)">', v["desc"])):
        old = one(pat, new, pat[:30])
        tag = pat.replace("(.*?)", "%s")
        new = swap(new, tag % old, tag % text)
    new = swap(new, '<p class="lead">' + v["greet"][0], '<p class="lead">' + v["greet"][1])
    new = swap(new, "'%s 제안서 보고 문의드립니다.'" % v["ask"], "'%s 제안서 보고 다시 문의드립니다.'" % v["ask"])
    new = swap(new, "./assets/apply.js?v=9", "./assets/apply.js?v=10")  # v8 부터 정식 주소(proposal-inbound-*)도 inbound 로 센다
    # 다른 페이지로 넘어가 신청해도 inbound 로 잡히게 내부 링크에 붙인다. 도착한 페이지에서는 assets/cta.js 가 이어받는다
    pages = len(re.findall(r'href="\./(?!assets/|favicon)', new))
    new = swap(new, "?client=1", "?client=1&source=inbound", pages)
    done = new.split("\n")
    diff = [i for i, (a, b) in enumerate(zip(base, done)) if a != b and a != b.replace("?client=1&source=inbound", "?client=1").replace("source=inbound", "source=outbound")]
    if len(base) != len(done) or len(diff) != 7 or "source=outbound" in new:
        fail("인바운드에서 바뀌면 안 되는 줄이 바뀜: %s %s" % (v["out"], diff))
    print("[복제] %s ← %s | 신청 링크 %d · 내부 링크 %d · 제목·설명 4줄 · 첫 인사 1줄 · 추적 2줄, 나머지 %d줄 동일" % (v["out"], v["from"], v.get("apply", 9), pages, len(base) - len([1 for a, b in zip(base, done) if a != b])))
    return new


def inbound_js(conf):
    """opus 없는 정식 주소를 포함해 ?source=inbound 로 연 제안서를 그 자리에서 재거래용으로 바꾸는 스크립트."""
    data = {k: {"title": v["title"] + " | 강한사람들", "from": v["greet"][0], "to": v["greet"][1]} for k, v in conf.items()}
    return INBOUND_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, indent=1))


INBOUND_JS = """/* tools/build_proposals.py 가 variants.json 의 inbound 문구로 만든다. 직접 고치지 않는다. */
(function () {
  if (new URLSearchParams(location.search).get('source') !== 'inbound') return;
  var m = /proposal(?:-opus)?-(final|hotdeal|agency|insta)(?:\\.html)?\\/?$/.exec(location.pathname);
  if (!m) return;
  var v = __DATA__[m[1]];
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
"""


V2_HOTDEAL = "proposal-hotdeal-v2.html"
PRICE = r"\d[\d,.]*만? ?원|\d+(?:\.\d+)?%|data-[pf]=\"\d+\"|팔로워 [\d.]+만"


def block(html, start, what):
    """start 정규식이 가리키는 details·section 한 덩어리의 (시작, 끝)."""
    ms = list(re.finditer(start, html))
    if len(ms) != 1:
        fail("%s: 블록이 %d개" % (what, len(ms)))
    at, tag, depth = ms[0].start(), re.match(r"<(\w+)", ms[0][0])[1], 0
    for m in re.finditer(r"<(/?)%s\b[^>]*>" % tag, html[at:]):
        depth += -1 if m[1] else 1
        if depth == 0:
            return at, at + m.end()
    fail(what + ": 닫는 태그 없음")


def hotdeal_v2(html, built):
    """핫딜 v2 는 문구를 손으로 고치는 파일이라 단가·할인율·팔로워 숫자만 공통 원본(으로 만든 핫딜 제안서) 값으로 맞춘다."""
    parts = [(r'<\w+[^>]* id="%s"[^>]*>' % i,) * 2 for i in ("c-hotdeal", "c-cafe", "c-thread", "c-blog", "c-press", "cafe-plus", "budget", "insta")]
    parts.append((r"<details[^>]*><summary><strong>기타 상품",) * 2)
    first = ""
    for a, b in parts:
        what = V2_HOTDEAL + " " + a
        i, j = block(built, a, what)
        src = re.sub(r'<p class="note pp-u">.*?</p>', "", built[i:j])  # v2 에서 뺀 막대 안내
        i, j = block(html, b, what)
        if 'id="insta"' in b:  # v2 는 접이식이라 제목 줄에 최저가가 하나 더 있다
            i = html.index("</summary>", i)
        new = iter(re.findall(PRICE, src))
        old = re.findall(PRICE, html[i:j])
        if len(old) != len(re.findall(PRICE, src)):
            fail(what + ": 숫자 개수가 공통 원본과 다름. 줄을 더하거나 뺐으면 v2 도 같이 고친다")
        html = html[:i] + re.sub(PRICE, lambda m: next(new), html[i:j]) + html[j:]
        first = first or re.search(PRICE, src)[0]
    i, j = block(html, r'<details[^>]* id="insta"[^>]*>', "insta")
    j = html.index("</summary>", i)
    low = min(re.findall(r'data-p="(\d+)"', html), key=int)
    html = html[:i] + re.sub(r"\d[\d,]*원~", "{:,}원~".format(int(low) * 10000), html[i:j]) + html[j:]
    # 첫 화면·공유 문구의 핫딜 시작가
    html, n = re.subn(r"(핫딜 1건 )\d[\d,]*원(?=부터)", lambda m: m[1] + first, html)
    if n != 3:
        fail("%s: 핫딜 시작가 자리 %d곳(3곳이어야 함)" % (V2_HOTDEAL, n))
    return html


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    conf = json.loads(read(PARTS / "variants.json"))
    src = read(SRC)
    print("[검산] %s (1칸 = 1건)\n%s" % (SRC.name, check_budget(split_main(src)[1]["budget"], conf["common"], "카페 바이럴 디럭스", 0)))
    for w in conf["common"]["banned_all"]:
        if w in src:
            fail("공통 원본에 폐지 문구: " + w)
    for what, part in (("계산기 블록", insta_fold(src)), ("계산기 스크립트", read(PARTS / "insta_calc.js")), ("계산기 스타일", read(PARTS / "calc.css"))):
        if src.count(part) != 1:
            fail("공통 원본의 %s 이 단가·할인율·calc 파일과 다름" % what)
    done = {v["out"]: build(src, conf["common"], v) for v in conf["variants"].values()}
    pool = dict(done, **{SRC.name: src})
    done.update((v["out"], inbound(pool[v["from"]], v)) for v in conf["inbound"].values())
    # 고객에게 보내는 정식 주소(opus 없는 이름). 이미 보낸 opus 주소도 같은 내용으로 계속 열린다
    done.update({name.replace("-opus", ""): html if HEAD in html else swap(html, "<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + HEAD)
                 for name, html in dict(done, **{SRC.name: src}).items()})
    done["assets/inbound.js"] = inbound_js(conf["inbound"])
    done[V2_HOTDEAL] = hotdeal_v2(read(ROOT / V2_HOTDEAL), done["proposal-hotdeal.html"])
    if SRC.name in done:
        fail("공통 원본은 덮어쓸 수 없음")
    for name, html in done.items():
        path = ROOT / name
        if "--check" in sys.argv[1:]:
            if not path.exists() or read(path) != html:
                fail(name + " 이 최신이 아님. python tools/build_proposals.py 를 실행")
            print("PASS", name)
        else:
            path.write_text(html, encoding="utf-8", newline="\n")
            print("생성", name, len(html))


if __name__ == "__main__":
    main()
