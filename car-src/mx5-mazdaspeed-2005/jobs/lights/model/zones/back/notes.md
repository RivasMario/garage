# Back wiring: notes
Build: x_battery_parts.py, x_rear_parts.py, x_back_routes.py, x_back.py, x_zone.py. Checks: chk.py (bends, strands), chk2.py (overlaps), lid.py (opening the lid). Total: 88 424 triangles, 59 objects.

## From the manual
- Battery: two covers in a row, posts along the outer edge, + in front, rod, tray and vent hose (560093114, 559841695).
- Plugs: cavity order, wire colors and lock side from the connector drawings.
- Reversing switch: on the passenger's side of the gearbox, beside the bracket (224543665). It was on the driver's side before.
- Wire colors and ends: power.json and lights.json.

## Estimates
- Exact course of all wires, clip places, hole places, tape and tube.
- Battery case 16.4 high instead of 20.4, so it stays below the lamp pocket of rear_end_panel.
- Battery cable: under the floor and through the tunnel, up behind the seats, through the passenger's belt pocket.
- Lid wires: loop at the passenger's hinge, 23 long between the two clips; the straight distance is at most 14.3 with the lid open. The hinge pin was estimated at y 249.6, z 3.3.
- Third brake light, plate lights, relay, trunk switch, ground bolts: exact places and shapes.

## Contradictions
- The X-17 drawing also shows a black wire that lights.json doesn't have. Left out.

## Faults left
- pwr_ground_battery bends at radius 2.9; 3.5 would be right.
- With the lid open about 20 to 60 degrees, the lid wires pass rear_deck and rear_bulkhead with almost no gap (-0.04 to 0.2).
- lamp_loom_rear passes the fuel filler pipe with a gap of 0.8, not 2, and a tail lamp lead with 0.03.
- Near the plate relay a few wires show through the tape.

## Old objects that go
- a/: all battery parts (pwr_battery*, pwr_ground_battery_bolt). c/: all rear parts (lamp_tail_*, lamp_high_brake_*, lamp_plate_*, lamp_x17_*, lamp_reverse_switch*, lamp_ground_rear*, lamp_trunk_switch, lamp_trunk_switch_plug).
- The switch is now lamp_trunk_switch_body; lamp_trunk_switch is the wire.
- Stand-ins speaker_deck, lock_trunk_panel, lock_trunk_lid, lock_pillar (see ref/new/README.md).

## What the app should say
| part | text |
|---|---|
| lamp_ground_grommet | Rubber ring that protects the ground wires where they go through the wall. |
| lamp_ground_rear | Where the black wires of the rear lights are joined to the body. |
| lamp_ground_rear_bolts | Bolt the rear ground wires to the body. |
| lamp_high_brake_plug | Plug on the third brake light. |
| lamp_high_brake_socket | Holds the bulb of the third brake light. |
| lamp_lid_grommet | Rubber ring that protects the wires where they go into the trunk lid. |
| lamp_loom_lid | Tape around the wires that go into the trunk lid; the loop lets the lid open. |
| lamp_loom_lid_clips | Hold the wires along the trunk hinge and in the lid. |
| lamp_loom_rear | Tape that holds the wires of the rear lights together. |
| lamp_loom_rear_clips | Hold the rear light wires to the body. |
| lamp_plate_feed_r | Brings fused power to the plate light relay. |
| lamp_plate_light | Lights up the license plate, and the trunk when the lid is open. |
| lamp_plate_light_r | Lights up the license plate, and the trunk when the lid is open. |
| lamp_plate_plug | Plug on the license plate light. |
| lamp_plate_plug_r | Plug on the license plate light. |
| lamp_plate_power | Carries power from the relay to the two license plate lights. |
| lamp_plate_relay | Relay that turns on the plate lights with the tail lights, or when the trunk is open. |
| lamp_plate_relay_bracket | Holds that relay in the trunk. |
| lamp_plate_relay_bracket_bolt | Bolt that holds the relay in the trunk. |
| lamp_plate_relay_plug | Plug on that relay. |
| lamp_plate_socket | Holds the bulb of the license plate light. |
| lamp_plate_socket_r | Holds the bulb of the license plate light. |
| lamp_quarter_grommet | Rubber ring that protects the light wires where they go into the trunk. |
| lamp_rear_ground_left | Joins the driver's side tail lamp to the metal body. |
| lamp_rear_ground_right | Joins the passenger's side tail lamp and the lights in the trunk lid to the metal body. |
| lamp_reverse_e | Carries power from the reverse light switch to the plug in the trunk. |
| lamp_reverse_feed_e | Brings power to the reverse light switch. |
| lamp_reverse_r | Carries power from that plug to the two reverse lights. |
| lamp_reverse_switch | Switch in the gearbox: turns on the white lights when you pick reverse. |
| lamp_reverse_switch_plug | Plug on the reverse light switch. |
| lamp_stop_r | Feeds the brake lights, also the third one in the trunk lid. |
| lamp_tail_plug | Plug that feeds the tail lamp. |
| lamp_tail_plug_r | Plug that feeds the tail lamp. |
| lamp_tail_r | Feeds the tail lights and tells the plate light relay that the lights are on. |
| lamp_tail_sockets | Hold the bulbs in the tail lamp: brake and tail, turn signal, reverse. |
| lamp_tail_sockets_r | Hold the bulbs in the tail lamp: brake and tail, turn signal, reverse. |
| lamp_trunk_switch | Tells the relay that the trunk is open. |
| lamp_trunk_switch_body | Switch on the trunk latch: tells the light that the trunk is open. |
| lamp_trunk_switch_ground | Joins the trunk light switch to the metal body. |
| lamp_trunk_switch_plug | Plug on the trunk light switch. |
| lamp_turn_rear_left | Feeds the rear turn signal on the driver's side. |
| lamp_turn_rear_right | Feeds the rear turn signal on the passenger's side. |
| lamp_x17_e | Plug where the reverse light wire goes from the engine wiring to the rear wiring. |
| lamp_x17_rear | Plug where the reverse light wire goes from the engine wiring to the rear wiring. |
| pwr_battery | Stores power to start the car; it sits in the trunk. |
| pwr_battery_clamp | Rod that keeps the battery from moving. |
| pwr_battery_clamp_bolt | Tightens the rod over the battery. |
| pwr_battery_minus | Joins the ground cable to the battery's minus post. |
| pwr_battery_mounts | Two metal brackets that the hold-down is fixed to. |
| pwr_battery_plus | Joins the power cable to the battery's plus post. |
| pwr_battery_tray | Holds the battery in place on the trunk floor. |
| pwr_battery_vent | Leads battery gas out of the trunk. |
| pwr_cable_battery | Thick cable that carries battery power from the trunk to the front of the car. |
| pwr_floor_grommet | Rubber ring that protects the cable and keeps water out where it comes up through the floor. |
| pwr_ground_battery | Joins the battery's minus side to the metal body, which is the way back for all current. |
| pwr_ground_battery_bolt | Joins the battery's minus side to the metal body. |
| pwr_loom_rear | Cover that protects the battery cable on its way to the trunk. |
| pwr_loom_rear_clips | Hold the battery cable to the body. |
| pwr_quarter_grommet | Rubber ring that protects the cable where it goes into the trunk. |


## Last refit (ref/w4, ref/cabin)
- X-07 rear half on the outer face of the side wall; wires pass the hole below the belt retractor beside theirs (A0, A1), rise behind the retractor (A2 to AQ0) to lamp_quarter_grommet at (60.47, 215.90, -8.83). Clip 1 of lamp_loom_rear_clips is now on the rear wall of the pocket.
- Battery cable lies on the carpet behind the seats; it needs a hole in trim_carpet and an opening in trim_quarter_r.
