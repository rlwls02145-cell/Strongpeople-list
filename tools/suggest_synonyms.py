#!/usr/bin/env python3
"""발행 피드 제목에서 유의어 사전에 아직 없는 낱말 후보를 뽑는다 (표준 라이브러리만).

    python tools/suggest_synonyms.py
      data/cafe_feed.json + data/ref_synonyms.json → data/ref_synonyms_candidates.json

사전은 고치지 않는다. 후보를 사람이 보고 data/ref_synonyms.json 에 옮긴다.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "data" / "cafe_feed.json"
FEED_ARCHIVE = ROOT / "data" / "cafe_feed_archive.json"
DICT = ROOT / "data" / "ref_synonyms.json"
OUT = ROOT / "data" / "ref_synonyms_candidates.json"

MIN_COUNT = 10     # 낱말이 나온 제목 수
MIN_SHARE = 0.6    # 한 분류에 몰린 비율
TOP = 150

WORD = re.compile(r"[가-힣]{2,}|[A-Za-z][A-Za-z0-9]{2,}")
JOSA = re.compile(r"(으로|에서|에게|까지|부터|이랑|하고|은|는|이|가|을|를|에|도|의|로|랑)$")
# 서술어·말끝 꼴은 업종 낱말이 아니다
ENDING = re.compile(r"(요|까|죠|네|데|서|고|면|지|게|해|야|다|나|니|는데|던|듯|함|음|봄|줌|할|한|될|된|러|며|려고|했|됐|셨)$")
STOP = set("""추천 후기 정보 질문 고민 관련 이번 요즘 오늘 내일 어제 진짜 정말 너무 혹시 그냥 완전 다들 여기 저기 우리 제가 저는
이거 그거 어디 어떤 무슨 언제 얼마 얼마나 방법 사용 이용 시작 준비 생각 필요 가능 처음 다시 같이 함께 많이 조금 하나 가지
때문 정도 경우 사람 분들 회원 카페 공유 문의 부탁 도움 확인 선택 비교 구매 주문 신청 참여 진행 소식 안내""".split())


def major(raw):
    s = re.sub(r"[^0-9A-Za-z가-힣/·,& ]", "", raw or "")
    return re.sub(r"\s+", "", s) or "미분류"


def known_terms(d):
    out = set()
    for g in d.get("groups", []):
        for t in [g.get("group", ""), g.get("canonical", "")] + g.get("aliases", []) + g.get("terms", []):
            for w in re.split(r"[|/]", t):
                w = re.sub(r"\s+", "", w).lower()
                if len(w) >= 2:
                    out.add(w)
    return out


def suggest(items, known):
    count, cats, sample = Counter(), defaultdict(Counter), {}
    # 업체명·카페명 낱말은 후보에서 뺀다 (거래처 이름이 파일에 남지 않게)
    names = " ".join("%s %s" % (i.get("brand", ""), i.get("cafe", "")) for i in items).lower()
    name_words = set(WORD.findall(names))
    for it in items:
        title = it.get("title", "")
        cat = major(it.get("category_raw"))
        seen = set()
        for w in WORD.findall(title.lower()):
            if len(w) >= 3 and re.match(r"[가-힣]", w):
                w = JOSA.sub("", w)
            if len(w) < 2 or w in seen or w in STOP or w in name_words or ENDING.search(w):
                continue
            seen.add(w)
            count[w] += 1
            cats[w][cat] += 1
            sample.setdefault(w, title)
    out = []
    for w, n in count.items():
        if n < MIN_COUNT or any(k in w for k in known):
            continue
        cat, m = cats[w].most_common(1)[0]
        if cat == "미분류" or m / n < MIN_SHARE:
            continue
        out.append({"word": w, "count": n, "category": cat, "share": round(m / n, 2), "example": sample[w]})
    out.sort(key=lambda x: (-x["count"] * x["share"], x["word"]))
    return out[:TOP]


def main():
    feed = json.loads(FEED.read_text(encoding="utf-8"))
    items = feed.get("items", [])
    rng = feed.get("range")
    if FEED_ARCHIVE.exists():
        seen = {(it.get("url") or "").strip() for it in items}
        old = []
        for it in json.loads(FEED_ARCHIVE.read_text(encoding="utf-8")).get("items", []):
            u = (it.get("url") or "").strip()
            if u not in seen:
                seen.add(u)
                old.append(it)
        if old:
            items = old + items
            dates = [it["date"] for it in items if it.get("date")]
            rng = {"from": min(dates), "to": max(dates)} if dates else rng
    if not items:
        sys.exit("피드에 항목이 없습니다. 중단.")
    cands = suggest(items, known_terms(json.loads(DICT.read_text(encoding="utf-8"))))
    payload = {"feed_range": rng, "feed_count": len(items), "count": len(cands), "candidates": cands}
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("items %d / candidates %d -> %s" % (len(items), len(cands), OUT.relative_to(ROOT).as_posix()))


if __name__ == "__main__":
    main()
