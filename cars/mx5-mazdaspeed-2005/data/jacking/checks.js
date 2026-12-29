export default {
  jacking: {
    ask: 'What do you want to raise?',
    ends: {
      front: { name: 'Front only', part: 'standFront', parts: [], procedures: ['raiseFront', 'lowerFront'] },
      rear: { name: 'Rear only', part: 'standRear', parts: [], procedures: ['raiseRear', 'lowerRear'] },
      whole: { name: 'Whole car, all four wheels', part: 'standFront', parts: [], procedures: ['raiseWholeCar', 'lowerWholeCar'] },
    },
  },
};
