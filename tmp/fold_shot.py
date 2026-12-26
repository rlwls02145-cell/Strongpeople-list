"""검수 캡처 3종: 1 인스타 기본 / 2 인스타 업종 패키지 펼침 / 3 통합 계산기 펼침. python tmp/fold_shot.py <주소>"""
import sys
from playwright.sync_api import sync_playwright
base = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(1440, 900), (390, 844)]:
        for name, page, sel, fold in [('1_insta', 'proposal-insta', '#budget', None), ('2_pk', 'proposal-insta', '#budget-pk', '#budget-pk'), ('3_final', 'proposal-final', '#budget-insta', '#budget-insta')]:
            g = b.new_page(viewport={'width': w, 'height': h})
            g.goto(f'{base}/{page}.html?client=1&preview=1'); g.wait_for_timeout(900)
            if fold: g.click(fold + '>summary')
            g.add_style_tag(content='.top,.toc,.qb,.bar,.spfloat,.sp-top{visibility:hidden!important}')
            g.wait_for_timeout(400); g.locator(sel).screenshot(path=f'tmp/fold_{name}_{w}.png'); g.close()
    b.close()
