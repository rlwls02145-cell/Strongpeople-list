"""묶음 계산기 실화면 검사(256개 조합 전수 + 상태별 겹침 + 패키지 탭 공존). python tools/ic_check.py <주소> <접미사(.html 또는 빈칸)> <페이지...>"""
import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
_, base, ext, *pages = sys.argv
# 겹침·넘침 판정 JS (옛 tmp/ib_check.py 에서 가져옴)
IB_JS = '''()=>{const o=[];const B=document.querySelector('#budget');
const L=[...B.querySelectorAll('h2,h3,p,button,a,s,b,strong,small,dt,dd,summary,span,li')].filter(e=>e.checkVisibility({contentVisibilityAuto:true})&&![...e.children].some(c=>c.tagName!='BR'&&c.tagName!='I'));
const R=L.map(e=>{const g=document.createRange();g.selectNodeContents(e);return [e,g.getBoundingClientRect()]}).filter(x=>x[1].width);
for(let i=0;i<R.length;i++){const r=R[i][1];if(r.right>innerWidth+1||r.left<0)o.push('OUT '+R[i][0].textContent);
for(let j=i+1;j<R.length;j++){if(R[i][0].contains(R[j][0]))continue;const q=R[j][1];if(Math.min(r.right,q.right)-Math.max(r.left,q.left)>2&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>6)o.push('OVER '+R[i][0].textContent+' | '+R[j][0].textContent)}}
return {n:R.length,sw:document.documentElement.scrollWidth-innerWidth,o}}'''
JS = IB_JS.replace('h2,h3,', 'h2,h3,i,mark,').replace('e.checkVisibility(', '!e.matches(".ic-g")&&e.checkVisibility(')  # .ic-g 는 모바일에서 일부러 따라오는 안내 줄. 캡처로 본다
# 대표 지시문 정본
W = [('일상의 모든것', 646, 50), ('남녀생활백서', 394, 40), ('여행, 여기서 행복할 것', 332, 60), ('이슈포인트', 253, 30), ('오늘밥뭐먹을래', 189, 40), ('일상기록', 167, 40), ('꽃분이', 137, 40), ('먹을까', 92, 30)]
OFF = [0, 0, 10, 15, 20, 20, 20, 20, 20]
bad = 0


def clear(g):
    g.evaluate("document.querySelectorAll('#calc input:checked').forEach(x=>x.click())")


def f1(n): return ('%.1f' % n).removesuffix('.0')


def ck(ok, *m):
    global bad
    if not ok:
        bad += 1; print('  FAIL', *m)


ALL = """()=>{const q=[...document.querySelectorAll('#calc input')],o=[];for(let m=255;m>=0;m--){q.forEach((x,i)=>x.checked=!!(m>>i&1));q[0].dispatchEvent(new Event('change'));
const t=k=>document.querySelector('#calc [data-c='+k+']').textContent;o.push([m,t('f'),t('o'),t('r'),t('p'),t('v'),t('s'),t('g'),qbN.textContent,document.querySelector('#calc a').dataset.k,document.querySelector('#qb a[data-k]').dataset.k,qb.hidden,document.querySelectorAll('.off li.on').length,
q.reduce((s,x)=>s+(x.checked?parseFloat(x.parentNode.querySelector('b').textContent):0),0)])}return o}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for page in pages:
        for w, h in [(1440, 900), (1024, 768), (390, 844), (360, 740)]:
            c = b.new_context(viewport={'width': w, 'height': h}, permissions=['clipboard-read', 'clipboard-write'])
            g = c.new_page(); g.set_default_timeout(6000); er = []
            g.on('pageerror', lambda e: er.append(str(e)))
            g.goto(f'{base}/{page}{ext}?client=1&preview=1'); g.wait_for_timeout(900)
            insta = 'insta' in page; ch = '_xezeMn' if insta else '_dMQyG'
            ck(g.locator('#calc [data-all]').count() == 0 and '페이지별로 골라' not in g.content(), '삭제 대상이 남음')
            if insta:
                ck(g.locator('#budget-pk').get_attribute('open') is None and g.locator('#ip0').is_hidden(), '패키지가 펼쳐져 있음')
            else:
                ck(g.locator('#budget-insta').get_attribute('open') is None and g.locator('#calc').is_hidden(), '계산기가 펼쳐져 있음')
                g.click('#budget-insta>summary')

            def lay(t):
                r = g.evaluate(JS); ck(r['sw'] <= 0 and not r['o'], page, w, t, r)

            def T(k): return g.text_content(f'#calc [data-c={k}]')
            ck(g.evaluate("[...document.querySelectorAll('#calc input')].map(x=>[x.value,+x.dataset.f,+x.dataset.p])") == [list(x) for x in W], '정본 불일치')
            ck(g.locator('#qb').is_hidden(), '처음부터 바가 보임'); lay('기본')
            if w == 1440:
                R = g.evaluate(ALL)
                for m, f, o, r, pr, v, s, gd, bn, k, bk, hid, lit, tiles in R:
                    sel = [x for i, x in enumerate(W) if m >> i & 1]; n = len(sel); S = sum(x[2] for x in sel); d = OFF[n]; P = S * (100 - d) / 100
                    ok = (f, o, r, pr, v) == (f1(sum(x[1] for x in sel) / 10) + '만', f'{S}만 원' if S else '0원', f'{d}% 할인', f1(P) + '만 원' if S else '0원', f1(S - P) + '만 원' if d else '0원')
                    ok = ok and s.startswith(f'{n}회') and lit == (n > 1) and hid == (n == 0) and abs(tiles - P) < .01
                    if n: ok = ok and k == bk and all(x[0] in k for x in sel) and f1(P) + '만 원' in k and f1(P) + '만 원' in bn
                    if 0 < n < 4: ok = ok and gd == f'1곳 더 담으면 {OFF[n + 1]}% 할인됩니다.'
                    ck(ok, m, f, o, r, pr, v, s, gd, bn, k)
                print(page, '조합', len(R), '개 대조')
            for n, sel in [(0, []), (1, [6]), (2, [6, 7]), (3, [6, 7, 4]), (4, [6, 7, 4, 0]), (8, None)]:
                clear(g)
                sel = range(8) if sel is None else sel
                [g.locator('#calc label').nth(i).click() for i in sel]
                g.wait_for_timeout(350); lay(f'{n}곳')
                if n: print('  ', w, n, '곳 바:', g.text_content('#qb p'), '|', T('g'))
                if w == 390 and n == 3 and page == 'proposal-insta':
                    g.evaluate("document.documentElement.style.scrollBehavior='auto';scrollTo(0,document.querySelectorAll('#calc label')[3].getBoundingClientRect().top+scrollY-200)"); g.wait_for_timeout(150); g.screenshot(path='tmp/bundle_calc_390_3_sticky.png')
                if page == 'proposal-insta' and w in (1440, 390) and n in (1, 2, 4, 8):
                    g.evaluate("document.documentElement.style.scrollBehavior='auto';scrollTo(0,document.querySelector('.off').getBoundingClientRect().top+scrollY-100)"); g.wait_for_timeout(150)
                    g.screenshot(path=f'tmp/bundle_calc_{w}_{n}.png')
                    if w == 390 and n == 2:
                        g.evaluate("qb.style.display='none';for(const s of ['.top','.toc'])document.querySelector(s).style.visibility='hidden'")
                        g.locator('#budget').screenshot(path='tmp/bundle_calc_390.png')
                        g.evaluate("qb.style.display='';for(const s of ['.top','.toc'])document.querySelector(s).style.visibility=''")
            if insta:  # 업종 탭과 공존
                before = [T('p'), T('n')]
                g.click('#budget-pk>summary'); g.click('#it1'); g.locator('#ip1 label').first.click()
                ck('60만 원' in g.text_content('#qbN') and [T('p'), T('n')] == before, '패키지가 계산기를 바꿈'); pk = g.text_content('#qb p')
                clear(g); ck(g.evaluate('qb.hidden'), '다 뺐는데 바가 남음')
                for i in (6, 7): g.locator('#calc label').nth(i).click()
                ck(g.locator('#ip1 input').first.is_checked() and g.get_attribute('#it1', 'aria-selected') == 'true', '계산기가 패키지 선택을 바꿈')
            else:  # 예산 탭과 공존
                g.click('#pt200'); bn = g.text_content('#qbN'); bt = g.text_content('#qb p'); ck(bn.startswith('총 '), '예산 바', bn)
                clear(g); ck(g.evaluate('qb.hidden'), '다 뺐는데 바가 남음')
                for i in (6, 7): g.locator('#calc label').nth(i).click()
                ck(g.get_attribute('#pt200', 'aria-selected') == 'true', '계산기가 예산 선택을 바꿈')
            ck('63만 원' in g.text_content('#qbN'), '바 되돌림'); g.wait_for_timeout(300)
            g.evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#calc').scrollIntoView()")
            for s in ('#calc a[data-k]', '#qb a[data-k]'):
                with c.expect_page() as np: g.click(s)
                np.value.close(); g.bring_to_front(); x = g.evaluate('navigator.clipboard.readText()')
                ck('꽃분이 / 먹을까' in x and '63만 원' in x and '22.9만' in x, x); ck(ch in g.get_attribute(s, 'href'), 'href')
            if w == 1440: print('   복사:', x)
            g.click('#qbX'); ck(g.evaluate('qb.hidden'), '닫기'); g.focus('#calc input >> nth=0'); g.keyboard.press('Space'); ck(T('n') == '3곳 선택', '키보드')
            ck(not er, er); c.close()
print('FAIL' if bad else 'PASS', '오류', bad)
