"""인스타 8개 지면: 누적 데이터(data/insta_posts.json) → 제안서·SNS 상품 페이지의 '계정당 Top 4' 노출 반영.

누적 데이터는 매달 1회 8개 계정의 고성과 게시물을 posts 목록에 계속 덧붙여 쌓는다(지우지 않는다).
  {"accounts": [{"h":"daily.all_", "n":"일상의 모든것", "f":"64.6만",
                 "posts":[{"u":"p/DgCU9OZmC16/", "fmt":"카드뉴스", "likes":1400, "comments":0, "d":"2026-12"},
                          {"u":"reel/DgMoIRoinXh/", "fmt":"릴스", "views":1400, "comments":0, "d":"2026-12"}]}]}
  u 는 https://www.instagram.com/ 뒤쪽 경로. fmt 는 '카드뉴스' 또는 '릴스'.

노출 규칙: 시기와 상관없이 계정마다 카드뉴스 좋아요 Top 2 + 릴스 조회 Top 2.
          한 형식이 2건에 못 미치면 모자란 자리는 다른 형식의 다음 순위로 채워 4건을 맞춘다. 표시 순서는 카드뉴스 → 릴스.

  python tools/build_insta_top4.py          # proposal.html·proposal-in-*.html 의 .ig8 블록과 assets/precision.js 의 SP_IG_POSTS 갱신
  python tools/build_insta_top4.py --check  # 갱신이 필요한지만 확인(필요하면 종료 코드 1)
"""
import argparse, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "insta_posts.json")
BASE = "https://www.instagram.com/"


def fmt_n(n):
    n = int(n)
    if n >= 10000:
        return ("%.1f" % (n / 10000)).replace(".0", "") + "만"
    if n >= 1000:
        return ("%.1f" % (n / 1000)).replace(".0", "") + "천"
    return str(n)


def label(p):
    if p["fmt"] == "릴스":
        s = "릴스 · 조회 " + fmt_n(p.get("views") or 0)
    else:
        s = "카드뉴스 · 좋아요 " + fmt_n(p.get("likes") or 0)
    if p.get("comments"):
        s += " · 댓글 " + fmt_n(p["comments"])
    return s


def top4(posts):
    key_c = lambda p: (p.get("likes") or 0, p.get("comments") or 0)  # noqa: E731
    key_r = lambda p: (p.get("views") or 0, p.get("comments") or 0)  # noqa: E731
    cards = sorted([p for p in posts if p["fmt"] == "카드뉴스"], key=key_c, reverse=True)
    reels = sorted([p for p in posts if p["fmt"] == "릴스"], key=key_r, reverse=True)
    pick_c, pick_r = cards[:2], reels[:2]
    need = 4 - len(pick_c) - len(pick_r)
    if need > 0:  # 한쪽이 모자라면 남은 쪽에서 다음 순위로 채운다
        extra = cards[2:] if len(pick_c) >= 2 else reels[2:]
        (pick_c if len(pick_c) >= 2 else pick_r).extend(extra[:need])
    return pick_c + pick_r


def ig8_html(accts):
    out = ['<div class="ig8"><p class="live-k">대표 지면 · 누르면 대표 게시물 4건</p><div>']
    for a in accts:
        links = "".join('<a href="%s%s" target="_blank" rel="noopener">%s</a>' % (BASE, p["u"], label(p)) for p in top4(a["posts"]))
        out.append('<details class="ig8d"><summary><b>%s</b><span>%s <i>▾</i></span></summary><div class="ig8l">%s</div></details>' % (a["n"], a["f"], links))
    out.append("</div></div>")
    return "".join(out)


def d_js(accts):
    lines = []
    for a in accts:
        items = ", ".join("['%s', '%s']" % (p["u"], label(p)) for p in top4(a["posts"]))
        lines.append("    '%s': [%s]" % (a["h"], items))
    return "  var D = {\n" + ",\n".join(lines) + "\n  };"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    d = json.load(open(DATA, encoding="utf-8"))
    accts = d["accounts"]
    changed = []
    import glob
    for path in [os.path.join(ROOT, "proposal.html")] + sorted(glob.glob(os.path.join(ROOT, "proposal-in-*.html"))):
        s = open(path, encoding="utf-8", newline="").read()
        new, n = re.subn(r'<div class="ig8">.*?</details></div></div>', lambda m: ig8_html(accts), s, flags=re.S)
        if n == 0:
            if path.endswith("proposal.html"):
                sys.exit("proposal.html 에서 .ig8 블록을 찾지 못함")
            continue
        if new != s:
            changed.append("%s (.ig8 %d곳)" % (os.path.basename(path), n))
            if not a.check:
                open(path, "w", encoding="utf-8", newline="").write(new)
    path = os.path.join(ROOT, "assets", "precision.js")
    s = open(path, encoding="utf-8", newline="").read()
    crlf = "\r\n" in s
    new, n = re.subn(r"  var D = \{\r?\n.*?\r?\n  \};", lambda m: d_js(accts).replace("\n", "\r\n") if crlf else d_js(accts), s, count=1, flags=re.S)
    if n == 0:
        sys.exit("precision.js 에서 SP_IG_POSTS 데이터를 찾지 못함")
    if new != s:
        changed.append("assets/precision.js (SP_IG_POSTS)")
        if not a.check:
            open(path, "w", encoding="utf-8", newline="").write(new)
    print("갱신 필요: " + ", ".join(changed) if a.check and changed else ("갱신: " + ", ".join(changed) if changed else "변경 없음 — 이미 Top 4 기준"))
    if a.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
