"""The drawings on the site: one consistent set, all 640 x 400, drawn from the projects' own values."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
INK, SOFT, LINE, BLUE, RED, AMB, GRN, COP = '#0f1b2d', '#5b6577', '#c9d1dd', '#1d4ed8', '#c62f24', '#b4691a', '#13804a', '#b0501e'


def T(x, y, s, size=20, w=500, c=INK, a='start', cls=''):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}"{cls}>{s}</text>'


def B(x, y, w, h, title, sub='', c=INK, fill='#fff', ts=20):
    m = x + w / 2; subs = sub.split('|') if sub else []; n = len(subs); y0 = y + h / 2 + 7 - n * 11
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{c}" stroke-width="2"/>' + T(m, y0, title, ts, 700, c, 'middle')
            + ''.join(T(m, y0 + 23 + i * 21, s, 17, 400, SOFT, 'middle') for i, s in enumerate(subs)))


def A(d, c=INK, w=2.5, end=True):
    """A right-angle line through points, with an arrow head."""
    p = [tuple(map(float, q.split(','))) for q in d.split()]; (x0, y0), (x1, y1) = p[-2], p[-1]; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    head = f'<path d="M{x1:.1f} {y1:.1f}L{x1 - 12 * ux + 6.5 * uy:.1f} {y1 - 12 * uy - 6.5 * ux:.1f}L{x1 - 12 * ux - 6.5 * uy:.1f} {y1 - 12 * uy + 6.5 * ux:.1f}Z" fill="{c}"/>' if end else ''
    if end: p[-1] = (x1 - 8 * ux, y1 - 8 * uy)
    return f'<path d="M{"L".join(f"{a:g} {b:g}" for a, b in p)}" fill="none" stroke="{c}" stroke-width="{w}"/>{head}'


def svg(body, label, vb='0 0 640 400', cls='fig'):
    return f'<svg class="{cls}" viewBox="{vb}" role="img" aria-label="{label}">{body}</svg>'


# ---------------------------------------------------------------- circuit breaker
def breaker_loop():
    b = T(20, 34, 'Power path', 17, 500, SOFT)
    b += A('0,92 24,92') + B(24, 50, 158, 84, 'Load', 'what it protects') + A('182,92 240,92') + B(240, 50, 160, 84, '2 Ω resistor', 'senses current') + A('400,92 458,92') + B(458, 50, 158, 84, 'Transistor', 'the switch', RED)
    b += A('320,134 320,168 104,168 104,214', BLUE) + B(24, 216, 160, 116, 'LM324', 'op-amps boost|the signal', BLUE)
    b += A('184,240 212,240', BLUE) + A('184,308 212,308', BLUE)
    b += B(214, 200, 232, 64, 'Big overload', 'comparator: off right away', INK, '#fff', 19) + B(214, 278, 232, 64, 'Small overload', 'timer: off after a delay', INK, '#fff', 19)
    b += A('446,232 537,232', RED, end=False) + A('446,310 537,310 537,136', RED) + T(550, 230, 'Trip', 20, 700, RED)
    b += T(320, 380, 'Current is sensed, boosted, judged two ways, then cut.', 18, 400, SOFT, 'middle')
    return svg(b, 'Diagram of the circuit breaker. Current flows through the load, a 2 ohm resistor and a transistor switch. Op-amps boost the resistor voltage. A comparator trips right away on a big overload and a timer trips after a delay on a small one. Either one opens the transistor.')


def axes(x0, x1, y0, y1, xt, yt, xl, yl):
    b = ''.join(f'<line x1="{x0}" x2="{x1}" y1="{y:.0f}" y2="{y:.0f}" stroke="#e3e8ef" stroke-width="1.5"/>' + T(x0 - 10, y + 6, s, 17, 400, SOFT, 'end') for y, s in yt)
    b += ''.join(T(x, y0 + 26, s, 17, 400, SOFT, 'middle') for x, s in xt) + f'<line x1="{x0}" x2="{x1}" y1="{y0}" y2="{y0}" stroke="{INK}" stroke-width="2"/>'
    return b + T((x0 + x1) / 2, y0 + 54, xl, 18, 500, INK, 'middle') + T(x0 - 44, y1 - 18, yl, 18, 500, INK)


# (current as a multiple of the trip current, seconds until it shut off), read with an oscilloscope, from the team's report
TIMES = [(1.2, 1.03), (1.5, .45), (2, .22), (3, .0004), (3.5, .00032)]


def breaker_curve():
    x0, x1, y0, y1 = 66, 616, 326, 48; sx = lambda m: x0 + (x1 - x0) * m / 4; sy = lambda t: y0 - (y0 - y1) * t / 2
    pts = [(m / 100, .21 / (m / 100 - 1)) for m in range(110, 260)]
    b = f'<rect x="{sx(2.59):.0f}" y="{y1}" width="{x1 - sx(2.59):.0f}" height="{y0 - y1}" fill="#fbe9e7"/><rect x="{x0}" y="{y1}" width="{sx(1) - x0:.0f}" height="{y0 - y1}" fill="#e8f3ec"/>'
    b += axes(x0, x1, y0, y1, [(sx(m), f'{m}×') for m in (1, 2, 3, 4)], [(sy(t), f'{t:g} s') for t in (.5, 1, 1.5, 2)], 'Current, compared with the setting', 'Time before it shuts off')
    b += f'<path d="M{"L".join(f"{sx(m):.1f} {sy(t):.1f}" for m, t in pts if t < 2)}L{sx(2.59):.1f} {y0}" fill="none" stroke="{BLUE}" stroke-width="4.5" stroke-linejoin="round"/>'
    b += ''.join(f'<circle cx="{sx(m):.1f}" cy="{sy(t):.1f}" r="8" fill="{COP}" stroke="#fff" stroke-width="2"/>' for m, t in TIMES)
    b += f'<path d="M330 24H358" stroke="{BLUE}" stroke-width="4.5"/>' + T(366, 30, 'Calculated', 17, 500, BLUE) + f'<circle cx="482" cy="24" r="8" fill="{COP}"/>' + T(498, 30, 'Measured', 17, 500, COP)
    b += T(sx(.5), y1 + 128, 'Stays on', 20, 700, GRN, 'middle') + T(sx(1.36), y1 + 96, 'Small overload:', 19, 700) + T(sx(1.36), y1 + 119, 'waits, then', 19, 400) + T(sx(1.36), y1 + 142, 'shuts off', 19, 400)
    b += T(sx(3.3), y1 + 96, 'Over 2.6×:', 20, 700, RED, 'middle') + T(sx(3.3), y1 + 119, 'off right away', 19, 400, RED, 'middle')
    return svg(b, 'Chart of current against time. Below the setting the breaker stays on. A small overload shuts off after a delay that gets shorter as the current rises. Above about 2.6 times the setting it shuts off right away. Five measured points sit close to the line: 1.03, 0.45 and 0.22 seconds at 1.2, 1.5 and 2 times, and under half a millisecond at 3 and 3.5 times.')


# ---------------------------------------------------------------- motor relay
def relay_trace():
    """Motor current over four seconds: a start surge that is ignored, then a jam that trips."""
    s = 142; X = lambda t: 40 + s * t; Y = lambda m: 326 - 74 * m
    path = f'M{X(0):.0f} {Y(0):.0f}H{X(.28):.0f}V{Y(3):.0f}H{X(.64):.0f}L{X(.97):.0f} {Y(.8):.0f}H{X(2.75):.0f}V{Y(3.6):.0f}H{X(3.29):.0f}V{Y(0):.0f}H{X(4.05):.0f}'
    b = f'<rect x="{X(.28):.0f}" y="44" width="{X(.9) - X(.28):.0f}" height="282" fill="#e8f3ec"/><rect x="{X(2.75):.0f}" y="44" width="{X(3.29) - X(2.75):.0f}" height="282" fill="#fbe9e7"/>'
    b += f'<line x1="40" x2="{X(4.05):.0f}" y1="{Y(1):.0f}" y2="{Y(1):.0f}" stroke="{SOFT}" stroke-width="2" stroke-dasharray="6 6"/><line x1="40" x2="{X(4.05):.0f}" y1="{Y(0):.0f}" y2="{Y(0):.0f}" stroke="{INK}" stroke-width="2"/>'
    b += f'<path d="{path}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linejoin="round"/>'
    b += T(X(1.72), Y(1) - 12, 'Limit', 18, 500, SOFT, 'middle') + T(X(.98), 74, 'Start surge:', 20, 700, GRN) + T(X(.98), 98, 'normal, ignored', 19, 400, GRN)
    b += T(X(3.38), 74, 'Jam:', 20, 700, RED) + T(X(3.38), 98, 'off in', 19, 400, RED) + T(X(3.38), 121, 'half a', 19, 400, RED) + T(X(3.38), 144, 'second', 19, 400, RED)
    b += T(40, 30, 'Motor current', 18, 500) + T(X(4.05), 356, '4 seconds', 17, 400, SOFT, 'end') + T(X(1.85), Y(.8) + 28, 'Running', 19, 500, INK, 'middle')
    return svg(b, 'Drawing of motor current over four seconds. A high surge at the start is ignored. The motor then runs below the limit. A jam sends the current above the limit and the relay shuts it off in about half a second.')


def relay_loop():
    b = T(20, 34, 'Power path', 17, 500, SOFT)
    xs = [(20, 'Battery', '6 V'), (174, 'Fuse', '1.6 A backup'), (328, 'Motor', ''), (482, 'Switch', 'MOSFET')]
    for i, (x, t, s) in enumerate(xs): b += B(x, 50, 136 if i < 3 else 138, 76, t, s, RED if i == 3 else INK) + (A(f'{x + 136},88 {x + 154},88') if i < 3 else '')
    b += A('580,126 580,166') + B(464, 168, 156, 66, '0.1 Ω sensor', 'senses current', INK, '#fff', 19)
    b += A('542,234 542,288', BLUE) + B(464, 290, 156, 70, 'Amplifier', 'about 10 times', BLUE)
    b += A('464,325 378,325', BLUE) + f'<rect x="20" y="200" width="356" height="160" fill="#fff" stroke="{BLUE}" stroke-width="2"/>' + T(40, 232, 'LaunchPad', 21, 700, BLUE)
    b += T(40, 266, '1. Reads the current over and over', 18, 400) + T(40, 294, '2. Times how long it is too high', 18, 400) + T(40, 322, '3. Trips sooner for a higher current', 18, 400)
    b += A('300,200 300,150 516,150 516,128', RED) + T(290, 178, 'Trip', 20, 700, RED, 'end')
    return svg(b, 'Diagram of the motor relay. A battery feeds a fuse, a motor, a MOSFET switch and a 0.1 ohm sensor. An amplifier boosts the sensor voltage about ten times. The LaunchPad reads it, times the overload and opens the switch.')


def relay_curve():
    x0, x1, y0, y1 = 66, 616, 326, 48; sx = lambda m: x0 + (x1 - x0) * (m - .5) / 3.7; sy = lambda t: y0 - (y0 - y1) * t / 4
    f = lambda m: .014 / (m ** .02 - 1); pts = [(m / 100, f(m / 100)) for m in range(119, 420, 3)]
    b = f'<rect x="{x0}" y="{y1}" width="{sx(1) - x0:.0f}" height="{y0 - y1}" fill="#e8f3ec"/>'
    b += axes(x0, x1, y0, y1, [(sx(m), f'{m}×') for m in (1, 2, 3, 4)], [(sy(t), f'{t} s') for t in (1, 2, 3, 4)], 'Motor current, compared with the limit', 'Time before it shuts off')
    b += f'<path d="M{"L".join(f"{sx(m):.1f} {sy(t):.1f}" for m, t in pts if t < 4)}" fill="none" stroke="{BLUE}" stroke-width="4.5" stroke-linejoin="round"/>'
    dot = lambda m, t, c: f'<circle cx="{sx(m):.0f}" cy="{sy(t):.0f}" r="9" fill="{c}" stroke="#fff" stroke-width="2.5"/>'
    b += dot(1.5, f(1.5), AMB) + T(sx(1.5) + 18, sy(f(1.5)) - 10, 'Small overload, 1.7 s', 19, 700, AMB) + dot(3.6, f(3.6), RED) + T(sx(3.6), sy(f(3.6)) - 20, 'Jam, 0.5 s', 19, 700, RED, 'middle')
    b += dot(3, .36, GRN) + T(sx(3) - 16, sy(.36) + 7, 'Start surge: under the curve', 18, 700, GRN, 'end')
    return svg(b, 'Chart of the relay trip curve. An overload of 1.5 times the limit trips in about 1.7 seconds and a jam at 3.6 times in about half a second. A normal start surge stays under the curve.')


# ---------------------------------------------------------------- power board
def buck_waves():
    b = ''
    for y, t, s in ((78, 'In', '12 volts, steady'), (212, 'The chip', 'chops it on and off'), (346, 'Out', '5 volts, steady')): b += T(20, y - 18, t, 21, 700) + T(20, y + 6, s, 18, 400, SOFT)
    b += f'<path d="M230 38H620" stroke="{COP}" stroke-width="5"/>' + T(620, 26, '12 V', 18, 700, COP, 'end')
    d = 'M230 224'; x = 230
    for _ in range(7): d += f'V140H{x + 23.4:.1f}V224H{x + 55.7:.1f}'; x += 55.7
    b += f'<path d="{d}" fill="none" stroke="{AMB}" stroke-width="4" stroke-linejoin="round"/>' + T(425, 250, '570,000 times a second', 18, 400, SOFT, 'middle')
    rip = 'M' + 'L'.join(f'{230 + i * 3} {327 - 2.2 * math.sin(i * 3 / 55.7 * 2 * math.pi):.1f}' for i in range(131))
    b += f'<path d="{rip}" fill="none" stroke="{BLUE}" stroke-width="5"/>' + T(620, 314, '5 V', 18, 700, BLUE, 'end')
    b += ''.join(f'<path d="M20 {y}H620" stroke="{LINE}" stroke-width="1.5"/>' for y in (110, 268)) + T(230, 366, 'A coil and capacitors smooth the pulses.', 18, 400, SOFT)
    return svg(b, 'Three waveforms. A steady 12 volts goes in. The chip chops it into pulses 570,000 times a second. A coil and capacitors smooth the pulses into a steady 5 volts.')


def load_step():
    x0, x1, y0, y1 = 70, 616, 326, 48; P = json.load(open(HERE + '/loadstep.json')); sx = lambda t: x0 + (x1 - x0) * (t - 8.94) / 1.46; sy = lambda v: y0 - (y0 - y1) * (v - 4.6) / .7
    d = 'M' + 'L'.join(f'{sx(t):.1f} {sy((a + b) / 2 if b > 4.79 and a < 5.12 else (b if b < 4.79 else a)):.1f}' for t, a, b in P)
    b = f'<rect x="{sx(9):.0f}" y="{y1}" width="{sx(10) - sx(9):.0f}" height="{y0 - y1}" fill="#eef3fd"/>' + axes(x0, x1, y0, y1, [(sx(9 + k * .25), f'{k * .25:g}') for k in range(0, 6)], [(sy(v), f'{v:g} V') for v in (4.6, 4.8, 5, 5.2)], 'Milliseconds', 'Output voltage')
    b += f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="3.5" stroke-linejoin="round"/>'
    b += T(sx(9.5), y1 + 26, 'Load jumps to 2 A', 19, 700, INK, 'middle') + T(sx(9.09), sy(4.7), 'Dips, then recovers', 19, 500) + T(sx(10.05), y0 - 14, 'Back to 0.5 A', 18, 500, SOFT)
    return svg(b, 'Simulated output voltage. When the load jumps from half an amp to 2 amps the output dips to about 4.74 volts and recovers. When the load drops back it rises to about 5.18 volts and settles.')


# ---------------------------------------------------------------- op-amp filter
def opamp_circuit():
    w = lambda d: f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
    z = lambda x, y, L=70: f'<path d="M{x} {y}' + ''.join(f'L{x + L * (i + .5) / 6:.1f} {y + (-11 if i % 2 == 0 else 11)}' for i in range(6)) + f'L{x + L} {y}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
    n = lambda x, y: f'<circle cx="{x}" cy="{y}" r="5.5" fill="{INK}"/>'
    b = w('M44 210H112') + w('M112 184V236M126 184V236') + w('M126 210H176') + z(176, 210) + w('M246 210H350') + f'<path d="M350 160V310L486 235Z" fill="#fff" stroke="{BLUE}" stroke-width="3.5" stroke-linejoin="round"/>'
    b += w('M300 210V92H352') + z(352, 92) + w('M422 92H530V235') + w('M486 235H596') + n(300, 210) + n(530, 235)
    b += w('M350 262H312V318') + w('M290 318H334M298 328H326M306 338H318') + T(362, 217, '−', 26, 700) + T(361, 272, '+', 26, 700) + T(392, 242, 'LM741', 19, 700, BLUE)
    b += f'<circle cx="38" cy="210" r="6" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="602" cy="235" r="6" fill="#fff" stroke="{INK}" stroke-width="3"/>' + T(24, 186, 'In', 20, 700) + T(616, 214, 'Out', 20, 700, INK, 'end')
    b += T(119, 168, '10 nF', 20, 700, INK, 'middle') + T(211, 184, '1.5 kΩ', 20, 700, INK, 'middle') + T(387, 66, '10 kΩ', 20, 700, INK, 'middle')
    b += T(40, 372, 'The capacitor blocks slow signals.', 18, 400, SOFT) + T(604, 372, '10 ÷ 1.5 = about 6.7 times', 18, 400, SOFT, 'end')
    return svg(b, 'Circuit of the op-amp filter: the input passes a 10 nanofarad capacitor and a 1.5 kilohm resistor into an LM741 op-amp, with a 10 kilohm feedback resistor.')


# ---------------------------------------------------------------- basketball
def game_blocks():
    b = T(20, 42, 'It senses', 18, 500, SOFT) + T(232, 42, 'It decides', 18, 500, SOFT) + T(446, 42, 'It reacts', 18, 500, SOFT)
    b += B(20, 82, 160, 88, 'Buttons', 'start a game') + B(20, 226, 160, 88, 'Infrared', 'sees each basket')
    b += f'<rect x="232" y="62" width="162" height="272" fill="#fff" stroke="{BLUE}" stroke-width="2"/>' + T(313, 168, 'LaunchPad', 21, 700, BLUE, 'middle') + T(313, 196, 'counts baskets,', 18, 400, SOFT, 'middle') + T(313, 219, 'keeps the time,', 18, 400, SOFT, 'middle') + T(313, 242, 'moves the arm', 18, 400, SOFT, 'middle')
    b += A('180,126 230,126') + A('180,270 230,270')
    for y, t, s in ((62, 'LEDs', 'show the score'), (156, 'Buzzer', 'score, game over'), (250, 'Servo', 'moves the defender')): b += B(446, y, 180, 84, t, s) + A(f'394,{y + 42} 444,{y + 42}')
    return svg(b, 'Diagram of the game. Buttons and an infrared sensor feed the LaunchPad, which drives the score LEDs, a buzzer and a servo that swings the defender.')


# ---------------------------------------------------------------- traffic light
def light_cycle():
    R, G, Y, O = '#d8392c', '#1f9d55', '#e8a51c', '#e6eaf0'
    seq = [(R, G)] * 4 + [(R, Y)] + [(G, R)] * 4 + [(Y, R)]   # read off the video, one step a second
    b = T(20, 36, 'One full cycle: ten steps, about a second each', 19, 700); w = 52; x0 = 104
    for row, name in ((0, 'Road A'), (1, 'Road B')):
        y = 58 + row * 58; b += T(20, y + 30, name, 19, 500)
        for i, s in enumerate(seq): b += f'<rect x="{x0 + i * w}" y="{y}" width="{w - 5}" height="46" fill="{s[row]}"/>'
    b += ''.join(T(x0 + i * w + 23, 194, str(i + 1), 17, 400, SOFT, 'middle') for i in range(10))
    b += B(20, 232, 120, 84, 'Clock', '1 per second', INK, '#fff', 19) + A('140,274 180,274') + B(182, 232, 176, 84, '4 flip-flops', 'remember the step', BLUE, '#fff', 19) + A('358,274 398,274') + B(400, 232, 226, 84, '8 logic gates', 'set the lights|and the next step', INK, '#fff', 19)
    b += A('513,316 513,362 270,362 270,318', BLUE) + T(391, 352, 'next step', 18, 500, BLUE, 'middle')
    return svg(b, 'Top: the ten-step cycle. Road A is red for five steps while road B is green for four and yellow for one, then they swap. Bottom: a clock drives four flip-flops, which feed eight logic gates that set the lights and the next step.')


# (dial setting, current where it tripped) in mA, from the multimeter readings Alex sent on 22 December 2026
TRIPS = [(50, 54), (100, 102), (150, 148)]


def breaker_trips():
    """Each dial setting: the band it was allowed to trip in, and where it did."""
    x0, x1, y0, y1 = 118, 616, 326, 48; x = lambda i: x0 + (x1 - x0) * i / 180
    b = ''.join(f'<line x1="{x(v):.0f}" x2="{x(v):.0f}" y1="{y1}" y2="{y0}" stroke="#e3e8ef" stroke-width="1.5"/>' + T(x(v), y0 + 26, f'{v}', 17, 400, SOFT, 'middle') for v in (0, 50, 100, 150))
    b += f'<line x1="{x0}" x2="{x1}" y1="{y0}" y2="{y0}" stroke="{INK}" stroke-width="2"/>' + T((x0 + x1) / 2, y0 + 54, 'Current where it tripped, in mA', 18, 500, INK, 'middle') + T(20, 30, 'Dial set to', 18, 500, INK)
    for i, (s, m) in enumerate(TRIPS):
        y = y1 + 46 + i * 92
        b += T(20, y + 7, f'{s} mA', 20, 700) + f'<rect x="{x(.9 * s):.1f}" y="{y - 24}" width="{x(1.1 * s) - x(.9 * s):.1f}" height="48" fill="#d3eadc"/><line x1="{x(s):.1f}" x2="{x(s):.1f}" y1="{y - 24}" y2="{y + 24}" stroke="{GRN}" stroke-width="2.5"/>'
        b += f'<circle cx="{x(m):.1f}" cy="{y}" r="9" fill="{COP}" stroke="#fff" stroke-width="2"/>' + (T(x(1.1 * s) + 12, y + 7, f'{m} mA', 20, 700, COP) if s < 150 else T(x(.9 * s) - 12, y + 7, f'{m} mA', 20, 700, COP, 'end'))
    b += f'<rect x="330" y="14" width="22" height="18" fill="#d3eadc"/>' + T(360, 30, 'Allowed', 17, 500, GRN) + f'<circle cx="462" cy="23" r="8" fill="{COP}"/>' + T(478, 30, 'Measured', 17, 500, COP)
    return svg(b, 'Chart of the measured trip currents. With the dial at 50, 100 and 150 milliamps the breaker tripped at 54, 102 and 148 milliamps. All three are inside the allowed band of plus or minus 10 percent.')


ALL = dict(breaker_trips=breaker_trips, breaker_loop=breaker_loop, breaker_curve=breaker_curve, relay_trace=relay_trace, relay_loop=relay_loop, relay_curve=relay_curve, buck_waves=buck_waves, load_step=load_step, opamp_circuit=opamp_circuit, game_blocks=game_blocks, light_cycle=light_cycle)


# (frequency in Hz, multimeter reading in V rms) from the lab. The generator was set to 0.300 V peak to peak; Alex believes the circuit got twice that
# (a 50 ohm setting into a high-impedance input), and the readings fit it, so the gain is worked out with 0.6 V.
VIN = .6
READINGS = [(500, .068), (1000, .136), (2000, .268), (5000, .619), (10610, 1.036), (20000, 1.297), (50000, 1.248), (100000, .715), (200000, .353), (500000, .107)]


def opamp_chart():
    """Calculated gain (line) and the ten readings (dots). Both scales are logarithmic, so a constant factor shows as a constant gap."""
    x0, x1, y0, y1 = 74, 616, 326, 48; f0, f1, g0, g1 = 300, 1e6, .2, 16
    x = lambda f: x0 + (x1 - x0) * math.log(f / f0) / math.log(f1 / f0); y = lambda g: y0 - (y0 - y1) * math.log(g / g0) / math.log(g1 / g0)
    ideal = lambda f: 10 / 1.5 / math.sqrt(1 + (10610 / f) ** 2)
    b = axes(x0, x1, y0, y1, [(x(f), s) for f, s in ((1e3, '1 kHz'), (1e4, '10 kHz'), (1e5, '100 kHz'))], [(y(g), f'{g:g}×') for g in (.5, 1, 2, 5, 10)], 'Frequency', 'Output compared with input')
    b += f'<path d="M{"L".join(f"{x(f):.1f} {y(ideal(f)):.1f}" for f in [f0 * (f1 / f0) ** (i / 90) for i in range(91)] if ideal(f) >= g0)}" fill="none" stroke="{BLUE}" stroke-width="4.5" stroke-linejoin="round"/>'
    b += ''.join(f'<circle cx="{x(f):.1f}" cy="{y(v * 2 * math.sqrt(2) / VIN):.1f}" r="7.5" fill="{COP}" stroke="#fff" stroke-width="2"/>' for f, v in READINGS)
    b += T(x(4300), y(1.05), 'Calculated', 19, 700, BLUE) + T(x(135000), y(3.05), 'My readings', 19, 700, COP)
    return svg(b, 'Chart of output strength against frequency. The calculated line rises until the 10.6 kilohertz corner, then levels off at about 6.7 times. The ten readings sit on the line up to 20 kilohertz, then fall away below it.')


ALL['opamp_chart'] = opamp_chart
