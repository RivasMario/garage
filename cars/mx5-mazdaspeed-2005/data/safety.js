import battery from './battery/safety.js';
import brakeFluid from './brake-fluid/safety.js';
import jacking from './jacking/safety.js';
import spare from './spare/safety.js';
import pedals from './pedals/safety.js';
import speakers from './speakers/safety.js';
import vents from './vents/safety.js';
import cluster from './cluster/safety.js';
import dash from './dash/safety.js';
import mods from './mods.js';
import mirrors from './mirrors/safety.js';
import locks from './locks/safety.js';
import windows from './windows/safety.js';
export default {
  cold: 'Work on a cold engine. Hot coolant and metal cause burns.',
  battery: 'Disconnect the negative battery cable. The battery is in the trunk.',
  stands: 'Put the car on jack stands before you reach under it. Never rely on the jack.',
  coolant: 'Coolant is poisonous. Keep children and pets away, and rinse it off paint.',
  running: 'Keep hands, hair and clothing away from the belts and fans while the engine runs.',
  coldOil: 'Work on a cold engine. Hot oil and metal cause burns.',
  usedOil: 'Wash used engine oil off your skin with soap and water right away.',
  oilSpill: 'Wipe spilled oil off the exhaust. It smokes when the exhaust gets hot.',
  wheels: 'Block the wheels before you jack up the car.',
  exhaust: 'Let the exhaust cool completely. It runs close to the transmission plugs.',
  gearOil: 'Wear gloves and eye protection. Wash used transmission fluid off your skin.',
  timing: 'While the timing belt is off, never turn the crankshaft or a camshaft more than a few degrees. The valves can hit the pistons.',
  openEngine: 'Keep dirt, tools and small parts out of the open engine.',
  refrigerant: 'Never open the A/C hoses. The refrigerant is under pressure.',
  topFingers: 'Keep fingers away from the hinges and the front edge as the top moves.',
  ...windows,
  ...locks,
  ...mirrors,
  ...mods('safety'),
  ...dash,
  ...cluster,
  ...vents,
  ...speakers,
  ...pedals,
  ...battery,
  ...jacking,
  ...spare,
  ...brakeFluid,
};
