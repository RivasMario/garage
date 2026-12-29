// The undertray as a mod: everything it brings to the app. Listed in data/mods.js
import parts from './parts.js';
import details from './details.js';
import procedures from './procedures.js';
import jobs from './jobs.js';
import checks from './checks.js';
import safety from './safety.js';

export default {
  group: 'Under the car', // where its jobs are in the list
  places: { undertray: { name: 'Undertray', now: 'None', options: { mazdaspeed: 'Mazdaspeed', regular: 'Regular Miata, trimmed' } } },
  files: { undertray: { name: 'undertray', area: 'bay', model: 'model/undertray.glb.txt' } },
  parts, details, procedures, jobs, checks, safety,
};
