"""라이브 주요 8페이지를 모바일 390px 로 열어 캡처하고 품질 게이트를 돌린다.

실행: python tools/mobile_capture.py   (playwright 필요, 읽기 전용)
저장: tmp/mobile_390/*.png (커밋하지 않음)
게이트: 가로 넘침 · console.error(+페이지 스크립트 오류) · 깨진 이미지 · HTTP 400 이상.
      외부 폰트·분석 리소스 오류는 '무관'으로 따로 출력하고 판정에서 뺀다.
종료 코드: 하나라도 걸리거나 열기에 실패하면 1.
"""
import sys
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

BASE = 'https://proposal.strongpeople-ad.com'
PAGES = [
    'products.html',
    'sns-products.html',
    'guide.html',
    'references.html',
    'proposal.html?type=1',
    'proposal.html?type=4',
    'press.html',
    'staff-cafe.html',
]
OUT = Path(__file__).resolve().parent.parent / 'tmp' / 'mobile_390'

# 본문과 무관한 외부 리소스(폰트·분석)
NOISE_HOSTS = (
    'fonts.googleapis.com', 'fonts.gstatic.com',
    'google-analytics.com', 'googletagmanager.com', 'cloudflareinsights.com',
)
NOISE_PATHS = ('cdn.jsdelivr.net/gh/wanteddev/wanted-sans',)

# 지연 로딩·숨은 뷰의 이미지까지 실제로 받아 본 뒤 센다. src 없는 자리표시 img 는 제외.
IMG_EAGER = """() => document.querySelectorAll('img[loading="lazy"]').forEach(i => i.loading = 'eager')"""
IMG_DONE = """() => [...document.images].every(i => i.complete)"""
IMG_BROKEN = """() => [...document.images]
  .filter(i => i.getAttribute('src') || i.getAttribute('srcset'))
  .filter(i => !i.complete || i.naturalWidth === 0)
  .map(i => i.currentSrc || i.src)"""


def is_noise(url):
    u = urlparse(url or '')
    host = u.hostname or ''
    return (any(host == h or host.endswith('.' + h) for h in NOISE_HOSTS)
            or any((host + u.path).startswith(p) for p in NOISE_PATHS))


def check(browser, path):
    """한 페이지를 열어 (scrollWidth, innerWidth, console, images, http, noise) 를 돌려준다."""
    name = path.replace('.html', '').replace('?type=', '-') + '.png'
    page = browser.new_page(viewport={'width': 390, 'height': 844})
    console, http, noise = [], [], []

    def on_console(msg):
        if msg.type != 'error':
            return
        url = msg.location.get('url', '')
        (noise if is_noise(url) else console).append(f'console: {msg.text} {url}'.strip())

    def on_response(res):
        if res.status >= 400:
            (noise if is_noise(res.url) else http).append(f'HTTP {res.status} {res.url}')

    page.on('console', on_console)
    page.on('pageerror', lambda e: console.append(f'pageerror: {e}'))
    page.on('response', on_response)
    try:
        res = page.goto(f'{BASE}/{path}', wait_until='load', timeout=60000)
        if res is None or res.status >= 400:
            raise PlaywrightError(f'HTTP {res.status if res else "응답 없음"}')
        page.evaluate(IMG_EAGER)
        try:
            page.wait_for_load_state('networkidle', timeout=15000)
            page.wait_for_function(IMG_DONE, timeout=15000)
        except PlaywrightError:
            pass  # 외부 요청이 계속 이어지는 페이지는 현재 상태로 잰다
        page.wait_for_timeout(1500)
        sw, iw = page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
        images = page.evaluate(IMG_BROKEN)
        page.screenshot(path=str(OUT / name), full_page=True)
        return sw, iw, console, images, http, noise
    finally:
        page.close()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    print(f'{"페이지":22} {"scrollW":>7} {"innerW":>6} {"console":>7} {"깨진img":>6} {"HTTP4xx+":>8} {"무관":>4}  판정')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path in PAGES:
            try:
                sw, iw, console, images, http, noise = check(browser, path)
            except PlaywrightError as e:
                bad += 1
                print(f'{path:24} 실패: {str(e).splitlines()[0]}')
                continue
            fail = sw > iw or bool(console or images or http)
            bad += fail
            print(f'{path:24} {sw:>7} {iw:>6} {len(console):>7} {len(images):>7} {len(http):>8} {len(noise):>5}  '
                  f'{"FAIL" if fail else "PASS"}')
            for line in console + [f'깨진 이미지: {u}' for u in images] + http:
                print(f'    - {line}')
            for line in noise:
                print(f'    (무관) {line}')
        browser.close()
    print(f'{"FAIL" if bad else "PASS"}: {len(PAGES) - bad}/{len(PAGES)} 통과 · 캡처 {OUT}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
