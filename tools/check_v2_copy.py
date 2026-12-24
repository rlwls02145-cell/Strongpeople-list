#!/usr/bin/env python3
"""고객 화면 금지·구버전 문구 차단 게이트 (2026-12-21 10차 · 루트 정본).

    python tools/check_v2_copy.py        # 루트의 *.html · assets/*.js 에 1건이라도 있으면 종료코드 1
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from voice import YO, mask  # noqa: E402

# 고객 말투 예시만 모아 둔 생성기 (원고 견본이라 `~요`체 검사에서 통째로 제외)
VOICE_FILES = {"grades.js", "mock.js"}

RULES = [
    ("과도한 격식체", r"(?:하|주|보|으)십시오"),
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
    ("가구매", r"가구매"),
    ("옛 카페 수", r"(3,081|2,981|(?<!\d)(3081|2981)\s*(곳|개))"),
    ("24시간 이내", r"24시간\s*이내"),
    ("옛 카페 수 3,080", r"3,080|(?<!\d)3080\s*(곳|개)"),
    ("30초 신청", r"30초\s*신청"),
    ("조작 안내", r"누르면 .*펼쳐집니다"),
    ("1+1 부연", r"1건 신청하면 1건이 더 올라갑니다"),
    # 11차(2026-12-21): 폐지한 문구·구조
    ("1+1 미적용", r"1\+1\s*미적용"),
    ("상단 2줄 목차", r'class="(chapbar|stickstack)'),
    ("옛 탭 하단 버튼", r"단가·가이드 (보기|보러)"),
    ("옛 모달 문구", r"커스터마이징합니다|카톡 한 줄 로"),
    # F-4(2026-12-23): 구버전 재발 차단. 파워페이지 구단가는 120만원 같은 현행 금액과 겹치지 않게 앞 숫자를 막는다.
    ("구단가 20만원~", r"(?<![\d,])20만\s*원\s*~"),
    ("옛 시간 18~19시", r"18\s*~\s*19시|(?<!\d)19시\s*전"),
    ("구단가 29,000", r"(?<![\d,])29,000"),
    # type 을 붙인 질문형 링크는 현행이라 통과, 유형 없는 옛 링크만 차단
    ("병의원 유형 없는 링크", r"tab=cafe&(?:amp;)?group=병의원(?!&(?:amp;)?type=)"),
    ("옛 노션·구글시트 링크", r"notion\.(so|site|com)/|docs\.google\.com"),
]


# 대표가 문장 그대로 확정한 문구(2026-12-22, 15차 2-1). 이 파일·이 문장만 ~요체 검사에서 뺀다.
# cafe·press 의 '보내 주세요' 3문장은 대표 지정 문구(2026-12-22, 17차 3회).
YO_OK = {'products.html': ('업종에 맞는 채널부터 골라 보세요.',),
         'cafe.html': ('이 링크를 고객에게 보내 주세요.', '카톡에 붙여넣어 주세요.'),
         'press.html': ('이 링크를 고객에게 보내 주세요.', '이름만 보내 주세요.'),
         # 대표 지정 문구(2026-12-22, 17차 4B): 견적 복사 안내.
         # 대표 지정 문구(17차 4E): 메타 설명.
         'index.html': ('카톡 상담에 붙여넣어 주세요.', '원하는 금액대만 골라 보세요.')}

# 대표 지정 문구(2026-12-22, 15차 2-3): 스레드 1단계 안내 한 줄만 '1+1 미적용' 검사에서 뺀다.
ONEPLUS_OK = '단독 주문 시 1+1 미적용 · 3단계 주문 시 무료 제공'


def main():
    files = []
    files += [f for f in sorted(ROOT.glob("*.html")) if f.name != "staff-cafe.html"]  # 사내 전용은 제외
    files += sorted((ROOT / "assets").glob("*.js"))
    if len(files) < 25:
        print(f"FAIL check_v2_copy: 검사 대상이 {len(files)}개뿐입니다")
        sys.exit(1)
    errs = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        if f.name not in VOICE_FILES:
            masked = mask(text, f.suffix == ".html")
            for ok in YO_OK.get(f.name, ()):
                masked = masked.replace(ok, " " * len(ok))
            for m in YO.finditer(masked):
                n = masked.count("\n", 0, m.start()) + 1
                errs.append(f"[~요체] {f.relative_to(ROOT).as_posix()}:{n} …{text[max(0, m.start() - 30): m.end() + 10].strip()}…")
        for n, line in enumerate(text.splitlines(), 1):
            if f.suffix == '.html' and re.search(r'''tally\.so/r/GezMLZ["']''', line):
                errs.append(f"[source 없는 탈리 링크] {f.name}:{n}")
            for name, pat in RULES:
                hay = line.replace(ONEPLUS_OK, '') if name == '1+1 미적용' and f.name in ('products.html', 'sns-products.html') else line
                m = re.search(pat, hay)
                if m:
                    ctx = hay[max(0, m.start() - 30): m.end() + 30].strip()
                    errs.append(f"[{name}] {f.relative_to(ROOT).as_posix()}:{n} …{ctx}…")
    if errs:
        print(f"FAIL check_v2_copy: {len(errs)}건")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"PASS check_v2_copy: {len(files)}개 파일 · 금지 규칙 {len(RULES)}종 0건")


if __name__ == "__main__":
    main()
