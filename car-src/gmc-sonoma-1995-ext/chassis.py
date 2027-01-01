"""Frame, suspension, steering, axle, exhaust, transmission and tank, one function each. Same units and axes as kinger.py (1 = 10 cm).

Known: wheelbase, tire, rotor (10.5 x 1.03 in), leaf width, tank crossmember 39.6 in long. Shapes: from drawings of the frame and photos of the same parts on
sale, looked at only. Rail heights, pipe and line routes: estimates by eye, not measured on a truck.
"""
import math

from engine import TAU, around, bolt, cross, hose, lathe, lay, plus, soft, unit
from kinger import curve, sheet, span


# ---- Shapes ----

def beam(part, pts, size, mat, r=.08, step=.35, up=(0, 1, 0), ends=True):
    """Pressed or boxed steel section along pts. size: (across, high), or one for each point."""
    sizes = size if isinstance(size, list) else [size] * len(pts)
    keys = [0.0]
    for a, b in zip(pts, pts[1:]):
        keys.append(keys[-1] + math.dist(a, b))
    line = [curve(*[(k, p[i]) for k, p in zip(keys, pts)]) for i in range(3)]
    wide, high = (curve(*[(k, s[i]) for k, s in zip(keys, sizes)]) for i in (0, 1))
    n = max(2, round(keys[-1] / step))
    way = [keys[-1] * i / n for i in range(n + 1)]
    mid = [tuple(g(t) for g in line) for t in way]
    P, N = [], []
    for i, (t, p) in enumerate(zip(way, mid)):
        d = unit(plus(mid[min(n, i + 1)], mid[max(0, i - 1)], -1))
        s = unit(cross(up, d))
        u = cross(d, s)
        a, b = wide(t) / 2, high(t) / 2
        q = min(r, a, b)
        pc, nc = [], []
        for sa, sb, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
            for k in range(4):
                w = (a0 + k / 3) * math.pi / 2
                nc.append(tuple(math.cos(w) * s[j] + math.sin(w) * u[j] for j in range(3)))
                pc.append(plus(plus(plus(p, s, sa * (a - q)), u, sb * (b - q)), nc[-1], q))
        P.append(pc + pc[:1])
        N.append(nc + nc[:1])
    lay(part, P, N, mat)
    if ends:
        for i, s in ((0, -1), (n, 1)):
            d = unit(plus(mid[min(n, i + 1)], mid[max(0, i - 1)], -1))
            v = tuple(c * s for c in d)
            lay(part, [[mid[i]] * len(P[i]), P[i]], [[v] * len(P[i])] * 2, mat)


def disc(part, p, axis, r, mat, h=.006):
    """Flat round spot: a hole seen from outside."""
    lathe(part, p, axis, [(r, h), (0, h)], mat, 16)


def bush(part, p, axis, r, half, m, k):
    """Rubber bushing with its steel sleeve and bolt head at both ends, centered on p."""
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    lathe(part, p, axis, [(0, -half), (r, -half), (r, half), (0, half)], k['frame'], 20)
    for s in (1, -1):
        e, v = plus(p, d, s * half), tuple(c * s for c in d)
        lathe(part, e, v, [(r * .8, 0), (r * .7, .05), (0, .05)], k['rubber'], 20)
        bolt(part, plus(e, v, .05), v, r * .36, m)


def joint(part, p, m, k, up=1, r=.2):
    """Ball joint or rod end: cup, rubber boot, stud with its nut."""
    d = (0, up, 0)
    lathe(part, p, d, [(0, -.2), (r * .8, -.18), (r, -.08), (r, .06)], k['cast'], 20)
    lathe(part, p, d, [(r, .06), (r * .98, .12), (r * .7, .2), (r * .45, .24)], k['rubber'], 20)
    lathe(part, p, d, [(.065, .2), (.065, .5), (0, .5)], m['steel'], 12)


def coil(part, a, b, r, wire, turns, mat):
    """Small coil spring from a to b with straight ends."""
    d = unit(plus(b, a, -1))
    u = unit(cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)))
    v, n, far = cross(d, u), int(turns * 10), math.dist(a, b)
    line = [a]
    for i in range(n + 1):
        t = TAU * turns * i / n
        line.append(plus(plus(plus(a, d, far * (.15 + .7 * i / n)), u, r * math.cos(t)), v, r * math.sin(t)))
    hose(part, line + [b], wire, mat, 6, n + 8)


def paints(sc):
    mat = sc.mat
    return dict(lining=mat('brake_lining', (.19, .15, .115, 1.0), 0, .95), frame=mat('frame_steel', (.050, .043, .038, 1.0), .25, .78), cast=mat('cast_iron', (.115, .095, .082, 1.0), .35, .78), pipe=mat('pipe', (.20, .135, .095, 1.0), .35, .75),
                muffler=mat('muffler', (.27, .245, .22, 1.0), .45, .6), case=mat('case', (.36, .36, .35, 1.0), .4, .6), rubber=mat('rubber', (.022, .022, .024, 1.0), 0, .8),
                hole=mat('hole', (.008, .008, .009, 1.0), 0, .95), spring=mat('spring_steel', (.075, .07, .066, 1.0), .4, .6), tank=mat('tank_black', (.034, .035, .037, 1.0), 0, .6),
                disc=mat('brake_disc', (.42, .40, .38, 1.0), .7, .38), line=mat('line', (.30, .29, .27, 1.0), .6, .45), shock=mat('shock_body', (.40, .41, .42, 1.0), .3, .5))


# ---- Frame ----

SHOCK = lambda L: ((3.62, 2.62, L - .10), (3.15, 5.50, L - 2.90))                # rear shock: middle of the lower and of the upper eye


def rail(L, end):
    """Middle, width and height of the left rail at any z. L: rear axle."""
    pts = [(7.3, 3.8, 3.2, 1.15), (5.0, 3.8, 3.2, 1.15), (3.6, 3.8, 3.6, 1.25), (1.8, 3.8, 4.6, 1.35), (0, 3.8, 4.8, 1.35), (-2.0, 3.8, 4.5, 1.3), (-3.8, 3.95, 3.6, 1.35), (-5.3, 4.4, 3.15, 1.4),
           (-6.8, 4.65, 3.1, 1.4), (-9.0, 4.65, 3.1, 1.4), (L + 9.5, 4.65, 3.1, 1.4), (L + 7, 4.5, 3.25, 1.4), (L + 4, 4.35, 4.35, 1.35), (L + 1.2, 4.35, 5.2, 1.3), (L - 1.5, 4.35, 5.25, 1.25), (L - 4.2, 4.35, 4.9, 1.15), (end, 4.35, 4.55, 1.1)][::-1]
    x, y, h = (curve(*[(p[0], p[i]) for p in pts]) for i in (1, 2, 3))
    return x, y, h


def frame(sc, m, k, L, cfg):
    fr, f = sc.part('frame_rails'), k['frame']
    end = cfg['rear_bumper'] + .9
    x, y, h = rail(L, end)
    zs = span(end, 7.3, .5)
    for s in (1, -1):
        beam(fr, [(s * x(z), y(z), z) for z in zs], [(.75, h(z)) for z in zs], f)
        face = lambda z, side: (s * (x(z) + side * .375), 0, z)
        for z, dy, r in ((-7.2, .22, .09), (-7.2, -.12, .09), (-7.9, .22, .09), (-8.3, .22, .09), (-8.3, -.12, .09), (-8.7, .22, .09), (-8.7, -.12, .09), (-3.0, 0, .13), (2.6, -.1, .12), (6.2, .1, .1),
                         (L + 8.6, 0, .11), (L + 6, .1, .1), (L + 2.6, 0, .1), (L - 3, 0, .12), (end + .7, .1, .1), (end + .7, -.2, .1), (-12.5, .2, .08), (-15, -.1, .1)):
            for side in (1, -1):
                p = face(z, side)
                disc(fr, (p[0], y(z) + dy, z), (s * side, 0, 0), r, k['hole'])
        for z in (-5.7, cfg['cab_rear'] + 1.6):                                  # cab mounts
            yy, xx = y(z) + .25, x(z) + .3
            soft(fr, (s * xx, yy - .06, z - .42), (s * 5.55, yy + .06, z + .42), .05, f)
            lathe(fr, (s * 5.55, yy - .06, z), 'y', [(0, 0), (.42, 0), (.42, .12), (0, .12)], f, 24)
            beam(fr, [(s * xx, yy - .55, z), (s * 5.2, yy - .1, z)], (.7, .08), f, .03)
            lathe(fr, (s * 5.55, yy + .06, z), 'y', [(.3, 0), (.34, .12), (.27, .22), (.34, .32), (.3, .44), (0, .44)], k['rubber'], 24)
            lathe(fr, (s * 5.55, yy - .06, z), (0, -1, 0), [(.3, 0), (.3, .14), (.2, .16), (0, .16)], k['rubber'], 24)
            bolt(fr, (s * 5.55, yy - .22, z), (0, -1, 0), .1, m)
        q = SHOCK(L)[1]                                                         # shelf for the top of the rear shock
        soft(fr, (min(s * 2.75, s * 4.02), q[1] + .16, q[2] - .34), (max(s * 2.75, s * 4.02), q[1] + .23, q[2] + .34), .03, f)
        for z in (-.30, .30):
            beam(fr, [(s * 3.99, q[1] - .12, q[2] + z), (s * 2.90, q[1] + .17, q[2] + z)], (.05, .10), f, .02)
        for z in (cfg['bed_front'] - 1.4, L - 3.3):                              # bed mounts
            xx = s * (x(z) + .3)
            beam(fr, [(xx, y(z), z), (xx + s * .35, y(z) + .3, z), (xx + s * .45, 5.6, z)], (.55, .1), f, .03)
            soft(fr, (xx + s * .1, 5.56, z - .28), (xx + s * .8, 5.66, z + .28), .04, f)
        beam(fr, [(s * x(L + 5.9), y(L + 5.9) - .5, L + 5.9), (s * 5.05, 3.55, L + 5.9)], (.5, .62), f, .06)   # spring hangers
        soft(fr, (s * 4.66, 3.2, L + 5.55), (s * 4.72, 3.95, L + 6.25), .03, f)
        soft(fr, (s * 5.38, 3.2, L + 5.55), (s * 5.44, 3.95, L + 6.25), .03, f)
        lathe(fr, (s * 4.6, y(L - 6.2) - .1, L - 6.2), (s, 0, 0), [(.24, 0), (.24, .85), (0, .85)], f, 18)
        soft(fr, (s * 4.3, 5.45, 7.0), (s * 3.3, 3.65, 7.36), .06, f)            # upright ends that carry the bumper (tucked above air dam)
        lathe(fr, (s * 4.15, 5.35, 6.4), 'y', [(.36, 0), (.36, .1), (0, .1)], f, 20)
        beam(fr, [(s * 4.0, 3.9, 6.4), (s * 4.15, 5.4, 6.4)], (.5, .14), f, .04)
        soft(fr, (s * 2.35, 4.4, -1.0), (s * 3.5, 4.6, -.2), .06, f)             # engine mount brackets
        beam(fr, [(s * 3.5, 4.55, -.6), (s * 2.75, 5.0, -.6)], (.75, .3), f, .06)
        lathe(fr, (s * 2.75, 5.0, -.6), (-s, .9, 0), [(.42, 0), (.45, .15), (.45, .4), (.34, .5), (0, .5)], k['rubber'], 20)

    # Transmission crossmember: humps over the exhaust, pad in the middle
    z = -10.3
    beam(fr, [(-4.4, 3.0, z), (-3.7, 3.25, z), (-3.0, 3.85, z), (-1.6, 3.85, z), (-.95, 3.35, z), (0, 3.3, z), (1.6, 3.3, z), (3.2, 3.15, z), (4.4, 2.95, z)], (.8, .42), f, .07, .2)
    soft(fr, (-.7, 3.5, z - .35), (.7, 3.62, z + .35), .05, f)
    soft(fr, (-.45, 3.6, z - .3), (.45, 3.95, z + .3), .1, k['rubber'])
    for x0 in (-.55, .55):
        bolt(fr, (x0, 3.10, z), (0, -1, 0), .09, m)
    for x0 in (-2.7, -1.9, 2.0, 2.8):
        yy = 3.85 if x0 < 0 else 3.22
        for s in (1, -1):
            soft(fr, (x0 - .28, yy - .06, z + s * .398), (x0 + .28, yy + .06, z + s * .405), .003, k['hole'])
    # Fuel tank crossmember 39.6 in long, dips under the driveshaft; one over the axle, one at the back
    z = L + 14.6
    beam(fr, [(-4.4, 3.0, z), (-3.8, 3.5, z), (-3.2, 4.1, z), (-1.3, 4.1, z), (-.65, 3.4, z), (.65, 3.4, z), (1.3, 4.1, z), (3.2, 4.1, z), (3.8, 3.5, z), (4.4, 3.0, z)], (.6, .3), f, .05, .2)
    z = L + 2.9
    beam(fr, [(-4.2, 5.2, z), (-3.3, 5.55, z), (-1.4, 5.7, z), (1.4, 5.7, z), (3.3, 5.55, z), (4.2, 5.2, z)], (.6, .32), f, .05, .25)
    z = end + 1.0
    beam(fr, [(-4.2, 4.6, z), (4.2, 4.6, z)], (1.1, .16), f, .04)
    for s in (1, -1):
        beam(fr, [(-4.2, 4.75, z + s * .45), (4.2, 4.75, z + s * .45)], (.14, .22), f, .04)
    # Brake and fuel lines on the inside of the left rail
    for i, r in enumerate((.035, .055, .045)):
        yy = lambda q: y(q) - .42 + .15 * i
        xx = lambda q: x(q) - .375 - .055
        qs = [-3.4, -5.3, -6.8, -9, -13, L + 9.5, L + 7, L + 4.2, L + 2.4]
        hose(fr, [(xx(q), yy(q), q) for q in qs], r, k['line'], 8, 60)
    for q in span(L + 9.5, -8, 2.6):
        soft(fr, (x(q) - .5, y(q) - .52, q - .09), (x(q) - .36, y(q) + .02, q + .09), .02, k['rubber'])


def cradle(sc, m, k):
    """Front crossmember under the engine with the spring towers and the ears for the arms."""
    fc, f = sc.part('front_crossmember'), k['frame']
    beam(fc, [(-3.7, 4.5, 0), (-3.1, 4.1, 0), (-2.4, 3.3, 0), (-1.7, 2.85, 0), (0, 2.72, 0), (1.7, 2.85, 0), (2.4, 3.3, 0), (3.1, 4.1, 0), (3.7, 4.5, 0)], [(2.3, .9), (2.1, .85)] + [(1.8, .7)] * 5 + [(2.1, .85), (2.3, .9)], f, .1, .2)
    for s in (1, -1):
        lathe(fc, (s * 4.85, 0, 0), 'y', [(.74, 4.55), (.80, 4.55), (.80, 4.95), (.72, 5.2), (.45, 5.32), (0, 5.32)], f, 36)
        lathe(fc, (s * 4.85, 0, 0), (0, -1, 0), [(.74, -4.55), (.74, -5.1), (0, -5.1)], k['hole'], 30)
        soft(fc, (s * 3.9, 4.6, -.78), (s * 4.85, 5.2, .78), .12, f)
        for z in (-1.3, 1.3):
            beam(fc, [(s * 3.65, 4.4, z * .9), (s * 3.62, 3.4, z), (s * 3.65, 2.6, z)], (.55, .5), f, .06, up=(1, 0, 0))
            soft(fc, (s * 4.1, 5.2, z * .72 - .2), (s * 4.5, 5.86, z * .72 + .2), .06, f)   # seats of the upper arm shaft
        for x0, y0 in ((1.0, 2.38), (0, 2.37), (2.2, 2.78)):
            disc(fc, (s * x0, y0 - .02, 0), (0, -1, 0), .16, k['hole'], .012)
        beam(fc, [(s * 1.9, 3.0, -.9), (s * 2.2, 3.2, -2.0)], (.9, .08), f, .03)


# ---- Front suspension and steering ----

def lower_arm(sc, m, k):
    a, f = sc.part('lower_control_arm'), k['frame']
    edge = [(6.0, 0), (5.95, .2), (5.75, .34), (5.3, .72), (4.75, 1.12), (4.15, 1.5), (3.95, 1.5), (4.0, 1.05), (4.08, .6), (4.1, 0)]
    edge += [(x, -z) for x, z in edge[-2:0:-1]]
    c = (4.8, 0)

    def reach(t):
        d = math.cos(t), math.sin(t)
        best = 1.0
        for p, q in zip(edge, edge[1:] + edge[:1]):
            e = q[0] - p[0], q[1] - p[1]
            det = d[0] * e[1] - d[1] * e[0]
            if abs(det) > 1e-9:
                w = p[0] - c[0], p[1] - c[1]
                r, s = (w[0] * e[1] - w[1] * e[0]) / det, (w[0] * d[1] - w[1] * d[0]) / det
                if r > 0 and -1e-6 <= s <= 1 + 1e-6:
                    best = r
        return best
    base = lambda x: 2.80 - .13 * (x - 3.7)

    def top(t, v):
        R = reach(t)
        r = .25 + (R - .25) * v
        x, z = c[0] + r * math.cos(t), r * math.sin(t)
        seat = max(0.0, min(1.0, (.72 - r) / .14))
        rim = max(0.0, 1 - abs(r - .80) / .2) if R > .95 else 0
        return x, base(x) + .16 - .24 * seat * seat * (3 - 2 * seat) + .06 * rim - .34 * max(0.0, (v - .9) / .1) ** 1.5, z
    sheet(a, span(0, TAU, TAU / 72), 0, 1, 26, top, f, f, .05, out=lambda p: (0, 1, 0))
    for z in (1.3, -1.3):
        beam(a, [(4.35, 2.78, z * .96), (4.0, 2.79, z), (3.62, 2.80, z)], [(.62, .34), (.56, .34), (.5, .4)], f, .08)
        bush(a, (3.6, 2.80, z), 'z', .22, .33, m, k)
    j = sc.part('lower_ball_joint')                                             # pressed into the arm
    joint(j, (5.74, 2.62, 0), m, k)
    sc.mirror(j)
    bolt(a, (4.7, 2.52, .3), (0, -1, 0), .06, m)
    bolt(a, (4.7, 2.52, -.3), (0, -1, 0), .06, m)
    sc.mirror(a)


def upper_arm(sc, m, k):
    a, f = sc.part('upper_control_arm'), k['frame']
    for s in (1, -1):
        beam(a, [(4.3, 5.98, s * 1.12), (4.75, 5.82, s * .98), (5.2, 5.5, s * .42), (5.6, 5.25, s * .1)], [(.4, .34), (.34, .3), (.34, .2), (.36, .14)], f, .07, .12)
        bush(a, (4.3, 5.98, s * 1.12), 'z', .19, .2, m, k)
        bolt(a, (4.3, 6.08, s * .62), 'y', .1, m, .14)
    beam(a, [(4.3, 5.96, -.95), (4.3, 5.96, .95)], (.2, .2), k['cast'], .08)
    soft(a, (5.3, 5.14, -.3), (5.82, 5.26, .3), .06, f)
    j = sc.part('upper_ball_joint')
    joint(j, (5.6, 5.16, 0), m, k, -1, .19)
    soft(j, (5.33, 5.26, -.26), (5.79, 5.31, .26), .05, k['cast'])              # flange, held by four rivets from the factory (Chilton 10-6)
    for x0 in (5.40, 5.72):
        for z in (-.19, .19):
            lathe(j, (x0, 5.31, z), 'y', [(.055, 0), (.045, .03), (0, .04)], m['steel'], 10)
    sc.mirror(j)
    sc.mirror(a)


def knuckle(sc, m, k):
    kn, c = sc.part('front_spindle'), k['cast']
    beam(kn, [(5.74, 2.95, 0), (5.82, 3.2, 0), (5.84, 3.6, 0), (5.72, 4.3, 0), (5.6, 4.85, 0)], [(.36, .3), (.6, .36), (.62, .36), (.38, .28), (.34, .3)], c, .1, .15, up=(1, 0, 0))
    lathe(kn, (5.7, 3.44, 0), 'x', [(0, 0), (.42, 0), (.46, .1), (.4, .24), (.24, .34), (.215, .44), (.20, .98), (.125, 1.38), (.125, 1.76), (0, 1.76)], c, 28)
    beam(kn, [(5.84, 3.25, .12), (5.78, 3.12, .5), (5.66, 3.06, 1.2)], [(.3, .3), (.24, .3), (.3, .22)], c, .08, .12)
    lathe(kn, (5.96, 3.44, 0), 'x', [(.4, 0), (1.22, 0), (1.28, .05), (1.28, .10), (1.22, .06), (.4, .06)], k['frame'], 44)       # splash shield
    for t in (2.6, 3.7):
        soft(kn, (5.72, 3.44 + math.sin(t) * .75 - .15, math.cos(t) * .75 - .15), (5.96, 3.44 + math.sin(t) * .75 + .15, math.cos(t) * .75 + .15), .06, c)
    sc.mirror(kn)


def rotor(sc, m, k):
    a, y = sc.part('front_rotor'), 3.44                                          # 10.5 in across, 1.03 in thick, vented
    for x0 in (6.12, 6.30):
        lathe(a, (x0, y, 0), 'x', [(.78, 0), (1.31, 0), (1.335, .02), (1.335, .062), (1.31, .082), (.78, .082), (.78, 0)], k['disc'], 60)
    lathe(a, (6.2, y, 0), 'x', [(1.18, 0), (1.18, .1)], k['hole'], 60)
    for i in range(36):
        t = TAU * i / 36
        c, s = math.cos(t), math.sin(t)
        for w in (-.018, .018):
            q = lambda r, x: (x, y + r * c - w * s, r * s + w * c)
            n = (0, -s * (1 if w > 0 else -1), c * (1 if w > 0 else -1))
            lay(a, [[q(1.16, 6.2), q(1.16, 6.3)], [q(1.325, 6.2), q(1.325, 6.3)]], [[n, n]] * 2, k['disc'])
    lathe(a, (6.38, y, 0), 'x', [(.82, 0), (.82, .5), (.78, .58), (.42, .6), (.40, .95), (.34, 1.0), (.33, 1.2), (.26, 1.28), (0, 1.28)], k['cast'], 44)
    lathe(a, (6.32, y, 0), 'x', [(.33, .66), (.33, 0), (.42, 0), (.42, .66)], k['cast'], 36)       # hub barrel around the inner bearing
    for i in range(5):
        t = TAU * (i + .5) / 5
        lathe(a, (6.95, y + .6 * math.cos(t), .6 * math.sin(t)), 'x', [(.075, 0), (.075, .6), (.05, .64), (0, .64)], m['steel'], 10)
    sc.mirror(a)


def bearings(sc, m, k):
    """Inner and outer tapered roller bearings of the front hub, grease seal, washer, nut, lock and cotter pin (Chilton 1-27)."""
    a, y = sc.part('front_wheel_bearing'), 3.44
    lathe(a, (6.33, y, 0), 'x', [(.215, 0), (.325, 0), (.325, .06), (.215, .06), (.215, 0)], k['rubber'], 32)       # seal, toward the truck
    for x, d, bore, out, wide in ((6.42, 1, .205, .295, .18), (7.28, -1, .128, .226, .16)):                 # both small ends face each other
        lathe(a, (x, y, 0), (d, 0, 0), [(bore, 0), (bore + .045, 0), (bore + .02, wide), (bore, wide), (bore, 0)], m['steel'], 32)
        lathe(a, (x, y, 0), (d, 0, 0), [(out - .012, .01), (out, .01), (out, wide), (out - .035, wide), (out - .012, .01)], m['steel'], 32)
        for i in range(16):
            t = TAU * i / 16
            c, s = math.cos(t), math.sin(t)
            p, q = (bore + .058, out - .020), (bore + .030, out - .040)
            a0 = (x + d * .015, y + sum(p) / 2 * c, sum(p) / 2 * s)
            a1 = (x + d * (wide - .015), y + sum(q) / 2 * c, sum(q) / 2 * s)
            a.cyl(a0, a1, .020, .016, m['chrome'], segs=8)
    lathe(a, (7.285, y, 0), 'x', [(.128, 0), (.20, 0), (.20, .025), (.128, .025)], m['steel'], 24)
    bolt(a, (7.315, y, 0), 'x', .17, m, .10)
    a.cyl((7.44, y - .17, 0), (7.44, y + .17, 0), .018, .018, m['steel'], segs=6)                              # cotter pin
    sc.mirror(a)


def turned(deg, c=(3.44, 0)):
    """Turns points about the wheel axis."""
    s, q = math.sin(math.radians(deg)), math.cos(math.radians(deg))
    return lambda x, y, z: (x, c[0] + (y - c[0]) * q - (z - c[1]) * s, c[1] + (y - c[0]) * s + (z - c[1]) * q)


def caliper(sc, m, k):
    a, f = sc.part('front_caliper'), turned(22)
    soft(a, (5.72, 2.92, -1.55), (6.08, 3.96, -.72), .14, k['cast'], f)
    soft(a, (6.42, 3.0, -1.5), (6.66, 3.88, -.82), .1, k['cast'], f)
    soft(a, (5.8, 3.0, -1.66), (6.62, 3.88, -1.38), .1, k['cast'], f)
    lathe(a, f(5.72, 3.44, -1.08), (-1, 0, 0), [(.4, 0), (.4, .16), (.34, .24), (0, .24)], k['cast'], 28)
    for y0 in (2.82, 4.06):
        lathe(a, f(5.62, y0, -1.05), 'x', [(0, 0), (.13, 0), (.13, .4), (0, .4)], k['cast'], 14)
        bolt(a, f(5.62, y0, -1.05), (-1, 0, 0), .085, m)
    b = sc.part('front_brake_pads')
    for x0, d in ((6.06, -1), (6.39, 1)):
        soft(b, (x0, 3.02, -1.3), (x0 + .06, 3.86, -.75), .02, k['lining'], f)
        back = sorted((x0 + (0 if d < 0 else .06), x0 + (0 if d < 0 else .06) + d * .045))
        soft(b, (back[0], 2.96, -1.33), (back[1], 3.92, -.73), .015, k['frame'], f)                            # steel backing
    sc.mirror(b)
    h, p = sc.part('front_brake_hose'), f(5.5, 3.6, -1.1)
    top = (4.70, 5.50, -2.0)                                                     # above the rail, beside the upper arm (video of the hose job)
    lathe(h, f(5.58, 3.6, -1.1), (-1, 0, 0), [(0, 0), (.11, 0), (.11, .14), (0, .14)], m['copper'], 16)        # banjo and its bolt
    bolt(h, f(5.44, 3.6, -1.1), (-1, 0, 0), .075, m)
    hose(h, [p, plus(p, (-.25, .3, -.15)), (5.12, 4.85, -1.70), top], .055, k['rubber'], 10, 30)
    lathe(h, plus(top, (.12, -.03, .03)), unit((-.6, .15, -.15)), [(0, 0), (.075, 0), (.075, .22), (0, .22)], m['steel'], 12)
    soft(h, (4.02, 5.05, -2.09), (4.73, 5.65, -2.05), .02, k['frame'])                                        # bracket at the frame
    sc.mirror(a)


def springs(sc, m, k):
    c = sc.part('coil_spring')
    n, turns = 150, 6.2
    pitch = lambda t: 2.86 + 2.22 * min(1.0, max(0.0, (t - .06) / .88))
    hose(c, [(4.85 + .57 * math.cos(TAU * turns * i / n), pitch(i / n), .57 * math.sin(TAU * turns * i / n)) for i in range(n + 1)], .08, k['spring'], 9, n)
    sc.mirror(c)
    s = sc.part('front_shock')
    lathe(s, (4.85, 2.62, 0), 'y', [(0, 0), (.14, 0), (.24, .1), (.24, 1.5), (.2, 1.56), (0, 1.56)], k['shock'], 24)
    lathe(s, (4.85, 4.1, 0), 'y', [(.07, 0), (.07, 1.4), (0, 1.4)], m['chrome'], 14)
    lathe(s, (4.85, 5.32, 0), 'y', [(.18, 0), (.2, .08), (.16, .14), (.06, .15), (.06, .3), (0, .3)], k['rubber'], 18)
    soft(s, (4.72, 2.52, -.4), (4.98, 2.64, .4), .05, m['steel'])
    sc.mirror(s)


def sway(sc, m, k):
    a = sc.part('front_sway_bar')
    # Real 1995 2WD S-series Z83 25mm stabilizer bar: bolted to bottom of front frame rails (z=3.0),
    # arms sweep rearward at y=2.28..2.42 — 6+ cm BELOW tie_rod (y=2.98) & pitman_arm (y=3.14), ZERO clipping!
    half = [(4.85, 2.28, .86), (4.85, 2.32, 1.65), (4.62, 2.38, 2.45), (3.78, 2.45, 3.00), (2.40, 2.42, 3.05)]
    hose(a, half + [(-x, y, z) for x, y, z in half[::-1]], .13, k['frame'], 16, 120)
    for s in (1, -1):
        lathe(a, (s * 4.85, 2.21, .86), 'y', [(0, 0), (.20, 0), (.20, .14), (0, .14)], k['frame'], 18)  # forged end-link eyelet
        soft(a, (s * 3.58, 2.27, 2.80), (s * 3.98, 2.66, 3.22), .10, k['rubber'])                        # GM 3927019 D-bushing
        soft(a, (s * 3.62, 2.24, 2.76), (s * 3.94, 2.80, 3.26), .08, k['frame'])                         # GM 334671 U-clamp
        for z in (2.60, 3.42):
            soft(a, (s * 3.62, 2.68, z - .16), (s * 3.94, 2.76, z + .16), .03, k['frame'])
            bolt(a, (s * 3.78, 2.68, z), (0, -1, 0), .08, m)
    # Vertical end-link (GM 15991383) bolted solidly through lower_control_arm web (y=2.72) down to sway-bar eyelet (y=2.28)
    b = sc.part('front_sway_link')
    lathe(b, (4.85, 2.02, .86), 'y', [(0, 0), (.05, 0), (.05, .98), (0, .98)], m['steel'], 12)
    for y0 in (2.10, 2.34, 2.54, 2.78):
        lathe(b, (4.85, y0, .86), 'y', [(.10, 0), (.16, .03), (.16, .09), (.10, .11)], k['rubber'], 18)
    lathe(b, (4.85, 2.43, .86), 'y', [(.08, 0), (.08, .12)], m['steel'], 12)                             # center spacer sleeve
    for y0, d in ((2.08, (0, -1, 0)), (2.90, (0, 1, 0))):
        lathe(b, (4.85, y0, .86), d, [(.18, 0), (.18, .02), (0, .02)], m['steel'], 18)
        bolt(b, (4.85, y0, .86), d, .08, m, .08)
    sc.mirror(b)


def steering(sc, m, k):
    b, c = sc.part('steering_box'), k['cast']
    # Saginaw power steering gear box bolted to inner left frame rail, sector shaft dropping cleanly below rail
    lathe(b, (4.72, 3.42, 2.65), 'y', [(0, 0), (.16, 0), (.16, .16), (.26, .20), (.28, .42), (.44, .52), (.46, 1.12), (.5, 1.18), (.5, 1.32), (.3, 1.38), (0, 1.38)], c, 32)
    lathe(b, (4.52, 4.95, 3.75), (0, 0, -1), [(0, 0), (.3, 0), (.36, .08), (.36, .3), (.32, .34), (.34, 1.4), (.24, 1.5), (.2, 1.7), (0, 1.7)], c, 32)
    soft(b, (4.15, 3.95, 2.0), (4.7, 4.85, 3.4), .1, c)
    for i in range(4):
        bolt(b, (4.72 + .38 * math.cos(i * 1.57 + .8), 4.88, 2.65 + .38 * math.sin(i * 1.57 + .8)), 'y', .07, m)
    # 3 mounting-ear bolts through outer left frame rail (55 ft-lb Saginaw box bolts)
    for bz, by in ((2.15, 4.10), (2.70, 4.55), (3.18, 4.05)):
        bolt(b, (4.92, by, bz), 'x', .08, m, .08)
    # Rag-joint rubber steering coupler disc & steel flange on rear input shaft (mates directly to column_shaft_joint)
    lathe(b, (4.52, 4.95, 2.08), (0, 0, -1), [(.12, 0), (.12, .08), (.34, .08), (.34, .22), (.12, .22), (.12, .32), (0, .32)], k['rubber'], 20)
    lathe(b, (4.52, 4.95, 2.02), (0, 0, -1), [(.12, 0), (.35, 0), (.35, .05), (.12, .05)], m['steel'], 20)
    for d in (0, .3):
        hose(b, [(4.42 + d * .3, 5.2, 2.9 - d), (4.1, 5.75, 2.9 - d), (3.4, 5.95, 2.6 - d * .5), (2.9, 6.3, 2.0 + d * .4)], .075, k['rubber'], 10, 30)
    p = sc.part('pitman_arm')
    # Forged splined Pitman arm boss clamped on exposed sector shaft below box, with 185 ft-lb sector nut & ball-stud joint into relay rod
    lathe(p, (4.72, 3.16, 2.65), 'y', [(0, 0), (.28, 0), (.28, .28), (0, .28)], c, 20)
    beam(p, [(4.72, 3.30, 2.65), (4.32, 3.26, 2.20), (3.85, 3.14, 1.74)], [(.36, .20), (.26, .18), (.28, .18)], c, .07, .15)
    bolt(p, (4.72, 3.14, 2.65), (0, -1, 0), .17, m, .14)                                # 185 ft-lb sector-shaft nut & lock washer
    lathe(p, (3.85, 2.96, 1.74), 'y', [(0, 0), (.11, 0), (.11, .16), (.22, .16), (.22, .26), (0, .26)], k['rubber'], 16)  # ball-stud dust boot into relay rod
    t = sc.part('tie_rod')
    hose(t, [(0, 2.98, 1.76), (2.4, 2.98, 1.76), (3.2, 3.02, 1.75), (3.95, 3.04, 1.74)], .12, c, 14, 24)
    joint(t, (3.85, 3.06, 1.74), m, k)
    joint(t, (3.05, 3.00, 1.75), m, k, -1, .17)
    hose(t, [(3.05, 2.88, 1.75), (4.3, 2.96, 1.60), (5.66, 3.0, 1.38)], .085, c, 12, 20, True)
    hose(t, [(3.9, 2.94, 1.65), (4.75, 2.97, 1.52)], .135, c, 14, 6)                # adjuster sleeve and its clamps
    for x0 in (4.0, 4.65):
        lathe(t, (x0, 2.945 + (x0 - 4) * .04, 1.63 - (x0 - 4) * .12), 'x', [(.13, -.06), (.175, -.06), (.175, .06), (.13, .06)], m['steel'], 18)
        bolt(t, (x0, 2.74, 1.58), 'x', .05, m)
    joint(t, (5.66, 2.98, 1.38), m, k, 1, .17)
    sc.mirror(t)
    idler = sc.part('idler_arm')                                                # passenger's side, mirrors the pitman arm
    beam(idler, [(-3.85, 3.16, 1.74), (-4.28, 3.36, 2.22), (-4.5, 3.45, 2.6)], (.28, .18), c, .07, .15)
    lathe(idler, (-4.5, 3.35, 2.6), 'y', [(0, 0), (.22, 0), (.22, .7), (0, .7)], c, 18)
    soft(idler, (-4.62, 3.5, 2.3), (-4.17, 4.4, 2.9), .08, c)
    for y0 in (3.75, 4.2):
        bolt(idler, (-4.17, y0, 2.6), 'x', .08, m)


# ---- Rear axle, springs, driveshaft ----

def axle(sc, m, k, L, seat=True):
    a, y, c = sc.part('rear_axle'), 3.44, k['cast']
    half = [(.36, 1.7), (.40, 1.5), (.62, 1.2), (1.0, .85), (1.15, .5), (1.18, 0)]
    lathe(a, (0, y, L), 'x', [(0, -5.6), (.30, -5.6)] + [(.30, -1.9)] + [(r, -x) for r, x in half] + [(r, x) for r, x in half[-2::-1]] + [(.30, 1.9), (.30, 5.6), (0, 5.6)], c, 40)
    lathe(a, (0, y, L - .55), (0, 0, -1), [(1.05, -.4), (1.27, 0), (1.27, .16)], c, 40)
    lathe(a, (0, y, L - .71), (0, 0, -1), [(1.27, 0), (1.27, .05), (1.1, .07), (1.02, .30), (.88, .42), (.4, .52), (0, .53)], k['frame'], 40)
    for i in range(10):
        t = TAU * (i + .5) / 10
        bolt(a, (1.185 * math.cos(t), y + 1.185 * math.sin(t), L - .76), (0, 0, -1), .07, m)
    lathe(a, (0, y + .05, L), (0, .03, 1), [(.95, .5), (.72, 1.0), (.5, 1.45), (.46, 1.85), (.40, 1.9), (.3, 1.95), (.3, 2.05)], c, 32)
    for i in range(5):
        t = TAU * i / 5 + .3
        beam(a, [(.9 * math.cos(t), y + .05 + .9 * math.sin(t), L + .6), (.52 * math.cos(t), y + .1 + .52 * math.sin(t), L + 1.6)], (.1, .16), c, .03, up=(math.cos(t), math.sin(t), 0))
    for s in (1, -1):
        lathe(a, (s * 5.42, y, L), (s, 0, 0), [(.3, -.1), (.62, -.06), (.62, 0), (1.24, 0), (1.28, .08), (1.28, .16)], k['frame'], 44)
        for i in range(4):
            t = TAU * (i + .5) / 4
            bolt(a, (s * 5.36, y + .45 * math.cos(t), L + .45 * math.sin(t)), (-s, 0, 0), .07, m)
        if seat:
            soft(a, (s * 4.72, 2.86, L - .45), (s * 5.38, 3.2, L + .45), .06, k['frame'])                                             # spring seat
        hose(a, [(0, 4.75, L - .1), (s * .5, 4.6, L - .15), (s * 1.6, 3.92, L - .28), (s * 3.4, 3.72, L - .28), (s * 5.0, 3.74, L - .28), (s * 5.30, 4.08, L - .16), (s * 5.36, 4.27, L)], .035, k['line'], 8, 50)
    for s in (1, -1):                                                           # axle shaft flange that carries the drum
        lathe(a, (s * 5.5, y, L), (s, 0, 0), [(.20, 0), (.20, .60), (.72, .62), (.72, .69), (0, .69)], c, 36)
    h = sc.part('rear_brake_hose')
    lathe(h, (0, 4.62, L - .1), 'y', [(0, 0), (.1, 0), (.1, .24), (0, .24)], m['copper'], 10)
    hose(h, [(0, 4.8, L - .1), (.5, 5.25, L + .8), (1.6, 5.5, L + 2.4)], .06, k['rubber'], 10, 24)
    lathe(h, (1.5, 5.48, L + 2.25), unit((1.1, .25, 1.6)), [(0, 0), (.085, 0), (.085, .24), (0, .24)], m['steel'], 12)
    drum_brake(sc, m, k, L)
    d = sc.part('rear_drum')
    lathe(d, (5.6, y, L), 'x', [(1.2, 0), (1.3, 0), (1.3, .08), (1.25, .1), (1.25, .5), (1.2, .6), (.5, .64), (.42, .68), (.42, 1.7), (.36, 1.75), (0, 1.75)], c, 52)
    for i in range(3):
        lathe(d, (5.74 + .13 * i, y, L), 'x', [(1.25, 0), (1.29, .02), (1.29, .05), (1.25, .07)], c, 52)
    for i in range(5):
        t = TAU * (i + .5) / 5
        lathe(d, (6.2, y + .6 * math.cos(t), L + .6 * math.sin(t)), 'x', [(.075, 0), (.075, 1.3), (0, 1.3)], m['steel'], 10)
    sc.mirror(d)


def drum_brake(sc, m, k, L):
    """What the drum hides, laid out as in Chilton 9-10 to 9-14: anchor pin and wheel cylinder on top, star adjuster below, shorter lining in front."""
    a, y = sc.part('rear_brake_shoes'), 3.44
    at = lambda r, deg, s: (y + r * math.cos(math.radians(deg)), L + s * r * math.sin(math.radians(deg)))      # degrees from the top, s=1 front
    X0, X1 = 5.66, 6.14

    def arc(r0, r1, x0, x1, d0, d1, s, mat):
        n = max(6, round((d1 - d0) / 5))
        rings = []
        for i in range(n + 1):
            d = d0 + (d1 - d0) * i / n
            rings.append([(x, *at(r, d, s)) for x, r in ((x0, r0), (x0, r1), (x1, r1), (x1, r0), (x0, r0))])
        for e in range(4):
            P, N = [], []
            for i, q in enumerate(rings):
                d = d0 + (d1 - d0) * i / n
                o = (0, math.cos(math.radians(d)), s * math.sin(math.radians(d)))
                v = ((-1, 0, 0), o, (1, 0, 0), tuple(-c for c in o))[e]
                P.append([q[e], q[e + 1]])
                N.append([v, v])
            lay(a, P, N, mat)
        for q, w in ((rings[0], -1), (rings[-1], 1)):
            d = math.radians(d0 if w < 0 else d1)
            v = (0, -w * math.sin(d), w * s * math.cos(d))
            lay(a, [[q[0], q[1]], [q[3], q[2]]], [[v, v]] * 2, mat)
    for s, l0, l1 in ((1, 42, 132), (-1, 30, 150)):
        arc(1.13, 1.185, X0, X1, l0, l1, s, k['lining'])
        arc(1.10, 1.13, X0, X1, 22, 157, s, k['cast'])                          # table
        arc(.84, 1.10, 5.885, 5.925, 20, 157, s, k['cast'])                     # web
        yy, zz = at(.97, 90, s)                                                 # hold-down spring and cup
        coil(a, (5.94, yy, zz), (6.10, yy, zz), .06, .012, 4, m['steel'])
        lathe(a, (6.10, yy, zz), 'x', [(.085, 0), (.085, .025), (0, .025)], m['steel'], 16)
        yy, zz = at(.93, 42, s)                                                 # return spring up to the anchor pin
        coil(a, (6.0, y + 1.03, L + s * .05), (5.96, yy, zz), .055, .013, 9, m['steel'])
    lathe(a, (5.43, y + 1.03, L), 'x', [(0, 0), (.075, 0), (.075, .58), (.10, .58), (.10, .63), (0, .63)], m['steel'], 16)          # anchor pin
    yb = y - .90                                                                # star adjuster and the spring across it
    a.cyl((5.905, yb, L - .36), (5.905, yb, L + .36), .05, .05, m['steel'], segs=12)
    lathe(a, (5.905, yb, L + .05), 'z', [(0, 0), (.11, 0), (.11, .06), (0, .06)], m['steel'], 18)
    for i in range(18):
        t = TAU * i / 18
        bx, by = 5.905 + .115 * math.cos(t), yb + .115 * math.sin(t)
        a.cyl((bx, by, L + .05), (bx, by, L + .11), .012, .012, m['steel'], segs=5)
    coil(a, (5.98, yb + .12, L - .42), (5.98, yb + .12, L + .42), .05, .012, 10, m['steel'])
    beam(a, [(5.80, y + .62, L - .74), (5.80, y + .62, L + .74)], (.03, .13), k['frame'], .01, up=(0, 1, 0))        # parking brake strut
    beam(a, [(5.84, *at(.96, 28, -1)), (5.84, *at(.88, 75, -1)), (5.84, *at(.93, 140, -1))], (.03, .15), k['frame'], .01, up=(1, 0, 0))    # parking brake lever
    beam(a, [(5.96, *at(.99, 62, -1)), (5.96, *at(.95, 105, -1)), (5.96, *at(.93, 160, -1))], (.14, .03), m['steel'], .01, up=(1, 0, 0))    # actuator lever
    a.cyl((5.97, y + 1.0, L - .05), (5.97, *at(.99, 62, -1)), .014, .014, m['steel'], segs=6)                  # actuator link
    sc.mirror(a)

    w, yc = sc.part('wheel_cylinder'), y + .83
    lathe(w, (5.70, yc, L), 'z', [(0, -.27), (.13, -.27), (.13, .27), (0, .27)], k['cast'], 24)
    for s in (1, -1):
        lathe(w, (5.70, yc, L + s * .25), (0, 0, s), [(.14, 0), (.14, .05), (.07, .10), (0, .10)], k['rubber'], 20)              # dust boot
        w.cyl((5.72, yc, L + s * .33), (5.89, yc - .02, L + s * .47), .03, .03, m['steel'], segs=8)                          # push rod to the shoe
        bolt(w, (5.38, yc + .05, L + s * .16), (-1, 0, 0), .05, m)
    soft(w, (5.43, yc - .12, L - .2), (5.62, yc + .12, L + .2), .03, k['cast'])
    lathe(w, (5.43, yc, L), (-1, 0, 0), [(.05, 0), (.05, .08), (0, .08)], m['steel'], 10)                         # brake line port
    lathe(w, (5.43, yc + .16, L), (-1, 0, 0), [(.035, 0), (.035, .12), (.02, .17), (0, .17)], m['steel'], 10)     # bleeder
    sc.mirror(w)


def leaves(sc, m, k, L):
    a, x = sc.part('leaf_spring'), 5.05
    y = curve((-5.9, 3.95), (-4.4, 3.45), (-2.9, 3.06), (0, 2.80), (2.9, 2.98), (4.4, 3.22), (5.9, 3.55))
    for i, (b, f, t) in enumerate(((5.75, 5.75, .075), (4.9, 4.7, .075), (3.6, 3.4, .075), (2.6, 2.4, .13))):
        zs = span(-b, f, .45)
        drop = .085 * i + (.03 if i == 3 else 0)
        beam(a, [(x, y(z) - drop, L + z) for z in zs], (.635, t), k['spring'], .02)
    for z, yy in ((5.9, 3.55), (-5.9, 3.95)):
        lathe(a, (x, yy + .08, L + z), 'x', [(.0, -.32), (.2, -.32), (.2, .32), (0, .32)], k['spring'], 20)
        for s in (1, -1):
            lathe(a, (x + s * .32, yy + .08, L + z), (s, 0, 0), [(.15, 0), (.15, .03), (0, .03)], k['rubber'], 16)
            bolt(a, (x + s * .40, yy + .08, L + z), (s, 0, 0), .1, m)
    for s in (1, -1):                                                           # shackle at the back
        beam(a, [(x + s * .37, 4.03, L - 5.9), (x + s * .37, 4.6, L - 6.2)], (.06, .36), k['frame'], .02, up=(0, .3, -1))
    for z in (-1.9, 1.9):
        soft(a, (x - .36, y(z) - .34, L + z - .1), (x + .36, y(z) + .06, L + z + .1), .02, k['frame'])
    soft(a, (4.66, 2.28, L - .55), (5.44, 2.40, L + .55), .05, k['frame'])
    lo = SHOCK(L)[0]                                                            # ear and stud for the shock
    soft(a, (4.56, 2.30, lo[2] - .22), (4.68, lo[1] + .2, lo[2] + .22), .03, k['frame'])
    a.cyl((4.60, lo[1], lo[2]), (lo[0] - .12, lo[1], lo[2]), .07, .07, m['steel'], segs=12)
    for z in (-.36, .36):                                                       # U-bolts over the tube
        for xx in (4.70, 5.40):
            lathe(a, (xx, 2.2, L + z), 'y', [(0, 0), (.055, 0), (.055, 1.3), (0, 1.3)], m['steel'], 10)
            bolt(a, (xx, 2.28, L + z), (0, -1, 0), .09, m, .11)
        hose(a, [(4.70, 3.48, L + z), (4.76, 3.76, L + z * .7), (5.05, 3.84, L + z * .55), (5.34, 3.76, L + z * .7), (5.40, 3.48, L + z)], .055, m['steel'], 10, 24)
    sc.mirror(a)
    s = sc.part('rear_shock')
    # Bottom stud points inward off the spring's anchor plate, top bolts to a shelf inside the rail:
    # GM 1994 rear suspension Fig. 2 and the photos in Chilton 10-3 and 10-13, looked at only.
    # Videos of a 1995 S10 from below put the top near the bed floor, ahead of the sway bar link. The exact spot is an estimate.
    lo, hi = SHOCK(L)
    d, n = unit(plus(hi, lo, -1)), math.dist(lo, hi)
    lathe(s, lo, d, [(0, .1), (.17, .12), (.20, .2), (.20, n * .55), (.16, n * .57)], k['shock'], 24)
    lathe(s, lo, d, [(.235, n * .46), (.235, n - .3), (.17, n - .22), (0, n - .2)], k['shock'], 24)
    for p in (lo, hi):
        lathe(s, p, 'x', [(0, -.15), (.15, -.15), (.15, .15), (0, .15)], k['rubber'], 18)
    lathe(s, plus(lo, (-.15, 0, 0)), (-1, 0, 0), [(.15, 0), (.15, .03), (0, .03)], m['steel'], 18)
    bolt(s, plus(lo, (-.18, 0, 0)), (-1, 0, 0), .1, m)
    s.cyl(plus(hi, (-.34, 0, 0)), plus(hi, (.34, 0, 0)), .05, .05, m['steel'], segs=10)
    for x0 in (-.27, .27):                                                      # two bolts up into the shelf
        soft(s, plus(hi, (x0 - .08, -.06, -.1)), plus(hi, (x0 + .08, .06, .1)), .02, m['steel'])
        s.cyl(plus(hi, (x0, 0, 0)), plus(hi, (x0, .30, 0)), .035, .035, m['steel'], segs=8)
        bolt(s, plus(hi, (x0, -.06, 0)), (0, -1, 0), .07, m)
    sc.mirror(s)


def driveshaft(sc, m, k, L, p=(0, 4.42, -11.75), q=None):
    a, q = sc.part('driveshaft'), q or (0, 3.56, L + 2.2)
    d, n = unit(plus(q, p, -1)), math.dist(p, q)
    lathe(a, p, d, [(0, -.6), (.24, -.6), (.24, .0), (.3, .1), (.3, .3)], m['steel'], 24)
    lathe(a, p, d, [(.2, .62), (.36, .85), (.38, .95), (.38, n - .95), (.36, n - .85), (.2, n - .62)], k['line'], 32)
    side = unit(cross(d, (0, 1, 0)))
    up = cross(side, d)
    for h, first in ((.48, True), (n - .48, False)):                            # universal joints
        c = plus(p, d, h)
        for v in (side, up):
            lathe(a, c, v, [(0, -.42), (.11, -.42), (.11, .42), (0, .42)], m['steel'], 14)
        for v, w in ((side, -1 if first else 1), (up, 1 if first else -1)):
            for s in (1, -1):
                e = plus(c, v, s * .36)
                beam(a, [plus(e, d, w * .32), plus(e, d, -w * .1)], (.16, .34) if v is up else (.34, .16), k['cast'], .05, up=side)
    lathe(a, q, d, [(.34, -.1), (.36, 0), (.36, .1), (0, .1)], k['cast'], 24)


# ---- Tank and exhaust ----

def tank(sc, m, k, L, cfg):
    a, lo, hi = sc.part('fuel_tank'), (.65, 3.0, L + 3.9), (3.55, 5.4, L + 13.7)
    under = cfg['cab_rear'] + .1                                                # the front end is lower, below the cab floor

    soft(a, lo, (hi[0], hi[1], under - .3), .38, k['tank'], None, 4)
    soft(a, (lo[0], lo[1], under - 1.4), (hi[0], 4.40, hi[2]), .38, k['tank'], None, 4)
    for i in range(6):
        z = lo[2] + 1.0 + 1.56 * i
        beam(a, [(1.1, 2.99, z), (3.1, 2.99, z)], (.5, .09), k['tank'], .04, 1)
    for z in (lo[2] + 2.4, hi[2] - 2.4):                                        # straps
        w = [(.60, 5.45), (.60, 3.25), (.72, 3.0), (.95, 2.93), (3.25, 2.93), (3.48, 3.0), (3.61, 3.25), (3.61, 5.45)]
        if z > under - .4:
            w = [(x0, min(y0, 4.42)) for x0, y0 in w]
        for (x0, y0), (x1, y1) in zip(w, w[1:]):
            beam(a, [(x0, y0, z), (x1, y1, z)], (.32, .04), m['steel'], .015, 5, up=(0, 1, 0) if abs(x1 - x0) > abs(y1 - y0) else (1, 0, 0))
        bolt(a, (3.0, 2.90, z), (0, -1, 0), .08, m)
    lathe(a, (2.1, 5.38, L + 8.3), 'y', [(.62, 0), (.62, .1), (.5, .14), (0, .14)], m['steel'], 28)
    # Fuel filler & vent hoses stay strictly BELOW bed floor/cross-sills (y<=5.48) out past inner bed wall (x>7.2),
    # then turn up inside the hollow double-wall left bedside cavity (x=7.45..7.85) to the fuel filler door — ZERO bed clipping!
    hose(a, [(3.4, 4.90, L + 6.0), (4.8, 5.28, L + 6.0), (6.5, 5.42, L + 6.0), (7.48, 5.62, L + 6.0), (7.72, 6.55, L + 6.0), (7.88, 7.55, L + 6.0)], .19, k['rubber'], 16, 40)
    hose(a, [(3.4, 5.15, L + 6.5), (4.8, 5.46, L + 6.4), (6.5, 5.56, L + 6.3), (7.48, 5.82, L + 6.2), (7.72, 6.72, L + 6.2), (7.88, 7.72, L + 6.2)], .08, k['rubber'], 10, 40)


def exhaust(sc, m, k, L):
    a, p = sc.part('exhaust_system'), k['pipe']
    hose(a, [(2.85, 6.0, -2.85), (2.75, 5.2, -3.4), (2.45, 4.0, -4.4), (1.7, 3.12, -4.95), (.2, 3.0, -5.15), (-1.3, 3.0, -5.6), (-2.1, 3.02, -6.6)], .25, p, 20, 70)
    hose(a, [(-2.85, 6.0, -2.85), (-2.8, 5.2, -3.4), (-2.6, 4.0, -4.5), (-2.3, 3.15, -5.8), (-2.2, 3.02, -7.0), (-2.2, 3.0, -9.5), (-2.2, 3.1, -11.8)], .27, p, 20, 70)
    for s in (1, -1):
        soft(a, (s * 2.45, 5.98, -3.2), (s * 3.25, 6.1, -2.5), .05, p)
        bolt(a, (s * 2.56, 5.98, -2.85), (0, -1, 0), .08, m)
        bolt(a, (s * 3.14, 5.98, -2.85), (0, -1, 0), .08, m)
    c = (-2.2, 3.15, -11.7)                                                     # converter
    lathe(a, c, (0, 0, -1), [(.28, 0), (.32, .1), (.62, .65), (.64, .7), (.64, 3.0), (.62, 3.05), (.32, 3.6), (.27, 3.7)], k['muffler'], 32, lambda t: 1 - .16 * math.sin(t) ** 2)
    soft(a, (-3.0, 2.99, -15.0), (-1.4, 3.05, -12.2), .02, k['muffler'])
    lathe(a, (-1.82, 3.1, -11.2), (.8, .6, 0), [(0, -.2), (.12, -.2), (.12, .15), (.09, .16), (.09, .5), (0, .5)], m['steel'], 12)   # oxygen sensor boss on the pipe
    lo, hi = (-3.15, 2.72, L + 3.4), (-1.3, 3.98, L + 9.2)
    hose(a, [(-2.2, 3.15, -15.3), (-2.2, 3.2, (hi[2] - 15.3) / 2), (-2.2, 3.3, hi[2] - .1)], .26, p, 20, 30)
    soft(a, lo, hi, .6, k['muffler'], n=5)
    for z in (lo[2] + .5, hi[2] - .5):
        beam(a, [((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z + s * .04) for s in (-1, 1)], (hi[0] - lo[0] + .05, hi[1] - lo[1] + .05), p, .62, 1)
    end = L - 5.4
    hose(a, [(-2.2, 3.4, lo[2] + .1), (-2.25, 3.65, L + 2.5), (-2.35, 4.5, L + 1.4), (-2.45, 4.72, L), (-2.7, 4.5, L - 1.4), (-2.95, 4.1, L - 2.7), (-3.1, 3.7, L - 3.6), (-3.65, 3.3, L - 4.5), (-4.9, 3.12, L - 5.0), (-6.85, 3.1, end)], .22, p, 20, 80)
    for x0, y0, z in ((-2.2, 3.5, -16.4), (-2.6, 4.6, L - 1.2), (-3.1, 3.72, L - 3.55)):   # hangers
        lathe(a, (x0, y0 - .32, z), 'z', [(.27, -.06), (.31, -.06), (.31, .06), (.27, .06)], m['steel'], 20)
        soft(a, (x0 - .14, y0, z - .05), (x0 + .14, y0 + .7, z + .05), .03, k['rubber'])


# ---- Transmission and oil pan ----

def gearbox(sc, m, k, lines=True):
    a, c = sc.part('trans_4l60e'), k['case']
    p, d = (0, 5.3, -3.7), unit((0, -.105, -1))
    lathe(a, p, d, [(0, 0), (1.86, 0), (1.86, .14), (1.74, .2), (1.7, .9), (1.5, 1.7), (1.32, 2.2), (1.24, 2.3), (1.24, 5.9), (1.12, 6.0)], c, 48)
    lathe(a, p, d, [(1.16, 6.0), (1.16, 6.14), (.86, 6.2), (.68, 6.9), (.56, 7.4), (.5, 8.0), (.42, 8.06), (.3, 8.06)], c, 36)
    at, _ = around(p, d)
    for i in range(16):                                                         # ribs of the bell and the case
        t = TAU * i / 16
        hose(a, [at(1.76, .15, t), at(1.72, .9, t), at(1.52, 1.7, t), at(1.27, 2.3, t)], .055, c, 8, 12)
        if i % 2:
            hose(a, [at(1.25, 2.4, t), at(1.25, 5.8, t)], .05, c, 8, 2)
        if i % 3 == 0:
            hose(a, [at(1.05, 6.1, t), at(.7, 6.85, t), at(.52, 7.8, t)], .05, c, 8, 8)
    for h in (3.4, 4.6):
        lathe(a, p, d, [(1.24, h), (1.30, h + .03), (1.30, h + .12), (1.24, h + .15)], c, 48)
    for i in range(8):
        t = TAU * (i + .5) / 8
        bolt(a, at(1.8, .14, t), d, .08, m)
        bolt(a, at(1.03, 6.17, t), d, .06, m)
    soft(a, (-1.5, 3.74, -9.6), (1.5, 4.75, -5.9), .12, c)
    lathe(a, (-1.42, 4.75, -7.2), (-1, .1, 0), [(.42, 0), (.42, .16), (.34, .24), (0, .24)], c, 24)                       # servo cover
    lathe(a, (1.5, 4.35, -8.0), 'x', [(.1, 0), (.1, .3), (0, .3)], m['steel'], 12)                                      # shift shaft and lever
    beam(a, [(1.72, 4.3, -8.0), (1.76, 4.75, -7.95), (1.76, 5.0, -7.9)], (.06, .2), m['steel'], .02, .2, up=(0, 0, 1))
    for i in (0, 1) if lines else ():                                           # cooler lines, right side
        hose(a, [(-1.45, 4.85 + .3 * i, -6.2), (-1.95, 4.6 + .2 * i, -5.4), (-2.15, 4.1 + .2 * i, -3.6), (-2.2, 3.7 + .2 * i, -1.6), (-2.5, 4.3 + .16 * i, .9), (-3.1, 4.3 + .16 * i, 3.4), (-3.6, 4.35 + .5 * i, 4.7)], .045, k['line'], 8, 70)
    q = sc.part('trans_pan')
    soft(q, (-1.62, 3.68, -9.62), (1.62, 3.76, -5.82), .03, k['frame'])
    soft(q, (-1.38, 3.12, -9.38), (1.38, 3.72, -6.06), .2, k['frame'], n=3)
    for x0 in (-.8, 0, .8):
        beam(q, [(x0, 3.115, -9.0), (x0, 3.115, -6.45)], (.34, .07), k['frame'], .03, 3)
    b = sc.part('trans_pan_bolts')
    for z in (-9.3, -8.4, -7.5, -6.6, -6.0):
        for x0 in (-1.5, 1.5):
            bolt(b, (x0, 3.68, z), (0, -1, 0), .075, m)
    for x0 in (-.8, 0, .8):
        for z in (-9.5, -5.94):
            bolt(b, (x0, 3.68, z), (0, -1, 0), .075, m)


def oil_pan(sc, m, k):
    a = sc.part('oil_pan')
    soft(a, (-1.62, 4.62, -3.6), (1.62, 4.72, 1.92), .03, k['frame'])
    soft(a, (-1.35, 3.75, -3.3), (1.35, 4.68, 1.7), .22, k['frame'], n=3)
    soft(a, (-1.35, 3.08, -3.38), (1.35, 4.3, -1.25), .24, k['frame'], n=3)
    beam(a, [(0, 3.12, -1.5), (0, 3.7, -1.12), (0, 3.95, -.4)], (2.5, .3), k['frame'], .1, .2)
    for z in (-3.0, -2.0, -1.0, 0, 1.0, 1.6):
        for x0 in (-1.5, 1.5):
            bolt(a, (x0, 4.62, z), (0, -1, 0), .06, m)
    f = sc.part('oil_filter')
    lathe(f, (2.15, 3.7, -2.5), 'y', [(0, .03), (.3, .03), (.36, 0), (.44, .08), (.46, .2), (.46, 1.12), (.48, 1.15), (.48, 1.24), (0, 1.24)], m['oil_filter'], 36)
    for i in range(14):
        t = TAU * i / 14
        hose(f, [(2.15 + .455 * math.cos(t), 3.76, -2.5 + .455 * math.sin(t)), (2.15 + .465 * math.cos(t), 4.05, -2.5 + .465 * math.sin(t))], .02, m['oil_filter'], 6, 2)


def spare_tire(sc, m, k, L):
    """Under-bed full-size spare tire (P205/75R15 on black steel rim) winched horizontally under the rear crossmember."""
    sp = sc.part('spare_tire')
    zc = L - 5.9
    # Horizontal tire carcass (y = 2.65..4.55, outer radius 3.38)
    lathe(sp, (0, 0, zc), 'y', [
        (1.92, 2.72), (2.75, 2.66), (3.22, 2.78), (3.38, 3.10), (3.40, 3.60),
        (3.38, 4.10), (3.22, 4.42), (2.75, 4.54), (1.92, 4.48),
    ], k['rubber'], 40)
    # Black stamped steel spare rim + center hoist retainer plate & cable
    lathe(sp, (0, 0, zc), 'y', [
        (0, 3.15), (1.55, 3.15), (1.94, 2.74), (1.94, 4.46), (1.55, 4.15), (0, 4.15),
    ], k['frame'], 32)
    lathe(sp, (0, 0, zc), 'y', [(0, 2.98), (.52, 2.98), (.52, 3.16), (0, 3.16)], m['steel'], 18)  # hoist T-bar retainer
    sp.cyl((0, 4.15, zc), (0, 5.45, zc), .04, .04, m['steel'], segs=8)                            # winch cable up to hoist


def build(sc, m, cfg):
    k, L = paints(sc), -cfg['wheelbase']
    frame(sc, m, k, L, cfg)
    cradle(sc, m, k)
    rotor(sc, m, k)
    bearings(sc, m, k)
    caliper(sc, m, k)
    axle(sc, m, k, L)
    leaves(sc, m, k, L)
    driveshaft(sc, m, k, L)
    lower_arm(sc, m, k)
    upper_arm(sc, m, k)
    knuckle(sc, m, k)
    springs(sc, m, k)
    sway(sc, m, k)
    steering(sc, m, k)
    tank(sc, m, k, L, cfg)
    exhaust(sc, m, k, L)
    gearbox(sc, m, k)
    oil_pan(sc, m, k)
    spare_tire(sc, m, k, L)
