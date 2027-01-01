"""Parts of the 4.3L engine bay, one function each. Same units and axes as kinger.py (1 = 10 cm).

Places and outer sizes: read off the bay scan of the extended cab, to 2-3 cm. Shapes the scan does not show (throttle body, valve covers,
back of the alternator, clutch of the compressor): from photos of the same parts on sale, looked at only, proportions by eye.
"""
import math

from kinger import HOOD_E, bez, curve, letters, sheet, span

TAU = 2 * math.pi
unit = lambda v: (lambda n: tuple(c / n for c in v))(math.sqrt(sum(c * c for c in v)) or 1.0)
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
plus = lambda a, b, k=1.0: tuple(p + q * k for p, q in zip(a, b))


# ---- Shapes ----

def lay(part, P, N, mat):
    """Quads through a grid of points with their normals; every triangle faces the way its normals do."""
    pos, nor, idx = part._buf(mat)
    base, w = len(pos) // 3, len(P[0])
    for pc, nc in zip(P, N):
        for p, n in zip(pc, nc):
            pos.extend(p)
            nor.extend(n)
    for i in range(len(P) - 1):
        for j in range(w - 1):
            for tri in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                a, b, c = (P[k][m] for k, m in tri)
                g = cross(plus(b, a, -1), plus(c, a, -1))
                if sum(q * q for q in g) < 1e-14:
                    continue
                s = sum(g[t] * sum(N[k][m][t] for k, m in tri) for t in range(3))
                ids = [base + k * w + m for k, m in tri]
                idx.extend(ids if s >= 0 else ids[::-1])


def around(c, axis):
    """(r, h, angle) -> point around the line through c, and the same for directions."""
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis) or unit(axis)
    e = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    if axis == 'z':
        e = (1, 0, 0)
    f = cross(d, e)
    way = lambda r, h, a: tuple(r * (math.cos(a) * e[i] + math.sin(a) * f[i]) + h * d[i] for i in range(3))
    return lambda r, h, a: plus(c, way(r, h, a)), way


def lathe(part, c, axis, prof, mat, n=40, wave=None):
    """Turned part. prof: (radius, height) from the bottom, out, up and back in. Edges over 40 degrees stay sharp."""
    at, way = around(c, axis)
    seg = [unit((b[1] - a[1], a[0] - b[0])) for a, b in zip(prof, prof[1:])]
    for k, (a, b) in enumerate(zip(prof, prof[1:])):
        ends = []
        for j in (k - 1, k + 1):
            near = seg[j] if 0 <= j < len(seg) else seg[k]
            ends.append(unit((seg[k][0] + near[0], seg[k][1] + near[1])) if near[0] * seg[k][0] + near[1] * seg[k][1] > .76 else seg[k])
        angles = [TAU * i / n for i in range(n + 1)]
        r = lambda q, t: q[0] * (wave(t) if wave else 1)
        lay(part, [[at(r(a, t), a[1], t), at(r(b, t), b[1], t)] for t in angles], [[way(m[0], m[1], t) for m in ends] for t in angles], mat)


def soft(part, lo, hi, r, mat, f=None, n=2):
    """Box with rounded edges and corners. f moves its points."""
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
    r = min([r] + [(b - a) / 2 for a, b in zip(lo, hi)])
    turn = [-math.pi / 4 + math.pi / 4 * i / n for i in range(n)] + [-1e-3, 1e-3] + [math.pi / 4 * i / n for i in range(1, n + 1)]
    for k in range(3):
        for s in (1, -1):
            P, N = [], []
            for a in turn:
                pc, nc = [], []
                for b in turn:
                    d = [0, 0, 0]
                    d[k], d[(k + 1) % 3], d[(k + 2) % 3] = s, math.tan(a), math.tan(b)
                    d = unit(d)
                    p = tuple((hi[i] - r if d[i] > 0 else lo[i] + r) + r * d[i] for i in range(3))
                    if f:
                        q = f(*p)
                        d = unit(plus(f(*plus(p, d, .01)), q, -1))
                        p = q
                    pc.append(p)
                    nc.append(d)
                P.append(pc)
                N.append(nc)
            lay(part, P, N, mat)


def hose(part, pts, radius, mat, n=20, steps=60, ends=True):
    """Hose along a smooth line through pts. radius: number or function of the way along it, 0 to 1."""
    keys = [i / (len(pts) - 1) for i in range(len(pts))]
    line = [curve(*[(k, p[i]) for k, p in zip(keys, pts)]) for i in range(3)]
    way = [tuple(g(i / steps) for g in line) for i in range(steps + 1)]
    rad = radius if callable(radius) else (lambda t: radius)
    side, P, N = None, [], []
    for i, p in enumerate(way):
        d = unit(plus(way[min(steps, i + 1)], way[max(0, i - 1)], -1))
        side = side or ((1, 0, 0) if abs(d[0]) < .8 else (0, 1, 0))
        side = unit(plus(side, d, -sum(a * b for a, b in zip(side, d))))
        up, r = cross(d, side), rad(i / steps)
        length = math.dist(way[min(steps, i + 1)], way[max(0, i - 1)]) or 1
        slope = (rad(min(1, (i + 1) / steps)) - rad(max(0, (i - 1) / steps))) / length
        ring = [tuple(math.cos(TAU * j / n) * side[q] + math.sin(TAU * j / n) * up[q] for q in range(3)) for j in range(n + 1)]
        P.append([plus(p, v, r) for v in ring])
        N.append([unit(plus(v, d, -slope)) for v in ring])
        if ends and i in (0, steps):
            v = tuple(c * (1 if i else -1) for c in d)
            lay(part, [[p] * (n + 1), P[-1]], [[v] * (n + 1)] * 2, mat)
    lay(part, P, N, mat)
    return way


def bolt(part, p, axis, r, m, h=.09):
    lathe(part, p, axis, [(r * 1.45, 0), (r * 1.45, .025), (r * 1.1, .03)], m['steel'], 16)
    lathe(part, p, axis, [(r, .02), (r, h), (0, h)], m['steel'], 6)


def band(part, c, axis, r, h0, h1, a0, a1, mat, n=10):
    """Label or dark opening on a turned part."""
    at, way = around(c, axis)
    r0, r1 = r if isinstance(r, tuple) else (r, r)
    d = unit((h1 - h0, r0 - r1))
    angles = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    lay(part, [[at(r0, h0, a), at(r1, h1, a)] for a in angles], [[way(d[0], d[1], a)] * 2 for a in angles], mat)


def tag(part, x0, x1, z0, z1, y, mat):
    lay(part, [[(x0, y, z0), (x0, y, z1)], [(x1, y, z0), (x1, y, z1)]], [[(0, 1, 0)] * 2] * 2, mat)


# ---- Parts ----

def paints(sc):
    mat = sc.mat
    return dict(rust=mat('rust', (.17, .065, .038, 1.0), .1, .85), lid=mat('air_lid', (.155, .078, .056, 1.0), .1, .78),
                lid_reg=mat('air_lid_reg', (.14, .145, .15, 1.0), .18, .68), cast=mat('cast', (.27, .27, .26, 1.0), .3, .7),
                black=mat('black_steel', (.028, .029, .031, 1.0), .35, .38), plastic=mat('black_plastic', (.030, .031, .033, 1.0), 0, .55), rubber=mat('rubber', (.022, .022, .024, 1.0), 0, .8),
                hole=mat('hole', (.008, .008, .009, 1.0), 0, .95), tank=mat('tank', (.50, .43, .30, 1.0), 0, .55), amber=mat('fluid_amber', (.62, .46, .16, 1.0), 0, .45),
                tan=mat('plug_tan', (.45, .33, .16, 1.0), 0, .6), green=mat('label_green', (.05, .38, .12, 1.0), 0, .6),
                interstate=mat('interstate_green', (.04, .48, .11, 1.0), 0, .46), wash_blue=mat('wash_blue', (.46, .66, .78, 1.0), 0, .44),
                brass=mat('brass', (.55, .40, .14, 1.0), .7, .4))


def air_cleaner(air, m, k, variant='ext'):
    lid_mat = k['lid_reg'] if variant == 'reg' else k['lid']
    c = (-.30, 0, -.57)
    lathe(air, c, 'y', [(.95, 9.0), (1.42, 9.08), (1.55, 9.2), (1.57, 9.80)], k['black'], 72)
    lathe(air, c, 'y', [(1.60, 9.80), (1.67, 9.82), (1.68, 9.90), (1.64, 9.97), (1.55, 9.99), (1.50, 9.95), (1.45, 9.95), (1.38, 10.03), (1.30, 10.07), (1.06, 10.09),
                        (1.02, 10.06), (.60, 10.07), (.55, 10.11), (.45, 10.12), (.41, 10.08), (0, 10.08)], lid_mat, 72)
    for x, z, a in ((-.85, -.66, .3), (.25, -.78, -.5)):                        # wing nuts
        lathe(air, (x, 0, z), 'y', [(.16, 10.06), (.13, 10.16), (.08, 10.22), (0, 10.22)], k['black'], 18)
        lathe(air, (x, 0, z), 'y', [(.045, 10.2), (.045, 10.29), (0, 10.30)], m['steel'], 10)
        for s in (1, -1):
            f = lambda u, v, w, x=x, z=z, a=a: (x + u * math.cos(a) - w * math.sin(a), v, z + u * math.sin(a) + w * math.cos(a))
            soft(air, (s * .06, 10.09, -.045), (s * .24, 10.26, .045), .045, k['black'], f)
    flare = lambda x, y, z: (x, 9.60 + (y - 9.60) * (.90 + .10 * min(1, max(0, (x - .8) / .8))), .35 + (z - .35) * (1.12 - .10 * min(1, max(0, (x - .6) / 1.2))))
    soft(air, (.55, 9.20, -.34), (2.58, 9.99, 1.04), .24, lid_mat, flare, 4)
    soft(air, (2.50, 9.16, -.38), (2.62, 10.03, 1.08), .10, k['black'], None, 3)
    soft(air, (2.62, 9.14, -.40), (2.76, 10.05, 1.10), .24, k['rubber'], None, 4)
    ribs = lambda t: .56 - .06 * t + (.045 * math.sin(t * 74) if .42 < t < .90 else 0)
    hose(air, [(2.60, 9.58, .35), (3.05, 9.50, .52), (3.45, 9.28, .98), (3.85, 9.02, 1.62), (4.12, 8.92, 2.15)], ribs, k['rubber'], 28, 130)
    lean = lambda x, y, z: (x + (z - 1.85) * .20, y - .05 * max(0, z - 2.6) ** 2, z)
    soft(air, (3.72, 8.15, 1.80), (4.86, 9.78, 2.75), .24, k['black'], lean, 4)
    soft(air, (3.78, 7.9, 2.45), (4.92, 9.70, 4.05), .30, k['black'], lean, 4)


def throttle_body(tbi, m, k):
    """Two-barrel unit with two injectors under tan plugs, fuel meter cover, throttle lever and position sensor."""
    soft(tbi, (-1.05, 8.12, -1.22), (.45, 8.42, .08), .14, k['cast'], None, 3)
    for x in (-.62, .02):
        c = (x, 0, -.62)
        lathe(tbi, c, 'y', [(.36, 8.35), (.40, 8.55), (.40, 8.78), (.35, 8.80), (.33, 8.62), (0, 8.60)], k['cast'], 30)
        lathe(tbi, c, 'y', [(.17, 8.55), (.17, 8.86), (.10, 8.90), (0, 8.90)], m['steel'], 20)
        soft(tbi, (x - .13, 8.84, -.76), (x + .13, 9.03, -.48), .04, k['tan'])
        hose(tbi, [(x, 8.98, -.50), (x + .08, 9.0, -.25), (x + .3, 8.82, .05)], .022, m['yellow'], 6, 10)
    soft(tbi, (-.78, 8.62, -1.18), (.18, 8.92, -.88), .08, k['cast'], None, 3)
    lathe(tbi, (-.62, 8.78, -1.16), (0, 0, -1), [(.20, 0), (.20, .16), (.12, .20), (0, .20)], k['cast'], 20)
    for x in (-.72, -.30, .12):
        bolt(tbi, (x, 8.90, -1.03), 'y', .05, m)
    lathe(tbi, (.42, 8.42, -.6), 'x', [(.05, 0), (.05, .42), (0, .42)], m['steel'], 12)
    soft(tbi, (.62, 8.18, -.78), (.70, 8.66, -.42), .03, m['steel'])
    soft(tbi, (-1.30, 8.28, -.80), (-1.02, 8.58, -.40), .06, k['plastic'])
    lathe(tbi, (-.95, 8.42, .02), 'z', [(.13, 0), (.13, .34), (.09, .38), (0, .38)], m['steel'], 16)


def alternator(alt, m, k):
    """Cast shell with a ring of cooling slots at each end, as the scan shows; the fans are inside."""
    c = (2.03, 9.00, 0)
    lathe(alt, c, 'z', [(0, 1.06), (.52, 1.06), (.66, 1.12), (.755, 1.26), (.77, 1.34), (.77, 1.70), (.735, 1.71), (.735, 1.80), (.79, 1.81), (.79, 2.16), (.76, 2.26),
                        (.60, 2.40), (.40, 2.46), (.22, 2.46)], k['cast'], 64)
    for i in range(26):
        a = TAU * i / 26
        band(alt, c, 'z', .776, 1.38, 1.62, a, a + .13, k['hole'], 2)
        band(alt, c, 'z', .796, 1.88, 2.12, a, a + .13, k['hole'], 2)
        band(alt, c, 'z', (.742, .625), 2.285, 2.395, a, a + .12, k['hole'], 2)
    for a in (.35, 2.45, 4.1, 5.3):                                             # long bolts through both halves
        at = around(c, 'z')[0]
        p = at(.80, 0, a)
        lathe(alt, (p[0], p[1], 0), 'z', [(.075, 1.45), (.085, 1.5), (.085, 2.2), (0, 2.2)], k['cast'], 12)
        bolt(alt, (p[0], p[1], 2.2), 'z', .05, m, .07)
    for y0, y1, z0, z1 in ((8.55, 8.85, 1.10, 1.40), (8.55, 8.85, 2.02, 2.32)):
        soft(alt, (2.68, y0, z0), (3.0, y1, z1), .10, k['cast'], None, 3)
        lathe(alt, (2.86, y0 + .15, z0 - .02), 'z', [(.09, 0), (.09, .34), (0, .34)], m['steel'], 14)
    lathe(alt, c, 'z', [(.10, 2.44), (.10, 2.56), (.33, 2.56), (.36, 2.60)] + [q for i in range(5) for q in ((.355, 2.62 + .055 * i), (.31, 2.645 + .055 * i))] +
          [(.36, 2.91), (.33, 2.94), (.20, 2.92), (.14, 2.86), (0, 2.86)], k['black'], 40)
    bolt(alt, (2.03, 9.0, 2.86), 'z', .09, m, .10)
    soft(alt, (1.62, 9.10, .92), (1.98, 9.38, 1.10), .05, k['plastic'])
    lathe(alt, (2.40, 9.22, 1.10), (0, 0, -1), [(.12, 0), (.12, .16), (.07, .20), (0, .20)], m['red'], 14)
    soft(alt, (1.25, 7.62, 1.72), (2.85, 8.32, 2.22), .14, k['cast'], None, 3)


def compressor(acc, m, k):
    """GM R4 type: short wide drum, clutch with grooved pulley in front, both pipes at the back. No belt on it on this truck."""
    c = (-2.30, 9.12, 0)
    lathe(acc, c, 'z', [(0, .42), (.70, .42), (.82, .46), (.84, .52)], k['cast'], 56)
    lathe(acc, c, 'z', [(.84, .52), (.875, .55), (.875, 1.42), (.85, 1.46)], k['black'], 64)
    lathe(acc, c, 'z', [(.85, 1.46), (.82, 1.53), (.45, 1.56), (.40, 1.62)], k['cast'], 56)
    for h, mat in ((.66, m['yellow']), (.86, m['blue'])):                       # sticker on top
        band(acc, c, 'z', .879, h, h + .12, 1.75, 2.35, mat)
    for i in range(6):
        p = around(c, 'z')[0](.66, 1.54, TAU * (i + .5) / 6)
        bolt(acc, p, 'z', .045, m, .06)
    lathe(acc, c, 'z', [(.40, 1.60), (.60, 1.60), (.635, 1.64)] + [q for i in range(6) for q in ((.63, 1.66 + .06 * i), (.575, 1.69 + .06 * i))] + [(.635, 2.03), (.62, 2.08), (.50, 2.08), (.48, 2.04)], k['rust'], 56)
    lathe(acc, c, 'z', [(.47, 2.05), (.47, 2.10), (.18, 2.13), (.17, 2.07), (0, 2.07)], k['rust'], 40)
    for i in range(3):                                                          # drive plate with its three arms
        a = TAU * i / 3 + .4
        f = lambda x, y, z, a=a: plus(c, (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
        soft(acc, (.14, -.09, 2.10), (.44, .09, 2.165), .03, k['rust'], f)
        bolt(acc, f(.36, 0, 2.16), 'z', .035, m, .04)
    bolt(acc, (c[0], c[1], 2.07), 'z', .07, m)
    soft(acc, (-3.12, 9.42, .16), (-2.45, 9.92, .56), .10, k['cast'], None, 3)


def drier(dry, m, k):
    lathe(dry, (-4.20, 0, .68), 'y', [(0, 7.88), (.38, 7.88), (.47, 7.96), (.48, 8.6), (.465, 8.62), (.48, 8.64), (.48, 9.62), (.44, 9.78), (.30, 9.86), (.12, 9.88), (0, 9.88)], m['alum'], 44)
    lathe(dry, (-4.20, 9.55, .30), (-.02, .25, -1), [(.13, 0), (.13, .30), (.17, .30), (.17, .44), (.12, .46), (.12, .7), (0, .7)], m['alum'], 18)
    lathe(dry, (-3.84, 9.58, .40), (.8, .35, -.6), [(.10, 0), (.10, .22), (.14, .24), (.14, .42), (0, .42)], m['steel'], 16)
    lathe(dry, (-4.62, 9.50, .62), (-1, .1, -.2), [(.07, 0), (.07, .12), (.10, .13), (.10, .30), (0, .30)], k['plastic'], 14)
    lathe(dry, (-4.18, 9.42, 1.12), 'z', [(.15, 0), (.15, .22), (.12, .24), (.12, .5)], k['brass'], 6)
    loop = [(-4.16, 9.42, 1.45), (-4.10, 9.50, 2.0), (-3.98, 9.42, 2.95), (-3.40, 9.26, 3.72), (-2.75, 9.24, 3.95), (-2.12, 9.45, 3.45), (-1.94, 9.75, 2.65), (-2.28, 10.02, 1.50), (-2.62, 10.10, .85)]
    hose(dry, loop, .165, k['rubber'], 20, 90)
    hose(dry, loop[:2], .19, m['alum'], 18, 8)
    hose(dry, [(-2.52, 10.10, 1.08), (-2.66, 10.10, .75), (-2.76, 10.02, .10), (-2.78, 9.75, .02), (-2.78, 9.62, .30)], lambda t: .19 if t < .22 else .13, m['alum'], 18, 40)
    hose(dry, [(-2.98, 9.72, .30), (-3.10, 9.92, -.02), (-3.36, 9.95, -.02), (-3.58, 9.70, .45), (-3.58, 9.35, 1.4), (-3.62, 9.0, 2.9), (-3.72, 8.65, 4.3), (-3.62, 7.6, 5.55)], lambda t: .10 if t < .32 or t > .85 else .135,
         m['alum'], 14, 80)
    lathe(dry, (-3.10, 9.66, .36), 'z', [(.14, -.12), (.14, .10), (0, .10)], m['steel'], 6)


def tensioner(ten, m, k, variant='ext'):
    can = (-.46, 9.08, 0) if variant == 'reg' else (-.48, 9.26, 0)               # Kinger: round shape measured on both of its bay scans
    lathe(ten, can, 'z', [(0, 1.90), (.40, 1.90), (.44, 1.96), (.45, 2.60), (.42, 2.78), (.36, 2.88), (.18, 2.92), (.16, 2.86), (0, 2.86)], k['cast'], 40)
    for i in range(5):
        a = TAU * i / 5 + .3
        p = around(can, 'z')[0](.45, 0, a)
        soft(ten, (p[0] - .05, p[1] - .05, 1.98), (p[0] + .05, p[1] + .05, 2.62), .05, k['cast'])
    if variant == 'reg':                                                        # open-bridged cast aluminum A/C-delete bracket + single idler (Queenie scan)
        soft(ten, (-3.05, 8.58, 1.50), (-1.28, 9.02, 1.98), .10, k['cast'], None, 3)
        for x in (-2.95, -1.55):
            soft(ten, (x - .14, 8.05, 1.62), (x + .14, 9.02, 2.12), .08, k['cast'], None, 2)
            bolt(ten, (x, 8.88, 2.12), 'z', .065, m)
        c = (-2.28, 8.38, 0)
        lathe(ten, c, 'z', [(.12, 2.14), (.68, 2.20), (.72, 2.24), (.72, 2.58), (.64, 2.62), (.60, 2.40), (.20, 2.38), (0, 2.54)], k['black'], 48)
        bolt(ten, (-2.28, 8.38, 2.54), 'z', .075, m)
        return
    soft(ten, (-1.42, 8.35, 1.72), (-.75, 9.42, 2.12), .14, k['cast'], None, 3)
    soft(ten, (-2.78, 7.70, 1.66), (-1.05, 8.42, 2.18), .16, k['cast'], None, 3)
    for x, y in ((-1.18, 9.22), (-1.18, 8.6), (-2.55, 8.05)):
        bolt(ten, (x, y, 2.12), 'z', .07, m)
    soft(ten, (-2.10, 8.30, 1.80), (-1.54, 9.02, 2.30), .12, k['cast'], None, 3)
    c = (-1.82, 8.76, 0)                                                        # idler: middle, size and depth from the scans
    lathe(ten, c, 'z', [(.20, 2.28), (.20, 2.56), (.50, 2.58), (.53, 2.61), (.53, 2.87), (.50, 2.90), (.46, 2.76), (.22, 2.72), (.20, 2.88), (0, 2.88)], k['black'], 48)
    bolt(ten, (c[0], c[1], 2.88), 'z', .08, m)
    for i in range(6):
        band(ten, c, 'z', (.43, .27), 2.759, 2.733, TAU * i / 6, TAU * i / 6 + .55, k['hole'], 4)


def radiator(rad, m, k):
    # Core 26 1/4 x 15 x 1 in: LMC Truck CST.97 page 121 for the 4.3L of 1996-04. It lists none for 1994-95, so check the height on the truck
    rad.box(-3.335, 4.94, 4.82, 3.335, 8.75, 5.075, m['alum'])
    for s in (1, -1):
        soft(rad, (s * 3.30, 4.72, 4.62), (s * 3.98, 9.02, 5.22), .12, k['plastic'], None, 3)
        for y in span(5.0, 8.6, .4):
            soft(rad, (s * 3.28, y, 4.58), (s * 4.00, y + .07, 5.24), .03, k['plastic'], None, 1)
    front = lambda x: 5.25 + .02 * x
    rear = lambda x: 5.25 - 1.15 - .72 * max(0, 1 - (abs(x - .1) / 2.35) ** 2.2) ** .6

    def top(x, t):
        z = front(x) + (rear(x) - front(x)) * t
        hump = max(0, 1 - ((x - .1) / 2.3) ** 2) * min(1, max(0, (t - .30) / .45))
        return x, 9.18 + .16 * hump - .10 * max(0, t - .85) / .15, z
    up = lambda p: (0, 1, 0)
    sheet(rad, span(-3.45, 3.85, .16), 0, 1, 22, top, k['plastic'], k['plastic'], .10, up)
    sheet(rad, span(-3.45, 3.85, .25), 0, 1, 4, lambda x, t: (x, top(x, 1)[1] - .05 - .85 * t, rear(x) + .02 + .10 * t), k['plastic'], k['plastic'], .06, lambda p: (0, 0, -1))
    for x0, x1 in ((-1.60, -.32), (.72, 2.0)):                                  # raised frames
        q = [(x0, .20), (x1, .20), (x1, .44), (x0, .44), (x0, .20)]
        rad.tube([plus(top(x, t), (0, .01, 0)) for x, t in q], .035, k['plastic'], segs=6)
    for x in (-3.05, -2.75, 2.85, 3.25):                                        # stiffeners at both ends
        soft(rad, (x - .03, 9.16, 4.15), (x + .03, 9.32, 5.2), .025, k['plastic'], None, 1)
    letters(rad, 'CAUTION-FAN', -.68, -3.88, .10, .15, .014, 0, 1, k['rubber'], lambda x, y, _: (x, top(x, .82)[1] + .012, -y))
    soft(rad, (-3.35, 9.10, 5.20), (3.75, 9.24, 5.72), .05, k['plastic'], None, 2)
    for z in (5.38, 5.44, 5.50, 5.56):                                          # lines of small print
        tag(rad, -2.05, -.95 - (z * 7 % .3), z, z + .018, 9.249, m['trim'])
        tag(rad, -.62, -.12, z, z + .03, 9.249, m['trim'])
    tag(rad, -2.12, -.75, 5.33, 5.62, 9.245, m['plastic_w'])
    tag(rad, -.68, -.02, 5.33, 5.62, 9.245, m['plastic_w'])
    for x in (-2.55, 3.1, .25):
        bolt(rad, (x, 9.24, 5.46), 'y', .07, m)
    for a, b in ((-3.3, -2.3), (2.4, 3.8)):
        rad.box(a, 4.5, 3.9, b, 8.95, 4.75, k['plastic'])
    rad.box(-2.3, 4.35, 3.9, 2.4, 4.68, 4.75, k['plastic'])
    for s in (1, -1):                                                           # lower pads
        soft(rad, (s * 2.4, 4.56, 4.66), (s * 3.9, 4.76, 5.18), .05, k['rubber'])
    lathe(rad, (.08, 0, .98), 'y', [(.42, 8.05), (.42, 8.22), (.32, 8.30), (.27, 8.75), (.30, 8.82), (0, 8.82)], k['cast'], 28)      # water outlet on the intake
    line = [(.08, 8.62, .98), (.12, 9.12, 1.10), (.48, 9.52, 1.75), (1.0, 9.62, 2.5), (1.75, 9.50, 3.08), (2.6, 9.42, 3.30), (3.35, 9.22, 3.55), (3.62, 8.95, 4.15), (3.66, 8.70, 4.62)]
    way = hose(rad, line, .265, k['rubber'], 26, 100)
    hose(rad, [way[i] for i in (62, 64, 66, 68)], .272, m['plastic_w'], 26, 10, False)
    for i in (5, 96):
        hose(rad, [way[i - 1], way[i], way[i + 1]], .285, m['steel'], 26, 4)
    hose(rad, [(-.8, 5.4, 2.1), (-1.6, 4.95, 2.9), (-2.6, 4.65, 3.8), (-3.62, 5.05, 4.75)], .24, k['rubber'], 20, 40)
    # Passenger-side heater core supply/return hoses sweeping around right valve cover to firewall
    # (estimated route: between the front of the head and the belt, then under the A/C compressor)
    hose(rad, [(-1.0, 6.95, 2.1), (-2.55, 6.95, 2.1), (-2.95, 7.12, 1.5), (-3.05, 7.32, .4), (-3.5, 7.85, -.8), (-3.95, 8.2, -2.05), (-4.35, 8.45, -3.35)], .17, k['rubber'], 18, 60)
    hose(rad, [(-1.0, 6.5, 2.1), (-2.55, 6.5, 2.1), (-2.93, 6.72, 1.5), (-3.10, 6.90, .4), (-3.75, 7.4, -.9), (-4.35, 7.85, -2.2), (-4.60, 8.05, -3.35)], .15, k['rubber'], 16, 55)


def radiator_cap(cap, m, k, variant='ext'):
    c = (-3.74, 0, 4.86)
    top_mat = m['red'] if variant == 'reg' else k['plastic']
    lathe(cap, c, 'y', [(.19, 8.8), (.19, 9.05), (.29, 9.06), (.30, 9.12), (.28, 9.22), (.22, 9.25), (0, 9.25)], top_mat, 36)
    if variant != 'reg':
        lathe(cap, c, 'y', [(.20, 9.251), (.20, 9.258), (.16, 9.258), (.16, 9.251)], k['green'], 30)


def battery(bat, m, k, variant='ext'):
    # Sits cleanly inside passenger battery tray with clearance from radiator (-4.0) & front fender curve (z<5.02)
    soft(bat, (-6.36, 7.2, 3.38), (-4.42, 8.72, 4.98), .07, k['plastic'], None, 2)
    lid_mat = k['interstate'] if variant == 'reg' else k['plastic']
    soft(bat, (-6.40, 8.66, 3.34), (-4.38, 8.98, 5.02), .07, lid_mat, None, 2)
    for z in span(3.46, 4.90, .12):                                             # ribs of the case
        soft(bat, (-4.44, 7.3, z - .02), (-4.39, 8.6, z + .02), .015, k['plastic'], None, 1)
    y = 8.985
    if variant == 'reg':                                                        # Interstate green-top battery (Queenie bay scan)
        tag(bat, -6.12, -4.68, 3.60, 4.22, y, m['plastic_w'])
        tag(bat, -5.98, -4.82, 4.42, 4.78, y, m['plastic_w'])
        for z in (4.26, 4.36):
            soft(bat, (-6.22, 8.95, z), (-4.60, 9.02, z + .05), .02, k['interstate'], None, 1)
    else:
        tag(bat, -6.16, -5.40, 3.56, 3.98, y, m['plastic_w'])
        tag(bat, -5.40, -5.04, 3.56, 3.98, y, k['green'])
        tag(bat, -5.04, -4.82, 3.56, 3.98, y, m['yellow'])
        tag(bat, -6.16, -4.62, 4.56, 4.84, y, m['yellow'])
        tag(bat, -5.92, -4.76, 4.28, 4.44, y, m['alum'])
        for z in (4.06, 4.20):
            soft(bat, (-6.24, 8.95, z), (-4.54, 9.02, z + .07), .02, k['plastic'], None, 1)
    lathe(bat, (-6.22, 0, 3.60), 'y', [(.08, 8.98), (.08, 8.99), (0, 8.99)], m['yellow'], 18)
    lathe(bat, (-4.93, 8.35, 3.38), (0, 0, -1), [(.17, 0), (.17, .10), (.13, .12), (0, .12)], m['red'], 18)
    lathe(bat, (-6.02, 8.35, 3.38), (0, 0, -1), [(.17, 0), (.17, .10), (.13, .12), (0, .12)], m['steel'], 18)


def booster(bst, m, k):
    lathe(bst, (3.8, 8.72, 0), 'z', [(0, -3.5), (.85, -3.5), (1.06, -3.38), (1.13, -3.2), (1.14, -2.92), (1.19, -2.90), (1.19, -2.82), (1.13, -2.80), (1.08, -2.62), (.92, -2.42),
                                     (.55, -2.32), (.42, -2.30), (.40, -2.18), (0, -2.18)], k['black'], 56)
    lathe(bst, (3.02, 9.14, -2.50), (-.25, .3, 1), [(.12, 0), (.12, .14), (.08, .16), (.08, .34), (0, .34)], k['plastic'], 14)


def master(mc, m, k, variant='ext'):
    lathe(mc, (3.82, 8.42, 0), 'z', [(0, -2.3), (.52, -2.3), (.52, -2.18), (.32, -2.14), (.31, -1.2), (.34, -1.1), (.34, .10), (.30, .22), (.20, .26), (.19, .36), (0, .36)], k['cast'], 30)
    for z in (-1.45, -.35):
        lathe(mc, (3.82, 0, z), 'y', [(.26, 8.55), (.24, 8.92), (0, 8.92)], k['cast'], 22)
        lathe(mc, (4.10, 8.42, z), 'x', [(.13, 0), (.13, .16), (.09, .17), (.09, .30), (0, .30)], k['brass'], 6)
    taper = lambda x, y, z: (3.88 + (x - 3.88) * (.80 + .20 * (y - 8.85) / .7), y, -.88 + (z + .88) * (.86 + .14 * (y - 8.85) / .7))
    res_mat = k['tank'] if variant == 'reg' else k['amber']
    soft(mc, (3.38, 8.85, -1.68), (4.38, 9.56, -.06), .14, res_mat, taper, 3)
    soft(mc, (3.30, 9.52, -1.76), (4.46, 9.64, .02), .06, k['plastic'], None, 3)
    soft(mc, (3.36, 9.58, -1.70), (4.40, 9.80, -.04), .12, k['plastic'], None, 3)
    soft(mc, (3.56, 9.79, -1.20), (4.20, 9.835, -.30), .02, k['plastic'], None, 1)
    for z in (-1.40, -.36):
        soft(mc, (4.40, 9.36, z - .08), (4.50, 9.74, z + .08), .03, k['plastic'], None, 1)


def coolant_tank(tank, m, k, variant='ext'):
    sag = lambda x, y, z: (x, y - .10 * max(0, -.35 + (x + 6.75) * .5) - (.06 * math.sin(3 * x) * math.sin(2.6 * z) if y > 8.3 else 0), z)
    for x, y in ((-6.80, 7.78), (-5.80, 6.7)):                                  # the outer half sits on top of the wheelhouse
        soft(tank, (x, y, -.35), (-4.72, 8.72, 1.05), .22, k['tank'], sag, 4)
        soft(tank, (x, y, .60), (-5.02, 8.72, 2.45), .22, k['tank'], sag, 4)
    soft(tank, (-5.55, 6.7, 1.30), (-4.32, 8.55, 2.75), .20, k['tank'], None, 4)
    soft(tank, (-5.80, 6.7, 2.10), (-4.55, 8.60, 3.02), .20, k['tank'], None, 4)
    c = (-5.40, 0, 2.78)
    lathe(tank, c, 'y', [(.36, 8.5), (.34, 8.78), (.30, 8.80)], k['tank'], 28)
    lathe(tank, c, 'y', [(.36, 8.78), (.37, 8.98), (.33, 9.02), (0, 9.02)], k['plastic'], 32, lambda a: 1 + .02 * math.cos(16 * a))
    if variant != 'reg':
        lathe(tank, c, 'y', [(.28, 9.021), (.28, 9.028), (.22, 9.028), (.22, 9.021)], k['green'], 28)
    hose(tank, [(-5.10, 8.75, 2.72), (-4.72, 8.80, 2.45), (-4.68, 8.70, 1.6), (-4.62, 8.3, 1.2)], .10, k['rubber'], 14, 24)


def washer(wash, m, k, variant='ext'):
    body_mat = k['wash_blue'] if variant == 'reg' else m['plastic_w']
    soft(wash, (5.95, 7.22, 2.35), (6.80, 8.25, 4.75), .24, body_mat, None, 4)
    hose(wash, [(6.42, 8.05, 3.25), (6.45, 8.6, 2.95), (6.46, 9.0, 2.84)], lambda t: .34 - .08 * t, m['plastic_w'], 24, 20)
    lathe(wash, (6.46, 9.0, 2.84), (0, 1, -.1), [(.33, 0), (.34, .10), (.30, .15), (0, .16)], k['plastic'], 30)


def fan(eng, m, k):
    """Clutch with cooling fins and seven curved blades behind the shroud."""
    c = (0, 6.8, 0)
    lathe(eng, c, 'z', [(.30, 2.7), (.62, 2.78), (.64, 2.86), (.64, 3.16), (.56, 3.24), (.20, 3.28), (0, 3.28)], k['cast'], 40)
    for i in range(18):
        a = TAU * i / 18
        band(eng, c, 'z', (.56, .30), 3.262, 3.29, a, a + .12, k['hole'], 2)
    for i in range(7):
        def blade(t, w, i=i):
            r, a = .60 + 1.42 * t, TAU * i / 7 + .16 * t + (w - .5) * (.62 - .22 * t)
            return r * math.cos(a), 6.8 + r * math.sin(a), 2.98 + (w - .5) * .55 + .12 * (w - .5) ** 2
        sheet(eng, span(0, 1, .1), 0, 1, 6, blade, k['plastic'], k['plastic'], .05, lambda p: (0, 0, 1))


def heater_box(hv, m, k, variant='ext'):
    """Firewall HVAC housing & passenger-firewall relay bracket (Mitchell 1995 VIN Z Locator + Kinger bay scan)."""
    if variant == 'reg':
        soft(hv, (-5.50, 7.65, -3.45), (-3.85, 9.55, -2.05), .14, k['plastic'], None, 3)
        lathe(hv, (-5.80, 8.45, -2.55), (1, .4, 0), [(0, -.30), (.50, -.30), (.68, -.20), (.72, .1), (.88, .12), (.88, .2), (.75, .24), (.75, .6)], k['plastic'], 36)
        # Single high-speed blower motor relay on right firewall beside heat-only plenum
        soft(hv, (-6.28, 8.92, -3.46), (-5.84, 9.38, -3.12), .04, k['plastic'], None, 2)
        return
    for x0, x1, xf in ((-5.62, -4.46, -4.72), (-4.44, -3.42, -4.0)):
        f = lambda x, y, z, xf=xf: (x + (xf - x) * .34 * max(0, (z + 2.2) / 1.8), y - .16 * max(0, (z + 2.2) / 1.8), z)
        soft(hv, (x0, 7.6, -3.45), (x1, 9.92, -.42), .16, k['plastic'], f, 3)
        for z in (-2.0, -1.4):
            soft(hv, f(x0 + .1, 9.90, z), f(x1 - .1, 9.98, z + .05), .02, k['plastic'], None, 1)
    soft(hv, (-4.52, 7.7, -3.3), (-4.36, 10.0, -.62), .04, k['plastic'], None, 2)
    for z in (-2.4, -1.5, -.8):
        lathe(hv, (-4.44, 0, z), 'y', [(.07, 9.98), (.07, 10.04), (0, 10.04)], m['steel'], 6)
    lathe(hv, (-5.95, 8.45, -2.2), (1, .45, 0), [(0, -.35), (.55, -.35), (.72, -.25), (.76, .1), (.95, .12), (.95, .2), (.80, .24), (.80, .7)], k['plastic'], 40)
    # Passenger-firewall A/C clutch + high-speed blower relay bracket with yellow factory label (confirmed on Kinger scan 9550aa76 & Mitchell Locator)
    soft(hv, (-6.58, 8.75, -3.48), (-5.78, 9.38, -2.86), .05, k['plastic'], None, 2)
    for rx in (-6.36, -5.98):
        soft(hv, (rx - .14, 8.95, -3.38), (rx + .14, 9.46, -2.96), .03, k['black'], None, 2)
    tag(hv, -6.52, -6.04, -3.32, -2.98, 9.468, m['yellow'])
    tag(hv, -6.04, -5.84, -3.32, -2.98, 9.468, m['plastic_w'])


def brake_unit(ab, m, k):
    """Anti-lock hydraulic unit: cast block, solenoid caps, steel lines with their nuts, two plugs in front."""
    import os, sys
    tools_dir = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'tools'))
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    from route import route_hardline
    soft(ab, (5.10, 7.7, .15), (6.62, 8.92, 1.85), .10, k['cast'], None, 3)
    soft(ab, (5.02, 7.7, 1.55), (6.66, 8.70, 2.30), .10, k['cast'], None, 3)
    for x in (5.38, 5.86, 6.34):
        for z in (.98, 1.42):
            lathe(ab, (x, 0, z), 'y', [(.20, 8.90), (.20, 8.96), (.155, 8.97), (.15, 9.16), (.11, 9.19), (0, 9.19)], k['black'], 22)
        soft(ab, (x - .17, 8.66, 1.75), (x + .17, 8.98, 2.22), .06, k['plastic'], None, 2)
    # Solid obstacle AABBs that 3/16" steel brake hardlines must clear (left boxed frame rail & spring tower)
    obstacles = [
        ((3.25, 3.80, -4.50), (4.35, 5.18, 2.50)),  # left boxed front frame rail
    ]
    mc_routes = [
        # Primary & secondary supply lines from master cylinder brass ports (stay outboard & below plastic reservoir)
        [(5.30, 9.12, .45), (5.30, 9.38, .34), (4.95, 9.12, .02), (4.65, 8.55, -.22), (4.40, 8.42, -.35)],
        [(5.55, 9.12, .45), (5.55, 9.40, .30), (5.12, 9.10, -.20), (4.72, 8.55, -1.05), (4.40, 8.42, -1.45)],
        # LF wheel line: wraps neatly to outer LF frame-rail flex-hose bracket (4.35, 4.92, -1.70)
        [(5.80, 9.12, .45), (5.80, 9.40, .32), (5.65, 9.15, -.10), (5.15, 7.60, -.95), (4.62, 5.38, -1.55), (4.35, 4.92, -1.70)],
        # RF wheel line: routed via route_hardline around INNER face of left rail to front crossmember
        [(6.05, 9.12, .45), (6.05, 9.40, .30), (5.88, 9.10, -.15), (5.15, 7.20, -1.15), (3.10, 5.20, -1.92), (3.10, 4.65, -2.18), (1.75, 4.62, -2.20)],
        # Rear brake line: routed via route_hardline around INNER face of left frame rail heading aft
        [(6.30, 9.12, .45), (6.30, 9.38, .28), (6.10, 9.05, -.22), (5.20, 7.05, -1.35), (3.08, 4.95, -2.18), (3.08, 4.45, -2.65), (3.08, 4.25, -4.40)],
    ]
    for idx_r, (x, raw_route) in enumerate(zip((5.30, 5.55, 5.80, 6.05, 6.30), mc_routes)):
        lathe(ab, (x, 0, .45), 'y', [(.095, 8.90), (.095, 9.08), (.05, 9.10), (.05, 9.2)], k['brass'], 6)
        path, clips = route_hardline(raw_route, obstacles=obstacles if idx_r >= 3 else (), r_bend=0.32, clearance=0.12, clip_step=1.5 if idx_r >= 3 else 0)
        hose(ab, path, .046, m['steel'], 10, max(40, len(path) * 2))
        for cx, cy, cz in clips:
            if cy < 5.6:
                soft(ab, (cx - .06, cy - .08, cz - .07), (cx + .14, cy + .08, cz + .07), .02, k['black'], None, 2)
    soft(ab, (4.26, 4.82, -1.80), (4.46, 5.04, -1.60), .02, k['black'], None, 2)       # LF frame-rail hose bracket


def tilt(sx):
    c, s = math.cos(.42), math.sin(.42)
    return lambda x, y, z: (sx * (2.02 + (x - 2.02) * c + (y - 7.75) * s), 7.75 - (x - 2.02) * s + (y - 7.75) * c, z)


def valve_cover(vc, m, k, sx=1):
    """Black steel with lengthwise ribs and three bolts down the middle."""
    f = tilt(sx)
    soft(vc, (1.28, 7.38, -3.52), (2.76, 7.50, 1.80), .05, k['black'], f, 2)
    soft(vc, (1.40, 7.42, -3.38), (2.64, 8.16, 1.66), .20, k['black'], f, 4)
    for x in (1.62, 1.78, 1.94, 2.10, 2.26, 2.42):
        for z0, z1 in ((-3.15, -2.45), (-2.05, -1.05), (-.65, .35), (.75, 1.45)):
            soft(vc, (x - .045, 8.12, z0), (x + .045, 8.21, z1), .04, k['black'], f, 2)
    for z in (-2.25, -.85, .55):
        p = f(2.02, 8.15, z)
        n = unit(plus(f(2.02, 9.15, z), p, -1))
        lathe(vc, p, n, [(.15, -.02), (.15, .03), (.10, .04)], m['steel'], 18)
        bolt(vc, p, n, .07, m, .14)


def intake(im, m, k):
    soft(im, (-1.10, 7.0, -3.15), (1.10, 7.92, 1.45), .20, k['cast'], None, 3)
    soft(im, (-1.05, 7.7, -1.28), (.52, 8.16, .16), .16, k['cast'], None, 3)
    for sx in (1, -1):
        for z in (-2.55, -.95, .75):
            f = lambda x, y, z, sx=sx: (sx * x, y - (x - .8) * .35, z)
            soft(im, (.7, 7.2, z - .34), (1.75, 7.85, z + .34), .16, k['cast'], f, 3)
            bolt(im, (sx * 1.45, 7.62, z + .46), (sx * .35, 1, 0), .07, m)


def oil_cap(oil, m, k, variant='ext'):
    lathe(oil, (-2.65, 0, -1.65), 'y', [(.24, 7.9), (.24, 8.88), (.34, 8.90), (.35, 9.06), (.31, 9.12), (.22, 9.11), (0, 9.11)], k['plastic'], 32, None)
    r_dot = .14 if variant == 'reg' else .20
    lathe(oil, (-2.65, 0, -1.65), 'y', [(r_dot, 9.112), (r_dot, 9.120), (0, 9.120)], m['yellow'], 24)


def fit(sc, m, new, variant='ext'):
    """Puts every part above in place of the plainer one."""
    k = paints(sc)
    names = {p.name for p in sc.parts}
    for name, make in (('air_cleaner', lambda p, m, k: air_cleaner(p, m, k, variant)), ('tbi_unit', throttle_body), ('alternator', alternator), ('radiator', radiator),
                       ('radiator_cap', lambda p, m, k: radiator_cap(p, m, k, variant)), ('battery', lambda p, m, k: battery(p, m, k, variant)),
                       ('brake_booster', booster), ('master_cylinder', lambda p, m, k: master(p, m, k, variant)),
                       ('coolant_reservoir', lambda p, m, k: coolant_tank(p, m, k, variant)),
                       ('washer_reservoir', lambda p, m, k: washer(p, m, k, variant)), ('intake_manifold', intake),
                       ('oil_fill_cap', lambda p, m, k: oil_cap(p, m, k, variant)), ('belt_tensioner', lambda p, m, k: tensioner(p, m, k, variant)),
                       ('ac_compressor', compressor), ('ac_accumulator', drier)):
        if name in names:
            make(new(name), m, k)
    fan(next(p for p in sc.parts if p.name == 'engine_block'), m, k)
    if variant == 'ext':                                                        # wheels of the belt, in one plane
        from ac import CRANK, PUMP, STEER
        block = next(p for p in sc.parts if p.name == 'engine_block')
        for (x, y, r), p in ((CRANK, block), (PUMP, block), (STEER, next(p for p in sc.parts if p.name == 'power_steering_pump'))):
            lathe(p, (x, y, 0), 'z', [(0, 2.38), (.20, 2.38), (.20, 2.58), (r - .03, 2.58), (r, 2.60), (r, 2.88), (r - .03, 2.90), (r - .07, 2.70), (.2, 2.70), (.2, 2.80), (0, 2.80)], k['black'], 56)
    valve_cover(new('valve_cover'), m, k, 1)
    valve_cover(new('valve_cover_r'), m, k, -1)
