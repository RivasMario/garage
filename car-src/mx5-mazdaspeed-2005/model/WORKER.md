# Brief for one line system
There is one set of parts. What is made how: README.md.
Goal: every hose, pipe, cable in your system becomes a real part: right shape, both ends seated on a visible fitting, nothing crossing, nothing ending in mid-air. The owner's complaint: hoses "intersect each other and terminate mid air ... make sure each of those hoses is an actual referenced part with real shape and purpose". He likes the current look and materials; keep that quality.

You own ONE file: `model/sys_<system>.py`, output `work/sys_<system>.blend` + `.json` (written by `end()`). Pictures and scratch files only in `work/<system>/`. Do not edit base.py, solids.py, other systems' files, spec/lines.json, the photos, or anything outside this folder. If a solid or a fitting is wrong (position, size, missing), don't work around it badly: list it in your final message with exact numbers; the lead changes solids. Don't start agents, contact nobody, install nothing.

## How
Run everything from the folder with b.sh. Coordinates in cm: x+ driver's side, y+ to the firewall, z+ up.
```python
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
begin('air')                       # opens work/solids.blend
p,d=spot('air_hose_2','air_hose_2.clamps.1')   # place on the line at a joint of spec/anchors.json, and the direction of the line there
line('air_hose_2',seg=44,bore=(3,3))   # hollow hose/pipe from the register, tagged
tag(worm('air_hose_2_clamps',p,axis,r,ref),'air_hose_2','clamp')
end()                              # saves; stops if an object has no line id
```
- `./b.sh model/sys_air.py 2>&1 | grep -E "Error|SAVED|line "` builds (seconds).
- Read `model/base.py` and `model/lib.py` for helpers: `line`, `hol` (hollow tube, `bore`, rolled lip `bead`, radius may be f(s,L)), `rings` (corrugations), `nut`, `banjo`, `sclamp` (spring clamp), `worm`, `Run`/`spot` (places along a line), `lathe`, `box`, `cast` (melts pieces into one smooth casting), `join`, `group`.
- Places: `spec/anchors.json` is the ONLY file with positions of joints (`from anchors import at,axis,size,bolts`). An end of a line that has a joint (`"line":"id:a"`) is not in `spec/lines.json`: that file has only the way between the ends, and `path(id)` gives the whole line. Clamps, clips, brackets and plugs read their joint. To move something, change its joint; never type a joint position in a script. `setpath` is only for a way that a script works out from other parts.
- Register: `spec/lines.json` (yours: owner == your system). Full research with notes and photo places: `spec/research/*.json`. The metal nipples are sized to fit the bore of a hose with the default wall.
- Pre-check centre lines against solids: `./b.sh model/precheck.py -- <system>` (3 s; reads the register, so pass your changed paths by building first, see work/sys_*.json).
- Line-to-line gaps, all systems: `python3 model/clear.py <system>` (1 s).
- Checks: `./check_all.sh` builds everything, runs check.py (meshes, line ends), joints.py (each joint), attach.py (does everything hang on the body) and steps.py (every job step) side by side and prints what is new or worse than in `spec/known_failures.json`. One system: `./b.sh model/check.py -- --sys <system>`.
- Pictures: `./b.sh model/render.py -- work/air/a.jpg 0223 --sys air --res 1000 --samples 12 --crop u0,v0,u1,v1` puts the photo beside the model; free views with "eye x,y,z,target x,y,z,fov"; `--hide`, `--only`, `--color`. About 10 s each. LOOK at them with Read.
- Centre line on a photo: `python3 ref/crop.py 0223 u0 v0 u1 v1 work/air/c.jpg '[[[x,y,z],...]]'`. Calibrated photos: 0223 0224 0216 0218. Others in ref/photos, ref/video.
- Manual (read only): `../2005 Mazda MX-5 Miata Mazdaspeed L4-1.8L DOHC Turbo/pages/N.html`, pictures `../images/...`. "BP with TC" is this car.

## Rules
1. Truth order: the manual, then the owner's photos (tell the owner where they disagree), then estimates marked as such. Never invent a part, name or number. Seen lines keep their place in the photo; estimated ones give way, stay simple, and keep their `confidence`/`unsure`.
2. Object name = line id, except the names listed for your system. One object per line for the hose itself; clamps `<name>_clamps` (or the names listed); nuts, connectors, sleeves belonging to the line `<name>_fittings`. Everything through `tag()`.
3. Ends: a hose slides over its nipple (open bore, visible hose edge, clamp where the register says); a pipe ends in a flange, banjo, flare nut, crimp, O-ring boss or inside a hose; a cable or loom ends in a connector, grommet or boot. A pipe pushed into a hose must have od smaller than the hose bore so the two meshes only meet inside the joint. No flat blind ends in view.
4. Bends no tighter than 1.2 x od unless a photo shows it. No kinks: check the curve in a picture. Smooth paths, few points.
5. Clearance: 0.05 cm or more between any two meshes away from declared joints (aim for 0.3 where hidden). Where two systems cross, the later one in this order moves: air, coolant, vacuum_fuel, oil_ps_ac, brake_clutch, wiring. But a line marked seen does not move for an estimated one.
6. Every place where two parts are meant to touch has a joint in `spec/anchors.json` (the fields are explained in model/anchors.py; what holds a joint goes in `by`, see `../../docs/joints.md`). Outside the place of a joint any overlap is a failure. `spec/allowed_contacts.json` is for harmless touches, with a reason; never use it to hide a crossing.
7. Parts that come off in the owner's jobs: air hose No. 1 with its two clamps; coolant bypass hose with clamps and tape; throttle body hose with clamps; both belts; radiator cap. With any of them hidden, what is behind must look complete: real open ends, nothing cut off.
8. Keep faces modest: most lines 1-6k, big ribbed hose up to 25k.
9. Never write "Claude", chat text or sources into object names or files meant for the app.

## Done when
Your build runs clean, check.py passes for your system against solids and against every system that exists at that moment, and you have looked at at least three angles plus a photo comparison and fixed what looks wrong. Final message (under 25 lines): lines built / left out and why, check numbers exactly as printed, anything still failing or estimated, changes you need in solids with numbers. State failures as they are.
