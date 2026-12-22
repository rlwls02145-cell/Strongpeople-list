#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""핫딜 '📦 기타' 행을 보강된 업종 분류 규칙(ref_common.CAT_DEFS)으로 재분류한다.

- 기준(2026-12-16 대표 지시): 핫딜 기타 76건을 가전/전자제품·패션·리빙·뷰티·푸드·육아·건기식
  같은 기존 핫딜 카테고리와 카페 카테고리(반려동물·여행·이벤트/공모전·자동차·주식/부동산/코인/어플)로 나눈다.
- 이름만으로 업종을 알 수 없는 닉네임 행은 data/cafe_feed.json 의 원문 제목·원본 카테고리를 함께 본다.
- 한 번 옮긴 행은 cat·k 를 새 업종으로 갱신한다. 다시 실행해도 결과가 같다(멱등).
  기타가 아닌 기존 그룹의 행은 건드리지 않는다.
사용: python tools/reclassify_hotdeal.py [--dry-run]
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_common as rc  # noqa: E402

FEED = os.path.join(rc.ROOT, "data", "cafe_feed.json")
FEED_ARCHIVE = os.path.join(rc.ROOT, "data", "cafe_feed_archive.json")
BASE_LABEL = "📦 기타"
# 카테고리 키 → 핫딜 그룹 라벨. 기존 그룹은 그 라벨을 그대로 쓰고, 새 업종은 카페 라벨과 맞춘다.
LABEL = {
    "건기식": "💊 건기식", "육아": "🍼 육아", "리빙": "🛋️ 리빙", "F&B": "🍔 푸드",
    "패션": "👗 패션", "뷰티": "💄 뷰티", "가전/전자제품": "🔌 가전/전자제품",
    "반려동물": "🐾 반려동물", "여행": "✈️ 여행", "이벤트/공모전": "🎉 이벤트/공모전",
    "자동차": "🚗 자동차", "주식/부동산/코인/어플": "📈 주식/부동산/코인/어플",
}
NEW_ORDER = ["반려동물", "여행", "이벤트/공모전", "자동차", "주식/부동산/코인/어플"]
# 원문 제목까지 확인해 수동으로 정한 예외(URL 끝부분 → 카테고리)
MANUAL = {
    "party.inven.co.kr/hotdeal/view/124478": "가전/전자제품",  # 제이루시(로지텍 G304 게이밍 마우스)
}


def feed_index():
    idx = {}
    # 아카이브를 먼저 넣어 같은 url 은 최근 피드 것이 남는다(아카이브가 없으면 빈 목록)
    for it in [it for path in (FEED_ARCHIVE, FEED) for it in (rc.load_json(path, {}) or {}).get("items", [])]:
        u = (it.get("url") or "").strip().rstrip("/")
        if u:
            idx[u] = it
    return idx


def classify(row, feed):
    """행 하나 → 업종 키. 확정하지 못하면 '기타'."""
    n = row.get("n") or ""
    u = (row.get("u") or "").rstrip("/")
    for key, cat in MANUAL.items():
        if key in u:
            return cat
    if "캠핑에어컨" in n:  # 휴고스 캠핑에어컨 — 기존 가전/전자제품 그룹의 같은 상품과 맞춘다
        return "가전/전자제품"
    cat = rc.categorize(n)
    if cat == "기타":
        it = feed.get(u)
        if it:
            craw = (it.get("category_raw") or "").strip()
            c = rc.categorize(craw) if craw else "기타"
            if c == "기타":
                c = rc.categorize(it.get("title", ""))
            cat = c
    if cat == "교육":  # 핫딜에는 교육 그룹이 없고, 기존 튼튼영어 행이 육아 그룹에 있다
        cat = "육아"
    return cat


def reclassify(data, feed):
    groups = data.get("hotdeal", [])
    base = next((g for g in groups if g["label"] == BASE_LABEL), None)
    if base is None:
        return {}, {}
    moved, remain = {}, []
    for r in base["rows"]:
        cat = classify(r, feed)
        lbl = LABEL.get(cat)
        if not lbl or lbl == BASE_LABEL:
            if cat == "기타" and r.get("cat") and r.get("cat") != "기타":
                r["cat"] = r["k"] = "기타"  # '주식회사' 오분류 등 잘못 붙은 기존 업종 표시 정리
            remain.append(r)
            continue
        r["cat"] = cat
        r["k"] = cat
        moved.setdefault(lbl, []).append(r)
    base["rows"] = remain
    by_label = {g["label"]: g for g in groups}
    for cat in NEW_ORDER:
        lbl = LABEL[cat]
        if lbl not in by_label:
            g = {"label": lbl, "rows": []}
            groups.insert(groups.index(base), g)
            by_label[lbl] = g
    for lbl, rows in moved.items():
        g = by_label[lbl]
        if g["label"] == BASE_LABEL:
            g["rows"] = rows + g["rows"]
        else:
            g["rows"].extend(rows)
    data["hotdeal"] = groups
    return {k: len(v) for k, v in moved.items()}, {"기타": len(remain)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = rc.load_data()
    before = {g["label"]: len(g["rows"]) for g in data["hotdeal"]}
    moved, _ = reclassify(data, feed_index())
    after = {g["label"]: len(g["rows"]) for g in data["hotdeal"]}
    print("이동:", json.dumps(moved, ensure_ascii=False))
    print("전:", json.dumps(before, ensure_ascii=False))
    print("후:", json.dumps(after, ensure_ascii=False))
    if not a.dry_run:
        rc.save_data(data)
        print("저장 완료")


if __name__ == "__main__":
    main()
