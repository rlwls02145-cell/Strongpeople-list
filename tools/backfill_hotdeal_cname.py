#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""핫딜 references_data.json 모든 행에 cname(한글 카페명·커뮤니티명)을 채운다.

- 네이버 카페: https://cafe.naver.com/<id> 페이지 제목에서 읽어 tools/cafe_names.json 에 캐시
- 다음 카페  : 글 페이지 제목에서 읽어 캐시
- 오픈 커뮤니티: 정확한 도메인 매핑(sync_references.COMMUNITY_NAMES)
- 모르는 곳은 빈 문자열(추측해서 짓지 않음)
사용: python tools/backfill_hotdeal_cname.py [--dry-run]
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
    changed, cnt, missing = 0, collections.Counter(), []
    for g in data.get("hotdeal", []):
        for r in g["rows"]:
            name = r.get("cname") or sr.resolve_cname(r.get("u", ""))
            if name:
                cnt[name] += 1
                if r.get("cname") != name:
                    r["cname"] = name
                    changed += 1
            elif not r.get("cname"):
                missing.append(r.get("u", ""))
    rows = sum(len(g["rows"]) for g in data.get("hotdeal", []))
    print("핫딜 %d건 · 이름 채움 %d건 · 이름 있는 행 %d건 · 빈 이름 %d건"
          % (rows, changed, rows - len(missing), len(missing)))
    print("서로 다른 카페/커뮤니티:", len(cnt), "· 상위:", cnt.most_common(8))
    if missing:
        print("이름 못 찾음:", missing[:10])
    if not a.dry_run:
        sr.save_cname_cache()
        if changed:
            rc.save_data(data)
            print("저장 완료")


if __name__ == "__main__":
    main()
