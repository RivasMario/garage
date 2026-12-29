"""Engine bay of the 2015 Yaris as placed on a phone scan of the car, and wiring that follows it and stays inside the body.

The bay scan was scaled to a 230 mm battery and laid on the outside scan by the hood opening and core support. Places are good to about 5 cm,
heights to about 8 cm. What the scan does not show (block, transaxle, oil filter, plugs) keeps its old shape and moved with the engine.
Same units and axes as measured.py.
"""
import math

from kinger import bez, curve, sheet, span
from measured import DROP, HOOD, NOSE_C, NOSE_M, NOSE_S, PLAN, RAIL, ROOF, TAIL_C, TAIL_M, TAIL_S, WIDTH, side

ENGINE = 2.2                                                                    # how much further forward the engine sits than first drawn
ALONG = curve((-6.9, -6.9), (-4.4, -2.8), (-3.7, -1.2), (-1.6, .6), (0, 2.2), (2.3, 4.45), (5.0, 5.25), (6.2, 6.2))
MOVED = [((4.4, 7.6, 2.2), (2.65, 7.95, 1.7)), ((5.4, 7.6, 2.2), (4.35, 7.95, 1.75)), ((5.6, 7.2, -.35), (5.55, 7.45, 2.5)), ((-5.6, 7.4, -1.65), (-5.3, 7.3, 2.3)),
         ((3.2, 7.4, -2.5), (3.45, 7.6, .9))]


def inside(p, d=.45):
    """Keeps a point under the skin of the car."""
    x, y, z = p
    s, a = math.copysign(1, x), abs(x)
    if z > -1.9:
        if y > 6:
            y = min(y, HOOD(z) - DROP(z) * (a / 7) ** 2.2 - .75)
    elif z < -10:
        y = min(y, RAIL(z) + (ROOF(z) - RAIL(z)) * max(0, 1 - (a / (WIDTH(RAIL(z)))) ** 2.5) - .32)
    elif a > 5:
        y = min(y, RAIL(z) - .35)
    a = min(a, WIDTH(y) + PLAN(z) - d)
    for start, mid, power, f in ((TAIL_S, TAIL_C, TAIL_M, -1), (NOSE_S, NOSE_C, NOSE_M, 1)):
        z0 = start(y)
        if (z - z0) * f > 0:
            w, m, deep = side(z0, y)[0] - d, power(y), abs(mid(y) - z0) - d
            a = min(a, w * .97)
            z = z0 + f * min(abs(z - z0), deep * (1 - (a / w) ** m) ** (1 / m))
    return s * a, y, z


def place(p, d=.45):
    """Where a point of the first drawing is now, at least `d` under the skin."""
    x, y, z = p
    if z > -6.9 and y > 3.4 and abs(x) < 7:
        near = [(math.exp(-(math.dist(p, a) / .9) ** 2), a, b) for a, b in MOVED]
        n = (x, y, ALONG(z))
        total = max(1.0, sum(w for w, _, _ in near))
        x, y, z = (n[i] + sum(w * (b[i] - (a[0], a[1], ALONG(a[2]))[i]) for w, a, b in near) / total for i in range(3))
    return inside((x, y, z), d)


def follow(part):
    """Tubes of this part bend along with `place`; boxes and discs move as a whole."""
    tube, cyl, boxes = part.tube, part.cyl, {k: getattr(part, k) for k in ('box', 'bevel_box')}
    busy = []

    def bent(pts, r, mat, segs=12):
        out = []
        for a, b in zip(pts, pts[1:]):
            n = max(1, math.ceil(math.dist(a, b) / .7))
            out += [place(tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))) for k in range(n)]
        out.append(place(pts[-1]))
        keep = [out[0]]
        for i in range(1, len(out) - 1):                                        # drop points that lie on the way
            a, b, c = keep[-1], out[i], out[i + 1]
            u, v = [b[k] - a[k] for k in range(3)], [c[k] - b[k] for k in range(3)]
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu > .05 and lv > 1e-6 and sum(p * q for p, q in zip(u, v)) < .9985 * lu * lv:
                keep.append(b)
        busy.append(1)
        tube(keep + [out[-1]], r, mat, segs=segs)
        busy.pop()

    def shift(a, b):
        c = tuple((a[i] + b[i]) / 2 for i in range(3))
        d = [q - p for p, q in zip(c, place(c, 1.0))]
        return [tuple(p[i] + d[i] for i in range(3)) for p in (a, b)]

    def disc(a, b, *r, **k):
        cyl(*((a, b) if busy else shift(a, b)), *r, **k)
    part.tube, part.cyl = bent, disc
    for name, f in boxes.items():
        setattr(part, name, lambda x0, y0, z0, x1, y1, z1, *r, f=f: (lambda q: f(*q[0], *q[1], *r))(shift((x0, y0, z0), (x1, y1, z1))))
    return part


def bay(sc, m):
    grey = sc.mat('bay_grey', (.17, .175, .185, 1.0), 0, .62)
    parts = {p.name: p for p in sc.parts}

    def new(name):
        parts[name].prims.clear()
        return parts[name]
    e = ENGINE
    up = lambda p: (0, 1, 0)

    # Engine: block and head, black cover with its four coil hollows, plastic intake runners in front
    en = new('engine_1nzfe')
    en.bevel_box(-3.45, 3.6, e - 1.45, .75, 6.9, e + 1.3, .18, m['alum'])
    en.bevel_box(-3.40, 6.85, e - 1.2, .75, 7.45, e + 1.1, .14, m['alum'])
    cover = lambda x, t: (x, 8.02 - .35 * max(0, t - .72) ** 1.5 * 4 - .20 * sum(math.exp(-(((x - cx) / .30) ** 2 + ((t - .13) / .13) ** 2)) for cx in (-2.8, -1.93, -1.06, -.19)), 2.0 + 1.75 * t)
    sheet(en, span(-3.45, .9, .1), 0, 1, 26, cover, grey, m['trim'], .35, up)
    en.bevel_box(-1.7, 7.96, 2.50, -.4, 8.03, 2.60, .02, m['trim'])
    for cx in (-2.55, -1.55, -.55, .42):
        run = [bez((cx - .1, 7.62, 3.55), (cx, 7.75, 4.75), (cx + .05, 6.0, 4.62), t / 9) for t in range(10)]
        en.tube(run, .33, grey, segs=16)
    en.bevel_box(-3.0, 5.3, 3.9, .9, 6.3, 4.75, .22, grey)
    en.cyl((.9, 6.7, 4.2), (1.45, 6.75, 4.2), .42, .42, m['alum'], segs=20)      # throttle body

    dx = lambda i: -2.8 + .87 * i
    co, sp = new('ignition_coils'), new('spark_plugs')
    for i in range(4):
        co.bevel_box(dx(i) - .22, 7.40, e - .42, dx(i) + .22, 7.66, e + .40, .05, m['trim'])
        co.cyl((dx(i), 6.5, e), (dx(i), 7.45, e), .12, .12, m['trim'], segs=10)
        sp.cyl((dx(i), 5.9, e), (dx(i), 6.7, e), .08, .08, m['white'], segs=8)
    cap = new('oil_fill_cap')
    cap.cyl((-2.8, 7.6, 2.62), (-2.8, 8.16, 2.62), .27, .27, m['trim'], segs=24)
    cap.cyl((-2.8, 8.16, 2.62), (-2.8, 8.20, 2.62), .22, .20, m['blue'], segs=24)
    cap.bevel_box(-3.0, 8.18, 2.57, -2.6, 8.27, 2.67, .02, m['trim'])
    stick = new('oil_dipstick')
    stick.tube([(-2.05, 4.6, 3.6), (-2.05, 6.9, 4.02), (-2.05, 7.75, 3.98)], .05, m['steel'], segs=8)
    stick.tube([(-2.05 + .14 * math.sin(k * math.pi / 8), 7.88 - .15 * math.cos(k * math.pi / 8), 3.98) for k in range(17)], .05, m['yellow'], segs=8)

    pan = new('oil_pan')
    pan.bevel_box(-3.4, 2.55, e - 1.4, .4, 3.65, e + 1.4, .14, m['frame'])
    d = new('oil_drain_plug')
    d.cyl((-1.5, 2.40, e - .6), (-1.5, 2.60, e - .6), .13, .13, m['steel'], segs=6)
    of = new('oil_filter')
    of.cyl((-2.2, 2.7, e + 1.75), (-2.2, 3.7, e + 1.75), .38, .38, m['blue'], segs=22)
    tr = new('trans_u340e')
    tr.bevel_box(.8, 2.9, e - 1.6, 3.7, 6.2, e + 1.3, .3, m['alum'])
    tr.cyl((3.7, 4.6, e - .1), (4.0, 4.6, e - .1), 1.15, 1.0, m['alum'], segs=24)
    d = new('trans_drain_plug')
    d.cyl((2.1, 2.75, e - .3), (2.1, 2.95, e - .3), .14, .14, m['steel'], segs=6)
    d = new('trans_dipstick')
    d.tube([(1.9, 5.8, 3.2), (1.7, 7.3, 3.3)], .07, m['steel'], segs=8)
    d.cyl((1.7, 7.3, 3.3), (1.7, 7.6, 3.3), .13, .15, m['red'], segs=12)

    # Air cleaner behind the engine; intake box, bellows and throttle hose in front of the battery
    air = new('engine_air_filter')
    air.bevel_box(-3.7, 7.1, .85, .1, 8.35, 1.92, .16, m['trim'])
    air.bevel_box(-3.75, 8.02, .80, .15, 8.14, 1.97, .04, grey)
    for x in (-3.0, -.6):
        air.bevel_box(x - .14, 7.85, 1.95, x + .14, 8.25, 2.03, .03, m['steel'])
    air.bevel_box(3.0, 5.6, 3.15, 4.65, 7.05, 4.35, .16, grey)
    hose = [bez((3.05, 6.75, 3.85), (2.3, 6.95, 4.0), (1.45, 6.75, 4.2), t / 10) for t in range(11)]
    air.tube(hose, .33, m['trim'], segs=18)
    for a, b in zip(hose[1:-1], hose[2:]):
        air.cyl(a, tuple(a[i] + (b[i] - a[i]) * .4 for i in range(3)), .41, .41, m['tire'], segs=18)

    # Battery with hold-down bar, positive terminal inboard, negative at the fender
    bat = new('battery')
    bat.bevel_box(2.5, 5.55, 1.45, 4.8, 7.55, 3.05, .08, m['trim'])
    bat.box(3.55, 7.55, 1.95, 4.7, 7.57, 2.2, m['white'])
    bat.box(2.6, 7.55, 1.95, 3.35, 7.57, 2.2, m['white'])
    bat.bevel_box(3.38, 7.52, 1.35, 3.62, 7.68, 3.12, .04, m['frame'])
    bat.bevel_box(2.38, 7.50, 1.42, 2.95, 7.95, 1.95, .08, m['red'])
    bat.cyl((4.35, 7.55, 1.75), (4.35, 7.80, 1.75), .13, .12, m['steel'], segs=14)
    bat.bevel_box(2.4, 5.35, 1.35, 4.9, 5.6, 3.15, .05, m['frame'])
    neg = new('battery_neg_cable')
    neg.cyl((4.35, 7.62, 1.75), (4.35, 7.78, 1.75), .21, .21, m['steel'], segs=16)
    neg.bevel_box(4.22, 7.62, 1.36, 4.48, 7.78, 1.62, .03, m['steel'])
    neg.tube([(4.35, 7.70, 1.40), (4.8, 7.72, 1.10), (5.5, 7.4, 1.0), (6.2, 6.7, 1.1)], .09, m['tire'], segs=10)

    # Brake master cylinder: reservoir just ahead of the cowl
    mc = new('brake_master')
    mc.cyl((3.45, 7.0, -1.5), (3.45, 7.0, -.55), 1.05, 1.05, m['trim'], segs=26)
    mc.cyl((3.45, 6.95, -.55), (3.45, 6.95, 1.1), .28, .28, m['alum'], segs=16)
    mc.bevel_box(3.1, 7.15, .15, 3.8, 7.75, 1.3, .10, m['white'])
    mc.cyl((3.45, 7.75, .95), (3.45, 8.02, .95), .27, .27, m['white'], segs=22)

    res = new('coolant_reservoir')
    res.bevel_box(-5.2, 5.2, 2.95, -4.0, 6.9, 3.95, .16, m['white'])
    res.cyl((-4.5, 6.9, 3.4), (-4.5, 7.25, 3.4), .42, .42, m['trim'], segs=24)

    rad = new('radiator')
    rad.box(-3.7, 2.9, 5.25, 3.7, 6.5, 5.55, m['alum'])
    rad.bevel_box(-3.8, 6.45, 5.2, 3.8, 6.75, 5.6, .06, m['trim'])
    rad.tube([(-2.9, 6.5, 5.2), (-2.6, 6.8, 4.95), (-1.4, 6.9, 4.9), (1.0, 6.4, 4.75), (1.3, 6.0, 3.4)], .17, m['tire'], segs=12)

    ex = new('exhaust_system')
    ex.bevel_box(-3.2, 5.0, e - 2.05, .5, 6.3, e - 1.45, .15, m['exhaust'])
    ex.tube([(-1.35, 5.2, e - 1.8), (-.6, 2.6, -1.6), (0, 2.1, -5), (0, 2.1, -21.6), (-3.8, 2.3, -26.6)], .20, m['exhaust'], segs=12)
    ex.bevel_box(-4.9, 2.1, -30.0, -2.6, 3.2, -26.6, .3, m['exhaust'])
    ex.cyl((-4.4, 2.35, -30.0), (-4.4, 2.30, -30.9), .20, .20, m['steel'], segs=14)


def unibody(ub, m):
    """Firewall, core support with latch panel, inner fenders and strut towers."""
    ub.box(-6.9, 2.6, -1.75, 6.9, 8.7, -1.6, m['frame'])
    ub.box(-6.9, 2.6, -4.1, 6.9, 3.0, -1.6, m['frame'])
    ub.bevel_box(-4.2, 6.75, 5.35, 4.2, 7.0, 5.85, .05, m['frame'])
    for s in (1, -1):
        ub.bevel_box(s * 3.85, 2.8, 5.3, s * 4.35, 6.9, 5.7, .06, m['frame'])
        ub.box(s * 5.35, 4.2, -1.6, s * 5.5, 7.6, 3.6, m['frame'])
        sheet(ub, span(-1.6, 2.4, .5), 0, 1, 2, lambda z, t, s=s: (s * (5.4 + 1.25 * t * min(1, (5.6 - z) / 1.6)), 7.6 + .55 * t - .18 * max(0, z - 1) * t, z), m['paint'], m['frame'], .06, lambda p: (0, 1, 0))
        ub.cyl((s * 5.1, 7.4, -.7), (s * 5.1, 8.05, -.7), .85, .72, m['frame'], segs=22)


def dash_top(part, m):
    sheet(part, span(-1, 1, .1), 0, 1, 8, lambda q, t: (q * (6.55 + .1 * t), 9.45 + .35 * math.sin(math.pi * min(1, t * 1.1)) * (1 - .4 * q * q), -2.3 - 3.9 * t), m['interior'], m['trim'], .1, lambda p: (0, 1, 0))
