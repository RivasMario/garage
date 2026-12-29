// Reusable blocks of steps: id: { name, safety: ['id'], supplies: ['...'], steps: [{ part, do, tools, specs, stuck, view, motion, removes, fits }] }. Example: data/battery/procedures.js
const plugTorque = ['Torque', '18 ft-lb (25 N·m)'], filterTorque = ['Torque', '22 ft-lb (30 N·m)'];
const hoodView = { from: [24, 24, 30], at: [0, 12, -1] }, hoodAt = deg => ({ parts: ['hood'], pivot: [0, 13.1, -4.65], axis: [1, 0, 0], deg });
const capView = { from: [-9, 20, 8], at: [-3.6, 10.3, 0] }, plugView = { from: [-7, -3, 1], at: [-1.9, 4.3, -3.4] }, filterView = { from: [5, -4, 1], at: [.7, 4.6, -3.4] };
const jackView = { from: [13, -8, 1], at: [3.4, 3.6, -7] }, chockView = { from: [24, 9, -20], at: [6, 3, -36.4] };
const skidTorque = ['Torque', '21 ft-lb (28 N·m)'];

export default {
  openForOil: {
    name: 'Get ready', safety: ['coldOil'],
    steps: [
      { do: 'Park on hard, level ground. Shift to Park and set the parking brake.', specs: [['Ground', 'Clean, hard, dry and level']], stuck: ['Don’t use a jack on gravel, grass, soft asphalt or a slope.'], area: 'car' },
      { part: 'hood', do: 'Open the hood.', tools: [], view: hoodView, pose: hoodAt(-50) },
      { part: 'oilCap', do: 'Take the oil fill cap off.', tools: [], stuck: ['Lay a clean rag over the opening so nothing falls in.'], removes: ['oilCap'], view: capView },
    ],
  },
  raiseFront: {
    name: 'Raise the front', safety: ['wheels', 'onlyStands', 'jackPoints'],
    steps: [
      { part: 'rearWheels', do: 'Block both rear wheels, in front and behind.', tools: ['chocks'], stuck: ['Push each chock tight against the tire.'], view: chockView, label: [8.6, 4, -36.45] },
      { part: 'underbody', do: 'Put the jack under the front frame rail pad on one side.', tools: ['jackTruck'], specs: [['Jack at', 'Front frame rail pad']], stuck: ['Keep the jack off the rocker panel, the side step and the floor.'], view: jackView, label: [4.2, 3, -6] },
      { part: 'underbody', do: 'Raise that side. Set a stand under the frame and lower the truck onto it.', tools: ['jackTruck', 'standsTruck'], specs: [['Stand at', 'Under the frame'], ['Height', 'Only as high as the job needs']], stuck: ['Reach in from the side. Stay out from under the truck while the jack holds it.'], view: jackView, label: [4.2, 3, -6] },
      { part: 'underbody', do: 'Do the same on the other side, with the stand at the same height.', tools: ['jackTruck', 'standsTruck'], specs: [['Stand at', 'Under the frame']], stuck: ['Watch the first stand. Stop if it leans or lifts.'], view: jackView, label: [4.2, 3, -6] },
      { part: 'underbody', do: 'Push the truck hard from the side. It must not move on the stands.', tools: [], stuck: ['If it moves, raise it on the jack and set the stands again.'], view: jackView, label: [4.2, 3, -6] },
    ],
  },
  drainOil: {
    name: 'Drain the oil', safety: ['onlyStands', 'coldOil', 'usedOil'],
    steps: [
      { part: 'oilPan', do: 'If a skid plate covers the oil pan, unbolt it and take it off.', tools: ['ratchet'], specs: [['Skid plate', 'Not on every truck']], view: plugView },
      { part: 'oilDrainPlug', do: 'Put the drain pan under the drain plug. Loosen the plug.', tools: ['drainPan', 'gloves', 'glasses', 'socket15?', 'ratchet'], stuck: ['Turn it counterclockwise as you face the plug.'], motion: { kind: 'turn', deg: 120 }, view: plugView },
      { part: 'oilDrainPlug', do: 'Unscrew the plug by hand and let the oil drain completely.', tools: [], stuck: ['The oil comes out in an arc at first. Place the pan for that.'], removes: ['oilDrainPlug'], view: plugView },
      { part: 'oilDrainPlug', do: 'Clean the plug and check its seal and threads.', tools: ['rags'], specs: [['Damaged', 'Replace the plug']], view: plugView },
      { part: 'oilPan', do: 'Wipe the drain hole and the surface around it.', tools: ['rags'], specs: [['Check', 'The sealing surface is smooth']], view: plugView },
      { part: 'oilDrainPlug', do: 'Screw the plug in by hand until it is snug.', tools: [], stuck: ['If the plug binds, back it out and start again.'], fits: ['oilDrainPlug'], view: plugView },
    ],
  },
  changeOilFilter: {
    name: 'Change the oil filter', safety: ['onlyStands', 'usedOil'], supplies: ['Oil filter'],
    steps: [
      { part: 'oilFilter', do: 'Move the drain pan under the oil filter. Loosen the filter.', tools: ['drainPan', 'filterWrench'], stuck: ['Turn it counterclockwise as you face the closed end.'], motion: { kind: 'turn', deg: 120 }, view: filterView },
      { part: 'oilFilter', do: 'Unscrew the filter by hand and take it out.', tools: ['rags'], stuck: ['The filter is full of oil. Keep the open end up.'], removes: ['oilFilter'], view: filterView },
      { part: 'oilPan', do: 'Check that the old gasket came off with the filter. Wipe the surface clean.', tools: ['rags', 'flashlight'], stuck: ['If the old gasket is stuck to the oil pan, peel it off. Two gaskets leak badly.'], view: filterView },
      { part: 'oilFilter', do: 'Spread clean engine oil on the seal of the new filter.', tools: [], stuck: ['A thin film all the way around is enough.'], view: filterView },
      { part: 'oilFilter', do: 'Screw the new filter on by hand.', tools: [], stuck: ['If the filter binds, take it off and start again.'], fits: ['oilFilter'], view: filterView },
      { part: 'oilFilter', do: 'Tighten the filter.', tools: ['filterWrench', 'torqueFt'], specs: [filterTorque], motion: { kind: 'turn', deg: -120 }, view: filterView },
      { part: 'oilDrainPlug', do: 'Tighten the drain plug.', tools: ['socket15?', 'torqueFt'], specs: [plugTorque], motion: { kind: 'turn', deg: -120 }, view: plugView },
      { part: 'oilPan', do: 'If you took a skid plate off, bolt it back on.', tools: ['ratchet', 'torqueFt'], specs: [skidTorque], view: plugView },
    ],
  },
  lowerFront: {
    name: 'Lower the front', safety: ['onlyStands', 'jackPoints'],
    steps: [
      { part: 'underbody', do: 'Take the drain pan, tools and rags out from under the truck.', tools: [], specs: [['Check', 'Nobody and nothing under the truck']], view: jackView, label: [4.2, 3, -6] },
      { part: 'underbody', do: 'Raise one side at the frame rail pad, take the stand out and lower that side.', tools: ['jackTruck'], specs: [['Jack at', 'Front frame rail pad']], stuck: ['Open the jack valve a little at a time.'], view: jackView, label: [4.2, 3, -6] },
      { part: 'underbody', do: 'Do the same on the other side.', tools: ['jackTruck'], specs: [['Jack at', 'Front frame rail pad']], view: jackView, label: [4.2, 3, -6] },
      { part: 'rearWheels', do: 'Take the chocks away from the rear wheels.', tools: [], specs: [['Parking brake', 'Leave it on']], view: chockView, label: [8.6, 4, -36.45] },
    ],
  },
  refillOil: {
    name: 'Fill in the new oil', safety: ['running'], supplies: ['Engine oil, 6.0 qt, SAE 5W-30, dexos approved'],
    steps: [
      { part: 'oilCap', do: 'Pour the new oil into the fill opening with a funnel.', tools: ['funnel', 'rags'], specs: [['Amount', '6.0 qt (5.7 L) with filter'], ['Oil', 'SAE 5W-30, dexos approved']], stuck: ['Check that the drain plug and the filter are tight before you pour.'], view: capView },
      { part: 'oilCap', do: 'Put the oil fill cap back on.', tools: [], fits: ['oilCap'], view: capView },
      { do: 'Start the engine and let it idle. Watch the oil pressure gauge.', specs: [['Watch', 'Oil pressure gauge']], stuck: ['Stop the engine if the pressure doesn’t rise within a few seconds.'] },
      { part: 'oilFilter', do: 'Look under the truck from the side for oil at the filter and the drain plug.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], stuck: ['If it leaks, stop the engine at once.'], view: filterView },
      { do: 'Stop the engine. Wait a few minutes for the oil to run back down.' },
    ],
  },
  checkOilLevel: {
    name: 'Check the oil level',
    steps: [
      { part: 'dipstick', do: 'Pull the dipstick out and wipe the end clean.', tools: ['rags'], removes: ['dipstick'], view: capView },
      { part: 'dipstick', do: 'Push the dipstick in until its handle touches the top of the tube.', tools: [], fits: ['dipstick'], view: capView },
      { part: 'dipstick', do: 'Pull it out again, hold the tip down and read the level.', tools: [], specs: [['Level', 'In the marked range']], stuck: ['If it is low, add a little oil and check again. If it is too high, drain some.'], view: capView },
      { part: 'dipstick', do: 'Push the dipstick all the way in.', tools: [], view: capView },
      { part: 'engine', do: 'Check once more for oil leaks.', tools: ['flashlight'], specs: [['Look for', 'Drips and wet spots']], view: { from: [0, 30, 14], at: [-1, 9, -1] } },
      { part: 'hood', do: 'Close the hood.', tools: [], view: hoodView, pose: hoodAt(0) },
    ],
  },
  resetOilLife: {
    name: 'Reset the oil life',
    steps: [
      { do: 'Turn the ignition to ON/RUN with the engine off.', area: 'car' },
      { do: 'Slowly press the accelerator pedal all the way down three times within 5 seconds.', specs: [['Time', '5 seconds']], area: 'car' },
      { do: 'Show OIL LIFE REMAINING on the driver information center.', specs: [['Reads', '100 percent']], stuck: ['If it isn’t at 100 percent, do the reset again.'], area: 'car' },
      { do: 'Take the used oil and the old filter to a recycling point in a sealed container.', stuck: ['Many auto parts stores take them.'], area: 'car' },
    ],
  },
};
