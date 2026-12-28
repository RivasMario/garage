# 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E)

## Build the 3D files

Pure Python 3 (stdlib only, reuses `car-src/gmc-sonoma-1995-ext/sonoma_model.py` primitives):

    python3 car-src/toyota-yaris-2015/build.py

Generates `base.glb.txt`, `body.glb.txt` (`shell: true`), and `wiring.glb.txt` (3D routed SRS, power, ECM/OBD2, and 6-speaker ATOTO harnesses).

## Dimensions and shape status

- **Published 2015 Toyota Yaris L 5-Door (XP130) dimensions:** length 395 cm (155.5 in), width 169 cm (66.7 in), height 151 cm (59.4 in), wheelbase 251 cm (98.8 in), track 148 cm (58.5 in), tires P175/65R15 (4x100 mm).
- **3D shapes:** smooth procedural model in Toyota `1G3` Magnetic Gray Metallic; planned for future refinement with phone 3D scans (`car-src/README.md`).

## Sources for values and procedures

- **Toyota XP130 Factory Repair Manual (`Service_Specifications.pdf`, `Brake.pdf`, `SRS.pdf`, `Ignition.pdf`, `Lubrication.pdf`, `U340_Automatic_Transaxle.pdf`, `EWD.pdf`):**
  - Wheel lug nuts: `76 ft-lb (103 N·m)`
  - Rear drum brakes: 200 mm standard / 201 mm max ID; shoe lining 4.0 mm standard / 1.0 mm minimum; wheel cylinder bolts `7 ft-lb (9.8 N·m)`; bleeder plug `73 in-lb (8.3 N·m)`; DOT 3 fluid
  - SRS driver airbag: negative battery terminal `48 in-lb (5.4 N·m)` + 90+ second wait; steering pad screws `78 in-lb (8.8 N·m)`; steering wheel nut `37 ft-lb (50 N·m)`
  - 1NZ-FE oil & ignition: `0W-20` oil, drain plug `27.6 ft-lb (37.5 N·m)`, filter `9.5 ft-lb (13 N·m)`; spark plugs DENSO `SK16R11` / NGK `IFR5A11` at `13 ft-lb (18 N·m)`, coil bolts `80 in-lb (9.0 N·m)`
  - U340E automatic transaxle: Toyota ATF WS, drain plug `36 ft-lb (49 N·m)`
  - Suspension: front strut-to-knuckle `121 ft-lb (164 N·m)`, strut top `41 ft-lb (55 N·m)`, sway link `55 ft-lb (74 N·m)`, rear shock lower `36 ft-lb (49 N·m)`, rear shock top `18 ft-lb (25 N·m)`.

## Not yet verified on the car

- Socket sizes marked `?` and transmission automatic vs manual confirmation (`U340E` assumed per fleet notes).
