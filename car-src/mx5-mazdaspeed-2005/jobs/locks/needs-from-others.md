# Needs from others
**App (rebuild thread).** Nothing left. `files` names `door` and `locks`. Add `pedals` when that model is merged.

**Door (power-windows).** Settled.
- Uses `closeWindow`, `removeDoorTrim`, `fitDoorTrim`, `removeDoorScreen`, `fitDoorScreen`, `removeRearGuide`, `fitRearGuide`.
- `removeDoorTrim` takes `lock_switch` off with the trim, `fitDoorTrim` fits it again.
- See-through part ids are in `shell` and `doorCover` at the top of `checks.js`, `shell` in `procedures.js` and `seeThrough` in `jobs.js`. `door_weatherstrip` is among them: drop it if that part gets another id.
- Wiring boot at the hinge, if modeled: the job looks there.

**Pedals (clutch-pedal).** Settled: the welded nut in `pedal_firewall` is at (40.5, 57.4, -16.7), seat at y 58.04. The module, bracket and plug moved there: 6.5 cm toward the center, 0.63 cm rearward. The module hangs on the firewall, so it doesn't move with the dash.
