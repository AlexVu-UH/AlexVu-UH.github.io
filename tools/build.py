"""Writes the seven pages of the site. Output is plain HTML that can also be edited by hand."""
import re, json, math, os, sys
from html import escape as e
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = json.load(open(ROOT + '/assets/js/board.json'))
URL = 'https://alexvu-uh.github.io/'
MAIL, LI, GH = 'avu77329@gmail.com', 'https://www.linkedin.com/in/alex-vu-ab5340327/', 'https://github.com/AlexVu-UH'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'
BACK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4M11 5l-7 7 7 7"/></svg>'
PLAY = '<button type="button" class="play" hidden><svg class="a" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2h4v12H3zM9 2h4v12H9z"/></svg><svg class="b" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 1.5v13l10-6.5z"/></svg></button>'


# ---------------------------------------------------------------- pictures
def glue(t):
    """Keep a number and its unit on one line, in visible text only."""
    return ''.join(s if n % 2 else re.sub(r'(?<=\d) (?=(?:V|A|W|mA|mm|Hz|kHz|MHz|Ω|s)\b)', '\u00a0', s) for n, s in enumerate(re.split(r'(<[^>]+>)', t)))


def widths(name):
    d = ROOT + '/assets/img/'
    return sorted(int(f[len(name) + 1:-5]) for f in os.listdir(d) if f.startswith(name + '-') and f[len(name) + 1:-5].isdigit())


def img(name, alt, sizes, up='', eager=False, attrs=''):
    ws = widths(name); w, h = Image.open(f'{ROOT}/assets/img/{name}-{ws[-1]}.webp').size
    ss = ', '.join(f'{up}assets/img/{name}-{x}.webp {x}w' for x in ws)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{up}assets/img/{name}-{ws[-1]}.webp" srcset="{ss}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {load} decoding="async"{attrs}>'


def ratio(name):
    w, h = Image.open(f'{ROOT}/assets/img/{name}-{widths(name)[-1]}.webp').size
    return w / h


# ---------------------------------------------------------------- copper map, straight from the Gerber data
def path(polys):
    return ''.join('M' + 'L'.join(f'{r[i] / 100:g} {-r[i + 1] / 100:g}' for i in range(0, len(r), 2)) + 'Z' for p in polys for r in p)


def netmap():
    cls = {'VIN': 'vin', '/SW': 'sw', 'VOUT': 'vout', 'GND': 'gnd'}
    order = sorted(BOARD['top'], key=lambda n: n != 'GND')
    g = ''.join(f'<path class="n {cls.get(n, "sig")}" fill-rule="evenodd" d="{path(BOARD["top"][n])}"/>' for n in order)
    pads = f'<path class="pad" fill-rule="evenodd" d="{path(BOARD["pads"])}"/>'
    holes = ''.join(f'<circle class="hole" cx="{x / 100:g}" cy="{-y / 100:g}" r="{d / 200:g}"/>' for x, y, d in BOARD['holes'])
    parts = ('<rect class="part" x="-3.45" y="-8.2" width="12.5" height="12.5" rx="1"/><rect class="part" x="-14.15" y="-2.2" width="3.9" height="4.9"/>'
             '<rect class="part" x="-28.9" y="-9.9" width="10.05" height="10.4"/><rect class="part" x="18.45" y="-11" width="10.05" height="10.4"/>')
    lab = lambda x, y, t, a='middle', f='': f'<text x="{x}" y="{y}" text-anchor="{a}"{f}>{t}</text>'
    w = ' style="fill:#fff"'
    text = lab(2.8, 5.9, 'Coil') + lab(-12.2, .65, 'Chip') + lab(-16.6, -8.2, '12 V', f=w + ' class="v"') + lab(14.2, -4.85, '5 V', f=w + ' class="v"')
    return (f'<div class="netmap"><svg viewBox="-29.3 -11.95 58.6 23.9" role="img" aria-label="Map of the copper on top of the board. 12 volts enters at the left terminal, passes through the chip and the coil in the middle, and leaves as 5 volts at the right terminal. Ground fills most of the rest.">'
            f'{g}{pads}{holes}{parts}{text}</svg></div>')


NETS = [('vin', 'var(--copper)', '12 V in', 'The 12 volts comes in at the left terminal, passes the input capacitors and feeds the chip.'),
        ('sw', '#e39a3c', 'Switching', 'The chip switches this small patch on and off about 570,000 times a second. It is kept short because it is the noisiest copper on the board.'),
        ('vout', 'var(--blue)', '5 V out', 'The coil and the output capacitors smooth the pulses into a steady 5 volts at the right terminal.'),
        ('gnd', '#aab4c6', 'Ground', 'Almost everything else is ground. It fills most of the top and nearly all of the bottom, and 46 small holes tie the two sides together.')]


def picker():
    b = ''.join(f'<button type="button" data-net="{k}" data-say="{e(s)}" aria-pressed="false" style="--c:{c}">{t}</button>' for k, c, t, s in NETS)
    return f'<div class="pick"><div class="row" role="group" aria-label="Highlight part of the copper">{b}</div><p aria-live="polite">This is the copper on top of the board. Pick a color to follow the power through it.</p></div>'


# ---------------------------------------------------------------- overload demo
def demo(mode):
    br = mode == 'breaker'
    X0, X1, Y0, Y1, TM = 46, 606, 262, 18, 2.1 if br else 4.2
    mx = 500 if br else 4; s = 100 if br else 1; sx = lambda v: X0 + (X1 - X0) * v / mx
    pts = []; v = s * 1.01
    while v <= (s * 2.59 if br else mx) + .001:
        t = .25 / (v / s - 1) if br else .014 / ((v / s) ** .02 - 1)   # same curves as site.js
        if t < TM * 1.15: pts.append(f'{sx(v):.1f},{Y0 - (Y0 - Y1) * t / TM:.1f}')
        v += mx / 260
    ticks = ([(0, '0'), (100, '100'), (200, '200'), (300, '300'), (400, '400'), (500, '500 mA')] if br else [(1, 'normal limit'), (2, '2 times'), (3, '3 times'), (4, '4 times')])
    tx = ''.join(f'<text x="{sx(a):.0f}" y="284" text-anchor="{"end" if a == mx else "middle"}">{b}</text>' for a, b in ticks)
    ty = ''.join(f'<line x1="{X0}" x2="{X1}" y1="{Y0 - (Y0 - Y1) * t / TM:.0f}" y2="{Y0 - (Y0 - Y1) * t / TM:.0f}" stroke="#eceff4"/><text x="{X0 - 10}" y="{Y0 - (Y0 - Y1) * t / TM + 4:.0f}" text-anchor="end">{t} s</text>' for t in ((.5, 1, 1.5, 2) if br else (1, 2, 3, 4)))
    inst = (f'<rect class="instant" x="{sx(260):.0f}" y="{Y1}" width="{X1 - sx(260):.0f}" height="{Y0 - Y1}" fill="#cf2f22" opacity=".08"/><text class="strong instant-t" x="{sx(260) + 12:.0f}" y="42">Shuts off at once</text>' if br else '')
    clip = f'<clipPath id="c-{mode}"><rect x="{X0}" y="{Y1}" width="{X1 - X0}" height="{Y0 - Y1 + 2}"/></clipPath>'
    chart = (f'<svg viewBox="0 0 620 292" role="img" aria-label="Chart: the higher the current, the sooner it shuts off">{clip}{ty}{inst}'
             f'<line class="limit" x1="{sx(s):.0f}" x2="{sx(s):.0f}" y1="{Y1}" y2="{Y0}" stroke="#94a0b4" stroke-dasharray="4 5"/>'
             + (f'<text class="limit-t" x="{sx(s):.0f}" y="12" text-anchor="middle">setting</text>' if br else '<text class="limit-t" x="0" y="-40"></text>') +
             f'<path class="curve" clip-path="url(#c-{mode})" d="M{"L".join(pts)}" fill="none" stroke="#1747d1" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
             + ('' if br else f'<text class="strong halo" y="122"><tspan x="{sx(1.62):.0f}">Shuts off when the</tspan><tspan x="{sx(1.62):.0f}" dy="1.35em">line reaches the curve</tspan></text>') +
             f'<line x1="{X0}" x2="{X1}" y1="{Y0}" y2="{Y0}" stroke="#0b1526" stroke-width="1.5"/><line class="rise" x1="{sx(.7 * s):.0f}" x2="{sx(.7 * s):.0f}" y1="{Y0}" y2="{Y0}" stroke-width="4" stroke-linecap="round"/><circle class="dot" cx="{sx(.7 * s):.0f}" cy="{Y0}" r="8" fill="#189a52"/>{tx}</svg>')
    if br:
        ctl = ('<label><span>Setting</span><input type="range" name="setting" min="50" max="150" step="5" value="100"><output data-out="setting" aria-live="off">100 mA</output></label>'
               '<label><span>Current</span><input type="range" name="load" min="0" max="500" step="5" value="70"><output data-out="load" aria-live="off">70 mA</output></label>')
        tries = [('ok', 'Normal load'), ('mild', 'Small overload'), ('big', 'Big overload')]
        fine = 'Calculated from our schematic, not measured. The instant trip comes at about 2.6 times the setting.'
    else:
        ctl = '<label><span>Motor current</span><input type="range" name="load" min="0" max="4" step="0.1" value="0.8"><output data-out="load" aria-live="off">0.8 times normal</output></label>'
        tries = [('surge', 'Start the motor'), ('mild', 'Overload it a little'), ('big', 'Jam it')]
        fine = 'A calculation from the IEC standard inverse curve, not measured data. The start surge is an example.'
    bt = ''.join(f'<button type="button" data-try="{k}">{t}</button>' for k, t in tries)
    return (f'<div class="demo" data-mode="{mode}" data-s="ok"><p class="say"><i class="led" aria-hidden="true"></i><span>Running normally</span></p><p class="sr" role="status"></p>'
            f'{chart}{ctl}<div class="tries">{bt}</div></div><p class="fine">{fine}</p>')


# ---------------------------------------------------------------- page shell
def head(title, desc, up, slug='', kind='website', extra='', share='share.jpg'):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{URL}{slug}">
<link rel="icon" href="{up}favicon.ico" sizes="32x32">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{URL}{slug}">
<meta property="og:site_name" content="Alex Vu">
<meta property="og:image" content="{URL}assets/img/{share}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{up}assets/fonts/mona-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/css/site.css">
{extra}<script type="speculationrules">{{"prefetch":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
</head>
'''


def header(up, home):
    h = '' if home else up + 'index.html'
    me = '#top' if home else up + 'index.html'
    return (f'<body>\n<a class="skip" href="#main">Skip to content</a>\n<header class="top"><div class="wrap"><a class="me" href="{me}">Alex Vu</a>'
            f'<nav aria-label="Main"><a href="{h}#projects">Projects</a><a href="{h}#experience">Experience</a><a href="{h}#skills">Skills</a><a href="{h}#contact">Contact</a></nav></div></header>\n')


def contact(up, js=''):
    return f'''<section class="contact" id="contact" aria-labelledby="contact-h"><div class="wrap">
<h2 id="contact-h">Hiring interns or co-ops?</h2>
<p>I would like to hear from you. Email is the fastest way to reach me.</p>
<a class="mail" href="mailto:{MAIL}">{MAIL}</a>
<div class="acts"><button type="button" class="btn" data-copy="{MAIL}">Copy address</button><a href="{LI}" rel="noopener">LinkedIn</a><a href="{GH}" rel="noopener">GitHub</a></div>
<div class="foot"><span>© 2026 Alex Vu</span><a href="#top">Back to top</a></div>
</div></section>
<script src="{up}assets/js/site.js" defer></script>
{js}</body>
</html>
'''


def keys(rows):
    return '<dl class="keys">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'


# ---------------------------------------------------------------- home
P = {k: f'projects/{k}.html' for k in ('circuit-breaker', 'power-supply-board', 'motor-protection-relay', 'op-amp-filter', 'basketball-game', 'traffic-light-controller')}
TAGS = [('parts', '28.4,5.8,3', '-29,9.9,0', 'The parts', '20 in all'), ('mask', '29.6,12.25,1', '-29.6,-12.25,1', 'Solder mask', 'Protects the copper'), ('copper', '29.6,12.25,1', '-29.6,-12.25,1', 'Top copper', 'Carries the power'),
        ('core', '29.6,12.25,0', '-29.6,-12.25,-.8', 'Fiberglass core', 'Holds it together'), ('bottom', '29.6,12.25,-1', '-29.6,-12.25,-1', 'Bottom copper', 'Ground')]


def home():
    tags = ''.join(f'<li data-at="{n},{a}" data-slim="{n},{m}"><b>{t}</b><span>{s}</span></li>' for n, a, m, t, s in TAGS)
    lines = '<line></line>' * len(TAGS)
    person = json.dumps({"@context": "https://schema.org", "@type": "Person", "name": "Alex Vu", "url": URL, "email": MAIL, "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Houston"}, "knowsAbout": ["Power systems", "Circuit protection", "Power electronics", "Digital logic"], "sameAs": [LI, GH]})
    out = head('Alex Vu, electrical engineering student, University of Houston',
               'Electrical engineering student at the University of Houston, open to internships and co-ops. Power systems, circuit design, simulation and bench testing.', '',
               extra=f'<link rel="preload" as="image" href="assets/img/hero-wide.webp" media="(min-aspect-ratio:1/1)">\n<link rel="preload" as="image" href="assets/img/hero-tall.webp" media="(max-aspect-ratio:1/1)">\n<script type="application/ld+json">{person}</script>\n')
    out += header('', True)
    out += f'''<main id="main">
<section class="scene flat" id="top" aria-label="Introduction"><script>if(!matchMedia("(prefers-reduced-motion:reduce)").matches&&!(navigator.connection&&navigator.connection.saveData))document.currentScript.parentNode.classList.remove("flat")</script>
<div class="stick">
<picture class="poster"><source media="(max-aspect-ratio:1/1)" srcset="assets/img/hero-tall.webp" width="1170" height="2532"><img src="assets/img/hero-wide.webp" width="2000" height="1125" alt="A 3D model of the 12 volt to 5 volt power supply board: a blue circuit board with two screw terminals, a large square coil, a small chip and rows of tiny parts" fetchpriority="high"></picture>
<canvas aria-hidden="true"></canvas>
<div class="tags" aria-hidden="true"><svg>{lines}</svg><ul>{tags}</ul></div>
</div>
<div class="over">
<div class="intro wrap">
<div class="hello"><h1>Alex Vu</h1><div><p>Electrical engineering student at the University of Houston, focused on power systems. I design circuits, simulate them and test them on the bench.</p>
<div class="acts"><a class="btn" href="#projects">See my work</a><a class="btn line" href="mailto:{MAIL}">Email me</a><a href="{LI}" rel="noopener">LinkedIn</a><a href="{GH}" rel="noopener">GitHub</a></div></div></div>
<dl class="facts"><div><dt>GPA to Spring 2026</dt><dd>3.75</dd></div><div><dt>Dean’s List</dt><dd>Fall 2024–Spring 2026</dd></div><div><dt>Graduating</dt><dd>May 2028</dd></div><div><dt>Open to</dt><dd>Internships and co-ops</dd></div></dl>
</div>
<div class="apart wrap"><div><h2>My power board, taken apart</h2><p>A 3D model of my 12 V to 5 V power supply. The copper, holes and labels come from the board’s own manufacturing files. The parts are simplified.</p><a class="go" href="{P["power-supply-board"]}">See the project {ARROW}</a>
<img class="still" src="assets/img/hero-apart.webp" width="1600" height="1216" alt="The same board separated into layers: parts, solder mask, top copper, fiberglass core, bottom copper and bottom solder mask" loading="lazy" decoding="async"></div></div>
<div class="tail"></div>
</div>
</section>

<section class="sec wrap" id="projects" aria-labelledby="projects-h">
<h2 id="projects-h">Projects</h2>

<article class="proj two">
<figure class="shot"><a href="{P["circuit-breaker"]}" tabindex="-1" aria-hidden="true">{img("breaker-main", "", "(min-width:960px) 55vw, calc(100vw - 2.5rem)")}</a></figure>
<div class="txt"><h3><a href="{P["circuit-breaker"]}">Electronic circuit breaker</a></h3>
<p>A breaker with no moving parts. It lets a small overload run for a moment, and cuts a big one off right away.</p>
{keys([("My part", "Circuit schematic and test readings"), ("Team", "5 people, Fall 2026"), ("Trips at", "50 to 150 mA, adjustable")])}
<a class="go" href="{P["circuit-breaker"]}">See how it decides {ARROW}</a></div>
</article>

<article class="proj">
<div class="two"><div class="txt"><h3><a href="{P["power-supply-board"]}">12 V to 5 V power supply board</a></h3></div>
<div class="txt"><p style="margin-top:0">Designed to turn 12 volts into a steady 5 volts, like the charger you plug into a car. I worked out a first version by hand, checked it in simulation and drew the schematic in KiCad.</p><a class="go" href="{P["power-supply-board"]}">Turn the board around {ARROW}</a></div></div>
{netmap()}
{picker()}
</article>

<article class="proj two flip">
<div class="txt"><h3><a href="{P["motor-protection-relay"]}">Motor protection relay</a></h3>
<p>A small controller that shuts a motor off when it is overloaded. It has to ignore the surge when a motor starts, but catch a motor that is stuck. Try it.</p>
{keys([("My part", "Direction and bench testing"), ("Runs on", "Texas Instruments LaunchPad"), ("Firmware", "ARM assembly, written with AI")])}
<a class="go" href="{P["motor-protection-relay"]}">Read about the relay {ARROW}</a></div>
<div>{demo("relay")}</div>
</article>

<div class="more">
<article class="item"><div class="pic">{img("opamp-card", "The op-amp filter on a breadboard, wired to a bench power supply", "(min-width:760px) 29vw, calc(100vw - 2.5rem)")}</div><h3><a href="{P["op-amp-filter"]}">Op-amp filter</a></h3><p>A high-pass filter: it boosts high frequencies and holds back low ones. Tested from 500 Hz to 500 kHz.</p></article>
<article class="item"><div class="pic">{img("game-card", "The basketball game: a snack box with a small hoop and backboard inside", "(min-width:760px) 29vw, calc(100vw - 2.5rem)")}</div><h3><a href="{P["basketball-game"]}">Basketball arcade game</a></h3><p>A tabletop game my team built. A sensor counts baskets while a moving defender gets in the way.</p></article>
<article class="item"><div class="pic"><video data-clip src="assets/video/traffic-light.mp4" data-poster="assets/img/lights-poster.webp" width="720" height="1014" muted loop playsinline preload="none" aria-label="The traffic light breadboard stepping through its cycle"></video><noscript><img src="assets/img/lights-poster.webp" alt="" style="position:absolute;inset:0"></noscript>{PLAY}</div><h3><a href="{P["traffic-light-controller"]}">Traffic light controller</a></h3><p>Runs two sets of lights with basic logic chips and no microcontroller.</p></article>
</div>
</section>

<section class="sec wrap" id="experience" aria-labelledby="exp-h">
<h2 id="exp-h">Experience</h2>
<ul class="rows">
<li><div><h3>Optometric Technician</h3><p class="at">Refined Sight, Missouri City, TX<br>Dec 2024 to present</p></div><p>I run pre-exam eye tests for 8 or more patients a day, use and calibrate the diagnostic equipment, and flag anything unusual in the patient’s record before the doctor sees it.</p></li>
<li><div><h3>Peer Tutor</h3><p class="at">University of Houston classmates<br>Since freshman year</p></div><p>I tutor 3 to 5 students every year in calculus, physics, differential equations, circuits, digital logic, EM waves, and signals and systems. For the digital logic labs I gave students a wiring guide that, by my estimate, let them finish about 30 to 50% faster, and built instructional sites on logic gates and chip pin diagrams.</p></li>
<li><div><h3>Co-Founder and Technician</h3><p class="at">Sienna Pro Detail, Houston, TX<br>Sep 2020 to Mar 2022</p></div><p>I co-founded and ran a small business, with scheduling and inventory systems that supported 3 or more vehicles a week, and handled customers and daily operations.</p></li>
</ul>
<h3 class="sub">Involvement</h3>
<ul class="rows">
<li><div class="org"><img src="assets/img/logo-shpe-uh.webp" width="150" height="150" alt="" loading="lazy"><h3>SHPE at the University of Houston</h3></div><p>Member of the Society of Hispanic Professional Engineers. I attended the 2026 SHPE National Convention in Indianapolis, and I help set up chapter events.</p></li>
<li><div class="org"><img src="assets/img/logo-aiche-uh.webp" width="150" height="150" alt="" loading="lazy"><h3>AIChE at the University of Houston</h3></div><p>Member of the American Institute of Chemical Engineers student chapter.</p></li>
</ul>
</section>

<section class="sec wrap" id="skills" aria-labelledby="skills-h">
<h2 id="skills-h">Skills, and where I used them</h2>
<table class="skills"><thead><tr><th scope="col">Skill</th><th scope="col">Project</th></tr></thead><tbody>
<tr><th scope="row">Board design in KiCad, simulation in LTspice</th><td><a href="{P["power-supply-board"]}">Power supply board</a></td></tr>
<tr><th scope="row">Overcurrent protection</th><td><a href="{P["circuit-breaker"]}">Circuit breaker</a> <a href="{P["motor-protection-relay"]}">Motor relay</a></td></tr>
<tr><th scope="row">Microcontroller wiring and testing</th><td><a href="{P["motor-protection-relay"]}">Motor relay</a> <a href="{P["basketball-game"]}">Basketball game</a></td></tr>
<tr><th scope="row">Op-amp circuits</th><td><a href="{P["circuit-breaker"]}">Circuit breaker</a> <a href="{P["op-amp-filter"]}">Op-amp filter</a></td></tr>
<tr><th scope="row">Bench testing with an oscilloscope and multimeter</th><td><a href="{P["op-amp-filter"]}">Op-amp filter</a> <a href="{P["circuit-breaker"]}">Circuit breaker</a></td></tr>
<tr><th scope="row">Digital logic</th><td><a href="{P["traffic-light-controller"]}">Traffic light controller</a></td></tr>
</tbody></table>
<p class="also">I also use C, MATLAB, Excel and a little Python, and I solder.</p>
</section>
</main>
'''
    out += contact('', '<script type="module" src="assets/js/scene.js"></script>\n')
    open(ROOT + '/index.html', 'w').write(glue(out))


# ---------------------------------------------------------------- project pages
def pics(items):
    """A row of pictures that share one height. items: (name, alt, caption, clean) or ('video', file, poster, w, h, label, caption, sound)"""
    out = []; tot = sum((i[3] / i[4]) if i[0] == 'video' else ratio(i[0]) for i in items)
    for i in items:
        if i[0] == 'video':
            _, f, po, w, h, lab, cap, snd = i
            v = (f'<video src="../assets/video/{f}" poster="../assets/img/{po}" width="{w}" height="{h}" controls playsinline preload="none" aria-label="{e(lab)}"></video>' if snd else
                 f'<video data-clip src="../assets/video/{f}" poster="../assets/img/{po}" width="{w}" height="{h}" muted loop playsinline preload="none" aria-label="{e(lab)}"></video>{PLAY}')
            out.append(f'<figure style="--f:{w / h:.3f}"><div class="vid">{v}</div><figcaption>{e(cap)}</figcaption></figure>')
        else:
            n, alt, cap, clean = i; r = ratio(n)
            im = img(n, alt, f'(min-width:760px) {"30rem" if n == "opamp-bench" else "55vw" if len(items) == 1 else str(round(92 * r / tot)) + "vw"}, calc(100vw - 2.5rem)', '../')
            out.append(f'<figure style="--f:{r:.3f}"><a href="../assets/img/{n}-{widths(n)[-1]}.webp" data-zoom="{e(cap)}"{" class=clean" if clean else ""}>{im}</a><figcaption>{e(cap)}</figcaption></figure>')
    return f'<div class="gal" style="--w:{tot * 43:.1f}rem">' + ''.join(out) + '</div>'


def sec(title, *ps, items=None, raw=''):
    body = ''.join(f'<p>{e(p)}</p>' for p in ps) + ('<ul class="did">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>' if items else '') + raw
    return f'<section><h2>{e(title)}</h2><div>{body}</div></section>'


# (frequency in Hz, multimeter reading in V rms) from the lab, with the input set to 0.300 V peak to peak
READINGS = [(500, .068), (1000, .136), (2000, .268), (5000, .619), (10610, 1.036), (20000, 1.297), (50000, 1.248), (100000, .715), (200000, .353), (500000, .107)]


def opamp_chart():
    """Calculated gain (line) and the ten readings (dots), both scales logarithmic, so a constant factor shows as a constant gap."""
    X0, X1, Y0, Y1 = 70, 985, 430, 24; f0, f1, g0, g1 = 300, 1e6, .15, 20
    x = lambda f: X0 + (X1 - X0) * math.log(f / f0) / math.log(f1 / f0); y = lambda g: Y0 - (Y0 - Y1) * math.log(g / g0) / math.log(g1 / g0)
    ideal = lambda f: 10 / 1.5 / math.sqrt(1 + (10610 / f) ** 2)
    pts = 'L'.join(f'{x(f):.1f},{y(ideal(f)):.1f}' for f in [f0 * (f1 / f0) ** (i / 120) for i in range(121)])
    t = lambda a, b, s, an='start', k='#5d6980', w=400: f'<text x="{a:.0f}" y="{b:.0f}" fill="{k}" font-weight="{w}" text-anchor="{an}">{s}</text>'
    grid = ''.join(f'<line x1="{X0}" x2="{X1}" y1="{y(g):.0f}" y2="{y(g):.0f}" stroke="#eceff4"/>{t(X0 - 12, y(g) + 6, f"{g:g}×", "end")}' for g in (.2, .5, 1, 2, 5, 10))
    fx = ''.join(t(x(f), Y0 + 30, s, a) for f, s, a in ((1e3, '1 kHz', 'middle'), (1e4, '10 kHz', 'middle'), (1e5, '100 kHz', 'middle'), (1e6, '1 MHz', 'end')))
    gain = [(f, v * 2 * math.sqrt(2) / .3) for f, v in READINGS]
    dots = ''.join(f'<circle cx="{x(f):.1f}" cy="{y(g):.1f}" r="7.5" fill="#b0501e" stroke="#fff" stroke-width="2"/>' for f, g in gain)
    return (f'<div class="fig"><svg viewBox="0 0 1000 470" role="img" aria-label="Chart of output strength against frequency. The calculated line rises until the 10.6 kilohertz corner, then levels off at about 6.7 times. The ten readings follow the same shape about twice as high up to 20 kilohertz, then fall, and end below the line at 200 and 500 kilohertz.">{grid}'
            f'<path d="M{pts}" fill="none" stroke="#1747d1" stroke-width="4" stroke-linejoin="round"/>{dots}'
            f'{t(x(3300), y(1.02), "Calculated", k="#1747d1", w=600)}{t(x(1500), y(4.6), "My readings", "end", "#a0481a", 600)}'
            f'<line x1="{x(10610):.0f}" x2="{x(10610):.0f}" y1="{y(ideal(10610)):.0f}" y2="{Y0}" stroke="#94a0b4" stroke-dasharray="3 5"/>{t(x(10610) + 12, Y0 - 16, "10.6 kHz corner")}'
            f'<line x1="{X0}" x2="{X1}" y1="{Y0}" y2="{Y0}" stroke="#0b1526" stroke-width="1.5"/>{fx}</svg></div>')


CHAIN = keys([('2 Ω resistor', 'Turns the load current into a small voltage'), ('LM324', 'Op-amps that amplify that voltage and time the overload'), ('LM339', 'Comparators that decide when to trip'), ('Transistor', 'Opens to cut the power')])

PAGES = [
 dict(slug='circuit-breaker', title='Electronic circuit breaker', desc='A 12 volt circuit breaker with no moving parts, built by a team of five. Alex Vu drew the schematic and took the test readings.',
  lead='A breaker with no moving parts. It watches the current going to a load and switches it off when the current gets too high: slowly for a small overload, right away for a big one.',
  keys=[('My part', 'Circuit schematic and test readings'), ('Team', '5 people, Fall 2026'), ('Supply', '12 V DC'), ('Chips', 'LM324 and LM339'), ('Trips at', '50 to 150 mA, adjustable')],
  top=lambda: pics([('breaker-main', 'The main breadboard, with chips, resistors and many colored jumper wires', 'The main circuit.', 0),
                    ('breaker-lights', 'The indicator breadboard with one green LED and one red LED', 'The indicator board. Its green and red LEDs show whether the breaker has tripped.', 0)]),
  body=lambda: sec('How it decides', 'A household breaker uses a strip that bends as it heats for small overloads, and a magnet for big ones. This one does both jobs with electronics, so nothing moves.', raw=CHAIN) + f'<section class="full"><h2>Try it</h2><div>{demo("breaker")}</div></section>'
   + sec('What I did', items=['Drew the circuit schematic. My teammates built the breadboards.', 'Took the test readings with a multimeter and checked them against our 10 written specifications.', 'Resized the load resistors to 100 Ω, 5 W after the first ones overheated.'])
   + sec('How it went', 'The readings agreed with our calculated and simulated numbers.', 'Without a timer I could not measure trip times well, so I leave them out.')),
 dict(slug='power-supply-board', title='12 V to 5 V power supply board', desc='A switching power supply board designed to turn 12 volts into 5 volts, with a 3D model you can turn and take apart. A KiCad and LTspice project by Alex Vu.',
  lead='A small board designed to turn 12 volts into a steady 5 volts, like the charger you plug into a car. I worked out a first version by hand, checked it in simulation and drew the schematic in KiCad.',
  keys=[('When', 'May to December 2026'), ('Designed for', '12 V in, 5 V out at 2 A'), ('Switches at', 'About 570 kHz'), ('Board', '59.2 by 24.5 mm, two copper layers, 20 parts'), ('Tools', 'KiCad and LTspice')],
  top=lambda: ('<figure class="big"><div class="viewer"><picture class="poster"><img src="../assets/img/viewer.webp" width="1820" height="930" alt="The power supply board in 3D, seen from above at an angle" fetchpriority="high"></picture><canvas tabindex="0" role="img" aria-label="3D model of the power supply board. Drag, or use the arrow keys, to turn it."></canvas></div>'
               '<div class="slide"><span id="sl-a">Whole</span><input type="range" min="0" max="100" value="0" aria-label="Take the board apart"><span>Apart</span></div>'
               '<figcaption><span class="how">Drag to turn it. </span>Copper, holes and labels come from the revision 6.1 manufacturing files. The part bodies are simplified models.</figcaption></figure>'),
  body=lambda: f'<section class="full"><h2>Follow the power</h2><div>{netmap()}{picker()}</div></section>'
   + sec('Why it matters', 'Most electronics need a steady voltage that is different from the supply they are given. A simple linear regulator doing this job would turn 14 watts into heat at 2 A. A switching regulator, such as the TPS54331D on this board, wastes far less.')
   + sec('What I did', items=['Worked out a first version by hand at 400 kHz and simulated it in LTspice.', 'Drew the schematic in KiCad, then did the first part placement and routed the power traces.', 'Changed the part values to suit the real chip, which runs at a fixed 570 kHz.', 'Finished the board files and ordered the boards and parts.'])
   + sec('How it went', 'For the first version I estimated 50 mV of output ripple by hand. The simulation gave 48.3 mV.', 'The boards and parts are ordered. These numbers come from calculation and simulation, not bench measurements.')
   + pics([('board-kicad', 'Render of the board from KiCad: green board, green screw terminals, large black coil', 'The 3D view from KiCad, the software I drew the board in.', 0)])),
 dict(slug='motor-protection-relay', title='Motor protection relay', desc='Overload protection for a small motor, in ARM assembly on a Texas Instruments LaunchPad. Designed to ignore a normal start and catch a stuck motor. A project by Alex Vu.',
  lead='A small controller that watches a motor’s current and shuts the motor off when it is overloaded. By design, a small overload trips in a second or two, and a jam in about half a second.',
  keys=[('When', 'December 2026'), ('My part', 'Direction and bench testing'), ('Runs on', 'Texas Instruments LaunchPad'), ('Firmware', 'ARM assembly, written with AI')],
  top=lambda: f'<div class="big wide-demo">{demo("relay")}</div>',
  body=lambda: sec('The problem', 'A motor draws a high current for a moment every time it starts, and that is normal. The same current for longer means the motor is stuck. So the relay times the overload: a short surge passes, and a lasting one trips it. The higher the current, the sooner it trips.')
   + sec('How it works', items=['The program reads the current over and over and keeps track of how long an overload has lasted.', 'It trips along the IEC standard inverse curve, a time-versus-current rule used in real protection relays.', 'On paper, its settings trip before a 1.6 A fuse would, so the fuse is only the backup.'])
   + sec('What I did', items=['Directed an AI assistant that wrote the firmware.', 'Ran it on the board with simulated current signals and checked the results. It passed my bench tests.'])
   + sec('Limits', 'It has not run on a real motor yet.')),
 dict(slug='op-amp-filter', title='Op-amp filter', desc='A high-pass filter built around an LM741 chip and tested from 500 Hz to 500 kHz by Alex Vu.',
  lead='A circuit built around an LM741 chip that boosts high frequencies and holds back low ones. I tested it at ten frequencies and recorded how strong and how delayed the output was.',
  keys=[('When', 'Spring 2026'), ('Gain', 'About 6.7 times, calculated'), ('Corner', 'About 10.6 kHz'), ('Tested', '500 Hz to 500 kHz')],
  top=lambda: f'<figure class="big">{opamp_chart()}<figcaption>Line: the calculated response. Dots: my ten readings. The scale shows how strong the output is compared with the input.</figcaption></figure>',
  body=lambda: sec('How it works', 'An op-amp is a chip that amplifies signals. Wired with a capacitor and two resistors, it becomes a high-pass filter, which holds back slow signals and boosts fast ones. The corner is where the output reaches about 70% of its full strength.')
   + sec('What I did', items=['Built the circuit and measured the output at ten frequencies from 500 Hz to 500 kHz.', 'Recorded the strength and the delay of the output at each frequency and compared them with the calculated curve.'])
   + sec('How it went', 'Up to 20 kHz my readings follow the shape of the calculated curve, but about twice as high every time. A constant factor like that points to the input level, not the filter. I have not confirmed it.', 'Above 20 kHz the readings fall away, most likely because the LM741 is a slow chip.')
   + sec('Related lab work', 'In a separate filter lab I built a low-pass, a high-pass and a notch filter on the bench and compared how each responds to different frequencies.')
   + '<div class="solo">' + pics([('opamp-bench', 'The LM741 circuit on a breadboard, wired to a bench power supply. A second instrument beside it shows a sine wave.', 'The circuit on the bench.', 0)]) + '</div>'),
 dict(slug='basketball-game', title='Basketball arcade game', desc='A tabletop basketball game built by a student team, with a sensor that counts baskets and a moving defender.',
  lead='A tabletop basketball game run by a small controller board. A sensor spots each made basket, a moving defender makes shots harder, and the score lights up in binary.',
  keys=[('When', 'Fall 2026, team project'), ('My part', 'Ideas, materials, wiring guide and building'), ('Runs on', 'Texas Instruments LaunchPad'), ('Sensor', 'Infrared')],
  top=lambda: pics([('game-finished', 'The finished game: a cabinet covered in printed photos, with the score LEDs on a breadboard at the side', 'The finished game, with the score LEDs at the side.', 0),
                    ('video', 'game-test.mp4', 'game-test-poster.webp', 480, 854, 'A groupmate tests the finished game on a table', 'Testing right after we got everything working. Has sound.', 1),
                    ('game-inside', 'Inside the game: a LaunchPad board, a breadboard with LEDs, buttons and a buzzer, and the hoop above', 'Inside: the LaunchPad, score LEDs, buttons and buzzer, with the servo above the hoop.', 0),
                    ('game-cabinet', 'The cabinet: a snack box with a small hoop and backboard inside', 'The cabinet, built from a snack box.', 0)]),
  body=lambda: sec('How it plays', 'Press a button to start, then score as many baskets as you can before time runs out. An infrared sensor detects each basket, a buzzer sounds on a score and at the end, and a small motor swings a defender paddle above the hoop to make it harder.')
   + sec('What I did', items=['Brainstormed the game idea and gathered the materials.', 'Made the wiring guide for the breadboard.', 'Helped build it with my team.'])
   + sec('How it went', 'The finished game works: it counts baskets, keeps time and moves the defender. Our teaching assistant had a turn too.')
   + pics([('video', 'game-ta.mp4', 'game-ta-poster.webp', 960, 540, 'A teaching assistant plays the game at a classroom bench', 'Our TA playing the game. No sound.', 0)])),
 dict(slug='traffic-light-controller', title='Traffic light controller', desc='Two sets of traffic lights run by basic logic chips on a breadboard, with no microcontroller. A project by Alex Vu.',
  lead='Two sets of lights for a two-way intersection, run by basic logic chips on a breadboard with no microcontroller. It steps through ten stages at about once a second, so every change is easy to see.',
  keys=[('When', 'Spring 2026, solo project'), ('Memory', '4 flip-flops'), ('Logic', '1 XOR gate and 7 AND gates'), ('Speed', 'About 1 step per second')],
  top=lambda: pics([('video', 'traffic-light.mp4', 'lights-poster.webp', 720, 1014, 'The breadboard stepping through its light cycle', 'The finished build running at about one step a second. No sound.', 0),
                    ('lights-photo', 'The breadboard with its jumper wires and a column of green, yellow and red LEDs', 'The breadboard, with the lights on the right.', 0)]),
  body=lambda: sec('How it works', 'Four flip-flops remember where the lights are in the cycle, and a few gates work out the next step and which lights to turn on.', 'If the circuit ever powers up in one of the unused combinations, it returns to the normal cycle by itself within one clock tick.')
   + sec('What I did', items=['Worked out the logic by hand with Boolean algebra and Karnaugh maps.', 'Reduced it to four flip-flops, one XOR gate and seven AND gates.', 'Wired it on a breadboard and ran it at about 1 Hz.'])
   + sec('How it went', 'Every light behaved as designed.')),
]


def project(i):
    p = PAGES[i]; n = PAGES[(i + 1) % len(PAGES)]
    out = head(p['title'] + ', Alex Vu', p['desc'], '../', f'projects/{p["slug"]}.html', 'article', share='share.jpg' if p['slug'] == 'power-supply-board' else f'share-{p["slug"]}.jpg') + header('../', False)
    out += f'''<main id="main" class="page wrap"><span id="top"></span>
<a class="back" href="../index.html#projects">{BACK} All projects</a>
<h1>{e(p["title"])}</h1>
<div class="lead"><p>{e(p["lead"])}</p>{keys(p["keys"])}</div>
{p["top"]()}
<div class="body">{p["body"]()}</div>
<a class="next" href="{n["slug"]}.html">Next project<b>{e(n["title"])} {ARROW}</b></a>
</main>
'''
    out += contact('../', '<script type="module" src="../assets/js/scene.js"></script>\n' if p['slug'] == 'power-supply-board' else '')
    open(f'{ROOT}/projects/{p["slug"]}.html', 'w').write(glue(out))


home()
for i in range(len(PAGES)): project(i)
open(ROOT + '/404.html', 'w').write(head('Page not found, Alex Vu', 'This page does not exist.', '/', '404.html').replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">')
    + '<body><main class="wrap lost"><h1>Open circuit</h1><p>There is no page at this address. The link may be old or mistyped.</p><a class="btn" href="/">Go to the home page</a></main></body></html>\n')
open(ROOT + '/favicon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="#1747d1"/><path d="M12 46 24 18l12 28M16.5 37h15M36 18l9 28 9-28" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
open(ROOT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{URL}{u}</loc></url>\n' for u in [''] + [f'projects/{p["slug"]}.html' for p in PAGES]) + '</urlset>\n')
open(ROOT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n')
open(ROOT + '/.nojekyll', 'w').write('')
print('pages written')
