// Parts that move or fade together on the 1995 GMC Sonoma Extended Cab.
export const hood = {
  file: 'body',
  parts: ['hood'],
  pose: { pivot: [0, 10.4, -5.65], axis: [1, 0, 0], deg: -50 },
};

export const together = [
  ['steeringWheel', 'steeringColumn', 'multifunctionSwitch'],
  ['airCleaner', 'tbiUnit'],
];

export { isWiring } from '../../../data/groups.js';
