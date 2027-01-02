"""Fuse block, relay center, convenience center, power distribution blocks and junction block. Units and axes as in kinger.py (1 = 10 cm).

Looked at only: the 1995 wiring diagrams and component locator, photos of an open fuse door and of the relays behind the glove box,
and drawings of the glove box relays and of the convenience center. Places come from those texts and pictures, not from a measurement.
"""
from cabin import EDGE, FACE, REAR, dash_face
from engine import hose, lathe, soft
from kinger import filled, framed, sheet

OUT = lambda p: (1, 0, 0)
END = 7.45                                                                      # left end of the dash
DOOR = (7.74, 9.16, -7.36, -6.20)                                               # opening for the fuses: y from and to, z from and to
COLOR = {10: 'red', 15: 'blue', 20: 'yellow', 25: 'plastic_w', 30: 'green'}
# As printed in the 1995 cover, seen from the open door: four columns, the right one (1 to 6) is nearest the seat. None: empty.
FUSES = ((20, 20, 20, 20, 20, 20), (25, 20, 15, 10, 20, None), (15, 10, 10, 15, 25, 15), (20, 10, 20, 10, 10, 10))


def end_face(u, v, back=0.0):
    """u: along the truck, v: height."""
    return END - back, v, u


def dash_end(part, mat, pad):
    """Left end of the dash with the opening for the fuse block."""
    y0, y1, z0, z1 = DOOR
    rear = lambda y: dash_face(END, y)[2]
    strip = lambda a, b, lo, hi: sheet(part, [i / 6 for i in range(7)], lo, hi, 8, lambda u, y: (END, y, a(y) + (b(y) - a(y)) * u), mat, out=OUT)
    front = lambda y: -4.9
    strip(rear, front, y1 + .08, EDGE)
    strip(rear, front, 6.75, y0 - .08)
    strip(rear, lambda y: z0 - .08, y0 - .08, y1 + .08)
    strip(lambda y: z1 + .08, front, y0 - .08, y1 + .08)
    framed(part, (z0 - .08, z1 + .08, y0 - .08, y1 + .08), (z0, z1, y0, y1, .10), end_face, mat, pad, .14, OUT)


def fuse_cover(part, mat):
    y0, y1, z0, z1 = DOOR
    soft(part, (END - .035, y0 + .015, z0 + .015), (END + .012, y1 - .015, z1 - .015), .03, mat)
    soft(part, (END, (y0 + y1) / 2 - .16, z0 + .05), (END + .03, (y0 + y1) / 2 + .16, z0 + .12), .012, mat)


def fuse(part, y, z, amps, paint):
    soft(part, (END - .22, y - .045, z - .095), (END - .10, y + .045, z + .095), .015, paint[COLOR[amps]])
    for s in (-1, 1):
        soft(part, (END - .102, y - .012, z + s * .06 - .012), (END - .096, y + .012, z + s * .06 + .012), .002, paint['metal'])


def fuse_block(part, m, k, green):
    y0, y1, z0, z1 = DOOR
    paint = dict(red=m['red'], blue=m['blue'], yellow=m['yellow'], plastic_w=m['plastic_w'], green=green, metal=k['head'])
    soft(part, (END - .42, y0 + .06, z0 + .07), (END - .20, y1 - .06, z1 - .07), .03, m['trim'])
    soft(part, (END - .74, y0 + .16, z0 + .16), (END - .42, y1 - .16, z1 - .16), .04, k['hole'])           # plugs at its back
    column = lambda i: z0 + .22 + i * .24
    row = lambda i: 8.68 - i * .155
    for c, amps in enumerate(FUSES):
        for r, a in enumerate(amps):
            soft(part, (END - .205, row(r) - .058, column(c) - .108), (END - .185, row(r) + .058, column(c) + .108), .01, k['hole'])
            if a:
                fuse(part, row(r), column(c), a, paint)
    for z in (column(.5), column(2.5)):                                         # two circuit breakers on top: metal cans
        soft(part, (END - .24, 8.84, z - .15), (END - .08, 9.02, z + .15), .02, k['head'])


def relay(part, x, y, z, m, k, way=-1):
    """Small black relay. Its top faces the seat, way -1."""
    soft(part, (x - .125, y - .17, z), (x + .125, y + .17, z + way * .30), .02, m['trim'])
    soft(part, (x - .105, y - .145, z + way * .296), (x + .105, y + .145, z + way * .306), .004, m['steel'])
    lathe(part, (x, y, z + way * .30), (0, 0, way), [(.055, 0), (.05, .018), (0, .02)], m['alum'], 20)


RELAYS = (-2.56, -2.86, -3.16)                                                  # left, middle, right as seen from the seat
RELAY_Y, RELAY_Z = 9.50, -6.52


def relay_center(part, m, k):
    """Upper inner corner behind the glove box. The third relay is the fuel pump relay, a part of its own."""
    y, z = RELAY_Y, RELAY_Z
    soft(part, (-3.34, y - .66, z), (-2.38, y + .22, z + .12), .03, m['trim'])
    for x in RELAYS:                                                            # empty sockets under the relays
        framed(part, (x - .145, x + .145, y - .62, y - .22), (x - .11, x + .11, y - .58, y - .27, .02), lambda u, v, b=0.0: (u, v, z - .10 + b), m['trim'], k['hole'], .10, REAR)
        filled(part, (x - .11, x + .11, y - .58, y - .27, .02), lambda u, v, b=0.0: (u, v, z - .01), k['hole'], out=REAR)
    for s, x in ((-1, -3.34), (1, -2.38)):                                      # clips that hold it in the steel
        soft(part, (min(x, x + s * .14), y - .09, z + .02), (max(x, x + s * .14), y + .07, z + .10), .02, m['trim'])
    soft(part, (-3.62, y - .14, z + .10), (-2.10, y + .13, z + .14), .01, k['tube'])                        # strip of the dash frame
    for x in RELAYS[:2]:
        relay(part, x, y, z, m, k)


def convenience_center(part, m, k, drl):
    """Long strip behind the middle of the dash: round flashers at the driver's end, relays, then the chime module."""
    y, z = 7.68, -6.20
    soft(part, (-1.22, y - .24, z), (1.56, y + .24, z + .12), .03, m['trim'])
    for x in (-1.12, 1.47):
        lathe(part, (x, y + .16, z), (0, 0, -1), [(.06, 0), (.05, .03), (0, .03)], k['head'], 14)
    for x in (1.20, .78):                                                       # turn and hazard flashers: aluminum cans
        lathe(part, (x, y, z), (0, 0, -1), [(.175, 0), (.175, .46), (.155, .49), (0, .49)], m['alum'], 32)
    for x in (.34, .02, -.30):
        framed(part, (x - .15, x + .15, y - .20, y + .20), (x - .12, x + .12, y - .17, y + .17, .02), lambda u, v, b=0.0: (u, v, z - .08 + b), m['trim'], k['hole'], .08, REAR)
        filled(part, (x - .12, x + .12, y - .17, y + .17, .02), lambda u, v, b=0.0: (u, v, z - .01), k['hole'], out=REAR)
    if drl:                                                                     # relay of the daytime lamps
        relay(part, .34, y, z - .06, m, k)
    soft(part, (-1.02, y - .20, z - .34), (-.52, y + .20, z), .03, m['trim'])


def power_blocks(part, m, k, red):
    """Two small splice blocks under the left of the dash: A at the left, B beside the column."""
    for x in (5.50, 4.58):
        soft(part, (x, 6.96, -6.50), (x + .46, 7.28, -6.20), .03, m['trim'])
        soft(part, (x + .03, 7.27, -6.47), (x + .43, 7.33, -6.23), .015, k['hole'])
        for i in range(5):
            u = x + .07 + .08 * i
            hose(part, [(u, 7.32, -6.35), (u, 7.52, -6.33), (u + .04, 7.75, -6.25)], .020, red if i % 2 else k['hole'], 8, 8)


def junction_block(part, m, k, red):
    """Left rear of the engine bay: one stud under a cover, five fusible links out of the bottom."""
    x, y, z = 6.22, 9.14, -1.93
    soft(part, (x - .27, y - .24, z - .34), (x + .27, y + .10, z + .34), .04, m['trim'])
    soft(part, (x - .23, y + .09, z - .30), (x + .23, y + .30, z + .30), .07, red)
    lathe(part, (x, y + .30, z), 'y', [(.10, 0), (.10, .09), (.05, .09), (.05, .18), (0, .18)], k['head'], 6)
    for i in range(5):
        v = z - .24 + .12 * i
        hose(part, [(x + .02, y - .22, v), (x - .02, y - .42, v), (x - .12, y - .60, v * .6 - .78)], lambda t: .034 if .15 < t < .8 else .022, m['trim'], 10, 14)
