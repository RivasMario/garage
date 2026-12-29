# Bose windbreaker behind the seats (file key `speakers`, area cabin)

## Size and place
Car axes, cm: x driver's side, y rearward, z up. Unit alone: x -54 to 54, y 204.1 to 213.1, z -13.6 to 12.6 (108 wide, 9 deep, 26 high). With brackets 111.4 wide at the flanges. Everything with deck: x -66 to 66, y 201.4 to 231, z -33.9 to 12.6.
Inside the script a place is (x, d, v): d rearward from y 205.0, v up from z -13.4. Changing `Y0`, `Z0` moves everything, joints too.
- **Width 108**: middle of the given 105-112. All other sizes are ratios read off the photos at that width: lid 65.7 wide at its hinge and 76.8 at its free edge, end caps 7, amplifier 9.2 x 7.5 x 2.1, cover 24.3 x 10.5.
- **y 205, estimate**: the rear shut face of the door is at y 190.4, the pillar face at 191.9 (power-windows). Seat backs end about there; the unit stands behind them on the front of the shelf, so 13 cm behind the pillar. The dash (y 76, steering wheel at 124) leaves 81 cm from wheel hub to unit, enough for a seat.
- **z, estimate**: door top (belt line) is z 1.2. In the photo of a car the unit rises to the lower part of the headrests, so its top is about 11 cm above the belt line. The shelf (z -14.0) follows from the height.

## Objects
Center and size are of the bounding box; origin = joint, seat or turning axis. App units = (x, z, -y)/10.

| Node | Triangles | Center x, y, z | Size x, y, z | Origin |
|---|---|---|---|---|
| speaker_amp | 11250 | 7.0, 208.1, -5.0 | 9.2, 2.2, 8.8 | 11.1, 207.2, -9.0 |
| speaker_amp_cover | 2722 | 1.7, 208.8, -4.6 | 24.3, 1.6, 10.5 | 1.7, 209.0, 0.6 |
| speaker_amp_plug | 3160 | 6.8, 208.0, -8.9 | 7.5, 0.8, 0.9 | 6.8, 207.6, -8.9 |
| speaker_amp_screw | 314 | 11.1, 207.1, -9.0 | 0.7, 0.9, 0.7 | 11.1, 207.4, -9.0 |
| speaker_body_bolts_L | 2824 | 56.0, 210.7, -6.2 | 3.0, 4.2, 6.7 | 55.4, 210.7, -6.2 |
| speaker_body_bolts_R | 2824 | -56.0, 210.7, -6.2 | 3.0, 4.2, 6.7 | -55.4, 210.7, -6.2 |
| speaker_bracket_L | 1594 | 52.7, 210.7, -6.7 | 6.0, 6.1, 10.7 | 50.9, 207.6, -5.9 |
| speaker_bracket_R | 1594 | -52.7, 210.7, -6.7 | 6.0, 6.1, 10.7 | -50.9, 207.6, -5.9 |
| speaker_bracket_bolts_L | 1392 | 50.9, 207.8, -5.9 | 1.4, 1.6, 6.4 | 50.9, 207.9, -5.9 |
| speaker_bracket_bolts_R | 1392 | -50.9, 207.8, -5.9 | 1.4, 1.6, 6.4 | -50.9, 207.9, -5.9 |
| speaker_car_connector | 1132 | -3.1, 208.7, -6.5 | 2.6, 1.2, 2.1 | -1.9, 208.7, -6.5 |
| speaker_car_harness | 3568 | -5.0, 208.5, -11.2 | 2.2, 1.7, 10.8 | -5.6, 208.9, -14.0 |
| speaker_connector | 2072 | -1.6, 208.3, -6.5 | 2.9, 1.9, 1.9 | -1.5, 208.1, -6.5 |
| speaker_deck | 12708 | 0.0, 216.2, -15.9 | 132.0, 29.6, 36.1 | 0.0, 205.0, -14.0 |
| speaker_driver_L | 8474 | 45.3, 207.2, 1.1 | 7.5, 3.6, 17.0 | 45.2, 205.8, 5.9 |
| speaker_driver_R | 8474 | -45.3, 207.2, 1.1 | 7.5, 3.6, 17.0 | -45.2, 205.8, 5.9 |
| speaker_end_cover_L | 1330 | 50.4, 208.3, -5.8 | 7.1, 2.7, 9.8 | 50.4, 207.6, -5.8 |
| speaker_end_cover_R | 1330 | -50.4, 208.3, -5.8 | 7.1, 2.7, 9.8 | -50.4, 207.6, -5.8 |
| speaker_grille_L | 16686 | 43.5, 205.3, 6.1 | 18.3, 0.5, 8.3 | 44.6, 205.1, 6.0 |
| speaker_grille_R | 16686 | -43.5, 205.3, 6.1 | 18.3, 0.5, 8.3 | -44.6, 205.1, 6.0 |
| speaker_harness | 12990 | 0.0, 208.0, -9.0 | 97.1, 2.5, 6.5 | 3.2, 207.3, -10.5 |
| speaker_housing | 48788 | 0.0, 209.0, -0.9 | 108.0, 8.1, 25.1 | 0.0, 207.3, -13.4 |
| speaker_lid | 8612 | 0.0, 207.0, 7.9 | 76.0, 3.9, 9.4 | 0.0, 207.9, 4.6 |
| speaker_net | 8240 | 0.0, 205.8, -6.6 | 108.0, 3.4, 14.0 | 0.0, 205.0, -13.4 |
| speaker_net_strap | 1004 | 0.0, 204.7, -0.4 | 1.9, 0.7, 3.9 | 0.0, 204.9, 1.4 |
| speaker_plug_L | 744 | 48.2, 208.4, -7.4 | 1.5, 0.8, 2.8 | 48.2, 208.3, -7.4 |
| speaker_plug_R | 744 | -48.2, 208.4, -7.4 | 1.5, 0.8, 2.8 | -48.2, 208.3, -7.4 |

`_R` parts share the mesh of `_L` through scale x -1 (listed twice above, stored once).
**Lid**: turns about x through its origin (0, 207.95, 4.6). Folding back is a negative turn about car x (app: also about x). Free of the housing, covers and deck from 0 to 170 degrees in 5 degree steps, touches the pods at 175. Use 165 for "open".

## Where the photos differ from PARTS.md
1. **No storage box behind the lid.** Between the pods the housing is open, and the rear photos show the lid hanging folded down over the rear face. It is a flap that turns on a bead along its lower edge. The storage is the net pocket. `speaker_lid` keeps its name; its text should not say "over the storage box".
2. **Two extra parts: `speaker_end_cover_L`, `speaker_end_cover_R`.** The recess at each end with bracket base and speaker plug has slots; in the photos one end still has its cover, the other has lost it. Both have to come off before the speaker plugs and the bracket bolts can be reached. Not in PARTS.md: needs two entries in the data, or hide these nodes.
3. The amplifier cover is missing in every photo. Its place, outline and 5 tabs follow the frame and its 5 slots; its face is an estimate.

## Seen in the photos
Outline, pods with their parting line, lid with hinge bead, net with hem, caps and snap strap, grilles, amplifier frame with 5 slots, metal box with perforation, seam, tabs and pressed ribs, board edge with 1 Phillips screw (one is visible, so one is modelled), wide connector with 12 cells, red/green pair, taped splice, purple/black pair, sleeve, 6-way connector on its bridge, 2-way plug, clips in the channel, bracket shape with 2 holes in the flange.

## Estimates
- all absolute sizes (ratios are from photos), depth of the pods, wall thicknesses
- place in the car, shape of deck, shelf, side uprights and their threads
- bracket bolts 2 a side (the photo shows 2 round spots on the base, not their heads), body bolts 2 a side, M6
- speaker: 5.2 cm cone and surround in a 7.4 cm frame, 4 screws, magnet, terminals, and the short pigtail to the plug (part of `speaker_driver_*`)
- which cell of the amplifier plug carries which wire, which cavity of the 6-way connector carries which color, number and place of the clips. **Not a pinout: don't quote it in a step.**
- second splice at x -13, where purple/black goes over into the red/green that the photo shows at the passenger's end
- way of the car's wires through the deck (grommet at x -5.6), which of the two colors is the stripe
- how grilles, end caps and end covers are held: drawn as press fit and tabs
- moulded marks in the bay are plain circles; the label has "BOSE" and "AUDIO AMPLIFIER" only, no numbers or barcode

## File
`speakers.glb`: 1.67 MB, packed: EXT_meshopt_compression streams, 16 bit places, 8 bit normals and shading, WebP textures of 512 at most, 0.1 scale, y up, shading baked in vertex color on its own. Decoded with the app's `lib/meshopt_decoder.module.js` and shown with the app's GLTFLoader and light setup. Unpacked: 6.18 MB.
gltf-transform is not in this container, so the packing is a small script (`meshpack.py`), not the usual `pack.sh`; nothing was simplified. `x_speakers.blend` is made for the normal `export_area.py -- speakers` (objects carry `late`, textures are packed in), but that run is not tested here. The adapted tools (x_export.py, meshpack.py, x_joints.py, x_attach.py, lidsweep.py) are in the modeling container under /home/user/wb/b/model.
Node origins survive packing, only node scales change (not 0.1 any more): move and turn nodes, don't set their scale.

## Check results
joints.py and attach.py on this file alone, with `speaker_deck` as the fixed part instead of engine block and body. Contact places (`pads`) in anchors.json come from the design sizes.
```
-- joints by type (pass/fail): bore 3/0, face 11/0, plug 25/0, rest 30/0, thread 17/0 | total 86/0 | APART 0, MISALIGNED 0, WRONG SIZE 0, CUTTING IN 0, NO JOINT 0, NO PATH TO BLOCK 0 | 2 s
RAW 6.18 MB  PACKED (EXT_meshopt_compression + KHR_mesh_quantization) 1.67 MB, 27 objects
AREA speaker_net 4 42.71341925460888 42.391750725582824
DECODED 149491 triangles, largest area difference 0.759 %
-- 741 pieces, 0 groups in the air
```
Not run: check.py's system tests (they need engine bay data), and any check against neighbours: no seat, quarter trim or soft top exists yet.

## Open problems
- The deck and the two uprights are plain stand-ins; the real quarter trim and seat belt towers look different.
- In the app's light (from above) the vertical front and rear faces turn out dark, as with every black part. The black moulding is one shade lighter than the shared `plastic` for that reason. A brighter `view` light helps.
- When `speaker_plug_*`, `speaker_amp_plug` or a connector moves, its wires stay.
- Pigtail of the speaker passes through the pod wall when the speaker is pulled forward.
- The soft fold line on the pods is rounder than on the photos.
