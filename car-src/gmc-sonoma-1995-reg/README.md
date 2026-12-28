# 1995 GMC Sonoma Regular Cab (2WD, 4.3L VIN Z TBI, 4L60-E)

## Build the 3D files

Pure Python 3 (stdlib only, no Blender required). Reuses the parametric geometry generator in `car-src/gmc-sonoma-1995-ext/sonoma_model.py` with the Regular Cab Short Bed (108.3 in wheelbase) dimensions:

    python3 car-src/gmc-sonoma-1995-reg/build.py

This writes `cars/gmc-sonoma-1995-reg/model/base.glb.txt` and `body.glb.txt` via `scripts/put-model.mjs`.

## Dimensions and shape status

- **Published 1995 GMC Sonoma 2WD Regular Cab Short Bed dimensions:** length 480 cm (189.0 in), width 173 cm (67.9 in, without mirrors), height 158 cm (62.1 in), wheelbase 275 cm (108.3 in), track 140 cm (55.0 in), standard tire P205/75R15.
- **3D shapes:** initial procedural estimate built from published GM dimensions and component layouts. Planned to be refined with phone 3D scans (`car-src/README.md`, steps 2–5).

## Sources for values and procedures

- **1995 GMC Sonoma Owner's Manual (Section 6):** wheel lug torque (95 ft-lb / 129 N·m), oil capacity (4.5 qt with filter), coolant capacity (12.1 qt), fuel tank (20 gal), bulb codes (9006, 9005, 3157NA, 3057).
- **Haynes Repair Manual 24071 (Chevrolet S-10 & GMC Sonoma 1994–2004):** Chapter 1 routine maintenance specs, fluids, firing order, and jacking/stand points.
- **Chilton S-Series 1994–2004:** 2WD front suspension, steering, brake caliper, oil pan, and valve cover torque specs.
- **Mitchell 1995 GMC Sonoma / Chevy S-10 wiring diagrams & component locators (VIN Z):** fuse block, horn (Fig. 38), turn signals (Fig. 30), wipers (Fig. 64), courtesy/dome (Fig. 41), ground points (G108/G109, G114, G117), and 16-pin ALDL DLC pinout (A217).

## Not yet verified on a truck

- Socket sizes marked with `?` and specs marked `'check'` need confirmation on the physical truck.
- Body and bay geometry are procedural estimates until phone 3D scans are imported.
