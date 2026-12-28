// Places on the 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E).
// App units: 1 = 10 cm, [to the car's left, up, forward], from front axle center on ground.
export const areas = {
  car: { name: 'Hatchback', view: { from: [26, 16, 16], at: [0, 6.5, -13], wide: true }, light: { at: [0, 7, -13], turn: 0, reach: 24 } },
  bay: { name: 'Engine bay', view: { from: [0, 17, 11], at: [0, 6.5, 0.5], wide: true }, light: { at: [0, 7, 1], turn: 0, reach: 11 } },
  under: { name: 'Underbody', view: { from: [9, 2.0, -1], at: [0, 3.0, -2.5], wide: true }, light: { at: [0, 3.0, -2.5], turn: 45, reach: 10 } },
  cabin: { name: 'Interior', view: { from: [2.5, 11.5, -17.5], at: [1.5, 8.2, -9.0], wide: true }, light: { at: [1, 9, -9], turn: 180, reach: 9 } },
  rear: { name: 'Rear brakes & hatch', view: { from: [18, 9, -32], at: [3.5, 4.0, -25.1], wide: true }, light: { at: [0, 6, -25], turn: 180, reach: 14 } },
};

export const files = {
  base: { name: 'chassis, engine and interior', area: 'bay', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'bay', model: 'model/body.glb.txt', shell: true },
  wiring: { name: 'electrical harnesses and modules', area: 'cabin', model: 'model/wiring.glb.txt' },
};

export const first = ['body', 'base', 'wiring'];
