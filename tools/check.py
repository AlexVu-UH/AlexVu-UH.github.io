"""Behavior checks for the site.
Usage: python3 -m http.server 8790 &  then  python3 tools/check.py http://localhost:8790/
Needs Playwright and Chrome. Set AXE=/path/to/axe.min.js to add the accessibility pass."""
import sys, os, re, glob, asyncio, contextlib
from playwright.async_api import async_playwright
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8790/').rstrip('/') + '/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AXE = os.environ.get('AXE'); fails = []; count = 0
SLUGS = ['circuit-breaker', 'power-supply-board', 'motor-protection-relay', 'op-amp-filter', 'basketball-game', 'traffic-light-controller']


def ok(name, cond, info=''):
    global count; count += 1
    print(('ok   ' if cond else 'FAIL ') + name + (f'  [{info}]' if info != '' and not cond else ''), flush=True)
    if not cond: fails.append(name)


def files():
    miss = []; used = set()
    for f in glob.glob(ROOT + '/*.html') + glob.glob(ROOT + '/projects/*.html'):
        t = open(f).read(); d = os.path.dirname(f)
        refs = re.findall(r'(?:src|href|poster|data-src)="([^"]+)"', t) + [u.split()[0] for s in re.findall(r'(?:srcset|imagesrcset)="([^"]+)"', t) for u in s.split(', ')]
        for r in refs:
            if re.match(r'(https?:|mailto:|#|data:)', r) or r == '/': continue
            q, _, h = r.partition('#'); p = os.path.normpath(ROOT + q if q.startswith('/') else os.path.join(d, q)); used.add(p)
            if not os.path.exists(p): miss.append((os.path.basename(f), r))
            elif h and p.endswith('.html') and f'id="{h}"' not in open(p).read(): miss.append((os.path.basename(f), r))
    ok('every link and file exists', not miss, miss[:4])
    un = [os.path.basename(p) for p in glob.glob(ROOT + '/assets/img/*') + glob.glob(ROOT + '/assets/video/*') if p not in used and 'share' not in p]
    ok('no unused pictures or videos', not un, un[:8])
    t = ' '.join(re.sub(r'<(script|style)[^>]*>.*?</\1>', '', open(f).read(), flags=re.S) for f in glob.glob(ROOT + '/index.html') + glob.glob(ROOT + '/projects/*.html')); words = re.sub(r'<[^>]+>', ' ', t)
    ok('no em dashes, no leftover words', not re.search('\u2014|lorem|TODO|undefined|None\\b|synchronous', words), re.findall('.{20}(?:\u2014|TODO|undefined|None\\b|synchronous).{20}', words)[:3])


async def main():
    files()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox', '--disable-gpu'])

        @contextlib.asynccontextmanager
        async def page(w=1440, h=900, path='', **k):
            c = await b.new_context(viewport=dict(width=w, height=h), **k); p = await c.new_page(); p.errs = []
            p.on('pageerror', lambda e: p.errs.append(str(e)[:200])); p.on('console', lambda m: p.errs.append(m.text[:200]) if m.type == 'error' else None)
            await p.goto(BASE + path, wait_until='load')
            try: yield p
            finally: await c.close()
        phone = dict(w=390, h=844, has_touch=True, is_mobile=True)
        opened = '.view[open] .stage[data-ready]'

        # ---- layout
        for w, h in ((1440, 900), (1920, 1080), (1100, 800), (820, 1180), (390, 844), (320, 640), (844, 390)):
            for path in ['', 'projects/power-supply-board.html', 'projects/motor-protection-relay.html']:
                async with page(w, h, path) as p:
                    await p.wait_for_timeout(250); over = await p.evaluate("""()=>{const W=document.documentElement.clientWidth,out=[];if(document.documentElement.scrollWidth>W)out.push('page '+document.documentElement.scrollWidth);for(const e of document.querySelectorAll('h1,h2,h3,p,a,button,dd,dt,li,td,th,summary')){const r=e.getBoundingClientRect();if(r.width&&r.right>W+1&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('.names,.skip'))out.push(e.tagName+' '+e.textContent.slice(0,30))}return out.slice(0,3)}""")
                    ok(f'nothing runs off the side, {w}x{h} /{path}', not over and not p.errs, over + p.errs)
        async with page() as p:
            m = await p.evaluate("[document.querySelector('.cards').getBoundingClientRect().bottom/innerHeight,document.documentElement.scrollHeight/innerHeight,document.querySelector('.cards').getBoundingClientRect().top/innerHeight]")
            ok('all six projects within two screens', m[0] < 2, m); ok('home page under four screens', m[1] < 4, m); ok('project pictures start on the first screen', m[2] < .85, m)

        # ---- cards
        async with page() as p:
            await p.evaluate("document.querySelector('.cards').scrollIntoView({behavior:'instant'})"); idx = "[...document.querySelectorAll('.pic')].map(p=>[...p.children].findIndex(x=>x.classList.contains('on')))"
            a = await p.evaluate(idx); await p.wait_for_timeout(9000); c = await p.evaluate(idx); ok('cards cycle by themselves', sum(x != y for x, y in zip(a[:3], c[:3])) >= 2, (a, c))
            ok('pictures in the cards load', await p.evaluate("[...document.querySelectorAll('.pic>img.on')].every(i=>i.complete&&i.naturalWidth>0)"))
            await p.click('[data-pause]'); a = await p.evaluate(idx); await p.wait_for_timeout(6500); ok('the pause button stops them', a == await p.evaluate(idx)); ok('the pause button changes its label', 'Play' in await p.inner_text('[data-pause]'))
            await p.hover('.card h3 a >> nth=0'); a = await p.evaluate(idx); await p.locator('.card').nth(0).locator('.flip[data-d="1"]').click(); c = await p.evaluate(idx); ok('the arrow changes one card and opens nothing', c[0] == (a[0] + 1) % 3 and c[1:] == a[1:] and not await p.query_selector('.view[open]'), (a, c))

        # ---- opening a project over the page
        async with page() as p:
            await p.evaluate("scrollTo({top:600,behavior:'instant'})"); await p.locator('.card').nth(1).locator('.txt p').first.click(force=True); await p.wait_for_selector(opened); await p.wait_for_timeout(600)
            ok('clicking a card opens it over the page', await p.evaluate("location.hash==='#power-supply-board'&&scrollY===600&&document.querySelector('.view h1').textContent.includes('power supply')"))
            ok('focus moves into the project', await p.evaluate("document.querySelector('.view').contains(document.activeElement)"))
            await p.mouse.move(700, 850); await p.mouse.wheel(0, 3000); await p.wait_for_timeout(300); ok('the page behind does not scroll', await p.evaluate("scrollY===600&&document.querySelector('.vbody').scrollTop>50"))
            await p.click('[data-go="1"]'); await p.wait_for_function("document.querySelector('.view h1')?.textContent.includes('Motor')"); ok('next shows the next project from the top', await p.evaluate("location.hash==='#motor-protection-relay'&&document.querySelector('.vbody').scrollTop===0"))
            await p.keyboard.press('Escape'); await p.wait_for_timeout(500); ok('Escape closes it in the same place', await p.evaluate("!document.querySelector('.view[open]')&&location.hash===''&&scrollY===600"), await p.evaluate("[location.hash,scrollY]"))
            ok('focus returns to the card', await p.evaluate("document.activeElement.dataset.open==='power-supply-board'"), await p.evaluate("document.activeElement.outerHTML.slice(0,90)"))
            await p.locator('.card h3 a').nth(0).focus(); await p.keyboard.press('Enter'); await p.wait_for_selector(opened); await p.wait_for_timeout(500); await p.go_back(); await p.wait_for_timeout(500); ok('the Back button closes it', await p.evaluate("!document.querySelector('.view[open]')&&!!document.querySelector('.cards')"))
            await p.go_forward(); await p.wait_for_selector(opened); ok('the Forward button opens it again', True); await p.wait_for_timeout(1100); await p.mouse.click(8, 450); await p.wait_for_timeout(400); ok('clicking outside closes it', not await p.query_selector('.view[open]')); ok('no script errors', not p.errs, p.errs)
        async with page(path='index.html#op-amp-filter') as p: await p.wait_for_selector(opened); ok('a shared link opens the project', 'Op-amp' in await p.inner_text('.view h1')); await p.click('[data-x]'); await p.wait_for_timeout(300); ok('and closes to the home page', await p.evaluate("location.hash===''&&!document.querySelector('.view[open]')"))
        async with page() as p:
            await p.route('**/projects/*.html', lambda r: r.abort() if r.request.resource_type == 'fetch' else r.continue_()); await p.locator('.card h3 a').nth(0).click(); await p.wait_for_url('**/projects/circuit-breaker.html'); ok('if loading fails, the link still goes to the page', True)

        # ---- stage
        for s in SLUGS:
            async with page(path=f'projects/{s}.html') as p:
                await p.wait_for_selector('.stage[data-ready]'); n = await p.locator('.thumbs button').count(); bad = []
                for i in range(n):
                    await p.locator('.thumbs button').nth(i).click(); await p.wait_for_timeout(260)
                    r = await p.evaluate("""()=>{const f=document.querySelectorAll('.fr.on');if(f.length!==1)return 'frames '+f.length;const im=f[0].querySelector('.shot img');if(im&&!(im.complete&&im.naturalWidth))return 'picture';const v=f[0].querySelector('video');if(v&&v.error)return 'video';const r=f[0].querySelector('.box').getBoundingClientRect();return r.width>500&&r.height>300?'':'size '+r.width+' '+r.height}""")
                    if r: bad.append((i, r))
                ok(f'{s}: all {n} pictures show', n >= 3 and not bad and not p.errs, bad + p.errs)
        async with page() as p:
            n = 0; await p.click('.trip summary'); await p.wait_for_timeout(700)
            for a in await p.locator('.trip a').all(): await a.click(); await p.wait_for_timeout(350); n += await p.evaluate("(i=>!!i&&i.complete&&i.naturalWidth>400&&!!i.alt)(document.querySelector('.zoom[open] img'))"); await p.keyboard.press('Escape'); await p.wait_for_timeout(80)
            ok('every convention photo opens larger, with a description for screen readers', n == await p.locator('.trip a').count() > 0, n)
        async with page() as p:
            out = []
            for i in (0, 1): await p.locator('[data-mail]').nth(i).click(); await p.wait_for_timeout(300); out.append(await p.evaluate("i=>{const m=document.querySelectorAll('.mail')[i];return m?[m.innerText.includes('avu77329@gmail.com'),m.querySelectorAll('a').length,m.getBoundingClientRect().height>10]:null}", i))
            ok('both email buttons show the address and three ways to write', out == [[True, 3, True]] * 2, out)
        async with page(path='projects/circuit-breaker.html') as p: await p.click('.fr.on .shot'); await p.wait_for_timeout(300); ok('a picture opens full screen', await p.evaluate("document.querySelector('.zoom[open] img').naturalWidth>1000")); await p.keyboard.press('Escape'); await p.wait_for_timeout(200); ok('and closes', not await p.query_selector('.zoom[open]'))

        # ---- the board
        async with page(path='projects/power-supply-board.html') as p:
            sig = "(()=>{const c=document.querySelector('.turn canvas'),d=c.getContext('2d').getImageData(0,0,1040,650).data;let h=0;for(let i=3;i<d.length;i+=997)h=(h*31+d[i-1]+d[i])>>>0;return h})()"
            await p.wait_for_function("performance.getEntriesByType('resource').filter(e=>/spin\\//.test(e.name)).length>=58", timeout=40000); await p.wait_for_timeout(800); a = await p.evaluate(sig); bx = await p.locator('.turn').bounding_box(); x, y = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
            await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 120, y, steps=6); await p.wait_for_timeout(200); await p.mouse.up(); await p.wait_for_timeout(700); c = await p.evaluate(sig); ok('dragging turns the board', a != c)
            await p.click('[data-t="1"]'); await p.wait_for_timeout(900); d = await p.evaluate(sig); ok('the turn buttons work', c != d); await p.focus('.turn'); await p.keyboard.press('ArrowRight'); await p.wait_for_timeout(800); g = await p.evaluate(sig); ok('the arrow keys work', g != d)
            await p.fill('.slide input', '100'); await p.wait_for_timeout(2200); ok('the slider takes it apart and names the layers', await p.evaluate("getComputedStyle(document.querySelector('.names')).opacity==='1'") and g != await p.evaluate(sig))
            await p.fill('.slide input', '0'); await p.wait_for_timeout(2200); ok('and puts it back together', a == await p.evaluate(sig))
        async with page() as p:
            await p.wait_for_timeout(1500); st = "(()=>{const t=document.querySelector('.board .turn'),c=t.querySelector('canvas'),b=[...document.querySelectorAll('.board .zoomer button')];return {near:t.classList.contains('near'),w:c.width,out:b[0].disabled,inn:b[1].disabled,hint:document.querySelector('.drag').textContent.trim()}})()"; pic = "document.querySelector('.board canvas').toDataURL('image/webp',.4)"
            y0 = await p.evaluate(st); await p.click('.board .zoomer button:nth-child(2)'); await p.wait_for_function("performance.getEntriesByType('resource').some(e=>/spin\\/z\\d/.test(e.name)&&e.responseStatus===200)", timeout=8000); await p.wait_for_timeout(900); y1 = await p.evaluate(st)
            ok('zooming in fetches the sharp picture and offers to move', y1['near'] and not y1['out'] and y1['hint'] == 'Drag to move, or tap a part.' and y0['out'] and not y0['near'], (y0, y1))
            bx = await p.locator('.board .turn').bounding_box(); x, y = bx['x'] + bx['width'] * .45, bx['y'] + bx['height'] * .5; a = await p.evaluate(pic); f0 = await p.evaluate("performance.getEntriesByType('resource').filter(e=>/spin\\/z/.test(e.name)).length")
            await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 90, y + 10, steps=6); await p.mouse.up(); await p.wait_for_timeout(500); moved = await p.evaluate(pic); f1 = await p.evaluate("performance.getEntriesByType('resource').filter(e=>/spin\\/z/.test(e.name)).length"); ok('dragging while zoomed moves the picture instead of turning it', a != moved and f0 == f1, (a != moved, f0, f1))
            await p.focus('.board .turn'); await p.keyboard.press('Escape'); await p.wait_for_timeout(900); y2 = await p.evaluate(st); ok('Escape zooms back out', not y2['near'] and y2['out'] and y2['hint'] == 'Drag to turn it, or tap a part.' and y2['w'] == 1040, y2)
            await p.mouse.dblclick(x, y); await p.wait_for_timeout(900); y3 = await p.evaluate(st); await p.mouse.dblclick(x, y); await p.wait_for_timeout(900); y4 = await p.evaluate(st); ok('double-click zooms in and out', y3['near'] and not y4['near'], (y3, y4))
        async with page() as p:
            await p.wait_for_timeout(1500); await p.focus('.board .turn'); names = set()
            for _ in range(20): await p.keyboard.press('ArrowDown'); await p.wait_for_timeout(60); names.add(await p.evaluate("[...document.querySelectorAll('.board .sr')].at(-1).textContent"))
            ok('all 20 parts can be reached and read out', len(names) == 20 and all(len(n) > 30 for n in names), len(names)); await p.keyboard.press('Escape')
            bx = await p.locator('.board .turn').bounding_box(); await p.mouse.click(bx['x'] + bx['width'] * .5, bx['y'] + bx['height'] * .45); await p.wait_for_timeout(500); t = await p.evaluate("(()=>{const r=document.querySelector('.tag i').getBoundingClientRect();return [document.querySelector('.tag b').textContent,Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)]})()")
            ok('tapping the coil names the coil, with the box around it', t[0].startswith('Coil') and abs(t[1] - bx['x'] - bx['width'] * .5) < 60 and abs(t[2] - bx['y'] - bx['height'] * .45) < 60, t)
        async with page(path='projects/power-supply-board.html', **phone) as p:
            await p.wait_for_timeout(1500); await p.locator('.turn').scroll_into_view_if_needed(); bx = await p.locator('.turn').bounding_box(); x, y = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2; cdp = await p.context.new_cdp_session(p)
            send = lambda t, d: cdp.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[dict(x=x - d, y=y, id=1), dict(x=x + d, y=y, id=2)] if d else []))
            await send('touchStart', 30)
            for d in (40, 55, 70, 90): await send('touchMove', d); await p.wait_for_timeout(40)
            await send('touchEnd', 0); await p.wait_for_timeout(700); near = await p.evaluate("[document.querySelector('.turn').classList.contains('near'),visualViewport.scale]"); ok('pinching zooms the board, not the whole page', near == [True, 1], near)
        async with page() as p:
            await p.wait_for_timeout(3000); n = await p.evaluate("performance.getEntriesByType('resource').filter(e=>/spin\\//.test(e.name)).length"); ok('the home page fetches only every fourth view of the board until it is touched', 1 <= n <= 10, n)

        # ---- motor relay
        async with page(path='projects/motor-protection-relay.html') as p:
            await p.locator('.thumbs button').nth(1).click()
            async def state(s, t): await p.wait_for_function(f"document.querySelector('.rig').dataset.s==='{s}'", timeout=t)
            say = lambda: p.inner_text('.say span')
            await p.click('[data-a=start]'); await state('run', 6000); ok('a normal start does not trip', 'ignored' in await say(), await say()); await p.click('[data-a=mild]'); await state('trip', 9000); ok('a small overload trips at 1.7 s', '1.7 seconds' in await say(), await say())
            await p.click('[data-a=start]'); await state('run', 6000); await p.click('[data-a=jam]'); await state('trip', 6000); ok('a jam trips at 0.5 s', '0.5 seconds' in await say(), await say()); ok('buttons follow the state', await p.evaluate("document.querySelector('[data-a=jam]').disabled&&!document.querySelector('[data-a=start]').disabled"))

        # ---- drawings you can drag
        drag = lambda p, v: p.evaluate(f"(()=>{{const r=document.querySelector('.live input');r.value={v};r.dispatchEvent(new Event('input'))}})()"); says = lambda p: p.inner_text('.live .say span')
        async with page(path='projects/circuit-breaker.html') as p:
            await p.locator('.thumbs button').nth(1).click(); await p.wait_for_timeout(300); await drag(p, 95); await p.wait_for_timeout(900); ok('breaker: under the setting it stays on', 'stays on' in await says(p), await says(p))
            await drag(p, 150); await p.wait_for_function("document.querySelector('.live').dataset.s==='trip'", timeout=8000); ok('breaker: a small overload trips after 0.42 s', '0.42 s' in await says(p), await says(p)); await p.click('.ctl button'); await drag(p, 300); await p.wait_for_function("document.querySelector('.live').dataset.s==='trip'", timeout=3000); ok('breaker: a big one trips right away', 'right away' in await says(p), await says(p)); ok('breaker: no script errors', not p.errs, p.errs)
        async with page(path='projects/op-amp-filter.html') as p:
            await p.locator('.thumbs button').nth(1).click(); await drag(p, 0); a = await says(p); await drag(p, 300); c = await says(p); ok('op-amp: 0.3 times at 500 Hz, 6.7 times at 500 kHz', '0.3 times' in a and '6.7 times' in c and not p.errs, (a, c))
        async with page(path='projects/traffic-light-controller.html') as p:
            await p.locator('.thumbs button').nth(1).click(); await p.wait_for_timeout(2600); a = await p.input_value('.live input'); ok('lights: it runs by itself', int(a) >= 3, a); await drag(p, 10); ok('lights: dragging picks a step and pauses', 'Road A is yellow, road B is red' in await says(p) and await p.inner_text('.ctl button') == 'Play' and not p.errs, await says(p))

        # ---- reduced motion, no script, phones
        async with page(reduced_motion='reduce') as p:
            idx = "[...document.querySelectorAll('.pic')].map(p=>[...p.children].findIndex(x=>x.classList.contains('on')))"; await p.evaluate("document.querySelector('.cards').scrollIntoView({behavior:'instant'})"); await p.wait_for_timeout(1500); a = await p.evaluate(idx); await p.wait_for_timeout(9000); ok('with reduced motion the pictures still change, videos stay paused', a != await p.evaluate(idx) and await p.evaluate("[...document.querySelectorAll('.pic video')].every(v=>v.paused)") and await p.locator('[data-pause]').is_visible())
        async with page(java_script_enabled=False) as p: await p.click('.card h3 a >> nth=0'); await p.wait_for_load_state(); ok('without JavaScript a card goes to its page and shows every picture', 'circuit-breaker.html' in p.url and await p.locator('.fr .box >> visible=true').count() == 7)
        async with page(**phone) as p:
            await p.locator('.card').nth(0).scroll_into_view_if_needed(); await p.locator('.card h3 a').nth(1).tap(); await p.wait_for_selector(opened); await p.wait_for_timeout(500); r = await p.evaluate("(()=>{const v=document.querySelector('.view').getBoundingClientRect(),b=document.querySelector('.view .vbody');return [v.width,v.height,b.scrollWidth-b.clientWidth]})()"); ok('on a phone the project fills the screen', r[0] == 390 and r[1] == 844 and r[2] <= 0, r)
            small = await p.evaluate("[...document.querySelectorAll('.view button,.view a,.view input')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.width<24||r.height<24)}).map(e=>e.outerHTML.slice(0,60))"); ok('touch targets are big enough', not small, small[:3])

        # ---- accessibility
        if AXE:
            src = open(AXE).read()
            for path, w, act in [('', 1440, None), ('', 390, None), ('', 1440, 'open')] + [(f'projects/{s}.html', 1440, None) for s in SLUGS] + [('projects/power-supply-board.html', 390, None)]:
                async with page(w, 900, path, reduced_motion='reduce') as p:
                    if act: await p.locator('.card h3 a').nth(2).click(); await p.wait_for_selector(opened)
                    await p.wait_for_timeout(500); await p.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); await p.evaluate(src); v = await p.evaluate("axe.run(document,{resultTypes:['violations']}).then(r=>r.violations.map(v=>v.id+': '+v.nodes[0].target+' ('+v.nodes.length+')'))"); ok(f'accessibility /{path} {w}{" opened" if act else ""}', not v, v)
        await b.close()
    print(f'\n{count - len(fails)} of {count} passed' + (': ' + ', '.join(fails) if fails else '')); sys.exit(bool(fails))
asyncio.run(main())
