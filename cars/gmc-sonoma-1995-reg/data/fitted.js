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
        // ---- Teardown: exact real-life one-by-one order ----
        [0.00, 0.04, 'off', ['grille'], [0, 0, 4.5], '1. Remove 1994–97 grille'],
        [0.04, 0.08, 'off', ['bumperFrontHurt'], [0, -0.6, 4.8], '2. Remove damaged front bumper (exposes horns)'],
        [0.08, 0.12, 'off', ['hood', 'vacuumReservoirBall', 'underhoodLamp'], [0, 4.2, 0.8], '3. Unplug lamp/washer hoses, mark hinges & lift off hood'],
        [0.12, 0.16, 'off', ['fenderFrontHurt'], [4.4, 0.6, 0], '4. Unbolt & pull scrap left fender (bolts hide in the door opening)'],
        [0.16, 0.20, 'off', ['wheelFrontHurt'], [4.5, 0, 0], '5. Remove blown front-left wheel'],
        [0.20, 0.23, 'off', ['frontCaliper', 'frontBrakePads', 'frontBrakeHose'], [1.8, 1.4, -1.2], '6. Unbolt caliper & hang from rail (never by hose)'],
        [0.23, 0.26, 'off', ['frontShock'], [0, -3.8, 0], '7. Remove front shock FIRST (before touching spring)'],
        [0.26, 0.29, 'off', ['frontSwayLink'], [0, -2.2, 0.6], '8. Remove stabilizer bar end link'],
        [0.29, 0.32, 'off', ['tieRod', 'tieRodSleeve'], [0, -1.8, 1.2], '9. Pop outer tie-rod stud from spindle'],
        [0.32, 0.36, 'off', ['frontSpindle', 'frontRotor', 'frontWheelBearing'], [3.8, 0, 0], '10. Separate ball joints & pull spindle + rotor'],
        [0.36, 0.39, 'off', ['alignmentShims', 'upperControlArm', 'upperBallJoint'], [3.4, 0.8, 0], '11. Record/bag shims & remove upper control arm'],
        [0.39, 0.43, 'off', ['coilSpring', 'lowerControlArm', 'lowerBallJoint'], [0.8, -3.2, 0], '12. Chain spring, lower jack & remove coil + lower arm'],
        [0.43, 0.47, 'off', ['pitmanArm', 'steeringBox'], [0, -3.2, 0.8], '13. Unbolt 3 rail bolts & drop steering box + pitman arm'],
        // ---- Frame Machine ----
        [0.47, 0.57, 'pull', ['frameRails'], [0, 0, 0], '14. Frame rack: cold pull (mash + sway) → ≤3 mm & crack test'],
        // ---- Reassembly: exact reverse order, one by one ----
        [0.57, 0.61, 'on', ['steeringBox', 'pitmanArm'], [0, -3.2, 0.8], '15. Install reman steering box (55 ft-lb) & pitman arm'],
        [0.61, 0.65, 'on', ['coilSpring', 'lowerControlArm', 'lowerBallJoint'], [0.8, -3.2, 0], '16. Seat 6MP/7MP spring & lower arm (snug pivots only)'],
        [0.65, 0.68, 'on', ['alignmentShims', 'upperControlArm', 'upperBallJoint'], [3.4, 0.8, 0], '17. Bolt upper arm + saved shims (65 / 85 ft-lb)'],
        [0.68, 0.72, 'on', ['frontSpindle', 'frontRotor', 'frontWheelBearing'], [3.8, 0, 0], '18. Mount 94–95 spindle, 4.3L rotor (≤0.003" runout) & 12 ft-lb bearing preload'],
        [0.72, 0.75, 'on', ['tieRod', 'tieRodSleeve'], [0, -1.8, 1.2], '19. Connect 1995 tie rod (39 ft-lb; sleeve 168 in-lb) & inspect idler arm'],
        [0.75, 0.78, 'on', ['frontSwayLink'], [0, -2.2, 0.6], '20. Reinstall sway bar end link (150 in-lb)'],
        [0.78, 0.81, 'on', ['frontShock'], [0, -3.8, 0], '21. Install new 2WD front shock (20 ft-lb / 132 in-lb)'],
        [0.81, 0.84, 'on', ['frontCaliper', 'frontBrakePads', 'frontBrakeHose'], [1.8, 1.4, -1.2], '22. Fit caliper (37 ft-lb) & pump pedal firm'],
        [0.84, 0.87, 'on', ['wheelFront'], [4.5, 0, 0], '23. Mount wheel, ride-height LCA torque (85/72) & align'],
        [0.87, 0.90, 'on', ['door', 'doorGlass'], [2.5, 0, 0], '24. Fix/swap driver door & re-arch upper window frame'],
        [0.90, 0.93, 'on', ['fenderFront'], [4.4, 0.6, 0], '25. Hang 1994–2004 non-ZR2 left fender & align gaps'],
        [0.93, 0.95, 'on', ['mirror'], [2.5, 0, 0], '26. Bolt on D44 manual side mirror (3 nuts)'],
        [0.95, 0.97, 'on', ['hood', 'vacuumReservoirBall', 'underhoodLamp'], [0, 4.2, 0.8], '27. Refit hood on hinge marks & reconnect lamp/washer hoses'],
        [0.97, 0.985, 'on', ['bumperFront'], [0, -0.6, 4.8], '28. Refit 1994–97 front bumper'],
        [0.985, 1.00, 'on', ['grille'], [0, 0, 4.5], '29. Snap in 1994–97 grille — Queenie rebuilt!'],
      ],
    },
  },
};
