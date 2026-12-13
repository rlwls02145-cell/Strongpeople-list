#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""구글시트 → references_data.json 자동 반영 (덧붙이기 전용).

원칙 (CLAUDE.md): 이미 있는 레퍼런스는 고치지도 지우지도 않는다. 시트에서 새로 생긴 URL 만
tools/merge_references.py 의 merge() 로 덧붙인다. 시트에서 행이 사라져도 웹에서는 지우지 않는다.
시트 ID 가 비어 있으면(미설정) 아무것도 하지 않고 건너뛴다.

설정
  REFERENCES_SHEET_ID  환경변수(워크플로 Variables) 또는 아래 REF_SHEET_ID 상수. 시트는 다른 시트처럼 '링크가 있는 모든 사용자 읽기'.
  탭 이름 → references_data.json 키:  REF_TABS
  각 탭 1행은 머리글, 2행부터 데이터. 열 순서(A~E):
    A 그룹(예: 🏥 병의원 · 📌 직영 8개 지면)  B 이름(업체명/콘텐츠명)  C 품목·부가(없어도 됨)  D 유형(없어도 됨)  E URL(필수)
  이름·그룹·URL 중 하나라도 비면 그 행은 건너뛴다.
"""
import csv, io, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import merge_references  # noqa: E402

REF_SHEET_ID = ''  # 레퍼런스 시트 ID — 대표가 시트를 만든 뒤 채운다(환경변수 REFERENCES_SHEET_ID 가 우선)
REF_TABS = {'카페': 'cafe', '핫딜': 'hotdeal', '스레드': 'thread', '인스타': 'insta'}  # blog 는 시트 없음


def sheet_id():
    return (os.environ.get('REFERENCES_SHEET_ID') or REF_SHEET_ID or '').strip()


def fetch_tab(sid, name, tries=3):
    url = 'https://docs.google.com/spreadsheets/d/%s/gviz/tq?tqx=out:csv&sheet=%s' % (sid, urllib.parse.quote(name))
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode('utf-8')
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError('탭 "%s" 읽기 실패: %s' % (name, last))


def parse_rows(text, tab):
    """CSV 본문 → merge_references 입력 형식 목록. 머리글(1행)은 버린다."""
    items = []
    for i, row in enumerate(csv.reader(io.StringIO(text))):
        if i == 0:
            continue
        row = [c.strip() for c in row] + [''] * 5
        group, name, kind, typ, url = row[:5]
        if not (group and name and url.startswith('http')):
            continue
        items.append({'tab': tab, 'group': group, 'n': name, 'k': kind, 't': typ, 'u': url})
    return items


def collect(sid, fetch=fetch_tab):
    items = []
    for name, tab in REF_TABS.items():
        items += parse_rows(fetch(sid, name), tab)
    return items


def url_key(u):
    return str(u).strip().rstrip('/')


def run(data, snap_refs, fetch=fetch_tab):
    """data(references_data.json 내용)에 새 URL 만 덧붙인다.
    snap_refs: 지난 동기화 때 시트에 있던 URL 목록(없으면 None). 돌려주는 값: (추가 건수, 새 스냅숏 URL 목록) / 미설정이면 None.
    스냅숏에 있던 URL 은 웹에서 손으로 지웠더라도 되살리지 않는다(덧붙이기 전용 + 변경 칸만 반영)."""
    sid = sheet_id()
    if not sid:
        print('references: 시트 ID 미설정 — 건너뜀')
        return None
    items = collect(sid, fetch)
    if not items:
        print('references: 시트에서 읽은 행 0건 — 아무것도 쓰지 않음')
        return 0, list(snap_refs or [])
    known = {url_key(u) for u in (snap_refs or [])}
    fresh = [it for it in items if url_key(it['u']) not in known]
    added = merge_references.merge(data, fresh)
    return added, sorted({url_key(it['u']) for it in items})


def save(path, data):
    import json
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
