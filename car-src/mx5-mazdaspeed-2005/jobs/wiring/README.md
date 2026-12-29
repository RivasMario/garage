# Wiring for the update with seats, belts and trim
Not for batch 2: batch 2 takes the files one folder up (10:54 UTC). This version goes in together with `incoming/cabin/` and the new holes below, not before.
Final car coordinates, 94 objects, 279 joints, 2.71 MB packed. `parts.js` and `details.js` are the same as one folder up.

## Steps
1. `wiring.glb.txt` to `model/`.
2. `anchors.json` and `x_wiring.blend` to `model-src/jobs/wiring/`, then `regen_joins.sh`.

## What moved
- Rear part of the cabin harness: flat under the scuff plate, up behind the quarter trim, outside the side wall, back in below the belt retractor. Connector X-07 sits on the outer face of the side wall.
- X-06 is 5.2 further forward and 2 higher, the interior fuse box 0.7 further forward, both clear of the front seaming welts.
- No clips on the sill any more: there is no height for them under the scuff plate.

## Goes in with
- `incoming/rear-body/next/` (four holes) and `incoming/body/with-cabin/` (front pillars). Both are checked with this wiring: the harness passes every hole without touching, only the clips sit in theirs.

## Still needed
**Cabin trim**, driver's side
- A free lane under the scuff plate: x 63.3 to 66.0, z -47.5 to -46.3, y 80 to 168, the lighting wires share it. At the front end (y 80 to 82) free up to z -45.4. From y 168 it rises and widens to x 67.3 and z -45.4 at y 174.5
- In the way now: clip pads at y 92 to 98, 119, 146 and 168, both rims of the plate, the carpet edge (it should end at x 63.2), and the lower corner of the quarter trim, which should end above z -45.9 at x 65.3 to 66.6, y 170 to 172.5
- An opening in `trim_front_side` for the interior fuse box: y 70.5 to 75.4, z -33 to -19.5
- The carpet lies over the console ground (-6.9, 78, -38.8) and three harness clips on the tunnel (y 87 to 105): nothing to see from outside

## Tests
- No wire touches belts, retractor, seats or rear fender. Contacts with the trim are only those listed above.
- attach.py: no wiring part floats. joints.py: one cut of 0.12 at a taped splice, on purpose, as before.
- 51 of 51 wires as in the manual. soundRear, mirrorMotors and windowPower clicked through, the other circuits are unchanged in data.
- Pedals pressed and the lock module's way out: nothing touches.
- Not tested: with the changed trim, which doesn't exist yet.
