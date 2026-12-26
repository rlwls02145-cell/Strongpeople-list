"""푸시 직후 라이브(또는 로컬) 배포 점검.

쓰는 법 (저장소 폴더에서):
  python tools/live_check.py                 # 15개 페이지 + 데이터 파일: 응답 200 · 크기 0 초과 · 핵심 표식 (설치 불필요)
  python tools/live_check.py --wait 15       # 반영될 때까지 최대 15분 기다리며 다시 확인(푸시 직후 권장)
  python tools/live_check.py --render        # + 브라우저로 열어 가로 넘침·콘솔 에러·가상 검색화면(.mk)·내부 링크 client=1 확인
  python tools/live_check.py --base http://127.0.0.1:8000/   # 로컬 서버 점검

--render 는 playwright 가 필요하다(없으면 건너뛰고 알려 줌).
끝나면 PASS/FAIL 한 줄과 종료 코드(0=통과, 1=실패)를 남긴다. 읽기 전용: 서버에 아무것도 쓰지 않는다.
"""
import argparse
import json
import os
import random
import re
import sys
import time
import urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# 커스텀 도메인(CNAME)을 점검한다. 다른 주소는 환경변수 LIVE_BASE 나 --base 로 직접 지정한다(자동 대체 없음).
BASE = os.environ.get("LIVE_BASE") or "https://proposal.strongpeople-ad.com/"
PAGES = ["index", "instagram", "cafe", "press", "products", "sns-products", "references", "references-extra", "guide",
         "package-hotdeal", "proposal", "proposal-1", "proposal-2", "proposal-3", "proposal-4", "proposal-5", "proposal-in-1", "proposal-in-2", "proposal-in-3", "proposal-in-4",
         "proposal-final", "proposal-hotdeal", "proposal-agency", "proposal-insta",
         "proposal-inbound-final", "proposal-inbound-hotdeal", "proposal-inbound-agency", "proposal-inbound-insta"]
DATA_FILES = ["cafe_data.json", "press_data.json", "references_data.json", "data.json", "assets/recommended.json",
              "assets/mock.js", "assets/space.css", "assets/kakao-ctx.js", "assets/nav.css", "assets/nav.js", "assets/unify.js", "assets/power-threads.js", "assets/quote-guide.js", "followers.json", "assets/mock.css", "assets/csvdl.js", "assets/precision.css", "assets/precision.js", "assets/mobile.css", "assets/system.css", "assets/fx.js", "assets/fx.css", "assets/cta.js",
              "assets/rail.css", "assets/views.js", "assets/pp8.js", "assets/pp8.css", "data/insta_posts.json", "press_articles.json",
              "assets/og.png", "favicon.ico", "assets/insta_pis_public.json"]
# v2/ 는 루트로 보내는 리다이렉트만 남았다
V2_REDIRECTS = ["index", "products", "sns-products", "cafe", "press", "instagram", "references", "guide", "proposal",
                "proposal-1", "proposal-2", "proposal-3", "proposal-4", "proposal-5",
                "proposal-in-1", "proposal-in-2", "proposal-in-3", "proposal-in-4"]
# 페이지에 이 문자열이 있어야 '새 버전이 반영됐다'고 본다
MARKERS = {
    "proposal.html": ['class="mk"', "3,000"],
    "products.html": ["assets/nav.js", 'class="sprail"', "assets/views.js", "assets/pp8.js"],
    "sns-products.html": ['class="sprail"', "assets/views.js", "assets/pp8.js"],
    "cafe.html": ["recommended.json"],
    "references.html": ['data-tab="press"', "PRESS_CATS"],
    "press_articles.json": ['"c"'],
    "index.html": ["og:image"],
    "assets/mock.js": ["mk-"],
}
# .mk(가상 검색화면)가 화면에 보여야 하는 곳
MK_PAGES = ["proposal.html?type=1", "proposal.html?type=2", "proposal.html?type=3", "proposal.html?type=5"]


# Cloudflare 가 urllib 기본 User-Agent 를 403 으로 막는다
UA = "Mozilla/5.0 (compatible; StrongpeopleLiveCheck/1.0)"


def fetch(url, binary=False):
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(f"{url}{sep}_lc={random.randint(10**6, 10**7)}", headers={"Cache-Control": "no-cache", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
        return r.status, data if binary else data.decode("utf-8", "replace")


# 시그니처 색은 민트(#8FCBD2·#1E6C78)다. 아래 노랑·크림 톤이 페이지·CSS·JS에 다시 들어오면 실패로 본다. 카카오 노랑 #FEE500 은 허용.
YELLOW = ["#FFD23F", "#FFDD6B", "#FCD34D", "#FDE68A", "#FEF3C7", "#FFF4D6", "#F5DC00", "#FFD43B", "#FFFBEB", "#FFFBE9"]
YELLOW_RGB = re.compile(r"rgba?\(\s*255\s*,\s*210\s*,\s*63\b")


def check_yellow(base):
    fails = []
    targets = [f"{p}.html?client=1" for p in PAGES] + [d for d in DATA_FILES if d.endswith((".css", ".js"))]
    for t in targets:
        try:
            _, body = fetch(base + t)
        except Exception as e:  # noqa: BLE001
            fails.append(f"{t}: 노랑 검사 접속 실패 ({e})")
            continue
        low = body.lower()
        hit = [y for y in YELLOW if y.lower() in low]
        if YELLOW_RGB.search(body):
            hit.append("rgb(255,210,63)")
        if hit:
            fails.append(f"{t}: 노랑·크림 톤 잔여 {', '.join(hit)}")
    return fails


def check_http(base, samples):
    fails = []
    targets = [f"{p}.html?client=1" for p in PAGES] + DATA_FILES
    targets += [f"v2/{p}.html?client=1" for p in V2_REDIRECTS]
    for t in targets:
        for _ in range(samples):
            try:
                st, body = fetch(base + t, binary=True)
            except Exception as e:  # noqa: BLE001
                fails.append(f"{t}: 접속 실패 ({e})")
                break
            if st != 200 or len(body) == 0:
                fails.append(f"{t}: HTTP {st}, {len(body)}바이트")
                break
    for path, needles in MARKERS.items():
        try:
            st, body = fetch(base + path)
        except Exception as e:  # noqa: BLE001
            fails.append(f"{path}: 접속 실패 ({e})")
            continue
        for n in needles:
            if n not in body:
                fails.append(f"{path}: 표식 없음 → {n}")
    return fails


# references.html 탭 건수 표식 — 화면에 보이는 건수가 references_data.json 과 같은지 본다
REF_TABS = ["cCafe", "cHot", "cThread", "cDang", "cInsta", "cBlog", "cPress"]


# 인스타 탭 '인기 콘텐츠' 공개 JSON: 건수·필드·중복·금지어를 본다
INSTA_PIS_N = 38
INSTA_PIS_KEYS = {"channel", "category", "title", "url", "date", "badges"}
INSTA_PIS_CATS = {"뷰티·헬스", "푸드·카페", "여행·일상", "게임·엔터", "연애·관계", "트렌드·꿀팁"}


def check_insta_pis(base):
    name = "assets/insta_pis_public.json"
    try:
        _, body = fetch(base + name)
        items = json.loads(body)["items"]
        fails = []
        if len(items) != INSTA_PIS_N:
            fails.append(f"{name}: {len(items)}건 ≠ {INSTA_PIS_N}건")
        if any(set(x) != INSTA_PIS_KEYS for x in items):
            fails.append(f"{name}: 공개 필드 밖의 키가 있거나 빠짐")
        if len({x["url"].rstrip("/") for x in items}) != len(items):
            fails.append(f"{name}: URL 중복")
        if any(x["category"] not in INSTA_PIS_CATS for x in items):
            fails.append(f"{name}: 6종 밖의 분류")
        if "생리통" in body or "PIS" in body:
            fails.append(f"{name}: 제외 대상 문구(생리통·PIS)가 남음")
        return fails
    except Exception as e:  # noqa: BLE001
        return [f"{name}: 읽기 실패 ({str(e)[:70]})"]


def ref_expected(base):
    """references.html 탭 건수의 기대값을 references_data.json 으로 계산한다(페이지의 묶음·인스타 규칙 포함)."""
    _, html = fetch(base + "references.html?client=1")
    _, dj = fetch(base + "references_data.json")
    data = json.loads(dj)
    try:
        _, pj = fetch(base + "press_articles.json")
        news = (json.loads(pj) or {}).get("rows") or []
    except Exception:  # noqa: BLE001
        news = []

    def tot(tab):
        return sum(len(g.get("rows", [])) for g in data.get(tab, []))

    is_press = lambda g: "언론" in (g.get("label") or "")  # noqa: E731
    exp = {"cCafe": tot("cafe"), "cHot": tot("hotdeal"), "cThread": tot("thread"), "cDang": tot("danggeun")}
    exp["cBlog"] = sum(len(g.get("rows", [])) for g in data.get("blog", []) if not is_press(g))
    exp["cPress"] = len(news) if news else sum(len(g.get("rows", [])) for g in data.get("blog", []) if is_press(g))
    # 인스타: 페이지가 카드뉴스·릴스 묶음을 CARD·REEL 로 바꿔 끼우고, 직영 지면은 게시물 4건씩 센다
    def pick(m):
        out = []
        for body in (re.findall(r"\{([^{}]*)\}", m.group(1)) if m else []):
            n = re.search(r"n:'([^']*)'", body)
            u = re.search(r"u:P\+'([^']*)'", body)
            if n and u:
                out.append({"n": n.group(1), "u": u.group(1)})
        return out

    card = pick(re.search(r"var CARD = \[(.*?)\];", html, re.S))
    reel = pick(re.search(r"var REEL = \[(.*?)\];", html, re.S))
    rows = []
    for g in data.get("insta", []):
        lab = g.get("label") or ""
        if "카드뉴스" in lab and card:
            rows += card
        elif "릴스" in lab and reel:
            rows += reel
        else:
            rows += g.get("rows", [])
    try:
        _, js = fetch(base + "assets/precision.js")
        md = re.search(r"var D = \{(.*?)\n  \};", js, re.S)
        handles = {h.lower() for h in re.findall(r"'([^']+)':\s*\[", md.group(1))} if md else set()
    except Exception:  # noqa: BLE001
        handles = set()
    exp["cInsta"] = sum(4 if str(r.get("k", "")).replace("@", "").lower() in handles else 1 for r in rows)
    _, pis = fetch(base + "assets/insta_pis_public.json")
    exp["cInsta"] += len(json.loads(pis)["items"])
    return html, exp


def check_ref_counts(base):
    """references.html 탭 건수(초기 HTML)가 references_data.json 과 맞는지 본다."""
    fails = []
    try:
        html, exp = ref_expected(base)
    except Exception as e:  # noqa: BLE001
        return [f"references.html: 건수 기준 계산 실패 ({str(e)[:70]})"]
    static = {k: int(v) for k, v in re.findall(r'id="(%s)">(\d+)<' % "|".join(REF_TABS), html)}
    for k in REF_TABS:
        if k not in static:
            fails.append(f"references.html: #{k} 건수 표식 없음")
        elif static[k] != exp[k]:
            fails.append(f"references.html: 초기 #{k}={static[k]} ≠ 데이터 기준 {exp[k]}")
    return fails


# 뷰 전환 페이지: 사이드바를 하나씩 눌러 '1개만 보임 · 페이지·표 가로 넘침 0' 을 본다
VIEW_PAGES = ["products.html?client=1", "sns-products.html?client=1"]
VIEW_JS = """id => {
  const d = document.documentElement, vis = [...document.querySelectorAll('.sv')].filter(e => e.offsetParent).map(e => e.id);
  if (vis.join() !== id) return '보이는 섹션 ' + vis.join(',');
  if (d.scrollWidth > d.clientWidth) return '가로 넘침 ' + d.scrollWidth + '>' + d.clientWidth;
  const t = [...document.querySelectorAll('.tscroll,table')].find(e => e.offsetParent && e.clientWidth && e.scrollWidth > e.clientWidth + 1);
  if (t) return '표 가로 넘침 ' + t.scrollWidth + '>' + t.clientWidth;
  const r = document.querySelector('.sprail').getBoundingClientRect();
  if (innerWidth > 900 && document.querySelector('.content').getBoundingClientRect().left - r.right > 60) return '사이드바와 본문 사이 빈 갭';
  return '';
}"""


def check_views(br, base):
    fails = []
    for vw, vh, tag in ((1280, 800, "PC1280"), (390, 844, "모바일")):
        ctx = br.new_context(viewport={"width": vw, "height": vh})
        for p in VIEW_PAGES:
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)[:80]))
            try:
                pg.goto(base + p, wait_until="networkidle", timeout=45000)
                pg.wait_for_timeout(1200)
                ids = pg.eval_on_selector_all(".sprail a", "e => e.map(a => a.getAttribute('href').slice(1))")
                if not ids:
                    fails.append(f"[{tag}] {p}: 사이드바 메뉴 없음")
                for i in ids:
                    pg.click(f'.sprail a[href="#{i}"]', timeout=5000)
                    pg.wait_for_timeout(300)
                    bad = pg.evaluate(VIEW_JS, i)
                    if bad:
                        fails.append(f"[{tag}] {p} #{i}: {bad}")
                if errs:
                    fails.append(f"[{tag}] {p}: 스크립트 에러 {errs[0]}")
            except Exception as e:  # noqa: BLE001
                fails.append(f"[{tag}] {p}: 뷰 전환 점검 실패 ({str(e)[:70]})")
            pg.close()
        ctx.close()
    return fails


def check_render(base):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("  (playwright 가 없어 --render 점검은 건너뜀)")
        return []
    fails = []
    try:
        _, ref_exp = ref_expected(base)
    except Exception as e:  # noqa: BLE001
        fails.append(f"references.html: 건수 기준 계산 실패 ({str(e)[:70]})")
        ref_exp = None
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for vw, vh, tag in ((1440, 900, "PC"), (820, 1180, "태블릿"), (390, 844, "모바일")):
            ctx = br.new_context(viewport={"width": vw, "height": vh})
            for p in [f"{x}.html?client=1" for x in PAGES if x != "proposal"] + [f"proposal.html?type={i}&client=1" for i in range(1, 6)]:
                pg = ctx.new_page()
                errs, bad = [], []
                pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)[:80]))
                pg.on("response", lambda r, bad=bad: bad.append(f"{r.status} {r.url[-40:]}") if r.status >= 400 else None)
                try:
                    pg.goto(base + p, wait_until="networkidle", timeout=45000)
                    pg.wait_for_timeout(1200)
                    if pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                        fails.append(f"[{tag}] {p}: 가로 스크롤 발생")
                    hs = pg.eval_on_selector_all("a[href]", "e => e.map(a => a.getAttribute('href'))")
                    miss = [h for h in hs if h and re.match(r"^(\./([A-Za-z0-9_-]+(\.html)?)?|[A-Za-z0-9_-]+\.html)([?#]|$)", h) and "client=1" not in h]
                    if miss:
                        fails.append(f"[{tag}] {p}: client=1 없는 내부 링크 {len(miss)}개 (예: {miss[0]})")
                    if errs:
                        fails.append(f"[{tag}] {p}: 스크립트 에러 {errs[0]}")
                    if bad:
                        fails.append(f"[{tag}] {p}: 요청 실패 {bad[0]}")
                    if p.startswith("references.html") and ref_exp is not None:
                        got = pg.evaluate("ids => Object.fromEntries(ids.map(id => [id, (document.getElementById(id) || {}).textContent || '']))", REF_TABS)
                        for k in REF_TABS:
                            if str(got.get(k, "")).strip() != str(ref_exp[k]):
                                fails.append(f"[{tag}] {p}: 화면 #{k}={got.get(k)} ≠ 데이터 기준 {ref_exp[k]}")
                except Exception as e:  # noqa: BLE001
                    fails.append(f"[{tag}] {p}: 열기 실패 ({str(e)[:70]})")
                pg.close()
            # v2 옛 주소는 쿼리를 그대로 달고 루트로 넘어가야 한다
            pg = ctx.new_page()
            try:
                pg.goto(base + "v2/products.html?client=1", wait_until="load", timeout=45000)
                pg.wait_for_url(lambda u: "/v2/" not in u and "client=1" in u, timeout=10000)
            except Exception as e:  # noqa: BLE001
                fails.append(f"[{tag}] v2/products.html: 루트로 이동하지 않음 ({str(e)[:60]})")
            pg.close()
            # 세로 플로팅: 3개가 세로로, 화면 안에, 맨 위로 버튼과 겹치지 않게
            for p, want in (("instagram.html?client=1", 3), ("products.html?client=1", 3), ("cafe.html?client=1", 3)):
                pg = ctx.new_page()
                try:
                    pg.goto(base + p, wait_until="networkidle", timeout=45000)
                    pg.evaluate("window.scrollTo(0, 900)")
                    pg.wait_for_timeout(900)
                    bad_f = pg.evaluate("""want => {
                      const f = document.querySelector('.spfloat');
                      if (!f || f.classList.contains('off') || getComputedStyle(f).display === 'none') return '플로팅 없음';
                      const r = [...f.querySelectorAll('a')].map(a => a.getBoundingClientRect());
                      if (r.length !== want) return '버튼 ' + r.length + '개';
                      for (let i = 0; i < r.length; i++) {
                        if (r[i].right > innerWidth || r[i].bottom > innerHeight) return '화면 밖';
                        if (i && r[i].top < r[i - 1].bottom) return '세로 겹침';
                      }
                      const t = document.querySelector('.sptop.on');
                      if (t && t.getBoundingClientRect().bottom > r[0].top && t.getBoundingClientRect().right > r[0].left) return '맨 위로 버튼과 겹침';
                      return '';
                    }""", want)
                    if bad_f:
                        fails.append(f"[{tag}] {p}: {bad_f}")
                except Exception as e:  # noqa: BLE001
                    fails.append(f"[{tag}] {p}: 플로팅 점검 실패 ({str(e)[:60]})")
                pg.close()
            # 옛 대행사 주소는 새 대행사 제안서로 넘어가고, 붙어 온 값이 남아야 한다
            for p, want in (("proposal.html?type=4", "proposal-agency"), ("proposal-4.html?client=1", "proposal-agency"),
                            ("proposal.html?type=4&source=inbound", "proposal-inbound-agency"),
                            ("proposal-in-2.html", "proposal-inbound-agency"), ("proposal-in-4.html?client=1", "proposal-inbound-agency"),
                            ("proposal-v2.html?type=4", "proposal-agency")):
                pg = ctx.new_page()
                try:
                    pg.goto(base + p, wait_until="commit", timeout=45000)
                    pg.wait_for_url(re.compile(r"/" + want + r"(\.html)?\?.*client=1"), timeout=15000)
                    if want == "proposal-inbound-agency" and "source=inbound" not in pg.url:
                        fails.append(f"[{tag}] {p}: source=inbound 가 끊김")
                except Exception as e:  # noqa: BLE001
                    fails.append(f"[{tag}] {p}: 새 대행사 제안서로 이동하지 않음 ({str(e)[:60]})")
                pg.close()
            # 가상 검색화면: 보이고, '진행 후'로 바꾸면 references 탭 링크가 나오는지
            for p in MK_PAGES:
                pg = ctx.new_page()
                try:
                    pg.goto(base + p + ("&" if "?" in p else "?") + "client=1", wait_until="networkidle", timeout=45000)
                    pg.wait_for_timeout(1200)
                    mk = pg.locator(".mk:visible").first
                    if mk.count() == 0:
                        fails.append(f"[{tag}] {p}: 가상 검색화면(.mk)이 보이지 않음")
                    else:
                        mk.locator('[role=tab]:has-text("진행 후"), button:has-text("진행 후")').first.click(timeout=4000)
                        pg.wait_for_timeout(500)
                        links = mk.evaluate("e => [...e.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))")
                        bad_l = [h for h in links if not re.search(r"references(\.html)?\?tab=", h) or "client=1" not in h]
                        if not links or bad_l:
                            fails.append(f"[{tag}] {p}: 가상 화면 링크 이상 ({len(links)}개, 잘못된 {bad_l[:1]})")
                except Exception as e:  # noqa: BLE001
                    fails.append(f"[{tag}] {p}: 가상 화면 점검 실패 ({str(e)[:70]})")
                pg.close()
            ctx.close()
        fails += check_views(br, base)
        br.close()
    return fails


def save_shots(base):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return ["--shots: playwright 가 없어 캡처하지 못함"]
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tmp", "live_shots")
    os.makedirs(out, exist_ok=True)
    fails, n = [], 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for vw, vh in ((1280, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": vw, "height": vh}, reduced_motion="reduce")
            for name, path in [(x, f"{x}.html?client=1") for x in PAGES if x != "proposal"] + [(f"proposal-type{i}", f"proposal.html?type={i}&client=1") for i in range(1, 6)]:
                pg = ctx.new_page()
                try:
                    pg.goto(base + path, wait_until="networkidle", timeout=45000)
                    pg.wait_for_timeout(1200)
                    pg.screenshot(path=os.path.join(out, f"{name}_{vw}.png"), full_page=True)
                    n += 1
                except Exception as e:  # noqa: BLE001
                    fails.append(f"--shots {name} {vw}px 실패 ({str(e)[:60]})")
                pg.close()
            ctx.close()
        br.close()
    print(f"캡처 {n}장 저장: {out}")
    return fails


def main():
    ap = argparse.ArgumentParser(description="배포 직후 라이브 점검")
    ap.add_argument("--base", default=BASE, help="점검할 주소(끝에 /)")
    ap.add_argument("--samples", type=int, default=3, help="파일마다 반복 요청 횟수(CDN 캐시 편차 확인)")
    ap.add_argument("--wait", type=float, default=0, help="통과할 때까지 기다릴 최대 분(0=한 번만)")
    ap.add_argument("--render", action="store_true", help="브라우저 렌더 점검 추가(playwright 필요)")
    ap.add_argument("--shots", action="store_true", help="1280·390px 캡처를 tmp/live_shots/ 에 저장(playwright 필요)")
    a = ap.parse_args()
    base = a.base if a.base.endswith("/") else a.base + "/"
    try:  # 미응답이면 대체 주소 없이 바로 실패
        urllib.request.urlopen(urllib.request.Request(base + "index.html", method="HEAD", headers={"User-Agent": UA}), timeout=10).close()
    except Exception as e:  # noqa: BLE001
        print(f"FAIL 1건\n - 점검 주소 미응답: {base} ({str(e)[:70]})")
        sys.exit(1)
    deadline = time.time() + a.wait * 60
    n = 0
    while True:
        n += 1
        fails = check_http(base, a.samples)
        if not fails:
            fails = check_yellow(base)
        if not fails:
            fails = check_insta_pis(base)
        if not fails:
            fails = check_ref_counts(base)
        if not fails:
            if a.render:
                fails = check_render(base)
            break
        print(f"[{n}회차] 아직 반영 전이거나 이상 {len(fails)}건 — 예: {fails[0]}")
        if time.time() >= deadline:
            break
        time.sleep(30)
    if a.shots:
        fails += save_shots(base)
    if fails:
        print(f"FAIL {len(fails)}건")
        for f in fails[:40]:
            print(" -", f)
        sys.exit(1)
    print(f"PASS · 페이지 {len(PAGES)}개 + 파일 {len(DATA_FILES)}개 {a.samples}회씩 200·0바이트 아님 · 노랑 잔여 0건 · 탭 건수 {len(REF_TABS)}개 데이터 일치" + (" · 렌더 점검 통과" if a.render else ""))


if __name__ == "__main__":
    main()
