# Roll bar (file key `rollbar`)
Hard Dog M2 Sport, double diagonals, black, with its plates, bolts, back-up plates, padding, and the stock parts it changes: quarter trims cut in two, belt guides turned to the bar, belts, notched rear end mat, notched fuel tank cover. 40 objects.

## Build
    ./b.sh jobs/rollbar/model/x_rollbar.py          # -> jobs/rollbar/x_rollbar.blend, copy it to work/ for the export
    python3 jobs/rollbar/model/mkanchors.py         # -> anchors.json
    ./b.sh model/export_area.py -- rollbar rear_floor,rear_trunk 32
All places and sizes are in `model/place.py`, and nowhere else. The changed stock parts are cut out of the stock ones in `x_interior.blend` and `x_rear_floor.blend`, so they follow when those change: rebuild after that.
To check it, copy this folder out of `jobs/` first and pass it with `--add`. Inside `jobs/` its objects are read twice.

## From the maker
Tube 1.5 x .120 in, plates 3/16 in, 19 in from the shelf to the top, which bolts go where and how many, the order of work, the torques.

## Estimates, to look at on the car
- Height: top of the tube at z 40.0, +-1.5 cm. That is 19 in above the metal shelf behind the seats, whose height was measured on the car with sticks of known length (z -7 to -9 at y 212 to 220). The shelf in this model lies at z -14.4, about 6 too low, so the bar measures more than 19 in from it here: don't read the bar's height off the model. The feet stay on the model's shelf, so the legs are drawn that much too long. Raising the shelf would also move the rear bulkhead, the side panels, the tank cover, the clips of the wiring, the lock cables, the rear mat and the bar's own feet and trims.
- Soft top closed: about 2.5 cm between the padding and the top in this model. Not checked on the car.
- Fore and aft place, y 198 +-3 cm. It follows from the bolts of the belt tower and the reel. The maker's drawing gives 26 1/2 in from the windshield to the bar, which fits y 198 to 202.
- Width, bends and slope of the legs, outline of the plates, hole places in the plates: drawn after pictures of the bar.
- The inner edge of the front plate is set back where the rear wiring comes through the panel. The panel's opening is itself an estimate.
- Length of the spacer under the upper plate, 2.2 cm. It fills the gap between the plate and the top of the belt tower in this model. The maker's figure 2 draws it longer, but not to scale.
- Cuts in the trims, the mat and the tank cover, padding length, bent corners of the back-up plates.
- The stock seat, leaned back 25 degrees as it stands in the model, goes into the bar with its headrest. With the back 10 degrees more upright the headrest just reaches the padding, and the seat slides as before. The maker says the same: full seat travel, and the headrest may touch the bar in cars from 2001 on.

## Known touches
Up to .13 cm between the cut trims, scuff plate and carpet; rear nuts and the wheel arch .12; door weatherstrip and trim .62, as with the uncut trim.
