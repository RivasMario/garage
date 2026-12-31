#!/usr/bin/env python3
"""Automated 3D geometry & envelope audit for built GLB models.

Checks every car's base.glb.txt, body.glb.txt, and wiring.glb.txt for:
1. Envelope leaks — any non-body part or wiring harness poking outside the
   vehicle's body/bumper envelope (rear of bed/bumper, front of front bumper,
   outside the outer body width, or below ground).
2. Real-world proportions — sizes of a few known parts in cm.

It only looks at outer boxes, so it can't tell whether two parts run through
each other: scripts/check-overlap.py does that for the Sonomas.

Usage:
    python scripts/check-geometry.py [car-dir ...]
    python scripts/check-geometry.py           # checks all cars under cars/
"""
import base64
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_glb_bounds(txt_path):
    """Return {node_name: (lo_xyz, hi_xyz)} in world units (1 = 10 cm)."""
    if not os.path.exists(txt_path):
        return {}
    raw = base64.b64decode(open(txt_path, 'rb').read())
    jlen = struct.unpack_from('<I', raw, 12)[0]
    gltf = json.loads(raw[20:20 + jlen])
    out = {}
    for node in gltf.get('nodes', []):
        if 'mesh' not in node or 'name' not in node:
            continue
        mesh = gltf['meshes'][node['mesh']]
        lo = [1e9, 1e9, 1e9]
        hi = [-1e9, -1e9, -1e9]
        for prim in mesh['primitives']:
            acc = gltf['accessors'][prim['attributes']['POSITION']]
            if 'min' in acc and 'max' in acc:
                div = 32767.0 if acc.get('normalized') else 1.0
                for i in range(3):
                    lo[i] = min(lo[i], acc['min'][i] / div)
                    hi[i] = max(hi[i], acc['max'][i] / div)
        if lo[0] < 1e8:
            t = node.get('translation', [0.0, 0.0, 0.0])
            s = node.get('scale', [1.0, 1.0, 1.0])
            lo_w = [lo[i] * s[i] + t[i] for i in range(3)]
            hi_w = [hi[i] * s[i] + t[i] for i in range(3)]
            out[node['name']] = (
                [min(lo_w[i], hi_w[i]) for i in range(3)],
                [max(lo_w[i], hi_w[i]) for i in range(3)],
            )
    return out


def check_car(car_dir):
    name = os.path.basename(car_dir.rstrip('/\\'))
    body = load_glb_bounds(os.path.join(car_dir, 'model', 'body.glb.txt'))
    base = load_glb_bounds(os.path.join(car_dir, 'model', 'base.glb.txt'))
    wire = load_glb_bounds(os.path.join(car_dir, 'model', 'wiring.glb.txt'))
    if not body or not base:
        return []

    errors = []
    # Compute outer body envelope (excluding mirrors which stick out wider than the body shell)
    shell = {k: v for k, v in body.items() if not k.startswith('mirror')}
    z_min_body = min(v[0][2] for v in shell.values())
    z_max_body = max(v[1][2] for v in shell.values())
    x_max_body = max(max(abs(v[0][0]), abs(v[1][0])) for v in shell.values())
    y_max_body = max(v[1][1] for v in shell.values())

    # Tighter rear-corner check: rear bumper width & bed back (catches harnesses poking out of bumper/bed corners!)
    bump_r = body.get('bumper_rear')
    bed = body.get('bed_outer')
    x_rear_limit = max(abs(bump_r[0][0]), abs(bump_r[1][0])) if bump_r else x_max_body
    z_rear_wire_limit = (bed[0][2] + 0.10) if bed else (z_min_body + 0.25)

    for layer, nodes in (('base', base), ('wiring', wire)):
        for n, (lo, hi) in nodes.items():
            # 1. Rear overhang check
            z_lim = z_rear_wire_limit if layer == 'wiring' else (z_min_body - 0.05)
            if lo[2] < z_lim:
                errors.append(f'{name} [{layer}] {n}: pokes past rear envelope (z_min={lo[2]:.2f} < {z_lim:.2f})')
            # 2. Front overhang check
            if hi[2] > z_max_body + 0.05:
                errors.append(f'{name} [{layer}] {n}: pokes past front envelope (z_max={hi[2]:.2f} > {z_max_body:.2f})')
            # 3. Side width check (wiring must stay strictly inside the rear bumper / body shell width)
            x_lim = (x_rear_limit - 0.15) if (layer == 'wiring' and lo[2] < -20.0) else (x_max_body + 0.05)
            if abs(lo[0]) > x_lim or abs(hi[0]) > x_lim:
                errors.append(f'{name} [{layer}] {n}: pokes outside body width (x=[{lo[0]:.2f},{hi[0]:.2f}], limit=±{x_lim:.2f})')
            # 4. Roof height check
            if hi[1] > y_max_body + 0.05:
                errors.append(f'{name} [{layer}] {n}: pokes above roof (y_max={hi[1]:.2f} > {y_max_body:.2f})')
            # 5. Ground clearance check
            if lo[1] < -0.15:
                errors.append(f'{name} [{layer}] {n}: sinks below ground (y_min={lo[1]:.2f})')

    # 6. Real-world proportions "Reality Check" (cm: min..max for W, H, L) so parts never balloon or shrink unrealistically
    # Generic ranges across compact trucks & hatchbacks (1 model unit = 10 cm)
    REALITY_CM = {
        'wheel_front':         ((15, 28), (55, 76), (55, 76)),
        'wheel_rear':          ((15, 28), (55, 76), (55, 76)),
        'steering_wheel':      ((30, 44), (28, 44), (6, 18)),
        'seat_front':          ((44, 140), (70, 96), (44, 68)),
        'battery':             ((14, 30), (14, 28), (14, 30)),
        'horn':                ((6, 16), (6, 16), (3, 12)),
        'radio_unit':          ((14, 26), (5, 16), (8, 22)),
        'parking_brake_pedal': ((8, 24), (16, 38), (12, 36)),
    }
    for part_name, lims in REALITY_CM.items():
        if part_name not in base:
            continue
        lo, hi = base[part_name]
        dims = [(hi[i] - lo[i]) * 10.0 for i in range(3)]
        for ax, got, (mn, mx) in zip(('W', 'H', 'L'), dims, lims):
            if got < mn or got > mx:
                errors.append(f'{name} [proportions] {part_name}: {ax}={got:.1f} cm outside realistic range [{mn}..{mx}] cm')

    # Dash depth sanity check on pickups (where console is not merged into dashboard)
    if 'bed_outer' in body and 'dashboard' in base:
        lo, hi = base['dashboard']
        depth_cm = (hi[2] - lo[2]) * 10.0
        if depth_cm > 46.0 or depth_cm < 28.0:
            errors.append(f'{name} [proportions] dashboard: depth={depth_cm:.1f} cm outside realistic truck range [28..46] cm')

    return errors


def main():
    args = sys.argv[1:]
    if args:
        dirs = [os.path.abspath(a) for a in args]
    else:
        cars_root = os.path.join(ROOT, 'cars')
        dirs = [os.path.join(cars_root, d) for d in sorted(os.listdir(cars_root))
                if os.path.isdir(os.path.join(cars_root, d))]
    all_errors = []
    for d in dirs:
        errs = check_car(d)
        if errs:
            for e in errs:
                print('FAIL:', e)
            all_errors.extend(errs)
        else:
            print(f'OK: {os.path.basename(d)} (envelope & bounds clean)')
    sys.exit(1 if all_errors else 0)


if __name__ == '__main__':
    main()
