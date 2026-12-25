#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""구글시트 → data.json · press_data.json · cafe_data.json 자동 갱신 (GitHub Actions 용).

손으로 고친 값을 지키기 위한 규칙: 지난 동기화 때의 시트 값(tools/sheet_snapshot.json)과 비교해
- 시트에서 실제로 바뀐 칸만 웹에 반영한다.
- 시트가 그대로인 칸은 웹 파일에 있는 값(수기 수정 포함)을 둔다.
- 시트에서 사라진 행은 지우고, 웹에만 따로 넣은 행은 남긴다.
references_data.json 은 이 스크립트가 건드리지 않는다(레퍼런스는 tools/sync_references.py 와 tools/check_links.py 가 전담).
카페 핫딜 채널명은 시트에서 읽는 자리에서 tools/ref_common.py 의 고정 매핑(normalize_channel_name)으로
정리한다 — 시트의 옛 표기가 웹의 정리된 이름을 다시 덮어쓰지 않게 하기 위함이다.
행 수가 20% 넘게 줄면 아무것도 쓰지 않고 실패한다.
"""
import json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import refresh  # noqa: E402
import ref_common as rc  # noqa: E402

SNAP = os.path.join(HERE, 'sheet_snapshot.json')
SECTIONS = ('cafe_hotdeal', 'comm_hotdeal', 'comm_general')
HOTDEAL_NAME_COL = 3  # 시트 '가격표' 카페 핫딜 행에서 채널명이 있는 칸
DRY = False


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def merge(cur, new, snap):
    """{키: {칸: 값}} 3방향 병합. 순서는 시트를 따르고 웹 전용 행은 뒤에 붙는다."""
    out = {}
    for k, n in new.items():
        c, s = cur.get(k), snap.get(k)
        if c is None:
            out[k] = n
        else:
            out[k] = {f: (n[f] if s is not None and n[f] != s.get(f) else c.get(f, n[f])) for f in n}
    for k, c in cur.items():
        if k not in new and k not in snap:
            out[k] = c
    return out


def keyed(rows, key):
    out = {}
    for r in rows:
        k, i = key(r), 2
        while k in out:
            k, i = '%s#%d' % (key(r), i), i + 1
        out[k] = r
    return out


# ── 시트 읽기
def normalize_hotdeal_channels(cafe):
    """시트에서 읽은 카페 핫딜 채널명을 고정 매핀으로 정리한다.

    시트의 옛 표기(안양군포의왕맘·맘스홀릭사과나무·사과나무맘스홀릭 등)가 그대로 들어오면
    지난 스냅숏과 달라진 칸으로 보여 웹의 정리된 이름을 덮어쓰므로, 읽는 자리에서 바로 정리한다.
    """
    for r in cafe.get('cafes') or []:
        if r:
            r[0] = rc.normalize_channel_name(r[0])
    for r in cafe.get('cafeHotdeal') or []:
        if len(r) > HOTDEAL_NAME_COL:
            r[HOTDEAL_NAME_COL] = rc.normalize_channel_name(r[HOTDEAL_NAME_COL])
    return cafe


def from_sheets():
    tmp = tempfile.mkdtemp()
    refresh.ROOT = tmp
    refresh.build_press()
    refresh.build_cafe()
    return load(os.path.join(tmp, 'press_data.json')), normalize_hotdeal_channels(load(os.path.join(tmp, 'cafe_data.json')))


# ── 파일 ↔ {키: 행}
def price_rows(c):
    mem = lambda m: re.sub(r'(?<=[만천\d])이상', ' 이상', m or '')
    hot, seen = [], set()
    for r in c['cafeHotdeal']:
        name = rc.normalize_channel_name(r[3])
        if name in seen:  # 같은 채널명이 두 줄이면 한 줄만 (추천·시트 병합의 키가 채널명이다)
            print('안내: 카페 핫딜 채널명이 겹치는 시트 행을 합칩니다 — %s' % name, file=sys.stderr)
            continue
        seen.add(name)
        hot.append([r[0], '', r[2], name, r[4], r[5], mem(r[6])])
    ok = lambda r: '일베' not in str(r[1])  # 일베는 취급하지 않는다(2026-12-26 대표 지시). 시트에 남아 있어도 넣지 않는다
    return {
        'cafe_hotdeal': hot,
        'comm_hotdeal': [[r[0], '', r[2], r[1], '', '', mem(r[3])] for r in c['commHotdeal'] if ok(r)],
        'comm_general': [[r[0], '', r[4], r[1], r[3] or '-', r[2], mem(r[5])] for r in c['commGeneral'] if ok(r)],
    }


PRICE_F = ('no', 'grade', 'price', 'name', 'board', 'url', 'members')
price_in = lambda rows: keyed([dict(zip(PRICE_F, r)) for r in rows], lambda r: r['name'])
price_out = lambda m: [[r[f] for f in PRICE_F] for r in m.values()]


def press_in(d):
    return keyed([{'cat': d['cats'][r[0]], 'name': r[1], 'price': r[2]} for r in d['rows']],
                 lambda r: r['cat'] + '|' + r['name'])


def cafe_in(d):
    rows = []
    for c in d['cafes']:
        r = {'f%d' % i: v for i, v in enumerate(c)}
        r['f2'] = d['c1s'][c[2]]
        r['f7'] = d['ranks'][c[7]] if c[7] >= 0 else ''
        r['f20'] = [d['tabs'][t][0] for t in c[20]]
        rows.append(r)
    return keyed(rows, lambda r: r['f1'].lower().rstrip('/'))


def cafe_out(m, new, cur):
    c1s, ranks = list(new['c1s']), list(new['ranks'])
    tab_i = {t[0]: i for i, t in enumerate(new['tabs'])}

    def at(lst, v):
        if v not in lst:
            lst.append(v)
        return lst.index(v)

    # c[21](3계정 이상 1/0)은 sync_spa_accounts.py 가 쓰는 칸이라 시트에는 없다 → 항상 지금 웹 값을 그대로 둔다.
    # c[21] 이 채워진 행(= SPA 가 판정한 행)은 c[9]·c[15] 도 SPA 값을 지킨다(시트 '발행' 칸이 바뀌어도 다음 sync-spa 전까지 흔들리지 않게).
    # c[22](삭제 위험도)는 시트에서 오는 값이라 3방향 병합 결과를 쓴다.
    cur_by = {c[1].lower().rstrip('/'): c for c in cur.get('cafes', [])}
    cafes = []
    for r in m.values():
        row = [r['f%d' % i] for i in range(21)]
        old = cur_by.get(r['f1'].lower().rstrip('/'))
        flag = old[21] if old is not None and len(old) > 21 else ''
        if flag in (0, 1):
            row[9], row[15] = old[9], old[15]
        row.append(flag)
        row.append(r.get('f22', old[22] if old is not None and len(old) > 22 else ''))
        row[2] = at(c1s, r['f2'])
        row[7] = at(ranks, r['f7']) if r['f7'] else -1
        row[20] = [tab_i[t] for t in r['f20'] if t in tab_i]
        cafes.append(row)
    return dict(cur, tabs=new['tabs'], c1s=c1s, ranks=ranks, cafes=cafes,
                updated=new['updated'])


def guard(name, new_n, cur_n):
    if new_n < cur_n * 0.8:
        sys.exit('중단: %s 행이 %d → %d 로 크게 줄었습니다. 시트를 확인하세요.' % (name, cur_n, new_n))


def main():
    global DRY
    DRY = '--dry-run' in sys.argv
    press_new, cafe_new = from_sheets()
    price_new = price_rows(cafe_new)
    snap = load(SNAP)
    fresh = {'press': press_new, 'cafe': cafe_new, 'price': price_new}
    if snap is None or '--snapshot' in sys.argv:
        dump(SNAP, fresh)
        print('기준 스냅숏만 저장했습니다.')
        return

    cur_price = load(os.path.join(ROOT, 'data.json'))
    cur_press = load(os.path.join(ROOT, 'press_data.json'))
    cur_cafe = load(os.path.join(ROOT, 'cafe_data.json'))
    for s in SECTIONS:
        guard(s, len(price_new[s]), len(cur_price[s]))
    guard('press', len(press_new['rows']), len(cur_press['rows']))
    guard('cafe', len(cafe_new['cafes']), len(cur_cafe['cafes']))

    out_price = {s: price_out(merge(price_in(cur_price[s]), price_in(price_new[s]), price_in(snap['price'][s])))
                 for s in SECTIONS}
    if out_price != {s: cur_price[s] for s in SECTIONS}:
        dump(os.path.join(ROOT, 'data.json'), dict(cur_price, **out_price), indent=2)
        print('data.json 갱신')

    pm = merge(press_in(cur_press), press_in(press_new), press_in(snap['press']))
    if list(pm.values()) != list(press_in(cur_press).values()):
        cats = list(press_new['cats'])
        for r in pm.values():
            if r['cat'] not in cats:
                cats.append(r['cat'])
        dump(os.path.join(ROOT, 'press_data.json'), dict(
            cur_press, updated=press_new['updated'], cats=cats,
            rows=[[cats.index(r['cat']), r['name'], r['price']] for r in pm.values()]))
        print('press_data.json 갱신')

    cur_m = cafe_in(cur_cafe)
    cm = merge(cur_m, cafe_in(cafe_new), cafe_in(snap['cafe']))
    blocks = {}
    for f in ('cafeHotdeal', 'commHotdeal', 'commGeneral'):
        blocks[f] = cafe_new[f] if cafe_new[f] != snap['cafe'][f] else cur_cafe[f]
    if list(cm.values()) != list(cur_m.values()) or any(blocks[f] != cur_cafe[f] for f in blocks):
        dump(os.path.join(ROOT, 'cafe_data.json'), dict(cafe_out(cm, cafe_new, cur_cafe), **blocks))
        print('cafe_data.json 갱신')

    dump(SNAP, fresh)


def dump(path, data, indent=None):
    if DRY:
        print('[dry-run] %s 를 새로 쓰겠습니다(쓰지 않음)' % os.path.relpath(path, ROOT))
        return
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent,
                  separators=None if indent else (',', ':'))


if __name__ == '__main__':
    main()
