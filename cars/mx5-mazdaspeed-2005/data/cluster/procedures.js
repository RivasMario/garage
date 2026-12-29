// Goes into data/procedures.js. Gauge cluster job. disconnectBattery and connectBattery are shared and not in here.
const clusterSnug = ['Torque', 'No value given. Snug, by hand'];
const clusterWheel = ['clusterSteeringWheel'], clusterFront = ['clusterSteeringWheel', 'clusterSwitch', 'clusterStalkLights', 'clusterStalkWiper'], clusterLoom = ['clusterHarness', 'dash_upper', 'dash_lower', 'dash_crossbar', 'dash_lower_panel'];
const clusterDials = { from: [3.6, 2.25, -15.55], at: [3.6, 0.45, -9.75] }, clusterOut = { from: [3.6, 3.3, -16.55], at: [3.6, 0.95, -10.15] };
const clusterBelow = { from: [3.75, -4.38, -14.12], at: [3.55, -0.93, -11.52] }, clusterCover = { from: [5.15, 2.72, -14.82], at: [3.55, 0.22, -11.22] };
const clusterUpperLeft = { from: [4.5, 2, -12.95], at: [4.45, 0.3, -9.65] }, clusterUpperRight = { from: [2.7, 2, -12.95], at: [2.75, 0.3, -9.65] };
const clusterLowerLeft = { from: [4.1, 1.7, -12.35], at: [4.05, -0.15, -9.9] }, clusterLowerRight = { from: [3.1, 1.7, -12.35], at: [3.15, -0.15, -9.9] };
const clusterBack = { from: [3.6, 2.4, -5.55], at: [3.6, 0.45, -9.15] };
const clusterDisplay = [3.59, 0.01, -9.93], clusterWindow = [3.6, 0.24, -9.85], clusterTrip = [3.24, 0.06, -10.07], clusterSpeedo = [3.03, 0.31, -9.82], clusterTach = [4.15, 0.31, -9.82], clusterRim = [3.6, 1.45, -10.35];
const clusterPlugs = ['clusterPlug1', 'clusterPlug2', 'clusterPlug3'];
const clusterHoodPath = [[0, 0.1, -0.6], [0, 2.4, -0.8]], clusterPath = [[0, 0.07, -0.2], [0, 2.4, -0.6]], clusterCoverPath = [[0, 0.23, 0.1], [0, 2.2, 0.4]];
const clusterUnscrew = { kind: 'turn', deg: 360, lift: 0.35 }, clusterScrewIn = { kind: 'turn', deg: -360, lift: 0.35, fit: true };

// The cluster tips toward the user about the two harness clips in the pocket behind it, so the harness stays on them. An unplugged connector hangs from the harness.
const clusterTip = { pivot: [3.6, -0.8, -9.1], axis: [1, 0, 0], deg: -10 }, clusterMoving = ['clusterPlug1', 'clusterPlug2', 'clusterPlug3', 'clusterHarness'];
const clusterHang = (id, move) => ({ parts: [id], ...clusterTip, deg: 65, move });
const clusterHang1 = clusterHang('clusterPlug1', [0, 0.596, -0.828]), clusterHang2 = clusterHang('clusterPlug2', [0, 0.6, -0.832]), clusterHang3 = clusterHang('clusterPlug3', [0, 0.596, -0.828]);

export default {
  recordMileage: {
    name: 'Record mileage',
    steps: [
      { part: 'clusterOld', do: 'Switch the ignition on and photograph the odometer reading.', tools: ['phone'], specs: [['Record', 'Total mileage and date'], ['Total mileage', 'Trip button changes the display', 'check'], ['After the photo', 'Ignition off']],
        stuck: ['If the display shows a trip distance, press the trip button until the total mileage shows.', 'Check that every digit is sharp in the photo.'], label: clusterDisplay, view: clusterDials, seeThrough: clusterWheel, was: { clusterOld: [3.6, 0.45, -9.67] } },
      { part: 'clusterOld', do: 'Have a speedometer shop set the Mazdaspeed cluster to the reading in the photo.', specs: [['Reading', 'Same as the old cluster'], ['Until the swap', 'Don’t drive the car']],
        stuck: ['The mileage is stored in the cluster. The Mazdaspeed cluster shows its own mileage until it’s set.', 'If the car was driven after the photo, take a new photo and use the new reading.', 'If the shop can’t set the same reading, have the odometer set to zero. A notice on the left door frame then states the old mileage.', 'Ask for a receipt that shows both readings and the date.'], label: clusterDisplay, view: clusterDials, seeThrough: clusterWheel, was: { clusterOld: [3.6, 0.45, -9.67] } },
    ],
  },

  removeColumnCover: {
    name: 'Remove upper column cover', needs: ['disconnectBattery'], safety: ['battery', 'clusterAirbag'],
    steps: [
      { part: 'clusterCoverScrew1', do: 'Remove the rear left screw from the lower column cover.', tools: ['flashlight', 'phillips?'], specs: [['Where', 'From below, near the steering wheel', 'check'], ['Type', 'Self-tapping', 'check']],
        stuck: ['The screw sits deep in its hole. Use a flashlight to find it.', 'Press the screwdriver in firmly so it doesn’t slip.'], view: clusterBelow, motion: clusterUnscrew, removes: ['clusterCoverScrew1'], was: { clusterCoverScrew1: [4.04, -0.24, -11.99] } },
      { part: 'clusterCoverScrew2', do: 'Remove the rear right screw.', tools: ['phillips?'], specs: [['Where', 'From below, near the steering wheel', 'check'], ['Type', 'Self-tapping', 'check']],
        stuck: ['If the screw turns but stays in the hole, lift it out with a magnetic screwdriver.'], view: clusterBelow, motion: clusterUnscrew, removes: ['clusterCoverScrew2'], was: { clusterCoverScrew2: [3.06, -0.24, -11.99] } },
      { part: 'clusterCoverScrew3', do: 'Remove the front screw and keep it apart from the other two.', tools: ['phillips?'], specs: [['Where', 'From below, near the dashboard', 'check'], ['Type', 'Machine screw', 'check']],
        stuck: ['Its thread is different. Mark it so it goes back into the same hole.'], view: clusterBelow, motion: clusterUnscrew, removes: ['clusterCoverScrew3'], was: { clusterCoverScrew3: [3.68, -1.08, -10.59] } },
      { part: 'clusterCoverUpper', do: 'Lift the upper cover off the steering column.', tools: [], specs: [['Lower cover', 'Stays on the column', 'check']],
        stuck: ['Squeeze the sides of the cover lightly to free it from the lower half.', 'If it doesn’t lift, check that all three screws are out.', 'Keep clear of the yellow wiring under the cover.'], view: clusterCover, seeThrough: clusterWheel, motion: { kind: 'pull', out: clusterCoverPath }, removes: ['clusterCoverUpper'], was: { clusterCoverUpper: [3.55, -0.13, -11.43] } },
      { part: 'clusterColumn', do: 'Lay a soft towel over the steering column.', tools: ['towel'],
        stuck: ['The towel keeps the cluster lens from being scratched.', 'Tape the towel in place if it slides.'], view: clusterCover, seeThrough: clusterWheel, was: { clusterColumn: [3.51, -1.31, -8.83] } },
    ],
  },

  removeClusterHood: {
    name: 'Remove cluster hood', needs: ['removeColumnCover'], safety: ['battery'],
    steps: [
      { part: 'clusterHood', with: ['clusterHoodClips'], do: 'Pull the hood toward you until the clips and the pin let go, then lift it out.', tools: [], specs: [['Clips', '7'], ['Pin', '1, at the top']],
        stuck: ['Pull close to the clips, one side at a time.', 'Pull straight toward you. Prying marks the dashboard.', 'Tilt the hood to get it past the steering wheel.'], view: clusterOut, seeThrough: clusterFront, motion: { kind: 'pull', out: clusterHoodPath }, removes: ['clusterHood', 'clusterHoodClips'], was: { clusterHood: [3.6, 0.42, -9.18] } },
    ],
  },

  removeCluster: {
    name: 'Remove standard cluster', needs: ['removeClusterHood'], safety: ['battery', 'clusterDrop'],
    steps: [
      { part: 'clusterScrew3', do: 'Remove the lower left screw.', tools: ['phillips?'], specs: [['Where', 'Lower left bracket']],
        stuck: ['Hold the screw with your fingers as it comes out so it doesn’t fall into the dashboard.'], view: clusterLowerLeft, seeThrough: clusterFront, motion: clusterUnscrew, removes: ['clusterScrew3'], was: { clusterScrew3: [4.29, -0.31, -9.93] } },
      { part: 'clusterScrew4', do: 'Remove the lower right screw.', tools: ['phillips?'], specs: [['Where', 'Lower right bracket']],
        stuck: ['Use a magnetic screwdriver if there’s no room for your fingers.'], view: clusterLowerRight, seeThrough: clusterFront, motion: clusterUnscrew, removes: ['clusterScrew4'], was: { clusterScrew4: [2.91, -0.31, -9.93] } },
      { part: 'clusterScrew1', do: 'Remove the upper left screw.', tools: ['phillips?'], specs: [['Where', 'Upper left corner']],
        stuck: ['Keep the screwdriver off the clear lens.'], view: clusterUpperLeft, seeThrough: clusterWheel, motion: clusterUnscrew, removes: ['clusterScrew1'], was: { clusterScrew1: [4.9, 0.55, -9.5] } },
      { part: 'clusterScrew2', do: 'Hold the cluster and remove the upper right screw.', tools: ['phillips?'], specs: [['Where', 'Upper right corner']],
        stuck: ['This is the last screw. Keep one hand on the cluster so it can’t tip forward.'], view: clusterUpperRight, seeThrough: clusterWheel, motion: clusterUnscrew, removes: ['clusterScrew2'], was: { clusterScrew2: [2.3, 0.55, -9.5] } },
      { part: 'clusterOld', with: ['clusterOldLens', ...clusterPlugs], do: 'Pull the top of the cluster toward you until you can reach the connectors behind it.', specs: [['Distance', 'About 1¼\u00a0in at the top', 'check'], ['Clips', '3, on the back', 'check']],
        stuck: ['The clips hold only lightly. If the cluster doesn’t move, check that all four screws are out.', 'Stop when the wires get tight.'], view: clusterOut, seeThrough: clusterFront, pose: { parts: ['clusterOld', 'clusterOldLens', ...clusterMoving], ...clusterTip }, was: { clusterOld: [3.6, 0.45, -9.67] } },
      { part: 'clusterPlug2', do: 'Press the release tab and unplug the middle connector.', tools: [], specs: [['Where', 'Behind the cluster, at the top'], ['Pins', '10'], ['Picture', 'Seen from behind']],
        stuck: ['Reach over the top of the cluster.', 'Pull on the connector, not on the wires.', 'Push the connector in a little to free the tab.'], view: clusterBack, seeThrough: clusterLoom, pose: clusterHang2, was: { clusterPlug2: [3.6, 0.35, -9.01] } },
      { part: 'clusterPlug1', do: 'Press the release tab and unplug the left connector.', tools: [], specs: [['Where', 'Behind the cluster, on your left'], ['Pins', '16'], ['Picture', 'Seen from behind']],
        stuck: ['Turn the left end of the cluster toward you to get more room.', 'Pull on the connector, not on the wires.'], view: clusterBack, seeThrough: clusterLoom, pose: clusterHang1, was: { clusterPlug1: [4.34, 0.28, -9.07] } },
      { part: 'clusterPlug3', do: 'Press the release tab and unplug the right connector.', tools: [], specs: [['Where', 'Behind the cluster, on your right'], ['Pins', '16'], ['Color', 'Black'], ['Picture', 'Seen from behind']],
        stuck: ['Turn the right end of the cluster toward you to get more room.', 'Pull on the connector, not on the wires.'], view: clusterBack, seeThrough: clusterLoom, pose: clusterHang3, was: { clusterPlug3: [2.86, 0.28, -9.07] } },
      { part: 'clusterOld', with: ['clusterOldLens'], do: 'Tilt the cluster and lift it out past the steering wheel.', tools: ['towel'], specs: [['Set it down', 'Face up on a soft towel']],
        stuck: ['Hold it by the white housing, not by the clear lens.', 'If it catches, check that all three connectors are off.', 'Lift one end out first.'], view: clusterOut, seeThrough: clusterFront, motion: { kind: 'pull', out: clusterPath }, removes: ['clusterOld', 'clusterOldLens'], was: { clusterOld: [3.6, 0.45, -9.67] } },
    ],
  },

  fitCluster: {
    name: 'Fit Mazdaspeed cluster', needs: ['removeCluster'], safety: ['battery', 'clusterDrop'],
    steps: [
      { part: 'clusterNew', with: ['clusterNewLens'], do: 'Compare the sockets on the back of both clusters.', specs: [['Sockets', '16, 10 and 16 pins'], ['Match', 'Same as the standard cluster', 'check'], ['Picture', 'Seen from behind']],
        stuck: ['If a socket has a different shape or number of pins, don’t plug the cluster in.', 'Don’t touch the copper tracks.'], pose: { parts: ['clusterNew', 'clusterNewLens'], ...clusterTip }, view: clusterBack, seeThrough: clusterLoom, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterNew', with: ['clusterNewLens'], do: 'Tilt the Mazdaspeed cluster in past the steering wheel and hold it in front of its opening.', tools: [], specs: [['Leave', 'About 1¼\u00a0in of space at the top', 'check']],
        stuck: ['Hold it by the white housing, not by the clear lens.', 'Lay the three connectors where you can reach them first.'], fits: ['clusterNew', 'clusterNewLens'], view: clusterOut, seeThrough: clusterFront, motion: { kind: 'fit', out: clusterPath }, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterPlug3', do: 'Plug in the right connector until it clicks.', tools: [], specs: [['Where', 'Behind the cluster, on your right'], ['Pins', '16'], ['Color', 'Black'], ['Picture', 'Seen from behind']],
        stuck: ['The connector fits one way only. Don’t force it.'], view: clusterBack, seeThrough: clusterLoom, pose: { parts: ['clusterPlug3'], ...clusterTip }, was: { clusterPlug3: [2.86, 0.28, -9.07] } },
      { part: 'clusterPlug1', do: 'Plug in the left connector until it clicks.', tools: [], specs: [['Where', 'Behind the cluster, on your left'], ['Pins', '16'], ['Picture', 'Seen from behind']],
        stuck: ['Pull lightly on the connector. It must stay in.'], view: clusterBack, seeThrough: clusterLoom, pose: { parts: ['clusterPlug1'], ...clusterTip }, was: { clusterPlug1: [4.34, 0.28, -9.07] } },
      { part: 'clusterPlug2', do: 'Plug in the middle connector until it clicks.', tools: [], specs: [['Where', 'Behind the cluster, at the top'], ['Pins', '10'], ['Picture', 'Seen from behind']],
        stuck: ['Pull lightly on the connector. It must stay in.'], view: clusterBack, seeThrough: clusterLoom, pose: { parts: ['clusterPlug2'], ...clusterTip }, was: { clusterPlug2: [3.6, 0.35, -9.01] } },
      { part: 'clusterNew', with: ['clusterNewLens', ...clusterPlugs], do: 'Push the cluster into the dashboard until it sits flat.', tools: [], specs: [['Clips', '3, on the back', 'check']],
        stuck: ['Check that no wire is caught behind the cluster.', 'The four screw holes must line up before you fit the screws.'], view: clusterOut, seeThrough: clusterFront, pose: { parts: ['clusterNew', 'clusterNewLens', ...clusterMoving], ...clusterTip, deg: 0 }, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterScrew1', do: 'Fit the upper left screw.', tools: ['phillips?'], specs: [clusterSnug],
        stuck: ['Start the screw by hand. If it binds, back it out and start again.'], fits: ['clusterScrew1'], view: clusterUpperLeft, seeThrough: clusterWheel, motion: clusterScrewIn, was: { clusterScrew1: [4.9, 0.55, -9.5] } },
      { part: 'clusterScrew2', do: 'Fit the upper right screw.', tools: ['phillips?'], specs: [clusterSnug],
        stuck: ['If the hole is off center, loosen the first screw and move the cluster.'], fits: ['clusterScrew2'], view: clusterUpperRight, seeThrough: clusterWheel, motion: clusterScrewIn, was: { clusterScrew2: [2.3, 0.55, -9.5] } },
      { part: 'clusterScrew3', do: 'Fit the lower left screw.', tools: ['phillips?'], specs: [clusterSnug, ['Hole', 'Round one']],
        stuck: ['The bracket has a slot and a round hole. The screw goes into the round hole.'], fits: ['clusterScrew3'], view: clusterLowerLeft, seeThrough: clusterFront, motion: clusterScrewIn, was: { clusterScrew3: [4.29, -0.31, -9.93] } },
      { part: 'clusterScrew4', do: 'Fit the lower right screw.', tools: ['phillips?'], specs: [clusterSnug, ['Hole', 'Round one']],
        stuck: ['Stop when the screw is snug. The housing is plastic and can crack.'], fits: ['clusterScrew4'], view: clusterLowerRight, seeThrough: clusterFront, motion: clusterScrewIn, was: { clusterScrew4: [2.91, -0.31, -9.93] } },
    ],
  },

  fitClusterHood: {
    name: 'Fit cluster hood', needs: ['fitCluster'], safety: ['battery'],
    steps: [
      { part: 'clusterHood', with: ['clusterHoodClips'], do: 'Set the hood over the cluster and line up its pin with the hole in the dashboard.', tools: [], specs: [['Clips', '7, all on the hood'], ['Pin', '1, at the top']],
        stuck: ['If a clip stayed in the dashboard, pull it out and push it back onto the hood.', 'Tilt the hood to get it past the steering wheel.'], fits: ['clusterHood', 'clusterHoodClips'], view: clusterOut, seeThrough: clusterFront, motion: { kind: 'fit', out: clusterHoodPath }, was: { clusterHood: [3.6, 0.42, -9.18] } },
      { part: 'clusterHood', do: 'Press the hood in at each clip until it clicks.', tools: [], specs: [['Clips', '7']],
        stuck: ['If one spot stays loose, pull the hood off again and check for a bent clip.', 'The gap to the dashboard must be even all the way around.'], label: clusterRim, view: clusterOut, seeThrough: clusterFront, was: { clusterHood: [3.6, 0.42, -9.18] } },
    ],
  },

  fitColumnCover: {
    name: 'Fit upper column cover', needs: ['fitClusterHood'], safety: ['battery', 'clusterAirbag'],
    steps: [
      { part: 'clusterColumn', do: 'Take the towel off the steering column.', tools: [], stuck: ['Look for loose screws or tools before you close the cover.'], view: clusterCover, seeThrough: clusterWheel, was: { clusterColumn: [3.51, -1.31, -8.83] } },
      { part: 'clusterCoverUpper', do: 'Set the upper cover on the steering column and press the two halves together.', tools: [],
        stuck: ['Check that no wire is caught between the halves.', 'Both levers must move freely in their openings.'], fits: ['clusterCoverUpper'], view: clusterCover, seeThrough: clusterWheel, motion: { kind: 'fit', out: clusterCoverPath }, was: { clusterCoverUpper: [3.55, -0.13, -11.43] } },
      { part: 'clusterCoverScrew3', do: 'Fit the machine screw in the front hole.', tools: ['phillips?'], specs: [clusterSnug, ['Where', 'From below, near the dashboard', 'check']],
        stuck: ['Hold the lower cover up so the hole lines up.', 'If the screw binds, check that it isn’t one of the self-tapping screws.'], fits: ['clusterCoverScrew3'], view: clusterBelow, motion: clusterScrewIn, was: { clusterCoverScrew3: [3.68, -1.08, -10.59] } },
      { part: 'clusterCoverScrew1', do: 'Fit the rear left screw.', tools: ['phillips?'], specs: [clusterSnug, ['Where', 'From below, near the steering wheel', 'check'], ['Type', 'Self-tapping', 'check']],
        stuck: ['Turn the screw backward until it drops into the old thread, then turn it in.'], fits: ['clusterCoverScrew1'], view: clusterBelow, motion: clusterScrewIn, was: { clusterCoverScrew1: [4.04, -0.24, -11.99] } },
      { part: 'clusterCoverScrew2', do: 'Fit the rear right screw.', tools: ['phillips?'], specs: [clusterSnug, ['Where', 'From below, near the steering wheel', 'check'], ['Type', 'Self-tapping', 'check']],
        stuck: ['Turn the screw backward until it drops into the old thread, then turn it in.', 'Stop when the screw is snug. The cover is plastic.'], fits: ['clusterCoverScrew2'], view: clusterBelow, motion: clusterScrewIn, was: { clusterCoverScrew2: [3.06, -0.24, -11.99] } },
    ],
  },

  checkCluster: {
    name: 'Check cluster', needs: ['connectBattery'], safety: ['clusterRunning', 'clusterDriving'],
    steps: [
      { part: 'clusterNew', do: 'Switch the ignition on without starting the engine. The warning lights must come on.', specs: [['Lights', 'Brake, charge, check engine, ABS, airbag, seat belt, low fuel']],
        stuck: ['If the whole cluster stays dark, check the 15\u00a0A METER fuse and the 10\u00a0A ROOM fuse.', 'If the fuses are good, switch the ignition off, disconnect the battery and check the three connectors.', 'If the airbag light never comes on, have the airbag system scanned.'], label: clusterWindow, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterNew', do: 'Compare the odometer with the photo of the old reading.', specs: [['Reading', 'Same as the photo, or zero if the shop couldn’t set it']],
        stuck: ['If the display shows a trip distance, press the trip button until the total mileage shows.', 'If the reading is neither the same nor zero, have the shop correct it before you drive.'], label: clusterDisplay, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { do: 'If the odometer was set to zero, attach a notice to the left door frame.', specs: [['Write on it', 'Mileage before the swap and date of the swap'], ['Where', 'Left door frame']],
        stuck: ['Skip this step if the odometer shows the same reading as the old cluster.', 'The notice stays on the car.'], view: { from: [0.6, 4.2, -17.9], at: [5.2, -0.4, -12.3] } },
      { part: 'clusterNew', do: 'Start the engine. The warning lights must go out.', specs: [['Brake light', 'Goes out with the parking brake released'], ['Seat belt light', 'Goes out with the belt fastened']],
        stuck: ['If the airbag light stays on, have the airbag system scanned.', 'If the charge light stays on, check the battery cables.', 'If the low fuel light stays on, compare it with the fuel gauge.'], label: clusterWindow, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterNew', do: 'Let the engine warm up and watch the gauges.', specs: [['Oil pressure', 'Leaves L after the start'], ['Temperature', 'Rises slowly from C'], ['Fuel', 'Shows the fuel level'], ['Tachometer', 'Follows the engine speed']],
        stuck: ['Switch the engine off if the oil pressure gauge stays at L.', 'If one gauge doesn’t move, check that all three connectors are pushed in fully.'], label: clusterTach, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterStalkLights', do: 'Switch on the turn signals and the high beams. Watch their lights in the cluster.', specs: [['Turn signals', 'Left, then right'], ['High beam', 'Headlights on']],
        stuck: ['If a light in the cluster stays off but the lamp outside works, check the bulb in the cluster.'], view: clusterDials, seeThrough: clusterWheel, was: { clusterStalkLights: [4.72, 0.07, -11.47] } },
      { part: 'clusterNew', do: 'Switch on the parking lights and check the gauge lighting.', specs: [['Lit', 'All five dials and the display']],
        stuck: ['Do this in the dark or in a garage with the door open.', 'If one spot stays dark, check the bulb behind it.'], label: clusterSpeedo, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterNew', do: 'Press the trip button and check that the display changes.', specs: [['Where', 'Below the speedometer, on its left'], ['Reset', 'Hold the button', 'check']],
        stuck: ['If the button sticks, check that the lens sits flat on the cluster.'], label: clusterTrip, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
      { part: 'clusterNew', do: 'Drive at a steady speed and compare the speedometer with the GPS speed.', tools: ['phone'], specs: [['Road', 'Straight and level']],
        stuck: ['Hold each speed for a few seconds. GPS speed lags behind.', 'Tires of a different size change the speedometer reading.', 'If the speedometer doesn’t move, stop and check the three connectors.'], label: clusterSpeedo, view: clusterDials, seeThrough: clusterWheel, was: { clusterNew: [3.6, 0.45, -9.67] } },
    ],
  },
};
