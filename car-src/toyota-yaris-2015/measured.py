"""Outer body and wheels of the 2015 Yaris, drawn to sizes measured on a phone scan of the car.

The scan stays off GitHub: only the numbers read from it are here. It was scaled to the published 98.8 in wheelbase; the ends were then moved out
2 % to the published length. Roof and glass did not scan, so they follow the published height and the edges around them.
Units and axes: 1 = 10 cm, x to the driver's side, y up, z forward, 0 at the front axle on the ground.
"""
import math

from kinger import bez, curve, flip, glazing, mix, sheet, span

RZ = -25.1
WHEEL_Y, ARCH = 2.95, 3.36                                                      # wheel openings: middle height, radius

# Half width by height, and what the plan view takes off it along the car
WIDTH = curve((1.8, 7.75), (2.4, 7.98), (3, 8.10), (4, 8.20), (5, 8.24), (6, 8.26), (7, 8.18), (7.7, 8.02), (8.3, 7.82), (8.9, 7.60), (9.4, 7.42),
              (10, 7.20), (11, 6.87), (12, 6.50), (13, 6.05), (13.5, 5.78), (14.1, 5.34))
PLAN = curve((-29, -.12), (-27, .02), (-24.5, .10), (-21, -.04), (-17, -.14), (-11, -.14), (-5, .04), (-1, .12), (1.5, .04), (3.4, -.10))
BELT = curve((-28, 10.25), (-25.5, 10.05), (-23, 9.80), (-19, 9.45), (-14, 9.22), (-8, 9.10), (-5, 9.12), (-3, 9.45), (-1.9, 9.75))
RAIL = curve((-28.5, 13.0), (-27, 13.45), (-25, 13.80), (-22, 14.02), (-18, 14.10), (-13, 13.95), (-10.5, 13.72), (-9.0, 13.38), (-7.6, 12.95), (-5, 11.86), (-3, 10.80), (-1.9, 10.05))
ROOF = curve((-28.0, 13.85), (-26, 14.45), (-22, 14.95), (-17, 15.10), (-13, 14.92), (-10.2, 14.42))
HOOD = curve((-1.2, 9.90), (0, 9.74), (1, 9.54), (2, 9.26), (3, 8.98), (4, 8.67), (5, 8.28), (6, 7.80), (6.8, 7.34), (7.3, 7.0))
DROP = curve((-1.2, .30), (0, .42), (2, .52), (3, .60), (4, 1.0), (5, 1.6), (6, 2.2), (7.3, 2.6))

# Nose and tail: at each height an oval from the side of the car round to the middle
NOSE_C = curve((1.7, 6.7), (2.0, 7.25), (2.5, 7.60), (3.0, 7.82), (3.6, 7.90), (4.6, 7.88), (5.2, 7.80), (5.8, 7.64), (6.4, 7.52), (7.0, 7.28), (7.5, 6.68), (8.0, 5.85), (8.6, 4.6))
NOSE_S = curve((1.7, 3.12), (2.95, 3.38), (4.4, 3.04), (6.6, 3.0), (7.6, 2.55), (8.5, 1.9))
NOSE_M = curve((1.7, 2.2), (4.6, 2.2), (6.4, 1.95), (7.2, 1.7), (8.2, 1.6))
TAIL_C = curve((1.8, -31.0), (2.4, -31.35), (3.2, -31.55), (4.6, -31.60), (5.5, -31.52), (5.9, -31.25), (6.4, -30.75), (7.0, -30.42), (8.0, -30.32), (8.8, -30.55), (9.5, -30.48),
               (10.2, -30.05), (11, -29.45), (12, -28.70), (13, -27.95), (13.7, -27.50), (14.2, -27.2))
TAIL_S = curve((1.8, -28.26), (2.95, -28.48), (4.4, -28.14), (6.3, -27.5), (9.6, -26.8), (11, -26.0), (14.2, -24.7))
TAIL_M = curve((1.8, 2.25), (4.8, 2.25), (7, 2.0), (10, 2.0), (12, 2.3), (14, 2.4))



def side(z, y):
    lip = 0.0
    for c in (0.0, RZ):
        r = math.hypot(z - c, y - WHEEL_Y) - ARCH
        if y > 2.2 and r < 1.0:
            lip = max(lip, .13 * (1 - max(0.0, r)) ** 2)
    return WIDTH(y) + PLAN(z) + lip, y, z


def arch(z, floor):
    for c in (0.0, RZ):
        if abs(z - c) < ARCH:
            return max(floor, WHEEL_Y + math.sqrt(ARCH ** 2 - (z - c) ** 2))
    return floor


def end(t, y, mid, start, power, push=0.0):
    a, m = min(1.0, abs(t)) * math.pi / 2, 2 / power(y)
    z0, zc = start(y), mid(y)
    w = side(z0, y)[0]
    u, v = max(1e-9, math.sin(a)) ** m, max(1e-9, math.cos(a)) ** m
    f = 1 if zc > z0 else -1
    return math.copysign((w + push * u) * u, t), y, z0 + (zc - z0) * v + f * push * v


def nose(t, y, push=0.0):
    return end(t, y, NOSE_C, NOSE_S, NOSE_M, push)


def tail(t, y, push=0.0):
    return end(t, y, TAIL_C, TAIL_S, TAIL_M, push)


def poly(*pts):
    """Straight lines through (t, value) points."""
    def f(t):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if t <= b:
                return u + (v - u) * max(0.0, t - a) / (b - a)
        return pts[-1][1]
    return f


def across(f, x, y):
    """The t at which the end `f` is x wide at height y."""
    lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if f(t, y)[0] < x else (lo, t)
    return t


def seen(kind, f, *pts, last=None):
    """An edge read off the front or rear view, as (x, y) points; `last` is its height where the side of the car begins."""
    return kind(*[(across(f, x, y), y) for x, y in pts], *([(1, last)] if last else []))


LAMP_HI = seen(curve, nose, (0, 7.28), (1.5, 7.24), (4.2, 7.22), (4.7, 7.42), (5.6, 8.0), (6.5, 8.55), last=8.68)
LAMP_LO = seen(curve, nose, (3.84, 6.16), (5, 6.20), (6, 6.32), (6.9, 6.60), last=7.55)
LAMP_IN = curve((6.1, across(nose, 3.84, 6.16)), (7.42, across(nose, 4.7, 7.42)))  # its slanted inner edge, by height
HOOD_T = across(nose, 6.5, 8.55)                                                # where the hood gap leaves the lamp
HATCH = curve((5.8, across(tail, 3.5, 5.8)), (6.1, across(tail, 4.3, 6.1)), (6.6, across(tail, 4.7, 6.6)), (7.3, across(tail, 4.95, 7.3)),
              (8.4, across(tail, 5.2, 8.4)), (9.7, .69), (10.4, .70))            # half width of the hatch, by height
SEAM_F, SEAM_R = curve((1.7, 5.85), (2.6, 7.5)), curve((-27.2, 7.38), (-26.4, 6.05))   # fender and quarter meet the bumpers along these


def skin(u, y, push=0.0):
    """The side of the car, running on round the tail: u is z until the tail starts, then 3 more to the middle."""
    z0 = TAIL_S(y)
    if u >= z0:
        x, _, z = side(u, y)
        return x + push, y, z
    return tail(max(0.0, 1 - (z0 - u) / 3), y, push)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def fwd(p):
    return p[0] * .35, 0, 1


def aft(p):
    return p[0] * .35, 0, -1


def up(p):
    return 0, 1, 0


def off(p, d):
    return p[0] + d, p[1], p[2]


def ways(sx):
    return (lambda f: f) if sx > 0 else flip


def body(sc, m):
    paint, trim, inside = m['paint'], m['trim'], m['interior']
    tip = nose(HOOD_T, LAMP_HI(HOOD_T))
    gap = curve((tip[2], tip[0]), (1.0, 7.02), (-1.0, 6.86), (-1.9, 6.72))          # half width of the hood along the car

    def hood_y(x, z):
        return HOOD(z) - DROP(z) * min(1.2, abs(x) / 7.0) ** 2.2

    # ---- Hood: from the cowl to the edge along lamps and grille ----
    hood = sc.part('hood')

    def lid(q, t):
        e = nose(q * HOOD_T, LAMP_HI(abs(q) * HOOD_T))
        rear = -.55 - 1.25 * abs(q) ** 2.2
        z = rear + (e[2] - rear) * t
        x0 = q * 6.74
        x = x0 + (e[0] - x0) * max(0.0, t) ** 1.4
        return x, hood_y(x, z) + (e[1] - hood_y(e[0], e[2])) * t ** 5, z
    qs = span(-1, 1, .05)
    sheet(hood, qs, 0, .995, 36, lid, paint, trim, .14, up)

    def edge(z):                                                                # where along the side of the hood z is
        lo, hi = 0.0, 1.0
        for _ in range(24):
            t = (lo + hi) / 2
            lo, hi = (t, hi) if lid(1, t)[2] < z else (lo, t)
        return t

    # ---- Front fender ----
    fend = sc.part('fender_front')
    back = -4.28

    def fender(u, v):
        z = 0.0
        for _ in range(6):
            y0 = max(arch(z, 2.35), SEAM_F(z) + .02 if z > 1.7 else 0)
            k = ease((z + 2.3) / 1.1)                                          # belt line behind, rounded top beside the hood
            top = (BELT(z) - .02) * (1 - k) + (hood_y(gap(z), z) - (.95 if z < 1 else .95 - .18 * (z - 1))) * k
            y = y0 + (max(top, y0 + .05) - y0) * min(v, 3) / 3
            z = back + (NOSE_S(max(y, 4.4)) - back) * u
        a = side(z, y)
        if v <= 3:
            return a
        e = lid(1, edge(z))
        w = v - 3
        return mix((a[0] - .02 * w, a[1] + .02 * w, z), bez(a, (a[0] - .18, e[1] - .06, z), (e[0] + .05, e[1] - .02, z), w), k)
    sheet(fend, sorted(span(0, 1, .02) + [.1257 + d for d in (-.003, 0, .002, .005, .009, .024)]), 0, 4, 28, fender, paint, trim, .10)

    def wedge(t, w):                                                            # between the hood gap and the tail of the lamp
        a, k = nose(t, LAMP_HI(t)), 0
        z = max(1.9, min(tip[2], a[2]))
        e = lid(1, edge(z))
        return bez(a, ((a[0] + e[0]) / 2 + .1, max(a[1], e[1]) + .02, z), (e[0] + .05, e[1] - .02, z), w)
    sheet(fend, span(HOOD_T, 1, .02), 0, 1, 6, wedge, paint, trim, .08, up)
    house(fend, 0.0, m)
    sc.mirror(fend)

    # ---- Front bumper with the wide grille, chrome bar and badge ----
    fb = sc.part('bumper_front')
    T = lambda x, y: math.copysign(across(nose, abs(x), y), x)                  # noqa: E731
    lamp = LAMP_IN(6.1)
    corners = [(0, 5.52), (1.3, 5.80), (4.55, 5.20), (4.95, 4.75), (5.72, 2.25)]  # the grille has straight edges
    hi_ = (lambda f: lambda t: f(abs(t)))(seen(poly, nose, *corners))
    knots = [across(nose, x, y) for x, y in corners]
    g = knots[-1]
    lo_ = lambda t: 2.22                                                        # noqa: E731
    top = lambda t: LAMP_LO(abs(t)) - .03 if abs(t) > lamp else LAMP_HI(abs(t)) - .05   # noqa: E731
    ts = sorted(set(span(-g, g, .015) + [s * k for s in (1, -1) for k in knots]))
    sheet(fb, ts, 1.75, lo_, 3, nose, paint, trim, .10, fwd)
    sheet(fb, sorted(set([t for t in ts if abs(t) < lamp] + [-lamp, lamp])), hi_, top, 8, nose, paint, trim, .10, fwd)
    for s in (1, -1):
        outer = sorted(set([t for t in ts if t > lamp] + [lamp, g]))
        sheet(fb, [s * t for t in outer], hi_, top, 14, nose, paint, trim, .10, fwd)
        sheet(fb, span(s * g, s, .015), 1.75, top, 34, nose, paint, trim, .10, fwd)
        steep = curve(*[(LAMP_IN(y), y) for y in (6.1, 6.5, 7.0, 7.42)])
        sheet(fb, span(s * lamp, s * LAMP_IN(7.42), .01), lambda t: steep(abs(t)), lambda t: LAMP_HI(abs(t)) - .05, 5, lambda t, y: nose(t, y, -.02), trim, trim, .05, fwd)

        def cheek(q, y, s=s):                                                   # from the wheel opening forward, below the fender
            z = math.sqrt(max(0, ARCH ** 2 - (y - WHEEL_Y) ** 2)) if 2.95 < y < 5.85 else ARCH if y <= 2.95 else 1.7 + .9 * (y - 5.85) / 1.65
            x, y, z = side(z + (NOSE_S(y) - z) * q, y)
            return s * x, y, z
        sheet(fb, span(0, 1, .2), 1.75, 7.5, 34, cheek, paint, trim, .10, lambda p, s=s: (s, 0, 0))
    sheet(fb, ts, lo_, lambda t: max(lo_(t) + .01, hi_(t)), 6, lambda t, y: nose(t, y, -.42), trim, out=fwd)
    ring = [nose(t, lo_(t), .01) for t in ts] + [nose(t, hi_(t), .01) for t in reversed(ts)]
    fb.tube(ring + ring[:1], .10, trim, segs=8)
    y = 2.55
    while y < 5.5:
        reach = [t for t in ts if hi_(t) > y + .05]
        for run in ([t for t in reach if t < 0], [t for t in reach if t > 0]) if min(abs(t) for t in reach) > .05 else (reach,):
            fb.tube([nose(t, y, -.16) for t in run], .06, m['grille'], segs=6)
        y += .30
    fb.bevel_box(-1.55, 3.30, 7.72, 1.55, 4.75, 7.98, .06, trim)                 # empty license plate holder
    for s in (1, -1):
        pocket(fb, s, T, m)
        # Chrome wings from the lamps, meeting in a V below the badge
        upper = seen(curve, nose, (.75, 7.06), (2, 7.05), (4.35, 7.10))
        lower = seen(curve, nose, (0, 5.70), (.45, 5.76), (.95, 6.12), (1.5, 6.42), (2.6, 6.58), (4.25, 6.62))
        for f, a, b, w in ((upper, .75, 4.35, .05), (lower, 0, 4.22, .095)):
            fb.tube([nose(s * t, f(t), .05) for t in span(T(a, 6.6), T(b, 6.6), .012)], w, m['chrome'], segs=10)
        sheet(fb, span(s * T(.7, 6.6), s * T(4.2, 6.6), .02), lambda t: lower(abs(t)), lambda t: upper(abs(t)), 4, lambda t, y: nose(t, y, .015), trim, out=fwd)
    badge(fb, lambda x, y: (x, 6.46 + y, nose(T(x, 6.46 + y), 6.46 + y, .10)[2]), .76, .56, m)
    sheet(fb, span(-.94, .94, .04), 1.55, 1.95, 1, lambda t, y: nose(t, max(1.75, y), -.25)[:1] + (y,) + nose(t, max(1.75, y), -.25)[2:], trim, trim, .06, fwd)

    # ---- Headlamp ----
    hl = sc.part('headlight')
    end_ = lambda q: lamp + (1 - lamp) * q                                      # noqa: E731
    a, b = (lambda q: LAMP_LO(end_(q)) + .02), (lambda q: LAMP_HI(LAMP_IN(7.42) + (1 - LAMP_IN(7.42)) * q) - .03)

    def lens(q, v, push):
        y = a(q) + (b(q) - a(q)) * v
        i = LAMP_IN(y)
        return nose(i + (1 - i) * q, y, push)
    ls = span(.012, 1, .03)
    sheet(hl, ls, 0, 1, 8, lambda q, v: lens(q, v, -.60), m['bowl'], out=fwd)
    for v in (0, 1):                                                            # walls from the lens back to the bowl
        sheet(hl, ls, 0, 1, 2, lambda q, w, v=v: lens(q, v, .01 - .66 * w), trim, trim, .04, lambda p, v=v: (0, 1 - 2 * v, 0))
    for q in (ls[0], 1):
        sheet(hl, [0, .5, 1], 0, 1, 5, lambda w, v, q=q: lens(q, v, .01 - .66 * w), trim, trim, .04, lambda p, q=q: (1 if q < .5 else -1, 0, 0))
    for q, v, rad in ((.52, .50, .50), (.22, .46, .34)):                        # low beam and high beam, each in its own bowl
        def round_(a_, w, push, q=q, v=v, rad=rad):
            return lens(q + rad * w * math.cos(a_) / 4.4, v + rad * w * math.sin(a_) / 1.5, push - .10 * (1 - w))
        turn_ = span(0, 2 * math.pi, math.pi / 16)
        sheet(hl, turn_, .97, 1.05, 1, lambda a_, w: round_(a_, w, -.50), trim, out=fwd)
        sheet(hl, turn_, .45, 1, 4, lambda a_, w: round_(a_, w, -.49), m['well'], out=fwd)
        sheet(hl, turn_, .02, .52, 3, lambda a_, w: round_(a_, w, -.36), m['glass'], out=fwd)
        hl.tube([round_(a_, .52, -.34) for a_ in turn_], .03, m['chrome'], segs=6)
    hl.tube([lens(q, .10, -.30) for q in span(.06, .74, .04)], .05, m['chrome'], segs=6)
    sheet(hl, span(.80, .985, .03), .04, .96, 6, lambda q, v: lens(q, v, -.10), m['amber'], out=fwd)
    sheet(hl, ls, 0, 1, 10, lambda q, v: lens(q, v, .015), m['lens'], out=fwd)
    rim = [lens(q, 0, .02) for q in ls] + [lens(1, v, .02) for v in span(.1, .9, .1)] + [lens(q, 1, .02) for q in reversed(ls)] + [lens(ls[0], v, .02) for v in span(.9, .1, .1)]
    hl.tube(rim + rim[:1], .035, trim, segs=6)
    sc.mirror(hl)

    # ---- Rear quarter, up to the belt line and round to the hatch and bumper ----
    cut = curve((2, -21.2), (5.0, -21.55), (6.3, -22.3), (8, -23.35), (10, -23.95))  # rear edge of the rear door
    rq = sc.part('rear_quarter')

    def quarter(u, v):
        z = -25.0
        for _ in range(8):
            y0 = max(arch(z, 2.35), SEAM_R(z) + .02 if z < -26.4 else 0)
            y = y0 + (BELT(min(-22, z)) - y0) * v
            z = cut(y) + (TAIL_S(max(4.4, y)) - cut(y)) * u
        return side(z, y)
    sheet(rq, sorted(span(0, 1, .025) + [.055, .06, .065, .07, .08, .09]), 0, 1, 26, quarter, paint, trim, .10)
    sheet(rq, span(0, 1, .08), 7.38, 10.25, 14, lambda q, y: tail(HATCH(y) + (1 - HATCH(y)) * q, y), paint, trim, .10, aft)
    house(rq, RZ, m)
    z = -24.6
    rq.tube([(lambda p: (p[0] + .015, p[1], p[2]))(side(z + .62 * math.cos(k * math.pi / 14), 8.35 + .62 * math.sin(k * math.pi / 14))) for k in range(29)], .022, trim, segs=5)   # fuel door
    sc.mirror(rq)

    # ---- Shell: sills, roof and its rails, pillars, cowl ----
    sh = sc.part('body_shell')
    for sx in (1, -1):
        way = ways(sx)
        sheet(sh, span(-21.7, -3.4, .8), 1.75, 2.41, 3, way(side), paint, trim, .5)
        for a, b in ((-4.7, -3.9), (-14.5, -13.7)):                             # dark jambs behind the door gaps
            sheet(sh, span(a, b, .4), 2.3, lambda z: BELT(z) + .1, 14, way(lambda z, y: off(side(z, y), -.42)), trim, trim, .1)
        sheet(sh, span(-.7, .5, .3), 2.3, lambda q: BELT(-24) + .1, 14, way(lambda q, y: off(side(cut(y) + q, y), -.42)), trim, trim, .1)
        front = lambda z: hood_y(gap(z), z)                                     # noqa: E731
        sheet(sh, span(-1.95, -.7, .125), lambda z: front(z) - .2, lambda z: front(z) - .2 + (10.25 - front(z)) * (1 - ease((z + 1.95) / 1.25)), 4,
              way(lambda z, y: off(side(z, y), -.12 * ease((z + 1.95) / .6))), paint, trim, .1)
        # rail over the doors, then the pillar beside the hatch glass
        sheet(sh, span(-23.8, -4.6, .4), lambda z: RAIL(z) - .36, RAIL, 3, way(side), paint, inside, .16)
        sheet(sh, span(-24.8, -23.6, .3), lambda z: BELT(z) - .02, RAIL, 12, way(side), paint, inside, .16)

        def post(u, v, sx=sx):
            y = 10.0 + (13.75 - 10.0) * v
            q = -24.7 - u * (1 if u < 0 else (-24.7 - TAIL_S(y))) if u <= 1 else 0
            if u <= 1:
                x, y, z = side(q, y)
            else:
                x, y, z = tail(1 - (u - 1) * (1 - .70), y)
            return sx * x, y, z
        sheet(sh, span(0, 2, .1), 0, 1, 14, post, paint, inside, .14, lambda p, sx=sx: (sx, 0, -.6))
        # Slim A-pillar base ahead of the front quarter glass, plus sleek windshield post
        sheet(sh, span(-2.75, -1.9, .15), lambda z: BELT(z) - .02, RAIL, 8, way(side), paint, inside, .10)

        def pillar(t, w, sx=sx):
            a = screen(.985 * 1, t)
            z = a[2] - .14 - .16 * t
            b = side(z, RAIL(z))
            p = bez(a, (a[0] + (b[0] - a[0]) * .50, (a[1] + b[1]) * .5 + .04, (a[2] + b[2]) * .5), b, w)
            return sx * p[0], p[1], p[2]
        sheet(sh, span(0, 1, .05), 0, 1, 6, pillar, paint, inside, .12, lambda p, sx=sx: (sx * .5, 1, .4))
        # Slim vertical divider bar between front quarter glass and front door glass
        sheet(sh, span(-6.18, -5.82, .12), lambda z: BELT(z) - .02, lambda z: RAIL(z) - .34, 6, way(side), trim, inside, .10)
        # black middle post
        sheet(sh, span(-14.75, -13.55, .2), lambda z: BELT(z) - .05, lambda z: RAIL(z) - .34, 6, way(side), trim, inside, .2)

    def roof(q, t):
        head = -10.02 + .95 * abs(q) ** 2.2
        rear = -27.45 + 2.3 * abs(q) ** 3
        z = head + (rear - head) * t
        e = side(z, RAIL(z))
        mid = ROOF(z)
        return q * e[0], e[1] + (mid - e[1]) * (1 - abs(q) ** 2.5), z
    qs = sorted(set([s * v for s in (1, -1) for v in (1, .985, .96, .93, .89, .84)] + span(-.8, .8, .1)))
    sheet(sh, qs, 0, 1, 30, roof, paint, inside, .16, up)
    sheet(sh, span(-6.9, 6.9, .6), 0, 1, 4, lambda x, t: (x, 9.62 + .25 * t + .003 * x * x, -.35 - 1.15 * (abs(x) / 6.9) ** 2 - 1.1 * t), trim, trim, .10, up)   # cowl
    # Single XP130 mono-wiper sweeping across the windshield (confirmed on Yaris exterior scan)
    sh.tube([(-5.4, 10.12, -1.42), (-0.8, 10.18, -1.16), (3.9, 10.22, -1.32)], .06, trim, segs=6)
    sh.cyl((0, 14.5, -25.7), (0, 14.95, -26.1), .22, .10, trim, segs=12)          # antenna
    sh.cyl((0, 14.9, -26.05), (0, 16.4, -27.4), .045, .03, trim, segs=6)

    ws = sc.part('windshield')
    sheet(ws, span(-.985, .985, .1), 0, 1, 14, screen, m['glass'], out=lambda p: (0, 1, .6))
    ring = [screen(q, 0) for q in span(-.985, .985, .1)] + [screen(.985, t) for t in span(0, 1, .1)] + [screen(q, 1) for q in span(.985, -.985, .1)] + [screen(-.985, t) for t in span(1, 0, .1)]
    ws.tube(ring, .06, trim, segs=6)

    # ---- Doors ----
    crease = curve((-24, 8.75), (-14, 8.0), (-4, 7.6))

    def leaf(u, y):
        x, y, z = side(u, y)
        return x - .05 * math.exp(-((y - crease(u)) / .16) ** 2) + .06 * math.exp(-((y - 3.3) / .35) ** 2), y, z
    fd = sc.part('door_front')
    sheet(fd, span(-14.12, -4.36, .3), 2.44, lambda z: BELT(z) - .03, 36, leaf, paint, inside, .30)
    fd.tube([side(z, BELT(z) + .02) for z in span(-14.1, -2.8, .5)], .06, trim, segs=6)
    grip(fd, -13.0, 8.42, m)
    sc.mirror(fd)
    rd = sc.part('door_rear')

    def rear_leaf(u, v):
        y = 2.44 + (BELT(-14.2 - 9.4 * u) - .03 - 2.44) * v
        return leaf(-14.2 + (cut(y) + .06 + 14.2) * u, y)
    sheet(rd, span(0, 1, .04), 0, 1, 36, rear_leaf, paint, inside, .30)
    rd.tube([side(z, BELT(z) + .02) for z in span(-23.7, -14.2, .5)], .06, trim, segs=6)
    grip(rd, -21.9, 9.02, m)
    sc.mirror(rd)

    gl = sc.part('side_glass')

    def corner(a, b, r):
        def f(z):
            d = max(0.0, r - min(z - a, b - z))
            return r - math.sqrt(max(0.0, r * r - d * d))
        return f
    for a, b, r in ((-5.82, -2.80, .15), (-13.55, -6.18, .25), (-23.6, -14.75, .9)):
        f = corner(a, b, r)
        us = sorted(set(span(a, b, .35) + [a + r * k for k in (0, .06, .2, .45, .75, 1)] + [b - .25 * k for k in (0, .2, 1)]))
        glazing(gl, us, lambda z: BELT(z) + .06, lambda z, f=f, a=a: RAIL(z) - .38 - (f(z) if z < a + 2 else 0), lambda z, y: side(z, y), m, 'tint', r=.055)
    sc.mirror(gl)

    # ---- Dark backing where fender, lamp and bumper meet, front and rear ----
    for sx in (1, -1):
        way = ways(sx)
        sheet(sh, span(1.2, 2.7, .15), lambda z: max(5.6, arch(z, 0) + .1), 7.45, 6, way(lambda z, y: off(side(z, y), -.17)), trim, trim, .04, lambda p, sx=sx: (sx, 0, 0))
        sheet(sh, span(-28.0, -26.2, .3), lambda z: max(5.6, arch(z, 0) + .1), 8.2, 6, way(lambda z, y: off(side(max(z, TAIL_S(y)), y), -.17)), trim, trim, .04, lambda p, sx=sx: (sx, 0, 0))
        sheet(sh, span(.45, 1, .05), 6.6, 7.9, 4, lambda t, y, sx=sx: tail(sx * t, y, -.17), trim, trim, .04, aft)

    # ---- Dark corner panes ahead of the front doors ----
    for sx in (1, -1):
        way = ways(sx)
        pane = lambda z: 8.74 + 1.10 * (-1.75 - z) / 2.4                        # noqa: E731
        sheet(sh, span(-4.15, -1.78, .15), 8.70, pane, 4, way(lambda z, y: off(side(z, y), .012)), m['pane'], out=lambda p, sx=sx: (sx, 0, 0))
        edge_ = [(-4.15, 8.70), (-1.75, 8.70), (-4.15, pane(-4.15))]
        loop = [mix((*edge_[i], 0), (*edge_[(i + 1) % 3], 0), k / 8) for i in range(3) for k in range(8)]
        rim = [way(side)(z, y) for z, y, _ in loop]
        sh.tube(rim + rim[:1], .035, trim, segs=6)

    # ---- Mirror ----
    mr = sc.part('mirror')

    def pod(a, b):
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        e = lambda v, k: math.copysign(abs(v) ** k, v)
        return 8.72 + .92 * e(sb, .7) + .08 * ca, 9.88 + .56 * e(cb, .75) * e(sa, .8), -6.25 + .50 * e(cb, .75) * e(ca, .8)
    centre = (8.72, 9.88, -6.25)
    sheet(mr, span(0, 2 * math.pi, math.pi / 14), -math.pi / 2 + .02, math.pi / 2 - .02, 14, pod, paint, out=lambda p: tuple(p[i] - centre[i] for i in range(3)))
    mr.bevel_box(8.0, 9.45, -6.80, 9.42, 10.28, -6.70, .10, m['chrome'])
    mr.tube([(7.45, 9.35, -5.75), (7.95, 9.50, -6.1)], .22, trim, segs=10)
    sc.mirror(mr)

    # ---- Hatch with its window and spoiler ----
    ht = sc.part('hatch_liftgate')
    sheet(ht, span(-1, 1, .05), 5.83, 10.45, 24, lambda q, y: tail(q * (HATCH(y) - .012), y), paint, inside, .25, aft)
    k = .70
    gs = span(-k + .06, k - .06, .04)
    for s in (1, -1):
        sheet(ht, [s * (k - .06), s * (k - .03), s * (k - .012)], 10.45, 13.75, 10, tail, paint, inside, .2, aft)
    sheet(ht, gs, 13.25, 13.8, 2, tail, paint, inside, .2, aft)
    glazing(ht, gs, lambda t: 10.47, lambda t: 13.25, tail, m, 'tint', aft, .06)

    def wing(t, w):
        a = tail(t, 13.70)
        return a[0], a[1] + .20 - .28 * w * w, a[2] + .35 - 1.05 * w * (1 - .25 * abs(t / k) ** 2)
    sheet(ht, span(-k, k, .05), 0, 1, 6, wing, paint, paint, .14, up)
    ht.bevel_box(-1.1, 13.52, -28.42, 1.1, 13.66, -28.30, .03, m['taillight'])     # third brake lamp
    ridge = lambda t, y: tail(t, y, .10 * ease((3.6 - abs(tail(t, y)[0])) / .5))   # noqa: E731
    e = across(tail, 3.6, 8.8)
    sheet(ht, span(-e, e, .03), 8.62, 8.98, 4, lambda t, y: ridge(t, y) if 8.66 < y < 8.94 else tail(t, y), paint, out=aft)   # grip over the plate
    e = across(tail, 1.75, 7.8)
    sheet(ht, span(-e, e, .03), 7.0, 8.62, 6, lambda t, y: tail(t, y, .015), trim, out=aft)
    badge(ht, lambda x, y: (-x, 9.58 + y, tail(math.copysign(across(tail, abs(x), 9.58 + y), -x), 9.58 + y, .07)[2]), .52, .34, m)
    # Chrome YARIS emblem bar on lower-left hatch (confirmed on Yaris exterior scan)
    ht.tube([tail(across(tail, x, 7.62), 7.62, .05) for x in span(3.05, 4.45, .35)], .055, m['chrome'], segs=6)
    ht.tube([tail(t, 10.62, .10) for t in (.02, .12, .24)], .05, trim, segs=6)      # rear wiper

    # ---- Rear bumper ----
    rb = sc.part('bumper_rear')
    lip = curve(*[(HATCH(y) + .003, y - .03) for y in (5.8, 6.1, 6.6, 7.3)])
    foot = [HATCH(y) + .003 for y in (5.8, 5.95, 6.1, 6.35, 6.6, 6.95, 7.3)]
    sheet(rb, sorted(set(span(-1, 1, .025) + foot + [-t for t in foot])), 1.8, lambda t: lip(abs(t)), 30, tail, paint, trim, .12, aft)
    for s in (1, -1):
        def flank(q, y, s=s):                                                   # forward to the wheel opening, below the quarter panel
            z = RZ - (math.sqrt(max(0, ARCH ** 2 - (y - WHEEL_Y) ** 2)) if 2.95 < y < 6.05 else ARCH if y <= 2.95 else 1.3 + .8 * (y - 6.05) / 1.33)
            x, y, z = side(z + (TAIL_S(y) - z) * q, y)
            return s * x, y, z
        sheet(rb, span(0, 1, .2), 1.8, 7.3, 32, flank, paint, trim, .10, lambda p, s=s: (s, 0, 0))
    sheet(rb, span(-.62, .62, .04), lambda t: 1.85, lambda t: 2.75 - .5 * abs(t / .62) ** 4, 4, lambda t, y: tail(t, y, .03), trim, out=aft)
    for s in (1, -1):
        sheet(rb, span(s * .66, s * .80, .02), 3.0, 3.35, 1, lambda t, y: tail(t, y, .03), m['taillight'], out=aft)

    # ---- Tail lamp ----
    tl = sc.part('taillight')
    inner = curve((7.36, across(tail, 5.1, 7.36)), (9.65, across(tail, 5.44, 9.65)))
    t_lo, t_hi = curve((0, 7.40), (.45, 7.46), (.70, 7.85), (.88, 8.6), (1, 9.35)), curve((0, 9.58), (1, 9.68))
    amber = curve((0, 8.02), (.45, 8.22), (.75, 8.5))

    def lens(q, y, push=.06):
        return tail(inner(y) + (1 - inner(y)) * q, y, push)
    us = span(0, 1, .04)
    sheet(tl, us, t_lo, t_hi, 10, lens, m['taillight'], trim, .10, aft)
    sheet(tl, span(.03, .75, .04), lambda q: t_lo(q) + .05, lambda q: max(t_lo(q) + .06, amber(q)), 3, lambda q, y: lens(q, y, .075), m['tail_amber'], out=aft)
    rim = [lens(q, t_lo(q)) for q in us] + [lens(1, 9.5)] + [lens(q, t_hi(q)) for q in reversed(us)] + [lens(0, y) for y in (9.0, 8.4, 7.8)]
    tl.tube(rim + rim[:1], .03, trim, segs=6)
    sc.mirror(tl)


def screen(q, t):
    """Windshield, with a slight belly."""
    a = (q * 6.72, 9.92 + .10 * q * q, -.95 - 1.10 * abs(q) ** 2)
    b = (q * 5.50, 14.40 - .92 * abs(q) ** 2.4, -10.05 + .95 * abs(q) ** 2)
    p = mix(a, b, t)
    belly = .22 * math.sin(math.pi * t) * (1 - .3 * q * q)
    return p[0], p[1] + belly * .9, p[2] + belly * .4


def house(part, zc, m):
    """The dark wheelhouse above a tire."""
    def f(t, x):
        return x, WHEEL_Y + (ARCH + .02) * math.sin(t), zc + (ARCH + .02) * math.cos(t)
    sheet(part, span(-.3, math.pi + .3, math.pi / 24), 5.6, 8.12, 3, f, m['trim'], m['trim'], .05, lambda p: (0, WHEEL_Y - p[1], zc - p[2]))


def pocket(part, s, T, m):
    """Dark ribbed panel in the corner of the bumper."""
    y0, y1 = 2.85, 5.0
    a, b = T(6.40, 3.9), T(7.55, 3.9)
    f = lambda t: math.sqrt(max(0.0, 1 - abs((abs(t) - (a + b) / 2) / ((b - a) / 2)) ** 3))
    us = [s * v for v in span(a, b, .008)]
    c, h = (y0 + y1) / 2, (y1 - y0) / 2
    sheet(part, us, lambda t: c - h * f(t), lambda t: c + h * f(t), 5, lambda t, y: nose(t, y, .025), m['trim'], out=fwd)
    for k in range(6):
        y = y0 + .32 + k * .30
        part.tube([nose(t, y, .04) for t in us if abs(y - c) < h * f(t) - .05], .045, m['grille'], segs=6)


def badge(part, f, a, b, m):
    """Three chrome ovals."""
    for cx, cy, ra, rb, r in ((0, 0, a, b, .075), (0, .0, a * .36, b * .92, .055), (0, b * .42, a * .68, b * .40, .055)):
        part.tube([f(cx + ra * math.cos(k * math.pi / 14), cy + rb * math.sin(k * math.pi / 14)) for k in range(29)], r, m['chrome'], segs=6)


def grip(part, z, y, m):
    """Pull handle with the hollow behind it."""
    cup = lambda k: math.sqrt(max(0.0, 1 - ((k - z) / .95) ** 2))
    sheet(part, span(z - .94, z + .94, .12), lambda k: y - .32 * cup(k), lambda k: y + .30 * cup(k), 3, lambda u, v: (side(u, v)[0] + .012, v, u), m['trim'], out=lambda p: (1, 0, 0))
    part.tube([(side(z + d, y)[0] + o, y + .04 + .02 * d, z + d) for d, o in ((-1.0, .02), (-.8, .16), (-.3, .22), (.3, .22), (.8, .16), (1.0, .02))], .13, m['paint'], segs=10)


def pipe(part, pts, r, mat, segs=12):
    """A round tube without seams between its pieces; sharp corners start a new piece."""
    pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 1e-4]
    way = [[(b[k] - a[k]) / math.dist(a, b) for k in range(3)] for a, b in zip(pts, pts[1:])]
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    unit = lambda a: [c / (math.hypot(*a) or 1) for c in a]
    start = 0
    for i in range(1, len(pts)):
        if i < len(pts) - 1 and dot(way[i - 1], way[i]) > .62:
            continue
        run, w = pts[start:i + 1], way[start:i]
        ring = len(run) > 3 and math.dist(run[0], run[-1]) < 1e-3
        if len(run) == 2:
            part.cyl(run[0], run[1], r, r, mat, segs=segs)
            start = i
            continue
        across, grid = cross(w[0], (0, 1, 0) if abs(w[0][1]) < .8 else (1, 0, 0)), []
        for j, p in enumerate(run):
            a, b = w[j - 1] if j else w[-1] if ring else w[0], w[j] if j < len(w) else w[0] if ring else w[-1]
            t = unit([q + s for q, s in zip(a, b)])
            across = unit([q - dot(across, t) * s for q, s in zip(across, t)])
            side_ = cross(t, across)
            grid.append([tuple(p[k] + r * (across[k] * math.cos(2 * math.pi * n / segs) + side_[k] * math.sin(2 * math.pi * n / segs)) for k in range(3)) for n in range(segs)])
        part.smooth_grid(grid, mat, closed_v=True, flip=True)
        if not ring:
            for a, b in ((run[0], w[0]), (run[-1], w[-1])):
                part.cyl(tuple(a[k] - .004 * b[k] for k in range(3)), tuple(a[k] + .004 * b[k] for k in range(3)), r, r, mat, segs=segs)
        start = i


def smooth(sc):
    """Every part of this scene draws its tubes with `pipe`."""
    plain = sc.part

    def part(name):
        p = plain(name)
        p.tube = lambda pts, r, mat, segs=12: pipe(p, pts, r, mat, segs)
        return p
    sc.part = part
    return sc


def wheel(w, zc, m):
    """15 in steel wheel under its full cover with eight pairs of slanted spokes; P175/65R15."""
    y, n = 3.02, 48

    def ring(prof, mat, k=n):
        w.smooth_grid([[(x, y + r * math.cos(2 * math.pi * i / k), zc + r * math.sin(2 * math.pi * i / k)) for i in range(k)] for x, r in prof], mat, closed_v=True, flip=True)
    ring([(6.45, 1.92), (6.38, 2.2), (6.36, 2.6), (6.5, 2.88), (6.72, 3.0), (7.25, 3.04), (7.78, 3.0), (8.0, 2.88), (8.13, 2.6), (8.10, 2.2), (8.0, 1.95)], m['tire'])
    for x in (6.9, 7.25, 7.6):
        ring([(x - .04, 3.05), (x, 3.02), (x + .04, 3.05)], m['trim'], 36)
    ring([(6.6, 1.88), (7.3, 1.80), (7.45, 1.2), (7.45, .02)], m['trim'])
    ring([(7.86, 1.96), (8.05, 1.98), (8.08, 1.90), (8.0, 1.76), (7.86, 1.72)], m['rim'])
    ring([(7.84, 1.74), (7.80, 1.0), (7.84, .3)], m['trim'])
    turn = curve((.45, 0), (.9, .10), (1.35, .30), (1.76, .34))                 # the blades sweep in an S
    half = curve((.45, .27), (.8, .22), (1.3, .19), (1.76, .235))
    for i in range(10):
        def blade(q, r, i=i):
            b = 2 * math.pi * i / 10 + turn(r) + q * half(r)
            return 8.03 - .07 * q * q - .05 * ((r - 1.1) / .7) ** 2 + .03 * q, y + r * math.cos(b), zc + r * math.sin(b)
        sheet(w, span(-1, 1, .25), .45, 1.76, 9, blade, m['cover'], m['cover'], .09, lambda p: (1, 0, 0))
    ring([(7.86, .66), (8.03, .60), (8.08, .42), (8.09, .01)], m['cover'])
    badge(w, lambda p, q: (8.10, y + q, zc + p), .26, .17, m)
