# Garage — 3D Repair Guides & Wiring Fork

Personal 3D repair-guide and electrical wiring fork of [iprotsiuk/garage](https://github.com/iprotsiuk/garage) covering three vehicles:

| Vehicle | Key | Modeled Parts | Jobs & Fault-Finders | 3D Wiring Circuits |
|---|---|---|---|---|
| **1995 GMC Sonoma SLS Ext Cab (Kinger)** | `gmc-sonoma-1995-ext` | 156 | 18 (4 fault-finders) | 19 (Mitchell 1995) |
| **1995 GMC Sonoma SL Reg Cab (Queenie)** | `gmc-sonoma-1995-reg` | 150 | 13 (3 fault-finders) | 18 (Mitchell 1995) |
| **2015 Toyota Yaris L 5-Door** | `toyota-yaris-2015` | 91 | 8 (1 fault-finder) | 14 (Toyota FSM/EWD) |

Also here, built by others and merged from the original project:

| Vehicle | Key | What's there | Built by |
|---|---|---|---|
| 2005 Mazda MX-5 Mazdaspeed | the first car, in `data/` and `model/` | The whole car, wiring and 24 jobs | [iprotsiuk](https://github.com/iprotsiuk) |
| 2013 Chevrolet Silverado 1500 LT Crew Cab | `chevrolet-silverado-1500-2013` | Body, wheels, engine bay and the oil change. Frame, running gear and a detailed face added here | [TwistedTransistors](https://github.com/TwistedTransistors) |
| 2004 Volvo XC70 D5 AWD | `volvo-xc70-2004` | Body, wheels, engine bay and rear axle, no jobs yet. Floor and running gear added here | [wkumik](https://github.com/wkumik) |

Pick a vehicle, turn it in 3D, hide the body, open the hood, inspect realistic bundled split-loom wiring harnesses in color, or walk through step-by-step repair jobs with factory torque specs and tool lists.

## Run locally

Needs Python 3.11+ and a modern desktop browser (no build step, plain ES modules + Three.js):

```bash
git clone https://github.com/RivasMario/garage.git && cd garage
python3 -m http.server 8000
```

Open `http://localhost:8000` (defaults to **Kinger**, or jump directly via `?car=gmc-sonoma-1995-ext`, `?car=gmc-sonoma-1995-reg`, or `?car=toyota-yaris-2015`).

## Cross-AI sync (Antigravity, Claude Project & NotebookLM)

All three AI workflows share one live source of truth — see [docs/cross-ai-sync.md](docs/cross-ai-sync.md):

- Run `node scripts/sync-fleet.mjs` after any vehicle or note update to refresh [docs/fleet-digest.md](docs/fleet-digest.md) and mirror `GARAGE_FLEET_SYNC.md` to mounted Google Drive vehicle folders.
- VINs, personal records, photos, and copyrighted manual PDFs never enter git.

## Repo layout

| Folder | What |
|---|---|
| `index.html`, `app.css`, `js/`, `lib/` | Upstream 3D web app (Three.js, no framework) |
| `cars/` | Active roster (`cars/index.js`) plus each vehicle's `data/` and `.glb.txt` 3D models |
| `car-src/` | Pure-Python parametric 3D model & wiring loom builders (`build.py`) |
| `data/` | Shared tool, circuit-color, and wiring-group helpers (`data/tools.js`, `data/circuits.js`, `data/groups.js`) |
| `scripts/` | Validation (`scripts/check-layout.mjs`, `scripts/check-data.mjs`) and fleet sync (`scripts/sync-fleet.mjs`) |
| `docs/` | Guides, [docs/cross-ai-sync.md](docs/cross-ai-sync.md), and auto-generated [docs/fleet-digest.md](docs/fleet-digest.md) |

## Before you wrench

Always verify torques and safety steps against the factory service manual for your exact vehicle. Anything unconfirmed on the vehicle is marked `Check on car`.

## Attribution & License

Forked from [iprotsiuk/garage](https://github.com/iprotsiuk/garage) (by iprotsiuk and contributors):

- **App code, tools and guides:** [MIT](LICENSE)
- **3D models, jobs, parts and wiring data:** [CC BY-SA 4.0](LICENSE-CC-BY-SA) (adapted for 1995 GMC Sonoma Ext/Reg Cab and 2015 Toyota Yaris L 5-Door)
- Third-party libraries keep their own licenses in [THIRD-PARTY.md](THIRD-PARTY.md).
