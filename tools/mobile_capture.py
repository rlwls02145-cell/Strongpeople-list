"""라이브 주요 7페이지를 모바일 390px 로 열어 캡처하고 가로 넘침을 출력한다.

실행: python tools/mobile_capture.py   (playwright 필요, 읽기 전용)
저장: tmp/mobile_390/*.png (커밋하지 않음)
종료 코드: 넘침 또는 열기 실패가 있으면 1.
"""
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

BASE = 'https://proposal.strongpeople-ad.com'
PAGES = [
    'products.html',
    'sns-products.html',
    'guide.html',
    'proposal.html?type=1',
    'proposal.html?type=4',
    'press.html',
    'staff-cafe.html',
]
OUT = Path(__file__).resolve().parent.parent / 'tmp' / 'mobile_390'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path in PAGES:
            name = path.replace('.html', '').replace('?type=', '-') + '.png'
            page = browser.new_page(viewport={'width': 390, 'height': 844})
            try:
                res = page.goto(f'{BASE}/{path}', wait_until='load', timeout=60000)
                if res is None or res.status >= 400:
                    raise PlaywrightError(f'HTTP {res.status if res else "응답 없음"}')
                try:
                    page.wait_for_load_state('networkidle', timeout=15000)
                except PlaywrightError:
                    pass  # 외부 요청이 계속 이어지는 페이지는 현재 상태로 잰다
                page.wait_for_timeout(1500)
                sw, iw = page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
                page.screenshot(path=str(OUT / name), full_page=True)
                over = sw > iw
                bad += over
                print(f'{path:24} scrollWidth={sw} innerWidth={iw} {"넘침" if over else "정상"}  {OUT / name}')
            except PlaywrightError as e:
                bad += 1
                print(f'{path:24} 실패: {str(e).splitlines()[0]}')
            finally:
                page.close()
        browser.close()
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
