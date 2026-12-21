"""고객 말투(예시 게시글·댓글·인용)는 `~요`체 검사에서 뺀다.

원고 예시는 실제 카페 글 말투여야 팔 수 있는 견본이 되므로 합니다체로 바꾸지 않는다.
빼는 구간: class="ex|ex-b|exb|fb-d|cm" 또는 data-voice 요소, voice:start~voice:end 주석,
“ ” 인용, `제목:`·`본문:`·`댓글:` 로 시작하는 원고 줄, 숫자 지표 '좋아요'.
"""
import re
from html.parser import HTMLParser

CLASSES = {"ex", "ex-b", "exb", "fb-d", "cm"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# 받침 없는 해요체 모음(ㅏㅐㅓㅔㅕㅖㅘㅙㅝㅞ) + 요, 그리고 ~지요·~죠. '개요'·'가요(노래)' 같은 명사는 뺀다.
_STEM = "".join(chr(0xAC00 + i * 588 + v * 28) for i in range(19) for v in (0, 1, 4, 5, 6, 7, 9, 10, 14, 15))
YO = re.compile(r"(?:[%s지]요|죠)(?![가-힣])" % _STEM)


class _Spans(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.off = [0]
        for ln in text.split("\n"):
            self.off.append(self.off[-1] + len(ln) + 1)
        self.stack, self.spans, self.text = [], [], text

    def _pos(self):
        line, col = self.getpos()
        return self.off[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        hit = bool(CLASSES & set((a.get("class") or "").split())) or "data-voice" in a
        self.stack.append((tag, self._pos(), hit))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, start, hit = self.stack[i]
                if hit:
                    self.spans.append((start, self._pos()))
                del self.stack[i:]
                return


def mask(text, html=True):
    """고객 말투 구간을 공백으로 바꾼 사본(길이·줄 수 동일)."""
    spans = []
    if html:
        p = _Spans(text)
        p.feed(text)
        spans += p.spans
    for pat in (r"voice:start.*?voice:end", r"“[^”\n]{0,200}”",
                r"(?:제목|본문|댓글\d?|대댓글\d?|대댓\d?|댓\d)(?:\([^)\n]*\))? ?[:：](?:(?!</p>)[^\n])*", r"좋아요", r"(?<![가-힣])개요", r"forWhom:\[[^\]\n]*\]",
                r"'아직 잘 모르겠어요'", r"'확인해 볼게요'"):
        spans += [m.span() for m in re.finditer(pat, text, re.S if pat.startswith("voice") else 0)]
    out = list(text)
    for a, b in spans:
        for i in range(a, min(b, len(out))):
            if out[i] != "\n":
                out[i] = " "
    return "".join(out)
