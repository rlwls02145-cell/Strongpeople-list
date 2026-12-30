# -*- coding: utf-8 -*-
"""STICKY-PAD: 예산 탭 4개를 누르고 스크롤을 8px 씩 옮기며 '합계 정가' 숫자가 보이는 하단 바에 덮이는 지점을 센다.

python tools/ag_sticky.py <주소> <pc|mo> <old|new> <이름...>   old 는 새 CSS 를 끈 수정 전 상태
"""
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
base, size, mode, *names = sys.argv[1:]
SWEEP = """async k=>{const f=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
document.documentElement.style.scrollBehavior='auto';document.querySelector('#pt'+k).click();
const s=document.querySelector('#pp'+k+' dl s'),q=document.querySelector('#qb');let hit=0,n=0,shown=0;
const y0=scrollY+s.getBoundingClientRect().top;
for(let v=innerHeight+60;v>0;v-=8){scrollTo(0,y0-v);await f();
const a=s.getBoundingClientRect(),b=q.getBoundingClientRect(),c=getComputedStyle(q);n++;
const on=c.visibility=='visible'&&+c.opacity>0;
if(on&&a.top<b.bottom&&a.bottom>b.top)hit++;if(on&&a.bottom<=b.top)shown++}
return {n,hit,shown}}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for f in names:
        for w, h in {'pc': ((1440, 900), (1440, 760)), 'mo': ((390, 844), (390, 664))}[size]:
            g = b.new_page(viewport={'width': w, 'height': h})
            g.goto(f'{base}/proposal-opus-{f}.html', wait_until='load')
            if mode == 'old':
                g.add_style_tag(content='html #qb#qb{animation:none!important}')
            g.wait_for_timeout(300)
            print(mode, f, w, h, {k: g.evaluate(SWEEP, k) for k in (50, 150, 200, 500)}, flush=True)
            if h in (900, 844):
                g.evaluate("scrollTo(0,scrollY+document.querySelector('.seg').getBoundingClientRect().top-innerHeight/2)")
                g.wait_for_timeout(150)
                g.screenshot(path=f'tmp/ag_sticky_{mode}_{f}_{w}.png')
            g.close()
    b.close()
