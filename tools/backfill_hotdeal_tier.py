#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""핫딜 references_data.json 모든 행에 tier(mega/niche/open) 메타를 채운다.

- mega  : 1군 메가 맘·생활 카페 (sync_references.MEGA_CAFES)
- niche : 2군 타겟·전문 카페 (그 외 네이버/다음 카페)
- open  : 3군 오픈 커뮤니티 (네이버/다음 카페 외)
사용: python tools/backfill_hotdeal_tier.py [--dry-run]
"""
import argparse, collections, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_common as rc  # noqa: E402
import sync_references as sr  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = rc.load_data()
    changed, cnt = 0, collections.Counter()
    for g in data.get("hotdeal", []):
        for r in g["rows"]:
            t = sr.tier_of_url(r.get("u", ""))
            cnt[t] += 1
            if r.get("tier") != t:
                r["tier"] = t
                changed += 1
    print("tier 분포:", dict(cnt), "변경:", changed)
    if not a.dry_run and changed:
        rc.save_data(data)
        print("저장 완료")


if __name__ == "__main__":
    main()
