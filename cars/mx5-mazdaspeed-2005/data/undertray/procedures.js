import { bodyPanels } from '../sets.js';
// ---- constants, above `export default`
const trayBelow = { from: [6.2, -15, 10.38], at: [0, -6, 1.98] }, trayFront = { from: [1.6, -15.5, 13.68], at: [-0.4, -6.2, 3.98] }, trayCorner = { from: [7.4, -9.6, 7.98], at: [4.0, -4.6, 4.28] }, traySide = { from: [9.4, -10.4, 3.98], at: [4.2, -4.2, 2.33] }, trayRear = { from: [1.6, -15.2, -6.22], at: [0, -6, 0.08] }, trayDoorView = { from: [5.6, -12.6, 5.28], at: [2.7, -6.5, 1.78] };
const upTray = [[0, -0.35, 0], [0, -1.5, 0]], downTray = [[0, -0.35, 0], [0, -1.5, 0]];
const lowTray = y => ({ parts: ['underTray', 'trayOffcutD', 'trayOffcutP', 'trayCutLines'], move: [0, y, 0] });


// ---- procedures
export default {
  prepareUndertray: {
    name: 'Prepare mounting points', supplies: ['Undertray hardware, 9 bolts and 2 nuts', 'Penetrating oil'], safety: ['hotPipes'],
    steps: [
      { part: 'trayAirGuide', with: ['trayRearNuts'], do: 'Find the 11 mounting points: 3 at the front lower panel, 3 on each frame rail and 2 on the crossmember.', tools: ['flashlight'], specs: [['Front lower panel', '3 clips with threads', 'check'], ['Frame rails', '2 studs, 4 threads', 'check'], ['Crossmember', '2 threads', 'check']],
        stuck: ['Hold the undertray under the car. Each hole in it points to a mounting point.', 'Old bolts may still be in some of the threads. Remove them.', 'The front lower panel is bolted behind the bumper’s lower lip. If it is missing too, the front edge of the undertray has nothing to bolt to.'], view: trayBelow, seeThrough: [...bodyPanels], fits: ['trayAirGuide', 'trayPanelBolts', 'trayRearNuts'], was: { trayAirGuide: [0, -5.92, 5.02] } },
      { part: 'frameRailLeft', with: ['frameRailRight'], do: 'Clean both studs with a wire brush and turn a nut onto each one by hand.', tools: ['wireBrush'], specs: [['Quantity', '2 studs', 'check']],
        stuck: ['Put penetrating oil on rusty threads and wait 10 minutes.', 'If a stud is broken off, leave that nut out and have the stud replaced later.'], label: [4.24, -4.35, 4.58], view: trayCorner, was: { frameRailLeft: [3.7, -4.47, -1.31] } },
      { part: 'trayAirGuide', with: ['trayRearNuts'], do: 'Turn a bolt into each threaded hole by hand, then take it out again.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '9 threads', 'check']],
        stuck: ['If a bolt won’t go in by hand, clean the thread with a matching tap.', 'If a thread is stripped, leave that bolt out and have the thread repaired.'], view: trayBelow, seeThrough: [...bodyPanels], was: { trayAirGuide: [0, -5.92, 5.02] } },
    ],
  },
  markUndertray: {
    name: 'Mark regular undertray', safety: ['stands'],
    steps: [
      { part: 'underTray', with: ['trayOffcutD', 'trayOffcutP'], do: 'Hold the undertray under the car and lift it until it touches the air pipes. Don’t force it.', specs: [['It touches', 'Air pipes No. 4 and No. 5', 'check']],
        stuck: ['Have a helper hold one end, or rest it on a jack with a piece of wood.', 'Line up the front corners with the two studs.'], view: { from: [8.8, -11.5, 9.18], at: [0, -5.6, 1.98] }, fits: ['underTray', 'trayOffcutD', 'trayOffcutP'], pose: lowTray(-1.05), was: { underTray: [0, -5.2, 2.34] } },
      { part: 'trayOffcutD', do: 'Driver’s side: mark where air pipe No. 4 touches the side of the undertray.', tools: ['paintMarker'], specs: [['Pipe', 'Air pipe No. 4'], ['Leave a gap', '1/2 in on all sides', 'check']],
        stuck: ['Mark a small cut first. You can always cut more, but you can’t put it back.', 'The pipe moves with the engine, so leave room all around it.'], view: { from: [9.6, -6.2, 7.98], at: [3.9, -4.9, 3.78] }, seeThrough: [...bodyPanels], was: { trayOffcutD: [4.17, -4.5, 4] } },
      { part: 'trayOffcutP', do: 'Passenger’s side: mark where air pipe No. 5 touches the side of the undertray.', tools: ['paintMarker'], specs: [['Pipe', 'Air pipe No. 5'], ['Leave a gap', '1/2 in on all sides', 'check']],
        stuck: ['The two cuts are not the same. Mark each side at its own pipe.'], view: { from: [-9.6, -6.2, 7.98], at: [-3.9, -4.9, 3.78] }, seeThrough: [...bodyPanels], was: { trayOffcutP: [-4.17, -4.5, 4] } },
    ],
  },
  cutUndertray: {
    name: 'Trim regular undertray', safety: ['trayCut'],
    steps: [
      { part: 'trayCutLines', label: [3.95, -5.1, 4.25], do: 'Take the undertray out and draw both cut lines through your marks.', tools: ['paintMarker'], stuck: ['Round the inside corners. Sharp corners crack.', 'Keep all mounting holes.'],
        view: { from: [9.2, -5.4, 9.38], at: [3.7, -8.0, 3.38] }, fits: ['trayCutLines'], pose: lowTray(-3.2), was: { trayCutLines: [0, -4.52, 4] } },
      { part: 'trayOffcutD', do: 'Cut along the line on the driver’s side.', tools: ['tinSnips'], stuck: ['Clamp the undertray to a bench so that it doesn’t shake.', 'Go slowly with a jigsaw. Fast cutting melts the plastic.'],
        view: { from: [9.2, -5.4, 9.38], at: [3.7, -8.0, 3.38] }, motion: { kind: 'pull', out: [[0, 0.5, 0], [0.9, 1.0, 0]] }, removes: ['trayOffcutD'], was: { trayOffcutD: [4.17, -4.5, 4] } },
      { part: 'trayOffcutP', do: 'Cut along the line on the passenger’s side.', tools: ['tinSnips'], stuck: ['Clamp the undertray to a bench so that it doesn’t shake.'],
        view: { from: [-9.2, -5.4, 9.38], at: [-3.7, -8.0, 3.38] }, motion: { kind: 'pull', out: [[0, 0.5, 0], [-0.9, 1.0, 0]] }, removes: ['trayOffcutP'], was: { trayOffcutP: [-4.17, -4.5, 4] } },
      { part: 'underTray', do: 'Smooth the cut edges.', tools: ['file'], stuck: ['File out any notch. A crack starts there.'], view: { from: [4.5, -4.2, 13.58], at: [0, -8.8, 1.98] }, removes: ['trayCutLines'], was: { underTray: [0, -5.2, 2.34] } },
      { part: 'underTray', do: 'Hold the undertray in place and check the gap to both air pipes. Trim a little more where it touches.', specs: [['Gap', '1/2 in on all sides', 'check'], ['Also check', 'Hoses, belts and power steering pipes']],
        stuck: ['Repeat until all mounting holes line up without force.'], view: { from: [8.8, -11.5, 9.18], at: [0, -5.6, 1.98] }, pose: lowTray(0), was: { underTray: [0, -5.2, 2.34] } },
      { part: 'underTray', do: 'Take the undertray out again and wipe off the plastic dust.', tools: ['rags'], stuck: ['Dust from the cut gets between the washers and the undertray. Clean around the holes too.'], view: trayBelow, motion: { kind: 'pull', out: downTray }, removes: ['underTray'], was: { underTray: [0, -5.2, 2.34] } },
    ],
  },
  fitUnderCover: {
    name: 'Fit undertray', safety: ['stands'],
    steps: [
      { part: 'underTray', do: 'Lift the undertray into place, with the three-hole edge to the front.', specs: [['Access door', 'Driver’s side'], ['Fits over', '2 studs at the front corners', 'check']],
        stuck: ['Have a helper hold the rear, or rest it on a jack with a piece of wood.', 'If it hits a pipe, take it down. Don’t bend it over the pipe.'], view: trayBelow, seeThrough: [...bodyPanels], fits: ['underTray'], motion: { kind: 'fit', out: upTray }, was: { underTray: [0, -5.2, 2.34] } },
      { part: 'trayCornerNuts', do: 'Turn a nut onto each front corner stud by hand. They hold the undertray up.', tools: [], specs: [['Quantity', '2', 'check'], ['Tighten', 'By hand for now']], stuck: ['Push the corner up against the frame rail until the stud sticks out.'],
        label: [4.24, -4.45, 4.58], view: trayCorner, seeThrough: [...bodyPanels], fits: ['trayCornerNuts'], motion: { kind: 'fit', out: [[0, -0.2, 0], [0, -0.9, 0]] }, was: { trayCornerNuts: [0, -4.36, 4.58] } },
      { part: 'trayFrontBolts', do: 'Start the 3 front edge bolts by hand.', tools: [], specs: [['Quantity', '3', 'check'], ['Tighten', 'By hand for now']], stuck: ['If the holes don’t line up, loosen the corner nuts and move the undertray.'],
        label: [0, -6.42, 4.3], view: trayFront, fits: ['trayFrontBolts'], motion: { kind: 'fit', out: [[0, -0.25, 0], [0, -1.0, 0]] }, was: { trayFrontBolts: [-0.35, -6.31, 4.3] } },
      { part: 'traySideBolts', do: 'Start the 2 side bolts on each side by hand.', tools: [], specs: [['Quantity', '4', 'check'], ['Tighten', 'By hand for now']], stuck: ['One is in front of the sway bar, the other behind it.'],
        label: [4.34, -3.85, 3.03], view: traySide, seeThrough: [...bodyPanels], fits: ['traySideBolts'], motion: { kind: 'fit', out: [[0, -0.25, 0], [0, -0.9, 0]] }, was: { traySideBolts: [0, -3.67, 2.34] } },
      { part: 'trayRearBolts', do: 'Start the 2 rear bolts by hand.', tools: [], specs: [['Quantity', '2', 'check'], ['Where', 'Front crossmember']], stuck: ['Push the rear edge up against the crossmember.'],
        label: [2.42, -6.05, -0.16], view: trayRear, fits: ['trayRearBolts'], motion: { kind: 'fit', out: [[0, -0.25, 0], [0, -1.0, 0]] }, was: { trayRearBolts: [0, -5.97, -0.16] } },
      { part: 'underTray', with: ['trayFrontBolts', 'trayCornerNuts', 'traySideBolts', 'trayRearBolts'], do: 'Tighten all bolts and nuts until the washers sit flat. Stop there.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand'], ['Quantity', '9 bolts, 2 nuts', 'check']], stuck: ['Too tight cracks the plastic and strips the threads.', 'If a bolt keeps turning, its thread is stripped. Leave it as it is and have the thread repaired.'], view: trayBelow, was: { underTray: [0, -5.2, 2.34] } },
      { part: 'trayDoor', do: 'Check that the access door is closed and its bolt is tight.', tools: ['socket10?', 'ratchet'], stuck: ['Hook the front edge of the door in first, then push up the rear.'], label: [2.79, -6.7, 0.86], view: trayDoorView, was: { trayDoor: [2.82, -6.6, 1.86] } },
      { part: 'underTray', do: 'Look in from the sides. Nothing may touch the undertray.', specs: [['Air pipes and hoses', '1/2 in away', 'check'], ['Belts and pulleys', '1 in away', 'check'], ['Exhaust', 'No contact']], stuck: ['If something touches, loosen all bolts, move the undertray and tighten them again.'], view: { from: [10.5, -8.0, 5.98], at: [1.5, -5.4, 1.78] }, was: { underTray: [0, -5.2, 2.34] } },
    ],
  },
  removeUnderCover: {
    name: 'Remove undertray', safety: ['stands'],
    steps: [
      { part: 'trayRearBolts', do: 'Remove the 2 rear bolts.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '2', 'check']], stuck: ['Put penetrating oil on a bolt that won’t turn. Wait 10 minutes.'], label: [2.42, -6.05, -0.16], view: trayRear, motion: { kind: 'pull', out: [[0, -0.25, 0], [0, -1.0, 0]] }, removes: ['trayRearBolts'], was: { trayRearBolts: [0, -5.97, -0.16] } },
      { part: 'traySideBolts', do: 'Remove the 2 side bolts on each side.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '4', 'check']], stuck: ['One is in front of the sway bar, the other behind it.'], label: [4.34, -3.85, 3.03], view: traySide, seeThrough: [...bodyPanels], motion: { kind: 'pull', out: [[0, -0.25, 0], [0, -0.9, 0]] }, removes: ['traySideBolts'], was: { traySideBolts: [0, -3.67, 2.34] } },
      { part: 'trayFrontBolts', do: 'Remove the 3 front edge bolts.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '3', 'check']], stuck: ['The undertray still hangs on the two corner nuts.'], label: [0, -6.42, 4.3], view: trayFront, motion: { kind: 'pull', out: [[0, -0.25, 0], [0, -1.0, 0]] }, removes: ['trayFrontBolts'], was: { trayFrontBolts: [-0.35, -6.31, 4.3] } },
      { part: 'trayCornerNuts', do: 'Hold the undertray up and remove the 2 corner nuts.', tools: ['socket10?', 'ratchet'], specs: [['Quantity', '2', 'check']], stuck: ['Rest the undertray on a jack with a piece of wood if you work alone.'], label: [4.24, -4.45, 4.58], view: trayCorner, seeThrough: [...bodyPanels], motion: { kind: 'pull', out: [[0, -0.2, 0], [0, -0.9, 0]] }, removes: ['trayCornerNuts'], was: { trayCornerNuts: [0, -4.36, 4.58] } },
      { part: 'underTray', do: 'Lower the undertray and take it out from under the car.', stuck: ['Water or oil may have collected in it. Keep it level.'], view: trayBelow, seeThrough: [...bodyPanels], motion: { kind: 'pull', out: downTray }, removes: ['underTray'], was: { underTray: [0, -5.2, 2.34] } },
    ],
  },
  checkUndertray: {
    name: 'Check after driving', safety: ['running'],
    steps: [
      { part: 'underTray', do: 'Start the engine and listen for rubbing or rattling under the front of the car.', specs: [['Listen for', 'Scraping, buzzing']], stuck: ['Stop the engine if you hear scraping. A pulley or belt may touch the undertray.'], view: trayBelow, was: { underTray: [0, -5.2, 2.34] } },
      { part: 'underTray', do: 'Take a short drive, let the engine cool, then check that all bolts and nuts are still tight.', tools: ['socket10?', 'ratchet'], specs: [['Drive', '10 miles'], ['Quantity', '9 bolts, 2 nuts', 'check']], stuck: ['Look for melted or shiny spots. They show where something hot or moving touches.', 'Raise the car on stands again if you can’t reach the bolts.'], view: trayBelow, was: { underTray: [0, -5.2, 2.34] } },
    ],
  },
  // with the undertray on the car, the radiator drain plug is reached through its door
  openTrayDoor: {
    name: 'Open undertray door', safety: ['stands'],
    steps: [{ part: 'trayDoor', do: 'Remove the bolt and tilt the access door down.', tools: ['socket10?', 'ratchet'], specs: [['Where', 'Driver’s side, below the radiator']], stuck: ['The front edge of the door is hooked in. Lower the rear, then pull it back.'], label: [2.79, -6.7, 0.86], view: trayDoorView, pose: { parts: ['trayDoor'], pivot: [2.82, -6.6, 2.86], axis: [1, 0, 0], deg: -50 }, was: { trayDoor: [2.82, -6.6, 1.86] } }],
  },
  closeTrayDoor: {
    name: 'Close undertray door', safety: ['stands'],
    steps: [{ part: 'trayDoor', do: 'Hook in the front edge of the access door, push it up and tighten its bolt.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Stop when the washer sits flat. The thread is in a small nut.'], label: [2.79, -6.7, 0.86], view: trayDoorView, pose: { parts: ['trayDoor'], pivot: [2.82, -6.6, 2.86], axis: [1, 0, 0], deg: 0 }, was: { trayDoor: [2.82, -6.6, 1.86] } }],
  },
};
