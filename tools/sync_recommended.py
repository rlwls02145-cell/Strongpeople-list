#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""실집행 빈도 → assets/recommended.json 자동 갱신 (추가 전용).

추천은 "실제로 자주 돌린 채널"만 남기는 대표 지시(2026-12-14)에 따른다.
  · 카페  : 카페 발행이력 시트 `발행이력` 탭 D열(카페명) 누적 20건 이상 → cafe.html ⭐ 자주 쓰는 카페
  · 핫딜  : 핫딜 실행 시트 `핫딜 일자별 정리` 탭 L열(채널명) 누적 20건 이상 → index.html 추천 뱃지

집계는 구글 계정 권한이 있는 앱스크립트(apps_script_Code.gs)가 하고, 이 스크립트는 그 결과를 받아
파일에 합치기만 한다(덧셈 전용: 한 번 들어간 추천은 빼지 않는다).

쓰는 법
  python tools/sync_recommended.py --payload payload.json       # 앱스크립트가 보낸 client_payload
  python tools/sync_recommended.py --payload payload.json --dry-run
  python tools/sync_recommended.py --from-xlsx 발행이력.xlsx 핫딜.xlsx   # 로컬 검증용(집계까지 직접)

payload 형식
  {"cafe": ["카페명", ...], "hotdeal": ["채널명", ...], "threshold": 20, "generated_at": "2026-12-14 17:30"}
"""
import argparse
import json
import os
import re
import sys
import time

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import ref_common as rc  # noqa: E402
REC = os.path.join(ROOT, 'assets', 'recommended.json')
CAFE_DATA = os.path.join(ROOT, 'cafe_data.json')
PRICE_DATA = os.path.join(ROOT, 'data.json')

THRESHOLD = 20
SECTIONS = ('cafe_hotdeal', 'comm_hotdeal', 'comm_general')
# index.html 탭 → recommended.json 키
SECTION_KEY = {'cafe_hotdeal': 'cafe', 'comm_hotdeal': 'commHotdeal', 'comm_general': 'commGeneral'}
# cafe.html ⭐ 자주 쓰는 카페 탭 키(index.html 의 'cafe' 와 분리)
CAFE_LIST_KEY = 'cafeList'


def norm(s):
    return re.sub(r'\s+', '', str(s if s is not None else ''))


def clean_names(names):
    """핫딜 채널명 고정 매핑을 적용한다(옛 표기가 추천 목록에 다시 들어오지 않도록)."""
    return [rc.normalize_channel_name(n) for n in (names or [])]


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def data_names():
    """data.json 세 섹션의 채널명 집합(공백 제거 정규화)."""
    d = load(PRICE_DATA, {}) or {}
    out = {}
    for k in SECTIONS:
        out[k] = {norm(r[3]) for r in (d.get(k) or []) if len(r) > 3}
    return out


def cafe_names():
    c = load(CAFE_DATA, {}) or {}
    out = {norm(r[0]) for r in (c.get('cafes') or []) if r}
    # 시트의 옛 표기를 정리한 이름(예: 사과나무맘)도 카페리스트의 공식 이름과 같은 카페로 본다.
    out |= {norm(rc.normalize_channel_name(r[0])) for r in (c.get('cafes') or []) if r}
    return out


def union(old, new):
    """기존 순서를 그대로 두고 새 이름만 뒤에 붙인다(추가 전용)."""
    seen, out = set(), []
    for n in list(old or []) + list(new or []):
        nm = str(n if n is not None else '').strip()
        if not nm or norm(nm) in seen:
            continue
        seen.add(norm(nm))
        out.append(nm)
    return out


def build(payload, cur):
    """payload(집계 결과) + 현재 파일 → 새 recommended.json 내용."""
    cafe_hit = clean_names(payload.get('cafe'))
    hotdeal_hit = clean_names(payload.get('hotdeal'))
    dnames = data_names()
    cnames = cafe_names()

    new = {}
    # cafe.html ⭐ 자주 쓰는 카페: 시트 발행이력 20건 이상 (한 번 들어간 추천은 빼지 않음)
    #   cafeList 가 아직 없는 예전 파일이면, 그때 cafe.html 이 쓰던 cafe 목록을 한 번만 승계한다.
    legacy = [] if (cur or {}).get(CAFE_LIST_KEY) else ((cur or {}).get('cafe') or [])
    new[CAFE_LIST_KEY] = union(union(clean_names((cur or {}).get(CAFE_LIST_KEY)), clean_names(legacy)), cafe_hit)
    # index.html: 핫딜 시트 20건 이상 중 각 탭에 실제로 있는 이름만 (기존 추천 승계)
    for k in SECTIONS:
        hits = [n for n in hotdeal_hit if norm(n) in dnames[k]]
        new[SECTION_KEY[k]] = union(clean_names((cur or {}).get(SECTION_KEY[k])), hits)

    unmatched = {
        'cafe': [n for n in cafe_hit if norm(n) not in cnames],
        'hotdeal': [n for n in hotdeal_hit
                    if not any(norm(n) in dnames[k] for k in SECTIONS)],
    }
    stamp = payload.get('generated_at') or time.strftime('%Y-%m-%d %H:%M')
    meta = {
        'updated_at': time.strftime('%Y-%m-%d'),
        'generated_at': stamp,
        'source': payload.get('source') or 'appsscript',
        'threshold': {'cafe': int(payload.get('threshold') or THRESHOLD),
                      'hotdeal': int(payload.get('threshold') or THRESHOLD)},
        'counts': {'cafeList': len(new[CAFE_LIST_KEY]),
                   'cafe': len(new['cafe']),
                   'commHotdeal': len(new['commHotdeal']),
                   'commGeneral': len(new['commGeneral']),
                   'sheet_cafe': len(cafe_hit),
                   'sheet_hotdeal': len(hotdeal_hit)},
        'unmatched': {k: v for k, v in unmatched.items() if v},
    }
    new.update(meta)
    return new


def from_xlsx(cafe_xlsx, hotdeal_xlsx, tab_cafe='발행이력', tab_hotdeal='핫딜 일자별 정리',
              col_cafe=3, col_hotdeal=11, threshold=THRESHOLD):
    """로컬 xlsx 로 같은 집계를 재현(검증용)."""
    import openpyxl  # noqa: WPS433
    from collections import Counter
    cnt = Counter()
    ws = openpyxl.load_workbook(cafe_xlsx, data_only=True)[tab_cafe]
    for r in ws.iter_rows(min_row=2, values_only=True):
        v = r[col_cafe] if len(r) > col_cafe else None
        if v is None:
            continue
        s = str(v).strip()
        if s:
            cnt[s] += 1
    cafe_hit = [k for k, v in sorted(cnt.items(), key=lambda x: (-x[1], x[0])) if v >= threshold]

    cnt2 = Counter()
    ws2 = openpyxl.load_workbook(hotdeal_xlsx, data_only=True)[tab_hotdeal]
    for r in ws2.iter_rows(min_row=2, values_only=True):
        v = r[col_hotdeal] if len(r) > col_hotdeal else None
        if v is None:
            continue
        s = str(v).strip()
        if s:
            cnt2[s] += 1
    hotdeal_hit = [k for k, v in sorted(cnt2.items(), key=lambda x: (-x[1], x[0])) if v >= threshold]
    return {'cafe': cafe_hit, 'hotdeal': hotdeal_hit, 'threshold': threshold,
            'source': 'xlsx', 'generated_at': time.strftime('%Y-%m-%d %H:%M')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--payload', help='앱스크립트 client_payload JSON 경로')
    ap.add_argument('--from-xlsx', nargs=2, metavar=('CAFE_XLSX', 'HOTDEAL_XLSX'),
                    help='로컬 xlsx 로 집계까지 직접(검증용)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    if a.from_xlsx:
        payload = from_xlsx(*a.from_xlsx)
    elif a.payload:
        payload = load(a.payload, None)
        if not isinstance(payload, dict) or not (payload.get('cafe') or payload.get('hotdeal')):
            print('집계 결과가 없습니다 — 변경 없음 (수동 실행은 앱스크립트가 보낸 payload 가 있어야 반영됩니다).')
            return 0
    else:
        ap.error('--payload 또는 --from-xlsx 가 필요합니다.')

    cur = load(REC, {}) or {}
    new = build(payload, cur)
    before = {k: len(cur.get(k) or []) for k in (CAFE_LIST_KEY, 'cafe', 'commHotdeal', 'commGeneral')}
    after = {k: len(new.get(k) or []) for k in before}
    changed = any(sorted(cur.get(k) or []) != sorted(new.get(k) or []) for k in before)

    print('집계: 카페 %d곳 · 핫딜 %d곳 (기준 누적 %s건 이상)' % (
        len(payload.get('cafe') or []), len(payload.get('hotdeal') or []),
        payload.get('threshold') or THRESHOLD))
    print('추천 목록: ' + ' / '.join('%s %d→%d' % (k, before[k], after[k]) for k in before))
    if new.get('unmatched'):
        print('매칭 안 됨: %s' % json.dumps(new['unmatched'], ensure_ascii=False))
    if not changed:
        print('변경 없음 — 파일을 그대로 둡니다.')
        return 0
    if a.dry_run:
        print('[dry-run] 파일을 쓰지 않았습니다.')
        return 0
    with open(REC, 'w', encoding='utf-8') as f:
        json.dump(new, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('저장: assets/recommended.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
