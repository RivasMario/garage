// Places on the 1995 GMC Sonoma Regular Cab (2WD, 4.3L VIN Z TBI).
// App units: 1 = 10 cm, [to the truck's left, up, forward], from front axle center on ground.
export const areas = {
  car: { name: 'Truck', view: { from: [45, 32, 40], at: [0, 6.5, -14], wide: true }, light: { at: [0, 8, -15.5], turn: 0, reach: 28 } },
  bay: { name: 'Engine bay', view: { from: [0, 21, 14], at: [0, 7.2, 0.5], wide: true }, light: { at: [0, 8, 1], turn: 0, reach: 12 } },
  under: { name: 'Underbody', view: { from: [11, 2.2, -1], at: [0, 3.6, -5.5], wide: true }, light: { at: [0, 3.5, -5.5], turn: 45, reach: 12 } },
  cabin: { name: 'Interior', view: { from: [2.5, 13.5, -17.5], at: [1.5, 8.5, -9.0], wide: true }, light: { at: [1, 9, -9], turn: 180, reach: 10 } },
  bed: { name: 'Bed & rear', view: { from: [21, 15, -50], at: [0, 7.5, -29.5], wide: true }, light: { at: [0, 8, -29.5], turn: 180, reach: 15 } },
};

export const files = {
  base: { name: 'chassis, engine and interior', area: 'bay', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'bay', model: 'model/body.glb.txt', shell: true },
  damage: { name: 'crash damage', area: 'under', model: 'model/damage.glb.txt' },
  inside: { name: 'insides of the engine, gearbox and axle', area: 'bay', model: 'model/inside.glb.txt' },
  wiring: { name: 'electrical harnesses and modules', area: 'cabin', model: 'model/wiring.glb.txt' },
};

export const first = ['body', 'base', 'damage', 'wiring', 'inside'];
