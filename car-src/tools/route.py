"""Physics-aware 3D routing for automotive hardlines (steel brake/fuel/cooler tubing) and wiring harnesses.

Unlike electrical wires (tight bend radius, soft bundles), 3/16"–3/8" steel hydraulic hardlines must:
  1. Never penetrate solid chassis obstacles (frame rails, crossmembers, exhaust, steering shaft).
  2. Obey a minimum tubing-bender bend radius (R_min >= 3.0-3.5 cm) with constant-radius circular arcs
     — no sharp kinks that restrict fluid flow and no spline overshoot.
  3. Hug structural surfaces with retaining P-clips spaced along straight runs.

Units: 1.0 = 10 cm (same as model.py / kinger.py / engine.py).
"""
import math


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _scale(v, s):
    return (v[0] * s, v[1] * s, v[2] * s)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _len(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _norm(v):
    ln = _len(v)
    return (v[0] / ln, v[1] / ln, v[2] / ln) if ln > 1e-8 else (0.0, 0.0, 0.0)


def _inside_box(p, box, pad):
    lo, hi = box
    return (lo[0] - pad < p[0] < hi[0] + pad and
            lo[1] - pad < p[1] < hi[1] + pad and
            lo[2] - pad < p[2] < hi[2] + pad)


def _push_out(p, box, pad):
    """Project point `p` cleanly onto the nearest clear face of AABB `box` + `pad`."""
    lo, hi = box
    x, y, z = p
    cands = [
        (abs(x - (lo[0] - pad)), (lo[0] - pad, y, z)),
        (abs(x - (hi[0] + pad)), (hi[0] + pad, y, z)),
        (abs(y - (lo[1] - pad)), (x, lo[1] - pad, z)),
        (abs(y - (hi[1] + pad)), (x, hi[1] + pad, z)),
        (abs(z - (lo[2] - pad)), (x, y, lo[2] - pad)),
        (abs(z - (hi[2] + pad)), (x, y, hi[2] + pad)),
    ]
    return min(cands, key=lambda c: c[0])[1]


def clear_obstacles(pts, obstacles, clearance=0.12):
    """Subdivide and push any segment intersecting a solid obstacle AABB around its nearest clear face."""
    if not obstacles:
        return list(pts)
    cur = list(pts)
    for _ in range(3):
        out = [cur[0]]
        changed = False
        for i in range(len(cur) - 1):
            a, b = cur[i], cur[i + 1]
            hit = None
            for k in range(1, 12):
                t = k / 12.0
                q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
                for box in obstacles:
                    if _inside_box(q, box, clearance):
                        hit = (q, box)
                        break
                if hit:
                    break
            if hit:
                q, box = hit
                detour = _push_out(q, box, clearance + 0.04)
                if _len(_sub(detour, a)) > 0.08 and _len(_sub(detour, b)) > 0.08:
                    out.append(detour)
                    changed = True
            out.append(b)
        # Also nudge any interior waypoint still inside an obstacle
        for j in range(1, len(out) - 1):
            for box in obstacles:
                if _inside_box(out[j], box, clearance):
                    out[j] = _push_out(out[j], box, clearance + 0.04)
                    changed = True
        cur = out
        if not changed:
            break
    return cur


def fillet_circular(pts, r_bend=0.35, arc_steps=6):
    """Replace every corner with a true constant-radius circular tubing-bender arc (zero overshoot, zero kink)."""
    if len(pts) < 3 or r_bend <= 0:
        return list(pts)
    out = [pts[0]]
    n = len(pts)
    for i in range(1, n - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        v1, v2 = _sub(p0, p1), _sub(p2, p1)
        l1, l2 = _len(v1), _len(v2)
        if l1 < 1e-4 or l2 < 1e-4:
            out.append(p1)
            continue
        u1, u2 = _scale(v1, 1.0 / l1), _scale(v2, 1.0 / l2)
        cos_a = max(-0.999, min(0.999, _dot(u1, u2)))
        ang = math.acos(cos_a)
        if ang > math.pi - 0.08 or ang < 0.08:
            out.append(p1)
            continue
        half = ang * 0.5
        tan_d = r_bend / math.tan(half)
        d = min(tan_d, l1 * 0.42, l2 * 0.42)
        r_eff = d * math.tan(half)
        a = _add(p1, _scale(u1, d))
        c = _add(p1, _scale(u2, d))
        bis = _norm(_add(u1, u2))
        if _len(bis) < 1e-6:
            out.append(p1)
            continue
        center = _add(p1, _scale(bis, r_eff / math.sin(half)))
        e1 = _sub(a, center)
        e2 = _sub(c, center)
        sweep = math.pi - ang
        # Orthogonal basis in the bend plane
        n1 = _norm(e1)
        proj = _dot(e2, n1)
        n2 = _norm(_sub(e2, _scale(n1, proj)))
        for k in range(arc_steps + 1):
            th = sweep * k / arc_steps
            pt = _add(center, _add(_scale(n1, r_eff * math.cos(th)), _scale(n2, r_eff * math.sin(th))))
            out.append(pt)
    out.append(pts[-1])
    return out


def route_hardline(pts, obstacles=(), r_bend=0.35, clearance=0.14, clip_step=1.6):
    """Route a rigid hydraulic hardline (steel brake/fuel/cooler tube) around obstacles with circular bends & P-clips.

    Returns `(path_points, clip_positions)`.
    """
    cleared = clear_obstacles(pts, obstacles, clearance=clearance)
    path = fillet_circular(cleared, r_bend=r_bend, arc_steps=6)
    clips = []
    if clip_step > 0:
        acc = 0.0
        for i in range(len(cleared) - 1):
            a, b = cleared[i], cleared[i + 1]
            seg = _len(_sub(b, a))
            if seg >= clip_step * 0.75:
                count = max(1, int(seg / clip_step))
                for k in range(1, count + 1):
                    t = k / (count + 1)
                    clips.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t))
            acc += seg
    return path, clips


def route_wire(pts, obstacles=(), r_bend=0.20, clearance=0.07):
    """Route a flexible electrical wire or harness loom around obstacles with tighter bends."""
    cleared = clear_obstacles(pts, obstacles, clearance=clearance)
    return fillet_circular(cleared, r_bend=r_bend, arc_steps=4)
