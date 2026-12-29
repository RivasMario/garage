// Views and motions are in app units (10 cm; x driver's side, y up, z forward), for the driver's side. The app mirrors them for the passenger's side.
const bothDoors = { from: [0, 23, -38], at: [0, -1.5, -14.5], wide: true };
const doorInside = { from: [4.6, 0.9, -15.79], at: [6.4, -1.117, -11.071] };
const lockInside = { from: [2.4, 0.274, -15.441], at: [7.2, -1.426, -18.041] };
const plugInside = { from: [3.4, -1.126, -16.041], at: [7.1, -2.126, -18.041] };
const upperInside = { from: [3.4, 1.077, -16.256], at: [7.3, -0.723, -18.256] };
const doorOutside = { from: [13.4, 0.873, -20.034], at: [8.2, -0.927, -17.834] };
const doorHinge = { from: [4.4, -1.5, -11.79], at: [7.7, -1.75, -7.74] };
const footwell = { from: [4.4, -1.7, -11.39], at: [7.7, -1.8, -7.49] };
const doorFront = ['door_trim', 'door_shell', 'door_screen', 'frontPillarLeft', 'frontPillarRight', 'door_weatherstrip', 'door_speaker'];
const underDash = { from: [3.69, -2.97, -10.546], at: [4.99, -1.37, -6.446] };
const fuseBox = { from: [4.5, -3, -12], at: [6.1, -2.5, -7] };
const trunkOutside = { from: [-1.8, 6, -41.5], at: [-0.3, -0.3, -30.8] };
// the key cylinder sits behind the bumper cover
const trunkKeyView = { from: [-3.5, 0, -35.8], at: [-1.9, -1.25, -32] }, keyCover = ['rearBumper', 'rearBumperBeam', 'rearPanel'];
const switchView = { from: [3.7, -0.2, -13.6], at: [6.1, -1.2, -11.1] };
const trunkLock = { from: [0.9, 0.95, -27.61], at: [-0.5, -0.5, -31.41] };

// what hides the lock while the door is together
const shell = ['door_shell', 'door_glass', 'door_screen', 'door_rear_guide', 'door_weatherstrip'], doorCover = ['door_trim', 'door_trim_clips', 'door_trim_handle_screw_cover', 'door_trim_screw_handle', 'door_trim_pull_cover', 'door_trim_screw_pull', 'door_trim_screw_holder', 'door_inner_handle_cover', 'door_pads', 'door_pad_bolts', ...shell];
const trunkCover = ['lock_trunk_trim', 'lock_trunk_trim_fasteners', 'trunkLid'];
const NONE = ['None of these', 'none'];
const lockButton = ['Use', 'Door lock switch on the driver’s door'];

const door = side => {
  const r = side === 'passenger', who = r ? 'passenger’s' : 'driver’s', Who = r ? 'Passenger’s' : 'Driver’s', link = r ? 'X-11' : 'X-10';
  // the key in the other door gives the command: the lock switch is unplugged while the driver's trim is off
  const command = ['Use', 'Key in the other door, held 1 second'];
  const open = ['removeDoorTrim', 'removeDoorScreen'], shut = ['fitDoorScreen', 'fitDoorTrim'];
  const steps = {
    knob: { part: 'door_inner_handle', do: `Shut the ${who} door. Push its inside lock knob in and pull it out several times.`, tools: [], specs: [['Compare with', 'The other door']],
      stuck: ['Sit in the car for this check.', 'The knob works only its own door.'], view: doorInside,
      ask: 'How does the knob move?', answers: [['Freely', 'listen'], ['Stiff, or it sticks halfway', 'stiffLatch'], ['Loose, and the door doesn’t lock', 'looseCable']], was: { door_inner_handle: [6.8, -0.36, -11.45] } },
    listen: { part: 'lock_actuator', do: `Press lock, then unlock, while a helper listens at the ${who} door lock.`, tools: ['helper'], specs: [lockButton, ['Listen at', 'Rear edge of the door']],
      stuck: ['Switch off the radio and the fan.', 'Hold a hand on the door trim. The actuator can be felt.'], view: lockInside, seeThrough: doorCover,
      ask: 'What does the lock do?', answers: [['Silent', 'hinge'], ['Buzzes or clicks weakly', 'trimOff'], ['Clicks and works now', 'hinge']], was: { lock_actuator: [7.36, -1.79, -18.4] } },
    hinge: { part: 'door_grommet', do: `Swing the ${who} door slowly from open to almost shut while a helper presses lock and unlock.`, tools: ['helper'], specs: [lockButton, ['Presses', 'One every 2 seconds']],
      stuck: ['Don’t latch the door. Watch the inside lock knob.', 'Bend the rubber wiring boot at the hinge by hand as well.'], view: doorHinge, seeThrough: doorFront,
      ask: 'When does the lock work?', answers: [['Only in some door positions', 'plugHinge'], ['Never', 'trimOff'], ['In every position', 'none']], was: { door_grommet: [7.74, -1.64, -7.96] } },
    plugHinge: { part: 'wireX10', do: `Unplug connector ${link} and look at its pins.`, tools: ['flashlight'], specs: [['Location', `${Who} footwell, at the front pillar`, 'check'], ['Ignition', 'Off']],
      stuck: ['Remove the side trim in the footwell to reach it.', 'Follow the wires from the rubber boot at the hinge.'], view: footwell, seeThrough: doorFront,
      ask: 'How was the connector?', answers: [['Loose, wet or corroded', 'badConnector'], ['Tight and clean', 'brokenWire']], was: { wireX10: [7.74, -1.73, -7.25] } },
    trimOff: { run: 'removeDoorTrim', to: 'screenOff' },
    screenOff: { run: 'removeDoorScreen', to: 'plug' },
    plug: { part: 'lock_actuator_plug', do: `Unplug the ${who} lock actuator and look at the pins.`, tools: ['flashlight'], specs: [['Plug', 'Gray, 2 wires'], ['Ignition', 'Off']],
      stuck: ['Reach the plug through the rear opening in the inner panel.', 'Press the latch tab before you pull.'], view: plugInside, seeThrough: shell,
      ask: 'How was the plug?', answers: [['Loose, dirty or corroded', 'loosePlug'], ['Tight and clean', 'power']], was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
    power: { part: 'lock_actuator_plug', do: 'Hold a test light across the two pins of the unplugged wiring plug while a helper locks, then unlocks.', tools: ['helper', 'testLight', 'key'], specs: [['Lock wire', 'Red/yellow'], ['Unlock wire', 'Light green'], command],
      stuck: ['The light flashes only while the locks are operated.', 'A multimeter may be too slow to show the full voltage.'], view: plugInside, seeThrough: shell,
      ask: 'When does the test light flash?', answers: [['On lock and on unlock', 'direct'], ['On one of them only', 'plugBody'], ['Never', 'plugBody']], was: { lock_actuator_plug: [7.2, -2.41, -17.97] } },
    direct: { part: 'lock_actuator', do: 'Touch 12 V to the actuator pins for less than 1 second. Swap the leads to unlock.', tools: ['jumperLeads'], specs: [['Lock', 'Positive to the red/yellow side, negative to the light green side'], ['Lead fuse', '10 A']],
      stuck: ['Use a separate 12 V battery. The car battery is in the trunk.', 'Hold the wiring plug beside the actuator to match the wire colors to the pins.', 'Let the actuator rest a few seconds between pulses.'], view: plugInside, seeThrough: shell,
      ask: 'What does the lock do?', answers: [['Locks and unlocks firmly', 'loosePlug'], ['Silent, weak or one way only', 'wornActuator'], NONE], was: { lock_actuator: [7.36, -1.79, -18.4] } },
    plugBody: { part: 'wireX10', do: `Unplug connector ${link} and look at its pins.`, tools: ['flashlight'], specs: [['Location', `${Who} footwell, at the front pillar`, 'check'], ['Ignition', 'Off']],
      stuck: ['Remove the side trim in the footwell to reach it.', 'Follow the wires from the rubber boot at the hinge.'], view: footwell, seeThrough: doorFront,
      ask: 'How was the connector?', answers: [['Loose, wet or corroded', 'badConnectorOpen'], ['Tight and clean', 'moduleOut']], was: { wireX10: [7.74, -1.73, -7.25] } },
    moduleOut: { part: 'lock_module_plug', area: 'cabin', do: `Hold a test light across the two ${who} lock wires at the module while a helper locks, then unlocks.`,
      tools: ['helper', 'testLight', 'key'], specs: [['First', `Plug ${link} back in`], ['Lock wire', 'Red/yellow'], ['Unlock wire', r ? 'Blue/yellow' : 'Light green'], command],
      stuck: ['Leave the module plugged in. Slide the probes in beside the wires at the back of the plug.', 'The light flashes only while the locks are operated.', 'The module is under the dash, above the pedals. Remove the lower panel if it’s in the way.'], view: underDash,
      ask: 'When does the test light flash?', answers: [['On lock and on unlock', 'brokenWire'], ['On one of them only', 'moduleDeadDoor'], ['Never', 'moduleDeadDoor']], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
    keyPlug: { run: 'removeDoorTrim', to: 'keyScreen' },
    keyScreen: { run: 'removeDoorScreen', to: 'keyOhms' },
    keyOhms: { part: 'lock_key_switch_plug', do: 'Unplug the key cylinder switch. Measure across its two pins while a helper turns the key.', tools: ['helper', 'multimeter', 'key'], specs: [['Key at rest', 'Open circuit'], ['Lock', '950–1050 Ω'], ['Unlock', '0 Ω'], ['Pins', 'The two outer ones']],
      stuck: ['Follow the short cable from the back of the key cylinder to the plug.', 'Measure the switch side, not the wiring side.'], view: upperInside, seeThrough: shell,
      ask: 'What do you measure?', answers: [['All three values are right', 'switchWire'], ['One or more are wrong', 'keySwitch']], was: { lock_key_switch_plug: [7.02, 0.17, -17.85] } },
  };
  const ends = {
    stiffLatch: { name: `${Who} latch stiff`, why: 'The lock knob is hard to move by hand. The actuator has to move the same parts.', part: 'lock_latch', parts: [],
      procedures: ['lubeLatch', 'lubeKey', 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'listen' } },
    looseCable: { name: `${Who} lock cable off`, why: 'The lock knob moves, but the latch doesn’t follow.', part: 'lock_cable_lock', parts: [],
      procedures: [...open, 'hookLockCable', ...shut, 'testLocks'], after: { ask: 'Does the knob lock the door?', no: 'none' } },
    badConnector: { name: `${Who} door connector dirty or loose`, why: `Connector ${link} was loose, wet or corroded.`, part: 'lock_actuator', parts: [],
      procedures: ['disconnectBattery', 'cleanDoorConnector', 'connectBattery', 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'trimOff' } },
    badConnectorOpen: { name: `${Who} door connector faulty`, why: `No voltage reached the lock plug, and connector ${link} was loose, wet or corroded.`, part: 'lock_actuator', parts: [],
      procedures: [...open, 'disconnectBattery', 'cleanDoorConnector', 'connectBattery', 'checkDoorLock', ...shut, 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'none' } },
    moduleDeadDoor: { name: `No output to the ${who} door`, why: 'The lock control module gives no voltage, or only one way, on this door’s wires.', view: underDash, part: 'lock_module', parts: ['lock_module'],
      procedures: [...open, 'disconnectBattery', 'replaceLockModule', 'connectBattery', 'checkDoorLock', ...shut, 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'none' }, was: { lock_module: [4.99, -1.3, -6.75] } },
    brokenWire: { name: `${Who} door wire broken`, why: 'The lock works only in some door positions, or voltage doesn’t reach the lock plug.', part: 'lock_actuator_plug', parts: [],
      procedures: [...open, 'disconnectBattery', 'repairDoorWire', 'connectBattery', 'checkDoorLock', ...shut, 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'none' } },
    loosePlug: { name: `${Who} lock plug dirty or loose`, why: 'The plug was loose or dirty, or the actuator works with 12 V straight to its pins.', part: 'lock_actuator_plug', parts: [],
      procedures: [...open, 'disconnectBattery', 'cleanLockPlug', 'connectBattery', 'checkDoorLock', ...shut, 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'none' } },
    wornActuator: { name: `${Who} lock actuator worn`, why: 'Voltage reaches the plug, but the actuator is weak or doesn’t move.', part: 'lock_actuator', parts: ['lock_latch'],
      procedures: ['closeWindow', ...open, 'disconnectBattery', 'removeRearGuide', 'removeDoorLock', 'fitDoorLock', 'fitRearGuide', 'connectBattery', 'checkDoorLock', ...shut, 'testLocks'], after: { ask: `Does the ${who} door lock and unlock every time?`, no: 'none' } },
    stiffKey: { name: `${Who} key cylinder stiff`, why: 'The key is hard to turn in the door.', part: 'lock_key_cylinder', parts: [],
      procedures: ['lubeKey'], after: { ask: 'Does the key turn easily and work both doors?', no: 'keyPlug' } },
    keySwitch: { name: `${Who} key cylinder switch faulty`, why: 'The switch gives a wrong reading, or no reading.', part: 'lock_key_switch', parts: ['lock_key_switch'],
      procedures: ['closeWindow', ...open, 'disconnectBattery', 'removeRearGuide', 'replaceKeySwitch', 'fitRearGuide', 'connectBattery', ...shut, 'testLocks'], after: { ask: 'Does the key work both doors?', no: 'switchWire' } },
  };
  // ids inside one door get the door's letter
  const own = { ...steps, ...ends }, to = x => own[x] ? `${x}_${side[0]}` : x, S = {}, E = {};
  for (const [k, c] of Object.entries(steps)) S[to(k)] = { ...c, side, ...(c.run ? { to: to(c.to) } : { answers: c.answers.map(([t, x]) => [t, to(x)]) }) };
  for (const [k, e] of Object.entries(ends)) E[to(k)] = { ...e, side, after: { ...e.after, no: to(e.after.no) } };
  return { steps: S, ends: E };
};
const driver = door('driver'), passenger = door('passenger');

export default {
  centralLocking: {
    start: 'what',
    safety: ['ignitionOff', 'lockPulse', 'doorEdges', 'trunkKeys'],
    steps: {
      what: { do: 'Take the key out of the ignition and shut both doors and the trunk.', specs: [['Central locking', 'Works the two doors'], ['Trunk', 'Always locks when it’s shut']],
        stuck: ['Central locking doesn’t lock or unlock the trunk. The remote has a separate trunk button.'], view: bothDoors,
        ask: 'What doesn’t work?', answers: [['A door', 'remoteLock'], ['The trunk', 'trunkShut'], ['Both doors and the remote’s trunk button', 'lockFuse']] },

      // ---- doors, no tools
      remoteLock: { do: 'Pull both inside lock knobs out. Press lock on the remote once.', specs: [['Watch', 'Both lock knobs'], ['Normal', 'Both go in']],
        stuck: ['Sit in the car with both doors shut.'], view: bothDoors,
        ask: 'Which lock knobs go in?', answers: [['Both', 'unlockOnce'], ['Driver’s only', 'knob_p'], ['Passenger’s only', 'knob_d'], ['Neither', 'lockSwitch']] },
      unlockOnce: { do: 'Press unlock on the remote once.', specs: [['Normal', 'Only the driver’s door unlocks']],
        stuck: ['Wait 5 seconds before you press again.'], view: bothDoors,
        ask: 'Does the driver’s knob come out?', answers: [['Yes', 'unlockTwice'], ['No', 'knob_d']] },
      unlockTwice: { do: 'Lock both doors. Press unlock on the remote twice within 4 seconds.', specs: [['Normal', 'Both doors unlock'], ['Time', '4 seconds']],
        stuck: ['Press firmly and point the remote at the car.'], view: bothDoors,
        ask: 'Does the passenger’s knob come out?', answers: [['Yes', 'switchBoth'], ['No', 'knob_p']] },
      switchBoth: { part: 'lock_switch', do: 'Press lock, then unlock, on the door lock switch.', specs: [['Location', 'Driver’s door trim'], ['Normal', 'Both doors follow']],
        stuck: ['Hold each press for about a second.'], view: switchView,
        ask: 'Which doors follow?', answers: [['Both', 'keyDriver'], ['Neither', 'switchTrim'], ['Driver’s only', 'knob_p'], ['Passenger’s only', 'knob_d']], was: { lock_switch: [6.43, -1.18, -10.52] } },
      keyDriver: { side: 'driver', part: 'lock_key_cylinder', do: 'Lock the driver’s door with the key. Then hold the key in the unlock position for 1 second.', tools: ['key'], specs: [['Normal', 'Both doors lock and unlock'], ['Short turn', 'Unlocks the driver’s door only']],
        stuck: ['Watch the passenger’s knob through the window.'], view: doorOutside,
        ask: 'What happens?', answers: [['Both doors follow', 'keyPassenger'], ['The passenger’s door doesn’t follow', 'keyPlug_d'], ['The key is hard to turn', 'stiffKey_d']], was: { lock_key_cylinder: [8.1, -0.89, -18] } },
      keyPassenger: { part: 'lock_key_cylinder', do: 'Lock, then unlock, the passenger’s door with the key.', tools: ['key'], specs: [['Normal', 'Both doors lock and unlock']],
        stuck: ['Watch the driver’s knob through the window.'], view: doorOutside, side: 'passenger',
        ask: 'What happens?', answers: [['Both doors follow', 'repeat'], ['The driver’s door doesn’t follow', 'keyPlug_p'], ['The key is hard to turn', 'stiffKey_p']], was: { lock_key_cylinder: [8.1, -0.89, -18] } },
      repeat: { do: 'Lock and unlock both doors 10 times with the door lock switch.', specs: [['Watch', 'Both lock knobs']],
        stuck: ['Pause a few seconds after every third try.'], view: bothDoors,
        ask: 'Does a door miss a command?', answers: [['Never', 'normal'], ['The passenger’s', 'knob_p'], ['The driver’s', 'knob_d'], ['Both together', 'modulePower']] },

      // ---- remote or everything dead
      lockSwitch: { part: 'lock_switch', do: 'Press lock, then unlock, on the door lock switch.', specs: [['Location', 'Driver’s door trim'], ['Normal', 'Both doors follow']],
        stuck: ['Hold each press for about a second.'], view: switchView,
        ask: 'Which doors follow?', answers: [['Both', 'spareRemote'], ['Neither', 'lockFuse'], ['Driver’s only', 'knob_p'], ['Passenger’s only', 'knob_d']], was: { lock_switch: [6.43, -1.18, -10.52] } },
      spareRemote: { do: 'Stand next to the car and press lock on the second remote.', specs: [['Doors', 'Shut'], ['Ignition', 'Key out']],
        stuck: ['Move away from other radio transmitters, such as a garage door opener.'], view: bothDoors,
        ask: 'Do the doors lock?', answers: [['Yes', 'remoteBattery'], ['No', 'keylessFuse'], ['I have only one remote', 'remoteBattery']] },
      keylessFuse: { area: 'cabin', do: 'Pull the ROOM and METER fuses and look at the wire inside each.', tools: ['fusePuller'], specs: [['ROOM', '10 A, position 22', 'check'], ['METER', '15 A, position 12', 'check'], ['Fuse box', 'Left of the steering column, at the bottom of the dash', 'check']],
        stuck: ['The names are on the fuse box cover.', 'Check across each fuse with a multimeter if the wire is hard to see.'], view: fuseBox,
        ask: 'How are the fuses?', answers: [['One is blown', 'blownKeylessFuse'], ['Both are good', 'keyless']] },
      lockFuse: { area: 'cabin', do: 'Switch the ignition off. Pull the D.LOCK fuse and look at the wire inside.', tools: ['fusePuller'], specs: [['Fuse', '10 A'], ['Position', '19', 'check'], ['Fuse box', 'Left of the steering column, at the bottom of the dash', 'check']],
        stuck: ['The names are on the fuse box cover.', 'Check across the fuse with a multimeter if the wire is hard to see.', 'This fuse also feeds the remote’s trunk opener.'], view: fuseBox,
        ask: 'How is the fuse?', answers: [['Blown', 'blownFuse'], ['Good', 'modulePower']] },
      fuseAgain: { area: 'cabin', do: 'Pull the D.LOCK fuse again and look at the wire inside.', tools: ['fusePuller'], specs: [['Fuse', '10 A'], ['Position', '19', 'check']],
        stuck: ['Don’t fit a larger fuse. The wiring can overheat.'], view: fuseBox,
        ask: 'How is the new fuse?', answers: [['Blown', 'shortWire'], ['Good', 'modulePower']] },
      modulePower: { area: 'cabin', part: 'lock_module_plug', do: 'Hold a test light between the orange wire at the module plug and bare body metal.', tools: ['testLight'], specs: [['First', 'Refit the D.LOCK fuse'], ['Location', 'Under the dash, above the pedals'], ['Wire', 'Orange', 'check'], ['Normal', 'Light stays on']],
        stuck: ['Slide the probe in beside the wire at the back of the plug.', 'Try the test light on the battery first.', 'Remove the lower panel if it blocks the module.'], view: underDash,
        ask: 'Is the test light on?', answers: [['On', 'moduleGround'], ['Off', 'noSupply'], ['Flickers when the plug is moved', 'moduleLoose']], was: { lock_module_plug: [4.99, -1.84, -6.42] } },
      moduleGround: { area: 'cabin', part: 'lock_module_plug', do: 'Hold the test light between the orange wire and each ground wire at the module plug.', tools: ['testLight'], specs: [['Ground wires', 'Black and black/yellow', 'check'], ['Normal', 'Light on at both']],
        stuck: ['Slide the probes in beside the wires at the back of the plug.'], view: underDash,
        ask: 'Is the test light on?', answers: [['On at both', 'moduleDead'], ['Off at one or both', 'noSupply']], was: { lock_module_plug: [4.99, -1.84, -6.42] } },

      // ---- switch in the driver's door
      switchTrim: { run: 'removeDoorTrim', to: 'switchOhms', side: 'driver' },
      switchOhms: { part: 'lock_switch', do: 'Measure across the two pins of the unplugged door lock switch while you press it.', tools: ['multimeter'], specs: [['Lock', '950–1050 Ω'], ['Unlock', '0 Ω'], ['Not pressed', 'Open circuit', 'check']],
        stuck: ['Measure the switch side, not the wiring side.', 'Touch the meter leads together first. The meter should show about 0 Ω.'], view: switchView, side: 'driver', fits: ['door_trim', 'lock_switch'],
        ask: 'What do you measure?', answers: [['The values are right', 'switchWire'], ['One or more are wrong', 'badSwitch']], was: { lock_switch: [6.43, -1.18, -10.52] } },

      ...passenger.steps, ...driver.steps,

      // ---- trunk
      trunkShut: { area: 'trunk', part: 'trunkLid', do: 'Shut the trunk and pull up on the lid.', specs: [['Normal', 'Lid stays shut']],
        stuck: ['Look for luggage or trim that keeps the lid up.'], view: trunkOutside,
        ask: 'Does the lid stay shut?', answers: [['Yes', 'trunkRemote'], ['It pops up', 'trunkStiff'], ['It’s shut and won’t open', 'trunkKey']], was: { trunkLid: [0, 0.82, -28.96] } },
      trunkRemote: { area: 'trunk', part: 'lock_trunk_latch', do: 'Press the trunk button on the remote.', specs: [['Doors', 'Shut'], ['Ignition', 'Key out']],
        stuck: ['Hold the button for about a second.', 'Lift the lid while a helper presses the button.'], view: trunkOutside,
        ask: 'Does the lid open?', answers: [['Yes', 'trunkLever'], ['No', 'trunkDoors']], was: { lock_trunk_latch: [-0.02, -0.28, -31.45] } },
      trunkDoors: { do: 'Press lock on the remote.', specs: [['Watch', 'Both lock knobs']],
        stuck: ['The doors and the remote’s trunk opener use the same fuse.'], view: bothDoors,
        ask: 'Do the doors lock?', answers: [['Yes', 'trunkTrimPower'], ['No', 'lockSwitch']] },
      trunkTrimPower: { area: 'trunk', run: 'removeTrunkTrim', to: 'trunkPower' },
      trunkPower: { area: 'trunk', part: 'lock_trunk_actuator_plug', do: 'Unplug the trunk lock actuator. Hold a test light across the wiring plug while a helper presses the trunk button.', tools: ['helper', 'testLight'], specs: [['Wires', 'Red and black'], ['Button', 'On the remote']],
        stuck: ['The light flashes only while the button is pressed.', 'Close the doors if the remote doesn’t respond.'], view: trunkLock,
        ask: 'Does the test light flash?', answers: [['Yes', 'trunkDirect'], ['No', 'trunkSignal']], was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
      trunkDirect: { area: 'trunk', part: 'lock_trunk_actuator', do: 'Touch 12 V to the actuator pins for less than 1 second.', tools: ['jumperLeads'], specs: [['Positive', 'Pin for the red wire'], ['Negative', 'Pin for the black wire'], ['Pulse', 'Under 1 second'], ['Lead fuse', '10 A']],
        stuck: ['Hold the wiring plug beside the actuator to match the wire colors to the pins.', 'Don’t swap the leads. The actuator works one way only.'], view: trunkLock,
        ask: 'What does the actuator do?', answers: [['Pulls firmly', 'trunkPlug'], ['Silent or weak', 'trunkActuator']], was: { lock_trunk_actuator: [-0.72, -0.31, -31.45] } },
      trunkSignal: { area: 'trunk', part: 'lock_trunk_relay_plug', do: 'Hold the test light between the orange and red/white wires at the relay while a helper presses the trunk button.', tools: ['helper', 'testLight'], specs: [['Location', 'Under the trunk lock'], ['Wires', 'Orange and red/white', 'check']],
        stuck: ['Leave the relay plugged in. Slide the probes in beside the wires.', 'The light flashes only while the button is pressed.'], view: trunkLock,
        ask: 'Does the test light flash?', answers: [['Yes', 'trunkRelay'], ['No', 'trunkWire']], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },
      trunkLever: { area: 'trunk', do: 'Shut the trunk and pull the trunk lever in the center console.', specs: [['Location', 'Center console'], ['Normal', 'Lid opens']],
        stuck: ['Use the key or the remote if the lid doesn’t open.'], view: trunkOutside,
        ask: 'Does the lid open?', answers: [['Yes', 'trunkKey'], ['No', 'trunkLeverOn']] },
      trunkLeverOn: { area: 'trunk', part: 'lock_trunk_key_cylinder', do: 'Open the lid with the key turned clockwise. Shut it and pull the lever again.', tools: ['key'], specs: [['Clockwise, lid opening', 'Lever on'], ['Counterclockwise, lid shut', 'Lever off']],
        stuck: ['Hold the key clockwise while you lift the lid.'], view: trunkKeyView, seeThrough: keyCover,
        ask: 'Does the lever open the lid now?', answers: [['Yes', 'trunkLeverOff'], ['No', 'trunkTrimCable'], ['The key doesn’t open the lid', 'trunkTrimRod']], was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      trunkTrimCable: { area: 'trunk', run: 'removeTrunkTrim', to: 'trunkCableLook' },
      trunkCableLook: { area: 'trunk', part: 'lock_trunk_cable', do: 'Look at the end of the lever cable on the trunk lock. Move its lever on the lock by hand.', tools: ['flashlight'], specs: [['Normal', 'Cable hooked in, lever returns by itself']],
        stuck: ['Have a helper pull the console lever. The cable end should move.'], view: trunkLock,
        ask: 'What do you find?', answers: [['Cable unhooked', 'trunkCable'], ['Cable hooked in, lever stiff', 'trunkStiff'], NONE], was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      trunkKey: { area: 'trunk', part: 'lock_trunk_key_cylinder', do: 'With the trunk shut, turn the key clockwise and lift the lid.', tools: ['key'], specs: [['Normal', 'Lid opens']],
        stuck: ['Press down on the lid while you turn the key. This takes the load off the latch.'], view: trunkKeyView, seeThrough: keyCover,
        ask: 'What happens?', answers: [['Lid opens', 'trunkWorks'], ['Key is hard to turn', 'trunkKeyStiff'], ['Key turns, lid stays shut', 'trunkOther']], was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      trunkOther: { area: 'trunk', do: 'Open the lid another way.', specs: [['Try', 'Remote’s trunk button, then the console lever']],
        stuck: ['Press down on the lid while a helper pulls the lever.', 'The handle inside the trunk opens the lid too.'], view: trunkOutside,
        ask: 'Does the lid open?', answers: [['Yes', 'trunkTrimRod'], ['No', 'none']] },
      trunkTrimRod: { area: 'trunk', run: 'removeTrunkTrim', to: 'trunkRodLook' },
      trunkRodLook: { area: 'trunk', part: 'lock_trunk_rod', do: 'Look at both ends of the rod between the key cylinder and the trunk lock while a helper turns the key.', tools: ['helper', 'flashlight', 'key'], specs: [['Normal', 'Rod moves with the key']],
        stuck: ['Use a flashlight to look behind the lock.'], view: trunkLock,
        ask: 'What do you find?', answers: [['Rod loose at one end', 'trunkRod'], ['Rod moves, lock is stiff', 'trunkStiff'], NONE], was: { lock_trunk_rod: [-0.94, -0.87, -31.49] } },
    },
    ends: {
      normal: { ok: true, name: 'Locks work normally', why: 'Both doors followed every command. One press on unlock opens the driver’s door only. Two presses within 4 seconds open both.' },
      trunkWorks: { part: 'trunkLid', view: trunkOutside, area: 'trunk', ok: true, name: 'Trunk lock works', why: 'The lid stays shut and opens with the key. Central locking doesn’t lock the trunk. It locks when it’s shut.', was: { trunkLid: [0, 0.82, -28.96] } },
      trunkLeverOff: { part: 'lock_trunk_key_cylinder', view: trunkKeyView, seeThrough: keyCover, area: 'trunk', ok: true, name: 'Trunk lever was switched off', why: 'The key had switched the console lever off. Turned clockwise while the lid opens, it switches the lever on again.', was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },

      ...passenger.ends, ...driver.ends,

      moduleDead: { view: underDash, name: 'Lock control module faulty', why: 'The module gives no voltage, or only one way, when the locks are operated.', part: 'lock_module', parts: ['lock_module'],
        procedures: ['disconnectBattery', 'replaceLockModule', 'connectBattery', 'testLocks'], after: { ask: 'Do both doors lock and unlock?', no: 'none' }, was: { lock_module: [4.99, -1.3, -6.75] } },
      moduleLoose: { view: underDash, name: 'Lock control module plug loose', why: 'The voltage at the module comes and goes when the plug is moved.', part: 'lock_module_plug', parts: [],
        procedures: ['disconnectBattery', 'cleanModulePlug', 'connectBattery', 'testLocks'], after: { ask: 'Do both doors lock and unlock every time?', no: 'moduleGround' }, was: { lock_module_plug: [4.99, -1.84, -6.42] } },
      blownFuse: { view: underDash, name: 'D.LOCK fuse blown', why: 'The wire inside the fuse is broken. This fuse feeds the door locks and the remote’s trunk opener.', part: 'lock_module', parts: [],
        procedures: ['replaceLockFuse', 'testLocks'], after: { ask: 'Do both doors lock and unlock?', no: 'fuseAgain' }, was: { lock_module: [4.99, -1.3, -6.75] } },
      shortWire: { part: 'lock_module', view: underDash, area: 'cabin', name: 'Short circuit in the lock wiring', why: 'The new D.LOCK fuse blew too.', advice: ['Leave the fuse out until the fault is found.', 'Look for rubbed or pinched wires at both door hinges and in the trunk.', 'Have the orange wire from the fuse box to the module and the trunk relay tested.'], was: { lock_module: [4.99, -1.3, -6.75] } },
      noSupply: { part: 'lock_module', view: underDash, area: 'cabin', name: 'No power or ground at the module', why: 'The D.LOCK fuse is good, but the test light stayed off at the module.', advice: ['Check the BTN 2 fuse in the engine bay fuse box. It feeds the D.LOCK fuse.', 'Have the orange wire and the ground wires at the module tested.'], was: { lock_module: [4.99, -1.3, -6.75] } },
      remoteBattery: { view: underDash, name: 'Remote battery weak', why: 'The door lock switch works both doors, but this remote doesn’t.', part: 'lock_module', parts: [],
        procedures: ['replaceRemoteBattery', 'testLocks'], after: { ask: 'Does the remote work both doors?', no: 'keylessFuse' }, was: { lock_module: [4.99, -1.3, -6.75] } },
      blownKeylessFuse: { view: underDash, name: 'ROOM or METER fuse blown', why: 'The wire inside the fuse is broken. The keyless module gets its power through both fuses.', part: 'lock_module', parts: [],
        procedures: ['replaceKeylessFuse', 'testLocks'], after: { ask: 'Does the remote work both doors?', no: 'keyless' }, was: { lock_module: [4.99, -1.3, -6.75] } },
      keyless: { part: 'lock_module', view: underDash, name: 'Remote not recognized', why: 'The locks and the fuses are good, but the car doesn’t respond to the remote.', advice: ['Have the remote programmed to the car again.', 'If that doesn’t help, have the keyless module tested.', 'Lock the car with the key until then.'], was: { lock_module: [4.99, -1.3, -6.75] } },
      badSwitch: { view: switchView, seeThrough: [], name: 'Door lock switch faulty', why: 'The switch gives a wrong reading, or no reading.', part: 'lock_switch', parts: ['lock_switch'], side: 'driver',
        procedures: ['removeDoorTrim', 'replaceLockSwitch', 'fitDoorTrim', 'testLocks'], after: { ask: 'Does the switch work both doors?', no: 'switchWire' }, was: { lock_switch: [6.43, -1.18, -10.52] } },
      switchWire: { view: switchView, seeThrough: [], side: 'driver', part: 'lock_switch', name: 'Switch wiring faulty', why: 'The switch is good, but its signal doesn’t work the locks.', advice: ['Look for broken wires in the rubber boot at the door hinge.', 'Have the wires from the switch to the lock control module tested.'], was: { lock_switch: [6.43, -1.18, -10.52] } },

      trunkStiff: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk latch dirty or stiff', why: 'The latch doesn’t catch, or it’s hard to move.', part: 'lock_trunk_latch', parts: [],
        procedures: ['removeTrunkTrim', 'lubeTrunkLatch', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the lid lock and open every time?', no: 'none' }, was: { lock_trunk_latch: [-0.02, -0.28, -31.45] } },
      trunkCable: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk lever cable unhooked', why: 'The cable end was out of its lever on the trunk lock.', part: 'lock_trunk_cable', parts: [],
        procedures: ['removeTrunkTrim', 'hookTrunkCable', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the console lever open the lid?', no: 'none' }, was: { lock_trunk_cable: [2.72, -1.95, -25.02] } },
      trunkRod: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk key rod loose', why: 'The key turns, but the rod doesn’t move the lock.', part: 'lock_trunk_rod', parts: [],
        procedures: ['removeTrunkTrim', 'clipTrunkRod', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the key open the lid?', no: 'none' }, was: { lock_trunk_rod: [-0.94, -0.87, -31.49] } },
      trunkKeyStiff: { view: trunkKeyView, seeThrough: keyCover, area: 'trunk', name: 'Trunk key cylinder stiff', why: 'The key is hard to turn in the trunk lock.', part: 'lock_trunk_key_cylinder', parts: [],
        procedures: ['lubeTrunkKey', 'testTrunk'], after: { ask: 'Does the key turn easily and open the lid?', no: 'trunkOther' }, was: { lock_trunk_key_cylinder: [-2, -1.3, -31.74] } },
      trunkPlug: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk actuator plug dirty or loose', why: 'Voltage reaches the plug, and the actuator works with 12 V straight to its pins.', part: 'lock_trunk_actuator_plug', parts: [],
        procedures: ['removeTrunkTrim', 'disconnectBattery', 'cleanTrunkPlug', 'connectBattery', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the remote open the lid?', no: 'none' }, was: { lock_trunk_actuator_plug: [-1.63, -0.39, -31.54] } },
      trunkActuator: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk lock actuator worn', why: 'Voltage reaches the plug, but the actuator is weak or doesn’t move.', part: 'lock_trunk_actuator', parts: ['lock_trunk_latch'],
        procedures: ['removeTrunkTrim', 'disconnectBattery', 'removeTrunkLock', 'fitTrunkLock', 'connectBattery', 'checkTrunkLatch', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the remote open the lid?', no: 'none' }, was: { lock_trunk_actuator: [-0.72, -0.31, -31.45] } },
      trunkRelay: { view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'Trunk lid opener relay faulty', why: 'The relay gets its signal, but no voltage reaches the actuator.', part: 'lock_trunk_relay', parts: ['lock_trunk_relay'],
        procedures: ['removeTrunkTrim', 'disconnectBattery', 'replaceTrunkRelay', 'connectBattery', 'fitTrunkTrim', 'testTrunk'], after: { ask: 'Does the remote open the lid?', no: 'none' }, was: { lock_trunk_relay: [0.17, -0.87, -31.18] } },
      trunkWire: { part: 'lock_trunk_relay_plug', view: trunkLock, seeThrough: trunkCover, area: 'trunk', name: 'No signal at the trunk relay', why: 'The test light stayed off at the relay, although the remote works the doors.', advice: ['Have the orange wire from the fuse box to the relay tested.', 'Have the red/white wire from the keyless module to the relay tested.', 'If both wires are good, have the keyless module tested.', 'Open the trunk with the key or the console lever until then.'], was: { lock_trunk_relay_plug: [0.79, -0.94, -31.36] } },

      none: { name: 'Cause not found', advice: ['Plug every connector back in until it clicks.', 'Write down what each check showed.', 'Note when the fault happens: heat, cold, rain, door position.', 'Have the wiring between the lock control module and the locks tested.'] },
    },
    undo: { removeDoorTrim: 'fitDoorTrim', removeDoorScreen: 'fitDoorScreen', removeTrunkTrim: 'fitTrunkTrim' },
  },
};
