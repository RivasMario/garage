"""What is under the truck: floor, frame, suspension, steering, brakes, axle, transmission, exhaust, tank and spare wheel.

    python3 car-src/chevrolet-silverado-1500-2013/under.py                      # no Blender needed
    python3 car-src/chevrolet-silverado-1500-2013/under.py IN.glb OUT.glb       # opens the body and the bed of build.py's base.glb from below

Known: wheelbase, track, tires, front rotor 12.99 in, rear drum 11.61 in inside, coil-over front, rack steering, leaf springs at the back.
The rest is an estimate, placed around the parts that build.py took from the scan. Shapes shared with the 1995 Sonoma come from its chassis.py.
App units: 1 = 10 cm, x to the truck's left, y up, z forward, 0 at the middle of the front axle on the ground.
"""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'gmc-sonoma-1995-ext'))
import chassis as c  # noqa: E402
from engine import TAU, bolt, hose, lathe, plus, soft, unit  # noqa: E402
from kinger import curve, sheet, span  # noqa: E402
from sonoma_model import GlbScene  # noqa: E402

KEY = 'chevrolet-silverado-1500-2013'
L, HUB, MID = -36.45, 3.93, -.9                                                 # rear axle, middle of the wheels, middle of the engine
S = 1.21                                                                        # this truck's parts against the Sonoma's
RAIL = [(7, 3.7, 3.6, 1.1), (4.5, 3.7, 3.6, 1.1), (2.5, 3.7, 4.3, 1.4), (0, 3.7, 4.5, 1.5), (-2.5, 3.7, 4.1, 1.4), (-5, 4.2, 3.7, 1.4), (-9, 4.2, 3.7, 1.4), (-26, 4.4, 3.7, 1.4),
        (-30, 4.4, 4.6, 1.35), (-33, 4.4, 6.2, 1.3), (L, 4.4, 6.5, 1.25), (-40, 4.4, 6.2, 1.2), (-47, 4.4, 6.0, 1.1)]
X, Y, H = (curve(*[(p[0], p[i]) for p in RAIL]) for i in (1, 2, 3))


def moved(sc, make, s=S, out=0.0, at=(0, 0, 0), names=None):
    """Runs one of the Sonoma's builders, then scales what it made by s, pushes it `out` to its own side, and shifts it."""
    old = len(sc.parts)
    make()
    for part in sc.parts[old:]:
        part.name = (names or {}).get(part.name, part.name)
        for pos, _, _ in part.prims.values():
            for i in range(0, len(pos), 3):
                x = pos[i]
                pos[i] = x * s + (out if x > 0 else -out) + at[0]
                pos[i + 1] = pos[i + 1] * s + at[1]
                pos[i + 2] = pos[i + 2] * s + at[2]


def floor(sc, k):
    a, paint = sc.part('underbody'), sc.mat('undercoat', (.075, .075, .078, 1), 0, .85)
    down = lambda p: (0, -1, 0)
    high = curve((-27.4, 7.0), (-14, 7.2), (-9, 8.2), (-4.9, 8.5))

    def cab(x, z):
        u = max(0.0, 1 - max(0.0, abs(x - MID) - .9) / 1.3)
        rib = .1 * max(0.0, 1 - abs(abs(abs(x) - 4.6) - .9) / .22) * min(1, max(0, (-6 - z) / .6)) * min(1, max(0, (z + 26.6) / .6))
        return x, 6.05 + (high(z) - 6.05) * u * u * (3 - 2 * u) + rib, z
    sheet(a, span(-8.2, 8.2, .1), -27.3, -4.9, 60, cab, paint, out=down)
    sheet(a, span(-8.2, 8.2, .3), -46.4, -27.9, 40, lambda x, z: (x, 7.95 + .06 * math.cos(x * 5.2), z), paint, out=down)
    for z in (-7.5, -12, -16.5, -21, -25.5):                                    # cross sills of the cab, cut at the tunnel
        for lo, hi in ((-8, -3.3), (1.5, 8)):
            c.beam(a, [(lo, 5.93, z), (hi, 5.93, z)], (.9, .3), paint, .06, 2)
    for z in (-28.6, -31.2, -33.8, -39.2, -42, -45.6):
        c.beam(a, [(-8, 7.6, z), (8, 7.6, z)], (.7, .55), paint, .06, 2)
    for s in (1, -1):
        c.beam(a, [(s * 8.5, 5.4, -27.2), (s * 8.5, 5.4, -4.7)], (2.1, 1.0), paint, .1, 3)


def frame(sc, m, k):
    a, f = sc.part('frame_rails'), k['frame']
    zs = span(-47, 7, .5)
    for s in (1, -1):
        c.beam(a, [(s * X(z), Y(z), z) for z in zs], [(.8, H(z)) for z in zs], f, .1)
        for z, dy, r in ((-6.6, 0, .2), (-10.5, .2, .12), (-10.5, -.25, .1), (-14, 0, .22), (-18.5, .15, .12), (-22, 0, .22), (-26, .2, .12), (-31.5, 0, .14), (-39, 0, .18), (-42.5, 0, .14), (-45.5, .1, .12), (1.2, .1, .14)):
            for side in (1, -1):
                c.disc(a, (s * (X(z) + side * .4), Y(z) + dy, z), (s * side, 0, 0), r, k['hole'])
        soft(a, (s * 3.75, 2.94, -6.6), (s * 4.65, 3.03, -5.4), .03, f)          # pad for the jack
        for z in (-6.4, -15.5, -25):                                            # cab mounts
            c.beam(a, [(s * (X(z) + .3), Y(z) + .1, z), (s * 5.9, 4.5, z)], [(1.0, .7), (.9, .2)], f, .05)
            lathe(a, (s * 5.9, 4.6, z), 'y', [(.36, 0), (.4, .15), (.32, .35), (.4, .55), (.36, .8), (0, .8)], k['rubber'], 24)
            bolt(a, (s * 5.9, 4.4, z), (0, -1, 0), .12, m)
        for z in (-28.6, -33.8, -45.6):                                         # bed bolts
            soft(a, (s * 4.1, Y(z) + H(z) / 2 - .05, z - .3), (s * 5.1, 7.34, z + .3), .05, f)
    b = sc.part('frame_crossmembers')
    for z, y, size in ((-17.5, 4.0, (1.0, .5)), (-29.3, 4.9, (.9, .7)), (-34.2, 6.75, (1.0, .5)), (-39, 6.75, (.7, .4)), (-46.6, 6.0, (.8, .9))):
        c.beam(b, [(-4.1, y, z), (4.1, y, z)] if z != -17.5 else [(-4, 4, z), (-2, 3.3, z), (-.9, 3.15, z), (.4, 3.3, z), (1, 3.3, z), (4, 3.12, z)], size, f, .08)
    c.beam(b, [(-4, 3.5, -11.6), (-2.6, 3.4, -11.6), (-.9, 3.6, -11.6), (1, 3.4, -11.6), (4, 3.5, -11.6)], (1.1, .4), f, .08)   # under the transmission
    soft(b, (MID - .7, 3.8, -12.0), (MID + .7, 4.5, -11.2), .12, k['rubber'])
    for x in (-3.3, 3.3):
        for z in (-11.9, -11.3):
            bolt(b, (x, 3.24, z), (0, -1, 0), .11, m)
    for z, y in ((1.9, 2.9), (-1.75, 3.1)):                                     # the two that carry the lower arms
        c.beam(b, [(-3.9, 3.6, z), (-2.8, y + .1, z), (0, y, z), (2.8, y + .1, z), (3.9, 3.6, z)], [(1.0, .8), (.8, .45), (.8, .45), (.8, .45), (1.0, .8)], f, .1)
        for x in (-2, 0, 2):
            c.disc(b, (x, y - .23, z), (0, -1, 0), .16, k['hole'], .012)
    for s in (1, -1):                                                           # towers over the front springs, and seats of the upper arms
        lathe(b, (s * 5.1, 6.95, 0), 'y', [(.6, 0), (.82, .02), (.82, .25), (.6, .4), (0, .4)], f, 32)
        for z in (-1.25, 1.25):
            c.beam(b, [(s * 3.9, 4.6, z), (s * 4.3, 5.9, z * .95), (s * 4.75, 6.95, z * .55)], [(.6, .9), (.5, .9), (.4, .8)], f, .08, up=(0, 0, 1))


def front(sc, m, k):
    arm = dict(out=-.35, at=(0, -.15, 0))
    moved(sc, lambda: c.lower_arm(sc, m, k), **arm)
    moved(sc, lambda: c.upper_arm(sc, m, k), out=-.35, at=(0, -.8, 0))
    moved(sc, lambda: c.knuckle(sc, m, k), out=-.35, at=(0, -.23, 0))
    moved(sc, lambda: c.caliper(sc, m, k), out=-.35, at=(0, -.23, 0))
    moved(sc, lambda: c.sway(sc, m, k), **arm)
    a = sc.part('front_rotor')                                                  # 12.99 in across
    for x in (7.02, 7.22):
        lathe(a, (x, HUB, 0), 'x', [(.95, 0), (1.62, 0), (1.65, .02), (1.65, .07), (1.62, .09), (.95, .09), (.95, 0)], k['disc'], 64)
    lathe(a, (7.1, HUB, 0), 'x', [(1.45, 0), (1.45, .13)], k['hole'], 64)
    for i in range(40):
        t = TAU * i / 40
        c.beam(a, [(7.16, HUB + r * math.cos(t), r * math.sin(t)) for r in (1.44, 1.63)], (.03, .12), k['disc'], .004, up=(1, 0, 0))
    lathe(a, (7.31, HUB, 0), 'x', [(.95, 0), (.95, .3), (0, .3)], k['cast'], 40)
    sc.mirror(a)
    lo, hi = (5.72, 3.35, 0), (5.1, 7.0, 0)
    d, n = unit(plus(hi, lo, -1)), math.dist(lo, hi)
    s = sc.part('front_shock')
    lathe(s, lo, d, [(0, 0), (.2, 0), (.28, .15), (.28, 1.9), (.12, 1.95), (.1, n), (0, n)], k['shock'], 24)
    lathe(s, lo, d, [(.28, .95), (.68, 1.0), (.72, 1.1), (.28, 1.12)], k['frame'], 32)
    lathe(s, lo, 'z', [(0, -.45), (.12, -.45), (.12, .45), (0, .45)], m['steel'], 14)
    for z in (-.4, .4):
        bolt(s, plus(lo, (0, 0, z)), (0, 0, 1 if z > 0 else -1), .11, m)
    sc.mirror(s)
    g = sc.part('coil_spring')
    side, turns, count = (d[1], -d[0], 0), 5.6, 150
    ring = lambda q: plus(plus(plus(lo, d, 1.15 + (n - 1.3) * min(1, max(0, (q - .06) / .88))), side, .6 * math.cos(TAU * turns * q)), (0, 0, 1), .6 * math.sin(TAU * turns * q))
    hose(g, [ring(i / count) for i in range(count + 1)], .085, k['spring'], 9, count)
    sc.mirror(g)


def steering(sc, m, k):
    a, z = sc.part('steering_rack'), 1.75
    lathe(a, (0, 3.62, z), 'x', [(0, -2.6), (.24, -2.6), (.24, 2.6), (0, 2.6)], m['alloy'], 28)
    for s in (1, -1):
        lathe(a, (s * 2.0, 3.62, z), 'x', [(.24, -.25), (.33, -.22), (.33, .22), (.24, .25)], k['rubber'], 24)
        c.beam(a, [(s * 2.0, 3.28, z - .3), (s * 2.0, 3.28, z + .3)], (.4, .3), k['frame'], .05)
        lathe(a, (s * 2.6, 3.62, z), (s, 0, 0), [p for i in range(8) for p in ((.36 - .018 * i, .17 * i), (.27 - .014 * i, .17 * i + .085))] + [(.12, 1.4)], k['rubber'], 28)
    lathe(a, (1.55, 3.55, z - .1), unit((.25, 1, -.45)), [(0, -.3), (.27, -.3), (.3, 0), (.3, .7), (.2, .8), (.13, .9), (.13, 1.25), (0, 1.25)], m['alloy'], 24)
    hose(a, [(1.85, 4.75, 1.1), (2.4, 5.5, .2), (2.9, 6.6, -2), (3.1, 7.6, -4.6)], .11, m['steel'], 12, 24)
    for d in (0, .28):
        hose(a, [(1.35 + d, 3.95, z - .2), (1.7 + d, 4.7, 1.6), (1.9 + d * .4, 5.6, 1.5), (1.6 + d * .4, 6.5, 1.2)], .06, k['line'], 8, 30)
    t = sc.part('tie_rod')
    hose(t, [(3.9, 3.62, z), (5.2, 3.56, 1.6), (6.45, 3.48, 1.45)], .1, k['cast'], 14, 16)
    lathe(t, (5.75, 3.53, 1.53), (1, -.05, -.12), [(.1, -.1), (.16, -.1), (.16, .1), (.1, .1)], m['steel'], 6)
    c.joint(t, (6.5, 3.35, 1.45), m, k, 1, .19)
    sc.mirror(t)


def rear(sc, m, k):
    old = len(sc.parts)
    moved(sc, lambda: c.axle(sc, m, k, L / S, seat=False), at=(0, -.23, 0))
    for p in sc.parts[old:]:                                                    # the drums stop where the wheels begin
        if 'drum' in p.name:
            for pos, _, _ in p.prims.values():
                for i in range(0, len(pos), 3):
                    pos[i] = math.copysign(min(abs(pos[i]) - .25, 7.6), pos[i])
    c.driveshaft(sc, m, k, L, (MID, 4.98, -12.95), (0, HUB + .12, L + 2.75))
    a, x = sc.part('leaf_spring'), 5.55                                         # on top of the axle tube
    y = curve((-7.2, 5.35), (-5, 4.85), (-2.5, 4.55), (0, 4.45), (2.5, 4.5), (5, 4.68), (6.6, 4.9))
    for i, (b, f, t) in enumerate(((7.05, 6.45, .08), (6.0, 5.4, .08), (4.6, 4.2, .08), (2.9, 2.8, .17))):
        c.beam(a, [(x, y(z) - .09 * i - (.04 if i == 3 else 0), L + z) for z in span(-b, f, .5)], (.635, t), k['spring'], .02)
    for z, yy in ((6.6, 4.98), (-7.2, 5.43)):
        c.bush(a, (x, yy, L + z), 'x', .24, .34, m, k)
    soft(a, (5.2, 4.0, L + 6.0), (5.95, 5.35, L + 7.2), .1, k['frame'])          # front hanger, on the rail
    c.beam(a, [(4.6, 4.7, L + 6.6), (5.3, 4.9, L + 6.6)], (.9, .8), k['frame'], .06)
    for s in (1, -1):
        c.beam(a, [(x + s * .4, 5.38, L - 7.2), (x + s * .4, 6.05, L - 7.5)], (.07, .42), k['frame'], .02, up=(0, .3, -1))
    c.beam(a, [(4.6, 6.1, L - 7.5), (6.0, 6.1, L - 7.5)], (.5, .4), k['frame'], .06)
    for z in (-2.6, 2.6):
        soft(a, (x - .37, y(z) - .32, L + z - .1), (x + .37, y(z) + .07, L + z + .1), .02, k['frame'])
    soft(a, (x - .42, 4.5, L - .7), (x + .42, 4.62, L + .7), .04, k['frame'])
    soft(a, (x - .42, 3.32, L - .6), (x + .42, 3.46, L + .6), .04, k['frame'])
    for z in (-.45, .45):
        for xx in (x - .37, x + .37):
            lathe(a, (xx, 3.15, L + z), 'y', [(0, 0), (.065, 0), (.065, 1.55), (0, 1.55)], m['steel'], 10)
            bolt(a, (xx, 3.32, L + z), (0, -1, 0), .1, m, .12)
    sc.mirror(a)
    s = sc.part('rear_shock')
    lo, hi = (4.85, 3.4, L - .7), (3.75, 6.55, L - 1.9)
    d, n = unit(plus(hi, lo, -1)), math.dist(lo, hi)
    lathe(s, lo, d, [(0, .1), (.22, .12), (.26, .2), (.26, n * .56), (.09, n * .58), (.09, n - .1), (0, n)], k['shock'], 24)
    for p in (lo, hi):
        lathe(s, p, 'x', [(0, -.2), (.18, -.2), (.18, .2), (0, .2)], k['rubber'], 18)
        bolt(s, plus(p, (.2, 0, 0)), 'x', .1, m)
    c.beam(s, [(4.85, 3.4, L - .7), (4.85, 3.75, L - .25)], (.5, .12), k['frame'], .03, .2)
    sc.mirror(s)
    w = sc.part('spare_wheel')                                                  # lies flat under the bed
    q = (0, 5.35, -43.0)
    lathe(w, q, 'y', [(2.15, .15), (2.4, 0), (3.2, 0), (3.6, .15), (3.72, .45), (3.72, 1.35), (3.6, 1.65), (3.2, 1.8), (2.4, 1.8), (2.15, 1.65), (2.15, .15)], m['tire'], 72)
    for h in (.3, .55, .9, 1.25, 1.5):
        lathe(w, plus(q, (0, h, 0)), 'y', [(3.66, -.04), (3.735, -.03), (3.735, .03), (3.66, .04)], k['hole'], 72)
    lathe(w, q, 'y', [(2.15, .15), (2.05, .3), (1.95, 1.0), (1.6, 1.15), (.8, 1.0), (.4, 1.05), (.38, 1.0), (.75, .92), (1.6, 1.05), (1.85, .95), (2.0, .2), (2.15, .15)], k['shock'], 56)
    for i in range(8):
        t = TAU * i / 8
        lathe(w, plus(q, (1.25 * math.cos(t), 1.03, 1.25 * math.sin(t))), (0, -1, 0), [(.22, 0), (.22, .012), (0, .012)], k['hole'], 16)
    lathe(w, plus(q, (0, .85, 0)), 'y', [(0, 0), (.6, 0), (.6, .1), (.08, .14), (.08, 1.6), (0, 1.6)], m['steel'], 24)


def driveline(sc, m, k):
    names = {'trans_4l60e': 'transmission', 'trans_pan': 'transmission_pan', 'trans_pan_bolts': 'transmission_pan_bolts'}
    moved(sc, lambda: c.gearbox(sc, m, k, lines=False), 1.1, at=(MID, .17, -.13), names=names)
    a = sc.part('fuel_tank')
    soft(a, (.7, 3.25, -28.0), (3.75, 5.7, -18.3), .35, k['tank'], n=4)
    for z in (-26.6, -24.6, -21.7, -19.7):
        c.beam(a, [(1.1, 3.24, z), (3.4, 3.24, z)], (.35, .08), k['tank'], .03, 2)
    for z in (-25.6, -20.7):                                                    # straps
        c.beam(a, [(.62, 5.6, z), (.62, 3.5, z), (.95, 3.17, z), (3.5, 3.17, z), (3.86, 3.5, z), (3.9, 4.2, z)], (.4, .05), k['frame'], .02, .25, up=(0, 0, 1))
    hose(a, [(3.6, 5.2, -26.5), (4.6, 5.55, -27.6), (6.4, 6.6, -28.6), (8.2, 9.0, -29.4)], .27, k['rubber'], 16, 40)
    e, p = sc.part('exhaust_system'), k['pipe']
    hose(e, [(1.75, 6.6, -3.2), (1.9, 5.2, -4.7), (1.9, 3.95, -6.2), (1.85, 3.6, -7.2)], .27, p, 20, 40)
    hose(e, [(-3.05, 6.6, -3.2), (-3.25, 5.2, -4.7), (-3.1, 3.95, -6.2), (-3.05, 3.6, -7.2)], .27, p, 20, 40)
    for x in (1.85, -3.05):                                                     # a converter for each side
        lathe(e, (x, 3.6, -7.1), (0, 0, -1), [(.27, 0), (.33, .08), (.56, .5), (.58, .6), (.58, 1.9), (.56, 2.0), (.33, 2.45), (.27, 2.55)], k['muffler'], 32)
        lathe(e, (x, 3.8, -6.75), (.2, 1, 0), [(0, 0), (.12, 0), (.12, .2), (.09, .21), (.09, .55), (0, .55)], m['steel'], 12)
    hose(e, [(1.85, 3.6, -9.6), (1.6, 3.35, -10.3), (.4, 2.98, -11.2), (-1.4, 2.98, -12.6), (-2.5, 3.2, -14.2)], .25, p, 20, 50)
    hose(e, [(-3.05, 3.6, -9.6), (-3.05, 3.05, -10.8), (-3.0, 2.98, -12.3), (-2.85, 3.2, -14.4), (-2.7, 3.4, -17), (-2.6, 3.75, -19.8)], .3, p, 20, 60)
    soft(e, (-3.75, 3.15, -26.3), (-1.5, 4.55, -19.6), .62, k['muffler'], n=5)
    for z in (-25.8, -20.1):
        c.beam(e, [(-2.625, 3.85, z + s * .05) for s in (-1, 1)], (2.3, 1.45), p, .62, 1)
    hose(e, [(-2.7, 3.9, -26.1), (-2.75, 4.1, -29), (-2.7, 5.0, -33), (-2.7, 5.5, L + .6), (-2.75, 5.35, -38.2), (-3.4, 4.65, -40.0), (-5.6, 4.4, -41.6), (-8.7, 4.1, -42.6)], .27, p, 20, 90)
    for x, y, z in ((-2.7, 3.55, -18.2), (-2.75, 4.35, -30.2), (-4.6, 4.5, -41.0)):
        lathe(e, (x, y, z), 'z', [(.3, -.06), (.36, -.06), (.36, .06), (.3, .06)], m['steel'], 20)
        soft(e, (x - .15, y + .3, z - .06), (x + .15, y + 1.1, z + .06), .03, k['rubber'])
    b = sc.part('brake_lines')
    for i in (0, 1):
        hose(b, [(3.2 + .14 * i, 4.9, -4.5), (3.72 + .02 * i, 4.2 + .16 * i, -6), (3.88, 4.0 + .16 * i, -16), (3.93, 4.0 + .16 * i, -26), (3.93, 5.1 + .16 * i, -30.5), (3.93, 6.3 + .16 * i, -33.4)], .035, k['line'], 8, 70)


def open_below(src, out):
    """The body and the bed are solid blocks. Takes off their flat underside, the skin behind the lamps, and the parts that face.py builds."""
    raw = open(src, 'rb').read()
    n = struct.unpack('<I', raw[12:16])[0]
    doc, blob = json.loads(raw[20:20 + n]), bytearray(raw[28 + n:])
    start = lambda a: a.get('byteOffset', 0) + doc['bufferViews'][a['bufferView']].get('byteOffset', 0)
    for node in doc['nodes']:
        if node['name'] not in ('body', 'bed'):
            continue
        gone = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            pos, idx = doc['accessors'][p['attributes']['POSITION']], doc['accessors'][p['indices']]
            form = {5123: 'H', 5125: 'I'}[idx['componentType']]
            P = struct.unpack_from(f"<{pos['count'] * 3}f", blob, start(pos))
            I = struct.unpack_from(f"<{idx['count']}{form}", blob, start(idx))
            keep = []
            for i in range(0, len(I), 3):
                a, b, d = (P[3 * j:3 * j + 3] for j in I[i:i + 3])
                u, v = plus(b, a, -1), plus(d, a, -1)
                w = c.cross(u, v)
                behind = node['name'] == 'body' and min(a[2], b[2], d[2]) > 4.9 and min(a[1], b[1], d[1]) < 10.36 and max(a[1], b[1], d[1]) > 7.05
                if behind or max(a[1], b[1], d[1]) < 5.2 and abs(w[1]) > .9 * math.hypot(*w):
                    gone += 1
                else:
                    keep += I[i:i + 3]
            struct.pack_into(f'<{len(keep)}{form}', blob, start(idx), *keep)
            idx['count'] = len(keep)
        print(node['name'], gone, 'triangles taken out')
    old = ('grille', 'nose', 'headlight', 'headlight_r', 'front_bumper', 'rear_bumper', 'taillight', 'taillight_r')
    keep = [i for i, x in enumerate(doc['nodes']) if x['name'] not in old]
    doc['nodes'] = [doc['nodes'][i] for i in keep]
    doc['scenes'][0]['nodes'] = list(range(len(keep)))
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(blob)) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def main():
    sc = GlbScene()
    mat = sc.mat
    m = dict(steel=mat('steel', (.5, .5, .52, 1), .9, .3), copper=mat('copper', (.55, .3, .16, 1), .8, .4), chrome=mat('chrome', (.8, .8, .82, 1), 1, .15), tire=mat('tire', (.018, .018, .02, 1), 0, .85),
             alloy=mat('cast_alloy', (.42, .43, .45, 1), .5, .5))
    k = c.paints(sc)
    floor(sc, k)
    frame(sc, m, k)
    for make in (front, steering, rear, driveline):
        make(sc, m, k)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'under.glb')
        sc.export_glb(path)
        subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path], check=True)
        subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, 'under', path], check=True)


if __name__ == '__main__':
    open_below(*sys.argv[1:]) if len(sys.argv) == 3 else main()
