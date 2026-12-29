"""Floor and running gear, around the parts of the original model: front subframe, struts, arms, steering, angle gear, rear links, exhaust, tank, pipes.

    python3 car-src/volvo-xc70-2004/running.py                      # builds model/chassis.glb.txt, no Blender needed
    python3 car-src/volvo-xc70-2004/running.py IN.glb OUT.glb       # takes the plain sheet `underbody` out of body.glb, this floor replaces it

Known: strut suspension in front, multi-link behind with an aluminium subframe, 70 l tank. Everything else is an estimate, not measured on a car.
App units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground.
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

KEY = 'volvo-xc70-2004'
REAR, HUB = -27.6, 3.3
step = lambda v: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, v)))
BASE = curve((-36, 5.75), (-31, 5.75), (-23.8, 5.7), (-23.0, 5.1), (-17.6, 5.0), (-16.6, 3.75), (-7.6, 3.7))   # floor, seat pan over the tank, boot


def floor(sc, k):
    a, paint = sc.part('underbody'), sc.mat('undercoat', (.075, .075, .078, 1), 0, .85)

    def skin(x, z):
        y = BASE(z)
        tunnel = step((2.0 - abs(x)) / 1.0) * max(0.0, 5.15 - y)
        rib = .09 * step((abs(x) - 2.3) / .2) * step((.32 - abs((x * 1.25) % 1.6 - .8)) / .14) * step((z + 16.2) / .4) * step((-8.2 - z) / .4)
        well = .75 * step((2.9 - math.hypot(x, z + 33.0)) / .3)                 # spare wheel well
        return x, y + tunnel + rib - well, z
    sheet(a, span(-6.0, 6.0, .1), -35.9, -7.6, 110, skin, paint, out=lambda p: (0, -1, 0))
    for s in (1, -1):
        sheet(a, span(6.0, 8.3, .3) if s > 0 else span(-8.3, -6.0, .3), -23.9, -7.6, 40, lambda x, z: (x, min(3.72, BASE(z)), z), paint, out=lambda p: (0, -1, 0))
        c.beam(a, [(s * 7.9, 3.45, -23.6), (s * 7.9, 3.45, -4.3)], (1.0, .8), paint, .1, 3)                 # inner sill
        c.beam(a, [(s * 4.6, 3.55, -16.6), (s * 4.6, 3.5, -8), (s * 4.55, 3.6, -5.5), (s * 4.5, 4.6, -3.2), (s * 4.7, 5.1, 0), (s * 4.8, 5.1, 5.6)], [(.9, .45)] * 3 + [(.85, .8)] * 3, paint, .08)
        c.beam(a, [(s * 5.4, 5.0, -21.5), (s * 5.4, 5.55, -23.8), (s * 5.2, 5.75, -28), (s * 5.1, 5.55, -35.8)], (.8, .5), paint, .08)
        for z in (-9.2, -21.8):                                                 # lifting points
            soft(a, (s * 7.6, 2.85, z - .5), (s * 8.2, 3.08, z + .5), .06, k['rubber'])
    for z in (-12.2, -16.2):
        for s in (1, -1):
            c.beam(a, [(s * 2.1, 3.62, z), (s * 7.6, 3.62, z)], (.8, .24), paint, .06, 2)
    shield = sc.part('exhaust_tunnel_shield')
    sheet(shield, span(-1.75, 1.75, .07), -16.4, -8.4, 40, lambda x, z: (x, 3.78 + 1.18 * step((1.72 - abs(x)) / .85) + .012 * math.sin(z * 7), z), k['foil'], out=lambda p: (0, -1, 0))


def front(sc, m, k):
    a, f = sc.part('front_subframe'), k['frame']
    for s in (1, -1):
        c.beam(a, [(s * 3.9, 2.55, 3.6), (s * 4.2, 2.6, 2.4), (s * 4.3, 2.75, .4), (s * 4.3, 2.8, -1.6), (s * 4.0, 2.9, -2.9), (s * 4.3, 3.25, -4.2)], [(.7, .55), (.7, .55), (.8, .6), (1.0, .65), (1.2, .6), (.7, .4)], f, .1)
        for z, y in ((3.6, 2.8), (-4.0, 3.3)):
            lathe(a, (s * 4.1, y - .5, z), 'y', [(0, 0), (.36, 0), (.36, .1), (.28, .14), (.28, .7), (.4, .75), (.4, .95), (0, .95)], k['rubber'], 28)
            bolt(a, (s * 4.1, y - .5, z), (0, -1, 0), .15, m, .13)
        for z in (.75, 2.2, -1.0):
            c.disc(a, (s * 4.3, 2.43, z), (0, -1, 0), .14, k['hole'], .01)
    c.beam(a, [(-3.9, 2.5, 3.5), (0, 2.4, 3.6), (3.9, 2.5, 3.5)], (.75, .5), f, .1)
    c.beam(a, [(-4.2, 2.85, -2.3), (-2, 2.6, -2.3), (0, 2.55, -2.3), (2, 2.6, -2.3), (4.2, 2.85, -2.3)], (1.5, .5), f, .1)
    for x in (-3, -1.5, 1.5, 3):
        c.disc(a, (x, 2.3 if abs(x) < 2 else 2.42, -2.3), (0, -1, 0), .22, k['hole'], .02)
    b = sc.part('front_control_arm')                                            # an L: straight to the front bush, sweeping back to the rear one
    c.beam(b, [(4.75, 2.85, .25), (5.6, 2.7, .2), (6.6, 2.5, .08), (7.15, 2.45, 0)], [(.5, .4), (.62, .32), (.6, .28), (.5, .24)], k['alloy'], .1, .15)
    c.beam(b, [(6.5, 2.52, 0), (5.9, 2.62, -.75), (5.2, 2.75, -1.6), (4.75, 2.85, -2.3)], [(.7, .28), (.55, .32), (.5, .34), (.55, .4)], k['alloy'], .1, .15)
    c.bush(b, (4.75, 2.85, .25), 'z', .26, .28, m, k)
    lathe(b, (4.75, 2.62, -2.3), 'y', [(0, 0), (.36, 0), (.38, .06), (.38, .44), (.36, .5), (0, .5)], k['rubber'], 28)
    bolt(b, (4.75, 2.62, -2.3), (0, -1, 0), .13, m)
    c.joint(b, (7.2, 2.42, 0), m, k, 1, .22)
    sc.mirror(b)
    kn = sc.part('front_knuckle')
    c.beam(kn, [(7.2, 2.75, 0), (7.4, 3.0, 0), (7.45, 3.6, -.05), (7.2, 4.3, -.12)], [(.5, .5), (.6, .9), (.55, .9), (.45, .6)], k['cast'], .12, .12, up=(1, 0, 0))
    lathe(kn, (7.35, HUB, 0), 'x', [(.25, -.1), (.62, -.05), (.66, .1), (.6, .35), (.35, .4), (.3, .62), (0, .62)], k['cast'], 36)
    c.beam(kn, [(7.35, 3.4, -.4), (7.25, 3.5, -.95), (7.1, 3.5, -1.4)], [(.4, .4), (.28, .3), (.32, .24)], k['cast'], .08, .12)
    sc.mirror(kn)
    lo, hi = (7.05, 3.85, -.1), (5.65, 7.75, -.95)
    d, n = unit(plus(hi, lo, -1)), math.dist(lo, hi)
    s = sc.part('front_strut')
    lathe(s, lo, d, [(0, 0), (.24, 0), (.27, .05), (.27, 1.7), (.24, 1.75), (.11, 1.78), (.11, n), (0, n)], k['black'], 28)
    lathe(s, lo, d, [(.27, 1.12), (.78, 1.2), (.86, 1.3), (.84, 1.32), (.76, 1.24), (.27, 1.17)], k['black'], 40)
    lathe(s, lo, d, [(.2, 1.95)] + [p for i in range(9) for p in ((.3, 2.0 + i * .16), (.22, 2.08 + i * .16))] + [(.2, 3.5)], k['rubber'], 24)
    lathe(s, lo, d, [(.2, n - .42), (.8, n - .4), (.84, n - .3), (.6, n - .2), (.45, n - .02), (0, n)], k['black'], 40)
    for y in (4.0, 4.4):
        bolt(s, (7.2 - (y - 4) * .3, y, .25), 'z', .1, m)
    sc.mirror(s)
    g = sc.part('front_spring')
    side, turns, count = (d[1], -d[0], 0), 4.6, 150
    across = c.cross(side, d)
    ring = lambda q: plus(plus(plus(lo, d, 1.38 + (n - .48 - 1.38) * min(1, max(0, (q - .06) / .88))), side, .7 * math.cos(TAU * turns * q)), across, .7 * math.sin(TAU * turns * q))
    hose(g, [ring(i / count) for i in range(count + 1)], .072, k['spring'], 9, count)
    sc.mirror(g)
    r = sc.part('front_anti_roll_bar')
    half = [(6.35, 3.35, -.75), (6.2, 3.3, -1.7), (5.7, 3.35, -2.9), (5.0, 3.45, -3.35), (3.4, 3.5, -3.4)]
    hose(r, half + [(-x, y, z) for x, y, z in half[::-1]], .115, k['black'], 16, 120)
    for q in (1, -1):
        soft(r, (q * 3.9, 3.28, -3.6), (q * 4.3, 3.7, -3.18), .1, k['rubber'])
        hose(r, [(q * 6.4, 3.35, -.72), (q * 6.68, 4.2, -.45), (q * 6.85, 5.0, -.32)], .055, m['steel'], 10, 12)
        for p in ((q * 6.4, 3.35, -.72), (q * 6.85, 5.0, -.32)):
            lathe(r, p, 'x', [(0, -.14), (.13, -.14), (.15, 0), (.13, .14), (0, .14)], k['rubber'], 16)


def steering(sc, m, k):
    a, z = sc.part('steering_rack'), -2.55
    lathe(a, (0, 3.95, z), 'x', [(0, -3.0), (.23, -3.0), (.23, 3.0), (0, 3.0)], k['alloy'], 28)
    for s in (1, -1):
        lathe(a, (s * 3.0, 3.95, z), (s, 0, 0), [p for i in range(8) for p in ((.34 - .016 * i, .16 * i), (.25 - .012 * i, .16 * i + .08))] + [(.11, 1.32)], k['rubber'], 28)
        soft(a, (s * 2.0, 3.0, z - .3), (s * 2.5, 3.9, z + .3), .08, k['alloy'])
        bolt(a, (s * 2.25, 4.15, z), 'y', .1, m)
    lathe(a, (1.6, 3.8, z), unit((.15, 1, -.35)), [(0, -.25), (.26, -.25), (.28, 0), (.28, .75), (.18, .85), (.12, .9), (.12, 1.5), (0, 1.5)], k['alloy'], 24)
    for i in (0, 1):
        hose(a, [(1.4 + .3 * i, 4.4, z + .2), (.8 + .3 * i, 4.6, z + .4), (-1.8, 4.5 + .18 * i, z + .35), (-3.6, 4.6 + .2 * i, -1.6), (-4.2, 5.0 + .2 * i, .5), (-3.8, 5.6 + .1 * i, 2.4)], .055, k['line'], 8, 60)
    t = sc.part('front_track_rod')
    hose(t, [(4.25, 3.95, z), (5.7, 3.75, -2.0), (7.05, 3.6, -1.42)], .075, m['steel'], 12, 16)
    lathe(t, (6.2, 3.7, -1.78), unit((1, -.12, .42)), [(.07, -.12), (.14, -.12), (.14, .12), (.07, .12)], m['steel'], 6)
    c.joint(t, (7.1, 3.62, -1.4), m, k, -1, .17)
    sc.mirror(t)


def driveline(sc, m, k):
    g, al = sc.part('angle_gear'), k['alloy']                                   # sends power back to the propshaft
    lathe(g, (-.3, 3.72, -.75), 'x', [(0, -1.2), (.45, -1.2), (.5, -1.0), (.78, -.9), (.82, -.2), (.82, .5), (.7, .7), (.6, 1.1), (0, 1.1)], al, 36)
    lathe(g, (0, 3.68, -1.0), (0, 0, -1), [(.75, 0), (.68, .5), (.42, .9), (.38, 1.25), (.46, 1.3), (.46, 1.42), (0, 1.42)], al, 32)
    for i in range(8):
        t = TAU * i / 8
        c.beam(g, [(-1.05, 3.72 + .8 * math.sin(t), -.75 + .8 * math.cos(t)), (.3, 3.72 + .8 * math.sin(t), -.75 + .8 * math.cos(t))], (.09, .09), al, .02, 1)
        bolt(g, (.35, 3.72 + .72 * math.sin(t), -.75 + .72 * math.cos(t)), 'x', .07, m)
    p = sc.part('propshaft_forward')                                            # from the angle gear to where the original propshaft begins
    lathe(p, (0, 3.68, -2.42), (0, 0, -1), [(.46, 0), (.46, .12), (.3, .16), (.3, .5), (.36, .55), (.36, .95), (.3, 1.0), (.3, 8.85), (0, 8.85)], m['steel'], 32)
    for i in range(6):
        t = TAU * i / 6
        bolt(p, (.38 * math.cos(t), 3.68 + .38 * math.sin(t), -2.54), (0, 0, -1), .06, m)
    for name, x0, s in (('front_drive_shaft', 3.4, 1), ('front_drive_shaft_r', 1.5, -1)):
        a = sc.part(name)
        lo, hi = (s * x0, 3.62, -.6), (s * 7.4, HUB, 0)
        d, n = unit(plus(hi, lo, -1)), math.dist(lo, hi)
        lathe(a, lo, d, [(0, -.1), (.34, -.1), (.36, .3), (.36, .7), (.12, .8), (.12, n - .5), (0, n - .5)], m['steel'], 28)
        for h, w in ((.7, 1), (n - .55, -1)):
            lathe(a, plus(lo, d, h), tuple(w * q for q in d), [p for i in range(6) for p in ((.36 - .038 * i, .13 * i), (.28 - .03 * i, .13 * i + .065))] + [(.12, .8)], k['rubber'], 28)
        lathe(a, plus(lo, d, n - .55), d, [(.36, 0), (.4, .1), (.38, .55), (0, .55)], m['steel'], 28)
    e, pipe = sc.part('exhaust_front'), k['pipe']
    hose(e, [(-1.7, 5.7, -1.0), (-1.75, 5.0, -1.55), (-1.8, 4.0, -1.95), (-1.75, 3.45, -2.6), (-1.6, 3.2, -3.6), (-1.3, 3.0, -5.4)], .27, pipe, 20, 60)
    lathe(e, (-1.3, 3.0, -5.3), (0, 0, -1), [(.27, 0), (.33, .08), (.62, .55), (.64, .65), (.64, 2.6), (.62, 2.7), (.33, 3.15), (.27, 3.25)], k['muffler'], 36)
    hose(e, [(-1.3, 3.0, -8.4), (-1.1, 3.0, -9.6), (-.95, 2.98, -12), (-.95, 2.75, -13.6), (-.95, 2.75, -15.2)], .27, pipe, 20, 40)
    soft(e, (-1.75, 2.35, -19.4), (-.2, 3.1, -15.0), .36, k['muffler'], n=5)
    hose(e, [(-.95, 2.72, -19.2), (-.4, 2.55, -20.6), (1.0, 2.45, -22.2), (2.2, 2.4, -24.2), (2.75, 2.42, -26.4), (2.9, 2.5, -28.2), (3.0, 3.1, -28.95), (3.05, 3.5, -29.4)], .25, pipe, 20, 80)
    for x, y, z in ((-1.1, 3.0, -9.3), (-.95, 2.75, -14.3), (.2, 2.5, -21.2)):
        lathe(e, (x, y, z), 'z', [(.29, -.16), (.34, -.16), (.34, .16), (.29, .16)], m['steel'], 24)
        soft(e, (x - .1, y + .3, z - .08), (x + .1, y + .75, z + .08), .03, k['rubber'])


def rear(sc, m, k):
    z0, al = REAR, k['alloy']
    kn = sc.part('rear_knuckle')
    c.beam(kn, [(7.0, 2.45, z0), (7.15, 2.8, z0), (7.2, 3.6, z0), (6.95, 4.6, z0 - .1)], [(.5, 1.5), (.55, 1.2), (.55, 1.0), (.45, .6)], al, .14, .15, up=(1, 0, 0))
    lathe(kn, (7.1, HUB, z0), 'x', [(.4, -.1), (.68, -.02), (.7, .2), (.55, .45), (.35, .5), (.35, .7), (0, .7)], al, 36)
    sc.mirror(kn)
    a = sc.part('rear_lower_arm')
    c.beam(a, [(3.9, 3.35, z0 + 1.7), (5.0, 2.75, z0 + 1.55), (6.0, 2.45, z0 + 1.1), (7.0, 2.4, z0 + .55)], [(.5, .4), (1.0, .3), (1.1, .28), (.5, .32)], al, .1, .15)
    c.bush(a, (3.9, 3.35, z0 + 1.7), 'z', .24, .28, m, k)
    c.bush(a, (7.0, 2.42, z0 + .55), 'z', .2, .24, m, k)
    c.beam(a, [(3.9, 4.6, z0 + 1.7), (3.9, 3.3, z0 + 1.7)], (.5, .7), al, .06, up=(0, 0, 1))
    sc.mirror(a)
    b = sc.part('rear_links')
    for p, q, r in (((3.9, 3.4, z0 - .85), (7.0, 2.6, z0 - .75), .1), ((4.2, 5.15, z0 + .9), (6.95, 4.65, z0 - .05), .12)):
        hose(b, [p, q], r, m['steel'], 14, 4)
        for e in (p, q):
            c.bush(b, e, 'z', .19, .2, m, k)
    c.beam(b, [(3.9, 4.6, z0 - .85), (3.9, 3.3, z0 - .85)], (.4, .5), al, .06, up=(0, 0, 1))
    c.beam(b, [(6.2, 3.55, z0 + 6.0), (6.6, 3.15, z0 + 3.6), (7.0, 2.95, z0 + .6)], [(.35, .8), (.26, .6), (.3, .7)], al, .08)   # trailing link
    lathe(b, (6.15, 3.6, z0 + 6.1), 'x', [(0, -.35), (.32, -.35), (.34, 0), (.32, .35), (0, .35)], k['rubber'], 28)
    c.beam(b, [(5.75, 3.6, z0 + 6.1), (5.75, 4.7, z0 + 6.1)], (.12, .8), k['frame'], .03, up=(0, 0, 1))
    sc.mirror(b)
    s, x, z = sc.part('rear_spring'), 5.65, z0 + 1.35
    n, turns = 130, 5.2
    hose(s, [(x + .5 * math.cos(TAU * turns * i / n), 2.75 + 2.75 * min(1, max(0, (i / n - .06) / .88)), z + .5 * math.sin(TAU * turns * i / n)) for i in range(n + 1)], .075, k['spring'], 9, n)
    lathe(s, (x, 2.62, z), 'y', [(0, 0), (.62, 0), (.64, .08), (.3, .12), (.2, .4), (0, .4)], k['rubber'], 28)
    lathe(s, (x, 5.5, z), 'y', [(0, -.3), (.2, -.3), (.35, 0), (.62, .02), (.62, .2), (0, .2)], k['rubber'], 28)
    sc.mirror(s)
    h = sc.part('rear_damper')
    lo, hi = (6.55, 2.55, z0 - 1.15), (5.95, 6.4, z0 - 1.9)
    d, q = unit(plus(hi, lo, -1)), math.dist(lo, hi)
    lathe(h, lo, d, [(0, .1), (.18, .12), (.23, .2), (.23, q * .56), (.08, q * .58), (.08, q), (0, q)], k['black'], 24)
    lathe(h, lo, d, [(.27, q * .5), (.27, q - .2), (0, q - .18)], k['rubber'], 24)
    c.bush(h, lo, 'z', .18, .17, m, k)
    c.beam(h, [lo, (6.95, 2.6, z0 - .7)], (.3, .3), al, .06, .2)
    sc.mirror(h)
    r = sc.part('rear_anti_roll_bar')
    half = [(6.5, 3.2, z0 + 1.5), (6.2, 3.6, z0 + 2.6), (5.6, 4.1, z0 + 3.4), (4.6, 4.75, z0 + 4.9), (3, 4.85, z0 + 5.0)]
    hose(r, half + [(-x, y, z) for x, y, z in half[::-1]], .095, k['black'], 14, 120)
    for q in (1, -1):
        hose(r, [(q * 6.5, 3.2, z0 + 1.5), (q * 6.55, 2.6, z0 + 1.2)], .05, m['steel'], 10, 4)
        soft(r, (q * 4.0, 4.65, z0 + 4.75), (q * 4.35, 5.05, z0 + 5.2), .08, k['rubber'])


def tank_and_pipes(sc, m, k):
    a = sc.part('fuel_tank')
    for lo, hi in (((-5.6, 2.9, -22.4), (-1.9, 4.85, -17.7)), ((1.5, 2.9, -22.4), (5.6, 4.85, -17.7)), ((-2.6, 4.35, -22.2), (2.6, 4.9, -17.9))):   # saddle over the propshaft
        soft(a, lo, hi, .3, k['tank'], n=4)
    for s in (1, -1):
        for z in (-21.4, -20.1, -18.8):
            c.beam(a, [(s * 2.5, 2.89, z), (s * 5.1, 2.89, z)], (.4, .07), k['tank'], .03, 2)
        c.beam(a, [(s * 3.7, 4.7, -22.5), (s * 3.7, 3.1, -22.5), (s * 3.7, 2.82, -22.2), (s * 3.7, 2.82, -17.9), (s * 3.7, 3.1, -17.6), (s * 3.7, 4.7, -17.6)], (.35, .05), k['frame'], .02, .25, up=(1, 0, 0))
    hose(a, [(-5.3, 4.4, -21.6), (-6.2, 5.0, -22.8), (-7.0, 6.4, -23.6)], .24, k['rubber'], 16, 30)
    b = sc.part('brake_and_fuel_pipes')
    for i in range(4):
        x = 2.75 + .15 * i
        hose(b, [(x - .4, 5.6, -2.9), (x, 4.4, -4.6), (x, 3.5, -7.4), (x, 3.5, -12), (x, 3.52, -16.4), (x + .1, 4.2, -17.3), (x + .1, 4.92, -18.4), (x + .1, 4.98, -22.8)], .035, k['line'] if i < 2 else k['black'], 8, 80)
    for z in (-8.6, -10.6, -14.2):
        soft(b, (2.62, 3.42, z - .1), (3.34, 3.6, z + .1), .03, k['rubber'])


def without(src, out, name):
    raw = open(src, 'rb').read()
    n = struct.unpack('<I', raw[12:16])[0]
    doc = json.loads(raw[20:20 + n])
    gone = next(i for i, x in enumerate(doc['nodes']) if x.get('name') == name)
    move = lambda i: i - (i > gone)
    for x in doc['scenes'] + doc['nodes']:
        for key in ('nodes', 'children'):
            if key in x:
                x[key] = [move(i) for i in x[key] if i != gone]
    mesh = doc['nodes'].pop(gone)['mesh']
    if not any(x.get('mesh') == mesh for x in doc['nodes']):
        doc['meshes'].pop(mesh)
        for x in doc['nodes']:
            if x.get('mesh', -1) > mesh:
                x['mesh'] -= 1
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(raw) - 20 - n) + struct.pack('<I4s', len(text), b'JSON') + text + raw[20 + n:])


def main():
    sc = GlbScene()
    mat = sc.mat
    m = dict(steel=mat('steel', (.5, .5, .52, 1), .9, .3))
    k = c.paints(sc)
    k.update(alloy=mat('cast_alloy', (.40, .405, .41, 1), .5, .5), black=mat('black_steel', (.028, .029, .031, 1), .35, .45), foil=mat('foil', (.55, .55, .54, 1), .85, .42))
    floor(sc, k)
    for make in (front, steering, driveline, rear, tank_and_pipes):
        make(sc, m, k)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'chassis.glb')
        sc.export_glb(path)
        subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path], check=True)
        subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, 'chassis', path], check=True)


if __name__ == '__main__':
    without(*sys.argv[1:], 'underbody') if len(sys.argv) == 3 else main()
