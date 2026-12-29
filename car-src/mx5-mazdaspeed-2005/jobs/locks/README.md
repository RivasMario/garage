# Central locking for the next update (file key `locks`)
Final car coordinates. Replaces all files of the job. **Don't run any shift or fit script on them.** Based on the live `data/locks/` of 26 Dec, 10:35 UTC.

## Changed
- Lock module, bracket, plug and bolt moved by (-0.4, +0.86, +4.3), exactly as in `clutch-pedal/second/lock_module_moved.blend`. The bracket hangs on `body`, nut at (49.9, 58.9, -12.4). `pedal_firewall` is gone from the joints. View `underDash` moved along.
- Door views and the claw's pivot moved by -0.19 (third number).
- Trunk lock, trunk striker and door strikers sit on the final rear body.
- Kept from live: door connector and wiring boot steps show the real part, `wiring` is loaded, the latch view starts in front of the windbreaker shelf.
- Gone: `lock_trunk_panel`, `lock_trunk_lid`, `lock_pillar`, in model, parts, details and joints.
- Steps use the real part ids: `trunkLid`, `rearSpoiler`, `spoilerNuts`, `highBrakeLamp`, `trunkBadges`, `rearPillar`, `rearPillarR`, `rearPanel`, `rearBumper`, `rearBumperBeam`, `frontPillarLeft`, `frontPillarRight`.
- New or changed views: both doors (the soft top filled the picture), fuse box, trunk from outside, trunk key (through the bumper, turned to see-through), striker (was behind the body), door lock switch (was tiny).

## Merge
- `areas.js` needs the keys `rear_trunk` and `exterior`. `jobs.js` loads both. `rear_floor` is left out on purpose: the app then makes the body faint where it hides a door part.
- `data/parts.js` needs the three new parts from `body/second/data.js`.
- Run `regen_joins.sh`: joints of other jobs still name `lock_pillar`, `lock_trunk_lid`, `lock_trunk_panel`, `pedalFirewall`.
- `door_pillar` stays in one see-through list, because the door file still has it.
- Only together with body/second, clutch-pedal/second, doors version 5, rear-body, exterior, and wiring rebuilt for the new module place.

## Needed from others
- `rear_end_panel`: weld nuts, thread .6, at (x, z) (-3.8, .3) and (4.3, -1.6). The two lock bolts hold on nothing, the holes are 1.3 wide.
- `trunk_lid`: two holes .64 with weld nuts, thread .6, at (-1.35, 313.85, 9.17) and (2.55, 313.85, 9.17), direction (0, -.39, -.92).
- Trunk key: the hole in `rear_bumper_cover` is at about (-21, 324, -14.5), the key cylinder at (-20, 320.3, -13). The slot can't be seen through the hole.
- `trunk_hinges`: arm and base are one object, so the arm stays shut when the lid opens.
- Wiring: ends on the new module plug. The fuse box view is set for the block in `wiring/new-parts`.

## Checked
- `check-data.mjs`: nothing wrong in this job.
- Every check and every step drawn at 1280 x 720, light mode, both doors where they differ, and looked at as contact sheets (`pictures/steps_*.jpg`). End screens too (`pictures/ends_0.jpg`). Checks were drawn with the parts off that are off at that point.
- Test copy of `next/` with body/second, doors and mirrors, rear-body, exterior, clutch-pedal/second, dashboard, gauge cluster and the plugs, relays and fuse box of `wiring/new-parts`. Everything else, such as bay parts, wheels, windbreaker and wire routes, was still old.
- Module: same place as the moved file to the last digit, touches no neighbor.
- Joints: measured at their contact points, all within .3 of both parts except the two trunk lock bolts (.39 to the panel). The striker bar's center is .5 from the claw, because the claw is an open slot round it. A joint's center point in a hole or between several screws is farther away, by the hole's radius or more.
- Overlaps of all lock parts with body, pedals, dashboard, cluster, doors, rear body and exterior: the lock switch reaches .42 into the pull handle. Rods, cable ends and the key cylinder reach up to .17 into the handles they hook into.

## Not checked
Dark mode, phone size, and the finished wiring.

## Fault in the window job
The cup holder screw (`removeDoorTrim` step 6, `fitDoorTrim` step 5) is hidden behind the cup holder. Those steps belong to power windows.

## App fault seen
Opening a job directly after the page loads, before the first view of the car, throws "a is not iterable" in `js/viewer.js`, `sweep()`: `last.from` is missing. The job still shows. It isn't in these files.

Estimates: length of the trunk striker, the lid's pivot, where the cable ends, module place.

## Release cables

`release_cables.py` (run in `model-src`) builds the trunk lever cable, the fuel door cable, the fuel door opener and its nut, writes their joints and, once, cuts what they need: two holes in `top_well_side_left` (rear floor), a hole in `rear_fender` and a catch on `fuel_lid` (exterior).

Way, after the manual's pages 4553 (trunk) and 4560 (fuel door): levers, under the shelf behind them, out of the console, over the floor behind the seats to the driver's side, up behind the rear mat, through the side wall of the soft top well, over the wheelhouse. The trunk cable goes on along the rear panel to the lock, the fuel cable loops into the opener from behind. The drawings give the order and the number of clips; every exact place is an estimate. Under carpet and rear mat the cables lie inside their thickness.
