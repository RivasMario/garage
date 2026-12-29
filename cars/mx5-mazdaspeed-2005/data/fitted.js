// Places on the car where one of several parts can sit. The user sets them under "On my car", and a job that fits one sets it at the end (`installs: 'place/option'`).
// `now`: what sits there until something else is chosen. Parts name a place or one of its options in `spare` and `until`, procedures and files in `ifFitted`.
// `takesOff: { option: ['part'] }`: parts of the car that come off for good with this option.
// `poses: { option: [{ parts, pivot, axis, deg, move }] }`: where parts of the car sit while this option is on it, written like the `pose` of a step.
// `clashes: { option: { 'place/option': 'why' } }`: what this option can't be on the car with. `place/now` is what that place came with. Write it on one of the two.
// A mod with a folder of its own has its place there (data/mods.js).
import mods from './mods.js';

export default {
  ...mods('places'),
  gaugeCluster: { name: 'Gauge cluster', now: 'Standard', options: { mazdaspeed: 'Mazdaspeed' } },
  centerPanel: { name: 'Center panel', now: 'Cut, with transceiver', options: { factory: 'Factory, with airbag switch' } },
  headlights: { name: 'Headlights', now: 'Aftermarket, with light rings', options: { factory: 'Factory' } },
  rearLights: { name: 'Rear lights', now: 'Aftermarket, smoked', options: { factory: 'Factory' } },
  latchCaps: { name: 'Soft top latch caps', now: 'Missing', options: { fitted: 'Fitted' } },
};
