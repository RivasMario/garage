// Guided fault-finding check for the 2015 Yaris ATOTO Android head unit & 6-speaker audio system.
export default {
  atotoRecovery: {
    start: 'powerCheck',
    steps: {
      powerCheck: {
        part: 'atotoHeadUnit',
        area: 'cabin',
        do: 'Turn ignition to ACC and watch the ATOTO screen for 60 seconds. If completely dark, check the dash radio fuse and verify 12 V constant + ACC power with a multimeter.',
        tools: ['key', 'multimeter', 'flashlight'],
        ask: 'Does the ATOTO power on and reach the boot logo or Android loop?',
        answers: [
          ['Yes — it powers on / boot loops', 'adbCheck'],
          ['No — completely black / dead', 'noPower'],
        ],
      },
      adbCheck: {
        part: 'atotoHeadUnit',
        area: 'cabin',
        do: 'Connect to the ATOTO over ADB on port 6688 during the boot window (if it stays alive long enough) and re-enable the disabled system packages (atoto.carsysteminfo, atoto.lighting, syt.tmps, and the other disabled packages).',
        tools: ['phone'],
        ask: 'Did ADB port 6688 connect and let you re-enable the disabled system packages?',
        answers: [
          ['Yes — head unit boots normally now', 'audioVerify'],
          ['No — reboots too fast or ADB refused', 'factoryRecovery'],
        ],
      },
      factoryRecovery: {
        part: 'atotoHeadUnit',
        area: 'cabin',
        do: 'Trigger the ATOTO hardware recovery menu (pinhole RST / touch-recovery sequence for your exact sticker model S8L or S9 — confirm on chassis sticker first) and run Wipe Data / Factory Reset. NEVER flash firmware from another ATOTO model or board.',
        tools: ['flashlight'],
        ask: 'Did recovery factory reset bring Android back to the home screen?',
        answers: [
          ['Yes — boots to home screen now', 'audioVerify'],
          ['No — still stuck in boot loop', 'none'],
        ],
      },
      audioVerify: {
        part: 'frontDoorSpeaker',
        area: 'cabin',
        do: 'Verify all 6 speakers play cleanly (Front doors: Eclipse SE8262; A-pillars: Kicker 46KST2504 tweeters; Rear doors: Pioneer TS-A1682R) and restore crossovers: High-Pass Front 60 Hz, Rear 80 Hz; EQ Q 3.0 preset U1 (50 Hz -1, 60 -2, 70/80/95 -3, 110 -2, 125/150 -1, 4.4k/5k -1, 6k -2, 7k/8k -3, 9k -1).',
        tools: ['key'],
        ask: 'Are all 6 speakers clean and balanced with the crossovers set?',
        answers: [
          ['Yes — audio and crossovers verified', 'fixed'],
          ['No — channel drop or rattle remains', 'speakerCheck'],
        ],
      },
    },
    ends: {
      noPower: {
        name: 'Check dash ACC/B+ fuse and ATOTO harness connector',
        part: 'dashFuseBox',
        advice: ['Inspect the cabin RADIO/ACC fuses in the dash fuse box and the inline fuse on the back of the ATOTO harness before pulling the unit.'],
      },
      fixed: {
        name: 'ATOTO recovered and 6-speaker EQ/crossovers verified',
        part: 'atotoHeadUnit',
        advice: ['Back up your working settings. If testing the LE steering-wheel MODE button or USB dash-cam APK, change one item at a time without disabling core atoto.* or syt.* system services.'],
      },
      speakerCheck: {
        name: 'Inspect ATOTO speaker harness and door boots',
        part: 'wireAtotoAudio',
        advice: ['Fade front-to-rear and balance left-to-right to isolate the quiet corner, then inspect the Metra/Toyota adapter splice behind the head unit and door boot wiring.'],
      },
      none: {
        name: 'Open an ATOTO support ticket with exact model sticker & build info',
        part: 'atotoHeadUnit',
        advice: ['Confirm the exact model sticker (S8L vs S9) and board/build string, and request the exact matching factory firmware package from ATOTO support. Never flash firmware from a different model or board.'],
      },
    },
  },
};
