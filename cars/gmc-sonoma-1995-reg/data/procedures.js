// Reusable repair procedures for the 1995 GMC Sonoma Regular Cab (4.3L VIN Z TBI, 4L60-E, 2WD).
// Facts from 1995 GMC Sonoma Owner's Manual, Haynes 24071, Chilton S-series 1994-04, and Mitchell 1995 diagrams.
import { shopProcedures } from './shop.js';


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
      { part: 'horn', do: 'Press the horn pad on the steering wheel to confirm both horns sound cleanly.', tools: [], view: { from: [10, 6.5, 0.5], at: [5.35, 5.7, 4.7] } },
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
      { part: 'fuseCover', do: 'Open the driver door. Pull the small cover off the left end of the dash. The fuses are behind it.', tools: [], motion: { kind: 'pull', out: [[0.5, 0, 0], [1.6, -0.3, -0.4]] }, removes: ['fuseCover'], view: { from: [12.2, 9.3, -9.4], at: [7.3, 8.45, -6.8] }, seeThrough: ['door', 'doorHurt', 'doorGlass', 'mirror', 'doorPanel', 'windowCrank', 'doorSpeaker'] },
      { part: 'fuseBlock', do: 'Pull Fuse 22 (AIR BAG 10 A) from the left dash fuse block and wait 10 minutes.', tools: ['flashlight'], view: { from: [12.2, 9.3, -9.4], at: [7.3, 8.45, -6.8] }, seeThrough: ['door', 'doorHurt', 'doorGlass', 'mirror', 'doorPanel', 'windowCrank', 'doorSpeaker', 'fuseCover'] },
      { part: 'kneeScrews', do: 'Under the dash, remove the small screws along the lower edge, then the three larger Torx screws: one on each side of the column and one hidden at the ashtray end.', tools: ['socket7?', 'torx30?', 'ratchet', 'flashlight'], specs: [['Sizes', '7 mm small, T30 large (1994 to 1997 bezel video)']], removes: ['kneeScrews'], view: { from: [3.1, 8.6, -14.6], at: [3.1, 7.4, -7.6] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringColumn', 'airbagCoil', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], motion: { kind: 'pull', out: [[0, -0.1, -0.4], [0, -0.4, -1.6]] } },
      { part: 'kneePanel', do: 'Lower the knee panel, unhook the parking brake release cable, unplug the power outlets, and take the panel out.', tools: ['flashlight'], removes: ['kneePanel'], view: { from: [3.1, 8.6, -14.6], at: [3.1, 7.4, -7.6] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringColumn', 'airbagCoil', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], motion: { kind: 'pull', out: [[0, -0.2, -0.6], [0, -0.8, -2.8]] } },
      { part: 'airbagCpaConnector', do: 'Find the yellow plug below the steering column, near the firewall. Pull out its small lock pin, open the latch, and pull the two halves apart.', tools: ['flashlight'], removes: ['airbagCpaConnector'], view: { from: [1.3, 6.9, -9.6], at: [3.7, 7.25, -5.9] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'fuseBlock', 'parkingBrakeRelease', 'parkingBrakePedal', 'steeringWheelNut'], motion: { kind: 'pull', out: [[0, 0.1, -0.35], [0, -0.3, -0.9]] } },
    ],
  },

  rearmAirbag: {
    name: 'Re-enable the driver airbag and verify warning lamp',
    safety: ['airbag'],
    steps: [
      { part: 'airbagCpaConnector', do: 'Plug the yellow CPA connector back together until it clicks, and snap its lock tab in.', tools: [], fits: ['airbagCpaConnector'], view: { from: [1.3, 6.9, -9.6], at: [3.7, 7.25, -5.9] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'fuseBlock', 'parkingBrakeRelease', 'parkingBrakePedal', 'steeringWheelNut'], motion: { kind: 'fit', out: [[0, 0.1, -0.35], [0, -0.3, -0.9]] } },
      { part: 'kneePanel', do: 'Plug in the power outlets, hook up the parking brake release cable, and put the knee panel back with its screws.', tools: ['socket7?', 'torx30?', 'ratchet'], specs: [['Torque', 'No value found. Snug, by hand', 'check']], fits: ['kneePanel', 'kneeScrews'], view: { from: [3.1, 8.6, -14.6], at: [3.1, 7.4, -7.6] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringColumn', 'airbagCoil', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], with: ['kneeScrews'], motion: { kind: 'fit', out: [[0, -0.2, -0.6], [0, -0.8, -2.8]] } },
      { part: 'fuseBlock', do: 'Reinstall the AIRBAG fuse in the left dash fuse block and unbuckle the seatbelt from the steering wheel.', tools: [], view: { from: [12.2, 9.3, -9.4], at: [7.3, 8.45, -6.8] }, seeThrough: ['door', 'doorHurt', 'doorGlass', 'mirror', 'doorPanel', 'windowCrank', 'doorSpeaker', 'fuseCover'] },
      { part: 'fuseCover', do: 'Press the cover back onto the end of the dash.', tools: [], motion: { kind: 'fit', out: [[0.5, 0, 0], [1.6, -0.3, -0.4]] }, fits: ['fuseCover'], view: { from: [12.2, 9.3, -9.4], at: [7.3, 8.45, -6.8] }, seeThrough: ['door', 'doorHurt', 'doorGlass', 'mirror', 'doorPanel', 'windowCrank', 'doorSpeaker'] },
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

  // ---- Queenie Job 0: Complete 4-Stage Story (Crash -> Frame Machine -> Driving Parts -> Body/Door) ----
  crashLoadPathTour: {
    name: 'Stage 1 — The crash (hard braking + swerve left into concrete median)',
    steps: [
      { part: 'bumperFrontHurt', do: '1. Median contact: under hard panic braking (nose dived), swerving left drove the left bumper end into the concrete median (~8–13 cm drop/shift) and tore the top strip off its clips. Press S or tap Replay impact anytime.', tools: [], specs: [['Impact', 'Hard braking + swerve left into concrete median/curb'], ['Interactive tip', 'Use ▶ Replay impact or Show pre-loss to compare before/after']], view: { from: [16, 6.5, 16], at: [5.5, 5.2, 6.5] } },
      { part: 'wheelFrontHurt', do: '2. Turned wheel hit: the front-left tire turned left into the barrier blew out, shoved ~3.5 cm rearward with ~6° negative camber, and hammered shock straight up the steering linkage into the steering gear box.', tools: [], specs: [['Wheel shift', '~3.5 cm rearward / ~−6° camber (front shocks leaking)']], view: { from: [17, 5.0, 6], at: [6.8, 3.5, 0] } },
      { part: 'frameRailsHurt', do: '3. Left frame rail V-buckle: force drove past the rigid coil-spring tower and folded the left boxed rail inward right behind it (z = -27.5 cm), splitting coating on both top and bottom edges right where brake lines and wiring cross.', tools: [], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'doorHurt'], specs: [['Status', 'DO NOT DRIVE — treat as kinked until cold-pulled & crack-tested']], view: { from: [14, 4.5, -2.5], at: [4.1, 3.8, -2.8] } },
      { part: 'fenderFrontHurt', do: '4. Sheet metal, mirror & door top: scrubbing the barrier crushed the left fender ~8–9 cm into the driver door lip (jamming it shut), sheared the manual mirror off, bowed the upper door window frame out, and hit the left core-support ground (dead horn).', tools: [], specs: [['Knock-on damage', 'Jammed lower door lip, snapped mirror, bowed window frame, dead horn']], view: { from: [19, 8.8, 6], at: [7.2, 7.6, -2.5] } },
    ],
  },

  frameMachineRepairStage: {
    name: 'Stage 2 — How the frame machine repairs the rail (shop work)',
    steps: [
      { part: 'fenderFrontHurt', do: '1. Your pre-tow prep: disarm the 1995 driver airbag FIRST (crash sensors sit behind the bumper & under left side), pull the bumper, grille, hood, and scrap left fender at home, and leave the suspension on so she rolls onto a flatbed (T-hooks only).', tools: ['socket10?', 'socket13?', 'ratchet'], specs: [['WA Law (RCW 46.71.025)', 'Talk IN PERSON at the counter for a written Job 1 estimate (setup + 3D measure + verdict)']], view: { from: [19, 9.0, 10], at: [6.0, 7.4, 2.0] } },
      { part: 'frameRailsHurt', do: '2. Protect lines & 3D baseline: unclip brake/fuel lines & harness 12–18 in fore/aft of the buckle, unplug the left ABS sensor, and have the shop anchor all 4 corners of the center section + clamp the right rail before taking a 3D before-pull printout.', tools: ['flashlight'], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'doorHurt'], specs: [['Home baseline', 'Plumb-bob front points (A, B, C, E) against Kinger ahead of #1 cab mount only']], view: { from: [14, 4.5, -2.5], at: [4.1, 3.8, -2.8] } },
      { part: 'frameRailsHurt', do: '3. Cold hydraulic pull (two directions at once): pulling forward (mash) and outward (sway) in small steps while tapping the crease with hammer/block under tension, then releasing chains completely to measure springback. Zero patch-plate welding.', tools: [], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'doorHurt'], specs: [['Target tolerance', 'Control arm mounts within ≤3 mm L/W/H with chains OFF'], ['Heat cap (GM mild steel)', 'Cold first; never cherry-red (max 1,200 °F / 650 °C, 2x 90 s, air-cool only)']], view: { from: [14, 4.5, -2.5], at: [4.1, 3.8, -2.8] } },
      { part: 'frameRailsHurt', do: '4. Dye-penetrant crack test (Go / No-Go gate): strip crease, LCA pivot holes, and all 3 steering-box bolt holes to bare steel and dye-test. Zero cracks + mounts ≤3 mm = prime/seal and rebuild; any red crack line = stop and price a 1995–97 2WD 108.3" WB frame swap. Weld-on rail caps sold for these trucks (Rust Buster RB7623L) are made for rust: they do not straighten a bent rail.', tools: ['flashlight'], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'doorHurt'], specs: [['Must leave shop with', 'Before/after 3D numeric printouts + crack-test photos']], view: { from: [14, 4.5, -2.5], at: [4.1, 3.8, -2.8] } },
    ],
  },

  drivingPartsRebuildStage: {
    name: 'Stage 3 — Replacing the driving parts yourself (DIY on lift)',
    steps: [
      { part: 'steeringBox', do: '1. Steering gear box & 3 rail bolts (priority #1): disarm airbag & buckle seatbelt through wheel. Inspect all 3 box ears, rail bolt holes, and sector-shaft splines for spiral twist (concrete hit while steering left) — plan on a reman box + pitman arm + flush/bleed.', tools: ['socket18?', 'pitmanPuller', 'torqueFt'], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt', 'hood'], specs: [['Box-to-frame (3 bolts)', '55 ft-lb (75 N·m)'], ['Pitman nut / Relay nut', '185 ft-lb (251 N·m) / 35 ft-lb (47 N·m) NEW nut']], view: { from: [12, 5.0, 6.5], at: [4.6, 4.1, 2.2] } },
      { part: 'lowerControlArm', do: '2. Coil spring & 2WD arms: shock out FIRST, chain through spring. Jack under INNER LCA edge if dropping by pivot bolts (rear first) or OUTER LCA for ball joints. Install 6MP/7MP spring (notch+insulator UP, tape DOWN covering 1 drain hole) and final-torque pivots at ride height.', tools: ['safetyChain', 'jack', 'socket21?', 'torqueFt'], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt', 'bumperFrontHurt'], specs: [['LCA pivots (at ride height)', 'Front 85 ft-lb (115 N·m), Rear 72 ft-lb (98 N·m)'], ['UCA frame / shaft', '65 ft-lb (88 N·m) / 85 ft-lb (115 N·m)']], view: { from: [13, 3.8, 3.5], at: [4.8, 3.4, 0] } },
      { part: 'frontSpindle', do: '3. Early 2WD spindle, brakes, shocks & ABS: stick to a 1994–95 2WD single-piston spindle (GM 18060563) with your 4.3L rotor (19202728, ≤0.003 in runout, 12 ft-lb bearing preload -> back off -> finger-tight -> new cotter pin) & ABS shield (15725355 — test 1,125–1,700 Ω warm). Fit matched pair of 2WD shocks & verify brake lines/hose dry under firm pedal.', tools: ['socket21?', 'torqueFt', 'multimeter'], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt'], specs: [['Donor traps', 'No 2.2L rotor/ABS sensor; 1995 tie rod is 5/8" (test taper on 1996+ spindles)'], ['Upper / Lower BJ', '61 ft-lb (83 N·m) / 79 ft-lb (107 N·m)'], ['Bearing preload (Mitchell)', '12 ft-lb (16 N·m) spinning forward -> back off -> finger-tight snug -> NEW cotter pin']], view: { from: [13, 4.5, 3.5], at: [5.8, 3.6, 0] } },
      { part: 'upperControlArm', do: '4. 4-wheel thrustline alignment proof: demand before/after printout showing Camber, Caster, Toe, PLUS matching left/right SAI, Included Angle (within ~0.5°), Setback near 0, Thrust Angle near 0°, and similar L/R UCA shim stacks. Re-check after 500 miles.', tools: [], seeThrough: ['fenderFrontHurt', 'wheelFrontHurt'], specs: [['1994 ref (VERIFY 1995)', 'Camber +0.8°, Caster +2.0°, Toe-in +0.15 in'], ['Read SAI + Included Angle', 'Camber off + SAI ok = bent spindle; both off = arm or frame mount']], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
    ],
  },

  bodyAndDoorFinishStage: {
    name: 'Stage 4 — Fixing or swapping the door, fender, mirror & horn yourself',
    steps: [
      { part: 'doorGlassHurt', do: '1. Cab mount, door diagonals & window frame: verify #1 front cab mount and compare L vs. R door-opening diagonals FIRST. Straighten the lower door lip, then roll glass ALL THE WAY DOWN, pad a wood block at beltline, and push the bent top frame inward in 1/4" steps — or swap a 1994–2004 manual regular-cab donor door if the beltline weld tore.', tools: ['rags', 'helper', 'glasses'], specs: [['Seal test', 'Strip of paper should drag evenly around the whole top seal'], ['Receipts (WA)', 'Keep printed original yard receipts with donor VIN for door/fender/bumper']], view: { from: [19, 13.5, -5], at: [7.2, 12.6, -10.5] } },
      { part: 'fenderFront', do: '2. Bolt on fender, inner liner, bumper & grille: hang a 1994–2004 non-ZR2 left fender + inner liner (don\'t forget the hidden 10 mm bolt inside the door jamb), match door/hood gaps to the right side, and refit 1994–97 bumper & grille (1998+ clip will not fit).', tools: ['socket10', 'socket13?', 'ratchet', 'helper'], specs: [['Donor rules', 'Fender: 1994–2004 non-ZR2; Grille/Bumper/Core support: 1994–97 ONLY']], view: { from: [19, 9.0, 7], at: [7.0, 7.5, 0.5] } },
      { part: 'mirror', do: '3. Manual mirror & crash-zone electrical: lift the door panel UP to swap the 3-nut manual mirror (GM 15150849). Wire-brush the left core-support ground (G108 / G125/G130/G180) to bare metal, test horn/lights, and confirm AIRBAG (7 flashes then off) and ABS lamps clear.', tools: ['socket10?', 'wireBrush', 'multimeter'], seeThrough: ['fenderFront', 'hood'], specs: [['Ground drop test', '< 0.1 V with headlamps on; clean if > 0.2 V']], view: { from: [16, 11.5, -2], at: [7.5, 9.5, -4.5] } },
    ],
  },

  // ---- Queenie Job 1: 2WD Front Suspension, Spindle & Coil Spring Rebuild ----
  stripFrontCorner: {
    name: 'Remove caliper, shock, sway link, tie rod, spindle, arms & coil spring',
    safety: ['coilSpring', 'steeringSafety'],
    supplies: ['Replacement 2WD 1994–2004 donor spindle/caliper/rotor, upper arm, lower arm, coil spring + insulator, shock, sway link', 'New cotter pins for ball joints and tie rod'],
    steps: [
      { part: 'frontCaliper', do: 'Unbolt the brake caliper guide pins and hang the caliper from the upper frame rail with strong wire — NEVER let it hang by the rubber brake hose. Unbolt the hose bracket and ABS wire from the upper arm.', tools: ['socket14?', 'ratchet', 'strongWire'], specs: [['Donor check', 'Count caliper pistons (1998+ donors may be dual-piston: match both sides)']], motion: { kind: 'pull', out: [[1.0, 0.8, -0.5], [1.6, 1.8, -1.0]] }, removes: ['frontCaliper', 'frontBrakePads', 'frontBrakeHose'], view: { from: [13, 4.5, -3], at: [6.0, 3.5, -1.0] } },
      { part: 'frontShock', do: 'Remove the front shock absorber FIRST (before touching the ball joints or coil spring): remove the upper stem nut, unbolt the two lower bolts under the lower control arm, and pull the shock straight down through the spring pocket.', tools: ['wrench14?', 'socket14?', 'socket12?', 'ratchet', 'extension'], specs: [['Haynes order', 'Shock MUST come out before releasing the coil spring']], motion: { kind: 'pull', out: [[0, -2.5, 0], [0, -4.0, 0]] }, removes: ['frontShock'], view: { from: [12, 3.2, 3], at: [4.85, 4.2, 0] } },
      { part: 'frontSwayLink', do: 'Remove the stabilizer bar end link nut and slide out the bolt, keeping the exact order of washers, rubber grommets, and center spacer.', tools: ['socket14?', 'wrench14?', 'ratchet'], motion: { kind: 'pull', out: [[0, -1.2, 0], [0, -2.0, 0]] }, removes: ['frontSwayLink'], view: { from: [12, 3.5, 4], at: [5.1, 3.0, 0.7] } },
      { part: 'tieRod', do: 'Pull the cotter pin, remove the outer tie-rod castle nut, and separate the tie-rod stud from the steering knuckle arm using a puller. Keep Queenie’s 1982–95 tie rod and test-fit its taper in any 1996+ donor spindle.', tools: ['needlePliers', 'socket18?', 'ratchet', 'ballJointTool'], specs: [['Fitment rule', 'Tie rods differ 1982–95 vs 1996–05']], motion: { kind: 'pull', out: [[0, -1.0, 0], [0, -1.8, 0]] }, removes: ['tieRod'], view: { from: [12, 3.5, 4], at: [5.2, 3.1, 1.0] } },
      { part: 'coilSpring', do: 'Loop a heavy safety chain through the lower control arm and coil spring coils (with slack to drop), then position a floor jack snugly under the OUTER end of the lower control arm (near the lower ball joint) to hold spring tension safely.', tools: ['safetyChain', 'jack'], specs: [['Critical safety', 'Jack belongs under the OUTER end of the lower arm and safety chain MUST capture the spring before separating either ball joint']], view: { from: [12, 4.2, 4], at: [4.85, 4.0, 0] } },
      { part: 'frontSpindle', do: 'With the floor jack firmly supporting the outer end of the lower control arm, remove the cotter pins, loosen the upper and lower ball joint castle nuts (leave each nut on 2 threads to catch the pop), break both tapers with a separator, then remove the nuts and pull the spindle/rotor assembly.', tools: ['needlePliers', 'socket21?', 'breakerBar', 'ballJointTool', 'jack'], motion: { kind: 'pull', out: [[2.0, 0, 0], [3.5, 0, 0]] }, removes: ['frontSpindle', 'frontRotor', 'frontWheelBearing'], view: { from: [13, 4.2, 3], at: [5.8, 3.6, 0] } },
      { part: 'upperControlArm', do: 'Mark, count, and bag the front vs rear alignment shims behind the upper control arm shaft BEFORE taking off the two 18 mm nuts on the ENGINE side (equal shims = camber, unequal = caster). With the 4.3L there is no room to slide the arm off the bolts, so pry the lock clips off the bolt heads on the WHEEL side and take the bolts out too. Then lift the arm out.', tools: ['paintMarker', 'socket18', 'wrench18?', 'socket24?', 'breakerBar', 'trimTool', 'extension'], specs: [['Frame nuts', '18 mm, engine side'], ['Bolt heads', '15/16 in (24 mm), wheel side, under a lock clip'], ['ABS plug', 'Behind the upper arm: unplug it and free the wire first'], ['Donor rule', '2WD 1994–2004 S10/Sonoma only (no 4WD/ZR2)']], stuck: ['Factory upper ball joints are riveted; aftermarket replacements bolt on (11–13 mm). Spray frame-pocket nuts with penetrating oil first.', 'The bolts have splines and are pressed into the bracket. If one will not come out, pull it outward with a C-clamp and slide hammer. Turning it strips the splines: then fit a new bolt and clip.', 'The steering shaft can stay in when the bolts come out.'], motion: { kind: 'pull', out: [[1.8, 0.5, 0], [3.2, 0.8, 0]] }, removes: ['alignmentShims', 'upperControlArm', 'upperBallJoint'], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
      { part: 'lowerControlArm', do: 'Slowly lower the floor jack under the outer end of the lower control arm until the coil spring relaxes completely and lifts free (with safety chain attached). Then remove the REAR lower pivot bolt first, followed by the front pivot bolt, and pull the lower control arm. Pry its front end out of the crossmember if it sticks.', tools: ['socket18?', 'socket21?', 'breakerBar', 'jack', 'safetyChain'], motion: { kind: 'pull', out: [[0, -1.6, 0], [0, -3.0, 0]] }, removes: ['lowerControlArm', 'lowerBallJoint', 'coilSpring'], view: { from: [12, 3.2, 3], at: [4.8, 2.8, 0] } },
      { part: 'frameRails', do: 'Before any frame pull, unclip the brake lines and wiring harness clipped across the left rail buckle. Inspect for flattened or kinked brake lines, fluid seeps, and pinched wire insulation.', tools: ['flashlight'], specs: [['Stop if', 'Any brake-line kink, flat spot, or fluid seep']], view: { from: [14, 4.2, -3], at: [4.2, 3.8, -2.7] } },
      { part: 'frameRails', do: 'At the frame shop, demand before-and-after 3D numeric printouts (left rail, right rail, center section), a measured cold hydraulic pull (4-point center anchor, control arm mounts held within 3 mm), and a dye-penetrant crack test at the crease, lower arm pivot holes, and steering-box bolt holes.', tools: ['flashlight'], specs: [['Heat limit (GM mild steel)', 'Never cherry-red; max 1,200 °F / 650 °C, 2x 90 s, air-cool only (VERIFY 1995)'], ['Sectioning', 'No GM front-rail sectioning rule found — price a 1994–97 2WD 108.3" reg-cab frame swap if cracked']], view: { from: [14, 4.2, -3], at: [4.2, 3.8, -2.7] } },
    ],
  },

  installFrontCorner: {
    name: 'Install arms, coil spring, spindle, tie rod, shock & torque at ride height',
    safety: ['coilSpring', 'rideHeightTorque', 'steeringSafety'],
    steps: [
      { part: 'coilSpring', do: 'Seat the coil spring with the flat end (gripper notch) and rubber insulator UP in the frame pocket, and the taped end DOWN in the lower arm covering one drain hole while leaving the other drain hole open. Before that, check that the used lower arm has its rubber bump stop and the two clip nuts for the shock bolts; if not, move them over from the old arm.', tools: ['safetyChain', 'jack'], motion: { kind: 'fit', out: [[0, -1.6, 0], [0, -3.0, 0]] }, fits: ['coilSpring', 'lowerControlArm', 'lowerBallJoint'], view: { from: [12, 3.8, 3], at: [4.85, 3.8, 0] } },
      { part: 'lowerControlArm', do: 'Jack the lower control arm smoothly into the frame brackets with safety chain attached, insert both pivot bolts FROM THE FRONT, and snug the nuts loosely (DO NOT final-torque until ride height!).', tools: ['socket21?', 'ratchet', 'jack'], specs: [['Final torque at ride height', 'Front 85 ft-lb (115 N·m), Rear 72 ft-lb (98 N·m)']], view: { from: [12, 3.2, 3], at: [4.8, 2.8, 0] } },
      { part: 'upperControlArm', do: 'Set the upper arm shaft on the ENGINE side of the frame bracket and push the bolts in from the WHEEL side. Slide each shim pack between bracket and shaft, reinstall the exact recorded alignment shim packs, and torque the frame nuts and shaft nuts.', tools: ['socket18?', 'torqueFt'], specs: [['Frame nuts Torque', '65 ft-lb (88 N·m)'], ['Shaft nuts Torque', '85 ft-lb (115 N·m)']], motion: { kind: 'fit', out: [[1.8, 0.5, 0], [3.2, 0.8, 0]] }, fits: ['alignmentShims', 'upperControlArm', 'upperBallJoint'], view: { from: [12, 6.0, 3], at: [4.8, 5.2, 0] } },
      { part: 'frontSpindle', do: 'Mount the spindle onto both ball joints, torque the lower and upper castle nuts, advance ONLY tighter to line up the cotter pin holes, and install NEW cotter pins. Remove the safety chain once seated.', tools: ['socket21?', 'torqueFt', 'pliers', 'needlePliers'], specs: [['Upper ball joint Torque', '61 ft-lb (83 N·m)'], ['Lower ball joint Torque', '79 ft-lb (107 N·m)']], stuck: ['If a ball joint stud spins while tightening, press it firmly into the taper with big pliers or light jack pressure under the lower arm.'], motion: { kind: 'fit', out: [[2.0, 0, 0], [3.5, 0, 0]] }, fits: ['frontSpindle', 'frontRotor', 'frontWheelBearing'], view: { from: [13, 4.2, 3], at: [5.8, 3.6, 0] } },
      { part: 'tieRod', do: 'Seat the outer tie-rod stud into the spindle, torque the castle nut, fit a new cotter pin, and verify adjuster sleeve threads are equal within 3 turns with the sleeve slot NOT in the clamp gap. Also inspect the passenger-side idler arm for crash play (60 ft-lb frame / 35 ft-lb relay rod).', tools: ['socket18?', 'torqueFt', 'needlePliers'], specs: [['Tie-rod-to-knuckle Torque', '39 ft-lb (53 N·m)'], ['Relay rod Torque', '35 ft-lb (47 N·m)'], ['Adjuster sleeve clamps', '168 in-lb (19 N·m)']], motion: { kind: 'fit', out: [[0, -1.0, 0], [0, -1.8, 0]] }, fits: ['tieRod'], view: { from: [12, 3.5, 4], at: [5.2, 3.1, 1.0] } },
      { part: 'frontSwayLink', do: 'Reinstall the stabilizer end link with washers, grommets, and spacer in order (bushing slits on the frame bar face forward) and torque the link nut.', tools: ['socket14?', 'wrench14?', 'torqueIn'], specs: [['Link nut Torque', '150 in-lb (17.0 N·m)'], ['Frame clamp bolts', '26 ft-lb (35 N·m)']], motion: { kind: 'fit', out: [[0, -1.2, 0], [0, -2.0, 0]] }, fits: ['frontSwayLink'], view: { from: [12, 3.5, 4], at: [5.1, 3.0, 0.7] } },
      { part: 'frontCaliper', do: 'Slide the caliper over the rotor, torque the guide pins (37 ft-lb single-piston / 85 ft-lb dual-piston), and bolt the brake hose bracket and ABS wire back to the upper arm. Pump the brake pedal firm before moving the truck.', tools: ['socket14?', 'torqueFt'], specs: [['Single-piston Torque', '37 ft-lb (50 N·m)'], ['Dual-piston donor', '85 ft-lb (115 N·m)'], ['Banjo bolt', '32 ft-lb (43 N·m)']], motion: { kind: 'fit', out: [[1.0, 0.8, -0.5], [1.6, 1.8, -1.0]] }, fits: ['frontCaliper', 'frontBrakePads', 'frontBrakeHose'], view: { from: [13, 4.5, -3], at: [6.0, 3.5, -1.0] } },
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
      { part: 'columnShaftJoint', do: 'Pop the two halves of the plastic shield off the lower joint. Paint-mark the clamp to the steering box input shaft, take the pinch bolt all the way out, and slide the shaft up off the splines; it telescopes into itself.', tools: ['paintMarker', 'socket12?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0.13, 0.38, -1.0], [0.5, 4.0, -1.0]] }, removes: ['columnShaftJoint'], view: { from: [10, 7.6, 4.2], at: [3.1, 5.5, 1.5] }, seeThrough: ['fenderFront', 'wheelFront', 'fenderFrontHurt', 'wheelFrontHurt'] },
      { part: 'steeringBox', do: 'Place a drain pan underneath. Use a flare-nut wrench on the high-pressure power steering line and hose clamp pliers on the return line, then cap the ports.', tools: ['flareWrench', 'clampPliers', 'drainPan', 'rags'], view: { from: [0, -2.5, 8.5], at: [2.8, 4.5, 2.8] } },
      { part: 'pitmanArm', do: 'Paint-mark the pitman arm to the steering box shaft, remove the pitman-to-relay-rod nut, and separate the pitman arm from the relay rod with a puller.', tools: ['paintMarker', 'socket18?', 'ratchet', 'ballJointTool'], view: { from: [0.5, -3, 9], at: [2.5, 3.3, 2.6] } },
      { part: 'steeringBox', do: 'Remove the three steering gear-to-frame bolts from outside the left frame rail and lower the steering box out. Take off the plastic splash cover below first (six bolts). Inspect all three box mounting ears, the rail around the three bolt holes for cracks or oval holes, and the sector shaft splines for any spiral twist.', tools: ['socket18?', 'breakerBar', 'ratchet', 'flashlight'], specs: [['Replace box if', 'Any cracked ear, twisted sector splines, or uneven lock-to-lock turns']], motion: { kind: 'pull', out: [[0, -1.8, 0], [0, -3.5, 0]] }, removes: ['steeringBox', 'pitmanArm'], view: { from: [10.5, 2.2, 7], at: [3.9, 4.1, 3.0] }, seeThrough: ['fenderFront', 'fenderFrontHurt', 'bumperFront', 'bumperFrontHurt', 'wheelFront', 'wheelFrontHurt'] },
      { part: 'pitmanArm', do: 'Clamp the steering box securely in a heavy vise to remove the pitman nut and pull the pitman arm with a pitman puller. Before fitting the arm, center the new box: turn its input shaft gently from stop to stop, count the turns, and go back half of them. Fit the replacement pitman arm aligned to the splines (NEVER hammer it on) and torque the gear-shaft nut.', tools: ['pitmanPuller', 'torqueFt'], specs: [['Pitman-to-gear Torque', '185 ft-lb (251 N·m)']], view: { from: [0.5, -3, 9], at: [2.5, 3.4, 2.8] } },
      { part: 'steeringBox', do: 'Lift the steering box into place, torque the three frame bolts, connect the relay rod with a NEW nut, torque the power steering line fittings, and align/torque the intermediate shaft pinch bolt.', tools: ['socket18?', 'socket12?', 'flareWrench', 'torqueFt'], specs: [['Frame bolts Torque', '55 ft-lb (75 N·m)'], ['Pitman-to-relay NEW nut', '35 ft-lb (47 N·m)'], ['Pressure line', '21 ft-lb (28 N·m)'], ['Pinch bolt', '26 ft-lb (35 N·m)']], motion: { kind: 'fit', out: [[0, -1.8, 0], [0, -3.5, 0]] }, fits: ['steeringBox', 'pitmanArm', 'columnShaftJoint'], view: { from: [0, -2.5, 8.5], at: [2.8, 4.0, 2.8] } },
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
      { part: 'fenderFront', do: 'Loosen the ABS hydraulic unit from the fender and wheelhouse and hang it up with wire, so that no weight is on the brake lines. Move the washer bottle, the horn and the junction box out of the way too. Remove the bolts of the wheelhouse cover and take the cover out. Then remove the end piece of the cowl vent grille on this side.', tools: ['socket10?', 'ratchet', 'extension'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Open the door. Remove the bolts at the rear edge of the fender: one low at the rocker, those hidden in the door opening near the hinge pillar, and two at the top under the cowl end piece. Open the door only part way, so that it does not cover the hidden ones.', tools: ['socket10', 'wrench10?', 'socket13?', 'ratchet', 'extension'], specs: [['Bolts in the door opening', 'Our notes say 1, two videos of 1994–2004 trucks show 2 (high and low). Feel for both', 'check'], ['Size', '10 mm in our notes, 13 mm in the video. Try both', 'check'], ['Do not drop them', 'A bolt that falls behind the fender is hard to get back']], stuck: ['The hidden door-jamb bolt is often buried in dirt or undercoating; spray with penetrating oil and use a short 10 mm socket or open-end wrench through the open door gap.'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Remove the hood hinge bolt that goes into the fender, the bolts along the top edge, and those at the radiator support. Two at the front bottom hide behind the bumper end. Lift the fender off with a helper.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension', 'helper'], specs: [['Donor rule', 'Any 1994–2004 non-ZR2 S10/Sonoma/Blazer/Jimmy fender fits after frame straightening']], motion: { kind: 'pull', out: [[2.5, 0, 0], [4.5, 0, 0]] }, removes: ['fenderFront'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'fenderFront', do: 'Hold the new fender in place and start all its bolts by hand. Even out the gap to the door, then snug the bolts and refit the wheelhouse cover and the cowl end piece.', tools: ['socket10?', 'socket13?', 'ratchet', 'extension', 'helper'], specs: [['Torque', 'No value given. Snug, by hand'], ['Gap to the door', 'No value given. Match the right side']], motion: { kind: 'fit', out: [[2.5, 0, 0], [4.5, 0, 0]] }, fits: ['fenderFront'], view: { from: [18, 9.0, 5], at: [7.6, 7.5, 0] } },
      { part: 'hood', do: 'Refit the hood on its hinge marks with a helper, and snug the hinge bolts.', tools: ['socket13?', 'ratchet', 'helper'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 2, 0], [0, 5, 0]] }, fits: ['hood'], view: { from: [18, 17, 16], at: [0, 9.5, 0] } },
      { part: 'bumperFront', do: 'Refit the bumper with a helper, snug its bolts and braces, and plug the lamps back in.', tools: ['socket13?', 'ratchet', 'extension', 'helper'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 0, 2], [0, 0, 4]] }, fits: ['bumperFront'], view: { from: [14, 7, 17], at: [0, 5, 7] } },
      { part: 'grille', do: 'Reinstall the grille, align the lower clips, and tighten the grille bolts.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'fit', out: [[0, 0, 1.5], [0, 0, 3.0]] }, fits: ['grille'], view: { from: [10, 9.5, 16], at: [0, 7.4, 7.3] } },
      { part: 'door', do: 'To replace the manual mirror: press in the door panel behind the manual window crank, pull the spring clip with hooked wire, remove door pull screws, and lift the door panel UP to unhook it (never pull straight out).', tools: ['trimTool', 'socket7?', 'ratchet'], view: { from: [17, 9.0, -11], at: [8.2, 7.6, -11.5] } },
      { part: 'mirror', do: 'Remove the three mirror mounting nuts inside the upper front door corner, swap the manual mirror, tighten the nuts, and hook the door panel back down into place.', tools: ['socket10?', 'ratchet'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'pull', out: [[1.5, 0, 0], [2.5, 0, 0]] }, view: { from: [15, 12.0, -8.5], at: [9.3, 11.0, -8.6] } },
    ],
  },

  // ---- Queenie Job 4: Steering Column / Multifunction Switch ----
  // ---- Dash bezel, heater control and radio out and in ----
  dashBezelOut: {
    name: 'Take the dash bezel and radio out, then refit them',
    safety: ['airbag'],
    steps: [
      { part: 'bezelScrews', do: 'Pull the ashtray out. Remove the screw above it and the one under the lamp switch side, then the two screws above the gauges.', tools: ['socket7?', 'phillips', 'ratchet', 'flashlight'], specs: [['How many', '4: two below, two above the gauges'], ['If it does not move', 'Look for a missed screw. Do not pry']], removes: ['bezelScrews'], view: { from: [2.3, 10.7, -15.2], at: [2.6, 8.9, -8] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringWheelNut'], motion: { kind: 'pull', out: [[0, 0, -0.4], [0, -0.2, -1.4]] } },
      { part: 'columnNuts', do: 'Hold the column, remove the two nuts under it, and let it down gently. Leave the firewall bolts alone. Now the bezel clears the column.', tools: ['socket15?', 'ratchet', 'extension'], stuck: ['If the shift cable blocks the right nut, unhook the cable.'], removes: ['columnNuts'], view: { from: [2.2, 5.3, -10.6], at: [3.7, 8.2, -6.3] }, seeThrough: ['dashBezel'], motion: { kind: 'pull', out: [[0, -0.5, -0.1], [0, -1.3, -0.4]] } },
      { part: 'dashBezel', do: 'Pull the bezel straight back at each spring clip, a little at a time. Unplug the lamp switch and take the bezel out over the column.', tools: ['trimTool'], stuck: ['Old plastic cracks. Work on a warm day and pull beside the clips.'], motion: { kind: 'pull', out: [[0, 0.1, -1.2], [0, 1.2, -3.2]] }, removes: ['dashBezel'], view: { from: [2.3, 10.7, -15.2], at: [2.6, 8.9, -8] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringColumn', 'airbagCoil', 'multifunctionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'] },
      { part: 'heaterControl', do: 'Remove the four screws of the heater control and pull it back enough to reach its plugs.', tools: ['socket7?', 'ratchet'], motion: { kind: 'pull', out: [[0, 0, -0.4], [0, 0, -0.9]] }, view: { from: [-0.6, 9.9, -13.2], at: [-0.2, 8.8, -8] } },
      { part: 'radioUnit', do: 'Remove the four screws of the radio, pull it out, and unplug the harness and the antenna.', tools: ['socket7?', 'ratchet'], motion: { kind: 'pull', out: [[0, 0, -1.5], [0, 0.6, -3.0]] }, removes: ['radioUnit'], view: { from: [0.6, 9.8, -14.5], at: [0.6, 8.8, -8] } },
      { part: 'radioUnit', do: 'Plug in the harness and antenna, slide the radio back, and put its four screws in. Test it before you close the dash.', tools: ['socket7?', 'ratchet'], motion: { kind: 'fit', out: [[0, 0, -1.5], [0, 0.6, -3.0]] }, fits: ['radioUnit'], view: { from: [0.6, 9.8, -14.5], at: [0.6, 8.8, -8] } },
      { part: 'dashBezel', do: 'Plug in the lamp switch. Line up the pins and press the bezel on at each clip.', tools: [], motion: { kind: 'fit', out: [[0, 0.1, -1.2], [0, 1.2, -3.2]] }, fits: ['dashBezel'], view: { from: [2.3, 10.7, -15.2], at: [2.6, 8.9, -8] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringColumn', 'airbagCoil', 'multifunctionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'] },
      { part: 'columnNuts', do: 'Lift the column onto its two studs, start both nuts by hand, then tighten.', tools: ['socket15?', 'extension', 'torqueFt'], specs: [['Torque', '22 ft-lb (30 N·m)']], fits: ['columnNuts'], view: { from: [2.2, 5.3, -10.6], at: [3.7, 8.2, -6.3] }, seeThrough: ['dashBezel'], motion: { kind: 'fit', out: [[0, -0.5, -0.1], [0, -1.3, -0.4]] } },
      { part: 'bezelScrews', do: 'Put the four bezel screws and the ashtray back.', tools: ['socket7?', 'phillips', 'ratchet'], fits: ['bezelScrews'], view: { from: [2.3, 10.7, -15.2], at: [2.6, 8.9, -8] }, seeThrough: ['seatFront', 'steeringWheel', 'airbagModule', 'steeringWheelNut'], motion: { kind: 'fit', out: [[0, 0, -0.4], [0, -0.2, -1.4]] } },
    ],
  },

  // ---- Dash speaker covers (1994 to 1997 shape) ----
  dashSpeakerCoverOut: {
    name: 'Take the speaker cover off and refit it',
    steps: [
      { part: 'speakerCoverScrews', do: 'Remove the two screws at the edge of the cover toward the seat.', tools: ['phillips?'], specs: [['How many', '2 in each cover']], motion: { kind: 'pull', out: [[0, 0.4, 0], [0, 1.2, -0.5]] }, removes: ['speakerCoverScrews'], view: { from: [3.9, 13.3, -11.6], at: [5.7, 10.5, -6.3] }, seeThrough: ['windshield', 'cabShell', 'steeringWheel', 'airbagModule', 'door', 'doorGlass', 'steeringWheelNut'] },
      { part: 'dashSpeakerCover', do: 'Lift the edge where the screws were, then slide the cover toward the seat and out from under the windshield.', tools: ['trimTool'], stuck: ['Old plastic cracks. Pry beside a clip, a little at a time.'], motion: { kind: 'pull', out: [[0, 0.3, -0.3], [-0.3, 1.0, -1.6]] }, removes: ['dashSpeakerCover'], view: { from: [3.9, 13.3, -11.6], at: [5.7, 10.5, -6.3] }, seeThrough: ['windshield', 'cabShell', 'steeringWheel', 'airbagModule', 'door', 'doorGlass', 'steeringWheelNut'] },
      { part: 'dashSpeakerCover', do: 'Push the front edge in under the windshield and press the cover down until its clips hold.', tools: [], motion: { kind: 'fit', out: [[0, 0.3, -0.3], [-0.3, 1.0, -1.6]] }, fits: ['dashSpeakerCover'], view: { from: [3.9, 13.3, -11.6], at: [5.7, 10.5, -6.3] }, seeThrough: ['windshield', 'cabShell', 'steeringWheel', 'airbagModule', 'door', 'doorGlass', 'steeringWheelNut'] },
      { part: 'speakerCoverScrews', do: 'Put the two screws back.', tools: ['phillips?'], specs: [['Torque', 'No value found. Snug, by hand', 'check']], motion: { kind: 'fit', out: [[0, 0.4, 0], [0, 1.2, -0.5]] }, fits: ['speakerCoverScrews'], view: { from: [3.9, 13.3, -11.6], at: [5.7, 10.5, -6.3] }, seeThrough: ['windshield', 'cabShell', 'steeringWheel', 'airbagModule', 'door', 'doorGlass', 'steeringWheelNut'] },
    ],
  },

  // ---- Steering wheel, column covers, multifunction switch and airbag coil ----
  steeringWheelOff: {
    name: 'Take the airbag and the steering wheel off',
    safety: ['airbag'],
    steps: [
      { part: 'airbagModule', do: 'Take the seat belt off the wheel. Unlock the key and turn the wheel a quarter turn. Push a screwdriver into the holes at the back of the wheel to free the four airbag pins, two on each side. Lift the airbag, unplug its yellow connector, and lay it down with the pad facing up.', tools: ['flat'], stuck: ['This is the 1995 way. A wheel from 1996 or later has a spring clip instead.'], motion: { kind: 'pull', out: [[0, 0.16, -0.6], [0, 1.0, -2.2]] }, removes: ['airbagModule'], view: { from: [1.6, 11.6, -14.6], at: [3.7, 9.4, -10.2] }, seeThrough: ['seatFront'] },
      { part: 'steeringWheelNut', do: 'Point the wheel straight ahead. Paint a mark across the shaft and the wheel, then remove the big nut in the middle.', tools: ['paintMarker', 'socket21?', 'breakerBar'], motion: { kind: 'pull', out: [[0, 0.16, -0.6], [0, 0.8, -2.0]] }, removes: ['steeringWheelNut'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'steeringWheel', do: 'Screw the two puller bolts into the threaded holes beside the shaft and turn the middle bolt until the wheel lets go. Feed the yellow plug and the horn wire through the wheel as you lift it off.', tools: ['wheelPuller', 'ratchet'], stuck: ['Do not hammer on the shaft. It is made to collapse.'], motion: { kind: 'pull', out: [[0, 0.27, -1.0], [0, 1.0, -3.2]] }, removes: ['steeringWheel'], view: { from: [1.0, 11.8, -14.8], at: [3.7, 9.1, -9.9] }, seeThrough: ['seatFront'] },
    ],
  },

  columnCoversOff: {
    name: 'Take the plastic column covers off',
    safety: ['airbag'],
    steps: [
      { part: 'columnNuts', do: 'Loosen the two nuts that hold the column to the dash a few turns, so the column drops a little. Leave them on.', tools: ['socket15?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0, -0.05, -0.01], [0, -0.16, -0.04]] }, view: { from: [2.2, 5.3, -10.6], at: [3.7, 8.2, -6.3] }, seeThrough: ['dashBezel'] },
      { part: 'columnCoverScrews', do: 'Remove the two screws under the lower cover.', tools: ['torx25?', 'ratchet'], specs: [['How many', '2, from below']], motion: { kind: 'pull', out: [[0, -0.4, -0.1], [0, -1.4, -0.4]] }, removes: ['columnCoverScrews'], view: { from: [5.0, 7.0, -13.2], at: [3.7, 8.7, -9.0] }, seeThrough: ['seatFront', 'door', 'doorHurt', 'doorSpeaker', 'windowCrank', 'doorPanel'] },
      { part: 'columnCoverLower', do: 'Tip the lower cover down and slide it back toward the seat.', tools: [], motion: { kind: 'pull', out: [[0, -0.5, -0.2], [0, -1.4, -1.8]] }, removes: ['columnCoverLower'], view: { from: [5.0, 7.0, -13.2], at: [3.7, 8.7, -9.0] }, seeThrough: ['seatFront', 'door', 'doorHurt', 'doorSpeaker', 'windowCrank', 'doorPanel'] },
      { part: 'lockCylinder', do: 'Turn the key to START and hold it there. Push a 1/16 inch Allen wrench into the small hole on top of the lock housing, press the pin, turn the key to RUN, and pull the lock out.', tools: ['key', 'allenSmall'], motion: { kind: 'pull', out: [[-0.5, 0, 0], [-1.6, 0, -0.5]] }, removes: ['lockCylinder'], view: { from: [0.6, 10.9, -13.8], at: [3.4, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'columnCoverUpper', do: 'Remove the two screws that hold the upper cover and lift it off over the shift lever.', tools: ['torx25?', 'ratchet'], motion: { kind: 'pull', out: [[0, 0.6, 0], [0, 1.6, -1.2]] }, removes: ['columnCoverUpper'], view: { from: [4.9, 12.2, -13.0], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
    ],
  },

  multifunctionSwitchSwap: {
    name: 'Swap the turn signal and wiper switch',
    steps: [
      { part: 'multifunctionSwitch', do: 'Set the lever in the middle, turn signals off. Cut the two straps around its harness, then unplug its gray plug and its black plug. Keep the shift lock plug separate.', tools: ['pliers', 'flashlight'], view: { from: [6.6, 7.6, -12.6], at: [3.8, 8.5, -8.2] }, seeThrough: ['seatFront', 'door', 'doorHurt', 'doorSpeaker', 'windowCrank', 'doorPanel', 'dashBezel', 'dashboard', 'instrumentCluster'] },
      { part: 'switchScrews', do: 'Remove the two screws that hold the switch: one at the front, one on top.', tools: ['socket7?', 'ratchet'], specs: [['How many', '2'], ['Size', '7 mm heads in one video; some columns use T25 Torx', 'check']], motion: { kind: 'pull', out: [[0.1, 0.3, -0.4], [0.3, 1.0, -1.4]] }, removes: ['switchScrews'], view: { from: [4.9, 12.2, -13.0], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'multifunctionSwitch', do: 'Lift the switch off to the left and pull its harness up out of the column.', tools: [], motion: { kind: 'pull', out: [[0.5, 0.2, -0.2], [2.0, 0.6, -1.6]] }, removes: ['multifunctionSwitch'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'multifunctionSwitch', do: 'Feed the new harness down the column. Set the switch on its two pins, with its small arm resting on the white cancel cam, and push both plugs in until they click.', tools: [], specs: [['If the arm misses the cam', 'The turn signal will not switch itself off']], motion: { kind: 'fit', out: [[0.5, 0.2, -0.2], [2.0, 0.6, -1.6]] }, fits: ['multifunctionSwitch'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'switchScrews', do: 'Start both screws by hand, then tighten. Strap the harness back to the column.', tools: ['socket7?', 'torqueIn'], specs: [['Torque', '53 in-lb (6 N·m)'], ['Soft metal', 'The housing strips easily. Stop when the screw is snug']], motion: { kind: 'fit', out: [[0.1, 0.3, -0.4], [0.3, 1.0, -1.4]] }, fits: ['switchScrews'], view: { from: [4.9, 12.2, -13.0], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'shaftLockPlate', do: 'Look at the parts under the airbag coil before you close up: horn pin in its hole and springy, white cancel cam whole, snap ring seated.', tools: ['flashlight'], specs: [['Horn dead', 'A missing horn pin is enough to stop the horn']], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront', 'airbagCoil'] },
    ],
  },

  airbagCoilSwap: {
    name: 'Swap the airbag coil (clockspring)',
    safety: ['airbag'],
    steps: [
      { part: 'airbagCoil', do: 'Remove the snap ring in front of the coil. Lift the coil off the shaft and pull its long yellow lead up out of the column. Tie a string to the plug first, so you can pull the new lead down the same way.', tools: ['snapRingPliers', 'pliers'], motion: { kind: 'pull', out: [[0, 0.2, -0.7], [0, 0.9, -2.4]] }, removes: ['airbagCoil'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'shaftLockPlate', do: 'Check the parts under the coil: wave washer, snap ring, lock plate, white cancel cam, and the horn pin. Leave the lock plate on.', tools: ['flashlight'], stuck: ['The lock plate sits on a strong spring. It needs its own press tool to come off.'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'airbagCoil', do: 'Set the new coil on with the front wheels straight ahead. Its tab goes between the two ribs at the top of the column and its marks line up. Pull the long lead down, take up the slack, and put the snap ring on. Take the shipping lock out last.', tools: ['snapRingPliers'], specs: [['If it was turned by hand', 'Press its spring lock, turn the hub clockwise to the stop, then back 2 1/2 turns'], ['Never', 'Turn the steering shaft while the coil is off center']], motion: { kind: 'fit', out: [[0, 0.2, -0.7], [0, 0.9, -2.4]] }, fits: ['airbagCoil'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
    ],
  },

  columnCoversOn: {
    name: 'Put the column covers back',
    steps: [
      { part: 'columnCoverUpper', do: 'Set the upper cover on and start its two screws by hand.', tools: ['torx25?', 'torqueIn'], specs: [['Torque', '12 in-lb (1.4 N·m)']], motion: { kind: 'fit', out: [[0, 0.6, 0], [0, 1.6, -1.2]] }, fits: ['columnCoverUpper'], view: { from: [4.9, 12.2, -13.0], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'lockCylinder', do: 'With the key at RUN, push the lock in until it clicks. Try every key position.', tools: ['key'], motion: { kind: 'fit', out: [[-0.5, 0, 0], [-1.6, 0, -0.5]] }, fits: ['lockCylinder'], view: { from: [0.6, 10.9, -13.8], at: [3.4, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'columnCoverLower', do: 'Hook the lower cover in at the front and swing it up. No wire may be pinched.', tools: [], motion: { kind: 'fit', out: [[0, -0.5, -0.2], [0, -1.4, -1.8]] }, fits: ['columnCoverLower'], view: { from: [5.0, 7.0, -13.2], at: [3.7, 8.7, -9.0] }, seeThrough: ['seatFront', 'door', 'doorHurt', 'doorSpeaker', 'windowCrank', 'doorPanel'] },
      { part: 'columnCoverScrews', do: 'Put the two screws back from below.', tools: ['torx25?', 'torqueIn'], specs: [['Torque', '53 in-lb (6 N·m)']], motion: { kind: 'fit', out: [[0, -0.4, -0.1], [0, -1.4, -0.4]] }, fits: ['columnCoverScrews'], view: { from: [5.0, 7.0, -13.2], at: [3.7, 8.7, -9.0] }, seeThrough: ['seatFront', 'door', 'doorHurt', 'doorSpeaker', 'windowCrank', 'doorPanel'] },
      { part: 'columnNuts', do: 'Tighten the two column nuts again.', tools: ['socket15?', 'extension', 'torqueFt'], specs: [['Torque', '22 ft-lb (30 N·m)']], motion: { kind: 'fit', out: [[0, -0.05, -0.01], [0, -0.16, -0.04]] }, view: { from: [2.2, 5.3, -10.6], at: [3.7, 8.2, -6.3] }, seeThrough: ['dashBezel'] },
    ],
  },

  steeringWheelOn: {
    name: 'Put the steering wheel and the airbag back',
    safety: ['airbag'],
    steps: [
      { part: 'steeringWheel', do: 'Feed the yellow plug and the horn wire through the wheel. Line up the paint marks and slide the wheel on.', tools: [], motion: { kind: 'fit', out: [[0, 0.27, -1.0], [0, 1.0, -3.2]] }, fits: ['steeringWheel'], view: { from: [1.0, 11.8, -14.8], at: [3.7, 9.1, -9.9] }, seeThrough: ['seatFront'] },
      { part: 'steeringWheelNut', do: 'Put the big nut on and tighten it.', tools: ['socket21?', 'torqueFt'], specs: [['Torque', '30 ft-lb (41 N·m)']], motion: { kind: 'fit', out: [[0, 0.16, -0.6], [0, 0.8, -2.0]] }, fits: ['steeringWheelNut'], view: { from: [5.6, 11.2, -14.2], at: [3.7, 9.0, -9.0] }, seeThrough: ['seatFront'] },
      { part: 'airbagModule', do: 'Plug the yellow connector into your own good airbag, tuck the wire in, and press the pad on until all four pins click. Pull on it to check.', tools: [], motion: { kind: 'fit', out: [[0, 0.16, -0.6], [0, 1.0, -2.2]] }, fits: ['airbagModule'], view: { from: [1.6, 11.6, -14.6], at: [3.7, 9.4, -10.2] }, seeThrough: ['seatFront'] },
    ],
  },

  swapSteeringColumn: {
    name: 'Inspect multifunction switch and swap the 1995–97 column',
    safety: ['airbag'],
    steps: [
      { part: 'multifunctionSwitch', do: 'If only the switch on the column is bad and its two screw holes still hold, stop here and use the Turn signal and wiper switch job. Swap the whole column when the holes, the lock, or the shaft are bad.', tools: ['flashlight'], specs: [['Donor column', '1995 to 1997 automatic with column shift. This truck has no tilt and no cruise, so compare every plug before you buy a tilt column'], ['Skip a donor if', 'Its airbag fired, the front was hit, or the shaft is loose or bent']], view: { from: [6, 11.5, -14.5], at: [4.2, 9.5, -11.1] } },
      { part: 'airbagModule', do: 'Take the seat belt off the wheel. Unlock the key and turn the wheel a quarter turn. Push a screwdriver into the holes at the back of the wheel to free the four airbag pins, two on each side. Lift the airbag, unplug its yellow connector, and lay it down with the pad facing up.', tools: ['flat'], stuck: ['This is the 1995 way. A wheel from 1996 or later has a spring clip instead.'], motion: { kind: 'pull', out: [[0, 0.16, -0.6], [0, 1.0, -2.2]] }, removes: ['airbagModule'], view: { from: [1.6, 11.6, -14.6], at: [3.7, 9.4, -10.2] }, seeThrough: ['seatFront'] },
      { part: 'steeringWheel', do: 'Turn the wheel back to straight and lock the key. Run the driver seat belt through the steering wheel rim and buckle it. The shaft must not turn while it is apart, or the airbag coil can break.', tools: [], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
      { part: 'columnShaftJoint', do: 'Under the hood, find the joint where the column meets the steering shaft. Paint a mark across both halves, then remove its pinch bolt. Leave the shaft on the steering gear box.', tools: ['paintMarker', 'socket15?', 'ratchet', 'extension'], view: { from: [10.5, 10.4, 1.5], at: [3.5, 7.6, -3.2] }, seeThrough: ['fenderFront', 'wheelFront', 'hood', 'fenderFrontHurt', 'wheelFrontHurt'] },
      { part: 'steeringColumn', do: 'Inside, unhook the shift cable and park-lock cable, then unplug all column connectors (including the 48-pin C206). Take photos first.', tools: ['flashlight'], view: { from: [7, 6.6, -14.5], at: [3.7, 8.4, -8.6] } },
      { part: 'columnBaseBolts', do: 'Follow the column down to the firewall. Remove the two bolts that hold its base, one in each ear.', tools: ['socket10?', 'ratchet', 'extension'], specs: [['How many', '2, seen on a column out of a 1995 Sonoma']], removes: ['columnBaseBolts'], view: { from: [3.3, 9.9, -8.6], at: [3.7, 7.5, -3.8] }, seeThrough: ['steeringWheel', 'airbagModule', 'multifunctionSwitch', 'steeringColumn', 'airbagCoil', 'ignitionSwitch', 'pnpSwitch', 'connC206', 'dashBezel', 'instrumentCluster', 'dashboard', 'gloveDoor', 'dashSpeakerCover', 'radioUnit', 'heaterControl', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], motion: { kind: 'pull', out: [[0, 0.1, -0.4], [0, 0.4, -1.4]] } },
      { part: 'columnNuts', do: 'Have a helper hold the column up. From below, remove the two nuts that hold its bracket to the dash, one on each side.', tools: ['socket15?', 'ratchet', 'extension'], stuck: ['If the shift cable blocks the right nut, unhook the cable.'], removes: ['columnNuts'], view: { from: [2.2, 5.3, -10.6], at: [3.7, 8.2, -6.3] }, seeThrough: ['dashBezel'], motion: { kind: 'pull', out: [[0, -0.5, -0.1], [0, -1.3, -0.4]] } },
      { part: 'steeringColumn', do: 'Unhook the bracket from the two studs, lower the column, and pull it straight out into the cab.', tools: [], stuck: ['Never hammer on the steering shaft. It is made to collapse.'], motion: { kind: 'pull', out: [[0, -1.0, -2.5], [0, -1.8, -5.0]] }, removes: ['steeringColumn', 'steeringWheel', 'multifunctionSwitch', 'airbagCoil', 'ignitionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], with: ['steeringWheel', 'multifunctionSwitch', 'airbagCoil', 'ignitionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews'], view: { from: [-2.0, 12.4, -15.3], at: [3.4, 8.7, -9.8] }, seeThrough: ['seatFront'] },
      { part: 'steeringColumn', do: 'Check that the airbag coil (GM 26087273) of the new column is centered. Slide the column in, start every bolt and nut by hand, then tighten. Reconnect the cables and plugs.', tools: ['socket15?', 'socket10?', 'torqueFt', 'extension'], specs: [['Torque', '22 ft-lb (30 N·m), two dash nuts'], ['Firewall bolts', 'No value found. Snug, by hand', 'check'], ['Steering wheel nut, if removed', '30 ft-lb (41 N·m)']], motion: { kind: 'fit', out: [[0, -1.0, -2.5], [0, -1.8, -5.0]] }, fits: ['steeringColumn', 'steeringWheel', 'multifunctionSwitch', 'airbagCoil', 'ignitionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews', 'columnNuts', 'columnBaseBolts'], with: ['steeringWheel', 'multifunctionSwitch', 'airbagCoil', 'ignitionSwitch', 'steeringWheelNut', 'columnCoverUpper', 'columnCoverLower', 'columnCoverScrews', 'lockCylinder', 'shaftLockPlate', 'switchScrews', 'columnNuts', 'columnBaseBolts'], view: { from: [-2.0, 12.4, -15.3], at: [3.4, 8.7, -9.8] }, seeThrough: ['seatFront'] },
      { part: 'columnShaftJoint', do: 'Line up the paint marks, slide the joint together, and tighten the pinch bolt. Then unbuckle the belt from the steering wheel.', tools: ['socket15?', 'extension', 'torqueFt'], specs: [['Torque', '26 ft-lb (35 N·m)']], view: { from: [10.5, 10.4, 1.5], at: [3.5, 7.6, -3.2] }, seeThrough: ['fenderFront', 'wheelFront', 'hood', 'fenderFrontHurt', 'wheelFrontHurt'] },
      { part: 'airbagModule', do: 'Plug the yellow connector into your own good airbag, tuck the wire in, and press the pad on until all four pins click. Pull on it to check.', tools: [], motion: { kind: 'fit', out: [[0, 0.16, -0.6], [0, 1.0, -2.2]] }, fits: ['airbagModule'], view: { from: [1.6, 11.6, -14.6], at: [3.7, 9.4, -10.2] }, seeThrough: ['seatFront'] },
      { part: 'steeringWheel', do: 'After the airbag is connected again, test: starts only in Park or Neutral, steers fully both ways without binding, brake lights, turn signals, hazards, wipers and horn.', tools: ['key'], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
    ],
  },

  // ---- EVAP charcoal canister (place: Haynes 24071 ch. 1; steps: owner videos of 2000 and 2003 Sonomas, so check them on the 1995) ----
  replaceEvapCanister: {
    name: 'Check the vapor hoses and replace the charcoal canister',
    safety: ['fuelVapor', 'wheels', 'stands'],
    supplies: ['Charcoal canister that matches the old one in box shape and port sizes (Standard CP1022 is listed for the 1992–95 4.3L; fit not confirmed)', 'Fuel-vapor hose (EVAP or fuel rated, never plain vacuum hose), only if a hose is cracked', 'Penetrating oil'],
    steps: [
      { part: 'fuelTank', do: 'Park outside with the engine cold. Take the fuel cap off to let the pressure out, then put it back on.', tools: [], view: { from: [18, 4.5, -22.5], at: [2.1, 4.2, -18.7] }, seeThrough: ['wheelRear', 'bedOuter'] },
      { part: 'rearAxle', do: 'Chock both front wheels. Loosen the left rear lug nuts a little, jack under the rear axle, and set jack stands under both axle tubes.', tools: ['chocks2', 'jack', 'stands', 'socket19?', 'breakerBar'], specs: [['Rear stand points', 'Rear axle housing tubes (never differential cover)']], view: { from: [17, 4.5, -32.5], at: [0, 3.5, -27.5] }, seeThrough: ['wheelRear'] },
      { part: 'wheelRear', do: 'Take the left rear wheel off for room to reach the tray bolts.', tools: ['socket19?', 'ratchet'], motion: { kind: 'pull', out: [[2, 0, 0], [6, 0, 0]] }, removes: ['wheelRear'], view: { from: [24, 6, -24.5], at: [7, 3.5, -27.5] } },
      { part: 'evapLines', do: 'Look over the hoses before buying a canister. A cracked or loose hose gives the same fuel smell and is a cheaper fix. Charcoal grains in a hose mean the canister has broken inside.', tools: ['flashlight', 'glasses'], view: { from: [1.2, 2.6, -31.1], at: [2.6, 5.0, -26.3] }, seeThrough: ['wheelRear', 'spareTire', 'rearAxle', 'bedOuter'] },
      { part: 'evapCanister', do: 'Put penetrating oil on the two tray bolts that go through the frame rail on the tire side. Give it time to soak. Never use a torch here, because the fuel tank is right beside it.', tools: ['wireBrush', 'rags', 'glasses'], view: { from: [14, 6.5, -24.0], at: [2.9, 5.0, -25.7] }, seeThrough: ['wheelRear', 'bedOuter', 'frameRails'] },
      { part: 'evapCanister', do: 'Mark which hose goes on which port. Undo the two tray bolts and free the bracket at the front of the canister. Wiggle the canister down until you can reach the hoses.', tools: ['tape', 'paintMarker', 'socket13?', 'ratchet', 'extension'], specs: [['Tray bolts', '13 mm on a 2003 Sonoma. Check on this truck']], stuck: ['If a bolt will not move, oil it again and work it back and forth. Cutting or heating it here can light fuel vapor.'], view: { from: [14, 6.5, -24.0], at: [2.9, 5.0, -25.7] }, seeThrough: ['wheelRear', 'bedOuter', 'frameRails'] },
      { part: 'evapCanister', do: 'Twist each hose loose, then pull the three hoses off and lower the canister out. Old plastic ports break easily.', tools: ['pliers', 'workGloves'], motion: { kind: 'pull', out: [[-0.2, -0.5, 0], [-0.2, -3.2, 0.3]] }, removes: ['evapCanister'], view: { from: [1.0, 1.6, -21.3], at: [2.6, 4.9, -25.9] }, seeThrough: ['wheelRear', 'bedOuter', 'fuelTank', 'rearAxle'] },
      { part: 'evapLines', do: 'If charcoal got out, unhook the purge pipe at the solenoid on the engine too, and blow it clear with low-pressure air toward the back. Otherwise the grains can block the new solenoid.', tools: ['glasses'], view: { from: [1.2, 2.6, -31.1], at: [2.6, 5.0, -26.3] }, seeThrough: ['wheelRear', 'spareTire', 'rearAxle', 'bedOuter'] },
      { part: 'evapCanister', do: 'Compare the new canister with the old one. Push the three hoses onto the same ports, lift the canister into place, and tighten the tray bolts and front bracket.', tools: ['socket13?', 'ratchet', 'extension'], specs: [['Torque', 'No value found. Snug, by hand']], motion: { kind: 'fit', out: [[-0.2, -0.5, 0], [-0.2, -3.2, 0.3]] }, fits: ['evapCanister'], view: { from: [1.0, 1.6, -21.3], at: [2.6, 4.9, -25.9] }, seeThrough: ['wheelRear', 'bedOuter', 'fuelTank', 'rearAxle'] },
      { part: 'wheelRear', do: 'Put the wheel back on and snug the lug nuts in a star pattern.', tools: ['socket19?', 'ratchet'], motion: { kind: 'fit', out: [[2, 0, 0], [6, 0, 0]] }, fits: ['wheelRear'], view: { from: [24, 6, -24.5], at: [7, 3.5, -27.5] } },
      { part: 'rearAxle', do: 'Lift the axle a little, remove the stands and lower the truck. Torque the lug nuts in a star pattern, then remove the chocks. Start the engine and check that the fuel smell is gone.', tools: ['jack', 'stands', 'torqueFt', 'socket19?', 'chocks2', 'key'], specs: [['Lug nuts', '95 ft-lb (129 N·m)']], view: { from: [17, 4.5, -32.5], at: [0, 3.5, -27.5] }, seeThrough: ['wheelRear'] },
    ],
  },

  // ---- Spare tire winch (GMC Sonoma owner's manual 1997, pages 5-25, 5-26 and 5-33; winch bolts from a video of a 2002-03 truck) ----
  lowerSpareTire: {
    name: 'Lower the spare tire',
    safety: ['spareCable'],
    steps: [
      { part: 'spareHoist', do: 'Keep all four wheels on the ground, never on a jack. Spray penetrating oil on the winch and down the guide tube if it has not been used in years.', tools: [], view: { from: [6.5, 1.6, -42.5], at: [0, 3.9, -33.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'bumperRear', do: 'Put the chisel end of the wheel wrench through the hole in the rear bumper, at an angle, until it catches in the winch shaft.', tools: ['wheelWrench'], specs: [['Hole', 'A little left of the middle, seen on the truck']], view: { from: [7, 7.0, -48.0], at: [1.0, 4.6, -38.0] } },
      { part: 'spareTire', do: 'Turn the wrench counterclockwise. The winch lets the cable out and the tire comes down flat. Keep turning until the cable hangs loose.', tools: ['wheelWrench'], stuck: ['More oil, then work it a little both ways. If the wrench turns but the tire stays up, the cable or winch is seized: put a jack under the tire before you touch the cable.'], pose: [{ parts: ['spareTire', 'spareCable'], move: [0, -2.5, 0] }, { parts: ['spareCableSlack'], move: [0, -1.25, 0] }], view: { from: [13, 4.5, -48.0], at: [0, 2.6, -32.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareCable', do: 'Tilt the winged retainer at the end of the cable and push it up through the hole in the wheel.', tools: ['workGloves'], pose: [{ parts: ['spareCable'], move: [0, -0.5, 0] }, { parts: ['spareCableSlack'], move: [0, -0.25, 0] }], view: { from: [13, 4.5, -48.0], at: [0, 2.6, -32.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Pull the tire out from under the bumper. Wind the cable back up before you drive.', tools: ['workGloves'], pose: [{ parts: ['spareTire'], move: [0, -2.5, -10] }], view: { from: [14, 7, -52.0], at: [0, 2.6, -39.0] } },
    ],
  },
  raiseSpareTire: {
    name: 'Raise the spare tire',
    safety: ['spareCable'],
    steps: [
      { part: 'spareTire', do: 'Lay the tire flat behind the truck with the valve stem down and toward the rear, and slide it under. Do not hang an aluminum wheel on this winch, because it can damage the wheel.', tools: ['workGloves'], pose: [{ parts: ['spareTire'], move: [0, -2.5, 0] }], view: { from: [14, 7, -52.0], at: [0, 2.6, -39.0] } },
      { part: 'spareCable', do: 'Tilt the retainer, feed it down through the hole in the wheel, and let it sit flat under the wheel with the spring below it.', tools: ['workGloves'], pose: [{ parts: ['spareCable'], move: [0, -2.5, 0] }, { parts: ['spareCableSlack'], move: [0, -1.25, 0] }], view: { from: [13, 4.5, -48.0], at: [0, 2.6, -32.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Turn the wheel wrench clockwise until the tire is up against the underside. Two clicks tell you that it is tight.', tools: ['wheelWrench'], pose: [{ parts: ['spareTire', 'spareCable', 'spareCableSlack'], move: [0, 0, 0] }], view: { from: [13, 4.5, -48.0], at: [0, 2.6, -32.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Push and pull on the tire. If it moves, wind it up again.', tools: [], view: { from: [6.5, 1.6, -42.5], at: [0, 3.9, -33.4] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
    ],
  },
  ...shopProcedures(-27.5),
};
