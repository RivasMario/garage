// Parts that move or fade together on the 2015 Toyota Yaris L 5-Door.
export const hood = {
  file: 'body',
  parts: ['hood'],
  pose: { pivot: [0, 9.8, -1.6], axis: [1, 0, 0], deg: -52 },
};

export const together = [
  ['driverAirbag', 'steeringWheel', 'spiralCable'],
  ['rearDrum', 'rearBrakeShoes', 'rearWheelCylinder'],
  ['ignitionCoils', 'sparkPlugs'],
];

export { isWiring } from '../../../data/groups.js';
