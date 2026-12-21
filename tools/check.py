"""Behavior checks for the site. Usage: python3 tools/check.py http://localhost:8790/
For the accessibility scan, set AXE to the path of axe.min.js (npm package axe-core)."""
import os, sys, re, pathlib
from playwright.sync_api import sync_playwright
U=sys.argv[1]; ROOT=pathlib.Path(__file__).resolve().parent.parent
AXE=pathlib.Path(os.environ.get('AXE','node_modules/axe-core/axe.min.js'))
GL=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
PAGES=['index.html','404.html']+['projects/'+p.name for p in sorted((ROOT/'projects').glob('*.html'))]
bad=0
def ok(name,cond,info=''):
    global bad; bad+=not cond; print(('pass ' if cond else 'FAIL ')+name+(f'  [{info}]' if info!='' else ''))
def links():
    miss=[]
    for p in PAGES:
        t=(ROOT/p).read_text(); base=(ROOT/p).parent
        ids=set(re.findall(r'\bid="([^"]+)"',t)); 
        if len(ids)!=len(re.findall(r'\bid="([^"]+)"',t)): miss.append(p+': repeated id')
        refs=re.findall(r'(?:href|src|poster)="([^"]+)"',t)+[u.split()[0] for s in re.findall(r'srcset="([^"]+)"',t) for u in s.split(',')]
        for r in refs:
            if re.match(r'(https?:|mailto:|data:)',r): continue
            f,_,h=r.partition('#'); q=(base/f) if not f.startswith('/') else ROOT/f[1:]
            if not f: tgt=t
            else:
                if q.is_dir(): q=q/'index.html'
                if not q.exists(): miss.append(f'{p} -> {r}'); continue
                tgt=q.read_text() if q.suffix=='.html' else ''
            if h and f'id="{h}"' not in tgt: miss.append(f'{p} -> {r} (no such id)')
    ok('every local link, picture and anchor exists',not miss,miss or '')
links()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=GL)
    errs=[]
    def page(w=1440,h=900,**k):
        c=b.new_context(viewport={'width':w,'height':h},**k); p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); return c,p
    # home
    c,p=page(permissions=['clipboard-read','clipboard-write']); p.goto(U+'index.html'); p.wait_for_selector('.is3d',timeout=60000)
    ok('home: 3D board starts',True)
    d=p.locator('.demo'); d.scroll_into_view_if_needed(); say=p.locator('.demo .say span')
    p.click('[data-try=big]'); p.wait_for_function("document.querySelector('.demo').dataset.s=='trip'",timeout=60000); ok('relay demo: jam trips',True,say.inner_text())
    p.click('[data-try=surge]'); p.wait_for_function("document.querySelector('.demo .say span').textContent.includes('kept running')",timeout=60000); ok('relay demo: normal start keeps running',True,say.inner_text())
    p.click('[data-try=mild]'); p.wait_for_function("document.querySelector('.demo').dataset.s=='trip'",timeout=90000); ok('relay demo: small overload trips late',True,say.inner_text())
    p.locator('.demo [name=load]').focus(); [p.keyboard.press('ArrowLeft') for _ in range(9)]; p.wait_for_timeout(300); ok('relay demo: slider works from keyboard',d.get_attribute('data-s')!='trip',say.inner_text())
    for k in ('vin','sw','vout','gnd'):
        p.click(f'button[data-net={k}]'); ok(f'copper map: {k}',p.locator('.netmap').first.get_attribute('data-on')==k and p.locator(f'button[data-net={k}]').get_attribute('aria-pressed')=='true')
    p.click('button[data-net=gnd]'); ok('copper map: second click clears',p.locator('.netmap').first.get_attribute('data-on') is None)
    p.click('[data-copy]'); p.wait_for_timeout(200); ok('email copies',p.evaluate('navigator.clipboard.readText()')=='avu77329@gmail.com')
    p.locator('video[data-clip]').scroll_into_view_if_needed(); p.wait_for_timeout(1200); ok('clip plays on screen',not p.evaluate("document.querySelector('video[data-clip]').paused"))
    p.click('.play'); p.wait_for_timeout(200); ok('clip pauses',p.evaluate("document.querySelector('video[data-clip]').paused"))
    p.goto(U+'index.html#projects'); p.wait_for_timeout(900); y=p.evaluate("document.querySelector('#projects').getBoundingClientRect().top"); ok('Projects link lands on the section',-5<y<140,round(y))
    p.keyboard.press('Home'); p.reload(); p.wait_for_timeout(300); p.keyboard.press('Tab'); ok('first Tab is the skip link','skip' in p.evaluate("(document.activeElement.className+document.activeElement.textContent).toLowerCase()"))
    c.close()
    # breaker page
    c,p=page(); p.goto(U+'projects/circuit-breaker.html'); p.click('[data-try=big]'); p.wait_for_function("document.querySelector('.demo').dataset.s=='trip'",timeout=60000); ok('breaker demo: big overload',True,p.locator('.demo .say span').inner_text())
    p.click('[data-try=mild]'); p.wait_for_function("document.querySelector('.demo .say span').textContent.includes('seconds')",timeout=90000); ok('breaker demo: small overload',True,p.locator('.demo .say span').inner_text())
    p.locator('a[data-zoom]').first.click(); ok('pictures open full screen',p.evaluate("document.querySelector('dialog').open")); n=p.locator('.box .bar span').inner_text(); p.keyboard.press('ArrowRight'); n2=p.locator('.box .bar span').inner_text(); p.keyboard.press('Escape'); ok('arrow keys and Esc work',n!=n2 and not p.evaluate("document.querySelector('dialog').open"),f'{n} -> {n2}')
    ok('focus returns to the picture',p.evaluate("document.activeElement.matches('a[data-zoom]')")); c.close()
    # board page
    c,p=page(); p.goto(U+'projects/power-supply-board.html'); p.wait_for_selector('.viewer.is3d',timeout=60000)
    def shot(): return p.locator('.viewer').screenshot()
    p.wait_for_timeout(800); a=shot(); p.locator('.viewer canvas').focus(); [p.keyboard.press('ArrowRight') for _ in range(4)]; p.wait_for_timeout(700); z=shot(); ok('board turns with arrow keys',a!=z)
    x=p.locator('.viewer').bounding_box(); p.mouse.move(x['x']+700,x['y']+300); p.mouse.down(); p.mouse.move(x['x']+560,x['y']+320,steps=4); p.mouse.up(); p.wait_for_timeout(1500); a=shot(); ok('board turns with drag',a!=z)
    p.locator('.slide input').fill('100'); p.wait_for_timeout(3500); z=shot(); ok('slider takes the board apart',a!=z); c.close()
    ok('no script errors',not errs,errs or ''); errs.clear()
    # fallbacks
    c,p=page(reduced_motion='reduce'); p.goto(U+'index.html'); p.wait_for_timeout(1500); ok('reduced motion: no 3D, still picture shown',p.locator('.is3d').count()==0 and p.evaluate("document.querySelector('.poster img').naturalWidth>0"))
    ok('reduced motion: name and facts on the first screen',p.evaluate("(()=>{const r=document.querySelector('.hello h1').getBoundingClientRect(),f=document.querySelector('.facts').getBoundingClientRect(),a=document.querySelector('.apart h2').getBoundingClientRect();return r.top>40&&r.bottom<innerHeight&&f.bottom<=innerHeight+2&&a.top>=innerHeight-2})()")); p.goto(U+'projects/traffic-light-controller.html'); p.wait_for_timeout(600); ok('reduced motion: clip stays paused',p.evaluate("document.querySelector('video').paused")); c.close()
    c,p=page(java_script_enabled=False); p.goto(U+'index.html'); p.wait_for_timeout(500); ok('no JavaScript: text present','Hiring interns' in p.inner_text('body'),p.locator('body').bounding_box()['height']); c.close()
    c,p=page(); p.goto(U+'index.html'); p.wait_for_selector('.is3d',timeout=60000); p.evaluate('__board.settle(.4)'); o=p.evaluate("[getComputedStyle(document.querySelector('.facts')).opacity,getComputedStyle(document.querySelector('.apart>div')).opacity]"); p.evaluate('__board.settle(1)'); o+=p.evaluate("[getComputedStyle(document.querySelector('.apart>div')).opacity]"); ok('text clears the moving board, then returns',o==['0','0','1'],o); c.close()
    # bugs found in review, kept as tests
    c,p=page(); p.goto(U+'index.html'); p.wait_for_selector('.is3d',timeout=60000); p.wait_for_timeout(2500); stuck=0
    for _ in range(6):
        p.evaluate("(()=>{const r=document.documentElement;r.style.scrollBehavior='auto';scrollTo(0,5000);return new Promise(f=>setTimeout(()=>{scrollTo(0,0);f()},60))})()"); 
        try: p.wait_for_function("+getComputedStyle(document.querySelector('.facts')).opacity>.98",timeout=9000)
        except Exception: stuck+=1
    ok('opening recovers after a fast jump down and up',stuck==0,stuck or '')
    p.evaluate("window.__x=document.querySelector('.stick canvas').getContext('webgl2').getExtension('WEBGL_lose_context');__x.loseContext()"); p.wait_for_timeout(400); a=p.locator('.is3d').count(); p.evaluate('__x.restoreContext()'); p.wait_for_timeout(1200); ok('lost 3D context: still picture, then the board again',a==0 and p.locator('.is3d').count()==1)
    p.evaluate("document.querySelector('.demo').scrollIntoView({block:'center'})"); p.evaluate("(()=>{const l=document.querySelector('.demo [name=load]');l.value=1.5;l.dispatchEvent(new Event('input'));window.__t=performance.now();setTimeout(()=>{l.value=4;l.dispatchEvent(new Event('input'))},1300);const say=document.querySelector('.demo .say span');new MutationObserver(()=>{if(say.textContent.startsWith('Shut'))window.__e=(performance.now()-__t)/1000}).observe(say,{childList:true,characterData:true,subtree:true})})()")
    p.wait_for_function('window.__e',timeout=60000); s=float(re.search(r'([\d.]+) sec',p.locator('.demo .say span').inner_text()).group(1)); ok('demo reports the time that really passed',s>1.0,f"{s} s shown, {p.evaluate('__e'):.1f} s on the clock")
    p.evaluate('scrollTo(0,document.documentElement.scrollHeight)'); p.wait_for_timeout(500); ok('menu marks Contact at the page end',p.evaluate("document.querySelector('.top nav a[aria-current]').textContent")=='Contact'); c.close()
    c,p=page(390,844,has_touch=True,is_mobile=True); p.goto(U+'index.html'); p.wait_for_selector('.is3d',timeout=60000); p.evaluate("document.documentElement.style.scrollBehavior='auto';scrollTo(0,420)"); p.wait_for_timeout(1500)
    ok('phone: hidden link cannot be tapped',p.evaluate("(()=>{const a=document.querySelector('.apart .go'),r=a.getBoundingClientRect();return getComputedStyle(a).pointerEvents=='none'||r.top>innerHeight})()"))
    p.goto(U+'projects/circuit-breaker.html'); p.locator('a[data-zoom]').first.tap(); p.wait_for_timeout(400); cdp=c.new_cdp_session(p)
    def swipe(x0,x1):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':420}]})
        for i in range(1,9): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*i/8,'y':420}]})
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); p.wait_for_timeout(300)
    n=p.locator('.box .bar span').inner_text(); swipe(320,60); n2=p.locator('.box .bar span').inner_text(); swipe(60,320); ok('phone: swipe moves between pictures and stays on the page',n!=n2 and 'circuit-breaker' in p.url,f'{n} -> {n2}'); c.close()
    c,p=page(1280,800); p.goto(U+'projects/circuit-breaker.html'); p.locator('a[data-zoom]').first.click(); y=p.evaluate('scrollY'); p.mouse.move(600,400); p.mouse.wheel(0,900); p.wait_for_timeout(400); ok('page does not scroll behind the picture viewer',p.evaluate('scrollY')==y); c.close()
    c,p=page(); p.goto(U+'projects/power-supply-board.html'); p.wait_for_selector('.viewer.is3d',timeout=60000); p.locator('.slide input').focus(); p.keyboard.press('Shift+Tab'); ok('3D board shows keyboard focus',p.evaluate("document.activeElement.tagName=='CANVAS'&&getComputedStyle(document.querySelector('.viewer'),'::after').borderTopWidth=='2px'")); c.close()
    # opening screen: words never touch the board, and the facts are on screen, at sizes that once failed
    for w,h in ((390,844),(390,664),(375,553),(360,740),(844,390),(667,375),(768,1024),(1024,768),(1092,500),(1280,640),(1440,900),(2560,1440)):
        c,p=page(w,h); p.goto(U+'index.html'); p.wait_for_selector('.is3d',timeout=60000)
        r=p.evaluate("""async()=>{__board.settle(0);await new Promise(f=>setTimeout(f,300));const c=document.querySelector('.stick canvas'),g=document.createElement('canvas');g.width=innerWidth;g.height=innerHeight;const x=g.getContext('2d',{willReadFrequently:true});__board.settle(0);x.drawImage(c,0,0,g.width,g.height);
          const hit=[];for(const s of ['.hello h1','.hello p','.hello .btn','.hello .btn.line','.facts div:nth-child(1)','.facts div:nth-child(2)','.facts div:nth-child(3)','.facts div:nth-child(4)']){const e=document.querySelector(s),q=document.createRange();q.selectNodeContents(e);const b=s.includes('btn')?e.getBoundingClientRect():q.getBoundingClientRect();if(b.bottom>innerHeight+2)hit.push(s+' off screen');const d=x.getImageData(Math.max(0,b.left),Math.max(0,b.top),Math.max(1,b.width),Math.max(1,b.height)).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>200)n++;if(n>40)hit.push(s+' on the board')}return hit}""")
        ok(f'opening at {w}x{h}: words clear of the board',not r,r or ''); c.close()
    # layout and accessibility
    for w,h in ((320,640),(390,844),(768,1024),(1024,768),(1440,900),(1920,1080)):
        over=[]; tiny=set()
        for f in PAGES:
            c,p=page(w,h,reduced_motion='reduce'); p.goto(U+f); p.wait_for_timeout(150)
            if p.evaluate('document.documentElement.scrollWidth')>w: over.append(f)
            if w==390: tiny|=set(p.evaluate("""[...document.querySelectorAll('button,input,nav a,.btn,.go')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<24).map(e=>e.outerHTML.slice(0,60))"""))
            c.close()
        ok(f'no sideways scrolling at {w}px',not over,over or '')
        if w==390: ok('touch targets at least 24px tall',not tiny,tiny or '')
    for w,h in ((1440,900),(390,844)) if AXE.exists() else ():
        tot={}
        for f in PAGES:
            c,p=page(w,h,reduced_motion='reduce'); p.goto(U+f); p.add_script_tag(path=str(AXE)); r=p.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']})")
            for v in r['violations']: tot.setdefault(v['id'],[]).append((f,v['nodes'][0]['html'][:110],len(v['nodes'])))
            c.close()
        ok(f'axe accessibility scan, all pages at {w}px',not tot,tot or '')
    b.close()
    # no WebGL at all
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--disable-gpu','--disable-3d-apis']); p=b.new_page(viewport={'width':1440,'height':900}); p.goto(U+'index.html'); p.wait_for_timeout(1500)
    ok('no WebGL: still picture shown',p.locator('.is3d').count()==0 and p.evaluate("getComputedStyle(document.querySelector('.poster')).display!='none'")); ok('no WebGL: name and facts on the first screen',p.evaluate("(()=>{const r=document.querySelector('.hello h1').getBoundingClientRect(),f=document.querySelector('.facts').getBoundingClientRect(),a=document.querySelector('.apart h2').getBoundingClientRect();return r.top>40&&r.bottom<innerHeight&&f.bottom<=innerHeight+2&&a.top>=innerHeight-2})()")); b.close()
print('\nfailed:',bad)
