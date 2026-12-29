# Seats, belts and cabin trim (file key `interior`)
Seats with frame, rails, recliner and bolts, seat belts, carpet, floor mats, rear end mat, scuff plates, quarter trims, front side trims, seaming welts, windshield header and A-pillar trim, sun visors, mirror, map light, parking brake lever. 92 objects, 51 parts, about 639,000 triangles on show (423,000 in the file), 4.5 MB before base64 (limit 8).
Made for the final places: rear body with the floor at z -54.75, outer body with wheels at y 17.7 / 244.2, dash and console in center-trim/final-place, pedals second version.

## Merge
- `interior.glb.txt` to model/, `parts.js`, `details.js`, `anchors.json`. No jobs or procedures.
- data/areas.js: `interior: { name: 'seats and trim', area: 'cabin', model: 'model/interior.glb.txt' }`.
- data/outer.js, for See-through: 'seatBack', 'seatCushion', 'cabinCarpet', 'quarterTrim'.
- Only together with: rear body, second body, exterior at the final place, dash final place, pedals second version, chassis delivery of 11:00 UTC or later (parking brake lever taken out there), wiring from incoming/wiring/with-cabin. Also made for incoming/wiring-power and wiring-lights. It does not fit the first positions.
- Passenger's side: mirrored `_r` objects. The passenger's floor mat, buckle and visor label have their own mesh, so writing isn't mirrored. The passenger's front side trim and quarter trim too: only the driver's side has the opening for the fuse box, only the passenger's the notch for the battery cable.

## Checks (model-src/check_all.sh --add, with rear body, second body, exterior, final dash, chassis and pedals)
- Nothing of ours floats or is unheld, apart from the windshield line below. Joints: 112, no data faults. No overlaps above .15 with final parts, except the A/C pipe and the agreed spots of the wiring in needs-from-others.md.
- Five lines stay, please add them to known_failures.json: `trim.scuff`, `trim.a_pillar`, `trim.header`, `trim.header.striker_opening` (the molded clips go into sheet metal that has no holes), `trim.hbrake_opening` (the boot covers the carpet edge).
- windshield_frame is listed as floating with our trim on it: its feet don't meet the second body yet, not ours.
- check-data in a copy of next/ is clean, and the packed file was looked at in the app.

## Sources
- Manual: bolts per seat 4 to the floor, recliner, belt layout and all torques, clips and pins of the trims, 3 carpet fasteners, rear end mat.
- The owner's photos: leather pattern, red double stitching, perforated panels, mat with red mark, lever with stitched grip and leather boot, visors, map light.
- Scan: places. The top of the cushion was measured four times on the empty passenger's seat, to about 1.5 cm: front z -32.6, falling to about -36 at the middle. `model/cushion_height.py` lowered the finished cushion by about 4 to match. The top of the seat back matches within 2 as it was. The passenger's seat stood 6 to 8 further back on its rails; the model shows the seats further forward, within their travel.
- Estimates: height of floor beams, rails and seat pan, so the thickness of the foam too, seat frame pressings, rail and pan bolt places, belt retractor inside, clip places, lever bracket, webs behind the rear welt, seat back width at the shoulders.

## Rebuild
`model/`: BRIEF.md, ROUND2.md, ROUND3.md, one m_*.py per group, `mkanchors.py` (all places), `assemble.py` (joins and mirrors). Run `cushion_height.py` on x_interior.blend afterwards. Paths expect the folder beside a copy of model-src.
