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
    grey = sc.mat('bay_grey', (.075, .078, .083, 1.0), 0, .55)
    cast = sc.mat('bay_cast', (.36, .37, .38, 1.0), .45, .6)
    parts = {p.name: p for p in sc.parts}

    def new(name):
        parts[name].prims.clear()
        return parts[name]
    e = ENGINE
    up = lambda p: (0, 1, 0)

    # Engine: block and head, black cover with its four coil hollows, plastic intake runners in front
    en = new('engine_1nzfe')
    en.bevel_box(-3.45, 3.6, e - 1.45, .75, 6.9, e + 1.3, .18, cast)
    en.bevel_box(-3.40, 6.85, e - 1.2, .75, 7.45, e + 1.1, .14, cast)
    soft = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, t)))

    def cover(x, z):                                                            # flat back half, the front half one step up, rounded off at the ends
        y = 7.98 + .20 * soft((z - 2.86) / .22) - .16 * max(0, (z - 3.35) / .45) ** 2
        for cx in (-2.8, -1.93, -1.06, -.19):
            y -= .13 * math.exp(-((x - cx) / .26) ** 4 - ((z - 2.32) / .16) ** 4)
        return x, y - .22 * (1 - soft((x + 3.45) / .28)) - .22 * (1 - soft((.92 - x) / .28)), z
    sheet(en, span(-3.45, .92, .07), 2.0, 3.8, 36, cover, grey, m['trim'], .30, up)
    for x0 in (-1.75, .16):                                                     # clips along the front half
        en.bevel_box(x0 - .13, 8.10, 3.42, x0 + .13, 8.24, 3.72, .03, m['trim'])
    word = [cover(x, 2.62) for x in (-1.75, -.55)]
    for z in (2.56, 2.68):
        en.tube([cover(word[0][0], z), cover(word[1][0], z)], .02, m['steel'], segs=5)

    def runner(cx):
        """Flat plastic runner that leaves the cover and leans to the driver side on its way down to the front."""
        def f(a, t):
            half = .36 * (1 - .10 * t)
            c = curve((0, 7.98), (.3, 8.0), (.6, 7.78), (.85, 7.25), (1, 6.5))(t)
            q = math.sin(a)
            return cx + .42 * t * t + half * math.copysign(abs(q) ** .7, q), c - .30 * (1 - abs(math.cos(a)) ** .7), 3.62 + 1.12 * max(0, min(1, t * 1.12)) ** .9
        return f
    for cx in (-2.62, -1.70, -.78, .14):
        sheet(en, span(-math.pi / 2, math.pi / 2, .16), 0, 1, 16, runner(cx), grey, m['trim'], .10, lambda p: (0, 1, .8))
    en.bevel_box(-3.1, 5.2, 3.75, 1.0, 6.7, 4.72, .26, grey)
    for x in (-2.16, -1.24, -.32):                                              # dark gaps between the runners
        en.bevel_box(x - .10, 6.6, 3.75, x + .16, 7.55, 4.35, .05, m['trim'])
    en.bevel_box(-3.95, 5.6, 2.55, -3.45, 7.35, 3.55, .14, cast)           # engine mount side: bracket and belt cover
    en.cyl((-3.72, 7.35, 3.05), (-3.72, 7.62, 3.05), .17, .17, m['steel'], segs=6)

    # Throttle body and the water hoses beside it
    en.cyl((.95, 6.85, 4.0), (1.62, 6.9, 3.98), .46, .46, m['alum'], segs=28)
    en.bevel_box(.98, 7.2, 3.55, 1.5, 7.62, 4.1, .08, m['trim'])
    en.bevel_box(1.02, 6.2, 3.3, 1.55, 6.9, 3.65, .06, m['alum'])
    loop = [bez((.92, 7.35, 2.5), (1.85, 7.75, 2.3), (1.28, 7.15, 3.3), t / 10) for t in range(11)]
    en.tube(loop, .15, m['tire'], segs=14)
    for k in (1, 9):
        a, b = loop[k], loop[k + 1]
        en.cyl(a, tuple(a[i] + (b[i] - a[i]) * .45 for i in range(3)), .18, .18, m['steel'], segs=14)

    dx = lambda i: -2.8 + .87 * i
    co, sp = new('ignition_coils'), new('spark_plugs')
    for i in range(4):
        co.bevel_box(dx(i) - .22, 7.40, e - .42, dx(i) + .22, 7.66, e + .40, .05, m['trim'])
        co.cyl((dx(i), 6.5, e), (dx(i), 7.45, e), .12, .12, m['trim'], segs=10)
        sp.cyl((dx(i), 5.9, e), (dx(i), 6.7, e), .08, .08, m['white'], segs=8)
    cap = new('oil_fill_cap')
    cap.cyl((-2.8, 7.6, 2.62), (-2.8, 8.12, 2.62), .27, .27, m['trim'], segs=24)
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
    tr.bevel_box(.8, 2.9, e - 1.6, 3.7, 6.2, e + 1.3, .3, cast)
    tr.cyl((3.7, 4.6, e - .1), (4.0, 4.6, e - .1), 1.15, 1.0, cast, segs=24)
    d = new('trans_drain_plug')
    d.cyl((2.1, 2.75, e - .3), (2.1, 2.95, e - .3), .14, .14, m['steel'], segs=6)
    d = new('trans_dipstick')
    d.tube([(1.9, 5.8, 3.2), (1.7, 7.3, 3.3)], .07, m['steel'], segs=8)
    d.cyl((1.7, 7.3, 3.3), (1.7, 7.6, 3.3), .13, .15, m['red'], segs=12)

    # Air cleaner behind the engine; intake box, bellows and throttle hose in front of the battery
    air = new('engine_air_filter')
    air.bevel_box(-3.7, 7.1, 1.08, .1, 8.35, 1.92, .16, m['trim'])
    air.bevel_box(-3.75, 8.02, 1.04, .15, 8.14, 1.97, .04, grey)
    for x in (-3.0, -.6):
        air.bevel_box(x - .14, 7.85, 1.95, x + .14, 8.25, 2.03, .03, m['steel'])
    air.bevel_box(2.95, 5.6, 3.22, 4.68, 6.95, 4.62, .22, grey)                  # intake box, its lid and the snorkel at the back
    air.bevel_box(2.90, 6.62, 3.18, 4.73, 6.74, 4.66, .04, m['trim'])
    air.bevel_box(3.15, 6.9, 3.4, 4.5, 7.08, 4.45, .10, grey)
    for x, z in ((3.2, 4.66), (4.4, 4.66), (4.72, 3.5)):
        air.bevel_box(x - .07, 6.5, z - .05, x + .07, 6.88, z + .05, .02, m['steel'])
    air.tube([bez((3.7, 6.95, 3.35), (3.35, 7.3, 3.05), (2.85, 7.1, 3.35), t / 8) for t in range(9)], .20, m['trim'], segs=16)
    hose = [bez((3.0, 6.55, 3.95), (2.35, 6.95, 4.0), (1.55, 6.88, 3.98), t / 14) for t in range(15)]
    air.tube(hose, .42, m['trim'], segs=24)
    for a, b in zip(hose[2:-2], hose[3:-1]):
        air.cyl(a, tuple(a[i] + (b[i] - a[i]) * .4 for i in range(3)), .52, .52, m['tire'], segs=24)
    for k in (0, 13):                                                           # hose clamps
        a, b = hose[k], hose[k + 1]
        air.cyl(tuple(a[i] + (b[i] - a[i]) * .2 for i in range(3)), tuple(a[i] + (b[i] - a[i]) * .8 for i in range(3)), .47, .47, m['steel'], segs=24)

    # Battery with hold-down bar, positive terminal inboard, negative at the fender
    bat = new('battery')
    bat.bevel_box(2.5, 5.55, 1.45, 4.8, 7.55, 3.05, .08, m['trim'])
    bat.bevel_box(2.46, 7.32, 1.41, 4.84, 7.50, 3.09, .05, m['trim'])           # rim of the lid
    bat.box(3.72, 7.55, 1.98, 4.62, 7.57, 2.2, m['white'])
    bat.box(2.62, 7.55, 1.98, 3.30, 7.57, 2.2, m['white'])
    for x in span(2.62, 4.62, .2):                                              # ribs on the front
        bat.box(x - .03, 5.7, 3.05, x + .03, 7.25, 3.08, m['tire'])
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
    mc.bevel_box(3.12, 7.15, .30, 3.80, 7.85, 1.40, .10, m['white'])
    mc.cyl((3.45, 7.80, 1.17), (3.45, 8.14, 1.17), .26, .26, m['white'], segs=28)   # the cap shows in front of the cowl tray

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


def boxes(sc, m):
    """Fuse box and engine computer where the scan shows them, one on each side."""
    parts = {p.name: p for p in sc.parts}
    fb, ecu = parts['engine_fuse_box'], parts['ecm_module']
    for p in (fb, ecu):
        p.prims.clear()
        for k in ('tube', 'cyl', 'box', 'bevel_box'):                           # these places are measured, so nothing to `follow`
            p.__dict__.pop(k, None)
    fb.bevel_box(4.92, 6.2, 1.75, 6.32, 7.72, 3.30, .10, m['trim'])
    fb.bevel_box(4.85, 7.66, 1.68, 6.40, 8.22, 3.37, .14, m['trim'])             # lid
    fb.bevel_box(4.97, 8.20, 1.80, 6.28, 8.30, 2.55, .05, m['trim'])
    fb.bevel_box(5.45, 8.20, 2.60, 6.28, 8.30, 3.25, .05, m['trim'])
    for z in (2.0, 3.05):
        fb.bevel_box(4.78, 7.45, z - .12, 4.88, 7.95, z + .12, .03, m['trim'])
    ecu.bevel_box(-5.98, 6.5, 1.70, -4.75, 8.05, 2.85, .10, m['alum'])
    for z in span(1.85, 2.70, .17):
        ecu.box(-5.88, 8.05, z - .035, -4.95, 8.14, z + .035, m['alum'])
    ecu.bevel_box(-5.7, 7.0, 2.84, -5.0, 7.7, 3.02, .05, m['trim'])


def cowl_tray(sh, m):
    """Plastic tray between hood and windshield, with the air intake slots of the cabin fan."""
    drop = curve((-.75, 9.50), (-.45, 9.30), (-.15, 8.78), (.15, 8.50), (.55, 8.38), (.92, 8.36), (1.02, 8.44))

    def shape(x, z):
        q = (abs(x) / 6.9) ** 2
        y = drop(z) + .035 * math.sin(z * 17) * (1 if -.1 < z < .42 else 0) - .02 * q
        if z < -.15:                                                            # the back edge runs along the curved cowl
            z = -.15 + (z + .15) * (.35 + 1.15 * q) / .60
        return x, y, z - .10 * q
    up = lambda p: (0, 1, 0)
    sheet(sh, span(-6.45, 6.45, .43), -.75, 1.02, 40, shape, m['trim'], m['trim'], .06, up)
    for a, b in ((-5.0, -.4), (.2, 2.6)):
        for x in span(a, b, .16):
            p = shape(x, .66)
            sh.box(x - .045, p[1] - .02, p[2] - .11, x + .045, p[1] + .012, p[2] + .11, m['tire'])
    for x in (-4.6, -2.3, 0, 2.3, 4.6):                                          # clips along the front edge
        p = shape(x, .92)
        sh.cyl(p, (p[0], p[1] + .05, p[2]), .09, .08, m['tire'], segs=12)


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
    # Sleek low-slung XP130 upper dash pad sitting cleanly below windshield & beltline
    sheet(part, span(-1, 1, .1), 0, 1, 8, lambda q, t: (q * (6.45 + .10 * t), 8.88 + .16 * math.sin(math.pi * min(1, t * 1.1)) * (1 - .45 * q * q) - .18 * t, -2.2 - 4.1 * t), m['interior'], m['trim'], .09, lambda p: (0, 1, 0))
