// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [46.7, 35.1, 42], at: [0, 7.5, -19.3], wide: true }, light: { at: [0, 7.5, -19.3], turn: 0, reach: 29.2 } },
  bay: { name: 'Engine bay', view: { from: [0, 26.8, 13.9], at: [0, 8.4, 0], wide: true }, light: { at: [0, 8.4, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [1.2, 17.8, -31], at: [0, 9.4, -15.3], wide: true }, light: { at: [0, 9.4, -15.3], turn: 180, reach: 9 } },
  trunk: { name: 'Trunk', view: { from: [0, 24.8, -54.5], at: [0, 8.4, -42.5], wide: true }, light: { at: [0, 8.4, -42.5], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'car', area: 'bay', model: 'model/base.glb.txt' },
  face: { name: 'lights, grille and bumpers', area: 'car', model: 'model/face.glb.txt' },
  under: { name: 'frame and running gear', area: 'car', model: 'model/under.glb.txt' },
};
// what loads first
export const first = ['base', 'face', 'under'];
