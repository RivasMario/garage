// How the jobs are grouped in the list: [name, jobs]. Every job is in one group. The jobs of a mod go to the `group` it names (data/mods.js), a new one if there is none.
import { list } from './mods.js';

const groups = [
  ['Belts and cooling', ['timingBelt', 'waterPump', 'psBelt', 'altBelt', 'bypassHose']],
  ['Fluids', ['oilChange', 'transFluid', 'brakeFluid']],
  ['Wheels and tires', ['flatTire']],
  ['Doors and mirrors', ['powerWindows', 'centralLocking', 'mirrors']],
  ['Interior', ['centerPanel', 'gaugeCluster', 'airVent', 'consoleLock', 'windbreakerSpeakers', 'clutchPedal']],
  ['Soft top', ['latchCaps', 'latchAdjust']],
  ['Electrical', ['battery']],
  ['Under the car', ['jacking']],
];
for (const m of list) { const g = groups.find(([name]) => name === m.group), own = Object.keys(m.jobs || {}); if (g) g[1].push(...own); else if (own.length) groups.push([m.group, own]); }
export default groups;
