import http.server,threading,functools,json,sys
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[3])),functools.partial(Q,directory='.'));threading.Thread(target=sv.serve_forever,daemon=True).start()
U='http://127.0.0.1:'+sys.argv[3]+'/references-opus-v2.html'
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((int(sys.argv[1]),int(sys.argv[2])),):
        c=b.new_context(viewport={'width':w,'height':h},permissions=['clipboard-read','clipboard-write']);g=c.new_page();er=[]
        g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:m.type=='error' and er.append(m.text))
        g.goto(U+'?client=1');g.wait_for_selector('.row');g.wait_for_timeout(1200)
        ov=lambda:g.evaluate('[document.documentElement.scrollWidth,innerWidth]')
        print(w,ov(),g.evaluate("""()=>{const c={};REF2.forEach(o=>c[o.ch]=(c[o.ch]||0)+1);return [REF2.length,c,new Set(REF2.map(o=>o.id)).size,REF2.filter(o=>!o.n||!o.ind||!o.type).length,document.querySelectorAll('.dir li').length,document.fonts.check('16px "Wanted Sans Variable"')]}"""))
        g.screenshot(path=f'tmp/v{w}_a.png')
        g.screenshot(path=f'tmp/v{w}_full.png',full_page=True)
        g.click('[data-ind="뷰티"]');g.wait_for_timeout(900);print(g.inner_text('#answer'));g.screenshot(path=f'tmp/v{w}_b.png')
        # 전 항목 도달: 채널별 전부 펼치기
        for ch in 'cafe hotdeal thread danggeun insta blog press'.split():
            g.goto(U+'?client=1&ch='+ch);g.wait_for_selector('.row')
            while g.locator('.more').count(): g.locator('.more').first.click()
            print(ch,g.locator('.row a').count(),g.evaluate("new Set([...document.querySelectorAll('.row a')].map(a=>a.href)).size"),ov(),end=' | ')
        g.goto(U+'?client=1&ind='+'병의원·의료');g.wait_for_selector('.row');print('\n',g.inner_text('#answer'))
        for i in(0,1,2): g.locator('#groups .pk').nth(i).click()
        g.fill('#fQ','치과');g.wait_for_timeout(700);print(g.inner_text('#cnt'),g.url)
        g.click('#trayGo');g.wait_for_timeout(200);g.screenshot(path=f'tmp/v{w}_c.png');print(g.input_value('#txt')[:420])
        for f in('mail','xls'):
            g.check(f'[value={f}]');print('--',g.input_value('#txt')[:160])
        g.click('#doCopy');g.wait_for_timeout(150);print('clip',len(g.evaluate('navigator.clipboard.readText()')),g.inner_text('#toast'))
        g.click('#doLink');g.wait_for_timeout(150);L=g.evaluate('navigator.clipboard.readText()');print(L)
        g.keyboard.press('Escape');g.goto(L);g.wait_for_selector('#got:not([hidden])');print(g.inner_text('#gotH'));g.screenshot(path=f'tmp/v{w}_d.png')
        g.goto(U);g.wait_for_selector('.row');g.wait_for_timeout(900)
        q=g.evaluate("()=>{const o=REF2.filter(o=>o.v).sort((a,b)=>b.v-a.v)[0];const r=document.getElementById('cv').getBoundingClientRect();return [r.left+o.x,r.top+scrollY+o.y]}")
        g.evaluate('y=>scrollTo({top:y-500,behavior:"instant"})',q[1]);g.mouse.click(q[0],q[1]-g.evaluate('scrollY'));g.wait_for_timeout(200);print('tip',g.inner_text('#tip')[:90].replace('\n',' / '))
        g.click('[data-shot="02"]');g.wait_for_timeout(300);print('zoom',g.evaluate("document.getElementById('zoom').open"));g.keyboard.press('Escape')
        g.click('#dirs summary');print('dir',ov());print('small',g.evaluate("[...document.querySelectorAll('button,a.btn,select,input')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<39).map(e=>e.className+e.textContent.slice(0,10)).slice(0,5)"))
        g.evaluate("document.getElementById('insta').scrollIntoView({behavior:'instant'})");g.wait_for_timeout(700);g.screenshot(path=f'tmp/v{w}_e.png');g.goto(U+'?client=1&ind=뷰티');g.wait_for_selector('.row');g.wait_for_timeout(400);g.click('#toList');g.wait_for_timeout(1200);g.screenshot(path=f'tmp/v{w}_f.png');print('ERR',er)
