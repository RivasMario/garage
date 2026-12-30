// Reusable repair procedures for the 1995 GMC Sonoma Regular Cab (4.3L VIN Z TBI, 4L60-E, 2WD).
// Facts from 1995 GMC Sonoma Owner's Manual, Haynes 24071, Chilton S-series 1994-04, and Mitchell 1995 diagrams.

const hoodOpen = { parts: ['hood'], pivot: [0, 10.4, -5.65], axis: [1, 0, 0], deg: -50 };
const hoodClosed = { parts: ['hood'], pivot: [0, 10.4, -5.65], axis: [1, 0, 0], deg: 0 };

export default {
  openHood: {
    name: 'Open the hood',
    steps: [
      { part: 'hood', do: 'Pull the interior hood release, release the safety latch at the grille, and lift the hood.', tools: [], pose: hoodOpen, view: { from: [18, 17, 16], at: [0, 9.5, 0] } },
    ],
  },

  closeHood: {
    name: 'Close the hood',
    steps: [
      { part: 'hood', do: 'Check that no tools or rags remain in the engine bay, then lower and latch the hood.', tools: [], pose: hoodClosed, view: { from: [18, 17, 16], at: [0, 9.5, 0] } },
    ],
  },

  raiseFront: {
    name: 'Raise the front on jack stands',
    safety: ['wheels', 'stands'],
    steps: [
      { part: 'wheelRear', do: 'Park on level concrete, shift to Park, set the parking brake, and chock both rear wheels.', tools: ['chocks2'], view: { from: [23, 9, -24], at: [0, 4, -27.5] } },
      { part: 'frontCrossmember', do: 'Position a floor jack under the center front crossmember and raise the front until both tires clear the ground.', tools: ['jack'], view: { from: [14, 3.5, 10], at: [0, 3.2, 0] } },
      { part: 'frameRails', do: 'Place two jack stands under straight parts of the boxed frame rails and lower the truck onto them. The left rail is buckled just behind the front wheel: never put the jack or a stand there. Set that stand farther back, past the front cab mount. Check that the truck sits solid.', tools: ['stands'], specs: [['Support point', 'Boxed front frame rails (never body sheet metal or oil pan)']], view: { from: [15, 4.0, -3], at: [3.8, 3.0, -3] } },
    ],
  },

  lowerFront: {
    name: 'Lower the front off jack stands',
    safety: ['stands'],
    steps: [
      { part: 'frontCrossmember', do: 'Lift the front slightly with the floor jack under the front crossmember, pull out both jack stands, and lower the truck gently.', tools: ['jack', 'stands'], view: { from: [14, 3.5, 10], at: [0, 3.2, 0] } },
      { part: 'wheelRear', do: 'Remove the chocks from the rear wheels.', tools: ['chocks2'], view: { from: [23, 9, -24], at: [0, 4, -27.5] } },
    ],
  },

  // ---- Engine oil & filter (4.3L VIN Z) ----
  drainEngineOil: {
    name: 'Drain oil and change filter',
    safety: ['hotOil', 'usedOil'],
    supplies: ['4.5 qt motor oil (5W-30 or 10W-30 per temp chart)', 'New oil filter', 'New drain plug gasket if worn'],
    steps: [
      { part: 'oilFillCap', do: 'Unscrew the oil filler cap on the valve cover so the oil drains smoothly.', tools: [], motion: { kind: 'turn', deg: -360 }, removes: ['oilFillCap'], view: { from: [-5, 15, 4], at: [-2.7, 9.1, -1.4] } },
      { part: 'oilDrainPlug', do: 'Place a drain pan under the rear of the oil pan, remove the drain plug, and let all oil drain.', tools: ['socket14?', 'ratchet', 'drainPan', 'gloves'], specs: [['Capacity', '4.5 qt (4.3 L) with filter']], motion: { kind: 'turn', deg: -360 }, removes: ['oilDrainPlug'], view: { from: [8, 2.0, -5], at: [0, 3.1, -2.7] } },
      { part: 'oilDrainPlug', do: 'Wipe the drain plug and pan mating face clean, thread the plug in by hand, and tighten to specification.', tools: ['socket14?', 'torqueFt', 'rags'], specs: [['Torque', '15–20 ft-lb (20–27 N·m)']], motion: { kind: 'turn', deg: 360 }, fits: ['oilDrainPlug'], view: { from: [8, 2.0, -5], at: [0, 3.1, -2.7] } },
      { part: 'oilFilter', do: 'Slide the drain pan under the spin-on oil filter on the lower left rear of the block and unscrew the filter.', tools: ['filterWrench', 'drainPan', 'gloves'], stuck: ['Confirm the old rubber gasket came off with the filter and is not stuck to the engine block.'], motion: { kind: 'turn', deg: -360 }, removes: ['oilFilter'], view: { from: [9, 2.5, -5], at: [2.1, 4.3, -2.5] } },
      { part: 'oilFilter', do: 'Wipe the filter boss clean, film the new gasket with fresh oil, thread the new filter on, and tighten 3/4 turn after gasket contact by hand.', tools: ['rags'], specs: [['Tighten', '3/4 turn after gasket contacts base']], motion: { kind: 'turn', deg: 270 }, fits: ['oilFilter'], view: { from: [9, 2.5, -5], at: [2.1, 4.3, -2.5] } },
    ],
  },

  refillEngineOil: {
    name: 'Refill oil and check level',
    safety: ['running'],
    steps: [
      { part: 'oilFillCap', do: 'Pour 4.5 qt of fresh engine oil through a funnel into the filler neck, then reinstall the oil filler cap by hand.', tools: ['funnel'], specs: [['Capacity', '4.5 qt (4.3 L) with filter']], motion: { kind: 'turn', deg: 360 }, fits: ['oilFillCap'], view: { from: [-5, 15, 4], at: [-2.7, 9.1, -1.4] } },
      { part: 'oilDipstick', do: 'Start the engine for 30 seconds, verify oil pressure, shut it off, wait 5 minutes, and verify the level is in the cross-hatched range on the dipstick. Check underneath for leaks.', tools: ['rags', 'flashlight'], view: { from: [-4.5, 13.5, 7], at: [-3, 8.8, 1.9] } },
    ],
  },

  // ---- 4L60-E Automatic transmission fluid & filter ----
  serviceTransPan: {
    name: 'Drain pan and replace 4L60-E filter',
    safety: ['hotOil', 'usedOil'],
    supplies: ['4–5 qt Dexron III or GM Dexron VI ATF', '4L60-E transmission filter and pan gasket kit'],
    steps: [
      { part: 'transPanBolts', do: 'Place a wide drain pan under the 4L60-E pan. Remove the front and side pan bolts, then loosen the rear bolts about 4 turns so the front edge tips down to drain.', tools: ['socket13?', 'ratchet', 'extension', 'drainPan', 'gloves', 'glasses'], specs: [['Note', '4L60-E has no factory drain plug; let fluid empty before dropping the pan']], motion: { kind: 'turn', deg: -360 }, removes: ['transPanBolts'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
      { part: 'transPan', do: 'Support the pan, remove the remaining rear bolts, and lower the pan straight down. Inspect the magnet for normal fine gray paste versus metal chunks.', tools: ['drainPan', 'gloves', 'rags'], motion: { kind: 'pull', out: [[0, -1.2, 0], [0, -2.4, 0]] }, removes: ['transPan'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
      { part: 'trans4l60e', do: 'Pull the old filter downward out of the valve body, carefully pry the old filter neck seal out of the aluminum bore without scratching it, and seat the new seal and filter.', tools: ['gloves', 'flashlight'], stuck: ['Verify the old rubber seal is out of the case bore; double-sealing causes pump cavitation.'], view: { from: [9, 2.0, -8], at: [0, 4.1, -7.7] } },
      { part: 'transPan', do: 'Clean the pan and case mating rails completely dry, lay the new gasket on the pan, and lift the pan back into place.', tools: ['rags'], motion: { kind: 'fit', out: [[0, -1.2, 0], [0, -2.4, 0]] }, fits: ['transPan'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
      { part: 'transPanBolts', do: 'Start all pan bolts by hand and tighten evenly in a crisscross pattern in small stages.', tools: ['socket13?', 'extension', 'torqueFt'], specs: [['Torque', '8–10 ft-lb (11–14 N·m)']], motion: { kind: 'turn', deg: 360 }, fits: ['transPanBolts'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
    ],
  },

  refillTransFluid: {
    name: 'Refill ATF and check hot in Park',
    safety: ['running'],
    steps: [
      { part: 'transDipstick', do: 'Pull the transmission dipstick at the rear passenger side of the engine bay and pour in 3.5 qt of Dexron III or Dexron VI fluid through a clean funnel.', tools: ['funnel', 'rags'], specs: [['Initial fill', '3.5 qt (total pan service is 3.5–5 qt; do not overfill)']], view: { from: [-6.5, 15.5, 1], at: [-1.9, 8.8, -2.8] } },
      { part: 'transDipstick', do: 'Start the engine, foot on brake, pause briefly in each gear range, return to Park at idle, and check the dipstick hot. Top up in 1/2-pint steps into the cross-hatched HOT zone.', tools: ['rags', 'flashlight'], specs: [['Check condition', 'Level ground, engine idling, transmission warm, shifter in Park']], view: { from: [-6.5, 15.5, 1], at: [-1.9, 8.8, -2.8] } },
    ],
  },

  // ---- Battery test & replacement (GM side-terminal) ----
  testBattery: {
    name: 'Test the battery',
    safety: ['batteryGas'],
    steps: [
      { part: 'battery', do: 'With the engine off, measure DC voltage across the two side terminals.', tools: ['multimeter'], specs: [['Good resting voltage', '12.4 V or more'], ['Engine running', '13.5–14.8 V', 'check']], view: { from: [-9, 15, 9], at: [-5.1, 8.2, 4.2] } },
    ],
  },

  removeBattery: {
    name: 'Disconnect and remove the battery',
    safety: ['batteryShort', 'batteryGas'],
    steps: [
      { part: 'batteryNegCable', do: 'Loosen the negative side-terminal bolt and pull the black ground cable clear of the post.', tools: ['wrench8?'], specs: [['Order', 'Negative off first, on last']], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'batteryPosCable', do: 'Loosen the positive side-terminal bolt and pull the red cable clear so it cannot touch metal.', tools: ['wrench8?'], motion: { kind: 'turn', deg: -180 }, removes: ['batteryPosCable'], view: { from: [-3, 14.5, -1], at: [-4.6, 8.35, 3.1] } },
      { part: 'batteryHoldDown', do: 'Remove the hold-down bolt and wedge at the base of the battery tray.', tools: ['socket13?', 'ratchet', 'extension'], motion: { kind: 'turn', deg: -360 }, removes: ['batteryHoldDown'], view: { from: [-1.5, 13.5, 2.5], at: [-3.9, 7.4, 4.2] } },
      { part: 'battery', do: 'Lift the battery straight up and out of the tray, keeping it level.', tools: ['workGloves'], motion: { kind: 'pull', out: [[0, 2.2, 0], [0, 4.0, 0]] }, removes: ['battery'], view: { from: [-9, 15, 9], at: [-5.1, 8.2, 4.2] } },
    ],
  },

  installBattery: {
    name: 'Clean contacts and install the battery',
    safety: ['batteryShort', 'batteryGas'],
    steps: [
      { part: 'battery', do: 'Brush corrosion from both cable ends, then lower the battery into the tray with the side terminals facing the engine.', tools: ['terminalBrush', 'workGloves'], motion: { kind: 'fit', out: [[0, 2.2, 0], [0, 4.0, 0]] }, fits: ['battery'], view: { from: [-9, 15, 9], at: [-5.1, 8.2, 4.2] } },
      { part: 'batteryHoldDown', do: 'Fit the hold-down wedge against the battery base lip and tighten the bolt until the battery cannot shift.', tools: ['socket13?', 'ratchet', 'extension'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, fits: ['batteryHoldDown'], view: { from: [-1.5, 13.5, 2.5], at: [-3.9, 7.4, 4.2] } },
      { part: 'batteryPosCable', do: 'Fit the positive (red) cable onto the rear side terminal and tighten the side bolt.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Do not overtighten side-terminal bolts; the lead threads strip easily.'], motion: { kind: 'turn', deg: 180 }, fits: ['batteryPosCable'], view: { from: [-3, 14.5, -1], at: [-4.6, 8.35, 3.1] } },
      { part: 'batteryNegCable', do: 'Fit the negative (black) cable onto the front side terminal and tighten the side bolt.', tools: ['wrench8?'], specs: [['Order', 'Negative last'], ['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
    ],
  },

  // ---- Tune-up (4.3L VIN Z TBI) ----
  tuneUpService: {
    name: 'Replace air filter, inspect distributor, and change spark plugs',
    safety: ['hotOil'],
    supplies: ['Round TBI air filter', '6x ACDelco CR43TS (or CR43TSM) copper spark plugs', 'Matching distributor cap, rotor, and wire set if worn'],
    steps: [
      { part: 'airCleaner', do: 'Unscrew the center wing nut, lift off the round TBI air cleaner lid, replace the round paper filter, and inspect the TBI bore.', tools: [], motion: { kind: 'pull', out: [[0, 1.8, 0], [0, 3.0, 0]] }, removes: ['airCleaner'], view: { from: [6, 16, 7], at: [0, 9.5, -0.4] } },
      { part: 'distributor', do: 'Inspect the distributor cap at the rear center of the V6 for cracks or carbon tracking. Confirm whether your 1995 truck uses a vertical or horizontal cap before ordering a replacement.', tools: ['flashlight'], specs: [['Firing order', '1-6-5-4-3-2'], ['1995 note', 'Wires out top = vertical cap; wires out sides = horizontal cap', 'check']], view: { from: [4, 15, 3], at: [0.2, 8.9, -2.6] } },
      { part: 'sparkPlugs', do: 'Swap spark plugs one cylinder at a time so wires never cross. Verify the gap against the underhood VECI sticker, thread each plug in by hand, and tighten to spec.', tools: ['sparkSocket', 'ratchet', 'extension', 'torqueFt', 'feeler'], specs: [['Plug', 'ACDelco CR43TS copper'], ['Gap', '0.035–0.045 in (match VECI sticker)', 'check'], ['Torque', '11 ft-lb (15 N·m)']], stuck: ['Number 3 cylinder behind the steering shaft is easiest with a short extension and swivel from the wheel well.'], motion: { kind: 'turn', deg: 360 }, view: { from: [6, 15.5, 3], at: [2.8, 7, -0.8] } },
      { part: 'airCleaner', do: 'Reinstall the round air cleaner housing and tighten the center wing nut by hand.', tools: [], motion: { kind: 'fit', out: [[0, 1.8, 0], [0, 3.0, 0]] }, fits: ['airCleaner'], view: { from: [6, 16, 7], at: [0, 9.5, -0.4] } },
    ],
  },

  // ---- Horn ground clean ----
  cleanHornGrounds: {
    name: 'Clean radiator support grounds G108 and G109',
    steps: [
      { part: 'groundG108', do: 'Unbolt the left radiator support ground (Mitchell G108; component locator lists G125/G130/G180 — go by location on the left core support) and right ground G109, wire-brush the ring terminals and sheet metal to bright bare metal, and tighten.', tools: ['socket10?', 'ratchet', 'wireBrush'], specs: [['Crash check', 'Also inspect S145 splice and the loom crossing the left frame buckle'], ['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, view: { from: [8, 13, 1], at: [6.1, 8.2, 5.5] } },
      { part: 'horn', do: 'Press the horn pad on the steering wheel to confirm both horns sound cleanly.', tools: [], view: { from: [8, 11, 12], at: [5.6, 7.2, 5.75] } },
    ],
  },

  // ---- OBD1 ALDL diagnostic code check ----
  checkAldlCodes: {
    name: 'Verify DLC pin voltages and flash OBD1 trouble codes',
    safety: ['dlcPower'],
    steps: [
      { part: 'aldlDlc', do: 'Locate the 16-pin ALDL connector under the driver dash left of the steering column. Turn key ON (engine off) and measure pin voltages to bare metal before plugging anything in.', tools: ['multimeter', 'key', 'flashlight'], specs: [['Pin 16', '~12 V always hot (hands off)'], ['Pin 5', '0 V, < 1 ohm to ground'], ['Pin 9', '~4–5 V flickering (8192-baud A217 data)']], view: { from: [8, 7.5, -13.5], at: [5.2, 6.6, -9.2] } },
      { part: 'aldlDlc', do: 'Turn key OFF, bridge pin 5 to pin 6 with a short jumper wire, then turn key ON (engine off) and count the Service Engine Soon flashes.', tools: ['jumperWire', 'key'], specs: [['Code 12', '1 flash, pause, 2 flashes = system OK (repeats 3 times)']], stuck: ['Key OFF and pull the jumper wire before starting the engine.'], view: { from: [8, 7.5, -13.5], at: [5.2, 6.6, -9.2] } },
    ],
  },

  // ---- Brake warning light & parking brake check ----
  checkBrakeLight: {
    name: 'Rule out hydraulic loss and test parking brake switch',
    safety: ['brakeSafety'],
    steps: [
      { part: 'masterCylinder', do: 'Check the DOT 3 fluid level through both windows of the master cylinder reservoir. If low, stop and inspect every wheel cylinder, caliper, and line for leaks.', tools: ['flashlight'], specs: [['Fluid', 'DOT 3 (must be above MIN)']], view: { from: [8, 15, 3], at: [3.8, 9.2, -0.9] } },
      { part: 'parkingBrakePedal', do: 'Press the service brake pedal firmly to confirm it does not sink. Then pull the parking brake release handle and lift the parking brake pedal fully by hand to see if the BRAKE light goes out.', tools: [], view: { from: [9, 8.5, -13.5], at: [6.5, 5.8, -8.5] } },
      { part: 'parkingBrakePedal', do: 'Unplug the single TAN/WHT wire at the parking brake pedal switch with the key ON. If the BRAKE light goes out, the fault is the pedal or switch; if it stays on, check the Left I/P Diode Module, Brake Pressure Warning Switch (left rear engine bay, TAN/WHT), and ABS BPMV pin H (Fig. 39).', tools: ['key', 'flashlight'], view: { from: [9, 8.5, -13.5], at: [6.5, 6.2, -8.2] } },
      { part: 'rearDrum', do: 'Have a helper press and release the parking brake while you inspect the front cable along the left frame rail and the split to both rear drum cables. A cable that stays slack is seized inside its housing.', tools: ['helper', 'flashlight'], view: { from: [14, 4.0, -21], at: [5.5, 3.5, -27.5] } },
    ],
  },

  // ---- Front shock absorbers (2WD, mirrored sides) ----
  removeFrontWheel: {
    name: 'Remove the front wheel',
    steps: [
      { part: 'wheelFront', do: 'Crack the five lug nuts loose half a turn while the tire touches the ground, then remove the lug nuts and pull the wheel off once the front is on stands.', tools: ['socket19?', 'breakerBar', 'ratchet'], specs: [['Bolt pattern', '5 x 4.75 in']], motion: { kind: 'pull', out: [[2.5, 0, 0], [4.5, 0, 0]] }, removes: ['wheelFront'], view: { from: [18, 5.5, 4], at: [7.0, 3.4, 0] } },
    ],
  },

  replaceFrontShock: {
    name: 'Replace the 2WD front shock absorber',
    safety: ['coilSpring'],
    supplies: ['New 2WD front shock absorber (non-ZQ8) with upper bushings and retainer washers'],
    steps: [
      { part: 'frontShock', do: 'Hold the upper shock stem flat from inside the wheel well and remove the upper stem nut, retainer washer, and rubber grommet.', tools: ['wrench14?', 'socket14?', 'ratchet'], stuck: ['Soak rusty stem threads with penetrating oil first.'], motion: { kind: 'turn', deg: -360 }, view: { from: [13, 6.2, 3], at: [4.85, 5.7, 0] } },
      { part: 'frontShock', do: 'Remove the two lower shock mounting bolts beneath the lower control arm and pull the shock straight down through the coil spring pocket.', tools: ['socket12?', 'wrench10?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0, -2.5, 0], [0, -4.0, 0]] }, removes: ['frontShock'], view: { from: [12, 2.2, 3], at: [4.85, 3.2, 0] } },
      { part: 'frontShock', do: 'Slide the new shock up through the lower control arm with the lower washer and bushing in place, install both lower bolts, and tighten to specification.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '20 ft-lb (27 N·m)']], motion: { kind: 'fit', out: [[0, -2.5, 0], [0, -4.0, 0]] }, fits: ['frontShock'], view: { from: [12, 2.2, 3], at: [4.85, 3.2, 0] } },
      { part: 'frontShock', do: 'Install the upper rubber grommet, retainer washer, and new stem nut, then tighten to specification while holding the stem.', tools: ['wrench14?', 'torqueIn'], specs: [['Torque', '132 in-lb (14.9 N·m)']], motion: { kind: 'turn', deg: 360 }, view: { from: [13, 6.2, 3], at: [4.85, 5.7, 0] } },
    ],
  },

  fitFrontWheel: {
    name: 'Refit the front wheel and torque lugs',
    steps: [
      { part: 'wheelFront', do: 'Lift the wheel onto the five studs, hand-thread all five lug nuts tapered side in, and snug them in a star pattern.', tools: ['socket19?', 'ratchet'], motion: { kind: 'fit', out: [[2.5, 0, 0], [4.5, 0, 0]] }, fits: ['wheelFront'], view: { from: [18, 5.5, 4], at: [7.0, 3.4, 0] } },
      { part: 'wheelFront', do: 'After lowering the truck onto its tires, torque all five lug nuts in a star pattern.', tools: ['socket19?', 'torqueFt'], specs: [['Torque', '95 ft-lb (129 N·m)']], motion: { kind: 'turn', deg: 180 }, view: { from: [18, 5.5, 4], at: [7.0, 3.4, 0] } },
    ],
  },

  // ---- Shared airbag disarm/rearm & G117 ground clean ----
  disarmAirbag: {
    name: 'Disarm the 1995 driver airbag and lock the steering wheel',
    safety: ['airbag', 'batteryShort'],
    steps: [
      { part: 'steeringWheel', do: 'Point the front wheels straight ahead, turn the ignition key to LOCK, remove the key, and loop the driver seat belt through the steering wheel rim and buckle it so the shaft cannot spin.', tools: ['key'], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
      { part: 'batteryNegCable', do: 'Disconnect the negative battery cable first and tuck it clear of the post.', tools: ['wrench8?'], specs: [['Order', 'Negative off first']], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'fuseBlock', do: 'Pull Fuse 22 (AIR BAG 10 A) from the left dash fuse block and wait 10 minutes.', tools: ['flashlight'], view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] } },
      { part: 'airbagCpaConnector', do: 'Remove the lower dash knee panel and unplug the bright yellow CPA connector at the base of the steering column.', tools: ['socket7?', 'ratchet', 'flashlight'], removes: ['airbagCpaConnector'], view: { from: [6, 7.5, -12.5], at: [3.7, 7.2, -7.5] } },
    ],
  },

  rearmAirbag: {
    name: 'Re-enable the driver airbag and verify warning lamp',
    safety: ['airbag'],
    steps: [
      { part: 'airbagCpaConnector', do: 'Plug the yellow CPA connector back together until it clicks, snap its lock tab in, and refit the lower dash knee panel.', tools: ['socket7?', 'ratchet'], fits: ['airbagCpaConnector'], view: { from: [6, 7.5, -12.5], at: [3.7, 7.2, -7.5] } },
      { part: 'fuseBlock', do: 'Reinstall the AIRBAG fuse in the left dash fuse block and unbuckle the seatbelt from the steering wheel.', tools: [], view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] } },
      { part: 'batteryNegCable', do: 'Reconnect the negative battery cable and tighten the side-terminal bolt.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'instrumentCluster', do: 'Stand clear of the wheel, turn key ON, and confirm the AIRBAG light flashes 7 times and goes out.', tools: ['key'], specs: [['Normal self-test', 'Flashes 7 times then turns off']], view: { from: [3.5, 11, -15], at: [3.7, 9.5, -9.4] } },
    ],
  },

  cleanGroundG117: {
    name: 'Clean ground G117 at rear of right cylinder head',
    steps: [
      { part: 'groundG117', do: 'Locate ground G117 on the rear of the passenger-side cylinder head. Remove the ground nut or bolt, wire-brush the eyelets and contact face to bright bare metal, and retighten.', tools: ['socket10?', 'ratchet', 'extension', 'wireBrush', 'flashlight'], specs: [['Serves', 'Wiper module, dash ground bus, cluster, convenience center'], ['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, view: { from: [-5, 14, 2], at: [-2, 7.5, -3.2] } },
    ],
  },

  // ---- Queenie Job 0: Interactive Crash Damage & Frame Load-Path Analysis ----
  crashLoadPathTour: {
    name: 'Trace the front-left crash load path (press S at any step to compare Straight vs. Damaged)',
    steps: [
      { part: 'bumperFrontHurt', do: '1. Primary contact: a low, rigid front-left oblique hit shoved the left bumper end inward and downward (~8–13 cm) and tore the top strip off its clips. Press S to flip Straight vs. Damaged.', tools: [], specs: [['Impact angle', '~10:30–11:00 o\'clock oblique (low front crash beam)'], ['View tip', 'Press S anytime to toggle Straight ↔ Damaged']], view: { from: [16, 6.5, 16], at: [5.5, 5.2, 6.5] } },
      { part: 'fenderFrontHurt', do: '2. Sheet-metal crush: the left fender crumpled ~8–9 cm behind the headlamp and drove straight rearward, closing the door gap and slamming into the driver door\'s lower front lip.', tools: [], specs: [['Measured crush', '~8–9 cm inward behind headlamp (from exterior scan)']], view: { from: [19, 8.5, 8], at: [6.8, 7.2, 0.5] } },
      { part: 'wheelFrontHurt', do: '3. Wheel & suspension load: the front-left wheel took a direct rearward and inward blow — shoved ~3.5 cm back with ~6° negative camber (original wheel/tire blown, front shocks leaking).', tools: [], specs: [['Setback / Camber', '~3.5 cm rearward / ~−6° camber (check spindle, arms & crossmember)']], view: { from: [17, 5.0, 6], at: [6.8, 3.5, 0] } },
      { part: 'frameRailsHurt', do: '4. Critical frame V-buckle: force traveled past the rigid coil-spring tower and folded the left boxed rail inward right ahead of the #1 cab mount. Coating split on BOTH top and bottom edges — treat as a kink until cold-pulled and dye-penetrant crack-tested.', tools: [], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'doorHurt'], specs: [['Status', 'DO NOT DRIVE — unclip brake lines & harness over the crease before any pull'], ['Shop gate', 'Demand 3D printouts (≤3 mm at LCA mounts) + dye-penetrant crack test; swap frame if cracked']], view: { from: [14, 4.5, -2.5], at: [4.1, 3.8, -2.8] } },
      { part: 'steeringBox', do: '5. Steering & crossmember stress: crash load passed through the tie rod, pitman arm, steering box, and crossmember. Inspect all 3 box ears, rail cracks at the 3 mounting bolts, sector-shaft splines, LCA pivot holes, and right-rail sway.', tools: [], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'hood'], specs: [['Steering box rail bolts', '55 ft-lb (75 N·m)'], ['High-risk checks', 'Box ears, rail bolt cracks, twisted sector splines, ovaled LCA holes, right-rail sway']], view: { from: [12, 5.0, 6.5], at: [4.6, 4.1, 2.2] } },
      { part: 'doorHurt', do: '6. Jammed door & snapped mirror: the pushed-back fender folded the lower front lip of the driver door and jammed it shut; the manual side mirror snapped off at the stalk.', tools: [], specs: [['Rule', 'Never force the jammed door open from inside — loosen fender bolts and wedge clear first']], view: { from: [20, 8.5, -2], at: [8.0, 7.2, -6.5] } },
      { part: 'doorGlassHurt', do: '7. Bent driver door top: the upper window frame and rain visor bowed outward away from the A-pillar and roofline. Measure both door-opening diagonals and the #1 cab mount before re-arching the window frame.', tools: [], specs: [['Why it bowed', 'IIHS S-10 offset tests show crash load alone bows the door out (plus any prying after the jam)']], view: { from: [19, 13.5, -5], at: [7.2, 12.6, -10.5] } },
      { part: 'groundG108', do: '8. Crash-zone electrical: left radiator core-support shift sits right on the horn ground and front lamp loom. Inspect the left core-support ground (G108 / G125/G130/G180), S145 splice, left ABS sensor wire, and the harness crossing the rail buckle.', tools: [], seeThrough: ['fenderFrontHurt', 'bumperFrontHurt', 'grille', 'hood'], specs: [['Check', 'Clean left core-support ground to bare metal & test horn relay / DK GRN wire']], view: { from: [11, 11.5, 11], at: [5.8, 8.0, 5.6] } },
    ],
  },

  // ---- Queenie Job 1: 2WD Front Suspension, Spindle & Coil Spring Rebuild ----
  stripFrontCorner: {
    name: 'Remove caliper, shock, sway link, tie rod, spindle, arms & coil spring',
    safety: ['coilSpring', 'steeringSafety'],
    supplies: ['Replacement 2WD 1994–2004 donor spindle/caliper/rotor, upper arm, lower arm, coil spring + insulator, shock, sway link', 'New cotter pins for ball joints and tie rod'],
    steps: [
      { part: 'frontCaliper', do: 'Unbolt the brake caliper guide pins and hang the caliper from the upper frame rail with strong wire — NEVER let it hang by the rubber brake hose. Unbolt the hose bracket and ABS wire from the upper arm.', tools: ['socket14?', 'ratchet', 'strongWire'], specs: [['Donor check', 'Count caliper pistons (1998+ donors may be dual-piston: match both sides)']], motion: { kind: 'pull', out: [[1.0, 0.8, -0.5], [1.6, 1.8, -1.0]] }, removes: ['frontCaliper'], view: { from: [13, 4.5, -3], at: [6.0, 3.5, -1.0] } },
      { part: 'frontShock', do: 'Remove the front shock absorber FIRST (before touching the ball joints or coil spring): remove the upper stem nut, unbolt the two lower bolts under the lower control arm, and pull the shock straight down through the spring pocket.', tools: ['wrench14?', 'socket14?', 'socket12?', 'ratchet', 'extension'], specs: [['Haynes order', 'Shock MUST come out before releasing the coil spring']], motion: { kind: 'pull', out: [[0, -2.5, 0], [0, -4.0, 0]] }, removes: ['frontShock'], view: { from: [12, 3.2, 3], at: [4.85, 4.2, 0] } },
      { part: 'frontSwayLink', do: 'Remove the stabilizer bar end link nut and slide out the bolt, keeping the exact order of washers, rubber grommets, and center spacer.', tools: ['socket14?', 'wrench14?', 'ratchet'], motion: { kind: 'pull', out: [[0, -1.2, 0], [0, -2.0, 0]] }, removes: ['frontSwayLink'], view: { from: [12, 3.5, 4], at: [5.1, 3.0, 0.7] } },
      { part: 'tieRod', do: 'Pull the cotter pin, remove the outer tie-rod castle nut, and separate the tie-rod stud from the steering knuckle arm using a puller. Keep Queenie’s 1982–95 tie rod and test-fit its taper in any 1996+ donor spindle.', tools: ['needlePliers', 'socket18?', 'ratchet', 'ballJointTool'], specs: [['Fitment rule', 'Tie rods differ 1982–95 vs 1996–05']], motion: { kind: 'pull', out: [[0, -1.0, 0], [0, -1.8, 0]] }, removes: ['tieRod'], view: { from: [12, 3.5, 4], at: [5.2, 3.1, 1.0] } },
      { part: 'coilSpring', do: 'Loop a heavy safety chain through the lower control arm and coil spring coils (with slack to drop), then position a floor jack snugly under the OUTER end of the lower control arm (near the lower ball joint) to hold spring tension safely.', tools: ['safetyChain', 'jack'], specs: [['Critical safety', 'Jack belongs under the OUTER end of the lower arm and safety chain MUST capture the spring before separating either ball joint']], view: { from: [12, 4.2, 4], at: [4.85, 4.0, 0] } },
      { part: 'frontSpindle', do: 'With the floor jack firmly supporting the outer end of the lower control arm, remove the cotter pins, loosen the upper and lower ball joint castle nuts (leave each nut on 2 threads to catch the pop), break both tapers with a separator, then remove the nuts and pull the spindle/rotor assembly.', tools: ['needlePliers', 'socket21?', 'breakerBar', 'ballJointTool', 'jack'], motion: { kind: 'pull', out: [[2.0, 0, 0], [3.5, 0, 0]] }, removes: ['frontSpindle', 'frontRotor'], view: { from: [13, 4.2, 3], at: [5.8, 3.6, 0] } },
      { part: 'upperControlArm', do: 'Mark, count, and bag the front vs rear alignment shims behind the upper control arm shaft BEFORE unbolting the 18 mm upper arm frame nuts (equal shims = camber, unequal = caster). Remove the upper arm.', tools: ['paintMarker', 'socket18', 'ratchet', 'extension'], specs: [['Frame nuts', '18 mm (hold bolt head + nut)'], ['Donor rule', '2WD 1994–2004 S10/Sonoma only (no 4WD/ZR2)']], stuck: ['Factory upper ball joints are riveted; aftermarket replacements bolt on (11–13 mm). Spray frame-pocket nuts with penetrating oil first.'], motion: { kind: 'pull', out: [[1.8, 0.5, 0], [3.2, 0.8, 0]] }, removes: ['upperControlArm'], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
      { part: 'lowerControlArm', do: 'Slowly lower the floor jack under the outer end of the lower control arm until the coil spring relaxes completely and lifts free (with safety chain attached). Then remove the REAR lower pivot bolt first, followed by the front pivot bolt, and pull the lower control arm.', tools: ['socket21?', 'breakerBar', 'jack', 'safetyChain'], motion: { kind: 'pull', out: [[0, -1.6, 0], [0, -3.0, 0]] }, removes: ['lowerControlArm', 'coilSpring'], view: { from: [12, 3.2, 3], at: [4.8, 2.8, 0] } },
      { part: 'frameRails', do: 'Before any frame pull, unclip the brake lines and wiring harness clipped across the left rail buckle. Inspect for flattened or kinked brake lines, fluid seeps, and pinched wire insulation.', tools: ['flashlight'], specs: [['Stop if', 'Any brake-line kink, flat spot, or fluid seep']], view: { from: [14, 4.2, -3], at: [4.2, 3.8, -2.7] } },
      { part: 'frameRails', do: 'At the frame shop, demand before-and-after 3D numeric printouts (left rail, right rail, center section), a measured cold hydraulic pull (4-point center anchor, control arm mounts held within 3 mm), and a dye-penetrant crack test at the crease, lower arm pivot holes, and steering-box bolt holes.', tools: ['flashlight'], specs: [['Heat limit (GM mild steel)', 'Never cherry-red; max 1,200 °F / 650 °C, 2x 90 s, air-cool only (VERIFY 1995)'], ['Sectioning', 'No GM front-rail sectioning rule found — price a 1994–97 2WD 108.3" reg-cab frame swap if cracked']], view: { from: [14, 4.2, -3], at: [4.2, 3.8, -2.7] } },
    ],
  },

  installFrontCorner: {
    name: 'Install arms, coil spring, spindle, tie rod, shock & torque at ride height',
    safety: ['coilSpring', 'rideHeightTorque', 'steeringSafety'],
    steps: [
      { part: 'coilSpring', do: 'Seat the coil spring with the flat end (gripper notch) and rubber insulator UP in the frame pocket, and the taped end DOWN in the lower arm covering one drain hole while leaving the other drain hole open.', tools: ['safetyChain', 'jack'], motion: { kind: 'fit', out: [[0, -1.6, 0], [0, -3.0, 0]] }, fits: ['coilSpring', 'lowerControlArm'], view: { from: [12, 3.8, 3], at: [4.85, 3.8, 0] } },
      { part: 'lowerControlArm', do: 'Jack the lower control arm smoothly into the frame brackets with safety chain attached, insert both pivot bolts FROM THE FRONT, and snug the nuts loosely (DO NOT final-torque until ride height!).', tools: ['socket21?', 'ratchet', 'jack'], specs: [['Final torque at ride height', 'Front 85 ft-lb (115 N·m), Rear 72 ft-lb (98 N·m)']], view: { from: [12, 3.2, 3], at: [4.8, 2.8, 0] } },
      { part: 'upperControlArm', do: 'Fit the upper control arm with bolt heads facing inward toward each other, reinstall the exact recorded alignment shim packs, and torque the frame nuts and shaft nuts.', tools: ['socket18?', 'torqueFt'], specs: [['Frame nuts Torque', '65 ft-lb (88 N·m)'], ['Shaft nuts Torque', '85 ft-lb (115 N·m)']], motion: { kind: 'fit', out: [[1.8, 0.5, 0], [3.2, 0.8, 0]] }, fits: ['upperControlArm'], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
      { part: 'frontSpindle', do: 'Mount the spindle onto both ball joints, torque the lower and upper castle nuts, advance ONLY tighter to line up the cotter pin holes, and install NEW cotter pins. Remove the safety chain once seated.', tools: ['socket21?', 'torqueFt', 'pliers', 'needlePliers'], specs: [['Upper ball joint Torque', '61 ft-lb (83 N·m)'], ['Lower ball joint Torque', '79 ft-lb (107 N·m)']], stuck: ['If a ball joint stud spins while tightening, press it firmly into the taper with big pliers or light jack pressure under the lower arm.'], motion: { kind: 'fit', out: [[2.0, 0, 0], [3.5, 0, 0]] }, fits: ['frontSpindle', 'frontRotor'], view: { from: [13, 4.2, 3], at: [5.8, 3.6, 0] } },
      { part: 'tieRod', do: 'Seat the outer tie-rod stud into the spindle, torque the castle nut, fit a new cotter pin, and verify adjuster sleeve threads are equal within 3 turns with the sleeve slot NOT in the clamp gap.', tools: ['socket18?', 'torqueFt', 'needlePliers'], specs: [['Tie-rod-to-knuckle Torque', '39 ft-lb (53 N·m)', 'check'], ['Relay rod Torque', '35 ft-lb (47 N·m)']], motion: { kind: 'fit', out: [[0, -1.0, 0], [0, -1.8, 0]] }, fits: ['tieRod'], view: { from: [12, 3.5, 4], at: [5.2, 3.1, 1.0] } },
      { part: 'frontSwayLink', do: 'Reinstall the stabilizer end link with washers, grommets, and spacer in order (bushing slits on the frame bar face forward) and torque the link nut.', tools: ['socket14?', 'wrench14?', 'torqueIn'], specs: [['Link nut Torque', '150 in-lb (17.0 N·m)'], ['Frame clamp bolts', '26 ft-lb (35 N·m)']], motion: { kind: 'fit', out: [[0, -1.2, 0], [0, -2.0, 0]] }, fits: ['frontSwayLink'], view: { from: [12, 3.5, 4], at: [5.1, 3.0, 0.7] } },
      { part: 'frontCaliper', do: 'Slide the caliper over the rotor, torque the guide pins (37 ft-lb single-piston / 85 ft-lb dual-piston), and bolt the brake hose bracket and ABS wire back to the upper arm. Pump the brake pedal firm before moving the truck.', tools: ['socket14?', 'torqueFt'], specs: [['Single-piston Torque', '37 ft-lb (50 N·m)'], ['Dual-piston donor', '85 ft-lb (115 N·m)'], ['Banjo bolt', '32 ft-lb (43 N·m)']], motion: { kind: 'fit', out: [[1.0, 0.8, -0.5], [1.6, 1.8, -1.0]] }, fits: ['frontCaliper'], view: { from: [13, 4.5, -3], at: [6.0, 3.5, -1.0] } },
      { part: 'lowerControlArm', do: 'With the wheels on and the truck resting on the ground at normal ride height, final-torque both lower control arm pivot bolts.', tools: ['socket21?', 'torqueFt'], specs: [['Front pivot Torque', '85 ft-lb (115 N·m)'], ['Rear pivot Torque', '72 ft-lb (98 N·m)']], view: { from: [12, 3.2, 3], at: [4.8, 2.8, 0] } },
      { part: 'upperControlArm', do: 'Get a 4-wheel thrustline alignment printout and verify matching left/right SAI, Included Angle (SAI + Camber), Setback near 0, Thrust Angle near 0°, and similar left/right upper control arm shim stacks. Re-check alignment after ~500 miles.', tools: [], specs: [['Camber / Caster / Toe (1994 ref)', '+0.8° (+0.3 to +1.3°) / +2.0° (+1.5 to +2.5°) / +0.15 in (VERIFY 1995)'], ['Diagnostic rule', 'Camber off + SAI normal = bent spindle; Camber & SAI both off = bent arm or shifted frame mount']], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
    ],
  },

  // ---- Queenie Job 2: Steering Gear Box, Pitman Arm & Power Steering Bleed ----
  swapSteeringBox: {
    name: 'Remove and replace steering box, pitman arm & bleed system',
    safety: ['airbag', 'steeringSafety'],
    supplies: ['Replacement pitman arm and/or steering gear box', 'NEW pitman-to-relay-rod nut', 'Power steering fluid'],
    steps: [
      { part: 'columnShaftJoint', do: 'Pry off the plastic U-joint shield, paint-mark the intermediate shaft to the steering box input shaft, and remove the pinch bolt.', tools: ['paintMarker', 'socket12?', 'ratchet', 'extension'], motion: { kind: 'turn', deg: -360 }, removes: ['columnShaftJoint'], view: { from: [10, 8.0, -2], at: [4.1, 6.2, -3.5] } },
      { part: 'steeringBox', do: 'Place a drain pan underneath. Use a flare-nut wrench on the high-pressure power steering line and hose clamp pliers on the return line, then cap the ports.', tools: ['flareWrench', 'clampPliers', 'drainPan', 'rags'], view: { from: [11, 5.5, 6], at: [4.7, 4.2, 2.7] } },
      { part: 'pitmanArm', do: 'Paint-mark the pitman arm to the steering box shaft, remove the pitman-to-relay-rod nut, and separate the pitman arm from the relay rod with a puller.', tools: ['paintMarker', 'socket18?', 'ratchet', 'ballJointTool'], view: { from: [11, 3.2, 5], at: [4.3, 3.2, 1.8] } },
      { part: 'steeringBox', do: 'Remove the three steering gear-to-frame bolts from outside the left frame rail and lower the steering box out. Inspect all three box mounting ears, the rail around the three bolt holes for cracks or oval holes, and the sector shaft splines for any spiral twist.', tools: ['socket18?', 'breakerBar', 'ratchet', 'flashlight'], specs: [['Replace box if', 'Any cracked ear, twisted sector splines, or uneven lock-to-lock turns']], motion: { kind: 'pull', out: [[0, -1.8, 0], [0, -3.5, 0]] }, removes: ['steeringBox', 'pitmanArm'], view: { from: [11, 5.0, 6], at: [4.7, 4.2, 2.7] } },
      { part: 'pitmanArm', do: 'Clamp the steering box securely in a heavy vise to remove the pitman nut and pull the pitman arm with a pitman puller. Fit the replacement pitman arm aligned to the splines (NEVER hammer it on) and torque the gear-shaft nut.', tools: ['pitmanPuller', 'torqueFt'], specs: [['Pitman-to-gear Torque', '185 ft-lb (251 N·m)']], view: { from: [11, 3.2, 5], at: [4.3, 3.2, 1.8] } },
      { part: 'steeringBox', do: 'Lift the steering box into place, torque the three frame bolts, connect the relay rod with a NEW nut, torque the power steering line fittings, and align/torque the intermediate shaft pinch bolt.', tools: ['socket18?', 'socket12?', 'flareWrench', 'torqueFt'], specs: [['Frame bolts Torque', '55 ft-lb (75 N·m)'], ['Pitman-to-relay NEW nut', '35 ft-lb (47 N·m)'], ['Pressure line', '21 ft-lb (28 N·m)'], ['Pinch bolt', '26 ft-lb (35 N·m)']], motion: { kind: 'fit', out: [[0, -1.8, 0], [0, -3.5, 0]] }, fits: ['steeringBox', 'pitmanArm', 'columnShaftJoint'], view: { from: [11, 5.0, 6], at: [4.7, 4.2, 2.7] } },
      { part: 'powerSteeringPump', do: 'Fill the power steering reservoir to COLD, start the engine at fast idle, and slowly turn the steering wheel side-to-side (without hitting the stops) while topping off until air bubbles disappear.', tools: ['funnel', 'rags'], view: { from: [9, 12, 6], at: [2.5, 7.6, 1.9] } },
    ],
  },

  // ---- Queenie: free the driver door while the bent fender is still on ----
  freeJammedDoor: {
    name: 'Free the driver door from the bent fender',
    safety: ['sharpMetal'],
    steps: [
      { part: 'door', do: 'Unlock the driver door from the passenger side. Hold the outside handle open and pull the rear edge gently. If it moves, only the front edge is caught. If not, stop: check the latch and rods first.', tools: ['key', 'helper'], view: { from: [21, 9, -16], at: [8.1, 7, -14] } },
      { part: 'door', do: 'Shine a light down the gap between fender and door. Mark every spot where metal touches metal with the paint marker. Expect most of them below the body line.', tools: ['flashlight', 'paintMarker'], view: { from: [20, 8.5, 1], at: [8.1, 7, -4.8] } },
      { part: 'fenderFront', do: 'Loosen the two fender bolts at the top rear, under the hood, and the one low at the rear of the wheelhouse, behind its cover. Leave them in by a few threads. The bolt inside the door opening cannot be reached yet.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension', 'workGloves'], specs: [['Bolts at the rear edge', '4: two at the top, one low, one inside the door opening']], view: { from: [17, 7, 4], at: [7.8, 6, -3.5] } },
      { part: 'fenderFront', do: 'Slide a wooden or plastic wedge into the gap at the lowest mark. Ease the fender outward and forward, a little at a time, from mark to mark, until the gap is clear.', tools: ['trimTool', 'workGloves', 'glasses', 'helper'], view: { from: [20, 8.5, 1], at: [8.1, 7, -4.8] } },
      { part: 'door', do: 'Have a helper hold the fender away while you open the door slowly. If metal touches, stop and make more room. Never force the door: that bends the hinges.', tools: ['helper', 'workGloves'], view: { from: [23, 9, -4], at: [8.1, 7, -8] } },
      { part: 'door', do: 'Lift the rear edge of the open door and watch the hinges. Play, a bent hinge or a cracked pillar is body shop work.', tools: ['flashlight', 'workGloves'], view: { from: [21, 9, -1], at: [8, 7, -5.5] } },
      { part: 'door', do: 'Straighten the folded front lip of the door with padded pliers, a little at a time.', tools: ['pliers', 'rags', 'workGloves', 'glasses'], view: { from: [20, 8.5, 1], at: [8.1, 7, -4.8] } },
      { part: 'doorGlass', do: 'Compare both door-opening diagonals and inspect the #1 front cab mount FIRST (crash load alone can bow an S-10 door out). Only once the opening is square, roll the glass all the way DOWN, remove the rain visor, pad a wood block at the beltline, and push the bent upper window frame inward in small steps until paper drags evenly around the seal.', tools: ['rags', 'helper', 'glasses'], specs: [['Stop if', 'Beltline weld tears or paint cracks (use a donor door instead)']], view: { from: [20, 13.5, -6], at: [7.5, 12.8, -11.5] } },
      { part: 'fenderFront', do: 'Snug the bolts again with the fender as far forward as it goes. Open and close the door slowly five times and check that nothing touches.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension'], specs: [['Torque', 'No value given. Snug, by hand']], view: { from: [20, 8.5, 1], at: [8.1, 7, -4.8] } },
    ],
  },

  // ---- Queenie Job 3: 1994-97 Front Fender, Grille & Manual Mirror ----
  swapFenderAndMirror: {
    name: 'Replace left front fender, grille and manual side mirror',
    safety: ['airbag'],
    supplies: ['1994–2004 non-ZR2 left fender (after frame is straightened)', '1994–97 grille / bumper / headlamp parts if damaged', 'Manual left side mirror'],
    steps: [
      { part: 'grille', do: 'Remove the upper and inner grille bolts, release the lower clips gently, and lift off the 1994–97 grille (1998+ grilles and headlights do not fit 1994–97 core supports).', tools: ['socket10?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0, 0, 1.5], [0, 0, 3.0]] }, removes: ['grille'], view: { from: [10, 9.5, 16], at: [0, 7.4, 7.3] } },
      { part: 'headlight', do: 'Unplug the headlamp and marker lamp connectors on the left side, and move anything else that is in the way of the fender.', tools: [], view: { from: [14, 9.5, 14], at: [6, 7.7, 6.5] } },
      { part: 'bumperFront', do: 'Remove the fasteners between the bumper cover and the fenders. Have a helper hold the bumper, remove its bolts and braces, and take it off.', tools: ['socket13?', 'ratchet', 'extension', 'helper'], motion: { kind: 'pull', out: [[0, 0, 2], [0, 0, 4]] }, removes: ['bumperFront'], view: { from: [14, 7, 17], at: [0, 5, 7] } },
      { part: 'hood', do: 'Mark where the hinges sit on the hood. With a helper holding it, remove the hinge bolts and lift the hood off.', tools: ['paintMarker', 'socket13?', 'ratchet', 'helper'], motion: { kind: 'pull', out: [[0, 2, 0], [0, 5, 0]] }, removes: ['hood'], view: { from: [18, 17, 16], at: [0, 9.5, 0] } },
      { part: 'fenderFront', do: 'Remove the bolts of the wheelhouse cover and take the cover out. Then remove the end piece of the cowl vent grille on this side.', tools: ['socket10?', 'ratchet', 'extension'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Open the door. Remove the four bolts at the rear edge of the fender: one low 10 mm at the rear rocker/wheelhouse, one hidden 10 mm inside the door jamb near the hinge pillar, and two 10 mm at the top cowl.', tools: ['socket10', 'wrench10?', 'socket13?', 'ratchet', 'extension'], specs: [['Bolts at the rear edge', '4 (10 mm top cowl, lower rocker, and hidden door-jamb bolt)']], stuck: ['The hidden door-jamb bolt is often buried in dirt or undercoating; spray with penetrating oil and use a short 10 mm socket or open-end wrench through the open door gap.'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Remove the bolts along the top edge, if there are any, and those at the radiator support. Lift the fender off with a helper.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension', 'helper'], specs: [['Donor rule', 'Any 1994–2004 non-ZR2 S10/Sonoma/Blazer/Jimmy fender fits after frame straightening']], motion: { kind: 'pull', out: [[2.5, 0, 0], [4.5, 0, 0]] }, removes: ['fenderFront'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Hold the new fender in place and start all its bolts by hand. Even out the gap to the door, then snug the bolts and refit the wheelhouse cover and the cowl end piece.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension', 'helper'], specs: [['Torque', 'No value given. Snug, by hand'], ['Gap to the door', 'No value given. Match the right side']], motion: { kind: 'fit', out: [[2.5, 0, 0], [4.5, 0, 0]] }, fits: ['fenderFront'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'hood', do: 'Refit the hood on its hinge marks with a helper, and snug the hinge bolts.', tools: ['socket13?', 'ratchet', 'helper'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 2, 0], [0, 5, 0]] }, fits: ['hood'], view: { from: [18, 17, 16], at: [0, 9.5, 0] } },
      { part: 'bumperFront', do: 'Refit the bumper with a helper, snug its bolts and braces, and plug the lamps back in.', tools: ['socket13?', 'ratchet', 'extension', 'helper'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 0, 2], [0, 0, 4]] }, fits: ['bumperFront'], view: { from: [14, 7, 17], at: [0, 5, 7] } },
      { part: 'grille', do: 'Reinstall the grille, align the lower clips, and tighten the grille bolts.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 0, 1.5], [0, 0, 3.0]] }, fits: ['grille'], view: { from: [10, 9.5, 16], at: [0, 7.4, 7.3] } },
      { part: 'door', do: 'To replace the manual mirror: press in the door panel behind the manual window crank, pull the spring clip with hooked wire, remove door pull screws, and lift the door panel UP to unhook it (never pull straight out).', tools: ['trimTool', 'socket7?', 'ratchet'], view: { from: [17, 9.0, -11], at: [8.2, 7.6, -11.5] } },
      { part: 'mirror', do: 'Remove the three mirror mounting nuts inside the upper front door corner, swap the manual mirror, tighten the nuts, and hook the door panel back down into place.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'pull', out: [[1.5, 0, 0], [2.5, 0, 0]] }, view: { from: [15, 12.0, -8.5], at: [9.3, 11.0, -8.6] } },
    ],
  },

  // ---- Queenie Job 4: Steering Column / Multifunction Switch ----
  swapSteeringColumn: {
    name: 'Inspect multifunction switch and service 1995–97 tilt column',
    safety: ['airbag'],
    steps: [
      { part: 'multifunctionSwitch', do: 'Pull the lower dash panel and column covers (T25 Torx and small bolts). Inspect the BOXI / GM 26100986 multifunction switch and mounting threads before ordering a full column.', tools: ['torx25?', 'socket7?', 'ratchet', 'flashlight'], view: { from: [6, 11.5, -14.5], at: [4.2, 9.5, -11.1] } },
      { part: 'columnShaftJoint', do: 'If removing the column, paint-mark the lower steering shaft joint, remove the pinch bolt, disconnect shift/park cables and plugs, and torque the pinch bolt on reassembly.', tools: ['paintMarker', 'socket12?', 'torqueFt'], specs: [['Torque', '26 ft-lb (35 N·m)']], motion: { kind: 'turn', deg: 360 }, view: { from: [10, 8.0, -2], at: [4.1, 6.2, -3.5] } },
    ],
  },
};
