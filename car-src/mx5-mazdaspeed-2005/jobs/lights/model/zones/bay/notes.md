# Bay zone (f1): starting, charging and light wiring in front of y 54, final neighbours
zone_bay.blend: 82 objects, 127 368 triangles, 221 joints.
Build: dumpnb.py -> nbs.py -> x_power_parts.py, x_lamp_bay.py -> nbs2.py -> x_bay_routes.py -> x_bay.py -> merge.py; pictures pics.py; checks chk.py, gaps.py, w/check_b.py. Places: PLACES on top of the two parts scripts, NODE on top of x_bay_routes.py.
Joints the body already has keep its ids (power.*), with our object names in them.

## Important: ref/fin/parts is not at final places
Fuse box, ABS unit, brakes, xenon, reservoirs, washer tank, radiator, fans, brackets and valves there still stand at their first place (fuse_box.blend, xenon.blend and headlamps.blend are the same files as in ref/). Only the headlamps are final. nbs.py moves the rest by scan_places.json and by the difference between on_body.json and second/anchors.json. Hoses and pipes that hang on them don't exist at final places, so gaps to those are not checked.

## Changed for the final audio harness
- Its three supply wires stand in the middle of the fuse box outlet. Our two thick cables leave in front of them, our three feeds on the outer side. The engine harness from X-08 passes over them.
- Passenger's grommet: sleeve 1.55 in radius, ours in the lower half (cross.json).
- Tight bends there: lamp_head_feed_e 0.87 (1.68), lamp_tns_feed_e 1.09 (1.44).

## Changed against a, b, r1
- Relay bracket: arm goes over the raised rim of the strut tower to the stud at (-54.65, 21.29, -13.6).
- Ground connectors point outboard, 5.6 long instead of 6.9.
- Alternator ring turned to (-0.94, 0, 0.34): 0.72 clear of throttle_body_hose_out.
- Starter boot turned outboard, so the cables leave in one easy bend.
- Starter's rear cover 0.24 smaller in radius: the new engine mount was 0.17 into it.
- Passenger's trunk runs over the top of the wheel house (z -14.1 at y 17.6); the real sheet metal bulges in there.
- X-08 branch leaves the trunk behind the connector and turns round in front of it.
- Meshes lighter to meet the triangle limit.

## From the manual / estimates
As in a/notes.md, b/notes.md and r1/notes.md. Also estimates: ways of the ground connectors, boot and ring.

## Faults left
- Tube through the closed driver's inner fender (needs.md).
- crankcase_breather_pipe through the starter's solenoid, plug and boot (needs.md).
- pwr_cable_fuse ends 0.39 inside the fuse box outlet: intended.
- Bends tighter than the rule (radius, rule in brackets): in front of X-08 there is no room for more: lamp_fog_feed 0.72 (1.44), lamp_stop_feed 0.75 (1.28), lamp_reverse_feed_f 0.76 (1.12), pwr_start_f 0.85 (1.28), pwr_alt_control_f 0.76 (0.96), lamp_head_feed 1.38 (1.68). pwr_charge 3.05 (3.5), pwr_cable_battery 3.38 (3.5). At most 0.28 under the rule: lamp_head_feed splice; at most 0.14: lamp_head_right splice, lamp_tns_feed, lamp_head_left, lamp_high_return, lamp_head_feed_e.
- At the forks near X-08 single strands come up to 0.19 through the tape.
- Gap 0.10 to headlamp_relay_harness_fittings at (-48.7, -28.5, -24.4).
- lamp_relay_bracket pokes 0.1 into the welded foot of strut_tower_right at (-55.1, 28.5, -24.3).

## Not checked
Wheel turned or sprung (straight ahead: 4.0 to the driver's tube; the passenger's trunk is inside the sheet metal), engine rocking.

## Old objects that go
front_harness_left, front_harness_left_fittings, front_harness_right, front_harness_right_fittings, front_harness_left_open_sheath, front_harness_left_open_sheath_fittings, the old wire_firewall_grommet, the driver's firewall grommet inside pedal_harness (r2 decides about the rest).

## What the app should say
- pwr_cable_battery: Thick cable that brings battery power from the trunk to the starter.
- pwr_cable_fuse: Passes battery power from the starter to the main fuse box.
- pwr_charge: Carries the alternator's current to the main fuse box.
- pwr_alt_control_e, pwr_alt_control_f: Let the engine computer control and watch the alternator.
- pwr_start_f, pwr_start_e: Tell the starter to turn when you turn the key.
- lamp_head_feed_e, lamp_head_feed: Power from the fuse box to the headlight relay.
- lamp_tns_feed_e, lamp_tns_feed: Power from the fuse box to the parking light relay.
- lamp_stop_feed_e, lamp_stop_feed: Power from the fuse box to the brake light switch.
- lamp_reverse_feed_f, lamp_reverse_feed_e: Power to the switch on the gearbox for the reverse lights.
- lamp_fog_feed: Power for the fog light relay under the dash.
- lamp_head_switch: Turns the headlight relay on from the light switch.
- lamp_head_power: Power from the headlight relay to the headlight fuses.
- lamp_tns_switch: Turns the parking light relay on from the light switch.
- lamp_tail_power: Power from the parking light relay to its fuse.
- lamp_head_left: Power for the driver's headlight.
- lamp_head_right: Power for the passenger's headlight.
- lamp_high_return: Runs from the high beams back to the light switch, which turns them on.
- lamp_low_ground, lamp_low_ground_right: Ground for the low beam.
- lamp_park_left, lamp_park_right: Power for the front parking and side marker lights.
- lamp_turn_left, lamp_turn_right: Power for the front turn signal.
- lamp_front_ground_left, lamp_front_ground_right: Ground for the front turn, parking and marker lights.
- lamp_fog_left, lamp_fog_right: Power for the fog light.
- lamp_fog_ground_left, lamp_fog_ground_right: Ground for the fog light.
- lamp_ground_link: Joins the front ground points to each other.
- lamp_loom_front_left, lamp_loom_front_right: Tube and tape that protect the wires to the front lights.
- pwr_loom_engine: Tube and tape that protect the wires to the starter and alternator.
- pwr_loom_battery: Tube that protects the battery cable.
- lamp_loom_clips, pwr_loom_clips: Hold the wiring to the body.
- wire_firewall_grommet, lamp_firewall_grommet: Rubber seal where the wires pass through the firewall.
- lamp_fender_grommet: Rubber seal where the wires pass through the inner fender.
- pwr_starter: Electric motor that turns the engine until it runs by itself.
- pwr_starter_housing: The part of the gearbox housing that holds the starter.
- pwr_starter_bolts: Three bolts that hold the starter on the gearbox housing.
- pwr_starter_bolt_nut: Nut on the lower starter bolt.
- pwr_starter_plug: Brings the start signal from the key and the clutch switch.
- pwr_alt_ring: End of the white wire that carries the alternator's power to the fuse box.
- pwr_alt_nut: Holds the white wire on the alternator.
- pwr_alt_plug: Lets the engine computer control and watch the charging.
- pwr_x08_f: Front harness half of the big connector by the fuse box; passes charging, start and light wires to the engine harness.
- pwr_x08_e: Engine harness half of the same connector.
- lamp_relay_bracket: Holds the relays next to the main fuse box.
- lamp_relay_bracket_fasteners: Nut and bolt that hold the relay bracket.
- lamp_relay_cover: Keeps water off the relays.
- lamp_head_relay: Switches the power for the headlights when you turn them on.
- lamp_tns_relay: Switches the power for parking, tail and dash lights.
- lamp_high_plug / _r: Feeds the high beam bulb.
- lamp_low_plug: Original low beam plug; here it switches on the added lamp harness.
- lamp_low_plug_r: Original low beam plug, not used with the added lamp harness.
- lamp_low_input: Socket through which the original plug controls the added lamp harness.
- lamp_low_rest_r: Holds and closes the unused low beam plug.
- lamp_turn_plug / _r: Feeds the turn signal and parking bulb.
- lamp_marker_socket / _r: Holds the bulb of the side marker.
- lamp_marker_plug / _r: Feeds the side marker bulb.
- lamp_fog_plug / _r: Plug pair and short cord that feed the fog light.
- lamp_ground_left / lamp_ground_right: Joins the ground wires of the front lights and leads them to the body.
- lamp_ground_left_bolt / lamp_ground_right_bolt: Presses the ground ring onto bare metal.
