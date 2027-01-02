// What moves inside the engine, the gearbox, the rear axle and the steering box: its parts, how they move in Drive, and the see-through views of them.
// Made by car-src/gmc-sonoma-1995-ext/inside.py: what moves inside the 4.3L V6, seen from the middle of the crankshaft. 1 = 10 cm, angles in degrees of the crankshaft
export const engine = {at: [0, 5.2, 0], tilt: 0, stroke: 0.884, rod: 1.448, pistons: ['piston_'], rods: ['rod_'], cylinders: [{name: '1', bank: 45, throw: 45, z: 1.02}, {name: '2', bank: 135, throw: 15, z: 0.78}, {name: '3', bank: 45, throw: 165, z: -0.68}, {name: '4', bank: 135, throw: 135, z: -0.92}, {name: '5', bank: 45, throw: 285, z: -2.38}, {name: '6', bank: 135, throw: 255, z: -2.62}], valves: [
  {peak: 248, high: 0.105, parts: [{nodes: ['valve_ex_1'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_1'], at: [1.8905, 2.9121, 1.26], turn: -4.545}, {nodes: ['pushrod_ex_1'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 468, high: 0.105, parts: [{nodes: ['valve_in_1'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_in_1'], at: [1.8905, 2.9121, 0.78], turn: -4.545}, {nodes: ['pushrod_in_1'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 128, high: 0.105, parts: [{nodes: ['valve_ex_2'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_2'], at: [-1.8905, 2.9121, 1.02], turn: 4.545}, {nodes: ['pushrod_ex_2'], slide: [-0.4628, 0.4798, 0]}]},
  {peak: 348, high: 0.105, parts: [{nodes: ['valve_in_2'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_in_2'], at: [-1.8905, 2.9121, 0.54], turn: 4.545}, {nodes: ['pushrod_in_2'], slide: [-0.4628, 0.4798, 0]}]},
  {peak: 8, high: 0.105, parts: [{nodes: ['valve_ex_3'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_3'], at: [1.8905, 2.9121, -0.92], turn: -4.545}, {nodes: ['pushrod_ex_3'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 228, high: 0.105, parts: [{nodes: ['valve_in_3'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_in_3'], at: [1.8905, 2.9121, -0.44], turn: -4.545}, {nodes: ['pushrod_in_3'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 608, high: 0.105, parts: [{nodes: ['valve_ex_4'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_4'], at: [-1.8905, 2.9121, -1.16], turn: 4.545}, {nodes: ['pushrod_ex_4'], slide: [-0.4628, 0.4798, 0]}]},
  {peak: 108, high: 0.105, parts: [{nodes: ['valve_in_4'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_in_4'], at: [-1.8905, 2.9121, -0.68], turn: 4.545}, {nodes: ['pushrod_in_4'], slide: [-0.4628, 0.4798, 0]}]},
  {peak: 488, high: 0.105, parts: [{nodes: ['valve_ex_5'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_5'], at: [1.8905, 2.9121, -2.14], turn: -4.545}, {nodes: ['pushrod_ex_5'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 708, high: 0.105, parts: [{nodes: ['valve_in_5'], slide: [-0.3746, -0.9272, 0]}, {nodes: ['rocker_in_5'], at: [1.8905, 2.9121, -2.62], turn: -4.545}, {nodes: ['pushrod_in_5'], slide: [0.4628, 0.4798, 0]}]},
  {peak: 368, high: 0.105, parts: [{nodes: ['valve_ex_6'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_ex_6'], at: [-1.8905, 2.9121, -2.38], turn: 4.545}, {nodes: ['pushrod_ex_6'], slide: [-0.4628, 0.4798, 0]}]},
  {peak: 588, high: 0.105, parts: [{nodes: ['valve_in_6'], slide: [0.3746, -0.9272, 0]}, {nodes: ['rocker_in_6'], at: [-1.8905, 2.9121, -2.86], turn: 4.545}, {nodes: ['pushrod_in_6'], slide: [-0.4628, 0.4798, 0]}]},
] };

const bay = { file: 'inside', area: 'bay' }, under = { file: 'inside', area: 'under' }, six = k => [1, 2, 3, 4, 5, 6].map(i => k + i);
export const insideParts = {
  crankshaft: { name: 'Crankshaft and flexplate', ...bay, nodes: ['crankshaft'], specs: [['Stroke', '3.48 in (88.4 mm)'], ['Crank pins', 'Split by 30° in each pair, so it fires every 120°']] },
  pistons: { name: 'Pistons', ...bay, nodes: six('piston_'), specs: [['Bore', '4.00 in (101.6 mm)'], ['Firing order', '1-6-5-4-3-2'], ['Cylinder 1', 'Front, driver’s side']] },
  connectingRods: { name: 'Connecting rods', ...bay, nodes: six('rod_'), specs: [['Length', '5.70 in (144.8 mm) between centers']] },
  camshaft: { name: 'Camshaft', ...bay, nodes: ['camshaft'], specs: [['Speed', 'Half the speed of the crankshaft']] },
  timingChain: { name: 'Timing chain', ...bay, nodes: ['timing_chain'] },
  valveGear: { name: 'Valves, rocker arms and pushrods', ...bay, nodes: [...['valve_', 'rocker_', 'pushrod_'].flatMap(k => ['in_', 'ex_'].flatMap(e => six(k + e)))], specs: [['Valves', '2 per cylinder, 12 in all']] },
  torqueConverter: { name: 'Torque converter', ...under, nodes: ['torque_converter'] },
  gearInput: { name: 'Gearbox input drum (simplified)', ...under, nodes: ['gear_input'] },
  gearOutput: { name: 'Gearbox output shaft (simplified)', ...under, nodes: ['gear_output'] },
  ringGear: { name: 'Ring gear', ...under, nodes: ['ring_gear'], specs: [['Teeth', '40'], ['Diameter', '7.5 in (190 mm)'], ['Bolts', 'Left-hand thread, so they turn off clockwise. New ones each time (GM 2004)']] },
  diffCase: { name: 'Differential case and side bearings', ...under, nodes: ['diff_case'], specs: [['Type', 'Open, without the G80 locker'], ['Shape', 'After GM’s drawing for 2004. Sizes are estimates', 'check']] },
  diffBearingCaps: { name: 'Side bearing cups and caps', ...under, nodes: ['diff_bearing_caps'], specs: [['Before taking them off', 'Mark left and right: each cap fits only its own side'], ['Shape', 'Estimate', 'check']] },
  diffPinionShaft: { name: 'Differential pinion shaft (cross shaft)', ...under, nodes: ['diff_pinion_shaft'], specs: [['Held by', 'One small lock bolt']] },
  diffLockBolt: { name: 'Pinion shaft lock bolt', ...under, nodes: ['diff_lock_bolt'], specs: [['Torque', '27 ft-lb (36 N·m), with a new bolt (Chilton, 1994-95)'], ['Known trouble', 'It can snap. Use a 6-point socket']] },
  diffPinionGears: { name: 'Differential pinion gears (spider gears)', ...under, nodes: ['diff_gear_top', 'diff_gear_bottom'], specs: [['How many', '2, each with a thrust washer'], ['Teeth', '10 drawn, an estimate', 'check']] },
  diffSideGears: { name: 'Differential side gears', ...under, nodes: ['diff_side_gear'], specs: [['How many', '2, one on the splines of each axle shaft'], ['Teeth', '14 drawn, an estimate', 'check']] },
  axleClips: { name: 'Axle shaft C-clips', ...under, nodes: ['axle_clip'], specs: [['Place', 'In a groove at the inner end of each axle shaft, sunk into the side gear']] },
  steeringWorm: { name: 'Steering box worm shaft', ...under, nodes: ['steering_worm'], specs: [['Thread', 'Right-hand, about 8 mm per turn here. An estimate', 'check']] },
  steeringBalls: { name: 'Steering box balls', ...under, nodes: ['steering_balls'], specs: [['Number and size', 'Estimate', 'check']] },
  rackPiston: { name: 'Steering box rack piston (ball nut)', ...under, nodes: ['rack_piston'], specs: [['Damaged teeth or grooves', 'GM replaces it together with the worm shaft'], ['Drawn', 'Cut open on one side to show worm and balls. Size is an estimate', 'check']] },
  pitmanShaft: { name: 'Pitman shaft with its gear teeth', ...under, nodes: ['pitman_shaft'], specs: [['Real gear', 'Variable ratio: its teeth are not all alike. Drawn with one ratio', 'check']] },
  steeringValve: { name: 'Steering box control valve', ...under, nodes: ['steering_valve'], specs: [['Not drawn', 'The spool and the thin twisting bar inside it']] },
  steeringOilLeft: { name: 'Oil that helps steer left', ...under, nodes: ['steering_oil_rear'] },
  steeringOilRight: { name: 'Oil that helps steer right', ...under, nodes: ['steering_oil_front'] },
  pinionGear: { name: 'Pinion gear', ...under, nodes: ['pinion_gear'], specs: [['Teeth', '13'], ['Ratio', '40 to 13, or 3.08 to 1 (RPO GU4)']] },
};
export const insideDetails = {
  crankPulley: { does: 'Bolted to the front of the crankshaft. It drives the belt, and its rubber ring damps the shaking of the crankshaft.' },
  crankshaft: { does: 'Turns the up and down of the pistons into rotation. The flexplate at its back carries the torque converter and the teeth for the starter.' },
  pistons: { does: 'Burning fuel pushes each piston down once in two turns of the crankshaft.' },
  connectingRods: { does: 'Join each piston to its pin on the crankshaft.' },
  camshaft: { does: 'Sits above the crankshaft. Its copper-colored lobes lift the pushrods, which open the valves.' },
  timingChain: { does: 'Turns the camshaft once for every two turns of the crankshaft.' },
  valveGear: { does: 'A pushrod lifts one end of the rocker arm, the other end pushes the valve open. Intake valves are bright, exhaust valves are brass-colored.' },
  torqueConverter: { does: 'Passes the engine’s turning on to the gearbox through fluid. That lets the engine idle while the truck stands still.' },
  gearInput: { does: 'Turned by the fluid of the converter. It stands still when the truck does in Drive. The planetary gears behind it are not modeled.' },
  gearOutput: { does: 'Turns the driveshaft. In 1st gear it turns once for about three turns of the input drum.' },
  ringGear: { does: 'Turned by the pinion about three times slower. It is bolted to the differential case and takes it along.' },
  diffCase: { does: 'Turns with the ring gear and carries the cross shaft around. Through its two windows you can see the small gears.' },
  diffBearingCaps: { does: 'Hold the differential case in the axle housing. You see them once the cover is off.' },
  diffPinionShaft: { does: 'Goes around with the case and pushes the two small pinion gears along. It also keeps both axle shafts from sliding inward.' },
  diffLockBolt: { does: 'Keeps the cross shaft from sliding out. It has to come out before an axle shaft can.' },
  diffPinionGears: { does: 'Straight ahead they only go around with the case and push both side gears alike. In a curve they also turn on their shaft, so one wheel can run faster and the other slower by the same amount.' },
  diffSideGears: { does: 'Each one turns its own axle shaft. With no locker, both wheels get the same push, so one wheel on ice leaves the other with almost none.' },
  axleClips: { does: 'Keep the axle shafts, and with them the rear wheels, from sliding out.' },
  steeringWorm: { does: 'Turned by the steering wheel through the valve. Like a screw in a nut, it moves the rack piston forward or back.' },
  steeringBalls: { does: 'Roll between worm and nut, so there is very little rubbing. Two tubes lead them back to where they started.' },
  rackPiston: { does: 'A nut and a piston in one. The worm moves it, oil pressure pushes it the same way, and its teeth turn the pitman shaft.' },
  pitmanShaft: { does: 'Its teeth are moved by the rack piston. It comes out of the bottom of the box and swings the pitman arm.' },
  steeringValve: { does: 'When you turn the wheel, a thin bar inside twists a little. That opens the way for oil to one side of the piston. The harder you have to turn, the more oil pressure helps.' },
  steeringOilLeft: { does: 'Glows while its pressure helps. It pushes the piston forward, which steers left.' },
  steeringOilRight: { does: 'Glows while its pressure helps. It pushes the piston back, which steers right.' },
  pinionGear: { does: 'At the end of the driveshaft. It turns the ring gear sideways to the truck, about three times slower.' },
};
export const insideJoins = {
  crankPulley: { on: ['crankshaft'] }, crankshaft: { on: ['engineBlock'] }, pistons: { on: ['connectingRods'] }, connectingRods: { on: ['crankshaft'] }, camshaft: { on: ['engineBlock'] }, timingChain: { on: ['crankshaft', 'camshaft'] },
  valveGear: { on: ['engineBlock'] }, torqueConverter: { on: ['crankshaft'] }, gearInput: { on: ['trans4l60e'] }, gearOutput: { on: ['trans4l60e'] }, ringGear: { on: ['diffCase'] }, diffCase: { on: ['diffBearingCaps'] }, diffBearingCaps: { on: ['rearAxle'] }, diffPinionShaft: { on: ['diffCase', 'diffLockBolt'] }, diffLockBolt: { on: ['diffCase'] }, diffPinionGears: { on: ['diffPinionShaft', 'diffSideGears'] }, diffSideGears: { on: ['diffCase'] }, axleClips: { on: ['axleShaft', 'diffSideGears'] },
  steeringWorm: { on: ['steeringValve', 'steeringBalls'] }, steeringBalls: { on: ['rackPiston'] }, rackPiston: { on: ['steeringBox', 'pitmanShaft'] }, pitmanShaft: { on: ['steeringBox', 'pitmanArm'] }, steeringValve: { on: ['steeringBox', 'columnShaftJoint'] }, steeringOilLeft: { on: ['steeringBox', 'rackPiston'] }, steeringOilRight: { on: ['steeringBox', 'rackPiston'] }, pinionGear: { on: ['rearAxle'] },
};
const up = 5.2, crank = .78, line = { at: [0, up, -3.7], axis: [0, .0964, .9953] };
// `wheels` of the belt: x, y, radius, and 1 or -1 for one that runs on the back of the belt, in order around it. L: the rear axle
export const insideMoves = (L, wheels) => [
  ...wheels.map(([node, x, y, r, way]) => ({ nodes: [node].flat(), by: 'crank', times: way * crank / r, at: [x, y, 0], axis: [0, 0, 1] })),
  { nodes: ['crankshaft'], by: 'crank', at: [0, up, 0], axis: [0, 0, 1] },
  { nodes: ['camshaft'], by: 'cam', at: [0, up + 1.148, 0], axis: [0, 0, 1] },
  { nodes: ['torque_converter'], by: 'crank', ...line },
  { nodes: ['gear_input'], by: 'input', ...line },
  { nodes: ['gear_output'], by: 'shaft', ...line },
  { nodes: ['pinion_gear'], by: 'shaft', at: [0, 3.44, L], axis: [0, 0, 1], on: 'axle' },
  { nodes: ['ring_gear', 'diff_case', 'diff_pinion_shaft', 'diff_lock_bolt'], by: 'case', at: [0, 3.44, L], axis: [1, 0, 0], on: 'axle' },
  { nodes: ['diff_side_gear', 'axle_clip'], by: 'rear', at: [0, 3.44, L], axis: [1, 0, 0], on: 'axle' },
  ...[['diff_gear_top', -1.4], ['diff_gear_bottom', 1.4]].map(([node, times]) => ({ nodes: [node], by: 'case', at: [0, 3.44, L], axis: [1, 0, 0], and: { by: 'apart', times, axis: [0, 1, 0] }, on: 'axle' })), // 14 teeth on 10
  { nodes: ['diff_bearing_caps'], on: 'axle' },
  { nodes: ['rack_piston', 'steering_balls'], on: 'rack' },
  { nodes: ['pitman_shaft'], by: 'steering', times: .078, at: [2.55, 3.445, 3.1], axis: [0, .9703, .2419] },
  { nodes: ['steering_worm', 'steering_valve'], by: 'steering', at: [3.05, 5.3, 2.02], axis: [0, -.2419, .9703] },
  { nodes: ['steering_shaft'], by: 'steering', at: [3.74, 7.36, -3.32], axis: [-.1197, -.3573, .9263] },
  { nodes: ['steering_rag_joint'], by: 'steering', at: [3.05, 5.3, 2.02], axis: [0, -.2419, .9703] },
];
// The nut in the steering box: its way per radian of the steering wheel, and the oil before and behind it, which fills what it leaves free
export const insideRack = [0, .17 * .078 * .2419, -.17 * .078 * .9703];
const worm = q => [3.05, 5.3 - .2419 * q, 2.02 + .9703 * q];
export const insideLinks = [
  { nodes: ['steering_oil_rear'], from: worm(.925), to: worm(1.076), end: 'rack' },
  { nodes: ['steering_oil_front'], from: worm(1.92), to: worm(1.774), end: 'rack' },
];
export const insideLamps = [
  { nodes: ['steering_oil_rear'], on: ['steering_oil'], by: 'left', color: 0xff3a10, power: 1.6, one: true },
  { nodes: ['steering_oil_front'], on: ['steering_oil'], by: 'right', color: 0xff3a10, power: 1.6, one: true },
];
export const insideBelts = wheels => [
  { node: 'serpentine_belt', pulleys: wheels.map(([, x, y, r, way]) => [x, y - up, r, way]), z: 2.74, wide: .17, turn: crank },
  { node: 'timing_chain', pulleys: [[0, 0, .19, 1], [0, 1.148, .38, 1]], z: 2.19, wide: .07, long: .12, turn: .19 },
];
const core = ['crankshaft', 'pistons', 'connectingRods', 'camshaft', 'timingChain', 'valveGear', 'crankPulley'], motor = [...core, 'serpentineBelt', 'alternator', 'powerSteeringPump', 'beltTensioner', 'waterPump', 'coolingFan'];
const line2 = ['torqueConverter', 'gearInput', 'gearOutput', 'driveshaft', 'pinionGear', 'ringGear', ...['diffCase', 'diffBearingCaps', 'diffPinionShaft', 'diffLockBolt', 'diffPinionGears', 'diffSideGears', 'axleClips'], 'axleShaft'];
const box = ['steeringWorm', 'steeringBalls', 'pitmanShaft', 'steeringValve'], oil = ['steeringOilLeft', 'steeringOilRight'];
const steers = ['steeringWheel', 'airbagModule', 'steeringWheelNut', 'columnShaftJoint', 'steeringBox', 'pitmanArm', 'idlerArm', 'centerLink', 'tieRodInner', 'tieRodSleeve', 'tieRod', 'frontSpindle', 'frontRotor', 'frontCaliper'];
const rides = ['lowerControlArm', 'upperControlArm', 'lowerBallJoint', 'upperBallJoint', 'coilSpring', 'frontShock', 'frontSwayBar', 'frontSwayLink', 'leafSpring', 'rearShock', 'rearDrum', 'wheelCylinder', 'rearBrakeShoes'];
const cases = ['engineBlock', 'oilPan', 'valveCover', 'trans4l60e', 'transPan', 'rearAxle'];
// `through`: these are see-through. `spin`: what turns is shown slower than it is
export const insideViews = L => [
  { name: 'Insides', from: [29, 19, 17], at: [0, 5, L * .41], only: [...motor, ...line2, ...steers, ...rides], through: [...cases, 'steeringColumn'], spin: true },
  { name: 'Engine', from: [9.5, 8.2, 5.5], at: [0, 6.5, -.9], only: core, through: cases.slice(0, 3), spin: true },
  { name: 'Belt and fan', from: [5, 9.5, 12], at: [0, 7.1, 2], only: motor.slice(6), through: ['engineBlock'], spin: true },
  { name: 'Gearbox', from: [9, 8, -3], at: [0, 4.9, -7.2], only: [...line2, 'crankshaft'], through: cases.slice(3), spin: true },
  { name: 'Rear axle', from: [6.5, 7.2, L + 8], at: [0, 3.5, L + .3], only: [...line2, 'rearDrum', 'leafSpring', 'rearShock'], through: ['rearAxle'], spin: true },
  { name: 'Differential', from: [-1.9, 4.9, L - 3.1], at: [-.05, 3.44, L], only: line2.slice(4).filter(k => k !== 'diffCase'), through: ['diffCase'], spin: 8 },
  { name: 'Steering', from: [17, 13, 9], at: [1, 5.8, -3.5], only: [...steers, ...rides.slice(0, 8)], through: ['steeringColumn'] },
  { name: 'Steering box', from: [-.2, 7.4, 7.6], at: [2.9, 4.8, 3.3], only: [...box, ...oil, 'columnShaftJoint', 'rackPiston', 'pitmanArm', 'centerLink'], through: ['steeringBox'] },
];
