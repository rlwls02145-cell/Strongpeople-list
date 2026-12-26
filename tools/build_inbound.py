# -*- coding: utf-8 -*-
"""인바운드(과거 거래처 재컨택) 웹 제안서 4종 생성기.

    python tools/build_inbound.py          -> proposal-in-1~4.html 생성
    python tools/build_inbound.py --check  -> 저장된 파일이 최신인지·금지어가 없는지만 확인

proposal.html 의 스타일·섹션을 그대로 가져오고, 첫 화면·문구만 여기서 바꾼다.
proposal.html 을 고쳤으면 다시 실행한다. 바꿀 원문이 사라졌거나 금지어가 있으면 파일을 만들지 않는다.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT
SRC = os.path.join(OUT, "proposal.html")
SITE = "https://rlwls02145-cell.github.io/Strongpeople-list/"

TALLY = "https://tally.so/r/GezMLZ?source=inbound"
KAKAO = "https://pf.kakao.com/_dMQyG"

# 고객 화면에 1자도 나오면 안 되는 말 (과거 종료 사유·내부 구분어·응대 문투·옛 주소)
BANNED = ["미입금", "이탈", "트랙", "단가 이견", "단가 인상", "중단", "계약 해지", "환불", "불만", "클레임", "컴플레인", "항의",
          "눈치", "연체", "잔액", "종료", "선결제", "자체 카페", "자체 네이버 카페", "재가동", "책임 소재", "(광고 · ", "광고 표시 포함", "notion", "노션", "-ad.com", "김포", "source=outbound", "EqWQ7N",
          "진행 중이던", "최근까지", "계약이 끝나", "만료", "해드립니다", "하실 수 있", "약속드립니다", "귀사", "돌립니다", "드뭅니다", "뿐만 아니라", "시너지", "솔루션"]
AGENCY_BANNED = ["tally.so", "무료 샘플", "30초 신청"]


def fail(msg):
    raise SystemExit("[build_inbound] 실패: " + msg)


def swap(html, old, new, count=1):
    n = html.count(old)
    if n != count:
        fail("원문 %d회(기대 %d회): %s" % (n, count, old[:60]))
    return html.replace(old, new)


def swap_opt(html, old, new):
    """v2 원본에서 문구가 이미 바뀌어 없으면 건너뛴다(있으면 1회 치환)."""
    return html.replace(old, new) if html.count(old) == 1 else html


def read(path):
    with io.open(path, encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


# ───────────────────────── proposal.html 에서 부품 꺼내기 ─────────────────────────
def article(src, t):
    m = re.search(r'<article class="type" data-type="%s"[^>]*>.*?\n</article>' % t, src, re.S)
    return m.group(0) if m else fail("article %s 없음" % t)


def section(art, key):
    pat = (r'\n    <section class="sec" id="%s">' % key) if re.match(r"t\d-", key) else (r'\n    <section class="sec %s">' % key)
    m = re.search(pat + r".*?\n    </section>\n", art, re.S)
    return m.group(0) if m else fail("section %s 없음" % key)


# ───────────────────────────────── 새 부품 ─────────────────────────────────
def nums(items):
    return '      <div class="nums">\n' + "".join(
        '        <div class="num"><b>%s</b><span>%s</span></div>\n' % (b, s) for b, s in items) + "      </div>\n"


HOTDEAL = "진행 가능한 핫딜 167곳(네이버 카페 49 + 커뮤니티 118)"
PERK = {False: ("재거래 전용", "경쟁사 비교 리포트 + 무료 기획안·맞춤 샘플 1건"),
        True: ("재거래 파트너 전용", "화이트라벨 제안서 원본 + 파트너 전용 세컨드 단가표")}
CUTOFF = "평일 16시 전 요청 건은 당일 처리합니다."


def perk(agency):
    return '      <p class="in-perk"><b>%s</b> %s<span>%s</span></p>\n' % (PERK[agency] + (HOTDEAL,))


def hero(agency, eyebrow, h1, lede, items, extra=""):
    if agency:
        act = ('      <div class="hero-act">\n'
               '        <a class="hero-cta" href="%s" target="_blank" rel="noopener">카톡으로 물량 보내기 <i aria-hidden="true">→</i></a>\n'
               '        <a class="hero-alt" href="tel:18009014">전화 1800-9014</a>\n'
               '        <p class="hero-sub">클라이언트 업종과 대략 물량만 적으면 됩니다.</p>\n'
               '      </div>\n') % KAKAO
    else:
        act = ('      <div class="hero-act">\n'
               '        <a class="hero-cta" href="%s" target="_blank" rel="noopener">무료 샘플 받기 <i aria-hidden="true">→</i></a>\n'
               '        <a class="hero-alt" href="%s" target="_blank" rel="noopener">카톡으로 바로 묻기</a>\n'
               '        <p class="hero-sub">칸 3개 + 채널 선택이면 끝납니다.</p>\n'
               '      </div>\n') % (TALLY, KAKAO)
    return ('  <section class="hero">\n    <div class="hero-in">\n'
            '      <p class="eyebrow"><i></i>%s</p>\n      <h1>%s</h1>\n      <p class="hero-lede">%s</p>\n'
            % (eyebrow, h1, lede)) + perk(agency) + extra + nums(items) + act + "    </div>\n  </section>\n"


CMP_CSS = (".cmp1{margin-top:18px;border:1px solid #E0DCD4;border-radius:14px;overflow:hidden;background:#FBFAF7}"
           ".cmp1 .r{display:grid;grid-template-columns:130px minmax(0,1fr) minmax(0,1.15fr);border-top:1px solid #E0DCD4}"
           ".cmp1 .r:first-child{border-top:0;background:#F2EFE9;font-weight:800;font-size:13px}"
           ".cmp1 .r>*{padding:14px 16px;line-height:1.55;word-break:keep-all;font-size:14.5px}"
           ".cmp1 .r b{font-weight:800}.cmp1 .r .us{background:#F2F3F5;color:#0B3A41;font-weight:700}"
           ".cmp1 .r:first-child .us{background:#1E6C78;color:#fff}.cmp1 .r .them{color:#4A4742}"
           "@media (max-width:640px){.cmp1 .r{grid-template-columns:1fr 1fr}.cmp1 .r>.k{grid-column:1/-1;padding:10px 14px 0}"
           ".cmp1 .r:first-child>.k{display:none}.cmp1 .r>*{font-size:13.5px;padding:8px 14px 12px}.cmp1 .r:first-child>*{padding:10px 14px}}")


def compare(agency):
    """인바운드 1초 비교표: 일반 실행사 vs 당사 4줄(고객이 다른 견적과 나란히 놓고 결정하도록)."""
    rows = [("채널 운영", "대행사 외주 재위탁", "직접 실행 · 대표 인스타 파워페이지 운영"),
            ("기본 혜택", "건당 단가만 청구",
             "카페·핫딜 <b>1+1</b>, 블로그→스레드·언론→블로그 <b>1+1</b> 무료 결합"),
            ("착수·소통", "영업일 2~3일 대기", "평일 16시 전 요청 당일 처리 · 담당자 직통"),
            ("원고·세팅", "추가 비용·별도 요청",
             "대행사 양식에 맞춘 납품 · 가이드 링크로 작성" if agency else "업종 맞춤 기획 · 가이드 링크로 작성")]
    body = "".join('      <div class="r" role="row"><b class="k">%s</b><span class="them">%s</span><span class="us">%s</span></div>\n' % r for r in rows)
    return ('\n    <section class="sec cmp1-sec" id="in-cmp">\n      <h2>다른 견적과 나란히 놓으면 차이가 보입니다.</h2>\n'
            '      <div class="cmp1" role="table" aria-label="일반 실행사와 강한사람들 비교">\n'
            '      <div class="r" role="row"><span class="k">항목</span><span class="them">일반 실행사</span><span class="us">강한사람들</span></div>\n'
            + body + "      </div>\n    </section>\n")


def why(sec_id, title, cards, agency):
    cta = (('      <a class="why-cta" href="%s" target="_blank" rel="noopener">카톡으로 물량 보내기 <i aria-hidden="true">→</i></a>\n' % KAKAO)
           if agency else
           ('      <a class="why-cta" href="%s" target="_blank" rel="noopener">무료 샘플 받기 <i aria-hidden="true">→</i></a>\n' % TALLY))
    body = "".join("        <article><h3>%s</h3><p>%s</p></article>\n" % c for c in cards)
    return ('\n    <section class="sec why-sec" id="%s">\n      <h2>%s</h2>\n      <div class="why">\n' % (sec_id, title)
            + body + "      </div>\n" + cta + "    </section>\n")


def route(sec_id, kicker, title, rows):
    body = "".join("        <li><b>%s</b><div><h3>%s</h3><p>%s</p></div></li>\n" % r for r in rows)
    return ('\n    <section class="sec" id="%s">\n      <p class="kicker"><b>▶</b> %s <i></i></p>\n      <h2>%s</h2>\n'
            '      <ul class="route">\n%s      </ul>\n    </section>\n') % (sec_id, kicker, title, body)


def mock(lead):
    return ('\n    <section class="sec mk-sec">\n      <p class="mk-lead">%s</p>\n'
            '      <div class="mk" data-scene="general" data-brand="○○ 선크림"></div>\n    </section>\n') % lead


def jump(links):
    return ('    <nav class="jump" aria-label="이 제안서의 목차">\n'
            + "".join('      <a href="#%s">%s</a>\n' % x for x in links) + "    </nav>\n")


def renumber(body):
    """가져온 섹션의 01·02… 번호를 이 문서 순서대로 다시 매긴다."""
    n = [0]

    def rep(m):
        n[0] += 1
        return '<p class="kicker"><b>%02d</b>' % n[0]
    return re.sub(r'<p class="kicker"><b>\d\d</b>', rep, body)


# ───────────────────────────── 일반업체 (1·3) ─────────────────────────────
def no_ad_mark(html):
    """예시 글 안의 광고 꼬리표 잔재를 뺀다(2026-12-20 대표 지시로 v2 전 페이지에서 광고 표시 삭제, 방어용)."""
    return re.sub(r"\s*\(광고 · ○○ 제공\)", "", html)


def general_parts(src):
    a = article(src, 1)
    p = {k: section(a, k) for k in ["t1-weapon", "t1-flow", "t1-expand", "t1-pkg", "t1-insta"]}
    w = p["t1-weapon"]
    w = swap(w, "촬영부터 확산까지 <br>한 팀이 돌립니다", "촬영부터 확산까지 <br>한 팀이 맡습니다")
    w = swap(w, "귀사와 경쟁사 노출 현황", "해당 브랜드와 경쟁사 노출 현황")
    w = swap(w, "<p>이번 달 계약이 끝나 빠진 자리만큼만 연락합니다.</p>", "<p>자리가 있을 때만 새 일을 받습니다.</p>")
    w = swap(w, "월 100곳 상한 · 만료 자리만 접수", "월 100곳 상한")
    p["t1-weapon"] = w
    p["t1-flow"] = swap(p["t1-flow"], "발향 안 돼서 환불할 뻔했는데", "발향 안 돼서 버릴 뻔했는데")
    w = p["t1-weapon"]
    w = swap(w, "자사 스튜디오에서 촬영·제작하고, 대표 인스타 파워페이지와 진행 가능 카페에 올립니다.", "자사 스튜디오에서 촬영·제작하고, 대표 인스타 파워페이지와 네이버 카페 3,000곳 이상에 올립니다.")
    NEW_W = "인스타 221만 · 네이버 카페 3,000곳 이상"
    p["t1-weapon"] = swap_opt(swap_opt(w, "인스타 221만 · 카페 3,000개+", NEW_W), "인스타 221만 · 카페 3,081곳", NEW_W)  # 3,081 은 구버전 표기, 3,000개+ 로 통일(2026-12-20)
    p["t1-flow"] = swap(p["t1-flow"], "이후 순차 발행하고, 1개월 무상 A/S까지 봅니다.", "이후 순차 발행합니다.")
    p["t1-pkg"] = swap_opt(p["t1-pkg"], "고정업체 모집 기간엔 특가를 적용합니다.", "패키지로 묶으면 단가가 내려갑니다.")
    return {k: no_ad_mark(v) for k, v in p.items()}


def merge_insta(p):
    """8단계 07 토글의 대표 지면 묶음을 04 인스타 섹션 한 곳으로 옮긴다(중복 노출 제거)."""
    found = re.findall(r'\n[ \t]*<div class="ig8">.*?</div>(?=\n[ \t]*<div class="ch-btns">)', p["t1-flow"], flags=re.S)
    if len(found) != 1:
        fail("대표 지면 묶음 %d회(기대 1회)" % len(found))
    p["t1-flow"] = swap(p["t1-flow"].replace(found[0], ""), "아래 지면에서 저장과 공유가 붙는 곳을 골라, 처음 보게 만듭니다.",
                        '저장과 공유가 붙는 지면을 골라, 처음 보게 만듭니다. 대표 지면은 <a href="#t1-insta">04 인스타</a>에 모았습니다.')
    fold = ('      <details class="tg" style="margin-top:18px">\n'
            '        <summary><span class="tg-ar" aria-hidden="true">▶</span><span class="tg-t">지면별 대표 게시물 보기</span></summary>\n'
            '        <div class="tg-b">%s\n        </div>\n      </details>\n') % found[0]
    p["t1-insta"] = swap(p["t1-insta"], '      <div class="x12-big">', fold + '      <div class="x12-big">')
    return p


def in1(src):
    p = merge_insta(general_parts(src))
    top = hero(False, "(주)강한사람들 · 예전에 함께한 담당자께",
               "신상품 올렸는데 조용하면, <br><em>본 사람이 없는 겁니다.</em>",
               "인스타 221만에 먼저 띄우고, 스레드에서 말을 붙입니다.\n2단계 상품은 카페 글의 반응을 본 뒤 추천 글로 고칩니다.\n상품 링크 하나면 원고 샘플 1건부터 보냅니다.",
               [('<span data-count>221</span><small>만</small>', "대표 인스타 파워페이지 합산 팔로워"),
                ("<span>3,000</span><small>곳+</small>", "네이버 카페"),
                ("8<small>단계</small>", "촬영부터 언론 PR까지 한 팀"),
                ("<span>60</span><small>%</small>", "패키지 최대 혜택")])
    body = (why("in-new", "그 사이에 <br>세 가지가 늘었습니다.", [
                ("대표 인스타 파워페이지 합산 221만 팔로워", '카페에 올리기 전에 <span class="fx-hl">먼저 눈에 띄게 만듭니다.</span> 일상의 모든것 64.6만부터 먹을까 9.2만까지 대표 파워페이지로 구성했습니다.'),
                ("스레드 후킹 글", "첫 줄에서 손을 멈추게 하고 브랜드명은 마지막 타래에 꺼냅니다. 1건 20,000원부터, 최소 10건입니다."),
                ("2단계 전환형", "일상 질문 글로 댓글을 먼저 모은 다음 추천 글로 고칩니다. 10건 25만 원부터입니다.")], False)
            + compare(False)
            + jump([("in-new", "새로 붙은 것"), ("t1-flow", "8단계"), ("t1-pkg", "패키지"), ("t1-insta", "인스타"), ("in-go", "시작하기")])
            + p["t1-flow"] + p["t1-expand"] + p["t1-pkg"] + p["t1-insta"]
            + mock("광고 본 사람이 검색창에 브랜드를 치면, 이렇게 보이는 것을 목표로 합니다.") + p["t1-weapon"]
            + route("in-go", "Restart", "다시 시작하는 데 링크 하나면 됩니다.", [
                ("01", "상품 링크 보내기", "지금 팔고 있는 상품이나 이번에 밀고 싶은 것 하나만 알려 주면 됩니다."),
                ("02", "비교 리포트와 맞춤 샘플 1건", "계약 얘기 전에 경쟁사 비교 리포트와 기획안·샘플부터 보냅니다. 비용은 없습니다."),
                ("03", "30분 미팅", "서울 당산역 사무실·수도권 방문 또는 비대면 줌(Zoom)으로 합니다.")]))
    return dict(agency=False, top=top, body=body,
                title="신상품 올렸는데 조용하면, 본 사람이 없는 겁니다 | 강한사람들",
                desc="대표 인스타 파워페이지 합산 221만 팔로워, 스레드 후킹 글, 2단계 전환형까지. 상품 링크 하나면 원고 샘플 1건부터 보냅니다.",
                cta=("FREE SAMPLE", "예전 그 상품, <br>지금 방식으로 1건 써 보겠습니다.",
                     "상품 링크부터 보내면 됩니다.\n경쟁사 비교 리포트와 무료 기획안·맞춤 샘플 1건을 보냅니다."))


def in3(src):
    p = merge_insta(general_parts(src))
    top = hero(False, "(주)강한사람들 · 함께 작업한 담당자께",
               "지금 브랜드 이름 쳐 보면 <br><em>첫 화면에 누구 글이 뜹니까?</em>",
               "원고 1건은 비용 없이 먼저 씁니다.\n업종 설명부터 다시 하실 필요 없이 링크 하나면 됩니다.\n동시에 맡는 곳은 100곳까지입니다.",
               [("1<small>건</small>", "무료 원고·기획 샘플"),
                ("<span>100</span><small>곳</small>", "동시 관리 상한"),
                ("1<small>개월</small>", "안에 삭제되면 1회 재진행"),
                ("<span data-count>221</span><small>만</small>", "대표 인스타 파워페이지 합산 팔로워")])
    body = (why("in-now", "검색 첫 화면은 <br>매일 새 글로 바뀝니다.", [
                ("경쟁 상품 글은 오늘도 올라옵니다", '브랜드 이름을 쳐 보면 <span class="fx-hl">누구 글이 먼저 보이는지</span> 바로 확인됩니다.'),
                ("원고 방향부터 바로 잡습니다", "상품 링크와 이번에 밀 것 하나만 알려 주면 됩니다. 긴 설명 자료는 필요 없습니다."),
                ("100곳까지만 맡습니다", "담당자 한 명한테 업체를 몰아주면 결국 원고가 다 복붙이 됩니다. 딱 감당할 수 있는 100곳만 받습니다. (도박·성인·불법 대출 제외)")], False)
            + compare(False)
            + jump([("in-now", "이번에 할 것"), ("in-go", "진행 순서"), ("t1-flow", "8단계"), ("t1-pkg", "패키지"), ("t1-insta", "인스타")])
            + route("in-go", "Restart", "링크 받으면 이렇게 진행합니다.", [
                ("01", "상품 링크 · 채널 확정", "1일차에 상담하고 채널을 정합니다."),
                ("02", "원고 컨펌", "2일차에 원고를 보고 고칠 곳을 말씀해 주시면 됩니다."),
                ("03", "순차 발행 · 삭제 시 1회 재진행", "1개월 안에 삭제된 글은 기존 원고로 1회 무상 재진행합니다.")])
            + p["t1-flow"] + p["t1-expand"] + p["t1-pkg"] + p["t1-insta"]
            + mock("검색창에서 이렇게 보이는 것을 목표로 합니다.") + p["t1-weapon"])
    return dict(agency=False, top=top, body=body,
                title="지금 브랜드 이름 쳐 보면 첫 화면에 누구 글이 뜹니까? | 강한사람들",
                desc="원고 샘플 1건은 비용 없이 먼저 씁니다. 상품 링크 하나면 채널을 다시 잡습니다. 동시 관리 100곳 상한.",
                cta=("FREE SAMPLE", "이번 주에 올릴 원고, <br>1건 먼저 써서 보냅니다.",
                     "상품 링크 하나면 됩니다.\n경쟁사 비교 리포트와 무료 기획안·맞춤 샘플 1건을 보냅니다."))


# ───────────────────────────── 대행사 (2·4) ─────────────────────────────
def agency_parts(src):
    a = article(src, 4)
    p = {k: section(a, k) for k in ["t4-std", "t4-flow", "t4-expand", "t4-insta", "t4-terms", "t4-go"]}
    p["t4-std"] = swap_opt(p["t4-std"], "1개월 안에 삭제된 건은 1회 무상으로 다시 돌립니다.", "1개월 안에 삭제된 건은 1회 무상으로 다시 올립니다.")
    p["t4-flow"] = swap(p["t4-flow"], "송출 후에는 환불이 되지 않습니다.", "송출 후에는 취소할 수 없습니다.")
    p["t4-flow"] = swap(p["t4-flow"], ' data-tab="insta">인스타</button>', ' data-tab="insta">인스타·스레드</button>')
    p["t4-expand"] = swap(p["t4-expand"], "클라이언트 항의가 오기 전에 <br>올리는 방식부터 나눠 둡니다.", "클라이언트 글은 <br>올리는 방식부터 나눠 둡니다.")
    p["t4-std"] = swap(p["t4-std"], "책임 소재를 따지기 전에 재발행합니다.", "1회 다시 올립니다.")
    p["t4-flow"] = swap_opt(p["t4-flow"], "+18,000원 · +50,000원", "+18,000원~ · +50,000원~")
    # v2/ 사본 원본은 아직 옛 말투라 두 문구를 모두 받는다
    p["t4-go"] = swap(p["t4-go"], "단가부터 비교하세요. " if OUT != ROOT else "단가부터 비교하면 됩니다. ", "")
    t = swap(p["t4-terms"], "대량 별도 조건 · 발행 링크 납품 · 선결제", "대량 별도 조건 · 발행 링크 납품 · 세금계산서")
    t = swap(t, "세금계산서 발행 · 선결제 기준", "세금계산서 발행")
    p["t4-terms"] = swap(t, "테스트 물량은 소량으로 먼저 돌려 보고 판단할 수 있습니다.", "카페는 최소 30건, 스레드는 최소 10건부터입니다.")
    p["t4-flow"] = swap_opt(p["t4-flow"], "VIP는 건당 +18,000원, VVIP는 +50,000원입니다.", "VIP는 건당 +18,000원부터, VVIP는 +50,000원부터입니다.")
    return {k: no_ad_mark(v) for k, v in p.items()}


def in2(src):
    p = agency_parts(src)
    top = hero(True, "(주)강한사람들 · 함께 일해 본 대행사 담당자께",
               "수정 물었더니 '확인해 볼게요'? <br><em>또 넘긴 겁니다.</em>",
               "카페·스레드·블로그·언론을 직접 실행합니다.\n보고서는 대행사 이름으로 넘깁니다.\n고정 물량 단가는 따로 맞춥니다.",
               [("<span>3,000</span><small>곳+</small>", "네이버 카페"),
                ("<span>13,000</span><small>원~</small>", "카페 1건 · 최소 30건"),
                ("<span>20,000</span><small>원~</small>", "스레드 1건 · 최소 10건"),
                ("<span data-count>221</span><small>만</small>", "대표 인스타 파워페이지 합산 팔로워")])
    body = (jump([("in-why", "직접 실행"), ("t4-flow", "실행 단가표"), ("t4-expand", "확장 옵션"), ("t4-insta", "인스타"), ("t4-terms", "진행 조건")])
            + why("in-why", "대행사 이름으로 나가는 일이라 <br>밖으로 한 번 더 넘기지 않습니다.", [
                ("재대행 없는 직접 실행", '원고와 수정 요청을 <span class="fx-hl">실행 담당자가 직접 받습니다.</span> ' + CUTOFF),
                ("화이트라벨 납품", "대행사 로고·양식에 맞춰 발행 링크와 삭제·재발행 내역을 회차별로 넘깁니다."),
                ("네이버 카페 3,000곳 이상", "카페는 1건 13,000원(최소 30건)부터, 스레드는 1건 20,000원(최소 10건)부터입니다.")], True)
            + compare(True)
            + p["t4-flow"] + mock("클라이언트 브랜드가 이렇게 보이는 것을 목표로 합니다.")
            + p["t4-std"] + p["t4-expand"] + p["t4-insta"] + p["t4-terms"] + p["t4-go"])
    return dict(agency=True, top=top, body=body,
                title="수정 물었더니 '확인해 볼게요'? 또 넘긴 겁니다 | 강한사람들",
                desc="네이버 카페 3,000곳 이상·스레드·블로그·언론 직접 실행. 화이트라벨 보고서 납품. 실행 단가표를 그대로 적었습니다.",
                cta=("PARTNER", "물량과 클라이언트 업종, <br>카톡 한 줄이면 됩니다.",
                     "화이트라벨 제안서 원본과 파트너 전용 세컨드 단가표를 보냅니다."))


def in4(src):
    p = agency_parts(src)
    top = hero(True, "(주)강한사람들 · 함께해 주신 대행사 담당자께",
               "실행사가 답이 없으면, <br><em>욕은 대행사가 먹습니다.</em>",
               "평일 16시 전 요청 건은 당일 처리합니다.\n대량·고정 물량은 대행사 전용 조건으로 잡습니다.\n클라이언트 가이드는 카톡으로 주시면 바로 맞춥니다.",
               [("당일", "평일 16시 전 요청 건 처리"),
                ("<span>3,000</span><small>곳+</small>", "네이버 카페"),
                ("1<small>개월</small>", "안에 삭제되면 1회 재진행"),
                ("30<small>건~</small>", "카페 최소 진행 수량")])
    body = (jump([("in-why", "거래 조건"), ("t4-std", "대행사 기준"), ("t4-flow", "실행 단가표"), ("t4-insta", "인스타"), ("t4-terms", "진행 조건")])
            + why("in-why", "물량이 고정이면 <br>조건도 따로 잡습니다.", [
                ("담당자 직통 · 당일 수정 대응", '수정 요청은 <span class="fx-hl">실행 담당자가 직접 받습니다.</span> ' + CUTOFF),
                ("대량·고정 거래 조건", "월 물량이 정해지면 대행사 전용 단가로 조율합니다. 카페는 50·100·200·300건 구간 총액이 건당가보다 낮습니다."),
                ("삭제되면 1회 무상 재발행", "1개월 안에 삭제된 글은 다시 올리고, 처리 내역을 보고서에 남깁니다.")], True)
            + compare(True)
            + p["t4-std"] + p["t4-flow"] + mock("클라이언트 브랜드가 이렇게 보이는 것을 목표로 합니다.")
            + p["t4-expand"] + p["t4-insta"] + p["t4-terms"] + p["t4-go"])
    return dict(agency=True, top=top, body=body,
                title="실행사가 답이 없으면, 욕은 대행사가 먹습니다 | 강한사람들",
                desc="평일 16시 전 수정 요청 당일 처리, 대량·고정 물량은 대행사 전용 조건. 네이버 카페 3,000곳 이상·스레드·블로그·언론 직접 실행.",
                cta=("PARTNER", "이번 달 물량, <br>카톡으로 보내면 됩니다.",
                     "클라이언트 업종과 건수만 적으시면 됩니다.\n화이트라벨 제안서 원본과 파트너 전용 세컨드 단가표를 보냅니다."))


# ───────────────────────────────── 조립 ─────────────────────────────────
def build(src, n, spec):
    agency = spec["agency"]
    kind = "4" if agency else "1"
    name = "proposal-in-%d.html" % n

    head = src[:src.index("\n<body")]
    head, c = re.subn(r"<script>\s*/\* 대행사\(type=4\)는.*?</script>\r?\n", "", head, flags=re.S)  # type=4 이동은 proposal.html 전용
    if c != 1:
        fail("type=4 이동 스크립트 %d회" % c)
    head = re.sub(r'<style id="case-prev">.*?</style>\n?', "", head, flags=re.S)  # 제안서 전용 사례 프리뷰 CSS는 인바운드에 불필요
    for pat, val in [(r"(<title>).*?(</title>)", spec["title"]),
                     (r'(<meta property="og:title" content=")[^"]*(")', spec["title"]),
                     (r'(<meta name="twitter:title" content=")[^"]*(")', spec["title"]),
                     (r'(<meta property="og:description" content=")[^"]*(")', spec["desc"]),
                     (r'(<meta name="twitter:description" content=")[^"]*(")', spec["desc"]),
                     (r'(<meta name="description" content=")[^"]*(")', spec["desc"])]:
        head, c = re.subn(pat, lambda m: m.group(1) + val + m.group(2), head)
        if c != 1:
            fail("머리글 %s %d회" % (pat, c))
    head = re.sub(r'<meta name="robots"[^>]*>\r?\n', '', head)  # 원본 태그는 빼고 아래에서 한 번만 넣는다
    head = swap(head, '<meta name="color-scheme"', '<meta name="robots" content="noindex,nofollow">\n<meta name="color-scheme"')

    # 첫 줄이 길어 표지(3D 책) 아랫줄이 잘리지 않게 인바운드에서만 글자를 줄인다
    head = swap(head, "</head>", "<style>.bk .bk-t{font-size:.86em;line-height:1.4}.bk .bk-no{margin:.35em 0 .05em}.bk .bk-c li{line-height:1.3}@media (max-width:860px){.hero-in.has-bk>.bk{order:0}}.in-perk{margin:14px 0 4px;padding:12px 14px;border:1px solid #8FCBD2;color:#fff;font-weight:700;line-height:1.55;word-break:keep-all}.in-perk b{display:block;color:#8FCBD2;font-size:.82em}.in-perk span{display:block;margin-top:6px;font-weight:400;font-size:.86em;opacity:.85}" + CMP_CSS + "</style>\n</head>")
    top = src[src.index("<body"):src.index("\n<nav class=\"pv\"")]
    top = swap(top, '<body data-type="1">', '<body data-type="%s">' % kind)
    if agency:
        top, c = re.subn(r'\r?\n[ \t]*<a class="spsample"[^\n]*?</a>', '', top)
        if c != 1:
            fail("대행사 상단 샘플 버튼 %d회" % c)

    art = ('<article class="type" data-type="%s" data-cover="%d">\n%s\n  <div class="wrap">\n%s  </div>\n</article>\n'
           % (kind, n, spec["top"], renumber(spec["body"])))

    k, h2, sub = spec["cta"]
    if agency:
        btns = ('      <a class="p" href="%s" target="_blank" rel="noopener">카카오 채널로 문의</a>\n'
                '      <a href="tel:18009014">전화 1800-9014</a>\n') % KAKAO
        note = "담당자 직통 <b>wkdwltjs26@strongpeople.co.kr</b>"
    else:
        btns = ('      <a class="p" href="%s" target="_blank" rel="noopener">무료 샘플 받기</a>\n'
                '      <a href="%s" target="_blank" rel="noopener">카카오톡으로 문의</a>\n') % (TALLY, KAKAO)
        note = "칸 3개 · 비용 없음 · 표기 금액은 <b>VAT 별도</b>"
    cta = ('<section class="cta" id="cta" aria-label="상담">\n  <div class="cta-in">\n    <div>\n'
           '      <p class="cta-k">%s</p>\n      <h2>%s</h2>\n      <p class="cta-s">%s</p>\n    </div>\n'
           '    <div class="cta-act">\n%s      <p class="cta-n">%s</p>\n    </div>\n  </div>\n</section>\n') % (k, h2, sub, btns, note)

    tail = src[src.index('<section class="bc"'):]
    # 유형 전환 스크립트(META·CTA)는 인바운드에 필요 없다
    tail, c = re.subn(r"<script>\n\(function \(\) \{\n  var TALLY = .*?\n</script>\n", "", tail, flags=re.S)
    if c != 1:
        fail("유형 전환 스크립트 %d회" % c)
    tail = swap(tail, "var KEY = 'sp.proposal.toggles.v10';", "var KEY = 'sp.proposal.in%d.toggles.v1';" % n)
    hit = len(re.findall(r'<script src="\./assets/cta\.js(?:\?v=\d+)?"', tail))  # 버전은 원본 그대로
    if hit != 1:
        fail("cta.js 연결 %d회(기대 1회)" % hit)

    # 대표 사례 6건: proposal.html 의 마운트 요소를 그대로 가져온다
    case = re.search(r'<div class="wrap hide-t3"><div data-spcase="all"[^>]*></div></div>', src)
    if not case:
        fail("대표 사례 마운트 없음")
    cases = case.group(0) + '\n<script defer src="./assets/cases.js?v=2"></script>\n'

    html = "\n".join([head, top, art, cases, cta, tail])
    html = html.replace("GezMLZ?source=outbound", "GezMLZ?source=inbound")
    html = html.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n<!-- %s : tools/build_inbound.py 가 만든 파일. 직접 고치지 않는다. -->" % name, 1)
    html = re.sub(r'<script>\n/\* 실제 진행 사례 미니 프리뷰.*?</script>\n', '', html, flags=re.S)  # proposal 전용 사례 스크립트는 인바운드에 불필요
    gate(name, html, agency)
    return name, html


def visible(html):
    """고객이 보거나 누르게 되는 부분: 본문·메타·링크. CSS·JS·주석은 뺀다."""
    s = re.sub(r"<!--.*?-->|<style>.*?</style>|<script\b.*?</script>", " ", html, flags=re.S)
    return s


def gate(name, html, agency):
    s = visible(html)
    need = [PERK[agency][1], HOTDEAL, "네이버 카페"] + (["평일 16시 전 요청 건"] if agency else [])
    miss = [w for w in need if w not in s]
    if miss:
        fail("%s 필수 문구 없음 %s" % (name, miss))
    s = s.replace("https://proposal.strongpeople-ad.com/", "")  # 웹 호스팅 도메인(og:image 절대주소)만 허용, 표기·메일은 계속 금지
    bad = [w for w in BANNED + (AGENCY_BANNED if agency else []) if w.lower() in s.lower()]
    if bad:
        ctx = [s[max(0, s.lower().find(w.lower()) - 40): s.lower().find(w.lower()) + 30].replace("\n", " ") for w in bad[:4]]
        fail("%s 금지어 %s | %s" % (name, bad, ctx))


def main():
    src = read(SRC)
    out = [build(src, n, f(src)) for n, f in enumerate([in1, in2, in3, in4], 1)]
    for name, html in out:
        path = os.path.join(OUT, name)
        if "--check" in sys.argv:
            if not os.path.exists(path) or read(path) != html:
                fail("%s 가 최신이 아닙니다. python tools/build_inbound.py 실행" % name)
        else:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(html)
        print("OK", name, len(html.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
