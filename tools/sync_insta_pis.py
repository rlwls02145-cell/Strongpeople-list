#!/usr/bin/env python3
"""인스타 월별 레퍼런스 시트('N월 레퍼런스' 탭)를 assets/insta_pis_public.json 에 덧붙인다.

- 기존 항목은 고치거나 지우지 않는다. 게시물 코드가 같으면 건너뛴다.
- 시트에는 제목·날짜 열이 없다. 날짜는 게시물 코드에서 계산하고, 제목은 로그인 없이 열리는
  embed 화면의 캡션 첫 줄을 쓴다. 캡션을 못 읽으면 넣지 않고 보고한다('제목' 열이 생기면 그 값이 우선).
- 시트를 못 읽으면 아무것도 쓰지 않고 종료 코드 1.

사용: python tools/sync_insta_pis.py [--dry-run]
"""
import argparse
import csv
import datetime
import html
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "insta_pis_public.json"
PAGE = ROOT / "references.html"
SHEET = "https://docs.google.com/spreadsheets/d/1cmXANHotDaw6kqNGaMwNzldnzZ3drg0tGccsft9pGk4"
TAB_RE = re.compile(r"^\s*\d{1,2}월\s*레퍼런스\s*$")
PASS = {"like": 1000, "comment": 20, "share": 2000, "save": 1000}
EXCLUDE = "생리통 없애는 젤리"
CHANNELS = {"언니의포인트": "이슈포인트", "오늘밥뭐먹지": "오늘밥뭐먹을래", "일상의 모든것": "일상의모든것"}
COLS = {"view": "조회", "reach": "도달", "like": "좋아요", "share": "공유", "comment": "댓글", "save": "저장"}
CODE_RE = re.compile(r"instagram\.com/(?:[\w.]+/)?(p|reel|reels)/([\w-]+)")
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
TITLE_MAX = 30


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(), r.headers.get("Content-Type", "")


def month_tabs():
    """탭 이름은 xlsx 내보내기에서 읽는다(gviz 는 없는 탭 이름에도 첫 탭을 돌려준다)."""
    body, ctype = get(SHEET + "/export?format=xlsx")
    if "spreadsheetml" not in ctype:
        raise RuntimeError("시트가 공개 상태가 아닙니다 (응답 형식: %s)" % ctype)
    book = zipfile.ZipFile(io.BytesIO(body)).read("xl/workbook.xml").decode("utf-8")
    names = [html.unescape(n) for n in re.findall(r'<sheet [^>]*?name="([^"]*)"', book)]
    tabs = [n for n in names if TAB_RE.match(n)]
    if not tabs:
        raise RuntimeError("'N월 레퍼런스' 탭이 없습니다 (탭: %s)" % ", ".join(names))
    return tabs


def read_tab(name):
    body, ctype = get(SHEET + "/gviz/tq?tqx=out:csv&sheet=" + urllib.parse.quote(name))
    if "text/csv" not in ctype:
        raise RuntimeError("%s: CSV 가 아닌 응답 (%s)" % (name, ctype))
    rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
    need = {"페이지", "고유 링크", "좋아요", "공유", "댓글", "저장"}
    if not rows or not need <= set(rows[0]):
        raise RuntimeError("%s: 필요한 열이 없습니다 %s" % (name, sorted(need)))
    return rows


def num(s):
    s = (s or "").replace(",", "").strip()
    try:
        return int(float(s))
    except ValueError:
        return 0


def fmt(n):
    return "%.1f만" % (n // 1000 / 10) if n >= 10000 else format(n, ",") + "+"


def posted_month(code):
    """게시물 코드의 앞자리(미디어 ID)에 들어 있는 게시 시각 → YYYY-MM (KST)."""
    n = 0
    for ch in code[:11]:
        n = n * 64 + B64.index(ch)
    ts = ((n >> 23) + 1314220021721) / 1000
    return datetime.datetime.fromtimestamp(ts, datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m")


def caption(code):
    body, _ = get("https://www.instagram.com/p/%s/embed/captioned/" % code)
    m = re.search(r'class="Caption"(.*?)(?:class="CaptionComments"|</div>)', body.decode("utf-8", "replace"), re.S)
    if not m:
        return ""
    text = re.sub(r'^.*?class="CaptionUsername".*?</a>', "", m[1], flags=re.S)
    text = re.sub(r"<br\s*/?>", "\n", text.lstrip(">"))
    return html.unescape(re.sub(r"<[^>]*>|<[^>]*$", "", text)).strip()


def make_title(text):
    """캡션에서 글자가 있는 첫 줄. 이모지·해시태그는 빼고 길면 단어 단위로 자른다."""
    for line in text.split("\n"):
        line = re.sub(r"[#@]\S+", "", line)
        line = re.sub(r"[^\w\s.,!?~%&()+\-'\"/:·…]", "", line)
        line = " ".join(line.split())
        if re.search(r"[가-힣A-Za-z]", line):
            if len(line) <= TITLE_MAX:
                return line
            return line[:TITLE_MAX].rsplit(" ", 1)[0] + "…"
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="파일을 쓰지 않고 결과만 본다")
    a = ap.parse_args()
    data = json.loads(OUT.read_text(encoding="utf-8"))
    seen = {CODE_RE.search(x["url"])[2] for x in data["items"]}
    old = len(data["items"])
    try:
        tabs = [(t, read_tab(t)) for t in month_tabs()]
    except Exception as e:  # noqa: BLE001
        print("시트 접근 실패: %s" % e)
        return 1

    new, dup, skipped = [], 0, []
    for tab, rows in tabs:
        passed = 0
        for r in rows:
            v = {k: num(r.get(col)) for k, col in COLS.items()}
            m = CODE_RE.search(r.get("고유 링크") or "")
            if not m or not any(v[k] >= n for k, n in PASS.items()):
                continue
            passed += 1
            kind, code = m[1], m[2]
            if code in seen:
                dup += 1
                continue
            name = (r.get("페이지") or "").strip()
            title, text = (r.get("제목") or "").strip(), ""
            if not title:
                try:
                    text = caption(code)
                except Exception as e:  # noqa: BLE001
                    skipped.append((code, "캡션 읽기 실패: %s" % str(e)[:60]))
                    continue
                time.sleep(1)
                title = make_title(text)
            if EXCLUDE in title or ("생리통" in text + title and "젤리" in text + title):
                skipped.append((code, "제외 규칙"))
                continue
            if not title:
                skipped.append((code, "제목 없음"))
                continue
            seen.add(code)
            item = {
                "channel": CHANNELS.get(name, name),
                "title": title,
                "url": "https://www.instagram.com/%s/%s/" % ("p" if kind == "p" else "reel", code),
                "date": posted_month(code),
                # 조회·도달은 있으면 표시, 나머지는 통과 기준을 넘긴 값만
                "badges": ["%s %s" % (COLS[k], fmt(v[k])) for k in ("view", "reach", "share", "like", "save", "comment")
                           if v[k] and v[k] >= PASS.get(k, 1)],
            }
            for key, k in (("views", "view"), ("reach", "reach")):
                if v[k]:
                    item[key] = v[k]
            new.append(item)
        print("%s: %d행 · 기준 통과 %d" % (tab.strip(), len(rows), passed))

    data["items"] += new
    total = len(data["items"])
    print("기존 %d · 신규 %d · 중복 제외 %d · 보류 %d · 최종 %d" % (old, len(new), dup, len(skipped), total))
    for code, why in skipped:
        print("  보류 %s: %s" % (code, why))
    for x in new:
        print("  + %s | %s | %s | %s" % (x["channel"], x["date"], x["title"], " · ".join(x["badges"])))
    if a.dry_run or not new:
        return 0
    data["meta"]["count"] = total
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    page = PAGE.read_bytes()
    page, n = re.subn(rb'(<b id="cInsta">)\d+(</b>)', rb"\g<1>%d\g<2>" % total, page)
    if n != 1:
        print("references.html 인스타 건수 자리를 못 찾았습니다")
        return 1
    PAGE.write_bytes(page)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
