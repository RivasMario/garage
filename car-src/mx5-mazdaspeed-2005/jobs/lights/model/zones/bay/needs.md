# What the body and other parts must give (cm, final car axes)
Measured on ref/second/body.blend and ref/fin/parts moved to their final places.

## Clip holes the body has not made: 0.62 across, sheet 0.1 to 0.3, 1.1 free behind
The body has only the X-08 hole and the two rail holes (joints power.*). These are still missing:
| clip | part | hole | direction into the metal |
|---|---|---|---|
| lamp_loom_clips 1 | inner_fender_right | (-64.36, 41.09, -17.94) | (-1, 0, 0) |
| lamp_loom_clips 2 | inner_fender_right | (-64.00, 19.00, -12.80) | (-1, 0, 0) |
| lamp_loom_clips 3 | inner_fender_right | (-64.00, 8.12, -14.08) | (-1, 0, 0) |
| lamp_loom_clips 4 | inner_fender_right | (-63.58, -5.05, -19.11) | (-1, 0, 0) |
| lamp_loom_clips 5 | frame_rail_right | (-46.40, -27.98, -26.65) | (1, 0, 0) |
| lamp_loom_clips 6 | inner_fender_left | (62.75, 38.88, -8.99) | (-1, 0, 0) |
| lamp_loom_clips 7 | inner_fender_left | (62.75, 30.97, -6.84) | (-1, 0, 0) |
| lamp_loom_clips 8 | inner_fender_left | (62.75, 18.98, -5.85) | (-1, 0, 0) |
| lamp_loom_clips 9 | inner_fender_left | (61.30, 2.00, -15.75) | (1, 0, 0) |
| lamp_loom_clips 10 | inner_fender_left | (60.96, -9.11, -15.95) | (1, 0, 0) |
| lamp_loom_clips 11 | frame_rail_left | (46.40, -28.04, -26.44) | (-1, 0, 0) |
| pwr_loom_clips 1 | body | (-49.58, 53.05, -18.95) | (0, 1, 0) |
| pwr_loom_clips 2 | body | (-39.38, 52.60, -20.51) | (0, 1, 0) |
| pwr_loom_clips 3 | intake_manifold | (-23.71, 24.92, -24.19) | (0, 0, 1) |
| pwr_loom_clips 4 | body | (-24.94, 55.03, -39.71) | (0, 0.8562, 0.5168) |
| pwr_loom_clips 5 | body | (-23.68, 59.90, -47.77) | (0, 0.8562, 0.5168) |

pwr_loom_clips 3 sits in a small boss under the intake manifold. pwr_loom_clips 1 and 2 stand in pressed fields of the firewall.

## Missing hole in inner_fender_left
Middle (61.38, 8.60, -12.59), 2.22 across, for lamp_fender_grommet. The tube comes in slanting, direction (-0.75, -0.59, -0.30). body.blend is closed there; joint body.front_harness_left (61.3, 9.0, -12.5) was for the old harness.

## Good as built
Both firewall holes, strut tower stud, shelf thread, ground threads, X-08 hole, fog plug holes.

## Leads of other parts: where they must end now
- fan_harness: on our tape at middle (-53.77, -17.06, -22.45), radius 0.9; come from the engine side, along (0.41, -0.85, -0.19).
- abs_harness: from the ABS unit's plug by (-52.3, 35.9, -7.3), (-52.8, 35.5, -11), (-53.8, 35.5, -15.5), (-56, 36.5, -19) to our trunk, middle (-60.70, 37.97, -17.81), radius 1.26. This way is 1.4 clear of everything. Today it runs 0.5 into X-08 and 0.6 into the TNS relay plug.
- xenon_ballast_lead: on our tube at middle (59.48, 0.59, -16.29), radius 0.7, along (0, -0.97, -0.25). Now it ends 2.3 below.
- xenon_igniter leads and headlamp_relay_harness: end on their own parts, no change from us. The driver's low beam plug sits on lamp_low_input on headlamp_relay_harness.

## Parts that must move or be rebuilt
- crankcase_breather_pipe: runs 1.05 into the starter's solenoid, 0.98 into the plug, 0.4 into the boot. The pipe crosses the solenoid itself, so turning boot or plug doesn't free it. It must pass in front of y 25.2 between x -10 and -19, or round the solenoid (axis x -14.9, z -30.35, radius 2.65, y 28.5 to 38).
- xenon_bracket: its flange must lie on the new wall x 62.5, on the bay side. The first shape is 0.64 into our tube at (65.0, 15.1, -7.6). Behind the wall keep 1.2 at most for bolt ends at y 19.8 and 29.2, z -7.
- vtcs_switch_hose: still at its first place, 0.47 into our tape at (-61.4, 25.8, -11.7). It must follow vtcs_switch, which moves by (5, -5, 5). boost_sensor_solenoid_hose the same.
- pedal_harness: its old grommet and tubes sit in our driver's grommet (65.6, 54, -7.6). r2.
- air_pipe_3: I kept clear of it moved by (-3.8, -0.5, 3.9): 0.12 gap at (59.2, -9.4, -15.9). Its lower end stays on air_hose_5 and must be reshaped; keep it inside x 58.
- Gearbox: starter opening as in a/needs.md.
- alternator: a longer B stud, to y 9.75.

## Hand-over (unchanged)
- r3: pwr_cable_battery (-23.6, 60, -51.2), lamp_reverse_feed_e (-23.0, 60, -50.25), direction into the bay (0, -0.62, 0.78).
- r2: slots of cross.json, straight along y at y 54.
