const jack = 'Lifts one end of the car. It never holds the car while someone is under it.';
export default {
  jackFront: { does: jack }, jackRear: { does: jack },
  jackFrontArm: { does: 'Swings up as you pump the handle.' }, jackRearArm: { does: 'Swings up as you pump the handle.' },
  jackFrontSaddle: { does: 'Carries the car at the front crossmember.' }, jackRearSaddle: { does: 'Carries the car at the differential.' },
  jackFrontHandle: { does: 'Pump it to lift. Turn it to open the valve and lower.' }, jackRearHandle: { does: 'Pump it to lift. Turn it to open the valve and lower.' },
  standFront: { does: 'Hold the front of the car up while you work under it.' }, standRear: { does: 'Hold the rear of the car up while you work under it.' },
  chocksFront: { does: 'Keep the car from rolling while its rear is up.' }, chocksRear: { does: 'Keep the car from rolling while its front is up.' },
};
