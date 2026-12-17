#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""언론 PR 시트 → press_sheet.json(단가표) · press_articles.json(실제 게시 기사).

  단가표 탭      : 업종별 '언론사명' 열만 읽는다(구성·순서). 시트의 금액은 매입가라 읽지도 저장하지도 않는다.
                   공개 금액은 press.html 이 press_data.json(고객 단가)에서 붙인다.
  시트 ID        : 저장소에 적지 않는다. 환경변수 PRESS_SHEET_ID (GitHub Secrets) 로 받고, 없으면 건너뛴다.
  스케줄 및 정산 : '게시 링크'·'게시언론사'·'제목' 세 열만 읽는다. 업체명·담당자·충전·사용·잔여 금액은 읽지 않는다.
  기사는 HTTP 200 이고 본문에서 제목 낱말이 확인되는 것 중 매체당 최신 1건만 싣는다. 한 번 확인한 주소는 data/press_state.json 에 남긴다.

    python tools/sync_press.py            # 새 주소만 확인
    python tools/sync_press.py --recheck  # 전부 다시 확인
"""
import concurrent.futures as cf
import csv, datetime, html, io, os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_common as rc  # noqa: E402

SHEET = os.environ.get("PRESS_SHEET_ID", "")
GID_PRICE, GID_PLAN = "1784970721", "673651202"
OUT_PRICE = os.path.join(rc.ROOT, "press_sheet.json")
OUT_NEWS = os.path.join(rc.ROOT, "press_articles.json")
STATE = os.path.join(rc.ROOT, "data", "press_state.json")


def fetch_csv(gid):
    url = "https://docs.google.com/spreadsheets/d/%s/export?format=csv&gid=%s" % (SHEET, gid)
    req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return list(csv.reader(io.StringIO(r.read().decode("utf-8"))))


def price_table(rows):
    hi = next(i for i, r in enumerate(rows) if "언론사명" in [c.strip() for c in r])
    cols = [j for j, c in enumerate(rows[hi]) if c.strip() == "언론사명"]
    cats = []
    for j in cols:
        items = []
        for r in rows[hi + 1:]:
            name = r[j].strip() if j < len(r) else ""
            if name and not name.endswith("(중단)"):
                items.append(name)
        cats.append({"cat": rows[hi - 1][j].strip(), "items": items})
    if not cats or sum(len(c["items"]) for c in cats) < 100:
        raise SystemExit("[sync_press] 단가표를 제대로 읽지 못해 파일을 바꾸지 않습니다")
    return cats


def plan_rows(rows):
    hi = next(i for i, r in enumerate(rows) if "게시 링크" in [c.strip() for c in r])
    hdr = [c.strip() for c in rows[hi]]
    iu, ip, it, id_, ist = (hdr.index(n) for n in ("게시 링크", "게시언론사", "제목", "희망 게시일", "게시 상태"))
    out, seen = [], set()
    for r in rows[hi + 1:]:
        if len(r) <= iu or r[ist].strip() != "완료":
            continue
        u, p, t = r[iu].strip(), r[ip].strip(), re.sub(r"\s+", " ", r[it]).strip()
        if u.startswith("http") and p and t and u not in seen:
            seen.add(u)
            out.append({"u": u, "p": clean_media(p), "n": t, "d": r[id_].strip()})
    return out


def _norm(s):
    return re.sub(r"[^0-9a-z가-힣]", "", html.unescape(s).lower())


def alive(a):
    """True = 200 이고 제목 낱말 2개 이상이 화면에 있음."""
    try:
        u = urllib.parse.quote(a["u"], safe=":/?&=%#+,;@!$'()*-._~")
        req = urllib.request.Request(u, headers={"User-Agent": rc.UA, "Accept-Language": "ko-KR,ko;q=0.9"})
        with urllib.request.urlopen(req, timeout=25) as r:
            if r.status != 200:
                return False
            raw = r.read(600000)
    except Exception:  # noqa: BLE001
        return False
    words = [w for w in (_norm(x) for x in a["n"].split()) if len(w) >= 2][:12]
    need = min(2, len(words))
    for enc in ("utf-8", "cp949"):
        page = _norm(raw.decode(enc, "ignore"))
        if need and sum(1 for w in words if w in page) >= need:
            return True
    return False


def clean_media(name):
    """매체명 뒤 지면 분류 꼬리표((뷰티)·(의료))와 'A 또는 B' 표기를 정리한다."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", name.split(" 또는 ")[0]).strip()


def is_own(title):
    """자사 홍보 기사는 레퍼런스에 싣지 않는다."""
    return "강한사람들" in (title or "")


def latest_per_media(rows):
    """매체마다 게시일이 가장 늦은 기사 1건만 남긴다(게시일이 없으면 가장 뒤)."""
    best = {}
    for a in rows:
        if a["p"] not in best or a["d"] > best[a["p"]]["d"]:
            best[a["p"]] = a
    return sorted(best.values(), key=lambda a: a["d"], reverse=True)


def main():
    if not SHEET:
        print("PRESS_SHEET_ID 가 없어 건너뜁니다(기존 파일 유지)")
        return
    cats = price_table(fetch_csv(GID_PRICE))
    rc.save_json(OUT_PRICE, {"updated": datetime.date.today().isoformat(), "cats": cats}, indent=1)
    items = plan_rows(fetch_csv(GID_PLAN))
    state = {} if "--recheck" in sys.argv else rc.load_json(STATE, {})
    todo = [a for a in items if state.get(rc.h(a["u"])) != 1]
    with cf.ThreadPoolExecutor(8) as ex:
        for a, ok in zip(todo, ex.map(alive, todo)):
            state[rc.h(a["u"])] = 1 if ok else 0
    good = [a for a in items if state.get(rc.h(a["u"])) == 1 and not is_own(a["n"])]
    if len(good) < len(items) * 0.5:
        raise SystemExit("[sync_press] 확인된 기사가 %d/%d 뿐이라 파일을 바꾸지 않습니다" % (len(good), len(items)))
    n_good = len(good)
    good = latest_per_media(good)
    rc.save_json(OUT_NEWS, {"updated": datetime.date.today().isoformat(), "rows": good}, indent=1)
    rc.save_json(STATE, state)
    print("단가표 %d개 업종 %d행 · 기사 %d건 중 확인 %d건 → 매체당 최신 %d건" % (len(cats), sum(len(c["items"]) for c in cats), len(items), n_good, len(good)))


if __name__ == "__main__":
    import urllib.parse
    main()
