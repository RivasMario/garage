// Generates a single sanitized fleet digest from live garage data so Antigravity,
// Claude Code, Claude Projects (GitHub), and NotebookLM (Google Drive) stay in sync.
// Run: node scripts/sync-fleet.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const load = async rel => (await import(pathToFileURL(path.join(ROOT, rel)).href)).default;

const cars = await load('cars/index.js');
const now = new Date().toISOString().slice(0, 10);

const out = [
  '# Garage Fleet Sync Digest',
  '',
  `Auto-generated on ${now} from live validated 3D repair-guide data in \`cars/\`.`,
  'Safe for public GitHub / Claude Project / NotebookLM sync (zero VINs, zero home paths, zero copyrighted manual files).',
  '',
  '## Vehicles',
  '',
  ...cars.map((c, i) => `${i + 1}. **${c.name}** (\`${c.id}\`)`),
  '',
  '## Confirmed Fleet Status (2026-12-27)',
  '',
  '- **Kinger (1995 Sonoma SLS Ext Cab, model TS10653):** Active priority truck. **Glove box RPO sticker decoded:** `LB4` 4.3L TBI V6, `M30` 4L60-E auto, `GU4` **3.08:1 open rear axle** (no `G80` locker — confirmed!), `YF5`/`NB6`/`YA7` **California Tier 1 emissions** (important for O2/EGR/cat parts), `C60` factory A/C, `C3A` 4,400 lb GVWR, `Z83` Smooth Ride 2WD suspension (`6MR`/`7MR` front coils), `PH1`/`P06`/`QCE` 15x7 steel rally wheels w/ bright trim rings & P205/75R15 tires, `AM6` 60/40 split bench w/ armrest + `A78` dual rear jump seats, `B30`/`B32` full carpet & mats (`13H`/`13I` Medium Gray cloth), `DC4` dual reading-lamp rearview mirror + `DH2` illuminated vanity visors, `D44` manual mirrors, `K34` cruise + `N33` tilt (`ZQ3`), `T61` DRL, `UM7`/`UP8`/`U73` base stereo + `UY7` trailer wiring, `12U` (`WA-U5111`) Summit White w/ `D88`/`41A` black side stripe, `YC3`/`1SC` SLS trim, plus hood-mounted work lamp beside the rear driver-side vacuum ball confirmed on scan. Interior apart for right-rear cab seam water leak & stuck upper seatbelt bolt; red BRAKE light / rusted parking brake, dead horn, dome/visor/mirror wiring (Fig. 41), Kenwood DPX502BT 6-speaker wiring, rusted unbelted A/C (missing 1994–95 4.3L VIN Z bracket), rear squat + Blazer 23 mm sway bar prep.',
  '- **Queenie (1995 Sonoma SL Reg Cab — ex-City fleet work truck):** Still parked at home — **NOT at Morning Star Auto Body yet** (no quote yet). **Glove box RPO sticker decoded:** `LB4` 4.3L TBI V6, `M30` 4L60-E auto, `FE9`/`NF2` **Federal Tier 1 emissions** (contrast w/ Kinger CA `YF5`), `GU4` 3.08 open rear axle (no `G80`), `C42` heater-only / no factory A/C, `C5T` 4,200 lb GVWR, `Z83` Smooth Ride 2WD suspension (`6MP`/`7MP` front coil springs), `PH1`/`QCE` 15x7 styled steel wheels (no bright trim rings) w/ P205/75R15 tires, `12U`/`ZY1` solid Summit White (no side stripe), `A52` bench seat, `BG9` vinyl floor, `D34` unpowered visors, `D44` manual mirrors, `UM7`/`UP8`/`U73` base stereo + `UY7` trailer wiring harness, `FLT`/`VQ2` fleet order, `UA1` HD battery (green-top Interstate on bay scan), composite `9006`/`9005` headlamps & underhood work lamp beside vacuum ball confirmed on scan. Front-left V-bent frame rail & suspension/spindle/steering box rebuild, **confirmed leaking front shocks** (10/05/26 Firestone report was on Queenie), jammed driver door, left manual mirror, dead horn (check crash-zone G108), dome light out (mirror removed), long cold cranking, oil pan & 4L60-E leaks, upgraded Kenwood DMX8710S + 4 speakers (**6 1/2" doors + 4 3/4" dash**, no behind-seat rears). Left-side used parts in hand: lower control arm, coil spring + insulator, sway bar end link, tie rod + sleeve, pitman arm; still needed: upper control arm, spindle, lower ball joint, front shocks, fender, inner fender. Donor rules: non-ZR2 1994–2004 front fenders fit; 1994–1997 only for headlights/grille/bumper/core support; 1994–2004 2WD only for suspension.',
  '- **2015 Toyota Yaris L 5-Door:** **Currently good** (daily driver, ATOTO head unit recovered and working). All factory Toyota specs, torques, and circuits kept here for routine maintenance.',
  '- **Remaining open question:** The stripped steering-column switch holes are most likely on Queenie, not confirmed. Look at the switch screws on both trucks (Conflict #1).',
  '',
  '## GMT325 / GMT330 Junkyard Cross-Donor Matrix (S-10 / Sonoma / Blazer / Jimmy / Bravada / Hombre)',
  '',
  '| Part | Direct Yard Donors | Traps / Skip |',
  '|---|---|---|',
  '| **2WD Front Suspension** (upper/lower arms, spindle, coils, shocks) | `1994–2004` **2WD** S-10, Sonoma; `1995–2005` **2WD** Blazer, Jimmy; `1996–2000` **2WD** Isuzu Hombre | **Skip all 4WD, ZR2, and Bravada** (torsion bars / AWD). On `1998+` check single vs dual-piston calipers, and test-fit `1982–95` tie-rod taper in `1996+` spindles. |',
  '| **Front Fender & Inner Fender** | `1994–2004` **non-ZR2** S-10, Sonoma; `1995–2005` Blazer, Jimmy; `1996–2001` Bravada | **Skip ZR2** (flared arches) and **Isuzu Hombre** (different outer sheet metal). Watch for lower cladding holes on Bravada/loaded Jimmy. |',
  '| **Grille, Headlamps, Core Support, Bumper** | **`1994–1997` ONLY**: Sonoma/Jimmy for GMC grille & lamps; S-10/Blazer share `1994–97` core support & bumper brackets | **Skip `1998+`** (different stacked headlamp clip & core support). |',
  '| **Manual Side Mirror (RPO D44)** | `1994–2004` S-10, Sonoma; `1995–2005` Blazer, Jimmy; `1996–2000` Hombre | Verify manual (3-stud, no wiring harness) vs power. |',
  '| **4.3L TBI A/C Bracket + Rear Brace** (Kinger) | **`1994–1995` ONLY** 4.3L **VIN Z (TBI)** S-10, Sonoma, `1995` Blazer/Jimmy (Harrison R4) | **Skip `1996+` Vortec** (different accessory drive/compressor); verify VIN Z TBI (not CPI) and grab the rear brace + metal spacer/sleeve. |',
  '| **Tilt Auto Steering Column** (Kinger) | **`1995–1997` ONLY** tilt + column-shift auto S-10, Sonoma, Blazer, Jimmy, Bravada (clockspring GM 26034560) | **Skip `1994`** (no airbag) and **`1998+`** (different clockspring & switch plugs). |',
  '| **23 mm Rear Sway Bar** (Kinger) | `1995–2005` **4-door** Blazer, Jimmy, Bravada; `1998–2003` **ZQ8 / Xtreme** S-10/Sonoma | Verify 23 mm diameter (2-door Blazers often have 20–22 mm). Standard pickup frames have no welded nuts — use Grade 10.9 M10x1.5 + fender washers, M12x1.75 axle/links, fresh 23 mm poly bushings (Prothane 7-1175). |',
  '',
];

for (const c of cars) {
  const dir = c.at ? path.join(c.at, 'data') : 'data';
  const [parts, jobs, menu, circuits, checks] = await Promise.all([
    load(path.join(dir, 'parts.js')),
    load(path.join(dir, 'jobs.js')),
    load(path.join(dir, 'menu.js')),
    load(path.join(dir, 'circuits.js')),
    load(path.join(dir, 'checks.js')),
  ]);

  out.push(`---`, '', `## ${c.name} (\`${c.id}\`)`, '');
  out.push(`- **Parts modeled:** ${Object.keys(parts).length}`);
  out.push(`- **Jobs / diagnostic trees:** ${Object.keys(jobs).length} (${Object.keys(checks).length} interactive fault-finders)`);
  out.push(`- **Routed 3D wiring circuits:** ${Object.keys(circuits).length}`, '');

  out.push('### Jobs & Diagnostics', '');
  for (const [group, ids] of menu) {
    out.push(`**${group}**`);
    for (const id of ids) {
      const j = jobs[id];
      if (!j) continue;
      const tag = checks[id] ? ' *(interactive fault-finder)*' : j.sides ? ' *(left/right)*' : '';
      out.push(`- ${j.name}${tag}`);
    }
    out.push('');
  }

  out.push('### Verified OEM Part Numbers, Specs, Torques & Rules', '');
  for (const p of Object.values(parts)) {
    if (!p.number && !p.specs?.length) continue;
    const chunks = [];
    if (p.number) chunks.push(`OEM: \`${p.number}\``);
    if (p.specs?.length) {
      chunks.push(...p.specs.map(([k, v, chk]) => `${k}: ${v}${chk ? ' *(verify on vehicle)*' : ''}`));
    }
    out.push(`- **${p.name}:** ${chunks.join(' | ')}`);
  }
  out.push('');

  out.push('### 3D Wiring Circuits', '');
  for (const circ of Object.values(circuits)) {
    out.push(`- **${circ.name}** (${circ.system}): ${circ.does}`);
  }
  out.push('');
}

const md = out.join('\n').trimEnd() + '\n';
const repoOut = path.join(ROOT, 'docs', 'fleet-digest.md');
fs.writeFileSync(repoOut, md, 'utf8');
console.log('Wrote', repoOut);

// Mirror to Google Drive vehicle folders when mounted locally (Windows G:\My Drive, or Fedora/Linux GARAGE_DRIVE_ROOT / rclone mounts)
const home = process.env.HOME || process.env.USERPROFILE || '';
const driveRoots = [
  process.env.GARAGE_DRIVE_ROOT,
  'G:\\My Drive',
  home && path.join(home, 'gdrive'),
  home && path.join(home, 'GoogleDrive'),
  '/mnt/gdrive',
].filter(Boolean);
const relTargets = [
  path.join('Sonoma-S10-Manuals', 'Notes'),
  'Yaris-Manuals',
];
const seen = new Set();
for (const root of driveRoots) {
  for (const rel of relTargets) {
    const d = path.join(root, rel);
    if (!seen.has(d) && fs.existsSync(d)) {
      seen.add(d);
      const dest = path.join(d, 'GARAGE_FLEET_SYNC.md');
      fs.writeFileSync(dest, md, 'utf8');
      console.log('Synced', dest);
    }
  }
}
