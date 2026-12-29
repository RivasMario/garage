# 2004 Volvo XC70 D5 AWD

P2 generation, sold in Europe, left-hand drive. D5 five cylinder diesel, 2401 cc, 163 bhp, 340 N·m, five speed Geartronic. The engine code should be D5244T and has not been read from the label.

This is the model only: the body, wheels and brakes, the engine bay with the bonnet open, the rear axle with its Haldex coupling, and the tow bar. There are no jobs yet.

## How to build the 3D files

The model is made by Python scripts in https://github.com/wkumik/xc70-garage. Its README says how to build `model/xc70_work.blend` with Blender 5.2 and the base mesh below. Then, with `export.py` from this folder:

    blender -b --factory-startup -Y model/xc70_work.blend -P export.py -- OUT
    npx @gltf-transform/cli meshopt OUT/base.glb OUT/base.glb       # the same for body, bay and under
    node scripts/put-model.mjs volvo-xc70-2004 base OUT/base.glb    # the same for body, bay and under

| File | Holds |
|---|---|
| `base` | wheels, tyres and brakes |
| `body` | outer body, glass, lamps, bumpers and the bonnet |
| `bay` | engine bay, engine and cooling pack |
| `under` | propshaft, Haldex coupling, rear differential, drive shafts, rear subframe, tow bar, rear exhaust |

The meshes are compressed with meshopt and not simplified.

## Credits and license

- **Body:** made from the mesh ["volvo v70"](https://sketchfab.com/3d-models/volvo-v70-6a1aed1ffa8741e292d5b9043fdaaf9c) by Dennis Andersson (@bigslavehd), CC BY 4.0. It was lifted to XC70 height, cut into parts and refined, and got the XC70's cladding, arches, grille and lamps. **Where this mesh first came from isn't proven.** If that is a problem for this repo, the body has to be replaced.
- **Everything else** was made by script for this car.
- The owner's photos and the scan of the car are not part of this repo or of the script repo.
- Volvo's names and marks belong to their owner and are shown only to name the car. The lettering is a plain font, not Volvo's.

## Sources of values

| Value | Source |
|---|---|
| Capacity, power, torque, five speed Geartronic | Volvo, "Technical specifications Volvo XC70", 17 September 2004 |
| Length, width without mirrors, height, wheelbase, track, ground clearance, brake disc sizes | Volvo Car UK price list, XC70 model year 2006. Two years newer than this car and not measured on it |
| High pressure pump: Bosch CP3, 0 445 010 111 (Volvo 30756125, 8692521) | Part numbers in breakers' ads for parts taken from D5 2.4 cars (otomoto and OLX). Not read on this car |
| Shapes of engine parts | Photos in eBay, OLX and otomoto ads (not in this repo), bolt sizes and public manuals. Sizes are estimates |
| Tyre make and model | Read on the car. The size was not readable. The tyre radius in the model, about 33 cm, is an estimate from the scan |

## What the shapes rest on

Positions on the outside come from a photo scan and photos of the car. Nothing was tape measured. Each script in `model/areas/` of the script repo lists its photos and estimates at the top.

| Area | State |
|---|---|
| Outer body | Shape and part borders from the base mesh. Edge rolls, panel gaps, glass depth, trim, fuel flap and roof rail feet are estimates. There is no interior: the bulkhead and dash top are plain sheets |
| Front bumper | Outlines from photos. Depth of the fog lamp recesses and wiper pockets, everything behind the plate, slats and undersides are estimates |
| Rear end | Sensors, wiper tip and tow ball from photos. The tow bar behind the bumper, the inside of the lamps, the handle, plate lamps, badges, third brake light and rear exhaust are estimates |
| Wheels and brakes | Spoke outline from photos. Back of the spokes, inside of the barrel, discs, calipers, carriers, pads and shields are estimates |
| Engine bay and engine | **Every size and position is an estimate** from phone photos. The counts of cam cover and intake bolts are estimates. Turbo and exhaust manifold are missing |
| Bonnet | **Every size and position is an estimate**, the opening angle too |
| Haldex, rear differential, propshaft, drive shafts, subframe | **Every size is an estimate**, drafted from published photos and texts, not from this car. Bolt counts are not certain. The Haldex generation is not known. The front end of the propshaft is cut off |

## Never tried or not done

- Nothing was tried on the car: no job, no fastener size, no torque.
- Not modelled: battery, interior, engine undertray.
- The bonnet is fixed open. The app has no open and close button for it yet.
- Known faults: stray tabs on top of the tail lamps, a wavy top edge of the tailgate glass, the tailgate about 2 cm too far forward, the rear drive shafts pass through the wheel wells, 1 to 3 % of the body's faces point the wrong way, and some edges of the tyres and the subframe are open.
- The front windscreen wipers are named `_left` and `_right`, not with `_r`.

## Added in this fork

- The four 3D files went through `car-src/tools/finish.py`, which adds shade in corners and gaps.
- `running.py` builds a fifth file, `chassis`: floor, front subframe, struts, arms, steering, angle gear, drive shafts, exhaust, tank, rear links, springs, dampers, anti-roll bars and pipes. The original author's other parts are untouched. Only the plain sheet `underbody` was taken out of `body`, because the new floor replaces it.
- Strut front, multi-link rear with an aluminium subframe and the 70 l tank come from Volvo's technical sheet of September 2004 and carsales.com.au. **Every shape, size and place in `chassis` is an estimate**, not measured on a car. The engine undertray is left out so that the parts can be seen.
