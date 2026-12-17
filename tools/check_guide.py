#!/usr/bin/env python3
"""guide.html 자동 검수: ① 타사 실명·상호·브랜드 초성 누출 ② 프리미엄 예시의 댓글2/대댓글2 존재 ③ 중복 id·미닫힘 태그.
사용: python tools/check_guide.py [guide.html]   (오류가 있으면 종료코드 1)"""
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
TARGET = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "guide.html"

BANNED = ["trustad", "어슬릭", "보쉬", "미닉스", "여신티켓", "트루세븐", "에코빌리티", "쎈텐", "린치핀", "위딘"]
JAMO_RUN = re.compile(r"[ㄱ-ㅎ]{2,}")
JAMO_OK = re.compile(r"^(ㅋ+|ㅎ+)$")  # ㅋㅋ·ㅎㅎ 웃음 표현은 허용 (ㅠㅠ는 모음이라 애초에 제외)
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.stack, self.errors = [], [], []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id" and v:
                self.ids.append((v, self.getpos()[0]))
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        for k, v in attrs:
            if k == "id" and v:
                self.ids.append((v, self.getpos()[0]))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, ln in self.stack[i + 1:]:
                    self.errors.append(f"미닫힘 <{t}> (줄 {ln})")
                del self.stack[i:]
                return
        self.errors.append(f"짝 없는 </{tag}> (줄 {self.getpos()[0]})")


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def main():
    text = TARGET.read_text(encoding="utf-8")
    errs = []

    # ① 금지어·초성
    low = text.lower()
    for w in BANNED:
        for m in re.finditer(re.escape(w.lower()), low):
            errs.append(f"[금지어] '{w}' (줄 {line_of(text, m.start())})")
    for m in JAMO_RUN.finditer(text):
        if not JAMO_OK.match(m.group()):
            errs.append(f"[초성 의심] '{m.group()}' (줄 {line_of(text, m.start())})")

    # ② 프리미엄 예시는 댓글2·대댓글2 필수
    for m in re.finditer(r'<details class="fb-d">.*?</details>', text, re.S):
        blk = m.group()
        if "프리미엄 (댓글 2 + 대댓글 2)" not in blk:
            continue
        title = re.search(r"<summary>(.*?)</summary>", blk, re.S).group(1)
        for need in ("댓글2", "대댓글2"):
            if need not in blk:
                errs.append(f"[프리미엄 예시] '{title}'에 {need} 없음 (줄 {line_of(text, m.start())})")

    # ③ 중복 id·미닫힘 태그
    sc = Scan()
    sc.feed(text)
    sc.close()
    for i, c in Counter(i for i, _ in sc.ids).items():
        if c > 1:
            lines = [str(ln) for k, ln in sc.ids if k == i]
            errs.append(f"[중복 id] '{i}' x{c} (줄 {', '.join(lines)})")
    errs += [f"[태그] {e}" for e in sc.errors]
    errs += [f"[태그] 미닫힘 <{t}> (줄 {ln})" for t, ln in sc.stack]

    if errs:
        print(f"FAIL {TARGET.name}: {len(errs)}건")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"PASS {TARGET.name}: 금지어·초성 0건 / 프리미엄 예시 / id·태그 이상 없음")


main()
