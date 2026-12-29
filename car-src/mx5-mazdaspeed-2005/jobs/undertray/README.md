# Undertray, second version: goes in with the second body
Same tray, 3.8 cm further forward with crossmember and rails. Bolt points equal `body/second/anchors.json` (rear y 1.6, sides -16.6 and -30.3, corner studs -45.8). Bumper tabs unchanged, so the ribbed panel is 12.9 cm long (11.4 on the photographed car). Keep the files one folder up for the first body.
- Replace: undertray.glb.txt, x_undertray.blend, anchors.json, parts.js, procedures.js (views and labels +0.38), jobs.js (adds file `jacking`; leave that word out if the jacking job isn't in yet).
- Openings for the air pipes are new. `air_pipe_4` stays, 0.7 clear.
- `air_pipe_5` needs this path: [-22.2,-42.0,-42.0], [-26.99,-42.02,-42.08], [-30.97,-42.45,-43.77], [-35.26,-42.3,-45.72], [-38.7,-40.9,-46.6], [-41.7,-38.8,-46.5], [-43.3,-36.2,-45.6], [-43.7,-33.0,-44.2], [-43.7,-29.8,-42.9], [-42.3,-25.0,-42.5], [-38.4,-21.0,-42.0], [-33.4,-17.0,-41.4], [-29.4,-13.1,-39.9], [-26.98,-10.99,-37.7], [-25.92,-10.41,-34.7], [-25.9,-10.4,-32.6]. Then 0.18 clear of the tray, 2.3 of the side bolt. Only checked against the tray, not against the rest of the bay.
- `ps_cooler_pipe`, points 2 to 6 (counted from 0): [39.6,-14.6,-57.5], [39.4,-18.0,-57.9], [38.2,-22.0,-57.9], [37.3,-28.0,-57.8], [36.0,-32.2,-58.8]. At least 0.2 clear.
- Stabilizer bar of `chassis/` (08:50): 0.8 clear, notch moved along.
Checks: joints against stand-ins of the new rails hold, all 26 undertray steps looked at in a copy of the app with the old body. Not tested with the real second body: it isn't built yet.
