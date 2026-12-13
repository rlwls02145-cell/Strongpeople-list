#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""references_data.json 에 새 레퍼런스만 덧붙인다. 이미 있는 건은 고치지도 지우지도 않는다.

입력 JSON: [{"tab":"cafe","group":"🏥 병의원","n":"업체명","k":"품목","t":"후기형","u":"https://..."}]
사용: python3 tools/merge_references.py new.json
"""
import json, os, sys

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references_data.json')


def merge(data, items):
    """URL 이 처음 보는 것만 추가하고 추가 건수를 돌려준다."""
    seen = {r['u'].rstrip('/') for groups in data.values() for g in groups for r in g['rows'] if r.get('u')}
    added = 0
    for it in items:
        url = str(it.get('u', '')).strip()
        if not url.startswith('http') or url.rstrip('/') in seen or it.get('tab') not in data or not it.get('n') or not it.get('group'):
            continue
        groups = data[it['tab']]
        group = next((g for g in groups if g['label'] == it['group']), None)
        if group is None:
            group = {'label': it['group'], 'rows': []}
            groups.append(group)
        group['rows'].append({'n': it['n'], 'k': it.get('k', ''), 't': it.get('t', ''), 'u': url})
        seen.add(url.rstrip('/'))
        added += 1
    return added


if __name__ == '__main__':
    with open(PATH, encoding='utf-8') as f:
        data = json.load(f)
    with open(sys.argv[1], encoding='utf-8') as f:
        n = merge(data, json.load(f))
    if n:
        with open(PATH, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print('추가', n, '건')
