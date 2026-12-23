"""Writes every page of the site. Output is plain HTML that can also be edited by hand.
All the words live in this file: PROJECTS holds the six projects, home() holds the rest."""
import re, json, os, sys
from html import escape as e
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://alexvu-uh.github.io/'
CV = 'assets/Alex_Vu_Resume.pdf'
MAIL, LI, GH = 'avu77329@gmail.com', 'https://www.linkedin.com/in/alex-vu-ab5340327/', 'https://github.com/AlexVu-UH'
SPIN = json.load(open(ROOT + '/assets/spin/frames.json'))
IC = lambda p, s=2: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{s}" stroke-linecap="square" aria-hidden="true"><path d="{p}"/></svg>'
LEFT, RIGHT = IC('M14.5 6l-6 6 6 6'), IC('M9.5 6l6 6-6 6')


# ---------------------------------------------------------------- helpers
def glue(t):
    """Keep a number and its unit on one line, in visible text only."""
    return ''.join(s if n % 2 else re.sub(r'(?<=\d) (?=(?:V|A|W|mA|mm|µH|µF|nF|Hz|kHz|MHz|kΩ|Ω|s|ms|mV)\b)', '\u00a0', s) for n, s in enumerate(re.split(r'(<[^>]+>)', t)))


def widths(name):
    d = ROOT + '/assets/img/'
    return sorted(int(f[len(name) + 1:-5]) for f in os.listdir(d) if f.startswith(name + '-') and f[len(name) + 1:-5].isdigit())


def img(name, alt, sizes, up='', load='lazy', attrs=''):
    ws = widths(name); w, h = Image.open(f'{ROOT}/assets/img/{name}-{ws[-1]}.webp').size
    ss = ', '.join(f'{up}assets/img/{name}-{x}.webp {x}w' for x in ws); a = f'width="{w}" height="{h}" alt="{e(alt)}" decoding="async"{attrs}'
    if load == 'data': return f'<img data-src="{up}assets/img/{name}-{ws[0]}.webp" data-srcset="{ss}" sizes="{sizes}" {a}>'
    return f'<img src="{up}assets/img/{name}-{ws[0]}.webp" srcset="{ss}" sizes="{sizes}" {a}' + (' fetchpriority="high">' if load == 'eager' else ' loading="lazy">')


def keys(rows):
    return '<dl class="keys">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'


# ---------------------------------------------------------------- things a project can show
def ph(name, alt, cap, full='', clean=False): return dict(k='img', name=name, alt=alt, cap=cap, full=full, clean=clean)
def vi(f, poster, w, h, label, cap, sound=False): return dict(k='vid', f=f, poster=poster, w=w, h=h, alt=label, cap=cap, sound=sound)
def fg(key, cap): return dict(k='fig', key=key, cap=cap)
def spin(cap): return dict(k='spin', cap=cap)
def rig(cap): return dict(k='rig', cap=cap)
def marked(p, marks): return {**p, 'marks': marks}
def live(key, fallback, cap): return dict(k='live', key=key, fallback=fallback, cap=cap)


def marks(s):
    if 'marks' not in s: return ''
    return ('<span class="marks" aria-hidden="true"><svg viewBox="0 0 100 100" preserveAspectRatio="none">' + ''.join(f'<path d="M{x} {y}L{a} {b}"/>' for (x, y), (a, b), _ in s['marks']) + '</svg>'
            + ''.join(f'<b style="left:{x}%;top:{y}%">{n}</b>' for n, ((x, y), _, _) in enumerate(s['marks'], 1)) + '</span>')


def legend(s): return '<ol class="legend">' + ''.join(f'<li>{e(t)}</li>' for *_, t in s['marks']) + '</ol>' if 'marks' in s else ''


def frame(s, i, up):
    k = s['k']
    if k == 'img':
        im = img(s['name'], s['alt'], '(min-width:1000px) 700px, 100vw', up, 'eager' if i == 0 else 'lazy')
        big = f'{up}assets/img/{s["full"] or s["name"]}-{widths(s["full"] or s["name"])[-1]}.webp'
        body = f'<a class="shot{" clean" if s["clean"] else ""}" href="{big}" data-zoom="{e(s["cap"])}">{im}{marks(s)}</a>'
    elif k == 'vid':
        body = f'<video src="{up}assets/video/{s["f"]}" poster="{up}assets/img/{s["poster"]}" width="{s["w"]}" height="{s["h"]}" controls playsinline preload="none"{"" if s["sound"] else " muted loop"} aria-label="{e(s["alt"])}"></video>'
    elif k == 'fig':
        body = figs.ALL[s['key']]()
    elif k == 'spin':
        body = (f'<div class="spin" data-spin="{up}assets/spin/" data-n="{SPIN["spin"]}" data-m="{SPIN["open"]}">'
                f'<div class="turn">{img("board", "The power supply board: green circuit board, two green screw terminals, a large black coil and rows of tiny parts", "(min-width:1000px) 640px, 100vw", up, "eager" if i == 0 else "lazy")}</div>'
                f'<div class="slide"><button type="button" data-t="-1" aria-label="Turn left">{LEFT}</button><button type="button" data-t="1" aria-label="Turn right">{RIGHT}</button><label><span>Whole</span><input type="range" min="0" max="100" value="0" aria-label="Take the board apart"><span>Apart</span></label></div></div>')
    elif k == 'live':
        body = f'<div class="live" data-live="{s["key"]}">{figs.ALL[s["fallback"]]()}</div>'
    else:
        body = f'<div class="rig" data-rig>{figs.relay_trace()}</div>'
    return f'<li class="fr k-{k}{" on" if i == 0 else ""}"><figure><div class="box">{body}</div><figcaption>{e(s["cap"])}{legend(s)}</figcaption></figure></li>'


def slide(s, i):
    k = s['k']; on = ' class="on"' if i == 0 else ''; sz = '(min-width:1000px) 390px, (min-width:640px) 48vw, 100vw'
    if k == 'img': return img(s['name'], s['alt'] if i == 0 else '', sz, '', 'lazy' if i == 0 else 'data', (' class="' + ' '.join(filter(None, ['on' if i == 0 else '', 'clean' if s['clean'] else ''])) + '"') if i == 0 or s['clean'] else '')
    if k == 'vid': return f'<video{on} data-src="assets/video/{s["f"]}" poster="assets/img/{s["poster"]}" width="640" height="400" muted loop playsinline preload="none" data-hold="9" aria-hidden="true"></video>'
    f = figs.ALL[s['key']]()
    return f'<div class="draw{" on" if i == 0 else ""}"' + ('' if i == 0 else ' aria-hidden="true"') + f'>{f}</div>'


# number, where the label sits, what it points at (percent of the picture), what it is
MARKS = [((61, 88), (74.5, 82), 'The LaunchPad reads the signal, times it and decides.'), ((67, 36), (75, 38), 'USB powers it and loads the program.'),
         ((28, 41), (15, 38), 'Two resistors and a capacitor make a steady test voltage. It stands in for the motor’s current.'), ((33, 53), (17.5, 51), 'The blue wire carries that voltage to the LaunchPad.'),
         ((28, 65), (17.5, 61.5), 'The green wire brings the LaunchPad’s decision back.'), ((17, 80), (7.5, 73), 'The LED stands in for the motor. On means running, off means tripped.')]


# ---------------------------------------------------------------- the six projects
PROJECTS = [
 dict(slug='circuit-breaker', title='Electronic circuit breaker', when='Fall 2026, team of 5',
  desc='A 12 volt circuit breaker with no moving parts, built by a team of five. Alex Vu drew the schematic and took the test readings.',
  card='Cuts the power when the current gets too high: slowly for a small overload, right away for a big one. No moving parts.', tag='Team of 5, my part', mine='Schematic and test readings', result='Tripped within 4 mA of all three settings',
  lead='A breaker with no moving parts. It watches the current going to a load and switches it off when the current gets too high: slowly for a small overload, right away for a big one.',
  keys=[('My part', 'Circuit schematic and test readings'), ('Team', '5 people, Fall 2026'), ('Supply', '12 V DC'), ('Chips', 'LM324 and LM339'), ('Trips at', '50 to 150 mA, adjustable')],
  cards=[ph('c-breaker-main', 'The main breadboard, with chips, resistors and many colored jumper wires', ''), ph('c-breaker-lights', '', ''), ph('c-breaker-both', '', '')],
  stage=[ph('c-breaker-main', 'The main breadboard, with chips, resistors and many colored jumper wires', 'The main circuit, built on a breadboard.', 'breaker-main'),
         live('breaker', 'breaker_curve', 'Drag the current up. A small overload runs for a moment, a big one is cut right away. Calculated from our schematic with the setting at 100 mA, and shown three times slower.'),
         fg('breaker_loop', 'How it decides. The same current signal goes to a fast path and a slow path.'),
         fg('breaker_trips', 'Measured on the breadboard. Our goal was to trip within 10% of the setting, and all three did.'),
         fg('breaker_curve', 'How fast it shuts off. The line is calculated from our schematic and the dots are our oscilloscope readings.'),
         ph('c-breaker-lights', 'Close view of a breadboard with a green LED, a red LED and a transistor', 'The indicator board. Green and red LEDs show whether the breaker has tripped.', 'breaker-lights'),
         ph('c-breaker-both', 'Both breadboards joined by jumper wires', 'Both boards wired together.', 'breaker-both')],
  how=['A household breaker uses a strip that bends as it heats for small overloads, and a magnet for big ones. This one does both jobs with analog circuits alone: no processor and no code.', 'A 2 Ω resistor turns the load current into a small voltage. Op-amps boost it, then two circuits judge it: one acts at once, the other waits.'],
  did=['Drew the circuit schematic. My teammates built the breadboards.', 'Took the test readings with a multimeter and checked them against our 10 written specifications.', 'Resized the load resistors to 100 Ω, 5 W after the first ones overheated.'],
  went=['With the dial at 50, 100 and 150 mA, it tripped at 54, 102 and 148 mA. Our goal was to be within 10%.', 'It stayed on for 10 minutes at 90% of its trip current. After a trip it stayed off until someone pressed reset.', 'Our team timed the trips with an oscilloscope: 1.03 s at 120% of the trip current, 0.22 s at 200%, and 0.4 ms at 300%.'],
  nums=[('Trip current', 'Measured 54, 102 and 148 mA, set to 50, 100 and 150 mA'), ('Delayed trip', 'Measured 1.03 s at 120%, 0.45 s at 150% and 0.22 s at 200%'), ('Instant trip', 'Measured 0.40 ms at 300% and 0.32 ms at 350%. Our limit was 1 ms'), ('Load current', 'Measured 115 mA with 100 Ω at 12 V. Calculated: 116 mA'), ('Voltage lost in the switch', 'Measured 0.21 V at 150 mA. Our limit was 0.5 V'), ('Current left after a trip', 'Measured 37 µA. Our limit was 100 µA'), ('Current sensing', '2 Ω resistor: 100 mA gives 0.2 V'), ('Where the instant trip starts', 'About 2.6 times the setting, calculated (5.04 V against 1.95 V)'), ('Test load', '100 Ω, 5 W, which turns 1.4 W into heat at 12 V')],
  note='Percentages are of the current where it trips. The trip times were read with an oscilloscope.'),

 dict(slug='power-supply-board', title='12 V to 5 V power supply board', when='May to December 2026',
  desc='A switching power supply board designed to turn 12 volts into 5 volts. Turn it around and take it apart. A KiCad and LTspice project by Alex Vu.',
  card='Designed to turn 12 volts into a steady 5 volts, like the charger you plug into a car. Turn it and take it apart.', tag='Personal project', mine='First design, schematic, simulation', result='4.95 V at full load, simulated',
  lead='A small board designed to turn 12 volts into a steady 5 volts, like the charger you plug into a car. I worked out a first version by hand, checked it in simulation and drew the schematic in KiCad.',
  keys=[('When', 'May to December 2026'), ('Designed for', '12 V in, 5 V out at 2 A'), ('Main chip', 'TPS54331D, a switching regulator'), ('Board', '59.2 by 24.5 mm, two layers, 20 parts'), ('Tools', 'KiCad and LTspice')],
  cards=[ph('c-board', 'The power supply board: green circuit board, two green screw terminals, a large black coil and rows of tiny parts', '', clean=True), ph('c-board-chip', '', ''), ph('c-board-open', '', '', clean=True), ph('c-board-out', '', ''), ph('c-board-top', '', '', clean=True)],
  stage=[spin('Drag to turn it, slide to take it apart, zoom in, or tap any part to see what it does. A render made from the board’s own manufacturing files.'),
         fg('buck_waves', 'How it works. Chopping wastes far less power than burning off the extra voltage as heat.'),
         ph('c-board-chip', 'Close render of the small black regulator chip and the parts around it', 'The regulator chip and the small parts that set how it behaves. Render.'),
         ph('c-board-schematic', 'KiCad schematic of the power supply, from the regulator chip to the output', 'The schematic in KiCad. Open it to see all of it.', 'board-schematic'),
         ph('c-board-layout', 'KiCad layout view with red copper, two terminals and the coil in the middle', 'The board layout in KiCad.', 'board-layout'),
         fg('load_step', 'Simulated with a worst-case coil and output capacitors: the output stays between 4.7 and 5.2 V when the load jumps.'),
         ph('c-board-out', 'Close render of the output end: two capacitors, the coil and a green screw terminal', 'The output end: the coil, two capacitors and the 5 V terminal. Render.'),
         ph('c-board-top', 'The board seen straight from above', 'The board from above. Render.', '', True)],
  how=['Most electronics need a steady voltage that is different from their supply. A simple linear regulator doing this job would turn 14 watts into heat at 2 A.', 'This one switches instead. The chip turns the 12 V on and off about 570,000 times a second, and a coil and capacitors smooth the pulses into 5 V.'],
  did=['Worked out a first version by hand at 400 kHz and simulated it in LTspice.', 'Drew the schematic in KiCad, then did the first part placement and routed the power traces.', 'Changed the part values to suit the real chip, which runs at a fixed 570 kHz.', 'Finished the board files and ordered the boards and parts.'],
  went=['For the first version I estimated 50 mV of output ripple by hand. The simulation gave 48.3 mV.', 'The boards and parts are ordered, so it is not built yet. The numbers here come from calculation and simulation, not bench measurements.'],
  nums=[('Coil', '12 µH'), ('Output capacitors', 'Two of 22 µF'), ('Output voltage', '4.95 V at 2 A, simulated'), ('Output ripple', '2.7 mV, simulated with the final parts'), ('Load jump, 0.5 to 2 A', 'Dips 0.19 V with typical parts and is back within 1% in about 0.3 ms, simulated'), ('Start-up', 'About 4 ms, simulated'), ('Efficiency', 'About 92% at full load, calculated'), ('Board', 'Two copper layers, 1.6 mm thick, 46 ground vias')],
  note='Values for the final version of the board. Its simulations ran in ngspice; LTspice was for the first version.'),

 dict(slug='motor-protection-relay', title='Motor protection relay', when='December 2026',
  desc='Overload protection for a small motor on a Texas Instruments LaunchPad. Designed to ignore a normal start and catch a stuck motor. A project by Alex Vu.',
  card='My next step after the team breaker. Designed to shut off an overloaded or stuck motor, but ignore the surge of a normal start.', tag='Solo project', mine='Direction and bench testing', result='Tripped within milliseconds of the math, on simulated current',
  lead='My own next step after the team circuit breaker. It watches a motor’s current and shuts the motor off when it is overloaded. The rules live in software, so settings change without rewiring, and it follows the kind of trip curve that real protection relays use.',
  keys=[('Project', 'Solo, December 2026'), ('My part', 'Direction and bench testing'), ('Runs on', 'Texas Instruments LaunchPad'), ('Firmware', 'ARM assembly, written with AI')],
  cards=[ph('c-relay-bench', 'A red Texas Instruments LaunchPad wired to a breadboard with resistors, a capacitor and an LED', ''), ph('c-relay-launchpad', '', ''), ph('c-relay-parts', '', '')],
  stage=[marked(ph('c-relay-bench', 'A red Texas Instruments LaunchPad wired to a breadboard with resistors, a capacitor and an LED, with six numbered labels', 'My bench test setup.', 'relay-bench'), MARKS),
         rig('Start the motor, then overload it or jam it. This runs the relay’s own trip curve in real time. It is a simulation, not measured data.'),
         fg('relay_loop', 'The full circuit. So far the LaunchPad part has been tested, with simulated current signals.'),
         fg('relay_curve', 'The rule it follows, a standard curve used in real protection relays. Calculated.'),
         ph('c-relay-launchpad', 'Close view of the red LaunchPad board with jumper wires and a USB cable', 'The LaunchPad that runs the relay.'),
         ph('c-relay-parts', 'Close view of the breadboard with resistors, a capacitor and a red LED', 'The test parts: resistors and a capacitor that make the test signal, and the LED that stands in for the motor.')],
  how=['A motor draws a high current for a moment every time it starts, and that is normal. The same current for longer means the motor is stuck.', 'So the relay times the overload. A short surge passes and a lasting one trips it. The higher the current, the sooner it trips.'],
  did=['Directed an AI assistant that wrote the firmware.', 'Built the test circuit and ran six bench tests with simulated current signals.', 'Compared every trip with the time the curve predicts.'],
  went=['It tripped at 1.93 s and 1.05 s, both within a few milliseconds of the calculated times.', 'After a trip it stays off, and it refuses a reset for 60 seconds.', 'It has not run on a real motor yet.'],
  nums=[('Trip curve', 'IEC standard inverse, a rule used in real protection relays'), ('Small overload, 1.5 times', 'About 1.7 s, calculated'), ('Jam, 3.6 times', 'About 0.5 s, calculated'), ('Bench test, 2.05 times', 'Tripped at 1.934 s. Calculated: 1.932 to 1.936 s'), ('Bench test, 3.7 times', 'Tripped at 1.051 s. Calculated: 1.051 to 1.052 s'), ('Very high current', 'A separate instant trip after three high readings in a row'), ('Current sensing', '0.1 Ω resistor and an amplifier of about 10 times'), ('Backup', 'A 1.6 A fuse. On paper, the relay acts before it')],
  note='The two bench tests ran at a slower test setting and were timed by the LaunchPad itself.'),

 dict(slug='op-amp-filter', title='Op-amp filter', when='Spring 2026',
  desc='A high-pass filter built around an LM741 chip, measured from 500 Hz to 500 kHz and compared with the math by Alex Vu.',
  card='A bench study of how a real chip behaves compared with the math. I measured it at ten frequencies and found where it stops keeping up.', tag='Lab project', mine='Built it and measured it', result='Within 4% of the math up to 20 kHz',
  lead='A filter built around an LM741 chip. It boosts fast signals and holds back slow ones. I measured it at ten frequencies to see how closely a real chip follows the math, and where it stops keeping up.',
  keys=[('When', 'Spring 2026'), ('Gain', 'About 6.7 times, calculated'), ('Corner', 'About 10.6 kHz'), ('Tested', '500 Hz to 500 kHz')],
  cards=[ph('c-opamp-bench', 'The op-amp filter on a breadboard, wired to a bench power supply', ''), ph('c-opamp-chip', '', ''), ph('c-opamp-supply', '', '')],
  stage=[ph('c-opamp-bench', 'The op-amp filter on a breadboard, wired to a bench power supply', 'The circuit on the bench.', 'opamp-bench'),
         live('opamp', 'opamp_chart', 'Drag the frequency. Slow signals barely get through and fast ones come out much bigger. Lines are calculated, dots are my ten readings.'), fg('opamp_circuit', 'The circuit: one chip, one capacitor and two resistors.'),
         ph('c-opamp-supply', 'A bench power supply with a color screen', 'The power supply that ran it.', 'opamp-bench')],
  how=['An op-amp is a chip that amplifies signals. Wired with a capacitor and two resistors, it becomes a high-pass filter, which holds back slow signals and boosts fast ones.', 'The corner is where the output reaches about 70% of its full strength.'],
  did=['Built the circuit and measured the output at ten frequencies.', 'Recorded the strength and the delay of the output at each one and compared them with the calculated curve.'],
  went=['Up to 20 kHz, every reading is within 4% of the math.', 'Above that the chip falls behind: about 10% low at 50 kHz and half the expected output at 100 kHz. Most likely the LM741, an older and slower chip, cannot keep up. The math alone does not show that. Measuring does.', 'The generator was set to 0.3 V peak to peak, but the circuit most likely got 0.6 V, because a generator set for a 50 Ω load gives a circuit like this one about twice what it shows. The comparison uses 0.6 V.'],
  nums=[('Parts', 'LM741, 10 nF capacitor, 1.5 kΩ and 10 kΩ resistors'), ('Gain', '10 kΩ ÷ 1.5 kΩ, about 6.7 times'), ('Corner', '1 ÷ (2π × 1.5 kΩ × 10 nF), about 10.6 kHz'), ('Input', '0.6 V peak to peak, most likely (see above)'), ('Strongest reading', '1.30 V RMS at 20 kHz'), ('Related lab', 'Low-pass, high-pass and notch filters on a breadboard')],
  note=''),

 dict(slug='basketball-game', title='Basketball arcade game', when='Fall 2026, team project',
  desc='A tabletop basketball game built by a team of students on a Texas Instruments LaunchPad, with a sensor, a buzzer and a moving defender.',
  card='A tabletop game my team built. A sensor counts baskets while a moving defender gets in the way.', tag='Team, my part', mine='Ideas, materials, wiring guide', result='It works: counts baskets and keeps time',
  lead='A tabletop arcade game for our microprocessor systems class. A sensor counts your baskets while a motorized defender swings in front of the hoop.',
  keys=[('My part', 'Ideas, materials, wiring guide and building'), ('When', 'Fall 2026, team project'), ('Runs on', 'Texas Instruments LaunchPad'), ('Sensor', 'Infrared')],
  cards=[vi('card-game.mp4', 'c-v-game-640.webp', 640, 400, '', ''), ph('c-game-cabinet', '', ''), ph('c-game-inside', '', ''), ph('c-game-finished', '', '')],
  stage=[vi('game-ta.mp4', 'game-ta-poster.webp', 960, 540, 'A teaching assistant plays the game at a classroom bench', 'Our TA playing the game. No sound.'),
         ph('c-game-inside', 'Inside the game: the hoop above, a LaunchPad board and a breadboard below', 'Inside: the LaunchPad, score LEDs, buttons and buzzer, with the servo above the hoop.', 'game-inside'),
         vi('game-test.mp4', 'game-test-poster.webp', 480, 854, 'A groupmate tests the finished game on a table', 'Testing right after we got everything working. Has sound.', True),
         ph('c-game-cabinet', 'The cabinet: a snack box with a small hoop and backboard inside', 'The cabinet, built from a snack box.', 'game-cabinet'),
         ph('c-game-finished', 'The finished game, covered in printed photos', 'The finished game.', 'game-finished'), fg('game_blocks', 'What talks to what.')],
  how=['Press a button to start, then score as many baskets as you can before time runs out.', 'An infrared sensor detects each basket, a buzzer sounds on a score and at the end, and a small motor swings a defender paddle above the hoop to make it harder.'],
  did=['Brainstormed the game idea and gathered the materials.', 'Made the wiring guide for the breadboard.', 'Helped build it with my team. I used AI to help write the code, and my teammates checked and fixed it.'],
  went=['The finished game works: it counts baskets, keeps time and moves the defender.', 'Our teaching assistant had a turn too.'], nums=[], note=''),

 dict(slug='traffic-light-controller', title='Traffic light controller', when='Spring 2026, solo',
  desc='Two sets of traffic lights run by basic logic chips on a breadboard, with no microcontroller. A project by Alex Vu.',
  card='Runs two sets of traffic lights with basic logic chips and no microcontroller.', tag='Solo project', mine='Logic, wiring and testing', result='All ten steps worked as designed',
  lead='Two sets of lights for a two-way intersection, run by basic logic chips on a breadboard with no microcontroller. It steps through ten stages at about once a second, so every change is easy to see.',
  keys=[('When', 'Spring 2026, solo project'), ('Memory', '4 flip-flops'), ('Logic', '1 XOR gate and 7 AND gates'), ('Speed', 'About 1 step per second')],
  cards=[vi('card-lights.mp4', 'c-v-lights-640.webp', 640, 400, '', ''), ph('c-lights-close', '', ''), ph('c-lights-photo', '', '')],
  stage=[vi('traffic-light.mp4', 'lights-poster.webp', 720, 1014, 'The breadboard stepping through its light cycle', 'The finished build running at about one step a second. No sound.'),
         live('lights', 'light_cycle', 'The same ten steps as the breadboard, drawn as a crossing. Drag to any step or let it run.'),
         fg('light_cycle', 'The full cycle, and the loop of chips that runs it.'),
         ph('c-lights-photo', 'The breadboard with its jumper wires and a column of green, yellow and red LEDs', 'The breadboard, with the lights on the right.', 'lights-photo')],
  how=['Four flip-flops remember where the lights are in the cycle. A few gates work out the next step and which lights to turn on.', 'If the circuit ever powers up in one of the unused combinations, it returns to the normal cycle by itself within one clock tick.'],
  did=['Worked out the logic by hand with Boolean algebra and Karnaugh maps.', 'Reduced it to four flip-flops, one XOR gate and seven AND gates.', 'Wired it on a breadboard and ran it at about 1 Hz.'],
  went=['Every light behaved as designed.'], nums=[('Steps', '10 of the 16 combinations four flip-flops can hold'), ('Each road', 'Green for 4 steps, yellow for 1, red for 5'), ('Clock', 'About 1 Hz')], note=''),
]
BY = {p['slug']: p for p in PROJECTS}
link = lambda k, t, up='': f'<a href="{up}projects/{k}.html" data-open="{k}">{t}</a>'


# ---------------------------------------------------------------- page shell
def head(title, desc, up, slug='', kind='website', extra='', share='share.jpg'):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#f6f7f9">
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
<link rel="preload" href="{up}assets/fonts/space-grotesk-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/space-grotesk-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/css/site.css">
{extra}<script>document.documentElement.className="js"</script>
<script src="{up}assets/js/site.js" defer></script>
</head>
'''


def header(up, home):
    h = '' if home else up + 'index.html'
    return (f'<body>\n<a class="skip" href="#main">Skip to content</a>\n<header class="top"><div class="wrap"><a class="me" href="{"#top" if home else h}">Alex Vu</a>'
            f'<nav aria-label="Main"><a href="{h}#projects">Projects</a><a href="{h}#experience">Experience</a><a href="{h}#skills">Skills</a><a href="{h}#contact">Contact</a></nav></div></header>\n')


def contact(up=''):
    return f'''<section class="contact" id="contact" aria-labelledby="contact-h"><div class="wrap">
<div><h2 id="contact-h">Get in touch</h2></div>
<div class="acts"><a class="btn" href="mailto:{MAIL}" data-mail>{MAIL}</a><a class="btn line" href="{up}{CV}">Resume</a><a class="btn line" href="{LI}" rel="noopener">LinkedIn</a><a class="btn line" href="{GH}" rel="noopener">GitHub</a></div>
</div></section>
<footer class="wrap foot"><span>© 2026 Alex Vu</span><a href="#top">Back to top</a></footer>
</body>
</html>
'''


# ---------------------------------------------------------------- one project, shown over the home page or as its own page
def project_body(p, up):
    n = len(p['stage']); lst = lambda x: '<ul>' + ''.join(f'<li>{e(i)}</li>' for i in x) + '</ul>'; par = lambda x: ''.join(f'<p>{e(i)}</p>' for i in x)
    nums = ''
    if p['nums']: nums = f'<details class="nums"><summary>The numbers</summary><table><tbody>' + ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in p['nums']) + '</tbody></table>' + (f'<p>{e(p["note"])}</p>' if p['note'] else '') + '</details>'
    return f'''<article class="proj" data-slug="{p["slug"]}">
<div class="lead"><h1 tabindex="-1">{e(p["title"])}</h1><p>{e(p["lead"])}</p>{keys(p["keys"])}</div>
<div class="stage" data-stage><ul class="frames">{"".join(frame(s, i, up) for i, s in enumerate(p["stage"]))}</ul></div>
<div class="cols"><section><h2>How it works</h2>{par(p["how"])}</section><section><h2>What I did</h2>{lst(p["did"])}</section><section><h2>How it went</h2>{par(p["went"])}</section></div>
{nums}
</article>'''


def project(i):
    p = PROJECTS[i]; a, b = PROJECTS[i - 1], PROJECTS[(i + 1) % len(PROJECTS)]
    out = head(p['title'] + ', Alex Vu', p['desc'], '../', f'projects/{p["slug"]}.html', 'article', share=f'share-{p["slug"]}.jpg' if os.path.exists(f'{ROOT}/assets/img/share-{p["slug"]}.jpg') else 'share.jpg') + header('../', False)
    out += f'''<main id="main" class="page wrap"><span id="top"></span>
<a class="back" href="../index.html#projects">{LEFT} All projects</a>
{project_body(p, "../")}
<nav class="pn" aria-label="Other projects"><a href="{a["slug"]}.html"><span>Previous</span>{e(a["title"])}</a><a href="{b["slug"]}.html"><span>Next</span>{e(b["title"])}</a></nav>
</main>
''' + contact('../')
    open(f'{ROOT}/projects/{p["slug"]}.html', 'w').write(glue(out))


# ---------------------------------------------------------------- home
def card(p):
    return f'''<li class="card"><div class="pic" data-cycle>{"".join(slide(s, i) for i, s in enumerate(p["cards"]))}</div>
<div class="txt"><h3>{link(p["slug"], e(p["title"]))}</h3><p>{e(p["card"])}</p><div class="mine"><p><span>{e(p.get("tag", "My part"))}</span> {e(p["mine"])}</p><p><span>Result</span> {e(p["result"])}</p></div></div></li>
'''


TRIP = [('fair', 'The entrance to the convention’s STEM and career fair, under a wide welcome banner', 1),
        ('suits', 'Two students in dark suits and ties at a hotel breakfast counter', 0),
        ('circle', 'A tall white stone monument lit up at night, with city buildings around it', 0),
        ('ti', 'A printed card that says You’re invited to the Texas Instruments Hospitality Suite, Thursday, October 29', 0),
        ('rockets', 'A silver model rocket on a table beside a sign that says Starship', 0),
        ('bold', 'A long convention hall with a dark blue wall that says STEM for the Bold', 0),
        ('unicorn', 'A person in an inflatable white and pink unicorn costume, standing above the crowd', 0)]


def trip():
    li = ''.join(f'<li{" class=wide" if wide else ""}><a href="assets/img/shpe-{n}-full.webp" data-zoom="">{img("shpe-" + n, alt, "(min-width:900px) 580px, 100vw" if wide else "(min-width:900px) 290px, 50vw")}</a></li>' for n, alt, wide in TRIP)
    return f'<details class="trip"><summary>Photos from the convention</summary><p>Indianapolis, October 28 to 31, 2026. I met a lot of people and had a lot of fun, with plenty of professional development in between. It ran through Halloween, which explains the unicorn.</p><ul>{li}</ul></details>'


def home():
    person = json.dumps({"@context": "https://schema.org", "@type": "Person", "name": "Alex Vu", "url": URL, "email": MAIL, "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Houston"}, "knowsAbout": ["Power systems", "Circuit protection", "Power electronics", "Digital logic"], "sameAs": [LI, GH]})
    ws = widths('board')
    out = head('Alex Vu, electrical engineering student, University of Houston',
               'Electrical engineering student at the University of Houston. Power systems, circuit design, simulation and bench testing.', '',
               extra=f'<link rel="preload" as="image" href="assets/img/board-{ws[-1]}.webp" imagesrcset="{", ".join(f"assets/img/board-{w}.webp {w}w" for w in ws)}" imagesizes="(min-width:900px) 680px, 100vw" fetchpriority="high">\n<script type="application/ld+json">{person}</script>\n')
    out += header('', True)
    sk = [('Board design in KiCad, simulation in LTspice', [('power-supply-board', 'Power supply board')]), ('Overcurrent protection', [('circuit-breaker', 'Circuit breaker'), ('motor-protection-relay', 'Motor relay')]),
          ('Microcontroller wiring and testing', [('motor-protection-relay', 'Motor relay'), ('basketball-game', 'Basketball game')]), ('Op-amp circuits', [('circuit-breaker', 'Circuit breaker'), ('op-amp-filter', 'Op-amp filter')]),
          ('Bench testing with a multimeter or oscilloscope', [('op-amp-filter', 'Op-amp filter'), ('circuit-breaker', 'Circuit breaker')]), ('Digital logic', [('traffic-light-controller', 'Traffic light controller')]),
          ('CAD', 'Fusion 360, Inventor, AutoCAD'), ('Programming', 'C, MATLAB, a little Python'), ('Also', 'Soldering, Excel')]
    skills = ''.join(f'<li><h3>{e(a)}</h3><p>{e(b) if isinstance(b, str) else " ".join(link(k, e(t)) for k, t in b)}</p></li>' for a, b in sk)
    out += f'''<main id="main">
<section class="hero" id="top" aria-label="Introduction"><div class="wrap">
<div class="hello"><h1>Alex Vu</h1>
<p>I’m an electrical engineering student at the University of Houston, and power systems are what I’m into. I like building circuits that control and protect power, then testing them to see if the math holds up.</p>
<div class="acts"><a class="btn" href="{CV}">Resume</a><a class="btn line" href="mailto:{MAIL}" data-mail>Email</a><a class="btn line" href="{LI}" rel="noopener">LinkedIn</a><a class="btn line" href="{GH}" rel="noopener">GitHub</a></div></div>
<figure class="board"><div class="spin" data-spin="assets/spin/" data-n="{SPIN["spin"]}" data-m="0"><div class="turn">{img("board", "The power supply board Alex designed: a green circuit board with two green screw terminals, a large black coil and rows of tiny parts", "(min-width:900px) 680px, 100vw", "", "eager")}</div></div>
<figcaption><span class="drag">Drag to turn it, or tap a part. </span>{link("power-supply-board", "My 12 V to 5 V power board")}</figcaption></figure>
<dl class="facts"><div><dt>GPA to Fall 2026</dt><dd>3.65</dd></div><div><dt>Dean’s List</dt><dd>Fall 2024–Spring 2026</dd></div><div><dt>Graduating</dt><dd>May 2028</dd></div></dl>
</div></section>

<section class="sec wrap" id="projects" aria-labelledby="projects-h">
<div class="hd"><h2 id="projects-h">Projects</h2><p>Open any one for more pictures, video and detail.</p><button type="button" class="btn line sm" data-pause hidden>Pause pictures</button></div>
<ul class="cards">
{"".join(card(p) for p in PROJECTS)}</ul>
</section>

<section class="sec wrap" id="experience" aria-labelledby="exp-h">
<h2 id="exp-h">Experience</h2>
<ul class="rows">
<li><img src="assets/img/logo-refined-sight.webp" width="150" height="150" alt="" loading="lazy"><div><h3>Optometric Technician</h3><p class="at">Refined Sight, Missouri City, TX<br>Dec 2024 to present</p></div><p>I run pre-exam eye tests for 8 or more patients a day, use and calibrate the diagnostic equipment, and flag anything unusual in the patient’s record before the doctor sees it.</p></li>
<li><i aria-hidden="true">UH</i><div><h3>Peer Tutor</h3><p class="at">University of Houston classmates<br>Since freshman year</p></div><p>I tutor 3 to 5 students every year in math, physics and circuits. For the digital logic labs I gave students a wiring guide that, by my estimate, let them finish about 30 to 50% faster, and built small sites that teach logic gates and chip pins.</p></li>
<li><i aria-hidden="true">SPD</i><div><h3>Co-Founder and Technician</h3><p class="at">Sienna Pro Detail, Houston, TX<br>Sep 2020 to Mar 2022</p></div><p>I co-founded and ran a small car detailing business, with scheduling and inventory systems that supported 3 or more vehicles a week, and handled customers and daily operations.</p></li>
</ul>
<ul class="orgs">
<li><img src="assets/img/logo-shpe-uh.webp" width="150" height="150" alt="" loading="lazy"><div><h3>SHPE at the University of Houston</h3><p>Member of the Society of Hispanic Professional Engineers, and on its MemberSHPE committee. I help set up chapter events, and I went to the 2026 SHPE National Convention in Indianapolis.</p></div>{trip()}</li>
<li><img src="assets/img/logo-aiche-uh.webp" width="150" height="150" alt="" loading="lazy"><div><h3>AIChE at the University of Houston</h3><p>Member of the American Institute of Chemical Engineers student chapter, and a regular at its events.</p></div></li>
</ul>
</section>

<section class="sec wrap" id="skills" aria-labelledby="skills-h">
<h2 id="skills-h">Skills, and where I used them</h2>
<ul class="skills">{skills}</ul>
</section>

<section class="sec wrap about" id="about" aria-labelledby="about-h">
{img("headshot", "Alex Vu in a black suit and tie", "13rem")}
<div><h2 id="about-h">About me</h2>
<p>Outside of engineering, I like the gym and bouldering.</p>
<h3>My classes in Spring 2027</h3>
<ul><li>Automatic Control Systems, with the lab</li><li>Circuits and Systems</li><li>Applied Electricity and Magnetism</li><li>Numerical Methods</li></ul></div>
</section>
</main>
''' + contact()
    open(ROOT + '/index.html', 'w').write(glue(out))


if __name__ == '__main__':
    home()
    for i in range(len(PROJECTS)): project(i)
    open(ROOT + '/404.html', 'w').write(head('Page not found, Alex Vu', 'This page does not exist.', '/', '404.html').replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">')
        + '<body><main class="wrap lost"><h1>Open circuit</h1><p>There is no page at this address. The link may be old or mistyped.</p><a class="btn" href="/">Go to the home page</a></main></body></html>\n')
    open(ROOT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{URL}{u}</loc></url>\n' for u in [''] + [f'projects/{p["slug"]}.html' for p in PROJECTS]) + '</urlset>\n')
    open(ROOT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n')
    open(ROOT + '/.nojekyll', 'w').write('')
    print('pages written')
