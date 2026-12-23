"""오프라인 마트 행사 판정·이동 회귀 테스트. 실행: python tools/test_offline_mart.py"""
import copy
import sys

from sync_references import is_offline_mart, move_offline_mart

sys.stdout.reconfigure(encoding="utf-8")

OFFLINE = ["세이브존 대전점 특가", "롯데마트 전단지 행사", "백화점 창립 주년 행사",
           "홈플러스 주말 행사", "이마트 마트 행사"]
ONLINE = ["이마트몰) 신라면 20입 특가", "네이버) 생수 2L 12병", "쿠팡) 프로틴 할인",
          "[11번가] 주년 행사 특가", "G마켓) 커피 1+1"]

fails = []
count = 0


def check(name, got, want):
    global count
    count += 1
    if got != want:
        fails.append(f"{name}: 기대 {want!r} / 실제 {got!r}")


def rows(data, tab):
    return [r["n"] for g in data.get(tab, []) for r in g["rows"]]


for title in OFFLINE:
    check(title, is_offline_mart(title), True)
for title in ONLINE:
    check(title, is_offline_mart(title), False)

data = {"hotdeal": [{"label": "기타", "rows": [
    {"n": ONLINE[0], "u": "https://cafe.naver.com/sample/1"},
    {"n": OFFLINE[0], "u": "https://cafe.naver.com/sample/2"},
]}], "cafe": []}

check("1회차 이동 건수", move_offline_mart(data), 1)
check("1회차 hotdeal", rows(data, "hotdeal"), [ONLINE[0]])
check("1회차 cafe", rows(data, "cafe"), [OFFLINE[0]])
after_first = copy.deepcopy(data)
check("2회차 이동 건수", move_offline_mart(data), 0)
check("2회차 데이터 동일", data, after_first)

if fails:
    print(f"FAIL test_offline_mart: {len(fails)}/{count}건")
    print("\n".join(fails))
    sys.exit(1)
print(f"PASS test_offline_mart: {count}건 OK")
