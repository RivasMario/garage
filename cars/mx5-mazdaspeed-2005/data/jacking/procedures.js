// Raise the car and set it on stands. Written by gen.py from the model's poses.json: change the places there.
// Jack poses: rolled under, touching, car raised, let down while the car stands on the stands. The car stays still, the ground moves.
const jackAt = {
  Front: {
    under: [{ parts: ['jackFront', 'jackFrontHandle'], move: [0, 0, 0] }, { parts: ['jackFrontArm'], pivot: [0, -6.7, 5.1297], axis: [1, 0, 0], deg: -3.59, move: [0, 0, 0] }, { parts: ['jackFrontSaddle'], move: [0, -0.36, 0.0075] }],
    touch: [{ parts: ['jackFront', 'jackFrontHandle'], move: [0, 0, 0] }, { parts: ['jackFrontArm'], pivot: [0, -6.7, 5.1297], axis: [1, 0, 0], deg: 0.00, move: [0, 0, 0] }, { parts: ['jackFrontSaddle'], move: [0, 0, -0] }],
    up: [{ parts: ['jackFront', 'jackFrontHandle'], move: [0, -2.55, -0.6262] }, { parts: ['jackFrontArm'], pivot: [0, -6.7, 5.1297], axis: [1, 0, 0], deg: 26.40, move: [0, -2.55, -0.6262] }, { parts: ['jackFrontSaddle'], move: [0, -0, 0] }],
    free: [{ parts: ['jackFront', 'jackFrontHandle'], move: [0, -2.55, -0.6262] }, { parts: ['jackFrontArm'], pivot: [0, -6.7, 5.1297], axis: [1, 0, 0], deg: 13.60, move: [0, -2.55, -0.6262] }, { parts: ['jackFrontSaddle'], move: [0, -1.2, -0.4509] }],
  },
  Rear: {
    under: [{ parts: ['jackRear', 'jackRearHandle'], move: [0, 0, 0] }, { parts: ['jackRearArm'], pivot: [0, -6.7, -29.5664], axis: [1, 0, 0], deg: 6.48, move: [0, 0, 0] }, { parts: ['jackRearSaddle'], move: [0, -0.65, 0.0079] }],
    touch: [{ parts: ['jackRear', 'jackRearHandle'], move: [0, 0, 0] }, { parts: ['jackRearArm'], pivot: [0, -6.7, -29.5664], axis: [1, 0, 0], deg: -0.00, move: [0, 0, 0] }, { parts: ['jackRearSaddle'], move: [0, 0, -0] }],
    up: [{ parts: ['jackRear', 'jackRearHandle'], move: [0, -2.55, 0.7979] }, { parts: ['jackRearArm'], pivot: [0, -6.7, -29.5664], axis: [1, 0, 0], deg: -26.87, move: [0, -2.55, 0.7979] }, { parts: ['jackRearSaddle'], move: [0, 0, -0] }],
    free: [{ parts: ['jackRear', 'jackRearHandle'], move: [0, -2.55, 0.7979] }, { parts: ['jackRearArm'], pivot: [0, -6.7, -29.5664], axis: [1, 0, 0], deg: -13.73, move: [0, -2.55, 0.7979] }, { parts: ['jackRearSaddle'], move: [0, -1.2, 0.5402] }],
  },
};
const jackKit = E => ['jack' + E, 'jack' + E + 'Arm', 'jack' + E + 'Saddle', 'jack' + E + 'Handle'];
const jackFaint = ['body', 'frameRailLeft', 'frameRailRight', 'frontLip', 'frontBumper'];
const jackOut = { Front: [[0, 0, 5], [0, 0, 16]], Rear: [[0, 0, -5], [0, 0, -16]] };
const jackViews = {
  Front: { jack: { from: [11.5, -5.6, 13.5], at: [0, -7.6, 2.6] }, point: { from: [5.2, -8.4, 4.4], at: [0, -6.3, -0.9] }, stand: { from: [17.5, -7.0, -1.5], at: [6.6, -7.9, -9.3] }, seam: { from: [10.4, -7.3, -6.6], at: [7.0, -6.4, -9.5] }, chocks: { from: [17.5, -3.2, 4.5], at: [7.2, -6.0, -1.8] } },
  Rear: { jack: { from: [11.5, -5.6, -39.5], at: [0, -7.6, -27.2] }, point: { from: [4.6, -8.8, -28.4], at: [0, -6.0, -24.0] }, stand: { from: [17.5, -7.0, -11.5], at: [6.6, -7.9, -19.0] }, seam: { from: [10.4, -7.3, -16.2], at: [7.0, -6.4, -19.2] }, chocks: { from: [17.5, -3.2, -31.0], at: [7.2, -6.0, -24.4] } },
};
const jackEnds = {
  Front: { end: 'front', other: 'rear', part: 'crossmember', name: 'center of the front crossmember', where: 'Center of the front crossmember', sills: 'behind the front wheels',
    tip: ['Keep the saddle off the oil pan and the undertray.', 'If the jack doesn’t fit under the car, drive the front wheels onto thick boards first.'] },
  Rear: { end: 'rear', other: 'front', part: 'differential', name: 'center of the differential', where: 'Center of the differential', sills: 'in front of the rear wheels',
    tip: ['Keep the saddle off the drain plug and the exhaust.', 'If the jack doesn’t reach, come in from a rear corner.'] },
};
const jackCar = { from: [25, 1.5, 15], at: [0, -4.5, -10.5], wide: true };
const jackNever = 'Never jack on the floor frame rails. They crush.';

const jackPark = E => [
  { do: 'Park on hard, level ground and set the parking brake.', specs: [['Ground', 'Concrete, flat and level']], view: jackCar,
    stuck: ['Don’t use stands on gravel, grass, soft asphalt or a slope. They can sink or tip.'] },
  jackChocks(E === 'Front' ? 'Rear' : 'Front'),
];
const jackChocks = W => ({ part: 'chocks' + W, do: `Block both ${W.toLowerCase()} wheels, in front and behind.`, tools: ['chocks'], fits: ['chocks' + W], view: jackViews[W].chocks,
  stuck: W === 'Rear' ? ['Push each chock tight against the tire.'] : ['Push each chock tight against the tire.', 'The parking brake only holds the rear wheels. With the rear up, only the chocks hold the car.'], was: { chocksRear: [0, -6.75, -24.42], chocksFront: [0, -6.75, -1.77] } });

// jack under the car, up to the lift point
const jackIn = (E, again) => { const e = jackEnds[E], v = jackViews[E], pose = jackAt[E]; return [
  { part: 'jack' + E, with: jackKit(E).slice(1), do: `Roll the jack under the car from the ${e.end}, up to the ${e.name}.`, tools: ['jack'], specs: [['Jack at', e.where]], stuck: [...e.tip, jackNever], view: v.jack, seeThrough: jackFaint,
    fits: jackKit(E), pose: again ? pose.free : pose.under, motion: { kind: 'fit', out: jackOut[E] }, was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
]; };
const jackTouch = E => { const e = jackEnds[E]; return { part: e.part, do: 'Pump until the saddle touches. Check that it sits flat and in the center.', tools: ['jack'], specs: [['Jack at', e.where]], stuck: ['If it sits off center, let the jack down and move it. The car can slip off.', ...e.tip.slice(0, 1)], view: jackViews[E].point, seeThrough: jackFaint, pose: jackAt[E].touch, was: { crossmember: [0, -4.89, -2.97], differential: [0, -4.53, -23.2] } }; };

const jackRaise = E => { const e = jackEnds[E], v = jackViews[E], pose = jackAt[E], stand = 'stand' + E; return [
  ...jackIn(E), jackTouch(E),
  { part: 'jack' + E, with: jackKit(E).slice(1), do: `Raise the ${e.end} until the stands fit under the sills. Stay out from under the car.`, tools: ['jack'], specs: [['Height', 'Only as high as the job needs', 'check']],
    stuck: ['Only the jack holds the car now. Keep everyone out from under it.', 'The jack rolls a little as it lifts. Leave it room.', ...(E === 'Rear' ? ['If the front is on stands already, watch them. Stop if one leans or lifts.'] : [])], view: v.jack, seeThrough: jackFaint, pose: pose.up, was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
  { part: stand, do: `Reach in from the side and set a stand under each side sill, ${e.sills}.`, tools: ['stands'], specs: [['Stands at', 'Seam under the sill, between the two notches'], ['Height', 'The same on both sides']],
    stuck: ['Use a rubber pad with a slot for the seam, so the seam doesn’t bend.', 'Don’t set a stand under the floor, the floor frame rails or the plastic trim.'], view: v.stand, fits: [stand], motion: { kind: 'fit', out: [[0, -0.35, 0], [4, -0.35, 0]] }, was: { standFront: [0, -8.01, -9.5], standRear: [0, -8.01, -19.39] } },
  { part: stand, do: 'Check that both stands are locked and stand flat on all feet.', specs: [['Lock', 'Lever down, pin in if it has one']], stuck: ['Don’t touch the lever once the stand carries the car.', 'The seam must sit in the middle of the pad.'], view: v.seam, was: { standFront: [0, -8.01, -9.5], standRear: [0, -8.01, -19.39] } },
  { part: 'jack' + E, with: jackKit(E).slice(1), do: 'Lower the car slowly until it rests on both stands.', tools: ['jack'], specs: [['Jack valve', 'Open it a little at a time']], stuck: ['Watch both stands as the weight comes onto them.', 'If one leans, raise the car again and reset it.'], view: v.jack, seeThrough: jackFaint, pose: pose.free, was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
  { part: stand, do: 'Push the car hard from the side. It must not move on the stands.', specs: [['Do this', 'Every time, before you reach under the car']], stuck: ['If it moves, raise it on the jack and set the stands again.'], view: v.stand, was: { standFront: [0, -8.01, -9.5], standRear: [0, -8.01, -19.39] } },
  { part: 'jack' + E, with: jackKit(E).slice(1), do: 'Roll the jack out.', tools: ['jack'], specs: [['Under the car', 'Only while it rests on the stands']], stuck: ['If it catches, open the valve fully and push the saddle down.'], view: v.jack, seeThrough: jackFaint, motion: { kind: 'pull', out: jackOut[E] }, removes: jackKit(E), was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
]; };

const jackLower = E => { const e = jackEnds[E], v = jackViews[E], pose = jackAt[E], stand = 'stand' + E; return [
  ...jackIn(E, true),
  { part: 'jack' + E, with: jackKit(E).slice(1), do: 'Raise the car just enough to free both stands.', tools: ['jack'], specs: [['Jack at', e.where]], stuck: ['Check that the saddle sits flat and in the center before the car lifts.', 'Stay out from under the car.'], view: v.jack, seeThrough: jackFaint, pose: pose.up, was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
  { part: stand, do: 'Reach in from the side and take out both stands.', specs: [['Quantity', '2']], stuck: ['Lift the lever to let the column down first.'], view: v.stand, motion: { kind: 'pull', out: [[0, -0.35, 0], [4, -0.35, 0]] }, removes: [stand], was: { standFront: [0, -8.01, -9.5], standRear: [0, -8.01, -19.39] } },
  { part: 'jack' + E, with: jackKit(E).slice(1), do: `Lower the ${e.end} slowly until the wheels carry the car.`, tools: ['jack'], specs: [['Jack valve', 'Open it a little at a time']], stuck: ['Keep feet and hands clear of the wheels.'], view: v.jack, seeThrough: jackFaint, pose: pose.under, was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
  { part: 'jack' + E, with: jackKit(E).slice(1), do: 'Roll the jack out.', tools: ['jack'], stuck: ['If it is stuck, open the valve fully and push the saddle down.'], view: v.jack, seeThrough: jackFaint, motion: { kind: 'pull', out: jackOut[E] }, removes: jackKit(E), was: { jackFront: [0, -6.51, 3.78], jackRear: [0, -6.51, -28.22] } },
]; };
const jackClear = { do: 'Take tools, rags and pans out from under the car. Keep everyone clear.', specs: [['Check', 'Nothing under the car or behind the wheels']], view: jackCar, stuck: ['Check that everything you took off is back on and tight.'] };
const jackDone = W => ({ part: 'chocks' + W, do: `Take the chocks away from the ${W.toLowerCase()} wheels.`, specs: [['Parking brake', 'Leave it on']], stuck: ['If a chock is stuck, tap it out from the side.'], view: jackViews[W].chocks, motion: { kind: 'pull', out: [[0.6, 0, 0], [3, 0, 0]] }, removes: ['chocks' + W], was: { chocksRear: [0, -6.75, -24.42], chocksFront: [0, -6.75, -1.77] } });
const jackSafe = ['wheels', 'onlyStands', 'jackPoints'];

export default {
  raiseFront: { name: 'Raise the front', safety: jackSafe, steps: [...jackPark('Front'), ...jackRaise('Front')] },
  lowerFront: { name: 'Lower the front', safety: jackSafe, steps: [jackClear, ...jackLower('Front'), jackDone('Rear')] },
  raiseRear: { name: 'Raise the rear', safety: jackSafe, steps: [...jackPark('Rear'), ...jackRaise('Rear')] },
  lowerRear: { name: 'Lower the rear', safety: jackSafe, steps: [jackClear, ...jackLower('Rear'), jackDone('Front')] },
  raiseWholeCar: {
    name: 'Raise the car', safety: jackSafe,
    steps: [...jackPark('Front'), ...[...jackRaise('Front'),
      ...jackRaise('Rear').map((s, i) => i === 2 ? { ...s, removes: ['chocksRear'] } : s)].map(s => s.tools?.includes('stands') ? { ...s, tools: ['stands4'] } : s),
      { do: 'Check that the car sits level, front to back and side to side.', tools: ['level'], specs: [['Place', 'Door sill']], stuck: ['If it isn’t level, raise that end on the jack and change both of its stands.', 'Push the car from the side again after any change.'], view: jackCar }],
  },
  lowerWholeCar: {
    name: 'Lower the car', safety: jackSafe,
    steps: [jackClear, ...jackLower('Rear'), jackChocks('Rear'), ...jackLower('Front'), jackDone('Rear')],
  },
};
