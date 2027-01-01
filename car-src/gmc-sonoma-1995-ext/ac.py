"""Kinger's A/C as it should be: complete, on its bracket, with the belt on. The app shows it in place of the parts on the truck today.

    python3 car-src/gmc-sonoma-1995-ext/build.py ac                 # builds model/ac.glb.txt

Size of the compressor: both bay scans, good to 1 cm. Shapes: a rebuild video and an installation video of the same R4 compressor, Chilton
3-18 (V6 photos), looked at only. Place: the pulley sits in the plane of the belt, which the scans show at the generator and the idler, and
clear of the idler, hood and accumulator. How far out and up it sits is an estimate, and so are the bracket, braces and hose bends.
"""
import math

from engine import TAU, around, band, bolt, hose, lathe, lay, paints, soft, tag, unit

C = (-3.05, 8.97, 0)                                                            # axis of the compressor
F = .89                                                                         # how far it sits in front of its place on the scan
BELT = (2.63, 2.85)                                                             # back and front edge of the belt
IDLER = (-1.82, 8.76, .53)
CAN = (-.48, 9.26, .45)


def ring(part, c, a0, a1, r0, r1, z0, z1, mat, n=24):
    """Part of a thick ring around z, closed on all sides."""
    at = lambda r, z, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    for r, s in ((r0, -1), (r1, 1)):
        lay(part, [[at(r, z0, a), at(r, z1, a)] for a in A], [[(s * math.cos(a), s * math.sin(a), 0)] * 2 for a in A], mat)
    for z, s in ((z0, -1), (z1, 1)):
        lay(part, [[at(r0, z, a), at(r1, z, a)] for a in A], [[(0, 0, s)] * 2 for a in A], mat)
    for a, s in ((a0, -1), (a1, 1)):
        v = (-s * math.sin(a), s * math.cos(a), 0)
        lay(part, [[at(r0, z0, a), at(r0, z1, a)], [at(r1, z0, a), at(r1, z1, a)]], [[v] * 2] * 2, mat)


def beam(part, p, q, w, z0, z1, mat, r=.05):
    """Rounded bar from p to q in the plane of the belt."""
    d = unit((q[0] - p[0], q[1] - p[1], 0))
    n = math.dist(p, q)
    soft(part, (0, -w / 2, z0), (n, w / 2, z1), r, mat, lambda x, y, z: (p[0] + d[0] * x - d[1] * y, p[1] + d[1] * x + d[0] * y, z))


def belt(part, wheels, mat, thick=.05):
    """Flat belt around wheels (x, y, radius, way): way 1 runs clockwise seen from the front, -1 is a wheel that presses on its back."""
    w = [(x, y, r + thick / 2, s) for x, y, r, s in wheels]
    ends = []
    for a, b in zip(w, w[1:] + w[:1]):                                          # the straight run between two wheels
        d, n = unit((b[0] - a[0], b[1] - a[1], 0)), math.dist(a[:2], b[:2])
        k = (a[2] * a[3] - b[2] * b[3]) / n                                     # the belt keeps a wheel of way 1 on its right
        h = math.sqrt(1 - k * k)
        m = (-d[1] * h + d[0] * k, d[0] * h + d[1] * k)
        ends.append([(q[0] + m[0] * q[2] * q[3], q[1] + m[1] * q[2] * q[3]) for q in (a, b)])
    line = []
    for i, q in enumerate(w):
        p0, p1 = ends[i - 1][1], ends[i][0]
        a0, a1 = (math.atan2(p[1] - q[1], p[0] - q[0]) for p in (p0, p1))
        turn = -((a0 - a1) % TAU) if q[3] > 0 else (a1 - a0) % TAU
        steps = max(2, int(abs(turn) / .12))
        line += [(q[0] + q[2] * math.cos(a0 + turn * j / steps), q[1] + q[2] * math.sin(a0 + turn * j / steps)) for j in range(steps + 1)]
    line.append(line[0])
    way = []
    for i in range(len(line)):
        a, b = line[i - 1 if i else -2], line[i + 1 if i + 1 < len(line) else 1]
        d = unit((b[0] - a[0], b[1] - a[1], 0))
        way.append((-d[1], d[0]))
    side = lambda s: [(p[0] + v[0] * s * thick / 2, p[1] + v[1] * s * thick / 2) for p, v in zip(line, way)]
    for s in (1, -1):
        lay(part, [[(*p, z) for z in BELT] for p in side(s)], [[(v[0] * s, v[1] * s, 0)] * 2 for v in way], mat)
    for z, s in zip(BELT, (-1, 1)):
        lay(part, [[(*p, z), (*q, z)] for p, q in zip(side(1), side(-1))], [[(0, 0, s)] * 2 for _ in line], mat)
    return sum(math.dist(a, b) for a, b in zip(line, line[1:]))


CRANK, PUMP, STEER, GEN = (0, 5.2, .78), (0, 6.8, .58), (2.55, 6.5, .60), (2.03, 9.0, .355)
WITHOUT = [(*CRANK, 1), (*IDLER, 1), (*CAN, -1), (*GEN, 1), (*STEER, 1), (*PUMP, -1)]
BARE = [(*CRANK, 1), (-2.28, 8.38, .72, 1), (-.46, 9.08, .45, -1), (*GEN, 1), (*STEER, 1), (*PUMP, -1)]                  # truck without A/C: bigger idler
WITH = [(*CRANK, 1), (C[0], C[1], .60, 1), (*IDLER, -1), (*GEN, 1), (*STEER, 1), (*PUMP, -1)]


def compressor(p, m, k, bare):
    f = F
    lathe(p, C, 'z', [(0, .40 + f), (.30, .40 + f), (.34, .44 + f), (.70, .44 + f), (.82, .48 + f), (.84, .54 + f)], bare, 64)       # rear head
    lathe(p, C, 'z', [(.84, .53 + f), (.905, .56 + f), (.905, 1.42 + f), (.86, 1.45 + f)], k['black'], 72)                            # steel shell
    lathe(p, C, 'z', [(.86, 1.44 + f), (.83, 1.50 + f), (.45, 1.53 + f), (.36, 1.55 + f), (.36, 1.60 + f)], bare, 64)                 # front head
    lathe(p, C, 'z', [(.21, 1.55 + f), (.21, 2.02 + f), (.10, 2.02 + f), (.10, 2.10 + f), (0, 2.10 + f)], m['steel'], 32)           # snout and shaft
    at = around(C, 'z')[0]
    for i in range(6):                                                          # ribs and bolts of the rear head
        a = TAU * i / 6 + .2
        q = at(.68, 0, a)
        lathe(p, (q[0], q[1], .46 + f), (0, 0, -1), [(.10, 0), (.09, .06), (0, .06)], bare, 16)
        bolt(p, (q[0], q[1], .40 + f), (0, 0, -1), .04, m, .05)
        beam(p, at(.32, 0, a), at(.60, 0, a), .05, .41 + f, .47 + f, bare, .02)
    for i in range(4):                                                          # threaded lugs for the bracket
        q = at(.70, 0, TAU * i / 4 + math.pi / 4)
        lathe(p, (q[0], q[1], 1.49 + f), 'z', [(.12, 0), (.11, .05), (.05, .05), (.05, .01), (0, .01)], bare, 18)
    band(p, C, 'z', .908, .72 + f, .96 + f, 1.15, 1.75, m['yellow'])            # caution and oil labels
    band(p, C, 'z', .908, .72 + f, .96 + f, 1.80, 2.30, m['alum'])
    lathe(p, (-3.49, 8.63, .44 + f), (0, 0, -1), [(.09, 0), (.09, .08), (.06, .10), (.06, .18), (0, .18)], k['brass'], 6)          # relief valve
    soft(p, (-3.27, 8.99, .30 + f), (-2.59, 9.35, .45 + f), .06, bare, None, 3)                                                    # pad with both ports


def coil(p, m, k):
    lathe(p, C, 'z', [(.23, 1.62 + F), (.52, 1.60 + F), (.53, 1.63 + F), (.53, 1.84 + F), (.24, 1.84 + F)], k['black'], 56)
    lathe(p, C, 'z', [(.32, 1.845 + F), (.46, 1.845 + F)], m['copper'], 48)    # winding behind its resin face
    soft(p, (-3.21, 9.43, 1.56 + F), (-2.89, 9.71, 1.63 + F), .03, k['plastic'])                                                  # its socket, on top


def pulley(p, m, k):
    f = F
    grooves = [q for i in range(6) for q in ((.62, 1.745 + .034 * i + f), (.575, 1.762 + .034 * i + f))]
    lathe(p, C, 'z', [(.55, 1.66 + f), (.645, 1.67 + f), (.645, 1.735 + f)] + grooves + [(.645, 1.96 + f), (.645, 2.00 + f), (.60, 2.02 + f)], k['black'], 72)
    lathe(p, C, 'z', [(.60, 2.02 + f), (.24, 2.02 + f), (.24, 1.90 + f)], m['steel'], 64)                                          # friction face
    for r in (.36, .48):                                                        # slots that steer the magnet's pull
        for i in range(6):
            a = TAU * i / 6 + (0 if r < .4 else .5)
            ring(p, C, a, a + .72, r - .012, r + .012, 2.019 + f, 2.024 + f, k['hole'], 6)
    lathe(p, C, 'z', [(.24, 1.90 + f), (.24, 1.99 + f), (.215, 1.99 + f), (.215, 1.90 + f)], m['chrome'], 40)                      # bearing


def plate(p, m, k):
    f = F
    lathe(p, C, 'z', [(.27, 2.028 + f), (.57, 2.028 + f), (.58, 2.04 + f), (.58, 2.075 + f), (.57, 2.085 + f), (.27, 2.085 + f)], m['steel'], 64)
    lathe(p, C, 'z', [(.18, 2.07 + f), (.18, 2.16 + f), (.09, 2.16 + f), (.09, 2.10 + f), (0, 2.10 + f)], m['steel'], 32)            # hub
    at = around(C, 'z')[0]
    for i in range(3):                                                          # springs that pull the plate back when the coil is off
        a = TAU * i / 3 + .4
        beam(p, at(.12, 0, a), at(.52, 0, a + .35), .15, 2.10 + f, 2.135 + f, k['black'], .015)
        for r, b in ((.17, a + .04), (.47, a + .33)):
            q = at(r, 0, b)
            lathe(p, (q[0], q[1], 2.13 + f), 'z', [(.045, 0), (.04, .025), (0, .03)], m['chrome'], 14)
    bolt(p, (C[0], C[1], 2.10 + f), 'z', .06, m, .06)


def bracket(p, m, k, bare):
    """One casting that carries compressor, idler and tensioner."""
    ring(p, C, math.radians(188), math.radians(352), .925, 1.00, 1.80, 2.42, bare, 30)
    at = around(C, 'z')[0]
    for i in (0, 1, 2, 3):                                                      # ears over the front of the drum, a bolt through each
        a = TAU * i / 4 + math.pi / 4
        q = at(.70, 0, a)
        if i > 1:
            beam(p, q, at(.98, 0, a), .24, 2.435, 2.475, bare, .015)
        else:                                                                   # the two on top hang on a strap around the drum
            ring(p, C, a - .35, a + .35, .925, 1.02, 2.10, 2.44, bare, 8)
            beam(p, q, at(1.0, 0, a), .24, 2.435, 2.475, bare, .015)
        lathe(p, (q[0], q[1], 2.47), 'z', [(.075, 0), (.075, .012), (0, .012)], m['steel'], 6)
    ring(p, C, math.radians(135), math.radians(188), .925, 1.02, 2.10, 2.44, bare, 10)
    ring(p, C, math.radians(-8), math.radians(45), .925, 1.02, 2.10, 2.44, bare, 10)
    beam(p, (-2.95, 8.02), (-2.50, 7.88), .40, 1.86, 2.32, bare, .08)           # down to the foot on the cylinder head
    beam(p, (-2.20, 8.55), (-1.95, 8.15), .34, 1.92, 2.30, bare, .08)
    for x, y in ((-2.68, 7.99), (-2.08, 8.34)):
        bolt(p, (x, y, 2.31), 'z', .07, m)


def braces(p, m, k):
    for pts in ([(-2.95, 7.97, 1.78), (-3.00, 7.86, 1.30), (-2.98, 7.74, .70), (-2.88, 7.58, .15)],                             # to a stud of the exhaust manifold
                [(-1.30, 8.75, 1.68), (-1.23, 8.64, 1.50), (-1.10, 8.38, 1.36), (-1.02, 8.18, 1.30)]):                               # to the intake manifold
        hose(p, pts, .055, k['black'], 10, 30)
        for q in (pts[0], pts[-1]):
            lathe(p, (q[0], q[1], q[2] - .03), 'z', [(0, 0), (.12, 0), (.12, .06), (0, .06)], k['black'], 18)
            bolt(p, (q[0], q[1], q[2] + .03), 'z', .06, m, .07)


def lines(p, m, k, bare):
    """Accumulator with both hoses, led to where the compressor sits on its bracket."""
    lathe(p, (-4.20, 0, .68), 'y', [(0, 7.88), (.38, 7.88), (.47, 7.96), (.48, 8.6), (.465, 8.62), (.48, 8.64), (.48, 9.62), (.44, 9.78), (.30, 9.86), (.12, 9.88), (0, 9.88)], bare, 44)
    lathe(p, (-4.20, 9.55, .30), (-.02, .25, -1), [(.13, 0), (.13, .30), (.17, .30), (.17, .44), (.12, .46), (.12, .7), (0, .7)], bare, 18)
    lathe(p, (-3.84, 9.58, .40), (.8, .35, -.6), [(.10, 0), (.10, .22), (.14, .24), (.14, .42), (0, .42)], m['steel'], 16)          # pressure switch
    lathe(p, (-4.62, 9.50, .62), (-1, .1, -.2), [(.07, 0), (.07, .12), (.10, .13), (.10, .30), (0, .30)], m['blue'], 14)            # service port with its cap
    lathe(p, (-4.18, 9.42, 1.12), 'z', [(.15, 0), (.15, .22), (.12, .24), (.12, .5)], k['brass'], 6)
    wide = [(-4.16, 9.42, 1.45), (-4.20, 9.52, 2.1), (-4.05, 9.45, 2.95), (-3.55, 9.33, 3.55), (-2.80, 9.33, 3.72), (-2.05, 9.40, 3.35), (-1.80, 9.58, 2.60), (-1.95, 9.77, 1.75), (-2.30, 9.85, 1.12), (-2.68, 9.66, .84), (-2.79, 9.23, .92)]
    hose(p, wide, .160, k['rubber'], 20, 110)                                   # low side, back to the compressor
    hose(p, wide[:2], .185, bare, 18, 8)
    hose(p, [(-2.05, 9.80, 1.52), (-2.30, 9.85, 1.12), (-2.68, 9.66, .84), (-2.79, 9.23, .92)], lambda t: .185 if t < .30 else .165, bare, 18, 40)
    thin = [(-3.09, 9.19, .95), (-3.30, 9.05, .82), (-3.46, 8.70, .86), (-3.50, 8.20, 1.15), (-3.48, 7.90, 1.75), (-3.46, 7.90, 2.9), (-3.55, 8.10, 4.1), (-3.62, 7.7, 5.55)]
    way = hose(p, thin, .10, bare, 14, 90)                                      # high side, to the condenser: pipe with rubber around its middle
    hose(p, way[36:78:3], .137, k['rubber'], 14, 60)
    for i in (36, 75):
        hose(p, way[i - 3:i + 5:2], .155, bare, 14, 12)
    soft(p, (-3.25, 9.02, .90), (-2.61, 9.33, 1.19), .07, bare, None, 3)        # block that holds both pipes, one bolt
    bolt(p, (-2.94, 9.18, .90), (0, 0, -1), .06, m, .08)


def plug(p, m, k):
    """Plug of the clutch, pushed on, with its two wires back to the pressure switch."""
    soft(p, (-3.20, 9.68, 2.53), (-2.90, 9.83, 2.62), .03, k['plastic'])
    for x, c, dy in ((0, k['green'], 0), (.055, k['black'], .012)):             # over the shoulder of the drum, below the hood
        hose(p, [(-3.13 + 2 * x, 9.80, 2.54), (-3.27 + x, 9.87 + dy, 2.34), (-3.31 + x, 9.87 + dy, 1.95), (-3.32 + x, 9.87 + dy, 1.40), (-3.40 + x, 9.85, .85), (-3.55 + x, 9.80, .20)], .020, c, 8, 60)


def build(out_path):
    import sonoma_model as sm
    sc = sm.GlbScene()
    sc.outward = True
    fill(sc, sm._make_materials(sc, sm.SPECS['ext']['paint']))
    used = sorted({k for p in sc.parts for k in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(k): v for k, v in p.prims.items()}
    sc.export_glb(out_path)


def fill(sc, m):
    k = paints(sc)
    bare = sc.mat('ac_bare', (.60, .61, .61, 1.0), .55, .42)
    for name, make in (('ac_compressor_ok', lambda p: compressor(p, m, k, bare)), ('ac_clutch_coil', lambda p: coil(p, m, k)),
                       ('ac_clutch_pulley', lambda p: pulley(p, m, k)), ('ac_clutch_plate', lambda p: plate(p, m, k)),
                       ('ac_bracket', lambda p: bracket(p, m, k, bare)), ('ac_braces', lambda p: braces(p, m, k)),
                       ('ac_accumulator_ok', lambda p: lines(p, m, k, bare)), ('ac_clutch_plug_ok', lambda p: plug(p, m, k)),
                       ('serpentine_belt_ac', lambda p: print('belt with A/C: %.0f cm' % (10 * belt(p, WITH, k['rubber']))))):
        make(sc.part(name))
