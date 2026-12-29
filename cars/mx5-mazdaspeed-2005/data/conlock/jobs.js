// Console lid lock job. Goes into data/jobs.js
export default {
  consoleLock: {
    name: 'Console lid doesn’t lock', area: 'cabin', files: ['conlock', 'dash', 'door'], part: 'conlock_lid_outer', parts: [], view: { from: [3, 0.55, -21.1], at: [0.05, -2.2, -18] },
    procedures: [], was: { conlock_lid_outer: [0, -2.18, -17.7] },
  },
};
