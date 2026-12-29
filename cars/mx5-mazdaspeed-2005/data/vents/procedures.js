export default {
  ventUpperPad: {
    name: 'Fit upper felt pad', supplies: ['Self-adhesive felt or velvet, black, 1 mm thick', 'Isopropyl alcohol'],
    steps: [
      { part: 'vent_cl_ball', do: 'Point the ball all the way down.', tools: [],
        stuck: ['Push it by the button in the middle.', 'The upper side of the ball shows now.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: 40 }, view: { from: [1, 2.804, -12.437], at: [0.65, 0.579, -10.803] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_ball', do: 'Wipe the upper side of the ball with alcohol. Let it dry.', tools: ['lintCloth'], specs: [['Cleaner', 'Isopropyl alcohol']],
        stuck: ['Put the alcohol on the cloth, not on the vent.', 'The pad doesn’t stick to dust or dash cleaner.'], view: { from: [1, 2.804, -12.437], at: [0.65, 0.579, -10.803] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_pad_top', do: 'Cut a small felt pad. Stick it on the ball, close to the ring.', tools: ['scissors', 'tweezers'], specs: [['Size', '15 × 8 mm, 1 mm thick', 'check'], ['Where', 'Top center of the ball']],
        stuck: ['Round the corners so they don’t lift.', 'Hold the pad with tweezers.', 'Press it down for 30 seconds.'], fits: ['vent_cl_pad_top'], view: { from: [1, 2.804, -12.437], at: [0.65, 0.579, -10.803] }, motion: { kind: 'fit', out: [[0, 0.12, -0.1], [0, 0.36, -0.3]] }, was: { vent_cl_pad_top: [0.65, 0.74, -10.6] } },
      { part: 'vent_cl_ball', do: 'Point the ball straight out again. The pad slides in behind the ring.', specs: [['Feel', 'Firm, but it still turns by hand']],
        stuck: ['If the pad catches on the ring, press it flat and turn the ball slowly.', 'If the ball is too stiff, take the pad off and use thinner felt.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: 0 }, view: { from: [1, 2.804, -12.437], at: [0.65, 0.579, -10.803] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
    ],
  },
  ventLowerPad: {
    name: 'Fit lower felt pad', supplies: ['Self-adhesive felt or velvet, black, 1 mm thick', 'Isopropyl alcohol'],
    steps: [
      { part: 'vent_cl_ball', do: 'Point the ball all the way up.', tools: [],
        stuck: ['Push it by the button in the middle.', 'The lower side of the ball shows now.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: -40 }, view: { from: [1, 0.023, -13.562], at: [0.65, 0.486, -10.84] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_ball', do: 'Wipe the lower side of the ball with alcohol. Let it dry.', tools: ['lintCloth'], specs: [['Cleaner', 'Isopropyl alcohol']],
        stuck: ['Put the alcohol on the cloth, not on the vent.'], view: { from: [1, 0.023, -13.562], at: [0.65, 0.486, -10.84] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_pad_bottom', do: 'Cut a second pad. Stick it on the ball, close to the ring.', tools: ['scissors', 'tweezers'], specs: [['Size', '15 × 8 mm, 1 mm thick', 'check'], ['Where', 'Bottom center of the ball']],
        stuck: ['Round the corners so they don’t lift.', 'Press it down for 30 seconds.'], fits: ['vent_cl_pad_bottom'], view: { from: [1, 0.023, -13.562], at: [0.65, 0.486, -10.84] }, motion: { kind: 'fit', out: [[0, -0.12, -0.1], [0, -0.36, -0.3]] }, was: { vent_cl_pad_bottom: [0.65, 0.23, -10.8] } },
      { part: 'vent_cl_ball', do: 'Point the ball straight out again.', specs: [['Feel', 'Firm, but it still turns by hand']],
        stuck: ['If the ball is too stiff now, take one pad off or use thinner felt.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], pivot: [0.65, 0.514, -10.775], axis: [-1, 0, 0], deg: 0 }, view: { from: [1, 0.023, -13.562], at: [0.65, 0.486, -10.84] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
    ],
  },
  removeVent: {
    name: 'Remove air vent', safety: ['ventCold', 'ventPry'],
    steps: [
      { part: 'vent_cl_ring', do: 'Warm the ring and the dashboard around it.', tools: ['hairDryer'], specs: [['Heat', 'Low'], ['Until', 'Warm to the touch']],
        stuck: ['Keep the dryer moving. Too much heat marks the dashboard.'], view: { from: [1.15, 2.027, -13.183], at: [0.65, 0.514, -10.775] }, was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
      { part: 'vent_cl_clips', do: 'Slide the card in between the ring and the dashboard on the right side. Push the clip away from the vent.', tools: ['plasticCard'], specs: [['Depth', 'About 1 inch', 'check'], ['Where', 'Right side, 3 o’clock', 'check']],
        stuck: ['Start just above the clip and work the card down onto it.', 'Wiggle the card until that side of the vent comes loose.'], view: { from: [-0.35, 1.784, -12.85], at: [0.65, 0.495, -10.729] }, seeThrough: ['dash_upper', 'vent_cl_housing', 'vent_cl_felt'], was: { vent_cl_clips: [0.65, 0.5, -10.74] } },
      { part: 'vent_cl_clips', do: 'Do the same on the left side.', tools: ['plasticCard'], specs: [['Where', 'Left side, 9 o’clock', 'check']],
        stuck: ['Leave the first half of the card in place so that clip doesn’t catch again.'], view: { from: [1.65, 1.784, -12.85], at: [0.65, 0.495, -10.729] }, seeThrough: ['dash_upper', 'vent_cl_housing', 'vent_cl_felt'], label: [1.04, 0.528, -10.809], was: { vent_cl_clips: [0.65, 0.5, -10.74] } },
      { part: 'vent_cl_housing', do: 'Pull the vent straight out.', tools: [],
        stuck: ['If it doesn’t move, a clip still holds. Go back to the card. Don’t pull harder.', 'Don’t pull on the thin vanes of the ball.'], with: ['vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt'], pose: { parts: ['vent_cl_housing', 'vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], move: [0, 0.413, -1.02] }, view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_housing: [0.65, 0.5, -10.69] } },
    ],
  },
  openVent: {
    name: 'Take the vent apart', supplies: ['Isopropyl alcohol'],
    steps: [
      { part: 'vent_cl_ring', do: 'Push the latches in through the slots in the housing. Pull the ring off.', tools: ['flatSmall'], specs: [['Latches', '4', 'check']],
        stuck: ['The ring comes off once two latches next to each other are free.', 'Warm the plastic first if it’s cold.'], pose: { parts: ['vent_cl_ring'], move: [0, 0.9, -2.225] }, view: { from: [4.85, 3.292, -13.643], at: [0.65, 1.02, -12.027] }, was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
      { part: 'vent_cl_ball', do: 'Lift the ball out of the housing.', tools: [],
        stuck: ['Note which way up it sits.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], move: [0, 0.656, -1.622] }, view: { from: [4.85, 3.292, -13.643], at: [0.65, 1.02, -12.027] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_felt', do: 'Peel the old felt strips off. Clean off the glue with alcohol.', tools: ['scraper'], specs: [['Strips', '4', 'check']],
        stuck: ['Take a photo first. The new strips go in the same places.', 'Peel off any pads stuck on the ball too.'], view: { from: [1.75, 2.42, -13.887], at: [0.65, 0.907, -11.748] }, seeThrough: ['vent_cl_ring', 'vent_cl_ball'], removes: ['vent_cl_felt'], was: { vent_cl_felt: [0.65, 0.5, -10.72] } },
    ],
  },
  fitFeltStrips: {
    name: 'Fit new felt strips', supplies: ['Self-adhesive velvet or felt, black, 1 mm thick'],
    steps: [
      { part: 'vent_cl_felt', do: 'Cut new strips to the size of the old ones. Stick them in the same places.', tools: ['scissors'], specs: [['Strips', '4', 'check'], ['Type', 'Self-adhesive, 1 mm thick', 'check']],
        stuck: ['Let the housing dry before you stick them on.', 'Press each strip down for 30 seconds.'], fits: ['vent_cl_felt'], view: { from: [1.75, 2.42, -13.887], at: [0.65, 0.907, -11.748] }, seeThrough: ['vent_cl_ring', 'vent_cl_ball'], was: { vent_cl_felt: [0.65, 0.5, -10.72] } },
      { part: 'vent_cl_ball', do: 'Put the ball in the housing.', tools: [],
        stuck: ['Set it in straight so it doesn’t push the strips off.'], pose: { parts: ['vent_cl_ball', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], move: [0, 0.413, -1.02] }, view: { from: [4.85, 3.292, -13.643], at: [0.65, 1.02, -12.027] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
      { part: 'vent_cl_ring', do: 'Hold the ring on without latching it. Turn the ball in every direction.', specs: [['Feel', 'Firm, but it still turns by hand']],
        stuck: ['Too stiff: trim the strips. Too loose: use thicker felt.', 'Check it now. The latches wear each time the ring comes off.'], pose: { parts: ['vent_cl_ring'], move: [0, 0.469, -1.159] }, view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
      { part: 'vent_cl_ring', do: 'Press the ring on until all latches click.', specs: [['Latches', '4', 'check']],
        stuck: ['Line the latches up with the slots in the housing.'], pose: { parts: ['vent_cl_ring'], move: [0, 0.413, -1.02] }, view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
    ],
  },
  setVentClips: {
    name: 'Tighten the vent clips', safety: ['ventDuct'],
    steps: [
      { part: 'vent_cl_clips', do: 'Check that both clips are in the opening and not broken.', tools: ['flashlight'], specs: [['Count', '2'], ['Where', 'Left and right side', 'check']],
        stuck: ['If a clip has fallen off, look for it in the opening.'], pose: { parts: ['vent_cl_housing', 'vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], move: [1.9, -.18, -1.15] }, view: { from: [-0.35, 1.784, -12.85], at: [0.65, 0.495, -10.729] }, was: { vent_cl_clips: [0.65, 0.5, -10.74] } },
      { part: 'vent_cl_clips', do: 'Bend each clip slightly toward the middle of the opening.', tools: ['needlePliers'], specs: [['Bend', 'About 1 mm', 'check']],
        stuck: ['Bend a little, fit the vent and try it. Too much bending breaks the clip.'], view: { from: [-0.35, 1.784, -12.85], at: [0.65, 0.495, -10.729] }, was: { vent_cl_clips: [0.65, 0.5, -10.74] } },
      { part: 'vent_cl_housing', do: 'Check the notch on each side of the vent for broken edges.', specs: [['Notches', '2, left and right', 'check']],
        stuck: ['If an edge is broken off, the clip can’t hold it. Replace the vent.'], view: { from: [4.65, 1.427, -11.7], at: [2.55, 0.333, -11.927] }, was: { vent_cl_housing: [0.65, 0.5, -10.69] } },
    ],
  },
  swapVent: {
    name: 'Get the new vent ready',
    steps: [
      { part: 'vent_cl_housing', do: 'Hold the new vent next to the old one. Compare the ring, the notches and the rear opening.', specs: [['Part', 'NE01-64-81X', 'check']],
        stuck: ['Check the color of the ring. The vent is sold with a black or a silver ring.', 'A 3D-printed vent with flaps can replace it. Print it in ASA or ABS. PLA softens in a hot car.'], with: ['vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt'], view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_housing: [0.65, 0.5, -10.69] } },
      { part: 'vent_cl_ball', do: 'Turn the ball of the new vent in every direction.', specs: [['Feel', 'Firm, but it still turns by hand']],
        stuck: ['Don’t fit a vent that is already loose.'], view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_ball: [0.65, 0.51, -10.8] } },
    ],
  },
  fitVent: {
    name: 'Fit air vent',
    steps: [
      { part: 'vent_cl_housing', do: 'Turn the vent so its notches point left and right. Push it straight in until both clips click.', tools: [], specs: [['Notches', 'Left and right', 'check']],
        stuck: ['Push on the ring with both hands, not on the ball.', 'If one side doesn’t click, take the vent out and look at that clip.'], with: ['vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt'], pose: { parts: ['vent_cl_housing', 'vent_cl_ring', 'vent_cl_ball', 'vent_cl_felt', 'vent_cl_pad_top', 'vent_cl_pad_bottom'], move: [0, 0, 0] }, view: { from: [3.25, 2.323, -12.848], at: [0.65, 0.739, -11.331] }, was: { vent_cl_housing: [0.65, 0.5, -10.69] } },
      { part: 'vent_cl_ring', do: 'Pull lightly on the ring.', specs: [['Must', 'Sit tight and even all around']],
        stuck: ['If it moves, press it in again on that side.'], view: { from: [1.15, 2.027, -13.183], at: [0.65, 0.514, -10.775] }, was: { vent_cl_ring: [0.65, 0.54, -10.84] } },
    ],
  },
};
