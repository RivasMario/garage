// What turns inside the engine, the gearbox and the rear axle: its parts, how they move in Drive, and the see-through views of them.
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
  ringGear: { name: 'Ring gear and differential case', ...under, nodes: ['ring_gear'], specs: [['Teeth', '40'], ['Diameter', '7.5 in (190 mm)']] },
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
  ringGear: { does: 'Turned by the pinion, it carries both axle shafts. The small gears in its case let one wheel turn faster in a curve. They are not modeled.' },
  pinionGear: { does: 'At the end of the driveshaft. It turns the ring gear sideways to the truck, about three times slower.' },
};
export const insideJoins = {
  crankPulley: { on: ['crankshaft'] }, crankshaft: { on: ['engineBlock'] }, pistons: { on: ['connectingRods'] }, connectingRods: { on: ['crankshaft'] }, camshaft: { on: ['engineBlock'] }, timingChain: { on: ['crankshaft', 'camshaft'] },
  valveGear: { on: ['engineBlock'] }, torqueConverter: { on: ['crankshaft'] }, gearInput: { on: ['trans4l60e'] }, gearOutput: { on: ['trans4l60e'] }, ringGear: { on: ['rearAxle'] }, pinionGear: { on: ['rearAxle'] },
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
  { nodes: ['ring_gear'], by: 'shaft', times: -13 / 40, at: [0, 3.44, L], axis: [1, 0, 0], on: 'axle' },
  { nodes: ['steering_shaft'], by: 'steering', at: [3.74, 7.36, -3.32], axis: [-.1197, -.3573, .9263] },
  { nodes: ['steering_rag_joint'], by: 'steering', at: [3.05, 5.3, 2.02], axis: [0, -.2419, .9703] },
];
export const insideBelts = wheels => [
  { node: 'serpentine_belt', pulleys: wheels.map(([, x, y, r, way]) => [x, y - up, r, way]), z: 2.74, wide: .17, turn: crank },
  { node: 'timing_chain', pulleys: [[0, 0, .19, 1], [0, 1.148, .38, 1]], z: 2.19, wide: .07, long: .12, turn: .19 },
];
const core = ['crankshaft', 'pistons', 'connectingRods', 'camshaft', 'timingChain', 'valveGear', 'crankPulley'], motor = [...core, 'serpentineBelt', 'alternator', 'powerSteeringPump', 'beltTensioner', 'waterPump', 'coolingFan'];
const line2 = ['torqueConverter', 'gearInput', 'gearOutput', 'driveshaft', 'pinionGear', 'ringGear', 'axleShaft'];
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
  { name: 'Steering', from: [17, 13, 9], at: [1, 5.8, -3.5], only: [...steers, ...rides.slice(0, 8)], through: ['steeringColumn'] },
];
