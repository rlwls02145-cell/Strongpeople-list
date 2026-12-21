"""레퍼런스 자동화 공용 함수 (check_links.py · sync_references.py 가 함께 쓴다).

- 데이터 읽기·쓰기 (references_data.json)
- URL 정규화: 스레드 share 단축 주소는 최종 리다이렉트 주소로, 그 밖에는 추적 파라미터를 뗀다
- 대분류 카테고리 자동 매핑
- 방문자 수준(비로그인) 페이지 열람으로 생존·조회수·댓글 읽기
네이버 내부 API는 쓰지 않는다. 요청 사이에 0.5초 이상 간격을 둔다.
"""
import asyncio, hashlib, json, os, re, sys, urllib.request
from urllib.parse import urlsplit, urlunsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_PATH = os.path.join(ROOT, "references_data.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
MIN_DELAY = 0.6  # 요청 간 최소 간격(초). 0.5초 이상 규칙

TABS = ("cafe", "hotdeal", "thread", "danggeun", "blog")  # insta·press 는 자동 검사·동기화 대상 아님


# ───────────────────────── 데이터 ─────────────────────────
def load_data(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_data(data, path=DATA_PATH):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    if os.path.abspath(path) == os.path.abspath(DATA_PATH):
        sync_static_counts(data)


def sync_static_counts(data, root=ROOT):
    """references.html(루트·v2)의 첫 화면 고정 건수를 데이터 건수에 맞춘다(check_guide 건수 대조용)."""
    tot = {k: sum(len(g["rows"]) for g in v) for k, v in data.items()}
    ids = {"stCafe": "cafe", "cCafe": "cafe", "shown": "cafe", "stHot": "hotdeal", "cHot": "hotdeal",
           "stThread": "thread", "cThread": "thread"}
    changed = []
    for rel in ("references.html", os.path.join("v2", "references.html")):
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8", newline="") as f:
            old = f.read()
        new = old
        for i, k in ids.items():
            new = re.sub(r'(id="%s">)\d+(<)' % i, lambda m, n=tot[k]: m.group(1) + str(n) + m.group(2), new)
        new = re.sub(r'(<span id="listSub">)\d+(개 업종 · )\d+(건</span>)',
                     lambda m: "%s%d%s%d%s" % (m.group(1), len(data["cafe"]), m.group(2), tot["cafe"], m.group(3)), new)
        if new != old:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            changed.append(rel)
    return changed


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path, obj, indent=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent,
                  separators=None if indent else (",", ":"))
        f.write("\n")


def h(u):
    """상태 파일에 쓰는 짧은 URL 해시."""
    return hashlib.sha1(u.encode("utf-8")).hexdigest()[:12]


# ───────────────────────── URL 정규화 ─────────────────────────
_SHARE = re.compile(r"^https?://(?:www\.)?threads\.(?:com|net)/share/", re.I)
_THREADS_POST = re.compile(r"^https?://(?:www\.)?threads\.(?:com|net)/(@[\w.]+)/post/([\w-]+)", re.I)


def canon_url(u):
    """같은 글이면 같은 문자열이 되게 만든다(네트워크 없음).
    스레드: https://www.threads.com/@아이디/post/코드 (쿼리 제거, threads.net → threads.com, 아이디 소문자).
    share 단축 주소는 여기서는 그대로 두고 resolve_threads() 가 최종 주소로 바꾼다."""
    u = (u or "").strip()
    if not u:
        return u
    m = _THREADS_POST.match(u)
    if m:
        return "https://www.threads.com/%s/post/%s" % (m.group(1).lower(), m.group(2))
    p = urlsplit(u)
    host = p.netloc.lower()
    if host.startswith("m.blog.naver.com"):
        host = "blog.naver.com"
    path = p.path.rstrip("/")
    if host.endswith("cafe.naver.com"):
        q = ""
        if p.query and "articleid" in p.query.lower():
            q = p.query
        return urlunsplit((p.scheme or "https", host, path, q, ""))
    if host.endswith("daangn.com"):
        return urlunsplit((p.scheme or "https", host, path, "", ""))
    if host.endswith("blog.naver.com"):
        return urlunsplit((p.scheme or "https", host, path, p.query if "logNo" in p.query else "", ""))
    return urlunsplit((p.scheme or "https", host, path, p.query, ""))


def is_share(u):
    return bool(_SHARE.match(u or ""))


def resolve_threads(u, cache=None, timeout=20):
    """threads.com/share/... 단축 주소를 따라가 최종 /@아이디/post/코드 주소를 돌려준다. 실패하면 None."""
    if cache is not None and u in cache:
        return cache[u]
    out = None
    try:
        # 크롬 UA 로 열면 리다이렉트 없이 JS 페이지가 와서, 단축 주소 해석에는 일반 UA 문자열을 쓴다
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            final = r.geturl()
        c = canon_url(final)
        out = c if _THREADS_POST.match(c) else None
    except Exception:  # noqa: BLE001
        out = None
    if cache is not None and out:
        cache[u] = out
    return out


def dedupe_key(u):
    return canon_url(u).lower()


# ─────────────────── 핫딜 채널명 고정 매핑 ───────────────────
# 93cb191(2026-12-17)에서 정리한 채널명이 시트·cafe_short.json 변동으로 옛 이름에 돌아가지 않도록 코드에 고정한다.
# 시트 동기화(sync_sheets)·추천 집계(sync_recommended)·레퍼런스(sync_references)가 모두 이 함수를 쓴다.
# 2026-12-17 대표 지시로 사람들이 실제로 부르는 이름으로 통일:
#  rumorxfile   : 안양군포의왕맘 → 안군의 (allgirl 의 '안양군포의왕맘스홀릭'은 별도 카페라 건드리지 않는다)
#  appletreecafe: 맘스홀릭사과나무·사과나무맘 → 맘스홀릭 사과나무
#  minsermooing : 사과나무맘스홀릭 → 사과나무 맘스홀릭
#  (맘스홀릭 베이비 → 맘스홀릭베이비는 기존 그대로)
HOTDEAL_CHANNEL_ALIASES = {
    "안양군포의왕맘": "안군의",
    "맘스홀릭 베이비": "맘스홀릭베이비",
    "맘스홀릭사과나무": "맘스홀릭 사과나무",
    "사과나무맘": "맘스홀릭 사과나무",
    "사과나무맘스홀릭": "사과나무 맘스홀릭",
}
HOTDEAL_CHANNEL_CANONICAL = tuple(dict.fromkeys(HOTDEAL_CHANNEL_ALIASES.values()))
# 띄어쓰기만 다른 변형(예: '맘스홀릭  사과나무')까지 같은 이름으로 묶는다.
HOTDEAL_CHANNEL_COMPACT = {re.sub(r"\s+", "", k): v for k, v in HOTDEAL_CHANNEL_ALIASES.items()}
HOTDEAL_CHANNEL_COMPACT.update({re.sub(r"\s+", "", c): c for c in HOTDEAL_CHANNEL_CANONICAL})


def normalize_channel_name(n):
    """핫딜 채널명 정규화 — 옛 표기·띄어쓰기 변형을 정리된 채널명으로 고정한다(멱등)."""
    n = re.sub(r"\s+", " ", str(n or "")).strip()
    if not n:
        return ""
    if n in HOTDEAL_CHANNEL_ALIASES:
        return HOTDEAL_CHANNEL_ALIASES[n]
    return HOTDEAL_CHANNEL_COMPACT.get(re.sub(r"\s+", "", n), n)


# ───────────────────────── 카테고리 자동 매핑 ─────────────────────────
# (키, 기존 그룹 라벨에서 이모지를 뗀 이름 별칭들, 키워드 정규식) — 위에서부터 먼저 맞는 것이 이긴다.
CAT_DEFS = [
    ("병의원", {"병의원"}, r"병원|의원|치과|한의원|클리닉|성형|피부과|정형외과|안과|이비인후과|산부인과|비뇨|재활|약국|의약|약품|한방|의료|교정|임플란트|탈모|시술|리프팅|울쎄라|세르프|파브론|연고|판피린"),
    ("반려동물", {"반려동물"}, r"반려|애완|강아지|고양이|펫|사료|동물|펫누리|캐츠랑|펫드라이룸"),
    ("건기식", {"건기식"}, r"건기식|건강기능|영양제|비타민|유산균|프로바이오|오메가|루테인|콜라겐|홍삼|밀크씨슬|다이어트|보충제|프로틴|젤리|마그네슘|붓기|위고비|마운자로|모큐락|뉴케어|올프로틴"),
    ("웨딩", {"웨딩"}, r"웨딩|결혼|예식|신혼|혼수|청첩|스드메|예신|본식"),
    ("육아", {"육아"}, r"육아|유아|아기|아이|키즈|출산|임산부|임신|분유|기저귀|유모차|어린이|태교|베이비|키디키디|맘카페|맘스홀릭|튼튼영어"),
    ("뷰티", {"뷰티"}, r"뷰티|화장품|스킨|크림|선크림|세럼|라비업|마스크팩|향수|립스틱|립글로스|립밤|립오일|립틴트|립케어|파운데이션|샴푸|헤어|네일|메이크업|에센스|토너|앰플|클렌징|염색|미용|속건조|여드름|각질|미백|마스카라|로딕|에어부스터|메디킨|뷰티 디바이스|뷰티디바이스"),
    ("F&B", {"f&b", "푸드", "식품"}, r"f&b|음식|맛집|카페|디저트|빵|케이크|치킨|피자|고기|한우|식당|레스토랑|이자카야|술|주류|커피|밀키트|배달|푸드|식품|과자|간식|음료|반찬|김치|과일|수산|쌀|라면|건어물|젓갈|밀크티|cj제일제당|제일제당|비비고"),
    ("패션", {"패션"}, r"패션|의류|옷|가방|신발|잡화|속옷|이너웨어|주얼리|악세|시계|안경|스커트|원피스|청바지|아웃도어|양말|오르시떼|파자마|잠옷|패딩|코트|후리스|피레넥스|젝시믹스"),
    ("여행", {"여행"}, r"여행|호텔|숙박|리조트|펜션|항공|투어|캠핑|골프|레저|워터파크|관광|트립|마이리얼트립"),
    ("창업", {"창업"}, r"창업|프랜차이즈|가맹|사업|점포|무인"),
    ("교육", {"교육"}, r"교육|학원|과외|자격증|어학|영어|수학|코딩|스터디|인강|학습|유학|취업|자기계발|독서"),
    ("청소/이사/인테리어", {"청소/이사/인테리어"}, r"청소(?!기)|이사|인테리어|시공|리모델링|줄눈|누수|방역|철거|도배|이삿짐|세탁"),
    ("이벤트/공모전", {"이벤트/공모전"}, r"이벤트|공모전|축제|캠페인|행사|체험단|페스티벌|문화|공연|전시|마트 행사|세이브존"),
    ("가전/전자제품", {"가전/전자제품"}, r"가전|전자|노트북|컴퓨터|tv|냉장고|청소기|로봇청소|물걸레청소|스팀|드리미|에코백스|로보락|에어컨|건조기|세탁기|스마트|공기청정|로봇|카메라|이어폰|모니터|태블릿|리빙/가전|가전/리빙|미닉스|앳홈|휴고스|로지텍|라벨프린터|라벨 프린터|현대에이치티|홈닉|앱손|엡손"),
    ("주식/부동산/코인/어플", {"주식/부동산/코인/어플"}, r"주식(?!회사)|부동산|코인|어플|앱테크|앱스토어|애플리케이션|금융|카드|보험|대출|투자|증권|은행|분양|재테크|알뜰폰"),
    ("자동차", {"자동차"}, r"자동차|차량|세차|타이어|블랙박스|블박|중고차|렌트|리스|카센터|엔진오일|브이쿨"),
    ("리빙", {"리빙"}, r"리빙|생활|주방|침구|가구|수납|욕실|조명|화분|식물|청결|살림|문구|취미|레고|공구|글라스락|써모스|텀블러|피죤|수건|호텔컬렉션"),
]
OTHER_KEY = "기타"


def strip_emoji(label):
    return re.sub(r"^[^\w가-힣&/]+", "", label or "").strip()


def categorize(*texts):
    """원문(카테고리 원본·업체명·제목) → 대분류 키. 맞는 것이 없으면 '기타'."""
    t = " ".join(x for x in texts if x).lower()
    for key, _alias, rx in CAT_DEFS:
        if re.search(rx, t):
            return key
    return OTHER_KEY


def label_for(tab_groups, key):
    """그 탭에 이미 있는 그룹 라벨 중 이 키에 맞는 것을 돌려준다(없으면 None)."""
    alias = {k: a for k, a, _ in CAT_DEFS}.get(key, {key.lower()})
    for g in tab_groups:
        if strip_emoji(g["label"]).lower() in {a.lower() for a in alias} or strip_emoji(g["label"]) == key:
            return g["label"]
    return None


# ───────────────────────── 방문자 수준 열람 ─────────────────────────
GONE = re.compile(r"Sorry, this page|page isn.t available|페이지를 찾을 수 없|존재하지 않는 (?:포스트|게시|페이지|글)|삭제된 게시물|게시글을 찾을 수 없|없는 게시글|삭제되었거나 존재하지")
# 데이터센터 IP·봇을 403/430·보안 확인 화면으로 막는 곳 — HTTP 404/410 만 '확실히 사라짐'으로 본다(그 밖은 판단 보류, 자동 삭제 안 함)
BOT_BLOCK_HOSTS = ("ppomppu.co.kr", "fmkorea.com", "quasarzone.com")


def is_bot_block_host(u):
    host = urlsplit(u or "").netloc.lower()
    return any(host == d or host.endswith("." + d) for d in BOT_BLOCK_HOSTS)


RX_VIEWS = re.compile(r"조회(?:수)?[\s\xa0]*([\d,]+(?:\.\d+)?)\s*([만천]?)")
RX_COMM = re.compile(r"댓글[\s\xa0:]*([\d,]+)")
RX_SITE_VIEWS = re.compile(r"조회(?:\s*수)?\s*:?\s*([\d,]+)")  # 뽐뿌 '조회 : 3008' · 펨코 '조회 수 8494' · 퀘이사존 '조회 2,375'


def _num(s, unit=""):
    try:
        n = float(s.replace(",", ""))
    except ValueError:
        return None
    return int(n * {"": 1, "천": 1000, "만": 10000}.get(unit, 1))


def read_metrics(text):
    v = RX_VIEWS.search(text or "")
    c = RX_COMM.search(text or "")
    return (_num(v.group(1), v.group(2)) if v else None, _num(c.group(1)) if c else None)


async def probe(ctx, url):
    """한 주소를 일반 방문자처럼 연다. 돌려주는 값:
    {alive: True|False|None, strong: bool, why, views, comments, title, final}
    alive=None → 판단 불가(접속 오류·로그인 벽·차단). strong=True 인 False 만 '확실히 사라짐'이다."""
    res = {"alive": None, "strong": False, "why": "", "views": None, "comments": None, "title": "", "final": url}
    pg = await ctx.new_page()
    try:
        resp = await pg.goto(url, wait_until="domcontentloaded", timeout=30000)
        status = resp.status if resp else 0
        title = (await pg.title()).strip()
        res["title"], res["final"] = title, pg.url
        desc = await pg.evaluate("""() => (document.querySelector('meta[property="og:description"]') || {}).content || ''""")
        res["desc"] = "" if is_blocked_title(desc) else desc
        if status in (404, 410):
            res.update(alive=False, strong=True, why="HTTP %d" % status)
            return res
        if status >= 400:
            res["why"] = "HTTP %d" % status
            return res
        if is_bot_block_host(url) and "fmkorea.com" in url and title.startswith("삭제된 글"):
            res.update(alive=False, strong=True, why="삭제된 글 안내(펨코)")
            return res
        if is_bot_block_host(url):
            await pg.wait_for_timeout(2500)
            body = await pg.inner_text("body")
            m = RX_SITE_VIEWS.search(body)
            if not m:
                res["why"] = "본문을 읽지 못함(차단·삭제 여부 판단 보류)"
            else:
                res["alive"] = True
                res["views"], res["comments"] = _num(m.group(1)), read_metrics(body)[1]
            return res
        if "cafe.naver.com" in url:
            m = re.search(r"/(\d+)(?:\?.*)?$", url)
            aid = m.group(1) if m else None
            txt = ""
            for _ in range(8):
                await pg.wait_for_timeout(500)
                for f in pg.frames:
                    if f.name == "cafe_main":
                        try:
                            txt = await f.inner_text("body")
                        except Exception:  # noqa: BLE001
                            pass
                if RX_VIEWS.search(txt):
                    break
            if aid and not pg.url.split("?")[0].rstrip("/").endswith("/" + aid):
                res.update(alive=False, strong=True, why="글 번호가 사라짐(삭제 또는 멤버 전용)")
            elif not title:
                res["why"] = "카페 접근 제한"
            elif not RX_VIEWS.search(txt):
                res["why"] = "본문을 읽지 못함"
            else:
                res["alive"] = True
                res["views"], res["comments"] = read_metrics(txt)
            return res
        await pg.wait_for_timeout(2500)
        body = ""
        for f in pg.frames:
            try:
                body += " " + (await f.inner_text("body"))[:1500]
            except Exception:  # noqa: BLE001
                pass
        if "daangn.com" in url and "/community/" not in pg.url:
            res.update(alive=False, strong=True, why="당근 글 주소에서 밀려남")
        elif not title and not body.strip():
            res["why"] = "제목·본문 없음"
        elif GONE.search(title) or GONE.search(body[:600]):
            res.update(alive=False, strong=True, why="삭제·없는 페이지")
        else:
            res["alive"] = True
            res["views"], res["comments"] = read_metrics(body)
            if ("threads.com" in url or "threads.net" in url) and res["comments"] is None:
                try:
                    c_txt = await pg.evaluate("""() => {
                        const reg = document.querySelector('[role="region"]');
                        if (!reg) return "";
                        const btns = Array.from(reg.querySelectorAll('button')).slice(0, 6);
                        const numBtns = btns.filter(b => /^[\\d.,]+[만천]?$/.test((b.innerText || "").trim()));
                        return numBtns.length >= 2 ? numBtns[1].innerText.trim() : "";
                    }""")
                    m_c = re.match(r"^([\d.,]+)\s*([만천]?)$", (c_txt or "").strip())
                    if m_c:
                        res["comments"] = _num(m_c.group(1), m_c.group(2))
                except Exception:  # noqa: BLE001
                    pass
        return res
    except Exception as e:  # noqa: BLE001
        res["why"] = "접속 오류: " + str(e)[:80]
        return res
    finally:
        await pg.close()


# 차단·오류 화면의 <title>. '429,000원' 같은 가격은 걸리지 않도록 숫자만으로는 판정하지 않는다
BLOCK_TITLE = re.compile(r"Too Many Requests|^\s*(?:Error\s*)?429\s*$|잠시만 기다리|Just a moment|Access Denied|403 Forbidden"
                         r"|^\s*403\s*$|Attention Required|Service Unavailable|Bad Gateway", re.I)


def is_blocked_title(t):
    return bool(BLOCK_TITLE.search(t or ""))


def clean_title(t):
    if is_blocked_title(t):
        return ""
    t = re.sub(r"\s*[:|•·-]\s*(네이버 카페|네이버 블로그|Threads|당근|당근마켓).*$", "", t or "").strip()
    return re.sub(r"\s+", " ", t)


def new_context_args():
    return dict(viewport={"width": 1280, "height": 900}, locale="ko-KR", user_agent=UA)


def log(*a):
    print(*a, flush=True)


if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
