#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""인스타 직영 8개 계정 비로그인 접근 프로브 (읽기 전용·GitHub Actions 전환 검증용).

목적: 인스타 월간 레퍼런스 수집을 GitHub Actions(Playwright Chromium)로 옮길 수 있는지
비로그인 상태에서 8개 계정 공개 프로필이 열리는지 실측한다.
- 아무 파일도 수정/저장하지 않는다(저장소 라이브 데이터 무관). 결과 JSON은 --out 경로에만 쓴다.
- 로그인·쿠키·토큰·Secrets 를 쓰지 않는다.
- 계정마다 ① 최종 URL(로그인 리다이렉트 여부) ② 타이틀/meta description(팔로워 수 노출)
  ③ 공개 게시물 링크(/p/, /reel/) 노출 개수를 기록한다.
- 한 계정이 실패해도 다음 계정으로 넘어가고, 마지막에 표와 JSON 을 출력한다.
  (프로브 결과 기록이 목적이므로 로그인 벽·차단이어도 종료 코드는 0)
환경변수: IG_DELAY(계정 간 딜레이 초, 기본 5) · IG_SCROLL(게시물 더 불러오기 스크롤 횟수, 기본 3)
"""
import argparse
import json
import os
import re
import sys
import time

ACCOUNTS = [
    'daily.all_',
    'issue__point',
    '5neul.bab',
    'meogeulkka',
    'travel_behappyhere',
    'rest_behappyhere',
    'menwgirl',
    'kkotbun_beauty',
]
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Safari/537.36')
UNIT = {'k': 1e3, 'K': 1e3, 'm': 1e6, 'M': 1e6, '천': 1e3, '만': 1e4, '억': 1e8}

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def parse_followers(text):
    """meta/title 문자열에서 팔로워 수(정수) 추출. 없으면 None."""
    if not text:
        return None
    for pat in (r'([\d.,]+)\s*([KkMm천만억])?\s*(?:명)?\s*Followers',
                r'팔로워\s*([\d.,]+)\s*([KkMm천만억])?'):
        m = re.search(pat, text)
        if m:
            try:
                return int(float(m.group(1).replace(',', '')) * UNIT.get(m.group(2) or '', 1))
            except ValueError:
                return None
    return None


POST_SEL = 'a[href*="/p/"], a[href*="/reel/"], a[href*="/tv/"]'


def post_links(page):
    """현재 DOM 에 있는 게시물 링크(경로)를 중복 제거해 반환."""
    hrefs = page.eval_on_selector_all(
        POST_SEL,
        "els => els.map(e => e.getAttribute('href') || '')",
    )
    out = set()
    for h in hrefs:
        m = re.search(r'/(?:p|reel|tv)/[A-Za-z0-9_-]+', h)
        if m:
            out.add(m.group(0))
    return sorted(out)


def probe_account(ctx, handle, scrolls):
    url = 'https://www.instagram.com/%s/' % handle
    res = {
        'handle': handle,
        'requested_url': url,
        'final_url': None,
        'http_status': None,
        'login_redirect': False,
        'login_form_seen': False,
        'title': None,
        'meta_description': None,
        'og_description': None,
        'followers_text': None,
        'followers_parsed': None,
        'posts_initial': 0,
        'posts_after_scroll': 0,
        'scroll_grew': False,
        'post_examples': [],
        'body_snippet': None,
        'result': None,
        'error': None,
    }
    page = ctx.new_page()
    try:
        resp = page.goto(url, wait_until='domcontentloaded', timeout=45000)
        res['http_status'] = resp.status if resp else None
        try:
            page.wait_for_load_state('networkidle', timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(2500)
        res['final_url'] = page.url
        res['login_redirect'] = '/accounts/login' in (page.url or '') or '/accounts/emailsignup' in (page.url or '')
        try:
            res['title'] = page.title()
        except Exception:
            pass
        def meta(sel):
            try:
                return page.get_attribute(sel, 'content', timeout=1500)
            except Exception:
                return None
        res['meta_description'] = meta('meta[name="description"]')
        res['og_description'] = meta('meta[property="og:description"]')
        res['followers_text'] = res['og_description'] or res['meta_description']
        res['followers_parsed'] = parse_followers(res['followers_text'])
        res['login_form_seen'] = page.evaluate(
            "() => !!document.querySelector('input[name=\"username\"], form[action*=\"login\"]')"
        )
        try:
            res['body_snippet'] = re.sub(r'\s+', ' ', page.inner_text('body')[:400])
        except Exception:
            pass
        links = post_links(page)
        res['posts_initial'] = len(links)
        for _ in range(scrolls):
            if res['login_redirect'] or res['login_form_seen']:
                break
            try:
                page.mouse.wheel(0, 2500)
            except Exception:
                break
            page.wait_for_timeout(1500)
            now = post_links(page)
            if len(now) > len(links):
                links = now
            else:
                # 한 번 더 기다려 보고 안 늘면 중단
                page.wait_for_timeout(1000)
                now = post_links(page)
                if len(now) > len(links):
                    links = now
                else:
                    break
        res['posts_after_scroll'] = len(links)
        res['scroll_grew'] = len(links) > res['posts_initial']
        res['post_examples'] = links[:5]

        if res['login_redirect'] or res['login_form_seen']:
            res['result'] = 'login_wall'
        elif '/challenge' in (page.url or ''):
            res['result'] = 'challenge'
        elif res['posts_after_scroll'] > 0:
            res['result'] = 'ok'
        elif res['followers_parsed'] is not None:
            res['result'] = 'meta_only'
        else:
            res['result'] = 'no_content'
    except Exception as e:
        res['error'] = '%s: %s' % (type(e).__name__, str(e)[:300])
        res['result'] = 'error'
        try:
            res['final_url'] = page.url
        except Exception:
            pass
    finally:
        try:
            page.close()
        except Exception:
            pass
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='insta_probe_report.json')
    ap.add_argument('--delay', type=float, default=float(os.environ.get('IG_DELAY') or 5))
    ap.add_argument('--scrolls', type=int, default=int(os.environ.get('IG_SCROLL') or 3))
    args = ap.parse_args()

    from playwright.sync_api import sync_playwright

    report = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'mode': 'anonymous, no login, read-only',
        'accounts': [],
        'summary': {},
    }
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(user_agent=UA, locale='en-US', viewport={'width': 1280, 'height': 900})
        try:
            for i, handle in enumerate(ACCOUNTS):
                if i:
                    time.sleep(args.delay)
                r = probe_account(ctx, handle, args.scrolls)
                report['accounts'].append(r)
                print('[%d/%d] @%s -> %s | url=%s | followers=%s | posts=%d(초기 %d)'
                      % (i + 1, len(ACCOUNTS), handle, r['result'], r['final_url'],
                         r['followers_parsed'], r['posts_after_scroll'], r['posts_initial']),
                      flush=True)
        finally:
            try:
                ctx.close()
                browser.close()
            except Exception:
                pass

    summary = {}
    for r in report['accounts']:
        summary[r['result']] = summary.get(r['result'], 0) + 1
    report['summary'] = {
        'total': len(report['accounts']),
        'by_result': summary,
        'ok': summary.get('ok', 0),
        'login_wall': summary.get('login_wall', 0),
        'posts_total': sum(r['posts_after_scroll'] for r in report['accounts']),
        'followers_exposed': sum(1 for r in report['accounts'] if r['followers_parsed'] is not None),
    }

    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print('\n=== 인스타 8계정 비로그인 프로브 결과 ===')
    print('계정 | 결과 | 최종URL | 팔로워노출 | 게시물링크')
    for r in report['accounts']:
        print('@%s | %s | %s | %s | %d'
              % (r['handle'], r['result'],
                 ('리다이렉트:' + r['final_url']) if r['login_redirect'] else '프로필유지',
                 ('%s명' % r['followers_parsed']) if r['followers_parsed'] is not None else '없음',
                 r['posts_after_scroll']))
    print('\n요약: %s' % json.dumps(report['summary'], ensure_ascii=False))
    print('\n--- JSON ---')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
