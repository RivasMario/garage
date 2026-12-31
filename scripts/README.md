# Checks and tools

Run them from the top of the repo. `./update.py check` runs what has to pass, and installs what they need the first time (`npm install --prefix scripts` does it by hand). Those that open the app take `APP=$PWD` in front, and Chrome.

| Script | What it does |
|---|---|
| `check-data.mjs FOLDER` | Finds wrong ids, tools, torque units, missing parts and dead ends in a car's data. In every check |
| `check-layout.mjs` | Everything in its place: folders, copies, imports, links in the guides. In every check |
| `eslint.config.mjs` | Finds unused and undefined names. In every check |
| `every-page.mjs` | Opens every page, check and step: errors, cut-off text, parts out of the picture. In every check |
| `see.mjs --job JOB` | Lists steps whose part is hidden or too small |
| `steps-once.mjs JOB FOLDER` | A picture of every step of a job |
| `pic.mjs OUT.png 'code'` | A picture of the app after running some code in the page |
| `follow.mjs .` | Ties views and labels to their part, after adding or changing a step |
| `new-car.mjs`, `put-model.mjs` | Start a car and give it its 3D files, see `car-src/README.md` |
| `replace_in_blend.py` | Puts finished objects into a big `.blend` |
| `test-*.mjs FOLDER` | One part of the app each: several cars (also on GitHub), what is on the car, saving, mouse and keys, the tool list. Pictures go to the folder |
| `check-geometry.py` | Parts outside the body, below the ground or of an impossible size. Compares outer boxes only |
| `check-overlap.py --car ext\|reg [--part NODE]` | Lists parts of the Sonomas that run through each other, how deep and where. Run it after moving or adding a part, about 1.5 minutes per truck |
| `joins.mjs CAR_FOLDER [WORD]` | Lists parts that hang on nothing, joined parts more than 5 mm apart, and objects that float |
| `moves.mjs CAR_FOLDER [--job JOB]` | Lists what a part runs into when a step takes it off or puts it on |
| `shapes.mjs` | Reads the shapes out of the 3D files for `joins.mjs` and `moves.mjs` |
| `serve.mjs` | Opens the app in Chrome for the others |
| `dev-server.py [--lan] [PORT]` | Threaded no-cache local HTTP server (`127.0.0.1:8000`, or `--lan` for Tailscale/phone access) |
| `fedora.sh setup\|run\|service\|check` | Fedora helper: installs `dnf` deps, runs the server, or installs a `systemd --user` service |
| `extract-manual.py SRC --out OUT.md` | Scans a private manual folder (PDF/TXT/ZIP/images) for torques, fluids, fuses/grounds, and wiring diagram page numbers |
| `sync-fleet.mjs` | Regenerates `docs/fleet-digest.md` and mirrors `GARAGE_FLEET_SYNC.md` into local Google Drive folders |

Add one only if it will be used again, with a line here. Scripts for a single use stay on your computer.
