// Parts of the 2015 Toyota Yaris L 5-Door Hatchback (XP130, 1.5L 1NZ-FE, U340E).
// Values first came from a 2007 Yaris manual. See car-src/toyota-yaris-2015/README.md for those checked against 2015 sources.
import details from './details.js';
import joins from './joins.js';

const parts = {
  // ---- Outer body (body.glb.txt, shell: true) ----
  hood: { name: 'Hood', file: 'body', nodes: ['hood'] },
  fenderFront: { name: 'Front fender', file: 'body', nodes: ['fender_front'] },
  bumperFront: { name: 'Front bumper cover and grille', file: 'body', nodes: ['bumper_front'], specs: [['Paint code', '1G3 Magnetic Gray Metallic (confirmed on Yaris exterior scan)']] },
  headlight: { name: 'Headlamp assembly', number: 'Toyota 90084-98033 (halogen bulb)', file: 'body', nodes: ['headlight'] },
  rearQuarter: { name: 'Rear quarter panel', file: 'body', area: 'rear', nodes: ['rear_quarter'] },
  bodyShell: { name: '5-door hatchback unibody shell', file: 'body', area: 'cabin', shell: true, nodes: ['body_shell'] },
  windshield: { name: 'Windshield', file: 'body', area: 'cabin', shell: true, nodes: ['windshield'] },
  doorFront: { name: 'Front door', file: 'body', area: 'cabin', shell: true, nodes: ['door_front'] },
  doorRear: { name: 'Rear door (5-door hatchback)', file: 'body', area: 'rear', nodes: ['door_rear'], specs: [['Donor fit', '2012–2018 Yaris 5-door hatchback only (never iA or 2020 Mazda-based)']] },
  sideGlass: { name: 'Side window glass', file: 'body', area: 'cabin', shell: true, nodes: ['side_glass'] },
  mirror: { name: 'Side mirror', file: 'body', area: 'cabin', shell: true, nodes: ['mirror'] },
  hatchLiftgate: { name: 'Rear hatch / liftgate', file: 'body', area: 'rear', nodes: ['hatch_liftgate'] },
  bumperRear: { name: 'Rear bumper cover', file: 'body', area: 'rear', nodes: ['bumper_rear'], specs: [['Donor fit', '2015–2017 Yaris 5-door hatchback (paint 1G3)', 'check']] },
  taillight: { name: 'Rear combination lamp', file: 'body', area: 'rear', nodes: ['taillight'] },

  // ---- Chassis, suspension & brakes (base.glb.txt) ----
  unibodyFloor: { name: 'Unibody floor pan, subframe and pinch welds', area: 'under', nodes: ['unibody_floor'], specs: [['Wheelbase', '98.8 in (251 cm)']] },
  wheelFront: { name: 'Front wheel and tire', nodes: ['wheel_front'], axis: [1, 0, 0], specs: [['Tire size', 'P175/65R15', 'check'], ['Wheels', '15 in steel wheels with black multi-spoke covers (confirmed on Yaris scan)'], ['Bolt pattern', '4 x 100 mm'], ['Lug nut torque', '76 ft-lb (103 N·m)']] },
  wheelRear: { name: 'Rear wheel and tire', area: 'rear', nodes: ['wheel_rear'], axis: [1, 0, 0], specs: [['Lug nut torque', '76 ft-lb (103 N·m)']] },
  frontRotor: { name: 'Front ventilated brake rotor', number: 'Toyota 43512-52130', area: 'under', nodes: ['front_rotor'], specs: [['Standard thickness', '22.0 mm (0.866 in)'], ['Minimum thickness', '19.0 mm (0.748 in)']] },
  frontCaliper: { name: 'Front disc brake caliper', number: 'Toyota 04465-52260 (L front pads)', area: 'under', nodes: ['front_caliper'], specs: [['Front pads (L w/ rear drums)', 'Toyota 04465-52260 (do not use SE rear-disc 04465-52310)'], ['Pad lining std / min', '12.0 mm / 1.0 mm'], ['Bleeder plug torque', '73 in-lb (8.3 N·m)']] },
  frontStrut: { name: 'Front MacPherson strut and coil spring', number: 'Toyota 48609-0D041 (mount) / 48820-52040 (link)', area: 'under', nodes: ['front_strut'], axis: [0, 1, 0], specs: [['Strut-to-knuckle bolts', '121 ft-lb (164 N·m)'], ['Upper mount-to-body nuts', '41 ft-lb (55 N·m)'], ['Sway bar link nut', '55 ft-lb (74 N·m)'], ['Brake hose bracket bolt', '22 ft-lb (29 N·m)']] },
  frontLowerArm: { name: 'Front lower control arm', area: 'under', nodes: ['front_lower_arm'] },
  rearAxleBeam: { name: 'Rear torsion-beam axle', area: 'rear', nodes: ['rear_axle_beam'] },
  rearShock: { name: 'Rear shock absorber and coil spring', area: 'rear', nodes: ['rear_shock'], axis: [0, 1, 0], specs: [['Lower bolt (to axle beam)', '36 ft-lb (49 N·m)'], ['Upper stem nut', '18 ft-lb (25 N·m)']] },
  rearDrum: { name: 'Rear brake drum (200 mm)', number: 'Toyota 42431-52070', area: 'rear', nodes: ['rear_drum'], specs: [['Standard inside diameter', '200.0 mm (7.874 in)'], ['Maximum inside diameter', '201.0 mm (7.913 in)']] },
  rearBrakeShoes: { name: 'Rear drum brake shoes and hardware', number: 'Toyota 04495-52170 (springs 04942-52050)', area: 'rear', nodes: ['rear_brake_shoes'], specs: [['Standard lining thickness', '4.0 mm (0.157 in)'], ['Minimum lining thickness', '1.0 mm (0.039 in)']] },
  rearWheelCylinder: { name: 'Rear brake wheel cylinder', number: 'Toyota 47570-02020 (LH) / 47550-20211 (RH)', area: 'rear', nodes: ['rear_wheel_cylinder'], specs: [['Mounting bolts', '7 ft-lb (9.8 N·m)'], ['Brake tube flare nut', '11 ft-lb (15 N·m)'], ['Bleeder plug torque', '75 in-lb (8.5 N·m)']] },

  // ---- 1.5L 1NZ-FE Engine & U340E Transaxle ----
  engine1nzfe: { name: '1.5L 1NZ-FE inline-4 engine', number: 'Toyota 16100-29158 (water pump) / 90916-03093 (t-stat)', nodes: ['engine_1nzfe'], specs: [['Valve cover gasket / MAF', 'Toyota 11213-21011 / Toyota 22204-22010'], ['Engine oil grade', 'SAE 5W-30'], ['Oil capacity w/ filter', '3.9 qt (3.7 L) — verify on dipstick']] },
  ignitionCoils: { name: 'Ignition coils (4x coil-on-plug)', number: 'Toyota 90919-02265', nodes: ['ignition_coils'], axis: [0, 1, 0], specs: [['Hold-down bolt torque', '80 in-lb (9.0 N·m)']] },
  sparkPlugs: { name: 'Iridium spark plugs (set of 4)', number: 'Toyota 90080-91184 (90919-01240 / SK16R11)', nodes: ['spark_plugs'], axis: [0, 1, 0], specs: [['Torque', '13 ft-lb (18 N·m)'], ['New gap', '0.039–0.043 in (1.0–1.1 mm)'], ['Max used gap', '0.051 in (1.3 mm)'], ['Interval', '120,000 miles']] },
  engineAirFilter: { name: 'Engine air cleaner box and filter', number: 'Toyota 17801-0T030 (17801-21050)', nodes: ['engine_air_filter'] },
  oilPan: { name: 'Engine oil pan', area: 'under', nodes: ['oil_pan'] },
  oilDrainPlug: { name: 'Engine oil drain plug', area: 'under', nodes: ['oil_drain_plug'], axis: [0, -1, 0], specs: [['Torque', '28 ft-lb (38 N·m)'], ['Gasket', 'Replace crush washer at every change']] },
  oilFilter: { name: 'Spin-on engine oil filter', number: 'Toyota 90915-YZZN1 (90915-10003)', area: 'under', nodes: ['oil_filter'], axis: [0, -1, 0], specs: [['Torque', '10 ft-lb (13 N·m) or 3/4 turn after gasket contact']] },
  oilFillCap: { name: 'Engine oil filler cap', number: 'Toyota 12180-38030', nodes: ['oil_fill_cap'], axis: [0, 1, 0] },
  oilDipstick: { name: 'Engine oil dipstick', number: 'Toyota 15301-21062', nodes: ['oil_dipstick'] },
  transU340e: { name: 'U340E 4-speed automatic transaxle', number: 'Toyota 35330-0W021 (strainer) / 35168-52020 (gasket)', area: 'under', nodes: ['trans_u340e'], specs: [['Fluid', 'Toyota Genuine ATF WS (00289-ATFWS) only', 'check'], ['Verify', 'Confirm auto U340E vs manual C50 before buying fluid', 'check']] },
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
  cabinAirFilter: { name: 'Cabin air filter (behind glove box)', number: 'Toyota 87139-YZZ82', area: 'cabin', nodes: ['cabin_air_filter'] },
  steeringColumn: { name: 'Steering column assembly', area: 'cabin', nodes: ['steering_column'] },
  spiralCable: { name: 'Spiral cable (clockspring)', area: 'cabin', nodes: ['spiral_cable'], specs: [['Rule', 'Keep wheels straight and center tape/marks aligned before installing wheel']] },
  steeringWheel: { name: 'LE multi-button steering wheel', area: 'cabin', nodes: ['steering_wheel'], axis: [0, 0, -1], specs: [['Center lock nut torque', '37 ft-lb (50 N·m)']] },
  driverAirbag: { name: 'Driver SRS airbag (steering pad)', area: 'cabin', nodes: ['driver_airbag'], axis: [1, 0, 0], specs: [['Part family', 'Used OEM Toyota 45130- matching LE wheel shape and plugs', 'check'], ['Mounting', 'Three spring clips, no screws', 'check'], ['Discharge wait', '90+ seconds after battery negative disconnect']] },
  atotoHeadUnit: { name: 'ATOTO Android head unit', area: 'cabin', nodes: ['atoto_head_unit'], specs: [['ADB recovery port', '6688 (re-enable disabled packages before factory reset)'], ['High-pass crossovers', 'Front 60 Hz, Rear 80 Hz']] },
  frontDoorSpeaker: { name: 'Front door speaker (Eclipse SE8262)', area: 'cabin', nodes: ['front_door_speaker'] },
  pillarTweeter: { name: 'A-pillar tweeter (Kicker 46KST2504)', area: 'cabin', nodes: ['pillar_tweeter'] },
  rearDoorSpeaker: { name: 'Rear door speaker (Pioneer TS-A1682R)', area: 'cabin', nodes: ['rear_door_speaker'] },
  seatFront: { name: 'Front bucket seat (with side airbag)', area: 'cabin', nodes: ['seat_front'], specs: [['Rule', 'Keep factory-style Toyota seats so side SRS airbags stay intact']] },
  seatRear: { name: '60/40 folding rear seat', area: 'cabin', nodes: ['seat_rear'] },

  // ---- 3D Electrical modules, sensors, black looms & routed wires (wiring.glb.txt) ----
  engineFuseBox: { name: 'Engine room relay & fusible link block', file: 'wiring', area: 'bay', nodes: ['engine_fuse_box'], specs: [['Main fusible links', '120A ALT, 60A MAIN, 50A EPS, 50A ABS1, 40A HTR, 30A RDI, 30A ST', 'check']] },
  dashFuseBox: { name: 'Instrument panel junction block (dash fuses)', file: 'wiring', area: 'cabin', nodes: ['dash_fuse_box'] },
  ecmModule: { name: 'Engine Control Module (1NZ-FE ECM)', file: 'wiring', area: 'bay', nodes: ['ecm_module'] },
  absActuator: { name: 'Skid Control ECU with ABS/VSC actuator', file: 'wiring', area: 'bay', nodes: ['abs_actuator'] },
  epsEcu: { name: 'Electric Power Steering (EPS) ECU', file: 'wiring', area: 'cabin', nodes: ['eps_ecu'], specs: [['Main fuse', '50A EPS', 'check']] },
  alternatorYaris: { name: '1NZ-FE alternator (generator)', file: 'wiring', area: 'bay', nodes: ['alternator_yaris'], specs: [['Main fuse', '120A ALT', 'check']] },
  starterYaris: { name: 'Starter motor and solenoid', file: 'wiring', area: 'bay', nodes: ['starter_yaris'], specs: [['Relay fuse', '30A ST', 'check']] },
  coolingFan: { name: 'Electric radiator cooling fan motor', file: 'wiring', area: 'bay', nodes: ['cooling_fan'], specs: [['Fuse', '30A RDI', 'check']] },
  wiperMotorYaris: { name: 'Front windshield wiper motor', file: 'wiring', area: 'bay', nodes: ['wiper_motor_yaris'] },
  hvacBlowerYaris: { name: 'Cabin HVAC blower motor & resistor', file: 'wiring', area: 'cabin', nodes: ['hvac_blower_yaris'], specs: [['Fuse', '40A HTR', 'check']] },
  srsCenterSensor: { name: 'Center SRS Airbag Sensor Assembly', file: 'wiring', area: 'cabin', nodes: ['srs_center_sensor'] },
  srsFrontSensor: { name: 'Front SRS impact sensor', file: 'wiring', area: 'bay', nodes: ['srs_front_sensor'] },
  obd2Dlc: { name: 'OBD2 Data Link Connector (DLC3)', file: 'wiring', area: 'cabin', nodes: ['obd2_dlc'] },
  fuelPumpModule: { name: 'In-tank fuel pump & level sender module', file: 'wiring', area: 'rear', nodes: ['fuel_pump_module'] },
  domeLampYaris: { name: 'Overhead cabin dome lamp', file: 'wiring', area: 'cabin', nodes: ['dome_lamp_yaris'], specs: [['Fuse', '15A DOME', 'check']] },
  wheelSpeedSensorF: { name: 'Front ABS/VSC wheel speed sensor', file: 'wiring', area: 'under', nodes: ['wheel_speed_sensor_f'] },
  wheelSpeedSensorR: { name: 'Rear ABS/VSC wheel speed sensor', file: 'wiring', area: 'rear', nodes: ['wheel_speed_sensor_r'] },
  wireLoomEngineRoom: { name: 'Engine room main harness loom & firewall grommets', file: 'wiring', area: 'bay', nodes: ['wire_loom_engine_room'] },
  wireLoom1nzfe: { name: '1NZ-FE engine & U340E transaxle harness loom', file: 'wiring', area: 'bay', nodes: ['wire_loom_1nzfe'] },
  wireLoomDash: { name: 'Instrument panel crossbar harness loom', file: 'wiring', area: 'cabin', nodes: ['wire_loom_dash'] },
  wireLoomFloorBody: { name: 'Floor sill, 4-door, A-pillar & rear hatch harness loom', file: 'wiring', area: 'cabin', nodes: ['wire_loom_floor_body'] },
  wireMainPower: { name: 'Main battery-to-fuse-box power cable', file: 'wiring', area: 'bay', nodes: ['wire_main_power'], colors: ['R', 'W'], specs: [['Runs from', 'Battery + -> Engine fuse box'], ['Runs to', 'Dash junction block'], ['Carries', '12 V main supply']] },
  wireStartCharge: { name: 'Starter cranking & alternator charging cables', file: 'wiring', area: 'bay', nodes: ['wire_start_charge'], colors: ['B', 'W'], specs: [['Runs from', 'Battery + & 120A ALT fusible link'], ['Runs to', 'Starter B & Alternator B'], ['Carries', 'Cranking & charging current']] },
  wire1nzfeEcm: { name: '1NZ-FE ignition coils, injectors & ECM harness', file: 'wiring', area: 'bay', nodes: ['wire_1nzfe_ecm'], colors: ['G', 'O'], specs: [['Runs from', '1NZ-FE ECM'], ['Runs to', '4 ignition coils & 4 fuel injectors'], ['Carries', 'Ignition & injector control']] },
  wireU340eTrans: { name: 'U340E automatic transaxle solenoid & P/N switch wires', file: 'wiring', area: 'bay', nodes: ['wire_u340e_trans'], colors: ['V'], specs: [['Runs from', 'ECM'], ['Runs to', 'U340E shift solenoids & Park/Neutral switch'], ['Carries', 'Shift & gear-position signals']] },
  wireObd2Can: { name: 'OBD2 DLC3 & CAN bus diagnostic wires', file: 'wiring', area: 'cabin', nodes: ['wire_obd2_can'], colors: ['L', 'W'], specs: [['Runs from', 'ECM & Dash junction block'], ['Runs to', 'Under-dash 16-pin DLC3'], ['Carries', 'CAN H/L data, +12 V & ground']] },
  wireSrsAirbag: { name: 'Yellow SRS airbag harness (front, column & side seats)', file: 'wiring', area: 'cabin', nodes: ['wire_srs_airbag'], colors: ['Y'], specs: [['Runs from', 'Center SRS sensor'], ['Runs to', 'Front sensors, spiral cable/driver airbag & front seat side airbags'], ['Carries', 'SRS squib & crash sensor circuits — wait 90+ sec']] },
  wireAbsVsc: { name: 'ABS/VSC actuator & 4-corner wheel speed sensor wires', file: 'wiring', area: 'under', nodes: ['wire_abs_vsc'], colors: ['BR', 'P', 'G', 'GY'], specs: [['Runs from', 'Skid Control ABS/VSC actuator'], ['Runs to', 'All 4 wheel speed sensors'], ['Carries', '4-wheel speed signals']] },
  wireEpsPower: { name: 'Electric Power Steering (EPS) high-current power wires', file: 'wiring', area: 'cabin', nodes: ['wire_eps_power'], colors: ['L'], specs: [['Runs from', '50A EPS fusible link'], ['Runs to', 'EPS ECU & steering column motor'], ['Carries', 'High-current steering assist power']] },
  wireExteriorLamps: { name: 'Headlamps, turn signals & rear combination lamp wires', file: 'wiring', area: 'bay', nodes: ['wire_exterior_lamps'], colors: ['R', 'O', 'BR', 'G'], specs: [['Runs from', 'Dash & engine fuse blocks'], ['Runs to', 'Front headlamps & rear taillights'], ['Carries', 'Headlight, park, brake, turn & reverse power']] },
  wireCoolingHvac: { name: 'Radiator cooling fan & cabin HVAC blower wires', file: 'wiring', area: 'bay', nodes: ['wire_cooling_hvac'], colors: ['G', 'O'], specs: [['Runs from', '30A RDI & 40A HTR fuses'], ['Runs to', 'Cooling fan motor & cabin blower motor'], ['Carries', 'Fan & HVAC blower power']] },
  wireWipersYaris: { name: 'Front windshield & rear hatch wiper wires', file: 'wiring', area: 'bay', nodes: ['wire_wipers_yaris'], colors: ['L', 'P'], specs: [['Runs from', 'Column wiper stalk & dash fuse block'], ['Runs to', 'Front cowl wiper & rear liftgate wiper'], ['Carries', 'Wiper motor & washer pump power']] },
  wireFuelPumpYaris: { name: 'Fuel pump & level sender floor harness', file: 'wiring', area: 'rear', nodes: ['wire_fuel_pump_yaris'], colors: ['V'], specs: [['Runs from', 'EFI / C/OPN relay'], ['Runs to', 'Under-rear-seat fuel pump module'], ['Carries', '12 V fuel pump power & gauge level']] },
  wireDoorsDome: { name: '4-door lock/window looms & overhead dome lamp wires', file: 'wiring', area: 'cabin', nodes: ['wire_doors_dome'], colors: ['W', 'R'], specs: [['Runs from', 'Dash junction block (15A DOME & door fuses)'], ['Runs to', 'All 4 door jamb looms & roof dome lamp'], ['Carries', 'Cabin lighting & door lock/window feeds']] },
  wireAtotoAudio: { name: 'ATOTO power & 6-speaker audio harness', file: 'wiring', area: 'cabin', nodes: ['wire_atoto_audio'], colors: ['R', 'L', 'W', 'GY'], specs: [['Runs from', 'Dash fuse block & ATOTO head unit'], ['Runs to', 'Eclipse front doors, Kicker A-pillars & Pioneer rear doors'], ['Carries', 'Power & 6-speaker audio']] },
};

for (const [id, p] of Object.entries(parts)) {
  if (details[id]) p.details = details[id];
  if (joins[id]) p.joins = joins[id];
}

export default parts;
