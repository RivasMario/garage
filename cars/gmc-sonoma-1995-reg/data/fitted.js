// Places on the car where one of several parts can sit. Example and fields: data/fitted.js
export default {
  frontLeft: {
    name: 'Front left corner',
    button: ['Show pre-loss', 'Show collision damage'],
    now: 'Collision damaged (as-is)',
    options: { straight: 'Pre-loss / repaired' },
    replay: {
      label: 'Impact',
      vector: { from: [13.5, 5.8, 17.5], to: [7.0, 5.0, 6.4] },
      stages: [
        [0.02, 0.30, ['bumperFront'], 'Primary contact: bumper end pushed in & down'],
        [0.16, 0.48, ['wheelFront', 'fenderFront'], 'Wheel setback (~3.5 cm, -6° camber) & fender crush'],
        [0.38, 0.72, ['frameRails'], 'Left boxed frame rail V-buckle behind spring tower'],
        [0.58, 0.86, ['door', 'mirror'], 'Fender folds door lip & snaps manual mirror'],
        [0.74, 0.98, ['doorGlass'], 'Upper driver door window frame bows outward'],
      ],
    },
    repair: {
      label: 'Repair',
      pulls: [
        { from: [4.2, 4.2, 6.8], to: [4.2, 4.2, 13.5] },  // forward mash pull
        { from: [4.3, 4.2, -1.5], to: [11.5, 4.2, -1.5] }, // outward sway pull
      ],
      stages: [
        [0.00, 0.12, 'off', ['bumperFrontHurt', 'grille'], [0, 0, 4.5], '1. Strip front bumper & grille (expose front horns)'],
        [0.10, 0.22, 'off', ['hood', 'fenderFrontHurt'], [3.8, 1.8, 0], '2. Remove hood & crushed left fender (expose buckle & shims)'],
        [0.20, 0.32, 'off', ['wheelFrontHurt', 'frontCaliper', 'frontShock'], [4.2, 0, 0], '3. Pull blown wheel, hang caliper & remove shock first'],
        [0.30, 0.44, 'off', ['frontSwayLink', 'tieRod', 'frontSpindle', 'frontRotor', 'upperControlArm', 'lowerControlArm', 'coilSpring', 'steeringBox', 'pitmanArm'], [3.6, -1.6, 0], '4. Strip bent 2WD arms, spring, spindle & steering box'],
        [0.44, 0.58, 'pull', ['frameRails'], [0, 0, 0], '5. Frame rack: cold pull (mash + sway) → ≤3 mm & dye crack test'],
        [0.58, 0.70, 'on', ['steeringBox', 'pitmanArm', 'lowerControlArm', 'coilSpring', 'upperControlArm'], [3.6, -1.6, 0], '6. Install steering box, 6MP/7MP spring & 2WD control arms'],
        [0.68, 0.80, 'on', ['frontSpindle', 'frontRotor', 'tieRod', 'frontSwayLink', 'frontShock', 'frontCaliper'], [4.0, 0, 0], '7. Install 1994–95 spindle, rotor, tie rod, new shocks & caliper'],
        [0.78, 0.87, 'on', ['wheelFront'], [4.2, 0, 0], '8. Fit straight wheel, ride-height LCA torque & 4-wheel alignment'],
        [0.85, 0.94, 'on', ['door', 'doorGlass', 'mirror', 'fenderFront'], [3.8, 0, 0], '9. Fix/swap door & window frame, hang non-ZR2 fender & D44 mirror'],
        [0.92, 1.00, 'on', ['hood', 'bumperFront', 'grille'], [0, 0, 4.5], '10. Refit hood, 1994–97 bumper & grille — Queenie rebuilt!'],
      ],
    },
  },
};
