"""Realistic parametric 3D model builder for 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E).

Pure Python stdlib — reuses MeshPart / GlbScene primitives from car-src/gmc-sonoma-1995-ext/sonoma_model.py.
Published XP130 5-door dimensions: length 395 cm, width 169 cm, height 151 cm, wheelbase 251 cm, track 148 cm.
Paint: Toyota 1G3 Magnetic Gray Metallic.

Run from repo root:
    python3 car-src/toyota-yaris-2015/build.py
"""
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'car-src', 'gmc-sonoma-1995-ext'))
from sonoma_model import GlbScene  # noqa: E402

KEY = 'toyota-yaris-2015'
WB = 25.1       # 251 cm wheelbase
FRONT = 7.6     # front overhang (76 cm)
REAR = FRONT - 39.5  # -31.9 (overall length 395 cm)
TIRE_R = 3.04   # P175/65R15 (~60.9 cm dia -> 30.4 cm radius)
TIRE_W = 1.75


def _mats(sc):
    return {
        'paint': sc.mat('paint', (0.24, 0.26, 0.29, 1.0), metal=0.42, rough=0.26),  # Toyota 1G3 Magnetic Gray Metallic
        'trim': sc.mat('trim', (0.09, 0.10, 0.11, 1.0), metal=0.0, rough=0.72),
        'chrome': sc.mat('chrome', (0.84, 0.86, 0.89, 1.0), metal=0.92, rough=0.16),
        'glass': sc.mat('glass', (0.10, 0.17, 0.22, 0.50), metal=0.15, rough=0.06, alpha='BLEND'),
        'tint': sc.mat('tint', (0.07, 0.11, 0.15, 0.65), metal=0.12, rough=0.08, alpha='BLEND'),
        'headlight': sc.mat('headlight', (0.94, 0.96, 1.0, 0.86), metal=0.20, rough=0.10, alpha='BLEND'),
        'reflector': sc.mat('reflector', (0.86, 0.88, 0.92, 1.0), metal=0.88, rough=0.14),
        'amber': sc.mat('amber', (0.92, 0.48, 0.05, 0.94), metal=0.08, rough=0.20),
        'taillight': sc.mat('taillight', (0.80, 0.05, 0.05, 0.94), metal=0.08, rough=0.20),
        'frame': sc.mat('frame', (0.13, 0.14, 0.15, 1.0), metal=0.35, rough=0.62),
        'iron': sc.mat('iron', (0.24, 0.25, 0.27, 1.0), metal=0.55, rough=0.52),
        'alum': sc.mat('alum', (0.68, 0.70, 0.73, 1.0), metal=0.78, rough=0.34),
        'steel': sc.mat('steel', (0.50, 0.52, 0.56, 1.0), metal=0.72, rough=0.38),
        'tire': sc.mat('tire', (0.06, 0.06, 0.07, 1.0), metal=0.0, rough=0.90),
        'exhaust': sc.mat('exhaust', (0.48, 0.44, 0.40, 1.0), metal=0.60, rough=0.50),
        'red': sc.mat('red', (0.78, 0.10, 0.08, 1.0), metal=0.0, rough=0.45),
        'blue': sc.mat('blue', (0.12, 0.36, 0.72, 1.0), metal=0.0, rough=0.45),
        'yellow': sc.mat('yellow', (0.92, 0.76, 0.06, 1.0), metal=0.0, rough=0.42),
        'orange': sc.mat('orange', (0.92, 0.46, 0.06, 1.0), metal=0.0, rough=0.45),
        'green': sc.mat('green', (0.12, 0.56, 0.24, 1.0), metal=0.0, rough=0.45),
        'white': sc.mat('white', (0.90, 0.90, 0.86, 1.0), metal=0.0, rough=0.50),
        'copper': sc.mat('copper', (0.80, 0.48, 0.20, 1.0), metal=0.82, rough=0.32),
        'interior': sc.mat('interior', (0.22, 0.23, 0.25, 1.0), metal=0.0, rough=0.82),
        'seat': sc.mat('seat', (0.28, 0.30, 0.34, 1.0), metal=0.0, rough=0.88),
        'shock': sc.mat('shock', (0.14, 0.16, 0.20, 1.0), metal=0.40, rough=0.40),
        'shoe': sc.mat('shoe', (0.44, 0.32, 0.24, 1.0), metal=0.10, rough=0.82),
    }


def build_base(out_path):
    sc = GlbScene()
    m = _mats(sc)
    rz = -WB  # -25.1

    # ---- Unibody floor pan, pinch welds & front subframe ----
    ub = sc.part('unibody_floor')
    ub.bevel_box(-7.5, 2.0, rz - 4.0, 7.5, 2.65, -3.6, 0.10, m['frame'])
    # Pinch-weld rocker jacking rails along both sills
    for sx in (1, -1):
        ub.box(sx * 7.1, 1.65, rz + 1.5, sx * 7.45, 2.15, -2.5, m['frame'])
        # Front longitudinal rails
        ub.bevel_box(sx * 3.9, 3.0, -4.0, sx * 4.6, 4.1, 6.2, 0.08, m['frame'])
    # Front engine cradle subframe
    ub.bevel_box(-4.6, 2.1, -3.5, 4.6, 2.85, 2.8, 0.10, m['frame'])
    # Firewall & core support
    ub.box(-7.2, 2.6, -4.1, 7.2, 8.6, -3.8, m['frame'])
    ub.box(-6.8, 2.8, 5.2, 6.8, 8.2, 5.5, m['frame'])

    # ---- Wheels (P175/65R15, 4-lug 4x100, track 14.8 -> x=±7.4) ----
    wf = sc.part('wheel_front')
    wf.wheel(7.4, TIRE_R, 0.0, TIRE_R, TIRE_W, m['tire'], m['alum'], m['chrome'], m['trim'])
    sc.mirror(wf)

    wr = sc.part('wheel_rear')
    wr.wheel(7.4, TIRE_R, rz, TIRE_R, TIRE_W, m['tire'], m['alum'], m['chrome'], m['trim'])
    sc.mirror(wr)

    # ---- Front McPherson struts, lower arms, vented discs & calipers ----
    frot = sc.part('front_rotor')
    frot.cyl((6.15, TIRE_R, 0.0), (6.42, TIRE_R, 0.0), 1.30, 1.30, m['steel'], segs=24)
    frot.cyl((6.42, TIRE_R, 0.0), (6.65, TIRE_R, 0.0), 0.65, 0.60, m['iron'], segs=16)
    sc.mirror(frot)

    fcal = sc.part('front_caliper')
    fcal.bevel_box(5.95, 2.55, -1.45, 6.55, 3.55, -0.65, 0.10, m['iron'])
    sc.mirror(fcal)

    fstr = sc.part('front_strut')
    fstr.cyl((5.8, 3.2, 0.0), (5.0, 8.0, -0.4), 0.24, 0.24, m['shock'], segs=14)
    fstr.helix(5.4, 4.6, 7.4, -0.2, 0.56, 0.085, 5, m['frame'])
    fstr.cyl((5.0, 7.8, -0.4), (5.0, 8.25, -0.4), 0.68, 0.68, m['trim'], segs=14)  # top mount
    sc.mirror(fstr)

    flca = sc.part('front_lower_arm')
    flca.tube([(3.9, 2.3, 0.8), (6.0, 2.3, 0.0), (3.9, 2.3, -1.4)], 0.22, m['frame'], segs=10)
    sc.mirror(flca)

    # ---- Rear torsion beam, shocks, removable drums & INTERNAL BRAKE SHOES! ----
    rbeam = sc.part('rear_axle_beam')
    rbeam.bevel_box(-6.0, 2.6, rz - 0.35, 6.0, 3.2, rz + 0.35, 0.08, m['frame'])
    for sx in (1, -1):
        rbeam.tube([(sx * 5.6, 2.9, rz), (sx * 5.6, 2.7, rz + 3.4)], 0.26, m['frame'], segs=10)

    rshk = sc.part('rear_shock')
    rshk.cyl((5.3, 2.7, rz - 0.4), (5.3, 6.8, rz - 0.5), 0.22, 0.22, m['shock'], segs=12)
    rshk.helix(5.0, 2.8, 5.4, rz + 1.0, 0.48, 0.08, 5, m['frame'])
    sc.mirror(rshk)

    # Rear brake drum (pulls straight off to expose shoes & wheel cylinder!)
    rdrum = sc.part('rear_drum')
    rdrum.cyl((6.10, TIRE_R, rz), (6.60, TIRE_R, rz), 1.18, 1.18, m['iron'], segs=26)
    sc.mirror(rdrum)

    # Rear brake shoes (200 mm drum: leading & trailing curved shoes + adjuster!)
    rshoe = sc.part('rear_brake_shoes')
    for side_ang in (-1.0, 1.0):
        pts = []
        for k in range(11):
            ang = math.radians(-62 + 124 * k / 10.0)
            pts.append((6.22, TIRE_R + 0.96 * math.sin(ang), rz + side_ang * 0.96 * math.cos(ang)))
        rshoe.tube(pts, 0.14, m['shoe'], segs=8)
    # Return springs & star-wheel adjuster
    rshoe.tube([(6.26, TIRE_R + 0.65, rz - 0.55), (6.26, TIRE_R + 0.65, rz + 0.55)], 0.06, m['chrome'], segs=6)
    rshoe.tube([(6.26, TIRE_R - 0.65, rz - 0.55), (6.26, TIRE_R - 0.65, rz + 0.55)], 0.06, m['chrome'], segs=6)
    sc.mirror(rshoe)

    rwcyl = sc.part('rear_wheel_cylinder')
    rwcyl.cyl((6.18, TIRE_R + 0.85, rz - 0.35), (6.18, TIRE_R + 0.85, rz + 0.35), 0.18, 0.18, m['alum'], segs=12)
    sc.mirror(rwcyl)

    # ---- Transverse 1.5L 1NZ-FE Inline-4 Engine & U340E Automatic Transaxle ----
    eng = sc.part('engine_1nzfe')
    eng.bevel_box(-3.6, 3.6, -1.6, 0.6, 7.2, 1.6, 0.18, m['alum'])   # aluminum block & head
    eng.bevel_box(-3.5, 7.15, -1.3, 0.5, 7.95, 1.2, 0.14, m['alum']) # valve cover
    eng.bevel_box(-3.4, 5.2, 1.5, 0.4, 7.1, 2.5, 0.14, m['trim'])    # front plastic intake manifold

    coils = sc.part('ignition_coils')
    for cx in (-3.0, -2.0, -1.0, 0.0):
        coils.bevel_box(cx - 0.22, 7.92, -0.35, cx + 0.22, 8.28, 0.45, 0.05, m['trim'])
        coils.cyl((cx, 7.0, 0.0), (cx, 7.95, 0.0), 0.12, 0.12, m['trim'], segs=10)

    splugs = sc.part('spark_plugs')
    for cx in (-3.0, -2.0, -1.0, 0.0):
        splugs.cyl((cx, 6.45, 0.0), (cx, 7.25, 0.0), 0.08, 0.08, m['white'], segs=8)

    airbox = sc.part('engine_air_filter')
    airbox.bevel_box(-2.8, 7.8, -3.1, 0.6, 8.95, -1.5, 0.14, m['trim'])

    opan = sc.part('oil_pan')
    opan.bevel_box(-3.4, 2.55, -1.4, 0.4, 3.65, 1.4, 0.14, m['frame'])

    odrain = sc.part('oil_drain_plug')
    odrain.cyl((-1.5, 2.40, -0.6), (-1.5, 2.60, -0.6), 0.13, 0.13, m['steel'], segs=6)

    ofilt = sc.part('oil_filter')
    ofilt.cyl((-2.2, 2.7, 1.75), (-2.2, 3.7, 1.75), 0.38, 0.38, m['blue'], segs=16)

    ocap = sc.part('oil_fill_cap')
    ocap.cyl((-2.8, 7.95, 0.55), (-2.8, 8.30, 0.55), 0.26, 0.28, m['trim'], segs=14)

    odip = sc.part('oil_dipstick')
    odip.cyl((-0.4, 7.2, 1.5), (-0.4, 8.2, 1.7), 0.12, 0.15, m['yellow'], segs=10)

    # U340E 4-speed automatic transaxle (driver side of transverse 1NZ-FE)
    u340 = sc.part('trans_u340e')
    u340.bevel_box(0.6, 2.9, -1.7, 3.7, 6.4, 1.5, 0.22, m['alum'])

    tdrain = sc.part('trans_drain_plug')
    tdrain.cyl((2.1, 2.75, -0.3), (2.1, 2.95, -0.3), 0.14, 0.14, m['steel'], segs=6)

    tdip = sc.part('trans_dipstick')
    tdip.cyl((2.2, 6.2, 1.2), (2.2, 7.7, 1.5), 0.12, 0.15, m['red'], segs=10)

    # Cooling, brake master, battery (driver side front in XP130 Yaris)
    rad = sc.part('radiator')
    rad.box(-3.8, 3.0, 4.4, 3.8, 7.8, 5.0, m['alum'])
    rad.bevel_box(-3.6, 7.8, 4.3, 3.6, 8.2, 5.1, 0.06, m['trim'])

    cres = sc.part('coolant_reservoir')
    cres.bevel_box(-5.6, 5.5, 2.6, -4.1, 7.6, 4.2, 0.14, m['white'])

    mc = sc.part('brake_master')
    mc.cyl((3.2, 7.4, -3.8), (3.2, 7.4, -2.5), 0.95, 0.95, m['trim'], segs=18)
    mc.bevel_box(2.8, 7.6, -2.6, 3.6, 8.5, -1.6, 0.10, m['white'])

    bat = sc.part('battery')
    bat.bevel_box(3.8, 5.4, 1.5, 6.1, 7.5, 3.8, 0.10, m['trim'])
    bat.cyl((4.4, 7.5, 2.2), (4.4, 7.8, 2.2), 0.13, 0.13, m['red'], segs=10)
    bat.cyl((5.4, 7.5, 2.2), (5.4, 7.8, 2.2), 0.13, 0.13, m['steel'], segs=10)

    bneg = sc.part('battery_neg_cable')
    bneg.tube([(5.4, 7.7, 2.2), (6.0, 7.5, 1.8), (6.5, 6.6, 1.2)], 0.10, m['tire'], segs=8)

    exh = sc.part('exhaust_system')
    exh.tube([(-1.5, 4.5, -1.8), (0.0, 2.1, -5.0), (0.0, 2.1, rz + 3.5), (-3.8, 2.2, rz - 3.5)], 0.20, m['exhaust'], segs=10)
    exh.bevel_box(-4.8, 1.9, rz - 5.2, -3.0, 3.1, rz - 2.0, 0.16, m['exhaust'])

    # ---- Interior: Dash, Cabin Filter, Steering Wheel + Clockspring + Driver Airbag, ATOTO, 6 Speakers, Seats ----
    dash = sc.part('dashboard')
    dash.bevel_box(-7.2, 6.2, -8.8, 7.2, 9.6, -4.1, 0.25, m['interior'])

    cfilt = sc.part('cabin_air_filter')
    cfilt.bevel_box(-5.6, 6.7, -6.8, -3.4, 7.4, -5.2, 0.06, m['white'])

    scol = sc.part('steering_column')
    scol.cyl((3.5, 6.8, -4.1), (3.5, 8.7, -10.2), 0.36, 0.40, m['trim'], segs=14)

    cclk = sc.part('spiral_cable')
    cclk.cyl((3.5, 8.6, -9.9), (3.5, 8.75, -10.35), 0.56, 0.56, m['yellow'], segs=16)

    swh = sc.part('steering_wheel')
    rim = [(3.5 + 1.65 * math.cos(2 * math.pi * i / 24), 8.85 + 1.55 * math.sin(2 * math.pi * i / 24), -10.7 + 0.35 * math.sin(2 * math.pi * i / 24)) for i in range(25)]
    swh.tube(rim, 0.15, m['trim'], segs=10)
    swh.tube([(1.95, 8.85, -10.7), (5.05, 8.85, -10.7)], 0.14, m['trim'], segs=8)
    swh.tube([(3.5, 8.5, -10.7), (3.5, 7.35, -10.9)], 0.14, m['trim'], segs=8)

    abag = sc.part('driver_airbag')
    abag.bevel_box(2.85, 8.35, -11.0, 4.15, 9.35, -10.45, 0.18, m['trim'])
    abag.cyl((3.5, 8.85, -11.02), (3.5, 8.85, -10.95), 0.22, 0.22, m['chrome'], segs=12)

    atoto = sc.part('atoto_head_unit')
    atoto.bevel_box(-1.3, 7.4, -9.05, 1.3, 9.0, -7.8, 0.08, m['trim'])
    atoto.box(-1.18, 7.52, -9.10, 1.18, 8.88, -9.02, m['blue'])

    fspk = sc.part('front_door_speaker')
    fspk.cyl((7.15, 4.8, -9.2), (7.45, 4.8, -9.2), 0.68, 0.68, m['trim'], segs=16)
    sc.mirror(fspk)

    twt = sc.part('pillar_tweeter')
    twt.cyl((6.8, 10.6, -7.6), (7.05, 10.6, -7.6), 0.28, 0.28, m['trim'], segs=12)
    sc.mirror(twt)

    rspk = sc.part('rear_door_speaker')
    rspk.cyl((7.15, 4.9, -18.5), (7.45, 4.9, -18.5), 0.65, 0.65, m['trim'], segs=16)
    sc.mirror(rspk)

    # Front & 60/40 rear seats
    seat = sc.part('seat_front')
    seat.bevel_box(0.8, 4.2, -15.2, 5.8, 5.5, -10.8, 0.28, m['seat'])
    seat.bevel_box(0.9, 5.4, -16.1, 5.7, 10.8, -14.6, 0.30, m['seat'])
    seat.bevel_box(2.2, 10.9, -16.0, 4.4, 12.4, -15.0, 0.26, m['seat'])
    sc.mirror(seat)

    rseat = sc.part('seat_rear')
    rseat.bevel_box(-6.4, 4.6, -24.2, 6.4, 5.9, -19.6, 0.28, m['seat'])
    rseat.bevel_box(-6.4, 5.8, -25.4, 6.4, 11.2, -23.8, 0.30, m['seat'])

    sc.export_glb(out_path)


def build_body(out_path):
    sc = GlbScene()
    m = _mats(sc)
    rz = -WB  # -25.1

    # ---- Sloped XP130 Aerodynamic Hood ----
    hood = sc.part('hood')
    z_steps = [-4.2, -2.0, 1.0, 3.8, 5.6, 6.7]
    y_base = [9.55, 9.25, 8.75, 8.05, 7.35, 6.75]
    hw_list = [6.8, 6.75, 6.65, 6.35, 5.85, 5.25]
    top_g, bot_g = [], []
    nx = 15
    for zs, yb, hw in zip(z_steps, y_base, hw_list):
        rt, rb = [], []
        for ix in range(nx):
            u = -1.0 + 2.0 * ix / (nx - 1)
            cr = 0.35 * (1.0 - u * u)
            rt.append((u * hw, yb + cr, zs))
            rb.append((u * hw, yb + cr - 0.18, zs))
        top_g.append(rt)
        bot_g.append(rb)
    hood.smooth_grid(top_g, m['paint'], flip=True)
    hood.smooth_grid(bot_g, m['trim'], flip=False)

    # ---- Front Fenders with Curved Wheel Arches ----
    fend = sc.part('fender_front')
    fend.panel_with_arch(
        x_inner=6.5, x_outer=8.45, z_back=-4.5, z_front=6.6,
        y_bot=2.1, y_top_back=9.55, y_top_front=7.3,
        arch_z=0.0, arch_y=TIRE_R, arch_r=3.45,
        mat=m['paint'], flare_mat=m['trim'], segs=18, side=1.0,
    )
    sc.mirror(fend)

    # ---- 2015 XP130 Signature Trapezoidal Front Bumper, Grille & Swept Headlamps ----
    fb = sc.part('bumper_front')
    bf_grid = []
    for ix in range(15):
        u = -1.0 + 2.0 * ix / 14.0
        x = u * 8.35
        sweep = 1.25 * (u * u) ** 1.7
        z_f = FRONT - sweep
        z_b = 5.6 - sweep * 0.5
        bf_grid.append([
            (x, 2.0, z_b),
            (x, 2.1, z_f - 0.15),
            (x, 3.6, z_f),
            (x, 6.4, z_f - 0.25),
            (x, 6.9, z_f - 0.70),
            (x, 6.9, z_b),
        ])
    fb.smooth_grid(bf_grid, m['paint'], flip=False)
    # Iconic 2015 Yaris large black trapezoidal lower grille + chrome upper bar
    fb.bevel_box(-4.6, 2.35, 7.15, 4.6, 5.35, 7.62, 0.16, m['trim'])
    fb.bevel_box(-5.0, 5.55, 6.95, 5.0, 6.15, 7.42, 0.10, m['chrome'])
    fb.cyl((0.0, 6.1, 7.15), (0.0, 6.1, 7.52), 0.55, 0.50, m['chrome'], segs=16)  # Toyota oval

    hl = sc.part('headlight')
    hl.bevel_box(4.4, 6.25, 5.6, 7.75, 7.75, 6.85, 0.22, m['headlight'])
    hl.bevel_box(6.9, 6.35, 5.4, 7.85, 7.35, 6.3, 0.12, m['amber'])
    sc.mirror(hl)

    # ---- Rear Quarter Panels (with Curved Rear Wheel Arches) & Hatchback Roof ----
    rq = sc.part('rear_quarter')
    rq.panel_with_arch(
        x_inner=6.5, x_outer=8.45, z_back=REAR + 1.0, z_front=-21.0,
        y_bot=2.2, y_top_back=10.1, y_top_front=9.9,
        arch_z=rz, arch_y=TIRE_R, arch_r=3.45,
        mat=m['paint'], flare_mat=m['trim'], segs=18, side=1.0,
    )
    sc.mirror(rq)

    roof = sc.part('body_shell')
    # Rocker sills
    roof.bevel_box(-8.35, 2.0, -21.5, 8.35, 3.1, -4.4, 0.16, m['paint'])
    # Crowned 5-door hatchback roof
    rz_l = [-10.8, -14.0, -20.5, -26.5, -28.6]
    ry_l = [14.55, 14.88, 14.85, 14.55, 14.15]
    rw_l = [6.35, 6.55, 6.55, 6.35, 6.05]
    rtop = [[(u * rw, ry + 0.28 * (1 - u * u), rzp) for u in (-1 + 2 * i / 12.0 for i in range(13))] for rzp, ry, rw in zip(rz_l, ry_l, rw_l)]
    roof.smooth_grid(rtop, m['paint'], flip=True)
    for sx in (1, -1):
        # Sloped A-pillar, B-pillar, C-pillar
        roof.tube([(sx * 7.8, 9.6, -4.6), (sx * 7.0, 12.1, -7.8), (sx * 6.3, 14.55, -10.8)], 0.30, m['paint'], segs=10)
        roof.tube([(sx * 8.1, 9.7, -14.0), (sx * 6.55, 14.85, -14.2)], 0.34, m['trim'], segs=8)
        roof.tube([(sx * 8.1, 10.0, -25.0), (sx * 6.25, 14.50, -27.2)], 0.45, m['paint'], segs=10)

    ws = sc.part('windshield')
    ws_g = []
    for f in (0.0, 0.5, 1.0):
        y = 9.55 + (14.55 - 9.55) * f
        z = -4.55 + (-10.8 - -4.55) * f
        hw = 7.6 + (6.25 - 7.6) * f
        ws_g.append([(u * hw, y, z + 0.45 * (1 - u * u)) for u in (-1 + 2 * i / 10.0 for i in range(11))])
    ws.smooth_grid(ws_g, m['glass'], flip=True)

    # Front & Rear 5-door Doors + Glass + Mirrors
    fdoor = sc.part('door_front')
    fdoor.bevel_box(7.6, 3.0, -13.9, 8.48, 9.75, -4.55, 0.14, m['paint'])
    fdoor.bevel_box(8.35, 8.1, -13.1, 8.65, 8.55, -11.9, 0.06, m['paint'])
    sc.mirror(fdoor)

    rdoor = sc.part('door_rear')
    rdoor.bevel_box(7.6, 3.1, -21.2, 8.48, 9.95, -14.0, 0.14, m['paint'])
    rdoor.bevel_box(8.35, 8.2, -20.4, 8.65, 8.65, -19.2, 0.06, m['paint'])
    sc.mirror(rdoor)

    sgl = sc.part('side_glass')
    sgl.smooth_grid([
        [(8.15, 9.75, -24.5), (8.15, 9.75, -5.0)],
        [(7.35, 12.2, -25.5), (7.30, 12.2, -8.0)],
        [(6.50, 14.5, -26.8), (6.45, 14.5, -10.8)],
    ], m['tint'], flip=True)
    sc.mirror(sgl)

    mir = sc.part('mirror')
    mir.bevel_box(8.1, 9.5, -7.2, 9.8, 10.6, -6.3, 0.20, m['paint'])
    sc.mirror(mir)

    # Rear Hatch / Liftgate, Rear Bumper & Taillights
    hatch = sc.part('hatch_liftgate')
    hatch.bevel_box(-7.2, 5.2, REAR + 0.5, 7.2, 10.1, REAR + 1.4, 0.18, m['paint'])
    hatch.quad((-6.2, 10.1, REAR + 1.1), (6.2, 10.1, REAR + 1.1), (5.8, 14.1, -28.7), (-5.8, 14.1, -28.7), m['tint'])
    hatch.bevel_box(-6.0, 13.9, -29.2, 6.0, 14.45, -28.3, 0.12, m['paint'])  # rear roof spoiler

    rb = sc.part('bumper_rear')
    rb.bevel_box(-8.35, 2.3, REAR, 8.35, 5.4, REAR + 1.6, 0.24, m['paint'])

    tl = sc.part('taillight')
    tl.bevel_box(6.7, 7.2, REAR + 0.55, 8.35, 10.2, REAR + 2.2, 0.18, m['taillight'])
    sc.mirror(tl)

    sc.export_glb(out_path)


def build_wiring(out_path):
    """Build realistic bundled 3D Toyota Yaris harnesses, black split-loom trunks, modules & sensors.

    Loom jacket nodes include `_loom_` so garage's viewer auto-fades the black corrugated tape
    in Wiring mode, exposing slim parallel-routed color-coded wires inside every corridor.
    """
    sc = GlbScene()
    m = _mats(sc)
    rz = -WB  # -25.1

    m_loom = sc.mat('y_loom', (0.08, 0.085, 0.095, 1.0), metal=0.05, rough=0.82)
    m_clip = sc.mat('y_clip', (0.18, 0.19, 0.21, 1.0), metal=0.0, rough=0.65)
    w_pnk = sc.mat('y_pnk', (0.92, 0.48, 0.64, 1.0), metal=0.0, rough=0.45)
    w_ppl = sc.mat('y_ppl', (0.48, 0.24, 0.68, 1.0), metal=0.0, rough=0.45)
    w_brn = sc.mat('y_brn', (0.46, 0.28, 0.14, 1.0), metal=0.0, rough=0.45)
    w_gry = sc.mat('y_gry', (0.58, 0.60, 0.63, 1.0), metal=0.0, rough=0.45)
    w_blk = sc.mat('y_blk', (0.12, 0.12, 0.13, 1.0), metal=0.0, rough=0.55)

    def off(pts, dx=0.0, dy=0.0, dz=0.0):
        return [(x + dx, y + dy, z + dz) for (x, y, z) in pts]

    # ---- Modules, fuse blocks, actuators & sensors (per Yaris EWD Section G) ----
    eng_fb = sc.part('engine_fuse_box')
    eng_fb.bevel_box(4.8, 6.5, -1.5, 6.4, 7.9, 0.8, 0.08, m['trim'])

    dash_fb = sc.part('dash_fuse_box')
    dash_fb.bevel_box(5.8, 6.5, -7.8, 6.8, 7.9, -6.5, 0.06, m['white'])

    ecu = sc.part('ecm_module')
    ecu.bevel_box(-6.3, 6.6, -2.5, -4.9, 8.2, -0.8, 0.08, m['alum'])

    abs_act = sc.part('abs_actuator')
    abs_act.bevel_box(-5.6, 6.4, -3.9, -4.2, 7.8, -2.7, 0.08, m['alum'])
    abs_act.cyl((-4.9, 7.8, -3.3), (-4.9, 8.15, -3.3), 0.30, 0.30, m['trim'], segs=12)

    eps_ecu = sc.part('eps_ecu')
    eps_ecu.bevel_box(2.5, 7.2, -7.4, 4.3, 8.0, -6.3, 0.06, m['alum'])

    alt = sc.part('alternator_yaris')
    alt.cyl((-3.5, 5.4, 1.4), (-3.5, 5.4, 2.3), 0.55, 0.55, m['alum'], segs=16)

    starter = sc.part('starter_yaris')
    starter.cyl((0.2, 4.4, 1.3), (1.3, 4.4, 1.3), 0.38, 0.38, m['iron'], segs=14)

    fan = sc.part('cooling_fan')
    fan.cyl((0.0, 5.4, 4.0), (0.0, 5.4, 4.45), 1.35, 1.35, m['trim'], segs=20)

    wiper_m = sc.part('wiper_motor_yaris')
    wiper_m.bevel_box(-1.6, 8.6, -4.2, 0.2, 9.3, -3.5, 0.08, m['trim'])

    hvac_b = sc.part('hvac_blower_yaris')
    hvac_b.cyl((-4.6, 5.8, -6.2), (-4.6, 6.8, -6.2), 0.72, 0.72, m['trim'], segs=16)

    srs_ecu = sc.part('srs_center_sensor')
    srs_ecu.bevel_box(-0.9, 2.8, -10.8, 0.9, 3.6, -9.2, 0.08, m['yellow'])

    srs_fr = sc.part('srs_front_sensor')
    srs_fr.bevel_box(5.0, 6.2, 4.8, 5.6, 6.7, 5.3, 0.04, m['yellow'])
    sc.mirror(srs_fr)

    obd2 = sc.part('obd2_dlc')
    obd2.bevel_box(4.6, 5.8, -8.8, 5.4, 6.2, -8.3, 0.05, m['white'])

    fpump = sc.part('fuel_pump_module')
    fpump.cyl((0.0, 2.5, -21.2), (0.0, 3.1, -21.2), 0.65, 0.65, m['white'], segs=14)

    dome_y = sc.part('dome_lamp_yaris')
    dome_y.bevel_box(-0.8, 14.35, -16.8, 0.8, 14.65, -15.6, 0.08, m['white'])

    wss_f = sc.part('wheel_speed_sensor_f')
    wss_f.cyl((5.85, 3.4, -0.35), (6.05, 3.4, -0.35), 0.09, 0.09, m['trim'], segs=8)
    sc.mirror(wss_f)

    wss_r = sc.part('wheel_speed_sensor_r')
    wss_r.cyl((5.95, 3.3, rz + 0.35), (6.15, 3.3, rz + 0.35), 0.09, 0.09, m['trim'], segs=8)
    sc.mirror(wss_r)

    # ---- Orthogonal hatchback chassis loom corridors ----
    sp_fw = [(6.2, 7.6, -3.7), (0.0, 7.7, -3.7), (-5.8, 7.6, -3.7)]
    sp_fend_l = [(6.2, 7.6, -3.7), (6.2, 7.4, 0.2), (6.2, 7.2, 5.0)]
    sp_fend_r = [(-5.8, 7.6, -3.7), (-5.8, 7.4, -1.6), (-5.8, 7.2, 5.0)]
    sp_core = [(6.2, 7.2, 5.0), (0.0, 7.2, 5.0), (-5.8, 7.2, 5.0)]
    sp_dash = [(6.4, 7.6, -6.9), (3.5, 7.6, -6.9), (0.0, 7.6, -6.9), (-4.6, 7.6, -6.9), (-6.3, 7.6, -6.9)]
    sp_sill_l = [(6.4, 7.4, -6.9), (6.95, 2.9, -6.9), (6.95, 2.9, -14.5), (6.95, 2.9, -22.5), (6.95, 7.8, REAR + 1.5)]
    sp_sill_r = [(-6.3, 7.4, -6.9), (-6.95, 2.9, -6.9), (-6.95, 2.9, -14.5), (-6.95, 2.9, -22.5), (-6.95, 7.8, REAR + 1.5)]
    sp_apillar = [(6.4, 7.7, -6.9), (6.85, 10.6, -7.6), (6.25, 14.3, -10.8), (6.25, 14.4, -16.2), (0.0, 14.45, -16.2)]

    # ---- Black corrugated automotive split-loom trunks (`_loom_` auto-fades in Wiring mode!) ----
    lf = sc.part('wire_loom_engine_room')
    lf.tube(sp_fw, 0.10, m_loom, segs=10)
    lf.tube(sp_fend_l, 0.095, m_loom, segs=10)
    lf.tube(sp_fend_r, 0.095, m_loom, segs=10)
    lf.tube(sp_core, 0.085, m_loom, segs=10)
    lf.cyl((6.2, 7.4, -4.15), (6.2, 7.4, -3.7), 0.26, 0.24, m['tire'], segs=12)   # LH firewall grommet
    lf.cyl((-5.8, 7.4, -4.15), (-5.8, 7.4, -3.7), 0.24, 0.22, m['tire'], segs=12)  # RH firewall grommet
    for cx in (-4.0, -1.5, 1.5, 4.0):
        lf.cyl((cx, 7.65, -3.75), (cx, 7.65, -3.65), 0.13, 0.13, m_clip, segs=8)

    leng = sc.part('wire_loom_1nzfe')
    leng.tube([(-5.6, 7.4, -1.6), (-3.6, 7.9, -0.3), (0.2, 7.9, -0.3)], 0.085, m_loom, segs=8)
    leng.tube([(-3.6, 7.9, -0.3), (-3.5, 5.6, 1.4)], 0.07, m_loom, segs=8)
    leng.tube([(0.2, 7.9, -0.3), (1.8, 6.2, 0.2), (2.2, 5.2, -0.3)], 0.08, m_loom, segs=8)

    ldash = sc.part('wire_loom_dash')
    ldash.tube(sp_dash, 0.115, m_loom, segs=10)
    ldash.tube([(3.5, 7.6, -6.9), (3.5, 8.5, -9.8)], 0.075, m_loom, segs=8)
    ldash.tube([(0.0, 7.6, -6.9), (0.0, 8.1, -8.3)], 0.085, m_loom, segs=8)
    for cx in (-4.8, -2.0, 1.2, 4.5):
        ldash.cyl((cx, 7.6, -6.95), (cx, 7.6, -6.85), 0.14, 0.14, m_clip, segs=8)

    lbody = sc.part('wire_loom_floor_body')
    lbody.tube(sp_sill_l, 0.09, m_loom, segs=10)
    lbody.tube(sp_sill_r, 0.085, m_loom, segs=10)
    lbody.tube(sp_apillar, 0.065, m_loom, segs=8)
    lbody.tube([(6.95, 2.9, -21.2), (0.0, 2.8, -21.2)], 0.065, m_loom, segs=8)
    lbody.tube([(6.95, 7.8, REAR + 1.5), (6.2, 13.8, -28.6), (0.0, 13.8, -28.6), (0.0, 8.5, REAR + 1.0)], 0.065, m_loom, segs=8)
    # 4 door jamb rubber looms
    for sx in (1, -1):
        lbody.tube([(sx * 6.95, 4.8, -6.9), (sx * 7.55, 4.8, -7.2), (sx * 7.55, 4.8, -11.5)], 0.065, m_loom, segs=8)
        lbody.tube([(sx * 6.95, 4.9, -14.5), (sx * 7.55, 4.9, -14.8), (sx * 7.55, 4.9, -19.0)], 0.06, m_loom, segs=8)

    # ---- Slim parallel-routed factory wire circuits INSIDE the looms (r = 0.025!) ----
    rw = 0.025

    # 1. Main battery power & Fusible Link Block (120A ALT, 60A MAIN, 50A EPS, 50A ABS)
    w = sc.part('wire_main_power')
    w.tube([(4.4, 7.7, 2.2), (5.5, 7.4, 0.6), (6.2, 7.45, -1.0), (6.2, 7.45, -3.7), (6.35, 7.55, -6.9)], 0.040, m['red'], segs=8)

    # 2. Starting & Charging (Alternator 120A ALT + Starter 30A ST)
    w = sc.part('wire_start_charge')
    w.tube([(4.4, 7.7, 2.2), (3.4, 6.4, 2.0), (0.9, 4.5, 1.3)], 0.044, w_blk, segs=8)
    w.tube([(5.5, 7.3, 0.2), (6.15, 7.22, 5.0), (-3.5, 7.22, 5.0), (-3.5, 5.5, 1.8)], 0.036, m['white'], segs=6)

    # 3. 1NZ-FE Ignition Coils, Injectors & ECM Harness
    w = sc.part('wire_1nzfe_ecm')
    w.tube([(-5.6, 7.4, -1.6), (-3.6, 7.92, -0.3), (-3.0, 8.1, 0.0), (0.0, 8.1, 0.0)], rw, m['green'], segs=6)
    w.tube([(-5.6, 7.35, -1.6), (-3.6, 7.85, -0.3), (-3.0, 7.3, 1.4), (0.0, 7.3, 1.4)], rw, m['orange'], segs=6)

    # 4. U340E Automatic Transaxle Solenoid & P/N Switch Harness
    w = sc.part('wire_u340e_trans')
    w.tube([(-5.6, 7.3, -1.6), (-3.6, 7.82, -0.3), (0.2, 7.82, -0.3), (1.8, 6.2, 0.2), (2.2, 5.2, -0.3)], rw, w_ppl, segs=6)

    # 5. OBD2 DLC3 & CAN Bus Twisted Pair
    w = sc.part('wire_obd2_can')
    w.tube([(-5.6, 7.45, -1.6), (-5.8, 7.62, -3.7), (6.2, 7.62, -3.7), (6.3, 7.62, -6.9), (5.0, 7.62, -6.9), (5.0, 6.0, -8.5)], rw, m['blue'], segs=6)

    # 6. Yellow SRS Airbags (Center Sensor -> Front Impact Sensors, Spiral Cable/Driver, Seat Side Airbags)
    w = sc.part('wire_srs_airbag')
    w.tube([(0.0, 3.3, -10.0), (0.0, 3.3, -7.2), (3.5, 7.55, -6.9), (3.5, 8.6, -9.9), (3.5, 8.8, -10.6)], 0.036, m['yellow'], segs=8)
    w.tube([(0.0, 3.3, -10.0), (3.3, 4.4, -12.5)], rw, m['yellow'], segs=6)
    w.tube([(0.0, 3.3, -10.0), (-3.3, 4.4, -12.5)], rw, m['yellow'], segs=6)
    w.tube([(0.0, 3.3, -7.2), (6.15, 7.55, -6.9), (6.15, 7.35, -3.7), (6.15, 7.15, 5.0), (5.3, 6.5, 5.0)], rw, m['yellow'], segs=6)
    w.tube([(5.3, 7.15, 5.0), (-5.3, 7.15, 5.0), (-5.3, 6.5, 5.0)], rw, m['yellow'], segs=6)

    # 7. ABS / VSC Skid Control & All 4 Wheel Speed Sensors
    w = sc.part('wire_abs_vsc')
    w.tube([(-4.9, 7.4, -3.3), (-5.75, 7.35, -0.35), (-5.95, 3.4, -0.35)], rw, w_brn, segs=6)
    w.tube([(-4.9, 7.45, -3.3), (6.15, 7.55, -3.7), (6.15, 7.35, -0.35), (5.95, 3.4, -0.35)], rw, w_pnk, segs=6)
    w.tube([(-4.9, 7.42, -3.3), (6.2, 7.52, -3.7)] + off(sp_sill_l[:-1], 0.03, 0.02, 0.0) + [(6.05, 3.3, rz + 0.35)], rw, m['green'], segs=6)
    w.tube([(-4.9, 7.38, -3.3), (-5.8, 7.52, -3.7)] + off(sp_sill_r[:-1], -0.03, 0.02, 0.0) + [(-6.05, 3.3, rz + 0.35)], rw, w_gry, segs=6)

    # 8. Electric Power Steering (50A EPS -> EPS ECU -> Column Motor)
    w = sc.part('wire_eps_power')
    w.tube([(5.5, 7.35, -0.8), (6.22, 7.52, -3.7), (6.35, 7.52, -6.9), (3.5, 7.58, -6.9)], 0.038, m['blue'], segs=6)

    # 9. Headlights, Turn Signals & Rear Tail/Stop Lamps
    w = sc.part('wire_exterior_lamps')
    w.tube([(6.3, 7.64, -6.9), (6.22, 7.45, -3.7), (6.22, 7.22, 5.0), (6.2, 7.0, 6.2)], rw, m['red'], segs=6)
    w.tube([(6.22, 7.24, 5.0), (-6.2, 7.24, 5.0), (-6.2, 7.0, 6.2)], rw, m['orange'], segs=6)
    w.tube(off(sp_sill_l, -0.02, 0.02, 0.0) + [(7.4, 8.6, REAR + 1.4)], rw, w_brn, segs=6)
    w.tube([(6.95, 7.8, REAR + 1.5), (-6.95, 7.8, REAR + 1.5), (-7.4, 8.6, REAR + 1.4)], rw, m['green'], segs=6)

    # 10. Cooling Fan & HVAC Blower (30A RDI / 40A HTR)
    w = sc.part('wire_cooling_hvac')
    w.tube([(5.6, 7.3, 0.2), (6.18, 7.18, 5.0), (0.0, 7.18, 5.0), (0.0, 5.4, 4.2)], rw, m['green'], segs=6)
    w.tube([(6.35, 7.58, -6.9), (-4.6, 7.58, -6.9), (-4.6, 6.4, -6.2)], rw, m['orange'], segs=6)

    # 11. Front & Rear Hatch Wipers
    w = sc.part('wire_wipers_yaris')
    w.tube([(6.35, 7.66, -6.9), (3.5, 7.66, -6.9), (6.15, 7.66, -3.7), (-0.7, 7.72, -3.7), (-0.7, 8.9, -3.8)], rw, m['blue'], segs=6)
    w.tube(off(sp_sill_l, 0.02, -0.02, 0.0) + [(6.2, 13.8, -28.6), (0.0, 13.8, -28.6), (0.0, 8.5, REAR + 1.0)], rw, w_pnk, segs=6)

    # 12. Fuel Pump & Sender (Under Rear Seat)
    w = sc.part('wire_fuel_pump_yaris')
    w.tube([(6.35, 7.48, -6.9), (6.92, 2.92, -6.9), (6.92, 2.92, -21.2), (0.0, 2.85, -21.2)], rw, w_ppl, segs=6)

    # 13. Power Doors, Locks & Overhead Dome Lamp (15A DOME)
    w = sc.part('wire_doors_dome')
    w.tube(off(sp_apillar, 0.0, 0.02, 0.0), rw, m['white'], segs=6)
    for sx in (1, -1):
        w.tube([(sx * 6.95, 4.82, -6.9), (sx * 7.55, 4.82, -7.2), (sx * 7.55, 4.82, -11.5)], rw, m['red'], segs=6)
        w.tube([(sx * 6.95, 4.92, -14.5), (sx * 7.55, 4.92, -14.8), (sx * 7.55, 4.92, -19.0)], rw, m['red'], segs=6)

    # 14. ATOTO Android Head Unit & 6-Speaker Audio (Eclipse doors, Kicker A-pillars, Pioneer rear doors)
    w = sc.part('wire_atoto_audio')
    w.tube([(6.35, 7.54, -6.9), (0.0, 7.54, -6.9), (0.0, 8.1, -8.3)], rw, m['red'], segs=6)
    w.tube([(0.0, 7.64, -6.9), (6.4, 7.64, -6.9), (6.85, 10.6, -7.6)], rw, m['blue'], segs=6)
    w.tube([(0.0, 7.64, -6.9), (-6.3, 7.64, -6.9), (-6.85, 10.6, -7.6)], rw, m['blue'], segs=6)
    w.tube([(0.0, 7.50, -6.9), (6.95, 7.45, -6.9), (6.95, 4.8, -6.9), (7.3, 4.8, -9.2)], rw, m['white'], segs=6)
    w.tube([(0.0, 7.50, -6.9), (-6.95, 7.45, -6.9), (-6.95, 4.8, -6.9), (-7.3, 4.8, -9.2)], rw, m['white'], segs=6)
    w.tube([(6.95, 2.94, -6.9), (6.95, 2.94, -14.5), (7.3, 4.9, -18.5)], rw, w_gry, segs=6)
    w.tube([(-6.95, 2.94, -6.9), (-6.95, 2.94, -14.5), (-7.3, 4.9, -18.5)], rw, w_gry, segs=6)

    sc.export_glb(out_path)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        b = os.path.join(tmp, 'base.glb')
        d = os.path.join(tmp, 'body.glb')
        w = os.path.join(tmp, 'wiring.glb')
        build_base(b)
        build_body(d)
        build_wiring(w)
        for name, path in (('base', b), ('body', d), ('wiring', w)):
            subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, name, path], check=True)


if __name__ == '__main__':
    main()
