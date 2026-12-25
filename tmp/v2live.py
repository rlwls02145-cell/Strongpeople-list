from playwright.sync_api import sync_playwright
U='https://proposal.strongpeople-ad.com/references-opus-v2.html?client=1'
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((1440,900),(390,844)):
        g=b.new_page(viewport={'width':w,'height':h});er=[];bad=[]
        g.on('pageerror',lambda e:er.append(str(e)));g.on('response',lambda r:r.status>=400 and bad.append((r.status,r.url)))
        g.goto(U);g.wait_for_selector('.row');g.wait_for_timeout(900);g.click('[data-ind="건기식"]');g.wait_for_timeout(500)
        print(w,g.evaluate('[document.documentElement.scrollWidth,REF2.length]'),g.inner_text('#answer').replace('\n',' '),er,bad,g.url[-60:])
        if w==390:
            for c in('cafe','hotdeal','thread','danggeun','blog','press'):
                u=g.evaluate('c=>REF2.filter(o=>o.ch===c).sort((a,b)=>b.v-a.v)[0].u',c);q=b.new_page()
                try: r=q.goto(u,timeout=12000,wait_until='domcontentloaded');print(c,r.status,q.title()[:40])
                except Exception as e: print(c,'ERR',str(e)[:60])
                q.close()
