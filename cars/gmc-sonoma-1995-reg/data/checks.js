// Guided fault-finding checks tailored specifically to Queenie (1995 GMC Sonoma SL Regular Cab).
// Queenie's actual issues: front-left crash horn/G108, broken left visor plug dome bridge, and cold-start long cranking.
export default {
  hornDiag: {
    start: 'fuse2',
    steps: {
      fuse2: {
        part: 'fuseBlock',
        area: 'cabin',
        do: 'Check interior Fuse 2 (HORN-DIM 20 A) on the left end of the dash. Since Queenie’s dome light still lights when the broken visor plug is bridged, Fuse 2 and fusible link D are likely alive.',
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
        do: 'Reinstall (or swap) the horn relay and probe the dark green wire at the horn plug — inspect closely for front-left crash damage to ground G108 and splice S145 at the left radiator support.',
        tools: ['testLight', 'helper'],
        ask: 'Does the dark green wire get 12 V when the horn is pressed?',
        answers: [
          ['Yes — power reaches the horns (check damaged G108)', 'badGroundOrHorn'],
          ['No — relay or damaged DK GRN wire open', 'badRelay'],
        ],
      },
    },
    ends: {
      badFuse: {
        name: 'Fuse 2 or fusible link D fault',
        advice: ['Replace Fuse 2 (20 A). If both sides read 0 V, inspect fusible link D at the left rear engine-bay junction block.'],
      },
      openS210: {
        name: 'Open orange feed between Fuse 2 and relay center (splice S210)',
        advice: ['Trace the orange wire from Fuse 2 through splice S210 behind the instrument panel to relay center pins C3 and C4.'],
      },
      badColumn: {
        name: 'Steering column horn button, pin, or airbag coil open',
        part: 'steeringColumn',
        advice: ['Inspect the horn contact pin under the steering wheel, connector C206 pin A11 (black wire), and the steering column airbag clockspring coil (GM 26034560).'],
      },
      badRelay: {
        name: 'Faulty horn relay or front-left crash harness damage at S145',
        part: 'relayCenter',
        advice: ['Swap the horn relay with an identical Omron GM 12077866 relay. If still 0 V at the horns, inspect connector C104 A and splice S145 in the damaged front-left fender area.'],
      },
      badGroundOrHorn: {
        name: 'Damaged or corroded left radiator support ground (G108/G109) or seized horn',
        part: 'groundG108',
        procedures: ['cleanHornGrounds'],
        after: { ask: 'Do both horns sound cleanly after repairing and cleaning G108/G109?', no: 'none' },
      },
      none: {
        name: 'Replace the horn assembly or repair front-left ground wire',
        advice: ['Bench-test each horn directly to 12 V and replace any failed horn or pinched front-left crash-zone wire.'],
      },
    },
  },

  domeDiag: {
    start: 'domeFuse',
    steps: {
      domeFuse: {
        part: 'fuseBlock',
        area: 'cabin',
        do: 'Check Fuse 2 (HORN-DIM 20 A) on the left dash fuse block — it feeds constant 12 V ORG to the dome lamp, both sun visors (Pin A), and the overhead mirror plug (Pin C) per Mitchell Fig. 41.',
        tools: ['testLight', 'flashlight'],
        ask: 'Does Fuse 2 have 12 V on both sides?',
        answers: [
          ['Yes, 12 V on both sides', 'visorCheck'],
          ['No, blown or dead', 'badFuse2'],
        ],
      },
      visorCheck: {
        part: 'sunVisor',
        area: 'cabin',
        do: 'Inspect Queenie’s broken left sun visor connector (factory Fig. 41 has Pin A ORG +12 V and Pin B BLK shared ground with the rearview mirror) and probe ORG and WHT at the dome lamp and C208.',
        tools: ['testLight', 'flashlight'],
        ask: 'Is constant 12 V present on ORG at the dome lamp WITHOUT bridging the visor plug?',
        answers: [
          ['Yes — check WHT door/dimmer ground & G117 bus', 'badGround'],
          ['No — broken ORG splice at visor/C208', 'none'],
        ],
      },
    },
    ends: {
      badFuse2: {
        name: 'Fuse 2 (HORN-DIM 20 A) or fusible link D fault',
        part: 'fuseBlock',
        advice: ['Replace Fuse 2 (20 A) or test fusible link D at the engine-bay junction block.'],
      },
      badGround: {
        name: 'Clean G117 dash ground bus and repair broken visor splice',
        part: 'groundG117',
        procedures: ['cleanGroundG117'],
        after: { ask: 'Does the dome lamp operate normally without bridging the left visor plug?', no: 'none' },
      },
      none: {
        name: 'Repair broken left visor ORG/BLK splice and inspect C208 at left A-pillar',
        part: 'sunVisor',
        advice: ['Check wire colors at Queenie’s broken left visor plug (Fig. 41: ORG Pin A, BLK Pin B shared with the removed rearview mirror plug) and repair any broken crimp or corroded pin in white 10-pin connector C208.'],
      },
    },
  },

  coldCrankDiag: {
    start: 'primeCheck',
    steps: {
      primeCheck: {
        part: 'fuelTank',
        area: 'cabin',
        do: 'On a cold engine, turn the key to RUN (do not crank) and listen near the fuel filler or left frame rail for the in-tank fuel pump humming for exactly 2 seconds. Try cycling key ON -> OFF -> ON twice before cranking.',
        tools: ['key'],
        ask: 'Does cycling the key ON twice make Queenie fire up right away?',
        answers: [
          ['Yes — fuel pressure is bleeding down overnight', 'fuelBleed'],
          ['No — still cranks long even after priming twice', 'tbiSpray'],
        ],
      },
      tbiSpray: {
        part: 'tbiUnit',
        area: 'bay',
        do: 'Remove the round TBI air cleaner lid and have a helper crank the cold engine briefly while you watch both TBI injectors with a flashlight.',
        tools: ['flashlight', 'helper'],
        ask: 'Do both TBI injectors spray a crisp conical mist during cold cranking?',
        answers: [
          ['Yes — fuel spray looks strong', 'sparkAndTemp'],
          ['No — weak, dripping, or no spray', 'badFuelDelivery'],
        ],
      },
      sparkAndTemp: {
        part: 'distributor',
        area: 'bay',
        do: 'Inspect the distributor cap and rotor for carbon tracking or moisture, and check the coolant temperature sensor (CTS) connector on the front intake manifold (a high-resistance CTS tells the PCM the engine is warm and starves cold enrichment).',
        tools: ['flashlight', 'multimeter'],
        ask: 'Are the cap/rotor clean and the CTS plug intact with realistic cold resistance?',
        answers: [
          ['Cap/rotor worn or corroded', 'needsTuneUp'],
          ['Everything looks clean — check ALDL live data', 'none'],
        ],
      },
    },
    ends: {
      fuelBleed: {
        name: 'Weak fuel pump check valve or leaking TBI fuel pressure regulator',
        part: 'tbiUnit',
        advice: ['If double-priming fixes the long cold crank, residual fuel pressure (9–13 psi on TBI) is bleeding down overnight. Test TBI fuel pressure bleed-down, inspect the fuel filter, and check the TBI regulator diaphragm before pulling the tank pump.'],
      },
      badFuelDelivery: {
        name: 'Low TBI fuel pressure, clogged fuel filter, or weak fuel pump relay/ground',
        part: 'fuelPumpRelay',
        advice: ['Verify 12 V on the gray fuel pump wire (Fuse 9 -> Fuel pump relay), replace a clogged frame-rail fuel filter, and measure TBI fuel pressure (spec 9–13 psi).'],
      },
      needsTuneUp: {
        name: 'Worn distributor cap, rotor, or spark plugs',
        part: 'distributor',
        advice: ['Use the Tune-up job to replace the plugs, cap, rotor, and air filter (verify vertical vs horizontal 1995 distributor cap before buying).'],
      },
      none: {
        name: 'Read OBD1 ALDL A217 codes & cold CTS temperature reading',
        part: 'aldlDlc',
        advice: ['Check OBD1 codes via the 16-pin ALDL DLC (pin 6 to pin 5) and verify the Engine Coolant Temp (CTS) sensor reads ambient temperature when cold — a skewed CTS prevents cold-start enrichment without setting a code.'],
      },
    },
  },
};
