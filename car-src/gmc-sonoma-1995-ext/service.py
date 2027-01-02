"""Parts of the Sonomas that wear out and get replaced: water pump, fan, thermostat, heater hoses, seat belts, mounts, axle shafts.

Looked at only, nothing copied: Haynes 1994-99 chapters 1, 3, 7B and 8, LMC Truck catalog CST.97 pages 60, 70, 107 and 111, and repair videos of a
1994-2004 S-10 (water pump, heater hose connector, axle seal). The heater hoses follow the bay scans of both trucks. Other places are estimates.
"""
import math

from engine import TAU, around, band, bolt, hose, lathe, soft, span, sheet

PUMP = (0, 6.8)                                                                 # middle of the pump's pulley, as in ac.py


HOLE = [None]                                                                   # set by engine.fit


def wheel(p, x, y, r, mat):
    """Wheel of the belt, all in one plane."""
    lathe(p, (x, y, 0), 'z', [(0, 2.38), (.20, 2.38), (.20, 2.58), (r - .03, 2.58), (r, 2.60), (r, 2.88), (r - .03, 2.90), (r - .07, 2.70), (.2, 2.70), (.2, 2.80), (0, 2.80)], mat, 56)
    for i in range(3 if r < .6 else 5):                                         # holes in the web
        t = TAU * i / (3 if r < .6 else 5)
        lathe(p, (x + (r + .13) / 2 * math.cos(t), y + (r + .13) / 2 * math.sin(t), 2.703), 'z', [((r - .27) / 2.6, 0), (0, .001)], HOLE[0], 18)


def water_pump(sc, a, m, k):
    x, y = PUMP
    lathe(a, (x, y, 0), 'z', [(0, 2.30), (.66, 2.30), (.70, 2.34), (.70, 2.44), (.60, 2.50), (.30, 2.54), (.16, 2.56), (0, 2.56)], k['cast'], 44)
    for s in (1, -1):                                                           # four ears, two on each side
        for dy in (.52, -.52):
            soft(a, (x + s * .42, y + dy - .15, 2.30), (x + s * .86, y + dy + .15, 2.44), .06, k['cast'], None, 2)
            bolt(a, (x + s * .74, y + dy, 2.44), 'z', .06, m, .08)
    soft(a, (-1.30, 6.14, 2.36), (-.50, 6.52, 2.58), .09, k['cast'], None, 3)     # neck for the lower radiator hose
    lathe(a, (-1.28, 6.33, 2.40), (-1, -.25, -.18), [(.20, 0), (.20, .34), (.17, .36), (0, .36)], k['cast'], 24)
    lathe(a, (-.45, 7.20, 2.38), 'y', [(.13, 0), (.13, .10), (.095, .12), (.095, .42), (0, .42)], m['steel'], 18)     # heater hose, on top
    lathe(a, (.30, 6.10, 2.42), 'z', [(.045, 0), (.045, .03), (.03, .032), (.03, 0)], k['hole'], 12)     # weep hole
    w = sc.part('water_pump_pulley')
    wheel(w, x, y, .58, k['black'])
    for i in range(4):
        t = TAU * i / 4 + .6
        bolt(w, (x + .13 * math.cos(t), y + .13 * math.sin(t), 2.80), 'z', .035, m, .04)


def fan(a, m, k):
    import engine
    from kinger import shift
    engine.fan(a, m, k)
    shift(a, .26)                                                               # clear of the belt
    lathe(a, (*PUMP, 0), 'z', [(.17, 2.82), (.17, 2.97), (0, 2.97)], m['steel'], 6)    # big nut on the pump's shaft


def thermostat(a, m, k):
    c = (.08, 0, .98)
    soft(a, (-.40, 7.93, .68), (.56, 8.03, 1.28), .05, k['cast'], None, 2)         # flange with its two bolts
    for x in (-.31, .47):
        bolt(a, (x, 8.03, .98), 'y', .055, m, .07)
    lathe(a, c, 'y', [(.36, 8.02), (.36, 8.16), (.30, 8.26), (.25, 8.34), (.25, 8.75), (.28, 8.82), (.22, 8.82), (.22, 8.50), (0, 8.50)], k['cast'], 32)
    lathe(a, c, 'y', [(0, 7.66), (.13, 7.66), (.16, 7.72), (.16, 7.88), (.27, 7.90), (.27, 7.93), (0, 7.95)], k['brass'], 28)    # thermostat below it


PIPES = ((-3.34, 8.46), (-2.86, 8.66))                                          # where both heater pipes come through the firewall, from the scans


def heater_hoses(a, b, m, k):
    """a: from the intake manifold, b: back to the water pump. They run side by side under the air cleaner, between it and the right valve cover."""
    r = k['rubber']
    lathe(a, (-.62, 7.88, 1.30), 'y', [(.15, 0), (.15, .12), (.11, .14), (.11, .22), (.135, .24), (.135, .42), (.09, .44), (0, .44)], m['alum'], 20)    # quick connector in the manifold
    way = hose(a, [(-.62, 8.24, 1.30), (-.68, 8.56, 1.27), (-.98, 8.76, 1.14), (-1.22, 8.78, .78), (-1.46, 8.76, -.15), (-1.56, 8.77, -.9), (-1.76, 8.76, -1.55), (-2.20, 8.73, -2.35), (PIPES[1][0], PIPES[1][1], -3.22)], .125, r, 18, 70)
    far = hose(b, [(-.45, 7.42, 2.38), (-.46, 7.95, 2.32), (-.50, 8.48, 1.98), (-.76, 8.84, 1.55), (-1.16, 8.90, 1.26), (-1.50, 8.84, .80), (-1.76, 8.76, -.15), (-2.00, 8.72, -1.15), (-2.24, 8.68, -1.95), (-2.70, 8.58, -2.66), (PIPES[0][0], PIPES[0][1], -3.22)], .145, r, 18, 90)
    for p, w, s, n in ((a, way, .145, (2, -5)), (b, far, .165, (3, -5))):
        for i in n:
            hose(p, [w[i - 1], w[i], w[i + 1]], s, m['steel'], 18, 4)


def heater_core(a, m):
    a.bevel_box(-5.55, 6.95, -4.18, -4.42, 8.05, -3.62, .06, m['alum'])
    for (x, y), y0 in zip(PIPES, (7.32, 7.72)):                                 # along the back of the firewall, then through it
        hose(a, [(-4.45, y0, -3.86), (-4.0, y0 + .1, -3.86), (x - .25, y - .08, -3.84), (x, y, -3.70), (x, y, -3.05)], .09, m['copper'], 12, 40)


def seat_belts(sc, m, k):
    web, black = sc.mat('belt_web', (.045, .046, .05, 1.0), 0, .95), m['trim']
    a = sc.part('seat_belt')                                                    # belt at rest: reel at the foot of the door post, loop at the shoulder, end bolted to the floor side
    soft(a, (6.86, 5.00, -16.82), (7.22, 5.72, -16.42), .05, black, None, 2)
    bolt(a, (6.86, 5.10, -16.64), (-1, 0, 0), .07, m)

    def strap(p, q, z0, z1, w=.235):
        n = max(3, int(abs(q[1] - p[1]) / .5))
        sheet(a, [i / n for i in range(n + 1)], 0, 1, 1, lambda t, v: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z0 + (z1 - z0) * t + (v - .5) * 2 * w), web, web, .018, lambda _: (-1, 0, 0))
    strap((6.98, 5.68), (6.24, 13.16), -16.58, -16.25)
    strap((6.16, 13.16), (6.40, 6.9), -16.25, -16.02)
    strap((6.40, 6.9), (6.58, 4.75), -16.02, -15.94)
    lathe(a, (6.12, 13.12, -16.25), (1, .12, 0), [(.20, 0), (.30, 0), (.30, .09), (.20, .09), (.20, 0)], black, 28)                        # loop at the shoulder
    soft(a, (6.29, 6.95, -16.30), (6.47, 7.30, -15.74), .04, black, None, 2)     # latch plate
    soft(a, (6.36, 7.30, -16.16), (6.40, 7.66, -15.88), .015, m['chrome'])
    soft(a, (6.54, 4.50, -16.10), (6.62, 4.95, -15.78), .03, m['steel'])
    bolt(a, (6.54, 4.66, -15.94), (-1, 0, 0), .07, m)
    sc.mirror(a)
    a = sc.part('seat_belt_buckle')                                             # comes up between cushion and backrest
    hose(a, [(1.25, 5.0, -15.62), (1.25, 6.2, -15.50), (1.25, 6.95, -15.28)], .075, black, 12, 20)
    soft(a, (1.10, 6.90, -15.56), (1.40, 7.52, -15.0), .05, black, lambda x, y, z: (x, y, z + (y - 6.9) * .25), 2)
    soft(a, (1.16, 7.50, -15.20), (1.34, 7.55, -14.98), .02, m['red'])
    sc.mirror(a)


def engine_mounts(sc, m, k):
    a, f = sc.part('engine_mount'), k['frame']
    way = (-.743, .669, 0)
    lathe(a, (2.75, 5.0, -.6), way, [(.42, 0), (.44, .03), (.44, .07), (.34, .10), (.36, .25), (.34, .40), (.42, .43), (.42, .47), (0, .47)], k['rubber'], 28)
    for h in (.02, .43):                                                        # steel plates on both faces of the rubber
        p = (2.75 + way[0] * h, 5.0 + way[1] * h, -.6)
        lathe(a, p, way, [(0, 0), (.47, 0), (.47, .045), (0, .045)], f, 28)
    for dz in (-.3, .3):
        bolt(a, (2.96, 4.84, -.6 + dz), (.743, -.669, 0), .055, m)
    import chassis
    chassis.beam(a, [(2.38, 5.33, -.6), (2.05, 5.58, -.6), (1.56, 5.62, -.6)], (.62, .16), f, .05)   # arm to the side of the block
    for dz in (-.2, .2):
        bolt(a, (1.72, 5.70, -.6 + dz), 'y', .06, m)
    sc.mirror(a)


def trans_mount(sc, m, k):
    a, z = sc.part('trans_mount'), -10.3
    soft(a, (-.60, 3.62, z - .30), (.60, 3.68, z + .30), .02, k['frame'])
    soft(a, (-.42, 3.66, z - .27), (.42, 3.76, z + .27), .10, k['rubber'], None, 3)
    soft(a, (-.46, 3.74, z - .30), (.46, 3.81, z + .30), .02, k['frame'])
    lathe(a, (0, 3.12, z), (0, -1, 0), [(.04, -.56), (.04, .14), (0, .14)], m['steel'], 10)
    bolt(a, (0, 3.10, z), (0, -1, 0), .09, m)


def axle_shafts(sc, m, k, L):
    """Semi-floating shaft 26-7/8 in long, held by a C-shaped clip in the differential, with its roller bearing and seal in the end of the housing."""
    y, c = 3.44, k['cast']
    a = sc.part('axle_shaft')
    lathe(a, (0, y, L), 'x', [(0, .115), (.14, .115), (.145, .12), (.145, .13), (.105, .13), (.105, .17), (.145, .17), (.15, .18), (.15, 5.1), (.165, 5.12), (.165, 5.72), (.24, 5.9), (.30, 6.10), (.72, 6.12), (.72, 6.19), (.41, 6.20), (.41, 6.30), (0, 6.32)], c, 40)
    for i in range(26):                                                         # splines at the inner end
        t = TAU * i / 26
        soft(a, (.19, y - .012, L - .012), (.80, y + .012, L + .012), .004, c, lambda px, py, pz, t=t: (px, py + .148 * math.cos(t), pz + .148 * math.sin(t)), 1)
    sc.mirror(a)
    a = sc.part('axle_bearing')
    lathe(a, (0, y, L), 'x', [(.205, 5.18), (.238, 5.18), (.238, 5.44), (.205, 5.44)], m['steel'], 36)
    for i in range(14):
        t = TAU * i / 14
        lathe(a, (5.20, y + .187 * math.cos(t), L + .187 * math.sin(t)), 'x', [(0, 0), (.02, 0), (.02, .22), (0, .22)], m['chrome'], 10)
    lathe(a, (0, y, L), 'x', [(.168, 5.49), (.20, 5.47), (.238, 5.47), (.238, 5.585), (.21, 5.59), (.20, 5.55), (.172, 5.55)], k['rubber'], 36)   # seal, flush with the end
    sc.mirror(a)
