"""Kinger's own outer body, wheels and engine bay, built from sizes measured on two phone scans of the truck (exterior and engine bay).

The scans stay off GitHub: only the numbers read from them are here. Exterior scaled to the published 122.9 in wheelbase and the P205/75R15
tire; the bay scan was then fitted to the exterior (median distance 7 mm). The passenger side mirrors the driver side, which scanned better.
Units and axes as in sonoma_model.py: 1 = 10 cm, x to the driver's side, y up, z forward, 0 at the front axle on the ground.
"""
import math


# ---- Curves ----

def curve(*pts):
    """Smooth, never overshooting curve through (t, value) points (monotone cubic)."""
    pts = sorted(pts)
    t, v = [p[0] for p in pts], [p[1] for p in pts]
    n = len(t)
    d = [(v[i + 1] - v[i]) / (t[i + 1] - t[i]) for i in range(n - 1)]
    s = [d[0]] + [0.0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]

    def f(q):
        if q <= t[0]:
            return v[0]
        if q >= t[-1]:
            return v[-1]
        i = max(k for k in range(n - 1) if t[k] <= q)
        h = t[i + 1] - t[i]
        u = (q - t[i]) / h
        return (v[i] * (1 + 2 * u) * (1 - u) ** 2 + s[i] * h * u * (1 - u) ** 2
                + v[i + 1] * u * u * (3 - 2 * u) + s[i + 1] * h * u * u * (u - 1))
    return f


def span(a, b, step):
    n = max(1, math.ceil(abs(b - a) / step - 1e-9))
    return [a + (b - a) * i / n for i in range(n + 1)]


def bez(a, b, c, t):
    return tuple(a[i] * (1 - t) ** 2 + 2 * b[i] * t * (1 - t) + c[i] * t * t for i in range(3))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# Half width of the body by height, and what the plan view takes off it toward the ends
LOWER = curve((3.4, 8.02), (3.9, 8.14), (4.6, 8.28), (5.12, 8.38), (5.24, 8.48), (5.86, 8.48), (6.0, 8.35), (6.5, 8.34), (7.2, 8.42),
              (7.9, 8.48), (8.8, 8.45), (9.5, 8.33), (10.0, 8.14), (10.3, 7.95))
UPPER = curve((10.3, 7.93), (11.5, 7.54), (12.4, 7.20), (13.3, 6.87), (14.2, 6.52), (15.0, 6.18), (16.4, 5.58))
PLAN = curve((-42, -.50), (-40.6, -.42), (-37, -.34), (-30, -.08), (-25, 0), (0, 0), (3, -.08), (4, -.20), (5.2, -.48))
ARCH_F, ARCH_R = (-.05, 3.5, 4.0, 4.1), (-31.25, 3.5, 4.15, 3.55)              # middle z and y, half length, height of the wheel openings
HOOD_C = curve((-4.6, 11.1), (-2.6, 11.05), (-1.2, 10.98), (.4, 10.77), (2, 10.42), (3.6, 10.02), (5.2, 9.65), (6.8, 9.28), (7.3, 9.12), (7.8, 8.95))
HOOD_E = curve((-4.8, 10.62), (-2.8, 10.60), (-1, 10.42), (.4, 10.26), (2, 10.08), (3.6, 9.78), (4.8, 9.50), (5.6, 9.22), (6.3, 8.98), (7.8, 8.95))
HEAD_Z = curve((0, 7.80), (2, 7.66), (4, 7.32), (6, 6.75), (7, 6.26), (7.6, 5.76), (8.0, 5.2))   # front of the lamp panel, by x
BUMP = [(0, 8.75), (2, 8.68), (4, 8.38), (6, 7.86), (7.2, 7.30), (7.9, 6.50), (8.22, 5.40), (8.32, 4.20)]
CAB_BACK, BED_FRONT, BED_BACK = -21.86, -21.98, -41.45
SHORT = 3.7                                                                     # difference in wheelbase to the regular cab, 122.9 - 108.3 in
CANOPY = curve((-41, 16.88), (-39.4, 16.88), (-35, 16.68), (-31, 16.36), (-27, 16.10), (-25, 15.96), (-23, 15.76), (-21.9, 15.55))


def lip(z, y):
    """The raised edge around a wheel opening."""
    out = 0.0
    for zc, yc, rz, ry in (ARCH_F, ARCH_R):
        r = ((abs((z - zc) / rz) ** 2.4 + abs((y - yc) / ry) ** 2.4) ** (1 / 2.4) - 1) * 4
        if y > yc and r < 1.0:
            ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, t)))
            out = max(out, .16 * ease((1.0 - r) / .55) * ease((y - 5.2) / 1.6))
    return out


def side(z, y):
    return ((LOWER(y) if y < 10.3 else UPPER(y)) + PLAN(z) + lip(z, y), y, z)


def arch(z, floor):
    for zc, yc, rz, ry in (ARCH_F, ARCH_R):
        q = (z - zc) / rz
        if abs(q) < 1:
            return max(floor, yc + ry * (1 - abs(q) ** 2.4) ** (1 / 2.4))
    return floor


def hood_y(x, z):
    return HOOD_E(z) + (HOOD_C(z) - HOOD_E(z)) * (1 - min(1, abs(x) / 7.0) ** 2.2)


# ---- Surfaces ----

# Hood edge, black cowl panel and foot of the windshield, read off the outside scans of both trucks (they agree within about 1 cm).
# The cowl is about 12 cm deep in the middle and wraps over the tops of the fenders to the door seam.
def hood_back(x):
    return -2.30 - .95 * (abs(x) / 7.0) ** 2.6


def glass_foot(q):
    return 7.36 * q, 11.18 - .66 * q * q, -3.50 - 1.67 * q ** 4


def fender_top(x, z):
    """Height of the front fender inboard of its side, at x 7.05 to 8."""
    e, ys = HOOD_E(z), HOOD_E(z) - 1.15
    a = side(z, ys)
    return min((bez(a, (a[0] - .22, e - .06, z), (7.05, e, z), v / 60) for v in range(61)), key=lambda p: abs(p[0] - x))[1]


def behind_glass(part):
    """Draws back what would stick through the windshield or the cowl."""
    for pos, _, _ in part.prims.values():
        for i in range(0, len(pos), 3):
            _, fy, fz = glass_foot(min(1.0, abs(pos[i]) / 7.36))
            if pos[i + 1] > 9.6:
                pos[i + 2] = min(pos[i + 2], fz - .12 - 1.5 * max(0.0, pos[i + 1] - fy + .12))


COWL_X, COWL_Z = curve((.88, 7.02), (.94, 7.50), (.98, 7.78), (1, 7.86)), curve((.88, hood_back(7.02)), (.94, -3.80), (.98, -4.45), (1, -4.80))
COWL_Q = curve((0, 0), (.5, .505), (.75, .75), (.88, .88), (.94, .945), (1, 1))


def cowl(u, w):
    """u: -1 to 1 across the truck, w: 0 at the hood to 1 at the glass."""
    a, s = abs(u), math.copysign(1, u)
    if a <= .88:
        x = 7.02 * a / .88
        o = (x, hood_y(x, hood_back(x)) - .16, hood_back(x) + .14)               # starts under the hood edge
    else:
        x, z = COWL_X(a), COWL_Z(a)
        o = (x, fender_top(x, z) + .05, z)
    g = glass_foot(COWL_Q(a))
    p = mix(o, (g[0], g[1] - .03, g[2] + .04), w)
    return s * p[0], p[1], p[2]


def cab_floor(x, z):
    """Floor pan with its tunnel, ribs and toe board. Heights are estimates."""
    a = abs(x)
    t = max(0.0, min(1.0, (z + 11.8) / 6.0))
    w, h = .85 + 1.25 * t, .5 + 1.95 * t
    q = max(0.0, min(1.0, (w + .45 - a) / .45))
    rib = .07 * max(0.0, math.cos(2 * math.pi * a / .9)) ** 4 if 2.4 < a < 6.0 and z < -7.6 else 0
    toe = max(0.0, -z * -1 + 7.0) ** 1.3 * 1.1 if z > -7.0 else 0
    drop = .5 * max(0.0, min(1.0, (a - 6.2) / .3))
    return x, 4.75 - rib - drop + max(h * q * q * (3 - 2 * q), toe), z


def sheet(part, us, lo, hi, rows, f, mat, inner=None, thick=.12, out=None, rim=None):
    """A curved panel: columns `us`, each from lo(u) to hi(u) in `rows` steps on the surface f(u, v). With `inner` it gets a back side and edges."""
    out = out or (lambda p: (p[0], p[1] - 7.0, p[2] - min(3.0, max(-40.0, p[2]))))
    lo, hi = (g if callable(g) else (lambda u, g=g: g) for g in (lo, hi))
    grid = [[(u, lo(u) + (hi(u) - lo(u)) * j / rows) for j in range(rows + 1)] for u in us]
    e, P, N = 1e-3, [], []
    for col in grid:
        pc, nc = [], []
        for u, v in col:
            p, a, b = f(u, v), [], []
            for q, w in ((a, (f(u + e, v), f(u - e, v))), (b, (f(u, v + e), f(u, v - e)))):
                q.extend((w[0][i] - w[1][i]) / (2 * e) for i in range(3))
            n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
            ln = math.sqrt(sum(c * c for c in n)) or 1.0
            o = out(p)
            sg = 1 if sum(n[i] * o[i] for i in range(3)) >= 0 else -1
            pc.append(p)
            nc.append(tuple(sg * c / ln for c in n))
        P.append(pc)
        N.append(nc)

    def lay(P, N, mat):
        pos, nor, idx = part._buf(mat)
        base, m = len(pos) // 3, rows + 1
        for pc, nc in zip(P, N):
            for p, n in zip(pc, nc):
                pos.extend(p)
                nor.extend(n)
        for i in range(len(P) - 1):
            for j in range(rows):
                for tri in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                    a, b, c = (P[k][l] for k, l in tri)
                    ab, ac, n = [b[t] - a[t] for t in range(3)], [c[t] - a[t] for t in range(3)], [sum(N[k][l][t] for k, l in tri) for t in range(3)]
                    g = (ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0])
                    if sum(c * c for c in g) < 1e-14:
                        continue
                    ids = [base + k * m + l for k, l in tri]
                    idx.extend(ids if sum(g[t] * n[t] for t in range(3)) >= 0 else ids[::-1])
    lay(P, N, mat)
    if inner is None:
        return
    B = [[tuple(p[t] - n[t] * thick for t in range(3)) for p, n in zip(pc, nc)] for pc, nc in zip(P, N)]
    lay(B, [[tuple(-c for c in n) for n in nc] for nc in N], inner)
    n, m = len(P), rows + 1
    ring = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    mid = [sum(P[i][j][t] for i, j in ring) / len(ring) for t in range(3)]
    for (i, j), (k, l) in zip(ring, ring[1:] + ring[:1]):
        a, b, c, d = P[i][j], P[k][l], B[k][l], B[i][j]
        g = [b[t] - a[t] for t in range(3)], [d[t] - a[t] for t in range(3)]
        w = (g[0][1] * g[1][2] - g[0][2] * g[1][1], g[0][2] * g[1][0] - g[0][0] * g[1][2], g[0][0] * g[1][1] - g[0][1] * g[1][0])
        if sum(c * c for c in w) < 1e-12:
            continue
        q = (a, b, c, d) if sum(w[t] * (a[t] - mid[t]) for t in range(3)) >= 0 else (d, c, b, a)
        part.quad(*q, rim if rim is not None else mat)


def flip(f):
    return lambda u, v: (lambda p: (-p[0], p[1], p[2]))(f(u, v))


def pane(z0, z1, y0, y1, r=.45):
    """Lower and upper edge of a window with round corners."""
    def bow(u):
        d = max(0.0, r - min(u - z0, z1 - u))
        return r - math.sqrt(max(0.0, r * r - d * d))
    top = y1 if callable(y1) else (lambda u: y1)
    return (lambda u: y0 + bow(u)), (lambda u: top(u) - bow(u))


def windowed(part, u0, u1, lo, hi, wins, f, m, paint, step=.4, inner=None, glass='tint', out=None, pane_of=None):
    """A panel with windows in it: the strips around them, the glass and a black rubber edge."""
    at = u0
    lo, hi = (g if callable(g) else (lambda u, g=g: g) for g in (lo, hi))
    for a, b, y0, y1, r in wins:
        if a - at > .02:
            sheet(part, span(at, a, step), lo, hi, 14, f, paint, inner, out=out)
        us = sorted(set(span(a, b, step) + [a + r * k for k in (0, .06, .2, .45, .75, 1)] + [b - r * k for k in (0, .06, .2, .45, .75, 1)]))
        bot, top = pane(a, b, y0, y1, r)
        sheet(part, us, lo, bot, 5, f, paint, inner, out=out)
        sheet(part, us, top, hi, 5, f, paint, inner, out=out)
        glazing(pane_of or part, us, bot, top, f, m, glass, out)
        at = b
    if u1 - at > .02:
        sheet(part, span(at, u1, step), lo, hi, 14, f, paint, inner, out=out)


def glazing(part, us, bot, top, f, m, glass, out=None, r=.07):
    sheet(part, us, bot, top, 6, f, m[glass], out=out)
    ring = [f(u, bot(u)) for u in us] + [f(u, top(u)) for u in reversed(us)]
    part.tube(ring + ring[:1], r, m['trim'], segs=6)


STROKES = {
    'G': [(1, .8, .8, 1), (.8, 1, .2, 1), (.2, 1, 0, .8), (0, .8, 0, .2), (0, .2, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .2), (1, .2, 1, .5), (1, .5, .55, .5)],
    'M': [(0, 0, 0, 1), (0, 1, .5, .4), (.5, .4, 1, 1), (1, 1, 1, 0)], 'C': [(1, .8, .8, 1), (.8, 1, .2, 1), (.2, 1, 0, .8), (0, .8, 0, .2), (0, .2, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .2)],
    'U': [(0, 1, 0, .2), (0, .2, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .2), (1, .2, 1, 1)], 'T': [(0, 1, 1, 1), (.5, 1, .5, 0)], 'I': [(.5, 0, .5, 1)],
    'F': [(0, 0, 0, 1), (0, 1, 1, 1), (0, .55, .75, .55)], '-': [(.2, .5, .8, .5)],
    'S': [(1, .85, .8, 1), (.8, 1, .2, 1), (.2, 1, 0, .75), (0, .75, 1, .25), (1, .25, .8, 0), (.8, 0, .2, 0), (.2, 0, 0, .15)],
    'O': [(0, .2, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .2), (1, .2, 1, .8), (1, .8, .8, 1), (.8, 1, .2, 1), (.2, 1, 0, .8), (0, .8, 0, .2)],
    'N': [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.2, .4, .8, .4)],
}


def letters(part, text, x, y, w, h, r, z, way, mat, on=lambda x, y, z: (x, y, z)):
    """Raised letters. `way`: 1 when read from behind the truck looking forward (left is +x reversed), -1 from the front."""
    for k, c in enumerate(text):
        for a, b, p, q in STROKES[c]:
            part.tube([on(x + way * (k * w * 1.3 + a * w), y + b * h, z), on(x + way * (k * w * 1.3 + p * w), y + q * h, z)], r, mat, segs=6)


# ---- Outer body ----

def body(sc, m, variant='ext'):
    short = variant == 'reg'                                                    # regular cab: the same truck, SHORT less cab behind the doors
    cab_back = CAB_BACK + (SHORT if short else 0)
    paint, trim, inside = m['paint'], m['trim'], m['interior']
    stripe = m['stripe'] = sc.mat('stripe', (.30, .31, .33, 1.0), rough=.7)

    # Hood, up to the lamp panel in front and the wiper cowl behind
    hood = sc.part('hood')
    rear = hood_back
    front = lambda x: HEAD_Z(abs(x)) - .10

    def skin(x, t):
        z = rear(x) + (front(x) - rear(x)) * t
        return x, hood_y(x, z), z
    up = lambda p: (0, 1, 0)
    down = lambda p: (0, -1, 0)
    # Outer white skin + body-color stamped steel underside frame
    sheet(hood, span(-7.0, 7.0, .35), 0, 1, 34, skin, paint, paint, .16, up)
    # Stamped inner hood perimeter & cross-brace ribs (body-color steel)
    def under(x, z, dy=.22):
        return x, hood_y(x, z) - dy, z
    for z_rib in (-2.05, 1.35, 5.15):
        hood.tube([under(x, z_rib, .24) for x in span(-6.1, 6.1, 1.2)], .16, paint, segs=6)
    for x_rib in (-5.9, -2.5, 2.5, 5.9):
        hood.tube([under(x_rib, z, .24) for z in span(-2.0, 5.2, 1.2)], .15, paint, segs=6)
    # Molded charcoal fiberglass underhood insulation blanket + 9 plastic retainer clips
    insul = sc.mat('hood_insul', (.085, .088, .092, 1.0), 0.0, .92)
    sheet(hood, span(-5.5, 5.5, .55), .07, .82, 14, lambda x, t: (skin(x, t)[0], skin(x, t)[1] - .26, skin(x, t)[2]), insul, out=down)
    for cx in (-4.4, 0.0, 4.4):
        for cz in (-1.3, 1.5, 4.3):
            p = under(cx, cz, .29)
            hood.cyl((p[0], p[1] + .04, p[2]), (p[0], p[1] - .03, p[2]), .13, .13, trim, segs=10)
    # Iconic GM black plastic spherical vacuum reservoir ball (driver-side rear underside of hood, tucked to clear cruise/junction block when closed)
    vb = sc.part('vacuum_reservoir_ball')
    vc = under(4.75, -0.95, .62)
    vr = .54  # ~10.8 cm diameter plastic vacuum storage sphere (clears y<=9.62 bay components when hood is closed)
    def ball(phi, theta):
        return (vc[0] + vr * math.sin(theta) * math.cos(phi),
                vc[1] + vr * math.cos(theta),
                vc[2] + vr * math.sin(theta) * math.sin(phi))
    sheet(vb, span(0, 2 * math.pi, math.pi / 12), .08, math.pi - .08, 14, ball, trim, out=lambda p: (p[0] - vc[0], p[1] - vc[1], p[2] - vc[2]))
    # Molded mounting flange + two bolts securing the vacuum ball to the inner hood rib
    vb.bevel_box(vc[0] - .70, vc[1] + .36, vc[2] - .26, vc[0] + .70, vc[1] + .50, vc[2] + .26, .05, trim)
    for bx in (vc[0] - .54, vc[0] + .54):
        vb.cyl((bx, vc[1] + .30, vc[2]), (bx, vc[1] + .52, vc[2]), .07, .07, m['steel'], segs=6)
    # Vacuum hose nipple + 7/32" black rubber vacuum line routing back toward the firewall check valve
    vb.cyl((vc[0], vc[1] - .08, vc[2] - vr + .05), (vc[0], vc[1] - .08, vc[2] - vr - .20), .07, .06, trim, segs=10)
    vb.tube([(vc[0], vc[1] - .08, vc[2] - vr - .16), under(5.00, -1.85, .48), under(5.20, -2.40, .36)], .045, m['tire'], segs=8)
    # GM mercury-switch underhood work lamp (just inboard of vacuum ball on rear driver-center hood underside, matched to scan 9550aa76)
    ul = sc.part('underhood_lamp')
    bulb_mat = sc.mat('underhood_bulb', (0.98, 0.95, 0.84, 1.0), metal=0.06, rough=0.12)
    lp = under(2.45, -1.15, .30)
    # Stamped steel arched bracket/shroud open downward & forward (exact U-arch profile seen on scan 9550aa76)
    ul.bevel_box(lp[0] - .52, lp[1] - .06, lp[2] - .36, lp[0] + .52, lp[1] + .06, lp[2] + .36, .03, m['steel'])
    for bx in (lp[0] - .38, lp[0] + .38):
        ul.cyl((bx, lp[1] - .10, lp[2] - .24), (bx, lp[1] + .08, lp[2] - .24), .06, .06, m['steel'], segs=6)
    rc = (lp[0], lp[1] - .14, lp[2])
    def arch_hood(u, a):
        # Arched metal reflector shroud spanning z in [-.34, .34], arched over x and opening downward (-y) & forward
        rz = rc[2] + u * .34
        rx = rc[0] + .44 * math.sin(a)
        ry = rc[1] - .48 * (1.0 - math.cos(a)) * .65 - .04
        return (rx, ry, rz)
    sheet(ul, span(-1.0, 1.0, .25), -math.pi * .50, math.pi * .50, 12, arch_hood, m['steel'], m['chrome'], .05, lambda p: ((p[0] - rc[0]) * 2, 1, 0))
    # Rear backing plate of the lamp shroud + brass socket + prominent round #93 glass bulb centered inside arch
    ul.bevel_box(rc[0] - .44, rc[1] - .50, rc[2] - .36, rc[0] + .44, rc[1] + .02, rc[2] - .30, .02, m['steel'])
    bc = (rc[0], rc[1] - .34, rc[2] + .08)
    ul.cyl((bc[0], bc[1] + .04, bc[2] - .38), (bc[0], bc[1] + .02, bc[2] - .14), .14, .14, m['copper'], segs=12)
    br = .24
    def hood_bulb(phi, theta):
        return (bc[0] + br * math.sin(theta) * math.cos(phi),
                bc[1] + br * math.sin(theta) * math.sin(phi),
                bc[2] + br * 1.15 * math.cos(theta))
    sheet(ul, span(0, 2 * math.pi, math.pi / 10), .08, math.pi - .08, 12, hood_bulb, bulb_mat, out=lambda p: (p[0] - bc[0], p[1] - bc[1], p[2] - bc[2]))
    # Black mercury-switch capsule + single-wire loom routing down to the rear cowl firewall connector
    ul.bevel_box(lp[0] + .36, lp[1] - .36, lp[2] - .26, lp[0] + .62, lp[1] - .06, lp[2] + .16, .03, trim)
    ul.tube([under(x, z, .30) for x, z in ((2.45, -1.35), (2.75, -1.85), (3.15, -2.35))], .045, trim, segs=6)
    # Steel hood striker loop & secondary safety latch catch (lines up with hood_latch on core support)
    hood.tube([under(.55, 6.45, .18), under(.55, 6.55, .52), under(.95, 6.55, .52), under(.95, 6.45, .18)], .055, m['steel'], segs=8)
    hood.tube([under(-.15, 6.40, .18), under(-.15, 6.50, .44), under(.12, 6.50, .44)], .05, m['steel'], segs=6)
    # Front rubber hood-to-core-support weatherstrip seal
    hood.tube([under(x, front(x) - .35, .22) for x in span(-6.4, 6.4, .8)], .08, m['tire'], segs=8)
    # Underhood decals: VECI emissions label (driver front) & Belt Routing / Caution label (passenger front)
    sheet(hood, span(2.3, 4.7, .6), .85, .94, 2, lambda x, t: (skin(x, t)[0], skin(x, t)[1] - .24, skin(x, t)[2]), m['plastic_w'], out=down)
    sheet(hood, span(2.5, 4.5, .5), .87, .92, 1, lambda x, t: (skin(x, t)[0], skin(x, t)[1] - .255, skin(x, t)[2]), trim, out=down)
    sheet(hood, span(-4.7, -2.3, .6), .85, .94, 2, lambda x, t: (skin(x, t)[0], skin(x, t)[1] - .24, skin(x, t)[2]), m['plastic_w'], out=down)
    sheet(hood, span(-4.5, -2.5, .5), .87, .90, 1, lambda x, t: (skin(x, t)[0], skin(x, t)[1] - .255, skin(x, t)[2]), m['yellow'], out=down)
    # Windshield washer supply hose + twin underhood nozzles near rear cowl edge
    hood.tube([under(x, z, .27) for x, z in ((5.85, 1.8), (5.85, -1.7), (2.55, -1.75), (-2.55, -1.75))], .038, trim, segs=6)
    for nx in (-2.55, 2.55):                                                    # the nozzles stick out through the hood here on both scans
        q = under(nx, -1.70, 0)
        hood.bevel_box(q[0] - .08, q[1] - .02, q[2] - .11, q[0] + .08, q[1] + .10, q[2] + .11, .03, trim)
        p = under(nx, -1.75, .24)
        hood.bevel_box(p[0] - .12, p[1] - .08, p[2] - .10, p[0] + .12, p[1] + .08, p[2] + .10, .03, trim)

    # Front fender: side, wheel opening and the round top edge in to the hood
    fend = sc.part('fender_front')
    deep = curve((-4.8, 1.15), (2, 1.0), (5.2, .42))

    def fender(z, v):
        lo, ys, e = arch(z, 3.6 if z < 0 else 6.50), HOOD_E(z) - deep(z), HOOD_E(z)
        if v <= 3:
            return side(z, lo + (ys - lo) * v / 3)
        a, t = side(z, ys), v - 3
        if z < COWL_Z(.88):                                                     # the cowl lies over the inner part back here
            x = max(7.05, COWL_X(min((q / 400 for q in range(352, 401)), key=lambda q: abs(COWL_Z(q) - z))) - .07)
            t *= min((q / 100 for q in range(101)), key=lambda q: abs(bez(a, (a[0] - .22, 0, 0), (7.05, 0, 0), q)[0] - x))
        return bez(a, (a[0] - .22, e - .06, z), (7.05, e, z), t)
    zs = sorted(set(span(-4.75, 5.18, .14) + [ARCH_F[0] + s * ARCH_F[2] * q for s in (-1, 1) for q in (.9, .96, .99, .9999, 1.0001)]))
    sheet(fend, zs, 0, 4, 40, fender, paint, trim, .10)
    liner(fend, ARCH_F, m, 5.9)
    sheet(fend, span(-3.5, 5.3, .2), lambda z: arch(z, 5.4) + .05, lambda z: HOOD_E(z) - .30, 4, lambda z, y: (6.88, y, z), trim, trim, .08, lambda p: (-1, 0, 0))
    if not short:
        sheet(fend, span(-4.75, -4.1, .3), 5.30, 5.55, 1, off(side, .035), stripe)
    sc.mirror(fend)
    # Fixed mast radio antenna on passenger front fender ahead of cowl (RPO U73, confirmed on Kinger photos & Queenie RPO)
    rfend = sc.parts[-1]
    ay = fender_top(7.25, -2.15)
    rfend.cyl((-7.25, ay - .10, -2.15), (-7.25, ay + .14, -2.15), .14, .11, trim, segs=12)
    rfend.cyl((-7.25, ay + .14, -2.15), (-7.29, 15.85, -2.25), .04, .025, m['steel'], segs=8)
    rfend.cyl((-7.29, 15.85, -2.25), (-7.29, 15.96, -2.25), .06, .06, m['steel'], segs=8)

    # Lamp panel: one painted molding round the grille and both lamps
    gr = sc.part('grille')
    lean = curve((6.5, -.10), (7.3, 0), (8.2, 0), (8.95, -.12))

    def face(x, y, back=0.0):
        s = max(0.0, (abs(x) - 6.0) / 2.0)
        return x * (1 + (LOWER(y) / 8.48 - 1) * s), y, HEAD_Z(abs(x)) + lean(y) - back
    fwd = lambda p: (p[0] * .15, 0, 1)
    ends = [8.0 - q for q in (0, .1, .25, .45)]
    GRILLE, LAMP = (-3.95, 3.95, 6.76, 8.42, .40), (4.46, 7.44, 7.00, 8.36, .24)
    sheet(gr, sorted(span(-7.6, 7.6, .35) + ends[:3] + [-q for q in ends[:3]]), 8.60, 8.95, 3, face, paint, trim, out=fwd)
    framed(gr, (-4.2, 4.2, 6.32, 8.60), GRILLE, face, paint, trim, .62, fwd)
    for sx in (1, -1):
        way = (lambda u, v, b=0.0: face(-u, v, b)) if sx < 0 else face
        framed(gr, (4.2, 7.66, 6.55, 8.60), LAMP, way, paint, trim, .10, fwd)
        sheet(gr, [sx * q for q in reversed(ends[:3] + [7.66])], 6.55, 8.60, 6, face, paint, trim, out=fwd)

        def corner(t, v, sx=sx):                                               # round top corner between lamp panel, hood and fender
            x = 7.0 + t
            a, z = face(x, 8.95), 6.16 - .98 * t
            e = (7.05, HOOD_E(z), z)
            p = bez(a, (a[0] - .15, e[1] - .04, a[2] - (a[2] - z) * .3), e, v)
            return sx * p[0], p[1], p[2]
        sheet(gr, span(0, 1, .125), 0, 1, 6, corner, paint, trim, .08, up)
    filled(gr, GRILLE, face, trim, .62, .02, fwd)
    lip, angles = rounded(*GRILLE)
    gr.tube([face(*lip(a), .03) for a in angles], .07, trim, segs=8)            # dark edge of the deep opening
    for k in range(6):                                                          # louvres
        y = 6.98 + k * .245
        w = 3.92 - .40 * (1 - (1 - max(0, abs(y - 7.59) - .43) ** 2 / .16) ** .5)
        sheet(gr, span(-w, w, .4), 0, 1, 2, lambda x, t, y=y: (lambda p: (p[0], p[1], p[2]))(face(x, y - .05 + .10 * t, .30 + .16 * t)), trim, trim, .03, fwd)
    letters(gr, 'GMC', -1.40, 7.36, .78, .54, .065, 7.72, 1, m['red_badge'])

    lens = sc.mat('lens', (.86, .90, .94, .20), .1, .05, 'BLEND')
    bowl = sc.mat('bowl', (.50, .51, .52, 1.0), .75, .28)
    lamp = sc.part('headlight')
    split = lambda y: 6.84 + .16 * (y - 7.0) / 1.36                             # slanted border of the turn signal
    edge, angles = rounded(*LAMP)
    right = lambda y: LAMP[1] - (LAMP[4] - math.sqrt(max(0, LAMP[4] ** 2 - max(0, abs(y - 7.68) - .68 + LAMP[4]) ** 2)))
    left = lambda y: LAMP[0] + LAMP[1] - right(y)
    sheet(lamp, span(0, 1, .1), 7.01, 8.35, 14, lambda q, y: face(left(y) + (split(y) - left(y)) * q, y, .20 + .34 * (1 - (2 * q - 1) ** 2) * (1 - ((y - 7.68) / .72) ** 2)), bowl, out=fwd)
    lamp.cyl(face(5.68, 7.68, .52), face(5.68, 7.68, .22), .20, .24, m['chrome'], segs=20)
    lamp.cyl(face(5.68, 7.68, .21), face(5.68, 7.68, .16), .25, .20, m['headlight'], segs=20)
    for x in span(4.75, 6.6, .23):                                              # flutes in the lens
        lamp.tube([face(x, 7.08, .06), face(x, 8.28, .06)], .014, m['headlight'], segs=5)
    sheet(lamp, span(0, 1, .2), 7.01, 8.35, 14, lambda q, y: face(split(y) + .02 + (right(y) - split(y) - .02) * q, y, .03), m['amber'], trim, .10, fwd)
    lamp.tube([face(split(y), y, .02) for y in (7.02, 7.68, 8.34)], .03, trim, segs=6)
    filled(lamp, LAMP, face, lens, 0, 0, fwd)
    lamp.tube([face(*edge(a), -.005) for a in angles], .045, trim, segs=6)       # rubber around it
    sc.mirror(lamp)

    # Front bumper
    fb = sc.part('bumper_front')
    bx, bz = curve(*[(i, p[0]) for i, p in enumerate(BUMP)]), curve(*[(i, p[1]) for i, p in enumerate(BUMP)])
    prof = curve((3.5, -1.0), (3.9, -.50), (4.5, -.14), (5.2, 0), (5.60, .02), (5.64, -.10), (5.94, -.10), (5.98, .02), (6.25, -.02), (6.42, -.10), (6.5, -.28))

    crest = curve((0, 6.40), (3.45, 6.41), (3.95, 6.67), (8.3, 6.67))

    def bump(q, y, push=0.0):
        s = 1 if q >= 0 else -1
        a, d = abs(q), prof(y) + push
        w = min(1.0, max(0.0, (a - 3) / 3.5))
        if y > 6.2:                                                             # the top edge steps down below the grille
            y = 6.2 + (y - 6.2) * (crest(bx(a)) - 6.2) / .3
        return s * (bx(a) + d * w * .55), y, bz(a) + d * (1 - w) ** .5
    sheet(fb, span(-7, 7, .25), 3.5, 6.5, 30, bump, paint, trim, out=lambda p: (p[0] * .25, 0, 1.2))
    at = lambda x: min((abs(bx(k / 40) - abs(x)), k / 40) for k in range(281))[1] * (1 if x >= 0 else -1)   # noqa: E731
    for s in (1, -1):                                                           # one long opening and three short ones on each side
        for a, b in ((4.72, 6.45), (3.92, 4.36), (3.36, 3.80), (2.80, 3.24)):
            slot = (*sorted((at(s * a), at(s * b))), 5.60, 5.92, .07)
            put = lambda q, y, back=0.0: bump(q, y, .07 - back)                 # noqa: E731
            filled(fb, slot, put, trim, 0, 0, fwd)
    fb.bevel_box(-2.1, 4.2, 8.55, 2.1, 6.0, 8.98, .10, trim)                    # empty license plate holder
    sheet(fb, span(-7.2, 7.2, .6), 2.95, 3.75, 2, lambda x, y: (x, y, HEAD_Z(abs(x)) - .35), trim, trim, out=fwd)
    sheet(fb, span(-7.6, 7.6, .2), 0, 1, 2, lambda x, t: (x, crest(abs(x)) - .05 - .04 * t, HEAD_Z(abs(x)) + .75 - 1.15 * t), trim, out=up)

    # Cab: rocker, extended cab quarter with its window, pillars, roof, back wall
    cab = sc.part('cab_shell')
    leave = lambda y: cab_back + max(0, y - 10.3) * .16
    edge = 14.95

    # Floor pan and two cross sills
    pan = sc.mat('undercoat', (.075, .075, .078, 1.0), 0, .85)
    sheet(cab, sorted(set(span(-6.5, 6.5, .15))), cab_back + .15, -5.6, 26, cab_floor, m['interior'], pan, .06, out=up)
    for z in (-13.2, cab_back + 1.9):
        for sx in (1, -1):
            cab.bevel_box(sx * 1.45, 4.45, z - .3, sx * 6.3, 4.72, z + .3, .06, pan)

    def roof(z, q):
        s, a = (1 if q >= 0 else -1), abs(q)
        if a > .8:
            p = bez((UPPER(edge), edge, z), (5.96, 15.34, z), (5.2, 15.38, z), (1 - a) / .2)
        else:
            p = (a / .8 * 5.2, 15.50 - .12 * (a / .8) ** 2, z)
        return s * p[0], p[1], p[2]
    qs = [s * a for s, r in ((-1, (1, .97, .94, .9, .86, .82, .8)), (1, (0,))) for a in r] + span(-.7, .7, .1)
    qs = sorted(set(round(q, 4) for q in qs + [-q for q in qs]))
    head = lambda q: -9.95 - .85 * q * q
    sheet(cab, qs, 0, 1, 14, lambda q, t: roof(head(q) + (leave(15.2) - head(q)) * t, q), paint, inside, .14, up)
    for sx in (1, -1):
        way = (lambda f: f) if sx > 0 else flip
        cab.bevel_box(sx * 6.3, 3.45, cab_back, sx * 7.85, 4.3, -4.9, .10, paint)
        cab.bevel_box(sx * 6.3, 3.6, cab_back, sx * 8.25, 4.7, cab_back + .2, .05, paint)      # rear corner below the back wall, which ends above the tank
        sheet(cab, span(cab_back, -16.53, .4), 3.6, 10.3, 24, way(side), paint, inside, .5)
        rearward = lambda u, v: (lambda w: (UPPER(v), v, w))(u + (max(0, v - 10.3) * .16 * max(0, (cab_back + 1.26 - u) / 1.26)))
        qw = None if short else sc.part('quarter_window' + ('' if sx > 0 else '_r'))
        windowed(cab, cab_back, -16.53, 10.3, edge, [] if short else [(-20.45, -16.82, 10.42, 14.72, .38)], way(rearward), m, paint, inner=inside,
                 pane_of=qw)
        if not short:
            # Swing-out quarter window: hinged along the front edge, latch stud through the glass near the rear edge.
            # Place of the stud and the wide front trim from walkaround photos of Kinger; the latch inside is a typical shape, not measured
            gx = lambda y, d=0.0: sx * (UPPER(y) - d)
            qw.tube([(gx(y), y, -16.90) for y in span(10.5, 14.64, .4)], .10, m['trim'], segs=6)
            y, z = 12.74, -19.87
            qw.cyl((gx(y, -.05), y, z), (gx(y, .02), y, z), .09, .09, m['trim'], segs=14)       # stud outside
            qw.cyl((gx(y, .02), y, z), (gx(y, .22), y, z), .07, .07, m['trim'], segs=10)
            qw.tube([(gx(y, .22), y, z), (gx(y, .30), y, z - .28), (gx(y, .24), y, z - .62)], .05, m['trim'], segs=8)      # folding link to the pillar
            qw.tube([(gx(y, .30), y, z - .28), (gx(y - .45, .34), y - .45, z - .22)], .06, m['trim'], segs=8)              # finger lever
            qw.bevel_box(gx(y, .30), y - .22, z - .72, gx(y, .16), y + .22, z - .56, .02, m['trim'])                          # base on the pillar
            sheet(cab, span(cab_back + .1, -16.6, .5), 5.30, 5.55, 1, way(off(side, .035)), stripe)
        sheet(cab, span(-16.53, -10.9, .4), 14.86, edge, 1, way(lambda z, y: (UPPER(y), y, z)), paint, inside)

        def pillar(t, w, sx=sx):                                                # windshield post, from the cowl to the roof
            y = 10.30 + (edge - 10.30) * t
            a = (7.42 + (5.98 - 7.42) * t, 10.52 + (15.02 - 10.52) * t, -5.12 - 5.42 * t)
            p = bez(a, (a[0] + .42, a[1] + .02, a[2] - .30), (UPPER(y), y, -6.05 - 4.85 * t), w)
            return sx * p[0], p[1], p[2]
        sheet(cab, span(0, 1, .08), 0, 1, 6, pillar, paint, inside, .16, lambda p: (p[0], 2, 4))

        def gusset(t, w, sx=sx):                                                # from the end of the cowl back to the foot of the post
            p = mix(cowl(1, 1 - w), pillar(0, w, 1), t)
            return sx * p[0], p[1] - .03 * (1 - t), p[2]
        sheet(cab, span(0, 1, .25), 0, 1, 6, gusset, paint, trim, .1, up)

    sheet(cab, sorted(set(span(-1, 1, .04) + [s * q for s in (-1, 1) for q in (.86, .87, .89, .90, .92, .94, .96, .98)])), 0, 1, 6, cowl, trim, trim, .10, up)
    for u in span(-.74, .66, .07):                                              # air intake slots
        for w in (.14, .27, .40, .53):
            sheet(cab, span(u + .008, u + .062, .018), w - .035, w + .035, 1, lambda a, b: (lambda p: (p[0], p[1] + .012, p[2]))(cowl(a, b)), m['tire'], out=up)
    back = lambda q, y: (q * (UPPER(y) if y > 10.3 else LOWER(y) - .1), y, leave(y) + .02)
    aft = lambda p: (0, 0, -1)
    # Narrower rear window (-0.74..0.74) keeps solid wrap-around white C-pillars visible from the side like Kinger's real cab
    windowed(cab, -1, 1, 4.6, edge + .02, [(-.74, .74, 10.95, 14.55, .08)], back, m, paint, .1, inside, out=aft, pane_of=sc.part('rear_window'))
    # Crisp top-rear cab roof header blending cleanly into the roof crown (no rearward puff/bulge)
    def cab_hdr(q, t):
        a, b = back(q, edge), roof(leave(15.2), q)
        mid = ((a[0] + b[0]) * .5, b[1] - .02 * (1 - t), (a[2] + b[2]) * .5 + .02)
        return bez(a, mid, b, t)
    sheet(cab, qs, 0, 1, 6, cab_hdr, paint, inside, .12, lambda p: (0, 1.0, -.55))
    # Center high-mounted red third brake lamp (CHMSL) on top-rear edge of cab roof
    lamp3 = sc.part('third_brake_lamp')
    lamp3.bevel_box(-1.15, 15.36, leave(15.2) - .06, 1.15, 15.56, leave(15.2) + .55, .06, m['taillight'])
    lamp3.bevel_box(-1.22, 15.34, leave(15.2) - .04, 1.22, 15.46, leave(15.2) + .58, .04, trim)
    # Kinger extended-cab SLS black-and-red C-pillar badges; Queenie regular-cab SL black B-pillar badges
    if not short:
        for sx in (1, -1):
            bx = sx * (UPPER(11.15) + .03)
            cab.bevel_box(bx - sx * .02, 10.88, -21.22, bx + sx * .04, 11.42, -20.66, .02, trim)
            cab.bevel_box(bx + sx * .01, 10.96, -21.15, bx + sx * .05, 11.34, -20.73, .01, m['red_badge'])
    else:
        for sx in (1, -1):
            bx = sx * (UPPER(10.85) + .03)
            cab.bevel_box(bx - sx * .02, 10.58, -17.08, bx + sx * .04, 11.08, -16.62, .02, trim)
            cab.bevel_box(bx + sx * .01, 10.66, -17.00, bx + sx * .045, 11.00, -16.70, .01, m['alum'])

    ws = sc.part('windshield')

    def shield(q, t):
        a, b = glass_foot(q), (5.92 * q, 15.30 - .28 * q * q, -9.86 - .72 * q * q)
        p = mix(a, b, t)
        return p[0], p[1] + .22 * math.sin(math.pi * t), p[2] + .10 * math.sin(math.pi * t)
    qs = span(-1, 1, .08)
    glazing(ws, qs, lambda q: 0, lambda q: 1, shield, m, 'glass', lambda p: (0, 1, 1), .09)
    # Wipers at rest: both point to the passenger side, pivots stand in the cowl (places from the scans)
    for u, q0, q1 in ((.775, .58, -.10), (-.013, -.17, -.74)):
        p, e = cowl(u, .55), shield(q0, .045)
        ws.cyl((p[0], p[1] - .02, p[2]), (p[0], p[1] + .16, p[2]), .12, .09, trim, segs=14)
        ws.tube([(p[0], p[1] + .13, p[2]), ((p[0] + e[0]) / 2, max(p[1], e[1]) + .17, (p[2] + e[2]) / 2), (e[0], e[1] + .16, e[2]),
                 (lambda c: (c[0], c[1] + .14, c[2]))(shield((q0 + q1) / 2, .05))], .05, trim, segs=6)
        ws.tube([(lambda c: (c[0], c[1] + .07, c[2] + .03))(shield(q0 + (q1 - q0) * t, .045)) for t in span(0, 1, .1)], .045, m['tire'], segs=6)

    seam = sc.part('rear_cab_seam')                                            # the leak: passenger side rear corner, below the back glass
    seam.tube([back(q, 10.62) for q in (-.70, -.8, -.9, -.985)] + [flip(side)(cab_back + .30, 10.42)], .10, m['red'], segs=8)

    for s in (1, -1):                                                           # post that carries the door hinges. Width is an estimate
        cab.box(min(s * 7.55, s * 7.63), 4.35, -5.40, max(s * 7.55, s * 7.63), 10.2, -4.20, paint)

    door = sc.part('door')
    sheet(door, span(-16.45, -4.83, .4), 3.6, 10.27, 24, side, paint, inside, .55)
    if not short:
        sheet(door, span(-16.40, -4.90, .6), 5.30, 5.55, 1, off(side, .035), stripe)
    else:
        # Sun-faded ghosted ex-City fleet decal patch on both regular-cab doors (confirmed on Queenie exterior scans)
        decal_ghost = sc.mat('decal_ghost', (.76, .75, .72, 1.0), 0.0, .80)
        decal_ink = sc.mat('decal_ink', (.58, .58, .56, 1.0), 0.0, .85)
        sheet(door, span(-12.6, -7.4, .65), 7.35, 9.10, 4, off(side, .016), decal_ghost)
        # Circular faded city emblem on the forward side of the decal + ghosted two-line lettering & lower dept line
        zc, yc, rr = -8.45, 8.38, .52
        door.tube([off(side, .024)(zc + rr * math.cos(a), yc + rr * math.sin(a)) for a in span(0, 2 * math.pi, math.pi / 10)], .035, decal_ink, segs=5)
        for dy_bar in (-.22, 0.0, .22):
            hw = math.sqrt(max(0.01, rr * rr - dy_bar * dy_bar)) * .82
            door.tube([off(side, .024)(zc - hw, yc + dy_bar), off(side, .024)(zc + hw, yc + dy_bar)], .030, decal_ink, segs=4)
        for y_ln, z0_ln, z1_ln, rad in ((8.68, -11.9, -9.25, .042), (8.22, -12.15, -9.25, .046), (7.68, -11.6, -9.55, .028)):
            door.tube([off(side, .024)(z, y_ln) for z in span(z0_ln, z1_ln, .45)], rad, decal_ink, segs=4)
    handle = sc.part('door_handle')
    sheet(handle, [-16.32, -16.2, -15.5, -14.8, -14.68], 8.62, 9.36, 2, off(side, .03), trim)
    sheet(handle, span(-16.15, -14.85, .3), 8.80, 9.12, 2, off(side, .12), m['molding'], trim, .06)
    sc.mirror(handle)
    door.tube([side(z, 10.29) for z in span(-15.98, -6.1, .6)], .07, trim, segs=6)
    # Painted outer rear door window-frame post aligning cleanly with the -16.45 lower door shut-line
    sheet(door, [-16.45, -16.28], 10.27, 14.86, 8, lambda z, y: (UPPER(y), y, z), paint, inside, .16)
    sc.mirror(door)
    badge_mat = trim if short else m['plastic_w']
    letters(door, 'SONOMA', -5.8, 5.33, .34, .19, .022, 0, -1, badge_mat, lambda u, y, _: off(side, .05)(u, y))
    letters(sc.parts[-1], 'SONOMA', -8.4, 5.33, .34, .19, .022, 0, 1, badge_mat, lambda u, y, _: flip(off(side, .05))(u, y))

    dg = sc.part('door_glass')
    slope = lambda u: min(14.84, 10.40 + (-6.25 - u) * .945)
    us = sorted(set(span(-16.36, -11, .5) + span(-11, -6.3, .3)))
    glazing(dg, us, lambda u: 10.33, slope, lambda z, y: (UPPER(y) - .03, y, z), m, 'glass', r=.10)
    if short:
        # Smoked acrylic vent-visor rain guard along upper window edge (confirmed on Queenie exterior scans)
        visor_mat = sc.mat('rain_visor', (.06, .065, .075, .78), .08, .18, 'BLEND')
        sheet(dg, us, 0, 1, 3, lambda u, t: (UPPER(slope(u)) + .04 + .22 * t, slope(u) + .04 - .34 * t, u), visor_mat, visor_mat, .03)
    sc.mirror(dg)

    mir = sc.part('mirror')
    mir.bevel_box(7.55, 10.35, -7.6, 8.25, 11.15, -6.6, .12, trim)
    mir.bevel_box(8.1, 10.55, -8.1, 8.8, 10.95, -7.4, .12, trim)
    mir.bevel_box(8.45, 10.50, -8.65, 10.15, 11.90, -7.75, .28, trim)
    mir.box(8.62, 10.66, -8.70, 9.98, 11.74, -8.62, m['reflector'])
    sc.mirror(mir)

    # Bed with the fuel door, liner and wheel tubs
    bed = sc.part('bed_outer')
    zs = sorted(set(span(BED_BACK, BED_FRONT, .16) + [ARCH_R[0] + s * ARCH_R[2] * q for s in (-1, 1) for q in (.9, .96, .99, .9999, 1.0001)]))
    for sx in (1, -1):
        way = (lambda f: f) if sx > 0 else flip

        def wall(z, v):
            lo = arch(z, 3.65)
            if v <= 3:
                return side(z, lo + (10.0 - lo) * v / 3)
            a = side(z, 10.0)
            return bez(a, (a[0] - .1, 10.27, z), (7.15, 10.28, z), v - 3)
        sheet(bed, zs, 0, 4, 40, way(wall), paint, m['bedliner'], .12)
        sheet(bed, [min(BED_FRONT - .05, max(BED_BACK + .1, z)) for z in zs], lambda z: arch(z, 6.2), 10.25, 4, lambda z, y, sx=sx: (sx * 7.0, y, z), m['bedliner'], m['bedliner'], .2, lambda p, sx=sx: (-sx, 0, 0))
        if not short:
            for a, b in ((BED_BACK + .05, ARCH_R[0] - 4.45), (ARCH_R[0] + 4.45, BED_FRONT - .05)):
                sheet(bed, span(a, b, .5), 5.30, 5.55, 1, way(off(side, .035)), stripe)
        liner(bed, ARCH_R, m, 5.6, sx)
        w = side(BED_BACK, 7)[0]
        sheet(bed, [sx * 6.98, sx * 7.4, sx * (w - .02)], 5.7, 10.2, 6, lambda x, y: (x, y, BED_BACK - .04), paint, trim, out=aft)
    TUB = (ARCH_R[0] - ARCH_R[2] * .79, ARCH_R[0] + ARCH_R[2] * .79)            # the floor leaves room for the tires, a wheel tub covers each
    bed.box(-5.6, 6.0, BED_BACK + .1, 5.6, 6.2, BED_FRONT - .05, m['bedliner'])
    for sx in (1, -1):
        for a, b in ((BED_BACK + .1, TUB[0]), (TUB[1], BED_FRONT - .05)):
            bed.box(*(sorted((sx * 5.6, sx * 7.1))[0], 6.0, a), *(sorted((sx * 5.6, sx * 7.1))[1], 6.2, b), m['bedliner'])
        sheet(bed, span(TUB[0], TUB[1], .16), 5.95, lambda z: arch(z, 5.95) + .03, 1, lambda z, y, sx=sx: (sx * 5.6, y, z), m['bedliner'], trim, .06, lambda p, sx=sx: (-sx, 0, 0))
    for i in range(6):                                                          # cross sills under the floor
        z = BED_BACK + 1.2 + (BED_FRONT - BED_BACK - 2.4) * i / 5
        w = 5.55 if TUB[0] < z + .32 and z - .32 < TUB[1] else 6.9
        bed.bevel_box(-w, 5.72, z - .32, w, 6.02, z + .32, .07, pan)
    bed.box(-7.1, 6.0, BED_FRONT - .25, 7.1, 10.25, BED_FRONT - .05, paint)
    for x in range(-6, 7):
        for a, b in ((BED_BACK + .3, TUB[0]), (TUB[1], BED_FRONT - .4)) if abs(x) == 6 else ((BED_BACK + .3, BED_FRONT - .4),):
            bed.box(x - .18, 6.2, a, x + .18, 6.32, b, m['bedliner'])
    bed.tube([off(side, .015)(-24.05 + .84 * math.cos(a * math.pi / 14), 7.15 + .84 * math.sin(a * math.pi / 14)) for a in range(29)], .03, trim, segs=5)

    # Tailgate (drop-down bed door) — matched to Queenie & Kinger rear scans: smooth slightly convex panel, upper-center handle bezel, red GMC on driver (+X) side, SONOMA on passenger (-X) side
    gate = sc.part('tailgate')
    def gate_skin(x, y):
        crease = .05 * math.exp(-((y - 7.35) / .28) ** 2)
        tuck = .16 * max(0, 6.70 - y) ** 2 * .30
        return x, y, BED_BACK - .10 - crease + tuck
    sheet(gate, span(-6.88, 6.88, .35), 5.64, 10.12, 16, gate_skin, paint, m['bedliner'], .34, aft)
    # Protective top edge cap & lower sill closure
    gate.bevel_box(-6.88, 10.06, BED_BACK - .12, 6.88, 10.20, BED_BACK + .28, .04, trim)
    # Recessed upper-center tailgate handle bezel (exact position seen on Kinger rear scan: y=8.55..9.22) + lift latch + lock cylinder
    gate.bevel_box(-.76, 8.55, BED_BACK - .18, .76, 9.22, BED_BACK - .04, .06, trim)
    gate.box(-.64, 8.66, BED_BACK - .20, .64, 9.12, BED_BACK - .15, m['frame'])
    gate.bevel_box(-.52, 8.86, BED_BACK - .23, .52, 9.06, BED_BACK - .14, .04, trim)   # lift latch lever
    gate.cyl((.56, 8.88, BED_BACK - .19), (.56, 8.88, BED_BACK - .12), .065, .065, m['chrome'], segs=12)
    # Left & right pivot hinge pins + steel support cables inside bed edges
    for sx in (1, -1):
        gate.cyl((sx * 6.88, 5.95, BED_BACK + .06), (sx * 7.08, 5.95, BED_BACK + .06), .10, .10, m['steel'], segs=10)
        gate.tube([(sx * 6.78, 8.85, BED_BACK + .22), (sx * 6.86, 7.60, BED_BACK + .30), (sx * 6.78, 6.35, BED_BACK + .22)], .03, m['steel'], segs=6)
    # Scan-verified badge sides: red GMC on driver (+X) lower-left, SONOMA on passenger (-X) lower-right
    letters(gate, 'GMC', 5.65, 6.28, .44, .30, .045, BED_BACK - .14, -1, m['red_badge'])
    letters(gate, 'SONOMA', -3.35, 6.28, .38, .26, .035, BED_BACK - .14, -1, trim)

    tail = sc.part('taillight')
    w = side(BED_BACK, 8.4)[0] + .08

    def wrap(u, y, back=0.0):                                                   # u: 0 at the tailgate, 1 at the corner, 2 forward on the side
        t = min(1.0, max(0.0, (u - .72) / .56))
        a, b = (7.02 + (w - 7.02) * min(1, u), BED_BACK - .13), (w, BED_BACK - .13 + 1.65 * max(0.0, u - 1))
        k = .05 * math.sin(math.pi * t)
        p = a if u <= 1 else b
        return p[0] - k * .5 - back * min(1, u) + (side(p[1], y)[0] - side(BED_BACK, 8.4)[0]) * min(1, u), y, p[1] + k * .5 + back
    LAMP_T = (.04, 1.94, 7.44, 9.50, .16)
    out_t = lambda p: (.6, 0, -1) if p[2] < BED_BACK + .02 else (1, 0, 0)
    us = sorted(set(span(.04, 1.94, .08)))
    edge_t = lambda u: .16 - math.sqrt(max(0, .16 ** 2 - max(0, abs(u - .99) - .79) ** 2))
    sheet(tail, us, lambda u: 7.44 + edge_t(u), lambda u: 9.50 - edge_t(u), 10, wrap, m['taillight'], trim, .06, out_t)
    ring_t = [wrap(u, 7.44 + edge_t(u), .01) for u in us] + [wrap(u, 9.50 - edge_t(u), .01) for u in reversed(us)]
    tail.tube(ring_t + ring_t[:1], .035, trim, segs=6)
    sheet(tail, span(.12, .92, .1), 7.60, 8.10, 2, lambda u, y: wrap(u, y, -.03), m['headlight'], out=out_t)     # reverse light
    tail.tube([wrap(u, 8.16, -.02) for u in span(.06, 1.92, .1)], .02, trim, segs=5)
    sc.mirror(tail)

    # Rear step bumper — 1995 GMC Sonoma factory step bumper: flush full-width face bar with subtle recessed
    # license-plate cove, modest lower tow-ball step shelf in front of the plate, black rubber step pads,
    # circular tow-ball hole, and license-plate lamps mounted on the outer left/right cheeks of the step cutout.
    rb = sc.part('bumper_rear')
    pts = [(0, -42.72), (3, -42.70), (6, -42.60), (7.3, -42.28), (7.95, -41.45), (8.12, -39.75)]
    rx, rz = curve(*[(i, p[0]) for i, p in enumerate(pts)]), curve(*[(i, p[1]) for i, p in enumerate(pts)])
    rp = curve((3.65, .52), (3.95, .14), (4.38, 0), (5.20, 0), (5.45, .10), (5.55, .28))

    def step(q, y, push=0.0):
        s, a = (1 if q >= 0 else -1), abs(q)
        x_val = rx(a)
        # Center notch (|x| < 2.25): lower face stays flush with the outer bumper bar; upper wall recesses ~5.2 cm
        # inward behind the lower step shelf to hold the license plate.
        in_cove = max(0.0, min(1.0, (2.60 - x_val) / .55))
        is_upper = max(0.0, min(1.0, (y - 4.34) / .14))
        dz = in_cove * (.52 * is_upper)
        return s * (x_val - (rp(y) * .4 - push) * min(1, a / 5)), y, rz(a) + (rp(y) - push + dz) * (1 - min(1, a / 5))
    outward = lambda p: (p[0] * .3, 0, -1.6 if p[2] < -41 else -.1)
    qs_rb = sorted(set(span(-5, 5, .16) + [s * q for s in (-1, 1) for q in (.58, .66, .74, .82, .90)]))
    sheet(rb, qs_rb, 3.65, 5.55, 22, step, paint, trim, out=outward)
    # Full-width top return deck closing cleanly back to the tailgate sill (zero gap above the plate)
    sheet(rb, span(-3.95, 3.95, .20), 0, 1, 3, lambda q, t: mix(step(q, 5.55), (step(q, 5.55)[0], 5.58, BED_BACK - .10), t), paint, trim, out=up)
    # Flush lower center step shelf IN FRONT OF the license plate, split slightly back from the plate wall to leave
    # the factory bottom clearance/drain slot where the lower edge of the license plate drops in & water drains out.
    rb.bevel_box(-2.18, 3.74, -42.74, 2.18, 4.38, -42.28, .04, paint)
    # Dark through-slot recess right at the base of the license-plate pocket (plate clearance & water drain)
    rb.box(-1.58, 3.74, -42.28, 1.58, 4.40, -42.12, m['frame'])
    # Black textured rubber step pad on top of the center tow-ball step shelf (stops cleanly ahead of the plate slot)
    rb.bevel_box(-2.06, 4.37, -42.70, 2.06, 4.43, -42.30, .025, trim)
    # Circular tow-ball mounting hole centered on the step shelf in front of the license plate
    rb.cyl((0.0, 4.41, -42.50), (0.0, 4.46, -42.50), .24, .24, m['steel'], segs=20)
    rb.cyl((0.0, 3.72, -42.50), (0.0, 4.47, -42.50), .15, .15, m['frame'], segs=20)
    # Left & right outer wing black top rubber step pads + recessed horizontal outer bumper trim strips
    for sx in (1, -1):
        rb.bevel_box(min(sx * 2.52, sx * 6.75), 5.54, -42.54, max(sx * 2.52, sx * 6.75), 5.64, BED_BACK - .22, .04, trim)
        rb.bevel_box(min(sx * 2.75, sx * 6.55), 4.78, -42.76, max(sx * 2.75, sx * 6.55), 4.96, -42.66, .03, trim)
    # Recessed upright license-plate backing dropping down into the bottom clearance/drain slot
    rb.bevel_box(-1.50, 4.24, -42.22, 1.50, 5.40, -42.12, .02, trim)
    # Hole for the wheel wrench that turns the spare tire winch (owner's manual 5-25; which side is an estimate)
    rb.cyl((1.82, 5.27, -42.27), (1.82, 5.27, -42.05), .17, .17, trim, segs=20)
    rb.cyl((1.82, 5.27, -42.275), (1.82, 5.27, -42.26), .125, .125, m['frame'], segs=20)
    # Dual hooded GM step-bumper rear license-plate lamps on the left/right side cheeks of the step cutout, aimed inward at the plate
    for sx in (1, -1):
        rb.bevel_box(min(sx * 2.16, sx * 2.50), 4.86, -42.64, max(sx * 2.16, sx * 2.50), 5.18, -42.34, .04, trim)
        rb.cyl((sx * 2.28, 5.02, -42.49), (sx * 2.14, 5.02, -42.49), .13, .11, m['headlight'], segs=12)

    if short:                                                                   # bed, lamps and bumper move up behind the shorter cab; no cap
        for p in sc.parts:
            if p.name.removesuffix('_r') in ('bed_outer', 'tailgate', 'taillight', 'bumper_rear'):
                shift(p, SHORT)
        return

    # Cap: LEER Crown high-rise fiberglass, sloped cab-matching front rising to shoulder (y~13.75) then S-curving back into crown
    can = sc.part('leer_canopy')
    white = m['canopy']
    slant = lambda y: BED_BACK + .10 + (y - 10.3) * .266
    # Front contour matches photo_97: leans forward along cab C-pillar up to y=13.75 shoulder, then curves smoothly back into roof brow
    can_front = curve((10.30, BED_FRONT + .02), (11.6, BED_FRONT + .20), (12.8, BED_FRONT + .38), (13.75, BED_FRONT + .48), (14.25, BED_FRONT + .22), (14.75, BED_FRONT + .06), (15.55, BED_FRONT - .12))

    def shell(z, v):                                                          # v: 0 at the rail to 1 at the roof edge
        y = 10.32 + (CANOPY(z) - .50 - 10.32) * v
        w_back = max(0.0, min(1.0, (-39.0 - z) / 2.4))
        w_front = max(0.0, min(1.0, (z - (BED_FRONT - 2.8)) / 2.8))
        z_out = z + (slant(y) - BED_BACK) * w_back + (can_front(y) - BED_FRONT) * w_front
        # Subtle sculpted recessed upper window channel & high-rise shoulder step
        recess = -.10 * math.sin(math.pi * max(0.0, min(1.0, (v - .14) / .68))) if (BED_BACK + 1.2 < z < BED_FRONT - 1.0) else 0.0
        # Slight inward shoulder tuck where the upper front notch curves into the roof brow
        tuck = -.14 * max(0.0, min(1.0, (y - 13.75) / .9)) * (w_front ** 2)
        return UPPER(y) + PLAN(z) * .8 + recess + tuck, y, z_out
    part_v = lambda z, y: (y - 10.32) / (CANOPY(z) - .50 - 10.32)
    wins = [(-39.05, -34.95, 11.2, 15.55, .5), (-34.45, -23.65, 11.3, 14.4, .55)]
    for sx in (1, -1):
        f = lambda z, y: shell(z, part_v(z, y))
        windowed(can, BED_BACK, BED_FRONT, 10.32, lambda z: CANOPY(z) - .50, wins, f if sx > 0 else flip(f), m, white, inner=inside)
        can.tube([(lambda p: (sx * p[0], p[1], p[2]))(f(-29.05, y)) for y in span(11.35, 14.35, .75)], .07, trim, segs=6)

    def lid(z, q):
        s, a = (1 if q >= 0 else -1), abs(q)
        e = shell(z, 1)
        c = CANOPY(z)
        flat = (e[0] - .95, c - .10, e[2])
        p = bez(e, (e[0] - .20, c - .13, e[2]), flat, (1 - a) / .2) if a > .8 else (a / .8 * flat[0], c - .10 * (a / .8) ** 2, e[2])
        return s * p[0], p[1], p[2]
    qs = sorted(set([s * a for s in (-1, 1) for a in (1, .97, .94, .9, .86, .82, .8)] + span(-.7, .7, .1)))
    sheet(can, span(BED_BACK, BED_FRONT, .5), -1, 1, 40, lid, white, inside, .12, up)
    rim = lambda y: UPPER(y) + PLAN(-41) * .8
    behind = lambda q, y: (q * rim(y), y, slant(y) - .01)
    windowed(can, -1, 1, 10.32, 16.42, [(-.93, .93, 10.45, 16.12, .06)], behind, m, white, .1, inside, out=aft)
    can.tube([behind(q, 10.72) for q in (-.9, 0, .9)], .16, trim, segs=8)       # bottom bar of the glass, with its latch
    can.bevel_box(-6.5, 10.6, slant(10.7) - .32, -5.9, 11.1, slant(10.7) - .1, .05, m['chrome'])
    for sx in (1, -1):
        # Aluminum bed-rail trim strip where the LEER canopy meets the bed rail
        can.tube([(sx * (UPPER(10.32) + PLAN(z) * .8 + .04), 10.34, z) for z in span(BED_BACK + .3, BED_FRONT - .05, 1.2)], .05, m['chrome'], segs=6)
        # Small brass/gold LEER Crown emblem at lower rear corners of canopy
        ex = sx * (UPPER(10.75) + PLAN(-40.2) * .8 + .04)
        can.bevel_box(ex - sx * .02, 10.58, -40.55, ex + sx * .04, 10.95, -39.75, .02, m['copper'])
        # Rear mud flaps behind Kinger's rear tires
        can.bevel_box(sx * 6.0, 1.95, -35.65, sx * 7.85, 3.95, -35.50, .03, m['plastic_w'])
    front_wall = lambda q, y: (q * (UPPER(y) + PLAN(BED_FRONT) * .8 - .14 * max(0.0, min(1.0, (y - 13.75) / .9))), y, can_front(y) - .02)
    windowed(can, -1, 1, 10.32, 15.05, [(-.76, .76, 11.0, 14.35, .08)], front_wall, m, white, .1, inside, out=lambda p: (0, 0, 1))
    # Smoothly curved front roof brow of the LEER canopy blending up into the crown
    def can_hdr(q, t):
        a, b = front_wall(q, 15.05), lid(BED_FRONT, q)
        mid = ((a[0] + b[0]) * .5, b[1] - .05 * (1 - t), (a[2] + b[2]) * .5 + .06)
        return bez(a, mid, b, t)
    sheet(can, qs, 0, 1, 6, can_hdr, white, inside, .12, lambda p: (0, 1.0, .55))


def rounded(u0, u1, v0, v1, r):
    """Outline of a rectangle with round corners: a -> (u, v), once around for a from 0 to 2 pi. Also the angles worth a corner."""
    cu, cv, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2

    def f(a):
        c, s = math.cos(a), math.sin(a)
        k = min(hu / max(1e-9, abs(c)), hv / max(1e-9, abs(s)))                 # ray from the middle to the edge
        x, y = abs(c * k), abs(s * k)
        dx, dy = x - (hu - r), y - (hv - r)
        if dx > 0 and dy > 0:
            d = math.hypot(dx, dy)
            x, y = hu - r + r * dx / d, hv - r + r * dy / d
        return cu + math.copysign(x, c), cv + math.copysign(y, s)
    t = math.atan2(hv, hu)
    fine = [q * math.pi + s * t + d for q, s in ((0, 1), (1, -1), (1, 1), (2, -1)) for d in span(-.22, .22, .02)]
    return f, sorted(set(span(0, 2 * math.pi, .06) + fine))


def framed(part, outer, hole, f, mat, wall=None, depth=0.0, out=None):
    """The panel on f(u, v) between the rectangle `outer` (u0, u1, v0, v1) and the round-cornered `hole` (u0, u1, v0, v1, r). f(u, v, back) for its walls."""
    edge, angles = rounded(*hole)
    rim = rounded(*outer, 1e-6)[0]
    hu, hv = (hole[0] + hole[1]) / 2, (hole[2] + hole[3]) / 2
    ou, ov = (outer[0] + outer[1]) / 2, (outer[2] + outer[3]) / 2
    sq = lambda a: math.atan2(math.sin(a) * (hole[1] - hole[0]) and math.sin(a) * (outer[3] - outer[2]) / (hole[3] - hole[2]), math.cos(a) * (outer[1] - outer[0]) / (hole[1] - hole[0]))

    def ring(a, w):
        p, q = edge(a), rim(sq(a))
        return f(p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w, 0)
    sheet(part, angles, 0, 1, 3, ring, mat, out=out)
    if wall is not None:
        middle = f(hu, hv, depth / 2)
        sheet(part, angles, 0, 1, 3, lambda a, w: f(*edge(a), depth * w), wall, out=lambda p: tuple(middle[i] - p[i] for i in range(3)))


def filled(part, hole, f, mat, back=0.0, grow=0.0, out=None):
    """The same round-cornered shape as a closed face."""
    edge, angles = rounded(hole[0] - grow, hole[1] + grow, hole[2] - grow, hole[3] + grow, hole[4] + grow)
    cu, cv = (hole[0] + hole[1]) / 2, (hole[2] + hole[3]) / 2
    sheet(part, angles, .01, 1, 6, lambda a, w: f(cu + (edge(a)[0] - cu) * w, cv + (edge(a)[1] - cv) * w, back), mat, out=out)


def shift(part, dz, start=None, end=None):
    """Moves a part forward. With `start` and `end` only what is behind `end`, fading out toward `start`."""
    for pos, _, _ in part.prims.values():
        for i in range(2, len(pos), 3):
            pos[i] += dz if start is None else dz * min(1.0, max(0.0, (start - pos[i]) / (start - end)))


def off(f, d):
    return lambda u, v: (lambda p: (p[0] + d, p[1], p[2]))(f(u, v))


def liner(part, a, m, x0, sx=1):
    """The dark wheelhouse above a tire."""
    zc, yc, rz, ry = a

    def f(t, x):
        c, s = math.cos(t), math.sin(t)
        q = (abs(c) ** 2.4 + abs(s) ** 2.4) ** (-1 / 2.4)
        return sx * x, yc + (ry + .03) * q * s, zc + (rz + .03) * q * c
    down = lambda p: (0, yc - p[1], zc - p[2])
    sheet(part, span(0, math.pi, math.pi / 24), x0, 8.2, 3, f, m['trim'], m['trim'], .06, down)


# ---- Wheels ----

def wheel(w, z, m, trim_ring=True):
    """15 in steel rally wheel with a dark center cap, as on the truck; P205/75R15."""
    y, n = 3.40, 48
    ring = lambda prof, mat, k=n: w.smooth_grid([[(x, y + r * math.cos(2 * math.pi * i / k), z + r * math.sin(2 * math.pi * i / k)) for i in range(k)] for x, r in prof], mat, closed_v=True, flip=True)
    ring([(6.05, 1.95), (6.0, 2.2), (5.98, 2.75), (6.15, 3.2), (6.4, 3.37), (7.0, 3.42), (7.6, 3.37), (7.86, 3.2), (8.04, 2.75), (8.02, 2.25), (7.9, 1.98)], m['tire'])
    for x in (6.55, 6.85, 7.15, 7.45):
        ring([(x - .04, 3.43), (x, 3.40), (x + .04, 3.43)], m['trim'], 36)
    ring([(6.2, 1.9), (7.86, 1.9), (7.92, 2.03), (7.94, 1.98), (7.86, 1.84), (7.62, 1.74), (7.45, 1.66)], m['alum'] if trim_ring else m['steel_wheel'])
    ring([(7.45, 1.66), (7.40, 1.55), (7.50, 1.30), (7.52, 1.05), (7.46, .86), (7.44, 0.01)], m['steel_wheel'])
    for i in range(8):                                                          # hand holes, wider than high
        a = 2 * math.pi * (i + .5) / 8

        def hole(b, t, a=a):
            u, v = .27 * t * math.cos(b), 1.43 + .17 * t * math.sin(b)
            return 7.515 - .05 * (1 - t), y + v * math.cos(a) - u * math.sin(a), z + v * math.sin(a) + u * math.cos(a)
        sheet(w, span(0, 2 * math.pi, .3), .01, 1, 2, hole, m['trim'], out=lambda p: (1, 0, 0))
    inside = lambda prof, mat: w.smooth_grid([[(x, y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for x, r in prof], mat, closed_v=True)
    inside([(6.05, 1.97), (6.2, 1.86), (6.5, 1.80), (7.40, 1.74), (7.40, .5)], m['steel_wheel'])
    ring([(7.42, .92), (7.58, .90), (7.66, .80)], m['chrome'])
    ring([(7.60, .84), (7.70, .72), (7.72, .40), (7.80, .34), (7.80, .01)], m['trim'])
    w.box(7.79, y - .07, z - .26, 7.83, y + .07, z + .26, m['red_badge'])
    w.cyl((7.48, y + 1.76, z), (7.74, y + 1.84, z), .04, .035, m['tire'], segs=8)       # rubber valve stem
    w.cyl((7.74, y + 1.84, z), (7.80, y + 1.86, z), .042, .042, m['chrome'], segs=6)    # valve cap


# ---- Engine bay ----

# Where things were in sonoma_model.py and where the scan shows them. Wires near an old place move along.
TUNNEL_IN = (-2.80, 5.75, -3.38)                                                # behind the right head, where the engine loom turns to the transmission
MOVED = [
    ((-4.65, 7.55, 2.7), (-4.93, 8.35, 3.18)), ((-4.65, 7.55, 3.8), (-6.13, 8.35, 3.18)), ((2.45, 8.2, 1.5), (2.0, 9.0, 1.05)),
    ((6.5, 8.5, -3.5), (6.22, 9.55, -1.95)), ((5.25, 7.8, -2.4), (5.9, 9.3, .35)), ((-5.6, 7.6, -4.9), (-5.75, 9.0, -1.9)), ((-2.45, 8.2, 1.55), (-2.2, 9.5, .55)),
    ((-4.15, 8.85, -4.55), (-4.2, 10.0, .60)), ((3.5, 8.1, -3.7), (3.8, 8.7, -1.9)), ((0.0, 8.45, -.6), (0.0, 9.1, -.6)), ((0.0, 8.5, -3.65), (.2, 9.0, -2.6)), ((-2.2, 5.6, -5.2), TUNNEL_IN),
    ((6.55, 8.0, 6.4), (5.75, 7.70, 6.0)), ((-6.55, 8.0, 6.4), (-5.75, 7.70, 6.0)), ((1.3, 9.2, -5.3), (1.3, 9.75, -3.2)),
]


def warp(p):
    """Takes a point of the shared wiring to its place on this truck."""
    x, y, z = p
    near, d = min(((b, math.dist(p, a)) for a, b in MOVED), key=lambda q: q[1])
    if d < .55:
        return near
    if y > 11 and abs(x) > UPPER(y) - .45:                                       # pillars and roof lean in more than the old cab
        x = math.copysign(UPPER(y) - .45, x)
    if z > -6 and y > 6.3 and z < -1:                                            # firewall is further forward, up under the cowl
        z = -1 + (z + 1) * .54 if z > -5.95 else z
    if z > -4 and y > 8 and abs(x) > 6.4:                                        # along the inner fender, below the hood
        x, y = math.copysign(6.72, x), min(y + .55, HOOD_E(z) - .55)
    elif z > 5 and y > 8.6:
        y = 8.95
    return x, y, z


FW_Z = -3.08                                                                    # firewall outboard of the booster: both Queenie bay scans read -3.05 to -3.12
PLUG = (5.95, 8.22)                                                             # middle of the bulkhead connector, from the same scans


def toe_z(y):
    """Front face of the sloped toe board."""
    return -5.65 + (y - 4.0) * (2.10 / 2.30)


def router():
    """Takes whole wires of the shared wiring to this truck. On the left they pass the firewall only inside the bulkhead connector.

    The shared wiring marks the left firewall by points near (5.8, 8.8, -5.5). Order of the terminals is not documented here, each wire just gets its own."""
    count = [0]
    at_wall = lambda p: 5.0 < p[0] < 6.5 and 8.4 < p[1] < 9.1 and -5.6 < p[2] < -5.4
    cowl = lambda p: .5 < p[0] < 4.7 and 8.8 < p[1] < 9.1 and -5.6 < p[2] < -5.4     # the run across the bay

    def route(pts, r):
        out, i, up = [], 0, False
        while i < len(pts):
            if not at_wall(pts[i]):
                p = pts[i]
                if cowl(p):                                                     # over the booster and the wiper motor, below the cowl
                    if out and not up:
                        out.append((2.45, 9.4, -3.25))
                    out.append((p[0], 10.2 + (p[1] - 8.95) * .5, -3.25))
                    up = True
                else:
                    if up and p[0] < .5 and p[1] > 8:                            # down again, past the transmission dipstick if it goes that far
                        x = -2.6 if p[0] < -2.6 else -.1
                        out += [(x, 10.2, -3.25), (x, 9.2, -3.36)]
                    elif up and p[2] > -2:
                        out.append((2.45, 9.4, -3.25))
                    up = False
                    q = warp(p)
                    if out and out[-1] == TUNNEL_IN and p[2] < -6:               # engine loom to the transmission: into the tunnel from the front
                        out.append((-2.00, 5.45, -3.44))
                    out.append(q)
                i += 1
                continue
            j = i
            while j + 1 < len(pts) and at_wall(pts[j + 1]):
                j += 1
            before, after = pts[i - 1] if i else None, pts[j + 1] if j + 1 < len(pts) else None
            cabin = lambda q: q is not None and q[2] < -7
            crosses = lambda q: q is not None and q[0] < 4.7 and q[1] > 8.6 and -5.6 < q[2] < -5.3
            if r > .06:
                x, y = PLUG
            else:
                n = count[0]
                count[0] += 1
                x, y = PLUG[0] + (-.36, -.27, -.18, -.09, .09, .18, .27, .36)[n % 8], PLUG[1] + (-.18, -.09, 0, .09, .18)[n // 8 % 5]
            if before and after and not cabin(before) and not cabin(after):    # stays in the bay, passes above the connector
                run = [(5.50, 8.72, -2.20)]
            else:
                run = [(x, y, -2.72), (x, y, -2.45)]
                if cabin(before) or cabin(after):
                    run.insert(0, (x, y, -3.80))
                if after is None or cabin(after):
                    run.reverse()
            rise = [(5.30, 9.05, -2.75), (5.22, 9.95, -2.86), (4.60, 10.2 + (y - PLUG[1]) * .15, -3.15)]    # up between booster and connector
            if crosses(before):
                run = rise[::-1] + run
            elif crosses(after):
                run, up = run + rise, True
            out += run
            i = j + 1
        return out

    return route


def bay(sc, m, variant='ext'):
    """Replaces the shared engine-bay parts by ones shaped and placed as on the scan. Heights are good to 2-3 cm."""
    import engine                                                               # it uses the shapes above
    rust = sc.mat('rust', (.17, .065, .038, 1.0), .1, .85)
    beige = sc.mat('tank', (.60, .48, .27, 1.0), 0, .6)
    grey = sc.mat('shroud', (.035, .037, .04, 1.0), 0, .65)
    m['steel_wheel'] = sc.mat('steel_wheel', (.60, .61, .62, 1.0), .55, .45)
    parts = {p.name: p for p in sc.parts}

    def new(name):
        parts[name].prims.clear()
        return parts[name]

    def both(name):
        p = parts[name + '_r']
        p.prims = parts[name].mirrored_copy(name + '_r').prims

    for name, z in (('wheel_front', 0.0), ('wheel_rear', -31.2 + (SHORT if variant == 'reg' else 0))):
        wheel(new(name), z, m, trim_ring=(variant != 'reg'))
        both(name)

    # Core support, latch panel, firewall and cowl join the frame
    fr = parts['frame_rails']
    arch = lambda x: 4.6 + 2.6 * max(0.0, 1 - (abs(x) / 2.351) ** 4) ** .5       # opening of the tunnel; its size is an estimate that clears the transmission
    xs = [2.35 * math.sin(a) for a in span(-math.pi / 2, math.pi / 2, math.pi / 16)]
    for x0, x1, y0, y1 in [(-6.8, xs[0], 6.3, 6.3), (xs[-1], 6.8, 6.3, 6.3)] + [(p, q, arch(p), arch(q)) for p, q in zip(xs, xs[1:])]:
        fr.quad((x0, y0, -3.55), (x1, y1, -3.55), (x1, 10.3, -3.55), (x0, 10.3, -3.55), m['frame'])
    sheet(fr, xs, 0, 1, 2, lambda x, t: (x, arch(x), -3.55 - 2.10 * t), m['frame'], out=lambda p: (p[0], 1, 0))      # tunnel up to where the floor pan starts
    for sx in (1, -1):                                                          # toe boards, open at the tunnel for the transmission
        fr.quad((sx * 2.35, 4.0, -5.65), (sx * 6.8, 4.0, -5.65), (sx * 6.8, 6.3, -3.55), (sx * 2.35, 6.3, -3.55), m['frame'])
    # Left of the booster the firewall stands further forward, flat, and carries the bulkhead connector (Queenie bay scans)
    for a, b, c, d in (((5.15, 7.5, FW_Z), (6.8, 7.5, FW_Z), (6.8, 10.3, FW_Z), (5.15, 10.3, FW_Z)),
                       ((5.02, 7.5, -3.55), (5.15, 7.5, FW_Z), (5.15, 10.3, FW_Z), (5.02, 10.3, -3.55)),
                       ((5.02, 7.1, -3.55), (6.8, 7.1, -3.55), (6.8, 7.5, FW_Z), (5.15, 7.5, FW_Z))):
        fr.quad(a, b, c, d, m['frame'])
    fr.bevel_box(-6.75, 8.75, 5.15, 6.75, 9.20, 5.75, .08, m['frame'])
    fr.bevel_box(-6.75, 6.2, 5.25, -4.3, 8.8, 5.45, .05, m['frame'])
    fr.bevel_box(4.3, 6.2, 5.25, 6.75, 8.8, 5.45, .05, m['frame'])
    sheet(fr, span(-4.1, 4.1, .5), 0, 1, 2, lambda x, t: (x, 8.62 - .12 * t, 5.75 + (HEAD_Z(abs(x)) - .75 - 5.75) * t), grey, out=lambda p: (0, 1, 0))
    fr.bevel_box(-6.6, 6.2, 3.2, -3.5, 7.2, 5.2, .06, m['frame'])                # battery tray
    # Inner wheelhouse liners live on fender_front / fender_front_r (not frame_rails) so removing the fender clears the wheel arch and never clips the reservoirs or ABS unit.

    if 'ac_condenser' in parts:
        cond = new('ac_condenser')
        cond.box(-4.0, 4.3, 5.78, 4.0, 8.4, 5.98, m['alum'])

    # Oil dipstick dives deep down beside passenger exhaust manifold at a dramatic outward diagonal angle
    stick = new('oil_dipstick')
    stick.tube([(-2.05, 4.4, -.45), (-2.90, 5.95, .85), (-3.80, 7.45, 2.02)], .065, m['frame'], segs=8)
    stick.tube([(-3.88 - .14 * math.cos(a * math.pi / 8), 7.60 + .16 * math.sin(a * math.pi / 8), 2.10 + .12 * math.cos(a * math.pi / 8)) for a in range(17)], .05, m['yellow'], segs=8)

    sc.part('belt_tensioner')
    parts['belt_tensioner'] = sc.parts[-1]
    engine.fit(sc, m, new, variant)

    # Scan-aligned serpentine belt wrapping crank, P/S pump, alternator, water pump & tensioner/idler (bypassing Kinger's unbelted A/C compressor)
    sbelt = new('serpentine_belt')
    if variant == 'ext':
        import ac
        ac.belt(sbelt, ac.WITHOUT, m['tire'])
    else:
        idler = (-2.28, 8.38, 2.40)
        sbelt.tube([
            (0.0, 4.45, 2.55),
            (2.55, 5.95, 2.55),
            (3.05, 6.50, 2.55),
            (2.38, 9.05, 2.75),
            (1.70, 9.25, 2.75),
            (0.0, 7.38, 2.58),
            (idler[0] - .55, idler[1] + .35, idler[2]),
            (idler[0] - .65, idler[1] - .25, idler[2]),
            (0.0, 4.45, 2.55),
        ], .085, m['tire'], segs=8)

    if variant == 'ext':
        # Electronic cruise control servo module (RPO K34 confirmed on Kinger RPO sticker & bay scan) + throttle cable to TBI
        cc = sc.part('cruise_control')
        # Left firewall / inner-fender shelf behind ABS BPMV & outboard of brake booster (clears ABS, master cylinder & hood ball)
        cc.bevel_box(5.62, 8.80, -3.04, 6.56, 9.80, -2.33, .09, m['trim'])         # above the bulkhead connector, both Kinger bay scans
        cc.cyl((5.78, 9.00, -2.33), (5.78, 9.00, -2.05), .13, .11, m['steel'], segs=12)
        cc.tube([(5.78, 9.00, -2.05), (4.82, 9.10, -1.85), (3.10, 9.20, -1.65), (1.65, 8.92, -1.25), (.68, 8.50, -.60)], .045, m['trim'], segs=8)

    if 'ac_compressor' in parts:                                                # two-prong socket of the clutch coil, nothing plugged in on the scan
        plug = sc.part('ac_clutch_socket')
        plug.bevel_box(-2.72, 9.86, 1.02, -2.36, 10.02, 1.36, .05, m['plastic_w'])
        for z in (1.38, 1.52):
            plug.box(-2.58, 10.02, z - .28, -2.50, 10.10, z - .24, m['copper'])

    if variant == 'ext':
        fuse, k = sc.part('battery_added_fuse'), engine.paints(sc)                  # not factory. Its path, on both bay scans: battery cable, two yellow crimps, fuse holder across the coolant tank, thin wire down to the fender
        engine.hose(fuse, [(-4.08, 8.13, 2.86), (-4.09, 8.24, 2.78), (-4.18, 8.55, 2.73), (-4.40, 9.02, 2.73), (-4.65, 9.24, 2.62), (-4.90, 9.25, 2.43), (-5.18, 9.19, 2.34)], .034, m['red'], 12, 60)
        engine.hose(fuse, [(-4.35, 8.92, 2.77), (-4.40, 9.02, 2.73), (-4.47, 9.10, 2.70)], .055, m['yellow'], 14, 10)
        engine.lathe(fuse, (-4.08, 8.12, 2.985), (0, .06, -1), [(0, 0), (.075, 0), (.075, .025), (.05, .03), (.05, .15), (0, .15)], m['yellow'], 16)
        engine.lathe(fuse, (-5.13, 9.195, 2.352), (-.77, -.14, -.21), [(0, 0), (.075, 0), (.085, .03), (.12, .06), (.12, .36), (.105, .37), (.105, .40), (.12, .41), (.12, .72), (.08, .76), (.05, .83), (0, .83)], k['plastic'], 24)
        engine.hose(fuse, [(-5.90, 9.055, 2.142), (-6.10, 8.95, 2.19), (-6.35, 8.87, 2.38), (-6.62, 8.70, 2.60), (-6.80, 8.42, 2.78), (-6.87, 8.22, 2.88)], .022, k['black'], 10, 50)

    # Hood latch assembly on upper radiator core support (Chilton 11-7 Figs. 9.6 & 9.7):
    # 2-bolt mounting plate, primary jaw/pawl + return spring, curved vertical secondary safety catch hook,
    # and left/right adjustable rubber hood bumpers on the outer corners of the core support.
    latch = sc.part('hood_latch')
    latch.bevel_box(-.40, 8.50, 6.32, 1.80, 8.66, 6.98, .04, rust)
    latch.bevel_box(.42, 8.66, 6.48, .60, 9.04, 6.86, .03, rust)
    latch.bevel_box(.94, 8.66, 6.48, 1.12, 9.04, 6.86, .03, rust)
    # Primary locking jaw & return spring + vertical secondary safety catch lever (Fig. 9.6)
    latch.tube([(.18, 8.72, 6.60), (.55, 8.86, 6.68), (.85, 8.80, 6.68), (.95, 8.70, 6.62)], .06, m['steel'], segs=8)
    latch.tube([(.72, 8.68, 6.72), (.72, 9.18, 6.86), (.58, 9.26, 6.96)], .055, m['steel'], segs=8)
    latch.cyl((.10, 8.68, 6.56), (.42, 8.68, 6.56), .08, .08, m['chrome'], segs=10)
    for x in (-.18, 1.52):
        latch.cyl((x, 8.64, 6.65), (x, 8.76, 6.65), .11, .11, m['chrome'], segs=6)
    # Left & right adjustable screw-in rubber hood bumpers on radiator core support corners (Fig. 9.7)
    for sx in (1, -1):
        latch.cyl((sx * 5.85, 8.62, 6.15), (sx * 5.85, 8.92, 6.15), .18, .16, m['tire'], segs=14)
    # Hood release cable, firewall grommet, retaining clips & 2-bolt interior T-handle lever (Chilton 11-7 Sec. 10)
    pull = sc.part('hood_release_cable')
    pull.tube([(1.4, 8.66, 6.6), (3.6, 8.62, 6.0), (6.3, 8.55, 5.0), (6.78, 9.15, 3.4), (6.78, 9.58, -1.2), (6.74, 9.1, -2.3), (6.62, 8.15, -2.85), (6.62, 8.1, -3.5), (6.32, 7.28, -4.05), (6.10, 7.15, -5.2), (6.05, 7.00, -6.3), (6.40, 6.98, -6.90), (6.68, 7.05, -7.10)], .05, m['trim'], segs=8)
    pull.cyl((6.62, 8.12, -2.98), (6.62, 8.12, -3.20), .16, .13, m['tire'], segs=12)           # rubber firewall grommet (Sec. 10.6), beside the bulkhead connector
    for cx, cy, cz in ((3.6, 8.62, 6.0), (6.78, 9.35, 1.5), (6.78, 9.56, -1.2)):
        pull.cyl((cx, cy, cz - .08), (cx, cy, cz + .08), .10, .10, m['steel'], segs=8)          # retaining clips (Sec. 10.4)
    # Interior 2-bolt under-dash HOOD release bracket & pull T-handle sitting visibly under lower-left dash edge (Sec. 10.5)
    pull.bevel_box(6.48, 6.84, -7.37, 6.94, 7.26, -6.93, .04, m['steel'])
    pull.bevel_box(6.14, 6.90, -7.77, 6.84, 7.16, -7.35, .04, m['trim'])
    for bz in (-7.03, -7.27):
        pull.cyl((6.45, 7.18, bz), (6.96, 7.18, bz), .06, .06, m['chrome'], segs=6)

    # Parking brake cables & outside-left-rail 1995+ equalizer (Chilton 9-18..9-20 Figs. 11.4b, 11.4c, 12.6, 12.10, 12.12)
    front = sc.part('parking_brake_front_cable')
    # From the lug on the pedal cam down through the bracket flange, through a floor grommet, then along the rail. The sheath ends in a
    # bracket on the frame and the bare cable goes on to the connector. The place of the grommet and of the frame bracket are estimates.
    front.cyl((6.66, 6.66, -5.55), (6.66, 6.54, -5.55), .06, .06, m['chrome'], segs=10)          # end plug in the cam (Fig. 12.4)
    front.tube([(6.66, 6.56, -5.55), (6.68, 5.80, -5.55)], .03, m['steel'], segs=8)
    front.cyl((6.68, 5.95, -5.55), (6.68, 5.60, -5.55), .085, .10, m['chrome'], segs=12)          # fingered ferrule in the flange (Fig. 12.5)
    front.tube([(6.68, 5.65, -5.55), (6.62, 5.35, -5.85), (6.30, 5.05, -6.45), (6.04, 4.81, -6.81), (5.75, 4.4, -7.4), (5.45, 3.9, -9.2), (5.33, 3.5, -11.0), (5.30, 3.2, -12.6)], .07, m['tire'], segs=10)
    front.cyl((6.10, 4.87, -6.73), (5.98, 4.75, -6.89), .16, .13, m['tire'], segs=14)             # floor grommet, flat side up
    front.bevel_box(5.02, 3.00, -12.66, 5.46, 3.38, -12.60, .02, m['frame'])                      # bracket on the frame rail
    front.tube([(5.30, 3.2, -12.6), (5.30, 3.1, -13.4), (5.30, 3.1, -15.0)], .03, m['steel'], segs=8)
    # 1995+ equalizer mounted just OUTSIDE the left frame rail under driver's side (Fig. 11.4b)
    eq = sc.part('parking_brake_equalizer')
    eq.bevel_box(5.12, 2.95, -15.38, 5.48, 3.25, -14.98, .05, m['steel'])                       # front-to-left connector (Fig. 12.6)
    eq.cyl((5.30, 3.1, -15.72), (5.30, 3.1, -17.38), .19, .14, m['alum'], segs=16)              # tapered equalizer sleeve (Fig. 11.4b)
    eq.tube([(5.30, 3.1, -15.38), (5.30, 3.1, -15.72)], .05, m['steel'], segs=8)
    eq.cyl((5.30, 3.1, -17.38), (5.30, 3.1, -17.85), .12, .12, m['steel'], segs=10)             # tension coil spring (Fig. 11.4c)
    eq.cyl((5.30, 3.1, -17.85), (5.30, 3.1, -18.08), .14, .14, m['chrome'], segs=6)             # hex adjuster nut + locknut (Fig. 11.4c)
    left = sc.part('parking_brake_left_cable')
    left.tube([(5.35, 3.16, -17.38), (5.60, 2.85, -20.0), (5.68, 2.95, -24.5), (5.68, 3.15, -27.5), (5.60, 3.6, -29.5), (5.50, 3.72, -30.3), (5.45, 3.8, -30.75)], .07, m['tire'], segs=10)
    right = sc.part('parking_brake_right_cable')
    right.tube([(5.25, 3.02, -18.08), (5.22, 2.9, -20.5), (5.12, 2.75, -24.6), (4.9, 2.7, -26.6), (4.3, 3.2, -27.8), (3.4, 4.7, -28.7), (1.2, 5.1, -30.2), (0, 4.95, -31.0), (-2.6, 4.5, -31.0), (-4.9, 4.0, -30.7), (-5.5, 3.7, -30.75)], .07, m['tire'], segs=10)
    right.bevel_box(-.15, 4.78, -31.12, .15, 5.06, -30.88, .03, m['steel'])                     # differential top cable clip (Chilton 12.13)
    if variant == 'reg':
        for p in (front, eq, left, right):
            shift(p, SHORT, -9.0, -15.0)

    neg = new('battery_neg_cable')
    neg.cyl((-6.02, 8.35, 3.26), (-6.02, 8.35, 3.12), .17, .17, m['steel'], segs=10)
    neg.tube([(-6.02, 8.35, 3.18), (-5.15, 8.88, 3.18), (-3.95, 8.35, 3.12), (-3.45, 6.7, 2.9), (-3.0, 5.95, 2.3), (-2.7, 5.85, 1.8)], .11, m['tire'], segs=10)
    pos = new('battery_pos_cable')
    pos.cyl((-4.93, 8.35, 3.30), (-4.93, 8.35, 3.16), .17, .17, m['red'], segs=10)
    pos.tube([(-4.93, 8.35, 3.22), (-4.05, 8.15, 3.12), (-3.1, 6.2, .6), (-2.45, 4.9, -2.0)], .12, m['red'], segs=10)
    hold = new('battery_hold_down')
    hold.bevel_box(-4.42, 7.18, 3.9, -4.06, 7.5, 4.6, .05, m['steel'])                # place of the wedge is an estimate
    hold.cyl((-4.24, 7.5, 4.25), (-4.24, 7.8, 4.25), .09, .09, m['chrome'], segs=6)

    jb = new('junction_block')
    jb.bevel_box(5.95, 8.88, -2.27, 6.50, 9.45, -1.58, .08, m['trim'])
    jb.cyl((6.22, 9.45, -1.95), (6.22, 9.62, -1.95), .12, .12, m['red'], segs=8)
    wm = new('wiper_motor')
    wm.bevel_box(1.0, 9.35, -3.5, 2.3, 10.05, -2.75, .10, m['trim'])
    wm.cyl((1.0, 9.7, -3.1), (.3, 9.7, -3.1), .32, .32, m['iron'], segs=16)
    dist = new('distributor')
    dist.cyl((.2, 7.6, -2.65), (.2, 8.95, -2.65), .46, .50, m['trim'], segs=24)
    for i in range(6):
        a = math.pi * i / 3
        dist.cyl((.2 + .3 * math.cos(a), 8.95, -2.65 + .3 * math.sin(a)), (.2 + .3 * math.cos(a), 9.15, -2.65 + .3 * math.sin(a)), .08, .08, m['trim'], segs=8)

    # ---- Batch 1: Real 1995 4.3L LB4 (VIN Z) engine sensors, ignition coil, EGR, O2 & PCV ----
    # 1. Ignition coil (GM 19418995) — square laminated-core TBI coil on rear passenger-side intake bracket + coil wire to distributor
    coil = sc.part('ignition_coil')
    coil.bevel_box(-1.72, 8.16, -2.85, -1.08, 8.82, -2.18, .05, m['iron'])
    coil.bevel_box(-1.60, 8.32, -2.72, -1.20, 8.96, -2.30, .05, m['trim'])
    coil.cyl((-1.40, 8.96, -2.51), (-1.40, 9.18, -2.51), .11, .09, m['trim'], segs=10)
    coil.tube([(-1.40, 9.16, -2.51), (-.75, 9.38, -2.60), (.20, 9.15, -2.65)], .055, m['trim'], segs=8)
    # 2. MAP sensor (GM 12569240) + bracket (10068571) + vacuum hose (10118721) on passenger-side intake
    maps = sc.part('map_sensor')
    maps.bevel_box(-1.74, 8.16, -1.68, -1.56, 8.58, -1.16, .02, m['steel'])
    maps.bevel_box(-1.62, 8.22, -1.64, -1.14, 8.62, -1.20, .04, m['trim'])
    maps.tube([(-1.38, 8.22, -1.42), (-1.15, 8.20, -1.05), (-.85, 8.32, -.82)], .035, m['tire'], segs=6)
    # 3. EGR valve (GM 12578040, gasket 12555896) + vacuum solenoid (10137639) on front intake manifold
    egr = sc.part('egr_valve')
    egr.bevel_box(-1.02, 8.14, .56, -.48, 8.28, 1.08, .03, m['iron'])
    egr.cyl((-.75, 8.28, .82), (-.75, 8.70, .82), .30, .28, m['steel'], segs=16)
    egr.bevel_box(-1.54, 8.16, .48, -1.18, 8.62, .86, .04, m['trim'])
    egr.tube([(-1.18, 8.48, .68), (-.95, 8.66, .80), (-.75, 8.70, .82)], .028, m['tire'], segs=6)
    # 4. ECT sensor (GM 15326386 PCM 2-wire on top-front intake) & temp gauge sender (GM 25037332 in left head)
    ect = sc.part('ect_sensor')
    ect.cyl((.68, 8.08, 1.15), (.68, 8.32, 1.15), .09, .09, m['copper'], segs=6)
    ect.cyl((.68, 8.32, 1.15), (.68, 8.54, 1.15), .08, .07, m['trim'], segs=8)
    ect.cyl((2.68, 7.02, .45), (2.94, 7.02, .45), .08, .07, m['copper'], segs=6)
    # 5. Heated O2 sensor (GM 19178959, 3-wire) in left exhaust collector downpipe pre-converter
    o2 = sc.part('o2_sensor')
    o2.cyl((2.40, 5.45, -3.05), (2.78, 5.62, -3.05), .10, .09, m['steel'], segs=6)
    o2.cyl((2.78, 5.62, -3.05), (3.02, 5.72, -3.05), .08, .07, m['trim'], segs=8)
    # 6. Oil pressure / fuel pump switch beside distributor at rear of 4.3L block (Locator p.4)
    ops = sc.part('oil_pressure_switch')
    ops.cyl((.88, 7.95, -2.78), (.88, 8.20, -2.78), .09, .09, m['copper'], segs=6)
    ops.cyl((.88, 8.20, -2.78), (.88, 8.76, -2.78), .14, .12, m['trim'], segs=12)
    # 7. PCV valve (GM 8995284) in driver-side valve cover + rubber vacuum hose to front TBI base
    pcv = sc.part('pcv_valve')
    pcv.cyl((1.95, 8.28, -.35), (1.95, 8.58, -.35), .11, .08, m['trim'], segs=10)
    pcv.tube([(1.95, 8.56, -.35), (1.45, 8.66, -.10), (.78, 8.42, .05)], .048, m['tire'], segs=8)
    # 8. Knock sensor on lower right (passenger-side) engine block above oil pan rail
    ks = sc.part('knock_sensor')
    ks.cyl((-3.18, 5.35, -1.15), (-3.48, 5.35, -1.15), .11, .10, m['steel'], segs=6)
    ks.cyl((-3.48, 5.35, -1.15), (-3.62, 5.35, -1.15), .09, .08, m['trim'], segs=8)

    # ---- Batch 2: Fuel, EVAP & Cooling (real 1995 LB4 / M30 2WD hardware) ----
    # 1. EVAP canister, its lines and the purge solenoid: evap() in chassis.py
    # 2. Inline steel fuel filter (GM 25171792 / GF652) clipped inside left frame rail under driver's seat
    ff = sc.part('fuel_filter')
    fz = -15.2 + (SHORT if variant == 'reg' else 0)
    ff.cyl((3.55, 3.35, fz - .55), (3.55, 3.35, fz + .55), .24, .24, m['steel'], segs=16)
    ff.tube([(3.55, 3.35, fz - 2.2), (3.55, 3.35, fz - .55)], .045, m['steel'], segs=6)
    ff.tube([(3.55, 3.35, fz + .55), (3.55, 3.35, fz + 2.2)], .045, m['steel'], segs=6)
    # 3. Mechanical water pump & pulley bolted to front of 4.3L timing cover
    wp = sc.part('water_pump')
    wp.cyl((0.0, 6.55, 3.22), (0.0, 6.55, 3.88), .62, .48, m['iron'], segs=18)
    wp.cyl((0.0, 6.55, 3.88), (0.0, 6.55, 4.12), .68, .68, m['trim'], segs=20)
    # 4. Thermal fan clutch + 5-blade mechanical cooling fan centered inside radiator shroud
    cfan = sc.part('cooling_fan')
    cfan.cyl((0.0, 6.55, 4.12), (0.0, 6.55, 4.58), .52, .46, m['alum'], segs=18)
    for i in range(5):
        a = 2 * math.pi * i / 5
        ca, sa = math.cos(a), math.sin(a)
        px0, py0 = .42 * ca, 6.55 + .42 * sa
        px1, py1 = 1.82 * ca, 6.55 + 1.82 * sa
        tx, ty = -.26 * sa, .26 * ca
        cfan.quad((px0 - tx, py0 - ty, 4.32), (px0 + tx, py0 + ty, 4.46), (px1 + tx, py1 + ty, 4.48), (px1 - tx, py1 - ty, 4.30), m['trim'])
    # 5. Thermostat housing / water neck (GM 10190925) at top-front center of intake manifold
    tstat = sc.part('thermostat_housing')
    tstat.cyl((0.0, 8.12, 1.38), (0.0, 8.48, 1.38), .34, .26, m['alum'], segs=14)
    tstat.cyl((0.0, 8.45, 1.38), (0.0, 8.68, 1.82), .22, .20, m['alum'], segs=12)
    # 6. Heater core + twin copper firewall coolant tubes inside passenger HVAC cowl box
    hcore = sc.part('heater_core')
    hcore.bevel_box(-5.55, 6.95, -4.18, -4.42, 8.05, -3.55, .06, m['alum'])
    for hy in (7.32, 7.72):
        hcore.cyl((-4.85, hy, -3.55), (-4.85, hy, -2.85), .09, .09, m['copper'], segs=10)

    # ---- Batch 3: 4L60-E VSS & Cab Pedals / Switches (real 1995 A/T 2WD hardware) ----
    # 1. Vehicle Speed Sensor (VSS) on left rear of 4L60-E extension housing (Component Locator p.2)
    vss = sc.part('vss_sensor')
    vss.cyl((.62, 4.15, -10.95), (1.02, 4.15, -10.95), .12, .11, m['steel'], segs=10)
    vss.cyl((1.02, 4.15, -10.95), (1.22, 4.15, -10.95), .11, .09, m['trim'], segs=8)
    # 2. Brake pedal arm, wide A/T rubber pad, booster pushrod & stoplamp switch on bracket (Chilton 12-41)
    bped = sc.part('brake_pedal')
    bped.bevel_box(3.85, 7.20, -6.20, 4.45, 7.75, -5.65, .04, m['steel'])
    bped.tube([(4.15, 7.45, -5.95), (4.15, 6.30, -6.75), (4.15, 5.48, -7.18)], .10, m['steel'], segs=8)
    bped.bevel_box(3.55, 5.20, -7.35, 4.75, 5.75, -7.02, .05, m['tire'])
    bped.cyl((4.15, 7.45, -5.95), (4.15, 7.75, -3.55), .06, .06, m['steel'], segs=8)
    bped.bevel_box(3.96, 7.28, -6.48, 4.34, 7.62, -6.18, .03, m['plastic_w'])         # brake/stoplamp switch
    # 3. Accelerator pedal + throttle cable running through firewall to TBI throttle lever
    aped = sc.part('accel_pedal')
    aped.tube([(2.18, 6.85, -5.85), (2.18, 5.85, -6.55), (2.18, 5.30, -6.78)], .07, m['steel'], segs=8)
    aped.bevel_box(1.92, 4.82, -6.96, 2.42, 5.85, -6.68, .04, m['tire'])
    aped.tube([(2.18, 6.85, -5.85), (2.10, 7.65, -3.55), (1.35, 8.45, -1.55), (.85, 8.42, -.55)], .04, m['trim'], segs=6)
    # 4. Left & right A-pillar door-jamb courtesy light plunger switches
    dj = sc.part('door_jamb_switch')
    dj.cyl((7.05, 6.15, -4.95), (7.38, 6.15, -4.95), .09, .08, m['steel'], segs=8)
    dj.cyl((7.38, 6.15, -4.95), (7.52, 6.15, -4.95), .05, .04, m['trim'], segs=8)
    sc.mirror(dj)
    # 5. Lower steering-column Ignition Switch & Headlamp Dimmer Switch (mounted on shifted lower column jacket)
    igsw = sc.part('ignition_switch')
    igsw.bevel_box(3.38, 8.32, -6.45, 4.02, 8.68, -5.55, .04, m['plastic_w'])
    igsw.bevel_box(3.42, 8.02, -6.25, 3.98, 8.32, -5.65, .03, m['trim'])              # headlamp dimmer switch
    # 6. Park/Neutral Safety & Backup Light Switch on top of A/T steering column (Locator p.4)
    pnp = sc.part('pnp_switch')
    pnp.bevel_box(3.36, 8.48, -7.28, 4.04, 8.84, -6.58, .04, m['trim'])
    plugs = new('spark_plugs')
    for sx in (1, -1):
        for i, z in enumerate((.9, -.8, -2.5)):
            plugs.cyl((sx * 2.5, 6.7, z), (sx * 3.05, 6.95, z), .10, .08, m['plastic_w'], segs=8)
            plugs.tube([(sx * 3.05, 6.95, z), (sx * 3.0, 8.0, z - .2), (sx * 2.2, 8.75, min(z, -1.2) - .4 - .1 * i), (.2 + sx * .3, 9.12, -2.65 + (i - 1) * .2)], .055, m['trim'], segs=8)
    for name, z in (('ground_g108', 5.80), ):
        g = new(name)
        g.cyl((6.1, 8.2, 5.42), (6.1, 8.2, 5.62), .14, .14, m['copper'], segs=8)
    import chassis
    chassis.horns(new('horn'), m, chassis.paints(sc))
    both('horn')
    for name, x in (('ground_g117', -2.0),):
        g = new(name)
        g.cyl((x, 7.3, -3.05), (x, 7.3, -3.30), .14, .14, m['copper'], segs=8)
    dip = new('trans_dipstick')
    dip.tube([(-1.4, 4.5, -6.0), (-1.95, 6.4, -4.1), (-1.95, 8.0, -3.72), (-1.9, 8.75, -3.4)], .08, m['frame'], segs=8)
    dip.cyl((-1.9, 8.75, -3.4), (-1.9, 9.0, -3.3), .18, .18, m['red'], segs=12)

    # Align the front cab interior (+1.85 = 18.5 cm forward) to Kinger's scanned firewall (-3.55) & windshield base (-2.96):
    # gives a realistic ~42 cm dash depth, proper kick-panel pedal/handle placement, and real legroom to the seat.
    for name in ('dashboard', 'instrument_cluster', 'steering_column', 'airbag_cpa_connector',
                 'steering_wheel', 'multifunction_switch', 'fuse_block', 'relay_center',
                 'convenience_center', 'aldl_dlc', 'parking_brake_pedal', 'parking_brake_release', 'radio_unit', 'radio_harness'):
        if name in parts:
            shift(parts[name], 1.85)
    sjoint = new('column_shaft_joint')
    # Bolted steel firewall mounting flange + rubber column seal boot at z=-3.55
    sjoint.bevel_box(3.32, 7.02, -3.66, 4.24, 7.92, -3.48, .05, m['steel'])
    sjoint.cyl((3.72, 7.72, -4.15), (3.76, 7.36, -3.32), .36, .24, m['tire'], segs=16)
    # From here one straight shaft to the gear box
    import chassis
    chassis.column_shaft(sjoint, m, chassis.paints(sc))

    # The cab's upper parts, moved in to the real pillars, and a trim cowl lip bridging dash top (-4.15) to windshield base (-3.55)
    belt = new('seatbelt_upper_anchor')
    belt.bevel_box(6.20, 12.6, -16.55, 6.62, 13.7, -15.95, .08, m['steel'])
    belt.cyl((6.05, 13.25, -16.25), (6.45, 13.25, -16.25), .16, .16, m['chrome'], segs=8)
    both('seatbelt_upper_anchor')
    dash = parts['dashboard']
    behind_glass(dash)

    def lip(x, t):                                                              # dash top forward to the foot of the windshield
        _, fy, fz = glass_foot(x / 7.36)
        return x, 10.62 + (min(10.66, fy - .16) - 10.62) * t, -5.9 + (fz - .06 + 5.9) * t
    sheet(dash, span(-6.9, 6.9, .3), 0, 1, 6, lip, m['trim'], out=lambda p: (0, 1, 0))
    if variant == 'reg':                                                        # no dash speakers or jump seats; rear speakers stay behind the seat
        return
    dspk = new('dash_speaker')                                                  # an add-on: 4x6 in the dash corner; exact place is an estimate
    oval(dspk, lambda a, b, h: (6.0 + a, 10.62 + h, -5.75 + b), .76, .51, m, (0, 1, 0))
    both('dash_speaker')
    seat = new('jump_seat')
    # Side-facing extended-cab jump seat (RPO A78) folded UP and tucked flush into the cab side wall under the quarter window
    seat.bevel_box(7.22, 6.20, -20.80, 7.62, 10.05, -18.20, .12, m['seat'])     # flush side-wall backrest pad
    seat.bevel_box(6.74, 6.05, -20.68, 7.24, 9.75, -18.32, .14, m['seat'])      # folded-up seat cushion tucked flat against wall
    seat.bevel_box(6.95, 5.68, -20.50, 7.52, 6.12, -18.50, .05, m['steel'])     # lower side-wall pivot hinge bracket
    seat.box(6.90, 9.75, -19.65, 7.12, 10.12, -19.35, m['trim'])                # top release pull-strap
    both('jump_seat')
    spk = new('rear_speaker')                                                   # 4x10 upright in the rear pillar, between side and back window, above the jump seat
    oval(spk, lambda a, b, h: (UPPER(12.25 + b) - .22 - h, 12.25 + b, -21.0 + a + b * .10), .49, 1.25, m, (-1, 0, 0))
    both('rear_speaker')


def oval(part, at, ra, rb, m, way):
    """Oval speaker grille: `at(a, b, height)` lays it on its panel, `way` is where it faces."""
    out, around = (lambda p: way), span(0, 2 * math.pi, math.pi / 20)
    lay = lambda h: lambda t, r: at(ra * r * math.cos(t), rb * r * math.sin(t), h(r))
    sheet(part, around, .84, 1, 2, lay(lambda r: .12 - .10 * max(0, r - .92) / .08), m['trim'], out=out)
    sheet(part, around, .001, .84, 5, lay(lambda r: .07 + .04 * (1 - r)), m['frame'], out=out)
    for k in range(-4, 5):                                                      # slots of the grille
        b = k * .18
        a = .80 * (1 - (b / .84) ** 2) ** .5 if abs(b) < .84 else 0
        part.tube([at(ra * -a, rb * b, .12), at(ra * a, rb * b, .12)], .02, m['steel'], segs=5)


def wiring(sc, m, variant='ext'):
    """The electrical parts of the wiring file that sit in the bay."""
    parts = {p.name: p for p in sc.parts}

    def new(name):
        parts[name].prims.clear()
        return parts[name]
    import engine
    k = engine.paints(sc)
    engine.brake_unit(new('abs_bpmv'), m, k)
    engine.heater_box(new('hvac_blower'), m, k, variant)
    c = new('conn_c100')
    x, y = PLUG                                                                 # flanged connector through the firewall, held by one middle bolt; back half goes to the fuse block
    c.bevel_box(x - .53, y - .38, FW_Z, x + .53, y + .38, FW_Z + .09, .03, m['trim'])
    c.bevel_box(x - .47, y - .32, FW_Z - .66, x + .47, y + .32, FW_Z, .04, m['alum'])
    for sx in (-1, 1):
        c.bevel_box(x + sx * .06, y - .29, FW_Z + .09, x + sx * .45, y + .29, FW_Z + .44, .04, m['trim'])
    c.cyl((x, y, FW_Z + .09), (x, y, FW_Z + .40), .05, .05, m['steel'], segs=6)
    for name, y0 in (('conn_c105', 9.10), ('conn_c108', 8.62)):                 # upper left rear of the bay (locator); place between booster and connector is an estimate
        new(name).bevel_box(5.10, y0, -2.35, 5.44, y0 + .33, -1.95, .04, m['trim'])
    for name, x in (('ground_g114', 2.0),):
        new(name).cyl((x, 7.3, -3.05), (x, 7.3, -3.30), .14, .14, m['copper'], segs=8)
    new('ground_g109').cyl((-6.1, 8.2, 5.42), (-6.1, 8.2, 5.62), .14, .14, m['copper'], segs=8)

    # Align dash/column modules, connectors & dash-zone harnesses +1.85 forward to match the shifted dashboard/column/pedals
    dash_boxes = (
        'pcm_module', 'diode_module', 'drl_module', 'vss_buffer', 'fuel_pump_relay', 'headlamp_switch',
        'conn_c200', 'conn_c201', 'conn_c206', 'conn_c207', 'conn_c208', 'conn_c210',
        'conn_c211', 'conn_c215', 'conn_c217', 'conn_c220', 'conn_c221', 'conn_c224',
    )
    for name in dash_boxes:
        if name in parts:
            shift(parts[name], 1.85)
    for p in sc.parts:
        if not p.name.startswith('wire_'):
            continue
        for pos, _, _ in p.prims.values():
            for i in range(0, len(pos), 3):
                x, y, z = pos[i], pos[i + 1], pos[i + 2]
                if y < 4.4 or (y < 6.3 and z > toe_z(y) and abs(x) > 2.4):      # under the floor or ahead of the toe board: not a dash wire
                    continue
                if y < 12.2 and -14.5 < z < -4.2:
                    # Full +1.85 shift in dash/column zone (-11.6..-6.0), smoothly blended to 0 at firewall (-4.2) & cab floor (-14.5)
                    if z >= -6.0:
                        w = max(0.0, (-4.2 - z) / 1.8)
                    elif z <= -11.6:
                        w = max(0.0, (z + 14.5) / 2.9)
                    else:
                        w = 1.0
                    if x > 6.4:                                                 # up the windshield post: that one did not move
                        w *= min(1.0, max(0.0, (10.2 - y) / .7))
                    pos[i + 2] = z + 1.85 * w
