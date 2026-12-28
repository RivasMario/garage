// Guided maintenance and repair jobs for the 2015 Toyota Yaris L 5-Door (XP130).
// Ordered by Mario's priority list: urgent rear drum shoes & SRS airbag first, then overdue 120k maintenance.
export default {
  rearBrakeShoes: {
    name: '1. URGENT: Rear drum brake shoes & inspection',
    area: 'rear',
    files: ['base', 'body'],
    part: 'rearBrakeShoes',
    parts: ['rearDrum', 'rearBrakeShoes', 'rearWheelCylinder'],
    sides: true,
    procedures: ['liftRear', 'rearBrakeShoes'],
    related: [['brakeFluidFlush', 'Flush old DOT 3 brake fluid right after inspecting or servicing the rear drums.']],
    view: { from: [14, 5.5, -26], at: [6.2, 3.2, -25.1] },
  },

  driverAirbag: {
    name: '2. Driver SRS airbag (45130-) & spiral cable safe install',
    area: 'cabin',
    files: ['base', 'body', 'wiring'],
    part: 'driverAirbag',
    parts: ['driverAirbag', 'spiralCable', 'steeringWheel', 'srsCenterSensor'],
    procedures: ['disconnectBattery90s', 'driverAirbagInstall', 'reconnectBattery'],
    view: { from: [6, 10.5, -15.5], at: [3.5, 8.8, -10.5] },
  },

  brakeFluidFlush: {
    name: '3. Brake fluid flush (DOT 3 — overdue since Oct 2023)',
    area: 'bay',
    files: ['base', 'body'],
    part: 'brakeMaster',
    parts: ['brakeMaster', 'frontCaliper', 'rearWheelCylinder'],
    procedures: ['liftRear', 'brakeFluidFlush'],
    related: [['rearBrakeShoes', 'Inspect and replace worn rear drum shoes first so you only bleed once if a wheel cylinder leaks.']],
    view: { from: [8, 12.5, -1.0], at: [3.2, 7.8, -2.5] },
  },

  sparkPlugsFilters: {
    name: '4. 120k Tune-up: spark plugs (1NZ-FE), engine & cabin filters',
    area: 'bay',
    files: ['base', 'body', 'wiring'],
    part: 'sparkPlugs',
    parts: ['ignitionCoils', 'sparkPlugs', 'engineAirFilter', 'cabinAirFilter'],
    procedures: ['sparkPlugsAndFilters'],
    view: { from: [-2, 14.5, 7.5], at: [-1.5, 7.6, -0.5] },
  },

  oilChange: {
    name: '5. Engine oil (SAE 0W-20) and filter (1NZ-FE)',
    area: 'under',
    files: ['base', 'body'],
    part: 'oilDrainPlug',
    parts: ['oilDrainPlug', 'oilFilter', 'oilFillCap', 'oilDipstick'],
    procedures: ['liftFront', 'oilChange1nzfe'],
    view: { from: [-7, 2.8, 3.5], at: [-1.8, 3.0, 0.5] },
  },

  transFluid: {
    name: '6. U340E automatic transaxle drain & fill (Toyota ATF WS)',
    area: 'under',
    files: ['base', 'body'],
    part: 'transDrainPlug',
    parts: ['transU340e', 'transDrainPlug', 'transDipstick'],
    procedures: ['liftFront', 'transFluidDrainFill'],
    view: { from: [7, 2.8, 2.5], at: [2.1, 3.2, -0.3] },
  },

  frontStruts: {
    name: 'Front struts & rear shocks (future lift prep)',
    area: 'under',
    files: ['base', 'body'],
    part: 'frontStrut',
    parts: ['frontStrut', 'rearShock'],
    sides: true,
    procedures: ['liftFront', 'frontStrutsRearShocks'],
    view: { from: [12, 6.0, 3.5], at: [5.4, 5.5, -0.2] },
  },

  atotoRecovery: {
    name: 'ATOTO Android head unit boot-loop & 6-speaker audio check',
    area: 'cabin',
    files: ['base', 'body', 'wiring'],
    part: 'atotoHeadUnit',
    parts: ['atotoHeadUnit', 'frontDoorSpeaker', 'pillarTweeter', 'rearDoorSpeaker', 'dashFuseBox', 'wireAtotoAudio'],
    procedures: [],
    view: { from: [1.5, 10.5, -14.5], at: [0, 8.2, -8.5] },
  },
};
