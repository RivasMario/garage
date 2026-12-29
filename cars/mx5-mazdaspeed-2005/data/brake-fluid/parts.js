// Goes into data/parts.js. Brake fluid job. brakeReservoirCap is part of the engine bay file, the rest is only there during the job.
const bleedKit = (E, end) => ({
  ['bleedHose' + E]: { name: `Bleed hose, ${end}`, file: 'bleed', nodes: ['bleed_hose_' + end], spare: true, specs: [['Inside', 'About 3/16\u00a0in (5\u00a0mm)']] },
  ['bleedBottle' + E]: { name: `Bleed bottle, ${end}`, file: 'bleed', nodes: ['bleed_bottle_' + end], spare: true },
  ['bleedWrench' + E]: { name: `Bleeder wrench, ${end}`, file: 'bleed', nodes: ['bleed_wrench_' + end], spare: true, specs: [['Size', '8 or 10\u00a0mm', 'check']] },
});
// both sides at once, for taking all wheels off
const bothSides = (E, e) => ({
  ['bothLugNuts' + E]: { name: `Lug nuts, both ${e} wheels`, file: 'wheels', nodes: [`lug_nuts_${e}`, `lug_nuts_${e}_r`], hidden: true },
  ['bothWheels' + E]: { name: `Both ${e} wheels`, file: 'wheels', nodes: ['wheel', 'tire', 'sidewall_text', 'wheel_cap', 'valve'].flatMap(n => [`${n}_${e}`, `${n}_${e}_r`]), hidden: true },
});
export default {
  brakeReservoirCap: { name: 'Brake fluid reservoir cap', nodes: ['brake_reservoir_cap'], axis: [0, 1, 0], specs: [['Fluid', 'DOT 3'], ['Opens', 'Counterclockwise']] },
  bleedFluidOld: { name: 'Old brake fluid', file: 'bleed', nodes: ['bleed_fluid_old'], spare: true },
  bleedFluidLow: { name: 'Rest of the old brake fluid', file: 'bleed', nodes: ['bleed_fluid_low'], spare: true },
  bleedFluidNew: { name: 'New brake fluid', file: 'bleed', nodes: ['bleed_fluid_new'], spare: true, specs: [['Type', 'DOT 3 (SAE J1703, FMVSS 116)'], ['Never', 'DOT 5'], ['Level', 'MAX']] },
  bleedSyringe: { name: 'Fluid syringe', file: 'bleed', nodes: ['bleed_syringe'], spare: true },
  ...bleedKit('Front', 'front'),
  ...bleedKit('Rear', 'rear'),
  ...bothSides('Front', 'front'),
  ...bothSides('Rear', 'rear'),
};
