#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""강한사람들 시트 → Cloudflare Pages 데이터 갱신 스크립트

구글시트(공개 읽기)에서 gviz CSV를 받아 press_data.json / cafe_data.json 을 다시 만듭니다.
사용법:
    python3 tools/refresh.py            # JSON만 갱신
    python3 tools/refresh.py --push     # 갱신 후 git add/commit/push 까지
"""
import argparse, csv, io, json, os, re, subprocess, sys, time, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
UPDATED = time.strftime('%Y-%m-%d')

PRESS_ID = '1A3J-Kbp4Z2j4ImcpKTsHrp0Gs3JmL8BNmAENPCuzZpA'
PRESS_GID = '1027440759'
CAFE_ID = '1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE'

# (key, 라벨, gid, 열 계열)
#   M = 통합/일반 카페리스트 : 7열부터 전체 조건 열 사용
#   C = 업종(카테고리) 탭    : 7~11열(핫딜게시판·새싹·활성화·랭킹·발행)까지만
#   B = VIP/VVIP/30일AS 탭   : 소속 탭 표시용 (조건 열은 시트마다 순서가 달라 사용하지 않음)
CAFE_TABS = [
    ('main',  '통합 카페리스트', '530794588', 'M'),
    ('detail','일반 카페리스트', '1122795651', 'M'),
    ('vip',   'VIP 카페리스트', '184799773', 'B'),
    ('vvip',  'VVIP 카페리스트', '436077852', 'B'),
    ('as30',  '30일 AS', '1598742796', 'B'),
    ('mom',   '맘/학습맘', '531819510', 'C'),
    ('health','건강/운동/스포츠', '1110604435', 'C'),
    ('life',  '결혼/뷰티/요리/패션', '2042330901', 'C'),
    ('work',  '직장인/업종/창업/취업', '1343937346', 'C'),
    ('edu',   '교육/자격증/유학/이민', '2005241813', 'C'),
    ('money', '부동산/코인/재테크', '147701686', 'C'),
    ('army',  '군인/복지/행정/반려동물', '1755338143', 'C'),
    ('food',  '맛집/문화/캠핑/친목', '523839258', 'C'),
    ('living','생활/인터넷/중고/IT기기', '1531235146', 'C'),
    ('car',   '자동차/자전거', '1600017167', 'C'),
    ('travel','해외/국내여행', '82470851', 'C'),
]
CAFE_TABS = [t if t[0] != 'living' else ('living', '생활/인테리어/중고/IT기기', t[2], t[3]) for t in CAFE_TABS]
PRICE_GID = '1326315769'

PRESS_NOTICE = (
    "강한사람들 / 공식 언론사리스트 안내\n"
    "※ 본 자료는 강한사람들의 업무 협의 과정에서 제공되는 자료입니다.\n"
    "※ 외부 무단 공유 및 2차 활용을 금합니다.\n"
    "언론사 리스트는 당사에서 직접 구축한 자산으로, 무단 배포 및 외부 공유 시 법적 책임이 발생할 수 있습니다.\n"
    "※ 강한사람들은 협력 업체가 없으며, 당사 시트를 무단으로 공유·사용하는 대행사는 모두 사칭입니다. "
    "광고 진행은 반드시 강한사람들에 직접 문의해 주시기 바랍니다."
)
CAFE_NOTICE = (
    "강한사람들 / 공식 카페리스트 안내\n"
    "※ 본 자료는 강한사람들의 업무 협의 과정에서 제공되는 자료입니다.\n"
    "※ 외부 무단 공유 및 2차 활용을 금합니다.\n"
    "카페 리스트는 당사에서 직접 구축한 자산으로, 무단 배포 및 외부 공유 시 법적 책임이 발생할 수 있습니다.\n"
    "※ 발행 가능 여부는 매일 업데이트 됩니다.(AM 11:30)\n"
    "※ 회원수는 큰 변화가 없으므로 3개월마다 업데이트 예정입니다."
)
CAFE_RULES = {
    "cafeHotdeal": [
        "로얄 · 골드 · 프리미엄: 2시간 이내 삭제 시 디럭스 / 스탠다드로 AS 진행",
        "디럭스 · 스탠다드: 2시간 이내 삭제 시 디럭스 / 스탠다드로 AS 진행",
        "🚨 단가는 상시 변경되므로 항상 체크 후 진행해 주세요.",
    ],
    "commHotdeal": [
        "루리웹 · 에펨코리아 · 인스티즈 · 아카라이브: 게시 1시간 이후부터 AS 없음 (삭제 감안 시 진행 가능)",
        "3시간 이내 삭제 시 하위 커뮤니티로 AS (단, 조회수 1천 이상 & 1시간 이상 게시 시 AS 불가)",
        "더쿠 · 뽐뿌 · 인스티즈: AS 불가 / 장수왕 게시 시 실제 상품 구매비용 별도 청구",
    ],
    "commGeneral": [
        "조회수는 상황에 따라 변동 가능 (추가 양식 요청 시 별도 견적 및 협의 필요)",
        "원고는 300자 이내 간단 작성",
        "동시 다업체 진행 불가",
        "게시물 A/S 조건은 24시간 게시 기준 (단, 야간 발행 시 다음날 진행 가능)",
        "견적은 커뮤니티 화력·규제 등을 종합 반영한 수치",
    ],
}

CTRL_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
URL_RE = re.compile(r'^https?://', re.I)


def clean(v):
    return CTRL_RE.sub('', str(v if v is not None else '')).strip()


def num(v):
    s = str(v or '').replace(',', '').replace('₩', '').replace('원', '').strip()
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def fetch_csv(sheet_id, gid, tries=3):
    url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&gid={gid}'
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode('utf-8', 'replace')
            return list(csv.reader(io.StringIO(text)))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(3)


def build_press():
    raw = fetch_csv(PRESS_ID, PRESS_GID)
    seen, rows = set(), []
    group = None
    for r in raw:
        a = clean(r[0]) if len(r) > 0 else ''
        b = clean(r[1]) if len(r) > 1 else ''
        c = clean(r[2]) if len(r) > 2 else ''
        if a and not b:
            continue
        if a:
            group = a
        if not b or b.startswith('언론사명') or b.startswith('해당 리스트'):
            continue
        price = num(c)
        if not group or price is None:
            continue
        k = (group, b, price)
        if k in seen:
            continue
        seen.add(k)
        rows.append({'cat': group, 'name': b, 'price': price})

    cats, idx = [], {}
    for r in rows:
        if r['cat'] not in idx:
            idx[r['cat']] = len(cats)
            cats.append(r['cat'])
    data = {
        'updated': UPDATED,
        'notice': PRESS_NOTICE,
        'cats': cats,
        'rows': [[idx[r['cat']], r['name'], r['price']] for r in rows],
    }
    write('press_data.json', data)
    print('press:', len(rows), '건 /', len(cats), '개 업종')


def parse_cafe_tab(rows, family):
    out = []
    for r in rows:
        if len(r) < 7:
            continue
        uidx = None
        for i, cell in enumerate(r[:8]):
            if URL_RE.match(clean(cell)):
                uidx = i
                break
        if uidx is None or uidx < 4:
            continue
        name = clean(r[uidx - 1])
        if not name:
            continue
        e = {
            'n': name, 'u': clean(r[uidx]),
            'm': num(r[uidx + 1]) if len(r) > uidx + 1 else None,
            'c1': clean(r[0]), 'c2': clean(r[1]), 'r1': clean(r[2]), 'r2': clean(r[3]),
        }
        t = [clean(x) for x in r[uidx + 2:]]
        g = lambda i: t[i] if i < len(t) else ''
        if family in ('M', 'C'):
            e.update({'hd': g(0), 'sap': g(1), 'act': g(2), 'rank': g(3), 'pub': g(4)})
        if family == 'M':
            e.update({'vip': g(5), 'vvip': g(6), 'ban': g(7), 'noEntry': g(8),
                      'risk': g(9), 'del': g(10), 'noname': g(11), 'link': g(12), 'gen': g(13)})
        out.append(e)
    return out


def parse_price_block():
    rows = fetch_csv(CAFE_ID, PRICE_GID)
    cafe, commh, commg = [], [], []
    for r in rows[1:]:
        if len(r) > 7 and clean(r[4]) and clean(r[3]).startswith('₩'):
            cafe.append([num(r[1]), clean(r[2]), num(r[3]), clean(r[4]), clean(r[5]), clean(r[6]), clean(r[7])])
        if len(r) > 13 and clean(r[11]) and clean(r[12]).startswith('₩'):
            commh.append([num(r[10]), clean(r[11]), num(r[12]), clean(r[13])])
        if len(r) > 20 and clean(r[16]) and clean(r[19]).startswith('₩'):
            commg.append([num(r[15]), clean(r[16]), clean(r[17]), clean(r[18]), num(r[19]), clean(r[20])])
    return cafe, commh, commg


def build_cafe():
    merged, order, stats = {}, [], {}
    for key, label, gid, family in CAFE_TABS:
        rows = parse_cafe_tab(fetch_csv(CAFE_ID, gid), family)
        stats[key] = len(rows)
        for e in rows:
            k = e['u'].lower().rstrip('/')
            cur = merged.get(k)
            if cur is None:
                e['tabs'] = [key]
                merged[k] = e
                order.append(k)
            else:
                if key not in cur['tabs']:
                    cur['tabs'].append(key)
                for f in ('c1', 'c2', 'r1', 'r2', 'm', 'hd', 'sap', 'act', 'rank', 'pub',
                          'vip', 'vvip', 'ban', 'noEntry', 'risk', 'del', 'noname', 'link', 'gen'):
                    if not cur.get(f) and e.get(f) and (family in ('M', 'C') or f in ('c1', 'c2', 'r1', 'r2', 'm')):
                        cur[f] = e[f]
        time.sleep(0.5)

    tabs, tab_idx = [], {}
    for key, label, gid, family in CAFE_TABS:
        tab_idx[key] = len(tabs)
        tabs.append([key, label, stats.get(key, 0)])

    c1s, c1_idx, ranks, rank_idx = [], {}, [], {}
    bit = lambda v: 1 if clean(v) else 0
    cafes = []
    for k in order:
        c = merged[k]
        c1 = c.get('c1') or '기타'
        if c1 not in c1_idx:
            c1_idx[c1] = len(c1s)
            c1s.append(c1)
        rank = clean(c.get('rank'))
        if rank and rank not in rank_idx:
            rank_idx[rank] = len(ranks)
            ranks.append(rank)
        cafes.append([
            c['n'], c['u'], c1_idx[c1], c.get('c2', ''), c.get('r1', ''), c.get('r2', ''),
            c.get('m'), rank_idx.get(rank, -1), c.get('act', ''), c.get('pub', ''),
            bit(c.get('hd')), bit(c.get('sap')),
            1 if (c.get('vip') or 'vip' in c['tabs']) else 0,
            1 if (c.get('vvip') or 'vvip' in c['tabs']) else 0,
            clean(c.get('ban')), bit(c.get('noEntry')), clean(c.get('risk')),
            clean(c.get('noname')), bit(c.get('link')), bit(c.get('gen')),
            [tab_idx[t] for t in c['tabs'] if t in tab_idx],
            '',                       # c[21] 3계정 이상 여부(1/0) — sync_spa_accounts.py 가 채운다(시트 미반영이면 빈 칸)
            clean(c.get('del')),      # c[22] 삭제 위험도 (시트 미체크 시 빈 문자열) · c[16] 은 계정 위험도
        ])

    ch, cmh, cmg = parse_price_block()
    data = {
        'updated': UPDATED,
        'notice': CAFE_NOTICE, 'rules': CAFE_RULES,
        'tabs': tabs, 'c1s': c1s, 'ranks': ranks, 'cafes': cafes,
        'cafeHotdeal': ch, 'commHotdeal': cmh, 'commGeneral': cmg,
    }
    write('cafe_data.json', data)
    print('cafe:', len(cafes), '곳 /', len(tabs), '개 탭 / 단가',
          len(ch), '+', len(cmh), '+', len(cmg))


def write(name, data):
    path = os.path.join(ROOT, name)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('저장:', name, os.path.getsize(path), 'bytes')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true', help='갱신 후 git commit/push')
    args = ap.parse_args()

    build_press()
    build_cafe()

    if args.push:
        subprocess.check_call(['git', 'add', 'press_data.json', 'cafe_data.json'], cwd=ROOT)
        subprocess.check_call(['git', 'commit', '-m', f'Refresh sheet data ({UPDATED})'], cwd=ROOT)
        subprocess.check_call(['git', 'push', 'origin', 'main'], cwd=ROOT)
        print('Cloudflare Pages 반영 완료(1~2분 후 적용)')


if __name__ == '__main__':
    main()
