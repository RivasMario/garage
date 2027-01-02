// Interactive Drive mode config for Queenie (1995 GMC Sonoma SL Reg Cab Short Box 2WD, 4.3L LB4 TBI V6, 4L60-E, RPO GU4 3.08).
// Coordinates in model units (1 = 10 cm), driver's side (+X); right-hand twins (_r) are mirrored automatically.
import { engine, insideBelts, insideLamps, insideLinks, insideMoves, insideRack, insideViews } from './inside.js';

const hub = [7.0, 3.40, 0], rear = [7.0, 3.40, -27.5], column = [0, -0.2605, 0.9655];
const wheels = [[['water_pump_pulley', 'cooling_fan'], 0, 6.8, .58, -1], ['steering_pump_pulley', 2.55, 6.5, .6, 1], ['alternator_pulley', 2.03, 9, .355, 1], ['tensioner_pulley', -.46, 9.08, .45, -1], ['idler_pulley', -2.28, 8.38, .72, 1], ['crank_pulley', 0, 5.2, .78, 1]];
const running = [
  'wheelFront', 'wheelRear', 'frontRotor', 'frontCaliper', 'frontSpindle',
  'lowerControlArm', 'upperControlArm', 'coilSpring', 'frontShock', 'frontSwayBar', 'frontSwayLink',
  'steeringBox', 'pitmanArm', 'tieRod', 'tieRodInner', 'tieRodSleeve', 'centerLink', 'steeringWheel', 'airbagModule', 'steeringWheelNut', 'steeringColumn',
  'frontBrakePads', 'frontBrakeHose', 'frontWheelBearing', 'lowerBallJoint', 'upperBallJoint', 'idlerArm',
  'rearDrum', 'rearBrakeShoes', 'wheelCylinder', 'rearAxle', 'axleShaft', 'axleSeal', 'leafSpring', 'rearShock', 'driveshaft', 'trans4l60e',
];
export default {
  // 4L60-E 4-speed automatic + RPO GU4 3.08:1 rear axle; 4.3L LB4 TBI V6 (165 hp @ 4000, 319 N·m @ 2400)
  gears: [3.06, 1.63, 1.00, 0.70], reverse: 2.29, axle: 40 / 13, idle: 650, most: 4800, top: 44.0, back: 10.5,
  radius: 0.340, base: 2.751, track: 1.40, lock: 36.0, turns: 3.4, half: 8.6, nose: 8.6,
  power: { torque: [[600, 210], [1200, 275], [2000, 310], [2400, 319], [3200, 300], [4000, 272], [4800, 225]], stall: 1850, boost: 2.0, shift: 0.28, keeps: 0.80, drag: 55, inertia: 0.14 },
  chassis: { mass: 1480, front: 0.57, high: 0.66, spin: 3400, pitch: 3100, roll: 720, swing: { front: 1.38, rear: 1.60 }, damping: 0.30, heavyNose: 0.003, bar: { front: 22000, rear: 0 }, center: { front: 0.10, rear: 0.36 }, travel: 0.11, wheels: { front: 44, rear: 68 }, brakes: 1.05 },
  tires: { grip: 0.90, side: 0.82, fades: 0.10, peak: 10, rear: 0.85, shape: 1.35, spring: 220000, damper: 360, roll: 0.013, air: 0.78 },
  pivot: { low: [5.85, 2.55, 0], high: [5.65, 5.20, -0.05] }, axis: [0, 3.40, -27.5], bar: 0.55,
  // Collision-damage physics (active when "Show collision damage" is on): left-pull from -6° camber & 3.5 cm setback, bent-wheel wobble, soft leaking FL shock, and fender-rub drag
  damage: { pull: 0.22, wobble: 4.5, dampLeft: 0.30, rub: 35, top: 18.0, note: 'Collision damage active: severe left pull (-6° camber + 3.5 cm setback), bent LF wheel wobble, soft leaking FL shock, and fender rub (switch to "Show pre-loss" to compare straight!).' },
  moves: [
    { nodes: ['wheel_front', 'wheel_front_hurt'], by: 'front', at: hub, axis: [1, 0, 0], on: 'hub' },
    { nodes: ['front_rotor'], by: 'front', at: [7.0, 3.44, 0], axis: [1, 0, 0], on: 'hub' },
    { nodes: ['front_spindle', 'front_caliper', 'front_brake_pads', 'front_wheel_bearing'], on: 'hub' },
    { nodes: ['pitman_arm'], by: 'steering', times: 0.078, at: [2.55, 3.445, 3.10], axis: [0, 0.970, 0.242] },
    { nodes: ['idler_arm'], by: 'steering', times: 0.078, at: [-2.55, 3.445, 3.10], axis: [0, 0.970, 0.242] },
    { nodes: ['center_link'], on: 'relay' },
    { nodes: ['front_sway_bar'], by: 'bar', times: -0.25, at: [0, 2.45, 3.0], axis: [1, 0, 0] },
    { nodes: ['wheel_rear'], by: 'rear', at: rear, axis: [1, 0, 0], on: 'axle' },
    { nodes: ['rear_drum', 'axle_shaft'], by: 'rear', at: [7.0, 3.44, rear[2]], axis: [1, 0, 0], on: 'axle' },
    { nodes: ['rear_axle', 'axle_bearing', 'rear_brake_shoes', 'wheel_cylinder'], on: 'axle' },
    { nodes: ['steering_wheel', 'airbag_module', 'steering_wheel_nut'], by: 'steering', at: [3.70, 9.243, -9.996], axis: column },
    ...insideMoves(rear[2], wheels),
  ],
  engine, belts: insideBelts(wheels),
  relay: { at: [2.55, 3.445, 3.10], end: [2.55, 3.43, 1.92], axis: [0, 0.970, 0.242], times: 0.078 },
  rack: insideRack,
  links: [
    ...insideLinks,
    { nodes: ['tie_rod_inner', 'tie_rod_sleeve', 'tie_rod'], from: [1.30, 2.62, 2.25], start: 'relay', to: [5.66, 2.97, 1.64] },
    { nodes: ['lower_control_arm', 'lower_ball_joint'], from: [3.65, 2.66, 0], to: [5.85, 2.55, 0] },
    { nodes: ['upper_control_arm', 'upper_ball_joint'], from: [4.25, 5.72, 0], to: [5.65, 5.20, -0.05] },
    { nodes: ['coil_spring', 'front_shock'], from: [4.62, 5.30, 0], to: [4.62, 2.57, 0], end: 0.45 },
    { nodes: ['front_sway_link'], from: [4.85, 2.28, 0.86], start: 'bar', to: [4.85, 2.78, 0.86], end: 0.55 },
    { nodes: ['driveshaft'], by: 'shaft', times: -1, from: [0, 4.42, -11.75], to: [0, 3.44, -25.2], end: 'axle' },
    { nodes: ['rear_shock'], from: [3.15, 5.50, -30.3], to: [3.62, 2.62, -27.5], end: 'axle' },
    { nodes: ['front_brake_hose'], from: [4.14, 5.56, -2.00], to: [5.50, 4.00, -0.96] },
    { nodes: ['rear_brake_hose'], from: [1.60, 5.50, -25.00], to: [0, 4.70, -27.5], end: 'axle' },
  ],
  lamps: [
    ...insideLamps,
    { nodes: ['headlight'], on: ['headlight', 'chrome'], by: 'low', color: 0xfff5dc, power: 2.2, at: [6.0, 7.68, 7.3], faces: [0.1, 0, 1], size: 3.4 },
    { nodes: ['headlight'], on: ['headlight'], by: 'high', color: 0xffffff, power: 4.5, at: [5.5, 7.68, 7.4], faces: [0, 0, 1], size: 4.4 },
    { nodes: ['headlight'], on: ['amber'], by: 'park', color: 0xff8c12, power: 2.0, at: [7.2, 7.55, 6.7], faces: [0.4, 0, 0.9], size: 1.8 },
    { nodes: ['headlight'], on: ['amber'], by: 'turn', color: 0xff8c12, power: 4.0, at: [7.2, 7.55, 6.7], faces: [0.3, 0, 0.95], size: 2.5 },
    { nodes: ['taillight'], on: ['taillight'], by: 'tail', color: 0xff1006, power: 1.8, at: [7.7, 8.6, -37.9], faces: [0.15, 0, -1], size: 2.8 },
    { nodes: ['taillight'], on: ['headlight'], by: 'back', color: 0xf4f8ff, power: 2.2, at: [7.6, 7.85, -37.9], faces: [0, 0, -1], size: 2.2 },
    { nodes: ['cab_shell'], on: ['taillight'], by: 'stop', color: 0xff0800, power: 2.5, one: true, at: [0, 15.45, -19.0], faces: [0, 0, -1], size: 2.0 },
  ],
  views: [
    { name: 'Truck', from: [36, 18, 32], at: [0, 6.5, -13] },
    ...insideViews(rear[2]),
    { name: 'Front wheel', from: [20, 8.5, 14], at: [6.0, 3.8, 0] },
    { name: 'Behind', from: [20, 15, -66], at: [0, 7.0, -28] },
    { name: 'Driver’s seat', inside: true, from: [3.7, 13.4, -15.5], at: [3.6, 10.6, -7.0] },
    { name: 'Driveline', from: [32, 20, 20], at: [0, 4.0, -12], only: running },
  ],
};
