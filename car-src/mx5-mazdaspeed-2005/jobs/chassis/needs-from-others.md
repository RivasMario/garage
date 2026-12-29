All in cm, car axes (x driver's side, y rearward, z up). Driver's side given; passenger's side is x mirrored unless noted. "Face" = the body surface the part lies against and where it looks.
Final places: front wheel center y 17.7, rear y 244.2, z -45.3.

# Rear body (incoming/rear-body/)
| Part | Place | Face looks | Fastener |
|---|---|---|---|
| Rear crossmember, front | (40.0, 224.2, -29.8) | down | stud 1.2 hanging from the rail; nut and washer from below |
| Rear crossmember, rear | (39.6, 264.7, -29.8) | down | stud 1.2, the same |
| Rear shock mount | (52.0, 254.2, -11.3) | down | sheet 0.3, center hole radius 4.4, 2 holes radius 0.5 at y 248.7 and 259.7; shock and spring need radius 5.8 round the line (56, 253.6, -55.5) to the top |
| Rear crossbar, front corner | (29.0, 192.1, -58.8) | down | thread 1.2 |
| Crossmember bracket | (21.3, 198.1, -57.3) | down | thread 1.0 |
| Fuel tank flange, 6 bolts from below | (38.94, 204.06, -26.3), (43.7, 213.6, -26.3), (32.1, 227.6, -26.3) | down | thread 0.8 |
| Fuel filter bracket, passenger's side only | (-58.6, 212.25, -26.3), (-51.4, 212.25, -26.3) | down | thread 0.6 |
| Filler pipe bracket, driver's side only | (50.14, 216.93, -23.4), (56.1, 214.09, -23.4) | up (pipe bracket lies on it; raised pad, floor is at -26.3) | thread 0.6 |
| Filler neck, driver's side only | (60.1, 267.6, 5.5) on rear_fender, axis (.40, .09, .91) | up and out | hole radius 2.7, 4 screws |
| Exhaust hanger, ahead | (24.27, 166.7, -43.3) | down | thread 0.8, driver's side only |
| Exhaust hanger, muffler inlet | (29.57, 276.6, -33.3) | down | thread 0.8, driver's side only |
| Exhaust hangers, tail end | (-44.67, 276.4, -33.3), (-44.67, 288.8, -33.3) | down | thread 0.8, passenger's side only |
| Parking brake cable clamp | (38.6, 213.3, -38.1) | see joint `rear_parking_brake_cable.body` | clip |
| ABS cable plug and bracket | (47.0, 229.8, -33.9), bracket bolts round (47.0, 228.8, -41.7) | wall at x 47, looks out | plug; 2 threads 0.6 |

- The brake hose plate at (49.0, 225.2, -41.3) sits on the rear crossmember, as in the manual. The body must not have one.
- Brake pipe from the front ends at the joint block's open port (-37, 224.1, -41.45), facing forward, passenger's side.
- Three fuel lines go forward from (-39.6 vapor / -41.6 return / -43.4 feed, 193.2, -35.3). They come down past floor level at x -44, y 204 to 210.
- Tunnel: leave room for the propeller shaft (radius 5 round (0.7, 112, -46.9) to (0, 213, -48.5)), the PPF beside it (x -11.5 to -4.5, z -54.5 to -41.5, y 82 to 233) and the exhaust (radius 3.5 along the driver's side; the presilencer has radius 6.2, y 128 to 160, x 12.5 to 13.5, z -56).
- The tank fills x +-45.2, y 201 to 230.3, z -38.7 to -15.25; behind y 218.6 only |x| 35, so the rail can stand there.
- Shapes to build round: `x_rear_underside.blend`, `x_rear_corner.blend`, `x_wheels.blend`. Rear tire: radius 29.8 round (y 244.2, z -45.3), x 61 to 83.

# Gearbox
`gearbox/x_gearbox.blend`: the bay's gearbox with its power plant frame lug moved to the passenger's side, where the manual and photos from below have it, and two small bosses under the tail for the frame's bracket. Same name, origin and materials. Please replace the bay's `gearbox` with it; without it the frame hangs in the air at the front.

# Front body
Built by the body thread (crossmember ears, strut tower, rail pad, hose plate).


# Engine bay lines (sys_vacuum_fuel, for the next bay build)
- `canister_vapor_pipe`: end it at y 52.0, before its bend to the toe board, and take out its grommet. The new `underbody_vapor_hose` goes over that end.
- `fuel_feed_hose_rear_fittings`: take out the steel stub and the grommet behind the connector, keep the connector. The new `underbody_fuel_pipe` goes into it.
- Without these cuts: overlaps of 0.33 at (-34.1, 54.3, -40.2) and 0.29 at (-29.7, 55.5, -42.7).
