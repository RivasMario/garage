# Needs from others
- **Body:** the seam weld is `rear_floor.body` in this folder's anchors.json. In second/anchors.json `body.floor_rear` uses the name `floor_rear`: please drop it. `sill_left.front_pillar` is written here too, keep one of the two.
- **Exterior:** joints on `body` to the names in your message; parts that exist once for both sides (rain_rail_nuts, soft_top, bumper bolts, reinforcement) need the passenger's joints written out, `_left` and `_right` are only mirrored when the other part has a `_r` twin.
- **Chassis:** the same for rear_subframe_nuts, rear_crossbar_bolts and rear_crossmember_bracket_bolts on the `_right` rails.
- **Central locking:** striker holes and the trunk lock sheet (y 316.0) are in cabin_points.json.
- **Windbreaker:** move by (0, -1.9, +0.7), take `speaker_deck` out, joints on rear_bulkhead and rear_quarter_inner_left.
- **Wiring:** floor passages in both seat beams |x| 55.5..60.5, 2.5 high; harness way into the trunk in cabin_points.json.
