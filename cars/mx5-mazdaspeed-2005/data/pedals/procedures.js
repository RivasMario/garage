// Moving parts of the pedal: pedalSwing turns around the pedal bolt (negative = pressed), pedalSlide goes forward with the push rod.
const pedalHeight = ['Pedal height', '6.89–7.08\u00a0in (175\u2060–\u2060180\u00a0mm)'], pedalPlay = ['Free play', '0.03–0.12\u00a0in (0.6\u2060–\u20603.1\u00a0mm)'];
const pedalSwing = ['pedalPad', 'pedalStopper', 'pedalBushings', 'pedalClevisPin'], pedalSlide = ['pedalClevis', 'pedalPushRod', 'pedalLocknutC', 'pedalMasterPiston'];
const pedalPivot = { pivot: [5.74, -0.831, -6.39], axis: [1, 0, 0] };
const pedalPress = { kind: 'swing', ...pedalPivot, deg: -23.5, stay: true, also: [{ parts: pedalSlide, out: [0, 0, 0.162] }] };
const pedalTouch = { kind: 'swing', ...pedalPivot, deg: -3.2, also: [{ parts: pedalSlide, out: [0, 0, 0.022] }] };
const pedalSide = { from: [0.9, -3.08, -6.945], at: [5.2, -3.13, -6.445] }, pedalFaint = ['pedalBrake', 'pedalBrakeBracket', 'pedalBrakeSwitch', 'pedalAccelerator', 'pedalAcceleratorBracket', 'pedalColumnSupport', 'pedalSteeringBoot', 'pedalFootrest'];
const pedalSwitchView = { from: [4.57, -2.18, -9.245], at: [5.55, -0.98, -7.195] }, pedalRodView = { from: [4.57, -2.68, -7.545], at: [5.72, -1.23, -6.145] };
const pedalSwitchFaint = ['pedalBrake', 'pedalBrakeBracket', 'pedalBrakeSwitch'], pedalRodFaint = ['pedalBrake', 'pedalBrakeBracket', 'pedalBrakeSwitch', 'pedalBracket', 'pedalClutch'];
const pedalFootwell = { from: [4.4, -2.08, -11.045], at: [4.9, -2.48, -6.445] };
const pedalGap = { from: [4.93, -3.225, -7.248], to: [4.93, -3.225, -7.248], follow: true }, pedalArm = [5.27, -2.78, -6.745];
const pedalMatView = { from: [3.4, 0.6, -13.2], at: [4.4, -5.1, -8.9] }, pedalMatOut = [[0, 0.35, 0], [-0.3, 0.9, 0]];
const pedalNear = { from: [3.28, -2.98, -7.845], at: [5.13, -3.18, -7.045] };
const pedalUnplugged = { parts: ['pedalClutchPlug'], pivot: [5.064, -0.9, -7.422], axis: [0, 0.883, 0.469], deg: 20 };

export default {
  preparePedalCheck: {
    name: 'Prepare the car', safety: ['pedalPark'],
    steps: [
      { do: 'Set the parking brake.', specs: [['Engine', 'Off'], ['Shifter', 'Neutral']],
        stuck: ['Rock the car by hand. It must not roll.'], view: pedalFootwell },
      { part: 'floorMat', do: 'Take the driver’s floor mat out.', specs: [['Carpet', 'Stays in']], removes: ['floorMat'], motion: { kind: 'pull', out: pedalMatOut },
        stuck: ['Pull the carpet flat against the firewall. A fold changes the measurement.'], view: pedalMatView, was: { floorMat: [4.36, -5.27, -9.2] } },
    ],
  },

  adjustPedalHeight: {
    name: 'Adjust pedal height', safety: ['pedalPark'],
    steps: [
      { part: 'pedalClutchPlug', do: 'Disconnect the clutch switch connector.', tools: ['flashlight'], specs: [['Where', 'Rear end of the clutch switch, above the pedal']],
        stuck: ['Lie on your back with your head in the footwell and use a flashlight.', 'Pull on the connector, not on the wires.'], view: pedalSwitchView, seeThrough: pedalSwitchFaint, pose: pedalUnplugged, was: { pedalClutchPlug: [5.35, -0.87, -7.52] } },
      { part: 'pedalLocknutA', do: 'Loosen the clutch switch locknut.', tools: ['wrench14?'], specs: [['Where', 'On the clutch switch, against the bracket']],
        stuck: ['Hold the clutch switch so it doesn’t turn with the nut.'], view: pedalSwitchView, seeThrough: pedalSwitchFaint, motion: { kind: 'turn', deg: 180, run: 0.03 }, was: { pedalLocknutA: [5.61, -1.15, -6.95] } },
      { part: 'pedalClutchSwitch', do: 'Turn the clutch switch until the pedal height is correct.', tools: ['ruler'], specs: [pedalHeight, ['Clockwise', 'Lowers the pedal', 'check'], ['Counterclockwise', 'Raises the pedal', 'check'], ['Seen from', 'Rear end of the switch', 'check']],
        stuck: ['Turn it a little at a time and measure after each turn.', 'Measure from the middle of the pad straight across to the carpet.', 'If the switch doesn’t turn, loosen the locknut further.'], view: pedalSwitchView, seeThrough: pedalSwitchFaint,
        motion: { kind: 'turn', deg: -360, run: -0.04, center: [5.614, -1.048, -7.144], also: [{ parts: ['pedalClutch', ...pedalSwing], ...pedalPivot, deg: -4.2 }, { parts: pedalSlide, out: [0, 0, 0.029] }] }, was: { pedalClutchSwitch: [5.61, -1.03, -7.14] } },
      { part: 'pedalLocknutA', do: 'Tighten the clutch switch locknut.', tools: ['wrench14?', 'torqueIn'], specs: [['Torque', '122–156 in-lb (13.8–17.6 N·m)']],
        stuck: ['Hold the clutch switch so it doesn’t turn with the nut.', 'Measure the pedal height again once the nut is tight.', 'If a socket doesn’t fit over the switch, use a crowfoot wrench at a right angle to the torque wrench.'], view: pedalSwitchView, seeThrough: pedalSwitchFaint, motion: { kind: 'turn', deg: -180, run: -0.03, fit: true }, was: { pedalLocknutA: [5.61, -1.15, -6.95] } },
      { part: 'pedalClutchPlug', do: 'Connect the clutch switch connector.', tools: [], specs: [['Then', 'Measure the free play']],
        stuck: ['Push it on until it locks.', 'Pull lightly on the connector. It must stay on.'], view: pedalSwitchView, seeThrough: pedalSwitchFaint, pose: { ...pedalUnplugged, deg: 0 }, was: { pedalClutchPlug: [5.35, -0.87, -7.52] } },
    ],
  },

  adjustFreePlay: {
    name: 'Adjust free play', safety: ['pedalPark', 'pedalFreePlay'],
    steps: [
      { part: 'pedalPushRod', do: 'Mark the top of the push rod with white paint.', tools: ['flashlight', 'paintMarker'], specs: [['Where', 'Between the firewall and the clevis']],
        stuck: ['Lie on your back with your head in the footwell and use a flashlight.', 'The mark shows how far the rod has turned.'], view: pedalRodView, seeThrough: pedalRodFaint, was: { pedalPushRod: [5.74, -1.22, -5.88] } },
      { part: 'pedalLocknutC', do: 'Loosen the push rod locknut.', tools: ['wrench12?', 'pliers'], specs: [['Direction', 'Clockwise, seen from the seat', 'check'], ['Hold', 'Push rod, with pliers', 'check']],
        stuck: ['The nut turns away from the clevis, toward the firewall.', 'Grip the push rod on its hex so the pliers don’t mark the thread.'], view: pedalRodView, seeThrough: pedalRodFaint, motion: { kind: 'turn', deg: 180, run: 0.02 }, was: { pedalLocknutC: [5.74, -1.22, -6.22] } },
      { part: 'pedalPushRod', do: 'Turn the push rod until the free play is correct.', tools: ['pliers', 'ruler'], specs: [pedalPlay, ['Clockwise', 'Less free play', 'check'], ['Counterclockwise', 'More free play', 'check'], ['Seen from', 'Driver’s seat', 'check'], ['One turn', 'About 0.1\u00a0in at the pedal', 'check']],
        stuck: ['Turn it a quarter turn at a time and measure again.', 'Press the pedal by hand to feel the free play.', 'Never adjust the free play down to zero.'], view: pedalRodView, seeThrough: pedalRodFaint, motion: { kind: 'turn', deg: 360, run: 0.02, center: [5.74, -1.22, -5.945] }, was: { pedalPushRod: [5.74, -1.22, -5.88] } },
      { part: 'pedalClutch', with: pedalSwing, do: 'Press the pedal all the way down and measure from the pad to the carpet.', tools: ['ruler'], specs: [['Distance', '2.68\u00a0in (68\u00a0mm) or more'], ['Measure to', 'Sloped part of the carpet, at a right angle']],
        stuck: ['Have a helper hold the pedal down.', 'If the distance is too short, check the pedal height and the free play again.'], view: pedalSide, seeThrough: pedalFaint, motion: pedalPress, measure: { from: [5.2, -3.727, -5.628], to: [5.2, -3.225, -7.248], follow: true }, was: { pedalClutch: [5.4, -2.11, -6.75] } },
      { part: 'pedalLocknutC', do: 'Tighten the push rod locknut.', tools: ['wrench12?', 'pliers', 'torqueIn'], specs: [['Torque', '105–147 in-lb (11.8–16.6 N·m)'], ['Direction', 'Counterclockwise, seen from the seat', 'check'], ['Hold', 'Push rod, with pliers', 'check']],
        stuck: ['The nut turns freely for a while before it meets the clevis.', 'Watch the paint mark. The push rod must not turn with the nut.', 'If a socket doesn’t fit, use a crowfoot wrench at a right angle to the torque wrench.'], view: pedalRodView, seeThrough: pedalRodFaint, motion: { kind: 'turn', deg: -180, run: -0.02, fit: true }, was: { pedalLocknutC: [5.74, -1.22, -6.22] } },
      { part: 'pedalPad', do: 'Measure the pedal height again.', tools: ['ruler'], specs: [pedalHeight, ['From', 'Middle of the pad surface'], ['To', 'Carpet on the firewall, straight across']],
        stuck: ['Let go of the pedal before you measure.', 'If the height has changed, adjust it and check the free play again.'], view: pedalSide, seeThrough: pedalFaint, measure: { from: [5.2, -3.225, -5.473], to: [5.2, -3.225, -7.248] }, was: { pedalPad: [5.2, -3.27, -7.16] } },
    ],
  },

  testClutchPedal: {
    name: 'Test the pedal', safety: ['clusterRunning'],
    steps: [
      { part: 'pedalClutch', with: pedalSwing, do: 'Press the pedal by hand until the clutch resists and measure how far the pad moved.', tools: ['ruler'], specs: [['Total free play', '0.20–0.51\u00a0in (5\u2060–\u206013\u00a0mm)']],
        stuck: ['Hold the ruler still next to the pad.', 'Use your hand. Your foot is too strong to feel the change.'], view: pedalNear, seeThrough: pedalFaint, motion: pedalTouch, measure: pedalGap, label: pedalArm, was: { pedalClutch: [5.4, -2.11, -6.75] } },
      { part: 'pedalClutch', with: pedalSwing, do: 'Start the engine with the clutch pedal all the way down.', specs: [['Shifter', 'Neutral'], ['Clutch', 'Releases fully'], ['Pedal', 'Returns by itself']],
        stuck: ['The starter only runs with the pedal fully pressed.', 'If the pedal stays down, pull it up by hand and have the clutch hydraulics checked.'], view: pedalSide, seeThrough: pedalFaint, motion: { ...pedalPress, stay: false }, was: { pedalClutch: [5.4, -2.11, -6.75] } },
    ],
  },

  fitFloorMat: {
    name: 'Fit floor mat', safety: ['pedalPark'],
    steps: [
      { part: 'floorMat', do: 'Put the driver’s floor mat back.', specs: [['Pedals', 'Must not touch the mat']], fits: ['floorMat'], motion: { kind: 'fit', out: pedalMatOut },
        stuck: ['Press each pedal all the way down and check that the mat stays clear.'], view: pedalMatView, was: { floorMat: [4.36, -5.27, -9.2] } },
    ],
  },
};
