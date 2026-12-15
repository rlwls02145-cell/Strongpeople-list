"""레퍼런스 원문 링크 비로그인 실접속 검사 (읽기 전용).

references_data.json 의 카페·핫딜·스레드·블로그·언론 링크를 일반 방문자처럼 열어 접근 가능 여부를 본다.
(인스타는 로그인 벽 때문에 제외 · 네이버 내부 API는 쓰지 않는다 · 3병렬·요청 간 0.8초)

  python tools/check_links.py                 # 전체 검사, 접근 불가 목록을 출력하고 data/link_report.json 저장
  python tools/check_links.py --limit 20      # 시험 삼아 앞 20건만

판정(카페): 최종 주소에 글 번호가 남아 있고, 제목과 본문 틀(cafe_main)이 읽히고, '조회 N' 이 보이면 접근 가능.
  글 번호가 사라지면(카페 홈으로 튕김) 삭제·멤버 전용, 제목이 비면 카페 접근 제한 → 접근 불가.
접근 불가는 지우는 것이 원칙이다(CLAUDE.md). 이 스크립트는 지우지 않고 알리기만 한다. 종료 코드는 항상 0.
"""
import argparse, asyncio, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")
GONE = re.compile(r"Sorry, this page|page isn.t available|페이지를 찾을 수 없|존재하지 않는|삭제된 게시물")


def urls():
    d = json.load(open(os.path.join(ROOT, "references_data.json"), encoding="utf-8"))
    out = []
    for tab, groups in d.items():
        if tab == "insta":
            continue
        for g in groups:
            for r in g["rows"]:
                out.append((tab, r.get("n", ""), r["u"]))
    seen, uniq = set(), []
    for t in out:
        if t[2] not in seen:
            seen.add(t[2]); uniq.append(t)
    return uniq


async def check(ctx, tab, name, u):
    pg = await ctx.new_page()
    res = {"tab": tab, "n": name, "u": u, "ok": False, "why": ""}
    try:
        await pg.goto(u, wait_until="domcontentloaded", timeout=30000)
        title = (await pg.title()).strip()
        if "cafe.naver.com" in u:
            m = re.search(r"/(\d+)(?:\?.*)?$", u)
            aid = m.group(1) if m else None
            txt = ""
            for _ in range(8):
                await pg.wait_for_timeout(500)
                for f in pg.frames:
                    if f.name == "cafe_main":
                        try:
                            txt = await f.inner_text("body")
                        except Exception:
                            pass
                if re.search(r"조회\s*[\d,]+", txt):
                    break
            if aid and not pg.url.split("?")[0].rstrip("/").endswith("/" + aid):
                res["why"] = "글 번호가 사라짐(삭제 또는 멤버 전용)"
            elif not title:
                res["why"] = "카페 접근 제한"
            elif not re.search(r"조회\s*[\d,]+", txt):
                res["why"] = "본문을 읽지 못함"
            else:
                res["ok"] = True
        else:
            await pg.wait_for_timeout(2500)
            body = (await pg.inner_text("body"))[:800]
            if not title:
                res["why"] = "제목 없음"
            elif GONE.search(body) or GONE.search(title):
                res["why"] = "삭제·없는 페이지"
            else:
                res["ok"] = True
    except Exception as e:  # noqa: BLE001
        res["why"] = "접속 오류: " + str(e)[:80]
    await pg.close()
    return res


async def main(limit):
    from playwright.async_api import async_playwright
    items = urls()[:limit] if limit else urls()
    sem = asyncio.Semaphore(3)
    results = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR", user_agent=UA)

        async def w(t):
            async with sem:
                results.append(await check(ctx, *t))
                await asyncio.sleep(0.8)
        await asyncio.gather(*[w(t) for t in items])
        await b.close()
    bad = [r for r in results if not r["ok"]]
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump({"checked": len(results), "inaccessible": bad},
              open(os.path.join(ROOT, "data", "link_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"검사 {len(results)}건 · 접근 불가 {len(bad)}건")
    for r in bad:
        print(f"- [{r['tab']}] {r['n']} · {r['why']} · {r['u']}")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write(f"### 레퍼런스 링크 검사\n검사 {len(results)}건 · 접근 불가 **{len(bad)}건**\n\n")
            for r in bad:
                f.write(f"- [{r['tab']}] {r['n']} · {r['why']} · {r['u']}\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    asyncio.run(main(ap.parse_args().limit))
