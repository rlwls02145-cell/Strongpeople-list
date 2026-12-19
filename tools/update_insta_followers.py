#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""인스타 164곳 팔로워 갱신 (AI 토큰·크레딧 0, 파이썬 표준 라이브러리만).

v2/instagram.html 은 페이지를 열 때 ../followers.json 을 받아 화면 값을 덮어쓴다.
그래서 followers.json 만 최신이면 화면은 따라온다. 이 파일은 그 갱신 진입점이다.

방법 1 (자동, 기본): 인스타 공식 Graph API — tools/update_followers.py 를 그대로 호출.
  .github/workflows/sync-sheets.yml 이 매일 12:00 KST 에 이미 돌린다. Secrets IG_ACCESS_TOKEN·IG_USER_ID 필요.
  토큰이 없거나 막히면(호출 한도·토큰 만료) 기존 숫자를 그대로 두고 정상 종료한다(안전 스킵).
  프로필 화면 긁기는 쓰지 않는다(CLAUDE.md 규칙: 공식 API 만).
  로컬 실행:  set IG_ACCESS_TOKEN=... & set IG_USER_ID=... & python tools/update_insta_followers.py

방법 2 (수동 보정): 직원이 확인한 값을 CSV(계정,팔로워)로 받아 반영.
  python tools/update_insta_followers.py --csv 확인값.csv
  계정이 followers.json 에 없거나 값이 절반 미만·두 배 초과면 건너뛴다.

--check : 아무것도 쓰지 않고 164곳 계정 일치·오래된(14일 초과) 계정 수만 보고한다.
"""
import csv
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FOLLOWERS = os.path.join(ROOT, 'followers.json')
PAGE = os.path.join(ROOT, 'v2', 'instagram.html')


def load():
    with open(FOLLOWERS, encoding='utf-8') as f:
        return json.load(f)


def page_accounts():
    s = open(PAGE, encoding='utf-8').read()
    return set(re.findall(r'"a":"([A-Za-z0-9._]+)"', s))


def check():
    d, pa = load(), page_accounts()
    acc = d['accounts']
    missing = sorted(pa - set(acc))
    old = [k for k, v in acc.items() if (v.get('checked') or '') < time.strftime('%Y-%m-%d', time.localtime(time.time() - 14 * 86400))]
    print('페이지 계정 %d · followers.json %d · 페이지에만 있음 %d %s · 14일 넘게 미확인 %d' % (len(pa), len(acc), len(missing), missing[:5], len(old)))


def from_csv(path):
    from update_followers import apply
    d = load()
    ok = skip = 0
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.reader(f):
            if len(row) < 2:
                continue
            name = row[0].strip().lstrip('@')
            num = re.sub(r'[^\d]', '', row[1])
            if name in d['accounts'] and num and apply(d['accounts'][name], int(num)):
                d['accounts'][name]['checked'] = time.strftime('%Y-%m-%d')
                ok += 1
            else:
                skip += 1
    d['updated'] = time.strftime('%Y-%m-%d')
    with open(FOLLOWERS, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print('CSV 반영 %d · 건너뜀 %d' % (ok, skip))


if __name__ == '__main__':
    try:
        if '--check' in sys.argv:
            check()
        elif '--csv' in sys.argv:
            from_csv(sys.argv[sys.argv.index('--csv') + 1])
        else:
            import update_followers
            update_followers.main()
    except Exception as e:  # 갱신 실패로 워크플로·화면이 깨지면 안 된다
        print('팔로워 갱신 생략:', type(e).__name__, e)
