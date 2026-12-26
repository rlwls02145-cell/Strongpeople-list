"""인스타 예산 구역 실화면 검사. python tmp/ib_check.py <주소> [.html]"""
import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
base = sys.argv[1]
bad = 0
JS = '''()=>{const o=[];const B=document.querySelector('#budget');
const L=[...B.querySelectorAll('h2,h3,p,button,a,s,b,strong,small,dt,dd,summary,span,li')].filter(e=>e.checkVisibility({contentVisibilityAuto:true})&&![...e.children].some(c=>c.tagName!='BR'&&c.tagName!='I'));
const R=L.map(e=>{const g=document.createRange();g.selectNodeContents(e);return [e,g.getBoundingClientRect()]}).filter(x=>x[1].width);
for(let i=0;i<R.length;i++){const r=R[i][1];if(r.right>innerWidth+1||r.left<0)o.push('OUT '+R[i][0].textContent);
for(let j=i+1;j<R.length;j++){if(R[i][0].contains(R[j][0]))continue;const q=R[j][1];if(Math.min(r.right,q.right)-Math.max(r.left,q.left)>2&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>6)o.push('OVER '+R[i][0].textContent+' | '+R[j][0].textContent)}}
return {n:R.length,sw:document.documentElement.scrollWidth-innerWidth,o}}'''
with sync_playwright() as p:
    b = p.chromium.launch()
    for page in [sys.argv[3]]:
        for w, h in [(1440, 900), (390, 844)]:
            c = b.new_context(viewport={'width': w, 'height': h})
            g = c.new_page()
            g.set_default_timeout(5000)
            er = []
            g.on('pageerror', lambda e: er.append(str(e)))
            g.goto(f'{base}/{page}{sys.argv[2] if len(sys.argv) > 2 else ""}?client=1&preview=1')
            g.wait_for_timeout(1200)

            def chk(n):
                global bad
                r = g.evaluate(JS)
                bad += r['sw'] > 0 or bool(r['o'])
                print(page, w, n, r)

            def bar():
                return g.evaluate("[...document.querySelectorAll('#qb p>*')].map(e=>e.textContent).join(' / ')") + ' ' + g.get_attribute('#qb a[data-k]', 'href')
            chk('기본')
            shot = page == 'proposal-insta'
            if shot:
                g.locator('#budget').screenshot(path=f'tmp/ib_{w}.png')
            for n in (2, 3, 8, 4):
                g.click(f'#it{n}')
                assert g.locator('.ip:visible').count() == 1
                chk(f'{n}곳')
                print('   바:', bar(), '| 접힌 표 선택 유지', g.get_attribute('#pt150', 'aria-selected'))
                if n == 8 and shot:
                    g.locator('#budget').screenshot(path=f'tmp/ib8_{w}.png')
            g.focus('#it4')
            g.keyboard.press('ArrowRight')
            assert g.get_attribute('#it8', 'aria-selected') == 'true'
            g.keyboard.press('ArrowRight')
            assert g.get_attribute('#it2', 'aria-selected') == 'true'
            g.click('.bf>summary')
            g.wait_for_timeout(300)
            for n in (50, 150, 200, 500):
                g.click(f'#pt{n}')
                chk(f'검색 {n}만')
            print('   바:', bar(), '| 인스타 선택 유지', g.get_attribute('#it2', 'aria-selected'))
            g.click('#pt150')
            vis = []
            for sel in ('#it4', '#pp150 dl', '#pp150 .pp-r', '#cases'):
                g.evaluate("s=>{document.documentElement.style.scrollBehavior='auto';const r=document.querySelector(s).getBoundingClientRect();scrollBy(0,r.bottom-innerHeight+(s.includes('dl')?10:-200))}", sel)
                g.wait_for_timeout(120)
                vis.append((sel, g.locator('#qb').is_visible()))
            print('   바 보임:', vis)
            g.click('#qbX')
            if shot:
                g.locator('.bf').screenshot(path=f'tmp/ibf_{w}.png')
            bad += len(er)
            print('   에러', er)
            c.close()
print('FAIL' if bad else 'PASS', bad)
