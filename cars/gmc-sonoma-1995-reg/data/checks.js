// Guided fault-finding checks for the 1995 GMC Sonoma Regular Cab (Queenie — Mitchell 1995 diagrams).
export default {
  hornDiag: {
    start: 'fuse2',
    steps: {
      fuse2: {
        part: 'fuseBlock',
        area: 'cabin',
        do: 'Check interior Fuse 2 (HORN-DIM 20 A) on the left end of the dash. If the dome light still works when bridged, Fuse 2 and fusible link D are likely alive.',
        tools: ['testLight', 'flashlight'],
        ask: 'Is Fuse 2 intact and showing 12 V on both test tabs?',
        answers: [
          ['Yes, 12 V on both sides', 'relayFeed'],
          ['No, fuse is blown or dead', 'badFuse'],
        ],
      },
      relayFeed: {
        part: 'relayCenter',
        area: 'cabin',
        do: 'Open the access panel behind the glove box, listen for the horn relay (GM 12077866) clicking, and probe socket pins C3 and C4 to body ground.',
        tools: ['testLight', 'flashlight'],
        ask: 'Do both C3 and C4 light the test light?',
        answers: [
          ['Yes, both have 12 V', 'columnGround'],
          ['No power at C3 or C4', 'openS210'],
        ],
      },
      columnGround: {
        part: 'relayCenter',
        area: 'cabin',
        do: 'Clip the test light to +12 V and probe relay socket pin A3 while a helper presses the steering wheel horn pad.',
        tools: ['testLight', 'helper'],
        ask: 'Does the test light illuminate when the horn pad is pressed?',
        answers: [
          ['Yes — column switch works', 'hornPower'],
          ['No — no ground from column', 'badColumn'],
        ],
      },
      hornPower: {
        part: 'horn',
        area: 'bay',
        do: 'Reinstall (or swap) the horn relay and probe the dark green wire at the front-left horn plug (check for front-left impact harness damage at splice S145 and G108).',
        tools: ['testLight', 'helper'],
        ask: 'Does the dark green wire get 12 V when the horn is pressed?',
        answers: [
          ['Yes — power reaches the horns', 'badGroundOrHorn'],
          ['No — relay or damaged DK GRN wire open', 'badRelay'],
        ],
      },
    },
    ends: {
      badFuse: {
        name: 'Fuse 2 or fusible link D fault',
        advice: 'Replace Fuse 2 (20 A). If both sides read 0 V, inspect fusible link D at the left rear engine-bay junction block.',
      },
      openS210: {
        name: 'Open orange feed between Fuse 2 and relay center (splice S210)',
        advice: 'Trace the orange wire from Fuse 2 through splice S210 behind the instrument panel to relay center pins C3 and C4.',
      },
      badColumn: {
        name: 'Steering column horn button, pin, or airbag coil open',
        part: 'steeringColumn',
        advice: 'Inspect the horn contact pin under the steering wheel, connector C206 pin A11 (black wire), and the steering column airbag clockspring coil (GM 26034560).',
      },
      badRelay: {
        name: 'Faulty horn relay or front-left harness damage at S145',
        part: 'relayCenter',
        advice: 'Swap the horn relay with an identical Omron GM 12077866 relay. If still 0 V at the horns, inspect connector C104 A and splice S145 in the damaged front-left fender area.',
      },
      badGroundOrHorn: {
        name: 'Damaged or corroded radiator support ground (G108/G109) or seized horn',
        part: 'groundG108',
        procedures: ['cleanHornGrounds'],
        after: { ask: 'Do both horns sound cleanly after repairing and cleaning G108/G109?', no: 'none' },
      },
      none: {
        name: 'Replace the horn assembly or repair front-left harness',
        advice: 'Bench-test each horn directly to 12 V and replace any failed horn or pinched front-left ground wire.',
      },
    },
  },

  blinkerDiag: {
    start: 'backupCheck',
    steps: {
      backupCheck: {
        part: 'taillight',
        area: 'bed',
        do: 'Key ON (engine off), foot on brake, shift to Reverse and check if the white backup lights come on (they share Fuse 16 TURN-B/U 15 A). Also check if 4-way hazards flash.',
        tools: ['key', 'helper'],
        ask: 'Do the backup lights come on?',
        answers: [
          ['Yes — Fuse 16 feed is good', 'flasherCheck'],
          ['No — backup lights are dead too', 'badFuse16'],
        ],
      },
      flasherCheck: {
        part: 'convenienceCenter',
        area: 'cabin',
        do: 'Locate the convenience center behind the center dash and test/swap the turn signal flasher (pin E PNK input -> pin D PPL output).',
        tools: ['testLight', 'flashlight'],
        ask: 'Is flashing 12 V present on pin D (PPL)?',
        answers: [
          ['Yes, flashing 12 V on pin D', 'c206Check'],
          ['No output from flasher', 'badFlasher'],
        ],
      },
      c206Check: {
        part: 'multifunctionSwitch',
        area: 'cabin',
        do: 'Probe column connector C206 pin A2 (purple wire) with a test light with key ON and turn stalk switched.',
        tools: ['testLight', 'key', 'flashlight'],
        ask: 'Does flashing 12 V reach C206 pin A2?',
        answers: [
          ['Yes — fault is inside the column switch', 'badSwitch'],
          ['No — open purple wire', 'none'],
        ],
      },
    },
    ends: {
      badFuse16: {
        name: 'Fuse 16 (TURN-B/U 15 A) or ignition switch feed fault',
        part: 'fuseBlock',
        advice: 'Test both tabs of Fuse 16 (15 A) with the key in RUN.',
      },
      badFlasher: {
        name: 'Failed turn signal flasher on convenience center',
        part: 'convenienceCenter',
        advice: 'Replace the turn signal flasher plugged into the convenience center behind the center dash.',
      },
      badSwitch: {
        name: 'Multifunction switch (BOXI / GM 26100986) fault',
        part: 'multifunctionSwitch',
        advice: 'Power reaches C206 pin A2, so inspect or replace the multifunction switch using the Steering column job.',
      },
      none: {
        name: 'Clean G117 cluster ground and trace purple wire to C206 A2',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
      },
    },
  },

  wiperDiag: {
    start: 'fuse17',
    steps: {
      fuse17: {
        part: 'fuseBlock',
        area: 'cabin',
        do: 'Turn key to ACC/RUN and probe both tabs of interior Fuse 17 (WIPER 25 A) with a test light.',
        tools: ['testLight', 'key'],
        ask: 'Does Fuse 17 show 12 V on both tabs?',
        answers: [
          ['Yes, 12 V on both sides', 'modulePower'],
          ['No, fuse blown or no feed', 'badFuse17'],
        ],
      },
      modulePower: {
        part: 'wiperMotor',
        area: 'bay',
        do: 'At the firewall wiper motor module connector, probe pin C (yellow wire) to battery negative with key in RUN.',
        tools: ['testLight', 'key', 'flashlight'],
        ask: 'Does pin C (YEL) light the test light?',
        answers: [
          ['Yes — 12 V reaches the wiper module', 'moduleGround'],
          ['No — open yellow wire', 'openYellow'],
        ],
      },
      moduleGround: {
        part: 'groundG117',
        area: 'bay',
        do: 'Clip the test light to +12 V and probe wiper module pin B (black ground wire) to test its ground path to G117 on the rear of the right cylinder head.',
        tools: ['testLight', 'flashlight'],
        ask: 'Does the test light glow brightly on pin B?',
        answers: [
          ['No — weak or open ground', 'badG117'],
          ['Yes — ground is solid', 'none'],
        ],
      },
    },
    ends: {
      badFuse17: {
        name: 'Fuse 17 (WIPER 25 A) or ignition ACC/RUN feed',
        part: 'fuseBlock',
        advice: 'Replace Fuse 17 (25 A) or inspect fusible links B/C.',
      },
      openYellow: {
        name: 'Open yellow feed wire between Fuse 17 and wiper module pin C',
        part: 'wiperMotor',
        advice: 'Trace the yellow wire from Fuse 17 through the firewall bulkhead connector to wiper motor module pin C.',
      },
      badG117: {
        name: 'Corroded ground G117 (rear of right cylinder head)',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
        after: { ask: 'Do the wipers run normally after cleaning G117?', no: 'none' },
      },
      none: {
        name: 'Inspect wiper pulse board or column switch (BRN low / PPL high)',
        part: 'wiperMotor',
        advice: 'Probe pin E (BRN low) and pin D (PPL high) while moving the wiper stalk to isolate the pulse board vs column switch.',
      },
    },
  },

  domeDiag: {
    start: 'domeFuse',
    steps: {
      domeFuse: {
        part: 'fuseBlock',
        area: 'cabin',
        do: 'Check Fuse 2 (HORN-DIM 20 A) on the left dash fuse block.',
        tools: ['testLight', 'flashlight'],
        ask: 'Does Fuse 2 have 12 V on both sides?',
        answers: [
          ['Yes, 12 V on both sides', 'visorCheck'],
          ['No, blown or dead', 'badFuse2'],
        ],
      },
      visorCheck: {
        part: 'dashboard',
        area: 'cabin',
        do: 'Confirm wire colors at the broken left visor connector and test 12 V on ORG and switched ground on WHT at the dome lamp and C208 (white 10-pin near left A-pillar).',
        tools: ['testLight', 'flashlight'],
        ask: 'Is constant 12 V present on ORG at the dome lamp?',
        answers: [
          ['Yes — check ground bus G117 / visor splice', 'badGround'],
          ['No — broken ORG wire or C208', 'none'],
        ],
      },
    },
    ends: {
      badFuse2: {
        name: 'Fuse 2 (HORN-DIM 20 A) or fusible link D fault',
        part: 'fuseBlock',
        advice: 'Replace Fuse 2 (20 A) or test fusible link D at the engine-bay junction block.',
      },
      badGround: {
        name: 'Clean G117 dash ground bus and repair broken visor splice',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
        after: { ask: 'Does the dome lamp operate normally without bridging the visor plug?', no: 'none' },
      },
      none: {
        name: 'Inspect connector C208 at left A-pillar and left visor branch wiring',
        part: 'dashboard',
        advice: 'Check wire colors at the broken left visor connector (factory diagram shows the visor as a branch, not a pass-through) and inspect C208 for corrosion.',
      },
    },
  },
};
