#!/usr/bin/env python3
"""v2 고객 화면 금지·구버전 문구 차단 게이트 (2026-12-21 6차).

    python tools/check_v2_copy.py        # v2/*.html · v2/assets/*.js 에 1건이라도 있으면 종료코드 1
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent

RULES = [
    ("7~14일 뒤", r"7\s*~\s*14일"),
    ("시차 전환형", r"시차\s*전환형"),
    ("단가는 고정", r"단가는\s*고정"),
    ("건당 20만원", r"건당\s*20만"),
    ("15일 이내", r"15일\s*(이내|안에)"),
    ("카카오톡 개인 ID", r"(카카오톡|카톡)[^<\n]{0,12}qkrwl6309(?!@)"),
    ("원클릭 추천", r"원클릭\s*추천"),
    ("24시간 A/S", r"24시간[^<'\"\n]{0,8}(A/S|삭제)"),
    ("침투 가능한", r"침투\s*가능"),
    ("기사 워싱", r"기사\s*워싱"),
    ("공정위 미표기", r"공정위.*미표기|nodisclosure"),
    ("직영 계정 수", r"직영\s*(인스타\s*)?8|8개\s*(페이지|지면)|파워페이지\s*8(곳|개)"),
]


def main():
    files = sorted((ROOT / "v2").glob("*.html")) + sorted((ROOT / "v2" / "assets").glob("*.js"))
    if len(files) < 10:
        print(f"FAIL check_v2_copy: 검사 대상이 {len(files)}개뿐입니다")
        sys.exit(1)
    errs = []
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for name, pat in RULES:
                m = re.search(pat, line)
                if m:
                    ctx = line[max(0, m.start() - 30): m.end() + 30].strip()
                    errs.append(f"[{name}] {f.relative_to(ROOT).as_posix()}:{n} …{ctx}…")
    if errs:
        print(f"FAIL check_v2_copy: {len(errs)}건")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"PASS check_v2_copy: {len(files)}개 파일 · 금지 규칙 {len(RULES)}종 0건")


if __name__ == "__main__":
    main()
