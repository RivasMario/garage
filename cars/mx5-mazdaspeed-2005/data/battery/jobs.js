export default {
  battery: {
    name: 'Battery', area: 'trunk', files: ['power', 'rear_trunk', 'exterior', 'locks', 'cluster', 'spare'], part: 'pwrBattery', parts: ['pwrBattery'], view: { from: [-1.6, 4.2, -29.6], at: [-5.7, -2.7, -28.8] },
    procedures: ['openTrunk', 'removeTrunkMat', 'testBattery', 'removeBattery', 'cleanBatteryPlace', 'fitBattery', 'checkNewBattery', 'fitTrunkMat', 'closeTrunk', 'driveNewBattery'], was: { pwrBattery: [-5.73, -3.39, -28.83] },
  },
};
