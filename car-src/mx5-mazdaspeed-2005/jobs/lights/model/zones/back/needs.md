# What the body and other parts must give (cm, car axes)
All hole places were found on the final neighbors (ref/fin, ref/new, ref/second). They are also in anchors.json.

## Holes for grommets
| grommet | part | middle | axis | hole across |
|---|---|---|---|---|
| pwr_floor_grommet | rear_floor | (-21.74, 191.45, -33.38) | (0.00, 0.00, 1.00) | 3.0 |
| pwr_quarter_grommet | rear_quarter_inner_right | (-59.94, 215.90, -18.57) | (0.00, 1.00, 0.00) | 3.2 |
| lamp_quarter_grommet | rear_quarter_inner_left | (60.47, 215.90, -8.83) | (0.00, 1.00, 0.00) | 1.95 |
| lamp_ground_grommet | rear_bulkhead | (-39.06, 232.04, -12.96) | (-0.07, 0.82, -0.57) | 1.88 |
| lamp_lid_grommet | trunk_lid | (-44.62, 274.75, 13.19) | (0.00, -0.13, 0.99) | 1.66 |
pwr_quarter_grommet uses the hole that is already there. The other four are new. trunk_lid: only the inner panel, never the outer skin.

## Clip holes: 0.62 across, 1.1 free behind
| clip | part | hole | normal, towards the clip |
|---|---|---|---|
| pwr_loom_rear_clips 1 | body | (-23.34, 71.46, -55.00) | (0.00, -0.00, -1.00) |
| pwr_loom_rear_clips 2 | rear_floor | (-23.12, 83.40, -55.00) | (-0.00, -0.00, -1.00) |
| pwr_loom_rear_clips 3 | rear_floor | (-20.74, 112.02, -42.85) | (0.00, 0.00, -1.00) |
| pwr_loom_rear_clips 4 | rear_floor | (-20.72, 132.01, -42.85) | (0.00, 0.00, -1.00) |
| pwr_loom_rear_clips 5 | rear_floor | (-20.72, 150.00, -42.85) | (0.00, 0.00, -1.00) |
| pwr_loom_rear_clips 6 | rear_floor | (-20.80, 170.99, -42.90) | (0.00, -0.03, -1.00) |
| pwr_loom_rear_clips 7 | rear_floor | (-36.63, 196.29, -33.30) | (-0.00, 0.00, 1.00) |
| pwr_loom_rear_clips 8 | rear_floor | (-47.01, 195.55, -33.30) | (0.00, 0.00, 1.00) |
| pwr_loom_rear_clips 9 | rear_wheelhouse_right | (-56.80, 226.44, -17.21) | (0.08, 0.27, 0.96) |
| pwr_loom_rear_clips 10 | rear_wheelhouse_right | (-60.99, 243.50, -12.07) | (0.00, -0.03, 1.00) |
| lamp_loom_rear_clips 1 | rear_quarter_inner_left | (61.16, 215.65, -18.11) | (0.00, -1.00, 0.00) |
| lamp_loom_rear_clips 2 | rear_bulkhead | (29.98, 231.80, -18.93) | (0.00, 1.00, 0.00) |
| lamp_loom_rear_clips 3 | rear_bulkhead | (11.99, 231.35, -18.93) | (-0.00, 1.00, 0.00) |
| lamp_loom_rear_clips 4 | rear_bulkhead | (-6.00, 231.80, -18.93) | (0.00, 1.00, 0.00) |
| lamp_loom_rear_clips 5 | rear_bulkhead | (-24.00, 231.80, -18.93) | (0.00, 1.00, 0.00) |
| lamp_loom_rear_clips 6 | rear_wheelhouse_left | (60.85, 253.95, -13.51) | (0.00, 0.29, 0.96) |
| lamp_loom_rear_clips 7 | trunk_opening_frame | (49.41, 276.05, 9.47) | (0.00, -0.13, -0.99) |
| lamp_loom_rear_clips 8 | trunk_opening_frame | (49.58, 285.65, 8.10) | (0.00, -0.14, -0.99) |
| lamp_loom_rear_clips 9 | rear_end_panel | (49.64, 299.25, 1.52) | (-0.54, -0.84, -0.00) |
| lamp_loom_rear_clips 10 | rear_end_panel | (36.91, 307.49, 1.15) | (-0.54, -0.84, 0.00) |
| lamp_loom_rear_clips 11 | rear_end_panel | (23.92, 316.01, -2.03) | (0.00, -1.00, 0.00) |
| lamp_loom_rear_clips 12 | trunk_opening_frame | (-49.41, 276.08, 9.47) | (-0.00, -0.13, -0.99) |
| lamp_loom_rear_clips 13 | trunk_opening_frame | (-49.55, 285.43, 8.13) | (-0.00, -0.14, -0.99) |
| lamp_loom_lid_clips 1 | rear_bulkhead | (-45.95, 249.54, -1.87) | (-1.00, 0.00, 0.00) |
| lamp_loom_lid_clips 2 | trunk_hinges_r | (-41.90, 256.55, 7.81) | (-1.00, -0.00, 0.00) |
| lamp_loom_lid_clips 3 | trunk_lid | (-45.86, 266.01, 13.56) | (-0.39, 0.02, -0.92) |
| lamp_loom_lid_clips 4 | trunk_lid | (-43.71, 292.95, 11.36) | (-0.14, 0.09, 0.99) |
| lamp_loom_lid_clips 5 | trunk_lid | (-30.88, 314.40, 8.99) | (-0.05, 0.39, 0.92) |

## Gearbox
- Reversing switch on the passenger's side: flat seat 2.4 across at (-6.05, 77.5, -44.5), facing -x, with an M14 thread. Remove the hex body with the stub at (7.2, 77, -44).

## Trunk
- rear_wheelhouse_right: hole 0.8 for X-17 at (-53.0, 267.28, -18.2). rear_wheelhouse_left: M6 thread for the relay at (54.28, 267.88, -18.09), axis (-0.1, 0, 0.995).
- rear_bulkhead: two M6 threads for the grounds at (-38.05, 234.5, -9.48) and (-40.75, 234.5, -9.14), axis (0.07, -0.82, 0.568).
- trunk_floor: battery tray, stand, strap, vent hole 1.3 at (-50.3, 299.19) and ground thread M8 at (-57.5, 304.49), as in cabin_points.json.
- rear_end_panel: seat 1.5 x 1.2 for the tail lamp plug at (+-49.58, 299.22, -6.6).
- trunk_lid: openings 4.0 x 1.9 for the plate lights at (+-13, 323.4, 3.2). lock_trunk_trim_fasteners meets both plate lights near (+-12, 322.5, 2.9): move those two fasteners.
- high_brake_lamp: hole 1.7 at (0, 321.2, 7.75).
- lock_trunk_latch: a flat seat for lamp_trunk_switch_body at (-0.2, 312.98, -4.9).
- Trunk trim: leave 1.5 free above the switch branch along the driver's lamp pocket and rear panel.

## Tail lamps
- Cut the socket stubs down to the seats of lamp_tail_sockets, both sides. Until then the sockets run into the lamp.

## Other routes
- Bay: pwr_cable_battery and lamp_reverse_feed_e go on from (-23.6, 60, -51.2) and (-23.0, 60, -50.25). My cover starts exactly there.
- Cabin: right belt retractor stays clear of the cable at x -57, y 200, z -25 (radius 0.9).
- The plug wire_x07_rear stays as in ref/w4; it is not in zone_back.blend.
