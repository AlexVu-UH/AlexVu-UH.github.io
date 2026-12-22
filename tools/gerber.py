"""Turn a KiCad Gerber X2 set into plain vector data (per net, per part).
Usage: python3 tools/gerber.py FOLDER   (needs the shapely package). Writes tools/render/board.json."""
import glob, os, re, json, math, sys
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

SRC = glob.glob(os.path.join(sys.argv[1], '*.GTL'))[0][:-3]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'render', 'board.json')
R = 20  # arc resolution


def parse(path):
    txt = open(path).read()
    aps, objs = {}, []
    net = comp = pin = None
    pol = 'D'; cur = None; x = y = 0.0; mode = 1; region = False; contour = []; contours = []
    # split into extended (%...%) and word commands
    toks = re.findall(r'%[^%]*%|[^%*]+\*', txt)
    for t in toks:
        t = t.strip()
        if t.startswith('%'):
            for c in t.strip('%').split('*'):
                c = c.strip()
                if c.startswith('ADD'):
                    m = re.match(r'ADD(\d+)([A-Za-z_][\w]*),?(.*)', c)
                    aps[int(m[1])] = (m[2], [float(v) for v in m[3].split('X')] if m[3] else [])
                elif c.startswith('TO.N,'): net = c[5:].split(',')[0]
                elif c.startswith('TO.C,'): comp = c[5:]
                elif c.startswith('TO.P,'):
                    p = c[5:].split(','); comp, pin = p[0], p[1]
                elif c == 'TD': net = comp = pin = None
                elif c.startswith('TD.N'): net = None
                elif c.startswith('TD.C'): comp = None
                elif c.startswith('TD.P'): comp = pin = None
                elif c.startswith('LP'): pol = c[2]
            continue
        c = t.rstrip('*')
        if c.startswith('G04'): continue
        if c == 'G36': region = True; contours = []; contour = []; continue
        if c == 'G37':
            if len(contour) > 2: contours.append(contour)
            for ct in contours:
                g = Polygon(ct).buffer(0)
                objs.append(dict(g=g, net=net, comp=comp, pin=pin, pol=pol, kind='region'))
            region = False; continue
        m = re.match(r'(?:G0?([123]))?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(?:D0?(\d+))?$', c)
        if not m: continue
        if m[1]: mode = int(m[1])
        d = int(m[6]) if m[6] else None
        if d and d >= 10: cur = d; continue
        if not (m[2] or m[3] or d): continue
        nx = float(m[2]) / 1e6 if m[2] else x
        ny = float(m[3]) / 1e6 if m[3] else y
        if d == 2:
            if region:
                if len(contour) > 2: contours.append(contour)
                contour = [(nx, ny)]
        elif d == 1:
            if mode == 1: pts = [(x, y), (nx, ny)]
            else:
                i = float(m[4] or 0) / 1e6; j = float(m[5] or 0) / 1e6
                cx, cy = x + i, y + j; r = math.hypot(i, j)
                a0 = math.atan2(y - cy, x - cx); a1 = math.atan2(ny - cy, nx - cx)
                if mode == 2 and a1 >= a0 - 1e-9: a1 -= 2 * math.pi
                if mode == 3 and a1 <= a0 + 1e-9: a1 += 2 * math.pi
                n = max(4, int(abs(a1 - a0) / (math.pi / 24)))
                pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
            if region: contour += pts[1:]
            else:
                w = aps[cur][1][0]
                g = LineString(pts).buffer(w / 2, quad_segs=6) if pts[0] != pts[-1] or len(pts) > 2 else Point(pts[0]).buffer(w / 2, quad_segs=8)
                objs.append(dict(g=g, net=net, comp=comp, pin=pin, pol=pol, kind='line', w=w))
        elif d == 3:
            n, p = aps[cur]
            if n == 'C': g = Point(0, 0).buffer(p[0] / 2, quad_segs=12)
            elif n == 'R': g = box(-p[0] / 2, -p[1] / 2, p[0] / 2, p[1] / 2)
            elif n == 'O':
                w, h = p[0], p[1]; r = min(w, h) / 2
                g = LineString([(-(w / 2 - r), -(h / 2 - r)), (w / 2 - r, h / 2 - r)]).buffer(r)
            elif n == 'RoundRect':
                r = p[0]; pts = list(zip(p[1:9:2], p[2:10:2])); g = Polygon(pts).convex_hull.buffer(r, quad_segs=6)
            else:
                print('unknown aperture', n, p, file=sys.stderr); g = Point(0, 0).buffer(.2)
            objs.append(dict(g=affinity.translate(g, nx, ny), net=net, comp=comp, pin=pin, pol=pol, kind='flash', at=(nx, ny)))
        x, y = nx, ny
    return objs


top, bot = parse(SRC + 'GTL'), parse(SRC + 'GBL')
silk, mask, bmask, bsilk = parse(SRC + 'GTO'), parse(SRC + 'GTS'), parse(SRC + 'GBS'), parse(SRC + 'GBO')
gko = parse(SRC + 'GKO')
outline = unary_union([o['g'] for o in gko]).convex_hull.buffer(-0.05, join_style=2)
X0, Y0, X1, Y1 = outline.bounds
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
drills = []; tool = None; dia = {}
for l in open(SRC + 'DRL'):
    l = l.strip()
    m = re.match(r'T(\d+)C([\d.]+)', l)
    if m: dia[m[1]] = float(m[2]); continue
    m = re.match(r'T(\d+)$', l)
    if m: tool = m[1]; continue
    m = re.match(r'X(-?[\d.]+)Y(-?[\d.]+)', l)
    if m: drills.append((float(m[1]), float(m[2]), dia[tool]))
holes = unary_union([Point(a, b).buffer(d / 2, quad_segs=6 if d < 1 else 12) for a, b, d in drills])


def merge(objs):
    g = None; acc = []
    for o in objs:
        if o['pol'] == 'D': acc.append(o['g'])
        else: g = unary_union(acc); acc = [g.difference(o['g'])]
    return unary_union(acc)


def nets(objs):
    d = defaultdict(list)
    for o in objs:
        if o['g'].is_empty: continue
        d[o['net']].append(o['g'])
    return {k: unary_union(v).difference(holes) for k, v in d.items()}


def enc(g, tol=0.012):
    """-> [[ring, ring...], ...] with int coords in 1/100 mm, centred on the board, y up."""
    g = g.simplify(tol)
    if g.is_empty: return []
    polys = list(g.geoms) if isinstance(g, MultiPolygon) or g.geom_type == 'GeometryCollection' else [g]
    out = []
    for p in polys:
        if p.geom_type != 'Polygon' or p.area < 0.004: continue
        rings = []
        for r in [p.exterior] + [i for i in p.interiors if Polygon(i).area > 0.01]:
            flat = []
            for a, b in list(r.coords)[:-1]: flat += [round((a - CX) * 100), round((b - CY) * 100)]
            rings.append(flat)
        out.append(rings)
    return out


tn, bn = nets(top), nets(bot)
print('board %.2f x %.2f mm' % (X1 - X0, Y1 - Y0), 'drills', len(drills), 'vias', sum(d < 1 for *_, d in drills))
print('top nets', {k: round(v.area, 1) for k, v in tn.items()})
print('bottom nets', {k: round(v.area, 1) for k, v in bn.items()})
parts = defaultdict(list)
for o in top:
    if o['kind'] == 'flash' and o['comp']:
        b = o['g'].bounds
        parts[o['comp']].append(dict(pin=o['pin'], net=o['net'], x=round(o['at'][0] - CX, 3), y=round(o['at'][1] - CY, 3), w=round(b[2] - b[0], 3), h=round(b[3] - b[1], 3)))
print(len(parts), 'parts')
for k, v in sorted(parts.items()): print(k, [(p['pin'], p['net'], p['x'], p['y'], p['w'], p['h']) for p in v])
mk = merge(mask); bmk = merge(bmask)
data = dict(
    size=[round(X1 - X0, 2), round(Y1 - Y0, 2)],
    top={(k or 'none'): enc(v) for k, v in tn.items()},
    bottom={(k or 'none'): enc(v) for k, v in bn.items()},
    silk=enc(merge(silk).intersection(outline).difference(mk), 0.01),
    mask=enc(outline.difference(mk).difference(holes)),
    bmask=enc(outline.difference(bmk).difference(holes)),
    relief=enc(unary_union(list(tn.values())).intersection(outline.difference(mk).difference(holes)), .02),
    pads=enc(unary_union([o['g'] for o in top if o['kind'] == 'flash']).intersection(mk).difference(holes)),
    core=enc(outline.difference(holes)),
    holes=[[round((a - CX) * 100), round((b - CY) * 100), round(d * 100)] for a, b, d in drills],
    parts=parts)
s = json.dumps(data, separators=(',', ':'))
open(OUT, 'w').write(s)
import gzip
print('json', len(s), 'gz', len(gzip.compress(s.encode())))
