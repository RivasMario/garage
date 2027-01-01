// Complete 3D-routed, factory-verified wiring circuits for the 1995 GMC Sonoma Regular Cab (Queenie — 4.3L VIN Z, 4L60-E).
// Every stop highlights real 3D wires, connectors, modules and grounds from Mitchell 1995 GMC Sonoma diagrams.
export { colors } from '../../../data/circuits.js';

export default {
  powerDistribution: {
    name: 'Power distribution & fusible links (Fig. 43)',
    system: 'Power & grounds',
    look: [0.9, 1.0, 0.7],
    does: 'Battery positive feeds the alternator through fusible link G (12 ga rust) and the engine-bay junction block through fusible link F (12 ga blue). Five 16-ga black fusible links (A–E) at the junction block feed the interior fuse block and ignition switch.',
    legs: [
      {
        name: 'Battery -> Alternator -> Junction Block',
        path: ['battery', 'battery_pos_cable', 'wire_bat_to_alt', 'alternator', 'wire_alt_to_jb', 'junction_block'],
      },
      {
        name: 'Fusible links D & E -> Interior fuse block (always hot)',
        branch: true,
        path: [
          'junction_block',
          'conn_c100',
          'wire_jb_to_fuse',
          { node: 'fuse_block', name: 'Fuses 1 (STOP-HAZ), 2 (HORN-DIM), 3 (T/L-CTSY), 7 (PWR AUX), 9 (ECM BATT), 13 (RDO/BATT)' },
        ],
      },
      {
        name: 'Fusible links B & C -> Ignition switch -> RUN/ACC fuses',
        branch: true,
        path: [
          'junction_block',
          'conn_c100',
          'wire_jb_to_ign',
          'conn_c206',
          { node: 'steering_column', name: 'Ignition switch (ACC / RUN / START)' },
          { node: 'fuse_block', name: 'Fuses 4 (GAUGES), 5 (ENG1), 10 (ECM IGN), 11 (RADIO), 16 (TURN-B/U), 17 (WIPER), 18 (BRAKE), 22 (AIR BAG), 23 (TRANS)' },
        ],
      },
    ],
  },

  groundDistribution: {
    name: 'Master ground points G108–G402 (Figs. 31–32)',
    system: 'Power & grounds',
    look: [0.8, 0.9, 0.6],
    does: 'Battery negative grounds at G119 (lower right engine) and G103. Check the left radiator-support ground (Mitchell G108; 1995 locator lists G125/G130/G180 — front-left crash zone!) and G402 (left rear frame rail) carefully on Queenie.',
    legs: [
      {
        name: 'Battery negative -> G119 engine block',
        path: ['battery', 'battery_neg_cable', 'ground_g119'],
      },
      {
        name: 'G117 — rear of right cylinder head (dash bus, wiper, PCM)',
        path: ['fuse_block', 'wiper_motor', 'pcm_module', 'wire_ground_bus', 'ground_g117'],
      },
      {
        name: 'G114 — rear of left cylinder head (PCM grounds A1/A2)',
        branch: true,
        path: ['pcm_module', 'wire_ground_bus', 'ground_g114'],
      },
      {
        name: 'G108 & G109 — front radiator support (check front-left G108 damage!)',
        branch: true,
        path: ['horn', 'wire_ground_bus', 'ground_g108', 'ground_g109'],
      },
      {
        name: 'G402 — left rear frame rail (all rear exterior lamps)',
        path: ['taillight', 'wire_rear_frame', 'ground_g402'],
      },
    ],
  },

  startingCharging: {
    name: 'Starting, charging & aftermarket remote-start tap (Figs. 54–55)',
    system: 'Power & grounds',
    look: [-0.8, 0.9, 0.7],
    does: 'Heavy battery cable feeds starter B directly. Key START sends 12 V (YEL) through the 4L60-E Park/Neutral switch (PPL) to starter solenoid S. Charging excites alternator L (BRN) via Fuse 4 GAUGES and the cluster BATTERY lamp. Note: Queenie also has an Oct 2026 aftermarket remote start tapped into the steering-column ignition/starter/tach circuits.',
    legs: [
      {
        name: 'Heavy cranking power (Battery -> Starter B)',
        path: ['battery', 'wire_bat_to_starter', 'starter_motor'],
      },
      {
        name: 'Crank command (Key START -> 4L60-E P/N switch -> Starter S)',
        path: ['steering_column', 'conn_c206', 'wire_start_pnp', 'trans_4l60e', 'starter_motor'],
      },
      {
        name: 'Charging field & cluster BATTERY lamp',
        path: ['fuse_block', 'instrument_cluster', 'wire_charge_lamp', 'conn_c100', 'alternator', 'wire_bat_to_alt', 'battery'],
      },
    ],
  },

  brakeWarning: {
    name: 'Red BRAKE warning lamp circuit (Fig. 39, W/ PCM)',
    system: 'Brakes & safety',
    look: [0.9, 0.85, -0.6],
    does: 'The cluster BRAKE lamp (TAN/WHT) passes through the Left I/P Diode Module above the fuse block to the parking brake switch, Brake Pressure Warning Switch (left rear engine bay), and ABS BPMV (pin H).',
    legs: [
      {
        name: 'Cluster -> Diode Module -> Parking brake switch & DRL',
        path: ['instrument_cluster', 'wire_brake_warn', 'diode_module', 'drl_module', 'parking_brake_pedal'],
      },
      {
        name: 'Hydraulic pressure switch & ABS BPMV branch',
        branch: true,
        path: ['diode_module', 'conn_c100', 'wire_brake_warn', 'abs_bpmv', 'master_cylinder'],
      },
    ],
  },

  hornCircuit: {
    name: 'Horn power, relay and ground (Fig. 38)',
    system: 'Horn',
    look: [1.0, 0.9, 0.8],
    does: 'Fuse 2 (HORN-DIM 20 A) sends ORG power through S210 to Relay Center pins C3/C4. Pressing the horn button grounds pin A3 via C206 A11, sending DK GRN power from pin A4 through C200 and C100 to both horns and G108/G109 (check G108 impact area!).',
    legs: [
      {
        name: 'Always-hot supply (Fuse 2 -> S210 -> Relay Center C3/C4)',
        path: ['battery', 'junction_block', 'wire_jb_to_fuse', 'fuse_block', 'wire_horn_feed', 'relay_center'],
      },
      {
        name: 'Steering wheel ground trigger (A3 -> C200 -> C206 A11)',
        branch: true,
        path: ['relay_center', 'conn_c200', 'wire_horn_trigger', 'conn_c206', 'steering_wheel'],
      },
      {
        name: 'Relay output to horns & radiator grounds (A4 -> DK GRN -> G108/G109)',
        branch: true,
        path: ['relay_center', 'conn_c200', 'conn_c100', 'wire_horn_out', 'horn', 'wire_ground_bus', 'ground_g108', 'ground_g109'],
      },
    ],
  },

  turnSignals: {
    name: 'Turn signals & backup light feed (Fig. 30)',
    system: 'Lights',
    look: [0.8, 0.8, -0.7],
    does: 'Fuse 16 (TURN-B/U 15 A, hot in RUN) feeds both the backup lights and the turn flasher on the convenience center (pin E PNK -> pin D PPL -> column C206 A2).',
    legs: [
      {
        name: 'Fuse 16 -> Convenience Center flasher -> Column C206 A2',
        path: ['fuse_block', 'wire_turn_flash', 'convenience_center', 'conn_c206', 'multifunction_switch'],
      },
      {
        name: 'Rear turn & backup harness along left frame rail',
        branch: true,
        path: ['multifunction_switch', 'conn_c206', 'wire_turn_flash', 'conn_c100', 'wire_rear_frame', 'taillight', 'ground_g402'],
      },
    ],
  },

  wiperCircuit: {
    name: 'Windshield wiper motor & module (Fig. 64)',
    system: 'Wipers',
    look: [0.6, 1.0, 0.4],
    does: 'Fuse 17 (WIPER 25 A, hot in ACC/RUN) feeds the column switch and firewall wiper pulse module pin C on yellow. Module pin B grounds directly at G117 on the rear of the right cylinder head.',
    legs: [
      {
        name: 'Fuse 17 -> Column switch -> Firewall wiper module -> G117',
        path: ['fuse_block', 'conn_c206', 'multifunction_switch', 'wire_wiper_feed', 'wiper_motor', 'wire_ground_bus', 'ground_g117'],
      },
    ],
  },

  courtesyDome: {
    name: 'Dome, footwells, glove box & underhood work lamp (Fig. 41 — SL fleet cab)',
    system: 'Interior',
    look: [0.9, 0.9, -0.6],
    does: 'Fuse 2 (HORN-DIM 20 A) feeds ORG constant 12 V to the overhead dome lamp (via white 10-pin C208 up the left A-pillar), BOTH under-dash footwell courtesy lamps, and the glove box lamp/switch (base SL fleet trim has unpowered D34 visors and plain rearview mirror). Door jamb switches and the dash dimmer ground WHT to G117; Fuse 3 (T/L-CTSY 20 A) feeds the mercury-switch underhood work lamp (GM 15709365).',
    legs: [
      {
        name: 'Fuse 2 -> White 10-pin C208 -> Overhead dome lamp -> G117',
        path: ['fuse_block', 'conn_c208', 'wire_dome_power', 'dome_lamp', 'wire_ground_bus', 'ground_g117'],
      },
      {
        name: 'Both under-dash footwell courtesy lamps & glove box lamp (ORG / WHT)',
        branch: true,
        path: ['fuse_block', 'wire_cluster_illum', 'dashboard', 'wire_ground_bus', 'ground_g117'],
      },
      {
        name: 'Underhood mercury-switch work lamp (Fuse 3 T/L-CTSY 20 A -> GM 15709365)',
        branch: true,
        path: ['fuse_block', 'conn_c100', 'underhood_lamp', 'wire_ground_bus', 'ground_g117'],
      },
    ],
  },

  engineTbiPcm: {
    name: '4.3L VIN Z TBI fuel, spark & PCM (Figs. 26–27)',
    system: 'Engine & 4L60-E',
    look: [0.5, 1.0, 0.6],
    does: 'PCM behind right dash commands the Fuel Pump Relay (Fuse 9 ORG -> GRY along left frame to tank) and fires dual TBI injectors (Fuse 10) and rear distributor timing.',
    legs: [
      {
        name: 'Fuel pump relay -> Left frame rail -> 20-gal fuel tank',
        path: ['fuse_block', 'fuel_pump_relay', 'pcm_module', 'wire_fuel_pump', 'fuel_tank'],
      },
      {
        name: 'PCM -> Dual TBI injectors & rear distributor',
        path: ['pcm_module', 'wire_tbi_pcm', 'tbi_unit', 'distributor'],
      },
      {
        name: 'PCM dual grounds (G114 left head & G117 right head)',
        branch: true,
        path: ['pcm_module', 'wire_ground_bus', 'ground_g114', 'ground_g117'],
      },
    ],
  },

  trans4l60eCircuit: {
    name: '4L60-E automatic transmission controls (Fig. 61)',
    system: 'Engine & 4L60-E',
    look: [0.7, 0.5, -0.8],
    does: 'Fuse 23 (TRANS 10 A, PNK) supplies 12 V to all 4L60-E shift, TCC, and pressure solenoids while the PCM behind the right dash grounds each solenoid. Fuse 18 BRAKE unlocks TCC on braking.',
    legs: [
      {
        name: 'Fuse 23 TRANS & PCM -> 4L60-E case connector',
        path: ['fuse_block', 'pcm_module', 'wire_trans_4l60e', 'trans_4l60e'],
      },
    ],
  },

  aldlDiagnostic: {
    name: 'OBD1 ALDL 16-pin diagnostic connector (A217)',
    system: 'Diagnostics',
    look: [1.0, 0.7, -0.8],
    does: 'Under-dash 16-pin DLC carrying 8192-baud GM ALDL serial data (TAN ckt 800 from PCM F9) on pin 9, flash-code enable (WHT/BLK from PCM A14) on pin 6, ground on pin 5, and always-hot +12 V from Fuse 7 on pin 16.',
    legs: [
      {
        name: 'Fuse 7 (+12 V pin 16) & PCM F9/A14 -> 16-pin ALDL DLC',
        path: ['fuse_block', 'wire_aldl_data', 'aldl_dlc', 'pcm_module', 'ground_g114'],
      },
    ],
  },

  factoryRadio: {
    name: 'Kenwood DMX8710S & 4-speaker audio — doors & dash (Fig. 53)',
    system: 'Audio',
    look: [0.6, 0.85, -1.0],
    does: 'Factory C1 carries Fuse 11 YEL (key ON), Fuse 13 ORG (constant), BLK ground. Queenie has an upgraded Kenwood DMX8710S head unit with 4 upgraded speakers (two 6 1/2 in door speakers via C209/C214 + two 4 3/4 in dash corner speakers; no behind-seat rear speakers in the regular cab).',
    legs: [
      {
        name: 'Power & ground (Fuses 11 & 13 -> Kenwood DMX8710S)',
        path: ['fuse_block', 'wire_radio_power', 'radio_harness', 'radio_unit'],
      },
      {
        name: 'Upgraded 6 1/2 in door speakers via C209/C214 (GRY/TAN & DK GRN/LT GRN)',
        branch: true,
        path: ['radio_unit', 'radio_harness', 'wire_audio_front', 'conn_c209', 'door_speaker'],
      },
      {
        name: 'Upgraded 4 3/4 in dash corner speakers',
        branch: true,
        path: ['radio_unit', 'radio_harness', 'wire_audio_dash', 'dash_speaker'],
      },
    ],
  },

  headlightsDrl: {
    name: 'Headlights low/high beam (verify T61 DRL — Figs. 35–37)',
    system: 'Lights',
    look: [0.7, 0.9, 0.8],
    does: 'Headlamp switch and column dimmer (GM 26100986 non-cruise switch at C206) feed TAN (low beam) and LT GRN (high beam) through C100 along the left inner fender and across the upper radiator core support to both headlamps and left/right core-support grounds (G108 / G125/G130/G180 & G109). Note: T61 DRL is NOT on Queenie\'s RPO sticker (IP harness GM 12174103 non-T61) — verify physically if a DRL module is present.',
    legs: [
      {
        name: 'Headlamp switch & column dimmer -> C100 -> Left & right headlamps -> Core-support grounds',
        path: ['fuse_block', 'headlamp_switch', 'drl_module', 'conn_c100', 'wire_headlights', 'headlight', 'wire_ground_bus', 'ground_g108', 'ground_g109'],
      },
    ],
  },

  exteriorTailStop: {
    name: 'Park, tail, stop, backup & UY7 trailer wiring (Fig. 30)',
    system: 'Lights',
    look: [0.8, 0.7, -0.9],
    does: 'Rear lighting feeds drop out of firewall connector C100 into the corrugated loom inside the left boxed frame rail (inspect carefully where it crosses Queenie\'s rail buckle!), branching across the rear crossmember to both taillights, the factory RPO UY7 trailer wiring harness, and ground G402.',
    legs: [
      {
        name: 'Headlamp switch -> C100 -> Left frame rail -> Taillights & UY7 trailer -> G402',
        path: ['headlamp_switch', 'conn_c100', 'wire_rear_frame', 'taillight', 'ground_g402'],
      },
    ],
  },

  hvacBlowerAc: {
    name: 'Heater blower motor & resistor — heat-only, no A/C (Fig. 7)',
    system: 'Heater',
    look: [-0.8, 0.9, 0.6],
    does: 'Base SL fleet truck with heat only (no factory A/C). Dash blower switch routes power through the passenger firewall grommet to the cowl speed-resistor pack and blower motor.',
    legs: [
      {
        name: 'Fuse block -> Dash trunk -> Right firewall -> Heater blower & resistor',
        path: ['fuse_block', 'wire_hvac_blower', 'hvac_blower', 'wire_ground_bus', 'ground_g117'],
      },
    ],
  },

  abs4wal: {
    name: '4WAL ABS BPMV & wheel speed sensors (Fig. 11)',
    system: 'Brakes & safety',
    look: [0.8, 0.85, 0.7],
    does: 'The 4-wheel ABS Brake Pressure Modulator Valve on the left inner fender reads both front magnetic wheel speed sensors (inspect left front lead carefully after Queenie front-left impact!) and feeds the cluster BRAKE lamp on pin H.',
    legs: [
      {
        name: 'ABS BPMV -> Left & right front wheel speed sensors',
        path: ['abs_bpmv', 'wire_abs_sensors', 'abs_wheel_sensor'],
      },
      {
        name: 'ABS BPMV pin H -> Diode module -> Cluster BRAKE lamp',
        branch: true,
        path: ['abs_bpmv', 'wire_brake_warn', 'diode_module', 'instrument_cluster'],
      },
    ],
  },

  sirAirbag: {
    name: 'SIR driver airbag, clockspring & column C206 — NO cruise (Fig. 56)',
    system: 'Brakes & safety',
    look: [0.8, 0.8, -0.8],
    does: 'Fuse 22 (AIR BAG 10 A) powers the SIR DERM behind the passenger side kick panel through dedicated yellow conduit and the yellow CPA plug to the airbag clockspring (GM 26087273), which also carries the horn trigger (C206 A11). Queenie\'s column switch (GM 26100986 / BOXI) carries turn, dimmer, and wiper wires only — NO K34 cruise wires at C206 (unlike Kinger\'s GM 26100985). Pull Fuse 22 and wait 10 min before unplugging.',
    legs: [
      {
        name: 'SIR DERM -> Yellow conduit -> Column CPA -> Clockspring -> Driver airbag',
        path: ['fuse_block', 'sir_derm', 'wire_sir_airbag', 'airbag_cpa_connector', 'steering_column', 'steering_wheel'],
      },
    ],
  },

  clusterIllum: {
    name: 'Instrument cluster, dash switches, ashtray/lighter & illumination (Figs. 40 & 42)',
    system: 'Interior',
    look: [0.6, 0.85, -1.0],
    does: 'Fuse 4 (GAUGES 20 A) feeds cluster gauges and warning lamps while the headlamp dimmer outputs dimmed GRY illumination to the cluster, dash control buttons (headlamp, heater blower/mode panel, hazard/cargo), radio, and cigarette ashtray lamp (lighter socket fed by Fuse 7 PWR AUX). All dash switch grounds tie into the main dash trunk to G117.',
    legs: [
      {
        name: 'Headlamp dimmer & Fuse 4 -> Cluster, dash switches, ashtray lamp & radio -> G117',
        path: ['fuse_block', 'headlamp_switch', 'wire_cluster_illum', 'instrument_cluster', 'dashboard', 'radio_unit', 'wire_ground_bus', 'ground_g117'],
      },
    ],
  },
};
