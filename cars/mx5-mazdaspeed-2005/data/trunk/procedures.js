// Open and close the trunk. Shared by every job that works in it.
// everything on the lid turns with it, around the lid's front edge
const lid = deg => ({ parts: ['trunkLid', 'rearSpoiler', 'spoilerNuts', 'highBrakeLamp', 'trunkBadges', 'lock_trunk_striker', 'lock_trunk_striker_bolts'], pivot: [0, 1.6, -25.3], axis: [1, 0, 0], deg });
export const lidOpen = lid(80), lidShut = lid(0);
const behind = { from: [-7, 9, -45], at: [0, 0.6, -28.5] };

export default {
  openTrunk: {
    name: 'Open the trunk',
    steps: [
      { do: 'Switch the ignition, the lights and the radio off.', stuck: ['Set the parking brake too.'], view: behind },
      { part: 'trunkLid', do: 'Open the trunk and keep the key with you.', tools: ['key'], stuck: ['The lever is in the center console. The key works too, clockwise.', 'With the battery off, the remote doesn’t open the trunk. The key and the lever do.'], view: behind, pose: lidOpen, was: { trunkLid: [0, 0.82, -28.96] } },
    ],
  },
  closeTrunk: {
    name: 'Close the trunk',
    steps: [
      { part: 'trunkLid', do: 'Check that nothing is in the way of the lid. Close the trunk.', specs: [['First', 'Key in your hand']], stuck: ['If the lid doesn’t latch, look for something under its edge.'], view: behind, pose: lidShut, was: { trunkLid: [0, 0.82, -28.96] } },
    ],
  },
};
