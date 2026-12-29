# Vehicle Intake Playbook (Scan, Manuals, Wiring & Records)

Standard 6-stage workflow for onboarding a new vehicle into this fork so its 3D model, parts, wiring circuits, repair history, and cross-AI memory stay accurate from day one.

## Stage 1 — Private Intake Folder (Never Commit to Git)

Keep all personal and copyrighted sources in a local/Google Drive folder outside this repository:

- **Service manuals & wiring diagrams:** Factory FSM PDFs, Haynes/Chilton scans, or `lemon-manuals.la` references.
- **3D scans & photos:** Phone scan of exterior + engine bay (KIRI Engine or Scaniverse), plus straight-on photos of the engine bay, door/RPO/trim sticker, interior controls, and any crash/rust damage.
- **Records & fitment notes:** Mileage, receipts, open problems, donor interchange rules, and audio/speaker fitment (confirm against Crutchfield + the real vehicle — never assume cab trim).

## Stage 2 — Extract Specs & Wiring Index

Run `scripts/extract-manual.py` against the private manual folder and save the output into your private `Notes` folder:

```bash
python scripts/extract-manual.py /path/to/private-manuals --out /path/to/private-notes/manual-extract.md --title "YEAR MAKE MODEL"
```

This inventories every PDF/zip/image, flags scanned image-only PDFs that must be read visually, and collects torque specs, fluid capacities, fuse/relay/bulb/ground callouts, and wiring diagram page numbers.

## Stage 3 — Lock Down Real-Vehicle Trim & Options

Before modeling parts or wiring, confirm the options that actually change hardware and harnesses:

- **Body & drivetrain:** Cab/door count, 2WD vs 4WD, engine code, transmission, axle ratio.
- **Factory equipment:** A/C vs heat-only, power vs manual mirrors/visors/locks/windows, cruise control, ABS/airbag setup, composite vs sealed-beam headlamps.
- **Audio:** Exact speaker locations (dash vs door vs rear) and aftermarket head unit/harness adapter.
- **Rule:** Never guess. Anything not yet verified on the vehicle gets `'check'` as the 3rd element of a part spec or `?` on a tool ID so the app marks it **Check on car**.

## Stage 4 — Scaffold & Build 3D Models

1. Scaffold the car data folder:
   ```bash
   node scripts/new-car.mjs KEY
   ```
   and register it in `cars/index.js`.
2. Build 3D geometry in `car-src/KEY/` split into clean files:
   - `base.glb.txt` — frame/unibody, suspension, brakes, road wheels (`wheel_front` / `wheel_rear` + `_r` twins so **Hide tires (`W`)** works automatically), engine/trans, interior.
   - `body.glb.txt` (`shell: true` in `areas.js`) — outer panels, glass, doors, lamps, mirrors. Add `shell: true` directly on any outer body part that carries `area: 'cabin'` (cab/unibody shell, doors, glass, mirrors) and on any swapped damaged-body overlay parts so **Hide body (`B`)** strips cleanly down to the frame.
   - `wiring.glb.txt` — fuse boxes, modules, grounds, splices, black `_loom_` conduits, and color-coded routed wire harnesses matching the factory diagrams.
3. Run `car-src/tools/finish.py` and `scripts/put-model.mjs` on each GLB. For any separate overlay/swap GLB (such as crash-damaged panels), pass the surrounding body panels with `--with context.glb` so baked ambient occlusion matches the main body seamlessly.

## Stage 5 — Populate Parts, Circuits & Jobs

Fill `cars/KEY/data/`:

- `parts.js` + `details.js`: Every GLB node has an owning part, description, and dual-unit torque specs (`28–38 ft-lb (38–51 N·m)`).
- `circuits.js`: Routed wiring circuits with wire colors, fuses, splice IDs, and ground locations.
- `procedures.js`, `jobs.js`, `checks.js`, `menu.js`, `safety.js`, `tools.js`: Turn real open repairs, diagnostic trees, and overdue maintenance into step-by-step jobs with safety checks (jack stands, battery disconnect, SRS airbag wait time).
- `fitted.js`: Optional/before-after vehicle states (e.g., bent vs straightened body) with `button` if swappable on the 3D view.

## Stage 6 — Validate, Preview & Sync All AIs

1. Validate layout and car data:
   ```bash
   node scripts/check-layout.mjs
   node scripts/check-data.mjs cars/KEY
   ```
2. Launch the threaded no-cache dev server and check visually in Chrome:
   ```bash
   python scripts/dev-server.py
   ```
   Confirm **Hide body (`B`)**, **Hide tires (`W`)**, **Open hood (`O`)**, **Wiring**, any **Swap (`S`)** states, and zero console errors.
3. Sync cross-AI state (see `docs/cross-ai-sync.md`):
   ```bash
   node scripts/sync-fleet.mjs
   ```
   Verify `git diff --stat` contains zero VINs, photos, scans, or copyrighted manual files, then commit and push to `origin main`.
