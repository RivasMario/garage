# Round 3: last corrections (read BRIEF.md, ROUND2.md, then this)
Real metal is there now: `/home/user/w/rf.blend` (rear_floor, sill_left/right, rear_quarter_inner_left/right, rear_bulkhead), front body `../model-src/work/solids.blend` (body, front_pillar_left/right), console and dash at the final place `../model-src/jobs/dash/x_dash.blend`, scan `../car-scans/cabin.glb` (new version, final place). shot.py takes `--blend FILE,FILE` for them. Speaker bracket bolts are at y 207.55, z -3.0 and y 210, z -8.0.
Copy your script to r1/ as NAME.r2.py before you change it. Joint changes: update `out/NAME.r2.json`.
At the end, once, check your own parts against the whole car (30 s):
`mkdir -p /tmp/NAME && cd /home/user/w/cabin && python3 mkanchors.py && python3 assemble.py && cp x_interior.blend anchors.json /tmp/NAME/ && cd ../model-src && ./b.sh model/joints.py -- --max 9999 --add /tmp/NAME | grep -E "seat_|belt_|trim_"` (first number = depth in cm; 0.15 or less is fine). Lines with pedal_carpet, pedal_firewall, dash_tunnel, roof_*, wire_*, exhaust_* are other people's old parts: ignore.
Report at most 120 words.
