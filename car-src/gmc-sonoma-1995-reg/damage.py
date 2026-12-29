"""Queenie's front left corner as it is today: the straight frame, fender and bumper, bent as her owner's photos show.

    python3 car-src/gmc-sonoma-1995-reg/damage.py                   # builds model/damage.glb.txt

The place of each bend was read off photos, which stay off GitHub. How deep each one is was judged by eye: NOT for measuring or
straightening the truck. A frame shop has to do that. Not shown: the inside of the jammed door, and any bend of the arms, spindle or steering.
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'gmc-sonoma-1995-ext'))
import sonoma_model as sm  # noqa: E402

KEY = 'gmc-sonoma-1995-reg'
KINK = -2.75                                                                    # where the left rail folded, between the spring tower and the cab mount
bell = lambda d, w: np.exp(-(d / w) ** 2)
ramp = lambda v: (lambda u: u * u * (3 - 2 * u))(np.clip(v, 0, 1))


def noise(P, size, seed):
    rng = np.random.default_rng(seed)
    return sum(np.sin(P / size @ (rng.normal(size=3) * 2.2) + rng.uniform(0, 6.3)) for _ in range(12)) / 4.9


def rail(P):
    """V-shaped fold: the rail is pushed in at the kink and wrinkled on its outer side in front of it."""
    Q, (x, y, z) = P.copy(), P.T
    on = ramp((x - 2.9) / .3) * ramp((5.05 - x) / .3)                           # the left rail only
    d = z - KINK
    near = np.where(d > 0, np.clip(1 - d / 2.2, 0, 1), np.clip(1 + d / 3.4, 0, 1))
    out = ramp((x - 3.75) / .35)
    fold = sum(a * bell(z - z0 - lean * (y - 4.6), w) for z0, lean, a, w in
               ((-1.95, .10, .05, .08), (-2.15, .12, .07, .08), (-2.33, .13, .10, .06), (-2.52, .13, .13, .06), (-2.70, .12, .15, .06), (-2.96, .02, -.24, .11), (-3.27, -.1, .07, .09)))
    Q[:, 0] += on * (fold * (.3 + .7 * out) - .42 * (np.sqrt(near ** 2 + .004) - .06))
    Q[:, 1] += on * (.16 * near ** 2 - .09 * bell(z + 2.45, .3) * ramp((y - 4.6) / .4))
    return Q


def fender(P):
    """Leans back at the top, so the gap to the door closes unevenly; crumpled at the corner behind the lamp."""
    Q, (x, y, z) = P.copy(), P.T
    on = ramp((x - 5.5) / .4)
    corner = bell(z - 4.7, 1.1) * bell(y - 7.6, 1.35) * on
    Q[:, 0] -= corner * (.48 + .18 * noise(P, .75, 5)) + on * .20 * bell(z - 4.9 + .45 * (y - 7.5), .18) * bell(y - 7.6, 1.15)
    Q[:, 2] -= corner * .42 + on * (.04 + .10 * ramp((6.4 - y) / .5)) * ramp((-2.5 - z) / 1.5)   # shut against the door below the body line
    Q[:, 1] += on * .16 * ramp((z - 2.2) / 2.5) * ramp((y - 8) / 1.0)           # stands up along the hood
    top = bell(z + 4.7, .75) * bell(y - 9.7 + .6 * (z + 4.7), .55) * on         # the rear top corner is creased
    Q[:, 0] -= top * .24
    Q[:, 0] += on * ramp((-4.3 - z) / .45) * ramp((5.7 - y) / .4) * .08 * np.sin(y * 7.5)
    Q[:, 0] -= on * .14 * bell(y - 6.7 - .25 * np.sin(z * 1.3), .22) * bell(z - 3.4, 1.1) * ramp((y - 6.2) / .3)
    return Q


def door(P):
    """The front lip is folded where the fender hit it, and the upper beltline is creased/twisted from the bent top frame."""
    Q, (x, y, z) = P.copy(), P.T
    lip = ramp((z + 5.35) / .45) * ramp((x - 7.4) / .2)
    low = ramp((6.5 - y) / .5)
    Q[:, 0] += lip * (.04 + low * (.10 + .07 * np.sin(y * 6.1 + 1)))
    Q[:, 2] -= lip * low * (.09 + .06 * np.sin(y * 4.7))
    # Upper door top edge / beltline dent & slight outward twist near top of door skin
    top_edge = ramp((y - 9.35) / .85) * ramp((x - 7.1) / .3)
    Q[:, 0] += top_edge * (.08 + .07 * bell(z + 13.8, 1.8) - .09 * bell(z + 15.2, .9))
    Q[:, 1] -= top_edge * .05 * bell(z + 14.6, 1.4)
    return Q


def door_glass_left_hurt(P):
    """Top of the driver door window frame & rain guard bent/pried outward away from the cab roof and A-pillar."""
    Q, (x, y, z) = P.copy(), P.T
    h = ramp((y - 10.45) / 4.1)
    rear = ramp((-8.5 - z) / 5.5)
    # Upper frame pulls noticeably outward (+x) and sags/twists slightly at the top rear corner
    Q[:, 0] += h * h * (.24 + .30 * rear + .06 * np.sin((z + 11.0) * .9))
    Q[:, 1] -= h * h * .09 * rear
    Q[:, 2] -= h * .07 * (1 - .4 * rear)
    return Q


def bumper(P):
    """The left end is pushed in and down, and the top strip has torn off its clips and sticks out."""
    Q, (x, y, z) = P.copy(), P.T
    end = ramp((x - 5.8) / 2.2)
    top = ramp((y - 5.85) / .15)
    Q[:, 0] += end ** 2 * (.48 * top * ramp((5.6 - z) / 1.2) - .38 * (1 - top)) - .16 * bell(x - 7.5, .55) * bell(y - 4.9, .55)
    Q[:, 2] -= end * .38 + .22 * bell(x - 7.3, .55) * bell(y - 5.0, .6)
    Q[:, 1] -= end * .42 * (1 - top) - end ** 2 * .14 * top
    return Q


def wheel_left_hurt(P):
    """Left front wheel shoved rearward and tilted inward at the top (~6 deg negative camber) from the crash."""
    Q = P.copy()
    cy, cz = 3.40, 0.0
    ang = math.radians(6.0)
    c, s = math.cos(ang), math.sin(ang)
    dy = Q[:, 1] - cy
    dx = Q[:, 0] - 7.0
    Q[:, 0] = 7.0 + dx * c - dy * s
    Q[:, 1] = cy + dx * s + dy * c
    Q[:, 2] -= 0.35
    return Q


def mirror_left_broken(P):
    """Driver-side manual mirror snapped off at the stalk, leaving only the broken door-corner base mount."""
    Q = P.copy()
    # Collapse everything outboard of x=8.25 back onto the broken stalk stub
    out = Q[:, 0] > 8.25
    Q[out, 0] = 8.22
    Q[out, 1] = np.clip(Q[out, 1], 10.50, 11.05)
    Q[out, 2] = np.clip(Q[out, 2], -7.65, -6.70)
    return Q


def finer(P, N, I, inside, size):
    """Splits the long edges of the triangles that `inside` picks, so that they can bend. Shared edges are split the same way on both sides."""
    P, N, I = list(map(tuple, P)), list(map(tuple, N)), [tuple(t) for t in I]
    for _ in range(9):
        cut, new = {}, []
        A = np.array(P)
        pick = inside(A)

        def mid(a, b):
            if not (pick[a] or pick[b]) or math.dist(P[a], P[b]) <= size:
                return None
            k = (min(a, b), max(a, b))
            if k not in cut:
                cut[k] = len(P)
                P.append(tuple((p + q) / 2 for p, q in zip(P[a], P[b])))
                n = [p + q for p, q in zip(N[a], N[b])]
                q = math.hypot(*n) or 1
                N.append(tuple(v / q for v in n))
            return cut[k]
        for a, b, c in I:
            m = mid(a, b), mid(b, c), mid(c, a)
            v, k = (a, b, c), sum(q is not None for q in m)
            if k == 0:
                new.append(v)
            elif k == 3:
                new += [(a, m[0], m[2]), (m[0], b, m[1]), (m[2], m[1], c), m]
            else:
                while m[0] is None or (k == 2 and m[1] is None):
                    v, m = v[1:] + v[:1], m[1:] + m[:1]
                if k == 1:
                    new += [(v[0], m[0], v[2]), (m[0], v[1], v[2])]
                else:
                    new += [(m[0], v[1], m[1]), (v[0], m[0], m[1]), (v[0], m[1], v[2])]
        I = new
        if not cut:
            break
    return np.array(P), np.array(N), np.array(I)


def bent(P, N, warp):
    """Moves the points, and turns their normals with the surface."""
    t = np.cross(N, np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    u, e = np.cross(N, t), .004
    n = np.cross(warp(P + e * t) - warp(P - e * t), warp(P + e * u) - warp(P - e * u))
    return warp(P), n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def hurt(sc, src, warp, inside, size, marks=None):
    part = sc.part(src.name.removesuffix('_r') + '_hurt' + ('_r' if src.name.endswith('_r') else ''))
    for mat, (pos, nor, idx) in src.prims.items():
        P, N, I = np.reshape(pos, (-1, 3)).astype(float), np.reshape(nor, (-1, 3)).astype(float), np.reshape(idx, (-1, 3))
        if warp:
            P, N, I = finer(P, N, I, inside, size)
            at = P[I].mean(1)
            P, N = bent(P, N, warp)
            which = marks(at, N[I].mean(1), mat) if marks else np.full(len(I), mat)
        else:
            which = np.full(len(I), mat)
        for w in np.unique(which):
            used, back = np.unique(I[which == w], return_inverse=True)
            p, n, i = part._buf(int(w))
            base = len(p) // 3
            p.extend(P[used].ravel().tolist())
            n.extend(N[used].ravel().tolist())
            i.extend((back.ravel() + base).tolist())


def main():
    made = []
    keep, sm.GlbScene.export_glb = sm.GlbScene.export_glb, lambda self, path: made.append(self)
    sm.build_base('reg', None)
    sm.build_body('reg', None)
    sm.GlbScene.export_glb = keep
    base, body = made
    skip = {'fender_front', 'fender_front_r', 'door', 'door_r', 'door_glass', 'door_glass_r', 'bumper_front'}
    ctx = sm.GlbScene()
    ctx.materials = list(body.materials)
    ctx.parts = [p for p in body.parts if p.name not in skip]
    tmp_dir = tempfile.TemporaryDirectory()
    ctx_path = os.path.join(tmp_dir.name, 'context.glb')
    ctx.export_glb(ctx_path)
    take = lambda sc, *names: [p for p in sc.parts if p.name in names]
    sc = sm.GlbScene()
    sc.fine = True
    sc.materials = base.materials + body.materials
    shift = len(base.materials)
    for p in body.parts:
        p.prims = {k + shift: v for k, v in p.prims.items()}
    bare = sc.mat('bare_metal', (.50, .49, .47, 1), .85, .42)
    rust = sc.mat('rust', (.17, .075, .04, 1), .1, .88)
    scrape = sc.mat('scrape', (.030, .030, .032, 1), 0, .7)

    scuff = sc.mat('scuff', (.33, .29, .22, 1), 0, .8)

    def cracked(at, n, mat):
        out, k = np.full(len(at), mat), noise(at, .16, 2)
        left = (at[:, 0] > 3.2) & (at[:, 0] < 5.0)
        out[left & (np.abs(at[:, 2] + 2.6) < 1.0 + .5 * noise(at, .5, 1))] = rust
        out[left & (np.abs(n[:, 1]) > .55) & (np.abs(at[:, 2] + 2.6) < .36 + .14 * k)] = bare   # the coating cracked where the steel folded
        return out

    def scraped(at, n, mat):
        out, (x, y, z) = np.full(len(at), mat), at.T
        k = noise(at * [1, 1, .5], .30, 7) + .5 * noise(at, .1, 8)
        out[(x > 6.9) & (np.hypot((x - 7.7) / .55, (y - 5.0) / .75) + .45 * k < .62)] = scrape
        out[(x > 7.0) & (y > 5.8) & (y < 6.5) & (k > .75)] = scrape
        return out

    def scuffed(at, n, mat):
        out, (x, y, z) = np.full(len(at), mat), at.T
        k = noise(at * [1, 1, .35], .16, 9)
        out[(x > 6.4) & (z > 3.3) & (y > 6.5) & (y < 9.3) & (k > 1.2)] = scrape
        return out
    def scratched(at, n, mat):
        out, (x, y, z) = np.full(len(at), mat), at.T
        k = noise(at * [1, 1, .25], .10, 11)
        for y0, z0, slope, half in ((7.75, -8.2, .10, 1.5), (7.45, -10.6, .06, .7), (7.2, -12.0, .12, .45)):
            out[(x > 7.6) & (np.abs(z - z0) < half) & (np.abs(y - y0 - slope * (z - z0)) < .045) & (k > -.25)] = scuff
        out[(x > 7.6) & (z > -4.98) & (y < 6.3) & (k > .3)] = scrape            # paint gone from the folded lip
        return out
    hurt(sc, take(base, 'frame_rails')[0], rail, lambda A: (A[:, 0] > 2.6) & (A[:, 0] < 5.2) & (A[:, 2] > -6.3) & (A[:, 2] < -.4), .09, cracked)
    hurt(sc, take(body, 'fender_front')[0], fender, lambda A: (A[:, 2] > 2.2) | (A[:, 2] < -2.8), .13, scuffed)
    hurt(sc, take(body, 'fender_front_r')[0], None, None, None)
    hurt(sc, take(body, 'door')[0], door, lambda A: (A[:, 0] > 7.4) & ((A[:, 2] > -5.6) | (A[:, 1] > 9.2) | (np.abs(A[:, 1] - 7.5) < .55) & (A[:, 2] > -12.7)), .10, scratched)
    hurt(sc, take(body, 'door_r')[0], None, None, None)
    hurt(sc, take(body, 'door_glass')[0], door_glass_left_hurt, lambda A: A[:, 1] > 10.6, .35)
    hurt(sc, take(body, 'door_glass_r')[0], None, None, None)
    hurt(sc, take(body, 'bumper_front')[0], bumper, lambda A: A[:, 0] > 6.0, .12, scraped)
    none = lambda A: np.zeros(len(A), bool)
    hurt(sc, take(body, 'mirror')[0], mirror_left_broken, none, 1.0)
    hurt(sc, take(body, 'mirror_r')[0], None, None, None)
    hurt(sc, take(base, 'wheel_front')[0], wheel_left_hurt, none, 1.0)
    hurt(sc, take(base, 'wheel_front_r')[0], None, None, None)
    used = sorted({k for p in sc.parts for k in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(k): v for k, v in p.prims.items()}
    with tmp_dir as tmp:
        path = os.path.join(tmp, 'damage.glb')
        sc.export_glb(path)
        subprocess.run([sys.executable, os.path.join(ROOT, 'car-src', 'tools', 'finish.py'), path, path, '--with', ctx_path], check=True)
        import shutil
        npx = shutil.which('npx')
        if npx:
            opt = path + '.opt.glb'
            res = subprocess.run([
                npx, '-y', '@gltf-transform/cli', 'optimize', path, opt,
                '--compress', 'meshopt', '--texture-compress', 'webp',
                '--join', 'false', '--flatten', 'false', '--palette', 'false',
            ])
            if res.returncode == 0 and os.path.exists(opt):
                os.replace(opt, path)
        subprocess.run(['node', os.path.join(ROOT, 'scripts', 'put-model.mjs'), KEY, 'damage', path], check=True)


if __name__ == '__main__':
    main()
