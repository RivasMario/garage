// Places on the car where one of several parts can sit. Example and fields: data/fitted.js
export default {
  frontLeft: {
    name: 'Front left corner',
    button: ['Show pre-loss', 'Show collision damage'],
    now: 'Collision damaged (as-is)',
    options: { straight: 'Pre-loss / repaired' },
    replay: {
      label: 'Replay impact',
      vector: { from: [13.5, 5.8, 17.5], to: [7.0, 5.0, 6.4] },
      stages: [
        [0.02, 0.30, ['bumperFront'], 'Primary contact: bumper end pushed in & down'],
        [0.16, 0.48, ['wheelFront', 'fenderFront'], 'Wheel setback (~3.5 cm, -6° camber) & fender crush'],
        [0.38, 0.72, ['frameRails'], 'Left boxed frame rail V-buckle behind spring tower'],
        [0.58, 0.86, ['door', 'mirror'], 'Fender folds door lip & snaps manual mirror'],
        [0.74, 0.98, ['doorGlass'], 'Upper driver door window frame bows outward'],
      ],
    },
  },
};
