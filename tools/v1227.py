import sys,json,re,threading,functools,http.server
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
base=sys.argv[1] if len(sys.argv)>1 else None
if not base:
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',8977),functools.partial(H,directory='.'));threading.Thread(target=srv.serve_forever,daemon=True).start();base='http://127.0.0.1:8977'
ext='' if base.startswith('https') else '.html'
bad=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    def run(name,q,w):
        c=b.new_context(viewport={'width':w,'height':900})
        c.add_init_script("window.__cp=[];navigator.clipboard&&(navigator.clipboard.writeText=t=>{window.__cp.push(t);return Promise.resolve()});window.open=()=>null")
        c.route(re.compile(r'https://(tally\.so|pf\.kakao\.com|strongpeople-track).*'),lambda r:r.abort())
        pg=c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
        r=pg.goto(f'{base}/{name}{ext}{q}',wait_until='load')
        lead=pg.inner_text('p.lead')
        hrefs=pg.eval_on_selector_all('a[href*="tally.so"]','a=>a.map(x=>x.getAttribute("href"))')
        srcs=sorted(set(re.findall(r'source=(\w+)',' '.join(hrefs))))
        pg.click('p.lead ~ .btns a.b1')
        ap=pg.get_attribute('.apm iframe','src');ap=re.search(r'source=(\w+)',ap).group(1)
        pg.click('.apm-x')
        pg.evaluate("document.querySelector('p.lead ~ .btns a[data-k]').click()");pg.wait_for_timeout(200)
        kk=pg.evaluate("window.__cp[0]||''").split('\n')[0]
        ov=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        inner=pg.eval_on_selector_all('a[href*="client=1"]','a=>[a.length,a.filter(x=>x.getAttribute("href").includes("source=inbound")).length]')
        c.close()
        return dict(status=r.status,lead=lead[:45],n=len(hrefs),href=srcs,apply=ap,kakao=kk,title=None,inner=inner,overflow=ov,err=err)
    # 12-28 확정: 정식 4종(proposal-*)은 ?source=inbound 여도 글·카톡 첫 줄은 그대로, 신청 출처만 바뀐다
    for pre in ('proposal-opus-','proposal-'):
        for k in ('final','hotdeal','agency','insta'):
            for s in ('inbound','outbound',''):
                for w in (390,1440):
                    n=pre+k;d=run(n,f'?client=1&source={s}' if s else '?client=1',w)
                    want='inbound' if s=='inbound' else 'outbound'
                    ok=d['status']==200 and d['href']==[want] and d['apply']==want and (('다시' in d['kakao'])==(s=='inbound' and pre=='proposal-opus-')) and d['overflow']<=0 and not d['err']
                    if not ok: bad.append((n,s,w,d))
                    if w==390: print(f"| {n} | {s or '(없음)'} | {d['n']}개 {','.join(d['href'])} | {d['apply']} | {d['lead']} | {d['kakao']} | {'PASS' if ok else 'FAIL'} |")
    for pre in ('proposal-opus-inbound-','proposal-inbound-'):
        for k in ('final','hotdeal','agency','insta'):
            d=run(pre+k,'',390);ok=d['status']==200 and d['href']==['inbound'] and d['apply']=='inbound' and not d['err']
            if not ok: bad.append((pre+k,d))
            print(f"| {pre+k} | (옛·인바운드 주소) | {d['status']} · {d['n']}개 {','.join(d['href'])} | {d['apply']} | {d['lead']} | {d['kakao']} | {'PASS' if ok else 'FAIL'} |")
    b.close()
print('FAIL',len(bad),bad[:4])
