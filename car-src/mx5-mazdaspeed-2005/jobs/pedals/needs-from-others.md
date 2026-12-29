# Needed from others
- **Engine bay:** clutch_master_cylinder to axis x 57.4, brake_booster and brake_master_cylinder to x 41.8, with their pipe, hose and wire ends. The master cylinder's flange nuts and studs are in this file (pedal_bracket, pedal_bracket_nuts).
- **Viewer:** `app-changes.diff`.
- **Wiring:** use the harness in incoming/wiring/, rebuilt around this model on 26 Dec. The one merged before crosses the push rod. The kick panel (69.3, 62, -16) and the wall (-62, 57.4, -18) have holes for it.
- **Dashboard:** dash_crossbar crosses pedal_column_support at (29.8, 79.6, -15.2). Look at the views from below again when the dashboard's place is final.
- **joins.js:** `joins_app.py` turns these pairs around, add them to FLIP: pedalClutch/pedalBushings, pedalBushings/pedalPivotBolt, pedalClutchSwitch/pedalStopper (leave out), pedalBrake/pedalBrakeBracket, pedalAccelerator/pedalAcceleratorBracket, and the three switches with pedalHarness. Its FAST rule doesn't know `locknut` and names ending in `_nut`.
- **safety.js:** `pedalRunning` has the same text as `clusterRunning`. Keep one.
