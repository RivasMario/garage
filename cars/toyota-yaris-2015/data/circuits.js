// 14 complete 3D-routed electrical circuits for the 2015 Toyota Yaris L 5-Door (XP130, 1NZ-FE, U340E).
// Routing comes from the 2007 Yaris wiring manual (NCP91) and is not confirmed for 2015. Check wire colors and pins on the car.
export { colors } from '../../../data/circuits.js';

export default {
  mainPower: {
    name: 'Battery, fusible link block & dash junction block',
    system: 'Power & grounds',
    look: [0.9, 1.0, 0.7],
    does: 'Battery positive feeds the Engine Room Fusible Link Block (120A ALT, 60A MAIN, 50A EPS, 50A ABS1, 40A HTR, 30A RDI, 30A ST) and routes through the left firewall grommet to the cabin Dash Junction Block.',
    legs: [
      {
        name: 'Battery -> Engine fuse box -> Dash fuse box',
        path: ['battery', 'wire_main_power', 'engine_fuse_box', 'dash_fuse_box'],
      },
      {
        name: 'Negative cable -> Unibody ground',
        branch: true,
        path: ['battery', 'battery_neg_cable', 'unibody_floor'],
      },
    ],
  },

  startingCharging: {
    name: 'Starting (30A ST) & charging (120A ALT)',
    system: 'Power & grounds',
    look: [-0.8, 0.9, 0.7],
    does: 'Heavy cable feeds the starter directly from battery positive while the 1NZ-FE alternator charges the battery back through the 120A ALT fusible link in the engine fuse block.',
    legs: [
      {
        name: 'Battery -> Starter motor & alternator charging loop',
        path: ['battery', 'wire_start_charge', 'starter_yaris', 'alternator_yaris', 'engine_fuse_box'],
      },
    ],
  },

  srsAirbag: {
    name: 'SRS airbags: driver, front sensors & seat side airbags (90-sec rule)',
    system: 'Safety & SRS',
    look: [0.8, 0.9, -0.7],
    does: 'The floor-tunnel Center SRS Sensor connects via yellow safety conduit to both front impact sensors, both front seat side airbags, and up the steering column spiral cable to the driver airbag. Disconnect negative battery and wait 90+ seconds before touching any yellow plug.',
    legs: [
      {
        name: 'Center SRS Sensor -> Spiral cable -> Driver airbag',
        path: ['dash_fuse_box', 'srs_center_sensor', 'wire_srs_airbag', 'spiral_cable', 'driver_airbag'],
      },
      {
        name: 'Front LH/RH crash sensors & front seat side airbags',
        branch: true,
        path: ['srs_center_sensor', 'wire_srs_airbag', 'srs_front_sensor', 'seat_front'],
      },
    ],
  },

  absVsc: {
    name: 'ABS / VSC Skid Control & 4 wheel speed sensors',
    system: 'Safety & SRS',
    look: [-0.7, 0.85, 0.6],
    does: 'Powered by 50A ABS1/30A ABS2 in the engine fuse box, the Skid Control ECU & hydraulic actuator reads all four corner wheel speed sensors along the front fenders and rear floor sills.',
    legs: [
      {
        name: 'Engine fuse box -> ABS actuator -> Front & rear wheel speed sensors',
        path: ['engine_fuse_box', 'abs_actuator', 'wire_abs_vsc', 'wheel_speed_sensor_f', 'wheel_speed_sensor_r'],
      },
    ],
  },

  epsSteering: {
    name: 'Electric Power Steering (50A EPS)',
    system: 'Safety & SRS',
    look: [0.8, 0.85, -0.6],
    does: 'High-current 50A EPS supply runs from the engine fuse block through the left firewall grommet to the under-dash EPS ECU driving the column-mounted electric steering assist motor.',
    legs: [
      {
        name: '50A EPS fusible link -> EPS ECU -> Steering column motor',
        path: ['engine_fuse_box', 'wire_eps_power', 'eps_ecu', 'steering_column'],
      },
    ],
  },

  engineEcm: {
    name: '1NZ-FE ECM, 4 ignition coils & fuel injectors',
    system: 'Engine & transaxle',
    look: [-0.8, 1.0, 0.6],
    does: 'The passenger-fender 1NZ-FE ECM drives all four coil-on-plug ignition coils and sequential fuel injectors through the heat-resistant engine harness loom.',
    legs: [
      {
        name: 'ECM -> 4 ignition coils, spark plugs & injectors',
        path: ['ecm_module', 'wire_1nzfe_ecm', 'ignition_coils', 'spark_plugs', 'engine_1nzfe'],
      },
    ],
  },

  u340eTrans: {
    name: 'U340E automatic transaxle solenoids & P/N switch',
    system: 'Engine & transaxle',
    look: [0.7, 0.8, 0.5],
    does: 'The ECM commands U340E shift solenoids and reads turbine speed and Park/Neutral gear position through the engine-to-transaxle loom.',
    legs: [
      {
        name: 'ECM -> U340E transaxle solenoids & sensors',
        path: ['ecm_module', 'wire_u340e_trans', 'trans_u340e'],
      },
    ],
  },

  obd2Can: {
    name: 'OBD2 Data Link Connector (DLC3) & CAN bus',
    system: 'Engine & transaxle',
    look: [0.9, 0.75, -0.7],
    does: 'Twisted CAN bus lines link the 1NZ-FE ECM, ABS, EPS, and SRS ECUs to the under-dash 16-pin OBD2 DLC3 port.',
    legs: [
      {
        name: 'ECM -> Firewall & dash loom -> OBD2 DLC3',
        path: ['ecm_module', 'wire_obd2_can', 'dash_fuse_box', 'obd2_dlc'],
      },
    ],
  },

  fuelPumpCircuit: {
    name: 'In-tank fuel pump & level sender',
    system: 'Engine & transaxle',
    look: [0.8, 0.7, -0.9],
    does: 'Runs back inside the driver-side floor sill loom and turns across under the rear seat cushion to the in-tank fuel pump and gauge sender.',
    legs: [
      {
        name: 'Dash junction block -> Left floor sill -> Fuel pump module',
        path: ['dash_fuse_box', 'wire_fuel_pump_yaris', 'fuel_pump_module'],
      },
    ],
  },

  exteriorLamps: {
    name: 'Headlights, turn signals & rear taillights',
    system: 'Lights & wipers',
    look: [0.7, 0.9, 0.8],
    does: 'Front headlamp and turn feeds run along the upper radiator core support; rear tail, brake, turn, and reverse feeds run cleanly inside the left floor sill loom to both rear combination lamps.',
    legs: [
      {
        name: 'Engine & dash fuse boxes -> Front headlamps',
        path: ['engine_fuse_box', 'dash_fuse_box', 'wire_exterior_lamps', 'headlight'],
      },
      {
        name: 'Left floor sill -> Rear combination lamps',
        branch: true,
        path: ['dash_fuse_box', 'wire_exterior_lamps', 'taillight'],
      },
    ],
  },

  wipersWashers: {
    name: 'Front windshield & rear hatch wipers',
    system: 'Lights & wipers',
    look: [0.7, 0.9, -0.7],
    does: 'Column stalk feeds the cowl-mounted front wiper motor across the firewall and runs rear hatch wiper power down the left floor sill and through the upper liftgate boot.',
    legs: [
      {
        name: 'Dash fuse box -> Front cowl wiper & rear liftgate wiper',
        path: ['dash_fuse_box', 'wire_wipers_yaris', 'wiper_motor_yaris', 'hatch_liftgate'],
      },
    ],
  },

  coolingHvac: {
    name: 'Radiator cooling fan (30A RDI) & HVAC blower (40A HTR)',
    system: 'HVAC & cooling',
    look: [-0.7, 0.9, 0.7],
    does: '30A RDI drives the electric radiator cooling fan behind the core support while 40A HTR feeds the passenger under-dash HVAC blower motor and resistor.',
    legs: [
      {
        name: '30A RDI -> Electric radiator cooling fan',
        path: ['engine_fuse_box', 'wire_cooling_hvac', 'cooling_fan', 'radiator'],
      },
      {
        name: '40A HTR -> Cabin HVAC blower motor',
        branch: true,
        path: ['dash_fuse_box', 'wire_cooling_hvac', 'hvac_blower_yaris'],
      },
    ],
  },

  doorsDome: {
    name: '4-door lock/window looms & overhead dome lamp (15A DOME)',
    system: 'Interior',
    look: [0.8, 0.85, -0.8],
    does: '15A DOME routes up the driver A-pillar loom to the overhead dome light, while power lock and window feeds branch off both floor sills through all four door jamb boots.',
    legs: [
      {
        name: 'Dash fuse box -> Driver A-pillar -> Overhead dome lamp',
        path: ['dash_fuse_box', 'wire_doors_dome', 'dome_lamp_yaris'],
      },
      {
        name: 'Floor sills -> Front & rear door looms',
        branch: true,
        path: ['dash_fuse_box', 'wire_doors_dome', 'door_front', 'door_rear'],
      },
    ],
  },

  atotoAudio: {
    name: 'ATOTO Android head unit & 6-speaker layout',
    system: 'Audio',
    look: [0.6, 0.85, -1.0],
    does: 'Dash fuse box supplies constant +12 V and ACC to the ATOTO Android head unit. Front channels drive Eclipse SE8262 door speakers and Kicker 46KST2504 A-pillar tweeters (HPF 60 Hz); rear channels drive Pioneer TS-A1682R rear door speakers (HPF 80 Hz).',
    legs: [
      {
        name: 'Dash fuse box -> ATOTO head unit',
        path: ['dash_fuse_box', 'wire_atoto_audio', 'atoto_head_unit'],
      },
      {
        name: 'Front channels -> Eclipse SE8262 doors & Kicker 46KST2504 A-pillar tweeters',
        branch: true,
        path: ['atoto_head_unit', 'wire_atoto_audio', 'front_door_speaker', 'pillar_tweeter'],
      },
      {
        name: 'Rear channels -> Pioneer TS-A1682R rear door speakers',
        branch: true,
        path: ['atoto_head_unit', 'wire_atoto_audio', 'rear_door_speaker'],
      },
    ],
  },
};
