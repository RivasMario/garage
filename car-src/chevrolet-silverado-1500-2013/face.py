"""Grille, headlights, bumpers and taillights, along the lines that build.py took from the scan.

    python3 car-src/chevrolet-silverado-1500-2013/face.py           # builds model/face.glb.txt, no Blender needed

under.py IN.glb OUT.glb takes the simple shapes these replace out of build.py's base.glb. The outlines and heights are the scan's.
What is inside the lamps, the mesh, the fog lamps and all depths are estimates from the usual look of this truck.
"""
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'gmc-sonoma-1995-ext'))
import chassis as c  # noqa: E402
from engine import TAU, lathe, lay, plus, soft  # noqa: E402
from kinger import curve  # noqa: E402
from sonoma_model import GlbScene  # noqa: E402

KEY = 'chevrolet-silverado-1500-2013'
FRONT = [(0, 9.35), (2, 9.3), (4, 9.1), (5.5, 8.8), (6.8, 8.35), (7.6, 7.8), (8.4, 6.95), (9.1, 6), (9.55, 5.1)]     # the same as in build.py: x, z
BUMPER = [(0, 9.75), (2.5, 9.7), (5, 9.5), (7, 9.15), (8.2, 8.6), (8.9, 7.9), (9.45, 7), (9.8, 6), (10, 5.2), (10.05, 4.35)]
REAR = [(0, -48.4), (4, -48.35), (7, -48.1), (8.6, -47.6), (9.5, -46.9), (9.85, -45.8), (9.95, -44.75)]
CORNER = [(8.35, -46.75), (8.8, -46.72), (9.2, -46.55), (9.48, -46.1), (9.68, -45.4), (9.85, -44.6)]


class Line:
    """A line around the truck seen from above, from its middle to its left end. w: way along it, negative on the right side."""

    def __init__(self, pts, out=1):
        way = [0.0]
        for a, b in zip(pts, pts[1:]):
            way.append(way[-1] + math.dist(a, b))
        self.end, self.out = way[-1], out
        self.x, self.z = (curve(*[(w, p[i]) for w, p in zip(way, pts)]) for i in (0, 1))
        self.pts, self.way = pts, way

    def at(self, w):
        s, a = (1 if w >= 0 else -1), abs(w)
        e = .02
        dx, dz = self.x(a + e) - self.x(a - e), self.z(a + e) - self.z(a - e)
        n = math.hypot(dx, dz) or 1
        if a < e:
            dx, dz, n = 1, 0, 1
        return (s * self.x(a), self.z(a)), (s * -dz / n * self.out, dx / n * self.out)

    def to(self, x):
        """Way along the line to the place x from the middle."""
        lo, hi = 0.0, self.end
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self.x(mid) < x else (lo, mid)
        return lo

    def p(self, w, d, y):
        (x, z), (nx, nz) = self.at(w)
        return x + nx * d, y, z + nz * d


def run(part, line, w0, w1, prof, mat, step=.2, sign=1, caps=True):
    """Pushes a profile of (out, up) points, from the bottom up, along the line. Edges over 40 degrees stay sharp."""
    n = max(2, round(abs(w1 - w0) / step))
    ws = [sign * (w0 + (w1 - w0) * i / n) for i in range(n + 1)]
    segs = []
    for a, b in zip(prof, prof[1:]):
        q = math.dist(a, b) or 1
        segs.append(((b[1] - a[1]) / q, (a[0] - b[0]) / q))

    def bend(i, j):
        if 0 <= j < len(segs) and segs[i][0] * segs[j][0] + segs[i][1] * segs[j][1] > .77:
            v = segs[i][0] + segs[j][0], segs[i][1] + segs[j][1]
            q = math.hypot(*v)
            return v[0] / q, v[1] / q
        return segs[i]
    for i, (a, b) in enumerate(zip(prof, prof[1:])):
        P, N = [], []
        for w in ws:
            _, (nx, nz) = line.at(w)
            P.append([line.p(w, *a), line.p(w, *b)])
            N.append([(nx * v[0], v[1], nz * v[0]) for v in (bend(i, i - 1), bend(i, i + 1))])
        lay(part, P, N, mat)
    if caps:
        mid = sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)
        for w, s in ((ws[0], -1), (ws[-1], 1)):
            _, (nx, nz) = line.at(w)
            v = (nz * s * sign * line.out, 0, -nx * s * sign * line.out)
            lay(part, [[line.p(w, *mid)] * len(prof), [line.p(w, *p) for p in prof]], [[v] * len(prof)] * 2, mat)


def pad(d0, d1, y0, y1, r):
    """Profile of a bar with rounded front edges."""
    arc = lambda cy, a0: [(d1 - r + r * math.cos(a0 + i * math.pi / 8), cy + r * math.sin(a0 + i * math.pi / 8)) for i in range(5)]
    return [(d0, y0)] + arc(y0 + r, -math.pi / 2) + arc(y1 - r, 0) + [(d0, y1)]


def grille(sc, k, f):
    a, side = sc.part('grille'), f.to(6.85)
    run(a, f, -side, side, [(-.55, 7.2), (-.55, 10.35)], k['hole'], .4, caps=False)
    run(a, f, -side, side, [(-.55, 7.2), (-.05, 7.2)], k['dark'], .4, caps=False)
    for y0, y1 in ((7.35, 8.35), (9.1, 10.15)):                                 # mesh behind the bars
        for i in range(1, 6):
            y = y0 + (y1 - y0) * i / 6
            run(a, f, -side, side, pad(-.34, -.24, y - .02, y + .02, .015), k['dark'], .5, caps=False)
        n = 62
        for i in range(n + 1):
            w = -side + 2 * side * i / n
            c.beam(a, [f.p(w, -.3, y0), f.p(w, -.3, y1)], (.04, .08), k['dark'], .01, 3, up=(0, 0, 1), ends=False)
    for y in (7.75, 8.05, 9.4, 9.75):
        run(a, f, -side, side, pad(-.3, -.04, y - .01, y + .09, .04), k['chrome'], .3, caps=False)
    run(a, f, -side, side, pad(-.4, .13, 8.32, 9.12, .16), k['chrome'], .25)
    run(a, f, -side, side, pad(-.4, .12, 7.08, 7.38, .1), k['chrome'], .25)
    run(a, f, -side, side, pad(-.4, .12, 10.1, 10.4, .1), k['chrome'], .25)
    for s in (1, -1):
        run(a, f, side - .3, side, pad(-.4, .11, 7.1, 10.38, .08), k['chrome'], .08, s)
    for grow, d, mat in ((.07, .13, 'chrome'), (0, .19, 'gold')):                 # the maker's sign
        hw, hh, iw, ih, q = 1.02 + grow, .2 + grow, .36 + grow, .36 + grow, .16
        out = [(hw, hh), (iw + .02, hh), (iw - q * .4, ih), (-iw - q * .4, ih), (-iw - q * .1, hh), (-hw - q, hh), (-hw, -hh), (-iw - .02, -hh), (-iw + q * .4, -ih), (iw + q * .4, -ih), (iw + q * .1, -hh), (hw + q, -hh)]
        out = [(x if abs(y) != hh or abs(x) < .6 else x - math.copysign(q, x) * (.0 if abs(x) < 1.1 + grow else 1), y) for x, y in out]
        z = 9.35 + d
        ring = [(x, 8.72 + y, z) for x, y in out]
        lay(a, [[(0, 8.72, z)] * 13, ring + ring[:1]], [[(0, 0, 1)] * 13] * 2, k[mat])
        for p, r in zip(ring, ring[1:] + ring[:1]):
            v = (r[1] - p[1], p[0] - r[0])
            q2 = math.hypot(*v) or 1
            nn = (-v[0] / q2, -v[1] / q2, 0)
            nn = nn if nn[0] * (p[0] + r[0]) / 2 + nn[1] * ((p[1] + r[1]) / 2 - 8.72) > 0 else tuple(-t for t in nn)
            lay(a, [[p, plus(p, (0, 0, -.1))], [r, plus(r, (0, 0, -.1))]], [[nn, nn]] * 2, k[mat])
    b = sc.part('nose')
    full = f.end
    run(b, f, -full, full, [(-1.3, 10.36), (-.1, 10.36), (-.08, 10.5), (-.16, 10.66), (-.3, 10.8), (-.55, 10.92), (-1.3, 11.15)], k['paint'])
    run(b, f, -full, full, [(-1.3, 6.95), (-.12, 6.95), (-.12, 7.1), (-1.3, 7.1)], k['paint'])


def headlight(sc, k, f):
    a = sc.part('headlight')
    w0, w1, wa = f.to(6.92), f.to(9.55), f.to(8.98)
    lo, hi, mid = 7.45, 10.3, 8.87
    run(a, f, w0, w1, [(-.95, lo), (-.95, hi)], k['dark'], .15, caps=False)
    for y in (lo, hi):
        run(a, f, w0, w1, [(-.95, y), (.0, y)] if y == lo else [(0, y), (-.95, y)], k['dark'], .15, caps=False)
    for w in (w0, w1):
        c.beam(a, [f.p(w, -.45, lo), f.p(w, -.45, hi)], (.9, .06), k['dark'], .01, 3, up=(f.at(w)[1][1], 0, -f.at(w)[1][0]))
    run(a, f, w0, wa, pad(-.9, -.08, mid - .07, mid + .07, .05), k['chrome'], .12)
    for y0, y1 in ((lo + .08, mid - .1), (mid + .1, hi - .08)):                 # a box-shaped reflector for each beam
        cy, h = (y0 + y1) / 2, (y1 - y0) / 2
        cw, hw = (w0 + wa) / 2, (wa - w0) / 2 - .06
        N, M = 44, 30
        P = [[f.p(cw + hw * (2 * i / N - 1), -.85 + .75 * max(abs(2 * i / N - 1) ** 3.2, abs(2 * j / M - 1) ** 3.2), cy + h * (2 * j / M - 1)) for j in range(M + 1)] for i in range(N + 1)]
        Q = []
        for i in range(N + 1):
            row = []
            for j in range(M + 1):
                u = plus(P[min(N, i + 1)][j], P[max(0, i - 1)][j], -1)
                v = plus(P[i][min(M, j + 1)], P[i][max(0, j - 1)], -1)
                n = c.unit(c.cross(u, v))
                _, (nx, nz) = f.at(cw)
                row.append(n if n[0] * nx + n[2] * nz > 0 else tuple(-t for t in n))
            Q.append(row)
        lay(a, P, Q, k['reflector'])
        _, (nx, nz) = f.at(cw)
        p = f.p(cw, -.86, cy)
        lathe(a, p, (nx, 0, nz), [(.2, 0), (.2, .06), (.1, .1), (.1, .34), (.07, .42), (0, .44)], k['bulb'], 20)
        lathe(a, p, (nx, 0, nz), [(.0, .5), (.17, .46), (.19, .4), (.19, .36)], k['chrome'], 20)
    run(a, f, wa + .05, w1 - .04, pad(-.6, -.1, lo + .1, hi - .1, .1), k['amber'], .1)
    for i in range(9):
        y = lo + .3 + i * .28
        run(a, f, wa + .07, w1 - .06, pad(-.15, -.07, y, y + .06, .02), k['amber'], .15, caps=False)
    run(a, f, w0, w1, pad(-.05, .1, lo - .02, hi + .02, .09), k['lens'], .1)
    sc.mirror(a)


def bumpers(sc, k):
    a, b = sc.part('front_bumper'), Line(BUMPER)
    e, low, fog0, fog1 = b.end, b.to(7), b.to(7.25), b.to(8.75)
    run(a, b, -e, e, [(-.9, 5.5), (-.1, 5.5), (-.03, 5.62), (0, 5.95), (.0, 6.3), (-.04, 6.6), (-.12, 6.85), (-.25, 7.02), (-.45, 7.12), (-.9, 7.16)], k['chrome'])
    run(a, b, -b.to(8.3), b.to(8.3), [(-1.1, 7.13), (-.42, 7.13), (-.42, 7.2), (-1.1, 7.2)], k['dark'])       # step pad
    for y0, y1 in ((3.6, 4.15), (5.15, 5.55)):
        run(a, b, -low, low, pad(-.9, -.1, y0, y1, .08), k['paint'])
    for s in (1, -1):
        run(a, b, b.to(4.9), low, pad(-.9, -.1, 4.0, 5.3, .06), k['paint'], .2, s)
    run(a, b, -b.to(5), b.to(5), [(-.6, 4.1), (-.6, 5.2)], k['hole'], caps=False)
    for i in range(4):
        run(a, b, -b.to(4.95), b.to(4.95), pad(-.55, -.2, 4.28 + .22 * i, 4.34 + .22 * i, .025), k['dark'], .4)
    for i in range(23):
        w = b.to(4.85) * (2 * i / 22 - 1)
        c.beam(a, [b.p(w, -.4, 4.1), b.p(w, -.4, 5.2)], (.07, .2), k['dark'], .02, 2, up=(0, 0, 1), ends=False)
    run(a, b, -b.to(9.5), b.to(9.5), [(-.9, 2.92), (-.45, 2.9), (-.38, 2.98), (-.33, 3.3), (-.22, 3.62), (-.9, 3.64)], k['dark'])
    soft(a, (-1.75, 5.62, 9.7), (1.75, 6.62, 9.82), .05, k['dark'])               # plate holder, left blank
    for s in (1, -1):
        run(a, b, low - .02, fog0, pad(-.9, -.05, 3.6, 5.55, .1), k['chrome'], .1, s)
        run(a, b, fog1, e, [(-.9, 3.65), (-.3, 3.6), (-.12, 3.75), (-.04, 4.2), (-.03, 5.55), (-.9, 5.55)], k['chrome'], .15, s)
        for y0, y1 in ((3.6, 3.95), (5.2, 5.55)):
            run(a, b, fog0 - .02, fog1 + .02, pad(-.9, -.05, y0, y1, .08), k['chrome'], .12, s)
        run(a, b, fog0, fog1, [(-.5, 3.9), (-.5, 5.25)], k['dark'], .12, s, caps=False)
        w = s * (fog0 + fog1) / 2
        _, (nx, nz) = b.at(w)
        d = c.unit((nx * .5, 0, nz + .4))
        p = b.p(w, -.55, 4.57)
        lathe(a, p, d, [(.56, 0), (.58, .2), (.5, .24), (.46, .2), (.4, .08), (.2, .02), (0, .0)], k['chrome'], 36)
        lathe(a, p, d, [(.12, .0), (.12, .16), (0, .2)], k['bulb'], 16)
        lathe(a, p, d, [(.5, .2), (.4, .3), (.2, .35), (0, .36)], k['lens'], 36)
        c.beam(a, [(s * 5.7, 4.6, 8.9), (s * 5.7, 4.6, 9.75), (s * 5.45, 4.6, 9.95), (s * 5.2, 4.6, 9.75)], (.24, .24), k['dark'], .1, .1)   # tow hook
    t, r = sc.part('rear_bumper'), Line(REAR, -1)
    e, in0 = r.end, r.to(2.3)
    top = [(0, 6.95), (-.06, 7.3), (-.2, 7.55), (-.4, 7.66), (-1.1, 7.7)]
    for s in (1, -1):
        run(t, r, in0, e, [(-1.1, 5.7), (-.3, 5.62), (-.08, 5.75), (0, 6.1)] + top, k['chrome'], .2, s)
        run(t, r, in0 + .3, r.to(8.7), pad(-1.5, -.18, 7.64, 7.8, .05), k['dark'], .3, s)
        for i in range(9):
            w = in0 + .55 + i * .6
            run(t, r, w, w + .36, pad(-1.3, -.4, 7.78, 7.84, .03), k['dark'], .3, s)
        c.beam(t, [(s * 5.2, 5.2, -44.6), (s * 5.2, 5.7, -46.5), (s * 5.2, 6.2, -47.6)], (.25, 1.1), k['frame'], .04)
    run(t, r, -in0, in0, pad(-1.1, -.02, 7.3, 7.7, .1), k['chrome'])
    run(t, r, -in0, in0, pad(-1.1, -.1, 5.62, 5.9, .06), k['chrome'])
    run(t, r, -in0, in0, [(-.5, 5.8), (-.5, 7.35)], k['dark'], caps=False)       # plate recess, left blank
    run(t, r, -in0, in0, pad(-1.5, -.2, 7.66, 7.82, .05), k['dark'])
    for x in (-1.9, 1.9):
        lathe(t, (x, 7.05, -47.92), (0, -.5, -1), [(.14, 0), (.14, .12), (0, .14)], k['lens'], 16)
    c.beam(t, [(0, 4.85, -45), (0, 4.85, -48.35)], (.75, .75), k['frame'], .06)
    c.disc(t, (0, 4.85, -48.35), (0, 0, -1), .26, k['hole'], .012)
    c.beam(t, [(-4.3, 5.1, -45.3), (4.3, 5.1, -45.3)], (.8, .7), k['frame'], .06)


def taillight(sc, k):
    a, r = sc.part('taillight'), Line(CORNER, -1)
    e = r.end
    bulge = curve((8.8, .06), (9.6, .14), (11, .18), (12.4, .12), (13.05, .03))
    run(a, r, 0, e, pad(-.35, .05, 8.8, 13.05, .04), k['dark'], .1)
    for y0, y1, mat in ((8.88, 10.42, 'red'), (10.5, 11.15, 'clear'), (11.23, 12.97, 'red')):
        ys = [y0 + (y1 - y0) * i / 8 for i in range(9)]
        run(a, r, .05, e - .06, [(0, y0)] + [(bulge(y) - (.05 if i in (0, 8) else 0), y) for i, y in enumerate(ys)] + [(0, y1)], k[mat], .1)
        n = round((y1 - y0) / .2)
        for i in range(1, n):                                                   # fluting of the lens
            y = y0 + (y1 - y0) * i / n
            run(a, r, .14, e - .15, [(bulge(y) - .02, y - .035), (bulge(y) + .018, y), (bulge(y) - .02, y + .035)], k[mat], .15, caps=False)
    sc.mirror(a)


def main():
    sc = GlbScene()
    mat = sc.mat
    k = dict(chrome=mat('chrome', (.78, .78, .80, 1), 1, .16), paint=mat('paint', (.17, .008, .018, 1), .35, .28), dark=mat('trim', (.022, .022, .024, 1), 0, .6), hole=mat('hole', (.006, .006, .007, 1), 0, .95),
             gold=mat('gold', (.72, .50, .12, 1), .7, .35), reflector=mat('reflector', (.85, .85, .87, 1), 1, .12), bulb=mat('bulb', (.9, .88, .8, 1), .1, .2), amber=mat('amber_lens', (.85, .30, .02, 1), 0, .22),
             lens=mat('lens', (.85, .90, .95, .16), .0, .05, 'BLEND'), red=mat('red_lens', (.42, .006, .012, 1), .05, .18), clear=mat('reversing_lens', (.72, .72, .74, 1), .35, .2), frame=mat('frame_steel', (.050, .043, .038, 1), .25, .78))
    f = Line(FRONT)
    grille(sc, k, f)
    headlight(sc, k, f)
    bumpers(sc, k)
    taillight(sc, k)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'face.glb')
        sc.export_glb(path)
        subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path], check=True)
        subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, 'face', path], check=True)


if __name__ == '__main__':
    main()
