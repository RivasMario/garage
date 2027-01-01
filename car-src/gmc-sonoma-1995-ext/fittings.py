"""Small parts for both Sonomas that the model did not have: door panel, tailgate lock, wiper linkage, washer pump, lamp sockets, bumper braces,
brake proportioning valve and exhaust manifolds.

Which parts there are, their shape and their order follow drawings in LMC Truck catalog CST.97 (pages 23, 39, 66, 102, 111, 125, 130, 135), looked at
only. It gives no measurements, so sizes and places are fitted to the model around them and are estimates.
"""
import math

from chassis import beam
from engine import bolt, hose, lathe, soft
from kinger import cowl, curve, sheet, span

DOOR_X = curve((4.5, 7.78), (6, 7.79), (7, 7.80), (8, 7.90), (9, 7.81), (10.1, 7.52))


def door_panel(sc, m, k):
    a, pad, out = sc.part('door_panel'), m['seat'], lambda p: (-1, 0, 0)
    sheet(a, span(-15.95, -5.75, .5), 4.62, 10.05, 18, lambda z, y: (DOOR_X(y) - .05, y, z), m['interior'], m['interior'], .03, out)
    sheet(a, span(-15.5, -11.3, .4), 8.55, 9.75, 6, lambda z, y: (DOOR_X(y) - .09, y, z), pad, pad, .03, out)        # cloth insert
    # Armrest: level at the back, its front end climbs toward the mirror
    for p0, p1, r in (((7.28, 7.72, -15.6), (7.84, 8.14, -11.2), .14), ((7.44, 7.62, -11.4), (7.84, 8.02, -10.4), .12)):
        soft(a, p0, p1, r, m['interior'])
    hose(a, [(7.66, 7.92, -10.6), (7.66, 8.15, -9.9), (7.64, 8.55, -8.6), (7.60, 8.95, -7.2)], .15, m['interior'], 12, 30)
    # Three-cornered trim around the inside handle, above the armrest
    tri = [(9.42, -9.95), (9.40, -8.05), (9.10, -7.85), (8.72, -9.55), (8.80, -9.95), (9.42, -9.95)]
    hose(a, [(DOOR_X(y) - .09, y, z) for y, z in tri], .05, m['trim'], 8, 70)
    hose(a, [(DOOR_X(5.6) - .07, 5.6 + .78 * math.sin(t), -7.3 + .78 * math.cos(t)) for t in span(0, 2 * math.pi, math.pi / 16)], .05, m['trim'], 8, 70)   # speaker ring
    sheet(a, span(-15.6, -8.5, .5), 4.72, 5.75, 4, lambda z, y: (DOOR_X(y) - .13, y, z), m['interior'], m['interior'], .03, out)        # lower pad
    sc.mirror(a)


def tailgate_lock(sc, m, k, back):
    import doors
    doors.tailgate_cables(sc, m, k, back)
    a, f = sc.part('tailgate_latch'), k['frame']
    z = back + .09
    soft(a, (-.66, 8.60, z - .09), (.66, 9.20, z - .04), .02, f)                 # plate behind the handle with its two levers
    for s in (1, -1):
        soft(a, (s * .18, 8.95, z - .04), (s * .52, 9.12, z + .02), .02, m['steel'])
        hose(a, [(s * .48, 9.04, z + .03), (s * 1.1, 9.04, z + .05), (s * 1.5, 9.18, z + .05), (s * 5.6, 9.18, z + .05), (s * 6.0, 9.05, z + .05), (s * 6.45, 9.05, z + .05)], .03, m['steel'], 8, 60)
        soft(a, (s * 6.40, 8.72, z - .02), (s * 6.78, 9.38, z + .13), .04, f)    # latch in each side of the gate
        soft(a, (s * 6.74, 8.95, z), (s * 6.84, 9.15, z + .10), .02, m['steel'])
        for y in (8.80, 9.30):
            bolt(a, (s * 6.78, y, z + .05), (s, 0, 0), .05, m)
        soft(a, (s * 3.0 - .07, 9.11, z), (s * 3.0 + .07, 9.25, z + .10), .02, k['rubber'])


def wipers(sc, m, k):
    a = sc.part('wiper_linkage')
    tops = [cowl(u, .55) for u in (.775, -.013)]                                # where the outside scans show the two pivots
    pivots = [(p[0], p[1] - .26, p[2]) for p in tops]
    for (x, y, z), top in zip(pivots, (p[1] for p in tops)):
        lathe(a, (x, y - .10, z), 'y', [(0, 0), (.13, 0), (.13, .22), (.08, .26), (.08, top - y + .10), (0, top - y + .10)], k['cast'], 18)
        soft(a, (x - .28, y - .02, z - .05), (x + .28, y + .03, z + .05), .02, k['frame'])
    crank = (1.3, 10.44, -3.02)
    a.cyl((1.3, 10.02, -3.12), (1.3, 10.46, -3.12), .06, .06, m['steel'], segs=10)
    for (x, y, z) in pivots:
        hose(a, [(crank[0], 10.45, crank[2]), ((crank[0] + x) / 2, max(10.45, y - .07), (crank[2] + z) / 2 + .05), (x - .05, y - .07, z + .10)], .045, k['frame'], 8, 20)
        lathe(a, (x - .05, y - .13, z + .10), 'y', [(0, 0), (.08, 0), (.08, .12), (0, .12)], k['rubber'], 14)    # plastic bushings that wear out
    lathe(a, (crank[0], 10.36, crank[2]), 'y', [(0, 0), (.09, 0), (.09, .14), (0, .14)], k['rubber'], 14)
    p = sc.part('washer_pump')
    lathe(p, (6.38, 6.72, 3.5), 'y', [(0, 0), (.11, 0), (.13, .04), (.13, .36), (.09, .40), (.09, .52), (0, .52)], k['rubber'], 20)
    hose(p, [(6.38, 6.86, 3.38), (6.38, 6.84, 3.2), (6.30, 6.82, 3.08)], .035, k['rubber'], 8, 12)
    soft(p, (6.32, 6.60, 3.44), (6.44, 6.73, 3.56), .02, m['plastic_w'])


def sockets(sc, m, k, back):
    def socket(part, p, d, r, mat):
        lathe(part, p, d, [(0, 0), (r, 0), (r, .05), (r * .72, .06), (r * .72, .24), (r * .4, .26), (0, .26)], k['rubber'], 20)
        part.cyl(p, tuple(c - .16 * u for c, u in zip(p, d)), r * .45, r * .35, mat, segs=12)
    a = sc.part('headlight_sockets')
    for x in (5.05, 6.45):                                                       # high beam inside, low beam outside
        socket(a, (x, 7.72, 5.80), (0, 0, -1), .17, m['glass'])
    sc.mirror(a)
    a = sc.part('taillight_sockets')
    for y, r in ((8.95, .17), (7.85, .15)):                                      # tail and stop above, backup below
        socket(a, (7.52, y, back + .10), (0, 0, 1), r, m['glass'])
    sc.mirror(a)


def braces(sc, m, k):
    a, f = sc.part('bumper_brackets'), k['frame']
    beam(a, [(4.24, 3.30, 5.35), (5.0, 3.55, 6.1), (6.25, 4.15, 6.75)], (.30, .05), f, .015)
    for p in ((4.34, 3.40, 5.45), (6.15, 4.16, 6.70)):
        bolt(a, p, (0, -1, 0), .08, m)
    for z in (6.55, 7.1):
        bolt(a, (3.8, 5.47, z), 'y', .09, m)
    sc.mirror(a)


def valve(sc, m, k):
    a, brass = sc.part('proportioning_valve'), sc.mat('brass', (.60, .47, .22, 1.0), .7, .42)
    lathe(a, (4.92, 7.42, -2.0), 'z', [(0, 0), (.12, 0), (.14, .08), (.14, .30), (.18, .32), (.18, .74), (.13, .78), (.13, 1.0), (0, 1.0)], brass, 20)
    lathe(a, (4.92, 7.58, -1.48), 'y', [(0, 0), (.09, 0), (.09, .14), (.05, .20), (0, .20)], k['rubber'], 14)     # switch for the BRAKE light
    beam(a, [(4.92, 7.55, -2.02), (4.88, 8.0, -2.08), (4.60, 8.55, -2.10)], (.34, .05), k['frame'], .01, up=(0, 0, 1))


def manifolds(sc, m, k):
    a, iron = sc.part('exhaust_manifold'), k['pipe']
    ports = (.95, -.80, -2.30)
    for z in ports:
        soft(a, (2.63, 6.12, z - .30), (2.70, 6.58, z + .30), .02, k['cast'])    # flange, bolt at each end
        for dz in (-.24, .24):
            bolt(a, (2.70, 6.35, z + dz), 'x', .055, m)
    hose(a, [(2.68, 6.36, .95), (2.84, 6.38, .88), (2.91, 6.38, .55), (2.92, 6.36, -.2), (2.92, 6.34, -1.6), (2.92, 6.32, -2.3), (2.89, 6.26, -2.72), (2.86, 6.10, -2.85)], .175, iron, 18, 70)
    for z in ports[1:]:
        hose(a, [(2.68, 6.36, z), (2.80, 6.37, z - .02), (2.91, 6.35, z - .12)], .17, iron, 16, 12)
    soft(a, (2.45, 6.10, -3.18), (3.25, 6.20, -2.52), .05, iron)                 # outlet, three studs hold the pipe
    sc.mirror(a)


def build(sc, m, k, cfg):
    back = cfg['bed_rear']
    door_panel(sc, m, k)
    tailgate_lock(sc, m, k, back)
    wipers(sc, m, k)
    sockets(sc, m, k, back)
    braces(sc, m, k)
    valve(sc, m, k)
    manifolds(sc, m, k)
