import sys, threading, functools, http.server
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 8951), functools.partial(Q, directory='.'))
threading.Thread(target=s.serve_forever, daemon=True).start()
url = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8951/proposal-opus-insta.html'
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 900), (390, 844)):
        g = b.new_page(viewport={'width': w, 'height': h}); err = []
        g.on('pageerror', lambda e: err.append(str(e)))
        g.on('console', lambda m: m.type == 'error' and err.append(m.text))
        g.goto(url + '?client=1', wait_until='load'); g.wait_for_timeout(2500)
        print(w, g.evaluate("""()=>{const h=document.querySelector('h1'),r=document.createRange(),L={};
        for(const n of h.childNodes){if(n.nodeType!==3)continue;for(let i=0;i<n.length;i++){r.setStart(n,i);r.setEnd(n,i+1);const c=r.getClientRects()[0];if(c){const k=Math.round(c.top);L[k]=(L[k]||'')+n.data[i]}}}
        return {over:document.documentElement.scrollWidth-innerWidth,lines:Object.values(L),title:document.title}}"""), '오류', err)
        g.screenshot(path=f'tmp/insta_h1_{w}.png'); g.close()
    b.close()
s.shutdown()
