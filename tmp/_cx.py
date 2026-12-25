import sys,re,threading,functools,http.server
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8931),functools.partial(Q,directory='.'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((1440,900),(390,844)):
        pg=b.new_page(viewport={'width':w,'height':h});err=[];bad=[]
        pg.on('console',lambda m:m.type=='error' and err.append(m.text))
        pg.on('pageerror',lambda e:err.append(str(e)))
        pg.on('response',lambda r:r.status>=400 and bad.append((r.status,r.url)))
        r=pg.goto('http://127.0.0.1:8931/proposal-codex-t1.html?client=1');pg.wait_for_timeout(3500)
        print(w,'HTTP',r.status,'err',err,'bad',bad,'over',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
        H=pg.evaluate('document.body.scrollHeight')
        for y in range(0,H,500): pg.evaluate(f'scrollTo(0,{y})');pg.wait_for_timeout(60)
        pg.evaluate('scrollTo(0,0)');pg.wait_for_timeout(1200)
        pg.screenshot(path=f'tmp/cx{w}.png',full_page=True)
        t=pg.evaluate('document.body.innerText')
        print('일베' in t, '일베' in pg.content())
        if w==1440:
            open('tmp/cx.txt','w',encoding='utf-8').write(t)
            print(pg.eval_on_selector_all('a','a=>[...new Set(a.map(x=>x.getAttribute("href")))]'))
            print(pg.eval_on_selector_all('img','a=>a.map(x=>[x.getAttribute("src"),x.naturalWidth])'))
    b.close()
srv.shutdown()
