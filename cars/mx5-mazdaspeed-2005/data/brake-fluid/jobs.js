// Goes into data/jobs.js. Brake fluid job.
export default {
  brakeFluid: {
    name: 'Brake fluid', files: ['bleed', 'jacking', 'wheels', 'front_corner', 'rear_corner', 'pedals', 'cluster', 'rear_floor'], part: 'brakeMaster', parts: [], view: { from: [3.0, 2.2, -1.4], at: [3.97, -1.0, -4.5] },
    procedures: ['loosenLugNuts', 'raiseWholeCar', 'removeWheels', 'renewReservoirFluid', 'practicePedal', 'bleedRearPassenger', 'bleedRearDriver', 'bleedFrontPassenger', 'bleedFrontDriver', 'closeReservoir', 'fitWheels', 'lowerWholeCar', 'tightenLugNuts', 'testBrakes'], was: { brakeMaster: [4.53, -0.71, -3.64] },
  },
};
