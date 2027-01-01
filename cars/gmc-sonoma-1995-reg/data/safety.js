// Safety notes referenced by procedures on the 1995 GMC Sonoma Regular Cab.
import { shopSafety } from './shop.js';

export default {
  stands: 'Support the truck on jack stands under the boxed front frame rails or rear axle tubes before going under it. Never rely on a jack alone.',
  wheels: 'Park on level ground, shift to Park, and chock the wheels that stay on the ground before lifting.',
  hotOil: 'Warm oil drains better, but hot oil and the exhaust Y-pipe cause burns. Wear gloves and let the exhaust cool.',
  usedOil: 'Wash used engine oil or transmission fluid off your skin right away and capture all fluid for recycling.',
  batteryShort: 'Disconnect the negative battery cable first and reconnect it last. A wrench touching the positive terminal and metal causes a short.',
  batteryGas: 'Batteries release explosive hydrogen gas. Keep sparks and open flame away and wear eye protection.',
  running: 'Keep hands, hair, clothing, and tools clear of the serpentine belt and fan while the engine runs.',
  brakeSafety: 'A glowing red BRAKE light can mean low fluid or hydraulic failure. Never drive until low fluid and leaks are ruled out.',
  dlcPower: 'DLC pin 16 is always-hot +12 V battery power. Measure every pin with the key ON before connecting a wire; never connect anything to pin 16.',
  coilSpring: 'A 2WD front coil spring stores lethal energy. Always loop a heavy safety chain through the lower control arm and coil spring and support the inner arm with a floor jack before releasing the ball joint or pivot bolts.',
  sharpMetal: 'Torn sheet metal cuts deep and can spring back. Wear work gloves and eye protection, and keep fingers out of the gap between the fender and the door.',
  airbag: '1995 Sonomas have a driver airbag. Point wheels straight, turn key to LOCK and remove it, disconnect negative battery cable, pull the airbag fuse, wait 10 minutes, and unplug the yellow CPA connector at the base of the column. Lock the wheel with the seatbelt whenever the steering box is disconnected.',
  steeringSafety: 'Never hammer a pitman arm onto the steering box shaft, never loosen a castle nut to align a cotter pin (always tighten to the next slot and fit a new cotter pin), and get a professional alignment after front-end work.',
  rideHeightTorque: 'Final-torque lower control arm pivot bolts ONLY with the truck resting at normal ride height so the rubber bushings do not tear.',
  fuelVapor: 'Fuel vapor lights easily. Work outside, keep sparks, heaters, cigarettes and bare bulbs away, and keep a fire extinguisher for fuel fires within reach. If liquid fuel drips, stop.',
  spareCable: 'Keep your head, hands and feet out from under the spare. A rusty cable can snap and drop the tire.',
  ...shopSafety,
};
