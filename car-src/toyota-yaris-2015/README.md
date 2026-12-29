# 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E)

## Build the 3D files

Pure Python 3 (stdlib only, reuses `car-src/gmc-sonoma-1995-ext/sonoma_model.py` primitives):

    python3 car-src/toyota-yaris-2015/build.py

Generates `base.glb.txt`, `body.glb.txt` (`shell: true`), and `wiring.glb.txt` (3D routed SRS, power, ECM/OBD2, and 6-speaker ATOTO harnesses).

## Dimensions and shape status

- **Published 2015 Toyota Yaris L 5-Door (XP130) dimensions:** length 395 cm (155.5 in), width 169 cm (66.7 in), height 151 cm (59.4 in), wheelbase 251 cm (98.8 in), track 148 cm (58.5 in), tires P175/65R15 (4x100 mm).
- **Body and wheels (`measured.py`):** drawn to sizes measured on a phone scan of the car, scaled to the published wheelbase. The passenger side scanned best and is mirrored. Roof and glass did not scan: they follow the published height and the edges around them. The ends were moved out 2 % to the published length.
- **Engine bay (`bay.py`):** engine cover, intake, air boxes, battery, fuse box, filler caps, dipstick and coolant tank stand where a second scan shows them, good to about 5 cm sideways and 8 cm in height. Not visible in it, so still drawn by eye: engine block, transaxle, oil filter, drain plugs, radiator, exhaust and strut mounts.
- **Wiring:** the older routes, moved along with the parts and kept inside the body. No route was checked on the car.
- The scans stay out of the repo; only numbers read from them are here.

## Sources for values and procedures

- **2007 Yaris repair and wiring manuals (previous generation, not the 2015):** `Service_Specifications.pdf`, `Brake.pdf`, `SRS.pdf`, `Ignition.pdf`, `Lubrication.pdf`, `U340_Automatic_Transaxle.pdf`, `EWD.pdf`. The values below started there and were then corrected to 2015 where they differed:
  - Wheel lug nuts: `76 ft-lb (103 N·m)`
  - Rear drum brakes: 200 mm standard / 201 mm max ID; shoe lining 4.0 mm standard / 1.0 mm minimum; wheel cylinder bolts `7 ft-lb (9.8 N·m)`; rear bleeder `75 in-lb (8.5 N·m)`, front `73 in-lb (8.3 N·m)`; DOT 3 fluid
  - SRS driver airbag: negative battery terminal `48 in-lb (5.4 N·m)` + 90+ second wait; steering pad held by three spring clips, no screws; steering wheel nut `37 ft-lb (50 N·m)`
  - 1NZ-FE oil & ignition: `5W-30` oil, 3.9 qt with filter, drain plug `28 ft-lb (38 N·m)`, filter `10 ft-lb (13 N·m)`; spark plugs DENSO `SK16R11` / NGK `IFR5A11` at `13 ft-lb (18 N·m)`, coil bolts `80 in-lb (9.0 N·m)`
  - U340E automatic transaxle: Toyota ATF WS, drain plug `36 ft-lb (49 N·m)`
  - Suspension: front strut-to-knuckle `121 ft-lb (164 N·m)`, strut top `41 ft-lb (55 N·m)`, sway link `55 ft-lb (74 N·m)`, rear shock lower `36 ft-lb (49 N·m)`, rear shock top `18 ft-lb (25 N·m)`.
- **Read in the 2015 Yaris L hatchback manual** (https://lemon-manuals.la/): jack and stand points (the drawing crosses out the rear axle beam), rear brake torques, front suspension torques, airbag mounting, battery cable torque, oil grade and capacity, oil drain plug and filter.
- **Reported to match 2015 sources, not read again here:** front rotor and rear drum sizes, front bleeder, spark plugs, coil bolts, ATF WS and its drain plug, rear shocks, steering wheel nut, 90-second wait.

## Not yet verified on the car

- Wiring routes, wire colors and connector pins: still from the 2007 manual.
- The airbag job is marked do not use until the wheel and airbag fitted are identified.
- Socket sizes marked `?` and transmission automatic vs manual confirmation (`U340E` assumed per fleet notes).
