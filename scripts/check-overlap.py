#!/usr/bin/env python3
"""Finds parts of the Sonoma models that run through each other. Needs: pip install numpy scipy trimesh

check-geometry.py only compares outer boxes with the body, so it can't see this. Here the real surfaces are compared:

  deep      points on one part's surface that lie inside another part, and how far in
  through   one part sticks out on both sides of the other's surface: a hose through sheet metal

    python scripts/check-overlap.py                        # builds both trucks in a temporary folder, about 1.5 minutes each
    python scripts/check-overlap.py --car ext --part fuel_tank
    python scripts/check-overlap.py --glb FOLDER           # base.glb, body.glb and wiring.glb that are already built

It reports, it doesn't judge: a bolt in its hole or a shaft in its housing is listed too. Lengths in cm.
Parts bent by the crash (damage.glb) are not checked."""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool

import numpy as np
import trimesh
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'car-src', 'gmc-sonoma-1995-ext')
TURN = np.linalg.qr(np.random.default_rng(4).normal(size=(3, 3)))[0]      # rays never run along an edge of the model
PARTS = {}


def load(folder):
    """{part: (layer, triangles)}, all materials of a part together, 1 = 10 cm."""
    out = {}
    for layer in ('base', 'body', 'wiring'):
        scene = trimesh.load(os.path.join(folder, layer + '.glb'), process=False)
        for node in scene.graph.nodes_geometry:
            move, geo = scene.graph[node]
            tri = trimesh.transform_points(scene.geometry[geo].vertices, move)[scene.geometry[geo].faces]
            out.setdefault((layer, re.sub(r'_[0-9a-f]{6}$', '', node)), []).append(tri)
    return {name: (layer, np.concatenate(t)) for (layer, name), t in out.items()}


def spots(tri, lo, hi, count, seed=0):
    """Points spread over the part of a surface that lies in a box."""
    tri = tri[((tri.max(1) >= lo) & (tri.min(1) <= hi)).all(1)]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) if len(tri) else np.zeros(0)
    if area.sum() < 1e-9:
        return np.zeros((0, 3))
    rng = np.random.default_rng(seed)
    t = tri[rng.choice(len(tri), count, p=area / area.sum())]
    u, v = rng.random((2, count, 1))
    flip = u + v > 1
    u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
    p = t[:, 0] + u * (t[:, 1] - t[:, 0]) + v * (t[:, 2] - t[:, 0])
    return p[((p >= lo) & (p <= hi)).all(1)]


def inside(p, tri):
    """Rays in 6 directions count the walls going in and out. 5 have to agree, as some shapes have an open end."""
    p, tri = p @ TURN, tri @ TURN
    low, high = tri.min(1), tri.max(1)
    votes = np.zeros((len(p), 6), int)
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        line = np.lexsort((p[:, b], np.floor(p[:, a] / .5)))              # neighbors together, so that each bunch meets few triangles
        for i in range(0, len(p), 32):
            now = line[i:i + 32]
            q = p[now]
            near = (high[:, a] >= q[:, a].min()) & (low[:, a] <= q[:, a].max()) & (high[:, b] >= q[:, b].min()) & (low[:, b] <= q[:, b].max())
            t = tri[near]
            if not len(t):
                continue
            d = t[None] - q[:, None, None]
            e = [d[..., j, a] * d[..., (j + 1) % 3, b] - d[..., j, b] * d[..., (j + 1) % 3, a] for j in range(3)]
            total = e[0] + e[1] + e[2]
            hit = ((e[0] > 0) & (e[1] > 0) & (e[2] > 0)) | ((e[0] < 0) & (e[1] < 0) & (e[2] < 0))
            height = (e[1] * d[..., 0, ax] + e[2] * d[..., 1, ax] + e[0] * d[..., 2, ax]) / np.where(hit, total, 1)
            way = np.where(hit, np.sign(total), 0)
            votes[now, 2 * ax] = np.where(height > 0, way, 0).sum(1)
            votes[now, 2 * ax + 1] = -np.where(height < 0, way, 0).sum(1)
    return np.maximum((votes > 0).sum(1), (votes < 0).sum(1)) >= 5


def through(ta, tb, lo, hi, reach=.6, out=.2):
    """Places where edges of a cross b's surface, with a on both sides of it."""
    ta, tb = (t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)] for t in (ta, tb))
    if not len(ta) or not len(tb):
        return np.zeros((0, 3))
    start = ta.reshape(-1, 3)
    step = ta[:, (1, 2, 0)].reshape(-1, 3) - start
    line = np.lexsort(np.floor(start / .6).T)                             # neighbors together, so that each bunch meets few triangles
    start, step = start[line], step[line]
    low, high = tb.min(1), tb.max(1)
    e1, e2 = tb[:, 1] - tb[:, 0], tb[:, 2] - tb[:, 0]
    n = np.cross(e1, e2)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    found = []
    for i in range(0, len(start), 100):
        o, d = start[i:i + 100, None], step[i:i + 100, None]
        ends = np.concatenate([o[:, 0], (o + d)[:, 0]])
        near = np.nonzero(((high >= ends.min(0)) & (low <= ends.max(0))).all(1))[0]
        if not len(near):
            continue
        h = np.cross(d, e2[near][None])
        det = (e1[near] * h).sum(-1)
        f = 1 / np.where(abs(det) < 1e-12, np.inf, det)
        s = o - tb[near][None, :, 0]
        u = f * (s * h).sum(-1)
        q = np.cross(s, e1[near][None])
        v, t = f * (d * q).sum(-1), f * (e2[near] * q).sum(-1)
        r, c = np.nonzero((u > 0) & (v > 0) & (u + v < 1) & (t > 0) & (t < 1))
        found += [(start[i + j] + t[j, k] * step[i + j], n[near[k]], start[i + j], start[i + j] + step[i + j]) for j, k in zip(r, c)]
    if not found:
        return np.zeros((0, 3))
    found = found[::max(1, len(found) // 150)]
    pts = np.concatenate([start, start + step / 2, start + step / 4, start + step * 3 / 4])
    tree, keep = cKDTree(pts), []
    for p, normal, one, two in found:
        side = (np.concatenate([pts[tree.query_ball_point(p, reach)], [one, two]]) - p) @ normal
        if side.max() > out and side.min() < -out:
            keep.append(p)
    return np.array(keep).reshape(-1, 3)


def pair(names):
    a, b = names
    ta, tb = PARTS[a][1], PARTS[b][1]
    lo = np.maximum(ta.min((0, 1)), tb.min((0, 1)))
    hi = np.minimum(ta.max((0, 1)), tb.max((0, 1)))
    best = (0, 0, None)
    for one, other in ((ta, tb), (tb, ta)):
        p = spots(one, lo - .01, hi + .01, 400)
        if not len(p):
            continue
        p = p[inside(p, other)]
        if len(p):
            skin = spots(other, lo - 1, hi + 1, 6000)
            deep = cKDTree(skin).query(p)[0] if len(skin) else np.zeros(len(p))
            if deep.max() > best[0]:
                best = (deep.max(), len(p), p[deep.argmax()])
    cross = np.concatenate([through(ta, tb, lo, hi), through(tb, ta, lo, hi)])
    return a, b, best[0], best[1], len(cross), best[2] if best[2] is not None else (cross.mean(0) if len(cross) else None)


def share(parts):
    PARTS.update(parts)


def check(folder, only, least, wires):
    parts = load(folder)
    names = [n for n in sorted(parts) if wires or parts[n][0] != 'wiring']
    box = {n: (parts[n][1].min((0, 1)), parts[n][1].max((0, 1))) for n in names}
    todo = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
            if (not only or only in (a, b)) and (box[a][0] < box[b][1]).all() and (box[b][0] < box[a][1]).all()
            and not (parts[a][0] == parts[b][0] == 'wiring')]              # wires in a bundle may touch
    with Pool(min(6, os.cpu_count() or 1), share, (parts,)) as pool:
        found = [r for r in pool.imap_unordered(pair, todo, 8) if r[2] * 10 >= least or r[4]]
    print(f'{len(names)} parts, {len(todo)} pairs with touching boxes, {len(found)} with overlap')
    print(f'{"deep cm":>8} {"points":>6} {"through":>7}  parts, and where (x left, y up, z forward, 1 = 10 cm)')
    for a, b, deep, count, cross, at in sorted(found, key=lambda r: (-r[2], -r[4])):
        print(f'{deep * 10:8.1f} {count:6d} {cross:7d}  {a} / {b}  ({", ".join(f"{v:.2f}" for v in at)})')


def main():
    arg = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    arg.add_argument('--car', choices=('ext', 'reg'), help='only this truck')
    arg.add_argument('--part', help='only overlaps of this part')
    arg.add_argument('--glb', help='folder with built files')
    arg.add_argument('--least', type=float, default=1, help='smallest depth to list, in cm')
    arg.add_argument('--wires', action='store_true', help='check the wiring against the parts too')
    a = arg.parse_args()
    if a.glb:
        return check(a.glb, a.part, a.least, a.wires)
    for car in [a.car] if a.car else ['ext', 'reg']:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import sonoma_model as s; s.build_truck(*sys.argv[2:])', SRC, car, tmp],
                           check=True, stdout=subprocess.DEVNULL)
            print(f'== gmc-sonoma-1995-{car}')
            check(tmp, a.part, a.least, a.wires)


if __name__ == '__main__':
    main()
