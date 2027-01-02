// Parts that move or fade together on the 1995 GMC Sonoma Extended Cab.
import { shopOpens } from './shop.js';

export const hood = {
  file: 'body',
  parts: ['hood', 'vacuumReservoirBall', 'underhoodLamp'],
  pose: { pivot: [0, 10.6, -4.3], axis: [1, 0, 0], deg: -50 },
};

export const opens = shopOpens(-31.2, ['lmc_door_handle']);

export const together = [
  ['steeringWheel', 'airbagModule', 'airbagCoil', 'steeringColumn', 'multifunctionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews', 'tiltLever'],
  ['airCleaner', 'tbiUnit'],
];

export { isWiring } from '../../../data/groups.js';
