# Sagging air vent
Job key `airVent`, file key `vents`. Tested in a copy of `next/`: check-data "all right", every check and step looked at, light, phone size. Not tested: dark, a real iPhone, with the dashboard in place.

## Tree
- hold: "It drops" or "It only drops on the road" > ring. "It stays up" > fine. "None of these" > none
- ring: nothing moves > wornFelt. The whole vent moves > looseVent. Only the ring moves > newVent. "None of these" > none
- after a fix, not cured: wornFelt > secondPad > newStrips > newVent. looseVent > newVent
- Steps: wornFelt 4, secondPad 4, newStrips 13, looseVent 9, newVent 8

## Files
Data: parts, details, jobs, procedures, safety, checks (.js), each to be added inside the object of the file with the same name. `areas.js` needs `vents: { area: 'cabin', model: 'model/vents.glb.txt' }`. `vents.glb.txt` is packed and shaded alone (1.2 MB before base64).
Model: x_vents.py, x_vents.blend (26 objects), anchors.json, overlaps.txt (0 pairs cut, everything level). While the ball turns, the two pads are squeezed into the ring by up to 0.5 mm, as real felt would be; that is hidden.
The ball and pads tilt with `pose` around [0.65, 0.0217, -7.2571], axis [-1, 0, 0], 40 degrees down to 40 up. If the vent moves, change that point, the views and the anchors with it.

## Sources
- Manual: only page 3116, which draws the four round vents in the dashboard. It has no removal or repair for them. Page 3117 has clips and vents of another dashboard, not this car's.
- Owners' guides, not the manual: miata.net/garage/eyevent.html (removal, 2 clips, about 4 latches, 3 or 4 velvet strips), a motorsforum.com thread (felt pad on the ball, over two years without drooping, on a 1990 car), yourmiata Google site (plastic card).
- Own judgment, no source found: bending the clips, comparing the notches, pad size, 1 mm thickness.

## Estimates
Everything behind the ring, latch and strip places, pad size, end vent places, ring 7.8 cm (from interface.json; the photos give about 7.3). In the photos the center vents face about 13 degrees further up than interface.json says.
Part number NE01-64-81X is listed for 2004-2005; no listing found names the Mazdaspeed or the ring color.

## Printable option (added 2026-12-26)
Only a line under "Stuck?" in `swapVent`, no steps or model. Whole replacement vents with flaps instead of a ball, for NA/NB: printables.com/model/739312 (18 makes listed, PETG, ABS or ASA, filament as hinge pins) and makerworld.com/en/models/525658 (one piece, tuned for a Bambu Lab P1S, ASA or ABS). Neither was tried on this car.
