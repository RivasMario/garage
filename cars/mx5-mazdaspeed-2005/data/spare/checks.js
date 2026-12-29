const flat = E => ({ name: `${E} tire`, part: 'tire' + E, parts: [], procedures: ['parkWithFlat', 'openTrunk', 'removeTrunkMat', 'takeOutSpare', 'raiseFlat' + E, 'swapWheel' + E, 'packFlat', 'fitTrunkMat', 'loadFlat', 'closeTrunk', 'driveOnSpare'] });
export default {
  flatTire: { ask: 'Which tire is flat?', ends: { front: flat('Front'), rear: flat('Rear') } },
};
