# Spare wheel, jack, lug wrench and trunk mat (job "Flat tire")
File key `spare`, `model/spare.glb.txt`. App data in `data/spare/`.

**Build:** `python3 model/x_spare_wheel.py`, `model/x_spare_tools.py`, `model/assemble.py` (mat, chocks, merges to `work/x_spare.blend`), `model/joints.py` (writes `anchors.json`, `kinds.json` and `data/spare/poses.js`), then copy `work/x_spare.blend` here and run `./b.sh model/export_area.py -- spare`.

**Stowed in the trunk:** `spare_wheel/_tire/_valve/_hold_down`, `spare_jack`, `spare_jack_wing_bolt`, `spare_jack_bracket` (welded to the floor), `spare_jack_handle`, `spare_lug_wrench`, `spare_trunk_mat`. `spare_hold_wrench` is the wrench on the hold-down bolt.
**In use, hidden until a step fits them:** `spare_mounted_front/_rear` with tire and valve, `lug_wrench_front/_rear`, `sill_jack_front/_rear_*` and `diagonal_chocks_front/_rear`, each with `_r` for the passenger's side. The chocks stand at the wheel on the *other* side, so without `_r` they are on the passenger's side.

- The spare wheel is thinner at the hub than the stock wheel, so the lug nuts and wrench sit 0.4 cm further in: `deeper` in `data/spare/procedures.js`.
- Jack poses (`model/poses.json`): `low` slides in, `home` touches the sill, `up` lifts 11 cm. The car stays still and the ground moves. Turning the handle isn't shown.
- `trunkMat` covers the battery too. Jobs in the trunk use `removeTrunkMat` and `fitTrunkMat`.

**From the owner's manual:** order of the work, jacking points, limits and pressure of the spare, how jack and wheel are held. **Measured on the car:** place of the spare, jack and trunk floor, within about 2 cm.
**Estimates:** size on the spare tire, wing bolt and bracket details, underside of the jack, shape and place of the lug wrench, hold-down bolt, valve, shape of the mat.
