"""assets/spin/parts.json: where each part sits on the board (mm, from the pick and place file and the 3D models) and what it does, in plain words."""
import csv, json, math, os, sys
import numpy as np
from notes import NOTE, SHAPE
if __name__ == '__main__':
    place, models = sys.argv[1:3]; out = []
    for q in csv.DictReader(open(place)):
        r = q['Ref']; x, y, a = float(q['PosX']) - 132.2, float(q['PosY']) + 99.75, math.radians(float(q['Rot'])); z = np.load(f'{models}/{SHAPE[r]}.npz'); V = np.vstack([z[k] for k in z if k.startswith('v')]); (x0, y0, _), (x1, y1, h) = V.min(0), V.max(0)
        c = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u in (x0, x1) for v in (y0, y1)]; X, Y = zip(*c); out.append([r, *(round(float(n), 2) for n in (min(X), max(X), min(Y), max(Y), h)), *NOTE[r]])
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/spin/parts.json'); json.dump(out, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print(len(out), 'parts')
