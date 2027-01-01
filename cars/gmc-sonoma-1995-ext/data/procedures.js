// Reusable repair procedures for the 1995 GMC Sonoma (4.3L VIN Z TBI, 4L60-E, 2WD).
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
      { part: 'wheelRear', do: 'Park on level concrete, shift to Park, set the parking brake, and chock both rear wheels.', tools: ['chocks2'], view: { from: [24, 9, -28], at: [0, 4, -31] } },
      { part: 'frontCrossmember', do: 'Position a floor jack under the center front crossmember and raise the front until both tires clear the ground.', tools: ['jack'], view: { from: [14, 3.5, 10], at: [0, 3.2, 0] }, seeThrough: ['bumperFront', 'wheelFront', 'fenderFront', 'frameRails'] },
      { part: 'frameRails', do: 'Place two jack stands under the boxed front frame rails behind the front wheels and lower the truck onto them. Rock the bumper to verify it is solid.', tools: ['stands'], specs: [['Support point', 'Boxed front frame rails (never body sheet metal or oil pan)']], view: { from: [15, 4.0, -3], at: [3.8, 3.0, -3] } },
    ],
  },

  lowerFront: {
    name: 'Lower the front off jack stands',
    safety: ['stands'],
    steps: [
      { part: 'frontCrossmember', do: 'Lift the front slightly with the floor jack under the front crossmember, pull out both jack stands, and lower the truck gently.', tools: ['jack', 'stands'], view: { from: [14, 3.5, 10], at: [0, 3.2, 0] }, seeThrough: ['bumperFront', 'wheelFront', 'fenderFront', 'frameRails'] },
      { part: 'wheelRear', do: 'Remove the chocks from the rear wheels.', tools: ['chocks2'], view: { from: [24, 9, -28], at: [0, 4, -31] } },
    ],
  },

  // ---- Engine oil & filter (4.3L VIN Z) ----
  drainEngineOil: {
    name: 'Drain oil and change filter',
    safety: ['hotOil', 'usedOil'],
    supplies: ['4.5 qt motor oil (5W-30 or 10W-30 per temp chart)', 'New oil filter', 'New drain plug gasket if worn'],
    steps: [
      { part: 'oilFillCap', do: 'Unscrew the oil filler cap on the passenger side so the oil drains smoothly.', tools: [], motion: { kind: 'turn', deg: -360 }, removes: ['oilFillCap'], view: { from: [-5, 15, 4], at: [-2.7, 9.1, -1.4] } },
      { part: 'oilDrainPlug', do: 'Place a drain pan under the rear of the oil pan, remove the drain plug, and let all oil drain.', tools: ['socket14?', 'ratchet', 'drainPan', 'gloves'], specs: [['Capacity', '4.5 qt (4.3 L) with filter']], motion: { kind: 'turn', deg: -360 }, removes: ['oilDrainPlug'], view: { from: [8, 2.0, -5], at: [0, 3.1, -2.7] } },
      { part: 'oilDrainPlug', do: 'Wipe the drain plug and pan mating face clean, thread the plug in by hand, and tighten to specification.', tools: ['socket14?', 'torqueFt', 'rags'], specs: [['Torque', '15–20 ft-lb (20–27 N·m)']], motion: { kind: 'turn', deg: 360 }, fits: ['oilDrainPlug'], view: { from: [8, 2.0, -5], at: [0, 3.1, -2.7] } },
      { part: 'oilFilter', do: 'Slide the drain pan under the spin-on oil filter on the lower left rear of the block and unscrew the filter.', tools: ['filterWrench', 'drainPan', 'gloves'], stuck: ['Confirm the old rubber gasket came off with the filter and is not stuck to the engine block.'], motion: { kind: 'turn', deg: -360 }, removes: ['oilFilter'], view: { from: [9, 2.5, -5], at: [2.1, 4.3, -2.5] }, seeThrough: ['frameRails', 'fenderFront'] },
      { part: 'oilFilter', do: 'Wipe the filter boss clean, film the new gasket with fresh oil, thread the new filter on, and tighten 3/4 turn after gasket contact by hand.', tools: ['rags'], specs: [['Tighten', '3/4 turn after gasket contacts base']], motion: { kind: 'turn', deg: 270 }, fits: ['oilFilter'], view: { from: [9, 2.5, -5], at: [2.1, 4.3, -2.5] }, seeThrough: ['frameRails', 'fenderFront'] },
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
      { part: 'transPanBolts', do: 'Place a wide drain pan under the 4L60-E pan. Remove the front and side pan bolts, then loosen the rear bolts about 4 turns so the front edge tips down to drain.', tools: ['socket13?', 'ratchet', 'extension', 'drainPan', 'gloves', 'glasses'], specs: [['Note', '4L60-E has no factory drain plug; let fluid empty before dropping the pan']], motion: { kind: 'turn', deg: -360 }, removes: ['transPanBolts'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] }, seeThrough: ['frameRails'] },
      { part: 'transPan', do: 'Support the pan, remove the remaining rear bolts, and lower the pan straight down. Inspect the magnet for normal fine gray paste versus metal chunks.', tools: ['drainPan', 'gloves', 'rags'], motion: { kind: 'pull', out: [[0, -1.2, 0], [0, -2.4, 0]] }, removes: ['transPan'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
      { part: 'trans4l60e', do: 'Pull the old filter downward out of the valve body, carefully pry the old filter neck seal out of the aluminum bore without scratching it, and seat the new seal and filter.', tools: ['gloves', 'flashlight'], stuck: ['Verify the old rubber seal is out of the case bore; double-sealing causes pump cavitation.'], view: { from: [9, 2.0, -8], at: [0, 4.1, -7.7] }, seeThrough: ['frameRails', 'cabShell'] },
      { part: 'transPan', do: 'Clean the pan and case mating rails completely dry, lay the new gasket on the pan, and lift the pan back into place.', tools: ['rags'], motion: { kind: 'fit', out: [[0, -1.2, 0], [0, -2.4, 0]] }, fits: ['transPan'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] } },
      { part: 'transPanBolts', do: 'Start all pan bolts by hand and tighten evenly in a crisscross pattern in small stages.', tools: ['socket13?', 'extension', 'torqueFt'], specs: [['Torque', '8–10 ft-lb (11–14 N·m)']], motion: { kind: 'turn', deg: 360 }, fits: ['transPanBolts'], view: { from: [9, 2.0, -8], at: [0, 3.4, -7.7] }, seeThrough: ['frameRails'] },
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
      { part: 'batteryNegCable', do: 'Loosen the negative side-terminal bolt and pull the black ground cable clear of the post.', tools: ['wrench8?'], specs: [['Order', 'Negative off first, on last']], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'batteryPosCable', do: 'Loosen the positive side-terminal bolt and pull the red cable clear so it cannot touch metal.', tools: ['wrench8?'], motion: { kind: 'turn', deg: -180 }, removes: ['batteryPosCable'], view: { from: [-3, 14.5, -1], at: [-4.6, 8.35, 3.1] } },
      { part: 'batteryHoldDown', do: 'Remove the hold-down bolt and wedge at the base of the battery tray.', tools: ['socket13?', 'ratchet', 'extension'], motion: { kind: 'turn', deg: -360 }, removes: ['batteryHoldDown'], seeThrough: ['acAccumulator'], view: { from: [-1.5, 13.5, 2.5], at: [-3.9, 7.4, 4.2] } },
      { part: 'battery', do: 'Lift the battery straight up and out of the tray, keeping it level.', tools: ['workGloves'], motion: { kind: 'pull', out: [[0, 2.2, 0], [0, 4.0, 0]] }, removes: ['battery'], view: { from: [-9, 15, 9], at: [-5.1, 8.2, 4.2] } },
    ],
  },

  installBattery: {
    name: 'Clean contacts and install the battery',
    safety: ['batteryShort', 'batteryGas'],
    steps: [
      { part: 'battery', do: 'Brush corrosion from both cable ends, then lower the battery into the tray with the side terminals toward the cables.', tools: ['terminalBrush', 'workGloves'], motion: { kind: 'fit', out: [[0, 2.2, 0], [0, 4.0, 0]] }, fits: ['battery'], view: { from: [-9, 15, 9], at: [-5.1, 8.2, 4.2] } },
      { part: 'batteryHoldDown', do: 'Fit the hold-down wedge against the battery base lip and tighten the bolt until the battery cannot shift.', tools: ['socket13?', 'ratchet', 'extension'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, fits: ['batteryHoldDown'], seeThrough: ['acAccumulator'], view: { from: [-1.5, 13.5, 2.5], at: [-3.9, 7.4, 4.2] } },
      { part: 'batteryPosCable', do: 'Fit the positive (red) cable onto the side terminal marked + and tighten the side bolt.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Do not overtighten side-terminal bolts; the lead threads strip easily.'], motion: { kind: 'turn', deg: 180 }, fits: ['batteryPosCable'], view: { from: [-3, 14.5, -1], at: [-4.6, 8.35, 3.1] } },
      { part: 'batteryNegCable', do: 'Fit the negative (black) cable onto the side terminal marked − and tighten the side bolt.', tools: ['wrench8?'], specs: [['Order', 'Negative last'], ['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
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
      { part: 'sparkPlugs', do: 'Swap spark plugs one cylinder at a time so wires never cross. Verify the gap against the underhood VECI sticker, thread each plug in by hand, and tighten to spec.', tools: ['sparkSocket', 'ratchet', 'extension', 'torqueFt', 'feeler'], specs: [['Plug', 'ACDelco CR43TS copper'], ['Gap', '0.035–0.045 in (match VECI sticker)', 'check'], ['Torque', '11 ft-lb (15 N·m)']], stuck: ['Number 3 cylinder behind the steering shaft is easiest with a short extension and swivel from the wheel well.'], motion: { kind: 'turn', deg: 360 }, seeThrough: ['masterCylinder', 'airCleaner', 'absBpmv'], view: { from: [6, 15.5, 3], at: [2.8, 7, -0.8] } },
      { part: 'airCleaner', do: 'Reinstall the round air cleaner housing and tighten the center wing nut by hand.', tools: [], motion: { kind: 'fit', out: [[0, 1.8, 0], [0, 3.0, 0]] }, fits: ['airCleaner'], view: { from: [6, 16, 7], at: [0, 9.5, -0.4] } },
    ],
  },

  // ---- Horn ground clean (used by hornDiag check job) ----
  cleanHornGrounds: {
    name: 'Clean radiator support grounds G108 and G109',
    steps: [
      { part: 'groundG108', do: 'Unbolt ground G108 on the left radiator support (and G109 on the right), wire-brush the ring terminal and sheet metal to bright bare metal, and tighten the bolt.', tools: ['socket10?', 'ratchet', 'wireBrush'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, view: { from: [8, 13, 1], at: [6.1, 8.2, 5.5] }, seeThrough: ['frameRails', 'hoodReleaseCable'] },
      { part: 'horn', do: 'Press the horn pad on the steering wheel to confirm both horns sound cleanly.', tools: [], seeThrough: ['grille', 'headlight'], view: { from: [10, 6.5, 0.5], at: [5.35, 5.7, 4.7] } },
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
      { part: 'parkingBrakePedal', do: 'Press the service brake pedal firmly to confirm it does not sink. Then pull the parking brake release handle and lift the parking brake pedal fully by hand to see if the BRAKE light goes out.', tools: [], view: { from: [9, 8.5, -13.5], at: [6.5, 5.8, -8.5] }, seeThrough: ['door'] },
      { part: 'parkingBrakePedal', do: 'Unplug the single TAN/WHT wire at the parking brake pedal switch with the key ON. If the BRAKE light goes out, the fault is the pedal or switch; if it stays on, check the Left I/P Diode Module, Brake Pressure Warning Switch (left rear engine bay, TAN/WHT), and ABS BPMV pin H (Fig. 39).', tools: ['key', 'flashlight'], view: { from: [9, 8.5, -13.5], at: [6.5, 6.2, -8.2] }, seeThrough: ['door'] },
      { part: 'rearDrum', do: 'Have a helper press and release the parking brake while you inspect the front cable along the left frame rail and the split to both rear drum cables. A cable that stays slack is seized inside its housing.', tools: ['helper', 'flashlight'], view: { from: [14, 4.0, -24], at: [5.5, 3.5, -31] }, seeThrough: ['wheelRear'] },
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
      { part: 'frontShock', do: 'Hold the upper shock stem flat from inside the wheel well and remove the upper stem nut, retainer washer, and rubber grommet.', tools: ['wrench14?', 'socket14?', 'ratchet'], stuck: ['Soak rusty stem threads with penetrating oil first.'], motion: { kind: 'turn', deg: -360 }, view: { from: [13, 6.2, 3], at: [4.85, 5.7, 0] }, seeThrough: ['frontRotor', 'fenderFront', 'frontSpindle', 'frontCrossmember'] },
      { part: 'frontShock', do: 'Remove the two lower shock mounting bolts beneath the lower control arm and pull the shock straight down through the coil spring pocket.', tools: ['socket12?', 'wrench10?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0, -2.5, 0], [0, -4.0, 0]] }, removes: ['frontShock'], view: { from: [12, 2.2, 3], at: [4.85, 3.2, 0] } },
      { part: 'frontShock', do: 'Slide the new shock up through the lower control arm with the lower washer and bushing in place, install both lower bolts, and tighten to specification.', tools: ['socket12?', 'torqueFt'], specs: [['Torque', '20 ft-lb (27 N·m)']], motion: { kind: 'fit', out: [[0, -2.5, 0], [0, -4.0, 0]] }, fits: ['frontShock'], view: { from: [12, 2.2, 3], at: [4.85, 3.2, 0] } },
      { part: 'frontShock', do: 'Install the upper rubber grommet, retainer washer, and new stem nut, then tighten to specification while holding the stem.', tools: ['wrench14?', 'torqueIn'], specs: [['Torque', '132 in-lb (14.9 N·m)']], motion: { kind: 'turn', deg: 360 }, view: { from: [13, 6.2, 3], at: [4.85, 5.7, 0] }, seeThrough: ['frontRotor', 'fenderFront', 'frontSpindle', 'frontCrossmember'] },
    ],
  },

  fitFrontWheel: {
    name: 'Refit the front wheel and torque lugs',
    steps: [
      { part: 'wheelFront', do: 'Lift the wheel onto the five studs, hand-thread all five lug nuts tapered side in, and snug them in a star pattern.', tools: ['socket19?', 'ratchet'], motion: { kind: 'fit', out: [[2.5, 0, 0], [4.5, 0, 0]] }, fits: ['wheelFront'], view: { from: [18, 5.5, 4], at: [7.0, 3.4, 0] } },
      { part: 'wheelFront', do: 'After lowering the truck onto its tires, torque all five lug nuts in a star pattern.', tools: ['socket19?', 'torqueFt'], specs: [['Torque', '95 ft-lb (129 N·m)']], motion: { kind: 'turn', deg: 180 }, view: { from: [18, 5.5, 4], at: [7.0, 3.4, 0] } },
    ],
  },

  // ---- Shared airbag disarm / rearm & G117 ground clean ----
  disarmAirbag: {
    name: 'Disarm the 1995 driver airbag (SIR)',
    safety: ['airbag', 'batteryShort'],
    steps: [
      { part: 'steeringWheel', do: 'Point the front wheels straight ahead, turn the ignition key to LOCK, and remove the key so the column locks.', tools: ['key'], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
      { part: 'batteryNegCable', do: 'Disconnect the negative battery cable first and tuck it away from the battery side post.', tools: ['wrench8?'], specs: [['Order', 'Negative off first']], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'fuseBlock', do: 'Pull Fuse 22 (AIR BAG 10 A) from the left dash fuse block and wait 10 minutes for the backup capacitor to discharge.', tools: ['flashlight'], view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] }, seeThrough: ['door'] },
      { part: 'airbagCpaConnector', do: 'Remove the lower dash knee panel and unplug the bright yellow CPA connector at the base of the steering column.', tools: ['socket7?', 'ratchet', 'flashlight'], stuck: ['Release the small locking tab on the yellow CPA housing before pulling; never pull on the yellow wires.'], removes: ['airbagCpaConnector'], view: { from: [6, 7.5, -12.5], at: [3.7, 7.2, -7.5] } },
    ],
  },

  rearmAirbag: {
    name: 'Re-enable the driver airbag and verify warning lamp',
    safety: ['airbag'],
    steps: [
      { part: 'airbagCpaConnector', do: 'Plug the yellow CPA connector back together until it clicks, snap its lock tab in, and refit the lower dash knee panel.', tools: ['socket7?', 'ratchet'], fits: ['airbagCpaConnector'], view: { from: [6, 7.5, -12.5], at: [3.7, 7.2, -7.5] } },
      { part: 'fuseBlock', do: 'Reinstall the AIRBAG fuse in the left dash fuse block.', tools: [], view: { from: [11, 9.0, -12], at: [7.2, 8.4, -8.5] }, seeThrough: ['door'] },
      { part: 'batteryNegCable', do: 'Reconnect the negative battery cable and tighten the side-terminal bolt.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'instrumentCluster', do: 'Stand clear of the steering wheel, turn the key ON, and confirm the AIRBAG light flashes 7 times and goes out.', tools: ['key'], specs: [['Normal self-test', 'Flashes 7 times then turns off']], view: { from: [3.5, 11, -15], at: [3.7, 9.5, -9.4] } },
    ],
  },

  cleanGroundG117: {
    name: 'Clean ground G117 at rear of right cylinder head',
    steps: [
      { part: 'groundG117', do: 'Locate ground G117 on the rear of the passenger-side cylinder head. Remove the ground nut or bolt, wire-brush the eyelets and contact face to bright bare metal, and retighten.', tools: ['socket10?', 'ratchet', 'extension', 'wireBrush', 'flashlight'], specs: [['Serves', 'Wiper module, dash ground bus, cluster, convenience center'], ['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, view: { from: [-5, 14, 2], at: [-2, 7.5, -3.2] }, seeThrough: ['oilFillCap', 'valveCover'] },
    ],
  },

  // ---- Outside rear cab seam & back glass water leak ----
  resealRearCabSeam: {
    name: 'Test, strip, and reseal the right rear cab seam under the back glass',
    safety: ['seamSealer'],
    supplies: ['Paintable automotive urethane seam sealer (3M / SEM / DAP AMP)', 'Wax & grease remover or isopropyl alcohol', 'Rust converter / primer and touch-up paint', 'Clear urethane windshield sealant (only if glass rubber corner also leaks)'],
    steps: [
      { part: 'rearCabSeam', do: 'Cup-test the outside right rear cab seam first, then the lower back glass rubber corner separately, while watching inside with a flashlight to confirm exact water entry.', tools: ['flashlight'], view: { from: [-15, 14, -27], at: [-7.0, 10.6, -21.8] }, seeThrough: ['leerCanopy', 'cabShell'] },
      { part: 'rearCabSeam', do: 'On a dry day, dig out all cracked seam sealer and moss along the right rear cab seam under the back glass down to solid sealer or clean bare metal.', tools: ['scraper', 'wireBrush'], view: { from: [-15, 13.5, -26.5], at: [-7.1, 10.6, -21.8] } },
      { part: 'rearCabSeam', do: 'Blow out debris, degrease the seam thoroughly, warm-dry the crevice with a heat gun, coat any bare steel with rust primer, and mask clean edges with tape.', tools: ['rags', 'heatGun', 'tape'], view: { from: [-15, 13.5, -26.5], at: [-7.1, 10.6, -21.8] } },
      { part: 'rearCabSeam', do: 'Work paintable automotive urethane seam sealer deep into the seam overlapping 1/4 in on each side, smooth with a soapy gloved finger, pull the tape, and let it cure 24+ hours above 50 F.', tools: ['gloves'], specs: [['Cure time', '24 hours minimum at 50 F or warmer'], ['Sealer', 'Automotive urethane only (never household silicone)']], view: { from: [-15, 13.5, -26.5], at: [-7.1, 10.6, -21.8] } },
      { part: 'rearCabSeam', do: 'Cup-test with water again after full cure (if the glass rubber corner itself still leaks, apply a thin bead of clear urethane windshield sealant), then prime and touch-up paint the cured seam.', tools: ['flashlight'], view: { from: [-15, 13.5, -26.5], at: [-7.1, 10.6, -21.8] } },
    ],
  },

  // ---- Pull cab trim around seized top seatbelt bolt, dry cab & swap rusty screws ----
  pullTrimAroundBelt: {
    name: 'Pull cracked side and rear trim without fighting the seized top bolt',
    safety: ['seatbeltSafety'],
    supplies: ['Piece of stiff cardboard (to shield seatbelt webbing)', 'Dry paper towels for hose leak check'],
    steps: [
      { part: 'rearCabPanel', do: 'Start on the wet passenger side first. Warm the brittle 31-year-old plastic trim gently with the heat gun on LOW (keep moving, stay off the glass and seatbelt webbing) so it flexes instead of shattering.', tools: ['heatGun'], view: { from: [0, 13, -15], at: [-5.5, 9.5, -21.0] } },
      { part: 'rearCabPanel', do: 'Remove every hidden screw before prying: check under plastic caps, around the jump seat, along the door sill plate, and at the coat hook. Peel back the rubber door seal where it overlaps the trim.', tools: ['socket7?', 'ratchet', 'flashlight'], view: { from: [0, 13, -15], at: [-5.5, 9.5, -21.0] } },
      { part: 'rearCabPanel', do: 'Pry right next to each clip with a plastic trim tool (never from the panel edge). Once loose and only held by the seatbelt, pull it slightly away from the pillar and check behind for wires.', tools: ['trimTool', 'flashlight'], view: { from: [0, 13, -15], at: [0, 8.0, -21.8] } },
      { part: 'seatbeltUpperAnchor', do: 'Leave a seized upper seatbelt bolt alone. Slip cardboard between the plastic and webbing, then slit the already-cracked trim from the belt slot to the closest edge with snips, cutting AWAY from the belt.', tools: ['tinSnips'], stuck: ['GM used high-strength threadlocker on the upper anchor bolt (T47/T50 Torx bits snap easily without heat). If trim sits behind the top belt guide, snip around the guide and leave that small collar behind. Verify the belt still sits tight and the guide swivels freely.'], view: { from: [1.5, 13.6, -14], at: [6.4, 13.2, -16.25] } },
      { part: 'rearCabPanel', do: 'Spread the cut, slide the trim off the belt, lift out the rear cab panel, and pull back the wet carpet and soaked jute padding to dry.', tools: ['trimTool'], motion: { kind: 'pull', out: [[0, 0, 0.8], [0, 0.4, 1.4]] }, removes: ['rearCabPanel'], view: { from: [0, 13, -15], at: [0, 8.0, -21.8] } },
    ],
  },

  refitTrimAndFasteners: {
    name: 'Clean slow belts, swap rusty trim screws to stainless & refit dry trim',
    safety: ['seatbeltSafety'],
    supplies: ['18-8 / 304 stainless trim screws + fresh U-clips / GM push clips (non-structural trim ONLY)', 'Anti-seize for trim screws', 'Mild soap and warm water (to clean slow-retracting webbing)'],
    steps: [
      { part: 'rearCabPanel', do: 'Toss soaked jute or dry the cab floor completely with a shop vac, fan, and DampRid (leave headliner down until condensation stops). Confirm the rear seam leak passes a hose test before closing up.', tools: ['flashlight'], view: { from: [0, 13, -15], at: [0, 8.0, -21.8] } },
      { part: 'seatbeltUpperAnchor', do: 'If the seatbelt is just slow to retract, pull it all the way out, clip it so it cannot rewind, wash the webbing with mild soap and warm water, wipe grime from the top guide, and let dry overnight — no bolt removal needed.', tools: ['rags'], stuck: ['Only pull the seized top bolt if the belt itself is damaged or fails to lock. If it ever must come out, have a muffler shop weld a nut onto the head (do not snap a third Torx bit or cut the B-pillar).'], view: { from: [1.5, 13.6, -14], at: [6.4, 13.2, -16.25] } },
      { part: 'rearCabPanel', do: 'Match rusty interior trim screws and replace non-structural trim screws and U-clips with 18-8 stainless steel plus a dab of anti-seize (NEVER use stainless on seatbelts or seat mounts).', tools: ['socket7?', 'ratchet', 'trimTool'], specs: [['Trim screws', '18-8 / 304 stainless + fresh U-clips / GM push clips'], ['Safety bolts', 'OEM / Grade 8 / Class 10.9 ONLY (never stainless)']], motion: { kind: 'fit', out: [[0, 0, 0.8], [0, 0.4, 1.4]] }, fits: ['rearCabPanel'], view: { from: [0, 13, -15], at: [0, 8.0, -21.8] } },
    ],
  },

  // ---- Steering column & multifunction switch swap (1995-97) ----
  swapSteeringColumn: {
    name: 'Inspect multifunction switch and swap 1995–97 tilt column',
    safety: ['airbag'],
    supplies: ['Donor 1995–97 tilt automatic column-shift steering column (coil GM 26087273) with intact switch mount threads'],
    steps: [
      { part: 'multifunctionSwitch', do: 'Pull the lower dash panel and column covers (T25 Torx and small screws). If only the multifunction switch is bad and its mounting holes are good, replace the switch and stop here.', tools: ['torx25?', 'socket7?', 'ratchet', 'flashlight'], specs: [['Donor column', '1995 to 1997 automatic with column shift, tilt and cruise. Include the key, covers, switch and all column wiring'], ['Skip a donor if', 'Its airbag fired, the front was hit, or the shaft is loose or bent']], view: { from: [6, 11.5, -14.5], at: [4.2, 9.5, -11.1] } },
      { part: 'steeringWheel', do: 'With the wheels straight, run the driver seat belt through the steering wheel rim and buckle it. The shaft must not turn while it is apart, or the airbag coil can break.', tools: [], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
      { part: 'columnShaftJoint', do: 'Under the hood, find the joint where the column meets the steering shaft. Paint a mark across both halves, then remove its pinch bolt. Leave the shaft on the steering gear box.', tools: ['paintMarker', 'socket15?', 'ratchet', 'extension'], view: { from: [10.5, 10.4, 1.5], at: [3.5, 7.6, -3.2] }, seeThrough: ['fenderFront', 'wheelFront', 'hood'] },
      { part: 'steeringColumn', do: 'Inside, unhook the shift cable and park-lock cable, then unplug all column connectors (including the 48-pin C206). Take photos first.', tools: ['flashlight'], view: { from: [7, 6.6, -14.5], at: [3.7, 8.4, -8.6] } },
      { part: 'steeringColumn', do: 'Follow the column down to the firewall and remove the bolts that hold its base.', tools: ['socket10?', 'ratchet', 'extension'], specs: [['How many', 'Owners report 4 or 5. Count yours', 'check']], view: { from: [6.6, 6.8, -11.5], at: [3.5, 7.9, -4.6] } },
      { part: 'steeringColumn', do: 'Have a helper hold the column. Remove the two nuts that hold it to the dash, lower it, and pull it straight out into the cab.', tools: ['socket15?', 'ratchet', 'extension'], stuck: ['If the shift cable blocks the right nut, unhook the cable.', 'Never hammer on the steering shaft. It is made to collapse.'], motion: { kind: 'pull', out: [[0, -1.0, -2.5], [0, -1.8, -5.0]] }, removes: ['steeringColumn'], with: ['steeringWheel', 'multifunctionSwitch'], view: { from: [7, 10.5, -15], at: [3.7, 8.8, -9.0] } },
      { part: 'steeringColumn', do: 'Move your own good airbag to the new column and check that its airbag coil (GM 26087273) is centered. Slide the column in, start every bolt and nut by hand, then tighten. Reconnect the cables and plugs.', tools: ['socket15?', 'socket10?', 'torqueFt', 'extension'], specs: [['Torque', '22 ft-lb (30 N·m), two dash nuts'], ['Firewall bolts', 'No value found. Snug, by hand', 'check'], ['Steering wheel nut, if removed', '30 ft-lb (41 N·m)']], motion: { kind: 'fit', out: [[0, -1.0, -2.5], [0, -1.8, -5.0]] }, fits: ['steeringColumn'], with: ['steeringWheel', 'multifunctionSwitch'], view: { from: [7, 10.5, -15], at: [3.7, 8.8, -9.0] } },
      { part: 'columnShaftJoint', do: 'Line up the paint marks, slide the joint together, and tighten the pinch bolt. Then unbuckle the belt from the steering wheel.', tools: ['socket15?', 'extension', 'torqueFt'], specs: [['Torque', '26 ft-lb (35 N·m)']], view: { from: [10.5, 10.4, 1.5], at: [3.5, 7.6, -3.2] }, seeThrough: ['fenderFront', 'wheelFront', 'hood'] },
      { part: 'steeringWheel', do: 'After the airbag is connected again, test: starts only in Park or Neutral, steers fully both ways without binding, brake lights, turn signals, hazards, wipers and horn.', tools: ['key'], view: { from: [2, 11.5, -16], at: [3.7, 9.6, -11.8] } },
    ],
  },

  // ---- Kenwood DPX502BT 6-speaker wiring (Metra 70-1858) ----
  wireKenwoodSixSpeakers: {
    name: 'Test speakers and wire Kenwood DPX502BT + capped dash speakers',
    safety: ['radioWiring', 'batteryShort'],
    supplies: ['Metra 70-1858 GM radio adapter harness', 'Butt connectors + 4 staggered T-taps (red 22–18 ga) + male spades', '18-gauge speaker wire pairs for dash corners', 'Zip ties and electrical caps for unused leads'],
    steps: [
      { part: 'batteryNegCable', do: 'Disconnect the negative battery cable before pulling the radio or touching speaker wiring.', tools: ['wrench8?'], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'doorSpeaker', do: 'Test each door speaker unplugged: briefly touch a 1.5 V AA battery across its terminals (pop = speaker OK, check door boot wiring; silence = dead speaker) and meter 3–4 ohms with zero continuity to body ground.', tools: ['aaBattery', 'multimeter'], specs: [['Expected resistance', '3–4 ohms per speaker, open to chassis ground']], view: { from: [12, 7.5, -12], at: [7.7, 6.2, -10.2] }, seeThrough: ['door'] },
      { part: 'dashSpeaker', do: 'Read the inline capacitor value on both dash speakers BEFORE wiring. Confirm each is non-polarized (marked NP or BP) in the 2.2–10 uF range and stays in series with the + lead.', tools: ['flashlight', 'multimeter'], specs: [['Capacitor', '2.2–10 uF NP/BP on + wire (meter reads open through cap — normal)']], stuck: ['If a capacitor is polarized (+/- stripe), unmarked, or much larger than 10 uF, stop and replace it before paralleling with the doors.'], view: { from: [4, 13.6, -11.5], at: [6.0, 10.6, -7.6] } },
      { part: 'radioHarness', do: 'On the bench, butt-crimp the Kenwood harness to the Metra 70-1858 1:1 color-to-color (Yellow Fuse 13, Red Fuse 11, Black GND, White/Gray/Green/Purple pairs). Cap blue-white, brown, and light blue-yellow separately. Tug every crimp.', tools: ['crimper'], specs: [['Factory plug rule', 'Never cut truck plug; crimp only on Metra + Kenwood pigtails']], view: { from: [1, 10.5, -13], at: [-0.1, 8.8, -8.2] }, seeThrough: ['radioUnit', 'dashboard'] },
      { part: 'radioHarness', do: 'Clip four staggered T-taps onto the Kenwood harness front wires about 2 in behind the radio plug (White, White-Black, Gray, Gray-Black) — never on the Metra or truck harness.', tools: ['crimper'], view: { from: [1, 10.5, -13], at: [-0.1, 8.8, -8.2] }, seeThrough: ['radioUnit', 'dashboard'] },
      { part: 'dashSpeaker', do: 'Route a new 18-gauge wire pair from the radio bay to each dash corner clear of the steering column and pedals, crimp male spades, and plug into the four T-taps (White -> cap -> left dash +, White-Black -> left -, Gray -> cap -> right dash +, Gray-Black -> right -).', tools: ['crimper', 'flashlight'], with: ['wireAudioDash'], fits: ['dashSpeaker', 'wireAudioDash'], seeThrough: ['dashboard'], view: { from: [1.5, 14.2, -14.5], at: [3.8, 9.9, -7.8] } },
      { part: 'radioUnit', do: 'Click the Metra 70-1858 into the factory truck plug and slide the Kenwood head unit partway into the dash.', tools: [], view: { from: [0, 10.5, -14], at: [-0.1, 8.8, -9.2] } },
      { part: 'batteryNegCable', do: 'Reconnect the negative battery cable, tighten the side-terminal bolt, and test all 6 speakers with balance and fader before closing the dash.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
    ],
  },

  // ---- Wet-cab electrical triage (moisture-exposed connectors & grounds) ----
  auditWetCabElectrical: {
    name: 'Inspect and clean moisture-exposed cab connectors, kick panels & G117',
    safety: ['batteryShort'],
    supplies: ['CRC QD Electronic Cleaner (or DeoxIT D5)', 'Dielectric grease (for connector seals, not inside tiny pins unless thin)', 'Small nylon brush and clean rags'],
    steps: [
      { part: 'batteryNegCable', do: 'Disconnect the negative battery cable before unplugging any corroded cab connectors or inspecting the PCM behind the right dash.', tools: ['wrench8?'], motion: { kind: 'turn', deg: -180 }, removes: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
      { part: 'relayCenter', do: 'Inspect the right kick panel and behind the glove box: check the PCM, VSS buffer, Relay Center, and large black 56-pin connector C200 (plus C201/C210) for green copper corrosion or dampness from the right-side cab leak.', tools: ['flashlight', 'trimTool'], specs: [['Right-side zone', 'PCM, VSS Buffer, Relay Center, C200 (56-pin)']], view: { from: [-4, 10.5, -13.5], at: [-4.8, 8.2, -7.8] }, seeThrough: ['dashboard'] },
      { part: 'fuseBlock', do: 'Inspect the left A-pillar and under-left-dash zone: pull white 10-pin connector C208 (dome light harness), check the Diode Module and DRL Module above the fuse block, and inspect ground blocks Power Distribution Center A & B below the left dash.', tools: ['flashlight', 'trimTool'], specs: [['Left-side zone', 'C208 (white 10-pin dome), Diode Module (BRAKE light), PDC A & B ground blocks']], view: { from: [9, 9.5, -13], at: [6.8, 8.2, -8.6] }, seeThrough: ['door'] },
      { part: 'doorSpeaker', do: 'Check both rubber door-jamb wiring boots (C209/C212 left door, C214 right door) and the floor cross-body harness (C310 near driver seat) where wet carpet sits — corroded door boots commonly kill door speakers while higher pillar speakers keep working.', tools: ['flashlight', 'rags'], view: { from: [12, 7.5, -12], at: [7.7, 6.2, -10.2] }, seeThrough: ['door'] },
      { part: 'groundG117', do: 'Spray any green/chalky pins with electronic contact cleaner, brush gently, let dry completely, and clean master dash ground G117 on the rear of the right cylinder head to bright bare metal.', tools: ['socket10?', 'ratchet', 'extension', 'wireBrush', 'rags'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 360 }, view: { from: [-5, 14, 2], at: [-2, 7.5, -3.2] }, seeThrough: ['oilFillCap', 'valveCover'] },
      { part: 'batteryNegCable', do: 'Once every cleaned connector is completely dry and clicked back together, reconnect the negative battery cable and retest dome light, horn, blinkers, wipers, and BRAKE lamp.', tools: ['wrench8?'], specs: [['Torque', 'No value given. Snug, by hand']], motion: { kind: 'turn', deg: 180 }, fits: ['batteryNegCable'], seeThrough: ['hood'], view: { from: [-6.6, 14.5, -0.5], at: [-5.6, 8.4, 3] } },
    ],
  },

  // ---- Rear squat inspection, rear shocks & rear sway bar ----
  inspectAndServiceRear: {
    name: 'Measure rear squat, check leaf springs and replace rear shocks',
    safety: ['wheels', 'stands', 'leafTension'],
    supplies: ['Pair of 2WD rear shocks (or Gabriel Load Adjusting rear shocks for LEER canopy)', 'Optional ZQ8/Blazer 23 mm rear sway bar end links (Moog K700036) + frame brackets'],
    steps: [
      { part: 'bedOuter', do: 'Before lifting, check tire pressure and measure ground-to-rear-fender-lip height on both sides (empty vs with the LEER canopy) so you have a baseline.', tools: ['ruler'], view: { from: [24, 9, -31], at: [7.5, 6.5, -31.2] } },
      { part: 'leafSpring', do: 'Inspect both rear leaf packs for a cracked or shifted leaf, flat arch, or split shackle bushings. Never remove a leaf center bolt without C-clamping the pack tight on both sides.', tools: ['flashlight'], view: { from: [15, 4.5, -31], at: [5.0, 3.4, -31.2] }, seeThrough: ['wheelRear'] },
      { part: 'rearAxle', do: 'Chock both front wheels, jack under the rear axle center housing, and set jack stands securely under the left and right rear axle tubes (Park does not hold the truck once the rear wheels lift).', tools: ['chocks2', 'jack', 'stands'], specs: [['Rear stand points', 'Rear axle housing tubes (never differential cover)']], view: { from: [16, 4.5, -36], at: [0, 3.5, -31.2] }, seeThrough: ['wheelRear'] },
      { part: 'rearShock', do: 'Remove the upper and lower rear shock mounting bolts (one side at a time) and pull the worn shock out.', tools: ['socket14?', 'wrench14?', 'ratchet', 'extension'], motion: { kind: 'pull', out: [[0, -1.8, 0], [0, -3.0, 0]] }, removes: ['rearShock'], view: { from: [14, 2.2, -34], at: [3.7, 3.9, -33.2] }, seeThrough: ['wheelRear', 'frameRails'] },
      { part: 'rearShock', do: 'Install the new rear shock, tighten both upper and lower bolts firmly, and if fitting a 23 mm Blazer/ZQ8 rear sway bar, measure frame-rail bracket clearance before drilling.', tools: ['socket14?', 'wrench14?', 'ratchet', 'ruler'], specs: [['Torque', 'Upper 22 ft-lb (30 N·m), lower 73 ft-lb (99 N·m)'], ['23 mm sway bar swap', 'Standard pickup frames have no welded nuts — use Grade 10.9 M10x1.5 (30–40 mm) + fender washers on frame, M12x1.75 on axle/links, fresh 23 mm poly bushings (Prothane 7-1175), and final-torque at ride height']], motion: { kind: 'fit', out: [[0, -1.8, 0], [0, -3.0, 0]] }, fits: ['rearShock'], view: { from: [14, 2.2, -34], at: [3.7, 3.9, -33.2] } },
      { part: 'rearAxle', do: 'Lift the axle slightly with the jack, remove both jack stands, lower the truck, remove front chocks, and re-measure rear ride height.', tools: ['jack', 'stands', 'chocks2', 'ruler'], view: { from: [16, 4.5, -36], at: [0, 3.5, -31.2] }, seeThrough: ['wheelRear'] },
    ],
  },

  // ---- A/C compressor removal, line capping & 1994-95 VIN Z bracket pull ----
  serviceAcBracketAndPrep: {
    name: 'Remove rusted unbelted A/C compressor, cap lines & pull 1994–95 bracket',
    safety: ['batteryShort', 'running'],
    supplies: ['Heavy tape or plastic caps for open A/C line fittings', 'Junkyard pull: 1994–95 4.3L VIN Z A/C bracket + ALL mounting bolts/spacers + rear support brace + 2-wire clutch pigtail', 'For future recharge: NEW/reman compressor, new accumulator/drier, orifice tube, green R-134a O-ring kit, PAG oil & free loaner vacuum pump/gauges'],
    steps: [
      { part: 'acAccumulator', do: 'The hoses still look connected on the scan. Treat the system as pressurized: have a shop check it and recover any refrigerant before you loosen a fitting. Never vent R-134a.', tools: ['glasses', 'flashlight'], view: { from: [-9, 14, 5], at: [-4.2, 9.4, 0.65] } },
      { part: 'acCompressor', do: 'Do NOT loop a serpentine belt over the rusted compressor pulley (a seized clutch or bearing will shred the belt and kill the water pump and alternator). Keep running the shorter non-A/C serpentine belt for now.', tools: ['flashlight'], view: { from: [-6, 14.5, 7], at: [-2.15, 9.2, 1.2] } },
      { part: 'acClutchSocket', do: 'On the scan the clutch socket looks empty. Check it on the truck, then look for a loose 2-wire plug near the compressor and check it for damage. Tape it off, away from the belt and fan.', tools: ['flashlight', 'tape'], specs: [['Wires', 'Dark green = feed, black = ground', 'check'], ['Voltage now', '0 V is normal if the refrigerant has leaked out: the pressure switch stays open']], stuck: ['No plug to be found: follow the A/C wires from the pressure switch on the accumulator. The donor truck can supply the pigtail.'], view: { from: [-4.5, 14, 5], at: [-2.5, 9.8, 1.5] } },
      { part: 'batteryAddedFuse', do: 'Follow the added red wire from the battery, through its inline fuse, to its other end near the passenger fender. Write down what it feeds. Do not connect it to the compressor.', tools: ['flashlight'], stuck: ['Pull its fuse and see what stops working.'], view: { from: [-8, 14, -1], at: [-5.3, 9, 2.2] } },
      { part: 'acAccumulator', do: 'Once a shop has recovered the refrigerant and confirmed zero pressure, unbolt the suction/discharge manifold block at the rear of the compressor and pull the A/C lines clear.', tools: ['socket13?', 'socket14?', 'ratchet', 'extension', 'glasses'], specs: [['Rule', 'System must be evacuated by a shop first; never vent R-134a']], view: { from: [-7, 14.5, 4], at: [-3.1, 9.6, 0.4] } },
      { part: 'acCompressor', do: 'Unbolt any remaining loose fasteners, and lift the rusted dead compressor out of the engine bay.', tools: ['socket13?', 'socket14?', 'ratchet', 'extension', 'workGloves'], motion: { kind: 'pull', out: [[0, 2.2, 0], [0, 3.5, 0]] }, removes: ['acCompressor'], view: { from: [-6, 14.5, 7], at: [-2.15, 9.2, 1.2] } },
      { part: 'acAccumulator', do: 'Tape or cap every open A/C line end tightly right away so rain, grit, and bugs stay out of the condenser and cabin evaporator until you rebuild the system.', tools: ['tape', 'rags'], view: { from: [-9, 14, 5], at: [-4.2, 9.4, 0.65] } },
      { part: 'acCondenser', do: 'At the junkyard, pull ONLY the metal mounting hardware from a 1994–1995 4.3L VIN Z S10/Sonoma with factory A/C (never 1996+ Vortec): main bracket, ALL bolts/spacers, the rear support brace (prevents vibration cracking), and the 2-wire clutch pigtail if yours is damaged. Leave the junkyard compressor behind.', tools: ['socket13?', 'socket14?', 'ratchet', 'extension'], specs: [['Donor match', '1994–1995 4.3L VIN Z S10/Sonoma w/ factory A/C (skip 1996+ Vortec)'], ['Hardware', 'M10x1.5x35 mm (13–15 mm head) main bracket & rear brace bolts; long M8x1.25 compressor-to-bracket bolts']], stuck: ['The rear support brace bolt is tucked behind the compressor near the exhaust manifold — bring a long extension and do NOT drop the metal spacer/sleeve behind the brace or the aluminum bracket ear will crack.'], seeThrough: ['grille'], view: { from: [0, 11, 14], at: [0, 6.8, 5.8] } },
      { part: 'acCompressor', do: 'When ready for cold A/C later, bolt on the 1994–95 bracket + rear brace with a NEW/reman compressor, new accumulator/drier, new orifice tube, and green R-134a O-rings; flush lines, install the A/C-length serpentine belt, pull vacuum 30–45 min with a loaner pump to verify zero leaks, then charge R-134a.', tools: ['socket13?', 'socket14?', 'torqueFt'], specs: [['Torque', 'No value given. Snug, by hand', 'check']], motion: { kind: 'fit', out: [[0, 2.2, 0], [0, 3.5, 0]] }, fits: ['acCompressor'], view: { from: [-6, 14.5, 7], at: [-2.15, 9.2, 1.2] } },
    ],
  },

  // ---- Parking brake cables and pedal (Haynes 9-13 to 9-15, 1995 and later) ----
  findSeizedParkingBrake: {
    name: 'Find which part is seized',
    safety: ['noParkingBrake', 'stands'],
    steps: [
      { part: 'wheelFront', do: 'Park on level concrete, shift to Park and chock both front wheels, front and back.', tools: ['chocks2'], view: { from: [20, 7, 9], at: [5, 3.4, 0] } },
      { part: 'wheelRear', do: 'Crack the rear lug nuts loose half a turn while the tires are on the ground.', tools: ['socket19?', 'breakerBar'], view: { from: [20, 6, -27], at: [7, 3.4, -31.2] } },
      { part: 'rearAxle', do: 'Lift the rear by the axle and set jack stands under both axle tubes. Rock the truck to check that it is solid.', tools: ['jack', 'stands'], view: { from: [13, 2.5, -41], at: [0, 3.4, -31.2] } },
      { part: 'parkingBrakeRelease', do: 'Look up at the pedal bracket with a flashlight while you pull the release handle. The wire must move the pawl, and the pawl must snap back when you let go.', tools: ['flashlight'], stuck: ['Handle moves but the pawl does not: the cable is unhooked, stretched or broken. Replace the handle and cable.', 'Pawl moves slowly or not at all: rust or dried grease in the ratchet. Penetrating oil, work it, then white lithium grease.'], view: { from: [9, 8.5, -13.5], at: [6.5, 6.4, -6.2] }, seeThrough: ['door'] },
      { part: 'parkingBrakePedal', do: 'Keep the handle pulled and lift the pedal by hand. Note whether it moves freely or drags.', tools: [], view: { from: [9, 8.5, -13.5], at: [6.5, 6.4, -6.2] }, seeThrough: ['door'] },
      { part: 'parkingBrakeEqualizer', do: 'Soak the threads with penetrating oil. Hold the flat of the threaded cable end and back off the nut at the rear of the equalizer until the cables are slack.', tools: ['pliers', 'wrench14?'], motion: { kind: 'turn', deg: -360 }, view: { from: [12, 1.6, -13], at: [4.6, 3.1, -16.4] }, seeThrough: ['frameRails'] },
      { part: 'parkingBrakeFrontCable', do: 'Unhook the rear end of the front cable from the connector just ahead of the equalizer. Have a helper work the pedal: the cable should pull and slide freely. The helper must hold the release and lift the pedal by hand now, because the pull from the rear brakes is gone.', tools: ['helper', 'pliers'], stuck: ['Pedal drags: unhook the cable at the pedal as well. Still drags with the release held: it is the pedal assembly. Swings freely: it is the front cable.', 'Pedal and front cable both move freely: the fault is further back, in the rear cables or the rear brakes.'], view: { from: [12, 1.6, -9], at: [4.7, 3.2, -13.5] }, seeThrough: ['frameRails'] },
      { part: 'parkingBrakeLeftCable', do: 'Pull each rear cable by hand. It should slide in its housing and spring back. One that sticks is rusted inside: replace both rear cables.', tools: ['workGloves'], view: { from: [13, 2, -19], at: [4.6, 3.6, -24] } },
    ],
  },

  replaceParkingBrakeCables: {
    name: 'Replace what is seized',
    safety: ['noParkingBrake', 'stands', 'brakeDust', 'airbag'],
    supplies: ['New cables for a 1995 Sonoma 2WD extended cab, matched to the old ones for length and ends', 'Pedal assembly if stiff (used is fine)', 'Penetrating oil', 'Brake cleaner', 'White lithium grease'],
    steps: [
      { part: 'parkingBrakePedal', do: 'For the front cable or the pedal: release the brake and slacken the adjuster under the truck. Take off the panel under the dash, unplug the switch wire and unhook the release cable from the pawl and the bracket. Remove the nut at the top and the two lower bolts.', tools: ['socket13?', 'ratchet', 'extension', 'flashlight'], specs: [['Refit bolts and nut', '18 ft-lb (25 N·m), 1998 S10 2WD manual']], stuck: ['Skip this and the next steps if both are fine.', 'One lower bolt hides behind the pedal arm: press the pedal down to reach it.'], view: { from: [9, 8.5, -13.5], at: [6.5, 6.4, -6.2] }, seeThrough: ['door'] },
      { part: 'parkingBrakeRelease', do: 'For the release handle: its cable is already off the pawl. Free the handle from the corner of the dash and pull the cable out. When you refit it, keep the cable on the inside of the bracket, toward you, and test it before the panel goes back.', tools: ['flashlight'], view: { from: [9, 8.5, -13.5], at: [6.5, 6.4, -6.2] }, seeThrough: ['door'] },
      { part: 'parkingBrakeFrontCable', do: 'Pull the plug on the cable end out of the ratcheting cam. Squeeze the fingers on the ferrule evenly and slide the cable out of its bracket. Push the rubber grommet out of the floor and free the lower end at the frame bracket. Fit the new one the same way, with the flat side of the grommet up.', tools: ['pliers'], stuck: ['A small hose clamp around the fingers squeezes them all at once.'], view: { from: [12, 5.5, -13], at: [6.2, 5.2, -8] }, seeThrough: ['door'] },
      { part: 'wheelRear', do: 'For a rear cable: take off the wheel.', tools: ['socket19?', 'ratchet'], motion: { kind: 'pull', out: [[2.5, 0, 0], [4.5, 0, 0]] }, removes: ['wheelRear'], view: { from: [18, 5.5, -27], at: [7, 3.4, -31.2] } },
      { part: 'rearDrum', do: 'Take off the drum and photograph the springs and shoes. Do one side at a time so the other shows how it goes together. Remove the shoes and unhook the cable from the parking brake lever.', tools: ['pliers', 'glasses', 'gloves'], motion: { kind: 'pull', out: [[1.5, 0, 0], [3, 0, 0]] }, removes: ['rearDrum'], stuck: ['Drum will not come off: the shoes are still applied. Back off the star wheel adjuster.'], view: { from: [15, 5, -27], at: [5.8, 3.4, -31.2] } },
      { part: 'parkingBrakeLeftCable', do: 'Left side: unhook the front end at the connector, squeeze the fingers at the front of the equalizer and at the backing plate, and slide the cable out. Route the new one along the same path.', tools: ['pliers'], view: { from: [13, 2, -19], at: [4.6, 3.6, -24] } },
      { part: 'parkingBrakeRightCable', do: 'Right side: take the adjusting nut all the way off, squeeze the fingers at the bracket, and free the cable from the clip on top of the differential. Then squeeze the fingers at the backing plate and slide it out.', tools: ['pliers', 'wrench14?'], seeThrough: ['bedOuter', 'leerCanopy'], view: { from: [6, 11, -24], at: [0, 4.8, -30.8] } },
      { part: 'rearDrum', do: 'Hook the new cable to the lever, refit the shoes and springs to match your photo, and slide the drum on. It must turn freely.', tools: ['pliers', 'glasses'], motion: { kind: 'fit', out: [[1.5, 0, 0], [3, 0, 0]] }, fits: ['rearDrum'], view: { from: [15, 5, -27], at: [5.8, 3.4, -31.2] } },
      { part: 'wheelRear', do: 'Fit the wheel and snug the lug nuts by hand in a star pattern.', tools: ['socket19?', 'ratchet'], motion: { kind: 'fit', out: [[2.5, 0, 0], [4.5, 0, 0]] }, fits: ['wheelRear'], view: { from: [18, 5.5, -27], at: [7, 3.4, -31.2] } },
    ],
  },

  adjustParkingBrake: {
    name: 'Adjust and test',
    safety: ['noParkingBrake', 'stands'],
    steps: [
      { part: 'parkingBrakePedal', do: 'With the rear still on stands, press the pedal down four clicks.', tools: [], view: { from: [9, 8.5, -13.5], at: [6.5, 5.8, -8.5] }, seeThrough: ['door'] },
      { part: 'parkingBrakeEqualizer', do: 'Hold the flat of the cable end and turn the nut at the rear of the equalizer until you feel a slight drag when you turn the rear wheels.', tools: ['pliers', 'wrench14?'], motion: { kind: 'turn', deg: 360 }, view: { from: [12, 1.6, -13], at: [4.6, 3.1, -16.4] }, seeThrough: ['frameRails'] },
      { part: 'wheelRear', do: 'Release the brake. Both rear wheels must turn without drag. Then count the clicks at the pedal.', tools: ['helper'], specs: [['Pedal travel', '9–13 clicks']], stuck: ['Less than 9 is too tight, more than 13 too loose.'], view: { from: [20, 6, -27], at: [7, 3.4, -31.2] } },
      { part: 'wheelRear', do: 'Lower the truck and torque the lug nuts in a star pattern.', tools: ['jack', 'socket19?', 'torqueFt'], specs: [['Torque', '95 ft-lb (129 N·m)']], view: { from: [20, 6, -27], at: [7, 3.4, -31.2] } },
      { part: 'parkingBrakePedal', do: 'Set the brake on a slight slope with the chocks still in place and your foot ready on the brake pedal. It must hold, spring back when released, and the BRAKE light must go out.', tools: ['chocks2'], view: { from: [9, 8.5, -13.5], at: [6.5, 5.8, -8.5] }, seeThrough: ['door'] },
    ],
  },

  // ---- Hood latch (Haynes 11-5) ----
  serviceHoodLatch: {
    name: 'Test, clean and adjust the latch',
    safety: ['openLatch'],
    supplies: ['Penetrating oil', 'Brake cleaner', 'White lithium grease'],
    steps: [
      { part: 'hoodLatch', do: 'With the hood open, push the latch closed with a screwdriver. Have a helper pull the handle inside. It should snap open by itself.', tools: ['flat', 'helper'], specs: [['Snaps open', 'Latch and cable are fine, so adjust the height'], ['Opens slowly or not at all', 'Clean it, then check the cable']], view: { from: [1, 13.5, 10.5], at: [0.7, 8.7, 6.6] } },
      { part: 'hoodLatch', do: 'Spray the latch with penetrating oil, brush off the rust, and work it until it moves freely. Rinse with brake cleaner, let it dry, and coat the moving parts with white lithium grease.', tools: ['wireBrush', 'rags', 'glasses'], view: { from: [1, 13.5, 10.5], at: [0.7, 8.7, 6.6] } },
      { part: 'hoodReleaseCable', do: 'Watch the cable end at the latch while the helper pulls the handle. Little or no movement means a stretched, frayed or rusted cable, or a loose handle.', tools: ['helper', 'flashlight'], stuck: ['To replace it: tie a string to the latch end, unclip the cable, take off the left kick panel and the two handle bolts, and pull the cable into the cab. The string pulls in the new one.'], view: { from: [5, 15, 10], at: [4.5, 8.8, 4.5] } },
      { part: 'hoodLatch', do: 'If it only sticks with the hood shut, scribe a line around the latch bolts, loosen them, and move the latch up a little. Tighten and try again.', tools: ['socket10?', 'ratchet', 'paintMarker'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Still tight: screw the rubber hood bumpers on the radiator support down a little. The hood must end up flush with the fenders and must not rattle.'], view: { from: [1, 13.5, 10.5], at: [0.7, 8.7, 6.6] } },
      { part: 'hoodLatch', do: 'Pull the handle once more to be sure the latch is open. Then close the hood and open it three times. Check that the safety catch still holds the hood each time.', tools: [], view: { from: [1, 13.5, 10.5], at: [0.7, 8.7, 6.6] } },
    ],
  },

  // ---- EVAP charcoal canister (place: Haynes 24071 ch. 1; steps: owner videos of 2000 and 2003 Sonomas, so check them on the 1995) ----
  replaceEvapCanister: {
    name: 'Check the vapor hoses and replace the charcoal canister',
    safety: ['fuelVapor', 'wheels', 'stands'],
    supplies: ['Charcoal canister that matches the old one in box shape and port sizes (Standard CP1022 is listed for the 1992–95 4.3L; fit not confirmed)', 'Fuel-vapor hose (EVAP or fuel rated, never plain vacuum hose), only if a hose is cracked', 'Penetrating oil'],
    steps: [
      { part: 'fuelTank', do: 'Park outside with the engine cold. Take the fuel cap off to let the pressure out, then put it back on.', tools: [], view: { from: [18, 4.5, -26.2], at: [2.1, 4.2, -22.4] }, seeThrough: ['wheelRear', 'bedOuter'] },
      { part: 'rearAxle', do: 'Chock both front wheels. Loosen the left rear lug nuts a little, jack under the rear axle, and set jack stands under both axle tubes.', tools: ['chocks2', 'jack', 'stands', 'socket19?', 'breakerBar'], specs: [['Rear stand points', 'Rear axle housing tubes (never differential cover)']], view: { from: [17, 4.5, -36.2], at: [0, 3.5, -31.2] }, seeThrough: ['wheelRear'] },
      { part: 'wheelRear', do: 'Take the left rear wheel off for room to reach the tray bolts.', tools: ['socket19?', 'ratchet'], motion: { kind: 'pull', out: [[2, 0, 0], [6, 0, 0]] }, removes: ['wheelRear'], view: { from: [24, 6, -28.2], at: [7, 3.5, -31.2] } },
      { part: 'evapLines', do: 'Look over the hoses before buying a canister. A cracked or loose hose gives the same fuel smell and is a cheaper fix. Charcoal grains in a hose mean the canister has broken inside.', tools: ['flashlight', 'glasses'], view: { from: [1.2, 2.6, -34.8], at: [2.6, 5.0, -30.0] }, seeThrough: ['wheelRear', 'spareTire', 'rearAxle', 'bedOuter'] },
      { part: 'evapCanister', do: 'Put penetrating oil on the two tray bolts that go through the frame rail on the tire side. Give it time to soak. Never use a torch here, because the fuel tank is right beside it.', tools: ['wireBrush', 'rags', 'glasses'], view: { from: [14, 6.5, -27.7], at: [2.9, 5.0, -29.4] }, seeThrough: ['wheelRear', 'bedOuter', 'frameRails'] },
      { part: 'evapCanister', do: 'Mark which hose goes on which port. Undo the two tray bolts and free the bracket at the front of the canister. Wiggle the canister down until you can reach the hoses.', tools: ['tape', 'paintMarker', 'socket13?', 'ratchet', 'extension'], specs: [['Tray bolts', '13 mm on a 2003 Sonoma. Check on this truck']], stuck: ['If a bolt will not move, oil it again and work it back and forth. Cutting or heating it here can light fuel vapor.'], view: { from: [14, 6.5, -27.7], at: [2.9, 5.0, -29.4] }, seeThrough: ['wheelRear', 'bedOuter', 'frameRails'] },
      { part: 'evapCanister', do: 'Twist each hose loose, then pull the three hoses off and lower the canister out. Old plastic ports break easily.', tools: ['pliers', 'workGloves'], motion: { kind: 'pull', out: [[-0.2, -0.5, 0], [-0.2, -3.2, 0.3]] }, removes: ['evapCanister'], view: { from: [1.0, 1.6, -25.0], at: [2.6, 4.9, -29.6] }, seeThrough: ['wheelRear', 'bedOuter', 'fuelTank', 'rearAxle'] },
      { part: 'evapLines', do: 'If charcoal got out, unhook the purge pipe at the solenoid on the engine too, and blow it clear with low-pressure air toward the back. Otherwise the grains can block the new solenoid.', tools: ['glasses'], view: { from: [1.2, 2.6, -34.8], at: [2.6, 5.0, -30.0] }, seeThrough: ['wheelRear', 'spareTire', 'rearAxle', 'bedOuter'] },
      { part: 'evapCanister', do: 'Compare the new canister with the old one. Push the three hoses onto the same ports, lift the canister into place, and tighten the tray bolts and front bracket.', tools: ['socket13?', 'ratchet', 'extension'], specs: [['Torque', 'No value found. Snug, by hand']], motion: { kind: 'fit', out: [[-0.2, -0.5, 0], [-0.2, -3.2, 0.3]] }, fits: ['evapCanister'], view: { from: [1.0, 1.6, -25.0], at: [2.6, 4.9, -29.6] }, seeThrough: ['wheelRear', 'bedOuter', 'fuelTank', 'rearAxle'] },
      { part: 'wheelRear', do: 'Put the wheel back on and snug the lug nuts in a star pattern.', tools: ['socket19?', 'ratchet'], motion: { kind: 'fit', out: [[2, 0, 0], [6, 0, 0]] }, fits: ['wheelRear'], view: { from: [24, 6, -28.2], at: [7, 3.5, -31.2] } },
      { part: 'rearAxle', do: 'Lift the axle a little, remove the stands and lower the truck. Torque the lug nuts in a star pattern, then remove the chocks. Start the engine and check that the fuel smell is gone.', tools: ['jack', 'stands', 'torqueFt', 'socket19?', 'chocks2', 'key'], specs: [['Lug nuts', '95 ft-lb (129 N·m)']], view: { from: [17, 4.5, -36.2], at: [0, 3.5, -31.2] }, seeThrough: ['wheelRear'] },
    ],
  },

  // ---- Spare tire winch (GMC Sonoma owner's manual 1997, pages 5-25, 5-26 and 5-33; winch bolts from a video of a 2002-03 truck) ----
  lowerSpareTire: {
    name: 'Lower the spare tire',
    safety: ['spareCable'],
    steps: [
      { part: 'spareHoist', do: 'Keep all four wheels on the ground, never on a jack. Spray penetrating oil on the winch and down the guide tube if it has not been used in years.', tools: [], view: { from: [6.5, 1.6, -46.2], at: [0, 3.9, -37.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'bumperRear', do: 'Put the chisel end of the wheel wrench through the hole in the rear bumper, at an angle, until it catches in the winch shaft.', tools: ['wheelWrench'], specs: [['Hole', 'A little left of the middle, seen on the truck']], view: { from: [7, 7.0, -51.7], at: [1.0, 4.6, -41.7] } },
      { part: 'spareTire', do: 'Turn the wrench counterclockwise. The winch lets the cable out and the tire comes down flat. Keep turning until the cable hangs loose.', tools: ['wheelWrench'], stuck: ['More oil, then work it a little both ways. If the wrench turns but the tire stays up, the cable or winch is seized: put a jack under the tire before you touch the cable.'], pose: [{ parts: ['spareTire', 'spareCable'], move: [0, -2.5, 0] }, { parts: ['spareCableSlack'], move: [0, -1.25, 0] }], view: { from: [13, 4.5, -51.7], at: [0, 2.6, -36.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareCable', do: 'Tilt the winged retainer at the end of the cable and push it up through the hole in the wheel.', tools: ['workGloves'], pose: [{ parts: ['spareCable'], move: [0, -0.5, 0] }, { parts: ['spareCableSlack'], move: [0, -0.25, 0] }], view: { from: [13, 4.5, -51.7], at: [0, 2.6, -36.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Pull the tire out from under the bumper. Wind the cable back up before you drive.', tools: ['workGloves'], pose: [{ parts: ['spareTire'], move: [0, -2.5, -10] }], view: { from: [14, 7, -55.7], at: [0, 2.6, -42.7] } },
    ],
  },
  raiseSpareTire: {
    name: 'Raise the spare tire',
    safety: ['spareCable'],
    steps: [
      { part: 'spareTire', do: 'Lay the tire flat behind the truck with the valve stem down and toward the rear, and slide it under. Do not hang an aluminum wheel on this winch, because it can damage the wheel.', tools: ['workGloves'], pose: [{ parts: ['spareTire'], move: [0, -2.5, 0] }], view: { from: [14, 7, -55.7], at: [0, 2.6, -42.7] } },
      { part: 'spareCable', do: 'Tilt the retainer, feed it down through the hole in the wheel, and let it sit flat under the wheel with the spring below it.', tools: ['workGloves'], pose: [{ parts: ['spareCable'], move: [0, -2.5, 0] }, { parts: ['spareCableSlack'], move: [0, -1.25, 0] }], view: { from: [13, 4.5, -51.7], at: [0, 2.6, -36.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Turn the wheel wrench clockwise until the tire is up against the underside. Two clicks tell you that it is tight.', tools: ['wheelWrench'], pose: [{ parts: ['spareTire', 'spareCable', 'spareCableSlack'], move: [0, 0, 0] }], view: { from: [13, 4.5, -51.7], at: [0, 2.6, -36.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
      { part: 'spareTire', do: 'Push and pull on the tire. If it moves, wind it up again.', tools: [], view: { from: [6.5, 1.6, -46.2], at: [0, 3.9, -37.1] }, seeThrough: ['bedOuter', 'bumperRear', 'tailgate', 'frameRails'] },
    ],
  },
  ...shopProcedures(-31.2),
};
