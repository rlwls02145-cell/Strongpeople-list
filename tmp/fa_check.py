# -*- coding: utf-8 -*-
"""PR-FINAL-APPLY-1 화면 검사: python tmp/fa_check.py <주소> <local|live> <final|hotdeal>"""
import re
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
base, tag, f = sys.argv[1:4]
md = open('tmp/proposal_ai_audit_budget_1226.md', encoding='utf-8').read()
rows = re.findall(r'^\| (AIT-\d+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$', md, re.M)
n = lambda t: re.sub(r'\s+', '', t)
OVER = 'document.documentElement.scrollWidth-innerWidth'
url = f'{base}/proposal-opus-{f}.html'
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        c = b.new_context(viewport={'width': w, 'height': 900 if w > 400 else 844})
        c.grant_permissions(['clipboard-read', 'clipboard-write'])
        g = c.new_page()
        er = []
        g.on('pageerror', lambda e: er.append(str(e)))
        g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None)
        r = g.goto(url, wait_until='load')
        g.wait_for_timeout(800)
        print(f, w, r.status, '넘침', g.evaluate(OVER))
        if tag == 'local':
            g.screenshot(path=f'tmp/fa_{f}_top_{w}.png')
        for k in (50, 150, 200, 500):
            g.click(f'#pt{k}')
            g.wait_for_timeout(120)
            print('  ', k, '넘침', g.evaluate(OVER), g.inner_text('#qbN'), g.text_content('#qbD'), g.evaluate(
                f"[...document.querySelectorAll('#pp{k} .cells')].map(e=>Math.round(e.getBoundingClientRect().height))"))
            if tag == 'local':
                g.evaluate("document.querySelector('#qb').hidden=true")
                g.locator('#budget').screenshot(path=f'tmp/fa_{f}_{k}_{w}.png')
        print('  오류', er)
        if w == 1440:
            print('  안내:', g.evaluate("[...document.querySelectorAll('#pp500 .cp')].map(e=>e.textContent)"))
            g.evaluate("document.querySelector('#pp500 a[data-k]').addEventListener('click',e=>e.preventDefault())")
            g.click('#pp500 a[data-k]')
            g.wait_for_timeout(300)
            print('  복사:', g.evaluate('navigator.clipboard.readText()').replace('\n', ' / '))
            print('  meta:', g.title(), '|', g.get_attribute('meta[property="og:title"]', 'content'), '|',
                  g.get_attribute('meta[property="og:description"]', 'content'))
            t = n(g.evaluate("document.body.textContent+[...document.querySelectorAll('meta')].map(m=>m.content).join(' ')"))
            print('  옛 문구 잔존', [x[0] for x in rows if n(x[2]) in t])
            print('  교체안 그대로 없음', [x[0] for x in rows if n(x[4]) not in t])
        c.close()
    g = b.new_page()
    g.goto(url + '?client=1&m=kimsimyeong', wait_until='load')
    g.wait_for_timeout(500)
    print('  담당자 링크:', [re.sub(r'\d{3,4}-?\d{4}', '****', x) for x in g.evaluate(
        "[...document.querySelectorAll('#pp150 .cp')].map(e=>e.textContent)")])
    b.close()
