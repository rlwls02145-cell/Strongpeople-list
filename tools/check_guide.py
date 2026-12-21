#!/usr/bin/env python3
"""guide.html 자동 검수: ① 타사 실명·상호·브랜드 초성 누출 ② 프리미엄 예시의 댓글2/대댓글2 존재 ③ 중복 id·미닫힘 태그
④ 7개 상품 단독 뼈대(선택 화면·폼·예시·레퍼런스 1개) ⑤ 폐지 문구·보존 단가 ⑥ 폼 라벨=예시 라벨 ⑦ cafe.html 연동.
⑧ 제안서 패키지 카드 수치 = 정가표 계산값.
사용: python tools/check_guide.py [guide.html | v2/guide.html]   (오류가 있으면 종료코드 1)
루트·v2 공통: 히어로에 도움말 1줄(p.gh-help)을 허용하고, 공정위 미표기 옵션이 없어야 한다."""
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
TARGET = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "guide.html"
SITE = TARGET.parent if TARGET.parent.name == "v2" else ROOT  # cafe·index·press 연동을 확인할 폴더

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

PRODUCTS = ["cafe", "cafe-sns", "thread", "blog", "press", "hotdeal", "danggeun"]
# 폐지된 공통 섹션·문구(2026-12-17 대표 지시): 다시 들어오면 실패
REMOVED = ["필수 기재 항목 <span", "추가금 안내", "이 상품 작성하기", "진입 제한", "사전 확인 필요", "카페 성격별 도입부",
           "제목·원고·AS 운영 팁", "<h3>쓰지 않는 표현", "원고 AS", "id=\"cafe-list\"", "공식 단가표", "(고객용)",
           "처음부터 다 볼 필요", "기준</p>", "id=\"pk\"", "id=\"pkList\""]
# 1호기 client_copy 가 읽는 카페 바이럴 필수 라벨(이름·순서 고정)
CAFE_REQ = ["브랜드·제품명", "카페 바이럴 등급", "유형별 건수", "강조 키워드·소구점", "브랜드·상품 설명"]
# 보존 단가(문자열이 폼 정의에 그대로 있어야 한다)
KEEP_PRICES = ["['vip','VIP 카페',18000]", "['vvip','VVIP 카페',50000]", "['night','주말·야간 발행',10000]",
               "디럭스 35,000 · 프리미엄 40,000원/건", "nodisclosure",  # 폐지: 있으면 실패
               "15,000원", "25,000원", "35,000원", "60,000원", "20,000원/건", "23,000원/건"]


def form_defs(text):
    """작성 폼 JS F 의 상품별 {타입: (req 라벨, opt 라벨)}"""
    heads = list(re.finditer(r"(?m)^    '?([a-z-]+)'?:\{label:'", text))
    out = {}
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else text.index("var REVIEW=", h.start())
        blk = text[h.start():end]
        m = re.search(r"req:\[(.*?)\],\s*opt:\[(.*?)\]\}", blk, re.S)
        pick = lambda b: re.findall(r"\bl:'([^']*)'", b)
        out[h.group(1)] = (pick(m.group(1)), pick(m.group(2))) if m else ([], [])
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

    # ④ 7개 상품 단독 뼈대: 폼 정의 · 선택 화면 카드 · 예시 블록 · 레퍼런스 버튼 1개
    defs = form_defs(text)
    for p in PRODUCTS:
        req, opt = defs.get(p, ([], []))
        if len(req) < 3:
            errs.append(f"[뼈대] 작성 폼에 '{p}' 필수 항목이 부족함: {req}")
        if not re.search(r'href="\./guide\.html\?product=%s"' % re.escape(p), text):
            errs.append(f"[뼈대] 선택 화면에 '{p}' 카드가 없음")
    if set(defs) != set(PRODUCTS):
        errs.append(f"[뼈대] 폼 상품 {sorted(defs)} ≠ 7종 {sorted(PRODUCTS)}")
    if defs.get("cafe", ([], []))[0] != CAFE_REQ:
        errs.append(f"[라벨] 카페 바이럴 필수 라벨이 1호기 기준과 다름: {defs.get('cafe', ([], []))[0]}")
    ex_ids = {"cafe": "cafe", "cafe-sns": "cafe-sns", "thread": "thread", "blog": "blog", "press": "press",
              "hotdeal": "hotdeal", "danggeun": "danggeun-guide"}
    for p, i in ex_ids.items():
        if not re.search(r'<div data-for="%s" id="%s">' % (re.escape(p), re.escape(i)), text):
            errs.append(f"[뼈대] ③ 예시 블록 '{p}'(id={i}) 없음")
    if len(re.findall(r'id="wRef"', text)) != 1:
        errs.append("[뼈대] ④ 레퍼런스 버튼(#wRef)이 정확히 1개가 아님")
    body_prod = text[text.index('id="gprod"'):text.index('<footer class="foot">')]
    if len(re.findall(r'href="\./references\.html', body_prod)) != 1:
        errs.append("[뼈대] references.html 링크가 1개가 아님(중복 배치 금지)")
    for need in ('id="gpick"', 'id="gprod"', 'id="write"', 'id="gH1"', "data-item"):
        if need not in text:
            errs.append(f"[뼈대] 필수 마크업 {need} 없음")
    for w in REMOVED:
        if w in text:
            errs.append(f"[폐지 문구] '{w}' 이(가) 다시 들어옴 (줄 {line_of(text, text.index(w))})")
    for w in KEEP_PRICES:
        if "nodisclosure" in w:
            if "nodisclosure" in text or "공정위 문구 미표기" in text:
                errs.append("[폐지] 공정위 미표기 옵션이 다시 들어옴")
        elif w not in text:
            errs.append(f"[단가 보존] '{w}' 이(가) 사라짐")
    # 히어로는 제목만: <section class="hero"> 안에 h1 외 p·span 금지
    hm = re.search(r'<section class="hero">(.*?)</section>', text, re.S)
    hero_body = hm.group(1) if hm else ""
    if hm:  # 제목 + 도움말 1줄
        hero_body = re.sub(r'<p class="gh-help">[^<]*</p>', "", hero_body, count=1)
    if not hm or "<h1" not in hero_body or re.search(r"<(p|span)\b", hero_body):
        errs.append("[히어로] 제목(h1)만 남겨야 함 (p.gh-help 1줄까지)")
    # cafe.html 연동·히어로
    cafe = (SITE / "cafe.html").read_text(encoding="utf-8")
    for w in ("selGuide", "sp_guide_cafes_v1", "guide.html?product=cafe"):
        if w not in cafe:
            errs.append(f"[cafe 연동] cafe.html 에 '{w}' 없음")
    if "sp_guide_cafes_v1" not in text:
        errs.append("[cafe 연동] guide.html 에 sp_guide_cafes_v1 읽기 없음")
    # 양방향 이어달리기: 리스트 3종(from=guide 복원·체크박스·선택 바) + guide 칩·폼 유지
    if "from') !== 'guide'" not in cafe:
        errs.append("[양방향] cafe.html 에 ?from=guide 복원 없음")
    gp = (ROOT / "assets" / "guidepick.js").read_text(encoding="utf-8")
    for w in ("selBar", "selGuide", "from') === 'guide'", "gp-chk"):
        if w not in gp:
            errs.append(f"[양방향] assets/guidepick.js 에 '{w}' 없음")
    for page, key, prod in (("index.html", "sp_guide_hotdeal_v1", "hotdeal"), ("press.html", "sp_guide_press_v1", "press")):
        t = (SITE / page).read_text(encoding="utf-8")
        for w in ("guidepick.js", key, f"product: '{prod}'", "GP.chk"):
            if w not in t:
                errs.append(f"[양방향] {page} 에 '{w}' 없음")
    for w in ("sp_guide_form_v1", "sp_guide_hotdeal_v1", "sp_guide_press_v1", "from=guide", "g-x", "리스트에서 추가·수정"):
        if w not in text:
            errs.append(f"[양방향] guide.html 에 '{w}' 없음")
    hero = re.search(r'<div class="hero">(.*?)<div class="toptools">', cafe, re.S)
    if not hero or re.search(r"공식 단가표|고객용(?! 링크)|처음부터|기준|hero-sub|brand-tag", hero.group(1)):
        errs.append("[cafe 히어로] 부제·태그·기준일 문구가 남아 있음")

    # ⑥ 예시 블록의 옛 라벨 잔존 (파일 전체의 .ex-b)
    a_c = text.index('<div data-for="cafe" id="cafe">')
    a_d = text.index('<div data-for="danggeun" id="danggeun-guide">')
    spans = [(a_c, text.index('<div data-for="cafe-sns"', a_c)), (a_d, text.index("</section>", a_d))]
    for m in re.finditer(r'<div class="ex-b">.*?</div>', text, re.S):
        if not any(x <= m.start() < y for x, y in spans):
            continue
        head = len('<div class="ex-b">')
        body = m.group()[head:]
        for old in OLD_LABELS:
            for lm in re.finditer(r"(?m)^" + re.escape(old) + r" :", body):
                errs.append(f"[옛 라벨] '{old} :' (줄 {line_of(text, m.start() + head + lm.start())})")

    # ⑦ EX(잘된 가이드 예시) 라벨 = 작성 폼 F 라벨 (괄호 부연은 생략 가능, '좋은 점'은 해설이라 제외)
    ft = {k: v[0] + v[1] for k, v in defs.items()}
    ex = ex_strings(text)
    for p in PRODUCTS:
        if p not in ex:
            errs.append(f"[EX] 간단 예시 없음: {p}")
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

    errs += check_static_counts()
    errs += check_packages(ROOT) + check_packages(ROOT / "v2")

    if errs:
        print(f"FAIL {TARGET.name}: {len(errs)}건")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"PASS {TARGET.name}: 금지어·초성 · 프리미엄 예시 · 7개 상품 단독 뼈대 · 폐지 문구 · 단가 보존 · 예시 라벨 일치 · cafe 연동 · id·태그 이상 없음")


def check_static_counts():
    """정적 HTML 숫자 ↔ JSON 건수 일치(동기화 워크플로가 JSON만 갱신해도 어긋남을 잡는다)."""
    import json
    out = []

    def rd(n):
        return (ROOT / n).read_text(encoding="utf-8")

    pd = json.loads(rd("press_data.json"))
    media = len({r[1] for r in pd["rows"] if not re.search(r"\(중단\)\s*$", str(r[1]))})
    pat = re.compile(r"(\d{2,3})(?:개|곳)(?: 제휴)? 매체|언론 (\d{2,3})곳|제3자 언론 <b[^>]*>(\d{2,3})곳")
    for f in ("products.html", "proposal.html", "sns-products.html"):
        for i, ln in enumerate(rd(f).splitlines(), 1):
            for m in pat.finditer(ln):
                n = int(next(g for g in m.groups() if g))
                if n != media:
                    out.append(f"[건수] {f}:{i} 매체 {n} ≠ press_data.json {media} ('{m.group(0)}')")
    rj = json.loads(rd("references_data.json"))
    tot = {k: sum(len(g["rows"]) for g in v) for k, v in rj.items()}
    want = {"stCafe": tot["cafe"], "cCafe": tot["cafe"], "shown": tot["cafe"], "stHot": tot["hotdeal"], "cHot": tot["hotdeal"],
            "stThread": tot["thread"], "cThread": tot["thread"]}
    for page in ("references.html", "v2/references.html"):
        for i, ln in enumerate(rd(page).splitlines(), 1):
            for k, v in want.items():
                m = re.search(r'id="%s">(\d+)<' % k, ln)
                if m and int(m.group(1)) != v:
                    out.append(f"[건수] {page}:{i} #{k}={m.group(1)} ≠ references_data.json {v}")
            m = re.search(r'<span id="listSub">[^<]*?(\d+)건</span>', ln)
            if m and int(m.group(1)) != tot["cafe"]:
                out.append(f"[건수] {page}:{i} #listSub={m.group(1)} ≠ 카페 {tot['cafe']}")
    return out


# 제안서 패키지 정가표(1건, 원·VAT 별도). proposal.html(루트·v2) 단가표에 같은 금액이 있어야 한다.
PRICE = {"카페 바이럴 디럭스": 16000, "카페 후기 디럭스": 16000, "카페 핫딜 디럭스": 49000, "스탠다드": 39000,
         "디럭스": 49000, "커뮤니티 핫딜": 50000, "블로그": 25000, "스레드": 23000,
         "지역 맘카페 디럭스": 35000, "맘카페 디럭스": 35000, "당근 동네생활": 25000,
         "병원 언론 PR": 94000}  # 74,000원 + 원고 작성 20,000원
ITEM = re.compile(r"(.+?) (\d+)건")


def plan_items(s):
    """'블로그 6건 · 스레드 4건' → [(이름, 건수)]"""
    out = []
    for part in re.split(r"·|<br>", s.replace("(원고 작성 포함)", "")):
        m = ITEM.fullmatch(part.strip())
        if not m:
            raise ValueError(part.strip())
        out.append((m.group(1), int(m.group(2))))
    return out


def check_packages(folder):
    out, seen = [], 0
    rel = "v2/" if folder != ROOT else ""
    base = (folder / "proposal.html").read_text(encoding="utf-8")
    for won in (16000, 23000, 25000, 35000, 39000, 49000, 50000):
        if f"{won:,}원" not in base:
            out.append(f"[정가표] {rel}proposal.html 에 {won:,}원 표기가 없음(PRICE 갱신 필요)")
    num = lambda x: float(x.replace(",", ""))
    for f in sorted(folder.glob("proposal*.html")):
        t = f.read_text(encoding="utf-8")
        for card in re.findall(r'<article class="pkx-c[^"]*".*?</article>', t, re.S):
            seen += 1
            try:
                budget = int(re.search(r'class="pkx-b"><b>(\d+)</b>', card).group(1)) * 10000
                shown, price, pct = re.search(r"정가 총 <b>([\d.,]+)만 원</b>.*?<strong>(\d+)만 원</strong><u>(\d+)% 혜택", card, re.S).groups()
                paid_n, free_n, total_n = map(int, re.search(r"유료 (\d+)건 \+ 무료 (\d+)건 = <b>총 (\d+)건", card).groups())
                paid = free = paid_won = free_won = 0
                for li in re.findall(r"<li>(.*?)</li>", card):
                    m = re.fullmatch(r"(.+?) (\d+)건(?: <i>\+ (.*?)무료 (\d+)건</i>)?", li)
                    name, n, fname, fn = m.groups()
                    paid += int(n)
                    paid_won += PRICE[name] * int(n)
                    if fn:
                        free += int(fn)
                        free_won += PRICE[fname.strip() or ("스레드" if name == "블로그" else name)] * int(fn)
                total = paid_won + free_won
                where = f"{rel}{f.name} {budget // 10000}만원 카드"
                if round(num(shown) * 10000) != total:
                    out.append(f"[패키지] {where}: 정가 총 {shown}만 ≠ 계산 {total / 10000:g}만")
                if int(price) * 10000 != budget:
                    out.append(f"[패키지] {where}: 판매가 {price}만 ≠ 예산")
                if int(pct) != int((1 - budget / total) * 100 + 0.5):
                    out.append(f"[패키지] {where}: 혜택 {pct}% ≠ 계산 {(1 - budget / total) * 100:.1f}%")
                if (paid_n, free_n, total_n) != (paid, free, paid + free):
                    out.append(f"[패키지] {where}: 건수 {paid_n}+{free_n}={total_n} ≠ 계산 {paid}+{free}={paid + free}")
                plan = re.search(r'data-plan="([^"]*)"', card).group(1)
                for need in (f"총 {total_n}건", f"정가 총 {shown}만 원 → {price}만 원({pct}% 혜택)"):
                    if need not in plan:
                        out.append(f"[패키지] {where}: 상담 복사 문구에 '{need}' 없음")
            except (AttributeError, KeyError, ValueError) as e:
                out.append(f"[패키지] {rel}{f.name} 카드를 읽지 못함: {type(e).__name__} {e}")
        # 병의원 추천·사다리 구성: 정가 합계 = 유료 구성 합, 무료 추가 상당액 = 무료 구성 합
        for plan in re.findall(r'data-plan="(\d+만 원 구성\|[^"]*정가 합계[^"]*)"', t):
            seen += 1
            m = re.search(r"(\d+)만 원 구성\|유료 (.*?) \(정가 합계 ([\d,]+)원\) · 무료 추가 (.*?) \(([\d,]+)원 상당\)", plan)
            try:
                man, paid_s, paid_won, free_s, free_won = m.groups()
                a = sum(PRICE[k] * n for k, n in plan_items(paid_s))
                b = sum(PRICE[k] * n for k, n in plan_items(free_s))
                if not (a == num(paid_won) == int(man) * 10000) or b != num(free_won):
                    out.append(f"[패키지] {rel}{f.name} {man}만원 구성: 표기 {paid_won}/{free_won} ≠ 계산 {a:,}/{b:,}")
            except (AttributeError, KeyError, ValueError) as e:
                out.append(f"[패키지] {rel}{f.name} 구성 문구를 읽지 못함: {type(e).__name__} {e}")
    if seen < 8:
        out.append(f"[패키지] 검사한 구성이 {seen}개뿐(마크업 변경 확인)")
    return out


main()
