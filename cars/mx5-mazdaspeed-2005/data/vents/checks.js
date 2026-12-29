export default {
  airVent: {
    start: 'hold',
    steps: {
      hold: { part: 'vent_cl_ball', do: 'Point the vent up and tap the dashboard next to it.', tools: [],
        stuck: ['All four round vents work the same way. Check the one that droops.', 'Take off a phone holder first. Its weight pulls the vent down.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: -25 }, view: { from: [1.15, 2.027, -13.183], at: [0.65, 0.514, -10.775] },
        ask: 'What does the vent do?', answers: [['It drops', 'ring'], ['It only drops on the road', 'ring'], ['It stays up, on the road too', 'fine'], ['None of these', 'none']], was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      ring: { part: 'vent_cl_ring', do: 'Hold the ring and try to move it.', tools: [],
        stuck: ['Pull lightly, then push it from side to side.', 'Watch the gap between the ring and the dashboard.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: 40 }, view: { from: [1.15, 2.027, -13.183], at: [0.65, 0.514, -10.775] },
        ask: 'What moves?', answers: [['Nothing, the ring is tight', 'wornFelt'], ['The whole vent, in the dashboard', 'looseVent'], ['Only the ring, on the vent', 'newVent'], ['None of these', 'none']], was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
    },
    ends: {
      wornFelt: { name: 'Worn felt', why: 'The ring is tight but the ball drops. The felt that holds the ball has probably worn smooth.', part: 'vent_cl_ball', parts: ['vent_cl_pad_top'],
        procedures: ['ventUpperPad'], after: { ask: 'Does the vent stay where you point it on a drive?', no: 'secondPad' } },
      secondPad: { name: 'One pad isn’t enough', why: 'The ball still drops with a pad on its upper side.', part: 'vent_cl_ball', parts: ['vent_cl_pad_bottom'],
        procedures: ['ventLowerPad'], after: { ask: 'Does the vent stay where you point it on a drive?', no: 'newStrips' } },
      newStrips: { name: 'Felt strips worn out', why: 'The ball still drops with two pads. The strips inside the vent need replacing.', part: 'vent_cl_felt', parts: ['vent_cl_felt'],
        procedures: ['removeVent', 'openVent', 'fitFeltStrips', 'fitVent'], after: { ask: 'Does the vent stay where you point it on a drive?', no: 'newVent' } },
      looseVent: { name: 'Vent loose in the dashboard', why: 'The whole vent moves, so its two clips don’t hold it tightly.', part: 'vent_cl_clips', parts: [],
        procedures: ['removeVent', 'setVentClips', 'fitVent'], after: { ask: 'Is the vent tight in the dashboard?', no: 'newVent' } },
      newVent: { name: 'Vent worn or broken', why: 'The vent doesn’t hold together or doesn’t hold its position.', part: 'vent_cl_housing', parts: ['vent_cl_housing'],
        procedures: ['removeVent', 'swapVent', 'fitVent'] },
      fine: { ok: true, name: 'Vent holds', why: 'It stays where you point it.' },
      none: { name: 'Cause not found', advice: ['Write down what each check showed.', 'Compare it with a vent that holds its position.', 'If you can’t turn the ball at all, look for something stuck between the ball and the ring.'] },
    },
  },
};
