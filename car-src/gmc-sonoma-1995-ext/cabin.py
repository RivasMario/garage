"""Steering wheel, column, gauges, dash bezel, knee panel and the screws that hold them. Units and axes as in kinger.py (1 = 10 cm).

Looked at only, sizes scaled from the pictures: photos of a bare column out of a 1995 Sonoma, of loose 1995 to 1997 dash bezels and knee panels,
of 1995 Sonoma cabs, of loose dash speaker covers and airbag coils, videos of a 1994 to 1997 bezel removal and of the speaker covers of a 1996 S-10,
and the screw list of the Metra 99-3043 radio kit. The dash itself was not scanned,
so its place in the cab is an estimate.
"""
import math

from engine import TAU, hose, lathe, soft, unit
from kinger import filled, framed, glass_foot, oval, sheet, shift, span
from tank import box, molded, smin

FACE, MID = -7.80, 3.70                                                         # rear face of the bezel; middle of the column
BASE, TILT = (MID, 7.55, -3.72), unit((0, 1.70, -6.30))                         # column: middle of its firewall flange, and the way up to the driver
UP = (0, -TILT[2], TILT[1])
HUB = 6.50                                                                      # along the column: middle of the steering wheel


def on(a, b, t):
    """a to the left of the column, b above it, t along it from the firewall."""
    return BASE[0] + a, BASE[1] + UP[1] * b + TILT[1] * t, BASE[2] + UP[2] * b + TILT[2] * t


def local(x, y, z):
    y, z = y - BASE[1], z - BASE[2]
    return x - BASE[0], UP[1] * y + UP[2] * z, TILT[1] * y + TILT[2] * z


def block(part, lo, hi, r, mat):
    soft(part, (lo[0], lo[1], -hi[2]), (hi[0], hi[1], -lo[2]), r, mat, lambda *p: on(*(lambda q: (q[0], q[1], -q[2]))(p[0] if len(p) == 1 else p)))


def paints(sc):
    return dict(face=sc.mat('gauge_face', (.012, .012, .014, 1.0), 0, .5), mark=sc.mat('gauge_mark', (.80, .80, .76, 1.0), 0, .6), needle=sc.mat('gauge_needle', (.95, .30, .04, 1.0), 0, .5),
                glass=sc.mat('screen', (.02, .05, .09, 1.0), .1, .15), hole=sc.mat('hole', (.008, .008, .009, 1.0), 0, .95), tube=sc.mat('column_steel', (.20, .135, .10, 1.0), .4, .7),
                pad=sc.mat('airbag_pad', (.070, .076, .084, 1.0), 0, .85), rubber=sc.mat('rubber', (.022, .022, .024, 1.0), 0, .8), head=sc.mat('screw_head', (.62, .60, .52, 1.0), .7, .35))


def screw(part, p, axis, r, k, slot=6):
    """Washer head with a socket or hex you can see."""
    lathe(part, p, axis, [(r * 1.5, 0), (r * 1.5, .03), (r * 1.1, .045)], k['head'], 20)
    if slot == 6:
        lathe(part, p, axis, [(r, .03), (r, .11), (r * .85, .13), (0, .13)], k['head'], 6)
    else:                                                                       # round head with a star or cross socket
        lathe(part, p, axis, [(r * 1.1, .04), (r * .95, .085), (r * .55, .10), (r * .5, .05), (0, .05)], k['head'], 20)


# ---- Wheel and column ----

PINS = ((.63, .12), (-.63, .12), (.63, -.41), (-.63, -.41))                      # around the wheel nut, as on a bare 1995 to 1998 wheel


def pad_width(b):
    """Half width of the center pad: widest at the top, drawn in at the middle, a little wider at the bottom."""
    t = (b + 1.05) / 1.44
    return .93 + .12 * max(0, (t - .5) * 2) ** 1.6 + .03 * max(0, (.5 - t) * 2) ** 2


def steering_wheel(part, bag, nut, m, k):
    def rod(p, a, b, ra, rb, flat):
        d = [b[i] - a[i] for i in range(3)]
        t = min(1, max(0, sum((p[i] - a[i]) * d[i] for i in range(3)) / sum(q * q for q in d)))
        q = [p[i] - a[i] - d[i] * t for i in range(3)]
        return math.sqrt(q[0] ** 2 + q[1] ** 2 + (q[2] * flat) ** 2) - ra - (rb - ra) * t

    def frame(x, y, z):                                                         # rim, four spokes, and the open tray the airbag sits in
        a, b, t = local(x, y, z)
        a, t = abs(a), t - HUB
        ring = math.hypot(a, b)
        rim = math.hypot(ring - 1.76, t) - .145
        arm = min(rod((a, b, t), (.92, .20, -.22), (1.70, .36, 0), .17, .125, 1.3), rod((a, b, t), (.80, -.84, -.22), (1.24, -1.24, 0), .20, .15, 1.3))
        w = pad_width(b) - .05
        tray = box((a, b, t), (0, -.33, -.24), (w, .67, .26), .12)
        inner = box((a, b, t), (0, -.33, .06), (w - .13, .54, .46), .08)
        d = -smin(-smin(smin(rim, arm, .16), tray, .10), inner, .06)
        return max(d, .44 - ring) if t < -.2 else d                              # round opening in the back: the coil shows through

    def pad(x, y, z):
        a, b, t = local(x, y, z)
        return box((a, b, t), (0, -.33, HUB + .02 - .05 * (a / .9) ** 2 - .04 * ((b + .33) / .7) ** 2), (pad_width(b), .72, .17), .165) * .85
    c = on(0, 0, HUB)
    molded(part, frame, (c[0] - 2.05, c[1] - 2.05, c[2] - .95), (c[0] + 2.05, c[1] + 2.05, c[2] + 1.15), .065, m['trim'])
    molded(bag, pad, (c[0] - 1.25, c[1] - 1.35, c[2] - .65), (c[0] + 1.25, c[1] + .75, c[2] + .65), .07, k['pad'])
    lathe(nut, on(0, 0, HUB - .33), TILT, [(0, 0), (.19, 0), (.19, .03), (.14, .03), (.14, .14), (.09, .16), (.09, .20), (0, .20)], k['head'], 6)
    # Cast frame: two uprights with a socket at each end, a sunk plate between them with the shaft and the puller holes, struts to the lower spokes
    metal = m['alum']
    for s in (1, -1):
        lo, hi = sorted((s * .52, s * .74))
        block(part, (lo, -.50, HUB - .36), (hi, .21, HUB - .26), .03, metal)
        block(part, (min(s * .44, s * .54), -.42, HUB - .40), (max(s * .44, s * .54), .13, HUB - .28), .02, metal)
        hose(part, [on(s * .46, -.38, HUB - .36), on(s * .70, -.74, HUB - .32), on(s * .92, -.95, HUB - .20)], .05, metal, 12, 8)
        hose(part, [on(s * .66, .12, HUB - .34), on(s * .92, .20, HUB - .24)], .06, metal, 12, 4)
        lathe(part, on(s * .25, -.10, HUB - .376), TILT, [(.055, 0), (0, 0)], k['hole'], 16)                   # threads for the puller
    block(part, (-.46, -.42, HUB - .42), (.46, .15, HUB - .38), .02, metal)
    lathe(part, on(0, 0, HUB - .48), TILT, [(.24, 0), (.24, .11), (.19, .13), (0, .13)], metal, 32)
    for a, b in PINS:
        lathe(part, on(a, b, HUB - .28), TILT, [(.095, 0), (.095, .09), (.055, .09), (.055, .02), (0, .02)], k['head'], 20)
        lathe(part, on(a, b, HUB - .495), tuple(-q for q in TILT), [(.075, 0), (.075, .012), (.05, .012), (0, .012)], k['hole'], 18)            # holes for the tool, seen from the dash side
    hose(part, [on(.28, .30, HUB - .42), on(.16, .20, HUB - .26), on(.30, .04, HUB - .24), on(.44, .10, HUB - .24)], .02, k['hole'], 8, 20)        # horn wire
    # Back of the airbag: plate, inflator can, four pins with a groove, its yellow socket, horn contacts
    back = tuple(-q for q in TILT)
    block(bag, (-.78, -.56, HUB - .17), (.78, .26, HUB - .13), .02, k['head'])
    lathe(bag, on(0, -.16, HUB - .16), back, [(0, 0), (.33, 0), (.33, .05), (.25, .07), (.25, .11), (0, .11)], m['alum'], 40)
    for a, b in PINS:
        lathe(bag, on(a, b, HUB - .16), back, [(0, 0), (.075, 0), (.075, .03), (.042, .035), (.042, .09), (.03, .10), (.03, .125), (.042, .135), (.02, .17), (0, .17)], k['head'], 18)
    block(bag, (-.11, -.23, HUB - .30), (.11, -.09, HUB - .25), .02, m['yellow'])
    for s in (1, -1):
        block(bag, (s * .40 - .05, .08, HUB - .19), (s * .40 + .05, .20, HUB - .165), .01, m['copper'])


PLUG = -.78                                                                     # the yellow plug hangs this far below the middle of the column


def half_plug(part, t0, t1, m, k, male):
    """One half of the yellow two-wire airbag plug, along the column."""
    lo, hi = min(t0, t1), max(t0, t1)
    block(part, (-.32, PLUG - .15, lo), (.32, PLUG + .13, hi), .035, m['yellow'])
    for s in (1, -1):                                                           # finger ribs, and the ears of the shell
        block(part, (min(s * .31, s * .36), PLUG - .11, lo + .05), (max(s * .31, s * .36), PLUG + .09, hi - .05), .015, m['yellow'])
        for i in range(3):
            t = lo + (hi - lo) * (.3 + .2 * i)
            block(part, (min(s * .35, s * .375), PLUG - .09, t - .015), (max(s * .35, s * .375), PLUG + .07, t + .015), .005, m['yellow'])
    tip = t1 + (.05 if t1 > t0 else -.05)
    if male:                                                                    # gray insert with the two contacts
        block(part, (-.27, PLUG - .11, min(t1, tip) - .01), (.27, PLUG + .09, max(t1, tip) + .01), .02, m['steel'])
        for s in (1, -1):
            block(part, (s * .135 - .07, PLUG - .045, min(t1, tip) - .015), (s * .135 + .07, PLUG + .03, max(t1, tip) + .015), .004, k['hole'])
        block(part, (-.17, PLUG + .13, lo + .06), (.17, PLUG + .19, hi - .03), .02, m['yellow'])                         # hinged lock
        block(part, (-.09, PLUG + .185, lo + .12), (.09, PLUG + .24, hi + .10), .015, m['red'])                          # lock pin (CPA), pulled first


def two_wires(part, a, b, m, green):
    for s, mat in ((-.1, m['plastic_w']), (.1, green)):
        hose(part, [(a[0] + s * .3, a[1], a[2]), tuple((a[i] + b[i]) / 2 + (s if i == 0 else 0) for i in range(3)), (b[0] + s * 1.35, b[1], b[2])], .022, mat, 8, 10)


def airbag_coil(part, plug, sc, m, k):
    """Flat coil behind the wheel: one yellow lead to the airbag, a long one down the column to the yellow plug."""
    green, label = sc.mat('w_dgn', (.05, .32, .12, 1.0), 0, .45), sc.mat('coil_label', (.42, .62, .85, 1.0), 0, .6)
    lathe(part, on(0, 0, 5.78), TILT, [(.30, 0), (.53, 0), (.55, .03), (.55, .15), (.53, .18), (.30, .18)], k['hole'], 56)
    for i in range(14):                                                         # ribs around the housing
        a = TAU * i / 14
        block(part, (.55 * math.cos(a) - .022, .55 * math.sin(a) - .022, 5.80), (.55 * math.cos(a) + .022, .55 * math.sin(a) + .022, 5.94), .01, k['hole'])
    for s in (1, -1):                                                           # clips on the switch housing, and the tab at the top
        block(part, (min(s * .50, s * .62), -.16, 5.70), (max(s * .50, s * .62), .02, 5.88), .02, k['hole'])
    block(part, (-.07, .52, 5.74), (.07, .61, 5.88), .02, k['hole'])
    hub = sc.mat('coil_hub', (.72, .62, .12, 1.0), 0, .55)
    lathe(part, on(0, 0, 5.80), TILT, [(.13, 0), (.28, 0), (.28, .17), (.24, .19), (.24, .15), (.16, .15), (.16, .20), (.13, .20)], hub, 40)
    for a0, a1, mat in ((-20, 95, label), (100, 200, m['plastic_w']), (205, 250, label)):                 # printed ring: notice in blue, number in white
        for i in range(24):
            a, b = (math.radians(a0 + (a1 - a0) * i / 24), math.radians(a0 + (a1 - a0) * (i + 1) / 24))
            pos, nor, idx = part._buf(mat)
            n = len(pos) // 3
            for r, q in ((.33, a), (.50, a), (.50, b), (.33, b)):
                pos.extend(on(r * math.cos(q), r * math.sin(q), 5.963))
                nor.extend(TILT)
            idx.extend((n, n + 2, n + 1, n, n + 3, n + 2))
    hose(part, [on(.10, -.20, 5.96), on(.24, -.34, 6.02), on(.34, -.24, 6.12), on(.16, -.17, 6.19)], .035, m['yellow'], 12, 20)
    block(part, (-.09, -.22, 6.15), (.13, -.10, 6.215), .02, m['yellow'])
    hose(part, [on(.05, -.53, 5.86), on(.08, -.50, 5.5), on(.08, -.47, 5.0), on(.10, -.40, 4.1), on(.10, -.38, 3.5), on(.02, -.50, 2.95), on(0, PLUG + .02, 2.66)], .042, m['yellow'], 14, 50)
    lathe(part, on(0, PLUG + .02, 2.62), TILT, [(0, 0), (.05, 0), (.05, .06), (0, .06)], k['hole'], 14)
    two_wires(part, on(0, PLUG + .02, 2.64), on(0, PLUG, 2.34), m, green)
    block(part, (-.09, PLUG - .28, 2.74), (.09, PLUG - .27 + .02, 3.62), .004, m['yellow'])                              # caution tag
    block(part, (-.02, PLUG - .27, 2.70), (.02, PLUG + .04, 2.76), .01, m['yellow'])
    for t0, t1 in ((2.98, 3.18), (3.24, 3.58)):
        block(part, (-.07, PLUG - .286, t0), (.07, PLUG - .25, t1), .003, k['hole'])
    for t in (4.3, 3.5):                                                        # ties that hold it to the column
        lathe(part, on(0, 0, t), TILT, [(.27, 0), (.285, 0), (.285, .05), (.27, .05)], k['hole'], 28)
    half_plug(plug, 2.36, 1.96, m, k, True)


def harness_plug(part, sc, m):
    """The half on the dash side stays with the truck's own yellow harness."""
    k = paints(sc)
    half_plug(part, 1.52, 1.90, m, k, False)
    two_wires(part, on(0, PLUG, 1.34), on(0, PLUG, 1.54), m, sc.mat('w_dgn', (.05, .32, .12, 1.0), 0, .45))


def column(part, m, k, variant):
    tube = lambda t0, t1, r, mat, n=32: lathe(part, on(0, 0, 0), TILT, [(0, t0), (r, t0), (r, t1), (0, t1)], mat, n)
    tube(-.34, .02, .20, k['rubber'])                                           # lower bearing
    tube(0, 4.1, .27, k['tube'])
    tube(1.25, 2.25, .31, k['tube'])
    block(part, (-.17, -.33, 1.45), (.17, -.305, 2.1), .01, k['mark'])           # label
    # Firewall flange: one ear on each side
    lathe(part, on(0, 0, 0), TILT, [(.27, 0), (.42, 0), (.42, .05), (.27, .05)], k['tube'], 32)
    for s in (1, -1):
        block(part, (min(s * .30, s * .78), -.17, 0), (max(s * .30, s * .78), .17, .05), .02, k['tube'])
    # Dash bracket: crosses over the tube, an open slot in each ear
    block(part, (-.46, .27, 2.28), (.46, .36, 2.72), .03, k['tube'])
    for s in (1, -1):
        for a0, a1, t0, t1 in ((.42, .56, 2.25, 2.78), (.72, .86, 2.25, 2.78), (.42, .86, 2.25, 2.42)):
            block(part, (min(s * a0, s * a1), .30, t0), (max(s * a0, s * a1), .36, t1), .02, k['tube'])
        block(part, (min(s * .24, s * .46), .05, 2.35), (max(s * .24, s * .46), .33, 2.65), .03, k['tube'])

    # Inside the covers: the head with the shaft, and the lock module on the key side
    block(part, (-.40, -.42, 4.72), (.40, .44, 5.44), .05, m['alum'])
    block(part, (-.62, -.24, 4.80), (-.38, .46, 5.48), .04, m['alum'])
    tube(4.0, 4.8, .30, m['alum'])
    for a, b in ((-.50, .36), (-.50, -.14), (.30, .36)):
        lathe(part, on(a, b, 5.44), TILT, [(.05, 0), (.045, .03), (0, .03)], k['head'], 14)
    tube(5.44, 6.12, .115, k['head'], 24)                                       # end of the steering shaft
    lathe(part, on(0, 0, 6.12), TILT, [(.085, 0), (.085, .16), (.07, .18), (0, .18)], k['head'], 20)
    block(part, (-.09, .44, 5.10), (.09, .58, 5.30), .03, k['hole'])            # stem of the hazard button
    block(part, (-.80, .02, 4.62), (-.66, .40, 4.92), .05, k['rubber'])          # boot and shift lever
    hose(part, [on(-.72, .2, 4.78), on(-1.10, .28, 4.82), on(-1.38, .52, 4.93), on(-1.58, .82, 5.10), on(-1.98, 1.04, 5.30)], .065, m['trim'], 14, 24)
    hose(part, [on(-1.80, .95, 5.22), on(-2.1, 1.10, 5.36), on(-2.42, 1.26, 5.50)], lambda t: .10 + .035 * t, m['trim'], 18, 14)


def covers(upper, lower, screws, m, k):
    """Two thin shells. They meet at the height of the levers; the front is open and the airbag coil fills it."""
    def size(t):                                                                # half width and half height along the column
        n, f = ease((t - 4.25) / .40), math.sqrt(max(0.0, 1 - max(0.0, (t - 5.80) / .12) ** 2))
        return (.46 + .32 * n) - .07 * (1 - f), (.42 + .24 * n) - .07 * (1 - f)

    def skin(way, thick):
        def f(u, t):                                                            # u: once around, half for each cover
            w, h = size(t)
            w, h, c, q = w - thick, h - thick, math.cos(u), math.sin(u)
            r = ((c / w) ** 6 + (q / h) ** 6) ** (-1 / 6)                       # box with round corners
            return on(r * c, way * r * q, t)
        return f
    us = [math.pi * i / 60 for i in range(61)]
    for part, way in ((upper, 1), (lower, -1)):
        out = lambda p, s=1: (lambda q: tuple(s * c for c in (q[0], UP[1] * q[1], UP[2] * q[1])))(local(*p))
        sheet(part, us, 3.72, 5.92, 44, skin(way, 0), m['trim'], out=out)
        sheet(part, us, 3.72, 5.92, 22, skin(way, .05), m['trim'], out=lambda p, g=out: g(p, -1))
        def front(u, r, f=skin(way, 0)):                                        # from the front edge in to the round opening
            x, y, _ = local(*f(u, 5.92))
            d = math.hypot(x, y)
            return on(x + (x / d * .59 - x) * r, y + (y / d * .59 - y) * r, 5.92)
        sheet(part, us, 0, 1, 3, front, m['trim'], out=lambda p: TILT)
        sheet(part, us, 0, 1, 1, lambda u, r, g=skin(way, 0), h=skin(way, .05): tuple(a + (b - a) * r for a, b in zip(g(u, 3.72), h(u, 3.72))), m['trim'], out=lambda p: tuple(-c for c in TILT))
        for u in (0, math.pi):                                                  # the two long edges, a hair apart: the seam
            sheet(part, span(3.72, 5.92, .1), 0, 1, 1, lambda t, r, g=skin(way, 0), h=skin(way, .05), u=u: (lambda q: (q[0], q[1] + way * .008 * UP[1], q[2] + way * .008 * UP[2]))(tuple(a + (b - a) * r for a, b in zip(g(u, t), h(u, t)))),
                  m['trim'], out=lambda p, w=way: tuple(-w * c for c in UP))
    block(upper, (-.10, .62, 5.08), (.10, .74, 5.32), .03, m['red'])             # hazard button
    down = tuple(-q for q in UP)
    for a, t in ((.42, 5.50), (-.42, 5.50)):
        lathe(lower, on(a, -.655, t), down, [(.10, 0), (.10, .015), (.07, .015), (.07, .002)], k['hole'], 18)
        lathe(screws, on(a, -.655, t), down, [(.065, 0), (.06, .03), (.03, .03), (.03, .01), (0, .01)], k['head'], 18)
        lathe(screws, on(a, -.655, t), UP, [(.03, 0), (.03, .34), (0, .36)], k['head'], 10)


def lock_cylinder(part, m, k):
    lathe(part, on(-.58, .12, 5.35), (-1, 0, 0), [(0, 0), (.10, 0), (.10, .14), (.17, .14), (.17, .30), (.14, .32), (0, .32)], m['trim'], 28)
    lathe(part, on(-.89, .12, 5.35), (-1, 0, 0), [(.12, 0), (.12, .02), (0, .02)], m['chrome'], 24)
    block(part, (-1.04, .10, 5.24), (-.90, .14, 5.46), .01, m['chrome'])


def tilt_lever(part, m):
    hose(part, [on(.60, -.25, 5.10), on(1.0, -.33, 5.20), on(1.28, -.38, 5.28)], lambda t: .045 + .035 * t, m['trim'], 14, 12)


def lock_plate(part, m, k):
    """Under the airbag coil, from the driver down: wave washer, snap ring, slotted lock plate, cancel cam with the horn pin, spring."""
    ring = lambda t, r0, r1, h, mat, n=36, wave=None: lathe(part, on(0, 0, t), TILT, [(r0, 0), (r1, 0), (r1, h), (r0, h)], mat, n, wave)
    ring(5.735, .14, .24, .02, k['head'])
    ring(5.700, .11, .16, .025, k['hole'])
    ring(5.64, .11, .42, .05, k['tube'], 96, lambda a: 1 - .07 * (math.cos(16 * a) > .35))
    ring(5.55, .12, .27, .08, m['plastic_w'])
    lathe(part, on(.18, -.12, 5.62), TILT, [(.035, 0), (.035, .16), (0, .17)], m['copper'], 12)                 # horn pin
    for i in range(3):
        ring(5.46 + .03 * i, .18, .21, .014, k['head'], 28)


def switches(part, screws, m, k, variant):
    block(part, (.42, -.34, 4.86), (.66, .40, 5.50), .04, k['rubber'])           # body of the switch, under the covers
    block(part, (.10, .44, 5.22), (.62, .50, 5.46), .02, k['rubber'])            # arm over the head, to the cancel cam
    for p, way in ((on(.56, .30, 5.50), TILT), (on(.26, .50, 5.34), UP)):
        lathe(screws, p, way, [(.065, 0), (.06, .035), (.03, .035), (.03, .01), (0, .01)], k['head'], 18)
        lathe(screws, p, tuple(-q for q in way), [(.03, 0), (.03, .28), (0, .30)], k['head'], 10)
    hose(part, [on(.54, -.30, 4.92), on(.40, -.44, 4.60), on(.24, -.42, 4.10), on(.20, -.40, 3.50), on(.20, -.42, 3.20)], .075, k['rubber'], 14, 24)   # its harness, strapped to the column
    for i, mat in ((0, m['steel']), (1, k['rubber'])):                          # one gray and one black plug
        block(part, (.05 + .19 * i, -.56, 2.98), (.20 + .19 * i, -.32, 3.22), .02, mat)
    hose(part, [on(.64, .08, 5.34), on(1.2, .17, 5.42), on(2.05, .32, 5.55)], lambda t: .085 + .03 * t, m['trim'], 18, 20)
    block(part, (1.45, .31, 5.38), (1.72, .41, 5.60), .03, k['rubber'])          # washer button
    for a in (1.28, 1.86):
        block(part, (a, .30, 5.40), (a + .05, .395, 5.58), .004, k['mark'])
    if variant == 'ext':
        block(part, (1.92, .39, 5.48), (2.04, .46, 5.64), .02, k['rubber'])      # cruise switch


def fasteners(new, k):
    """The two dash nuts and the two firewall bolts, each a part of its own so that a step can point at them."""
    nuts, bolts = new('column_nuts'), new('column_base_bolts')
    down = tuple(-q for q in UP)
    for s in (1, -1):
        lathe(nuts, on(s * .64, .60, 2.55), down, [(0, 0), (.055, 0), (.055, .50), (0, .50)], k['head'], 14)
        lathe(nuts, on(s * .64, .30, 2.55), down, [(.17, 0), (.17, .03), (.13, .05)], k['head'], 24)
        lathe(nuts, on(s * .64, .28, 2.55), down, [(.115, 0), (.115, .12), (.06, .13)], k['head'], 6)
        screw(bolts, on(s * .60, 0, .05), TILT, .085, k)


# ---- Bezel, gauges and controls ----

def flat(z):
    return lambda u, v, back=0.0: (u, v, z + back)


REAR = lambda p: (0, 0, -1)
arch = lambda x: 7.95 + 1.13 * max(0.0, 1 - abs((x - MID) / .98) ** 2.8) ** (1 / 2.8)
sill = lambda x: 8.74 + .50 * math.exp(-((x - MID) / .72) ** 4)
LENS = (2.06, 5.04)                                                             # gauge window, left and right


def bezel(part, mat, z=FACE, vents=None):
    """One frame: switch pod on the left, gauge hood over the column, radio pod on the right."""
    f = flat(z)
    for outer, hole in (((5.12, 6.85, 9.46, 10.28), (5.27, 6.60, 9.57, 10.13, .07)), ((5.12, 6.85, 7.95, 9.46), (5.28, 6.50, 8.26, 9.36, .07)),
                        ((1.06, 1.94, 9.50, 10.28), (1.16, 1.60, 9.62, 10.13, .05)), ((-.25, 1.06, 9.50, 10.28), (-.17, .98, 9.60, 10.13, .07)),
                        ((-1.62, -.25, 9.50, 10.28), (-1.44, -.33, 9.60, 10.13, .07)), ((-1.62, 1.94, 7.95, 9.50), (-1.32, 1.66, 8.24, 9.42, .07))):
        framed(part, outer, hole, f, mat, mat, .22, REAR)
    xs = span(1.94, 5.12, .06)
    sheet(part, xs, arch, sill, 2, lambda x, y: (x, y, z), mat, out=REAR)
    sheet(part, xs, 0, 1, 3, lambda x, t: (x, sill(x), z + .55 * t), mat, out=lambda p: (0, 1, 0))
    sheet(part, [x for x in xs if abs(x - MID) < .985], 0, 1, 2, lambda x, t: (x, arch(x), z + .35 * t), mat, out=lambda p: (0, -1, 0))
    for x, way in ((LENS[0], 1), (LENS[1], -1)):                                 # cheeks beside the gauges
        sheet(part, [0, .5, 1], 0, 1, 3, lambda u, t, x=x: (x + way * .0 * u, 8.74 + 1.36 * t, z - .16 * t + (.55 + .16 * t) * u), mat, out=lambda p, w=way: (w, 0, 0))
    soft(part, (1.94, 10.08, z - .20), (5.12, 10.30, z + .55), .07, mat)         # hood
    soft(part, (1.94, 8.74, z - .02), (LENS[0], 10.2, z + .3), .01, mat)
    soft(part, (LENS[1], 8.74, z - .02), (5.12, 10.2, z + .3), .01, mat)
    for lo, hi in (((5.12, 10.24, z), (6.88, 10.32, z + .42)), ((-1.65, 10.24, z), (1.94, 10.32, z + .42)), ((6.82, 7.93, z), (6.90, 10.30, z + .42)),
                   ((-1.67, 7.93, z), (-1.59, 10.30, z + .42)), ((4.66, 7.91, z), (6.88, 7.99, z + .30)), ((-1.65, 7.91, z), (2.74, 7.99, z + .30))):
        soft(part, lo, hi, .04, mat)                                            # its edges go back to the dash


def vent(part, x0, x1, y0, y1, z, mat, k):
    filled(part, (x0, x1, y0, y1, .05), flat(z + .20), k['hole'], out=REAR)
    for i in range(1, 5):
        y = y0 + (y1 - y0) * i / 5
        soft(part, (x0, y - .018, z + .02), (x1, y + .018, z + .14), .012, mat)
    for i in range(1, 6):
        x = x0 + (x1 - x0) * i / 6
        soft(part, (x - .014, y0, z + .09), (x + .014, y1, z + .18), .008, mat)
    soft(part, ((x0 + x1) / 2 - .05, (y0 + y1) / 2 - .05, z), ((x0 + x1) / 2 + .05, (y0 + y1) / 2 + .05, z + .1), .02, mat)


def gauges(part, m, k):
    z = FACE + .50
    soft(part, (1.9, 8.55, z), (5.2, 10.2, z + .35), .05, m['trim'])
    filled(part, (LENS[0], LENS[1], 8.72, 10.1, .05), flat(z - .012), k['face'], out=REAR)
    for cx, cy, r, n, big, at in ((4.16, 9.64, .40, 17, 2, .12), (3.20, 9.64, .40, 15, 2, .08), (4.80, 9.80, .19, 5, 2, .6), (4.80, 9.30, .19, 5, 2, .5),
                                  (2.52, 9.80, .19, 5, 2, .45), (2.52, 9.30, .19, 5, 2, .55)):
        # Seen by the driver, left is +x: angles run clockwise from lower left
        turn = lambda t: math.radians(225 - 270 * t)
        for i in range(n):
            a = turn(i / (n - 1))
            c, s, r0, w = math.cos(a), math.sin(a), r * (.78 if i % big == 0 else .88), .011 if i % big == 0 else .006
            p = lambda q, e: (cx - c * q + s * e, cy + s * q + c * e, z - .035)
            hose(part, [p(r0, 0), p(r, 0)], w, k['mark'], 4, 1)
        a = turn(at)
        hose(part, [(cx, cy, z - .05), (cx - math.cos(a) * r * .4, cy + math.sin(a) * r * .4, z - .05), (cx - math.cos(a) * r * .8, cy + math.sin(a) * r * .8, z - .05)], .012, k['needle'], 6, 4)
        lathe(part, (cx, cy, z), (0, 0, -1), [(r * .14, 0), (r * .13, .07), (0, .07)], k['hole'], 20)


def knob(part, x, y, r, m, k):
    lathe(part, (x, y, FACE + .03), (0, 0, -1), [(r, 0), (r * .96, .05), (r * .9, .06)], k['rubber'], 32)
    lathe(part, (x, y, FACE + .03), (0, 0, -1), [(r * .8, .05), (r * .72, .17), (0, .18)], m['trim'], 32, lambda a: 1 + .03 * math.cos(16 * a))
    soft(part, (x - .012, y + r * .1, FACE - .17), (x + .012, y + r * .7, FACE - .14), .004, k['mark'])


def heater_control(part, m, k):
    """Upright panel right of the radio, two big knobs: temperature above, air outlets below."""
    soft(part, (-1.38, 8.19, FACE + .06), (-.345, 9.47, FACE + .75), .03, m['trim'])
    for y in (9.08, 8.58):
        knob(part, -.72, y, .21, m, k)
    for i in range(13):                                                         # blue to red around the upper knob
        a = math.radians(200 - 220 * i / 12)
        soft(part, (-.72 - .27 * math.cos(a) - .022, 9.08 + .27 * math.sin(a) - .022, FACE + .025), (-.72 - .27 * math.cos(a) + .022, 9.08 + .27 * math.sin(a) + .022, FACE + .045), .004,
             m['blue'] if i < 6 else m['red'])
    soft(part, (-1.20, 8.62, FACE), (-1.10, 9.02, FACE + .05), .02, k['hole'])    # fan speed slide
    soft(part, (-1.23, 8.86, FACE - .07), (-1.07, 8.94, FACE + .03), .02, m['trim'])


def radio(part, m, k, variant):
    """Double height radio in a kit frame: Kinger has buttons and a disc slot, Queenie a touch screen."""
    framed(part, (-.335, 1.72, 8.19, 9.47), (-.20, 1.56, 8.33, 9.32, .03), flat(FACE + .05), m['trim'], k['hole'], .12, REAR)
    soft(part, (-.19, 8.34, FACE - .02), (1.55, 9.31, FACE + 1.15), .03, m['trim'])
    z = FACE - .035
    if variant == 'reg':
        soft(part, (-.14, 8.46, z), (1.50, 9.27, FACE), .02, k['glass'])
        for i in range(6):
            soft(part, (.10 + i * .2, 8.375, z), (.22 + i * .2, 8.42, FACE), .01, k['mark'])
        return
    soft(part, (-.08, 9.18, z), (1.44, 9.215, FACE), .005, k['hole'])            # disc slot
    soft(part, (-.10, 8.82, z), (1.02, 9.10, FACE), .02, k['glass'])
    lathe(part, (1.28, 8.90, FACE), (0, 0, -1), [(.19, 0), (.18, .14), (.15, .16), (0, .16)], k['rubber'], 36, lambda a: 1 + .02 * math.cos(20 * a))
    for i in range(6):
        soft(part, (-.10 + i * .19, 8.60, z - .01), (.05 + i * .19, 8.72, FACE), .02, k['rubber'])
    for i in range(4):
        soft(part, (-.10 + i * .28, 8.41, z - .01), (.13 + i * .28, 8.53, FACE), .02, k['rubber'])


def lamp_switch(part, sc, m):
    k = paints(sc)
    if part.name == 'headlamp_switch':                                          # drawn in the bezel too: it stays in there when the bezel comes out
        part.prims.clear()
    soft(part, (5.22, 8.20, FACE + .06), (6.56, 9.42, FACE + .70), .04, m['trim'])
    for x0, x1, y0, y1 in ((5.92, 6.40, 9.06, 9.28), (5.92, 6.40, 8.78, 9.00), (5.92, 6.40, 8.36, 8.66), (5.38, 5.84, 8.36, 8.66)):
        soft(part, (x0, y0, FACE - .03), (x1, y1, FACE + .08), .04, k['rubber'])
        soft(part, (x0 + .12, (y0 + y1) / 2 - .012, FACE - .036), (x0 + .24, (y0 + y1) / 2 + .012, FACE), .004, k['mark'])
    soft(part, (5.52, 8.80, FACE), (5.72, 9.26, FACE + .06), .03, k['hole'])      # dimmer wheel
    lathe(part, (5.56, 9.03, FACE + .12), (1, 0, 0), [(0, 0), (.19, 0), (.19, .12), (0, .12)], k['rubber'], 28)


# ---- Panels ----

KNEE = [(7.95, -7.78), (7.70, -7.93), (7.25, -7.96), (6.85, -7.78), (6.50, -7.45), (6.38, -7.30)]


def knee_z(y):
    for (a, p), (b, q) in zip(KNEE, KNEE[1:]):
        if y >= b:
            return p + (q - p) * (a - y) / (a - b)
    return KNEE[-1][1]


def knee_panel(part, screws, m, k):
    mat = m['interior']
    step = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
    top = lambda x: 7.90 - .26 * step(abs(x - MID), 1.16, .96)                     # lower below the column
    bulge = lambda x, y: -.10 * math.exp(-((x - MID) / .9) ** 4) * math.exp(-((y - 7.2) / .35) ** 2)
    f = lambda x, t: (lambda y: (x, y, knee_z(y) + bulge(x, y)))(top(x) + (6.38 - top(x)) * t)
    sheet(part, sorted(set(span(.36, 7.32, .12) + [7.32])), 0, 1, 14, f, mat, out=lambda p: (0, .2, -1))
    sheet(part, span(-1.34, .36, .17), 0, 1, 8, lambda x, t: (x, 7.20 - .82 * t, knee_z(7.20 - .82 * t)), mat, out=lambda p: (0, 0, -1))
    vent(part, 3.02, 4.30, 6.98, 7.26, knee_z(7.1) - .22, m['trim'], k)
    framed(part, (2.94, 4.38, 6.90, 7.34), (3.02, 4.30, 6.98, 7.26, .05), flat(knee_z(7.1) - .22), m['trim'], m['trim'], .2, REAR)
    # Shelf with the lighter and two outlets
    soft(part, (-1.34, 7.18, -7.72), (.36, 7.24, -7.0), .02, mat)
    soft(part, (-1.34, 7.20, -7.05), (.36, 7.90, -6.98), .02, mat)
    for x in (-1.36, .33):
        soft(part, (x, 7.18, -7.85), (x + .06, 7.90, -6.98), .02, mat)
    for x in (-.78, .0):
        soft(part, (x - .36, 6.72, knee_z(6.95) - .06), (x + .36, 7.17, knee_z(6.95) + .2), .05, m['trim'])
    lathe(part, (-.40, 7.24, -7.35), 'y', [(.12, 0), (.10, .12), (.13, .16), (.13, .24), (0, .25)], m['chrome'], 24)
    soft(part, (-1.34, 6.34, -7.36), (7.32, 6.40, -7.05), .02, mat)               # lip for the small screws of the lower panel
    for x in (5.15, 2.18):                                                      # T30 beside the column, and the hidden one at the right end
        y = 7.52
        lathe(part, (x, y, knee_z(y) - .005), (0, 0, -1), [(.15, 0), (.15, .015), (.11, .015), (.11, 0)], k['hole'], 24)
        screw(screws, (x, y, knee_z(y)), (0, 0, -1), .075, k, 0)
    screw(screws, (-1.10, 7.78, -7.05), (0, 0, -1), .075, k, 0)
    for x in (6.40, 4.80, 2.80, 1.70, -.45):
        screw(screws, (x, 6.34, -7.20), (0, -1, 0), .06, k)


LONG, EDGE = 3.3, 10.34                                                         # the dash top is mapped from its rear edge, 0, to the glass, LONG
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, t)))
recess = lambda x: .42 * ease((-1.72 - x) / .55)                                # the passenger side stands back from the radio


def top(x, v, up=0.0):
    _, fy, fz = glass_foot(min(1.0, abs(x) / 7.36))
    z0 = -7.56 + recess(x)
    z = z0 + (fz - .14 - z0) * v / LONG
    t = min(1, max(0, (z + 5.9) / (fz - .06 + 5.9)))
    y = 10.62 + (min(10.66, fy - .16) - 10.62) * t
    roll = max(0.0, 1 - (z - z0) / .36)
    y -= .29 * (1 - math.sqrt(max(0.0, 1 - roll * roll)))
    return x, y + (EDGE - y) * min(1.0, max(0, (abs(x) - 7.0) / .45)) ** 2 + up, z


SKY = lambda p: (0, 1, 0)
COVER = (4.62, 6.92, .42, 2.44, .24)                                            # speaker cover on the map: x from and to, way to the glass from and to


def dash_top(part, m, k):
    pad = m['trim']
    sheet(part, span(-7.45, 7.45, .18), 0, .34, 8, top, pad, out=lambda p: (0, 1, -.3))
    sheet(part, span(-7.45, 7.45, .18), 2.95, LONG, 2, top, pad, out=SKY)
    sheet(part, span(-4.40, 4.40, .2), .34, 2.30, 5, top, pad, out=SKY)
    for u0, u1 in ((-4.40, -2.80), (2.80, 4.40), (-.08, .08)):
        sheet(part, span(u0, u1, .2), 2.30, 2.95, 3, top, pad, out=SKY)
    for s in (1, -1):
        hole = (min(s * .16, s * 2.72), max(s * .16, s * 2.72), 2.36, 2.88, .06)  # windshield outlets
        framed(part, (min(s * .08, s * 2.80), max(s * .08, s * 2.80), 2.30, 2.95), hole, top, pad, k['hole'], -.12, SKY)
        filled(part, hole, lambda u, v, b=0.0: top(u, v, -.10), k['hole'], out=SKY)
        for i in range(1, 5):
            v = 2.36 + .52 * i / 5
            hose(part, [top(s * (.16 + 2.56 * j / 8), v, -.02) for j in range(9)], .020, pad, 6, 24)
        for i in range(1, 15):
            x = s * (.16 + 2.56 * i / 15)
            hose(part, [top(x, 2.36, -.03), top(x, 2.62, -.03), top(x, 2.88, -.03)], .016, pad, 6, 3)
        u0, u1, v0, v1, r = COVER                                               # speaker opening with its tray
        hole = (min(s * u0, s * u1), max(s * u0, s * u1), v0, v1, r)
        framed(part, (min(s * 4.40, s * 7.10), max(s * 4.40, s * 7.10), .34, 2.95), hole, lambda u, v, b=0.0: top(u, v, -b), pad, pad, .34, SKY)
        filled(part, hole, lambda u, v, b=0.0: top(u, v, -.33), k['hole'], out=SKY)
        sheet(part, span(min(s * 7.10, s * 7.45), max(s * 7.10, s * 7.45), .09), .34, 2.95, 5, top, pad, out=SKY)
        for x, v in ((5.02, .62), (6.52, .62)):                                 # posts for its two screws
            p = top(s * x, v, -.33)
            lathe(part, p, 'y', [(.12, 0), (.09, .24), (.05, .24), (.05, .1), (0, .1)], k['hole'], 16)


def speaker_cover(part, screws, m, k):
    """Driver side; the other one is its mirror image. Fine mesh, bent once, two screws on the edge toward the driver."""
    u0, u1, v0, v1, r = COVER
    bend = lambda u, v, b=0.0: top(u, v, .015 + b + .045 * math.exp(-((v - 1.25) / .35) ** 2))
    rim = (u0 + .012, u1 - .012, v0 + .012, v1 - .012, r)
    inner = (u0 + .13, u1 - .13, v0 + .13, v1 - .13, r - .08)
    framed(part, rim[:4], inner, lambda u, v, b=0.0: bend(u, v, .02 - b), m['trim'], m['trim'], .02, SKY)
    filled(part, inner, bend, m['trim'], out=SKY)
    filled(part, rim, lambda u, v, b=0.0: bend(u, v, -.03), k['hole'], out=lambda p: (0, -1, 0))     # underside, with the two clips
    for x in (5.0, 6.5):
        p = bend(x, 2.1, -.03)
        soft(part, (p[0] - .05, p[1] - .22, p[2] - .03), (p[0] + .05, p[1], p[2] + .03), .015, k['hole'])
    for x0, z0, x1, z1 in ((rim[0], v0 + r, rim[0], v1 - r), (rim[1], v0 + r, rim[1], v1 - r), (u0 + r, rim[2], u1 - r, rim[2]), (u0 + r, rim[3], u1 - r, rim[3])):       # edge turned down into the dash
        way = lambda p, d=(x0 - x1 and (0, 0, -1 if z0 < 1 else 1) or (-1 if x0 < 5 else 1, 0, 0)): d
        sheet(part, [i / 8 for i in range(9)], 0, 1, 2, lambda t, h: bend(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, .02 - .16 * h), m['trim'], out=way)
    pos, nor, idx = part._buf(k['hole'])
    nx, nv = 44, 36
    for i in range(nx):                                                         # holes of the mesh, every other row set over by half
        for j in range(nv):
            u, v = inner[0] + .05 + (inner[1] - inner[0] - .1) * (i + .25 + .5 * (j % 2)) / nx, inner[2] + .05 + (inner[3] - inner[2] - .1) * (j + .5) / nv
            if math.hypot(max(0, abs(u - (u0 + u1) / 2) - (inner[1] - inner[0]) / 2 + .22), max(0, abs(v - (v0 + v1) / 2) - (inner[3] - inner[2]) / 2 + .22)) > .18 or min(math.hypot(u - x, v - .62) for x in (5.02, 6.52)) < .13:
                continue
            n = len(pos) // 3
            for a, b in ((-.016, 0), (0, .016), (.016, 0), (0, -.016)):
                pos.extend(bend(u + a, v + b, .004))
                nor.extend((0, 1, 0))
            idx.extend((n, n + 1, n + 2, n, n + 2, n + 3))
    for x in (5.02, 6.52):
        p = bend(x, .62)
        lathe(part, p, 'y', [(.12, 0), (.12, .012), (.085, .012), (.085, .002)], k['hole'], 24)
        screw(screws, p, (0, 1, 0), .055, k, 0)


def glove_door(part, m, k):
    """Large door of the glove box. The passenger air vent sits in its upper outer corner."""
    skin, pad = m['interior'], m['trim']
    f = lambda u, v, back=0.0: dash_face(u, v, back - .05 - .03 * math.cos((v - 8.8) / 1.35 * math.pi / 2))
    x0, x1, y0, y1 = -6.98, -2.12, 7.62, 10.14
    hole = (-6.72, -5.56, 9.14, 9.80, .07)
    framed(part, (x0, -5.44, 9.02, y1), hole, f, skin, pad, .2, REAR)
    sheet(part, span(-5.44, x1, .2), 9.02, y1, 7, f, skin, out=REAR)
    sheet(part, span(x0, x1, .2), y0, 9.02, 9, f, skin, out=REAR)
    ahead = lambda u, v: f(u, v, .08)                                           # inner side
    sheet(part, span(x0, x1, .3), y0, 9.02, 6, ahead, pad, out=lambda p: (0, 0, 1))
    sheet(part, span(-5.44, x1, .3), 9.02, y1, 4, ahead, pad, out=lambda p: (0, 0, 1))
    framed(part, (hole[0] - .05, hole[1] + .05, hole[2] - .05, hole[3] + .05), hole, lambda u, v, b=0.0: f(u, v, b - .025), pad, pad, .05, REAR)
    vent(part, *hole[:4], dash_face(-6.2, 9.4)[2] - .05, pad, k)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):              # rounded edge
        hose(part, [f(a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8, .03) for i in range(9)], .045, skin, 10, 24)


PROFILE = [(EDGE, -7.56), (9.9, -7.74), (9.2, -7.78), (8.5, -7.80), (7.9, -7.76), (7.3, -7.62), (6.75, -7.30)]


def dash_face(x, y, back=0.0):
    z = PROFILE[-1][1]
    for (a, p), (b, q) in zip(PROFILE, PROFILE[1:]):
        if y >= b:
            z = p + (q - p) * (a - y) / (a - b)
            break
    return x, y, z + recess(x) + back


def dashboard(part, m, k):
    """Top pad, passenger side, and the steel behind them."""
    skin, pad = m['interior'], m['trim']
    dash_top(part, m, k)
    face = dash_face
    toe = (-3.72, -2.42, 7.02, 7.34, .05)                                       # small outlet under the glove box door
    sheet(part, span(-7.45, -1.66, .12), EDGE, 7.42, 18, face, skin, out=REAR)
    sheet(part, span(-7.45, -3.80, .3), 7.42, 6.75, 6, face, skin, out=REAR)
    sheet(part, span(-2.34, -1.66, .12), 7.42, 6.75, 6, face, skin, out=REAR)
    sheet(part, span(-3.80, -2.34, .2), 6.94, 6.75, 2, face, skin, out=REAR)
    framed(part, (-3.80, -2.34, 6.94, 7.42), toe, face, skin, pad, .2, REAR)
    filled(part, toe, lambda u, v, b=0.0: face(u, v, .18), k['hole'], out=REAR)
    for i in range(1, 4):
        y = 7.02 + .08 * i
        hose(part, [face(-3.72, y, .04), face(-3.07, y, .04), face(-2.42, y, .04)], .018, pad, 8, 4)
    sheet(part, [6.88, 7.15, 7.45], EDGE, 6.75, 16, face, skin, out=REAR)
    for x, way in ((-7.45, -1), (7.45, 1)):
        back = lambda u, y, x=x: (x, y, face(x, y)[2] + (-4.9 - face(x, y)[2]) * u)
        if way > 0:
            import boxes
            boxes.dash_end(part, skin, pad)
        else:
            sheet(part, [0, .5, 1], EDGE, 6.75, 12, back, skin, out=lambda p, w=way: (w, 0, 0))
        z = face(x, 9.7)[2] + .55
        soft(part, (x - .01, 9.40, z), (x + way * .03, 10.0, z + .42), .01, pad)  # side window outlet, on the end of the dash
        for i in range(5):
            soft(part, (x + way * .02, 9.47 + .10 * i, z + .05), (x + way * .045, 9.52 + .10 * i, z + .37), .006, k['hole'])
    # Steel beam behind the dash, and the arms that hold the two studs of the column
    hose(part, [(-7.3, 9.30, -4.95), (0, 9.30, -4.95), (7.3, 9.30, -4.95)], .16, k['tube'], 18, 6)
    for s in (1, -1):
        p, q = on(s * .64, .55, 2.55), on(s * .64, .42, 2.55)
        hose(part, [(p[0], 9.25, -5.0), (p[0], 9.12, -5.5), p], .07, k['tube'], 12, 12)
        lathe(part, q, UP, [(.20, 0), (.20, .07), (0, .07)], k['tube'], 24)


def dash_speaker(part, m, variant):
    """Under the cover: 4x6 oval in Kinger's empty opening, 4 3/4 inch round in Queenie."""
    _, y, z = top(5.77, 1.45, -.27)
    a, b = (.74, .50) if variant == 'ext' else (.60, .60)
    oval(part, lambda p, q, h: (5.77 + p, y + h, z + q), a, b, m, (0, 1, 0))


def follow_column(sc):
    """Wires on the column: down onto it, fading out away from it."""
    for part in sc.parts:
        if part.name.startswith('wire_') or part.name == 'conn_c206':
            for pos, _, _ in part.prims.values():
                for i in range(0, len(pos), 3):
                    x, y, z = pos[i:i + 3]
                    w = min(1, max(0, (1.3 - abs(x - MID)) / .5)) * min(1, max(0, (-6.9 - z) / 1.2)) * min(1, max(0, (11 - y) / .8))
                    pos[i + 1] = y - .36 * w
                    if 2 < x < 5.1 and 8.6 < y < 10.2 and -7.6 < z < -6.85 and part.name in ('wire_loom_dash', 'wire_cluster_illum', 'wire_brake_warn', 'wire_charge_lamp'):
                        pos[i + 2] = -6.85                                      # stays behind the gauges


def fill(sc, m, variant, new):
    k = paints(sc)
    steering_wheel(new('steering_wheel'), new('airbag_module'), new('steering_wheel_nut'), m, k)
    airbag_coil(new('airbag_coil'), new('airbag_cpa_connector'), sc, m, k)
    column(new('steering_column'), m, k, variant)
    covers(new('column_cover_upper'), new('column_cover_lower'), new('column_cover_screws'), m, k)
    lock_cylinder(new('lock_cylinder'), m, k)
    lock_plate(new('shaft_lock_plate'), m, k)
    if variant == 'ext':                                                        # Queenie's column is fixed
        tilt_lever(new('tilt_lever'), m)
    switches(new('multifunction_switch'), new('switch_screws'), m, k, variant)
    fasteners(new, k)
    for q in sc.parts:                                                          # on the tube, ahead of the dash bracket
        if q.name == 'ignition_switch':
            shift(q, .72)
    a = new('dash_bezel')
    bezel(a, m['interior'])
    for box_ in ((5.27, 6.60, 9.57, 10.13), (-.17, .98, 9.60, 10.13), (-1.44, -.33, 9.60, 10.13)):
        vent(a, *box_, FACE, m['trim'], k)
    filled(a, (1.16, 1.60, 9.62, 10.13, .05), flat(FACE + .05), m['trim'], out=REAR)
    lamp_switch(a, sc, m)
    a = new('bezel_screws')
    for x in (4.72, 2.38):                                                      # two above the gauges
        screw(a, (x, 10.19, FACE - .20), (0, 0, -1), .05, k, 0)
    for x in (5.95, -.48):                                                      # one under the switch side, one above the ashtray
        screw(a, (x, 7.91, FACE + .15), (0, -1, 0), .06, k)
    gauges(new('instrument_cluster'), m, k)
    heater_control(new('heater_control'), m, k)
    radio(new('radio_unit'), m, k, variant)
    knee_panel(new('knee_panel'), new('knee_screws'), m, k)
    dashboard(new('dashboard'), m, k)
    glove_door(new('glove_door'), m, k)
    speaker_cover(new('speaker_cover'), new('speaker_cover_screws'), m, k)
    dash_speaker(new('dash_speaker'), m, variant)
    import boxes
    green, red = sc.mat('fuse_green', (.05, .45, .12, 1.0), 0, .45), m['red']
    boxes.fuse_block(new('fuse_block'), m, k, green)
    boxes.fuse_cover(new('fuse_cover'), m['interior'])
    boxes.relay_center(new('relay_center'), m, k)
    boxes.convenience_center(new('convenience_center'), m, k, variant == 'ext')
    boxes.power_blocks(new('power_blocks'), m, k, red)
    boxes.junction_block(new('junction_block'), m, k, red)
