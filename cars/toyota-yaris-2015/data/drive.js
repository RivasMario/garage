// Interactive Drive mode config for 2015 Toyota Yaris L 5-Door (XP130, 1.5L 1NZ-FE, U340E 4-speed auto).
// Coordinates in model units (1 = 10 cm), driver's side (+X); right-hand twins (_r) are mirrored automatically.
const hub = [7.4, 3.04, 0], rear = [7.4, 3.04, -25.1], column = [0, -0.34, 0.94];
const running = [
  'wheelFront', 'wheelRear', 'frontRotor', 'frontCaliper', 'frontStrut', 'frontLowerArm',
  'rearAxleBeam', 'rearShock', 'rearDrum', 'steeringWheel', 'driverAirbag', 'engine1nzfe',
];
export default {
  // U340E 4-speed automatic + 4.12 final drive; 1.5L 1NZ-FE (106 hp @ 6000, 140 N·m @ 4200)
  gears: [2.85, 1.55, 1.00, 0.70], reverse: 2.34, axle: 4.12, idle: 700, most: 6400, top: 47.0, back: 11.0,
  radius: 0.304, base: 2.510, track: 1.48, lock: 38.0, turns: 3.1, half: 8.45, nose: 7.5,
  power: { torque: [[700, 92], [1500, 114], [2500, 128], [3500, 136], [4200, 140], [5500, 132], [6400, 118]], stall: 2200, boost: 1.9, shift: 0.25, keeps: 0.84, drag: 35, inertia: 0.08 },
  chassis: { mass: 1060, front: 0.61, high: 0.54, spin: 1850, pitch: 1750, roll: 440, swing: { front: 1.45, rear: 1.55 }, damping: 0.32, heavyNose: 0.0025, bar: { front: 16000, rear: 8000 }, center: { front: 0.08, rear: 0.26 }, travel: 0.09, wheels: { front: 32, rear: 30 }, brakes: 1.15 },
  tires: { grip: 0.94, side: 0.85, fades: 0.08, peak: 9, rear: 0.90, shape: 1.35, spring: 195000, damper: 300, roll: 0.011, air: 0.56 },
  pivot: { low: [6.0, 2.30, 0], high: [5.0, 8.0, -0.4] }, axis: [0, 3.04, -25.1], bar: 0.5,
  moves: [
    { nodes: ['wheel_front', 'front_rotor'], by: 'front', at: hub, axis: [1, 0, 0], on: 'hub' },
    { nodes: ['front_caliper'], on: 'hub' },
    { nodes: ['wheel_rear', 'rear_drum'], by: 'rear', at: rear, axis: [1, 0, 0], on: 'axle' },
    { nodes: ['rear_axle_beam', 'rear_brake_shoes', 'rear_wheel_cylinder'], on: 'axle' },
    { nodes: ['steering_wheel', 'driver_airbag'], by: 'steering', at: [3.50, 8.68, -9.35], axis: column },
  ],
  links: [
    { nodes: ['front_lower_arm'], from: [3.9, 2.3, 0], to: [6.0, 2.3, 0] },
    { nodes: ['front_strut'], from: [5.0, 8.0, -0.4], to: [5.8, 3.2, 0] },
    { nodes: ['rear_shock'], from: [5.3, 6.8, -25.6], to: [5.3, 2.7, -25.5], end: 'axle' },
  ],
  lamps: [
    { nodes: ['headlight'], on: ['headlight'], by: 'low', color: 0xfff8ea, power: 2.5, at: [6.2, 7.0, 6.5], faces: [0.15, 0, 1], size: 3.0 },
    { nodes: ['headlight'], on: ['headlight'], by: 'high', color: 0xffffff, power: 5.0, at: [5.8, 7.0, 6.6], faces: [0, 0, 1], size: 4.0 },
    { nodes: ['headlight'], on: ['headlight'], by: 'turn', color: 0xff8c12, power: 2.0, at: [6.9, 7.0, 5.8], faces: [0.4, 0, 0.9], size: 2.0 },
    { nodes: ['taillight'], on: ['taillight'], by: 'tail', color: 0xff1006, power: 2.2, at: [7.4, 8.6, -31.8], faces: [0.2, 0, -1], size: 2.6 },
    { nodes: ['taillight'], on: ['taillight'], by: 'stop', color: 0xff0800, power: 3.2, at: [7.4, 8.6, -31.8], faces: [0.2, 0, -1], size: 2.8 },
  ],
  views: [
    { name: 'Car', from: [32, 16, 28], at: [0, 6.0, -12] },
    { name: 'Front wheel', from: [18, 7.5, 12], at: [6.2, 3.2, 0] },
    { name: 'Behind', from: [18, 14, -58], at: [0, 6.5, -24] },
    { name: 'Driver’s seat', inside: true, from: [3.5, 11.4, -13.2], at: [3.5, 9.0, -5.0] },
    { name: 'Underneath', from: [28, 16, 18], at: [0, 3.5, -11], only: running },
  ],
};
