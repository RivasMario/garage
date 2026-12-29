// Goes into data/procedures.js. Brake fluid job.
// Places move with the parts: `tank` with the brake master cylinder, `front` and `rear` with the wheels, in app units (1 = 10 cm).
// Set for booster axis x 41.8, front wheel center y 17.7, rear y 244.2, z -45.3 cm.
const brakeShift = { tank: [0.188, 0.34, 0.56], front: [0, 0.07, 0.19], rear: [0, 0.07, 0.19] };
const brakeAt = (k, v) => v.map((n, i) => +(n + brakeShift[k][i]).toFixed(4)), brakeLook = (k, from, at) => ({ from: brakeAt(k, from), at: brakeAt(k, at) });
const brakeTank = brakeLook('tank', [3.25, 2.7, -2.75], [3.97, -0.55, -4.5]), brakeCover = ['strutBar', 'boosterHose', 'boosterPipe'];
const brakeFluid = ['Fluid', 'DOT 3 (SAE J1703, FMVSS 116)'], brakeNever = ['Never', 'DOT 5, it is silicone'];
const brakeSeat = { from: [4.0, -2.0, -11.6], at: [4.0, -2.8, -6.9] }, brakePedal = deg => ({ parts: ['pedalBrake'], pivot: [4.18, -1.335, -6.767], axis: [1, 0, 0], deg });
const brakeCorner = {
  front: { hose: [5.53, -5.14, -4.14], wide: brakeLook('front', [9.6, -2.4, -7.6], [6.0, -5.3, -3.2]), near: brakeLook('front', [7.0, -2.4, -3.2], [6.27, -4.0, -2.95]),
    pivot: brakeAt('front', [6.2893, -4.0085, -2.9176]), axis: [-0.284, 0.9165, 0.2818], faint: ['innerFenderLeft', 'innerFenderRight', 'strutTowerLeft', 'strutTowerRight', 'frameRailLeft', 'frameRailRight', 'body', 'frontPillarLeft', 'frontPillarRight', 'frontUpperArm', 'frontShock', 'frontSpring', 'frontShockBoot'] },
  rear: { hose: [5.54, -5.18, -22.57], wide: brakeLook('rear', [9.6, -2.4, -18.6], [6.0, -5.3, -23.2]), near: brakeLook('rear', [6.2, -2.3, -21.95], [6.38, -4.08, -23.5]),
    pivot: brakeAt('rear', [6.4392, -4.1459, -23.5267]), axis: [-0.241, 0.946, -0.216], faint: ['rearUpperArm', 'rearShock', 'rearSpring', 'rearShockBoot'] },
};
const brakeTorque = ['Torque', '53–78 in-lb (5.9–8.8 N·m)'];
// `hose` is where the label points at the bleed hose.
// One wheel, from the rubber cap off to the rubber cap on. The wrench has room to swing one way only, so on the passenger's side it starts at the other end.
function bleedWheel(end, side) {
  const c = brakeCorner[end], who = `${side === 'driver' ? 'driver’s' : 'passenger’s'} ${end}`, E = end === 'front' ? 'Front' : 'Rear', id = s => end + s, kit = s => 'bleed' + s + E;
  const turn = open => ({ parts: [kit('Wrench'), id('Bleeder')], pivot: c.pivot, axis: c.axis, deg: (side === 'driver') === open ? 60 : 0 });
  const near = { side, view: c.near, seeThrough: c.faint }, wide = { ...near, view: c.wide };
  return {
    name: `Bleed the ${who} brake`, safety: ['brakeFluidSkin', 'brakeRunDry'],
    steps: [
      { part: id('BleederCap'), do: 'Pull the rubber cap off the bleeder screw.', specs: [['Wheel', `${who[0].toUpperCase()}${who.slice(1)}`], ['Where', 'Top of the caliper, facing the middle of the car']],
        stuck: ['Brush dirt off the screw first.'], ...near, motion: { kind: 'pull', out: [c.axis.map(n => n * 0.15), c.axis.map(n => n * 0.45)] }, removes: [id('BleederCap')], was: { rearBleederCap: [6.41, -3.96, -23.37], frontBleederCap: [6.27, -3.86, -2.71] } },
      { part: kit('Hose'), with: [kit('Bottle')], do: 'Put the wrench on the bleeder screw. Push the hose onto its tip and the other end into the bottle.', tools: ['bleederWrench?', 'bleederHose', 'bleederBottle'], specs: [['Hose end', 'Below the fluid in the bottle']],
        stuck: ['Pour about an inch of new brake fluid into the bottle first.', 'The hose must sit tight. If it slips off, use a thinner one.'], ...wide, label: c.hose, fits: [kit('Hose'), kit('Bottle'), kit('Wrench')], pose: turn(false), was: { bleedHoseRear: [5.96, -5.23, -22.99], bleedHoseFront: [5.89, -5.13, -3.42] } },
      { part: id('Bleeder'), with: [kit('Wrench')], do: 'Have the helper press the brake pedal a few times and hold it down. Then open the bleeder screw.', tools: ['helper', 'bleederWrench?'], specs: [['Open', 'About a quarter turn', 'check'], ['Turn', 'Counterclockwise']],
        stuck: ['The pedal sinks when the screw opens. The helper keeps pressing.', 'If the screw won’t turn, stop before it snaps. Use penetrating oil and wait.'], ...near, pose: turn(true), was: { rearBleeder: [6.44, -4.09, -23.33], frontBleeder: [6.3, -3.95, -2.74] } },
      { part: id('Bleeder'), with: [kit('Wrench')], do: 'Close the bleeder screw. Only then may the helper let go of the pedal.', tools: ['helper', 'bleederWrench?'], specs: [['Turn', 'Clockwise'], ['Helper', 'Waits for your “closed”']],
        stuck: ['If the pedal comes up while the screw is open, air gets in. Keep bleeding until no bubbles come out.'], ...near, pose: turn(false), was: { rearBleeder: [6.44, -4.09, -23.33], frontBleeder: [6.3, -3.95, -2.74] } },
      { part: kit('Hose'), with: [kit('Bottle')], do: 'Repeat the last two steps until the fluid is clean and has no bubbles.', tools: ['helper', 'bleederWrench?'], specs: [['Reservoir', 'Keep it about 3/4 full'], ['Check it', 'After every 5 presses']],
        stuck: ['The rear brakes take the most fluid because their pipe is the longest.', 'If bubbles never stop, check that the hose sits tight on the screw.', 'Empty the bottle before the fluid reaches the neck.'], ...wide, label: c.hose, was: { bleedHoseRear: [5.96, -5.23, -22.99], bleedHoseFront: [5.89, -5.13, -3.42] } },
      { part: kit('Hose'), with: [kit('Bottle')], do: 'Pull the hose off the bleeder screw.', tools: ['rags'], specs: [['Drips', 'Catch them with a rag']], stuck: ['Hold the hose end up so it doesn’t drip on the disc or the pads.'], ...wide, label: c.hose, removes: [kit('Hose'), kit('Bottle')], was: { bleedHoseRear: [5.96, -5.23, -22.99], bleedHoseFront: [5.89, -5.13, -3.42] } },
      { part: id('Bleeder'), with: [kit('Wrench')], do: 'Tighten the bleeder screw.', tools: ['bleederWrench?', 'torqueIn'], specs: [brakeTorque], stuck: ['This is little force. Too much breaks the screw off in the caliper.', 'With a crowfoot wrench, set it at a right angle to the torque wrench.'], ...near, was: { rearBleeder: [6.44, -4.09, -23.33], frontBleeder: [6.3, -3.95, -2.74] } },
      { part: id('BleederCap'), do: 'Wipe the caliper dry and push the rubber cap on.', tools: ['rags'], stuck: ['If fluid got on the disc or the pads, clean the disc with brake cleaner. Soaked pads have to be replaced.'], ...near,
        fits: [id('BleederCap')], removes: [kit('Wrench')], motion: { kind: 'fit', out: [c.axis.map(n => n * 0.15), c.axis.map(n => n * 0.45)] }, was: { rearBleederCap: [6.41, -3.96, -23.37], frontBleederCap: [6.27, -3.86, -2.71] } },
    ],
  };
}
const brakeWheel = E => ['wheel' + E, 'tire' + E, 'valve' + E, 'wheelCap' + E], brakeLug = [['Quantity', '4 per wheel']], brakeLugTorque = ['Torque', '66–86 ft-lb (89–117 N·m)'];
const brakeSide = { Front: brakeLook('front', [17.5, -2.6, 3.2], [7.3, -4.6, -1.96]), Rear: brakeLook('rear', [17.5, -2.6, -19.6], [7.4, -4.6, -24.61]) }, away = [[0.8, 0, 0], [2.6, 0, 0]];
// `both...` are the same parts on both sides of the car
const bothNuts = E => 'bothLugNuts' + E, bothWheels = E => 'bothWheels' + E;

export default {
  loosenLugNuts: {
    name: 'Loosen the lug nuts',
    steps: [
      { part: 'lugNutsFront', do: 'Set the parking brake. Loosen the lug nuts of both front wheels.', tools: ['socket21?', 'breakerBar'], specs: [...brakeLug, ['Turn', 'Half a turn counterclockwise']], side: 'driver', view: brakeSide.Front,
        stuck: ['Leave the nuts on. They come off once the car is on stands.', 'If a nut needs a key, it is a wheel lock. Loosen it first.'], was: { lugNutsFront: [7.74, -4.53, -1.77] } },
      { part: 'lugNutsRear', do: 'Loosen the lug nuts of both rear wheels.', tools: ['socket21?', 'breakerBar'], specs: [...brakeLug, ['Turn', 'Half a turn counterclockwise']], side: 'driver', view: brakeSide.Rear,
        stuck: ['Stand clear of the bar. A tight nut lets go suddenly.'], was: { lugNutsRear: [7.87, -4.53, -24.42] } },
    ],
  },
  removeWheels: {
    name: 'Remove the wheels', safety: ['stands'],
    steps: ['Front', 'Rear'].flatMap(E => [
      { part: 'lugNuts' + E, do: `Remove the lug nuts of both ${E.toLowerCase()} wheels.`, tools: ['socket21?', 'ratchet'], specs: brakeLug, side: 'driver', view: brakeSide[E], stuck: ['Hold the wheel as the last nut comes off.'], motion: { kind: 'pull', out: away }, removes: [bothNuts(E)], was: { lugNutsFront: [7.74, -4.53, -1.77], lugNutsRear: [7.87, -4.53, -24.42] } },
      { part: 'wheel' + E, with: brakeWheel(E).slice(1), do: `Pull both ${E.toLowerCase()} wheels off.`, tools: [], side: 'driver', view: brakeSide[E],
        stuck: ['If a wheel is stuck, push on the tire from behind, left and right in turn.', 'Lay the wheels flat under the side sills. They are a backup if a stand fails.'], motion: { kind: 'pull', out: [[1, 0, 0], [3.4, 0, 0]] }, removes: [bothWheels(E)], was: { wheelFront: [7.08, -4.53, -1.77], wheelRear: [7.2, -4.53, -24.42] } },
    ]),
  },

  renewReservoirFluid: {
    name: 'Change the fluid in the reservoir', supplies: ['New brake fluid, DOT 3, about 1 quart, sealed'], safety: ['brakeFluidSkin', 'brakeFluidPaint'],
    steps: [
      { part: 'brakeReservoirCap', do: 'Wipe the brake fluid reservoir cap and the area around it clean.', tools: ['rags'], specs: [['Not this one', 'Clutch fluid, smaller, nearer the fender']],
        stuck: ['Dirt in the fluid can damage the ABS unit.', 'The clutch has its own reservoir and bleeder screw. Changing the brake fluid doesn’t change the clutch fluid.'], view: brakeTank, seeThrough: brakeCover, was: { brakeReservoirCap: [4.16, 0.08, -3.94] } },
      { part: 'brakeReservoirCap', do: 'Unscrew the cap.', tools: ['gloves', 'glasses'], specs: [['Turn', 'Counterclockwise']], stuck: ['Put the cap upside down on a clean rag.'], view: brakeTank, seeThrough: brakeCover,
        fits: ['bleedFluidOld'], motion: { kind: 'turn', deg: 300, lift: 1.1 }, removes: ['brakeReservoirCap', 'bleedFluidOld'], was: { brakeReservoirCap: [4.16, 0.08, -3.94] } },
      { part: 'bleedSyringe', do: 'Draw the old fluid out. Leave about half an inch at the bottom.', tools: ['syringe'], specs: [['Brake pedal', 'Nobody presses it now']],
        stuck: ['The rest keeps air out of the cylinder below.', 'Put a rag around the reservoir to catch drips.'], view: brakeTank, seeThrough: brakeCover, fits: ['bleedSyringe', 'bleedFluidLow'], removes: ['bleedSyringe', 'bleedFluidLow'], motion: { kind: 'fit', out: [[0, 0.3, 0], [0, 1.1, 0]] }, was: { bleedSyringe: [3.84, 0.48, -3.94] } },
      { part: 'bleedFluidNew', do: 'Fill the reservoir with new brake fluid.', specs: [brakeFluid, brakeNever, ['Level', 'MAX']], stuck: ['DOT 4 and DOT 5.1 also work. DOT 5 damages the brakes.', 'Use a sealed bottle. Open brake fluid soaks up water from the air.', 'Don’t mix brands.'],
        view: brakeTank, seeThrough: brakeCover, fits: ['bleedFluidNew'], was: { bleedFluidNew: [4.16, -0.41, -3.94] } },
      { part: 'brakeReservoirCap', do: 'Set the cap on the reservoir without screwing it down.', specs: [['During the job', 'Refill before it drops below half']], stuck: ['It keeps dirt out, and you can lift it off to add fluid.'], view: brakeTank, seeThrough: brakeCover,
        fits: ['brakeReservoirCap'], motion: { kind: 'fit', out: [[0, 0.3, 0], [0, 1.1, 0]] }, was: { brakeReservoirCap: [4.16, 0.08, -3.94] } },
    ],
  },
  practicePedal: {
    name: 'Brief the helper', safety: ['brakeRunDry'],
    steps: [
      { part: 'pedalBrake', do: 'Have a helper sit in the driver’s seat with the engine off. Agree on two words: “down” and “closed”.', tools: ['helper'], specs: [['“Down”', 'Pedal is held down, open the screw'], ['“Closed”', 'Screw is closed, let the pedal up']],
        stuck: ['Press slowly. Fast pumping mixes air into the fluid.', 'The ABS unit needs no scan tool as long as no brake pipe is opened.'], view: brakeSeat, pose: brakePedal(-15), was: { pedalBrake: [4.06, -2.03, -6.79] } },
      { part: 'brakeMaster', label: [4.05, -0.85, -3.64], do: 'Bleed the wheels in this order: passenger’s rear, driver’s rear, passenger’s front, driver’s front.', specs: [['Rule', 'Farthest from this cylinder first']],
        stuck: ['Do each wheel completely before the next one.'], view: brakeTank, seeThrough: brakeCover, pose: brakePedal(0), was: { brakeMaster: [4.53, -0.71, -3.64] } },
    ],
  },
  bleedRearPassenger: bleedWheel('rear', 'passenger'),
  bleedRearDriver: bleedWheel('rear', 'driver'),
  bleedFrontPassenger: bleedWheel('front', 'passenger'),
  bleedFrontDriver: bleedWheel('front', 'driver'),

  closeReservoir: {
    name: 'Fill up and check for leaks', safety: ['brakeFluidPaint'],
    steps: [
      { part: 'brakeReservoirCap', do: 'Lift the cap off and fill the reservoir to MAX.', tools: ['rags'], specs: [['Level', 'MAX, not above'], brakeFluid], stuck: ['Draw out any extra with the syringe.'], view: brakeTank, seeThrough: brakeCover, motion: { kind: 'pull', out: [[0, 0.4, 0], [-1.3, 0.9, 0]] }, removes: ['brakeReservoirCap'], was: { brakeReservoirCap: [4.16, 0.08, -3.94] } },
      { part: 'brakeReservoirCap', do: 'Screw the cap on.', tools: [], specs: [['Turn', 'Clockwise']], stuck: ['Check that the rubber seal lies flat inside the cap.'], view: brakeTank, seeThrough: brakeCover, fits: ['brakeReservoirCap'], removes: ['bleedFluidNew'], motion: { kind: 'turn', deg: -300, lift: 1.1, fit: true }, was: { brakeReservoirCap: [4.16, 0.08, -3.94] } },
      { part: 'pedalBrake', do: 'Press the brake pedal hard and hold it for 30 seconds.', specs: [['Pedal', 'Firm, doesn’t sink'], ['Pedal to floor', '3.7\u00a0in (95\u00a0mm) or more, carpet lifted']],
        stuck: ['If the pedal feels spongy, there is still air in the brakes. Bleed all four wheels again.', 'If it sinks slowly, look for a leak. With no leak, have the master cylinder checked.'], view: brakeSeat, pose: brakePedal(-9), was: { pedalBrake: [4.06, -2.03, -6.79] } },
      ...['front', 'rear'].map(end => ({ part: end + 'Bleeder', side: 'driver', do: `While the helper holds the pedal, check both ${end} calipers for leaks.`, tools: ['helper', 'flashlight'], specs: [['Bleeder screw', 'Dry'], ['Brake hose', 'Dry']],
        stuck: ['Wipe the screw with a clean rag and look at the rag.', 'If a screw leaks, tighten it to 53–78 in-lb (5.9–8.8 N·m).'], view: brakeCorner[end].near, seeThrough: [...brakeCorner[end].faint, end + 'BleederCap'], was: { frontBleeder: [6.3, -3.95, -2.74], rearBleeder: [6.44, -4.09, -23.33] } })),
    ],
  },
  fitWheels: {
    name: 'Fit the wheels', safety: ['stands'],
    steps: ['Front', 'Rear'].flatMap(E => [
      { part: 'wheel' + E, with: brakeWheel(E).slice(1), do: `Put both ${E.toLowerCase()} wheels on.`, tools: [], side: 'driver', view: brakeSide[E], stuck: ['The wheel must lie flat against the hub. Wipe rust and dirt off both faces.'],
        fits: [bothWheels(E)], motion: { kind: 'fit', out: [[1, 0, 0], [3.4, 0, 0]] }, ...(E === 'Front' && { pose: brakePedal(0) }), was: { wheelFront: [7.08, -4.53, -1.77], wheelRear: [7.2, -4.53, -24.42] } },
      { part: 'lugNuts' + E, do: `Screw on the lug nuts of both ${E.toLowerCase()} wheels, snug.`, tools: ['socket21?', 'ratchet'], specs: brakeLug, side: 'driver', view: brakeSide[E], stuck: ['Start every nut by hand, with the cone toward the wheel.', 'Tighten opposite nuts in turn so the wheel sits straight.'], fits: [bothNuts(E)], motion: { kind: 'fit', out: away }, was: { lugNutsFront: [7.74, -4.53, -1.77], lugNutsRear: [7.87, -4.53, -24.42] } },
    ]),
  },
  tightenLugNuts: {
    name: 'Tighten the lug nuts',
    steps: ['Front', 'Rear'].map(E => ({ part: 'lugNuts' + E, do: `Tighten the lug nuts of both ${E.toLowerCase()} wheels.`, tools: ['socket21?', 'torqueFt'], specs: [brakeLugTorque, ['Order', 'Opposite nuts in turn']], side: 'driver', view: brakeSide[E],
      stuck: ['The car must stand on its wheels.', E === 'Front' ? 'Tighten in two rounds: first about half, then full torque.' : 'Check all 16 nuts again after about 50 miles.'], was: { lugNutsFront: [7.74, -4.53, -1.77], lugNutsRear: [7.87, -4.53, -24.42] } })),
  },
  testBrakes: {
    name: 'Test the brakes', safety: ['brakeTest'],
    steps: [
      { part: 'pedalBrake', do: 'Hold the brake pedal down and start the engine.', specs: [['Pedal', 'Drops a little, then stays firm']], stuck: ['If the pedal goes far down or feels spongy, don’t drive. Bleed the brakes again.', 'Run the engine outdoors only.'], view: brakeSeat, pose: brakePedal(-9), was: { pedalBrake: [4.06, -2.03, -6.79] } },
      { part: 'clusterHood', label: [3.1, 0.75, -9.4], do: 'Release the parking brake with your foot on the brake pedal. Check the warning lights.', specs: [['ABS light', 'Off'], ['BRAKE light', 'Off']],
        stuck: ['Both come on with the ignition and go out after about 3 seconds.', 'If BRAKE stays on, check the fluid level and the parking brake lever.', 'If ABS stays on, have the fault code read before you drive.'], view: { from: [3.1, 1.9, -13.2], at: [3.1, 0.8, -9.4] }, seeThrough: ['clusterSteeringWheel'], pose: brakePedal(0), was: { clusterHood: [3.6, 0.42, -9.18] } },
      { do: 'Drive at walking pace and brake a few times. Then brake from 20 mph on an empty road.', specs: [['Pedal', 'Firm every time'], ['Car', 'Stops straight']], stuck: ['If the car pulls to one side, bleed the front brakes again.'] },
      { part: 'brakeMaster', label: [4.01, -0.28, -3.64], do: 'Look for leaks again and check the fluid level.', specs: [['Level', 'Between MIN and MAX'], ['Old fluid', 'Sealed container, to a recycling center']], stuck: ['Read the level at the marks on the side of the reservoir.', 'Never pour used brake fluid back in.'], view: brakeLook('tank', [2.7, 1.3, -2.1], [3.97, -0.9, -4.5]), seeThrough: brakeCover, was: { brakeMaster: [4.53, -0.71, -3.64] } },
    ],
  },
};
