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

  out.push('### Verified Specs, Torques & Rules', '');
  for (const p of Object.values(parts)) {
    if (!p.specs?.length) continue;
    const items = p.specs.map(([k, v, chk]) => `${k}: ${v}${chk ? ' *(verify on vehicle)*' : ''}`).join(' | ');
    out.push(`- **${p.name}:** ${items}`);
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

// Mirror to Google Drive vehicle folders when mounted locally (for NotebookLM / cross-AI sync)
const driveTargets = [
  'G:\\My Drive\\Sonoma-S10-Manuals\\Notes',
  'G:\\My Drive\\Yaris-Manuals',
];
for (const d of driveTargets) {
  if (fs.existsSync(d)) {
    const dest = path.join(d, 'GARAGE_FLEET_SYNC.md');
    fs.writeFileSync(dest, md, 'utf8');
    console.log('Synced', dest);
  }
}
