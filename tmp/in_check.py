# -*- coding: utf-8 -*-
"""PR-INSTA-1 화면 검사: python tmp/in_check.py <주소> <폭>  (탭 전환·넘침·오류·업종 버튼·링크·메타)"""
import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
base, w = sys.argv[1], int(sys.argv[2])
OV = 'document.documentElement.scrollWidth-innerWidth'
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={'width': w, 'height': 900 if w > 400 else 844})
    c.grant_permissions(['clipboard-read', 'clipboard-write'])
    g = c.new_page(); er = []; g.set_default_timeout(6000)
    g.on('pageerror', lambda e: er.append(str(e)))
    g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None)
    g.on('requestfailed', lambda r: er.append('실패 '+r.url[:120]))
    g.on('response', lambda r: er.append(f'{r.status} {r.url}') if r.status >= 400 else None)
    print(w, g.goto(base + '/proposal-opus-insta.html', wait_until='load').status)
    vis = lambda s: g.is_visible(s)
    o = [g.evaluate(OV)]; g.wait_for_timeout(1500)
    print('기본: 인스타', vis('#simI'), '네이버', vis('#simN'), '높이', g.evaluate("document.querySelector('#sim').offsetHeight"), '채워진 칸', g.locator('.slot.on').count())
    g.screenshot(path=f'tmp/in_top_{w}.png')
    g.click('#stN'); o.append(g.evaluate(OV)); g.locator('#sim').scroll_into_view_if_needed(); g.wait_for_timeout(6300)
    print('네이버 클릭: 인스타', vis('#simI'), '네이버', vis('#simN'), '높이', g.evaluate("document.querySelector('#sim').offsetHeight"), '채워진 칸', g.locator('.slot.on').count())
    g.locator('#sim').screenshot(path=f'tmp/in_nv_{w}.png')
    g.focus('#stN'); g.keyboard.press('ArrowLeft'); print('화살표로 복귀: 인스타', vis('#simI'), '네이버', vis('#simN'))
    for k in (50, 150, 200, 500): g.click(f'#pt{k}'); o.append(g.evaluate(OV))
    g.evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#pp500 .pp-r').scrollIntoView({block:'end'})"); g.wait_for_timeout(200); g.click('#qbX')
    print('업종 버튼', {t.inner_text(): (t.click(), g.locator('.pf li:visible').count())[1] for t in g.locator('.ft button').all()})
    g.click('.ft button >> nth=0')
    for s in ('insta', 'shoot', 'budget', 'cases', 'faq', 'terms', 'cards'):
        g.locator('#' + s).scroll_into_view_if_needed(); g.wait_for_timeout(120); g.locator('#' + s).screenshot(path=f'tmp/in_{s}_{w}.png')
    g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); o.append(g.evaluate(OV))
    g.evaluate("document.querySelector('.hero a[data-k]').addEventListener('click',e=>e.preventDefault())"); g.click('.hero a[data-k]'); g.wait_for_timeout(200)
    print('넘침', o, '오류', er, '| 복사:', g.evaluate('navigator.clipboard.readText()'))
    print('빈 그림', g.evaluate("(async()=>{const a=[...document.images];a.forEach(i=>i.loading='eager');await Promise.all(a.map(i=>i.decode().catch(()=>0)));return a.filter(i=>!i.naturalWidth).map(i=>i.src)})()"),
          '깨진 앵커', g.evaluate("""[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash)"""),
          '작은 버튼', g.evaluate("[...document.querySelectorAll('.st button,.if-p a,.if-g a')].filter(e=>e.offsetHeight&&e.offsetHeight<44).length"))
    print('구역', g.evaluate("[...document.querySelectorAll('main>section')].map(s=>s.id||'(실적)')"), g.title(), '|', g.get_attribute('meta[property="og:title"]', 'content'), '|', g.get_attribute('meta[property="og:description"]', 'content'))
    b.close()
