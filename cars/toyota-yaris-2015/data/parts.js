// Parts of the 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E).
// Torques and specs verified from the 2015 Toyota Yaris Factory Repair Manual (Service Specifications).
import details from './details.js';
import joins from './joins.js';

const parts = {
  // ---- Outer body (body.glb.txt, shell: true) ----
  hood: { name: 'Hood', file: 'body', nodes: ['hood'] },
  fenderFront: { name: 'Front fender', file: 'body', nodes: ['fender_front'] },
  bumperFront: { name: 'Front bumper cover and grille', file: 'body', nodes: ['bumper_front'], specs: [['Paint code', '1G3 Magnetic Gray Metallic (verify door placard)', 'check']] },
  headlight: { name: 'Headlamp assembly', file: 'body', nodes: ['headlight'] },
  rearQuarter: { name: 'Rear quarter panel', file: 'body', area: 'rear', nodes: ['rear_quarter'] },
  bodyShell: { name: '5-door hatchback unibody shell', file: 'body', area: 'cabin', nodes: ['body_shell'] },
  windshield: { name: 'Windshield', file: 'body', area: 'cabin', nodes: ['windshield'] },
  doorFront: { name: 'Front door', file: 'body', area: 'cabin', nodes: ['door_front'] },
  doorRear: { name: 'Rear door (5-door hatchback)', file: 'body', area: 'rear', nodes: ['door_rear'], specs: [['Donor fit', '2012–2018 Yaris 5-door hatchback only (never iA or 2020 Mazda-based)']] },
  sideGlass: { name: 'Side window glass', file: 'body', area: 'cabin', nodes: ['side_glass'] },
  mirror: { name: 'Side mirror', file: 'body', area: 'cabin', nodes: ['mirror'] },
  hatchLiftgate: { name: 'Rear hatch / liftgate', file: 'body', area: 'rear', nodes: ['hatch_liftgate'] },
  bumperRear: { name: 'Rear bumper cover', file: 'body', area: 'rear', nodes: ['bumper_rear'], specs: [['Donor fit', '2015–2017 Yaris 5-door hatchback (paint 1G3)', 'check']] },
  taillight: { name: 'Rear combination lamp', file: 'body', area: 'rear', nodes: ['taillight'] },

  // ---- Chassis, suspension & brakes (base.glb.txt) ----
  unibodyFloor: { name: 'Unibody floor pan, subframe and pinch welds', area: 'under', nodes: ['unibody_floor'], specs: [['Wheelbase', '98.8 in (251 cm)']] },
  wheelFront: { name: 'Front wheel and tire', nodes: ['wheel_front'], axis: [1, 0, 0], specs: [['Tire size', 'P175/65R15', 'check'], ['Bolt pattern', '4 x 100 mm'], ['Lug nut torque', '76 ft-lb (103 N·m)']] },
  wheelRear: { name: 'Rear wheel and tire', area: 'rear', nodes: ['wheel_rear'], axis: [1, 0, 0], specs: [['Lug nut torque', '76 ft-lb (103 N·m)']] },
  frontRotor: { name: 'Front ventilated brake rotor', area: 'under', nodes: ['front_rotor'], specs: [['Standard thickness', '22.0 mm (0.866 in)'], ['Minimum thickness', '19.0 mm (0.748 in)']] },
  frontCaliper: { name: 'Front disc brake caliper', area: 'under', nodes: ['front_caliper'], specs: [['Pad lining std / min', '12.0 mm / 1.0 mm'], ['Bleeder plug torque', '73 in-lb (8.3 N·m)']] },
  frontStrut: { name: 'Front MacPherson strut and coil spring', area: 'under', nodes: ['front_strut'], axis: [0, 1, 0], specs: [['Strut-to-knuckle bolts', '121 ft-lb (164 N·m)'], ['Upper mount-to-body nuts', '41 ft-lb (55 N·m)'], ['Sway bar link nut', '55 ft-lb (74 N·m)'], ['Brake hose bracket bolt', '22 ft-lb (29 N·m)']] },
  frontLowerArm: { name: 'Front lower control arm', area: 'under', nodes: ['front_lower_arm'] },
  rearAxleBeam: { name: 'Rear torsion-beam axle', area: 'rear', nodes: ['rear_axle_beam'] },
  rearShock: { name: 'Rear shock absorber and coil spring', area: 'rear', nodes: ['rear_shock'], axis: [0, 1, 0], specs: [['Lower bolt (to axle beam)', '36 ft-lb (49 N·m)'], ['Upper stem nut', '18 ft-lb (25 N·m)']] },
  rearDrum: { name: 'Rear brake drum (200 mm)', area: 'rear', nodes: ['rear_drum'], specs: [['Standard inside diameter', '200.0 mm (7.874 in)'], ['Maximum inside diameter', '201.0 mm (7.913 in)']] },
  rearBrakeShoes: { name: 'Rear drum brake shoes and hardware', area: 'rear', nodes: ['rear_brake_shoes'], specs: [['Standard lining thickness', '4.0 mm (0.157 in)'], ['Minimum lining thickness', '1.0 mm (0.039 in)']] },
  rearWheelCylinder: { name: 'Rear brake wheel cylinder', area: 'rear', nodes: ['rear_wheel_cylinder'], specs: [['Mounting bolts', '7 ft-lb (9.8 N·m)'], ['Brake tube flare nut', '11 ft-lb (15 N·m)'], ['Bleeder plug torque', '73 in-lb (8.3 N·m)']] },

  // ---- 1.5L 1NZ-FE Engine & U340E Transaxle ----
  engine1nzfe: { name: '1.5L 1NZ-FE inline-4 engine', nodes: ['engine_1nzfe'], specs: [['Engine oil grade', 'SAE 0W-20 full synthetic only'], ['Oil capacity w/ filter', '3.9 qt (3.7 L) — verify on dipstick']] },
  ignitionCoils: { name: 'Ignition coils (4x coil-on-plug)', nodes: ['ignition_coils'], axis: [0, 1, 0], specs: [['Hold-down bolt torque', '80 in-lb (9.0 N·m)']] },
  sparkPlugs: { name: 'Iridium spark plugs (set of 4)', number: 'DENSO SK16R11 / NGK IFR5A11', nodes: ['spark_plugs'], axis: [0, 1, 0], specs: [['Torque', '13 ft-lb (18 N·m)'], ['New gap', '0.039–0.043 in (1.0–1.1 mm)'], ['Max used gap', '0.051 in (1.3 mm)'], ['Interval', '120,000 miles']] },
  engineAirFilter: { name: 'Engine air cleaner box and filter', nodes: ['engine_air_filter'] },
  oilPan: { name: 'Engine oil pan', area: 'under', nodes: ['oil_pan'] },
  oilDrainPlug: { name: 'Engine oil drain plug', area: 'under', nodes: ['oil_drain_plug'], axis: [0, -1, 0], specs: [['Torque', '27.6 ft-lb (37.5 N·m)'], ['Gasket', 'Replace crush washer at every change']] },
  oilFilter: { name: 'Spin-on engine oil filter', area: 'under', nodes: ['oil_filter'], axis: [0, -1, 0], specs: [['Torque', '9.5 ft-lb (13 N·m) or 3/4 turn after gasket contact']] },
  oilFillCap: { name: 'Engine oil filler cap (0W-20)', nodes: ['oil_fill_cap'], axis: [0, 1, 0] },
  oilDipstick: { name: 'Engine oil dipstick', nodes: ['oil_dipstick'] },
  transU340e: { name: 'U340E 4-speed automatic transaxle', area: 'under', nodes: ['trans_u340e'], specs: [['Fluid', 'Toyota Genuine ATF WS only', 'check'], ['Verify', 'Confirm auto U340E vs manual C50 before buying fluid', 'check']] },
  transDrainPlug: { name: 'Transaxle drain plug', area: 'under', nodes: ['trans_drain_plug'], axis: [0, -1, 0], specs: [['Torque', '36 ft-lb (49 N·m)']] },
  transDipstick: { name: 'Automatic transaxle dipstick (ATF WS)', nodes: ['trans_dipstick'] },
  radiator: { name: 'Radiator and cooling fan', nodes: ['radiator'], specs: [['Coolant', 'Toyota Super Long Life Coolant (pink, 50/50)']] },
  coolantReservoir: { name: 'Coolant expansion reservoir', nodes: ['coolant_reservoir'] },
  brakeMaster: { name: 'Brake master cylinder and reservoir', nodes: ['brake_master'], specs: [['Fluid', 'DOT 3 (FMVSS No. 116)']] },
  battery: { name: '12 V battery', nodes: ['battery'], specs: [['Good resting voltage', '12.4 V or more']] },
  batteryNegCable: { name: 'Negative battery terminal clamp', nodes: ['battery_neg_cable'], axis: [0, 1, 0], specs: [['Terminal nut torque', '48 in-lb (5.4 N·m)']] },
  exhaustSystem: { name: 'Exhaust pipe and rear muffler', area: 'under', nodes: ['exhaust_system'] },

  // ---- Interior, SRS Airbag & ATOTO Audio ----
  dashboard: { name: 'Instrument panel (dashboard)', area: 'cabin', nodes: ['dashboard'] },
  cabinAirFilter: { name: 'Cabin air filter (behind glove box)', area: 'cabin', nodes: ['cabin_air_filter'] },
  steeringColumn: { name: 'Steering column assembly', area: 'cabin', nodes: ['steering_column'] },
  spiralCable: { name: 'Spiral cable (clockspring)', area: 'cabin', nodes: ['spiral_cable'], specs: [['Rule', 'Keep wheels straight and center tape/marks aligned before installing wheel']] },
  steeringWheel: { name: 'LE multi-button steering wheel', area: 'cabin', nodes: ['steering_wheel'], axis: [0, 0, -1], specs: [['Center lock nut torque', '37 ft-lb (50 N·m)']] },
  driverAirbag: { name: 'Driver SRS airbag (steering pad)', area: 'cabin', nodes: ['driver_airbag'], axis: [1, 0, 0], specs: [['Part family', 'Used OEM Toyota 45130- matching LE wheel shape and plugs', 'check'], ['Retaining screws (T30)', '78 in-lb (8.8 N·m)'], ['Discharge wait', '90+ seconds after battery negative disconnect']] },
  atotoHeadUnit: { name: 'ATOTO Android head unit', area: 'cabin', nodes: ['atoto_head_unit'], specs: [['ADB recovery port', '6688 (re-enable disabled packages before factory reset)'], ['High-pass crossovers', 'Front 60 Hz, Rear 80 Hz']] },
  frontDoorSpeaker: { name: 'Front door speaker (Eclipse SE8262)', area: 'cabin', nodes: ['front_door_speaker'] },
  pillarTweeter: { name: 'A-pillar tweeter (Kicker 46KST2504)', area: 'cabin', nodes: ['pillar_tweeter'] },
  rearDoorSpeaker: { name: 'Rear door speaker (Pioneer TS-A1682R)', area: 'cabin', nodes: ['rear_door_speaker'] },
  seatFront: { name: 'Front bucket seat (with side airbag)', area: 'cabin', nodes: ['seat_front'], specs: [['Rule', 'Keep factory-style Toyota seats so side SRS airbags stay intact']] },
  seatRear: { name: '60/40 folding rear seat', area: 'cabin', nodes: ['seat_rear'] },

  // ---- 3D Electrical modules & routed harnesses (wiring.glb.txt) ----
  engineFuseBox: { name: 'Engine room relay & fuse block', file: 'wiring', area: 'bay', nodes: ['engine_fuse_box'] },
  dashFuseBox: { name: 'Instrument panel junction block (dash fuses)', file: 'wiring', area: 'cabin', nodes: ['dash_fuse_box'] },
  ecmModule: { name: 'Engine Control Module (1NZ-FE ECM)', file: 'wiring', area: 'bay', nodes: ['ecm_module'] },
  srsCenterSensor: { name: 'Center SRS Airbag Sensor Assembly', file: 'wiring', area: 'cabin', nodes: ['srs_center_sensor'] },
  obd2Dlc: { name: 'OBD2 Data Link Connector (DLC3)', file: 'wiring', area: 'cabin', nodes: ['obd2_dlc'] },
  wireSrsAirbag: { name: 'Yellow SRS airbag harness', file: 'wiring', area: 'cabin', nodes: ['wire_srs_airbag'] },
  wireMainPower: { name: 'Main battery-to-fuse-box power cable', file: 'wiring', area: 'bay', nodes: ['wire_main_power'] },
  wire1nzfeEcm: { name: '1NZ-FE ignition & OBD2 CAN harness', file: 'wiring', area: 'bay', nodes: ['wire_1nzfe_ecm'] },
  wireAtotoAudio: { name: 'ATOTO power & 6-speaker audio harness', file: 'wiring', area: 'cabin', nodes: ['wire_atoto_audio'] },
};

for (const [id, p] of Object.entries(parts)) {
  if (details[id]) p.details = details[id];
  if (joins[id]) p.joins = joins[id];
}

export default parts;
