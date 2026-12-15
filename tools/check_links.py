"""레퍼런스 원문 링크 매일 생존 검사 + 확실히 사라진 글만 자동 제거 (비로그인 방문자 수준).

references_data.json 의 카페·핫딜·스레드·당근·블로그 링크를 일반 방문자처럼 열어 본다.
(인스타·언론은 제외 · 네이버 내부 API는 쓰지 않는다 · 2병렬·요청 간 0.6초 이상)

  python tools/check_links.py                 # 검사만 (data/link_report.json, data/link_state.json 갱신)
  python tools/check_links.py --apply         # 검사 + 확실히 사라진 글 제거(references_data.json 수정)
  python tools/check_links.py --limit 20      # 시험 삼아 앞 20건만
  python tools/check_links.py --budget-min 35 # 이 시간(분) 안에서 오래 안 본 주소부터 검사

지우는 기준(전부 충족해야 한다 — 살아 있는 글을 잘못 지우지 않기 위한 장치)
  1. '확실히 사라짐' 판정: 글 번호가 사라짐(카페)·HTTP 404/410·삭제 안내 문구·당근 글 주소에서 밀려남
  2. 같은 주소가 2번 연속 검사에서 같은 판정(첫 번째는 '의심'만 기록)
  3. 이번 검사에서 확실히 사라짐 판정이 전체 검사 건수의 15%(최소 10건)를 넘으면 차단·접속 장애로 보고 아무것도 지우지 않음
  접속 오류·로그인 벽·본문 못 읽음·카페 접근 제한은 지우지 않고 보고만 한다.
"""
import argparse, asyncio, datetime, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_common as rc  # noqa: E402

STATE = os.path.join(rc.ROOT, "data", "link_state.json")
REPORT = os.path.join(rc.ROOT, "data", "link_report.json")
WORKERS = 2


def collect(data):
    out, seen = [], set()
    for tab in rc.TABS:
        for g in data.get(tab, []):
            for r in g["rows"]:
                u = r.get("u", "")
                k = rc.h(u)
                if u and k not in seen:
                    seen.add(k)
                    out.append((tab, r.get("n", ""), u))
    return out


def remove_urls(data, dead):
    """dead: set(url). 해당 행을 지우고, 비게 된 그룹은 그룹째 지운다. 돌려주는 값: 지운 건수."""
    n = 0
    for tab in rc.TABS:
        keep_groups = []
        for g in data.get(tab, []):
            before = len(g["rows"])
            g["rows"] = [r for r in g["rows"] if r.get("u") not in dead]
            n += before - len(g["rows"])
            if g["rows"]:
                keep_groups.append(g)
        data[tab] = keep_groups
    return n


async def main(a):
    from playwright.async_api import async_playwright
    today = datetime.date.today().isoformat()
    data = rc.load_data()
    state = rc.load_json(STATE, {})
    items = collect(data)
    # 오래 안 본 주소부터
    items.sort(key=lambda t: state.get(rc.h(t[2]), {}).get("last", ""))
    if a.limit:
        items = items[:a.limit]
    deadline = time.time() + a.budget_min * 60 if a.budget_min else None
    results, skipped = [], 0
    sem = asyncio.Semaphore(WORKERS)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(**rc.new_context_args())

        async def w(t):
            nonlocal skipped
            async with sem:
                if deadline and time.time() > deadline:
                    skipped += 1
                    return
                tab, name, u = t
                r = await rc.probe(ctx, u)
                r.update(tab=tab, n=name, u=u)
                results.append(r)
                await asyncio.sleep(rc.MIN_DELAY)
        await asyncio.gather(*[w(t) for t in items])
        await b.close()

    dead_now, bad = [], []
    for r in results:
        k = rc.h(r["u"])
        st = state.setdefault(k, {})
        st["last"] = today
        if r["alive"]:
            st.pop("strong", None)
            st["ok"] = today
        else:
            bad.append(r)
            if r["strong"]:
                st["strong"] = st.get("strong", 0) + 1
                st["why"] = r["why"]
                dead_now.append(r)
            else:
                st.pop("strong", None)  # 연속 판정이 끊기면 처음부터
    candidates = {r["u"] for r in dead_now if state[rc.h(r["u"])].get("strong", 0) >= 2}
    checked = len(results)
    breaker = len(dead_now) > max(10, int(checked * 0.15))
    removed = 0
    if a.apply and candidates and not breaker:
        removed = remove_urls(data, candidates)
        if removed:
            rc.save_data(data)
            for u in candidates:
                state.pop(rc.h(u), None)
    # 더는 데이터에 없는 주소의 상태는 정리
    live_keys = {rc.h(t[2]) for t in collect(data)}
    state = {k: v for k, v in state.items() if k in live_keys}
    rc.save_json(STATE, state)
    rc.save_json(REPORT, {"date": today, "checked": checked, "skipped_by_budget": skipped,
                          "inaccessible": [{k: r[k] for k in ("tab", "n", "u", "why", "strong")} for r in bad],
                          "removed": sorted(candidates) if (a.apply and not breaker) else [],
                          "breaker": breaker}, indent=1)
    msg = ["검사 %d건 · 접근 불가 %d건(확실히 사라짐 의심 %d건) · 제거 %d건 · 예산 초과로 다음 회차 %d건" % (checked, len(bad), len(dead_now), removed, skipped)]
    if breaker:
        msg.append("⚠ 확실히 사라짐 판정이 %d건으로 너무 많아 차단·접속 장애로 보고 제거를 건너뜀" % len(dead_now))
    for r in bad:
        msg.append("- [%s] %s · %s%s · %s" % (r["tab"], r["n"], r["why"], " (확실)" if r["strong"] else "", r["u"]))
    print("\n".join(msg))
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write("### 레퍼런스 링크 검사\n" + "\n".join(msg) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--budget-min", type=float, default=0)
    asyncio.run(main(ap.parse_args()))
