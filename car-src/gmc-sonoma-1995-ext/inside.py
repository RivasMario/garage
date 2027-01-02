"""What turns inside the 4.3L V6, the 4L60-E and the rear axle of both Sonomas, for the see-through views of Drive.

    python3 car-src/gmc-sonoma-1995-ext/build.py inside            # builds model/inside.glb.txt

Published sizes of the 4.3L: bore 4.00 in, stroke 3.48 in, rod 5.70 in, V of 90 degrees, each pair of crank pins split by 30 degrees, firing order 1-6-5-4-3-2,
cylinders 1-3-5 on the driver's side. Axle: 7.5 in ring gear with 40 teeth, pinion with 13 (3.08). The cylinders stand as far apart as the spark plugs of our
block, which is more than on the real one. The gearbox shows converter, input drum and output shaft only, without its planetary gears. Other shapes are estimates.
"""
import math

import ac
from chassis import paints
from engine import TAU, around, bolt, lathe, plus, soft, unit

CRANK_Y, CAM = 5.2, 1.148                                                       # crankshaft above the ground, camshaft above the crankshaft
STROKE, ROD, BORE, DECK = .884, 1.448, 1.016, 2.29
PAIRS, OFF = (.9, -.8, -2.5), .12                                               # pairs of cylinders from the front, and how far each bank stands off the middle
ORDER = (1, 6, 5, 4, 3, 2)
RAD = math.pi / 180
LIFT, RATIO = .105, 1.5                                                         # valve lift and rocker arm ratio
LINE = unit((0, 4.42 - CRANK_Y, -11.75 + 3.7))                                  # crankshaft to driveshaft, down to the rear


def cylinders():
    for i in range(1, 7):
        bank, fires = (45 if i % 2 else 135), ORDER.index(i) * 120
        yield dict(name=i, bank=bank, side=1 if i % 2 else -1, fires=fires, throw=(bank + fires) % 360, z=PAIRS[(i - 1) // 2] + (OFF if i % 2 else -OFF))


def pins(c):
    """Crank pin and piston pin where the crankshaft stands at 0, seen from the crankshaft: the same sum as in js/drive.js."""
    u = (math.cos(c['bank'] * RAD), math.sin(c['bank'] * RAD))
    p = (math.cos(c['throw'] * RAD) * STROKE / 2, math.sin(c['throw'] * RAD) * STROKE / 2)
    a = p[0] * u[0] + p[1] * u[1]
    h = a + math.sqrt(ROD ** 2 - (STROKE / 2) ** 2 + a * a)
    return p, (u[0] * h, u[1] * h), u


def web(part, throws, z0, z1, mat):
    """Cheek of the crankshaft: around the pin on one side, a counterweight on the other."""
    def wave(t):
        r = .22
        for a in throws:
            d = (t - a * RAD + math.pi) % TAU - math.pi
            if abs(math.sin(d)) * STROKE / 2 < .22 and math.cos(d) > 0:
                r = max(r, STROKE / 2 * math.cos(d) + math.sqrt(.22 ** 2 - (STROKE / 2 * math.sin(d)) ** 2))
            r = max(r, .70 * min(1, max(0, (abs(d) - 1.75) / .12)))
        return r
    lathe(part, (0, CRANK_Y, 0), 'z', [(0, z0), (1, z0), (1, z1), (0, z1)], mat, 96, wave)


def crankshaft(p, m, k):
    steel, cy = m['steel'], list(cylinders())
    o = (0, CRANK_Y, 0)
    for i, z in enumerate(PAIRS):
        a, b = cy[2 * i], cy[2 * i + 1]
        web(p, [a['throw']], z + .25, z + .39, steel)
        web(p, [a['throw'], b['throw']], z - .02, z + .02, steel)
        web(p, [b['throw']], z - .39, z - .25, steel)
        for c, z0, z1 in ((a, z + .02, z + .25), (b, z - .25, z - .02)):
            q = pins(c)[0]
            lathe(p, (q[0], CRANK_Y + q[1], 0), 'z', [(.143, z0), (.143, z1)], m['chrome'], 28)
    ends = [2.38] + [e for z in PAIRS for e in (z + .39, z - .39)] + [-3.50]
    for z1, z0 in zip(ends[::2], ends[1::2]):
        lathe(p, o, 'z', [(0, z0), (.156, z0), (.156, z1), (0, z1)], m['chrome'], 32)
    sprocket(p, 0, 18, .19, m)
    lathe(p, o, 'z', [(0, -3.56), (1.48, -3.56), (1.48, -3.60), (0, -3.60)][::-1], steel, 64)                       # flexplate with the starter's ring gear
    ac.ring(p, o, 0, TAU - 1e-4, 1.48, 1.56, -3.64, -3.52, steel, 72)
    for i in range(72):
        t = TAU * i / 72
        q = around(o, 'z')[0](1.58, 0, t)
        soft(p, (q[0] - .018, q[1] - .018, -3.64), (q[0] + .018, q[1] + .018, -3.52), .006, steel, None, 1)
    for i in range(6):
        q = around(o, 'z')[0](.95, 0, TAU * i / 6)
        for z, d in ((-3.555, 1), (-3.605, -1)):
            lathe(p, (q[0], q[1], z), (0, 0, d), [(.2, 0), (0, .001)], k['hole'], 20)


def sprocket(p, up, teeth, r, m):
    o = (0, CRANK_Y + up, 0)
    lathe(p, o, 'z', [(0, 2.12), (r - .03, 2.12), (r - .03, 2.26), (0, 2.26)], m['steel'], 48)
    at = around(o, 'z')[0]
    for i in range(teeth):
        t = TAU * i / teeth
        q = at(r - .015, 0, t)
        soft(p, (-.03, -.02, 2.14), (.03, .02, 2.24), .008, m['steel'], lambda x, y, z, q=q, t=t: (q[0] + x * math.cos(t) - y * math.sin(t), q[1] + x * math.sin(t) + y * math.cos(t), z), 1)
    q = at(r * .68, 0, math.pi / 2 if not up else -math.pi / 2)                  # timing marks face each other
    lathe(p, (q[0], q[1], 2.262), 'z', [(.028, 0), (0, .004)], m['yellow'], 14)


def piston(p, c, m, k):
    _, w, u = pins(c)
    at, d = (w[0], CRANK_Y + w[1], c['z']), (u[0], u[1], 0)
    r = BORE / 2 - .004
    prof = [(.44, -.24), (r, -.24), (r, .10)]
    for h in (.13, .20, .27):
        prof += [(r, h), (r - .03, h), (r - .03, h + .03), (r, h + .03)]
    lathe(p, at, d, prof + [(r, .385), (r - .02, .40)], m['alum'], 48)
    lathe(p, at, d, [(r - .02, .40), (.34, .40), (.32, .37), (0, .37)], k['cast'], 40)          # crown with its shallow dish
    lathe(p, at, d, [(0, .22), (.42, .22), (.44, -.24)], k['cast'], 40)
    lathe(p, (at[0], at[1], at[2] - .40), 'z', [(0, 0), (.09, 0), (.09, .80), (0, .80)], m['chrome'], 20)


def rod(p, c, m, k):
    a, b, _ = pins(c)
    z, a, b = c['z'], (a[0], a[1] + CRANK_Y), (b[0], b[1] + CRANK_Y)
    # the big end stays on its own half of the split pin
    o = ((a[0]), a[1], 0)
    z0, z1 = z - .09, z + .09
    ac.ring(p, o, 0, TAU - 1e-4, .145, .225, z0, z1, m['steel'], 36)
    ac.ring(p, (b[0], b[1], 0), 0, TAU - 1e-4, .09, .15, z0, z1, m['steel'], 28)
    d = unit((b[0] - a[0], b[1] - a[1], 0))
    ac.beam(p, (a[0] + d[0] * .2, a[1] + d[1] * .2), (b[0] - d[0] * .13, b[1] - d[1] * .13), .15, z - .05, z + .05, m['steel'], .02)
    for s in (1, -1):                                                           # bolts of the cap
        e = (a[0] - d[1] * s * .22, a[1] + d[0] * s * .22)
        ac.beam(p, (e[0] - d[0] * .17, e[1] - d[1] * .17), (e[0] + d[0] * .15, e[1] + d[1] * .15), .07, z - .04, z + .04, k['cast'], .015)


def valves():
    """Places of both valves of a cylinder, seen from the crankshaft. The stem leans 23 degrees from the cylinder, and its rocker arm turns beside it."""
    for c in cylinders():
        s = c['side']
        turn = lambda x, y, s=s: (s * x, y)
        lean = (math.cos(68 * RAD), math.sin(68 * RAD))
        into = (-lean[1], lean[0])
        head = (1.65 - .02, 1.65 + .03)
        tip = (head[0] + 1.24 * lean[0], head[1] + 1.24 * lean[1])
        pivot = (tip[0] + .22 * into[0], tip[1] + .22 * into[1])
        push = (pivot[0] + .22 / RATIO * into[0], pivot[1] + .22 / RATIO * into[1])
        way = math.atan2(push[1] - CAM, push[0])
        for kind, dz, peak in (('ex', .24, 248), ('in', -.24, 468)):
            angle = math.degrees(way) if s > 0 else 180 - math.degrees(way)
            peak = (c['fires'] + peak) % 720
            off = min(peak, 720 - peak)
            was = LIFT * math.cos(off * .67 * RAD) ** 1.5 if off < 134 else 0       # how far it is open while the crankshaft stands at 0
            yield dict(was=was, c=c, kind=kind, z=c['z'] + (dz if (c['name'] - 1) // 2 != 1 else -dz), peak=peak, head=turn(*head), tip=turn(*tip), pivot=turn(*pivot), push=turn(*push), lean=turn(*lean), angle=angle,
                       rod=(math.cos(angle * RAD), math.sin(angle * RAD)), name='%s_%d' % (kind, c['name']))


def valve(p, v, m, k):
    d = (*v['lean'], 0)
    at = plus((v['head'][0], CRANK_Y + v['head'][1], v['z']), d, -v['was'])
    big = .245 if v['kind'] == 'in' else .19
    lathe(p, at, d, [(0, 0), (big, 0), (big, .03), (.10, .13), (.045, .22), (.045, 1.24), (0, 1.24)], k['brass'] if v['kind'] == 'ex' else m['chrome'], 28)
    lathe(p, at, d, [(.05, 1.10), (.16, 1.12), (.16, 1.17), (.05, 1.19)], m['steel'], 24)      # retainer


def rocker(p, v, m, k):
    a, b, o = ((q[0], q[1] + CRANK_Y) for q in (plus(v['tip'], v['lean'], -v['was']), plus(v['push'], v['rod'], v['was'] / RATIO), v['pivot']))
    ac.beam(p, a, b, .16, v['z'] - .09, v['z'] + .09, m['steel'], .035)
    lathe(p, (o[0], o[1], v['z'] - .11), 'z', [(0, 0), (.085, 0), (.085, .22), (0, .22)], k['cast'], 20)


def pushrod(p, v, m, k):
    d = (*v['rod'], 0)
    o = plus((0, CRANK_Y + CAM, v['z']), d, v['was'] / RATIO)
    long = math.dist(v['push'], (0, CAM))
    lathe(p, o, d, [(0, .115), (.105, .115), (.105, .80), (.05, .82), (.05, .84), (.04, .84), (.04, long), (0, long)], m['steel'], 18)


def camshaft(p, m, k):
    o = (0, CRANK_Y + CAM, 0)
    lathe(p, o, 'z', [(0, -3.35), (.085, -3.35), (.085, 2.34), (0, 2.34)], k['cast'], 24)
    for z in (1.75, .05, -1.65, -3.25):
        lathe(p, o, 'z', [(0, z - .09), (.16, z - .09), (.16, z + .09), (0, z + .09)], m['chrome'], 32)
    for v in valves():
        top = (v['angle'] + v['peak'] / 2) * RAD                                # where the lobe points while the crankshaft stands at 0

        def wave(t):
            d = abs((t - top + math.pi) % TAU - math.pi) * 2 / RAD              # degrees of the crankshaft
            return .115 + (LIFT / RATIO * math.cos(d * .67 * RAD) ** 1.5 if d < 134 else 0)
        lathe(p, o, 'z', [(0, v['z'] - .08), (1, v['z'] - .08), (1, v['z'] + .08), (0, v['z'] + .08)], m['copper'], 64, wave)
    sprocket(p, CAM, 36, .38, m)


def chain(p, m, k):
    was, ac.BELT = ac.BELT, (2.13, 2.25)
    ac.belt(p, [(0, CRANK_Y, .19, 1), (0, CRANK_Y + CAM, .38, 1)], k['black'], .05)
    ac.BELT = was


def turned(p, prof, mat, n=56):
    lathe(p, (0, CRANK_Y, -3.7), LINE, prof, mat, n)


def lugs(p, r, h0, h1, n, size, mat):
    at, way = around((0, CRANK_Y, -3.7), LINE)
    for i in range(n):
        t = TAU * i / n
        u, v = way(1, 0, t), way(1, 0, t + math.pi / 2)
        soft(p, (r - size, -size, h0), (r + size, size, h1), size * .3, mat, lambda x, y, z, u=u, v=v: plus(plus(plus((0, CRANK_Y, -3.7), u, x), v, y), LINE, z), 1)


def converter(p, m, k):
    turned(p, [(0, .10), (.30, .10), (.34, .18), (1.05, .20), (1.36, .32), (1.44, .50), (1.44, .82), (1.34, 1.05), (.95, 1.28), (.50, 1.36), (.34, 1.38), (.34, 1.80), (0, 1.80)], m['steel'], 64)
    lugs(p, 1.15, .06, .24, 3, .13, k['cast'])
    lugs(p, 1.45, .56, .76, 24, .03, k['cast'])


def gear_input(p, m, k):
    turned(p, [(0, 1.80), (.13, 1.80), (.13, 2.40), (.90, 2.44), (.98, 2.52), (.98, 3.55), (.90, 3.60), (.13, 3.62), (.13, 3.75), (0, 3.75)], m['copper'])
    lugs(p, .99, 2.60, 3.48, 20, .035, m['copper'])


def gear_output(p, m, k):
    turned(p, [(0, 3.80), (.84, 3.84), (.90, 3.90), (.90, 4.85), (.82, 4.92), (.30, 4.98), (.17, 5.05), (.17, 8.06), (0, 8.06)], m['alum'])
    lugs(p, .91, 3.98, 4.78, 16, .045, m['alum'])
    turned(p, [(.17, 5.60), (.44, 5.60), (.44, 5.78), (.17, 5.78)], m['steel'])                # parking gear
    lugs(p, .46, 5.60, 5.78, 9, .07, m['steel'])


def ring_gear(p, m, k, L):
    o = (0, 3.44, L)
    lathe(p, o, 'x', [(.60, .36), (.93, .30), (.95, .33), (.95, .48), (.60, .50), (.60, .36)], m['steel'], 80)
    lathe(p, o, 'x', [(.17, -.78), (.30, -.76), (.30, -.55), (.50, -.48), (.52, .34), (.62, .36), (.62, .56), (.30, .60), (.30, .78), (.17, .80)], k['cast'], 48)
    at = around(o, 'x')[0]
    for i in range(40):
        a = TAU * i / 40
        u, v = (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))
        soft(p, (.62, -.035, .27), (.93, .035, .34), .012, m['steel'], lambda x, y, z, u=u, v=v: (z, o[1] + u[1] * x + v[1] * (y + (x - .78) * .5), o[2] + u[2] * x + v[2] * (y + (x - .78) * .5)), 1)
    for i in range(8):
        q = around(o, 'x')[0](.57, .56, TAU * i / 8)
        bolt(p, q, 'x', .045, m, .07)
    for i in range(2):                                                          # open windows of the case
        q = at(.515, -.08, TAU * i / 2)
        lathe(p, q, tuple(b - a for a, b in zip(o, at(.515, 0, TAU * i / 2))), [(.22, 0), (0, .006)], k['hole'], 20)


def pinion(p, m, k, L):
    o = (0, 3.44, L)
    lathe(p, o, 'z', [(0, .58), (.19, .58), (.25, .92), (.14, .95), (.14, 2.05), (0, 2.05)], m['chrome'], 40)
    for i in range(13):
        a = TAU * i / 13
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        soft(p, (.14, -.032, .60), (.29, .032, .92), .012, m['chrome'], lambda x, y, z, u=u, v=v: ((u[0] * x + v[0] * (y + (z - .76) * .4)) * (.8 + (z - .6) * .62), o[1] + (u[1] * x + v[1] * (y + (z - .76) * .4)) * (.8 + (z - .6) * .62), L + z), 1)
    for z in (1.05, 1.62):
        lathe(p, o, 'z', [(.14, z), (.32, z), (.32, z + .2), (.14, z + .2)], k['cast'], 36)


def build(out_path, variant='ext'):
    import sonoma_model as sm
    sc = sm.GlbScene()
    sc.outward = True
    m = sm._make_materials(sc, sm.SPECS[variant]['paint'])
    k = {**paints(sc), **__import__('engine').paints(sc)}
    L = -sm.SPECS[variant]['wheelbase']
    for name, make in (('crankshaft', crankshaft), ('camshaft', camshaft), ('timing_chain', chain), ('torque_converter', converter), ('gear_input', gear_input), ('gear_output', gear_output)):
        make(sc.part(name), m, k)
    ring_gear(sc.part('ring_gear'), m, k, L)
    pinion(sc.part('pinion_gear'), m, k, L)
    for c in cylinders():
        piston(sc.part('piston_%d' % c['name']), c, m, k)
        rod(sc.part('rod_%d' % c['name']), c, m, k)
    for v in valves():
        valve(sc.part('valve_' + v['name']), v, m, k)
        rocker(sc.part('rocker_' + v['name']), v, m, k)
        pushrod(sc.part('pushrod_' + v['name']), v, m, k)
    used = sorted({q for p in sc.parts for q in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(q): v for q, v in p.prims.items()}
    sc.export_glb(out_path)


def motion():
    """The same engine as numbers for data/inside.js."""
    n = lambda *q: [round(a, 4) for a in q]
    out = dict(at=[0, CRANK_Y, 0], tilt=0, stroke=STROKE, rod=ROD, pistons=['piston_'], rods=['rod_'],
               cylinders=[dict(name=str(c['name']), bank=c['bank'], throw=c['throw'], z=round(c['z'], 3)) for c in cylinders()], valves=[])
    for v in valves():
        out['valves'].append(dict(peak=v['peak'], high=LIFT, parts=[
            dict(nodes=['valve_' + v['name']], slide=n(-v['lean'][0], -v['lean'][1], 0)),
            dict(nodes=['rocker_' + v['name']], at=n(*v['pivot'], v['z']), turn=round(-v['c']['side'] / .22, 3)),
            dict(nodes=['pushrod_' + v['name']], slide=n(v['rod'][0] / RATIO, v['rod'][1] / RATIO, 0))]))
    return out


if __name__ == '__main__':
    import json
    print('// Made by car-src/gmc-sonoma-1995-ext/inside.py: what moves inside the 4.3L V6, seen from the middle of the crankshaft. 1 = 10 cm, angles in degrees of the crankshaft\nexport const engine = ' + json.dumps({k: v for k, v in motion().items() if k != 'valves'})[:-1] + ', valves: [\n' + ''.join('  ' + json.dumps(v) + ',\n' for v in motion()['valves']) + '] };')
