// Reusable maintenance and repair procedures for the 2015 Toyota Yaris L 5-Door (XP130, 1NZ-FE, U340E).
// Values first came from a 2007 Yaris manual. See car-src/toyota-yaris-2015/README.md for those checked against 2015 sources.
export default {
  liftRear: {
    name: 'Lift and support the rear',
    safety: ['wheels', 'stands'],
    steps: [
      {
        part: 'wheelFront',
        area: 'car',
        do: 'Park on flat level ground, shift to Park (or 1st), release the parking brake if pulling rear drums, and wedge wheel chocks tightly ahead of and behind both front tires.',
        tools: ['chocks2'],
      },
      {
        part: 'wheelRear',
        area: 'rear',
        do: 'While the rear tires are still on the ground, crack the four 21 mm lug nuts a quarter turn counterclockwise.',
        tools: ['socket21', 'breakerBar'],
      },
      {
        part: 'unibodyFloor',
        area: 'rear',
        do: 'Place the floor jack under the rear jack point: the raised spot at the lower rear edge of the body, just off center. Lift slowly. Never place the jack under the rear axle beam, neither its middle nor its ends.',
        tools: ['jack'],
      },
      {
        part: 'unibodyFloor',
        area: 'rear',
        do: 'Place jack stands under both rear pinch-weld support points, just ahead of the rear wheels, and lower the car onto them. Give it a firm shove to verify that it is solid.',
        tools: ['stands'],
      },
    ],
  },

  liftFront: {
    name: 'Lift and support the front',
    safety: ['wheels', 'stands'],
    steps: [
      {
        part: 'wheelRear',
        area: 'car',
        do: 'Park on flat level ground, set the parking brake firmly, and chock both rear tires.',
        tools: ['chocks2'],
      },
      {
        part: 'wheelFront',
        area: 'car',
        do: 'Crack the four 21 mm front lug nuts a quarter turn counterclockwise while the tires sit on the ground.',
        tools: ['socket21', 'breakerBar'],
      },
      {
        part: 'unibodyFloor',
        area: 'under',
        do: 'Jack under the center front subframe jacking pad and lower onto jack stands placed under both reinforced front pinch-weld notches. Push the fender gently to confirm it is steady.',
        tools: ['jack', 'stands'],
      },
    ],
  },

  disconnectBattery90s: {
    name: 'Disconnect negative battery and wait 90+ seconds (SRS rule)',
    safety: ['batteryShort', 'airbag90s'],
    steps: [
      {
        part: 'batteryNegCable',
        area: 'bay',
        motion: { kind: 'turn', dir: -1 },
        do: 'Point the front wheels straight ahead, turn the ignition OFF, loosen the 10 mm negative terminal nut, lift the negative cable off the battery post, and tuck it away so it cannot spring back.',
        tools: ['wrench10'],
      },
      {
        part: 'srsCenterSensor',
        area: 'cabin',
        do: 'Wait at least 90 full seconds (time it on your phone) before touching any yellow SRS connector or airbag so the Center SRS Sensor backup capacitor fully discharges.',
        tools: ['phone'],
      },
    ],
  },

  reconnectBattery: {
    name: 'Reconnect negative battery cable',
    safety: ['batteryShort'],
    steps: [
      {
        part: 'batteryNegCable',
        area: 'bay',
        motion: { kind: 'turn', dir: 1 },
        do: 'Seat the negative cable clamp fully onto the negative battery post and torque the 10 mm terminal nut.',
        tools: ['socket10', 'torqueIn'],
        specs: [['Torque', '48 in-lb (5.4 N·m)']],
      },
    ],
  },

  rearBrakeShoes: {
    name: 'Inspect and replace rear drum brake shoes (200 mm drum)',
    safety: ['brakeDust', 'usedOil'],
    steps: [
      {
        part: 'wheelRear',
        area: 'rear',
        motion: { kind: 'turn', dir: -1 },
        do: 'Remove the four lug nuts and lift off the rear wheel. Do ONLY ONE side at a time so the assembled opposite side stays as your spring-routing reference.',
        tools: ['socket21', 'ratchet'],
      },
      {
        part: 'rearDrum',
        area: 'rear',
        motion: { kind: 'pull', dir: [1, 0, 0], dist: 1.8 },
        do: 'Confirm the parking brake lever is fully down, then pull the rear brake drum straight off the hub. If rusted onto the hub lip, thread two M8 x 1.25 jack bolts evenly into the drum face holes (or tap around the outer hat).',
        tools: ['gloves', 'glasses', 'flashlight'],
      },
      {
        part: 'rearBrakeShoes',
        area: 'rear',
        do: 'Place a drain pan underneath and wash all brake dust off the shoes and backing plate with brake cleaner — never blow dust with compressed air. Take 4 sharp close-up photos of every spring, strut, and adjuster orientation before touching a spring.',
        tools: ['drainPan', 'phone', 'rags'],
      },
      {
        part: 'rearBrakeShoes',
        area: 'rear',
        do: 'Measure shoe lining thickness with a ruler/caliper (4.0 mm standard, 1.0 mm minimum — right rear was already at 2 mm at 114k) and measure drum inside diameter (200.0 mm standard, 201.0 mm maximum). Check the wheel cylinder rubber boots for any wet brake fluid seepage.',
        tools: ['caliper', 'ruler', 'flashlight'],
        specs: [
          ['Shoe lining standard / min', '4.0 mm / 1.0 mm'],
          ['Drum ID standard / max', '200.0 mm / 201.0 mm'],
        ],
      },
      {
        part: 'rearWheelCylinder',
        area: 'rear',
        do: 'If the wheel cylinder boots are leaking, plan to replace the wheel cylinder (mounting bolts 87 in-lb (9.8 N·m), brake line flare nut 11 ft-lb (15 N·m)) and bleed the rear brakes afterward. If dry, leave the hydraulic line sealed.',
        tools: ['flashlight'],
      },
      {
        part: 'rearBrakeShoes',
        area: 'rear',
        motion: { kind: 'pull', dir: [1, 0, 0], dist: 1.0 },
        do: 'Unhook the upper and lower return springs, remove the hold-down spring cups and pins, detach the parking brake cable lever from the trailing shoe, and lift off the worn shoes and star-wheel adjuster.',
        tools: ['drumSpringTool', 'needlePliers', 'flat'],
      },
      {
        part: 'rearBrakeShoes',
        area: 'rear',
        do: 'Wire-brush the 6 shoe contact pads on the backing plate clean, dab a tiny smear of high-temp brake grease on each pad, clean and lubricate the star-wheel adjuster threads, and transfer the parking brake lever to the new trailing shoe.',
        tools: ['wireBrush', 'rags'],
      },
      {
        part: 'rearBrakeShoes',
        area: 'rear',
        motion: { kind: 'pull', dir: [-1, 0, 0], dist: 1.0 },
        do: 'Install the new leading and trailing shoes, hold-down pins/cups, star-wheel adjuster, and upper/lower return springs matching your photos and the untouched opposite side.',
        tools: ['drumSpringTool', 'needlePliers', 'phone'],
      },
      {
        part: 'rearDrum',
        area: 'rear',
        motion: { kind: 'pull', dir: [-1, 0, 0], dist: 1.8 },
        do: 'Click the star-wheel adjuster out with a flat screwdriver until the drum slides on smoothly with just a faint whisper of shoe drag (~0.6 mm clearance), then slide the cleaned drum fully onto the hub.',
        tools: ['flat', 'rags'],
      },
      {
        part: 'wheelRear',
        area: 'rear',
        motion: { kind: 'turn', dir: 1 },
        do: 'Mount the rear wheel, hand-thread all four lug nuts, lower the Yaris onto the ground, and torque the lug nuts in a criss-cross pattern. Pump the brake pedal until firm and test parking brake clicks (6–9 clicks) before driving.',
        tools: ['socket21', 'torqueFt'],
        specs: [['Torque', '76 ft-lb (103 N·m)']],
      },
    ],
  },

  driverAirbagInstall: {
    name: 'Verify and install matching OEM Toyota driver airbag (45130-)',
    safety: ['airbagStop', 'airbag90s', 'airbagFaceUp'],
    steps: [
      {
        part: 'driverAirbag',
        area: 'cabin',
        do: 'Before installing, inspect the replacement used OEM Toyota airbag (45130- family) face-up on a bench: confirm the mounting tabs, outer contour match the upgraded LE button wheel, and the yellow squib connector(s) match the spiral cable plugs with zero bent pins or recall/crash damage.',
        tools: ['flashlight', 'glasses'],
      },
      {
        part: 'steeringWheel',
        area: 'cabin',
        do: 'Look at how the airbag mounts to this steering wheel. The 2015 L hatchback wheel holds it with three spring clips and no screws. If this wheel is different, stop and have a dealer identify it.',
        tools: ['flashlight'],
      },
      {
        part: 'spiralCable',
        area: 'cabin',
        do: 'Confirm the front wheels are dead straight and the spiral cable (clockspring) alignment marks are centered. If the steering wheel itself was removed, align your paint mark on the shaft splines and torque the 19 mm center lock nut.',
        tools: ['paintMarker', 'socket19', 'torqueFt'],
        specs: [['Torque', '37 ft-lb (50 N·m)']],
      },
      {
        part: 'wireSrsAirbag',
        area: 'cabin',
        do: 'Stand to the side of the steering wheel (never lean your face directly over the horn pad). Plug the horn wire and yellow SRS squib connector(s) firmly into the back of the driver airbag until the yellow secondary lock clips snap flush.',
        tools: [],
      },
      {
        part: 'driverAirbag',
        area: 'cabin',
        do: 'Check that no wires are pinched, line the three pins up with the three spring clips, and press the airbag in by hand until all three lock. Pull on it to confirm that it is held.',
        tools: [],
        specs: [['Mounting', 'Three spring clips, no screws', 'check']],
      },
      {
        part: 'dashboard',
        area: 'cabin',
        do: 'After reconnecting the negative battery cable, sit outside the cabin reaching in from the side, turn the key ON (engine off), and verify the red SRS airbag indicator lamp lights for ~6 seconds and then turns OFF cleanly. Test the horn and LE steering wheel buttons.',
        tools: ['key'],
      },
    ],
  },

  brakeFluidFlush: {
    name: 'Flush brake fluid with fresh DOT 3 (all 4 corners)',
    safety: ['usedOil', 'brakeDust'],
    steps: [
      {
        part: 'brakeMaster',
        area: 'bay',
        do: 'Wipe the master cylinder cap clean, remove it, and top the reservoir to MAX with fresh sealed DOT 3 brake fluid. Never let the reservoir drop below MIN during bleeding or air will enter the ABS actuator.',
        tools: ['rags', 'gloves', 'glasses'],
      },
      {
        part: 'rearWheelCylinder',
        area: 'rear',
        do: 'Start at the corner farthest from the master cylinder (right rear -> left rear -> right front -> left front). Fit the bleeder wrench and clear hose running into a clear bottle with a little DOT 3 at the bottom.',
        tools: ['bleederWrench', 'bleederHose', 'bleederBottle'],
      },
      {
        part: 'frontCaliper',
        area: 'under',
        do: 'Have a helper slowly pump the pedal 3 times and hold steady pressure while you crack the bleeder open 1/4 turn, watch dark fluid push out, and close the bleeder BEFORE the helper releases the pedal. Repeat until crystal-clear bubble-free DOT 3 flows at each corner, topping up the reservoir after every 4–5 pumps.',
        tools: ['bleederWrench', 'helper', 'flashlight'],
      },
      {
        part: 'frontCaliper',
        area: 'under',
        do: 'Torque the front and rear bleeder plugs to their own values, wipe any spilled brake fluid immediately with damp rags, replace the rubber dust caps, and verify a rock-solid brake pedal before driving.',
        tools: ['bleederWrench', 'torqueIn', 'rags'],
        specs: [
          ['Torque', '73 in-lb (8.3 N·m)'],
          ['Rear drum bleeder torque', '75 in-lb (8.5 N·m)'],
        ],
      },
    ],
  },

  sparkPlugsAndFilters: {
    name: 'Replace 1NZ-FE iridium spark plugs, engine filter and cabin filter',
    steps: [
      {
        part: 'engineAirFilter',
        area: 'bay',
        motion: { kind: 'lift', dist: 1.0 },
        do: 'Unclip the engine air cleaner cover, lift out the old filter, wipe dust from the lower box, drop in a fresh OEM-spec filter seated flat in the seal, and snap the clips shut by hand.',
        tools: ['rags'],
      },
      {
        part: 'ignitionCoils',
        area: 'bay',
        motion: { kind: 'turn', dir: -1 },
        do: 'On a cool engine, unplug the four ignition coil connectors, remove the four 10 mm hold-down bolts, and pull all four coil-on-plug units straight up, laying them in cylinder order 1–4.',
        tools: ['socket10', 'ratchet', 'extension'],
      },
      {
        part: 'sparkPlugs',
        area: 'bay',
        motion: { kind: 'turn', dir: -1 },
        do: 'Unscrew all four old spark plugs with a 5/8 in magnetic/rubber spark plug socket and extension. Inspect the tips for oil fouling or heavy erosion.',
        tools: ['sparkSocket', 'ratchet', 'extension'],
      },
      {
        part: 'sparkPlugs',
        area: 'bay',
        motion: { kind: 'turn', dir: 1 },
        do: 'Verify the new iridium plugs are DENSO SK16R11 or NGK IFR5A11 and gently check gap without prying on the fragile iridium tip (0.039–0.043 in). Thread each plug all the way in by hand first, then torque cleanly.',
        tools: ['sparkSocket', 'extension', 'torqueFt', 'feeler'],
        specs: [
          ['Torque', '13 ft-lb (18 N·m)'],
          ['New gap', '0.039–0.043 in (1.0–1.1 mm)'],
        ],
      },
      {
        part: 'ignitionCoils',
        area: 'bay',
        motion: { kind: 'turn', dir: 1 },
        do: 'Push each ignition coil squarely back onto its spark plug, torque the four 10 mm hold-down bolts, and click every connector shut until it locks.',
        tools: ['socket10', 'torqueIn'],
        specs: [['Torque', '80 in-lb (9.0 N·m)']],
      },
      {
        part: 'cabinAirFilter',
        area: 'cabin',
        motion: { kind: 'pull', dir: [0, 0, -1], dist: 1.2 },
        do: 'Open the passenger glove box, unhook the right-side damper arm, squeeze both glove box sides inward to drop it down, unclip the white HVAC filter door, slide out the clogged cabin filter, and insert the new filter with the UP / airflow arrow matching the housing by hand.',
        tools: ['flashlight'],
      },
    ],
  },

  oilChange1nzfe: {
    name: 'Drain and refill 1NZ-FE engine oil (5W-30) and filter',
    safety: ['hotOil', 'usedOil', 'running'],
    steps: [
      {
        part: 'oilFillCap',
        area: 'bay',
        motion: { kind: 'turn', dir: -1 },
        do: 'Open the hood and unscrew the oil filler cap so the crankcase vents smoothly while draining by hand.',
        tools: [],
      },
      {
        part: 'oilDrainPlug',
        area: 'under',
        motion: { kind: 'turn', dir: -1 },
        do: 'Position a drain pan under the oil pan, remove the 14 mm drain plug and old crush washer, and let the warm oil drain completely.',
        tools: ['socket14', 'ratchet', 'drainPan', 'gloves', 'glasses'],
      },
      {
        part: 'oilFilter',
        area: 'under',
        motion: { kind: 'turn', dir: -1 },
        do: 'Slide the drain pan under the front spin-on oil filter, unscrew the old filter, and verify the old black rubber O-ring came off with the filter and is not stuck to the engine block.',
        tools: ['filterWrench', 'rags'],
      },
      {
        part: 'oilFilter',
        area: 'under',
        motion: { kind: 'turn', dir: 1 },
        do: 'Wipe the filter boss clean, coat the new filter gasket with fresh 5W-30 oil, spin it on until the gasket seats, then tighten 3/4 turn (or torque with cap wrench).',
        tools: ['filterWrench', 'torqueFt'],
        specs: [['Torque', '10 ft-lb (13 N·m)']],
      },
      {
        part: 'oilDrainPlug',
        area: 'under',
        motion: { kind: 'turn', dir: 1 },
        do: 'Install a new crush washer on the drain plug, thread it in by hand, and torque to factory spec.',
        tools: ['socket14', 'torqueFt', 'rags'],
        specs: [['Torque', '28 ft-lb (38 N·m)']],
      },
      {
        part: 'oilFillCap',
        area: 'bay',
        motion: { kind: 'turn', dir: 1 },
        do: 'Pour 3.5 qt of SAE 5W-30 oil through a clean funnel, screw the oil filler cap back on by hand, lower the car to level ground, start the engine for 30 seconds while checking underneath for drips, shut off, wait 5 minutes, and top up via the yellow dipstick to the upper dot (~3.9 qt total).',
        tools: ['funnel', 'key', 'rags'],
        specs: [['Oil grade & fill', 'SAE 5W-30, ~3.9 qt with filter']],
      },
    ],
  },

  transFluidDrainFill: {
    name: 'U340E automatic transaxle drain & fill (Toyota Genuine ATF WS)',
    safety: ['hotOil', 'usedOil', 'running'],
    steps: [
      {
        part: 'transDipstick',
        area: 'bay',
        do: 'First confirm your Yaris has the U340E automatic transaxle (red-handled ATF dipstick on the driver side of the engine bay) and buy Toyota Genuine ATF WS only — never Dexron or universal fluid.',
        tools: ['flashlight'],
      },
      {
        part: 'transDrainPlug',
        area: 'under',
        motion: { kind: 'turn', dir: -1 },
        do: 'With the car level and supported on stands, place a clean graduated drain pan under the U340E transaxle sump and remove the 6 mm hex drain plug. Measure the exact volume that drains (typically ~2.5–3.0 qt).',
        tools: ['hex6', 'ratchet', 'drainPan', 'gloves', 'glasses'],
      },
      {
        part: 'transDrainPlug',
        area: 'under',
        motion: { kind: 'turn', dir: 1 },
        do: 'Fit a fresh drain plug crush gasket, thread the 6 mm hex plug in carefully by hand, and torque to factory specification.',
        tools: ['hex6', 'torqueFt', 'rags'],
        specs: [['Torque', '36 ft-lb (49 N·m)']],
      },
      {
        part: 'transDipstick',
        area: 'bay',
        do: 'Refill through the transaxle dipstick tube with a clean narrow funnel using the exact measured amount of Toyota Genuine ATF WS. Start the engine, cycle P-R-N-D-3-2-L pausing 2 seconds per gear, warm to operating temperature, and verify fluid sits inside the HOT crosshatch while idling in Park.',
        tools: ['funnel', 'key', 'rags'],
      },
    ],
  },

  frontStrutsRearShocks: {
    name: 'Replace front MacPherson struts and rear shocks (lift-prep ready)',
    safety: ['stands'],
    steps: [
      {
        part: 'wheelFront',
        area: 'car',
        motion: { kind: 'turn', dir: -1 },
        do: 'Remove the front wheel and mark the camber orientation of the lower strut-to-knuckle flange with a paint marker before loosening any bolt.',
        tools: ['socket21', 'ratchet', 'paintMarker'],
      },
      {
        part: 'frontStrut',
        area: 'under',
        motion: { kind: 'turn', dir: -1 },
        do: 'Unbolt the 12 mm brake hose / ABS wire bracket from the strut body, disconnect the 17 mm sway bar end link from the strut tab, remove the two 19 mm strut-to-knuckle bolts, then unbolt the three 14 mm upper mount nuts under the cowl to drop the complete strut assembly out.',
        tools: ['socket12', 'socket14', 'socket17', 'socket19', 'breakerBar', 'ratchet'],
      },
      {
        part: 'frontStrut',
        area: 'under',
        motion: { kind: 'turn', dir: 1 },
        do: 'Install the new pre-assembled quick-strut (or strut + lift spacer if lifting), start the three 14 mm top nuts, then torque the upper mount nuts, strut-to-knuckle bolts, sway bar link nut, and brake hose bracket bolt.',
        tools: ['socket12', 'socket14', 'socket17', 'socket19', 'torqueFt'],
        specs: [
          ['Torque', '121 ft-lb (164 N·m)'],
          ['Top mount / sway link / brake bracket', '41 ft-lb (55 N·m) / 55 ft-lb (74 N·m) / 21.4 ft-lb (29 N·m)'],
        ],
      },
      {
        part: 'rearShock',
        area: 'rear',
        motion: { kind: 'turn', dir: 1 },
        do: 'At the rear, with the car resting on its stands, hold the torsion beam up lightly with the floor jack so the shock is not loaded. Never lift the car by the beam. Then remove the upper stem nut (inside trunk side trim) and 17 mm lower axle bolt, install the new rear shock, and torque lower and upper fasteners. Book a front-end alignment after strut replacement.',
        tools: ['jack', 'socket14', 'socket17', 'torqueFt'],
        specs: [
          ['Torque', '36 ft-lb (49 N·m)'],
          ['Upper stem nut', '18.5 ft-lb (25 N·m)'],
        ],
      },
    ],
  },
};
