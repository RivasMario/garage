# Jerky power mirror (`mirrors`)

One job, both sides (`sides: true`), area `door`. It starts with checks. The cause on this car is not known.

## Files
- `mirrors.glb.txt`: packed model, 0.92 MB, key `mirrors`. In `data/areas.js`: `mirrors: { area: 'door', model: 'model/mirrors.glb.txt' }`
- `parts.js`, `details.js`, `jobs.js`, `procedures.js`, `safety.js`, `checks.js`: add inside the object of the same file in `data/`
- `procedures-fallback.js`: lower dash panel off and on, only for tests until center-trim's version is in
- `anchors.json`: 32 connection points, `needs-from-others.md`
- `x_mirrors.blend` and `model/` (`mx.py`, `mirror_a.py`, `mirror_b.py`, `mirror_c.py`, `x_mirrors.py`, `mirror_joints.py`). Build beside the shared model scripts, in that order, then `export_area.py -- mirrors - 16`. `mirror_a.py` needs `pymeshlab`.
- `pictures/`: every check and step at phone size, `driver/` and `passenger/`; `pictures/path/` holds checks reached the real way, with the parts already off

## Counts
2 mirror screws, 4 glass clips, 1 pivot screw, 2 drive pins, 3 actuator screws (estimate), 3 wires in the mirror cable, 8-way switch connector with 7 wires.

## The checks
1. `move`: smooth -> works. Jerks, lags or dead -> 2.
2. `sound`: motor runs -> 3. Slow, cuts out or silent -> 7.
3. `press` the glass in at the middle, bottom and outer side (bulletin, page 3926): smooth -> **glass was off its pins**. Otherwise the glass comes off (page 3174) -> 4.
4. `clips`: broken clip or glass loose in its holder -> **broken glass holder**. Whole -> 5.
5. `frame`: lifts off a pin -> **frame off its drive pin**. Wobbles -> **loose mirror frame**. Firm -> 6.
6. `pins`: a pin jumps or stops -> **worn mirror actuator**. No pin moves -> 7. Both even -> cause not found.
7. `other` mirror: same fault -> 8. Works -> battery, trim and speaker off, mirror unplugged -> 10.
8. `fuse`: broken -> **blown fuse**. Whole -> battery, lower panel and switch off -> 9.
9. `continuity` of the switch (page 4413): differs -> **faulty mirror switch**. Matches -> **weak supply to the switch** (advice).
10. `direct` 12 volts at the mirror connector (page 3173): jerks or dead -> **faulty mirror motor**. Smooth -> **wiring between switch and mirror** (advice).

The three glass and frame fixes ask at the end if it moves smoothly. "No" leads to worn mirror actuator. Every check has "None of these", which leads to cause not found.

## From the manual
Pages 3173 (mirror test), 3174 (glass), 3175 (mirror), 3614 (wiring), 3926 (loose glass bulletin), 4413 and 4415 (switch), 5138 (fuse).

## Estimates, to check on the car
- All sizes and shapes inside the mirror. They come from the manual's drawings and photos of the same mirror. The manual gives no dimensions.
- Phillips as the type of the two mirror screws, and their size. The manual gives neither a tool nor a torque.
- The pivot screw being adjustable with a quarter turn, and 3 actuator screws.
- The shape of the door side of the mirror connector.
- Left and right glass part numbers are from a 2004 list. The mirror's own number is not shown in the app, because it changes with the colour.
- `press`: the bulletin covers a loose glass on several models. That it cures jerking is a guess, but it costs nothing to try.

## Disagreements
None found between the manual and the photos.

## Passenger's side
A mirrored copy that shares the driver's meshes. On the real car the glass has its own part number per side. The switch readings are for the left selector position; the help text gives the letters for the right.

## Checks run
- `check-data.mjs`: all right with the power window and central locking data merged in (the lower panel steps are the fallback).
- All 21 parts, every pair: no overlap, except 0.03 cm3 where the mirror wires leave the cable on purpose.
- Every connection point: both parts meet there. The dashboard side is not checked, because that model isn't delivered yet.
- Against `x_door.blend`: nothing cuts into the door or anything in it. The gasket rests on the skin and the plug's wires join the door harness. The connector sits between the speaker and the outer skin, reached through the speaker hole; the exact place is an estimate.
- Folding 0 to 80 degrees and tilting the glass 8 degrees each way: nothing collides. The housing clears the bracket by only 0.6 mm.
- Not tried on a real phone. The test pictures show a few specks on the glass. They go away when edge smoothing is off, so they come from the software renderer here, not the model. Worth one look on a real screen.
