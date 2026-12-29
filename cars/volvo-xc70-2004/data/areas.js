// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [37.9, 28.4, 34.9], at: [0, 6.2, -14.8], wide: true }, light: { at: [0, 6.2, -14.8], turn: 0, reach: 23.7 } },
  bay: { name: 'Engine bay', view: { from: [0, 23.6, 12.9], at: [0, 7, 0], wide: true }, light: { at: [0, 7, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [1.2, 14.8, -24.3], at: [0, 7.8, -10.8], wide: true }, light: { at: [0, 7.8, -10.8], turn: 180, reach: 9 } },
  trunk: { name: 'Trunk', view: { from: [0, 21.6, -44.5], at: [0, 7, -32.5], wide: true }, light: { at: [0, 7, -32.5], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels and brakes', area: 'car', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'car', model: 'model/body.glb.txt', shell: true },
  bay: { name: 'engine bay', area: 'bay', model: 'model/bay.glb.txt' },
  under: { name: 'rear axle and tow bar', area: 'car', model: 'model/under.glb.txt' },
  chassis: { name: 'floor and running gear', area: 'car', model: 'model/chassis.glb.txt' },
};
// what loads first
export const first = ['body', 'base'];
