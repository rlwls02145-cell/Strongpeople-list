#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""followers.json 의 인스타 팔로워 수를 1,000명 단위로 갱신한다.

인스타그램 공식 Graph API(business_discovery)만 쓴다. 프로필 화면은 긁지 않는다.
필요한 값(저장소 Secrets): IG_ACCESS_TOKEN, IG_USER_ID (우리 인스타 비즈니스 계정)
- 값이 없거나, 조회에 실패하거나, 비즈니스·크리에이터 계정이 아니면 기존 숫자를 그대로 둔다.
- 어떤 경우에도 실패 코드로 끝내지 않는다.
- 호출 한도에 걸리면 멈추고, 다음 실행 때 확인한 지 오래된 계정부터 이어서 본다.
"""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PATH = os.path.join(ROOT, 'followers.json')
VERSION = os.environ.get('IG_API_VERSION') or 'v23.0'
STOP_CODES = {4, 17, 32, 190, 613}   # 호출 한도 · 토큰 만료


class Stop(Exception):
    pass


def fetch(username, user_id, token):
    fields = 'business_discovery.username(%s){followers_count}' % username
    url = 'https://graph.facebook.com/%s/%s?%s' % (VERSION, user_id, urllib.parse.urlencode({'fields': fields}))
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)['business_discovery']['followers_count']
    except urllib.error.HTTPError as e:
        try:
            code = json.load(e).get('error', {}).get('code')
        except ValueError:
            code = None
        if code in STOP_CODES or e.code == 429:
            raise Stop('API 코드 %s' % code)
        return None
    except (OSError, ValueError, KeyError):
        return None


def apply(entry, count):
    """1,000명 단위로 반영. 절반 미만이나 두 배 초과는 잘못 읽은 것으로 보고 버린다."""
    if not isinstance(count, int) or count <= 0:
        return False
    new, old = int(count / 1000 + 0.5) * 1000, entry.get('followers')
    if not new or (old and not old * 0.5 <= new <= old * 2) or new == old:
        return False
    entry['followers'] = new
    return True


def main(get=fetch):
    token, user_id = os.environ.get('IG_ACCESS_TOKEN'), os.environ.get('IG_USER_ID')
    if not token or not user_id:
        print('IG_ACCESS_TOKEN / IG_USER_ID 가 없어 팔로워 갱신을 건너뜁니다.')
        return
    with open(PATH, encoding='utf-8') as f:
        data = json.load(f)
    today = time.strftime('%Y-%m-%d')
    ok = changed = failed = 0
    try:
        for name, entry in sorted(data['accounts'].items(), key=lambda kv: kv[1].get('checked') or ''):
            if not re.fullmatch(r'[A-Za-z0-9._]+', name):
                continue
            count = get(name, user_id, token)
            entry['checked'] = today
            if count is None:
                failed += 1
                continue
            ok += 1
            changed += apply(entry, count)
            time.sleep(1)
    except Stop as e:
        print('중단:', e, '— 남은 계정은 다음 실행 때 확인합니다.')
    if ok:
        data['updated'] = today
    with open(PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('조회 성공 %d · 변경 %d · 실패 %d' % (ok, changed, failed))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # 팔로워 갱신 때문에 워크플로가 실패하면 안 된다
        print('팔로워 갱신 생략:', type(e).__name__)
