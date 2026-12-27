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


# 제안서 v2 4종: 예전 제안서에 5가지(첫 화면 1+1 한 줄, ?c= 업체 이름, 카페 무료 재발행, 담당자·회사, 재거래도 같은 글)만 바꾼다.
# 단가·할인율·구성은 예전 제안서 것이 그대로 들어온다. v2 파일을 직접 고치지 않는다
V2_HEAD = "<!-- 자동 생성 파일. 직접 고치지 않는다. %s 에서 tools/build_proposals.py 의 v2() 가 만든다 -->\n"
V2_ONE = "원고까지 맡기시면 카페, 핫딜, 블로그, 언론 PR은 전부 <em>1+1입니다.</em>"
V2 = {  # 첫 화면 한 줄 / ?c= 로 열 때 제목 두 줄(%s = 업체 이름) / 창 제목
    "final": (V2_ONE, "%s 글은", "이런 식으로 올라갑니다.", "마케팅 제안 | 강한사람들"),
    "agency": (V2_ONE, "%s 고객사 글은", "이런 식으로 올라갑니다.", "고객사용 채널·단가 | 강한사람들"),
    "hotdeal": ("핫딜 1건 맡기시면 카페 핫딜 1건을 더 올려 드립니다.", "%s 핫딜 글은", "이런 식으로 올라갑니다.", "핫딜 제안 | 강한사람들"),
    "insta": ("한 곳만 하셔도 스토리나 하이라이트 중 하나를 더 드립니다.", "%s 게시물은", "이런 식으로 올라갑니다.", "인스타 제안 | 그느드컴퍼니"),
}
V2_CSS = """/* v2: 첫 화면 한 줄, 업체 링크를 푸는 동안 가림, 실적 칸·명함 1장 */
.o1{margin-top:16px;font-size:clamp(16px,1.45vw,20.5px);font-weight:800;letter-spacing:-.03em;line-height:1.4}.o1 em{margin-right:4px;padding:1px 8px;border-radius:6px;background:var(--free);font-style:normal}.o1 small{font-size:.8em;font-weight:600;color:var(--mid);white-space:nowrap}
.wait .hero .hg{visibility:hidden}.facts{grid-template-columns:minmax(0,1fr)}.bc{grid-template-columns:minmax(0,520px)}
@media (max-width:700px){.o1{margin-top:12px}.bc{grid-template-columns:minmax(0,1fr)}.ic-l label{gap:0 9px;padding:9px 11px 9px 10px}.ic-n strong,.ic-n span{text-wrap:balance}}
</style>
<script>if(/[?&]c=[\\w-]{22}(&|$)/.test(location.search)){document.documentElement.classList.add('wait');setTimeout(function(){document.documentElement.classList.remove('wait')},1500)}</script>
"""
# 목차 칸이 6~7개인 핫딜·인스타는 휴대폰에서 끝 칸이 잘리지 않게 한 화면에 다 넣는다
V2_TOC = """@media (max-width:700px){.toc{padding:0 9px}.toc a{flex:auto;justify-content:center;padding:0 1px;font-size:min(14px,3.35vw);letter-spacing:-.05em;word-spacing:-.08em}.toc a+a{background:linear-gradient(var(--line),var(--line)) 0 50%/1px 12px no-repeat}}
"""
V2_SLOT = """
  /* 업체별 링크: 이름이 그 업체일 때만 준비한 예시를 보여 주고, 다른 이름을 적으면 기본 예시로 돌아간다 */
  var mine = null, base = {};
  $('.slot').forEach(function (l) { base[l.dataset.s] = [l.querySelector('.hit strong').innerHTML, l.querySelector('.hit>span').textContent]; });
  function slotText(n) {
    if (!mine) return;
    $('.slot').forEach(function (l) {
      var k = l.dataset.s, x = n === mine.n && mine.x && mine.x[k], a = l.querySelector('.hit strong'), b = l.querySelector('.hit>span');
      if (x) { a.textContent = x[0]; b.textContent = x[1]; }
      else { a.innerHTML = base[k][0]; b.textContent = base[k][1]; }
    });
  }
"""
V2_NAMED = """  /* 업체별 링크(?c=무작위 코드): 코드로 파일 이름과 열쇠를 만들어 푼다. 없거나 틀리면 기본 화면 그대로다.
     업체 이름(n)·상품(i)·예시 글(x), 대행사는 고객사 브랜드(b)까지만 쓴다 */
  (function () {
    var root = document.documentElement, c = new URLSearchParams(location.search).get('c') || '';
    function done() { root.classList.remove('wait'); }
    if (!/^[\\w-]{22}$/.test(c) || !window.crypto || !crypto.subtle || !window.fetch) return done();
    function sha(t) { return crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)); }
    function raw(b) { return Uint8Array.from(atob(b), function (x) { return x.charCodeAt(0); }); }
    Promise.all([sha('id:' + c), sha('key:' + c)]).then(function (h) {
      var f = [].map.call(new Uint8Array(h[0]).slice(0, 16), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      return Promise.all([fetch('./assets/for/' + f + '.txt').then(function (r) { if (!r.ok) throw 0; return r.text(); }), crypto.subtle.importKey('raw', h[1], 'AES-GCM', false, ['decrypt'])]);
    }).then(function (v) {
      var d = raw(v[0].trim());
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: d.slice(0, 12) }, v[1], d.slice(12));
    }).then(function (b) {
      var p = JSON.parse(new TextDecoder().decode(b)), h = document.querySelector('.hero h1');
      if (!p.n) return;
      document.title = p.n + ' @TITLE@';
      h.textContent = '@ONE@'.replace('%s', function () { return @NAME@; }) + ' '; h.appendChild(document.createElement('br')); h.appendChild(document.createTextNode('@TWO@'));
@FILL@
    }).catch(function () {}).then(done);
  })();

"""
V2_FILL = """      mine = p; brand.value = p.n; paint(); from(); stop(); fill(); iall(true);"""
V2_FILL_HOTDEAL = "      document.querySelector('.hero .lead').remove();\n" + V2_FILL  # 업체 이름으로 열 때는 첫 줄을 뺀다
V2_FILL_AGENCY = """      if (p.b) { mine = { n: p.b, x: p.x }; brand.value = p.b; paint(); from(); stop(); fill(); iall(true); }"""
V2_SOURCE = """<script>/* 주소의 source 를 신청 버튼과 안쪽 링크에 넣는다. 화면 글과 창 제목은 바꾸지 않는다 */
(function () {
  var s = new URLSearchParams(location.search).get('source');
  if (!/^[\\w-]+$/.test(s || '')) return;
  [].forEach.call(document.querySelectorAll('a[href]'), function (a) {
    var h = a.getAttribute('href');
    if (h.indexOf('tally.so/r/GezMLZ') > -1) a.setAttribute('href', h.replace(/([?&]source=)[\\w-]+/, '$1' + s));
    else if (/^\\.\\/[\\w-]*\\?/.test(h) && h.indexOf('source=') < 0) a.setAttribute('href', h.replace(/(#|$)/, '&source=' + s + '$1'));
  });
})();</script>"""


def v2(html, kind):
    one_line, one_h, two_h, title = V2[kind]
    insta, agency = kind == "insta", kind == "agency"

    def cut(pattern, what):  # 한 곳만 있어야 지운다
        nonlocal html
        html, n = re.subn(pattern, "", html, flags=re.S)
        if n != 1:
            fail("v2 %s: %s %d곳(1곳이어야 함)" % (kind, what, n))

    def put(old, new):
        nonlocal html
        html = swap(html, old, new)

    put(HEAD, V2_HEAD % ("proposal-%s.html" % kind))
    put("</style>\n</head>", (V2_TOC + V2_CSS if kind in ("hotdeal", "insta") else V2_CSS) + "</head>")
    # 1. 첫 화면 한 줄
    head, rest = html.split('<section class="hero"', 1)
    html = head + '<section class="hero"' + rest.replace('  <div class="btns">', '  <p class="o1">%s</p>\n  <div class="btns">' % one_line, 1)
    # 2. 업체 이름으로 열기
    put("  function name() {", V2_SLOT.lstrip("\n") + "\n  function name() {")
    put("    $('[data-b]').forEach", "    slotText(n);\n    $('[data-b]').forEach")
    js = V2_NAMED.replace("@TITLE@", title).replace("@ONE@", one_h).replace("@TWO@", two_h)
    js = js.replace("@NAME@", "p.n" if agency else "p.n + (p.i ? ' ' + p.i : '')").replace("@FILL@", V2_FILL_AGENCY if agency else (V2_FILL_HOTDEAL if kind == "hotdeal" else V2_FILL))
    put("  /* 목차: 화면 위에서 35%", js + "  /* 목차: 화면 위에서 35%")
    # 3. A/S 는 카페 '1개월 안 무료 재발행'만. 조건은 상담에서 안내한다
    put("<small>디럭스부터 · 무료 글은 A/S 제외</small>", "<small>디럭스부터</small>")
    put(" 무료로 올린 글은 A/S 대상에서 제외됩니다", "")
    put("플레이스 캡처·링크가 들어가고, 링크가 있어도 A/S 됩니다.", "플레이스 캡처·링크가 들어갑니다.")
    put("1개월 안에 삭제되면 1회 무료로 다시 올려 드립니다.", "삭제된 글은 1개월 안 무료 재발행입니다.")
    if "카페 글은 1개월 안에 지워지면 1번 다시 올립니다." in html:
        put("카페 글은 1개월 안에 지워지면 1번 다시 올립니다.", "카페 글은 1개월 안 무료 재발행입니다.")
    elif not insta:
        fail("v2 %s: 진행 순서의 A/S 문장 없음" % kind)
    put("<p>1개월 안에 삭제된 글은 같은 원고로 1회 무료로 다시 올려 드립니다.</p>", "<p>네. 1개월 안 무료 재발행입니다. 조건은 상담에서 안내합니다.</p>")
    cut(r"<p>1\+1로 더 올린 글과 링크를 따로 넣은 카페 바이럴 글은 A/S 대상에서.*?</p>", "카페 A/S 조건")
    cut(r"<details><summary>핫딜 글이 삭제되면요\?</summary>.*?</details>", "핫딜 A/S 문답")
    cut(r"<details><summary>커뮤니티 일반 배포, 스레드, 블로그도 A/S가 되나요\?</summary>.*?</details>", "일반 배포 A/S 문답")
    if insta:
        cut(r"<details><summary>올린 게시물이 삭제되면요\?</summary>.*?</details>", "인스타 재게시 문답")
    if agency:
        html = swap(html, "카페 글은 1개월 안에 지워지면 1번 무료로 다시 올립니다.", "카페 글은 1개월 안 무료 재발행입니다.", 2)
        put("지워진 카페 글은 1개월 동안 무료 재발행.", "지워진 카페 글은 1개월 안 무료 재발행.")
        put('<p class="pr">1개월 동안 무료 재발행</p>', '<p class="pr">1개월 안 무료 재발행</p>')
        put(" 1+1로 더 올린 글과 링크를 따로 넣은 글은 제외됩니다.</p>", " 조건은 상담에서 안내합니다.</p>")
        cut(r'<p class="ln"><a href="#as-table">상품별 A/S 조건 ↓</a></p>', "A/S 조건 링크")
    # 4. 크몽 실적 없이, 담당자 1명과 회사 이름
    cut(r' <div class="fa r"><h2>크몽 거래 실적</h2>.*?</dl></div>\n', "크몽 실적")
    put('aria-label="거래 실적과 채널 규모"', 'aria-label="채널 규모"')
    cut(r' <figure class="bc-%s">.*?</figure>\n' % ("j" if insta else "p"), "다른 담당자 명함")
    put("(주)강한사람들 · 그느드컴퍼니<br>", "그느드컴퍼니<br>" if insta else "(주)강한사람들<br>")
    if insta:
        put('<div class="w"><strong>강한사람들</strong>', '<div class="w"><strong>그느드컴퍼니</strong>')
        put("| 강한사람들</title>", "| 그느드컴퍼니</title>")
        put('og:site_name" content="(주)강한사람들"', 'og:site_name" content="그느드컴퍼니"')
        put('| (주)강한사람들">', '| 그느드컴퍼니">')
    put("assets/og-mint.png", "assets/og-%s-v2.png" % kind)  # og-mint 에는 두 회사 이름이 같이 있다
    # 5. inbound·outbound 는 같은 글, source 는 신청 출처로만
    put('<script src="./assets/inbound.js?v=1"></script>', V2_SOURCE)
    # 6. 말투 확정표: 번호(n)마다 지금 문장 -> 바꿀 문장. 개수가 다르면 멈춘다
    for t in json.loads(read(PARTS / "v2_copy.json")):
        if kind in t["count"]:
            html = swap(html, t["old"], t["new"], t["count"][kind])
    for w in ("크몽", "1회 무료로 다시", "A/S 대상", "A/S 제외", "SPIN = true"):
        if w in html:
            fail("v2 %s: 남으면 안 되는 문구 %s" % (kind, w))
    return html


# 정식 주소 4종(proposal-final|hotdeal|agency|insta.html)만 따로 정리한다(2026-12-28 대표 확정). opus·인바운드·v2 는 그대로다.
# 단가·패키지·계산기·사례는 공통 원본 것이 그대로 들어온다
FINAL_AS = "1개월 안에 지워지면 무료로 다시 올려 드립니다"
FINAL = {  # 첫 화면 큰 글씨 / 부제 / 큰 글씨 크기(1060px 이하, 1061px 이상) / 회사 이름(창 제목, 공유 미리보기)
    "final": ("1+1", "카페 · 핫딜 · 블로그 · 기사까지&nbsp;— 검색했을 때 보여야 팔립니다.", ("clamp(72px,24vw,112px)", "min(150px,24vw - 136px)"), "강한사람들", "(주)강한사람들"),
    "hotdeal": ("핫딜 1+1", "1건부터 바로, 특가 잡았을&nbsp;때 반응부터 당겨 드립니다.", ("clamp(min(66px,17vw),9vw,100px)", "min(128px,22vw - 135px)"), "강한사람들", "(주)강한사람들"),
    "agency": ("전부 1+1", "카페 · 핫딜 · 블로그 · 기사, 제안서에&nbsp;넣으실 물량이 2배 됩니다.", ("clamp(min(66px,17vw),9vw,100px)", "min(128px,22vw - 135px)"), "강한사람들", "(주)강한사람들"),
    "insta": ("221만 팔로워", "팔로워가 클수록 반응이 다릅니다. 스토리/하이라이트 1회 무료.", ("clamp(min(60px,15.2vw),8vw,84px)", "min(106px,15.3vw - 92px)"), "그느드컴퍼니", "그느드컴퍼니"),
}
FINAL_NOAS = "1+1로 더 올린 무료 글과 링크를 따로 넣은 카페 바이럴 글은 A/S 대상에서 제외됩니다"
FINAL_WHEN = {  # 단가를 누르기 전에도 보이는 글: 채널 규모 / 이럴 때 / 1+1 로 더 주는 것 / 조건(2026-12-28 대표 지시로 5칸 복원)
    "cafe": ("네이버 카페 3,000개+", "검색해도 후기가 안 나올 때", "다른 카페에 1건 더", "질문·후기·정보형"),
    "hotdeal": ("핫딜 채널 160개+", "특가 걸고 빨리 팔아야 할 때", "카페 핫딜 1건 더", "1건부터 가능 · 온라인 판매 페이지 필요"),
    "thread": ("1~3단계", "브랜드가 아직 덜 알려졌을 때", "일반 스레드 1건 더", "1단계 일반 · 3단계 파워"),
    "blog": ("계정 등급 4종", "검색해도 블로그 글이 없을 때", "스레드 1건 더", "글 제목으로 검색되는 상품 · 키워드 상위노출은 별도"),
    "press": ("116개 매체", "회사 기사가 하나도 없을 때", "블로그 1건 더", "기사로 낼 소식 필요 · 송출 확인 후 정산"),
}
FINAL_H2 = {  # 구역 큰 제목: 원래 제목 -> 짧은 이름(2026-12-28 대표 지시)
    "all": [("팔로워 합쳐 221만, <br>인스타 8곳에 올립니다.", "인스타 8곳 · 팔로워&nbsp;221만")],
    "final": [("카페 글 한 건에 <br>13,000원부터입니다.", "채널별 단가 · 1+1"), ("쓸 만한 사진이 없으면 <br>촬영부터 합니다.", "기획 · 촬영 · 제작"),
              ("예산별로 <br>이렇게 넣습니다.", "예산별 추천 구성"), ("업종별로 <br>실제 올린 글입니다.", "실제 진행 사례")],
    "hotdeal": [("핫딜은 1건부터 <br>바로 시작합니다.", "핫딜 단가 · 1건부터&nbsp;1+1"), ("쓸 만한 사진이 없으면 <br>촬영부터 합니다.", "기획 · 촬영 · 제작"),
                ("핫딜 위주로, <br>예산별로 이렇게 넣습니다.", "핫딜 예산별 구성"), ("업종별로 <br>실제 올린 글입니다.", "실제 진행 사례")],
    "agency": [("견적서에 바로 넣으실 <br>채널별 단가입니다.", "대행사 견적 단가 · 전부&nbsp;1+1"), ("글 삭제, 보고서, 원고 수정. <br>이렇게 처리합니다.", "A/S · 보고서 · 수정&nbsp;기준"),
               ("고객사 사진이 없으면 <br>촬영부터 합니다.", "기획 · 촬영 · 제작"), ("맡고 계신 브랜드에 <br>예산별로 이렇게 넣습니다.", "예산별 추천 구성"),
               ("맡고 계신 업종으로 <br>실제 올린 글입니다.", "실제 진행 사례")],
    "insta": [("쓸 만한 사진이 없으면 <br>촬영부터 합니다.", "기획 · 촬영 · 제작"), ("인스타 보고 검색했을 때 <br>나올 글도 올립니다.", "검색 채널 단가 · 1+1"),
              ("인스타 여러 곳에 같이 올리면 <br>최대 20% 할인됩니다.", "인스타 묶음 할인 · 최대&nbsp;20%"), ("업종별로 <br>실제 올린 글입니다.", "실제 진행 사례")],
}
FINAL_LINES = {  # 단가를 눌렀을 때: (1+1 조건, 짧은 줄, 남길 링크)
    "cafe": ("디럭스부터 1건마다 다른 카페에 1건 더",
             ["최소 10건", "50건 10% · 100건 15% · 200건 20% 할인", "질문형 · 후기형 · 정보형 진행", "원고 수정 2회까지 무료",
              "24시간 내 댓글 · 쪽지 답장 가능", "금융·법률·병의원 등은 30,000원부터", FINAL_NOAS],
             ["카페 3,000개+ 리스트", "진행 사례"]),
    "hotdeal": ("1건마다 카페 핫딜 1건 더", ["1건부터 가능", "원고 포함", "카페 · 커뮤니티 160곳+ 중 선택", "온라인 판매 페이지만 있으면 진행"],
                ["핫딜 160곳+ 단가표", "진행 사례"]),
    "thread": ("파워 스레드 1건마다 일반 스레드 1건 더", ["1단계 최소 10건", "1단계 30건 10% · 50건 15% · 100건 20% 할인", "주말 · 야간 발행 건당 +10,000원", "원고는 발행 3일 전까지 전달"],
               ["단가·옵션", "진행 사례"]),
    "blog": ("블로그 1건마다 스레드 1건 더 (원고 포함)", ["사진 4장 · 300자 이상", "하루 5건부터 나눠 발행", "글 제목으로 검색되는 상품"], ["단가 상세", "진행 사례"]),
    "press": ("기사 1건마다 블로그 1건 더", ["수상 · 신제품 출시 · 이벤트 소식으로 진행", "원고 먼저 확인 후 송출", "송출 확인 후 정산"], ["116개 매체 단가표", "진행 사례"]),
}
# 인스타 8곳에 보일 게시물(2026-12-28 대표 지시: 잘 나온 것만 1~3개). 제목·수치는 레퍼런스 인스타 탭 파일에서 그대로 읽는다.
# 고른 기준: 공유 5천 이상을 많은 순서로 3개까지. old = 레퍼런스 파일에 더 센 글이 없어 남긴 기존 글
FINAL_IG = {
    "일상의 모든것": ["DTSSmg4lbe_", "DJak_0ssaV8", "DIkqheopTwz"],
    "남녀생활백서": ["DU0CAMtgRPO", "DU19jGHjOCt", "DUXYnueDMD2"],
    "여행, 여기서 행복할 것": ["old:DAvHUUgyztI", "old:DAQXxdEybHB", "DJI-3o-NXUV"],
    "이슈포인트": ["DUpFkv-DdhZ", "DUm1Y6YijvM", "DVAQu5VjfYC"],
    "오늘밥뭐먹을래": ["DWQg4i_DZxi", "DIfg8AwvBDC"],
    "일상기록": ["DTwwvJ0E4u7", "DTughB5kyEL", "DT2BIzclPgD"],
    "꽃분이": ["DUmgx-SlD9s", "DTzw9EniKUt"],
    "먹을까": ["old:Df3fZAYGkPq", "DJavOAjOK0W"],
}

IG_SHOW = ["조회", "공유", "저장", "좋아요", "댓글"]  # references 인스타 탭과 같은 기준: 이 순서로 있는 숫자 2개만


def insta_picks(html):
    """인스타 8곳 카드 안의 게시물 목록을 FINAL_IG 로 바꾼다. 파일에 없는 글이나 다른 계정 글이면 멈춘다."""
    pool = {re.search(r"/(?:p|reel)/([\w-]+)", x["url"])[1]: x for x in json.loads(read(ROOT / "assets" / "insta_pis_public.json"))["items"]}
    cards = re.findall(r'<details class="ig">.*?</details>', html, re.S)
    if len(cards) != len(FINAL_IG):
        fail("인스타 카드 %d개(기대 %d개)" % (len(cards), len(FINAL_IG)))
    for card in cards:
        name = one(r"<strong>(.*?) <em>", card, "인스타 카드 이름")
        rows = []
        for code in FINAL_IG[name]:
            if code.startswith("old:"):
                rows.append(one(r'<li><a href="[^"]*/%s/"(?:(?!</li>).)*</li>' % re.escape(code[4:]), card, name + " 기존 글"))
                continue
            x = pool.get(code)
            if not x or x["channel"] != re.sub(r"[ ,]", "", name):
                fail("인스타 레퍼런스에 없는 글: %s %s" % (name, code))
            rows.append('<li><a href="%s" target="_blank" rel="noopener"><b>%s</b><span>%s</span><i aria-hidden="true">↗</i></a></li>' % (
                x["url"].split("?")[0], x["title"].replace("&", "&amp;"), " · ".join([b for k in IG_SHOW for b in x["badges"] if b.startswith(k + " ")][:2])))
        html = swap(html, card, re.sub(r'<ul class="ig-g">.*?</ul>', lambda m: '<ul class="ig-g pk">%s</ul>' % "".join(rows), card, flags=re.S))
    return html


FINAL_CSS = """/* 정식 제안서: 첫 화면 1+1, 업체 링크를 푸는 동안 가림, 채널 규모·명함 1장 */
.hero h1 em{display:inline-block;padding:.06em .2em .1em;border-radius:.16em;background:var(--free);font-size:@SIZE@;font-style:normal;white-space:nowrap;font-weight:850;letter-spacing:-.06em;line-height:1}
.hero h1 .n1{display:block;margin-bottom:.5em;font-size:clamp(25px,2.6vw,40px);line-height:1.25;overflow-wrap:anywhere}.hero h1 .n1 span{display:block}.hero .lead,.hero .meet{text-wrap:balance}
.hero .lead{margin-top:26px;color:var(--ink);font-size:clamp(20px,1.8vw,27px);font-weight:700;letter-spacing:-.035em;line-height:1.45}
.wait .hero .hg{visibility:hidden}.facts{grid-template-columns:minmax(0,1fr)}.bc{grid-template-columns:minmax(0,520px)}
/* 첫 화면: 글과 예시 화면을 같은 바탕에 올리고 큰 글씨 -> 부제 -> 버튼 -> 예시 화면 순서로 읽히게 한다 */
.hero{background:radial-gradient(60% 90% at 82% 46%,#C9D5FF 0,rgba(201,213,255,0) 72%),linear-gradient(180deg,#EDF1FF,#F6F8FF)}
.hero .hg{padding-bottom:clamp(28px,3vw,44px)}.hero .small{color:#3D4459}
.hero .sim{border-color:#C3CEF7;box-shadow:0 34px 70px -30px rgba(13,27,107,.5)}
@media (min-width:1061px){
 .hero .hg{gap:clamp(40px,4.4vw,64px);padding-top:32px}.hero h1 em{font-size:@WIDE@}
 .hero .lead{margin-top:28px;font-size:min(34px,2.36vw);font-weight:750;line-height:1.36}
 .hero .btns{margin-top:30px}.hero .btns .b{min-height:62px;font-size:19px}.hero .btns+.small{margin-top:20px}
 .hero .is-c{height:192px}
}
@media (max-width:700px){
 .bc{grid-template-columns:minmax(0,1fr)}.hero .hg{padding-top:18px;gap:18px}.hero .lead{margin-top:14px;font-size:21px;line-height:1.38}
 .hero .btns{margin-top:16px}.hero .btns+.small{margin-top:12px}.hero .small{font-size:13.5px;line-height:1.5;letter-spacing:-.03em}
 .hero .sim{padding:11px}.hero .st{margin-bottom:9px;padding:4px}.hero .st button{min-height:44px}.hero .q{height:52px}.hero .eg,.hero .is-eg{margin-top:6px}.hero .sws,.hero .is-sws{margin:6px 0 8px}
}
/* 인스타 8곳 대표 게시물: 제목 + 반응 수치 */
.ig-g.pk a{grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:10px 16px}.ig-g.pk b{grid-area:1/1;padding:0;background:none;color:var(--ink);font-size:16px;text-align:left}
.ig-g.pk span{grid-area:2/1;color:var(--blue);font-size:15px}.ig-g.pk i{grid-area:1/2/3/3}
</style>
<script>if(/[?&]c=[\\w-]{22}(&|$)/.test(location.search)){document.documentElement.classList.add('wait');setTimeout(function(){document.documentElement.classList.remove('wait')},1500)}</script>
"""


def final(html, kind):
    big, lead, size, firm, corp = FINAL[kind]
    insta, agency = kind == "insta", kind == "agency"

    def put(old, new, count=1):
        nonlocal html
        html = swap(html, old, new, count)

    def sub(pattern, new, what, text=None):
        got, n = re.subn(pattern, lambda m: new, html if text is None else text, flags=re.S)
        if n != 1:
            fail("정식 제안서: %s %d곳(1곳이어야 함)" % (what, n))
        return got

    # 첫 화면
    html = sub(r'  <h1>.*?</h1>\n  <p class="lead">.*?</p>', '  <h1><em>%s</em></h1>\n  <p class="lead">%s</p>' % (big, lead), "첫 화면 제목")
    html = sub(r"<title>[^<]*</title>", "<title>%s | %s</title>" % (big, firm), "창 제목")
    html = sub(r'og:title" content="[^"]*"', 'og:title" content="%s | %s"' % (big, corp), "공유 제목")
    # 설명 글은 첫 화면 부제와 같다. 통합은 부제만 쓴다(2026-12-28 대표 승인)
    note = lead.replace("&nbsp;", " ") + {"final": "", "insta": " 기획·원고 샘플 1건은 무료입니다."}.get(kind, " 원고 샘플 1건은 무료입니다.")
    html = sub(r'name="description" content="[^"]*"', 'name="description" content="%s"' % note, "설명")
    html = sub(r'og:description" content="[^"]*"', 'og:description" content="%s"' % note, "공유 설명")
    if kind == "hotdeal":  # 다른 제안서와 같은 순서: 상품 단가 -> 인스타·촬영 -> 예산별 패키지 -> 진행 사례
        move = one(r'(<section class="s" id="insta">.*?</section>\n\n<section class="s" data-toc="insta">.*?</section>\n\n)', html, "핫딜 인스타·촬영")
        put(move, "")
        put('<section class="bud" id="budget">', move + '<section class="bud" id="budget">')
        put('<section class="w" data-toc="terms" aria-label="거래 실적', '<section class="w" data-toc="cases" aria-label="거래 실적')
        link = '<a href="#insta"><span>인스타·촬영</span></a>'
        put(link, "")
        put('<a href="#budget"><span>예산별 패키지</span></a>', link + '<a href="#budget"><span>예산별 패키지</span></a>')
    if insta:  # 메일을 보내는 회사 이름과 맞춘다
        put('<div class="w"><strong>강한사람들</strong>', '<div class="w"><strong>그느드컴퍼니</strong>')
        put('og:site_name" content="(주)강한사람들"', 'og:site_name" content="그느드컴퍼니"')
        put("(주)강한사람들 · 그느드컴퍼니<br>", "그느드컴퍼니<br>")
        put("assets/og-mint.png", "assets/og-insta-v2.png")  # 그느드컴퍼니 이름만 있는 공유 이미지(2026-12-28 대표 승인)
    html = sub(r'<p class="small meet">.*?</p>', '<p class="small meet">직접 만나 뵙고, 실제 사례와 채널·예산을 한&nbsp;번에 정리해 드립니다. <span>(수도권 대면 · 지방 화상)</span></p>', "버튼 아래 문구")
    put(" · 계약 의무 없음</p>", " · 계약&nbsp;의무&nbsp;없음</p>")  # 휴대폰에서 끝 단어만 떨어지지 않게
    # 미리보기는 처음부터 채워 둔다
    html = sub(r"(?:  var slots = [^\n]*\n  if \(!slots\) halted = true;\n  else if|  if) \(still\) fill\(\);\n  else if [^\n]*\n  else new Inter[^\n]*\n", "  fill();\n", "네이버 미리보기")
    html = sub(r"  if \(still\) iall\(true\);\n  else if [^\n]*\n  else new Inter[^\n]*'\.is-g'\)\);\n", "  iall(true);\n", "인스타 미리보기")
    # 업체 이름으로 열기(?c=). 푸는 방식은 v2 와 같고 제목만 1+1 위에 얹는다
    put("</style>\n</head>", (V2_TOC if kind in ("hotdeal", "insta") else "") + FINAL_CSS.replace("@SIZE@", size[0]).replace("@WIDE@", size[1]) + "</head>")
    put("  function name() {", V2_SLOT.lstrip("\n") + "\n  function name() {")
    put("    $('[data-b]').forEach", "    slotText(n);\n    $('[data-b]').forEach")
    js = sub(r"      h\.textContent = [^\n]*\n", """      var t = document.createElement('span'); t.className = 'n1'; t.textContent = @NAME@ + '@ONE@ ';
      var u = document.createElement('span'); u.textContent = '이런 식으로 올라갑니다.'; t.appendChild(u); h.insertBefore(t, h.firstChild);
""", "업체 이름 제목", V2_NAMED)
    js = js.replace("@TITLE@", V2[kind][3]).replace("@ONE@", V2[kind][1].replace("%s", "")).replace("@FILL@", V2_FILL_AGENCY if agency else V2_FILL)
    js = js.replace("@NAME@", "p.n" if agency else "p.n + (p.i ? ' ' + p.i : '')")  # 대행사는 대행사 이름만 제목에, 미리보기에는 고객사 브랜드
    put("  /* 목차: 화면 위에서 35%", js + "  /* 목차: 화면 위에서 35%")
    # 신청 출처: 아웃바운드·인바운드가 같은 화면을 보고 source 만 신청서로 넘긴다
    put('<script src="./assets/inbound.js?v=1"></script>', V2_SOURCE)

    # 구역 큰 제목은 짧은 이름만. 인스타 윗줄 설명은 뺀다
    for old, new in FINAL_H2["all"] + FINAL_H2[kind]:
        put("<h2>%s</h2>" % old, "<h2>%s</h2>" % new)
    put(' <p class="br">브랜드를 아직 모르는 분들은 인스타에서 먼저 만납니다.</p>\n', "")
    put('위 제목의 "합쳐 221만"과 일치', '위 제목의 "팔로워 221만"과 일치')

    # 단가 목록: 겉은 채널(규모)·이럴 때·대표 단가·1+1 무료 추가·조건 5칸, 안은 표와 짧은 줄
    for cid, (plus, lines, links) in FINAL_LINES.items():
        row = old = one(r'(<details(?: open)? class="fd ch" id="c-%s">.*?</details>)' % cid, html, cid)
        name, price = one(r"<summary><strong>([^<]+)<small>", row, cid + " 이름"), one(r'<span class="c-p"><b>([^<]+)</b>', row, cid + " 대표 단가")
        row = sub(r"<summary>.*?</summary>", '<summary><strong>%s<small>%s</small></strong><span class="c-w" data-l="이럴 때">%s</span><span class="c-p"><b>%s</b></span><span class="c-f"><mark><b>1+1</b>%s</mark></span><span class="c-c" data-l="조건"><i>%s</i></span></summary>' % ((name,) + FINAL_WHEN[cid][:2] + (price,) + FINAL_WHEN[cid][2:]), cid + " 겉", row)
        row = re.sub(r"<caption>.*?</caption>", "", row).replace(" · 1+1 없음</small>", "</small>")
        row = sub(r'<div class="plus">.*?</div>', '<div class="plus"><b>1+1</b><span>%s</span></div>' % plus, cid + " 1+1", row)
        row = sub(r"<ul>.*?</ul>", "<ul>%s</ul>" % "".join("<li>%s</li>" % x for x in lines), cid + " 줄", row)
        got = re.findall(r'<a [^>]*>[^<]*</a>', one(r'<p class="ln">(.*?)</p>', row, cid + " 링크"))
        keep = [a for a in got if re.sub(r"<[^>]+>| ↗", "", a) in links]
        if len(keep) != len(links):
            fail("정식 제안서: %s 링크 %d개" % (cid, len(keep)))
        row = sub(r'<p class="ln">.*?</p>', '<p class="ln">%s</p>' % "".join(keep), cid + " 링크", row)
        row = re.sub(r'<div class="cx">.*?</ol></div>', "", row, flags=re.S)
        html = html.replace(old, row.replace("<details open ", "<details ", 1))
    html = sub(r'<div class="fds chs"><details class="fd ch"', '<div class="fds chs"><details open class="fd ch"', "첫 상품 열기")  # 맨 앞 상품 하나만 열린 채로 시작한다
    if agency:  # 1+1 조건은 각 상품을 눌렀을 때 나온다
        put("<span>카페 스탠다드와 스레드 1·2단계는 1+1이 없습니다.</span>", "")

    html = insta_picks(html)

    # 카페 글 A/S 는 한 줄 + 제외 조건 한 줄
    put("플레이스 캡처·링크가 들어가고, 링크가 있어도 A/S 됩니다.", "플레이스 캡처·링크가 들어갑니다.")
    put("1개월 안에 삭제되면 1회 무료로 다시 올려 드립니다.", FINAL_AS + ".")
    put(" 2단계 전환형은 글을 수정한 뒤 카페에서 삭제되는 경우도 있습니다.", "")
    if not insta:  # 인스타 제안서의 진행 순서에는 카페 A/S 문장이 없다
        put("카페 글은 1개월 안에 지워지면 1번 다시 올립니다.", "카페 글은 " + FINAL_AS + ".")
    if agency:
        put('<p class="pr">1개월 동안 무료 재발행</p><p>카페 글이 지워지면 같은 원고로 다시 올립니다. 1+1로 더 올린 글과 링크를 따로 넣은 글은 제외됩니다.</p>',
            '<p class="pr">1개월 안에는 무료</p><p>카페 글은 %s. %s.</p>' % (FINAL_AS, FINAL_NOAS))
    html = sub(r"<p>1개월 안에 삭제된 글은 같은 원고로 1회 무료로 다시 올려 드립니다\.</p><p>1\+1로 더 올린 글과.*?</p>", "<p>%s.</p><p>%s.</p>" % (FINAL_AS, FINAL_NOAS), "카페 A/S 문답")
    # 크몽 실적과 다른 담당자 명함(인스타는 박지현, 나머지는 장지선 1장)
    html = sub(r' <div class="fa r"><h2>크몽 거래 실적</h2>.*?</dl></div>\n', "", "크몽 실적")
    put('aria-label="거래 실적과 채널 규모"', 'aria-label="채널 규모"')
    html = sub(r' <figure class="bc-%s">.*?</figure>\n' % ("j" if insta else "p"), "", "다른 담당자 명함")
    for w in ("크몽", "VIP", "장지선" if insta else "박지현", "양해", "후기가 없다면", "약속해 드리기", "A/S 제외", "1회 무료로 다시", "@NAME@", "@ONE@", "@SIZE@", "@WIDE@", "@FILL@"):
        if w in html:
            fail("정식 제안서: 남으면 안 되는 문구 " + w)
    if insta and "강한사람들" in re.sub(r"<!--.*?-->", "", html, flags=re.S):
        fail("정식 제안서: 인스타에 강한사람들 이름이 남음")
    if "#&#8288;내돈내산" not in html:
        fail("정식 제안서: #내돈내산 이 없음")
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
    done.update({"proposal-%s-v2.html" % k: v2(done["proposal-%s.html" % k], k) for k in V2})
    # v2 는 정리 전 화면에서 만들기 때문에 정식 4종은 맨 끝에 정리한다
    done.update({"proposal-%s.html" % k: final(done["proposal-%s.html" % k], k) for k in FINAL})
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
