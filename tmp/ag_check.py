# -*- coding: utf-8 -*-
"""PR-AGENCY-1 화면 검사: python tmp/ag_check.py <주소> <폭> <이름...>"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
base, w, *names = sys.argv[1:]
w = int(w)
OVER = 'document.documentElement.scrollWidth-innerWidth'
with sync_playwright() as p:
    b = p.chromium.launch()
    for f in names:
        c = b.new_context(viewport={'width': w, 'height': 900 if w > 400 else 844})
        c.grant_permissions(['clipboard-read', 'clipboard-write'])
        g = c.new_page()
        er = []
        g.on('pageerror', lambda e: er.append(str(e)))
        g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None)
        r = g.goto(f'{base}/proposal-opus-{f}.html', wait_until='load')
        g.wait_for_timeout(500)
        o = [g.evaluate(OVER)]
        shot = f == 'agency' and '127' in base
        if shot:
            g.screenshot(path=f'tmp/ag_top_{w}.png')
            for s in ('#work', '#price'):
                g.locator(s).screenshot(path=f'tmp/ag_{s[1:]}_{w}.png')
        for k in (50, 150, 200, 500):
            g.click(f'#pt{k}')
            o.append(g.evaluate(OVER))
        g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        o.append(g.evaluate(OVER))
        g.evaluate("document.querySelector('#pp500 a[data-k]').addEventListener('click',e=>e.preventDefault())")
        g.click('#pp500 a[data-k]')
        g.wait_for_timeout(200)
        print(f, w, r.status, '넘침', o, '오류', er)
        print('  복사:', g.evaluate('navigator.clipboard.readText()').replace('\n', ' / '))
        print('  깨진 앵커', g.evaluate("""[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash)"""),
              '|', g.title(), '|', g.get_attribute('meta[property="og:title"]', 'content'), '|',
              g.get_attribute('meta[property="og:description"]', 'content'), flush=True)
        c.close()
    b.close()
