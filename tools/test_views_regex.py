#!/usr/bin/env python3
"""조회수 추출 회귀 테스트. 사용: python tools/test_views_regex.py (실패 시 종료코드 1)"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import read_metrics  # noqa: E402

CASES = [
    # (입력, 기대 조회수)
    ("조회수 : 1,717", 1717),   # 82쿡
    ("조회수: 1,717", 1717),
    ("조회：1,717", 1717),      # 전각 콜론
    ("조회\xa0:\xa0300", 300),
    ("조회수 : 1,717 ... 조회 1,858,097", 1717),  # 본문 글의 값이 뒤쪽 누적값보다 먼저
    ("조회 1,689", 1689),
    ("조회수 2.5만", 25000),
    ("조회 3천", 3000),
    ("조회 안내", None),
]

fails = [(s, w, read_metrics(s)[0]) for s, w in CASES if read_metrics(s)[0] != w]
for f in fails:
    print("FAIL", f)
print("%d/%d PASS" % (len(CASES) - len(fails), len(CASES)))
sys.exit(1 if fails else 0)
