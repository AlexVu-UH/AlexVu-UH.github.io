"""Draws the circuit breaker schematic from the team's iCircuit file values and saves it for the project page.
Usage: python3 tools/schematic.py http://localhost:8790/     (needs Playwright and Chrome, and the site being served there for its font)"""
import asyncio, io, os, sys
from PIL import Image
INK, SOFT, BLUE, RED, GRN = '#0f1b2d', '#4b5669', '#1d4ed8', '#c62f24', '#13804a'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/img/')
o = []
def W(d, c=INK, w=3.4): o.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
def T(x, y, s, size=26, w=500, c=INK, a='middle'): o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}">{s}</text>')
def N(x, y): o.append(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{INK}"/>')
def RH(x0, x1, y, s, dy=-22):
    n = (x1 - x0) / 6; W(f'{x0},{y} ' + ' '.join(f'{x0 + n * (i + .5):.1f},{y + (-12 if i % 2 == 0 else 12)}' for i in range(6)) + f' {x1},{y}'); T((x0 + x1) / 2, y + dy, s, 26, 700)
def RV(x, y0, y1):
    n = (y1 - y0) / 6; W(f'{x},{y0} ' + ' '.join(f'{x + (-12 if i % 2 == 0 else 12)},{y0 + n * (i + .5):.1f}' for i in range(6)) + f' {x},{y1}')
def G(x, y): W(f'{x - 20},{y} {x + 20},{y}'); W(f'{x - 12},{y + 9} {x + 12},{y + 9}'); W(f'{x - 5},{y + 18} {x + 5},{y + 18}')
def OP(x, y, w, h, d, top, bot, name, sub=''):
    o.append(f'<path d="M{x} {y - h / 2}V{y + h / 2}L{x + w} {y}Z" fill="#fff" stroke="{BLUE}" stroke-width="4" stroke-linejoin="round"/>'); T(x + 20, y - d + 9, top, 28, 700); T(x + 20, y + d + 9, bot, 28, 700); T(x + w * .43, y + (0 if sub else 8), name, 22, 700, BLUE)
    if sub: T(x + w * .43, y + 25, sub, 22, 700, BLUE)
def TAG(x, y, s, w=86): o.append(f'<path d="M{x} {y}L{x - 12} {y - 18}H{x - w}V{y + 18}H{x - 12}Z" fill="#e8f3ec" stroke="{GRN}" stroke-width="2.5"/>'); T(x - w / 2 - 5, y + 8, s, 22, 700, GRN)
def ARR(x, y, dx, dy, c): o.append(f'<path d="M{x} {y}L{x - 16 * dx + 9 * dy} {y - 16 * dy + 9 * dx}L{x - 16 * dx - 9 * dy} {y - 16 * dy - 9 * dx}Z" fill="{c}"/>')

# power path
T(150, 52, '12 V', 26, 700); W('128,66 172,66'); W('150,66 150,104'); o.append(f'<rect x="92" y="104" width="116" height="84" fill="#fff" stroke="{INK}" stroke-width="3.4"/>'); T(150, 155, 'Load', 28, 700)
W('150,188 150,290'); N(150, 270); RV(150, 288, 362); W('150,362 150,380 150,456 112,484'); N(150, 380); T(122, 334, '2 Ω', 26, 700, INK, 'end')
W('112,470 112,530', INK, 6); W('112,516 150,544 150,590'); G(150, 590); o.append(f'<circle cx="126" cy="500" r="46" fill="none" stroke="{INK}" stroke-width="3"/>'); o.append(f'<path d="M144 540L124 536L134 521Z" fill="{INK}"/>'); T(186, 508, 'Switch', 26, 700, INK, 'start')
# sense amplifier
W('150,270 290,270'); RH(290, 390, 270, '220 kΩ'); W('390,270 460,270'); N(425, 270); W('425,270 425,160 405,160'); RH(305, 405, 160, '470 kΩ'); W('305,160 280,160 280,178'); G(280, 178)
W('150,380 290,380'); RH(290, 390, 380, '220 kΩ', 44); W('390,380 460,380'); N(425, 380); W('425,380 425,500 480,500'); RH(480, 580, 500, '470 kΩ', 44); W('580,500 668,500 668,325'); W('630,325 760,325 760,345'); N(668, 325); OP(460, 325, 170, 200, 55, '+', '−', 'LM324', '× 2.14')
# dial and gain
RV(760, 345, 445); W('760,445 760,468'); G(760, 468); W('786,395 900,395'); ARR(774, 395, -1, 0, INK); T(760, 528, '10 kΩ dial', 26, 700); T(760, 560, 'sets the trip level', 23, 400, SOFT)
N(870, 285); W('900,285 870,285 870,185 915,185'); RH(915, 1015, 185, '120 kΩ'); W('1015,185 1090,185 1090,340'); W('870,238 850,238'); N(870, 238); RH(765, 850, 238, '10 kΩ'); W('765,238 742,238 742,256'); G(742, 256); W('1050,340 1090,340'); N(1090, 340); OP(900, 340, 150, 180, 55, '−', '+', 'LM324', '× 13')
# fast path
W('1090,340 1150,340 1150,245 1230,245'); TAG(1230, 155, '5.04 V'); OP(1230, 200, 140, 160, 45, '+', '−', 'LM339'); W('1370,200 1572,200 1572,775 630,775', RED); T(1140, 82, 'Big overload: off right away', 27, 700, INK, 'start')
# slow path
W('1090,340 1090,520 1102,520'); RH(1102, 1192, 520, '242 kΩ', 44); W('1192,520 1232,520'); N(1210, 520); W('1210,520 1210,438 1276,438'); W('1276,418 1276,458', INK, 4.5); W('1292,418 1292,458', INK, 4.5); W('1292,438 1372,438 1372,555'); T(1284, 402, '1 µF', 26, 700)
OP(1232, 555, 116, 130, 35, '−', '+', 'LM324'); TAG(1232, 590, '1.95 V'); W('1348,555 1436,555'); N(1372, 555); OP(1436, 595, 104, 130, 40, '+', '−', 'LM339'); TAG(1436, 635, '0.56 V'); W('1540,595 1572,595', RED); o.append(f'<circle cx="1572" cy="595" r="6.5" fill="{RED}"/>')
T(1100, 704, 'Small overload: off after a delay', 27, 700, INK, 'start')
# latch
ARR(622, 775, -1, 0, RED); o.append(f'<rect x="300" y="722" width="318" height="106" fill="#fff" stroke="{RED}" stroke-width="3.4"/>'); T(459, 768, 'Latch', 28, 700, RED); T(459, 802, 'stays off until you reset it', 22, 400, SOFT); W('300,775 46,775 46,500 92,500', RED); ARR(104, 500, 1, 0, RED); T(860, 760, 'Trip', 26, 700, RED)
# reference levels
y = 912; T(60, 922, 'Reference levels', 27, 700, INK, 'start'); T(60, 954, 'one zener feeds a resistor ladder', 23, 400, SOFT, 'start'); T(560, y + 9, '12 V', 26, 700); W(f'596,{y - 18} 596,{y + 18}'); W(f'596,{y} 632,{y}')
RH(632, 722, y, '470 Ω'); W(f'722,{y} 802,{y}'); N(762, y); W(f'762,{y} 762,{y + 22}'); o.append(f'<path d="M762 {y + 22}L747 {y + 46}H777Z" fill="{INK}"/>'); W(f'744,{y + 30} 747,{y + 22} 777,{y + 22} 780,{y + 14}'); W(f'762,{y + 46} 762,{y + 56}'); G(762, y + 56); T(734, y + 52, '5.6 V', 24, 700, INK, 'end')
for x0, r, v in ((802, '3.3 kΩ', '5.04 V'), (972, '18.3 kΩ', '1.95 V'), (1142, '8.2 kΩ', '0.56 V'), (1312, '3.3 kΩ', '')):
    RH(x0, x0 + 90, y, r); W(f'{x0 + 90},{y} {x0 + 170},{y}') if v else W(f'{x0 + 90},{y} {x0 + 130},{y} {x0 + 130},{y + 16}')
    if v: N(x0 + 130, y); T(x0 + 130, y + 44, v, 25, 700, GRN)
G(1442, y + 16)
SVG = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="1600" height="1000" font-family="Space Grotesk"><rect width="1600" height="1000" fill="#fbfcfe"/>{"".join(o)}</svg>'

async def main(base):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); g = await b.new_page(viewport=dict(width=1600, height=1000), device_scale_factor=1.5); await g.goto(base + '404.html')
        await g.set_content(f'<base href="{base}"><link rel="stylesheet" href="assets/css/site.css"><style>body{{margin:0}}svg{{display:block}}</style>{SVG}', wait_until='load'); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(400); im = Image.open(io.BytesIO(await g.screenshot())).convert('RGB'); await b.close()
    im.save(OUT + 'breaker-schematic-2400.webp', quality=88, method=6)
    for w in (1400, 800, 480): im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f'{OUT}c-breaker-schematic-{w}.webp', quality=88, method=6)
    print(im.size)
if __name__ == '__main__': asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8790/'))
