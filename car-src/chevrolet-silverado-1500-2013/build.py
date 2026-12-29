"""Builds the 3D model of the 2013 Silverado 1500 LT Crew Cab. Run from the repo's folder:

    python3 car-src/chevrolet-silverado-1500-2013/build.py OUT_FOLDER [SCAN.glb]

It writes base.glb and pictures. SCAN.glb, from car-src/tools/scan.py fit, is only for a picture to compare with.
App units: 1 = 10 cm, x to the truck's left, y up, z forward, 0 at the middle of the front axle on the ground."""
import math, os, sys
sys.path.insert(0, 'car-src/tools')
import model as m  # first: it brings bpy
import bpy
import numpy as np

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
scan = m.load(sys.argv[2]) if len(sys.argv) > 2 else None

paint, dark = m.material('paint', (.17, .008, .018), .35, .28), m.material('dark', (.02, .02, .022), 0, .85)
glass, chrome = m.material('glass', (.025, .035, .045), .1, .08), m.material('chrome', (.72, .73, .75), 1, .18)
lamp, red, amber = m.material('lamp', (.8, .83, .86), .3, .12), m.material('red_lens', (.5, .01, .015), 0, .2), m.material('amber_lens', (.85, .3, .02), 0, .25)
rim, liner = m.material('rim', (.55, .56, .58), .8, .35), m.material('bed_liner', (.045, .045, .05), 0, .8)
at = lambda z, table: float(np.interp(z, *zip(*sorted(table))))


def shade(o, angle=32):
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o


def loft(name, rings, mat):
    """A closed solid through rings with the same number of points, given as x, y, z."""
    n = len(rings[0])
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    return shade(m.add(name, [m.at(*p) for r in rings for p in r], faces + [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))], mat))


def box(name, x, y, z, mat):
    return loft(name, [[(x[0], y[0], c), (x[1], y[0], c), (x[1], y[1], c), (x[0], y[1], c)] for c in z], mat)


def sweep(name, path, profile, mat):
    """`profile`, as (outward, up), along `path`, as (x, z) seen from above, going from the truck's left to its right around the front, and back along the rear."""
    p, rings = np.array(path, float), []
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        nx, nz = np.array((d[1], -d[0])) / np.linalg.norm(d)
        rings.append([(p[i][0] + nx * u, y, p[i][1] + nz * u) for u, y in profile])
    return loft(name, rings, mat)


def surface(name, rows, mat):
    n = len(rows[0])
    return shade(m.add(name, [m.at(*p) for r in rows for p in r], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)], mat))


def join(name, parts):
    with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts):
        bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    return parts[0]


def cut(o, tools):
    for t in tools:
        b = o.modifiers.new('cut', 'BOOLEAN')
        b.object, b.operation, b.solver, b.material_mode = t, 'DIFFERENCE', 'EXACT', 'TRANSFER'
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=b.name)
        bpy.data.objects.remove(t)
    return shade(o)


def side_prism(outline, x0, x1):
    """A shape drawn on the side of the truck as (z, y), pushed from x0 to x1."""
    return loft('tool', [[(x, y, z) for z, y in outline] for x in (x0, x1)], dark)


both = lambda f: [f(1), f(-1)]
mirror = lambda path: path + [(-x, z) for x, z in path[::-1] if x > 0]        # from the truck's left round to its right

# ---- lower body: fenders, hood and doors. Half widths by height, from the scan
SIDE = [(4.3, 9.05), (5, 9.4), (6, 9.7), (7, 9.95), (7.6, 10), (8, 9.95), (9, 10.05), (10, 10), (11, 9.8), (11.6, 9.6)]
FRONT = [(0, 9.35), (2, 9.3), (4, 9.1), (5.5, 8.8), (6.8, 8.35), (7.6, 7.8), (8.4, 6.95), (9.1, 6), (9.55, 5.1)]       # the nose from above: x, z
NOSE = [(z, x) for x, z in FRONT]
HOOD = [(8.4, 11.25), (8, 11.5), (7, 11.75), (6, 11.95), (4, 12.25), (2, 12.5), (0, 12.75), (-2, 13), (-4, 13.2), (-5.2, 13.25)]
rings = []
for z in [8.35, 8, 7.5, 7, 6.5, 6, 5.5, 5, 4, 3, 2, 1, 0, -1, -2, -3, -4, -5.2, -6.4, -10, -14, -18, -22, -26, -27.45]:
    k = min(1, at(z, NOSE) / 10) if z > 5.1 else min(1, .955 + (5.1 - z) * .05)
    top, cab = at(z, HOOD), z < -6
    half = [(x * k * (.975 if z > 3.9 and y < 7.5 else 1), y) for y, x in SIDE]
    if cab:
        half += [(9.55, 12), (9.4, 12.4), (9.2, 12.7), (8.5, 12.72), (4, 12.72), (0, 12.72)]
    else:
        half = [(x, min(y, top - 1.3 + (y - 10) * .3 if y > 10 else y)) for x, y in half]
        half += [(9.25 * k, top - .55), (8.6 * k, top - .22), (7.6 * k, top - .08), (6.9 * k, top - .12), (4 * k, top), (0, top + .08)]
    rings.append([(x, y, z) for x, y in half] + [(-x, y, z) for x, y in half[-2::-1]])
body = loft('body', rings, paint)
FRONT_ARCH = [(-4.25, 4), (-4.2, 6), (-3.95, 7.4), (-3.4, 8.4), (-2.6, 8.95), (-1.4, 9.15), (1.4, 9.15), (2.6, 8.95), (3.4, 8.4), (3.95, 7.4), (4.2, 6), (4.25, 4)]
groove = lambda pts, s: [side_prism([(a[0] - .04, a[1] - .04), (b[0] - .04, b[1] + .04), (b[0] + .04, b[1] + .04), (a[0] + .04, a[1] - .04)] if a[0] == b[0] else
                                    [(a[0], a[1] - .04), (a[0], a[1] + .04), (b[0], b[1] + .04), (b[0], b[1] - .04)], s * 8.95, s * 11) for a, b in zip(pts, pts[1:])]
tools = []
for s in (1, -1):
    tools += [side_prism([(z, y - (1 if y == 4 else 0)) for z, y in FRONT_ARCH], s * 6.9, s * 11)]
    for z in (-5.9, -17, -26.3):                                                   # gaps in front of, between and behind the doors
        tools += groove([(z, 4.9), (z, 12.55 if z < -6 else 11.7)], s)
    tools += groove([(-26.3, 4.9), (-5.9, 4.9)], s)
cut(body, tools)

# ---- the hood: a panel of its own, taken from the top of the body, with the engine bay hollow under it
def panel(half, back, inset, top, bottom, cols=25, rows=25):
    """A block between two heights, given as functions of x and z, that ends in front along the line of the nose."""
    grid = [[(x, back + (float(np.interp(abs(x), *zip(*FRONT))) - inset - back) * v) for x in np.linspace(-half, half, cols)] for v in np.linspace(0, 1, rows)]
    v = [m.at(x, f(x, z), z) for f in (top, bottom) for r in grid for x, z in r]
    n, i = cols * rows, lambda r, c: r * cols + c
    f = [q for r in range(rows - 1) for c in range(cols - 1) for q in ((i(r, c), i(r, c + 1), i(r + 1, c + 1), i(r + 1, c)), (n + i(r, c), n + i(r + 1, c), n + i(r + 1, c + 1), n + i(r, c + 1)))]
    edge = [i(0, c) for c in range(cols)] + [i(r, cols - 1) for r in range(1, rows)] + [i(rows - 1, c) for c in range(cols - 2, -1, -1)] + [i(r, 0) for r in range(rows - 2, 0, -1)]
    f += [(a, n + a, n + b, b) for a, b in zip(edge, edge[1:] + edge[:1])]
    return v, f


skin = {}
def height(x, z):
    if (x, z) not in skin:
        hit = body.ray_cast(m.at(x, 30, z), (0, 0, -1))
        skin[x, z] = hit[1].z if hit[0] else at(z, HOOD) - .6
    return skin[x, z]


hood_top, hood_under = panel(8.3, -4.65, 1.3, height, lambda x, z: height(x, z) - .2), panel(8.36, -4.7, 1.24, lambda x, z: 16, lambda x, z: height(x, z) - .24)
low, wide_bay = panel(6.3, -4.3, 1.75, lambda x, z: 16, lambda x, z: 4, 9, 9), panel(7.8, -4.2, 1.65, lambda x, z: 16.5, lambda x, z: 9.5, 9, 9)     # wider over the wheel housings
cut(body, [m.add('tool', *hood_under, dark), m.add('tool', *low, dark), m.add('tool', *wide_bay, dark)])
shade(m.add('hood', *hood_top, paint))

# ---- the hood's nose, grille and lights follow one line around the front
nose = mirror(FRONT[::-1])
sweep('nose', nose, [(-1.3, 7), (-.12, 7), (-.12, 10.3), (-.2, 10.6), (-.55, 10.85), (-1.3, 11.15)], paint)
part = lambda lo, hi: [(x, float(np.interp(x, *zip(*FRONT)))) for x in np.linspace(hi, lo, 14)]
flip = lambda path, s: path if s > 0 else [(-x, z) for x, z in path[::-1]]
grille = mirror(part(0, 6.75))
join('grille', [sweep('g', grille, [(-.3, 7.25), (-.05, 7.25), (-.05, 10.25), (-.3, 10.25)], dark)] +
     [sweep('g', grille, [(-.2, y), (.12, y), (.16, y + h / 2), (.12, y + h), (-.2, y + h)], chrome) for y, h in ((7.2, .2), (8.35, .75), (10.1, .22))] +
     [sweep('g', grille, [(-.2, y), (.02, y), (.02, y + .07), (-.2, y + .07)], chrome) for y in (7.75, 8.05, 9.4, 9.75)] +
     [sweep('g', flip(part(6.3, 6.85), s), [(-.2, 7.2), (.14, 7.2), (.14, 10.32), (-.2, 10.32)], chrome) for s in (1, -1)])
for s, e in ((1, ''), (-1, '_r')):
    join('headlight' + e, [sweep('h', flip(part(6.95, 9.55), s), [(-.3, 7.55), (.05, 7.55), (.1, 8.9), (.05, 10.2), (-.3, 10.2)], lamp),
                           sweep('h', flip(part(9.15, 9.6), s), [(-.2, 7.65), (.13, 7.65), (.16, 8.9), (.13, 10.1), (-.2, 10.1)], amber),
                           sweep('h', flip(part(7, 9.1), s), [(-.2, 8.8), (.13, 8.8), (.13, 8.92), (-.2, 8.92)], dark)])
BUMPER = [(10.05, 4.35), (10, 5.2), (9.8, 6), (9.45, 7), (8.9, 7.9), (8.2, 8.6), (7, 9.15), (5, 9.5), (2.5, 9.7), (0, 9.75)]
front = mirror(BUMPER)
lower = lambda lo, hi, up: [(x, z + up) for x, z in BUMPER if lo <= x <= hi]
join('front_bumper', [sweep('b', front, [(-.9, 5.6), (-.05, 5.55), (0, 6.2), (-.05, 6.9), (-.3, 7.2), (-.9, 7.2)], chrome),
                      sweep('b', mirror(lower(0, 7, 0)), [(-.9, 3.6), (-.3, 3.6), (-.1, 4.2), (-.1, 5.6), (-.9, 5.6)], paint),
                      sweep('b', mirror(lower(0, 5, 0)), [(-.5, 4.2), (-.04, 4.2), (-.04, 5.1), (-.5, 5.1)], dark),
                      sweep('b', mirror(lower(0, 9.5, -.35)), [(-.9, 2.9), (-.2, 2.9), (0, 3.6), (-.9, 3.6)], dark)] +
     [sweep('b', flip(lower(7, 11, 0), s), [(-.9, 3.6), (-.2, 3.5), (-.03, 4.4), (-.03, 5.6), (-.9, 5.6)], chrome) for s in (1, -1)] +
     [sweep('b', flip(lower(7, 8.6, 0), s), [(-.3, 4.1), (.02, 4.1), (.02, 5.1), (-.3, 5.1)], dark) for s in (1, -1)])

# ---- cab: rings lie flat, one over the other. Height: half width, windshield, back
CAB = [(12.6, 9.2, -4.9, -27.45), (13.2, 8.95, -5.6, -27.4), (14, 8.65, -6.55, -27.3), (15, 8.3, -7.7, -27.15), (16, 7.95, -8.85, -27), (17, 7.6, -10, -26.85), (17.7, 7.35, -10.85, -26.8), (18.1, 7, -11.5, -26.7), (18.4, 6.3, -12.4, -26.3), (18.58, 5, -13.8, -25.2), (18.65, 3, -16, -23)]
wide, bow = (lambda y: at(y, [(a, b) for a, b, _, _ in CAB])), (lambda x, w: 1.35 * (abs(x) / w) ** 2.4)
shield, back = (lambda y: at(y, [(a, c) for a, _, c, _ in CAB])), (lambda y: at(y, [(a, d) for a, _, _, d in CAB]))
rings = []
for y, w, f, b in CAB:
    across = np.linspace(-1, 1, 21) * (w - .35)
    ring = [(x, y, f - bow(x, w)) for x in across] + [(w - .08, y, f - 1.75), (w, y, f - 2.2)] + [(w, y, z) for z in np.linspace(f - 3, b + .9, 12)] + [(w - .1, y, b + .35), (w - .4, y, b + .08)]
    ring += [(x, y, b) for x in np.linspace(w - 1, -w + 1, 12)] + [(-w + .4, y, b + .08), (-w + .1, y, b + .35)] + [(-w, y, z) for z in np.linspace(b + .9, f - 3, 12)] + [(-w, y, f - 2.2), (-w + .08, y, f - 1.75)]
    rings.append(ring)
loft('cab', rings, paint)
ys = np.linspace(13.35, 17.6, 9)
surface('windshield', [[(x, y, shield(y) - bow(x, wide(y)) + .05) for x in np.linspace(-1, 1, 25) * (wide(y) - .75)] for y in ys], glass)
surface('rear_window', [[(x, y, back(y) - .05) for x in np.linspace(-1, 1, 9) * (wide(y) - 1.5)] for y in np.linspace(13.9, 17.4, 7)], glass)
for s, e in ((1, ''), (-1, '_r')):
    pane = lambda name, y0, y1, a, b: surface(name + e, [[(s * (wide(y) + .04), y, z) for z in np.linspace(a(y), b(y), 6)] for y in np.linspace(y0, y1, 9)], glass)
    lean = lambda y: at(y, [(12.85, -8), (14, -8.9), (15, -10), (16, -11.3), (16.9, -12.9), (17.35, -14.2)])
    pane('front_door_glass', 12.85, 17.35, lean, lambda y: -16.3)
    pane('rear_door_glass', 12.85, 17.45, lambda y: -17.8, lambda y: at(y, [(12.85, -25.5), (15, -25.4), (17, -24.9), (17.45, -24.4)]))
    join('mirror' + e, [loft('k', [[(s * x, 13.45 + h * math.sin(t), -7.9 + d * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)] for x, h, d in ((9.75, .5, .4), (10, .75, .6), (10.6, .85, .7), (11.4, .8, .65), (11.75, .5, .4))], dark),
                        box('k', sorted((s * 8.9, s * 9.9)), (12.75, 13.3), (-8.2, -7.5), dark),
                        box('k', sorted((s * 10.05, s * 11.5)), (12.9, 14), (-8.58, -8.5), chrome)])
    join('door_handles' + e, [box('k', sorted((s * 9.6, s * 10.1)), (y, y + .34), (z, z + 2.1), chrome) for y, z in ((10.75, -16.1), (11.15, -25.6))])
    join('running_board' + e, [loft('k', [[(s * (9.35 + r * math.cos(t)), 3.5 + r * .8 * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)] for z, r in ((-27.1, .25), (-26.8, .5), (-5.9, .5), (-5.6, .25))], chrome)] +
         [box('k', sorted((s * 8.95, s * 9.75)), (3.86, 3.94), (z - 2.2, z + 2.2), dark) for z in (-11.2, -21.5)] + [box('k', sorted((s * 6.8, s * 9.2)), (3.4, 3.7), (z - .2, z + .2), dark) for z in (-8, -16.5, -25)])
    box('side_molding' + e, sorted((s * 9.85, s * 10.08)), (7.2, 7.65), (-26, -6.2), paint)

# ---- bed: open on top
WIDE = [(-27.75, .985), (-30, 1), (-42, 1), (-44, .985), (-45, .965), (-46, .94), (-46.6, .915)]
rings = []
for z in [-27.75, -29, -30, -33, -36, -39, -42, -43, -44, -45, -45.6, -46.2, -46.6]:
    k, rail = at(z, WIDE), 13.4 + (-27.75 - z) * .032
    low = .96 if z < -44.5 else 1                                                  # room for the bumper
    half = [(x * k * (low if y < 8 else 1), y) for y, x in SIDE[:-1]] + [(9.95 * k, 11.7), (9.8 * k, 12.4), (9.55 * k, rail - .4), (9.25 * k, rail - .06), (9.0 * k, rail), (8.35, rail), (8.2, rail - .15), (8.2, 8.3), (0, 8.3)]
    rings.append([(x, y, z) for x, y in half] + [(-x, y, z) for x, y in half[-2::-1]])
bed = loft('bed', rings, paint)
bed.data.materials.append(liner)
for f in bed.data.polygons:
    c = f.center
    if abs(c.x) < 8.3 and c.z > 8.2 and abs(f.normal.y) < .5:
        f.material_index = 1
REAR_ARCH = [(z * 1.06 - 36.45, y if y < 5 else y * 1.09) for z, y in FRONT_ARCH]
cut(bed, [side_prism([(z, y - (1 if y == 4 else 0)) for z, y in REAR_ARCH], s * 6.9, s * 11) for s in (1, -1)])
for s, e in ((1, ''), (-1, '_r')):                                                # the housings that stand up inside the bed
    loft('wheel_housing' + e, [[(s * x, y, z) for z, y in ((-41, 8.2), (-40.4, 10.2), (-39.3, 10.9), (-33.6, 10.9), (-32.5, 10.2), (-31.9, 8.2))] for x in (6.3, 8.3)], liner)
box('bed_front', (-8.3, 8.3), (8.2, 13.35), (-28.05, -27.75), paint)
tail = [(-8.3, -46.8), (-4, -46.95), (0, -47), (4, -46.95), (8.3, -46.8)]
join('tailgate', [sweep('t', tail, [(-.75, 7.95), (-.05, 7.95), (0, 8.3), (0, 12.9), (.12, 13.3), (.12, 13.85), (0, 14), (-.75, 14)], paint),
                  box('t', (-1.35, 1.35), (11.85, 12.75), (-47.08, -46.9), chrome), box('t', (-1.1, 1.1), (11.98, 12.35), (-47.12, -47), dark)])
corner = [(8.35, -46.75), (8.8, -46.72), (9.2, -46.55), (9.48, -46.1), (9.68, -45.4), (9.85, -44.6)]
for s, e in ((1, ''), (-1, '_r')):
    c = [(x * s, z) for x, z in corner][::s]
    join('taillight' + e, [sweep('l', c, [(-.35, 8.85), (.12, 8.85), (.17, 10.9), (.05, 13), (-.35, 13)], red), sweep('l', [(x * s, z) for x, z in corner[:4]][::s], [(-.1, 10.5), (.2, 10.5), (.2, 11.15), (-.1, 11.15)], lamp)])
REAR = [(9.95, -44.75), (9.85, -45.8), (9.5, -46.9), (8.6, -47.6), (7, -48.1), (4, -48.35), (0, -48.4)]
rear = [(-x, z) for x, z in REAR] + REAR[-2::-1]
join('rear_bumper', [sweep('r', rear, [(-1.1, 5.7), (-.15, 5.6), (0, 6), (0, 7.4), (-.12, 7.7), (-1.1, 7.7)], chrome), sweep('r', [p for p in rear if abs(p[0]) < 9], [(-1.6, 7.68), (-.2, 7.68), (-.2, 7.8), (-1.6, 7.8)], dark),
                     box('r', (-1.6, 1.6), (6.1, 7.3), (-48.44, -48.2), dark), box('r', (-.35, .35), (4.5, 5.2), (-48, -45), dark), box('r', (-6, 6), (5.2, 5.7), (-47.6, -45), dark)])

# ---- under the truck: only a dark block, an estimate, so that nobody looks through it
join('underbody', [box('u', (-6.8, 6.8), (3.6, 8), (-46, -4.6), dark), box('u', (-7.6, 7.6), (3.5, 4.1), (-4.8, -4.15), dark)] + [box('u', (s * 4.2 - .4, s * 4.2 + .4), (3, 4.4), (-46.5, 7), dark) for s in (1, -1)] + [box('u', (-8, 8), (3.6, 4.3), (z - .35, z + .35), dark) for z in (0, -36.45)])

# ---- engine bay. Places of what is seen from above: the owner's scan of the bay. Oil pan, filter and drain plug: the drawings in the manual, their exact places are estimates
alloy, black, steel = m.material('alloy', (.42, .43, .45), .6, .45), m.material('plastic', (.035, .037, .042), 0, .55), m.material('steel', (.5, .5, .52), .9, .3)
yellow, white, crimson = m.material('yellow', (.85, .6, .03), 0, .4), m.material('filter_white', (.75, .76, .78), .1, .35), m.material('red_cover', (.55, .02, .02), 0, .4)
CX, CRANK = -.9, 6                                                                 # the middle of the engine, and the height of its crankshaft


def tube(name, path, radius, mat, n=14):
    """A round solid along points, with one radius or one for each point."""
    p, rings = np.array(path, float), []
    rad = radius if hasattr(radius, '__len__') else [radius] * len(p)
    side = None
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)) if side is None else side - d * (side @ d)
        side = a / np.linalg.norm(a)
        b = np.cross(d, side)
        rings.append([tuple(p[i] + rad[i] * (side * math.cos(t) + b * math.sin(t))) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(name, rings, mat)


def lathe(name, x, y, profile, mat, n=32, teeth=1):
    """A round part on an axis that points forward: (z, radius) along its outline. `teeth` below 1 cuts slots into it."""
    return loft(name, [[(x + r * k * math.cos(t), y + r * k * math.sin(t), z) for t, k in ((2 * math.pi * i / n, 1 if i % 4 < 2 else teeth) for i in range(n))] for z, r in profile], mat)


def pulley(name, x, y, z, r, mat, wide=.26):
    return lathe(name, x, y, [(z - wide / 2, r * .5), (z - wide / 2, r), (z + wide / 2, r), (z + wide / 2, r * .84), (z, r * .78), (z, r * .34), (z + wide / 2 + .06, r * .3), (z + wide / 2 + .06, r * .1)], mat, 40)


def smooth(points, per=6):
    """A curve through the points."""
    q = np.array(points, float)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in np.arange(per) / per]
    return out + [q[-2]]


def hose(points, radius, mat, clamps=()):
    """A bent hose or cable, with a clamp near the ends named in `clamps` (0 and -1)."""
    path = smooth(points)
    ends = {0: (path[1], path[2]), -1: (path[-2], path[-3])}
    return [tube('h', path, radius, mat, 12)] + [tube('h', [ends[c][0], ends[c][0] + (ends[c][1] - ends[c][0]) * .5], radius * 1.14, steel, 12) for c in clamps]


def belt(name, z, wide, wheels, mat, thick=.07):
    """A belt around (x, y, radius, turn): turn is -1 where its ribs run on the pulley, 1 where its back does."""
    runs = []
    for (x0, y0, r0, s0), (x1, y1, r1, s1) in zip(wheels, wheels[1:] + wheels[:1]):
        r0, r1, d = r0 + thick / 2, r1 + thick / 2, np.array([x1 - x0, y1 - y0])
        a = math.atan2(d[1], d[0]) - math.asin((s1 * r1 - s0 * r0) / np.linalg.norm(d))
        normal = np.array([-math.sin(a), math.cos(a)])
        runs.append((a, np.array([x0, y0]) - normal * s0 * r0, np.array([x1, y1]) - normal * s1 * r1))
    path = []
    for k, (x, y, r, s) in enumerate(wheels):
        a, b = runs[k - 1][0], runs[k][0]
        turn = (b - a) % (2 * math.pi) if s > 0 else -((a - b) % (2 * math.pi))
        steps = max(2, int(abs(turn) / .16))
        path += [(x + s * (r + thick / 2) * math.sin(v), y - s * (r + thick / 2) * math.cos(v), v) for v in np.linspace(a, a + turn, steps)]
    path.append(path[0])
    h, w = thick / 2, wide / 2
    return loft(name, [[(x - u * math.sin(v), y + u * math.cos(v), z + q) for u, q in ((-h, -w), (h, -w), (h, w), (-h, w))] for x, y, v in path], mat)


def rounded(x0, x1, z0, z1, r, y):
    """One level of a box with round corners."""
    return [(cx + r * math.cos(t), y, cz + r * math.sin(t)) for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)) for t in np.radians(np.linspace(a, a + 90, 6))]


def case(x, y, z, mat, r=.18):
    """A box with round corners and a softer top edge."""
    return loft('c', [rounded(x[0] + d, x[1] - d, z[0] + d, z[1] - d, r, h) for h, d in ((y[0], 0), (y[1] - .07, 0), (y[1] - .02, .03), (y[1], .08))], mat)


def bank(s, d0, d1, w0, w1, z0, z1, mat):
    """A block on one side of the V, between two distances from the crankshaft."""
    q = math.sqrt(.5)
    ring = [(CX + s * (d * q + w * q), CRANK + d * q - w * q) for d, w in ((d0, -w0), (d1, -w1), (d1, w1), (d0, w0))]
    return loft('e', [[(x, y, z) for x, y in ring] for z in (z0, z1)], mat)


block = [(1.25, 5.45), (1.45, 6), (2.55, 7.05), (1.2, 8.5), (-1.2, 8.5), (-2.55, 7.05), (-1.45, 6), (-1.25, 5.45)]
join('engine', [loft('e', [[(CX + x, y, z) for x, y in block] for z in (-4.15, 1)], alloy)] +
     [bank(s, 2.3, 3.5, .85, .8, -4.05, .9, alloy) for s in (1, -1)] + [bank(s, 3.5, 4.1, .72, .55, -3.95, .8, black) for s in (1, -1)] +
     [box('e', (CX - .95, CX + .95), (8.5, 10.6), (-3.8, .7), black), case((CX - .95, CX + .95), (10.6, 11.05), (-3.8, .6), black)] +
     [bank(s, 4.1, 4.42, .3, .26, z - .32, z + .32, black) for s in (1, -1) for z in (-3.4, -2.35, -1.05, 0)] +
     [tube('e', smooth([(CX + s * .55, 10.72, z), (CX + s * 1.05, 10.68, z), (CX + s * 1.38, 10.2, z), (CX + s * 1.4, 9.5, z), (CX + s * 1.25, 8.75, z)], 4), .25, black) for s in (1, -1) for z in (-3.35, -2.75, -2.15, -1.55, -.95, -.35, .2)] +
     [box('e', (CX - .95, CX + .95), (5.2, 9), (1, 1.15), alloy), lathe('e', CX, CRANK, [(1, .3), (1.7, .3)], steel)] +
     [tube('e', [(CX, 9.6, .7), (CX, 9.7, 1.2), (CX - .1, 10.4, 1.5)], [.55, .55, .5], alloy, 20)] +
     [box('e', sorted((CX + s * 1.4, s * 4.2)), (5.6, 6), (-1.7, -1), dark) for s in (1, -1)] + [box('e', (s * 4.2 - .3, s * 4.2 + .3), (4.4, 6), (-1.7, -1), dark) for s in (1, -1)] +
     [tube('e', [(CX - 2.75, 8.8, -.2), (-3.55, 9.6, -.2), (-3.55, 10.4, -.2)], [.36, .22, .22], black)])
# front of the engine: the belt and what it turns. Order and routing: the manual. Alternator, power steering and water pump: the scan. The others are placed by the manual's drawing
BELT, TENS, IDLE, ALT, STEER, PUMP = 2.1, (-2.4, 8.4), (-.2, 9), (1.05, 10.4), (1.25, 7.2), (CX, 7.75)
AC = (-3, 5.9)
join('crank_pulley', [pulley('c', CX, CRANK, 1.97, .9, steel, .62)])
join('alternator', [lathe('a', *ALT, [(.42, .5), (.45, .62), (.8, .66)], alloy, 128, .93), lathe('a', *ALT, [(.8, .7), (1.3, .7)], alloy, 48), lathe('a', *ALT, [(1.3, .66), (1.62, .62), (1.7, .5)], alloy, 128, .93), lathe('a', *ALT, [(1.68, .42), (1.72, .4)], dark), lathe('a', *ALT, [(1.6, .12), (2.05, .12)], steel), pulley('a', *ALT, BELT, .3, steel)] +
     [box('a', sorted((ALT[0] + s * .5, ALT[0] + s * .85)), (9.55, 10.15), (.85, 1.2), alloy) for s in (1, -1)])
join('accessory_bracket', [box('b', (.1, 2), (8, 9.65), (.85, 1.2), alloy), box('b', (.45, 1.9), (6.6, 8.05), (.85, 1.05), alloy), lathe('b', *IDLE, [(1, .16), (2, .16)], alloy), box('b', (-.3, .3), (8.85, 9.15), (1, 1.2), alloy)])
join('idler_pulley', [pulley('i', *IDLE, BELT, .38, black)])
join('power_steering_pump', [lathe('p', *STEER, [(1, .5), (1.45, .52), (1.6, .3), (2.05, .14)], alloy), box('p', (1.5, 2.15), (7.2, 8.2), (.9, 1.6), black), tube('p', [(1.85, 8.2, 1.25), (1.85, 8.45, 1.25)], .24, black, 20), pulley('p', *STEER, BELT, .75, steel)])
join('water_pump', [box('w', (-1.75, -.1), (7.2, 9.05), (1.1, 1.6), alloy), lathe('w', *PUMP, [(1.55, .45), (1.8, .3), (2.05, .15)], alloy), pulley('w', *PUMP, BELT, .75, steel)] + [tube('w', [(-1.7, y, 1.35), (-2, y, 1.35)], r, alloy) for y, r in ((8.8, .2), (7.42, .2), (8.42, .09), (8.16, .09), (7.86, .13))])
join('belt_tensioner', [pulley('t', *TENS, BELT, .38, black), lathe('t', *TENS, [(1.65, .3), (2.05, .14)], alloy), tube('t', [(-2.4, 8.4, 1.75), (-1.95, 7.9, 1.7), (-1.6, 7.62, 1.4)], .17, alloy)])
join('ac_compressor', [lathe('k', *AC, [(-.1, .45), (-.05, .55), (1.3, .55), (1.35, .4), (1.5, .4)], alloy), pulley('k', *AC, 1.79, .6, steel, .22), lathe('k', *AC, [(1.8, .4), (1.98, .4), (2, .3)], black), box('k', (-2.7, CX - 1.1), (5.5, 6.3), (.1, .9), alloy)])
belt('drive_belt', BELT, .24, [(CX, CRANK, .9, -1), (*TENS, .38, -1), (*IDLE, .38, 1), (*ALT, .3, -1), (*STEER, .75, -1), (*PUMP, .75, 1)], dark)
belt('ac_belt', 1.79, .18, [(CX, CRANK, .9, -1), (*AC, .6, -1)], dark)
join('oil_pan', [loft('p', [[(CX + s * w, y, z) for w, y, s in ((1.3, 5.45, 1), (1.3, 5.3, 1), (b, d, 1), (b, d, -1), (1.3, 5.3, -1), (1.3, 5.45, -1))] for z, b, d in ((-4.1, 1.15, 3.75), (-2.1, 1.15, 3.7), (-1.5, 1.05, 4.75), (.95, 1, 4.85))], alloy),
                 box('p', (CX + 1.1, CX + 2.3), (5.2, 5.45), (-4.05, -3.1), alloy), tube('p', [(CX - .9, 4.05, -3.65), (CX - 1.3, 4.05, -3.65)], .26, alloy)])
join('oil_drain_plug', [tube('d', [(CX - u, 4.05, -3.65) for u in (.95, 1.3, 1.301, 1.36, 1.361, 1.5)], [.08, .08, .2, .2, .13, .13], steel, 6)])
join('oil_filter', [tube('f', [(CX + 1.75, y, -3.58) for y in (5.2, 5.12, 4.35, 4.25)], [.36, .39, .39, .3], white, 28)])
join('oil_cap', [tube('c', [(-3.55, y, -.2) for y in (10.3, 10.38, 10.64, 10.7)], [.27, .3, .3, .26], black, 24), box('c', (-3.78, -3.32), (10.69, 10.8), (-.26, -.14), black)])
join('dipstick', [tube('s', [(-4.05 + .17 * math.cos(a), 10.24 + .17 * math.sin(a), .04) for a in np.linspace(-.5 * math.pi, 1.49 * math.pi, 20)], .045, yellow, 8), tube('s', [(-4.05, 10.08, .04), (-4.05, 9.8, .04)], .07, yellow)])
tube('dipstick_tube', [(-4.05, 9.8, .04), (-4.02, 9, -.1), (-3.75, 7.6, -.5), (-3.1, 6.4, -.8), (CX - 1.45, 6.1, -.9)], .055, steel, 10)
duct = [(-5.7, 10.4, 2.7), (-4.8, 10.55, 2.5), (-3.6, 10.95, 1.95), (-2.5, 11.15, 1.65), (-1.5, 11.15, 1.6), (CX - .1, 10.85, 1.55), (CX - .1, 10.3, 1.5)]
join('intake_duct', [tube('i', smooth(duct), .5, black, 20), case( (-2.45, -1.4), (11.05, 11.65), (-2.2, 1.3), black), case( (-2.7, -.85), (10.9, 11.6), (2, 3.35), black)] + [tube('i', smooth(duct, 12)[k:k + 2], .58, black, 20) for k in range(10, 26, 3)])

# ---- hoses and wires. Which way they run and what they join: the manual. Their places where the scan shows them: the scan
join('radiator_hose_upper', hose([(5, 10.5, 4.65), (4.75, 10.65, 4.2), (4.25, 10.7, 3.55), (3.3, 10.7, 3.3), (2.6, 10.7, 3.5), (1.9, 10.75, 3.75), (.4, 10.8, 3.8), (-1.6, 10.8, 3.8), (-2.8, 10.65, 3.7), (-3.25, 10.2, 3.2), (-3.25, 9.6, 2.4), (-2.85, 9.05, 1.65), (-1.95, 8.8, 1.35)], .22, black, (0, -1)))
join('radiator_hose_lower', hose([(-1.95, 7.42, 1.35), (-2.7, 7.3, 1.4), (-3.6, 7.05, 1.9), (-4.3, 6.4, 2.9), (-4.6, 5.8, 3.9), (-4.7, 5.6, 4.65)], .22, black, (0, -1)))
join('surge_tank_inlet_hose', hose([(-5, 10.6, 4.65), (-5.2, 10.2, 4.1), (-5.25, 9.65, 3.1), (-5.25, 9.65, 2), (-5.2, 10.2, 1.2), (-5.25, 10.65, .8), (-5.6, 10.7, .7)], .1, black, (0, -1)))
join('surge_tank_outlet_hose', hose([(-5.6, 9.75, .4), (-5.15, 9.45, .5), (-4.5, 8.7, .95), (-3.6, 8.05, 1.35), (-1.95, 7.86, 1.35)], .15, black, (0, -1)))
join('heater_hoses', hose([(-1.95, 8.16, 1.35), (-3.3, 8.5, 1.5), (-4.5, 9.3, 1.1), (-4.65, 9.75, .1), (-4.2, 9.95, -1.1), (-3.6, 10.05, -2.4), (-3.4, 10, -4.3)], .11, black, (0,)) + hose([(-1.95, 8.42, 1.35), (-3.3, 8.85, 1.55), (-4.75, 9.6, 1.2), (-5, 9.95, .1), (-4.55, 10.15, -1.1), (-3.95, 10.25, -2.4), (-3.75, 10.2, -4.3)], .11, black, (0,)))
join('engine_harness', hose([(4.95, 9.8, 1.7), (4.5, 9.35, 1.2), (3.6, 9.4, .55), (2.8, 9.6, .05), (2.1, 10, -.25), (1.5, 10.5, -.5), (.8, 10.95, -.75), (0, 11.05, -1), (CX, 11.1, -1.2)], .14, dark) + hose([(2.1, 10, -.25), (1.75, 10.25, .05), (1.35, 10.4, .3), (1.3, 10.45, .48)], .08, dark) +
     [w for s in (1, -1) for w in hose([(CX, 11.1, -1.2), (CX + s * .9, 10.98, -1.3), (CX + s * 1.75, 10.1, -1.5), (CX + s * 2.3, 9.35, -1.65)], .08, dark) + hose([(CX + s * 2.3, 9.35, z) for z in (.1, -1, -2.2, -3.5)], .08, dark)])
join('battery_cable', hose([(-6.4, 11.15, -.9), (-6.3, 11.55, -1.6), (-5.9, 12, -3), (-5, 12.2, -3.9), (-2.5, 12.35, -4.1), (0, 12.4, -4.12), (2.5, 12.35, -4.1), (5, 12.2, -3.9), (6, 11.9, -2.8), (6.2, 11.4, -1.7), (6.2, 10.7, -1.25)], .1, crimson))
join('air_filter_box', [case((-7.6, -5.6), (9.5, 10.75), (1.5, 3.7), black), case((-7.65, -5.55), (10.75, 10.95), (1.45, 3.75), black)] + [box('i', (x, x + .1), (10.95, 11.03), (1.7, 3.5), black) for x in np.linspace(-7.4, -5.9, 9)])
join('coolant_tank', [loft('t', [rounded(-7.6 + d, -5.5 - d, .05 + d, 1.25 - d, .32 - d * .5, y) for y, d in ((9.5, .12), (9.6, .05), (10.9, .02), (11.08, .1), (11.17, .26))], black), loft('t', [rounded(-7.66, -5.44, -.01, 1.31, .36, y) for y in (10.3, 10.37)], black)] +
     [loft('t', [rounded(x, x + .34, .1, 1.2, .1, y) for y in (11.05, 11.24)], black) for x in (-7.35, -6.0)] +
     [tube('t', [(-6.5, 11.1, .6), (-6.5, 11.3, .6)], .26, black, 24), tube('t', [(-6.5, y, .6) for y in (11.28, 11.3, 11.52, 11.56)], [.3, .35, .35, .28], black, 24), tube('t', [(-6.5, 11.55, .6), (-6.5, 11.575, .6)], .2, yellow, 24)])
join('battery', [case((-7.6, -5.7), (9.5, 11), (-2.4, -.25), black), case((-7.4, -6.1), (11, 11.25), (-1.1, -.5), crimson)])
join('fuse_box', [case((4.8, 7.6), (9.5, 10.9), (-1.3, 2.2), black), case((4.75, 7.65), (10.9, 11.15), (-1.35, 2.25), black)])
join('brake_fluid_tank', [case((4, 4.65), (10.3, 11.1), (-1.5, .1), white), tube('r', [(4.32, 11.1, -1.15), (4.32, 11.45, -1.15)], .28, black, 20), tube('r', [(4.32, 9.8, -4.3), (4.32, 9.8, .1)], .3, alloy), box('r', (4.1, 4.55), (9.8, 10.35), (-1.2, -.2), alloy)])
shade(m.add('radiator_cover', *panel(6.2, 3.9, 1.7, lambda x, z: min(11.45, height(x, z) - .45), lambda x, z: min(11.45, height(x, z) - .45) - .15), black))
box('radiator', (-5.2, 5.2), (4.2, 11.2), (4.6, 5.2), dark)

# ---- wheels: 275/55R20 as on the scanned truck
for name, x, z in (('wheel_front', 10.0, 0), ('wheel_rear', 9.92, -36.45)):
    m.wheel(name, x=x, y=3.93, z=z, radius=3.93, width=2.75, rim=.646)
    for s, e in ((1, ''), (-1, '_r')):
        disc = bpy.data.objects[name + '_rim' + e]
        disc.data.materials[0] = dark
        spokes = []
        for i in range(5):
            a = 2 * math.pi * i / 5 + math.pi / 2
            ring = lambda r, w, u: [(s * (x - u - d), 3.93 + r * math.sin(a) + q * math.cos(a), z + r * math.cos(a) - q * math.sin(a)) for q, d in ((-w, .25), (-w * .7, 0), (w * .7, 0), (w, .25), (w, .5), (-w, .5))]
            spokes.append(loft('s', [ring(.25, .4, .3), ring(1.2, .42, .22), ring(2.45, .62, .12)], rim))
        spokes.append(loft('s', [[(s * (x - u), 3.93 + r * math.sin(t), z + r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for u, r in ((.6, .75), (.25, .75), (.15, .6), (.12, .1))], rim))
        n, prof = 48, ((2.3, .5), (2.36, .12), (2.52, .02), (2.56, .1), (2.56, .5))
        pts = [m.at(s * (x - u), 3.93 + r * math.sin(2 * math.pi * i / n), z + r * math.cos(2 * math.pi * i / n)) for i in range(n) for r, u in prof]
        spokes.append(shade(m.add('s', pts, [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) % n * 5 + (j + 1) % 5, (i + 1) % n * 5 + j) for i in range(n) for j in range(5)], rim)))
        join(name + '_rim' + e, [disc] + spokes)

m.export(f'{out}/base.glb')
for name, eye, look in (('front', (30, 17, 34), (0, 7, -17)), ('rear', (-30, 24, -78), (0, 7, -20)), ('side', (75, 12, -19), (0, 8.5, -19)), ('nose', (6, 11, 38), (0, 8, 0)), ('hood', (6, 34, 14), (0, 9, 1)), ('under', (-6, -9, 7), (-1, 5, -2))):
    m.picture(f'{out}/{name}.png', eye=eye, look=look, size=(960, 600))
    if scan:
        m.picture(f'{out}/{name}_scan.png', scan, eye=eye, look=look, size=(960, 600))
