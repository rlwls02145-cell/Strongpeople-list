"""#budget 업종 탭 실화면 검사. python tmp/bv2_check.py <주소> <접미사(.html 또는 빈칸)> <페이지...>"""
import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
_, base, ext, width, *pages = sys.argv
src = open('tmp/ib_check.py', encoding='utf-8').read()
JS = src.split("JS = '''")[1].split("'''")[0].replace('h2,h3,', 'h2,h3,i,').replace('e.checkVisibility(', '!e.matches(".ic-g")&&e.checkVisibility(')  # .ic-g 는 모바일에서 일부러 따라오는 안내 줄
# 대표 지시문 금액(정가, 패키지)
WANT = [[(90,80),(120,100),(110,90),(140,120),(170,150)], [(70,60),(115,105),(130,115),(100,85),(150,130)], [(110,80),(170,145),(140,120),(190,170)]]
KEY = ['all', 'beauty_food', 'travel']
bad = n = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for page in pages:
        for w, h in [(1440, 900), (1024, 768), (390, 844), (360, 740)]:
            if w != int(width): continue
            c = b.new_context(viewport={'width': w, 'height': h}, permissions=['clipboard-read', 'clipboard-write'])
            g = c.new_page(); g.set_default_timeout(6000); er = []
            g.on('pageerror', lambda e: er.append(str(e)))
            g.goto(f'{base}/{page}{ext}?client=1&preview=1'); g.wait_for_timeout(900)
            def chk(t):
                global bad, n
                r = g.evaluate(JS); n += 1
                if r['sw'] > 0 or r['o']: bad += 1; print('  FAIL', page, w, t, r)
            chk('기본')
            for i, rows in enumerate(WANT):
                g.click(f'#it{i}')
                assert g.locator('.ip:visible').count() == 1
                if page == 'proposal-insta' and w in (1440, 390):
                    g.evaluate("document.querySelector('#qb').style.display='none';for(const s of ['.top','.toc'])document.querySelector(s).style.visibility='hidden'")
                    g.locator('#budget').screenshot(path=f'tmp/budget_v2_{w}_{KEY[i]}.png')
                    g.evaluate("document.querySelector('#qb').style.display='';for(const s of ['.top','.toc'])document.querySelector(s).style.visibility=''")
                R = g.locator(f'#ip{i} .ip-l label'); assert R.count() == len(rows)
                for j, (o, q) in enumerate(rows):
                    R.nth(j).click()
                    T = g.evaluate(f"""()=>{{const p=document.querySelector('#ip{i}'),t=s=>p.querySelector(s).textContent,l=p.querySelectorAll('label')[{j}];
                    return [l.querySelector('s').textContent,l.querySelector('b').textContent,l.querySelector('.sv').textContent,t('.ip-p'),t('dl s'),t('dl div+div dd'),qbN.textContent,qbD.textContent,p.querySelector('a[data-k]').dataset.k,document.querySelector('#qb a[data-k]').dataset.k]}}""")
                    A, B, V = f'{o}만 원', f'{q}만 원', f'{o-q}만 원'
                    ok = T[:6] == [A, B, V + ' 절감', B, A, V] and B in T[6] and A in T[7] and V in T[7] and B in T[8] and T[8] == T[9] and '_xezeMn' in g.get_attribute('#qb a[data-k]', 'href')
                    if not ok: bad += 1; print('  금액 불일치', T)
                    chk(f'{KEY[i]} {j}')
            with c.expect_page() as np: g.click('#ip2 a[data-k]')
            print(page, w, '복사:', g.evaluate('navigator.clipboard.readText()').replace('\n', ' / '), '|', g.get_attribute('#ip2 a[data-k]', 'href')); np.value.close()
            g.bring_to_front(); g.focus('#it2'); g.keyboard.press('ArrowRight'); assert g.get_attribute('#it0', 'aria-selected') == 'true'
            g.focus('#ip0 input:checked'); g.keyboard.press('ArrowUp'); chk('키보드'); print('   바:', g.text_content('#qb p'))
            g.evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#it0').scrollIntoView({block:'start'});scrollBy(0,-90)"); g.wait_for_timeout(300)
            if page == 'proposal-insta' and w in (1440, 390): g.screenshot(path=f'tmp/budget_v2_view_{w}.png')
            g.click('.bf>summary'); g.wait_for_timeout(300)
            for k in (50, 150, 200, 500): g.click(f'#pt{k}'); chk(f'검색 {k}만')
            assert g.get_attribute('#it0', 'aria-selected') == 'true'
            assert '_dMQyG' in g.get_attribute('#qb a[data-k]', 'href')
            bad += len(er)
            if er: print('   에러', er)
            c.close()
print('FAIL' if bad else 'PASS', '상태', n, '회 · 오류', bad)
