# 1995 GMC Sonoma Extended Cab (2WD, 4.3L VIN Z TBI, 4L60-E)

## Build the 3D files

Pure Python 3 (stdlib only, no Blender required):

    python3 car-src/gmc-sonoma-1995-ext/build.py

This generates `base.glb` (chassis, ladder frame, 4.3L V6 TBI engine, 4L60-E transmission, 2WD front suspension, rear axle, wheels, brakes, battery, electrical modules, interior) and `body.glb` (outer sheet metal, glass, grille, lights, doors, 6 ft Fleetside bed, optional LEER canopy), then runs `scripts/put-model.mjs` to write `cars/gmc-sonoma-1995-ext/model/base.glb.txt` and `body.glb.txt`.

## Dimensions and shape status

- **Published 1995 GMC Sonoma 2WD Extended Cab Short Bed dimensions:** length 517 cm (203.7 in), width 173 cm (67.9 in, without mirrors), height 158 cm (62.2 in), wheelbase 312 cm (122.9 in), track 140 cm (55.0 in), standard tire P205/75R15.
- **3D shapes:** initial procedural estimate built from published GM dimensions and component layouts. Planned to be refined with phone 3D scans (`car-src/README.md`, steps 2–5).

## Sources for values and procedures

- **1995 GMC Sonoma Owner's Manual (Section 6):** wheel lug torque (95 ft-lb / 129 N·m), oil capacity (4.5 qt with filter), coolant capacity (12.1 qt), fuel tank (20 gal), bulb codes (9006, 9005, 3157NA, 3057).
- **Haynes Repair Manual 24071 (Chevrolet S-10 & GMC Sonoma 1994–2004):** routine maintenance specs (Chapter 1: oil drain plug 15–20 ft-lb, 4L60-E pan bolts 8–10 ft-lb, spark plug torque 11 ft-lb, firing order 1-6-5-4-3-2, radiator cap 15 psi, DOT 3 brake fluid, Dexron III ATF, jacking/stand safety).
- **Chilton S-Series 1994–2004:** 2WD front suspension and steering torques (ball joints, control arms, shocks, stabilizer bar, steering box, calipers), oil pan and valve cover torques.
- **Mitchell 1995 GMC Sonoma / Chevy S-10 wiring diagrams & component locators (VIN Z):** fuse block assignments, horn circuit (Fig. 38), turn signals (Fig. 30), wipers (Fig. 64), courtesy/dome lamps (Fig. 41), ground points (G108/G109, G114, G117), and 16-pin ALDL DLC pinout (GM data stream A217).

## Not yet verified on a truck

- Socket sizes marked with `?` and specs marked `'check'` (e.g. exact 1995 vertical vs horizontal distributor cap style, VECI spark plug gap, dual-piston donor caliper swap).
- None of the step camera animations have been walk-tested against a phone 3D scan yet.
