# -*- coding: utf-8 -*-
"""WEB-1~5 실측: python tmp/wu_chk.py <주소>   (폭 2개 동시 실행)"""
import sys,re,asyncio
from playwright.async_api import async_playwright
sys.stdout.reconfigure(encoding='utf-8')
base=sys.argv[1].rstrip('/')
N=['final','hotdeal','agency','insta']; NEW=[f'proposal-{p}{n}' for p in ('','inbound-') for n in N]; OLD=[x.replace('proposal-','proposal-opus-') for x in NEW]
ok=0; bad=[]
HT=re.compile('#(<[^>]+>)*내돈내산|내돈내산')
def t(c,m):
    global ok
    if c: ok+=1
    else: bad.append(m)
async def go(g,u,**k):
    for i in range(4):
        try: return await g.goto(u,**k)
        except Exception as e:
            if i==3 or 'REFUSED' not in str(e): raise
            await asyncio.sleep(1)
async def one(b,sem,w,name):
    async with sem:
        c=await b.new_context(viewport={'width':w,'height':900 if w>400 else 844},reduced_motion='reduce'); g=await c.new_page(); er=[]
        g.on('pageerror',lambda e:er.append(str(e)[:90])); g.on('response',lambda r:er.append(f'{r.status} {r.url[:90]}') if r.status>=400 and base in r.url else None)
        r=await go(g,f'{base}/{name}.html?client=1&r=r_test0001'.replace('&r=r_test0001',''),wait_until='load'); await g.wait_for_timeout(700)
        t(r.status==200,f'{w} {name} {r.status}')
        ov=await g.evaluate("(async()=>{const a=[];const f=()=>a.push(document.documentElement.scrollWidth-innerWidth);f();for(const x of document.querySelectorAll('.seg [role=tab]')){x.click();f()}document.querySelectorAll('details').forEach(d=>d.open=true);f();return Math.max(...a)})()")
        t(ov<=0,f'{w} {name} 넘침 {ov}'); t(not er,f'{w} {name} 오류 {er}')
        src='inbound' if 'inbound' in name else 'outbound'
        L=await g.eval_on_selector_all('a[href]',"e=>e.map(a=>a.getAttribute('href'))")
        ta=[x for x in L if 'tally.so' in x]; t(len(ta)==9 and all('source='+src in x for x in ta),f'{w} {name} 신청 {ta}')
        inn=[x for x in L if re.match(r'\./(?!assets/|favicon)',x)]
        t(len(inn)>=49 and all(('source=inbound' in x)==(src=='inbound') and 'client=1' in x for x in inn),f'{w} {name} 내부링크')
        await g.locator("a[href*=\"tally.so\"]:visible").first.click(timeout=8000); await g.wait_for_timeout(200)
        f=await g.get_attribute('.apm-f','src'); t(f and 'source='+src in f,f'{w} {name} 신청창 {f}')
        if 'insta' in name:
            h=await g.content(); t(HT.search(h) and '사용후기' not in h,f'{w} {name} 내돈내산'); 
        await c.close()
async def dest(b,sem,w,u,want='inbound'):
    async with sem:
        c=await b.new_context(viewport={'width':w,'height':900 if w>400 else 844}); g=await c.new_page(); er=[]
        g.on('pageerror',lambda e:er.append(str(e)[:90]))
        await go(g,base+'/'+u,wait_until='load'); await g.wait_for_timeout(2500)
        ta=await g.eval_on_selector_all('a[href*="tally.so/r/GezMLZ"]',"e=>e.map(a=>a.href)")
        await g.evaluate("addEventListener('click',e=>e.preventDefault());document.querySelectorAll('a[href^=\"./\"]').forEach(a=>{if(!/source=/.test(a.href))a.click()})")
        inn=await g.eval_on_selector_all('a[href]',"e=>e.map(a=>a.getAttribute('href')).filter(h=>/^(\\.\\/[\\w-]*|[\\w-]+\\.html)([?#]|$)/.test(h))")
        if want=='inbound':
            t(ta and all('source=inbound' in x for x in ta),f'{w} {u} 신청 {ta[:3]}'); t(all('source=inbound' in x for x in inn),f'{w} {u} 내부 {[x for x in inn if "source=inbound" not in x][:3]}')
        else: t(ta and not any('source=inbound' in x for x in ta),f'{w} {u} 일반인데 inbound')
        t(not er,f'{w} {u} 오류 {er}'); await g.evaluate("window.SPApply&&0")
        if await g.evaluate("!!window.SPApply"):
            await g.evaluate("document.querySelector('a[href*=\"tally.so/r/GezMLZ\"]').click()"); await g.wait_for_timeout(200)
            f=await g.get_attribute('.apm-f','src'); t(f and ('source=inbound' in f)==(want=='inbound'),f'{w} {u} 신청창 {f}')
        else: bad.append(f'{w} {u} 신청창 스크립트 없음')
        await c.close()
async def redir(b,w,u,want):
    c=await b.new_context(viewport={'width':w,'height':844}); g=await c.new_page(); tr=[]
    await c.route('**/*workers.dev/**',lambda r:(tr.append(r.request.post_data),r.abort())[1])
    await go(g,base+'/'+u,wait_until='commit')
    try: await g.wait_for_url(re.compile(want),timeout=9000,wait_until='load'); await g.wait_for_timeout(900); t(True,''); print('이동',w,u,'→',g.url.replace(base,''),'| 방문 신호',[x for x in tr])
    except Exception as e: t(False,f'{w} {u} → {g.url}')
    if 'r=r_' in u and '127.0.0.1' not in base: t(len(tr)==1,f'{u} 방문 신호 {tr}')
    await c.close()
async def jsnav(b,w):
    for u,setup in (('cafe.html?client=1&source=inbound',"document.querySelector('#listBody input[type=checkbox]').click()"),('press.html?client=1&source=inbound',"[...document.querySelectorAll('input[type=checkbox]')].find(e=>e.closest('tr,.gp-wrap')&&!e.disabled).click()")):
        c=await b.new_context(viewport={'width':w,'height':900}); g=await c.new_page()
        await go(g,base+'/'+u,wait_until='load'); await g.wait_for_timeout(3000)
        try:
            await g.evaluate(setup); await g.wait_for_timeout(300); await g.evaluate("document.getElementById('selGuide').click()"); await g.wait_for_url(re.compile('guide'),timeout=8000); t('source=inbound' in g.url,f'{u} → {g.url}'); print('선택→가이드',w,g.url.replace(base,''))
        except Exception as e: t(False,f'{w} {u} 선택 {str(e)[:120]}')
        await c.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); sem=asyncio.Semaphore(4)
        P=sys.argv[2]
        J=[one(b,sem,w,n) for w in (1440,390) for n in NEW+OLD]
        if P!='pages': J=[]
        if P=='dest': J+=[dest(b,sem,w,u) for w in (1440,390) for u in [f'{x}.html?client=1&source=inbound' for x in ('proposal-3','products','sns-products','cafe','press','references','instagram','index')]]
        if P=='dest': J+=[dest(b,sem,1440,'guide.html?client=1&source=inbound'),dest(b,sem,1440,'products.html?client=1','x'),dest(b,sem,1440,'proposal-3.html?client=1','x')]
        await asyncio.gather(*J)
        for w in (1440,390) if P=='redir' else ():
            await redir(b,w,'proposal.html?type=4',r'/proposal-agency(\.html)?\?client=1$')
            await redir(b,w,'proposal.html?type=4&client=1&r=r_test0001&apply=1',r'/proposal-agency(\.html)?\?.*r=r_test0001')
            await redir(b,w,'proposal.html?client=1&source=inbound&type=4',r'/proposal-inbound-agency(\.html)?\?.*source=inbound')
            await redir(b,w,'proposal-4.html?r=r_test0001',r'/proposal-agency(\.html)?\?r=r_test0001&client=1$')
            await redir(b,w,'proposal-4.html?client=1&source=inbound',r'/proposal-inbound-agency')
            await redir(b,w,'v2/proposal-4.html',r'/proposal-agency')
        if P=='redir': await jsnav(b,1440)
        await b.close()
    print('통과',ok,'실패',len(bad)); [print(' X',x) for x in bad]
asyncio.run(main())
