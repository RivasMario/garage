"""Door hardware for both Sonomas: hinges, striker, latch, rods and the inside handle.

Which parts there are, their shape and their order follow the exploded view of the 1994-04 door in LMC Truck catalog CST.97, page 61, looked at only.
It has no measurements: heights are read off the drawing against the height of the door, so places are estimates until measured on the truck.
"""
import math

from engine import bolt, hose, lathe, lay, soft


def inner_handle(a, m, black):
    soft(a, (7.66, 8.75, -9.65), (7.79, 9.3, -8.05), .05, black)
    hose(a, [(7.64, 9.05, -8.25), (7.50, 9.06, -8.6), (7.48, 9.06, -9.1), (7.56, 9.05, -9.45)], .085, m['chrome'], 12, 24)


PIN = (8.20, -4.66)                                                             # the line the door turns around


def hinges(sc, m, k):
    a, b, f = sc.part('door_hinge'), sc.part('door_hinge_leaf'), k['frame']     # half on the body, half on the door
    for y, tall in ((8.85, .34), (5.45, .30)):
        soft(a, (7.64, y - tall, -4.98), (7.70, y + tall, -4.30), .02, f)        # flat on the door post
        soft(b, (7.82, y - tall, -4.81), (8.18, y + tall, -4.77), .02, f)        # on the front edge of the door
        for s in (1, -1):
            soft(a, (7.66, y + s * tall * .8 - .03, -4.72), (PIN[0] + .08, y + s * tall * .8 + .03, -4.54), .02, f)
            soft(b, (7.95, y + s * tall * .55 - .03, -4.79), (PIN[0] + .08, y + s * tall * .55 + .03, -4.58), .02, f)
        lathe(a, (PIN[0], y - tall - .08, PIN[1]), 'y', [(0, 0), (.05, 0), (.05, 2 * tall + .12), (.07, 2 * tall + .12), (.07, 2 * tall + .18), (0, 2 * tall + .18)], m['steel'], 14)
        for dy in (-.18, .18):
            bolt(a, (7.70, y + dy, -4.90), 'x', .05, m)
            bolt(b, (7.90, y + dy, -4.77), 'z', .03, m, .04)
    y = 8.85                                                                    # upper one: spring and roller that hold the door open
    soft(a, (7.72, y - .46, -4.72), (8.02, y - .41, -4.40), .02, f)
    hose(a, [(7.74 + .010 * i, y - .56 + .06 * (1 if i % 4 == 1 else -1 if i % 4 == 3 else 0), -4.56 + .06 * (1 if i % 4 == 0 else -1 if i % 4 == 2 else 0)) for i in range(25)], .016, m['steel'], 6, 120)
    sc.mirror(a)
    sc.mirror(b)


CRANK, LIFT, ARM, TILT = (7.5, -8.6), (7.8, -9.78), 4.2, math.radians(33.05)    # y, z of the handle's shaft and of the lift arm's pivot; half the turn of the arms


def window(sc, m, k):
    """Hand-cranked window lift: LMC Truck CST.97 page 60, a photo of the part, and a video of the power one, which has the same arms. Place in the door is an estimate."""
    (yc, zc), (yp, zp), zinc = CRANK, LIFT, k['alum'] if 'alum' in k else m['alum']
    up, far = ARM * math.sin(TILT), ARM * math.cos(TILT)
    a = sc.part('window_regulator')
    soft(a, (7.90, yp - .62, zp - .48), (7.93, yp + .50, zc + .30), .015, zinc, None, 2)                     # pressed plate, riveted to the door
    for y, z in ((yp - .48, zp - .34), (yp + .36, zp - .34), (yp - .48, zc + .14), (yp + .36, zc + .14)):    # its four rivets
        lathe(a, (7.90, y, z), (-1, 0, 0), [(.075, 0), (.07, .02), (.03, .04), (0, .04)], m['alum'], 14)
    hose(a, [(7.965, yp + (.10 + .022 * i / 4) * math.sin(i * math.pi / 4), zp + (.10 + .022 * i / 4) * math.cos(i * math.pi / 4)) for i in range(50)], .018, m['steel'], 6, 200)    # clock spring that carries the glass
    lathe(a, (7.60, yc, zc), 'x', [(0, 0), (.055, 0), (.055, .30), (.10, .31), (.10, .44), (0, .44)], m['steel'], 18)     # shaft and its small gear
    for i in range(9):
        t = math.tau * i / 9
        soft(a, (7.94, yc + .115 * math.sin(t) - .018, zc + .115 * math.cos(t) - .018), (8.03, yc + .115 * math.sin(t) + .018, zc + .115 * math.cos(t) + .018), .008, m['steel'], None, 1)
    for s in (1, -1):                                                           # level channel on the inside of the door
        soft(a, (8.10, yp + s * .11 - .015, zp - far - .85), (8.22, yp + s * .11 + .015, zp - far + .45), .01, zinc, None, 1)
    soft(a, (8.07, yp - .12, zp - far - .85), (8.10, yp + .12, zp - far + .45), .01, zinc, None, 1)
    sc.mirror(a)

    def bar(p, x, c, half0, half1, tilt, w=.13):                                # flat arm through c; half0 to the front, half1 to the back
        d = (math.sin(tilt), -math.cos(tilt))
        f = lambda px, u, v: (px, c[0] + d[0] * v - d[1] * u, c[1] + d[1] * v + d[0] * u)
        soft(p, (x - .018, -w, -half0), (x + .018, w, half1), .015, zinc, f, 2)
        return lambda v: (c[0] + d[0] * v, c[1] + d[1] * v)
    a = sc.part('window_lift_arm')
    at = bar(a, 8.02, LIFT, .15, ARM + .1, TILT)
    lathe(a, (7.93, yp, zp), 'x', [(0, 0), (.09, 0), (.09, .13), (0, .14)], m['steel'], 18)
    ring = lambda r, d: (yp + r * math.sin(math.radians(d)), zp + r * math.cos(math.radians(d)))
    reach = math.dist(CRANK, LIFT) - .12
    rows = [math.radians(-88 + 86 * i / 30) for i in range(31)]                 # toothed part of a wheel, moved by the small gear
    for side, x in ((-1, 7.985), (1, 8.015)):
        lay(a, [[(x, yp + r * math.sin(t), zp + r * math.cos(t)) for r in (.05, reach)] for t in rows], [[(side, 0, 0)] * 2] * 31, zinc)
    for i in range(31):
        y, z = ring(reach, -88 + 86 * i / 30)
        soft(a, (7.985, y - .022, z - .022), (8.015, y + .022, z + .022), .006, zinc, None, 1)
    y, z = at(ARM)
    lathe(a, (8.03, y, z), 'x', [(0, 0), (.09, 0), (.09, .10), (0, .10)], k['rubber'], 18)     # roller in the channel on the glass
    sc.mirror(a)
    a = sc.part('window_balance_arm')
    mid = (yp + up / 2, zp - far / 2)
    at = bar(a, 8.065, mid, ARM / 2 + .1, ARM / 2 + .1, -TILT)
    for v in (ARM / 2, -ARM / 2):
        y, z = at(v)
        lathe(a, (8.075, y, z), 'x', [(0, 0), (.085, 0), (.085, .09), (0, .09)], k['rubber'], 18)
    lathe(a, (8.0, *mid), 'x', [(0, 0), (.10, 0), (.10, .10), (0, .11)], m['steel'], 18)
    sc.mirror(a)
    a = sc.part('window_channel')                                               # holds the lower edge of the glass
    y = yp + up
    soft(a, (7.93, y + .09, zp - far - .5), (8.03, y + .22, zp + .5), .015, zinc, None, 1)
    for s in (1, -1):
        soft(a, (7.99, y + s * .10 - .015, zp - far - .5), (8.14, y + s * .10 + .015, zp + .5), .01, zinc, None, 1)
    sc.mirror(a)
    a = sc.part('window_crank')                                                 # the handle in the cab
    lathe(a, (7.76, yc, zc), (-1, 0, 0), [(.30, 0), (.30, .03), (.18, .06), (.18, .15), (0, .17)], m['chrome'], 28)
    hose(a, [(7.64, yc, zc), (7.58, yc - .14, zc - .5), (7.60, yc - .3, zc - 1.0)], .075, m['chrome'], 12, 20)
    lathe(a, (7.62, yc - .3, zc - 1.0), (-1, 0, 0), [(.12, -.03), (.15, .08), (.12, .32), (0, .36)], k['rubber'], 20)
    sc.mirror(a)


def tailgate_cables(sc, m, k, back):
    """Two halves of each cable, joined where it folds. back: z of the tailgate's outside."""
    top, knee, gate = (6.72, 9.50, back + .98), (6.72, 6.84, back + .76), (6.72, 9.30, back + .60)
    for name, p in (('tailgate_cable_bed', top), ('tailgate_cable_gate', gate)):
        a = sc.part(name)
        hose(a, [p, tuple((u + v) / 2 for u, v in zip(p, knee)), knee], .035, m['steel'], 8, 8)
        lathe(a, (p[0] - .05, p[1], p[2]), 'x', [(0, 0), (.09, 0), (.09, .06), (.045, .07), (.045, .26), (0, .26)], m['steel'], 14)
        sc.mirror(a)


def lock(sc, m, k):
    a = sc.part('door_striker')
    soft(a, (7.86, 6.75, -16.53), (8.22, 7.45, -16.47), .02, m['steel'])
    hose(a, [(8.04, 6.90, -16.48), (8.04, 6.90, -16.28), (8.04, 7.30, -16.28), (8.04, 7.30, -16.48)], .045, m['steel'], 10, 30)
    sc.mirror(a)
    a = sc.part('door_latch')
    soft(a, (7.86, 6.45, -16.24), (8.20, 7.85, -16.12), .04, m['steel'])
    soft(a, (7.88, 6.60, -16.12), (8.16, 7.65, -15.72), .07, k['frame'])
    lathe(a, (8.18, 7.25, -15.95), 'x', [(.16, 0), (.16, .04), (0, .05)], m['steel'], 18)
    soft(a, (7.93, 7.65, -16.05), (8.00, 7.95, -15.80), .02, m['steel'])         # levers the rods hook into
    soft(a, (8.05, 7.65, -16.05), (8.12, 7.90, -15.80), .02, m['steel'])
    for y in (6.6, 7.1, 7.7):
        bolt(a, (8.03, y, -16.24), (0, 0, -1), .05, m)
    sc.mirror(a)
    a = sc.part('door_rods')
    w = m['steel']
    hose(a, [(7.84, 9.02, -9.2), (7.95, 9.0, -9.5), (7.96, 8.95, -11.2), (7.96, 8.35, -12.1), (7.96, 8.3, -13.6), (7.96, 7.85, -15.0), (7.97, 7.78, -15.82)], .028, w, 8, 80)
    hose(a, [(7.84, 8.85, -8.5), (8.04, 8.80, -8.9), (8.05, 8.72, -11.0), (8.05, 8.10, -11.9), (8.05, 8.05, -13.6), (8.06, 7.62, -15.0), (8.08, 7.60, -15.74)], .028, w, 8, 80)
    hose(a, [(8.16, 8.95, -15.75), (8.08, 8.80, -15.78), (8.08, 8.25, -15.9), (8.08, 7.85, -15.92)], .028, w, 8, 30)    # from the outside handle
    hose(a, [(8.16, 8.95, -15.1), (8.00, 8.75, -15.15), (8.00, 8.15, -15.5), (7.97, 7.90, -15.86)], .028, w, 8, 30)     # from the key lock
    for p in ((7.96, 8.95, -11.0), (8.05, 8.05, -13.4)):                         # plastic guides
        soft(a, (p[0] - .08, p[1] - .07, p[2] - .08), (p[0] + .08, p[1] + .07, p[2] + .08), .02, k['rubber'])
    sc.mirror(a)
    a = sc.part('door_handle_inner')
    inner_handle(a, m, k['rubber'])
    sc.mirror(a)


def build(sc, m, k):
    hinges(sc, m, k)
    lock(sc, m, k)
    window(sc, m, k)
