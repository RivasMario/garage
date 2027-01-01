"""Door hardware for both Sonomas: hinges, striker, latch, rods and the inside handle.

Which parts there are, their shape and their order follow the exploded view of the 1994-04 door in LMC Truck catalog CST.97, page 61, looked at only.
It has no measurements: heights are read off the drawing against the height of the door, so places are estimates until measured on the truck.
"""
from engine import bolt, hose, lathe, soft


def inner_handle(a, m, black):
    soft(a, (7.66, 8.75, -9.65), (7.79, 9.3, -8.05), .05, black)
    hose(a, [(7.64, 9.05, -8.25), (7.50, 9.06, -8.6), (7.48, 9.06, -9.1), (7.56, 9.05, -9.45)], .085, m['chrome'], 12, 24)


def hinges(sc, m, k):
    a, f = sc.part('door_hinge'), k['frame']
    pin = (7.90, -4.60)
    for y, tall in ((8.85, .34), (5.45, .30)):
        soft(a, (7.64, y - tall, -4.98), (7.70, y + tall, -4.30), .02, f)        # body half, flat on the door post
        soft(a, (7.82, y - tall, -4.81), (8.18, y + tall, -4.75), .02, f)        # door half, on the front edge of the door
        for s in (1, -1):
            soft(a, (7.66, y + s * tall * .8 - .03, -4.74), (8.00, y + s * tall * .8 + .03, -4.48), .02, f)
            soft(a, (7.80, y + s * tall * .55 - .03, -4.78), (8.02, y + s * tall * .55 + .03, -4.48), .02, f)
        lathe(a, (pin[0], y - tall - .08, pin[1]), 'y', [(0, 0), (.05, 0), (.05, 2 * tall + .12), (.09, 2 * tall + .12), (.09, 2 * tall + .18), (0, 2 * tall + .18)], m['steel'], 14)
        for dy in (-.18, .18):
            bolt(a, (7.70, y + dy, -4.90), 'x', .05, m)
    y = 8.85                                                                    # upper one: spring and roller that hold the door open
    soft(a, (7.72, y - .46, -4.72), (8.02, y - .41, -4.40), .02, f)
    hose(a, [(7.74 + .010 * i, y - .56 + .06 * (1 if i % 4 == 1 else -1 if i % 4 == 3 else 0), -4.56 + .06 * (1 if i % 4 == 0 else -1 if i % 4 == 2 else 0)) for i in range(25)], .016, m['steel'], 6, 120)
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
