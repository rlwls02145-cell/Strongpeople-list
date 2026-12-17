#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPA_계정(업데이트)2 → cafe_data.json 발행 가능('c[9]') · 진입불가('c[15]') 반영 (GitHub Actions 용).

시트 `SPA_계정(업데이트)2`(`1-t8-QOqdUZeSJ0imCIR_JfJgJmZYAhixKfjneszm0zs`)의
탭 `[신규]맘카페:일반인계정` 은 비공개라 Actions 가 직접 읽지 못한다.
그래서 앱스크립트(apps_script_Code.gs · pushSpaAccounts)가 시트를 읽어 요약 payload 만
workflow_dispatch(`sync-spa.yml`) 로 넘기고, 이 스크립트는 payload 와 cafe_data.json 만으로 갱신한다.

payload (JSON)
  {"v":1, "at":"2026-12-17 17:30:00", "gz":1, "b64":"<gzip+base64 of {\"rows\":[...]}">}
  또는 {"v":1, "rows":[...]} / 단순 배열 [...]  (테스트용)
  rows 한 칸 = [슬러그 또는 카페 URL, H(가능), P(진입불가 0/1)]  — 슬러그가 겹치는 행에만 4번째로 카페명.

반영 규칙 (대표 확정 2026-12-17)
  가능(H) >= 3 이고 진입불가(P) 체크가 아니면 → 발행 가능 : c[9]='O', c[15]=0
  가능(H) <= 2 이거나 진입불가(P) 체크이면    → 별도 문의 : c[9]='X', 진입불가 체크 시 c[15]=1
  가능(H) >= 3 이면 1, 아니면 0 (숫자 H 는 공개 파일에 쓰지 않는다) → c[21] (사내 staff-cafe.html '3계정 이상' 필터용)
  c[22] 삭제 위험도는 refresh.py/sync_sheets.py 가 시트에서 채우며 이 스크립트는 건드리지 않는다.

매칭: cafe_data.json 카페의 c[1] URL 과 슬러그 정규화(cafe.naver.com/<슬러그>)로 1:1.
  - 같은 슬러그가 여러 행이면 이름(4번째 값)으로 먼저 잇고 남은 것은 순서대로 잇는다.
  - URL 표기가 다른 예외(송사모)는 NAME_ALIAS_SLUG 로 잇는다.
매칭 안 된 웹 카페는 건드리지 않는다. 행 수가 크게 줄면(웹 카페 80% 미만) 아무것도 쓰지 않고 실패한다.
"""
import argparse, base64, gzip, json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
CAFE = os.path.join(ROOT, 'cafe_data.json')
MIN_MATCH_RATIO = 0.8

# URL 표기는 다르지만 같은 카페 (웹 카페명 → 시트 URL 슬러그)
#   시트 '송사모' 의 URL 은 대구맘(since 2003)과 같은 daegumam2003 이지만,
#   웹에는 https://cafe.naver.com/songdomommy 로 적혀 있다 (2026-12-17 대조에서 확인).
NAME_ALIAS_SLUG = {
    '송사모': 'daegumam2003',
}

_P_FLAG = {'✔', 'TRUE', 'O', 'V', '✓', 'Y', '1'}


def slug(url):
    """카페 URL → cafe.naver.com 슬러그. ('https://cafe.naver.com/xxx/?tc=..' → 'xxx')"""
    u = re.sub(r'\s+', '', str(url or '').strip().lower())
    m = re.search(r'cafe\.naver\.com/([^/?#]+)', u)
    if m:
        return m.group(1)
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^www\.', '', u)
    return re.sub(r'[?#].*$', '', u).strip('/')


def norm_name(s):
    return re.sub(r'\s+', '', str(s or '')).strip().lower()


def to_int(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        try:
            return int(v)
        except (ValueError, OverflowError):
            return 0
    s = str(v if v is not None else '').replace(',', '').strip()
    if not s:
        return 0
    try:
        return int(float(s))
    except ValueError:
        return 0


def is_checked(v):
    """진입불가(P열) 체크 여부: ✔ / TRUE / O / 1 ... (빈 칸·0·X 는 아님)"""
    if isinstance(v, bool):
        return v
    s = str(v if v is not None else '').strip().upper()
    if not s:
        return False
    return s in _P_FLAG or s == '✓'


def decide(h, p):
    """(가능, 진입불가 체크) → (c[9], c[15])"""
    if is_checked(p):
        return 'X', 1
    return ('O', 0) if to_int(h) >= 3 else ('X', 0)


def load_payload(path):
    with open(path, encoding='utf-8') as f:
        raw = json.load(f)
    if isinstance(raw, list):
        return raw, raw
    if not isinstance(raw, dict):
        raise SystemExit('중단: payload 형식을 알 수 없습니다.')
    body = raw
    if raw.get('gz'):
        b64 = raw.get('b64') or ''
        body = json.loads(gzip.decompress(base64.b64decode(b64)).decode('utf-8'))
    elif 'b64' in raw and 'rows' not in raw:
        body = json.loads(gzip.decompress(base64.b64decode(raw['b64'])).decode('utf-8'))
    rows = body.get('rows') if isinstance(body, dict) else body
    if not isinstance(rows, list):
        raise SystemExit('중단: payload 에 rows 가 없습니다.')
    return rows, raw


def parse_rows(rows):
    """payload rows → [{s:슬러그, h, p, n:이름(있으면)}]"""
    out = []
    for r in rows:
        if isinstance(r, dict):
            out.append({'s': slug(r.get('u') or r.get('url') or r.get('slug') or r.get('s')),
                        'h': r.get('h', 0), 'p': r.get('p', ''),
                        'n': r.get('n') or r.get('name') or ''})
        elif isinstance(r, (list, tuple)) and len(r) >= 3:
            out.append({'s': slug(r[0]), 'h': r[1], 'p': r[2],
                        'n': str(r[3]).strip() if len(r) > 3 and r[3] is not None else ''})
    return [x for x in out if x['s']]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--payload', required=True, help='앱스크립트가 넘긴 요약 payload JSON 파일')
    ap.add_argument('--dry-run', action='store_true', help='파일을 쓰지 않고 결과만 출력')
    args = ap.parse_args()

    rows_raw, raw_obj = load_payload(args.payload)
    prow = parse_rows(rows_raw)
    if not prow:
        raise SystemExit('중단: payload rows 가 비어 있습니다.')

    with open(CAFE, encoding='utf-8') as f:
        data = json.load(f)
    cafes = data.get('cafes') or []
    if not cafes:
        raise SystemExit('중단: cafe_data.json 에 cafes 가 없습니다.')

    # ── 슬러그로 묶기
    web_slug = [slug(c[1]) for c in cafes]
    web_by_slug = defaultdict(list)
    for i, s in enumerate(web_slug):
        web_by_slug[s].append(i)
    sheet_by_slug = defaultdict(list)
    for r in prow:
        sheet_by_slug[r['s']].append(r)

    paired = {}      # web idx → payload row
    used = set()     # payload row id()

    # 1) 같은 슬러그 1:1
    for s, idxs in web_by_slug.items():
        cand = sheet_by_slug.get(s) or []
        if not cand:
            continue
        if len(idxs) == 1 and len(cand) == 1:
            paired[idxs[0]] = cand[0]
            used.add(id(cand[0]))
            continue
        # 여러 행: 이름이 오면 이름으로 먼저 잇고, 남은 것은 순서대로
        rest_idx = list(idxs)
        rest_cand = list(cand)
        for i in list(rest_idx):
            nm = norm_name(cafes[i][0])
            hit = next((c for c in rest_cand if c['n'] and norm_name(c['n']) == nm), None)
            if hit is not None:
                paired[i] = hit
                used.add(id(hit))
                rest_idx.remove(i)
                rest_cand.remove(hit)
        for i, c in zip(rest_idx, rest_cand):
            paired[i] = c
            used.add(id(c))

    # 2) URL 표기가 다른 예외(송사모 등): 남은 시트 행에서 슬러그로 찾아 잇는다
    alias_hits = []
    for i, c in enumerate(cafes):
        if i in paired:
            continue
        target = NAME_ALIAS_SLUG.get(norm_name(c[0]))
        if not target:
            continue
        left = [r for r in (sheet_by_slug.get(target) or []) if id(r) not in used]
        if left:
            paired[i] = left[0]
            used.add(id(left[0]))
            alias_hits.append((c[0], c[1], target))

    matched = len(paired)
    unmatched_web = [cafes[i][0] for i in range(len(cafes)) if i not in paired]
    unmatched_sheet = [r for r in prow if id(r) not in used]
    print('payload rows: %d (매칭 %d) · 웹 카페 %d · 슬러그 매칭 %d + 예외 %d · 웹 미매칭 %d · 시트 미매칭 %d' % (
        len(prow), matched, len(cafes), matched - len(alias_hits), len(alias_hits),
        len(unmatched_web), len(unmatched_sheet)))
    for nm, url, target in alias_hits:
        print('  예외 매칭: %s → 시트 슬러그 %s' % (nm, target))
    if unmatched_web[:5]:
        print('  웹 미매칭 예: %s' % ', '.join(unmatched_web[:5]))

    if matched < len(cafes) * MIN_MATCH_RATIO:
        raise SystemExit('중단: 매칭 %d / %d 로 너무 적습니다(%.0f%% 미만). payload 와 시트를 확인하세요.' % (
            matched, len(cafes), MIN_MATCH_RATIO * 100))

    # ── 규칙 적용
    changes = []
    h_changed = 0
    dist = defaultdict(int)
    for i, r in paired.items():
        c = cafes[i]
        n9, n15 = decide(r['h'], r['p'])
        o9, o15 = c[9], int(c[15] or 0)
        nh = 1 if to_int(r['h']) >= 3 else 0   # 3계정 이상 여부만 저장(가능 계정 수 숫자는 공개 JSON 에 노출 금지)
        oh = c[21] if len(c) > 21 else None
        dist[(n9, n15)] += 1
        if o9 != n9 or o15 != n15:
            changes.append((i, c[0], o9, o15, n9, n15, r['h'], r['p']))
            c[9] = n9
            c[15] = n15
        if oh != nh:   # c[21] = 3계정 이상 여부(1/0). staff-cafe.html '3계정 이상' 필터용 (고객용 cafe.html 은 읽지 않음)
            while len(c) < 22:
                c.append('')
            c[21] = nh
            h_changed += 1
        while len(c) < 23:   # c[22] 삭제 위험도 자리(없으면 빈 칸)
            c.append('')

    kinds = defaultdict(int)
    for _, _, o9, o15, n9, n15, _, _ in changes:
        kinds['c9 %s→%s' % (o9 or '∅', n9)] += 1
        if o15 != n15:
            kinds['c15 %d→%d' % (o15, n15)] += 1
    print('규칙 결과 분포: 발행 가능(O,0) %d · 별도 문의(X,0) %d · 별도 문의+진입불가(X,1) %d' % (
        dist[('O', 0)], dist[('X', 0)], dist[('X', 1)]))
    print('변경 %d건 · %s' % (len(changes), ' · '.join('%s %d' % kv for kv in sorted(kinds.items()))))
    for ch in changes:
        print('  [%d] %s : c9 %s→%s · c15 %d→%d (H=%s P=%s)' % (
            ch[0], ch[1], ch[2] or '∅', ch[4], ch[3], ch[5], ch[6], ch[7]))

    print('c[21] 3계정 이상(1/0) 갱신 %d건' % h_changed)
    if not changes and not h_changed:
        print('변경 없음')
        return
    if args.dry_run:
        print('[dry-run] cafe_data.json 을 쓰지 않았습니다.')
        return
    with open(CAFE, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('cafe_data.json 저장 완료 (%d bytes)' % os.path.getsize(CAFE))


if __name__ == '__main__':
    main()
