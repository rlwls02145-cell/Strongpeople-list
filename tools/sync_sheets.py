#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""구글시트 → data.json · press_data.json · cafe_data.json 자동 갱신 (GitHub Actions 용).

손으로 고친 값을 지키기 위한 규칙: 지난 동기화 때의 시트 값(tools/sheet_snapshot.json)과 비교해
- 시트에서 실제로 바뀐 칸만 웹에 반영한다.
- 시트가 그대로인 칸은 웹 파일에 있는 값(수기 수정 포함)을 둔다.
- 시트에서 사라진 행은 지우고, 웹에만 따로 넣은 행은 남긴다.
references_data.json 은 tools/sync_references.py 가 덧붙이기만 한다(시트 ID 미설정이면 건너뜀, 기존 건 삭제·수정 없음).
행 수가 20% 넘게 줄면 아무것도 쓰지 않고 실패한다.
"""
import json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import refresh  # noqa: E402
import sync_references  # noqa: E402

SNAP = os.path.join(HERE, 'sheet_snapshot.json')
SECTIONS = ('cafe_hotdeal', 'comm_hotdeal', 'comm_general')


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
def from_sheets():
    tmp = tempfile.mkdtemp()
    refresh.ROOT = tmp
    refresh.build_press()
    refresh.build_cafe()
    return load(os.path.join(tmp, 'press_data.json')), load(os.path.join(tmp, 'cafe_data.json'))


# ── 파일 ↔ {키: 행}
def price_rows(c):
    mem = lambda m: re.sub(r'(?<=[만천\d])이상', ' 이상', m or '')
    return {
        'cafe_hotdeal': [[r[0], '', r[2], r[3], r[4], r[5], mem(r[6])] for r in c['cafeHotdeal']],
        'comm_hotdeal': [[r[0], '', r[2], r[1], '', '', mem(r[3])] for r in c['commHotdeal']],
        'comm_general': [[r[0], '', r[4], r[1], r[3] or '-', r[2], mem(r[5])] for r in c['commGeneral']],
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

    cafes = []
    for r in m.values():
        row = [r['f%d' % i] for i in range(21)]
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
    press_new, cafe_new = from_sheets()
    price_new = price_rows(cafe_new)
    snap = load(SNAP)
    fresh = {'press': press_new, 'cafe': cafe_new, 'price': price_new}
    if snap is None or '--snapshot' in sys.argv:
        refs_snap = refs_sync(None, apply=False)
        if refs_snap is not None:
            fresh['references'] = refs_snap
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

    refs_snap = refs_sync(snap.get('references'), apply=True)
    if refs_snap is None:  # 미설정·실패 → 지난 기록 유지
        refs_snap = snap.get('references')
    if refs_snap is not None:
        fresh['references'] = refs_snap
    dump(SNAP, fresh)


def refs_sync(snap_refs, apply):
    """references_data.json 덧붙이기. 실패해도 위 3종 동기화는 이미 끝났으므로 경고만 남기고 넘어간다."""
    path = os.path.join(ROOT, 'references_data.json')
    try:
        data = load(path)
        res = sync_references.run(data, snap_refs)
        if res is None:
            return None
        added, urls = res
        if apply and added:
            sync_references.save(path, data)
            print('references_data.json 덧붙임 %d건' % added)
        return urls
    except Exception as e:  # noqa: BLE001
        print('::warning::references 동기화 건너뜀: %s' % e)
        return None


def dump(path, data, indent=None):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent,
                  separators=None if indent else (',', ':'))


if __name__ == '__main__':
    main()
