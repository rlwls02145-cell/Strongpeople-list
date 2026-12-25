"""인스타 제안서 첫 화면 탭 검사. python tmp/insta_sim_fix.py http://127.0.0.1:8948"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
base = sys.argv[1]
ST = """()=>({over:document.documentElement.scrollWidth-innerWidth,
ig:[...document.querySelectorAll('.is-c.on')].map(e=>e.dataset.s).join(),nv:document.querySelectorAll('.slot.on').length,
simI:!document.querySelector('#simI').hidden,simN:!document.querySelector('#simN').hidden,
href:decodeURIComponent(document.querySelector('#ireal').href),h:Math.round(document.querySelector('#sim').getBoundingClientRect().height),
clip:[...document.querySelectorAll('.is-sw,.is-eg button,.is-c .none,.q a')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).length})"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 900), (390, 844)):
        g = b.new_page(viewport={'width': w, 'height': h})
        err = []
        g.on('pageerror', lambda e: err.append(str(e)))
        g.on('console', lambda m: m.type == 'error' and err.append(m.text))
        g.goto(base + '/proposal-opus-insta.html', wait_until='load')
        g.wait_for_timeout(2500)

        def show(t):
            g.wait_for_timeout(600)
            print(w, t, g.evaluate(ST))

        def shot(n):
            g.locator('#sim').screenshot(path=f'tmp/isfix_{n}_{w}.png')

        show('처음'); shot('empty')
        g.click('.is-sw[data-c=reel]'); show('릴스 칩')
        g.click('.is-eg button:has-text("화장품")'); show('예시 화장품'); shot('filled')
        g.click('#ire'); show('비우기')
        g.fill('#ib', '아주 긴 브랜드 이름 열여섯자'); g.press('#ib', 'Enter'); show('긴 이름 Enter'); shot('long')
        g.click('#stN'); g.wait_for_timeout(6500); show('네이버 탭'); shot('naver')
        g.click('#re'); show('네이버 비우기')
        g.click('#stI'); show('인스타 복귀')
        print(w, '오류', err)
        g.close()
    g = b.new_page()
    r = g.goto('https://www.instagram.com/explore/tags/%ED%99%94%EC%9E%A5%ED%92%88/', wait_until='domcontentloaded')
    g.wait_for_timeout(4000)
    print('비로그인 인스타', r.status, g.url[:120])
    b.close()
