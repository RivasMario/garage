"""Educational 2D Euler-Bernoulli beam-element load-path & stress simulation for the
1995 GMC Sonoma / Chevy S-10 2WD Regular Cab Short Box (GMT325, 108.3" wheelbase).

Models a front-left oblique (~10:30 o'clock) low-nose impact on the ladder frame
(left/right rails, rigid front coil-spring crossmember, transmission & cab-mount
crossmembers) using the direct stiffness method in pure NumPy, and plots:
  1. Top-down pre-loss vs. deformed ladder frame with bending+axial stress heatmap
  2. Bending moment M(z) & yield ratio along left vs. right frame rails
  3. Engineering summary & physical verification checklist

DISCLAIMER: Simplified linear-elastic beam model for educational load-path study only.
NOT a nonlinear FEA crash simulation and NOT a structural repair authorization.

Run from repo root:
    python car-src/gmc-sonoma-1995-reg/frame_sim.py
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap


def build_frame_model():
    """Define GMT325 2WD Reg Cab (108.3" = 2.75 m WB) ladder frame nodes (meters).
    Coordinates: +x = driver side (left), +z = forward from front axle centerline (z=0).
    """
    # Longitudinal stations (meters from front axle centerline z=0):
    # +0.72: front bumper horn
    # +0.35: steering box / front horn transition
    #  0.00: front axle / rigid coil-spring crossmember
    # -0.275: arch behind coil tower (Queenie's observed V-buckle KINK = -2.75 dm)
    # -0.68: #1 front cab mount & cross-brace
    # -1.10: transmission crossmember
    # -1.75: #2 rear cab mount crossmember
    # -2.25: front leaf-spring hanger
    # -2.75: rear axle centerline
    # -3.35: rear leaf-spring shackle & rear crossmember
    zs = [0.72, 0.35, 0.00, -0.275, -0.68, -1.10, -1.75, -2.25, -2.75, -3.35]

    # Half-widths of left (+x) and right (-x) rails (m): narrower at front clip (~0.405 m), wider under cab/bed (~0.435 m)
    def half_w(z):
        if z >= -0.20:
            return 0.405
        if z <= -0.68:
            return 0.435
        t = (-0.20 - z) / 0.48
        return 0.405 + 0.030 * t

    nodes = []
    left_ids = []
    right_ids = []
    for z in zs:
        w = half_w(z)
        left_ids.append(len(nodes))
        nodes.append((w, z))
        right_ids.append(len(nodes))
        nodes.append((-w, z))

    nodes = np.array(nodes, dtype=float)

    # Mild steel properties (E = 200 GPa, yield ~250 MPa)
    E = 200e9
    # Boxed front rail (~75 mm wide x 115 mm tall, 3.2 mm wall) -> A, I_yy (lateral bending), c (half-width)
    # Stiffer through the coil-spring tower (z in [-0.15, +0.15]), slightly less stiff at the kick-up arch (-0.275)
    elements = []  # (i, j, A, I, c, kind)
    for side_ids, side_name in ((left_ids, 'L'), (right_ids, 'R')):
        for k in range(len(zs) - 1):
            i, j = side_ids[k], side_ids[k + 1]
            z_mid = 0.5 * (zs[k] + zs[k + 1])
            if -0.15 <= z_mid <= 0.20:
                # Reinforced coil-spring tower / steering box zone
                A, I, c = 1.45e-3, 1.85e-6, 0.042
            elif -0.55 <= z_mid < -0.15:
                # Kick-up arch behind spring tower (natural hinge transition)
                A, I, c = 1.05e-3, 0.92e-6, 0.038
            else:
                # Standard perimeter rail
                A, I, c = 1.15e-3, 1.15e-6, 0.038
            elements.append((i, j, A, I, c, side_name))

    # Crossmembers tying left & right rails together
    cross_specs = [
        (0, 0.45e-3, 0.20e-6, 0.025, 'XM_rad'),    # Radiator core-support tie bar (light)
        (2, 2.20e-3, 3.60e-6, 0.055, 'XM_front'),  # Heavy stamped 2WD front engine/coil crossmember
        (4, 0.95e-3, 0.75e-6, 0.035, 'XM_cab1'),   # #1 cab mount / firewall floor tie
        (5, 0.85e-3, 0.65e-6, 0.032, 'XM_trans'),  # Transmission crossmember
        (6, 0.80e-3, 0.55e-6, 0.030, 'XM_cab2'),   # #2 rear cab mount crossmember
        (7, 0.85e-3, 0.60e-6, 0.030, 'XM_leaf'),   # Front leaf-spring hanger crossmember
        (9, 0.90e-3, 0.70e-6, 0.032, 'XM_rear'),   # Rear frame crossmember
    ]
    for idx_z, A, I, c, kind in cross_specs:
        elements.append((left_ids[idx_z], right_ids[idx_z], A, I, c, kind))

    return nodes, elements, left_ids, right_ids, zs, E


def solve_frame(nodes, elements, left_ids, right_ids, E):
    """Assemble and solve 2D Euler-Bernoulli frame stiffness matrix K u = F.
    DOFs per node: [ux, uz, theta] (3 DOFs/node).
    """
    n_nodes = len(nodes)
    ndof = 3 * n_nodes
    K = np.zeros((ndof, ndof), dtype=float)
    F = np.zeros(ndof, dtype=float)

    def elem_local_k(A, I, L):
        EA_L = E * A / L
        EI = E * I
        k = np.array([
            [EA_L, 0, 0, -EA_L, 0, 0],
            [0, 12 * EI / L**3, 6 * EI / L**2, 0, -12 * EI / L**3, 6 * EI / L**2],
            [0, 6 * EI / L**2, 4 * EI / L, 0, -6 * EI / L**2, 2 * EI / L],
            [-EA_L, 0, 0, EA_L, 0, 0],
            [0, -12 * EI / L**3, -6 * EI / L**2, 0, 12 * EI / L**3, -6 * EI / L**2],
            [0, 6 * EI / L**2, 2 * EI / L, 0, -6 * EI / L**2, 4 * EI / L],
        ], dtype=float)
        return k

    def elem_T(dx, dz, L):
        c, s = dx / L, dz / L
        T = np.zeros((6, 6), dtype=float)
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        T[:3, :3] = R
        T[3:, 3:] = R
        return T

    for i, j, A, I, c_sec, kind in elements:
        dx, dz = nodes[j] - nodes[i]
        L = math.hypot(dx, dz)
        k_loc = elem_local_k(A, I, L)
        T = elem_T(dx, dz, L)
        k_glob = T.T @ k_loc @ T
        dofs = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        for a in range(6):
            for b in range(6):
                K[dofs[a], dofs[b]] += k_glob[a, b]

    # Inertial restraint of cab/bed/rear-axle mass behind #1 cab mount (elastic springs + pinned rear axle)
    # Represents mass inertia resisting sudden front-left impact (~20 mph oblique hit)
    for idx_z, k_lat, k_lon in ((4, 3.5e6, 4.5e6), (6, 8.0e6, 1.2e7), (7, 1.5e7, 2.0e7), (8, 5.0e7, 6.0e7), (9, 2.0e7, 2.5e7)):
        for nid in (left_ids[idx_z], right_ids[idx_z]):
            K[3*nid, 3*nid] += k_lat
            K[3*nid+1, 3*nid+1] += k_lon

    # Oblique front-left impact (~10:30 o'clock): rearward (-z) + inward (-x) force
    # Split between front-left bumper horn (node left_ids[0]) and front-left wheel/LCA node (left_ids[2])
    # Peak impact force ~95 kN total (typical ~20 mph oblique collision with heavy low-nose vehicle)
    F_horn = 42e3
    F_wheel = 53e3
    ang = math.radians(28.0)  # 28 deg inward from straight-back
    F[3*left_ids[0]] += -F_horn * math.sin(ang)     # inward (-x)
    F[3*left_ids[0]+1] += -F_horn * math.cos(ang)   # rearward (-z)
    F[3*left_ids[2]] += -F_wheel * math.sin(ang + 0.18)
    F[3*left_ids[2]+1] += -F_wheel * math.cos(ang + 0.18)

    u = np.linalg.solve(K, F)

    # Compute element internal forces & peak combined stress (sigma = |N|/A + |M|*c/I)
    sigma_y = 250e6  # Mild steel yield ~250 MPa
    results = []
    for i, j, A, I, c_sec, kind in elements:
        dx, dz = nodes[j] - nodes[i]
        L = math.hypot(dx, dz)
        k_loc = elem_local_k(A, I, L)
        T = elem_T(dx, dz, L)
        dofs = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        f_loc = k_loc @ (T @ u[dofs])
        N_ax = abs(f_loc[0])
        M1, M2 = abs(f_loc[2]), abs(f_loc[5])
        M_max = max(M1, M2)
        sig_ax = N_ax / A
        sig_bend = M_max * c_sec / I
        sig_tot = sig_ax + sig_bend
        results.append({
            'i': i, 'j': j, 'kind': kind,
            'z_mid': 0.5 * (nodes[i, 1] + nodes[j, 1]),
            'N_kN': N_ax / 1e3,
            'M1_kNm': M1 / 1e3, 'M2_kNm': M2 / 1e3, 'M_kNm': M_max / 1e3,
            'sig_MPa': sig_tot / 1e6,
            'yield_ratio': sig_tot / sigma_y,
        })
    return u, results


def plot_simulation(nodes, elements, left_ids, right_ids, zs, u, results, out_paths):
    fig = plt.figure(figsize=(14, 8.2), facecolor='#111418')
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[1.0, 0.92], wspace=0.22, hspace=0.30)

    # Panel 1 (left, full height): Top-down ladder frame deformation & stress heatmap
    ax1 = fig.add_subplot(gs[:, 0], facecolor='#161b22')
    cmap = LinearSegmentedColormap.from_list('stress', ['#3b82f6', '#22c55e', '#facc15', '#f97316', '#ef4444', '#ff1744'])

    # Undamaged pre-loss ghost
    for i, j, *_ in elements:
        ax1.plot([nodes[i, 0]*100, nodes[j, 0]*100], [nodes[i, 1]*100, nodes[j, 1]*100],
                 color='#4b5563', lw=2.2, ls='--', alpha=0.55, zorder=1)

    # Deformed frame (magnified 8x for clear visibility)
    mag = 8.0
    def_pts = nodes.copy()
    for n in range(len(nodes)):
        def_pts[n, 0] += u[3*n] * mag
        def_pts[n, 1] += u[3*n+1] * mag

    segs, vals = [], []
    for r in results:
        i, j = r['i'], r['j']
        segs.append([(def_pts[i, 0]*100, def_pts[i, 1]*100), (def_pts[j, 0]*100, def_pts[j, 1]*100)])
        vals.append(min(r['yield_ratio'], 1.8))

    lc = LineCollection(segs, cmap=cmap, norm=plt.Normalize(0.0, 1.5), linewidths=5.5, capstyle='round', zorder=3)
    lc.set_array(np.array(vals))
    ax1.add_collection(lc)
    cbar = fig.colorbar(lc, ax=ax1, fraction=0.04, pad=0.03)
    cbar.set_label('Peak Stress / Mild-Steel Yield (σ / σ_y, >1.0 = Plastic Yield)', color='#e5e7eb', fontsize=9)
    cbar.ax.yaxis.set_tick_params(color='#9ca3af')
    plt.setp(cbar.ax.get_yticklabels(), color='#d1d5db', fontsize=8)

    # Incoming 10:30 o'clock oblique impact arrows (driver side = +x on left of plot)
    horn_p = def_pts[left_ids[0]] * 100
    wheel_p = def_pts[left_ids[2]] * 100
    ax1.annotate('', xy=(horn_p[0], horn_p[1]), xytext=(horn_p[0] + 28, horn_p[1] + 52),
                 arrowprops=dict(arrowstyle='->', color='#ff4d4f', lw=3.2))
    ax1.annotate('', xy=(wheel_p[0] + 2, wheel_p[1]), xytext=(wheel_p[0] + 34, wheel_p[1] + 44),
                 arrowprops=dict(arrowstyle='->', color='#ff7a45', lw=2.8))
    ax1.text(horn_p[0] + 26, horn_p[1] + 56, '10:30 Oblique Hit\n(Low Bumper + Wheel)', color='#ff7875', fontsize=9, fontweight='bold', ha='center')

    # Callout Queenie's exact V-buckle zone
    kink_p = def_pts[left_ids[3]] * 100
    ax1.scatter([kink_p[0]], [kink_p[1]], s=120, facecolors='none', edgecolors='#facc15', linewidths=2.5, zorder=5)
    ax1.annotate('PEAK STRESS / V-BUCKLE\n(Arch behind spring tower,\nz = -27.5 cm)',
                 xy=(kink_p[0], kink_p[1]), xytext=(kink_p[0] + 68, kink_p[1] - 48),
                 color='#fde047', fontsize=8.3, fontweight='bold', ha='center',
                 arrowprops=dict(arrowstyle='->', color='#fde047', lw=1.8))

    # Station labels along right edge
    labels = [(72, 'Front Horn'), (0, 'Front Axle / Coil Tower'), (-27.5, 'V-Buckle Arch'),
              (-68, '#1 Cab Mount'), (-110, 'Trans XM'), (-175, '#2 Cab Mount'), (-275, 'Rear Axle')]
    for z_cm, txt in labels:
        ax1.text(-55, z_cm, txt, color='#9ca3af', fontsize=8, va='center', ha='left')

    ax1.set_xlim(135, -145)  # +x (Driver Left) on left side of top-down view
    ax1.set_ylim(-355, 145)
    ax1.set_aspect('equal', adjustable='box')
    ax1.set_title('1. Top-Down GMT325 Ladder Frame Load Path (8x Deflection)', color='#f3f4f6', fontsize=11, fontweight='bold', pad=10)
    ax1.set_xlabel('Lateral Position from Centerline (cm)  [+Left / Driver  |  -Right / Pass]', color='#9ca3af', fontsize=8.5)
    ax1.set_ylabel('Longitudinal Position from Front Axle (cm)', color='#9ca3af', fontsize=8.5)
    ax1.tick_params(colors='#9ca3af', labelsize=8)
    ax1.grid(True, color='#262c36', lw=0.6)

    # Panel 2 (top right): Stress ratio along Left vs Right rails
    ax2 = fig.add_subplot(gs[0, 1], facecolor='#161b22')
    L_res = [r for r in results if r['kind'] == 'L']
    R_res = [r for r in results if r['kind'] == 'R']
    ax2.plot([r['z_mid']*100 for r in L_res], [r['yield_ratio'] for r in L_res], '-o', color='#ef4444', lw=2.5, ms=5, label='Left Rail (Impacted)')
    ax2.plot([r['z_mid']*100 for r in R_res], [r['yield_ratio'] for r in R_res], '-s', color='#38bdf8', lw=2.2, ms=5, label='Right Rail (Crossmember Transfer)')
    ax2.axhline(1.0, color='#facc15', ls='--', lw=1.4, label='Mild-Steel Yield Limit (250 MPa)')
    ax2.axvspan(-45, -15, color='#ef4444', alpha=0.14, label='Observed V-Buckle Zone')
    ax2.invert_xaxis()  # Front (+z) on left, rear (-z) on right
    ax2.set_title('2. Rail Stress Ratio (σ / σ_y) — Front to Rear', color='#f3f4f6', fontsize=10.5, fontweight='bold', pad=8)
    ax2.set_xlabel('Position from Front Axle (cm)  [Front → Rear]', color='#9ca3af', fontsize=8.5)
    ax2.set_ylabel('Stress / Yield (σ / σ_y)', color='#9ca3af', fontsize=8.5)
    ax2.tick_params(colors='#9ca3af', labelsize=8)
    ax2.grid(True, color='#262c36', lw=0.6)
    ax2.legend(facecolor='#1f2937', edgecolor='#374151', labelcolor='#e5e7eb', fontsize=7.8, loc='upper right')

    # Panel 3 (bottom right): Engineering readout & shop verification summary
    ax3 = fig.add_subplot(gs[1, 1], facecolor='#161b22')
    ax3.axis('off')
    peak_L = max(L_res, key=lambda r: r['yield_ratio'])
    peak_R = max(R_res, key=lambda r: r['yield_ratio'])
    xm_f = [r for r in results if r['kind'] == 'XM_front'][0]
    summary = (
        "SIMULATION READOUT (Educational Elastic Beam Model)\n"
        "─────────────────────────────────────────────────────────\n"
        f"• Peak Left Rail Stress:   {peak_L['sig_MPa']:.0f} MPa ({peak_L['yield_ratio']:.2f}× yield) at z = {peak_L['z_mid']*100:.1f} cm\n"
        f"• Peak Right Rail Stress:  {peak_R['sig_MPa']:.0f} MPa ({peak_R['yield_ratio']:.2f}× yield) at z = {peak_R['z_mid']*100:.1f} cm\n"
        f"• Front Crossmember Load:  {xm_f['N_kN']:.1f} kN axial  |  {xm_f['M_kNm']:.1f} kN·m moment\n\n"
        "WHY QUEENIE V-BUCKLED RIGHT BEHIND THE SPRING TOWER:\n"
        "  1. Rigid coil-spring tower + heavy front crossmember act as a stiff block.\n"
        "  2. The kick-up arch behind it (z = -27.5 cm) is the natural hinge point.\n"
        "  3. Crossmember transfers significant lateral load into the RIGHT rail.\n\n"
        "PHYSICAL CHECKS REQUIRED (NO SIM CAN REPLACE THESE):\n"
        "  • Unclip brake lines & harness over the crease BEFORE pulling.\n"
        "  • Plumb-bob floor X-diagonals vs. Kinger (check right sway & diamond).\n"
        "  • Cold hydraulic pull + bare-metal dye-penetrant crack test at the fold.\n"
        "  • Post-repair alignment: SAI, Included Angle, Setback & UCA shim stacks."
    )
    ax3.text(0.03, 0.96, summary, color='#e5e7eb', fontsize=8.4, family='monospace', va='top', linespacing=1.42)

    fig.suptitle('1995 GMC Sonoma 2WD (GMT325) — Front-Left Oblique Impact Load-Path Simulation',
                 color='#ffffff', fontsize=13.5, fontweight='bold', y=0.975)
    fig.text(0.5, 0.012, 'Educational linear-elastic beam model only — NOT nonlinear FEA and NOT a structural repair certification.',
             color='#9ca3af', fontsize=8, ha='center', style='italic')

    for p in out_paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        fig.savefig(p, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
        print('Saved', p)
    plt.close(fig)


def main():
    import sys
    nodes, elements, left_ids, right_ids, zs, E = build_frame_model()
    u, results = solve_frame(nodes, elements, left_ids, right_ids, E)
    outs = sys.argv[1:] or ['queenie-frame-load-sim.png']
    plot_simulation(nodes, elements, left_ids, right_ids, zs, u, results, outs)


if __name__ == '__main__':
    main()
