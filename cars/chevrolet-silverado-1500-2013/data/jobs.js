// Jobs: id: { name, area, files, part, parts, procedures: ['id', ...], view }. Example: data/battery/jobs.js
export default {
  oilChange: {
    name: 'Engine oil and filter', part: 'oilFilter', parts: ['oilFilter'],
    procedures: ['openForOil', 'raiseFront', 'drainOil', 'changeOilFilter', 'lowerFront', 'refillOil', 'checkOilLevel', 'resetOilLife'],
  },
};
