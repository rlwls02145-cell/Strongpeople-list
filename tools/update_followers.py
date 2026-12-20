#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""followers.json 의 인스타 팔로워 수를 1,000명 단위로 갱신한다 (2026-12-20 대표 지시).

로그인·세션 없이 비로그인 Playwright(크롬)로 각 채널의 공개 프로필
(https://www.instagram.com/<계정>/)을 열어 페이지 메타(og:description)에 적힌 팔로워 수를 직접 읽는다.
토큰·Secrets·쿠키는 쓰지 않는다.
- 로그인 벽·차단·형식 변경으로 읽지 못하면 그 채널은 기존 숫자를 유지한다.
- 연속 3회 못 읽으면(차단으로 보고) 즉시 멈추고 다음 실행 때 확인한 지 오래된 계정부터 이어간다.
- 요청 사이 딜레이를 두고, 어떤 경우에도 실패 코드로 끝내지 않는다.
- 절반 미만·두 배 초과로 튀는 값은 잘못 읽은 것으로 보고 버린다(apply).
- 옵션: --dry (파일을 쓰지 않고 읽은 값만 출력) · --limit N (앞에서 N개만) · 환경변수 IG_DELAY(초)
"""
import json, os, re, sys, time

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PATH = os.path.join(ROOT, 'followers.json')
MIRROR = os.path.join(ROOT, 'v2', 'assets', 'followers.json')   # v2 사본(같은 내용)
DELAY = float(os.environ.get('IG_DELAY') or 4)   # 요청 간 딜레이(초)
MAX_MISS = 3                                     # 연속 실패 상한
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Safari/537.36')
UNIT = {'k': 1e3, 'K': 1e3, 'm': 1e6, 'M': 1e6, '천': 1e3, '만': 1e4, '억': 1e8}


class Stop(Exception):
    pass


def parse_count(html):
    """메타 설명에서 팔로워 수를 정수로. 못 찾으면 None."""
    for pat in (r'([\d.,]+)\s*([KkMm천만억])?\s*(?:명)?\s*Followers', r'팔로워\s*([\d.,]+)\s*([KkMm천만억])?'):
        m = re.search(pat, html)
        if m:
            try:
                return int(float(m.group(1).replace(',', '')) * UNIT.get(m.group(2) or '', 1))
            except ValueError:
                return None
    return None


class Browser:
    """비로그인 Playwright 크롬 한 개를 열어 두고 계정마다 새 탭으로 읽는다."""

    def __init__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self._br = self._pw.chromium.launch(headless=True)
        self._ctx = self._br.new_context(user_agent=UA, locale='en-US', viewport={'width': 1280, 'height': 900})

    def __call__(self, username):
        page = self._ctx.new_page()
        try:
            page.goto('https://www.instagram.com/%s/' % username, wait_until='domcontentloaded', timeout=30000)
            if '/accounts/login' in page.url:
                return None
            try:
                page.wait_for_selector('meta[property="og:description"]', state='attached', timeout=8000)
            except Exception:
                pass
            meta = page.get_attribute('meta[property="og:description"]', 'content', timeout=2000)
            return parse_count(meta or '')
        except Exception:
            return None
        finally:
            page.close()

    def close(self):
        for o in (self._ctx, self._br):
            try:
                o.close()
            except Exception:
                pass
        try:
            self._pw.stop()
        except Exception:
            pass


def apply(entry, count):
    """1,000명 단위로 반영. 절반 미만이나 두 배 초과는 잘못 읽은 것으로 보고 버린다."""
    if not isinstance(count, int) or count <= 0:
        return False
    new, old = int(count / 1000 + 0.5) * 1000, entry.get('followers')
    if not new or (old and not old * 0.5 <= new <= old * 2) or new == old:
        return False
    entry['followers'] = new
    return True


def main(get=None, dry=False, limit=0):
    with open(PATH, encoding='utf-8') as f:
        data = json.load(f)
    today = time.strftime('%Y-%m-%d')
    ok = changed = failed = miss = 0
    own = get is None
    if own:
        get = Browser()
    order = [kv for kv in sorted(data['accounts'].items(), key=lambda kv: kv[1].get('checked') or '')
             if re.fullmatch(r'[A-Za-z0-9._]+', kv[0])]
    if limit:
        order = order[:limit]
    try:
        for name, entry in order:
            count = get(name)
            if dry:
                print(name, count)
            if count is None:
                failed += 1
                miss += 1
                if miss >= MAX_MISS:
                    raise Stop('연속 %d회 읽기 실패(차단·로그인 벽 의심)' % MAX_MISS)
            else:
                miss = 0
                ok += 1
                entry['checked'] = today
                changed += apply(entry, count)
            time.sleep(DELAY)
    except Stop as e:
        print('중단:', e, '— 남은 계정은 기존 숫자를 유지하고 다음 실행 때 확인합니다.')
    finally:
        if own:
            get.close()
    if dry:
        print('dry-run: 조회 성공 %d · 실패 %d (파일 미변경)' % (ok, failed))
        return
    if not ok:  # 한 건도 못 읽었으면(차단) 파일을 건드리지 않는다
        print('조회 성공 0 · 파일 미변경 (기존 숫자 유지)')
        return
    data['updated'] = today
    for out in (PATH, MIRROR):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print('조회 성공 %d · 변경 %d · 실패 %d' % (ok, changed, failed))


if __name__ == '__main__':
    try:
        lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 0
        main(dry='--dry' in sys.argv, limit=lim)
    except Exception as e:  # 팔로워 갱신 때문에 워크플로가 실패하면 안 된다
        print('팔로워 갱신 생략:', type(e).__name__, e)
