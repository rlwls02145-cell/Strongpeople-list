#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""레퍼런스 자동 수집 — 피드·공개 시트에서 새 후보를 찾아 살아 있는 우수 글만 references_data.json 에 덧붙인다.

데이터 소스
  (a) data/cafe_feed.json            비공개 카페 시트에서 피클·Apps Script 가 넣어 주는 최근 3개월 URL 피드
  (b) 공개 시트 CSV 5종              핫딜 · 스레드(내부) · 블로그(내부) · 외부실행사 당근 · 외부실행사 스레드

원칙
  - 기존 references_data.json 의 레퍼런스는 지우지도 고치지도 않는다(스레드 주소 형식 정규화·중복 정리만 예외).
    자동으로 넣은 행에는 a:1 이 붙고, 상한 때문에 밀려나는 것도 자동 행뿐이다.
  - 신규 후보는 비로그인 방문자처럼 열어 '살아 있는 글'만, 조회수·댓글을 읽어 기준을 넘길 때만 넣는다.
      카페·핫딜·스레드 : 최근 3개월 글 중 조회 1,000+ 또는 댓글 10+ . 카테고리당 최대 50건(초과 시 조회·댓글 높은 순).
                        카테고리가 10건 미만이면 3개월 이전 우수 건·조회 500+ 로 10건까지 보충한다.
      당근            : 살아 있는 글 중 조회 100 이상만(1,000+/10+ 우선). 카테고리당 50건.
      블로그          : 비로그인으로는 조회수가 안 보이므로 살아 있는 글을 그대로 반영.
  - 카테고리는 시트 분류·업체명·제목 키워드로 자동 매핑. 기존 그룹이 있으면 거기에, 없으면 '기타'(탭 기본 그룹)에 묶고,
    같은 카테고리가 50건에 닿으면 독립 그룹으로 자동 분리한다.
  - 스레드는 threads.com/share/… 단축 주소를 최종 주소로 바꿔 /@아이디/post/코드 기준으로 중복을 막는다.
  - 한 번에 처리하는 양은 --budget-min(기본 17분)으로 자르고, 못 다 본 후보는 data/sync_state.json 에 기록해 다음 회차에 이어 간다.
    요청 사이 0.6초, 2병렬. 네이버 내부 API는 쓰지 않는다.

사용
  python tools/sync_references.py --dry-run --budget-min 2     # 시험(파일을 쓰지 않음)
  python tools/sync_references.py                               # 한 회차 실행
  python tools/sync_references.py --sources dg,blog,thr_ext     # 일부 소스만
"""
import argparse, asyncio, csv, datetime, html, io, os, re, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_common as rc  # noqa: E402

FEED = os.path.join(rc.ROOT, "data", "cafe_feed.json")
FEED_ARCHIVE = os.path.join(rc.ROOT, "data", "cafe_feed_archive.json")
STATE = os.path.join(rc.ROOT, "data", "sync_state.json")
POOL = os.path.join(rc.ROOT, "data", "sync_pool.json")

SHEETS = {  # 키: (시트 ID, gid)
    "hotdeal": ("1NDx6HP1--5dGO6VqYIpbHZBzDCmOJxinOYFXdoHSpFM", "1830988991"),
    "thr_int": ("1WiBsUL2osVH_LD5JJf60SNJ9TDTPZzvDtcYT-O1xFIo", "1260403939"),
    "blog": ("1WiBsUL2osVH_LD5JJf60SNJ9TDTPZzvDtcYT-O1xFIo", "413861998"),
    "dg": ("1dny6NO-ldAKyFriEmnFgBFkBW8QIusiHve2cqjENr3c", "1370610480"),
    "thr_ext": ("1dny6NO-ldAKyFriEmnFgBFkBW8QIusiHve2cqjENr3c", "1260403939"),
}
ALL_SOURCES = ["feed"] + list(SHEETS)
SHEET_TAB = {"hotdeal": "hotdeal", "thr_int": "thread", "thr_ext": "thread", "blog": "blog", "dg": "danggeun"}

WINDOW_DAYS = 92
CAT_CAP = 50
CAT_MIN = 10
MIN_VIEWS, MIN_COMMENTS, B_VIEWS = 1000, 10, 500
DG_MIN_VIEWS = 100  # 당근은 조회 100 미만 글은 수록하지 않는다(2026-12-15 대표 지시)
# 2026-12-16 대표 지시: 핫딜 커뮤니티 3군 차등 기준 · tier별 쿼터 · 스레드 빈 칸 완화
HOT_TIER_TH = {"mega": (1000, 10), "niche": (500, 5), "open": (300, 3)}  # (조회 하한, 댓글 하한)
HOT_TIER_CAP = {"mega": 30, "niche": 15, "open": 15}                      # 카테고리 50건 초과 시 tier별 상한(1군은 최대 25~30)
HOT_TIER_FLOOR = {"niche": 10, "open": 10}                                 # 2·3군은 각 10건 우선 확보
THREAD_SPARSE_TH = (300, 3)                                               # 스레드 10건 미만 카테고리 부족분 보충 기준
MEGA_CAFES = {"imsanbu", "15668981", "malltail", "sanmoschool", "skybluezw4rh", "wowlze", "1msanbu"}  # 1군 메가 맘·생활 카페
# 카페·커뮤니티 한글 이름 — 실제 페이지 제목(네이버/다음 카페) 또는 정확한 도메인 매핑에서만 가져온다(추측 금지)
CAFE_NAMES = os.path.join(rc.ROOT, "tools", "cafe_names.json")
COMMUNITY_NAMES = [
    ("ppomppu.co.kr", "뽐뿌"), ("fmkorea.com", "에펨코리아"), ("theqoo.net", "더쿠"),
    ("dcinside.com", "디시인사이드"), ("dealbada.com", "딜바다"), ("instiz.net", "인스티즈"),
    ("quasarzone.com", "퀘이사존"), ("dmitory.com", "디미토리"), ("inven.co.kr", "인벤"),
    ("mimint.co.kr", "마이민트"), ("82cook.com", "82쿡"), ("slrclub.com", "SLR클럽"),
    ("bobaedream.co.kr", "보배드림"), ("arca.live", "아카라이브"),
]
_CNAME_CACHE, _CNAME_DIRTY = None, False
WORKERS = 2
PENDING_DAYS = 3  # 글이 올라온 지 이 일수가 지나야 조회수를 믿는다
DEFAULT_GROUP = {"cafe": "📦 기타", "hotdeal": "📦 기타", "danggeun": "📦 기타",
                 "thread": "📦 기타", "blog": "✍️ 네이버 블로그"}
HOT_RX = re.compile(r"핫딜|특가|할인|\d[\d,]{2,}\s*원|무료배송|무배|\d\+\d|%|쿠폰|공구|세일|최저가|증정")
# 피드 분류용. HOT_RX(넓은 기준)는 is_general_post 가 그대로 쓴다.
DEAL_RX = re.compile(r"핫딜|특가|공구|무료배송|무배|최저가|\d\+\d|쿠폰|할인코드")
DEAL_TAG_RX = re.compile(r"^\s*[\[【(][^\]】)]*(핫딜|특가|공구)")  # 머리말 태그는 질문·후기 말이 있어도 핫딜
ASK_RX = re.compile(r"[?？]|후기|추천|어떻|어때|괜찮|궁금|알려|고민|있을까")
PRICE_RX = re.compile(r"\d[\d,]{2,}\s*원|\d\s*%")
BUY_RX = re.compile(r"구매|주문|구입|판매|증정|할인|세일|최종가|톡딜|^\s*(네이버|옥션|지마켓|G마켓|11번가|쿠팡|자사)\s*\)")


# 오프라인 마트 행사 카페 글은 핫딜이 아니라 카페(2026-12-23). 온라인 판매처 말머리가 있으면 기존 판정을 따른다.
ONLINE_SHOP_RX = re.compile(
    r"(네이버|네쇼라|스마트스토어|옥션|지마켓|G마켓|11번가|쿠팡|자사|카카오|롯데온|이마트몰|홈플러스몰|롯데마트몰)\s*\)"
    r"|\[[^\]]*(네이버|옥션|지마켓|G마켓|11번가|쿠팡)[^\]]*\]|톡딜")
OFFLINE_MART_RX = re.compile(r"세이브존|마트\s*행사|전단\s*(지\s*)?행사|주년\s*행사|(이마트|홈플러스|롯데마트|백화점|아울렛).*행사")


def is_offline_mart(title):
    t = title or ""
    return bool(OFFLINE_MART_RX.search(t) and not ONLINE_SHOP_RX.search(t))


def move_offline_mart(data):
    """핫딜 탭에 남은 오프라인 마트 행사 카페 글을 카페 탭으로 옮긴다. 옮긴 건수를 돌려준다(멱등)."""
    moved = []
    for g in data.get("hotdeal", []):
        keep = []
        for r in g["rows"]:
            if "cafe.naver.com" in r.get("u", "") and is_offline_mart(r.get("n")):
                moved.append((g["label"], r))
            else:
                keep.append(r)
        g["rows"] = keep
    if not moved:
        return 0
    data["hotdeal"] = [g for g in data["hotdeal"] if g["rows"]]
    cafe = data.setdefault("cafe", [])
    for label, r in moved:
        cat = r.get("cat") or r.get("k") or rc.strip_emoji(label)
        r.update(cat=cat, t=cafe_type(r.get("n")), k="마트 행사")
        r.pop("tier", None)
        lbl = rc.label_for(cafe, cat) or DEFAULT_GROUP["cafe"]
        g = next((x for x in cafe if x["label"] == lbl), None)
        if g is None:
            g = {"label": lbl, "rows": []}
            cafe.append(g)
        g["rows"].append(r)
    return len(moved)


def is_hotdeal_title(title):
    t = title or ""
    if is_offline_mart(t):
        return False
    if DEAL_TAG_RX.search(t):
        return True
    if ASK_RX.search(t):
        return False
    return bool(DEAL_RX.search(t) or (PRICE_RX.search(t) and BUY_RX.search(t)))

# 2026-12-22 대표 확정: 인바운드 문의 대응을 위해 카페·스레드·핫딜의 병의원 레퍼런스를 복구한다(제외 업종 없음).
BLOCKED_CATS = {}
# 2026-12-22 대표 확정: 카페 병의원 인바운드 문의 대응 완화 기준 500+/5+ 및 독립 그룹 예외
CLINIC_CAT, CLINIC_LABEL, CLINIC_TH = "병의원", "🏥 병의원", (500, 5)


# ───────────────────────── 소스 읽기 ─────────────────────────
def fetch_csv(sid, gid, tries=3):
    url = "https://docs.google.com/spreadsheets/d/%s/export?format=csv&gid=%s" % (sid, gid)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError("시트 읽기 실패 %s/%s: %s" % (sid[:6], gid, last))


def to_iso(s):
    m = re.search(r"(\d{4})\D+(\d{1,2})\D+(\d{1,2})", s or "")
    if not m:
        return ""
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return ""


def to_int(s):
    s = re.sub(r"[^\d]", "", s or "")
    return int(s) if s else None


def parse_sheet(text, src):
    """CSV → 후보 목록. 머리글 행('게시 URL' 이 든 행)을 찾아 열 이름으로 읽는다."""
    rows = list(csv.reader(io.StringIO(text)))
    hi = next((i for i, r in enumerate(rows) if any(c.strip() == "게시 URL" for c in r)), None)
    if hi is None:
        raise RuntimeError("머리글('게시 URL')을 찾지 못함: " + src)
    hdr = {}
    for j, c in enumerate(rows[hi]):
        c = c.strip()
        if c and c not in hdr:
            hdr[c] = j

    def get(r, name):
        return r[hdr[name]].strip() if name in hdr and hdr[name] < len(r) else ""
    date_col = "게시일" if "게시일" in hdr else "일자"
    out = []
    for r in rows[hi + 1:]:
        raw = get(r, "게시 URL").split()
        u = raw[0] if raw else ""
        if not u.startswith("http"):
            continue
        tab = SHEET_TAB[src]
        c = {"tab": tab, "u": u, "date": to_iso(get(r, date_col)), "src": src}
        if src == "hotdeal":
            c["name"] = re.sub(r"\s*_\s*", " ", get(r, "업체명_품목명")).strip()
            c["cat_raw"] = c["name"]
            if "cafe.naver.com" in u and is_offline_mart(c["name"]):
                c["tab"] = "cafe"
        elif src in ("thr_int", "thr_ext"):
            if "threads" not in u:
                continue
            c["name"] = ""
            c["cat_raw"] = get(r, "업체명")
            c["v"], c["c"] = to_int(get(r, "조회수")), to_int(get(r, "댓글"))
        elif src == "blog":
            c["name"] = ""
            c["cat_raw"] = get(r, "카테고리")
            c["blogcat"] = get(r, "카테고리")
        elif src == "dg":
            c["name"] = ""
            c["cat_raw"] = get(r, "업체명")
            c["kind"] = get(r, "구분")
        out.append(c)
    return out


def feed_items():
    """아카이브 + 최근 피드(오래된 순). 같은 url 은 최근 피드 것만 남긴다. 아카이브가 없으면 빈 목록."""
    items, seen = [], set()
    for path in (FEED, FEED_ARCHIVE):
        part = []
        for it in (rc.load_json(path, None) or {}).get("items", []):
            u = (it.get("url") or "").strip()
            if u not in seen:
                seen.add(u)
                part.append(it)
        items = part + items
    return items


def feed_candidates():
    out = []
    for it in feed_items():
        u = (it.get("url") or "").strip()
        if not u.startswith("http"):
            continue
        title = it.get("title", "")
        out.append({"tab": "hotdeal" if is_hotdeal_title(title) else "cafe", "u": u, "date": it.get("date", ""), "src": "feed",
                    "name": (it.get("brand") or "").strip(),  # brand 가 없으면 비워 둔다(제목 앞 30자가 b 에 박히지 않게)
                    "cat_raw": (it.get("category_raw") or "") + " " + (it.get("brand") or "") + " " + title,
                    "title": title})
    return out


def cafe_type(title):
    if re.search(r"\?|추천|궁금|있을까|어떻|알려|고민", title or ""):
        return "질문형"
    if re.search(r"후기|써보|사용|써 보|리뷰|다녀", title or ""):
        return "후기형"
    return "정보형"


# ───────────────────────── 데이터 조작 ─────────────────────────
def existing_keys(data):
    return {rc.dedupe_key(r["u"]) for groups in data.values() for g in groups for r in g.get("rows", []) if r.get("u")}


def normalize_existing(data, cache):
    """스레드 기존 행: share 단축 주소는 최종 주소로, 같은 글이 겹치면 먼저 있던 행만 남긴다. 바꾼 건수를 돌려준다."""
    changed, seen = 0, set()
    for g in data.get("thread", []):
        keep = []
        for r in g["rows"]:
            u = r["u"]
            if rc.is_share(u):
                res = rc.resolve_threads(u, cache)
                time.sleep(rc.MIN_DELAY)
                if res:
                    r["u"] = u = res
                    changed += 1
            else:
                cu = rc.canon_url(u)
                if cu != u:
                    r["u"] = u = cu
                    changed += 1
            k = rc.dedupe_key(u)
            if k in seen:
                changed += 1
                continue
            seen.add(k)
            keep.append(r)
        g["rows"] = keep
    return changed


# 대표 지시(2026-12-21)로 영구 제외한 글. 다시 수집돼도 싣지 않는다.
EXCLUDE_TITLES = ("예나 봤는데", "공짜로 가져가라는 지하철 광고")
EXCLUDE_URLS = ("cafe.naver.com/smartbargain/1881439",)  # 댓글에 광고 신고가 달린 글(2026-12-26 대표 지시)


def is_blocked(tab, cat):
    return cat in BLOCKED_CATS.get(tab, ())


def drop_blocked(data):
    """영구 제외 제목(EXCLUDE_TITLES)과 BLOCKED_CATS 업종 행을 제거한다. 지운 건수를 돌려준다."""
    removed = 0
    for tab in list(data):
        for g in data[tab]:
            n0 = len(g["rows"])
            g["rows"] = [r for r in g["rows"] if not any(x in str(r.get("n", "")) for x in EXCLUDE_TITLES)
                         and not str(r.get("u", "")).endswith(EXCLUDE_URLS)]
            removed += n0 - len(g["rows"])
        data[tab] = [g for g in data[tab] if g["rows"]]
    for tab, cats in BLOCKED_CATS.items():
        keep = []
        for g in data.get(tab, []):
            gl = rc.strip_emoji(g["label"])
            n0 = len(g["rows"])
            g["rows"] = [r for r in g["rows"]
                         if not (gl in cats or (r.get("cat") or gl) in cats)]
            removed += n0 - len(g["rows"])
            if g["rows"]:
                keep.append(g)
        data[tab] = keep
    return removed


def load_cname_cache():
    global _CNAME_CACHE
    if _CNAME_CACHE is None:
        _CNAME_CACHE = rc.load_json(CAFE_NAMES, {}) or {}
        _CNAME_CACHE.setdefault("naver", {})
        _CNAME_CACHE.setdefault("daum", {})
    return _CNAME_CACHE


def save_cname_cache():
    global _CNAME_DIRTY
    if _CNAME_DIRTY and _CNAME_CACHE is not None:
        rc.save_json(CAFE_NAMES, _CNAME_CACHE, indent=1)
        _CNAME_DIRTY = False


def _http_get(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": rc.UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(400000), r.geturl()


def _title_from_raw(raw):
    txt = ""
    for enc in ("utf-8", "euc-kr", "cp949"):
        try:
            txt = raw.decode(enc)
            break
        except Exception:  # noqa: BLE001
            continue
    if not txt:
        txt = raw.decode("utf-8", "ignore")
    m = re.search(r"<title[^>]*>(.*?)</title>", txt, re.S | re.I)
    return (html.unescape(m.group(1)).strip() if m else ""), txt


def _clean_naver_title(t):
    t = html.unescape(t or "")
    if rc.is_blocked_title(t):
        return ""
    t = re.sub(r"\s*:\s*네이버\s*카페\s*$", "", t).strip()
    t = re.sub(r"^[^\w가-힣]+|[^\w가-힣]+$", "", t).strip()
    t = re.split(r"\s*[\(\[]", t)[0].strip()
    t = re.split(r"\s*[-–|｜:]\s*", t)[0].strip()
    t = re.split(r"[♥★]", t)[0].strip() or t
    return re.sub(r"\s+", " ", t).strip()[:40]


SHORT_NAMES = rc.load_json(os.path.join(rc.ROOT, "tools", "cafe_short.json"), {}) or {}
# 핫딜 채널명 고정 매핑은 tools/ref_common.py 에 있다(시트·추천 동기화도 같은 것을 쓴다).
HOTDEAL_CHANNEL_ALIASES = rc.HOTDEAL_CHANNEL_ALIASES
HOTDEAL_CHANNEL_CANONICAL = rc.HOTDEAL_CHANNEL_CANONICAL
HOTDEAL_CHANNEL_COMPACT = rc.HOTDEAL_CHANNEL_COMPACT
normalize_channel_name = rc.normalize_channel_name
# 핫딜 안의 '커뮤니티 일반 배포' — 특가·가격 말이 없는 일반 커뮤니티 홍보글
GENERAL_HOSTS = ("instiz.net", "slrclub.com", "theqoo.net", "dcinside.com", "dmitory.com", "82cook.com", "bobaedream.co.kr", "arca.live", "subdued20club")
GENERAL_LABEL = "📣 커뮤니티 일반 배포"
SMALL_MERGE = {"hotdeal": {"주식/부동산/코인/어플", "이벤트/공모전", "여행", "청소/이사/인테리어"}, "thread": {"F&B", "리빙", "웨딩"}}


def is_general_post(u, title):
    return any(h in (u or "") for h in GENERAL_HOSTS) and not HOT_RX.search(title or "")


def merge_groups(data):
    """10건 미만 소수 카테고리는 '📦 기타'로, 핫딜의 비핫딜 커뮤니티 글은 '커뮤니티 일반 배포'로 모은다."""
    for tab, cats in SMALL_MERGE.items():
        groups = data.get(tab, [])
        other = next((g for g in groups if g["label"] == "📦 기타"), {"label": "📦 기타", "rows": []})
        general = next((g for g in groups if g["label"] == GENERAL_LABEL), {"label": GENERAL_LABEL, "rows": []})
        keep = []
        for g in groups:
            if g is other or g is general:
                continue
            if (rc.strip_emoji(g["label"]) in cats and len(g["rows"]) < CAT_MIN
                    and not (tab == "cafe" and g["label"] == CLINIC_LABEL)):  # 카페 병의원은 건수와 무관하게 독립 유지
                for r in g["rows"]:
                    r.setdefault("k", rc.strip_emoji(g["label"]))
                other["rows"] += g["rows"]
            else:
                keep.append(g)
        if tab == "hotdeal":
            for g in keep + [other]:
                move = [r for r in g["rows"] if is_general_post(r.get("u"), r.get("n"))]
                if move:
                    general["rows"] += move
                    g["rows"] = [r for r in g["rows"] if r not in move]
        data[tab] = [g for g in keep + [other, general] if g["rows"]]


_CAFE_LIST = None


def cafe_list_names():
    """cafe_data.json 의 카페 ID → 카페명."""
    global _CAFE_LIST
    if _CAFE_LIST is None:
        _CAFE_LIST = {}
        for c in (rc.load_json(os.path.join(rc.ROOT, "cafe_data.json"), {}) or {}).get("cafes", []):
            m = re.search(r"cafe\.naver\.com/([^/?#]+)", c[1] or "")
            if m:
                _CAFE_LIST.setdefault(m.group(1).lower(), c[0])
    return _CAFE_LIST


def normalize_channel_names(data):
    """기존 카페·핫딜 행의 cname 도 고정 매핑으로 정리한다. 바꾼 건수를 돌려준다."""
    changed = 0
    for tab in ("cafe", "hotdeal"):
        for g in data.get(tab, []):
            for r in g.get("rows", []):
                old = r.get("cname")
                if not old:
                    continue
                new = normalize_channel_name(old)
                if new != old:
                    r["cname"] = new
                    changed += 1
    return changed


def short_cname(n):
    """업계 약칭(tools/cafe_short.json) + 핫딜 채널명 고정 매핑. 없으면 설명 꼬리를 떼고 쓴다."""
    if n in SHORT_NAMES:
        return normalize_channel_name(SHORT_NAMES[n])
    s = re.split(r"\s*(?:\[|::|』| - )", n)[0].strip()
    return normalize_channel_name(SHORT_NAMES.get(s, s))


def snippet_title(t, n=44):
    """스레드 본문 앞부분 한 줄. 넘치면 …"""
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[:n].rstrip() + "…"


def resolve_cname(u):
    """URL → 한글 카페명·커뮤니티명. 모르면 빈 문자열(추측해서 짓지 않는다)."""
    global _CNAME_DIRTY
    cache = load_cname_cache()
    p = urllib.parse.urlsplit(u or "")
    host = (p.netloc or "").lower()
    if host in ("naver.me", "www.naver.me"):
        try:
            _, final = _http_get(u)
            return resolve_cname(final)
        except Exception:  # noqa: BLE001
            return ""
    if host.endswith("cafe.naver.com"):
        cid = p.path.strip("/").split("/")[0]
        if not cid:
            return ""
        key = cid.lower()
        nv = cache["naver"]
        if nv.get(key):
            return nv[key]
        if cafe_list_names().get(key):  # cafe.html 매체 리스트에 있으면 그 이름
            return cafe_list_names()[key]
        try:
            raw, _ = _http_get("https://cafe.naver.com/" + cid)
            name = _clean_naver_title(_title_from_raw(raw)[0])
            if name and name != "네이버 카페":
                nv[key] = name
                _CNAME_DIRTY = True
                return name
        except Exception:  # noqa: BLE001
            pass
        return ""
    if host.endswith("cafe.daum.net"):
        cid = p.path.strip("/").split("/")[0]
        if not cid:
            return ""
        key = cid.lower()
        dm = cache["daum"]
        if dm.get(key):
            return dm[key]
        try:
            raw, _ = _http_get(u)
            title = html.unescape(_title_from_raw(raw)[0])
            if rc.is_blocked_title(title):
                return ""
            part = title.split(" - ")[-1] if " - " in title else title
            name = re.split(r"\s*[:：]\s*", part)[0].strip()
            if name and name != "Daum 카페":
                dm[key] = name[:40]
                _CNAME_DIRTY = True
                return dm[key]
        except Exception:  # noqa: BLE001
            pass
        return ""
    for dom, name in COMMUNITY_NAMES:
        if host == dom or host.endswith("." + dom):
            return name
    return ""


def tier_of_url(u):
    """핫딜 커뮤니티 3군 분류 — mega(메가 맘·생활 카페) / niche(타겟·전문 카페) / open(오픈 커뮤니티)."""
    p = urllib.parse.urlsplit(u or "")
    host = (p.netloc or "").lower()
    if host.endswith("cafe.naver.com"):
        cid = p.path.strip("/").split("/")[0].lower()
        return "mega" if cid in MEGA_CAFES else "niche"
    if host.endswith("cafe.daum.net"):
        return "niche"
    return "open"


def tier_of_row(r):
    return r.get("tier") or tier_of_url(r.get("u", ""))


def thresholds_for(tab, cat, tier=None, sparse_thread=()):
    """(조회 하한, 댓글 하한). 카페 병의원은 500+/5+, 핫딜은 3군별, 스레드는 10건 미만 카테고리만 300+/3+."""
    if tab == "cafe" and cat == CLINIC_CAT:
        return CLINIC_TH
    if tab == "hotdeal":
        return HOT_TIER_TH.get(tier or "open", (MIN_VIEWS, MIN_COMMENTS))
    if tab == "thread" and cat in sparse_thread:
        return THREAD_SPARSE_TH
    return (MIN_VIEWS, MIN_COMMENTS)


def metric_text(v, c):
    p = []
    if v:
        p.append("조회 {:,}".format(v))
    if c:
        p.append("댓글 {:,}".format(c))
    return " · ".join(p)


def score(r):
    return ((r.get("v") or 0) >= MIN_VIEWS or (r.get("c") or 0) >= MIN_COMMENTS, r.get("v") or 0, r.get("c") or 0)


def tab_cat_count(data, tab):
    c = {}
    for g in data.get(tab, []):
        for r in g["rows"]:
            k = r.get("cat") or rc.strip_emoji(g["label"])
            c[k] = c.get(k, 0) + 1
    return c


def data_add(data, row):
    """새 행을 탭 기본 그룹에 임시로 넣는다. 실제 배치는 regroup() 이 한다."""
    tab = row["_tab"]
    data.setdefault(tab, [])
    base = DEFAULT_GROUP[tab]
    g = next((x for x in data[tab] if x["label"] == base), None)
    if g is None:
        g = {"label": base, "rows": []}
        data[tab].append(g)
    g["rows"].append(row)


def trim_caps(data, tab):
    """카테고리당 최대 50건. 넘으면 자동 행 중 조회·댓글이 낮은 것부터 뺀다(기존 행은 건드리지 않음).
    핫딜은 1군(mega) 대형 카페가 독식하지 않도록 tier별 상한(mega 25 · niche 15 · open 15)을 둔다."""
    by = {}
    for g in data.get(tab, []):
        for r in g["rows"]:
            by.setdefault(r.get("cat") or rc.strip_emoji(g["label"]), []).append(r)
    dropped = 0
    for rows in by.values():
        over = len(rows) - CAT_CAP
        if over <= 0:
            continue
        if tab == "hotdeal":
            manual = [r for r in rows if not r.get("a")]
            autos = [r for r in rows if r.get("a")]
            cnt = {t: 0 for t in HOT_TIER_CAP}
            for r in manual:
                t = tier_of_row(r)
                cnt[t] = cnt.get(t, 0) + 1
            kept, room = {id(r) for r in manual}, max(0, CAT_CAP - len(manual))
            ranked = sorted(autos, key=score, reverse=True)
            # 1) 2·3군(niche·open)은 각 10건까지 점수와 무관하게 먼저 확보
            for t, floor in HOT_TIER_FLOOR.items():
                for r in ranked:
                    if id(r) in kept or tier_of_row(r) != t:
                        continue
                    if len(kept) - len(manual) >= room or cnt.get(t, 0) >= min(floor, HOT_TIER_CAP[t]):
                        break
                    kept.add(id(r))
                    cnt[t] = cnt.get(t, 0) + 1
            # 2) 남은 자리는 점수 높은 순으로, tier 상한(mega 30 · niche 15 · open 15) 안에서 채운다
            for r in ranked:
                if id(r) in kept:
                    continue
                if len(kept) - len(manual) >= room:
                    break
                t = tier_of_row(r)
                if cnt.get(t, 0) >= HOT_TIER_CAP.get(t, HOT_TIER_CAP["open"]):
                    continue
                kept.add(id(r))
                cnt[t] = cnt.get(t, 0) + 1
            # 50건을 넘긴 만큼만 뺀다(tier 상한은 무엇부터 뺄지 정하는 순서). 상한 밖 행을 한꺼번에 지우지 않는다
            kill = {id(r) for r in sorted([r for r in autos if id(r) not in kept], key=score)[:over]}
        else:
            kill = {id(r) for r in sorted([r for r in rows if r.get("a")], key=score)[:over]}
        for g in data[tab]:
            n0 = len(g["rows"])
            g["rows"] = [r for r in g["rows"] if id(r) not in kill]
            dropped += n0 - len(g["rows"])
    return dropped


def regroup(data, tab):
    """자동으로 넣은 행(a:1)을 카테고리 규칙에 맞는 그룹으로 다시 배치한다.
    기존 그룹 있음 → 거기 / 같은 카테고리 50건 이상 → 독립 그룹 / 그 밖 → 탭 기본 그룹('기타' 등)."""
    groups = data.setdefault(tab, [])
    auto = []
    for g in groups:
        auto += [r for r in g["rows"] if r.get("a")]
        g["rows"] = [r for r in g["rows"] if not r.get("a")]
    count = {}
    for g in groups:
        k = rc.strip_emoji(g["label"])
        count[k] = count.get(k, 0) + len(g["rows"])
    for r in auto:
        count[r["cat"]] = count.get(r["cat"], 0) + 1
    base = DEFAULT_GROUP[tab]
    for r in sorted(auto, key=score, reverse=True):
        lbl = rc.label_for([g for g in groups if g["rows"] or g["label"] != base], r["cat"])
        if lbl is None and tab == "cafe" and r["cat"] == CLINIC_CAT:
            lbl = CLINIC_LABEL  # 건수 제한(CAT_CAP·CAT_MIN) 예외
        elif lbl is None and r["cat"] != rc.OTHER_KEY and (tab == "thread" or count.get(r["cat"], 0) >= CAT_CAP):
            lbl = "🗂️ " + r["cat"]
        lbl = lbl or base
        g = next((x for x in groups if x["label"] == lbl), None)
        if g is None:
            g = {"label": lbl, "rows": []}
            groups.append(g)
        g["rows"].append(r)
    groups = [g for g in groups if g["rows"]]
    if tab in ("cafe", "hotdeal", "danggeun"):  # '기타' 는 늘 맨 뒤
        groups.sort(key=lambda g: g["label"] == base)
    data[tab] = groups


def build_row(c, u, r, v, cm):
    tab = c["tab"]
    title = rc.clean_title(r["title"]) or c.get("title", "")
    if tab == "danggeun":
        title = re.sub(r"\s*\|\s*[^|]*$", "", title)
    full = ("" if rc.is_blocked_title(c.get("title")) else c.get("title")) or title  # 카페·핫딜은 업체명이 아니라 원문 글 제목을 싣는다(업체명은 b 에 남겨 검색에 쓴다)
    if tab == "blog":
        post = re.sub(r"\s*:\s*네이버\s*블로그\s*$", "", title or "").strip()  # 실제 글 제목을 싣는다(임의 요약 금지)
        n = post if post and post != "네이버 블로그" else "%s 블로그 글" % (c.get("blogcat") or c["cat"])
    elif tab == "thread":
        n = snippet_title(r.get("desc") or title) or ("%s 스레드" % c["cat"])  # 원문 본문 앞부분
    elif tab == "danggeun":
        if len(title) < 6 and r.get("desc"):  # '치과'처럼 내용 없는 제목은 본문 앞부분으로
            title = r["desc"]
        n = (title[:40] + ("…" if len(title) > 40 else "")) or c.get("name", "")
    else:
        n = full or c.get("name", "")
    if tab == "thread":  # 스레드는 업체명만으로는 엉뚱하게 분류되므로 본문 첫 줄을 함께 본다
        c["cat"] = rc.categorize(title, c.get("cat_raw", ""))
    t = {"cafe": cafe_type(c.get("title", "") or title), "hotdeal": "핫딜형",
         "danggeun": c.get("kind") or "동네생활 바이럴"}.get(tab, "")
    row = {"n": n, "k": c["cat"], "t": t, "u": u, "a": 1, "cat": c["cat"], "_tab": tab}
    if tab == "hotdeal":
        row["tier"] = tier_of_url(u)
        cn = resolve_cname(u)
        row["cname"] = short_cname(cn)
    if tab == "cafe":
        row["cname"] = short_cname(resolve_cname(u))
    if tab in ("cafe", "hotdeal") and c.get("name") and c["name"] != n:
        row["b"] = c["name"]
    if c.get("date"):
        row["d"] = c["date"]
    if v:
        row["v"] = v
    if cm and tab != "blog":
        row["c"] = cm
    show_cm = 0 if (tab == "blog" or (tab == "thread" and (cm or 0) < MIN_COMMENTS)) else cm
    m = metric_text(v, show_cm)
    if m:
        row["m"] = m
    return row


# ───────────────────────── 한 회차 ─────────────────────────
async def run(a):
    from playwright.async_api import async_playwright
    today = datetime.date.today()
    cutoff = (today - datetime.timedelta(days=WINDOW_DAYS)).isoformat()
    fresh_until = (today - datetime.timedelta(days=PENDING_DAYS)).isoformat()
    data = rc.load_data()
    for t in rc.TABS:
        data.setdefault(t, [])
    blocked_dropped = drop_blocked(data)
    name_norm = normalize_channel_names(data)  # 기존 행 cname 도 고정 매핑으로 정리
    state = rc.load_json(STATE, {"seen": {}, "resolved": {}})
    seen, resolved = state.setdefault("seen", {}), state.setdefault("resolved", {})
    pool = rc.load_json(POOL, [])
    for r in pool:
        if "_tab" not in r:
            u0 = r.get("u", "")
            r["_tab"] = "hotdeal" if r.get("t") == "핫딜형" else ("thread" if "threads." in u0 else "cafe")
    srcs = a.sources.split(",") if a.sources else ALL_SOURCES
    log = rc.log

    log("소스: " + ", ".join(srcs))
    norm = normalize_existing(data, resolved)
    cands = feed_candidates() if "feed" in srcs else []
    for s in SHEETS:
        if s in srcs:
            got = parse_sheet(fetch_csv(*SHEETS[s]), s)
            log("  %s: %d건" % (s, len(got)))
            cands += got
            time.sleep(1)
    keys = existing_keys(data)
    tabcount = {t: tab_cat_count(data, t) for t in rc.TABS}
    sparse_thread = {cat for cat, n in tabcount.get("thread", {}).items() if n < CAT_MIN}
    if sparse_thread:
        log("스레드 10건 미만 카테고리(부족분 300+/3+ 허용): " + ", ".join(sorted(sparse_thread)))

    pre, dup = [], set()
    for c in cands:
        share = rc.is_share(c["u"])
        k = None if share else rc.dedupe_key(c["u"])
        if k and (k in keys or k in dup):
            continue
        if k:
            dup.add(k)
        hk = rc.h(c["u"])
        st = seen.get(hk)
        # ["X", v, c](3칸)는 업종 제외 기록 — 해제된 업종은 다시 연다. ["X", 횟수](2칸)는 열람 실패라 계속 건너뛴다.
        if st and st[0] in ("D", "A", "X") and not (st[0] == "X" and len(st) == 3):
            continue
        c["cat"] = rc.categorize(c.get("blogcat", ""), c.get("cat_raw", "")) if c["tab"] == "blog" else rc.categorize(c.get("cat_raw", ""))
        if is_blocked(c["tab"], c["cat"]):
            seen[hk] = ["X", 0, 0]  # 수록 제외 업종 — 해제 전까지 열지 않음
            continue
        tier = tier_of_url(c["u"]) if c["tab"] == "hotdeal" else None
        th = thresholds_for(c["tab"], c["cat"], tier, sparse_thread)
        if c["tab"] == "thread" and c["cat"] == rc.OTHER_KEY:
            th = THREAD_SPARSE_TH  # 스레드 제목 분류 전에는 빈 칸 카테고리일 수 있어 일단 넓게(300+/3+) 본다
        if st and st[0] == "L":
            # 새 기준(핫딜 3군·스레드 빈 칸 300+/3+)을 저장된 수치가 통과하면 재확인 대상으로 연다
            st_cat = st[3] if len(st) > 3 and st[3] else c["cat"]
            th_l = THREAD_SPARSE_TH if (c["tab"] == "thread" and st_cat == rc.OTHER_KEY) else thresholds_for(c["tab"], st_cat, tier, sparse_thread)
            passed = (st[1] or 0) >= th_l[0] or (st[2] or 0) >= th_l[1]
            # 카페 병의원: 완화 기준 통과 또는 수치 미저장(0·0)인 최근 글만 다시 연다(3개월 밖은 반영 대상이 아님)
            clinic = (c["tab"] == "cafe" and st_cat == CLINIC_CAT and (not c["date"] or c["date"] >= cutoff)
                      and (passed or not (st[1] or st[2])))
            fresh = not c["date"] or c["date"] >= cutoff
            if not (clinic or (c["tab"] in ("hotdeal", "thread") and passed and fresh)):
                continue
        if c["tab"] in ("cafe", "hotdeal", "thread") and c.get("v") is not None:
            probe_v, probe_c = min(B_VIEWS, th[0]), min(MIN_COMMENTS, th[1])
            if (c["v"] or 0) < probe_v and (c.get("c") or 0) < probe_c:
                seen[hk] = ["L", c["v"], c.get("c") or 0] + ([c["cat"]] if c["tab"] == "thread" else [])
                continue  # 시트에 수치가 있고 어느 기준도 못 미침 → 열어 볼 필요 없음
        pre.append(c)
    log("후보 %d건 중 새로 열어 볼 것 %d건" % (len(cands), len(pre)))

    def prio(c):
        recent = (c["date"] >= cutoff) if c["date"] else True
        ripe = (c["date"] <= fresh_until) if c["date"] else True
        return (0 if c["tab"] in ("danggeun", "blog") else 1, 0 if (recent and ripe) else (2 if recent else 1), c["date"] or "")
    buckets = {}
    for c in sorted(pre, key=prio):
        buckets.setdefault((prio(c)[0], c["tab"], c["cat"]), []).append(c)
    queue = []
    while buckets:  # 카테고리 건수가 적은 곳부터 돌려 가며 하나씩
        for key in sorted(buckets, key=lambda k: (k[0], tabcount.get(k[1], {}).get(k[2], 0))):
            queue.append(buckets[key].pop(0))
            if not buckets[key]:
                del buckets[key]
    if a.max_probe:
        queue = queue[:a.max_probe]

    adds, probed, deadn = [], 0, 0
    add_keys = set()
    deadline = time.time() + a.budget_min * 60
    sem = asyncio.Semaphore(WORKERS)

    def unknown(hk):
        n = (seen.get(hk) or ["U", 0])[1] + 1
        seen[hk] = ["X" if n >= 3 else "U", n]

    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(**rc.new_context_args())

        async def work(c):
            nonlocal probed, deadn
            async with sem:
                if time.time() > deadline:
                    return
                hk, u = rc.h(c["u"]), c["u"]
                if rc.is_share(u):
                    res_u = await asyncio.to_thread(rc.resolve_threads, u, resolved)
                    await asyncio.sleep(rc.MIN_DELAY)
                    if not res_u:
                        return unknown(hk)
                    kk = rc.dedupe_key(res_u)
                    if kk in keys or kk in add_keys:
                        seen[hk] = ["A", 0, 0]
                        return
                    u = res_u
                u = rc.canon_url(u)
                r = await rc.probe(ctx, u)
                probed += 1
                await asyncio.sleep(rc.MIN_DELAY)
                if r["alive"] is None or (r["alive"] is False and not r["strong"]):
                    return unknown(hk)
                if r["alive"] is False:
                    seen[hk] = ["D", 0, 0]
                    deadn += 1
                    return
                v = r["views"] if r["views"] is not None else c.get("v")
                cm = r["comments"] if r["comments"] is not None else c.get("c")
                if c["tab"] == "danggeun" and (v or 0) < DG_MIN_VIEWS:
                    seen[hk] = ["L", v or 0, cm or 0]
                    return
                row = build_row(c, u, r, v, cm)
                if is_blocked(c["tab"], row.get("cat")):
                    seen[hk] = ["X", v or 0, cm or 0]  # 본문 제목으로 분류한 결과도 제외 업종이면 넣지 않음
                    return
                row["_hk"] = hk
                recent = (not c["date"]) or c["date"] >= cutoff
                th = thresholds_for(c["tab"], row.get("cat") or c["cat"], row.get("tier"), sparse_thread)
                good = (v or 0) >= th[0] or (cm or 0) >= th[1]
                if c["tab"] in ("danggeun", "blog") or (recent and good):
                    adds.append(row)
                    add_keys.add(rc.dedupe_key(u))
                    seen[hk] = ["A", v or 0, cm or 0]
                else:
                    if good or (v or 0) >= B_VIEWS:
                        pool.append(row)
                    seen[hk] = ["L", v or 0, cm or 0] + ([row.get("cat") or rc.OTHER_KEY] if c["tab"] == "thread" else [])
        await asyncio.gather(*[work(c) for c in queue])
        await b.close()

    # ── 반영 ──
    keys_now, added, supp = set(keys), 0, 0
    tcnt = tab_cat_count(data, "thread")
    for row in sorted(adds, key=score, reverse=True):
        k = rc.dedupe_key(row["u"])
        if k in keys_now:
            continue
        if row["_tab"] == "thread" and row.get("cat") in sparse_thread:
            cat = row.get("cat")
            # 완화 기준(300+/3+)은 10건 미만인 카테고리의 부족분까지만 — 이미 10건이 찼으면 기존 기준 통과 행만 넣는다
            if tcnt.get(cat, 0) >= CAT_MIN and not ((row.get("v") or 0) >= MIN_VIEWS or (row.get("c") or 0) >= MIN_COMMENTS):
                if row.get("_hk"):
                    seen[row["_hk"]] = ["L", row.get("v") or 0, row.get("c") or 0, cat]
                continue
            tcnt[cat] = tcnt.get(cat, 0) + 1
        keys_now.add(k)
        data_add(data, row)
        added += 1
    pool = [r for r in pool if rc.dedupe_key(r["u"]) not in keys_now]
    for tab in ("cafe", "hotdeal", "thread"):  # 3개월 밖 보충: 카테고리가 10건 미만인 곳만
        cnt = tab_cat_count(data, tab)
        for r in sorted([x for x in pool if x.get("_tab") == tab], key=score, reverse=True):
            k = rc.dedupe_key(r["u"])
            if is_blocked(tab, r.get("cat")) or cnt.get(r["cat"], 0) >= CAT_MIN or k in keys_now:
                continue
            if tab == "hotdeal":
                r["tier"] = r.get("tier") or tier_of_url(r.get("u", ""))
                r["cname"] = short_cname(r.get("cname") or resolve_cname(r.get("u", "")))
            data_add(data, r)
            keys_now.add(k)
            cnt[r["cat"]] = cnt.get(r["cat"], 0) + 1
            supp += 1
    pool = [r for r in pool if rc.dedupe_key(r["u"]) not in keys_now
            and not is_blocked(r.get("_tab"), r.get("cat"))][-600:]
    dropped = 0
    for tab in rc.TABS:
        dropped += trim_caps(data, tab)
        regroup(data, tab)
    move_offline_mart(data)
    merge_groups(data)
    blocked_dropped += drop_blocked(data)
    left = sum(1 for c in queue if rc.h(c["u"]) not in seen)
    msg = ["열어 본 글 %d건 · 사라짐 %d건 · 새로 반영 %d건 · 보충 %d건 · 상한으로 밀려남 %d건 · 스레드 주소 정리 %d건 · 채널명 정리 %d건 · 제외 업종 정리 %d건 · 이번 회차에 못 본 후보 %d건"
           % (probed, deadn, added, supp, dropped, norm, name_norm, blocked_dropped, left)]
    for tab in rc.TABS:
        msg.append("  %s: %d건 (그룹 %d개)" % (tab, sum(len(g["rows"]) for g in data[tab]), len(data[tab])))
    print("\n".join(msg))
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write("### 레퍼런스 동기화\n" + "\n".join(msg) + "\n")
    if a.dry_run:
        print("(dry-run: 파일을 쓰지 않음)")
        return
    for tab in rc.TABS:
        for g in data[tab]:
            for r in g["rows"]:
                r.pop("_tab", None)
                r.pop("_hk", None)
    for r in pool:
        r.pop("_tab", None)
        r.pop("_hk", None)
    save_cname_cache()
    rc.save_data(data)
    rc.save_json(STATE, state)
    rc.save_json(POOL, pool)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default="")
    ap.add_argument("--budget-min", type=float, default=17)
    ap.add_argument("--max-probe", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    asyncio.run(run(ap.parse_args()))
