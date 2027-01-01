"""Try-on set for Kinger: parts from the LMC Truck S10/Sonoma catalog CST.97 that are listed for a 1995 pickup. None of it is on the truck.

    python3 car-src/gmc-sonoma-1995-ext/build.py lmc               # builds model/lmc.glb.txt

Three places under "My car": shocks, brake hoses and bushings; the 3 in exhaust; the cab. Fit, part numbers and pipe size are from the catalog, its
pictures looked at only. It gives no measurements, so each part follows the shape of the one it replaces or covers. Shapes of the bezel cover, dash
cover and handles are estimates. Left out because they do not suit this truck: 29-5170 (front axle lock for 4WD) and 36-3582 (not for daytime lights).
"""
import math

import chassis
from chassis import paints, span
from doors import inner_handle
from engine import hose, lathe, soft
from kinger import CAB_BACK, behind_glass, cab_floor, sheet

L = -31.2
UP = lambda p: (0, 1, 0)


def taken(sc, make, names):
    """Runs a builder of the factory parts and keeps only `names`, under new names."""
    n = len(sc.parts)
    make()
    new, sc.parts[n:] = sc.parts[n:], []
    for p in new:
        base, side = (p.name[:-2], '_r') if p.name.endswith('_r') else (p.name, '')
        if base in names:
            p.name = names[base] + side
            sc.parts.append(p)


def ride(sc, m, k):
    kyb = dict(k, shock=sc.mat('kyb_silver', (.74, .75, .77, 1.0), .35, .32))
    taken(sc, lambda: chassis.springs(sc, m, kyb), {'front_shock': 'lmc_front_shock'})
    taken(sc, lambda: chassis.leaves(sc, m, kyb, L), {'rear_shock': 'lmc_rear_shock'})
    braid = dict(k, rubber=sc.mat('steel_braid', (.62, .63, .64, 1.0), .85, .34))
    taken(sc, lambda: chassis.caliper(sc, m, braid), {'front_brake_hose': 'lmc_front_brake_hose'})
    taken(sc, lambda: chassis.axle(sc, m, braid, L), {'rear_brake_hose': 'lmc_rear_brake_hose'})
    shell, poly = sc.mat('zinc_gold', (.62, .47, .17, 1.0), .7, .38), sc.mat('polyurethane', (.03, .03, .034, 1.0), 0, .5)
    for name, p0, r, half, far in (('lmc_lower_bushings', (3.6, 2.80), .235, .29, 1.3), ('lmc_upper_bushings', (4.3, 5.98), .205, .16, 1.12)):
        a = sc.part(name)
        for s in (1, -1):
            c = (*p0, s * far)
            lathe(a, c, 'z', [(r - .05, -half), (r, -half), (r, half), (r - .05, half)], shell, 24)
            for t in (1, -1):                                                   # flange of the bushing at both ends
                lathe(a, (*p0, s * far + t * half), (0, 0, t), [(r + .03, 0), (r + .03, .05), (r * .6, .065), (r * .6, .0)], poly, 24)
        sc.mirror(a)


def exhaust(sc, m, k):
    shiny = sc.mat('aluminized', (.56, .56, .55, 1.0), .65, .42)
    taken(sc, lambda: chassis.exhaust(sc, m, k, L, (.36, shiny)), {'exhaust_system': 'lmc_exhaust'})


def cabin(sc, m, k):
    # Molded carpet 29-8708-GR lies on the floor pan
    a, pile = sc.part('lmc_carpet'), sc.mat('carpet_gray', (.215, .22, .235, 1.0), 0, 1.0)
    sheet(a, sorted(set(span(-6.15, 6.15, .15))), CAB_BACK + .35, -5.75, 40, lambda x, z: (x, cab_floor(x, z)[1] + .06, z), pile, pile, .05, out=UP)
    soft(a, (2.75, cab_floor(3.7, -8.2)[1] + .07, -9.1), (5.0, cab_floor(3.7, -8.2)[1] + .13, -7.45), .03, k['rubber'])      # heel pad
    # Velour dash cover 29-8943-GR
    a, velour = sc.part('lmc_dash_cover'), sc.mat('velour_gray', (.30, .31, .33, 1.0), 0, 1.0)
    line = [(0, 10.34, -7.63), (.06, 10.56, -7.63), (.11, 10.70, -7.52), (.2, 10.72, -7.2), (.9, 10.72, -4.6), (1, 10.70, -4.35)]
    y, z = (chassis.curve(*[(q[0], q[i]) for q in line]) for i in (1, 2))
    sheet(a, span(-7.0, 7.0, .35), 0, 1, 30, lambda x, t: (x, y(t), min(z(t), -7.2 + (z(t) + 7.2) * (1 - .0105 * x * x))), velour, velour, .04, out=lambda p: (0, 1, -1) if p[2] < -7.45 else (0, 1, 0))
    behind_glass(a)
    for x0, x1 in ((-4.2, -.3), (.3, 4.2)):                                     # openings for the defroster
        soft(a, (x0, 10.70, -5.0), (x1, 10.745, -4.75), .02, k['hole'])
    # Bezel cover 29-8786-BL: one frame around the lamp switch, one around gauges, radio and heater controls, open under the column
    a, abs_ = sc.part('lmc_bezel'), sc.mat('abs_black', (.028, .028, .03, 1.0), 0, .55)
    f, b = -8.02, -7.74
    for x0, y0, x1, y1 in ((-1.62, 10.05, 6.85, 10.30), (6.58, 8.45, 6.85, 10.30), (5.50, 8.45, 5.68, 10.30), (5.50, 8.45, 6.85, 8.70), (1.12, 7.95, 1.88, 10.30),
                           (-1.62, 7.95, -1.28, 10.30), (-1.62, 7.95, 1.88, 8.17), (-1.62, 9.43, 1.88, 9.58), (1.70, 8.58, 2.75, 8.80), (4.75, 8.58, 5.68, 8.80)):
        soft(a, (x0, y0, f), (x1, y1, b), .05, abs_)
    # Inside handles 29-7332/-7333 and window cranks 29-7201, both doors
    a = sc.part('lmc_door_handle')
    inner_handle(a, m, abs_)
    sc.mirror(a)
    a = sc.part('lmc_window_crank')
    lathe(a, (7.84, 7.5, -8.6), (-1, 0, 0), [(.36, 0), (.36, .06), (.2, .12), (.2, .24), (0, .26)], abs_, 28)
    hose(a, [(7.62, 7.5, -8.6), (7.56, 7.36, -9.1), (7.60, 7.2, -9.6)], .09, abs_, 12, 20)
    lathe(a, (7.60, 7.2, -9.6), (-1, 0, 0), [(.15, -.03), (.16, .1), (.13, .38), (0, .42)], abs_, 20)
    sc.mirror(a)
    # Stainless sill plates 29-4997
    a = sc.part('lmc_sill_plate')
    soft(a, (6.55, 4.30, -15.6), (7.55, 4.345, -6.6), .02, m['chrome'])
    for i in range(5):
        soft(a, (6.72 + i * .15, 4.34, -15.3), (6.77 + i * .15, 4.365, -6.9), .01, m['steel'])
    sc.mirror(a)
    # Door weatherstrip 29-7650 around the opening
    a = sc.part('lmc_weatherstrip')
    way = [(7.62, 4.42, -11), (7.62, 4.42, -6.1), (7.62, 4.9, -5.5), (7.62, 10.0, -5.5), (7.60, 10.8, -6.0), (7.05, 11.9, -7.5), (6.50, 13.8, -10.1), (6.16, 14.62, -11.7), (6.12, 14.7, -13.5),
           (6.13, 14.66, -15.3), (6.28, 14.2, -15.8), (6.60, 13.0, -15.85), (7.30, 10.3, -16.05), (7.62, 9.6, -16.15), (7.62, 4.9, -16.15), (7.62, 4.42, -15.6), (7.62, 4.42, -11)]
    hose(a, way, .085, k['rubber'], 10, 220)
    sc.mirror(a)
    # Dome light 29-8360: chrome housing, clear lens
    a = sc.part('lmc_dome_light')
    soft(a, (-.95, 14.86, -15.45), (.95, 15.10, -14.15), .08, m['chrome'])
    soft(a, (-.72, 14.74, -15.25), (.72, 14.92, -14.35), .08, m['plastic_w'])
    # Pedal pads 29-1550 and 29-1553
    a = sc.part('lmc_pedal_pads')
    soft(a, (3.50, 5.16, -7.43), (4.80, 5.79, -7.33), .04, k['rubber'])
    for i in range(5):
        soft(a, (3.60, 5.24 + i * .11, -7.47), (4.70, 5.28 + i * .11, -7.42), .01, k['rubber'])
    soft(a, (6.06, 5.43, -7.55), (6.84, 5.95, -7.45), .04, k['rubber'])
    for i in range(4):
        soft(a, (6.14, 5.51 + i * .11, -7.59), (6.76, 5.55 + i * .11, -7.54), .01, k['rubber'])


def build(out_path):
    import sonoma_model as sm
    sc = sm.GlbScene()
    sc.outward = True
    m = sm._make_materials(sc, sm.SPECS['ext']['paint'])
    k = paints(sc)
    ride(sc, m, k)
    exhaust(sc, m, k)
    cabin(sc, m, k)
    used = sorted({q for p in sc.parts for q in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(q): v for q, v in p.prims.items()}
    sc.export_glb(out_path)
