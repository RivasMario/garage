"""What moves inside the 4.3L V6, the 4L60-E, the rear axle and the steering box of both Sonomas, for the see-through views of Drive.

    python3 car-src/gmc-sonoma-1995-ext/build.py inside            # builds model/inside.glb.txt

Published sizes of the 4.3L: bore 4.00 in, stroke 3.48 in, rod 5.70 in, V of 90 degrees, each pair of crank pins split by 30 degrees, firing order 1-6-5-4-3-2,
cylinders 1-3-5 on the driver's side. Axle: 7.5 in ring gear with 40 teeth, pinion with 13 (3.08). The cylinders stand as far apart as the spark plugs of our
block, which is more than on the real one. The gearbox shows converter, input drum and output shaft only, without its planetary gears. Other shapes are estimates.
"""
import math

import ac
from chassis import BOSS, RAG, UP, WORM, paints
from engine import TAU, around, bolt, hose, lathe, lay, plus, soft, unit

CRANK_Y, CAM = 5.2, 1.148                                                       # crankshaft above the ground, camshaft above the crankshaft
STROKE, ROD, BORE, DECK = .884, 1.448, 1.016, 2.29
PAIRS, OFF = (.9, -.8, -2.5), .12                                               # pairs of cylinders from the front, and how far each bank stands off the middle
ORDER = (1, 6, 5, 4, 3, 2)
RAD = math.pi / 180
LIFT, RATIO = .105, 1.5                                                         # valve lift and rocker arm ratio
LINE = unit((0, 4.42 - CRANK_Y, -11.75 + 3.7))                                  # crankshaft to driveshaft, down to the rear


def cylinders():
    for i in range(1, 7):
        bank, fires = (45 if i % 2 else 135), ORDER.index(i) * 120
        yield dict(name=i, bank=bank, side=1 if i % 2 else -1, fires=fires, throw=(bank + fires) % 360, z=PAIRS[(i - 1) // 2] + (OFF if i % 2 else -OFF))


def pins(c):
    """Crank pin and piston pin where the crankshaft stands at 0, seen from the crankshaft: the same sum as in js/drive.js."""
    u = (math.cos(c['bank'] * RAD), math.sin(c['bank'] * RAD))
    p = (math.cos(c['throw'] * RAD) * STROKE / 2, math.sin(c['throw'] * RAD) * STROKE / 2)
    a = p[0] * u[0] + p[1] * u[1]
    h = a + math.sqrt(ROD ** 2 - (STROKE / 2) ** 2 + a * a)
    return p, (u[0] * h, u[1] * h), u


def web(part, throws, z0, z1, mat):
    """Cheek of the crankshaft: around the pin on one side, a counterweight on the other."""
    def wave(t):
        r = .22
        for a in throws:
            d = (t - a * RAD + math.pi) % TAU - math.pi
            if abs(math.sin(d)) * STROKE / 2 < .22 and math.cos(d) > 0:
                r = max(r, STROKE / 2 * math.cos(d) + math.sqrt(.22 ** 2 - (STROKE / 2 * math.sin(d)) ** 2))
            r = max(r, .70 * min(1, max(0, (abs(d) - 1.75) / .12)))
        return r
    lathe(part, (0, CRANK_Y, 0), 'z', [(0, z0), (1, z0), (1, z1), (0, z1)], mat, 96, wave)


def crankshaft(p, m, k):
    steel, cy = m['steel'], list(cylinders())
    o = (0, CRANK_Y, 0)
    for i, z in enumerate(PAIRS):
        a, b = cy[2 * i], cy[2 * i + 1]
        web(p, [a['throw']], z + .25, z + .39, steel)
        web(p, [a['throw'], b['throw']], z - .02, z + .02, steel)
        web(p, [b['throw']], z - .39, z - .25, steel)
        for c, z0, z1 in ((a, z + .02, z + .25), (b, z - .25, z - .02)):
            q = pins(c)[0]
            lathe(p, (q[0], CRANK_Y + q[1], 0), 'z', [(.143, z0), (.143, z1)], m['chrome'], 28)
    ends = [2.38] + [e for z in PAIRS for e in (z + .39, z - .39)] + [-3.50]
    for z1, z0 in zip(ends[::2], ends[1::2]):
        lathe(p, o, 'z', [(0, z0), (.156, z0), (.156, z1), (0, z1)], m['chrome'], 32)
    sprocket(p, 0, 18, .19, m)
    lathe(p, o, 'z', [(0, -3.56), (1.48, -3.56), (1.48, -3.60), (0, -3.60)][::-1], steel, 64)                       # flexplate with the starter's ring gear
    ac.ring(p, o, 0, TAU - 1e-4, 1.48, 1.56, -3.64, -3.52, steel, 72)
    for i in range(72):
        t = TAU * i / 72
        q = around(o, 'z')[0](1.58, 0, t)
        soft(p, (q[0] - .018, q[1] - .018, -3.64), (q[0] + .018, q[1] + .018, -3.52), .006, steel, None, 1)
    for i in range(6):
        q = around(o, 'z')[0](.95, 0, TAU * i / 6)
        for z, d in ((-3.555, 1), (-3.605, -1)):
            lathe(p, (q[0], q[1], z), (0, 0, d), [(.2, 0), (0, .001)], k['hole'], 20)


def sprocket(p, up, teeth, r, m):
    o = (0, CRANK_Y + up, 0)
    lathe(p, o, 'z', [(0, 2.12), (r - .03, 2.12), (r - .03, 2.26), (0, 2.26)], m['steel'], 48)
    at = around(o, 'z')[0]
    for i in range(teeth):
        t = TAU * i / teeth
        q = at(r - .015, 0, t)
        soft(p, (-.03, -.02, 2.14), (.03, .02, 2.24), .008, m['steel'], lambda x, y, z, q=q, t=t: (q[0] + x * math.cos(t) - y * math.sin(t), q[1] + x * math.sin(t) + y * math.cos(t), z), 1)
    q = at(r * .68, 0, math.pi / 2 if not up else -math.pi / 2)                  # timing marks face each other
    lathe(p, (q[0], q[1], 2.262), 'z', [(.028, 0), (0, .004)], m['yellow'], 14)


def piston(p, c, m, k):
    _, w, u = pins(c)
    at, d = (w[0], CRANK_Y + w[1], c['z']), (u[0], u[1], 0)
    r = BORE / 2 - .004
    prof = [(.44, -.24), (r, -.24), (r, .10)]
    for h in (.13, .20, .27):
        prof += [(r, h), (r - .03, h), (r - .03, h + .03), (r, h + .03)]
    lathe(p, at, d, prof + [(r, .385), (r - .02, .40)], m['alum'], 48)
    lathe(p, at, d, [(r - .02, .40), (.34, .40), (.32, .37), (0, .37)], k['cast'], 40)          # crown with its shallow dish
    lathe(p, at, d, [(0, .22), (.42, .22), (.44, -.24)], k['cast'], 40)
    lathe(p, (at[0], at[1], at[2] - .40), 'z', [(0, 0), (.09, 0), (.09, .80), (0, .80)], m['chrome'], 20)


def rod(p, c, m, k):
    a, b, _ = pins(c)
    z, a, b = c['z'], (a[0], a[1] + CRANK_Y), (b[0], b[1] + CRANK_Y)
    # the big end stays on its own half of the split pin
    o = ((a[0]), a[1], 0)
    z0, z1 = z - .09, z + .09
    ac.ring(p, o, 0, TAU - 1e-4, .145, .225, z0, z1, m['steel'], 36)
    ac.ring(p, (b[0], b[1], 0), 0, TAU - 1e-4, .09, .15, z0, z1, m['steel'], 28)
    d = unit((b[0] - a[0], b[1] - a[1], 0))
    ac.beam(p, (a[0] + d[0] * .2, a[1] + d[1] * .2), (b[0] - d[0] * .13, b[1] - d[1] * .13), .15, z - .05, z + .05, m['steel'], .02)
    for s in (1, -1):                                                           # bolts of the cap
        e = (a[0] - d[1] * s * .22, a[1] + d[0] * s * .22)
        ac.beam(p, (e[0] - d[0] * .17, e[1] - d[1] * .17), (e[0] + d[0] * .15, e[1] + d[1] * .15), .07, z - .04, z + .04, k['cast'], .015)


def valves():
    """Places of both valves of a cylinder, seen from the crankshaft. The stem leans 23 degrees from the cylinder, and its rocker arm turns beside it."""
    for c in cylinders():
        s = c['side']
        turn = lambda x, y, s=s: (s * x, y)
        lean = (math.cos(68 * RAD), math.sin(68 * RAD))
        into = (-lean[1], lean[0])
        head = (1.65 - .02, 1.65 + .03)
        tip = (head[0] + 1.24 * lean[0], head[1] + 1.24 * lean[1])
        pivot = (tip[0] + .22 * into[0], tip[1] + .22 * into[1])
        push = (pivot[0] + .22 / RATIO * into[0], pivot[1] + .22 / RATIO * into[1])
        way = math.atan2(push[1] - CAM, push[0])
        for kind, dz, peak in (('ex', .24, 248), ('in', -.24, 468)):
            angle = math.degrees(way) if s > 0 else 180 - math.degrees(way)
            peak = (c['fires'] + peak) % 720
            off = min(peak, 720 - peak)
            was = LIFT * math.cos(off * .67 * RAD) ** 1.5 if off < 134 else 0       # how far it is open while the crankshaft stands at 0
            yield dict(was=was, c=c, kind=kind, z=c['z'] + (dz if (c['name'] - 1) // 2 != 1 else -dz), peak=peak, head=turn(*head), tip=turn(*tip), pivot=turn(*pivot), push=turn(*push), lean=turn(*lean), angle=angle,
                       rod=(math.cos(angle * RAD), math.sin(angle * RAD)), name='%s_%d' % (kind, c['name']))


def valve(p, v, m, k):
    d = (*v['lean'], 0)
    at = plus((v['head'][0], CRANK_Y + v['head'][1], v['z']), d, -v['was'])
    big = .245 if v['kind'] == 'in' else .19
    lathe(p, at, d, [(0, 0), (big, 0), (big, .03), (.10, .13), (.045, .22), (.045, 1.24), (0, 1.24)], k['brass'] if v['kind'] == 'ex' else m['chrome'], 28)
    lathe(p, at, d, [(.05, 1.10), (.16, 1.12), (.16, 1.17), (.05, 1.19)], m['steel'], 24)      # retainer


def rocker(p, v, m, k):
    a, b, o = ((q[0], q[1] + CRANK_Y) for q in (plus(v['tip'], v['lean'], -v['was']), plus(v['push'], v['rod'], v['was'] / RATIO), v['pivot']))
    ac.beam(p, a, b, .16, v['z'] - .09, v['z'] + .09, m['steel'], .035)
    lathe(p, (o[0], o[1], v['z'] - .11), 'z', [(0, 0), (.085, 0), (.085, .22), (0, .22)], k['cast'], 20)


def pushrod(p, v, m, k):
    d = (*v['rod'], 0)
    o = plus((0, CRANK_Y + CAM, v['z']), d, v['was'] / RATIO)
    long = math.dist(v['push'], (0, CAM))
    lathe(p, o, d, [(0, .115), (.105, .115), (.105, .80), (.05, .82), (.05, .84), (.04, .84), (.04, long), (0, long)], m['steel'], 18)


def camshaft(p, m, k):
    o = (0, CRANK_Y + CAM, 0)
    lathe(p, o, 'z', [(0, -3.35), (.085, -3.35), (.085, 2.34), (0, 2.34)], k['cast'], 24)
    for z in (1.75, .05, -1.65, -3.25):
        lathe(p, o, 'z', [(0, z - .09), (.16, z - .09), (.16, z + .09), (0, z + .09)], m['chrome'], 32)
    for v in valves():
        top = (v['angle'] + v['peak'] / 2) * RAD                                # where the lobe points while the crankshaft stands at 0

        def wave(t):
            d = abs((t - top + math.pi) % TAU - math.pi) * 2 / RAD              # degrees of the crankshaft
            return .115 + (LIFT / RATIO * math.cos(d * .67 * RAD) ** 1.5 if d < 134 else 0)
        lathe(p, o, 'z', [(0, v['z'] - .08), (1, v['z'] - .08), (1, v['z'] + .08), (0, v['z'] + .08)], m['copper'], 64, wave)
    sprocket(p, CAM, 36, .38, m)


def chain(p, m, k):
    was, ac.BELT = ac.BELT, (2.13, 2.25)
    ac.belt(p, [(0, CRANK_Y, .19, 1), (0, CRANK_Y + CAM, .38, 1)], k['black'], .05)
    ac.BELT = was


def turned(p, prof, mat, n=56):
    lathe(p, (0, CRANK_Y, -3.7), LINE, prof, mat, n)


def lugs(p, r, h0, h1, n, size, mat):
    at, way = around((0, CRANK_Y, -3.7), LINE)
    for i in range(n):
        t = TAU * i / n
        u, v = way(1, 0, t), way(1, 0, t + math.pi / 2)
        soft(p, (r - size, -size, h0), (r + size, size, h1), size * .3, mat, lambda x, y, z, u=u, v=v: plus(plus(plus((0, CRANK_Y, -3.7), u, x), v, y), LINE, z), 1)


def converter(p, m, k):
    turned(p, [(0, .10), (.30, .10), (.34, .18), (1.05, .20), (1.36, .32), (1.44, .50), (1.44, .82), (1.34, 1.05), (.95, 1.28), (.50, 1.36), (.34, 1.38), (.34, 1.80), (0, 1.80)], m['steel'], 64)
    lugs(p, 1.15, .06, .24, 3, .13, k['cast'])
    lugs(p, 1.45, .56, .76, 24, .03, k['cast'])


def gear_input(p, m, k):
    turned(p, [(0, 1.80), (.13, 1.80), (.13, 2.40), (.90, 2.44), (.98, 2.52), (.98, 3.55), (.90, 3.60), (.13, 3.62), (.13, 3.75), (0, 3.75)], m['copper'])
    lugs(p, .99, 2.60, 3.48, 20, .035, m['copper'])


def gear_output(p, m, k):
    turned(p, [(0, 3.80), (.84, 3.84), (.90, 3.90), (.90, 4.85), (.82, 4.92), (.30, 4.98), (.17, 5.05), (.17, 8.06), (0, 8.06)], m['alum'])
    lugs(p, .91, 3.98, 4.78, 16, .045, m['alum'])
    turned(p, [(.17, 5.60), (.44, 5.60), (.44, 5.78), (.17, 5.78)], m['steel'])                # parking gear
    lugs(p, .46, 5.60, 5.78, 9, .07, m['steel'])


def ring_gear(p, m, k, L):
    o = (0, 3.44, L)
    lathe(p, o, 'x', [(.62, .36), (.93, .30), (.95, .33), (.95, .48), (.62, .50), (.62, .36)], m['steel'], 80)
    for i in range(40):
        a = TAU * i / 40
        u, v = (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))
        soft(p, (.62, -.035, .27), (.93, .035, .34), .012, m['steel'], lambda x, y, z, u=u, v=v: (z, o[1] + u[1] * x + v[1] * (y + (x - .78) * .5), o[2] + u[2] * x + v[2] * (y + (x - .78) * .5)), 1)


# ---- Differential, open type, after GM's drawings of the 2004 S10/Sonoma axle (figures 1, 41 and 77). Tooth counts and sizes are estimates ----

SIDE, SMALL = 14, 10                                                            # teeth of a side gear and of a pinion gear of the differential


def bevel(p, o, axis, up, teeth, other, r0, r1, back, bore, mat, shift=0, neck=None):
    """Bevel gear whose cone ends at o. Its first tooth points along up; back: where its body ends along the axis; neck: radius there."""
    g = math.atan2(teeth, other)
    side, mid = cross(axis, up), (r0 + r1) / 2
    high = .9 * mid * math.sin(g) * 2 / teeth
    for i in range(teeth):
        t = TAU * (i + shift) / teeth
        u = tuple(up[j] * math.cos(t) + side[j] * math.sin(t) for j in range(3))
        v = tuple(side[j] * math.cos(t) - up[j] * math.sin(t) for j in range(3))
        n = plus(tuple(q * math.cos(g) for q in u), axis, -math.sin(g))

        def f(x, y, z, u=u, v=v, n=n):
            s = x / mid                                                         # a tooth gets smaller toward the middle
            return plus(plus(plus(plus(o, axis, x * math.cos(g)), u, x * math.sin(g)), v, y * s * (1 - 4.5 * z)), n, z * s)
        w = .25 * TAU * mid * math.sin(g) / teeth
        soft(p, (r0, -w * .93, -high * 1.25), (r1, w * .93, high * .85), .008, mat, f, 1)
    root = lambda r: (r * math.sin(g) - 1.15 * high * r / mid * math.cos(g), r * math.cos(g) + 1.15 * high * r / mid * math.sin(g))
    a, b = root(r0), root(r1)
    neck = neck or b[0]
    lathe(p, o, axis, [(bore, a[1]), a, b, (b[0], max(b[1], back - .06)), (neck, back - .04), (neck, back), (bore, back), (bore, a[1])], mat, 48)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def shell(p, o, x0, x1, a0, a1, outer, inner, mat, n=24, steps=10):
    """Piece of the case between two angles around the axle, 0 = up. inner: radius of the hollow at a place x."""
    at = lambda r, x, a: (x, o[1] + r * math.cos(a), o[2] + r * math.sin(a))
    angles, xs = [a0 + (a1 - a0) * i / n for i in range(n + 1)], [x0 + (x1 - x0) * i / steps for i in range(steps + 1)]
    lay(p, [[at(outer, x, a) for x in xs] for a in angles], [[(0, math.cos(a), math.sin(a)) for x in xs] for a in angles], mat)
    lay(p, [[at(inner(x), x, a) for x in xs[::-1]] for a in angles], [[unit((-x, -inner(x) * math.cos(a), -inner(x) * math.sin(a))) for x in xs[::-1]] for a in angles], mat)
    for a, s in ((a0, -1), (a1, 1)):
        nn = (0, -s * math.sin(a), s * math.cos(a))
        rows = [[at(r(x), x, a) for x in xs] for r in ((inner, lambda x: outer) if s > 0 else (lambda x: outer, inner))]
        lay(p, rows, [[nn] * len(xs)] * 2, mat)


def case(p, m, k, L):
    """One-piece cast case with two windows; the ring gear sits on its flange, and a tapered roller bearing on each end."""
    o, hollow = (0, 3.44, L), lambda x: math.sqrt(.462 ** 2 - min(abs(x), .41) ** 2)
    arc = [(hollow(x), x) for x in (.412, .38, .34, .30, .27)]
    lathe(p, o, 'x', [(.162, -.412), (.162, -.80), (.21, -.80), (.21, -.60), (.25, -.58), (.44, -.55), (.54, -.49), (.54, -.27)] + [(r, -x) for r, x in arc[::-1]] + [(.162, -.412)], k['cast'], 56)
    lathe(p, o, 'x', [(.162, .412)] + arc + [(.54, .27), (.54, .355), (.62, .355), (.62, .36), (.68, .50), (.68, .575), (.40, .60), (.25, .62), (.21, .64), (.21, .82), (.162, .82), (.162, .412)], k['cast'], 56)
    for mid in (0, math.pi):                                                    # the two posts, which carry the cross shaft
        shell(p, o, -.27, .27, mid - .80, mid + .80, .54, hollow, k['cast'])
    for i in range(10):                                                         # ring gear bolts, left-hand thread
        q = around(o, 'x')[0](.60, .575, TAU * i / 10)
        bolt(p, q, 'x', .042, m, .07)
    for s, x in ((-1, .60), (1, .64)):
        lathe(p, (s * x, o[1], o[2]), (s, 0, 0), [(.21, 0), (.255, 0), (.255, .02), (.235, .03), (.225, .15), (.24, .16), (.21, .16), (.21, 0)], m['steel'], 40)
        for i in range(16):
            q = around((s * (x + .03), o[1], o[2]), (s, 0, 0))[0]
            a, b = q(.283, 0, TAU * i / 16), q(.262, .12, TAU * i / 16)
            p.cyl(a, b, .034, .030, m['chrome'], segs=10)


def caps(p, m, k, L):
    """What holds the case in the housing: bearing cups, and a cap with two bolts over the rear half of each."""
    y = 3.44
    for s, x in ((-1, .60), (1, .64)):
        lathe(p, (s * (x + .02), y, L), (s, 0, 0), [(.322, 0), (.37, 0), (.37, .14), (.298, .14), (.322, 0)], m['steel'], 40)
        ring(p, (s * (x + .03), y, L), math.pi, TAU, .372, .47, .11, k['cast'])
        for e in (1, -1):
            soft(p, (s * (x + .03) - .07, y + e * .45 - .09, L - .13), (s * (x + .03) + .19 * s, y + e * .45 + .09, L + .02), .03, k['cast'])
            bolt(p, (s * (x + .09), y + e * .46, L - .13), (0, 0, -1), .06, m)


def ring(p, c, a0, a1, r0, r1, wide, mat, n=24):
    """Half ring around the axle, from angle a0 to a1, 0 = up, going forward."""
    s = 1 if c[0] > 0 else -1
    x0, x1 = sorted((c[0], c[0] + s * wide))
    at = lambda r, x, a: (x, c[1] + r * math.cos(a), c[2] + r * math.sin(a))
    angles = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    for (ra, xa), (rb, xb), nr, nx in (((r1, x0), (r1, x1), 1, 0), ((r0, x1), (r0, x0), -1, 0), ((r1, x1), (r0, x1), 0, 1), ((r0, x0), (r1, x0), 0, -1)):
        lay(p, [[at(ra, xa, a), at(rb, xb, a)] for a in angles], [[(nx, nr * math.cos(a), nr * math.sin(a))] * 2 for a in angles], mat)


def differential(sc, m, k, L):
    o, X, Y = (0, 3.44, L), (1, 0, 0), (0, 1, 0)
    case(sc.part('diff_case'), m, k, L)
    caps(sc.part('diff_bearing_caps'), m, k, L)
    p = sc.part('diff_pinion_shaft')
    lathe(p, (0, o[1] - .535, L), 'y', [(0, 0), (.09, 0), (.10, .01), (.10, 1.06), (.09, 1.07), (0, 1.07)], m['chrome'], 28)
    p = sc.part('diff_lock_bolt')                                               # goes in from the end without the ring gear, through the lower end of the shaft
    p.cyl((-.52, o[1] - .500, L), (.10, o[1] - .500, L), .022, .022, m['steel'], segs=12)
    bolt(p, (-.53, o[1] - .500, L), (-1, 0, 0), .05, m, .06)
    for name, d in (('diff_gear_top', 1), ('diff_gear_bottom', -1)):
        p = sc.part(name)
        bevel(p, o, (0, d, 0), X, SMALL, SIDE, .27, .40, .415, .102, m['copper'], .5, .20)
        lathe(p, o, (0, d, 0), [(.102, .418), (.19, .418), (.17, .428), (.102, .445), (.102, .418)], k['brass'], 32)          # thrust washer
    p = sc.part('diff_side_gear')
    bevel(p, o, X, Y, SIDE, SMALL, .27, .40, .393, .158, m['alum'], 0, .225)
    lathe(p, o, X, [(.165, .396), (.222, .396), (.222, .409), (.165, .409), (.165, .396)], k['brass'], 40)
    sc.mirror(p)
    p = sc.part('axle_clip')                                                    # C-shaped clip in the groove of the axle shaft, held by the hollow of the side gear
    n, r0, r1 = 30, .108, .195
    angles = [.55 + (TAU - 1.1) * i / n for i in range(n + 1)]
    at = lambda r, x, a: (x, o[1] + r * math.cos(a), L + r * math.sin(a))
    for (ra, xa), (rb, xb), nr, nx in (((r1, .132), (r1, .168), 1, 0), ((r0, .168), (r0, .132), -1, 0), ((r1, .168), (r0, .168), 0, 1), ((r0, .132), (r1, .132), 0, -1)):
        lay(p, [[at(ra, xa, a), at(rb, xb, a)] for a in angles], [[(nx, nr * math.cos(a), nr * math.sin(a))] * 2 for a in angles], m['yellow'])
    for a, s in ((angles[0], -1), (angles[-1], 1)):
        lay(p, [[at(r0, x, a) for x in (.132, .168)], [at(r1, x, a) for x in (.132, .168)]][::s], [[(0, -s * math.sin(a), s * math.cos(a))] * 2] * 2, m['yellow'])
    sc.mirror(p)


# ---- Inside the steering box, after GM's drawings of the recirculating-ball gear (S10 2000-01, figures 1 and 13). Sizes are estimates that fit the box ----

MIDDLE, HIGH = (sum((BOSS[i] - RAG[i]) * WORM[i] for i in range(3)), sum((RAG[i] - BOSS[i]) * UP[i] for i in range(3)))   # where worm and pitman shaft pass each other
ARC, SWING = .17, .078                                                          # pitch radius of the sector, turn of the pitman shaft per turn of the worm
LEAD, BALL, TRACK = TAU * ARC * SWING, .028, .125                               # way of the nut per turn of the worm, ball radius, radius of their path
NUT = (1.08, 1.76)                                                              # rear and front end of the nut, from the rag joint

CIRCUITS = (MIDDLE - 4 * LEAD, MIDDLE - 2 * LEAD)                                # where both loops of balls are: whole turns from the middle, so they sit in the groove


def down_worm(q):
    return plus(RAG, WORM, q)


def about_worm(a):
    """Direction square to the worm: 0 = away from the pitman shaft, a quarter turn = the way that makes a right-hand thread."""
    v = cross(WORM, (1, 0, 0))
    return (math.cos(a), v[1] * math.sin(a), v[2] * math.sin(a))


def worm_shaft(p, m, k):
    q0, q1, n, turn = .93, 1.60, 200, 40

    def r(q, a):
        d = abs(((q - MIDDLE) / LEAD - a / TAU) % 1 - .5) * LEAD                # from the middle of the groove
        return TRACK - math.sqrt(BALL ** 2 * 1.06 - d * d) if d < BALL * .98 else .119
    point = lambda q, a: plus(down_worm(q), about_worm(a), r(q, a))
    grid = [[point(q0 + (q1 - q0) * i / n, TAU * j / turn) for i in range(n + 1)] for j in range(turn + 1)]
    normal = []
    for j in range(turn + 1):
        row = []
        for i in range(n + 1):
            q, a = q0 + (q1 - q0) * i / n, TAU * j / turn
            dq, da = (r(q + .002, a) - r(q - .002, a)) / .004, (r(q, a + .01) - r(q, a - .01)) / .02 / .12
            row.append(unit(plus(plus(about_worm(a), WORM, -dq), about_worm(a + math.pi / 2), -da)))
        normal.append(row)
    lay(p, grid, normal, m['chrome'])
    lathe(p, down_worm(q1), WORM, [(.118, 0), (.10, .015), (0, .015)], m['chrome'], 32)
    lathe(p, down_worm(0), WORM, [(0, .825), (.20, .825), (.20, .865), (.118, .87), (.118, .93)], m['chrome'], 36)            # flange, turned by two lugs of the valve
    lathe(p, down_worm(0), WORM, [(.125, .868), (.23, .868), (.23, .88), (.125, .88)], m['steel'], 36)                        # thrust bearing between two races
    lathe(p, down_worm(0), WORM, [(.125, .905), (.23, .905), (.23, .917), (.125, .917)], m['steel'], 36)
    for i in range(18):
        u = about_worm(TAU * i / 18)
        p.cyl(plus(down_worm(.892), u, .14), plus(down_worm(.892), u, .222), .011, .011, m['steel'], segs=8)


def rack_piston(p, m, k):
    """The nut: rides on the balls, is pushed by the oil, and turns the pitman shaft with its teeth."""
    cut = .300                                                                  # flat side with the teeth, from the middle of the worm
    o = down_worm(0)
    a, b = MIDDLE - .375, MIDDLE + .18
    lathe(p, o, WORM, [(.145, a), (.145, NUT[0]), (.30, NUT[0]), (.32, NUT[0] + .015), (.32, a), (.145, a)], m['steel'], 56)
    # the middle is drawn cut open beside the teeth, to show worm and balls; the cut faces are red
    a0, a1, n = math.radians(150) - TAU, math.radians(72), 72
    angles = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    wide = lambda t: min(.32, cut / -math.cos(t) if math.cos(t) < -.5 else 9)
    at = lambda r, q, t: plus(down_worm(q), about_worm(t), r)
    minus = lambda t: about_worm(t + math.pi)
    lay(p, [[at(wide(t), a, t), at(wide(t), b, t)] for t in angles], [[(-1, 0, 0) if wide(t) < .3199 else about_worm(t)] * 2 for t in angles], m['steel'])
    lay(p, [[at(.145, b, t), at(.145, a, t)] for t in angles], [[minus(t)] * 2 for t in angles], m['steel'])
    for t, s in ((angles[0], -1), (angles[-1], 1)):
        face = about_worm(t + s * math.pi / 2)
        rows = [[at(.145, q, t), at(wide(t), q, t)] for q in (a, b)]
        lay(p, rows[::s], [[face] * 2] * 2, k['cover'])
    for q, s in ((a + .001, 1), (b - .001, -1)):
        turn = [a1 + (a0 + TAU - a1) * i / 12 for i in range(13)]
        rows = [[at(.145, q, t), at(.32, q, t)] for t in turn]
        lay(p, rows[::s], [[tuple(s * d for d in WORM)] * 2] * 13, k['cover'])
    lathe(p, o, WORM, [(.145, b), (.32, b + .001), (.32, 1.695), (.305, 1.70), (.305, 1.73), (.32, 1.735), (.32, NUT[1] - .015), (.30, NUT[1]), (0, NUT[1])], m['steel'], 56)
    lathe(p, o, WORM, [(.306, 1.702), (.3235, 1.702), (.3235, 1.728), (.306, 1.728)], k['black'], 56)                          # piston ring of plastic
    lathe(p, o, WORM, [(.13, NUT[1]), (.13, NUT[1] + .012), (0, NUT[1] + .012)], k['cast'], 6)                                 # its end plug
    step = TAU * ARC / 12
    for i in (-1.5, -.5, .5, 1.5):
        f = lambda x, y, z, i=i: plus(plus(plus(o, WORM, MIDDLE + i * step + z * (1 + 7 * (x + .33))), (1, 0, 0), x), UP, y)
        soft(p, (-.362, -.155, -.020), (-.295, .155, .020), .008, m['steel'], f, 1)
    for i, q in enumerate(CIRCUITS):                        # tubes that lead the balls back, under one clamp
        side = lambda s, h, z: plus(plus(plus(o, WORM, q + z), about_worm(.35 - math.pi / 2), s), about_worm(.35), h)
        hose(p, [side(-.11, .20, -.05), side(-.10, .29, -.05), side(0, .318, 0), side(.10, .29, .05), side(.11, .20, .05)], .030, k['brass'], 12, 20)
    soft(p, (-.03, .315, CIRCUITS[0] - .09), (.03, .332, CIRCUITS[1] + .09), .006, k['black'], lambda x, y, z: plus(plus(plus(o, WORM, z), about_worm(.35 - math.pi / 2), x), about_worm(.35), y))


def balls(p, m, k):
    for q in CIRCUITS:
        for i in range(-10, 11):                                                # more than one and a half turns in each of both circuits
            a = i * TAU / 12
            z = q + LEAD * (a / TAU + .5)
            c = plus(down_worm(z), about_worm(a), TRACK)
            lathe(p, c, WORM, [(BALL * math.sin(math.pi * j / 6), -BALL * math.cos(math.pi * j / 6)) for j in range(7)], m['yellow'], 10)


def sector_shaft(p, m, k):
    o = plus(BOSS, UP, HIGH)
    lathe(p, o, UP, [(0, -1.83), (.1245, -1.83), (.1245, .30), (.05, .31), (.05, .42), (0, .42)], m['copper'], 32)
    z = cross(UP, (1, 0, 0))
    for i in (-1, 0, 1):
        t = TAU * i / 12
        u, v = (tuple(a * math.cos(t) + b * math.sin(t) for a, b in zip((1, 0, 0), z)), tuple(b * math.cos(t) - a * math.sin(t) for a, b in zip((1, 0, 0), z)))
        soft(p, (.08, -.021, -.155), (.196, .021, .155), .008, m['copper'], lambda x, y, h, u=u, v=v: plus(plus(plus(o, u, x), v, y * (1 - 7 * (x - ARC))), UP, h), 1)


def valve_body(p, m, k):
    """Turns with the steering wheel. The spool and the twisting bar inside it are not drawn."""
    o = down_worm(0)
    prof, q = [(0, .44), (.12, .44), (.12, .47), (.27, .47)], .47
    for i in range(3):
        prof += [(.30, q + .01), (.30, q + .075), (.262, q + .08), (.262, q + .105)]
        q += .105
    lathe(p, o, WORM, prof + [(.30, q + .005), (.30, .815), (0, .815)], k['brass'], 48)
    for i in range(4):
        z = .47 + .04 + .105 * i - (.02 if i == 3 else 0)
        lathe(p, o, WORM, [(.301, z), (.312, z), (.312, z + .02), (.301, z + .02)], k['black'], 48)
    at, way = around(o, WORM)
    for i in range(3):
        for j in range(4):
            t = TAU * (j + i / 2) / 4
            lathe(p, plus(at(.2625, .5625 + .105 * i, t), way(1, 0, t), 0), way(1, 0, t), [(.011, 0), (0, .001)], k['hole'], 10)


def oil(sc, mat):
    for name, a, b, r0 in (('steering_oil_rear', .925, NUT[0] - .004, .125), ('steering_oil_front', NUT[1] + .014, 1.92, 0)):
        lathe(sc.part(name), down_worm(0), WORM, [(r0, a), (.325, a), (.325, b), (r0, b)] + ([(r0, a)] if r0 else []), mat, 48)


def pinion(p, m, k, L):
    o = (0, 3.44, L)
    lathe(p, o, 'z', [(0, .58), (.19, .58), (.25, .92), (.14, .95), (.14, 2.05), (0, 2.05)], m['chrome'], 40)
    for i in range(13):
        a = TAU * i / 13
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        soft(p, (.14, -.032, .60), (.29, .032, .92), .012, m['chrome'], lambda x, y, z, u=u, v=v: ((u[0] * x + v[0] * (y + (z - .76) * .4)) * (.8 + (z - .6) * .62), o[1] + (u[1] * x + v[1] * (y + (z - .76) * .4)) * (.8 + (z - .6) * .62), L + z), 1)
    for z in (1.05, 1.62):
        lathe(p, o, 'z', [(.14, z), (.32, z), (.32, z + .2), (.14, z + .2)], k['cast'], 36)


def build(out_path, variant='ext'):
    import sonoma_model as sm
    sc = sm.GlbScene()
    sc.outward = True
    m = sm._make_materials(sc, sm.SPECS[variant]['paint'])
    k = {**paints(sc), **__import__('engine').paints(sc)}
    L = -sm.SPECS[variant]['wheelbase']
    for name, make in (('crankshaft', crankshaft), ('camshaft', camshaft), ('timing_chain', chain), ('torque_converter', converter), ('gear_input', gear_input), ('gear_output', gear_output)):
        make(sc.part(name), m, k)
    ring_gear(sc.part('ring_gear'), m, k, L)
    pinion(sc.part('pinion_gear'), m, k, L)
    differential(sc, m, k, L)
    for name, make in (('steering_worm', worm_shaft), ('rack_piston', rack_piston), ('steering_balls', balls), ('pitman_shaft', sector_shaft), ('steering_valve', valve_body)):
        make(sc.part(name), m, k)
    oil(sc, sc.mat('steering_oil', (.75, .20, .10, .38), 0, .25, 'BLEND'))
    for c in cylinders():
        piston(sc.part('piston_%d' % c['name']), c, m, k)
        rod(sc.part('rod_%d' % c['name']), c, m, k)
    for v in valves():
        valve(sc.part('valve_' + v['name']), v, m, k)
        rocker(sc.part('rocker_' + v['name']), v, m, k)
        pushrod(sc.part('pushrod_' + v['name']), v, m, k)
    used = sorted({q for p in sc.parts for q in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(q): v for q, v in p.prims.items()}
    sc.export_glb(out_path)


def motion():
    """The same engine as numbers for data/inside.js."""
    n = lambda *q: [round(a, 4) for a in q]
    out = dict(at=[0, CRANK_Y, 0], tilt=0, stroke=STROKE, rod=ROD, pistons=['piston_'], rods=['rod_'],
               cylinders=[dict(name=str(c['name']), bank=c['bank'], throw=c['throw'], z=round(c['z'], 3)) for c in cylinders()], valves=[])
    for v in valves():
        out['valves'].append(dict(peak=v['peak'], high=LIFT, parts=[
            dict(nodes=['valve_' + v['name']], slide=n(-v['lean'][0], -v['lean'][1], 0)),
            dict(nodes=['rocker_' + v['name']], at=n(*v['pivot'], v['z']), turn=round(-v['c']['side'] / .22, 3)),
            dict(nodes=['pushrod_' + v['name']], slide=n(v['rod'][0] / RATIO, v['rod'][1] / RATIO, 0))]))
    return out


if __name__ == '__main__':
    import json
    print('// Made by car-src/gmc-sonoma-1995-ext/inside.py: what moves inside the 4.3L V6, seen from the middle of the crankshaft. 1 = 10 cm, angles in degrees of the crankshaft\nexport const engine = ' + json.dumps({k: v for k, v in motion().items() if k != 'valves'})[:-1] + ', valves: [\n' + ''.join('  ' + json.dumps(v) + ',\n' for v in motion()['valves']) + '] };')
