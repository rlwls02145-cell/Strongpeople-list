import sys; sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for a in 'cafe hotdeal blog_general thread press'.split():
        g=b.new_page(viewport={'width':1440,'height':900}); g.goto('https://proposal.strongpeople-ad.com/products?client=1#mc-'+a); g.wait_for_timeout(1500)
        print(a,g.evaluate("a=>{let e=document.getElementById('mc-'+a);return e?[Math.round(e.getBoundingClientRect().top),e.offsetHeight]:null}",a)); g.close()
