"""Frame, suspension, steering, axle, exhaust, transmission and tank, one function each. Same units and axes as kinger.py (1 = 10 cm).

Known: wheelbase, tire, rotor (10.5 x 1.03 in), leaf width, tank crossmember 39.6 in long. Shapes: from drawings of the frame and photos of the same parts on
sale, looked at only. Rail heights, pipe and line routes: estimates by eye, not measured on a truck.
"""
import math

from engine import TAU, around, bolt, cross, hose, lathe, lay, plus, soft, unit
import doors
import service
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
    return dict(cover=mat('shaft_cover', (.55, .12, .07, 1.0), 0, .7), lining=mat('brake_lining', (.19, .15, .115, 1.0), 0, .95), frame=mat('frame_steel', (.050, .043, .038, 1.0), .25, .78), cast=mat('cast_iron', (.115, .095, .082, 1.0), .35, .78), pipe=mat('pipe', (.20, .135, .095, 1.0), .35, .75),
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


# The rail is narrower beside the spring pocket and behind it, where the tire swings in at full lock: so much is missing outside, and
# so far the inner face moves toward the engine (negative). Estimates: the least that leaves the tire free
OUT = curve((-4.2, 0), (-3.1, .44), (-2.6, .56), (-1.5, .56), (-.85, .30), (.85, .30), (1.45, 0))
IN = curve((-4.2, 0), (-2.9, -.20), (-1.4, -.20), (-.85, 0))


def frame(sc, m, k, L, cfg):
    fr, f = sc.part('frame_rails'), k['frame']
    end = cfg['rear_bumper'] + .9
    x, y, h = rail(L, end)
    zs = span(end, 7.3, .5)
    for s in (1, -1):
        ways = sorted(set(zs + span(-4.0, 1.5, .25)), reverse=zs[0] > zs[-1])
        beam(fr, [(s * (x(z) + (IN(z) - OUT(z)) / 2), y(z), z) for z in ways], [(.75 - OUT(z) - IN(z), h(z)) for z in ways], f)
        face = lambda z, side: (s * (x(z) + (.375 - OUT(z) if side > 0 else IN(z) - .375)), 0, z)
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

    # Transmission crossmember: humps over the exhaust, pad in the middle
    z = -10.3
    beam(fr, [(-4.4, 3.0, z), (-3.7, 3.25, z), (-3.0, 3.85, z), (-1.6, 3.85, z), (-.95, 3.35, z), (0, 3.3, z), (1.6, 3.3, z), (3.2, 3.15, z), (4.4, 2.95, z)], (.8, .42), f, .07, .2)
    soft(fr, (-.7, 3.5, z - .35), (.7, 3.62, z + .35), .05, f)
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
        xx = lambda q: x(q) - .375 + IN(q) - .055
        qs = [-3.4, -5.3, -6.8, -9, -13, L + 9.5, L + 7, L + 4.2, L + 2.4]
        hose(fr, [(xx(q), yy(q), q) for q in qs], r, k['line'], 8, 60)
    for q in span(L + 9.5, -8, 2.6):
        soft(fr, (x(q) + IN(q) - .5, y(q) - .52, q - .09), (x(q) + IN(q) - .36, y(q) + .02, q + .09), .02, k['rubber'])


def cradle(sc, m, k):
    """Front crossmember under the engine with the spring towers and the ears for the arms."""
    fc, f = sc.part('front_crossmember'), k['frame']
    beam(fc, [(-3.5, 4.4, 0), (-3.1, 4.1, 0), (-2.4, 3.3, 0), (-1.7, 2.85, 0), (0, 2.72, 0), (1.7, 2.85, 0), (2.4, 3.3, 0), (3.1, 4.1, 0), (3.5, 4.4, 0)], [(2.3, .9), (2.1, .85)] + [(1.8, .7)] * 5 + [(2.1, .85), (2.3, .9)], f, .1, .2)
    for s in (1, -1):
        # Spring pocket: a deep round cup, open below. In its roof a collar centers the spring, and the shock's stem goes up through the middle
        lathe(fc, (s * SPRING, 0, 0), 'y', [(.77, 4.42), (.82, 4.42), (.82, 4.47), (.80, 4.52), (.80, 5.20), (.755, 5.34), (.62, 5.37), (.10, 5.37), (.10, 5.33), (.27, 5.33), (.29, 5.21), (.33, 5.21),
                                            (.37, 5.325), (.72, 5.325), (.757, 5.25), (.755, 4.52), (.77, 4.42)], f, 48)
        for z in (-.87, .87):
            soft(fc, (min(s * 3.5, s * 4.75), 4.6, z - .11), (max(s * 3.5, s * 4.75), 5.2, z + .11), .06, f)
        for z in (-LEG, LEG):
            beam(fc, [(s * 3.65, 4.4, z * .95), (s * 3.62, 3.4, z), (s * 3.65, 2.6, z)], (.55, .42), f, .06, up=(1, 0, 0))
        # Bracket of the upper arm shaft: two upright plates with a round ear each and the shock's stem between them, after GM's drawing (figure 1)
        ear = lambda z: 5.98 + math.sqrt(max(0.0, .235 ** 2 - (abs(z) - .62) ** 2)) if abs(abs(z) - .62) < .235 else 5.70 if abs(z) < .62 else 5.98 - 6 * (abs(z) - .855)
        for q in (-1, 1):
            sheet(fc, sorted(set(q * z for z in span(.36, .95, .05) + [.62 + d for d in (-.234, -.21, .21, .234)])), lambda z: 5.34 if abs(z) < .80 else 5.05, ear, 6,
                  lambda z, y, s=s: (s * 4.53, y, z), f, f, .07, out=lambda p, s=s: (s, 0, 0))
        for z in (-.95, .95):
            beam(fc, [(s * 4.49, 5.1, z), (s * 4.49, 5.42, z)], (.12, .08), f, .02)
        for x0, y0 in ((1.0, 2.38), (0, 2.37), (2.2, 2.78)):
            disc(fc, (s * x0, y0 - .02, 0), (0, -1, 0), .16, k['hole'], .012)
        beam(fc, [(s * 1.9, 3.0, -.9), (s * 2.2, 3.2, -2.0)], (.9, .08), f, .03)


# ---- Front suspension and steering ----

# Springs listed for the 1995 S10/Sonoma 2WD are 5.5 in across and 10.75 in long at ride height (Moog 5658 to 5662). Places are estimates
SPRING, SEAT, ROOF, COIL, WIRE, TURNS = 4.62, 2.57, 5.28, .62, .08, 6.7          # middle, lower and upper seat, mean radius, wire radius, turns
LEG, END = 1.12, math.radians(14)                                               # pivots of the lower arm, before and behind the axle; where the lower end of the spring stops


def climb(t):
    """How high the spring's wire is after t turns. Its lower end winds on like a screw, its upper turn is flat (Haynes 10-7)."""
    rate = lambda q: .16 if q < .55 else .16 + .84 * min(1, (q - .55) / .25) if q < TURNS - 1.1 else max(0.0, (TURNS - .85 - q) / .25)
    add = lambda a, b: sum(rate(a + (b - a) * (i + .5) / 200) for i in range(200)) * (b - a) / 200
    return (ROOF - SEAT - 2 * WIRE) * add(0, t) / add(0, TURNS)

def lower_arm(sc, m, k):
    a, f = sc.part('lower_control_arm'), k['frame']
    edge = [(6.0, 0), (5.95, .2), (5.75, .34), (5.3, .66), (4.75, 1.01), (4.15, 1.30), (3.93, 1.30), (3.90, .98), (3.82, .6), (3.80, 0)]
    edge += [(x, -z) for x, z in edge[-2:0:-1]]
    c, hole = (SPRING, 0), .38
    ramp = [climb(.55 * i / 20) for i in range(21)]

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

    def seat(t):                                                                # the seat climbs with the wire and drops back where its end stops
        q = ((END - t) / TAU) % 1
        return SEAT + (ramp[min(20, int(q / .55 * 20))] if q < .55 else ramp[20] * (1 - (q - .55) / .45))

    def top(t, v):
        R = reach(t)
        r = hole + (.83 - hole) * v / .7 if v < .7 else .83 + (max(R, .84) - .83) * (v - .7) / .3    # rows follow the round seat first, then the outline
        x, z = c[0] + r * math.cos(t), r * math.sin(t)
        w = max(0.0, min(1.0, (.82 - r) / .08))
        w = w * w * (3 - 2 * w)
        lip = .05 * max(0.0, 1 - (r - hole) / .04)                              # the edge of the big hole is folded down
        rim = max(0.0, 1 - abs(r - .90) / .10) * min(1.0, max(0.0, (R - 1) / .2))
        fold = .30 * max(0.0, (v - .88) / .12) ** 1.5 * min(1.0, max(0.0, (R - .84) / .1))
        return x, (base(x) + .16 + .05 * rim) * (1 - w) + seat(t) * w - lip - fold, z
    sheet(a, sorted(set(span(0, TAU, TAU / 144) + [END - .02, END + .02])), 0, 1, 34, top, f, f, .05, out=lambda p: (0, 1, 0))
    for t in (END - .10, END + .36):                                      # drain holes: the end of the spring covers one and leaves the other open
        disc(a, (c[0] + COIL * math.cos(t), seat(t) + .002, COIL * math.sin(t)), 'y', .045, k['hole'], .004)
        disc(a, (c[0] + COIL * math.cos(t), seat(t) - .052, COIL * math.sin(t)), (0, -1, 0), .045, k['hole'], .004)
    soft(a, (COIL - .09, SEAT - .02, .02), (COIL + .09, SEAT + .10, .09), .02, f,                               # stop for the end of the spring
         lambda u, y, w: (c[0] + u * math.cos(END) - w * math.sin(END), y, u * math.sin(END) + w * math.cos(END)))
    for z in (.43, -.43):                                                       # clip nuts for the shock
        soft(a, (c[0] - .09, SEAT - .055, z - .07), (c[0] + .09, SEAT + .045, z + .07), .02, k['cast'])
    for z in (LEG, -LEG):
        beam(a, [(4.35, 2.78, z * .95), (4.0, 2.79, z), (3.62, 2.80, z)], [(.50, .32), (.46, .34), (.40, .40)], f, .08)
        bush(a, (3.6, 2.80, z), 'z', .22, .26, m, k)
    j = sc.part('lower_ball_joint')                                             # pressed into the arm
    joint(j, (5.74, 2.62, 0), m, k)
    sc.mirror(j)
    sc.mirror(a)


def upper_arm(sc, m, k):
    a, f = sc.part('upper_control_arm'), k['frame']
    for s in (1, -1):
        beam(a, [(4.3, 5.98, s * 1.12), (4.75, 5.82, s * .98), (5.2, 5.5, s * .42), (5.6, 5.25, s * .1)], [(.4, .34), (.34, .3), (.34, .2), (.36, .14)], f, .07, .12)
        bush(a, (4.3, 5.98, s * 1.12), 'z', .19, .2, m, k)
    beam(a, [(4.3, 5.96, -.95), (4.3, 5.96, .95)], (.2, .2), k['cast'], .08)
    soft(a, (5.44, 5.14, -.3), (5.82, 5.26, .3), .06, f)
    j = sc.part('upper_ball_joint')
    joint(j, (5.6, 5.16, 0), m, k, -1, .19)
    soft(j, (5.45, 5.26, -.26), (5.79, 5.31, .26), .05, k['cast'])              # flange, held by four rivets from the factory (Chilton 10-6)
    for x0 in (5.50, 5.74):
        for z in (-.19, .19):
            lathe(j, (x0, 5.31, z), 'y', [(.055, 0), (.045, .03), (0, .04)], m['steel'], 10)
    sc.mirror(j)
    sc.mirror(a)
    # Two bolts per side go in from the wheel side, nuts toward the engine; U-shaped shims sit between bracket and shaft.
    # Seen in repair videos; three shims at the rear and two at the front are only an example, every truck has its own stack.
    w = sc.part('alignment_shims')
    for z, n in ((.62, 2), (-.62, 3)):
        w.cyl((4.62, 5.98, z), (4.08, 5.98, z), .062, .062, m['steel'], segs=14)
        bolt(w, (4.53, 5.98, z), 'x', .12, m, .09)
        lathe(w, (4.545, 5.98, z), 'x', [(.21, 0), (.21, .012), (.12, .03)], m['steel'], 16)                        # lock clip that grips the bolt head
        bolt(w, (4.20, 5.98, z), (-1, 0, 0), .11, m, .10)
        for i in range(n):
            x = 4.405 + i * .018
            soft(w, (x, 5.80, z - .13), (x + .013, 6.20, z + .13), .004, k['line'])
    sc.mirror(w)


def knuckle(sc, m, k):
    kn, c = sc.part('front_spindle'), k['cast']
    beam(kn, [(5.74, 2.95, 0), (5.82, 3.2, 0), (5.84, 3.6, 0), (5.74, 4.3, 0), (5.67, 4.85, 0)], [(.36, .3), (.6, .36), (.62, .36), (.38, .28), (.34, .3)], c, .1, .15, up=(1, 0, 0))
    lathe(kn, (5.7, 3.44, 0), 'x', [(0, 0), (.42, 0), (.46, .1), (.4, .24), (.24, .34), (.215, .44), (.20, .98), (.125, 1.38), (.125, 1.76), (0, 1.76)], c, 28)
    beam(kn, [(5.84, 3.25, .12), (5.78, 3.22, .5), (5.67, OUTER[1] + .35, 1.22), (5.66, OUTER[1] + .35, OUTER[2] - .06)], [(.3, .3), (.24, .3), (.26, .22), (.28, .20)], c, .08, .12)
    eye(kn, (OUTER[0], OUTER[1] + .35, OUTER[2]), .18, .22, c)                                    # takes the outer tie rod's stud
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
    top = (4.14, 5.56, -2.0)                                                     # above the rail, beside the upper arm (video of the hose job)
    lathe(h, f(5.58, 3.6, -1.1), (-1, 0, 0), [(0, 0), (.11, 0), (.11, .14), (0, .14)], m['copper'], 16)        # banjo and its bolt
    bolt(h, f(5.44, 3.6, -1.1), (-1, 0, 0), .075, m)
    hose(h, [p, plus(p, (-.25, .3, -.15)), (4.72, 4.95, -1.62), top], .055, k['rubber'], 10, 30)
    lathe(h, plus(top, (.12, -.03, .03)), unit((-.6, .15, -.15)), [(0, 0), (.075, 0), (.075, .22), (0, .22)], m['steel'], 12)
    soft(h, (3.46, 5.00, -2.09), (4.17, 5.70, -2.05), .02, k['frame'])                                        # bracket at the frame
    sc.mirror(a)


def springs(sc, m, k):
    c = sc.part('coil_spring')
    n = 200
    high = [climb(TURNS * i / n) for i in range(n + 1)]
    path = [(SPRING + COIL * math.cos(END - TAU * TURNS * i / n), SEAT + WIRE + high[i], COIL * math.sin(END - TAU * TURNS * i / n)) for i in range(n + 1)]
    hose(c, path, WIRE, k['spring'], 14, n * 2)
    lathe(c, (SPRING, 0, 0), 'y', [(.50, ROOF), (.70, ROOF), (.702, ROOF - .03), (.712, ROOF - .03), (.712, ROOF + .01), (.69, ROOF + .038), (.50, ROOF + .038), (.50, ROOF)], k['rubber'], 48)   # insulator
    sc.mirror(c)
    s = sc.part('front_shock')                                                  # inside the spring; comes out downward through the hole in the arm
    x = SPRING
    lathe(s, (x, 2.44, 0), 'y', [(0, 0), (.12, 0), (.14, .05), (.24, .16), (.24, 1.62), (.2, 1.68), (0, 1.68)], k['shock'], 28)
    lathe(s, (x, 4.05, 0), 'y', [(.07, 0), (.07, 1.53), (0, 1.53)], m['chrome'], 14)
    lathe(s, (x, 5.21, 0), 'y', [(.06, 0), (.19, 0), (.19, .02), (.17, .03), (.17, .11), (.06, .11)], k['rubber'], 20)
    lathe(s, (x, 5.375, 0), 'y', [(.06, 0), (.17, 0), (.18, .05), (.15, .10), (.06, .10)], k['rubber'], 20)
    bolt(s, (x, 5.475, 0), 'y', .08, m, .07)
    soft(s, (x - .11, SEAT - .135, -.52), (x + .11, SEAT - .06, .52), .03, m['steel'])                          # crossbar with two bolts
    for z in (.43, -.43):
        bolt(s, (x, SEAT - .135, z), (0, -1, 0), .06, m)
    sc.mirror(s)


def sway(sc, m, k):
    a = sc.part('front_sway_bar')
    # Real 1995 2WD S-series Z83 25mm stabilizer bar: bolted to bottom of front frame rails (z=3.0),
    # arms sweep rearward at y=2.28..2.42 — 6+ cm BELOW tie_rod (y=2.98) & pitman_arm (y=3.14), ZERO clipping!
    half = [(4.85, 2.28, .86), (4.64, 2.32, 1.50), (4.16, 2.39, 2.30), (3.72, 2.45, 2.92), (3.10, 2.45, 3.08), (2.40, 2.42, 3.08)]    # runs in toward the frame at once: at full lock the tire swings past it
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


# Steering linkage, 2WD, after the LMC drawing, Chilton chapter 10 and repair videos: every stud points up with its nut on top.
# The gear box sits inside the left rail. The relay rod carries the studs for pitman and idler arm; the inner tie rods hang
# under it, inboard of both arms. Joint places also drive the movement in cars/*/data/drive.js (relay, links).
# The shaft from the column runs straight down to the box, as the bay scans show (14 to 21 degrees down). Its rubber disc
# bends only a little, so the box leans the same way, and the pitman shaft, square to the worm, leans with it.
COLUMN_END, RAG = (3.74, 7.36, -3.32), (3.05, 5.30, 2.02)   # where the shaft leaves the column; middle of the rubber disc
LEAN = math.radians(14)
WORM, UP = (0, -math.sin(LEAN), math.cos(LEAN)), (0, math.cos(LEAN), math.sin(LEAN))   # along the worm to the front; up the pitman shaft
RELAY = (2.55, 3.10, 1.92)              # ball at the end of the relay rod
ARM, DROP = 1.14, .30                   # pitman and idler arm: length, and how far the eye lies below the boss
BOSS = tuple(RELAY[i] + (.33 if i == 1 else 0) + ARM * WORM[i] + DROP * UP[i] for i in range(3))   # middle of the boss; the idler's is its mirror image
INNER, OUTER = (1.30, 2.62, 2.25), (5.66, 2.97, 1.64)


def stud(part, p, m, k, r=.17, eye=.18, deep=.2):
    """Rod end below an eye: cup, grease fitting, boot, and a stud through the eye (from .24 above p) with castle nut and cotter pin."""
    x, y, z = p
    lathe(part, p, 'y', [(0, -deep), (r * .8, .02 - deep), (r, .12 - deep), (r, .06)], k['cast'], 20)
    lathe(part, p, 'y', [(.05, -.08 - deep), (.05, .01 - deep)], m['steel'], 8)
    lathe(part, (x, y - .08 - deep, z), 'y', [(0, 0), (.05, 0)], m['steel'], 8)
    lathe(part, p, 'y', [(r, .06), (r * 1.02, .12), (r * .8, .2), (r * .62, .24)], k['rubber'], 20)
    top = .24 + eye
    lathe(part, p, 'y', [(.085, .2), (.07, top), (.06, top + .2), (0, top + .2)], m['steel'], 12)
    lathe(part, (x, y + top, z), 'y', [(.13, 0), (.13, .02), (0, .02)], m['steel'], 18)
    lathe(part, (x, y + top + .02, z), 'y', [(.115, 0), (.115, .09), (.085, .10), (.085, .14), (0, .14)], m['steel'], 6)
    part.cyl((x - .13, y + top + .135, z), (x + .13, y + top + .135, z), .014, .014, m['steel'], segs=6)


def eye(part, c, r, h, mat):
    """Forged eye, c at the middle of its height."""
    lathe(part, (c[0], c[1] - h / 2, c[2]), 'y', [(0, 0), (r - .02, 0), (r, .02), (r, h - .02), (r - .02, h), (0, h)], mat, 24)


def swing_arm(part, side, k):
    """Pitman or idler arm: from its boss to the eye on the relay rod's stud."""
    at = lambda back, down: tuple((side if i == 0 else 1) * (BOSS[i] - back * WORM[i] - down * UP[i]) for i in range(3))
    e = (side * RELAY[0], RELAY[1] + .33, RELAY[2])
    beam(part, [at(.12, 0), at(.42, .03), at(.80, .22), plus(e, WORM, .08)], [(.40, .24), (.27, .22), (.25, .19), (.28, .17)], k['cast'], .07, .1)
    eye(part, e, .19, .18, k['cast'])


def steering(sc, m, k):
    b, c = sc.part('steering_box'), k['cast']
    down = tuple(-q for q in UP)
    worm = lambda q: plus(RAG, WORM, q)                                         # along the worm, from the rubber disc to the front
    shaft = lambda h, x=0: plus(plus(BOSS, UP, h), (1, 0, 0), x)                # along the pitman shaft, from the boss up
    dot = lambda a, d: sum(p * q for p, q in zip(a, d))
    high, mid = dot(plus(RAG, BOSS, -1), UP), dot(plus(BOSS, RAG, -1), WORM)    # where worm and pitman shaft pass each other
    b.cyl(worm(.06), worm(.50), .09, .09, m['steel'], segs=18)                                                  # splined input shaft
    lathe(b, worm(.36), WORM, [(0, 0), (.15, 0), (.17, .02), (.17, .08), (.27, .10), (.33, .20), (.38, .28), (.38, 1.53), (.36, 1.56), (.29, 1.57), (0, 1.57)], c, 36)
    lathe(b, worm(1.925), WORM, [(.28, 0), (.25, .02), (0, .03)], m['steel'], 28)                               # end plug in its snap ring
    lathe(b, shaft(.22), UP, [(0, 0), (.20, 0), (.24, .04), (.25, .30), (.30, high - .62), (.31, high - .5), (.31, high + .08), (.345, high + .10), (.345, high + .18), (.22, high + .22), (0, high + .22)], c, 32)
    place = lambda x, y, z: plus(plus(shaft(high + y), (1, 0, 0), x), WORM, z)
    soft(b, (0, -.30, -.33), (RAG[0] - BOSS[0], .28, .19), .1, c, place)
    top = high + .18
    for i in range(4):                                                          # side cover
        t = i * math.pi / 2 + .8
        bolt(b, plus(plus(shaft(top, .275 * math.cos(t)), WORM, .275 * math.sin(t)), UP, 0), UP, .055, m)
    bolt(b, shaft(top + .04), UP, .07, m)                                       # lash adjuster nut
    b.cyl(shaft(.30), shaft(-.30), .125, .125, m['steel'], segs=20)             # pitman shaft
    # Three ears reach down to the rail; the bolts go in from the wheel side, through the rail (55 ft-lb)
    for z, y in ((2.60, 4.11), (2.42, 4.62), (3.12, 4.22)):
        q = worm((z - RAG[2]) / WORM[2])
        beam(b, [(3.12, q[1] - .24, z), (3.25, (q[1] - .24 + y) / 2, z), (3.32, y, z)], [(.34, .22), (.32, .20), (.30, .18)], c, .06, .08, up=(1, 0, 0))
        lathe(b, (3.24, y, z), 'x', [(0, 0), (.15, 0), (.17, .03), (.17, .175), (0, .175)], c, 20)
        b.cyl((3.24, y, z), (4.20, y, z), .065, .065, m['steel'], segs=12)
        lathe(b, (4.185, y, z), 'x', [(.16, 0), (.16, .025), (0, .025)], m['steel'], 20)
        bolt(b, (4.21, y, z), 'x', .10, m, .09)
    for v, w in (((4.13, 2.56), (4.23, 3.16)), ((4.66, 2.40), (4.08, 2.63))):     # web between the ears
        beam(b, [(3.31, *v), (3.31, *w)], [(.20, .14)] * 2, c, .04, .1, up=(1, 0, 0))
    for q, x1, z1 in ((.78, 2.94, 1.86), (1.06, 2.74, 2.16)):                    # pressure and return line up to the pump
        p = plus(plus(worm(q), UP, .36), (1, 0, 0), -.05)
        lathe(b, p, UP, [(.10, 0), (.10, .12), (.075, .13), (0, .13)], m['steel'], 6)
        hose(b, [plus(p, UP, .10), plus(p, UP, .28), (x1, 5.82, (p[2] + z1) / 2), (x1 - .08, 6.06, z1)], .07, k['rubber'], 10, 30)
    p = sc.part('pitman_arm')
    lathe(p, shaft(-.17), UP, [(.125, 0), (.26, 0), (.28, .03), (.28, .31), (.26, .34), (.125, .34)], c, 28)
    swing_arm(p, 1, k)
    lathe(p, shaft(-.17), down, [(.23, 0), (.23, .035), (0, .035)], m['steel'], 24)                             # lock washer, 185 ft-lb nut
    lathe(p, shaft(-.205), down, [(.20, 0), (.20, .13), (.17, .15), (0, .15)], m['steel'], 6)
    t = sc.part('center_link')                                                  # also called relay rod
    xi, zi, ye = INNER[0], INNER[2], INNER[1] + .34
    beam(t, [(0, ye, zi), (xi - .25, ye, zi), (xi, ye, zi), (xi + .3, ye, zi), (RELAY[0] - .35, RELAY[1] - .02, RELAY[2] + .03), (RELAY[0], RELAY[1] - .04, RELAY[2])],
         [(.22, .22), (.22, .20), (.30, .20), (.23, .20), (.22, .20), (.24, .18)], c, .09, .1, ends=False)
    eye(t, (xi, ye, zi), .19, .20, c)
    stud(t, RELAY, m, k, .19, deep=.13)                                         # shallow, as the inner tie rod swings past below it; the link dips between both arms for that
    sc.mirror(t)
    at = lambda x, dy=0: tuple(INNER[i] + (OUTER[i] - INNER[i]) * (x - xi) / (OUTER[0] - xi) + (dy if i == 1 else 0) for i in range(3))
    way = unit(plus(OUTER, INNER, -1))
    side = unit(cross(way, (0, 1, 0)))
    over = cross(side, way)
    put = lambda x, u=0, v=0: plus(plus(at(x), side, u), over, v)               # beside and above the rod's middle line

    def thread(part, x0, x1):
        n, far = round((x1 - x0) / .018), math.dist(at(x0), at(x1))
        lathe(part, at(x0), way, [(0, 0)] + [(.083 if i % 2 else .072, far * i / n) for i in range(n + 1)] + [(0, far)], m['steel'], 18)
    # The inner end has a long straight shank, the outer one is short and bent; both screw into the sleeve (photos of Moog ES2034, ES2033, ES2032S)
    t = sc.part('tie_rod_inner')
    stud(t, INNER, m, k, .17, .20)
    hose(t, [at(xi + .08, -.07), at(xi + .30, -.05), at(xi + .55, -.01), at(xi + .9), at(3.50)], lambda q: .088 + .045 * max(0, 1 - q / .22) ** 2, c, 18, 50)
    thread(t, 3.48, 4.10)
    sc.mirror(t)
    t = sc.part('tie_rod_sleeve')                                               # slotted tube with a clamp at both ends, which lock the toe setting
    x0, x1, gap = 3.72, 4.85, .20
    outer = curve((x0, .112), (x0 + .24, .112), (x0 + .30, .122), (x1 - .30, .122), (x1 - .24, .112), (x1, .112))
    xs = span(x0, x1, .04)
    turn = [2.1 + gap + (TAU - 2 * gap) * i / 28 for i in range(29)]            # the slot looks up and back, away from the gap of the clamps
    ray = lambda a: tuple(math.cos(a) * over[i] + math.sin(a) * side[i] for i in range(3))
    for r, d in ((outer, 1), (lambda x: .084, -1)):
        rows = [[plus(at(x), ray(a), r(x)) for x in xs] for a in turn]
        lay(t, rows[::d], [[tuple(d * q for q in ray(a))] * len(xs) for a in turn][::d], c)
    for a, d in ((turn[0], -1), (turn[-1], 1)):
        n = tuple(d * q for q in ray(a + math.pi / 2))
        lay(t, [[plus(at(x), ray(a), .084) for x in xs], [plus(at(x), ray(a), outer(x)) for x in xs]], [[n] * len(xs)] * 2, c)
    for x, d in ((x0, -1), (x1, 1)):
        lay(t, [[plus(at(x), ray(a), .084) for a in turn], [plus(at(x), ray(a), .112) for a in turn]], [[tuple(d * q for q in way)] * len(turn)] * 2, c)
    for x in (x0 + .14, x1 - .14):
        half = .065
        ends = [math.pi + .32 + (TAU - .64) * i / 24 for i in range(25)]        # clamp ring, open below
        ring = lambda r, e: [plus(plus(at(x), ray(a), r), way, e * half) for a in ends]
        for (r, e), (q, f), n in (((.152, -1), (.152, 1), None), ((.152, 1), (.113, 1), way), ((.113, -1), (.152, -1), tuple(-w for w in way))):
            lay(t, [ring(r, e), ring(q, f)], [[n or ray(a) for a in ends]] * 2, k['cast'])
        for e in (1, -1):                                                       # its two ears with the bolt across
            box = lambda u, v, w, x=x: plus(put(x, u, v), way, w)
            lo, hi = sorted((e * .022, e * .064))
            soft(t, (lo, -.275, -half), (hi, -.105, half), .018, k['cast'], box)
        t.cyl(put(x, -.13, -.20), put(x, .11, -.20), .030, .030, m['steel'], segs=12)
        bolt(t, put(x, .064, -.20), side, .048, m, .07)
        bolt(t, put(x, -.064, -.20), tuple(-q for q in side), .048, m, .07)
    sc.mirror(t)
    t = sc.part('tie_rod')
    stud(t, OUTER, m, k, .17, .22)
    thread(t, 4.48, 5.02)
    xo = OUTER[0]
    hose(t, [at(5.00), at(5.12), at(5.28, .015), at(5.44, -.01), at(xo - .08, -.07)], lambda q: .088 + .045 * max(0, (q - .6) / .4) ** 2, c, 18, 40)
    sc.mirror(t)
    idler = sc.part('idler_arm')                                                # passenger's side, swings along with the pitman arm
    post = lambda h: plus((-BOSS[0], BOSS[1], BOSS[2]), UP, h)
    lathe(idler, post(-.17), UP, [(0, 0), (.22, 0), (.24, .03), (.24, .31), (.22, .34), (0, .34)], c, 28)
    swing_arm(idler, -1, k)
    lathe(idler, post(-.17), down, [(.04, 0), (.04, .09), (0, .09)], m['steel'], 8)                             # grease fitting
    f = sc.part('idler_bracket')                                                # stays on the rail; the arm turns on its post
    lathe(f, post(.17), UP, [(0, 0), (.20, 0), (.20, .08), (.15, .10), (.15, .62), (.12, .66), (0, .66)], c, 24)
    q = post(.56)
    beam(f, [q, (-2.95, q[1] + .04, q[2]), (-3.36, q[1] + .08, q[2])], [(.30, .34), (.34, .30), (.60, .40)], c, .06, .12)
    soft(f, (-3.42, q[1] - .25, q[2] - .48), (-3.30, q[1] + .38, q[2] + .44), .05, c)
    for z in (q[2] - .33, q[2] + .29):
        f.cyl((-3.18, q[1] + .07, z), (-4.20, q[1] + .07, z), .06, .06, m['steel'], segs=12)
        bolt(f, (-3.30, q[1] + .07, z), 'x', .10, m, .09)
        bolt(f, (-4.19, q[1] + .07, z), (-1, 0, 0), .10, m, .09)


def column_shaft(part, rag, m, k):
    """Steering shaft between column and gear box, after scans of this truck's bay and two 1994-2004 replacement videos."""
    d = unit(plus(RAG, COLUMN_END, -1))
    long = math.dist(RAG, COLUMN_END)
    at = lambda q: plus(COLUMN_END, d, q)
    cover = k['cover']
    part.cyl(at(0), at(1.1), .12, .12, m['steel'], segs=20)                     # end of the column shaft
    lathe(part, at(.45), d, [(.12, 0), (.155, 0), (.155, .75), (.12, .75)], m['chrome'], 24)                     # tube slides over it
    ribs = [(.12, 0)]
    for i in range(11):                                                         # plastic cover: ribbed above, plain below
        ribs += [(.145, .02 + i * .13), (.185, .05 + i * .13), (.185, .09 + i * .13), (.145, .12 + i * .13)]
    lathe(part, at(1.05), d, ribs + [(.185, 1.46), (.185, 2.55), (.13, 2.57)], cover, 28)
    lathe(part, at(3.55), d, [(.10, 0), (.155, .02), (.155, long - 4.42), (.10, long - 4.36), (.10, long - 3.70)], m['steel'], 28)   # steel tube, drawn in at its end
    # Rag joint: a flange on the shaft, the rubber disc, the clamp hub on the box's splines; two pins each way
    lathe(part, at(long - .22), d, [(.10, 0), (.15, 0), (.15, .10), (.30, .12), (.32, .14), (.32, .17), (0, .17)], k['cast'], 32)
    lathe(rag, plus(RAG, WORM, -.045), WORM, [(0, 0), (.335, 0), (.335, .09), (0, .09)], k['rubber'], 32)
    e, f = (1, 0, 0), UP
    for s in (1, -1):
        p = plus(plus(RAG, e, s * .23), WORM, -.10)
        rag.cyl(p, plus(p, WORM, .22), .05, .05, m['steel'], segs=14)
        bolt(rag, plus(p, WORM, .16), WORM, .06, m, .06)
        p = plus(plus(RAG, f, s * .23), WORM, -.14)
        rag.cyl(p, plus(p, WORM, .22), .05, .05, m['steel'], segs=14)
        bolt(rag, plus(p, WORM, .03), tuple(-q for q in WORM), .06, m, .06)
    hub = plus(RAG, WORM, .045)
    beam(rag, [plus(hub, e, -.31), plus(hub, e, .31)], [(.07, .22)] * 2, k['cast'], .03, .1, up=UP)
    lathe(rag, hub, WORM, [(.09, 0), (.165, 0), (.165, .27), (.15, .29), (.09, .29)], k['cast'], 28)
    lug = plus(plus(hub, WORM, .16), UP, .20)                                   # split clamp on top, pinch bolt across it
    for s in (1, -1):
        q = plus(lug, e, s * .075)
        soft(rag, (-.05, -.10, -.10), (.05, .09, .10), .02, k['cast'], lambda x, y, z, q=q: plus(plus(plus(q, e, x), UP, y), WORM, z))
    rag.cyl(plus(lug, e, -.20), plus(lug, e, .18), .04, .04, m['steel'], segs=12)
    bolt(rag, plus(lug, e, .125), 'x', .07, m, .07)
    bolt(rag, plus(lug, e, -.125), (-1, 0, 0), .065, m, .05)


# ---- Rear axle, springs, driveshaft ----

def axle(sc, m, k, L, seat=True):
    a, y, c = sc.part('rear_axle'), 3.44, k['cast']
    half = [(.36, 1.7), (.40, 1.5), (.62, 1.2), (1.0, .85), (1.15, .5), (1.18, 0)]
    lathe(a, (0, y, L), 'x', [(0, -5.1), (.24, -5.1), (.24, -5.6), (.30, -5.6)] + [(.30, -1.9)] + [(r, -x) for r, x in half] + [(r, x) for r, x in half[-2::-1]] + [(.30, 1.9), (.30, 5.6), (.24, 5.6), (.24, 5.1), (0, 5.1)], c, 40)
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
    soft(a, (lo[0], lo[1], under - 1.4), (hi[0], 4.34, hi[2]), .38, k['tank'], None, 4)
    for i in range(6):
        z = lo[2] + 1.0 + 1.56 * i
        beam(a, [(1.1, 2.99, z), (3.1, 2.99, z)], (.5, .09), k['tank'], .04, 1)
    soft(a, (lo[0] - .07, 3.93, lo[2] - .07), (hi[0] + .07, 3.98, hi[2] + .07), .02, k['tank'])                  # seam of the two halves
    lathe(a, (3.4, 4.90, L + 6.0), 'x', [(0, 0), (.25, 0), (.25, .34), (0, .34)], k['tank'], 20)                 # filler neck

    def strap(z, w):
        for (x0, y0), (x1, y1) in zip(w, w[1:]):
            beam(a, [(x0, y0, z), (x1, y1, z)], (.32, .04), m['steel'], .015, 5, up=(0, 1, 0) if abs(x1 - x0) > abs(y1 - y0) else (1, 0, 0))
    # Shape of both straps and the bracket: 1994-2001 drawing in LMC Truck catalog CST.97, page 85, looked at only. Places are estimates.
    z = hi[2] - 2.4                                                             # front strap loops over the top, its ends hold on to a bracket on the rail
    strap(z, [(.52, 2.90), (.52, 4.20), (.68, 4.38), (3.52, 4.38), (3.68, 4.20), (3.68, 2.90)])
    beam(a, [(.40, 2.78, z), (3.70, 2.78, z), (4.00, 3.30, z), (4.25, 3.42, z)], (.62, .10), k['frame'], .03)
    soft(a, (4.20, 3.12, z - .42), (4.27, 3.74, z + .42), .02, k['frame'])
    for dz in (-.30, .30):
        for yy in (3.22, 3.64):
            bolt(a, (4.20, yy, z + dz), (-1, 0, 0), .07, m)
    for x0 in (.52, 3.68):
        a.cyl((x0, 2.62, z), (x0, 2.95, z), .05, .05, m['steel'], segs=10)
        bolt(a, (x0, 2.73, z), (0, -1, 0), .08, m)
    z = lo[2] + 2.4                                                             # rear strap hangs under the tank from two bolts
    strap(z, [(.30, 5.36), (.52, 5.36), (.52, 3.25), (.70, 2.93), (3.25, 2.93), (3.72, 3.25), (4.02, 3.72)])
    bolt(a, (.38, 5.34, z), (0, -1, 0), .08, m)
    soft(a, (.24, 5.38, z - .18), (.50, 5.47, z + .18), .02, k['frame'])
    bolt(a, (3.96, 3.66, z), (-.8, .5, 0), .08, m)
    s, c = sc.part('fuel_sender'), (2.1, 0, L + 8.3)                            # pump and gauge unit, hangs in the tank from a lock ring
    lathe(s, (c[0], 5.38, c[2]), 'y', [(.62, 0), (.62, .05), (.5, .08), (.48, .09), (0, .09)], m['steel'], 28)
    for dx, dz, r in ((-.22, .1, .06), (.02, .16, .05), (.22, .1, .035)):       # feed, return, vapor
        hose(s, [(c[0] + dx, 5.30, c[2] + dz), (c[0] + dx, 5.43, c[2] + dz + .05), (c[0] + dx, 5.43, c[2] + dz + .75)], r, m['steel'], 10, 20)
    hose(s, [(c[0] - .22, 5.38, c[2] + .05), (c[0] - .22, 4.7, c[2]), (c[0] - .05, 4.55, c[2])], .05, m['steel'], 10, 20)
    hose(s, [(c[0] + .25, 5.38, c[2]), (c[0] + .25, 3.45, c[2]), (c[0], 3.38, c[2])], .05, m['steel'], 10, 30)
    lathe(s, (c[0], 3.45, c[2]), 'y', [(0, 0), (.17, 0), (.17, .95), (.08, 1.02), (.08, 1.15), (0, 1.15)], m['alum'], 20)
    soft(s, (c[0] - .55, 3.25, c[2] - .18), (c[0] + .15, 3.40, c[2] + .18), .05, k['rubber'])                    # strainer
    hose(s, [(c[0] + .25, 4.1, c[2]), (c[0] + .32, 4.1, c[2] - .2), (c[0] + .32, 3.75, c[2] - 1.3)], .02, m['steel'], 6, 20)
    lathe(s, (c[0] + .10, 3.75, c[2] - 1.35), 'x', [(0, 0), (.14, 0), (.14, .45), (0, .45)], k['rubber'], 16)    # float
    # Fuel filler & vent hoses stay strictly BELOW bed floor/cross-sills (y<=5.48) out past inner bed wall (x>7.2),
    # then turn up inside the hollow double-wall left bedside cavity (x=7.45..7.85) to the fuel filler door — ZERO bed clipping!
    hose(a, [(3.4, 4.90, L + 6.0), (4.8, 5.28, L + 6.0), (6.5, 5.42, L + 6.0), (7.48, 5.62, L + 6.0), (7.72, 6.55, L + 6.0), (7.88, 7.55, L + 6.0)], .19, k['rubber'], 16, 40)
    hose(a, [(3.4, 5.15, L + 6.5), (4.8, 5.46, L + 6.4), (6.5, 5.56, L + 6.3), (7.48, 5.82, L + 6.2), (7.72, 6.72, L + 6.2), (7.88, 7.72, L + 6.2)], .08, k['rubber'], 10, 40)


def evap(sc, m, k, L, cfg):
    """Fuel vapor system of the pickup: charcoal canister on a tray above the rear axle behind the tank (Haynes chapter 1, three videos of
    2000-2003 Sonomas), purge solenoid at the top rear of the engine, driver's side (1995 component locator, 4.3L VIN Z). Sizes and the way of the pipe are estimates."""
    a, lo, hi = sc.part('evap_canister'), (1.96, 4.80, L + .95), (3.34, 5.46, L + 2.62)
    soft(a, lo, hi, .14, k['plastic'] if 'plastic' in k else k['tank'], None, 3)
    soft(a, (lo[0] - .05, lo[1] - .03, lo[2] - .10), (hi[0] + .05, hi[1] + .04, lo[2] + .06), .03, k['tank'])                # lid with its flange
    soft(a, (lo[0] + .2, lo[1] + .12, lo[2] - .17), (hi[0] - .25, hi[1] - .12, lo[2] - .08), .04, k['tank'])
    ports = ((2.18, 5.30, .085), (2.62, 5.12, .05), (3.10, 5.30, .085))                                                       # tank, purge, fresh air
    for x0, y0, r in ports:
        lathe(a, (x0, y0, lo[2] - .14), (0, 0, -1), [(r, 0), (r, .18), (r * 1.25, .20), (r, .30), (r * .6, .30), (r * .6, .1)], k['tank'], 16)
    xr, yr, _ = rail(L, cfg['rear_bumper'] + .9)
    inner = xr(L + 2) - .375
    beam(a, [(2.64, 4.74, lo[2] + .15), (2.64, 4.74, hi[2] + .12)], (1.30, .05), k['frame'], .02)                              # steel tray, bolted to the rail from the tire side
    beam(a, [(2.64, 4.74, hi[2] + .10), (2.64, 5.25, hi[2] + .12), (2.64, 5.50, hi[2] + .04), (2.64, 5.51, hi[2] - .30)], (.42, .05), k['frame'], .02, .1, up=(1, 0, 0))
    for z in (L + 1.45, L + 2.25):
        y = yr(z) - .34
        beam(a, [(3.2, 4.74, z), (3.38, 4.72, z), (3.54, 4.58, z), (inner - .05, 4.56, z), (inner - .03, min(y - .14, 4.45), z)], (.34, .06), k['frame'], .02, .06, up=(0, 0, 1))
        bolt(a, (inner - .06, y, z), (-1, 0, 0), .07, m)
        a.cyl((inner - .05, y, z), (inner + .78, y, z), .05, .05, m['steel'], segs=10)
        bolt(a, (inner + .76, y, z), 'x', .08, m)
    hose(a, [(3.10, 5.30, lo[2] - .30), (3.10, 5.30, lo[2] - .48), (3.12, 5.05, lo[2] - .55), (3.12, 4.80, lo[2] - .50)], .09, k['rubber'], 12, 30)      # breathes through a hose that points down
    t, under = sc.part('evap_lines'), cfg['cab_rear'] + .1
    hose(t, [(2.18, 5.30, lo[2] - .28), (2.18, 5.32, lo[2] - .50), (1.86, 5.34, lo[2] - .46), (1.80, 5.34, lo[2] + .1), (1.80, 5.40, hi[2] + .3), (1.95, 5.50, L + 4.2), (2.32, 5.51, L + 6.5), (2.32, 5.47, L + 9.05)], .07, k['rubber'], 12, 90)
    hose(t, [(2.62, 5.12, lo[2] - .28), (2.60, 5.10, lo[2] - .62), (1.90, 5.12, lo[2] - .62), (1.80, 5.14, lo[2] + .1), (1.80, 5.16, hi[2] + .35), (2.4, 5.16, L + 3.5), (3.3, 5.12, L + 3.62)], .055, k['rubber'], 12, 90)
    side = lambda z: (xr(z) - .50, yr(z) + 1.0, z)                              # steel pipe, clipped inside the left rail near its top edge
    zs = [L + 7.6 + (-6.6 - L - 7.6) * i / 9 for i in range(10)]
    hose(t, [(3.2, 5.12, L + 3.61), (3.62, 5.08, L + 3.9), (3.80, 4.95, L + 4.9), (3.92, 4.55, L + 6.2)] + [side(z) for z in zs] + PURGE_UP, .04, k['line'], 8, 200)
    p, (px, py, pz) = sc.part('purge_solenoid'), PURGE
    lathe(p, (px, py, pz - .22), 'z', [(0, 0), (.15, 0), (.17, .02), (.17, .40), (.15, .42), (0, .42)], k['rubber'], 22)
    for s in (-1, 1):
        lathe(p, (px, py, pz + s * .20), (0, 0, s), [(.05, 0), (.05, .18), (.06, .19), (.045, .24), (0, .24)], k['rubber'], 12)
    soft(p, (px - .10, py + .12, pz - .12), (px + .10, py + .30, pz + .12), .03, k['rubber'])                                  # plug
    for s in (-1, 1):
        hose(p, [(px + s * .03, py + .26, pz), (px + s * .03, py + .31, pz - .1), (px + s * .03 - .15, py + .24, pz - .45)], .018, k['rubber'], 6, 14)
    beam(p, [(px, py - .17, pz - .15), (px, py - .17, pz + .15)], (.30, .04), m['steel'], .015, .1)
    beam(p, [(px - .13, py - .17, pz), (px - .20, py - .35, pz), (px - .20, 7.98, pz)], (.20, .04), m['steel'], .015, .08, up=(0, 0, 1))
    hose(p, [(px, py, pz + .40), (px - .02, py, pz + .60), (.75, 8.60, -1.42), (.40, 8.62, -1.30), (.12, 8.62, -1.20)], .05, k['rubber'], 10, 40)      # to the throttle body


PURGE = (1.28, 8.54, -2.15)
PURGE_UP = [(3.55, 4.55, -5.7), (2.75, 5.15, -4.9), (2.95, 6.3, -3.85), (2.98, 7.2, -3.46), (2.62, 8.05, -3.46), (2.05, 8.50, -3.40), (1.45, 8.56, -3.05), (1.28, 8.54, -2.57)]


def exhaust(sc, m, k, L, cat_back=None):
    """`cat_back`: radius and paint of another pipe and muffler behind the converter."""
    a, p = sc.part('exhaust_front_pipe'), k['pipe']
    r, q = cat_back or (None, p)
    hose(a, [(2.85, 6.0, -2.85), (2.75, 5.2, -3.4), (2.45, 4.0, -4.4), (1.7, 3.12, -4.95), (.2, 3.0, -5.15), (-1.3, 3.0, -5.6), (-2.1, 3.02, -6.6)], .25, p, 20, 70)
    hose(a, [(-2.85, 6.0, -2.85), (-2.8, 5.2, -3.4), (-2.6, 4.0, -4.5), (-2.3, 3.15, -5.8), (-2.2, 3.02, -7.0), (-2.2, 3.0, -9.5), (-2.2, 3.1, -11.8)], .27, p, 20, 70)
    for s in (1, -1):
        soft(a, (s * 2.45, 5.98, -3.2), (s * 3.25, 6.1, -2.5), .05, p)
        bolt(a, (s * 2.56, 5.98, -2.85), (0, -1, 0), .08, m)
        bolt(a, (s * 3.14, 5.98, -2.85), (0, -1, 0), .08, m)
    lathe(a, (-1.82, 3.1, -11.2), (.8, .6, 0), [(0, -.2), (.12, -.2), (.12, .15), (.09, .16), (.09, .5), (0, .5)], m['steel'], 12)   # oxygen sensor boss on the pipe
    a, c = sc.part('catalytic_converter'), (-2.2, 3.15, -11.7)
    lathe(a, c, (0, 0, -1), [(.28, 0), (.32, .1), (.62, .65), (.64, .7), (.64, 3.0), (.62, 3.05), (.32, 3.6), (.27, 3.7)], k['muffler'], 32, lambda t: 1 - .16 * math.sin(t) ** 2)
    soft(a, (-3.0, 2.99, -15.0), (-1.4, 3.05, -12.2), .02, k['muffler'])
    a = sc.part('muffler')
    lo, hi = (-3.15, 2.72, L + 3.4), (-1.3, 3.98, L + 9.2)
    hose(a, [(-2.2, 3.15, -15.3), (-2.2, 3.2, (hi[2] - 15.3) / 2), (-2.2, 3.3, hi[2] - .1)], r or .26, q, 20, 30)
    soft(a, lo, hi, .6, q if r else k['muffler'], n=5)
    for z in (lo[2] + .5, hi[2] - .5):
        beam(a, [((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z + s * .04) for s in (-1, 1)], (hi[0] - lo[0] + .05, hi[1] - lo[1] + .05), q, .62, 1)
    a = a if r else sc.part('tail_pipe')                                        # the one from the catalog comes as one piece
    end = L - 5.4
    hose(a, [(-2.2, 3.4, lo[2] + .1), (-2.25, 3.65, L + 2.5), (-2.35, 4.5, L + 1.4), (-2.45, 4.72, L), (-2.7, 4.5, L - 1.4), (-2.95, 4.1, L - 2.7), (-3.1, 3.7, L - 3.6), (-3.65, 3.3, L - 4.5), (-4.9, 3.12, L - 5.0), (-6.85, 3.1, end)], r or .22, q, 20, 80)
    for x0, y0, z in ((-2.2, 3.5, -16.4), (-2.6, 4.6, L - 1.2), (-3.1, 3.72, L - 3.55)):   # hangers
        lathe(a, (x0, y0 - .32, z), 'z', [((r or .22) + w, v) for w, v in ((.05, -.06), (.09, -.06), (.09, .06), (.05, .06))], m['steel'], 20)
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
        hose(a, [(-1.45, 4.85 + .3 * i, -6.2), (-1.95, 4.6 + .2 * i, -5.4), (-2.15, 4.1 + .2 * i, -3.6), (-2.2, 3.7 + .2 * i, -1.6), (-2.5, 4.3 + .16 * i, .9), (-2.95, 4.72 + .16 * i, 3.3), (-3.6, 4.35 + .5 * i, 4.7)], .045, k['line'], 8, 70)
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


def spare_tire(sc, m, k, L, cfg):
    """Spare under the bed on its cable winch: owner's manual page 5-33 and a video of the winch on a 2002-03 truck. The tail crossmember carries a plate that reaches
    forward to the winch (seen on the Rust Buster 1994-2004 repair part). Sizes and the side of the bumper hole are estimates."""
    sp, R = sc.part('spare_tire'), cfg['rear_bumper']
    zc = L - 5.9
    at = lambda x, y, d: (x, y, zc + d)
    lathe(sp, (0, 0, zc), 'y', [(1.92, 2.72), (2.75, 2.66), (3.22, 2.78), (3.38, 3.10), (3.40, 3.60), (3.38, 4.10), (3.22, 4.42), (2.75, 4.54), (1.92, 4.48)], k['rubber'], 40)
    lathe(sp, (0, 0, zc), 'y', [(1.94, 2.74), (1.94, 4.46), (1.82, 4.46), (1.75, 3.52), (1.45, 3.32), (1.0, 3.50), (.36, 3.38), (.36, 3.31), (1.0, 3.43), (1.45, 3.24), (1.75, 3.36), (1.82, 2.74), (1.94, 2.74)], k['frame'], 40)
    for i in range(5):
        a = TAU * i / 5
        for y, d in ((3.355, -1), (3.425, 1)):
            disc(sp, at(.603 * math.sin(a), y, .603 * math.cos(a)), (0, d, 0), .08, k['hole'])
    sp.cyl(at(0, 3.25, -1.5), at(0, 2.98, -1.56), .04, .04, k['rubber'], segs=10)                     # valve stem: down and to the rear

    h, y0 = sc.part('spare_hoist'), 4.93
    beam(h, [(0, 5.37, R + 1.55), (0, 5.37, zc + .45)], [(1.9, .07), (.75, .07)], k['frame'], .03)      # plate from the tail crossmember
    for x in (-.8, .8):
        beam(h, [(x, 4.66, R + 1.62), (x, 5.36, R + 1.62)], (.2, .1), k['frame'], .02, up=(0, 0, 1))
    lathe(h, at(0, y0, -.15), 'z', [(0, 0), (.34, 0), (.40, .05), (.40, .25), (.34, .30), (0, .30)], m['steel'], 28)             # two pressed halves with the cable drum and gears
    lathe(h, at(0, y0, .15), 'z', [(0, .04), (.13, .04), (.15, 0)], m['steel'], 16)
    soft(h, at(-.36, 5.28, -.34), at(.36, 5.34, .34), .03, m['steel'])
    for x in (-.25, .25):
        for d in (-.25, .25):
            bolt(h, at(x, 5.28, d), (0, -1, 0), .07, m)
            bolt(h, at(x, 5.405, d), 'y', .05, m)
    for x, y in ((-.27, 4.80), (.27, 4.80), (-.2, 5.14), (.2, 5.14)):
        bolt(h, at(x * .9, y, -.15), (0, 0, -1), .035, m)
    hole, a = (1.82, 5.27, R + .5), at(0, 5.0, -.15)
    way = lambda t: tuple(p + (q - p) * t for p, q in zip(a, hole))
    h.cyl(a, way(.85), .09, .09, m['steel'], segs=16)                                                  # guide tube for the wheel wrench
    h.cyl(way(.83), way(.90), .09, .16, k['rubber'], segs=16)                                           # funnel
    h.cyl(way(.895), way(.9), .12, .12, k['hole'], segs=16)
    line = lambda part, y: part.cyl(at(0, 4.62, 0), at(0, y, 0), .03, .03, m['steel'], segs=8)
    line(h, 3.32)
    line(sc.part('spare_cable_slack'), 3.32)                                                          # all three lie in one line when the tire is up
    c = sc.part('spare_cable')
    line(c, 2.84)
    beam(c, [at(-.72, 3.12, 0), at(-.34, 3.22, 0), at(.34, 3.22, 0), at(.72, 3.12, 0)], (.34, .07), m['steel'], .02, .08)        # winged retainer under the wheel
    hose(c, [at(.11 * math.cos(i * TAU / 8), 2.86 + .32 * i / 48, .11 * math.sin(i * TAU / 8)) for i in range(49)], .02, k['spring'], 6, 150)
    lathe(c, at(0, 2.78, 0), 'y', [(0, 0), (.14, 0), (.14, .06), (0, .06)], m['steel'], 16)


def horns(h, m, k):
    """Left horn: round drum with a crimped rim, mouth below, hung on a strap (video of a 1994-2004 S10). Two horns: wiring diagram, 1995 Sonoma, Fig. 38."""
    x, y, z = HORN
    lathe(h, (x, y, z), (0, 0, -1), [(0, -.20), (.36, -.20), (.42, -.14), (.43, .04), (.43, .08), (.36, .10), (.34, .16), (.24, .18), (.22, .24), (0, .24)], k['plastic'] if 'plastic' in k else k['rubber'], 36)
    lathe(h, (x, y, z), (0, 0, -1), [(.43, .02), (.455, .03), (.455, .08), (.43, .09), (.40, .095)], m['steel'], 36)               # crimped rim
    beam(h, [(x + .08, y - .24, z + .04), (x + .08, y - .42, z + .04), (x + .08, y - .52, z + .04), (x + .08, y - .60, z + .04)], [(.36, .30), (.44, .32), (.62, .35), (.84, .38)], k['rubber'], .05, .05, up=(0, 0, 1))
    beam(h, [(x + .08, y - .590, z + .04), (x + .08, y - .606, z + .04)], (.72, .28), k['hole'], .04, up=(0, 0, 1))
    beam(h, [(x, y - .06, z - .27), (x, y + .48, z - .27), (x, y + .565, z - .19), (x, y + .565, 5.55)], (.045, .24), k['frame'], .015, .05, up=(1, 0, 0))
    bolt(h, (x, y, z - .29), (0, 0, -1), .07, m)
    bolt(h, (x, y + .54, 5.38), (0, -1, 0), .07, m)
    for dx in (-.24, -.08):
        h.box(x + dx - .035, y + .20, z - .34, x + dx + .035, y + .22, z - .12, m['copper'] if 'copper' in m else m['steel'])
    soft(h, (x - .30, y + .14, z - .50), (x - .02, y + .28, z - .26), .03, k['rubber'])                                          # plug
    for dx in (-.11, .11):
        bolt(h, (x + dx, y - .17, z - .22), (0, 0, -1), .03, m)


HORN = (5.35, 5.58, 4.72)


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
    evap(sc, m, k, L, cfg)
    doors.build(sc, m, k)
    service.seat_belts(sc, m, k)
    exhaust(sc, m, k, L)
    gearbox(sc, m, k)
    oil_pan(sc, m, k)
    service.engine_mounts(sc, m, k)
    service.trans_mount(sc, m, k)
    service.axle_shafts(sc, m, k, L)
    spare_tire(sc, m, k, L, cfg)
