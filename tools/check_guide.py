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
JAMO_OK = re.compile(r"^(ㅋ+|ㅎ+|ㅇㅇ+|ㄷㄷ+|ㅇㅋ)$")  # ㅋㅋ·ㅎㅎ(ㅎㅎㅎ)·ㅇㅇ·ㄷㄷ·ㅇㅋ 일반 감탄·동의 표현은 허용 (ㅠㅠ는 모음이라 애초에 제외)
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


# 예시 블록에서 줄 맨 앞에 오면 안 되는 옛 라벨(작성 폼 라벨로 통일됨). '강조 키워드 :'는 '강조 키워드·소구점 :'과 구분된다.
OLD_LABELS = ("브랜드명", "제품명", "제품명·서비스명", "진행 건수", "형태", "강조 키워드", "상품 설명")


def cafe_section(text):
    a = text.index('<section class="sec" id="cafe" ')
    return a, text[a:text.index('<section class="sec" id="cafe-sns"')]


def danggeun_section(text):
    a = text.index('<section class="sec" id="danggeun-guide" ')
    return a, text[a:text.index('<section class="sec"', a + 10)]


def danggeun_form_labels(text):
    m = re.search(r"danggeun:\{label:'당근마켓',req:\[(.*?)\],\s*opt:\[(.*?)\]\}\s*\};", text, re.S)
    if not m:
        return None
    pick = lambda blk: re.findall(r"\bl:'([^']*)'", blk)
    return pick(m.group(1)), pick(m.group(2))


def form_types(text):
    """작성 폼 JS F 의 상품별 라벨 전체(필수+선택) {타입: [라벨]}"""
    heads = list(re.finditer(r"(?m)^    '?([a-z-]+)'?:\{label:'", text))
    out = {}
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else text.index("var REVIEW=", h.start())
        out[h.group(1)] = re.findall(r"\bl:'([^']*)'", text[h.start():end])
    return out


def ex_strings(text):
    """'잘된 가이드 예시' JS 문자열 EX 의 상품별 줄 목록 {타입: [줄]}"""
    a = text.index("var EX={")
    blk = text[a:text.index("\n  };", a)]
    out = {}
    for m in re.finditer(r"(?m)^\s*'?([a-z-]+)'?:'(.*)',?$", blk):
        out[m.group(1)] = m.group(2).rstrip("'").split("\\n")
    return out


def strip_paren(s):
    return re.sub(r"\s*\(.*\)\s*$", "", s).strip()


def static_labels(sec):
    """#cafe '필수 기재 항목' 블록 첫 ul 의 라벨 목록 [(라벨, 필수여부)]"""
    ul = re.search(r'<ul class="fields">(.*?)</ul>', sec, re.S).group(1)
    out = []
    for li in re.findall(r"<li><b>(.*?)</b>", ul, re.S):
        req = "<i>필수</i>" in li
        out.append((re.sub(r"<[^>]+>", "", li.replace("<i>필수</i>", "")).replace("\u2060", "").strip(), req))
    return out


def form_labels(text):
    """작성 폼 JS 의 F.cafe 필수·선택 라벨"""
    m = re.search(r"cafe:\{label:'카페 바이럴',req:\[(.*?)\],\s*opt:\[(.*?)\]\},\s*'cafe-sns'", text, re.S)
    if not m:
        return None
    pick = lambda blk: re.findall(r"\bl:'([^']*)'", blk)
    return pick(m.group(1)), pick(m.group(2))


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
        # '대댓글2' 안에 '댓글2'가 부분 문자열로 들어 있으니, 앞 글자가 '대'가 아닌 '댓글2'만 센다
        for need, pat in (("댓글2", r"(?<!대)댓글2"), ("대댓글2", r"대댓글2")):
            if not re.search(pat, blk):
                errs.append(f"[프리미엄 예시] '{title}'에 {need} 없음 (줄 {line_of(text, m.start())})")

    # ④ #cafe 필수 항목 라벨 = 작성 폼 라벨 (1:1, 같은 순서)
    start, sec = cafe_section(text)
    fl = form_labels(text)
    if not fl:
        errs.append("[라벨] 작성 폼 F.cafe 정의를 찾지 못함")
    else:
        req, opt = fl
        st = static_labels(sec)
        if [n for n, r in st if r] != req:
            errs.append(f"[라벨] #cafe 필수 항목 {[n for n, r in st if r]} ≠ 폼 필수 {req}")
        if [n for n, _ in st] != req + opt:
            errs.append(f"[라벨] #cafe 항목 전체 {[n for n, _ in st]} ≠ 폼 {req + opt}")

    # ⑤ #danggeun-guide 필수 항목 라벨 = 작성 폼 라벨 (순서는 달라도 되고, 필수는 집합이 같아야 한다)
    dstart, dsec = danggeun_section(text)
    dfl = danggeun_form_labels(text)
    if not dfl:
        errs.append("[라벨] 작성 폼 F.danggeun 정의를 찾지 못함")
    else:
        dreq, dopt = dfl
        dst = static_labels(dsec)
        if {n for n, r in dst if r} != set(dreq):
            errs.append(f"[라벨] #danggeun-guide 필수 항목 {sorted(n for n, r in dst if r)} ≠ 폼 필수 {sorted(dreq)}")
        extra = [n for n, r in dst if not r and n not in dreq + dopt]
        if extra:
            errs.append(f"[라벨] #danggeun-guide 선택 항목 {extra} 이(가) 폼에 없음")

    # ⑥ #cafe·#danggeun-guide 예시 블록의 옛 라벨 잔존
    for base, body_sec in ((start, sec), (dstart, dsec)):
        for m in re.finditer(r'<div class="ex-b">.*?</div>', body_sec, re.S):
            head = len('<div class="ex-b">')
            body = m.group()[head:]
            for old in OLD_LABELS:
                for lm in re.finditer(r"(?m)^" + re.escape(old) + r" :", body):
                    errs.append(f"[옛 라벨] '{old} :' (줄 {line_of(text, base + m.start() + head + lm.start())})")

    # ⑦ EX(잘된 가이드 예시) 라벨 = 작성 폼 F 라벨 (괄호 부연은 생략 가능, '좋은 점'은 해설이라 제외)
    ft, ex = form_types(text), ex_strings(text)
    for typ, ls in ex.items():
        if typ not in ft:
            errs.append(f"[EX] 폼에 없는 상품 '{typ}'")
            continue
        ok = {strip_paren(x) for x in ft[typ]}
        for ln in ls:
            m = re.match(r"^([^:]{1,40}?) : ", ln)
            if not m or m.group(1) == "좋은 점":
                continue
            if strip_paren(m.group(1)) not in ok:
                errs.append(f"[EX 라벨] {typ}: '{m.group(1)}' 은(는) 폼 라벨 {sorted(ok)} 에 없음")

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
    print(f"PASS {TARGET.name}: 금지어·초성 · 프리미엄 예시 · 필수 라벨 일치 · 옛 라벨 · id·태그 이상 없음")


main()
