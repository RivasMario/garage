# Cabin zone: needs from others
cm, final car axes (x driver side, y rearward, z up).

## Dash (x_dash.blend)
**dash_lower, fog light switch**: use the OUTER one of the two openings already in the face. d/needs.md's place (59.95, 107, -7.4) is no longer valid.
- Middle on the front face (61.288, 105.505, -8.052). Out of the panel (.1504, .988, -.0352). Width along (.9886, -.1503, .0054), height along (0, .0356, .9994).
- Take out what stands in that opening: rim, back plate, two blank keys (x 59.06 to 63.53, z -9.7 to -6.4).
- Pocket 4.5 wide x 2.45 high, corners .30, .30 deep. Through hole in its floor 4.15 x 2.10, corners .22. Sheet there exactly .30 thick (tabs snap behind it).
- Free behind: 4.2 x 2.6 x 5.7 deep from the face, plus 3 for the wires.
- The other opening stays as it is (dimmer).

**wire_dash_bracket**: nothing. Drop the two threads asked for earlier; our holders no longer hang there.
**dash_crossbar**: three threads .5 in the tube:
- X-04 holder (58.4, 84.78, -7.54) and flasher holder (52.9, 84.78, -7.54), both 40 degrees forward of the top, outward direction (0, -.643, .766).
- Fog relay holder (58.7, 87.9, -9), outward direction (0, 1, 0).
**dash_hazard_switch**: socket for lamp_hazard_plug, plug middle (0, 109.729, 2.913).

## Clip holes, diameter .62 (all replaced; every place measured on the real sheet)
| in | place | stem comes from |
|---|---|---|
| dash_crossbar | (-46.95, 84.69, -7.72) | (-0.00, -0.71, 0.70) |
| dash_crossbar | (-26.97, 84.68, -7.73) | (-0.00, -0.72, 0.69) |
| dash_crossbar | (-9.53, 84.67, -7.74) | (-0.00, -0.73, 0.69) |
| dash_crossbar | (13.02, 84.70, -7.70) | (-0.00, -0.71, 0.71) |
| dash_crossbar | (26.52, 84.71, -7.70) | (-0.00, -0.70, 0.71) |
| dash_crossbar | (45.51, 84.72, -7.69) | (-0.00, -0.70, 0.71) |
| dash_crossbar | (56.61, 86.25, -10.83) | (-0.00, 0.13, -0.99) |
| dash_crossbar | (47.42, 86.42, -10.79) | (-0.00, 0.23, -0.97) |
| dash_crossbar | (20.28, 84.60, -10.20) | (-0.00, -0.76, -0.65) |
| front_pillar_left | (69.30, 74.50, -16.11) | (-1.00, 0.00, 0.00) |
| front_pillar_left | (69.30, 64.36, -6.64) | (-1.00, 0.00, 0.00) |
| dash_lower | (48.54, 86.11, -3.60) | (-0.00, 0.00, 1.00) |
| dash_crossbar | (-39.96, 85.69, -7.18) | (-0.00, -0.17, 0.99) |
| dash_crossbar | (-19.96, 85.70, -7.18) | (-0.00, -0.16, 0.99) |
| dash_crossbar | (9.07, 85.73, -7.17) | (-0.00, -0.15, 0.99) |
| dash_crossbar | (24.09, 85.78, -7.16) | (-0.00, -0.12, 0.99) |
| dash_crossbar | (38.10, 85.83, -7.15) | (-0.00, -0.09, 1.00) |
| dash_center_frame | (-0.88, 99.74, -0.01) | (0.00, 0.21, 0.98) |
| dash_lower | (63.70, 94.67, -10.96) | (-1.00, 0.00, -0.00) |

## Driver's grommet (65.6, 54, -7.6): shared with the cable of the clutch switch
Our six strands keep their slots of cross.json: with tape they reach x 65.0 to 66.2, z -8.2 to -7.0. The cable (.72) does not fit beside them in the 1.7 hole.
- **Pedals**: the cable goes through at (64.3, 54, -7.6), straight along y from y 50 to 60, then below our interlock branch (between z -7.2 and -5.7 at x 63 to 59) and over the pedal bracket to clip 8 (54.6, 66.35, -7.45). Remove from pedal_harness all other branches, its own driver's grommet, and the joints harness.interlock, footwell.harness.interlock and footwell.harness.brake_switch.
- **Body**: the hole becomes 2.8 across, middle (65.2, 54, -7.6), instead of 1.7. It ends at x 66.6, 2.7 from the front pillar.
- **Bay (lamp_firewall_grommet)**: seat 2.8, middle (65.2, 54, -7.6), with two bores: ours at x 65.6, the cable's (.72) at x 64.3. The cable's bay half needs a way on in front of y 50.

## Body, pedals
- pwr_pcm uses the threads body.pcm.1 to 3 as they are.
- pedal_carpet: cut away at the firewall round the computer and its bracket, x 52 to 67.5, z -36 to -21.
- brake_booster and clutch_master_cylinder in ref/fin/parts still stand at their first places; the new wall joints put them elsewhere. Moved by (-8.1, 0, +7.6) the booster is clear of our computer bracket.
- pedal_brake_switch: remove its molded-on plug body and give it blades; lamp_brake_switch_plug takes that place. Same small thing at pedal_interlock_switch (socket for the plug at (61.74, 58.35, -6.7)).

## Connectors (audio wiring)
- wire_ground_joint (ground 2, JC-02): widen the free holes at (20.0, 89.9, -15.9) for lamp_switch_ground and (20.5, 89.9, -15.9) for lamp_ground_link to 0.34.
- wire_ground_dash: second wire in the barrel at (49.67, 88.17, -10.5), outside against the barrel; a barrel of about .7 would hold both.
- cluster_plug_1, cluster_plug_2: take away the modeled stub wires where ours go in. cluster_switch: opening for the cable of lamp_column_socket.
- wire_relay_bracket: one of its three dummy relays may go, lamp_fog_relay is the real one.
- wire_f_rear_signal: a strand passes right in front of the hole of lamp_fog_switch_f in wire_x05_f, at (50.0, 81.9, -12.3).
- cluster_harness passes the shelf at y 88.5, not through its opening at y 91.

## Bay and back routers
- At y 54 our halves of the grommet wires start in the cross.json slots (new ones, below the finished supply harness). Same object names as the bay halves: join them when merging.
- X-07: only wire_x07_f is ours.


## Seats and trim (new)
The row for trim_front_side is in the table of the lights README. Carpet, scuff plate, quarter trim and pillar hole on the driver's side are solved.
