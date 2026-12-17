#!/usr/bin/env python3
"""핫딜 채널명 고정 매핑 회귀 테스트. 사용: python tools/test_channel_names.py (실패 시 종료코드 1)"""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import normalize_channel_name as n  # noqa: E402

CASES = [
    # (입력, 기대값)
    ("안양군포의왕맘", "안군의"),
    ("안군의", "안군의"),
    ("맘스홀릭사과나무", "맘스홀릭 사과나무"),
    ("사과나무맘", "맘스홀릭 사과나무"),
    ("맘스홀릭 사과나무", "맘스홀릭 사과나무"),
    ("맘스홀릭  사과나무", "맘스홀릭 사과나무"),   # 띄어쓰기 변형
    ("사과나무맘스홀릭", "사과나무 맘스홀릭"),
    ("사과나무 맘스홀릭", "사과나무 맘스홀릭"),
    ("맘스홀릭 베이비", "맘스홀릭베이비"),
    # allgirl 의 별도 카페: 안군의로 바뀌면 안 된다
    ("안양군포의왕맘스홀릭", "안양군포의왕맘스홀릭"),
    ("allgirl(안양군포의왕맘스홀릭)", "allgirl(안양군포의왕맘스홀릭)"),
    ("", ""),
    (None, ""),
]

fails = []
for src, want in CASES:
    got = n(src)
    if got != want:
        fails.append(f"{src!r} → {got!r} (기대 {want!r})")
    again = n(got)  # 멱등: 한 번 더 돌려도 같아야 한다
    if again != got:
        fails.append(f"멱등 실패 {got!r} → {again!r}")

if fails:
    print(f"FAIL test_channel_names: {len(fails)}건")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print(f"PASS test_channel_names: {len(CASES)}건 · 멱등")
