# Cabin zone: notes
Run: `python3 nbs.py`, `python3 w/theirs.py` (stand-in of the clutch switch's cable), `python3 x_cabin_parts.py`, `python3 x_cabin_routes.py 330`, `python3 x_cabin.py`. The engine computer comes from `src/x_pcm.py`. Parts move in PLACES, wires in NODE. Checks: `chk.py`, `hit.py w/mine.pkl`, `pedals.py`, `w/gap.py`.
The holes of the ignition switch plug are in the line X03 in x_cabin_parts.py. The audio harness is the real one, ref/w4/x_wiring.blend.
Result: zone_cabin.blend, 73 objects, 109494 triangles (parts 45 502).

## From the manual
Ends, colors and cavities of all wires, computer in the driver's footwell below the fuse box, X-04 and flasher behind the dash, fog relay under the dash on the driver's side.
## Estimates
- Exact course of the harness, number and place of clips, all wire thicknesses, size of parts.
- pwr_pcm is 8.6 wide instead of 11: the wider case was hit by the pressed clutch pedal.
- New holders for X-04, flasher and fog relay, all three bolted to the crossbar tube at its driver's end. The dash bracket has no room any more.
- Which of the two dash openings holds the fog switch.

## Changed for the final audio harness
- Bundle to the interior fuse box goes outboard of theirs, between it and the pillar (nodes O1, O2). The driver's grommet branch goes under the end plate of the crossbar tube (GB, GA).
- Sill loom at x 63.75. Ground branch at x 22. Passenger's grommet: all our strands below theirs (cross.json).
- These replace the older places below.

## Changed against r2
- Object names: all the same, none new, none gone. Joints of the flasher and fog relay holders now have `dash_crossbar` as `a` instead of `wire_dash_bracket`.
- Flasher moved to (52.9, 89.3, -6), fog relay to (61.9, 89.5, -10), both behind the tube. X-04 stays.
- Brake light wires and the ground of the light lever now go up in front of the tube at x 43 into the front harness, no longer under it.
- Ground wires: down in front of the tube at x 20 to the joint connector. Hazard ground: along the top of the tube to x 50.
- Sill loom at x 65.06, z -46.75, inboard of the audio harness, five clips of its own.
- The clip at (69.3, 69, -35.5) is gone: the pillar has a pressed recess there (sheet at x 69.65). The one at (69.3, 75, -44) is gone too. Clip to clip from the pillar (y 74.5, z -16) to the sill (y 86) is therefore about 40 cm; the fuse block's wires hold the loom between.
- The long stem at (63.7, 96, -10.2) went from 3.4 to 1.2: the loom now passes near the wall, clip at (63.7, 94.67, -10.96).
- Clip places come from a ray onto the real sheet, which also checks for holes and edges within .55.

## Old objects that go
`pedal_harness` except the cable of the clutch switch, which stays with the pedals.

## Checked
- Pedals pressed 0 to 28 degrees: no contact with any part or loom here.
- No loom cuts a neighbour. Loom to the final audio harness: .15 or more, single wires .08 or more.
- pwr_interlock_plug, lamp_brake_switch_plug and pwr_pcm sit on the joints of ref/fin/pedals2 and second/anchors.json; those places did not move.
## Gaps under .2 and faults left
- Loom to dash_upper .07 at (42.8, 81.9, -4.8), to pwr_x04_f .08, to pedal_carpet .09 at (63.9, 83.9, -46.8), to cluster_plug_2 .13, to sill_left .10 (lies on it), to wire_relay_bracket .19.
- Loom to the clutch switch's cable .16 with the cable at x 64.45; needs.md asks for x 64.3.
- Against the final audio harness: lamp_fog_switch_f touches a strand of wire_f_rear_signal at (50.0, 81.9, -12.3), lamp_hazard_ground the barrel of wire_ground_dash.
- pwr_pcm, its bracket and bolts against pedal_carpet (cut-out needed).
- lamp_fog_switch in dash_lower until the opening is cut. lamp_brake_switch_plug in the old plug body of pedal_brake_switch, pwr_interlock_plug in pedal_interlock_switch, lamp_column_socket's cable in cluster_column's cover (32 to 38, 95 to 97, -13.6 to -11).
- Wires in one bundle: up to .03 into each other, inside the tape.
- Bends tighter than 4 x od near plugs and splices (list in w/chk.txt; tightest lamp_turn_sign about .6 instead of 1.0, lamp_hazard_ground .7 instead of 1.0, lamp_tail_f .7 instead of 1.1, lamp_fog_feed .8 instead of 1.4).

## Contradictions (json not changed)
- power.json / lights.json: cluster connector 3 of the manual is the model's cluster_plug_2.
- JC-02 has only two free cavities for us: the flasher's ground joins lamp_switch_ground by a splice.
- The fog switch has two more wires on the car (lighting, R/B and GY/R); they are not in lights.json.

## What the app should say
| part | text |
|---|---|
| pwr_pcm | Engine computer: runs the engine and tells the alternator how much to charge. |
| pwr_pcm_plug | The three plugs that join the engine computer to the wiring. |
| pwr_pcm_bracket, pwr_pcm_fasteners | Hold the engine computer to the firewall. |
| pwr_x04_f, pwr_x04_em | Plug between the front wiring and the engine computer's wiring. |
| pwr_x04_bracket, pwr_x04_bracket_bolt | Hold that plug on the dash crossbar. |
| pwr_interlock_plug | Plug on the clutch switch: the starter only gets its signal with the clutch pedal pressed. |
| lamp_brake_switch_plug | Plug on the brake pedal switch that turns on the brake lights. |
| lamp_column_plug, lamp_column_socket | Plug and short lead of the light and turn signal lever. |
| lamp_flasher | Turn signal relay: makes the turn signals and hazard lights blink. |
| lamp_flasher_plug | Plug that joins the turn signal relay to the wiring. |
| lamp_flasher_bracket, lamp_flasher_bracket_bolt | Hold the turn signal relay on the dash crossbar. |
| lamp_hazard_plug | Plug on the hazard light button. |
| lamp_fog_relay | Switches the power for the fog lights. |
| lamp_fog_relay_plug | Plug that joins the fog light relay to the wiring. |
| lamp_fog_relay_bracket, lamp_fog_relay_bracket_bolt | Hold the fog light relay on the dash crossbar. |
| lamp_fog_switch | Fog light switch: turns on the front fog lights, only with the low beams on. |
| lamp_fog_switch_plug | Plug that joins the fog light switch to the wiring. |
| lamp_loom_cabin, pwr_loom_cabin | Tape round the wires for starting, charging and lights. |
| lamp_loom_dash | Tape round the wires to the hazard button and the fog light switch. |
| lamp_loom_cabin_clips, lamp_loom_dash_clips | Clips that hold the wires to the car. |
| pwr_start_key | Carries 12 volts from the ignition switch while you hold the key at START. |
| pwr_start_f | Takes the start signal on to the starter once the clutch is pressed. |
| pwr_start_sense | Tells the car through a small fuse that the engine is being started. |
| pwr_start_cluster | Lights the brake warning lamp while you start, to show the bulb works. |
| pwr_alt_control_f, pwr_alt_control_em | The engine computer controls the alternator through these wires. |
| pwr_charge_lamp_f, pwr_charge_lamp_em | The engine computer turns on the battery warning lamp through this wire. |
| lamp_head_switch | The light lever switches the headlight relay through this wire. |
| lamp_head_power | Power for the headlights, from the relay to the fuses. |
| lamp_head_left, lamp_head_right | Power from the fuse to the headlight on that side. |
| lamp_high_return | High beam: the lever joins this wire to ground and the high beams light. |
| lamp_high_sign_feed, lamp_high_sign_return | Light the blue high beam sign in the gauges. |
| lamp_switch_ground | Ground for the light lever. |
| lamp_tns_switch | The light lever switches the parking light relay through this wire. |
| lamp_tail_power | Power from the parking light relay to the tail light fuse. |
| lamp_park_left, lamp_park_right | Power for the front parking light on that side. |
| lamp_tail_f | Power for the tail lights, along the driver's sill to the rear. |
| lamp_plate_feed_f | Power for the license plate and trunk light, to the rear. |
| lamp_turn_key | Power from the ignition switch to the fuses that work with the key on. |
| lamp_turn_feed | Power from the turn signal fuse to the lever. |
| lamp_turn_switch | Tells the turn signal relay which side you picked. |
| lamp_hazard_feed | Power for the hazard lights: works with the key out. |
| lamp_hazard_switch_f, lamp_hazard_switch_i | Tell the turn signal relay that the hazard button is pressed. |
| lamp_hazard_ground | Ground for the hazard button. |
| lamp_flasher_ground | Ground for the turn signal relay. |
| lamp_turn_left, lamp_turn_right | Blinking power to the front turn signal on that side. |
| lamp_turn_sign | Blinks the green arrows in the gauges. |
| lamp_turn_rear_f | Blinking power to the rear turn signals. |
| lamp_stop_feed | Power to the brake light switch, always on. |
| lamp_stop_f | Power to the brake lights while you press the pedal. |
| lamp_reverse_feed_f | Power to the reverse light switch in the gearbox. |
| lamp_fog_feed | Power to the fog light relay, from the parking light power. |
| lamp_fog_coil | Lets the fog light relay work only with the headlights on. |
| lamp_fog_switch_f, lamp_fog_switch_i | Join the fog light switch to its relay and to the light lever. |
| lamp_fog_power | Power from the fog light relay to its fuse. |
| lamp_fog_left, lamp_fog_right | Power from the fuse to the fog light on that side. |
| lamp_ground_link | Joins the ground points of the front lights and the cabin. |


## Last refit (wiring for seats and trim, ref/w4; ref/cabin). Replaces older lines above where they differ
- Bundle to the interior fuse box goes over the top edge of trim_front_side and round the front of the finished harness (O1, O2, HPa to HP3).
- Final course from the sill to the trunk: ../shift5.py, run last; it replaces the places below. Sill: five wires flat (FIX) on the carpet edge, z -46.6, under the scuff plate; no sill clips. Behind the quarter trim (S7 to S9b), pillar hole beside theirs (S10, S11), X-07 on the outer face of the side wall.
- X-06: node X6 in front of the plug, H0 below their mirror wires.
- lamp_hazard_ground lies outside against its barrel. lamp_fog_switch_f still meets wire_f_rear_signal.
- Depths and gaps: ../depth.py, list in the lights README.