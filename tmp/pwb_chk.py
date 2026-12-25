# -*- coding: utf-8 -*-
"""PR-WEB-BUNDLE 화면 검사. python tmp/pwb_chk.py <주소> <1440|390> <이름...>   (이름이 없으면 전부. 추적 신호는 가로채서 밖으로 보내지 않는다)"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
base = sys.argv[1]
only = sys.argv[3:]
live = '127.0.0.1' not in base
bad = 0


def ck(ok, *t):
    global bad
    bad += (not ok)
    print('OK  ' if ok else 'FAIL', *t, flush=True)


V = """()=>({ib:document.querySelector('#ib').value,br:document.querySelector('#brand').value,
ig:document.querySelectorAll('.is-c.on').length,nv:document.querySelectorAll('.slot.on').length,
d:document.querySelector('[data-ib]').textContent,b:document.querySelector('[data-b]').textContent})"""
SCROLL = "async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))}scrollTo(0,0)}"
NAMES = ['final', 'hotdeal', 'agency', 'insta', 'inbound-final', 'inbound-hotdeal', 'inbound-agency', 'inbound-insta', 'type4', 'in-2', 'in-4']


def page(b, w, h, n):
    g = b.new_page(viewport={'width': w, 'height': h})
    err, sent = [], []
    g.on('pageerror', lambda e: err.append(str(e)))
    g.on('console', lambda m: m.type == 'error' and 'ERR_FAILED' not in m.text and err.append(m.text))
    g.route('**/*workers.dev/**', lambda r: (sent.append(r.request.post_data), r.abort()))
    g.route('**/tally.so/**', lambda r: r.fulfill(body='x'))
    url = {'type4': '/proposal.html?type=4&client=1', 'in-2': '/proposal-in-2.html?client=1', 'in-4': '/proposal-in-4.html?client=1'}.get(
        n, f'/proposal-opus-{n}.html?client=1&r=r_i1234567')
    g.goto(base + url, wait_until='load')
    g.evaluate(SCROLL)
    g.wait_for_timeout(300)
    over = g.evaluate('document.documentElement.scrollWidth-innerWidth')
    ck(over <= 0 and not err, w, n, '넘침', over, '오류', err)
    if n == 'type4':
        g.screenshot(path=f'tmp/pwb_type4_{w}.png')
        g.evaluate("document.querySelector('#t4p-cafe').scrollIntoView({block:'center'})")
        g.wait_for_timeout(500)
        g.screenshot(path=f'tmp/pwb_type4_flow_{w}.png')
    if n.startswith('inbound'):
        hs = g.evaluate("[...document.querySelectorAll('a[href*=\"tally.so\"]')].map(a=>a.href)")
        ck(len(hs) == 9 and all('source=inbound' in x for x in hs), w, n, '신청 링크', len(hs))
        g.click('.btns a[href*="tally.so"] >> nth=0')
        g.wait_for_timeout(200)
        src = g.get_attribute('.apm-f', 'src')
        ck('source=inbound&r=r_i1234567' in src, w, n, '신청 창', src[-40:])
        if live:
            ck(any('inbound' in (x or '') for x in sent), w, n, '추적', sent[:2])
        g.click('.apm-x')
        g.evaluate('scrollTo(0,0)')
        g.wait_for_timeout(300)
        g.screenshot(path=f'tmp/pwb_{n}_{w}.png')
        g.goto(base + f'/proposal-opus-{n}.html?apply=1', wait_until='load')
        g.wait_for_timeout(300)
        ck('source=inbound' in g.get_attribute('.apm-f', 'src'), w, n, '?apply=1')
    if n.endswith('insta'):
        g.goto(base + f'/proposal-opus-{n}.html', wait_until='load')
        g.wait_for_timeout(400)
        g.click('.is-eg button >> nth=0')
        v = g.evaluate(V)
        ck(v['ib'] == v['br'] == v['b'] == '화장품' and v['ig'] == 4 and v['nv'] == 5, w, n, '인스타 예시→네이버', v)
        g.wait_for_timeout(700)
        cut = g.evaluate("[...document.querySelectorAll('.is-c .hit,.is-c .hit strong,.is-c .hit>span')].map(e=>Math.max(e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight))")
        ck(max(cut) <= 0, w, n, '카드 문구 잘림', max(cut))
        g.locator('#sim').screenshot(path=f'tmp/pwb_sim_{n}_{w}.png')
        g.click('#stN')
        g.click('.eg button >> nth=1')
        v = g.evaluate(V)
        ck(v['ib'] == v['br'] == v['d'] == '밀키트' and v['ig'] == 4, w, n, '네이버 예시→인스타', v)
        g.fill('#brand', '당산커피')
        v = g.evaluate(V)
        ck(v['ib'] == v['d'] == '당산커피', w, n, '네이버 입력→인스타', v)
        g.click('#stI')
        g.fill('#ib', '아주 긴 브랜드 이름 열여섯자')
        g.press('#ib', 'Enter')
        g.wait_for_timeout(700)
        v = g.evaluate(V)
        ck(v['br'] == v['b'] == v['ib'] != '', w, n, '인스타 입력→네이버', v)
        cut = g.evaluate("[...document.querySelectorAll('.is-c .hit')].map(e=>e.scrollHeight-e.clientHeight)")
        ck(max(cut) <= 0, w, n, '카드 잘림(긴 이름)', cut)
        g.locator('#sim').screenshot(path=f'tmp/pwb_simlong_{n}_{w}.png')
        g.click('#ire')
        v = g.evaluate(V)
        ck(v['ib'] == v['br'] == '', w, n, '비우기', v)
        g.goto(base + f'/proposal-opus-{n}.html', wait_until='load')
        g.click('#stN')
        g.fill('#brand', '당산커피')
        g.press('#brand', 'Enter')
        g.wait_for_timeout(200)
        g.click('#stI')
        v = g.evaluate(V)
        ck(v['ib'] == '당산커피' and v['ig'] == 4, w, n, '네이버 Enter→인스타', v)
        ck(not err, w, n, '조작 뒤 오류', err)
    g.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 900), (390, 844)):
        for n in (only or NAMES) if str(w) == sys.argv[2] else []:
            page(b, w, h, n)
    b.close()
print('실패', bad)
sys.exit(bool(bad))
