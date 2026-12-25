# -*- coding: utf-8 -*-
"""업종·상품별 웹 제안서 생성기. 공통 원본 1개(proposal-opus-final.html)에서 만든다.

    python tools/build_proposals.py          -> 제안서 생성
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


def check_budget(part, price):
    """예산별 신청·무료·총 건수, 정가, 혜택률을 단가로 다시 계산해 대조한다."""
    packs = re.findall(r'<div class="pp".*?</ul></div>', part, re.S)
    if len(packs) != 4:
        fail("예산 구성 %d개(기대 4개)" % len(packs))
    for p in packs:
        won = int(one(r"<h3>(\d+)만 원", p, "예산"))
        rows = re.findall(r"<strong>(.*?)</strong><span>(\d+)건(?: <b>\+ (.*?) 무료 (\d+)건</b>)?</span></div>\{\{cells (\d+) (\d+)\}\}", p)
        if len(rows) != p.count("<li>"):
            fail("%d만 원 줄 형식 오류" % won)
        paid = sum(int(r[1]) for r in rows)
        free = sum(int(r[3] or 0) for r in rows)
        total = sum(int(n) * price[a] + (int(f) * price[b] if b else 0) for a, n, b, f, _, _ in rows)
        text = " · ".join("%s %s건" % (a, n) + ("(+%s 무료 %s건)" % (b, f) if b else "") for a, n, b, f, _, _ in rows)
        for want in ["%d건 + <em>무료 %d건</em>" % (paid, free), 'data-n="%d건"' % (paid + free),
                     "</i>%d건</dd></div><div><dt>무료 추가</dt>" % paid, "</i>%d건</dd></div><div><dt>정가</dt>" % free,
                     "<s>%s만 원</s>" % format(total / 10000, ",g"), "<dd>%d%%</dd>" % round(100 - won * 1000000 / total),
                     'data-k="%d만 원 구성 · %s · 총 %d건"' % (won, text, paid + free)]:
            if want not in p:
                fail("%d만 원 구성 계산값 불일치: %s" % (won, want))
        if any(n != c or (f or "0") != d for _, n, _, f, c, d in rows):
            fail("%d만 원 칸 수 불일치" % won)


def cells(m):
    return '<p class="cells" aria-hidden="true">' + "<i></i>" * int(m[1]) + "<i class=f></i>" * int(m[2]) + "</p>"


def build(src, common, v):
    main, sec = split_main(src)
    if sorted(v["order"]) != sorted(SECTIONS):
        fail("order 에 빠지거나 겹친 구역이 있음")
    for key, name in v["sections"].items():
        sec[key] = read(PARTS / name)
    check_budget(sec["budget"], common["list_price"])
    sec["budget"] = re.sub(r"\{\{cells (\d+) (\d+)\}\}", cells, sec["budget"])
    old_hero = one(r"  <h1>.*?</h1>\n  <p class=\"lead\">.*?</p>\n", sec["first"], "첫 화면 제목")
    sec["first"] = swap(sec["first"], old_hero, read(PARTS / v["hero"]))
    sec["price"] = channel_first(sec["price"], v["channel_first"])
    sec["cases"] = cases(sec["cases"], v["case_first"], v["case_top"])
    html = swap(src, main, "\n".join(sec[k] for k in v["order"]))
    for s in common["script_swaps"] + v["swaps"]:
        html = swap(html, *s)
    html = swap(html, "<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + HEAD)
    for w in common["banned"]:
        if w in html:
            fail("폐지 문구: " + w)
    for w in common["require"]:
        if w not in html:
            fail("있어야 할 연결 없음: " + w)
    ids = re.findall(r'\sid="([^"]+)"', html)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup or "{{" in html:
        fail("겹친 id 또는 안 바뀐 자리: %s" % sorted(dup))
    return html


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    conf = json.loads(read(PARTS / "variants.json"))
    src = read(SRC)
    done = {v["out"]: build(src, conf["common"], v) for v in conf["variants"].values()}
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
