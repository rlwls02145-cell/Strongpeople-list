import sys,json,threading,functools,http.server,os
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else None
if not BASE:
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
        def translate_path(s,p):
            r=super().translate_path(p); return r+'.html' if not os.path.exists(r) and os.path.exists(r+'.html') else r
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    BASE=f'http://127.0.0.1:{srv.server_port}/references-opus'
bad=0
def ok(n,c,i=''):
    global bad; bad+=not c; print('OK  ' if c else 'FAIL',n,i)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in [x for x in((1440,900),(390,844)) if not os.environ.get('W') or str(x[0])==os.environ['W']]:
        cx=b.new_context(viewport={'width':w,'height':h},permissions=['clipboard-read','clipboard-write']); pg=cx.new_page(); er=[]
        pg.on('pageerror',lambda e:er.append(str(e))); pg.on('console',lambda m:m.type=='error' and er.append(m.text)); pg.on('response',lambda r:r.status>=400 and er.append(f'{r.status} {r.url}'))
        ov=lambda n: ok(f'{w} 넘침 {n}',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        clip=lambda: pg.evaluate('navigator.clipboard.readText()')
        pg.goto(BASE+'?client=1'); pg.wait_for_selector('.list'); print(w,pg.inner_text('h1').replace('\n',' '))
        ok('고객용 숨김',pg.locator('#share').is_hidden())
        ov('첫화면'); pg.screenshot(path=f'tmp/s{w}_0.png')
        print(pg.locator('#rail button').all_inner_texts())
        for t in 'cafe hotdeal thread danggeun insta blog press'.split():
            pg.click(f'#rail [data-v="{t}"]'); pg.wait_for_timeout(60)
            print(' ',t,pg.inner_text('.mh h2'),'BEST',pg.locator('.best li').count(),'chips',pg.locator('.chips button').count()); ov(t)
            if t!='insta':
                r0=pg.locator('.list li').count(); 
                if pg.locator('.more').count():
                    pg.click('.more'); ok('더보기',pg.locator('.list li').count()>r0,pg.locator('.list li').count())
                    while pg.locator('.more').count(): pg.click('.more')
                ok('끝까지',str(pg.locator('.list li').count())==''.join(filter(str.isdigit,pg.inner_text('.mh h2 span'))))
                pg.screenshot(path=f'tmp/s{w}_{t}.png')
        print(pg.evaluate("[...document.querySelectorAll('.best em')].map(e=>e.textContent)"))
        pg.click('#rail [data-v="cafe"]'); print('best',pg.evaluate("[...document.querySelectorAll('.best a')].map(e=>e.innerText.replace(/\\n/g,'|'))"))
        for t in('질문형','정보형','후기형'):
            pg.click(f'.seg [data-v="{t}"]'); print('  ',t,pg.inner_text('.mh h2')); 
        ov('유형'); pg.click('.chips button:nth-child(2)'); print('  칩',pg.inner_text('.mh h2'),pg.url[-70:])
        pg.click('#rail [data-v="hotdeal"]'); pg.click('.seg [data-v="ch"]'); print(pg.locator('.chips button').all_inner_texts()); pg.click('.chips button:nth-child(2)'); print('  채널별',pg.inner_text('.mh h2')); ov('채널별')
        pg.fill('#q','얼라이브'); pg.wait_for_timeout(250); print('검색',pg.locator('#rail button').all_inner_texts()); pg.fill('#q','zzzz'); pg.wait_for_timeout(250); ok('0건 안내',pg.locator('.none').count()==1); pg.click('[data-k=clear]')
        ops=pg.evaluate("[...document.querySelectorAll('#ind option')].map(o=>[o.value,o.textContent])"); print(ops)
        for v,_ in ops[1:]:
            pg.select_option('#ind',v); n=int(''.join(filter(str.isdigit,pg.inner_text('.mh h2 span'))))
            s=pg.evaluate("[...document.querySelectorAll('#rail [data-k=ch]')].map(b=>[+b.querySelector('span').textContent.replace(',',''),b.disabled])")
            if not(s[0][0]==n==sum(x[0] for x in s[1:]) and all((x[0]==0)==x[1] for x in s[1:])): ok('통합 '+v,False,s)
        ov('통합'); pg.select_option('#ind','뷰티'); pg.evaluate('scrollTo(0,300)'); pg.screenshot(path=f'tmp/s{w}_ind.png')
        pg.click('[data-k=copy]'); c=clip(); ok('통합 복사',c.count('http')>50,repr(c[:150])+c[-60:]); print(pg.inner_text('#toast'))
        pg.click('#rail [data-v="thread"]'); print('  필터',pg.inner_text('.mh h2')); pg.click('[data-k=goto]'); ok('전체보기 이동','tab=thread' in pg.url)
        pg.go_back(); ok('뒤로',pg.locator('.back').count()==1); pg.click('.back'); ok('일반 탭',pg.locator('.back').count()==0)
        for i in(0,1): pg.locator('.list input').nth(i).check()
        pg.screenshot(path=f'tmp/s{w}_tray.png'); pg.click('#trayC'); print(clip()); pg.click('#trayX'); ok('해제',pg.locator('#tray').is_hidden())
        pg.click('#rail [data-v="insta"]'); print(pg.locator('.pages summary').all_inner_texts()); ok('지면8x4',pg.locator('.pages details').count()==8 and pg.locator('.posts a').count()==32); ok('제작4',pg.locator('.make li').count()==4)
        pg.locator('.pages summary').first.click(); pg.click('.ins>summary'); pg.locator('.shots button').last.scroll_into_view_if_needed()
        for i in range(10): pg.locator('.shots button').nth(i).scroll_into_view_if_needed()
        pg.wait_for_timeout(900); ok('캡처10',pg.evaluate("[...document.querySelectorAll('.shots img')].filter(i=>i.naturalWidth>0).length")==10); ov('인스타')
        pg.screenshot(path=f'tmp/s{w}_insta.png',full_page=True); pg.locator('.shots button').first.click(); ok('확대',pg.locator('#zoom').is_visible()); pg.screenshot(path=f'tmp/s{w}_zoom.png'); pg.click('#zoom button')
        for a in('as','plus'): pg.click(f'.jump a[href="#{a}"]'); ok('토글 '+a,pg.locator(f'#{a}').evaluate('d=>d.open'))
        pg.wait_for_timeout(700); pg.locator('.info').screenshot(path=f'tmp/s{w}_info.png'); ov('안내')
        small=pg.evaluate("[...document.querySelectorAll('button,.btn,select')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<40).map(e=>e.className+e.textContent.slice(0,20))"); ok('터치 높이',not small,small[:5])
        ok('에러 0',not er,er[:5]); cx.close()
    pg=b.new_page(); pg.goto(BASE+'?tab=cafe&group=병의원&type=질문형'); pg.wait_for_selector('.list'); print('딥링크',pg.inner_text('.mh h2'),pg.locator('#share').is_visible())
    b.close()
print('실패',bad)
