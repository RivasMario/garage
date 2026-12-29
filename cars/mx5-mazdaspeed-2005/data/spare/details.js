const jack = E => Object.fromEntries([
  ['', 'Stands on the ground and carries the jack.'], ['LowerA', 'Swings up as the screw turns.'], ['LowerB', 'Swings up as the screw turns.'], ['UpperA', 'Pushes the jack head up.'], ['UpperB', 'Pushes the jack head up.'],
  ['Saddle', 'Holds the seam under the side sill.'], ['NutA', 'Holds the turning end of the screw.'], ['NutB', 'The screw pulls it toward the other joint, and the jack rises.'], ['Screw', 'Clockwise raises the car, counterclockwise lowers it.'], ['Handle', 'Turns the jack screw.'],
].map(([k, does]) => ['sillJack' + E + k, { does }]));
const mounted = E => ({
  ['spareMounted' + E]: { does: 'Gets the car to a tire shop. Not made for normal driving.' },
  [`spareMounted${E}Tire`]: { does: 'Smaller and harder than a normal tire. For a short, slow drive only.' },
  [`spareMounted${E}Valve`]: { does: 'Lets air into the spare tire and keeps it there.' },
  ['lugWrench' + E]: { does: 'Turns the lug nuts.' },
  ['diagonalChocks' + E]: { does: 'Keep the car from rolling while one wheel is up.' },
});
export default {
  spareWheel: { does: 'Steel wheel for the drive to a tire shop. Lies in the trunk under the mat.' },
  spareTire: { does: 'Smaller and harder than a normal tire. Loses air over the years, so check its pressure now and then.' },
  spareValve: { does: 'Lets air into the spare tire and keeps it there.' },
  spareHoldDown: { does: 'Holds the spare wheel to the trunk floor.' },
  spareHoldWrench: { does: 'Turns the hold-down bolt of the spare wheel.' },
  spareJack: { does: 'Raises one wheel at a time to change a tire. Not for work under the car.' },
  spareJackWingBolt: { does: 'Holds the jack to its bracket.' },
  spareJackBracket: { does: 'Carries the jack. Welded to the trunk floor.' },
  spareJackHandle: { does: 'Turns the jack screw.' },
  spareLugWrench: { does: 'Turns the lug nuts and the hold-down bolt of the spare wheel.' },
  trunkMat: { does: 'Covers the spare wheel, the jack and the battery.' },
  ...mounted('Front'), ...mounted('Rear'), ...jack('Front'), ...jack('Rear'),
};
