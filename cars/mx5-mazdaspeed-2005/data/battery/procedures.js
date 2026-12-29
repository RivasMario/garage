// Test the battery and change it. Order and torque follow the service manual.
import { lidOpen } from '../trunk/procedures.js';

const above = { from: [-1.6, 4.2, -29.6], at: [-5.7, -2.7, -28.8] };
const minusView = { from: [-2.2, 2.2, -28.6], at: [-6.05, -2.6, -29.6] }, plusView = { from: [-2.2, 2.2, -29.4], at: [-6.05, -2.6, -28.1] };
const boltView = { from: [-1.2, 1.8, -29.6], at: [-4.6, -2.6, -28.8] }, hookView = { from: [-1.8, 2.0, -28.4], at: [-6.2, -2.6, -28.8] };
const ventView = { from: [-1.8, 2.4, -28.2], at: [-5.2, -2.7, -29.0] }, trayView = { from: [-2.2, 3.6, -29.2], at: [-5.7, -4.2, -28.8] };
const out = { bolt: [[0, 0.4, 0], [0.3, 1.6, 0]], rod: [[0, 0.25, 0], [1.4, 1.8, 0]], vent: [[0, 0.25, 0], [0.5, 1.8, -0.4]], battery: [[0.1, 1, 0.2], [1.6, 2.6, 0.7]], tray: [[0, 1.8, 0], [1.4, 2.4, 0.2]] };
// the cables swing off their posts and stay beside the battery, each around its fixed end
const cable = { minus: (deg, up) => ({ parts: ['pwrBatteryMinus', 'pwrGroundBattery'], pivot: [-6.08, -4.32, -30.21], axis: [-0.519, 0, 0.854], deg, move: [0, up, 0] }), plus: deg => ({ parts: ['pwrBatteryPlus', 'pwrCableBatteryEnd'], pivot: [-6.095, -1.071, -25.6], axis: [0.661, 0.751, 0], deg }) };
const holdDown = ['Torque', '79–121 in-lb (8.9–13.7 N·m)'], clampSnug = ['Torque', 'No value given. Snug, by hand'];
const goodVoltage = ['Good', '12.4 V or more'], first = ['Order', 'First off, last on'];

export default {
  testBattery: {
    name: 'Test the battery', safety: ['batteryGas'],
    steps: [
      { part: 'pwrBattery', do: 'With the engine off for an hour, measure the voltage between the two posts.', tools: ['multimeter'], specs: [goodVoltage], stuck: ['Set the multimeter to DC volts, 20 V range.', 'Red lead on plus, black lead on minus.'], view: above, pose: lidOpen, was: { pwrBattery: [-5.73, -3.39, -28.83] } },
      { part: 'pwrBattery', do: 'If it is under 12.4 V, disconnect the negative cable and charge the battery.', tools: ['wrench10?', 'charger'], specs: [['Charging current', '3–4 A'], ['Longest quick charge', '20 A for 30 minutes']], stuck: ['Charging with the cables on can damage the engine computer and the radio.', 'Set the charger to AGM if the label on the battery says AGM.'], view: above, was: { pwrBattery: [-5.73, -3.39, -28.83] } },
      { part: 'pwrBattery', do: 'Wait an hour after charging and measure again.', tools: ['multimeter'], specs: [['12.4 V or more', 'Reconnect the cable, done'], ['Under 12.4 V', 'Replace the battery']], stuck: ['If the voltage is good but the car still cranks slowly, have the battery load tested.', 'If the battery is good but keeps going flat, look for something that stays on or a charging fault.'], view: above, was: { pwrBattery: [-5.73, -3.39, -28.83] } },
    ],
  },
  removeBattery: {
    name: 'Remove the battery', needs: ['openTrunk'], safety: ['batteryShort', 'batteryGas', 'batteryAcid'],
    steps: [
      { part: 'pwrBatteryMinus', do: 'Loosen the negative clamp and lift it off its post. Tuck the cable away.', tools: ['wrench10?'], specs: [['Post', 'Rear, marked with a minus sign'], first], stuck: ['Twist the clamp to free it. Don’t hammer or pry against the post.', 'The cable must not be able to spring back onto the post.'], view: minusView, pose: [lidOpen, cable.minus(18.8, 0.25)], was: { pwrBatteryMinus: [-6.08, -2.58, -29.67] } },
      { part: 'pwrBatteryPlus', do: 'Open the cover, loosen the positive clamp and lift it off.', tools: ['wrench10?'], specs: [['Post', 'Front, marked with a plus sign']], stuck: ['Close the cover again, so the clamp can’t touch metal.'], view: plusView, pose: cable.plus(19.1), was: { pwrBatteryPlus: [-6.15, -2.55, -27.99] } },
      { part: 'pwrBatteryClampBolt', do: 'Remove the hold-down bolt.', tools: ['socket10?', 'ratchet', 'extension'], specs: [['Bolts', '1']], stuck: ['Hold the bolt as it comes free. It can roll under the battery.'], view: boltView, motion: { kind: 'pull', out: out.bolt }, removes: ['pwrBatteryClampBolt'], was: { pwrBatteryClampBolt: [-4.22, -2.67, -28.83] } },
      { part: 'pwrBatteryClamp', do: 'Unhook the hold-down rod at the outer end and take it out.', tools: [], stuck: ['Lift the inner end first, then swing the hook out of its bracket.', 'Keep the rod away from both posts.'], view: hookView, motion: { kind: 'pull', out: out.rod }, removes: ['pwrBatteryClamp'], was: { pwrBatteryClamp: [-5.47, -2.66, -28.83] } },
      { part: 'pwrBatteryVent', do: 'Pull the vent hose off the battery.', tools: [], specs: [['Connections', '2']], stuck: ['Twist each end as you pull.', 'Leave the end in the trunk floor in place.', 'If no hose is connected, find its open end near the battery. The new battery needs it if it has vent openings.'], view: ventView, motion: { kind: 'pull', out: out.vent }, removes: ['pwrBatteryVent'], was: { pwrBatteryVent: [-5.27, -3.66, -28.96] } },
      { part: 'pwrBattery', do: 'Lift the battery up and out. Keep it level.', tools: ['workGloves'], specs: [['Weight', 'About 25 lb', 'check']], stuck: ['Hold it at both ends, close to your body.', 'The tail lamp is above its rear end. Move the battery toward the middle of the car as it comes up.'], view: above, motion: { kind: 'pull', out: out.battery }, removes: ['pwrBattery'], was: { pwrBattery: [-5.73, -3.39, -28.83] } },
      { part: 'pwrBatteryTray', do: 'Lift out the tray and look for rust and white powder under it.', tools: ['flashlight'], stuck: ['White or green powder is leaked acid or corrosion. Clean it off in the next step.'], view: trayView, motion: { kind: 'pull', out: out.tray }, removes: ['pwrBatteryTray'], was: { pwrBatteryTray: [-5.73, -4.26, -28.83] } },
    ],
  },
  cleanBatteryPlace: {
    name: 'Clean the battery’s place', safety: ['batteryAcid'], supplies: ['Baking soda and water'],
    steps: [
      { part: 'trunkFloor', do: 'Wash the tray and the trunk floor with baking soda and water. Rinse and dry them.', tools: ['smallBrush', 'rags', 'gloves', 'glasses'], specs: [['Mix', '1 tablespoon to a cup of water']], stuck: ['It stops foaming when the acid is gone.', 'Paint bare metal before the tray goes back, or it rusts.'], view: trayView, was: { trunkFloor: [0, -3.26, -26] } },
      { part: 'pwrBatteryPlus', with: ['pwrBatteryMinus'], do: 'Brush the inside of both clamps until the metal shines.', tools: ['terminalBrush'], stuck: ['Keep the baking soda away from the new battery.', 'Replace a clamp that is cracked or can’t be tightened.'], view: plusView, was: { pwrBatteryPlus: [-6.15, -2.55, -27.99] } },
    ],
  },
  fitBattery: {
    name: 'Fit the new battery', safety: ['batteryShort', 'batteryGas'], supplies: ['New battery'],
    steps: [
      { do: 'Compare the new battery with the old one before you fit it.', specs: [['Factory type', 'S46A24L(S)'], ['Compare', 'Length, width, height, posts, vent openings']], stuck: ['Plus must be in front and both posts on the outer side, or the cables don’t reach.', 'A battery that isn’t sealed must have openings for the vent hose.', 'Take the plastic caps off the posts.'], view: above },
      { part: 'pwrBatteryTray', do: 'Set the tray on the trunk floor.', tools: [], stuck: ['It must lie flat, with no cable under it.'], view: trayView, motion: { kind: 'fit', out: out.tray }, fits: ['pwrBatteryTray'], was: { pwrBatteryTray: [-5.73, -4.26, -28.83] } },
      { part: 'pwrBattery', do: 'Lower the battery into the tray, plus post in front.', tools: ['workGloves'], specs: [['Posts', 'On the outer side of the car']], stuck: ['Hold the cables out of the way.', 'If it rocks, look for something under it.'], view: above, motion: { kind: 'fit', out: out.battery }, fits: ['pwrBattery'], was: { pwrBattery: [-5.73, -3.39, -28.83] } },
      { part: 'pwrBatteryVent', do: 'Push the vent hose onto both vent openings.', tools: [], specs: [['Connections', '2']], stuck: ['The gas can explode, so it must leave the trunk through this hose.', 'Check that the hose has no kink and still goes through the floor.', 'A fully sealed battery may have no openings. Then tie the hose out of the way.'], view: ventView, motion: { kind: 'fit', out: out.vent }, fits: ['pwrBatteryVent'], was: { pwrBatteryVent: [-5.27, -3.66, -28.96] } },
      { part: 'pwrBatteryClamp', do: 'Hook the hold-down rod into the outer bracket and lay it across the battery.', tools: [], stuck: ['The plates on the rod sit on the edges of the battery.', 'Keep the rod away from both posts.'], view: hookView, motion: { kind: 'fit', out: out.rod }, fits: ['pwrBatteryClamp'], was: { pwrBatteryClamp: [-5.47, -2.66, -28.83] } },
      { part: 'pwrBatteryClampBolt', do: 'Fit the hold-down bolt and tighten it.', tools: ['socket10?', 'extension', 'torqueIn'], specs: [holdDown], stuck: ['Start it by hand.', 'Try to rock the battery. It must not move.'], view: boltView, motion: { kind: 'fit', out: out.bolt }, fits: ['pwrBatteryClampBolt'], was: { pwrBatteryClampBolt: [-4.22, -2.67, -28.83] } },
      { part: 'pwrBatteryPlus', do: 'Push the positive clamp all the way down its post, tighten it and close the cover.', tools: ['wrench10?'], specs: [['Post', 'Front, marked with a plus sign'], clampSnug], stuck: ['You shouldn’t be able to turn the clamp by hand.', 'Don’t let the wrench touch the body or the hold-down rod.'], view: plusView, pose: cable.plus(0), was: { pwrBatteryPlus: [-6.15, -2.55, -27.99] } },
      { part: 'pwrBatteryMinus', do: 'Push the negative clamp all the way down its post and tighten it.', tools: ['wrench10?'], specs: [['Post', 'Rear, marked with a minus sign'], first, clampSnug], stuck: ['A small spark as it touches is normal. A big one means that something is on. Switch it off first.', 'You shouldn’t be able to turn the clamp by hand.'], view: minusView, pose: cable.minus(0, 0), was: { pwrBatteryMinus: [-6.08, -2.58, -29.67] } },
    ],
  },
  checkNewBattery: {
    name: 'Check the new battery', safety: ['running'],
    steps: [
      { part: 'pwrBattery', do: 'Start the engine and measure the voltage between the two posts.', tools: ['multimeter'], specs: [['Engine running', '13.5–14.8 V', 'check']], stuck: ['A lower value means the alternator isn’t charging the battery well.', 'Do this outside or with the garage door open.'], view: above, was: { pwrBattery: [-5.73, -3.39, -28.83] } },
      { part: 'clusterHood', do: 'Check that the charge light and the airbag light go out.', specs: [['Charge light', 'Out once the engine runs'], ['Airbag light', 'Out after about 6 seconds', 'check']], stuck: ['If the charge light stays on, check both battery clamps first.'], view: { from: [3.6, 1.2, -14.0], at: [3.6, 0.2, -9.3] }, was: { clusterHood: [3.6, 0.42, -9.18] } },
    ],
  },
  driveNewBattery: {
    name: 'Set the clock and drive',
    steps: [
      { do: 'Set the clock and the radio again. Then take a short drive.', stuck: ['The radio and the engine computer lose their memory when the battery is off.', 'The idle can be a little uneven until the engine computer has learned it again.'], view: { from: [25, 1.5, 15], at: [0, -4.5, -10.5], wide: true } },
    ],
  },
};
