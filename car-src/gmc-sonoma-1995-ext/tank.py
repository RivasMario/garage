"""Coolant recovery tank: one blow-molded shell, as on both trucks. Units and axes as in kinger.py (1 = 10 cm).

Outline, slope of the top, notch, neck, cap and clips: measured on the four bay scans (both trucks have the same tank, to 1 cm).
Underside: the tail over the wheelhouse and the leg beside the battery are seen in photos of the same part (Dorman 603-111) and in a
replacement video, looked at only. Their depth is an estimate that clears the wheelhouse of the model.
"""
import functools
import math

from engine import TAU, bolt, hose, lathe, soft, unit

OUTLINE = [(-6.92, -.30), (-5.45, -.36), (-4.98, -.16), (-4.62, .0), (-4.56, .40), (-4.60, .84), (-5.06, .90), (-5.06, 1.30), (-4.42, 1.36),
           (-4.20, 1.55), (-4.24, 2.30), (-4.52, 2.62), (-5.00, 2.80), (-5.70, 2.72), (-6.10, 2.52), (-6.78, 2.56)]   # from above: x, z
CAP = (-5.36, 2.74)
for _ in range(2):                                                                             # round its corners
    OUTLINE = [tuple(a + (b - a) * t for a, b in zip(p, q)) for p, q in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]) for t in (.2, .8)]
top = lambda x, z: 8.56 + .10 * z + .125 * (x + 6.4)


def smin(a, b, k):
    h = max(0.0, k - abs(a - b)) / k
    return min(a, b) - h * h * k / 4


smax = lambda a, b, k: -smin(-a, -b, k)


@functools.lru_cache(None)
def outline(x, z):
    """Distance to the outline seen from above, negative inside."""
    d, s, n = 1e9, 1, len(OUTLINE)
    for i in range(n):
        (ax, az), (bx, bz) = OUTLINE[i], OUTLINE[i - 1]
        ex, ez, wx, wz = bx - ax, bz - az, x - ax, z - az
        t = min(1.0, max(0.0, (wx * ex + wz * ez) / (ex * ex + ez * ez)))
        d = min(d, (wx - ex * t) ** 2 + (wz - ez * t) ** 2)
        c = (z >= az, z < bz, ex * wz > ez * wx)
        if all(c) or not any(c):
            s = -s
    return s * math.sqrt(d)


def box(p, c, h, r):
    q = [abs(a - b) - s + r for a, b, s in zip(p, c, h)]
    return math.sqrt(sum(max(0.0, a) ** 2 for a in q)) + min(0.0, max(q)) - r


def shell(x, y, z):
    """Distance to the tank wall, close enough near the wall."""
    step = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, (t - a) / (b - a))))
    under = 7.82 + .04 * z - .12 * step(-5.95, -5.55, x)                                       # thin tail on the wheelhouse, deeper inboard
    side = outline(x, z) + .10 * max(0.0, top(x, z) - y)                                       # walls lean in a little, so that it leaves its mold
    a = smax(smax(side, y - top(x, z), .22), under - y, .24)
    t = min(1.0, max(0.0, (8.5 - y) / 2.1))                                                    # leg: gets thinner downward
    leg = box((x, y, z), (-4.98 + .05 * t, 7.45, 2.08 - .18 * t), (.60 - .26 * t, 1.07, .60 - .24 * t), .2) * .9
    a = smin(a, leg, .22)
    a = smax(a, -box((x, y, z), (-4.78, 8.75, 1.10), (.30, .62, .17), .06), .08)               # notch down to the mounting nut
    neck = box((x, y, z), (CAP[0], 8.72, CAP[1]), (.40, .38, .33), .15)
    a = smin(a, neck, .12)
    return a


def molded(part, f, lo, hi, s, mat):
    """Smooth surface where f is 0: one point per cell of size s that the surface passes, normals from the slope of f."""
    n = [int(math.ceil((b - a) / s)) + 1 for a, b in zip(lo, hi)]
    at = lambda i, j, k: (lo[0] + i * s, lo[1] + j * s, lo[2] + k * s)
    V = [[[f(*at(i, j, k)) for k in range(n[2])] for j in range(n[1])] for i in range(n[0])]
    pos, nor, idx = part._buf(mat)
    ids, e = {}, .012
    corners = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    edges = [(p, q) for p in corners for q in corners if p < q and sum(abs(a - b) for a, b in zip(p, q)) == 1]
    for i in range(n[0] - 1):
        for j in range(n[1] - 1):
            for k in range(n[2] - 1):
                v = {c: V[i + c[0]][j + c[1]][k + c[2]] for c in corners}
                if min(v.values()) >= 0 or max(v.values()) < 0:
                    continue
                hit = []
                for p, q in edges:
                    if (v[p] < 0) != (v[q] < 0):
                        t = v[p] / (v[p] - v[q])
                        hit.append([p[m] + (q[m] - p[m]) * t for m in range(3)])
                c = at(i, j, k)
                P = [c[m] + s * sum(h[m] for h in hit) / len(hit) for m in range(3)]
                for _ in range(3):                                                             # pull the point onto the wall
                    g = [(f(*[P[m] + e * (m == a) for m in range(3)]) - f(*[P[m] - e * (m == a) for m in range(3)])) / (2 * e) for a in range(3)]
                    w, d = sum(a * a for a in g) or 1.0, f(*P)
                    P = [a - b * max(-.03, min(.03, d / w)) for a, b in zip(P, g)]
                ids[i, j, k] = len(pos) // 3
                pos.extend(P)
                nor.extend(unit(g))
    for i in range(1, n[0] - 1):
        for j in range(1, n[1] - 1):
            for k in range(1, n[2] - 1):
                for a in range(3):
                    o = [i, j, k]
                    o[a] += 1
                    u, w = V[i][j][k] < 0, V[o[0]][o[1]][o[2]] < 0
                    if u == w:
                        continue
                    b, c = (a + 1) % 3, (a + 2) % 3
                    ring = []
                    for db, dc in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
                        q = [i, j, k]
                        q[b] += db
                        q[c] += dc
                        ring.append(ids[tuple(q)])
                    if not u:
                        ring.reverse()
                    idx.extend((ring[0], ring[1], ring[2], ring[0], ring[2], ring[3]))


def coolant_tank(tank, m, k, variant='ext'):
    molded(tank, shell, (-7.05, 6.22, -.50), (-4.05, 9.22, 3.26), .075, k['tank'])
    c = (CAP[0], 0, CAP[1])
    lathe(tank, c, 'y', [(.31, 9.02), (.29, 9.16), (.26, 9.18)], k['tank'], 28)                # threaded neck
    lathe(tank, c, 'y', [(.27, 9.13), (.33, 9.14), (.34, 9.18), (.34, 9.38), (.31, 9.43), (.27, 9.43), (.25, 9.405), (0, 9.405)],
          k['plastic'], 48, lambda a: 1 + .018 * math.cos(24 * a))                             # black cap with a ribbed edge
    soft(tank, (c[0] - .17, 9.40, c[2] - .035), (c[0] + .17, 9.435, c[2] + .035), .015, k['plastic'])
    if variant != 'reg':                                                                       # green print is still readable on Kinger's cap only
        for i in range(14):
            a = TAU * i / 14
            if abs(math.sin(a)) > .5:
                x, z = c[0] + .285 * math.cos(a), c[2] + .285 * math.sin(a)
                soft(tank, (x - .022, 9.425, z - .022), (x + .022, 9.434, z + .022), .004, k['green'])
    for x, z in ((-4.80, .17), (-4.46, 1.68), (-6.02, 2.42)):                                  # square holes with metal clips, for the computer of a Blazer
        y = top(x, z)
        soft(tank, (x - .075, y - .03, z - .075), (x + .075, y + .012, z + .075), .01, k['hole'])
        lathe(tank, (x, 0, z), 'y', [(.05, y + .01), (.05, y + .016), (.025, y + .016), (.025, y + .011)], k['cast'], 16)
    soft(tank, (-6.70, 8.18, 2.45), (-6.36, 8.27, 2.90), .04, k['tank'], None, 3)              # ear with the front bolt
    bolt(tank, (-6.53, 8.27, 2.74), 'y', .075, m)
    lathe(tank, (-4.80, 0, 1.10), 'y', [(.17, 8.13), (.17, 8.15), (.06, 8.15), (.06, 8.28), (0, 8.28)], k['cast'], 24)
    bolt(tank, (-4.80, 8.15, 1.10), 'y', .10, m)                                  # nut in the notch
    lathe(tank, (-5.00, 8.80, 2.86), unit((1, .18, .1)), [(.075, 0), (.075, .28), (.09, .30), (.075, .36), (0, .36)], k['tank'], 18)
    # Route and height: bay scans. Only the stretch under the accumulator (Kinger) and the low turn beside the tank (Queenie) are hidden there
    way = ([(-4.86, 8.83, 2.88), (-4.60, 8.98, 2.84), (-4.48, 9.24, 2.40), (-4.33, 9.23, 1.95), (-4.05, 8.98, 1.45), (-3.82, 8.48, 1.32), (-3.74, 8.20, 1.55),
            (-3.86, 8.40, 1.82), (-3.62, 8.58, 2.0), (-3.40, 8.72, 2.17), (-3.10, 8.96, 2.70), (-3.20, 9.09, 3.37), (-3.50, 9.12, 4.03), (-3.60, 9.14, 4.52)]
           if variant == 'reg' else
           [(-4.86, 8.83, 2.88), (-4.70, 8.98, 2.82), (-4.69, 9.18, 2.30), (-4.69, 9.14, 1.80), (-4.70, 8.94, 1.35), (-4.60, 8.36, 1.08), (-4.36, 7.74, 1.20),
            (-4.00, 7.76, 1.80), (-3.95, 8.62, 2.55), (-3.94, 9.20, 3.20), (-3.82, 9.27, 3.70), (-3.72, 9.20, 4.10), (-3.69, 9.14, 4.52)])
    hose(tank, way, .088, k['rubber'], 16, 64)


def derm(part, m, orange):
    """Airbag module 16176557: flat aluminum box screwed to the back of the right kick panel trim (Haynes ch. 12, sec. 28).
    Shape and how it sits in the trim: photos of 1995 to 1997 parts on sale, looked at only: foam seal and label toward the body, long side
    level, plug down. Size from its plug (two rows of 12 pins, .1 inch apart), to about 1 cm."""
    x0, x1, y0, y1, z0, z1 = -7.24, -6.92, 5.70, 6.74, -4.86, -3.57                            # x0 faces the body, x1 the cabin
    u, v = (lambda t: z0 + (z1 - z0) * t), (lambda t: y0 + (y1 - y0) * t)                      # along the truck, and up
    alum, black = m['alum'], m['trim']
    part.bevel_box(x0, y0, z0, x1, y1, z1, .025, alum)
    for t in (.25, .75):                                                                       # hooks of the black frame, around the front end
        part.bevel_box(x0 - .03, v(t) - .08, z1 - .06, x1 + .01, v(t) + .08, z1 + .02, .012, black)
    for y, z in ((y0 - .12, u(.42)), (y1 + .12, u(.30)), (y1 + .12, u(.62))):                  # ears, screwed into the trim
        part.bevel_box(x1 - .05, y - .13, z - .07, x1 + .01, y + .13, z + .07, .02, black)
        part.cyl((x1 - .05, y, z), (x1 - .11, y, z), .055, .055, m['copper'], segs=6)
    ring = [(.95, .05), (.95, .95), (.05, .95), (.05, .55), (.16, .47), (.34, .43), (.50, .12), (.58, .05)]
    pts = []
    for i, p in enumerate(ring):                                                               # foam seal with round corners
        a, b = ring[i - 1], ring[(i + 1) % len(ring)]
        for q in (a, b):
            d = math.hypot((q[0] - p[0]) * (z1 - z0), (q[1] - p[1]) * (y1 - y0))
            t = min(.45, .08 / d)
            pts.append((x0 - .03, v(p[1] + (q[1] - p[1]) * t), u(p[0] + (q[0] - p[0]) * t)))
    for p, q in zip(pts, pts[1:] + pts[:1]):                                                   # not tube(): that one moves points the way wires run
        part.cyl(p, q, .048, .048, black, segs=10)
    part.bevel_box(x0 - .006, v(.16), u(.56), x0, v(.88), u(.87), .002, m['plastic_w'])        # label with two bar codes
    for lo, hi in ((.60, .66), (.74, .82)):
        for i in range(22):
            y = .20 + .029 * i
            part.bevel_box(x0 - .009, v(y), u(lo), x0 - .006, v(y + (.010 if i % 3 else .018)), u(hi), .001, black)
    zc = u(.25)                                                                                # yellow 24-way plug with its orange lock
    part.bevel_box(x0 + .05, y0 - .03, zc - .19, x1 - .05, y0 + .01, zc + .19, .015, m['yellow'])
    part.bevel_box(x0 + .08, y0 - .16, zc - .16, x1 - .08, y0 - .02, zc + .16, .03, m['yellow'])
    part.bevel_box(x0 + .01, y0 - .22, zc - .07, x0 + .09, y0 + .03, zc + .07, .02, orange)


def kick_panel(part, m):
    """Plastic trim ahead of the passenger door: its rear edge follows the door opening and turns back along the sill.
    Shape: photos of the part, looked at only. Place and size: fitted to the cab of this model."""
    mat = m['interior']
    edge = [(7.38, -3.60), (5.72, -3.60), (5.45, -3.85), (5.20, -4.25), (5.02, -4.62), (5.02, -4.98), (7.38, -4.98)]    # y, z
    for x, flip in ((-6.84, 1), (-6.875, -1)):
        for i in range(1, len(edge) - 1):
            a, b, c = [(x, *edge[k]) for k in (0, i, i + 1)]
            part.tri(*((a, b, c) if flip > 0 else (a, c, b)), mat, (flip, 0, 0))
    for p, q in zip(edge, edge[1:] + edge[:1]):
        part.quad((-6.84, *p), (-6.84, *q), (-6.875, *q), (-6.875, *p), mat)
    hose(part, [(-6.87, 7.38, -5.0), (-6.87, 6.6, -5.0), (-6.87, 5.6, -5.01), (-6.88, 5.22, -5.12), (-6.90, 5.08, -5.42), (-6.90, 5.06, -5.72)], .07, mat, 14, 40)
