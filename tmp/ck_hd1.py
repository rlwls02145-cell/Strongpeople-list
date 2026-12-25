import sys,re,threading,http.server,functools,json
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
mode=sys.argv[1]
live=len(sys.argv)>2
if live: B=sys.argv[2]
else:
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='.'));threading.Thread(target=sv.serve_forever,daemon=True).start()
    B=f'http://127.0.0.1:{sv.server_port}/proposal-opus-hotdeal.html'
tag='live' if live else 'loc'
bad=0
def ok(n,c,x=''):
    global bad; bad+=not c; print('PASS' if c else 'FAIL',n,x)
OV='document.documentElement.scrollWidth-innerWidth'
CLIP="window.__c=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{__c.push(t);return Promise.resolve()}}});window.__b=[];navigator.sendBeacon=(u,b)=>{b.text().then(t=>__b.push(t));return true};"
with sync_playwright() as p:
    br=p.chromium.launch()
    for w,h in [x for x in((1440,900),(390,844)) if str(x[0])==mode]:
        c=br.new_context(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500);c.add_init_script(CLIP)
        g=c.new_page();er=[];g.on('console',lambda m:er.append(m.text) if m.type=='error' else 0);g.on('pageerror',lambda e:er.append(str(e)));g.on('response',lambda r:er.append(f'{r.status} {r.url}') if r.status>=400 else 0)
        r=g.goto(B+'?client=1&preview=1',wait_until='networkidle')
        T=g.evaluate('document.body.innerText')
        ok(f'{w} 고유문구',r.status==200 and '결제로 안 이어집니다' in T and '핫딜 중심으로' in T.replace('\n',' ') and g.title().startswith('특가 글 올려도'),(r.status,g.title(),g.evaluate("document.querySelector('h1').innerText")))
        ok(f'{w} 순서',1,g.evaluate("[...document.querySelectorAll('main>section')].map(s=>s.id||s.querySelector('h2').innerText.replace(/\\n/g,' '))"))
        ok(f'{w} 넘침(접힘)',g.evaluate(OV)<=0,g.evaluate(OV))
        ok(f'{w} 핫딜 맨 위·펼침',g.evaluate("(()=>{let d=document.querySelectorAll('.chs>details');return d.length==5&&d[0].id=='c-hotdeal'&&d[0].open&&[...d].slice(1).every(x=>!x.open)})()"))
        for y in range(0,g.evaluate('document.body.scrollHeight'),700): g.evaluate(f'scrollTo(0,{y})');g.wait_for_timeout(60)
        g.wait_for_timeout(300);g.evaluate('scrollTo(0,0)');g.wait_for_timeout(600);g.screenshot(path=f'tmp/hd1_{tag}_{w}.png',full_page=True)
        n=g.locator('main summary').count();f=0
        for i in range(n):
            s=g.locator('main summary').nth(i);d=s.locator('xpath=..')
            a=d.evaluate('e=>e.open');s.click();b=d.evaluate('e=>e.open');s.click();z=d.evaluate('e=>e.open');f+=not(a!=b and z==a)
        ok(f'{w} 펼침/접힘 {n}개',f==0,f)
        g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        ok(f'{w} 넘침(모두 펼침)',g.evaluate(OV)<=0,g.evaluate(OV))
        for b in (50,150,200,500):
            g.click(f'#pt{b}');v=g.evaluate("[...document.querySelectorAll('.pp')].filter(x=>!x.hidden).map(x=>x.id)")
            t=g.locator('#qb p').inner_text().replace('\n',' ');cells=g.evaluate(f"[document.querySelectorAll('#pp{b} .cells i').length,document.querySelector('#pp{b}').dataset.n]")
            ok(f'{w} 예산 {b}',v==[f'pp{b}'] and f'{cells[0]}건'==cells[1] and g.evaluate(OV)<=0,(t,cells))
        g.screenshot(path=f'tmp/hd1_{tag}_{w}_bud.png')
        for x in g.locator('.ft button').all():
            x.click();v=g.evaluate("[...document.querySelectorAll('.pf li')].filter(e=>!e.hidden).map(e=>e.querySelector('.tag').innerText)");ok(f'{w} 사례 '+x.inner_text(),v and v[0]=='핫딜',v)
        c.route('https://pf.kakao.com/**',lambda r:r.fulfill(body='x'))
        g.evaluate("document.querySelectorAll('a[target=_blank]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()))")
        g.click('#pp500 [data-k]');g.evaluate("document.querySelector('.hero [data-k]').click()");g.wait_for_timeout(200)
        cp=g.evaluate('__c');ok(f'{w} 카톡 복사',len(cp)==2 and all(x.split('\n')[0]=='핫딜 제안서 보고 문의드립니다.' for x in cp),cp)
        ok(f'{w} 콘솔·404 오류',not er,er)
        if live:
            g.goto(B+'?client=1&r=r_test0000',wait_until='networkidle');g.wait_for_timeout(400);ok(f'{w} track path',any('"path":"/proposal-opus-hotdeal"' in x for x in g.evaluate('__b')),g.evaluate('__b'))
        c.close()
    # 요소가 없어도 카톡 복사가 되는지
    if mode=='null':
        c=br.new_context(viewport={'width':1440,'height':900});c.add_init_script(CLIP);src=open('proposal-opus-hotdeal.html',encoding='utf-8').read()
        for s in ['#brand','#real','#re','.slots','.sws','.eg','#sim','.ft','.pf','.seg','.pp','#qb','#qbX','#qbA','#toast','.toc','.top','#budget','#insta','#cases','#terms','#contact']:
            g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
            # 본 스크립트가 돌기 직전에 지운다
            body=src.replace('<script src="./assets/member.js?v=2"></script>',f"<script src=\"./assets/member.js?v=2\"></script><script>document.querySelectorAll('{s}').forEach(e=>e.remove())</script>",1)
            g.route('**/proposal-opus-hotdeal.html*',lambda r,q=None,b=body:r.fulfill(body=b,content_type='text/html; charset=utf-8'))
            g.goto(B+'?client=1&preview=1',wait_until='load')
            g.evaluate("document.querySelectorAll('a[target=_blank]').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));document.querySelectorAll('.seg button,.ft button,.sw,.eg button,#re,#qbX').forEach(b=>b.click());let k=document.querySelectorAll('main a[data-k],.bar a[data-k]');k[0].click()");g.wait_for_timeout(150)
            x=g.evaluate('__c');ok('없어도 동작 '+s,not er and x and x[-1].startswith('핫딜 제안서'),er);g.close()
    br.close()
print('실패',bad)
