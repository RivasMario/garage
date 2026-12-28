// 3D-routed electrical circuits for the 2015 Toyota Yaris L 5-Door (XP130, 1NZ-FE).
// Every stop highlights real 3D wires, modules, and components from wiring.glb.txt & base.glb.txt.
export { colors } from '../../../data/circuits.js';

export default {
  mainPower: {
    name: 'Battery & main power distribution',
    system: 'Power & grounds',
    look: [0.9, 1.0, 0.7],
    does: 'Battery positive feeds the Engine Room Relay/Fuse Block beside the battery, then passes through the firewall to the Instrument Panel Junction Block (dash fuse box) on the driver side.',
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

  srsAirbag: {
    name: 'Driver SRS airbag & spiral cable (90-sec wait rule)',
    system: 'Safety & SRS',
    look: [0.8, 0.9, -0.7],
    does: 'The Center Airbag Sensor Assembly on the floor tunnel monitors impact sensors and fires the driver steering pad squib through the yellow SRS harness and steering column spiral cable (clockspring). Disconnect negative battery and wait 90+ seconds before unplugging.',
    legs: [
      {
        name: 'Power -> Center SRS Sensor -> Yellow harness -> Spiral cable -> Driver airbag',
        path: [
          'engine_fuse_box',
          'dash_fuse_box',
          'srs_center_sensor',
          'wire_srs_airbag',
          'spiral_cable',
          'driver_airbag',
        ],
      },
    ],
  },

  engineEcmObd2: {
    name: '1NZ-FE ECM, coil-on-plug ignition & OBD2 DLC3',
    system: 'Engine & diagnostics',
    look: [-0.8, 1.0, 0.6],
    does: 'The 1NZ-FE Engine Control Module fires all four individual ignition coils directly and communicates on CAN / OBD2 via the under-dash 16-pin DLC3 port.',
    legs: [
      {
        name: 'ECM -> Four 1NZ-FE coil-on-plug ignition coils',
        path: ['ecm_module', 'wire_1nzfe_ecm', 'ignition_coils', 'spark_plugs'],
      },
      {
        name: 'ECM -> Under-dash OBD2 DLC3 diagnostic port',
        branch: true,
        path: ['ecm_module', 'wire_1nzfe_ecm', 'obd2_dlc'],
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
