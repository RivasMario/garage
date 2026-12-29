# Cabin parts for a 3D car app: brief for every modeler
2005 Mazda MX-5 Mazdaspeed (NB, US, left-hand drive), black leather GT trim. You model ONE group of parts. Others model the rest at the same time in the same container (4 cores: keep renders at 24 samples or fewer, one at a time; kill nothing you didn't start).
Folder: /home/user/w/cabin. Read `cab.py`, `anchors.json`, `place.json`, then `/home/user/w/model-src/model/lib.py` and `base.py` for the mesh helpers (csg.py has real boolean solids, optional).

## Axes
cm. x = driver's side (+), y = to the rear, z = up. Driver's side only; the passenger's side is made later as a mirrored copy (x -1). Parts across the middle (carpet, header, mirror) are built whole.

## Anchors come first (the owner insisted)
`anchors.json` has every joint between parts: a carries b, `at`, `dir` (out of a, toward b), size. Read places with `at('joint')`, never type a mounting position. Your part must really meet each of its joints: mounted faces flat on the joint plane and centered on the point, bolts through real holes, heads seated. Not measured off your finished part afterward: joint first, mesh second.
Need a joint moved or a missing one? Don't edit anchors.json. Put the entry in `out/NAME.joints.json` (same format, same id to replace) and say why in your report.
Not more than 0.15 cm into a neighbour. One part = one connected piece (a set such as bolts or clips may be several). Nothing floats: stitching, buttons, ribs must sit in the surface they belong to.

## Reference, in this order
1. Service manual drawings, `ref/refs/*.png`: 735967437 seat bolts, 736768703 seat taken apart, 736785871 recliner cover, 631656868 seat belt, 631282934 and 631285115 belt and retractor, 632035837 buckle, 685090850 carpet, 694397046 rear end mat, 693826229 rear package trim, 693855931 scuff plate, 694200091 front side trim, 694322005 quarter trim, 682591321 tire house trim, 694254802 A-pillar trim, 694180062 header trim. Counts of bolts, clips and screws follow the manual.
2. The owner's photos `/home/user/w/pn/NNN.jpg` (150, 1800x2400; night, flash). Seats: 033 034 036 037 046 054 056 057 058 059 060 061 111. From behind: 038-045 097 101. Side: 102 103 061. Windshield frame inside: 035 106 107 108 109 043 101. Contact sheets: /home/user/w/k0.jpg, k50.jpg, k100.jpg (number = photo).
3. The cabin scan: `shot.py --scan` shows it textured, `ref/refs/sx.png`, `sy.png` are cuts through it, `/home/user/w/cabin_height.npz` its height map, `/home/user/w/cabin.ply` the mesh in car axes. About 3% in size, 5 cm in y, 4 in z. The scan's floor is lower than place.json's floor_z on purpose; keep to place.json for height, to the scan for shape.
Look at the photos large (crop them) before you model. Photos and scans are private: measure and look only. Never use a photo or scan piece as texture or mesh. Do not copy any other 3D model. No web needed.
Neighbour parts: `ref/exterior.blend` (windshield_frame, windshield_glass, soft top), `ref/door.blend`, `ref/pedals.blend` (pedal_firewall, pedal_carpet), `ref/body.blend`, `../model-src/jobs/{dash,cluster,conlock,speakers}/x_*.blend`. The dash, console, cluster will move about 31 cm further to the rear, so ignore overlaps with them; the scan shows where they really are.

## Quality
The owner compares with professional car models: "more precise and more detailed", hates crude shapes and an "AI one-prompt" look. Real wall thickness, rolled edges, folds, panel gaps, seams, ribs, separate fasteners with drive recesses, soft shapes that look soft. Smooth surfaces: no facets, dents or shading breaks. No plain boxes for parts one can see.
Materials: `cabmats()` in cab.py plus base.py ones. You may add your own (procedurally made tileable PNG up to 1024 px in `tex/`, normal maps welcome: leather grain, perforation, carpet pile, stitch). Give UVs with even scale to anything textured. Only Principled BSDF with image textures, colors and values: it is exported to glTF.
Budget: stay within the triangle count in your task. Every edge that gets baked shading should be under about 3 cm long; `save()` splits longer ones.

## Work and hand over
Script `m_NAME.py` builds everything from scratch and ends with `save([...], 'NAME')` -> `out/NAME.blend`. Object names exactly as in anchors.json. Object origin = its main joint or turning axis (`o.data.transform` + `o.location`).
Pictures: `python3 shot.py shots/NAME_1.jpg "ex,ey,ez,tx,ty,tz,fov" --files NAME`. Look at every picture yourself, put it next to the photo, and fix what looks wrong. At least three rounds. Do not hand over something you would not accept from someone else.
Report back in at most 200 words: objects with triangle counts, what is from the manual, photo or estimate, joints you changed, known faults. No praise.
