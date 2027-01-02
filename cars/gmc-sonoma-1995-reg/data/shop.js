// Service parts, doors and the cooling, window and axle jobs that Kinger and Queenie share. Edit the one of the extended cab, then copy it to the regular cab: a car reads its own files only.
// Sources, put in our own words: Haynes 24071 (1-14, 1-23, 3-1 to 3-5, 8-10, 8-11, 11-11), LMC Truck catalog CST.97, and repair videos of 1994-2004 S-10s.
// `L` is where the rear axle stands: -31.2 on the extended cab, -27.5 on the regular cab.
const engine = { from: [-6, 15, 11], at: [-0.5, 7.8, 0.8] }, pump = { from: [-1.2, 15.5, 7.4], at: [0, 6.9, 2.6] }, top = { from: [-2, 16, 9], at: [0, 8.2, 1] };
const inside = { from: [2.4, 10.3, -15.2], at: [7.7, 7.6, -10.2] }, wheelAway = { seeThrough: ['steeringWheel', 'airbagModule', 'seatFront', 'steeringWheelNut'] }, doorAway = { seeThrough: ['door', 'steeringWheel', 'airbagModule', 'seatFront', 'steeringWheelNut'] };

export const shopParts = L => ({
  windowCrank: { name: 'Window crank', area: 'cabin', nodes: ['window_crank'], specs: [['Held by', 'A spring clip behind the handle'], ['Replacement', 'LMC 29-7201, $5.95 (catalog CST.97)'], ['Shape', 'General GM type. Look at yours', 'check']] },
  windowRegulator: { name: 'Manual window regulator', area: 'cabin', nodes: ['window_regulator', 'window_lift_arm', 'window_balance_arm'], specs: [['Held by', 'Four 3/16 in rivets'], ['Arms', 'Two crossed arms with three rollers and a spring that carries the glass'], ['Place in the door', 'From drawings, not measured', 'check']] },
  windowChannel: { name: 'Window glass channel', area: 'cabin', nodes: ['window_channel'] },
  tailgateCable: { name: 'Tailgate cables', area: 'bed', nodes: ['tailgate_cable_bed', 'tailgate_cable_gate'], specs: [['Shape and place', 'Estimate', 'check']] },
  seatBelt: { name: 'Front seat belt and reel', area: 'cabin', nodes: ['seat_belt'], specs: [['Check (Haynes 1-16)', 'Webbing free of cuts, locks on a sharp pull, rewinds fully'], ['Reel at the foot of the door post', 'Estimate', 'check']] },
  seatBeltBuckle: { name: 'Front seat belt buckle', area: 'cabin', nodes: ['seat_belt_buckle'] },
  heaterHoseIntake: { name: 'Heater hose from the intake manifold', area: 'bay', nodes: ['heater_hose_intake'], specs: [['Route', 'Measured on the engine bay scans of both trucks'], ['Connector', 'Quick connector beside the thermostat. 27 mm deep socket on a later S-10', 'check']] },
  heaterHosePump: { name: 'Heater hose to the water pump', area: 'bay', nodes: ['heater_hose_pump'], specs: [['Route', 'Measured on the engine bay scans of both trucks']] },
  engineMount: { name: 'Engine mounts', area: 'under', nodes: ['engine_mount'], specs: [['Worn when', 'Rubber is split, or the engine jumps when put in gear'], ['LMC 29-1710', 'Listed for the 4.3L to 1993 only', 'check']] },
  transMount: { name: 'Transmission mount', area: 'under', nodes: ['trans_mount'], specs: [['Test (Haynes 7B-5)', 'Pry between transmission and crossmember. It should hardly move']] },
  exhaustFrontPipe: { name: 'Exhaust front pipe', number: 'GM 15964507', area: 'under', nodes: ['exhaust_front_pipe'], specs: [['O2 sensor (LB4)', 'GM 19178959 (3-way; not L35 19178930)'], ['Pipe-to-manifold nuts', '15–22 ft-lb (20–30 N·m)']] },
  catalyticConverter: { name: 'Catalytic converter', area: 'under', nodes: ['catalytic_converter'] },
  muffler: { name: 'Muffler', number: L < -30 ? 'GM 15994357 (extended cab)' : 'GM 15994355 (regular cab)', area: 'under', nodes: ['muffler'] },
  tailPipe: { name: 'Tailpipe and hangers', area: 'bed', nodes: ['tail_pipe'] },
  axleShaft: { name: 'Rear axle shafts', area: 'bed', nodes: ['axle_shaft'], specs: [['Held in by', 'A C-shaped clip inside the differential'], ['Spline and length', '26 spline, 26 7/8 in (LMC 29-6810, listed for 1982–93 2WD)', 'check']] },
  axleSeal: { name: 'Rear axle bearing and seal', area: 'bed', nodes: ['axle_bearing'], specs: [['LMC seal / bearing', '29-5362 / 29-6720, listed to 1993', 'check'], ['Seal depth', 'Flush with the end of the axle tube']] },
});

export const shopDetails = {
  windowCrank: { does: 'Turns a small gear that swings the window’s lift arms.' },
  windowRegulator: { does: 'Raises and lowers the door glass when you turn the crank.' },
  windowChannel: { does: 'Holds the lower edge of the glass. The rollers of the lift arms run in it.' },
  tailgateCable: { does: 'Hold the tailgate level when it is open.' },
  seatBelt: { does: 'Holds the person in the outer seat. The reel locks when the truck stops hard.' },
  seatBeltBuckle: { does: 'Locks the latch plate of the front seat belt.' },
  heaterHoseIntake: { does: 'Brings hot coolant from the engine to the heater core.' },
  heaterHosePump: { does: 'Takes coolant from the heater core back to the water pump.' },
  engineMount: { does: 'Carry the engine on the frame and soak up its shaking.' },
  transMount: { does: 'Carries the back of the transmission on its crossmember.' },
  exhaustFrontPipe: { does: 'Joins both exhaust manifolds and leads the gas to the converter. The oxygen sensor sits in it.' },
  catalyticConverter: { does: 'Burns off leftover fuel and carbon monoxide in the exhaust.' },
  muffler: { does: 'Quiets the exhaust.' },
  tailPipe: { does: 'Carries the exhaust over the rear axle and out behind the wheel.' },
  axleShaft: { does: 'Turn the rear wheels. Each one also carries its side of the truck.' },
  axleSeal: { does: 'The bearing carries the axle shaft. The seal keeps gear oil off the brake shoes.' },
};

export const shopJoins = {
  windowCrank: { on: ['windowRegulator'] },
  windowRegulator: { on: ['door', 'windowChannel'] },
  windowChannel: { on: ['doorGlass'] },
  tailgateCable: { on: ['bedOuter', 'tailgate'] },
  seatBelt: { on: ['cabShell', 'seatbeltUpperAnchor'] },
  seatBeltBuckle: { on: ['cabShell'] },
  heaterHoseIntake: { on: ['intakeManifold', 'heaterCore'] },
  heaterHosePump: { on: ['waterPump', 'heaterCore'] },
  waterPump: { on: ['engineBlock'] },
  coolingFan: { on: ['waterPump'] },
  thermostatHousing: { on: ['intakeManifold'] },
  engineMount: { on: ['frameRails', 'engineBlock'] },
  transMount: { on: ['frameRails', 'trans4l60e'] },
  exhaustFrontPipe: { on: ['catalyticConverter'] },
  muffler: { on: ['catalyticConverter', 'tailPipe'] },
  axleShaft: { on: ['rearAxle', 'rearDrum'] },
  axleSeal: { on: ['rearAxle', 'axleShaft'] },
};

// Doors, windows and the tailgate, see js/opens.js. The angles are estimates; the hinge line is the one of the model
export const shopOpens = (L, more = [], stuck) => [
  { id: 'frontDoor', name: 'Door', sides: true, ...stuck && { stuck }, nodes: ['door', 'door_handle', 'mirror', 'door_latch', 'door_rods', 'door_handle_inner', 'door_panel', 'door_speaker', 'door_hinge_leaf', 'window_regulator', ...more], pose: { pivot: [8.2, 0, -4.66], axis: [0, 1, 0], deg: -62 }, faces: [1, 0, 0], time: 1.2 },
  { id: 'frontWindow', name: 'Window', sides: true, pane: true, on: 'frontDoor', ...stuck && { stuck }, nodes: [...L < -30 ? ['door_glass'] : ['door_glass', 'door_glass_hurt'], 'window_channel'], pose: { pivot: [-9.37, 6.81, 0], axis: [0, 0, 1], deg: -14.9 }, faces: [1, 0, 0], time: 2.6,
    also: [{ nodes: ['window_lift_arm'], pose: { pivot: [0, 7.8, -9.78], axis: [1, 0, 0], deg: -66.1 } }, { nodes: ['window_balance_arm'], pose: { pivot: [0, 8.945, -11.54], axis: [1, 0, 0], deg: 66.1, move: [0, -2.29, 0] } },
      { nodes: L < -30 ? ['window_crank', 'lmc_window_crank'] : ['window_crank'], pose: { pivot: [0, 7.5, -8.6], axis: [1, 0, 0], deg: 1440 } }] },
  { id: 'tailgate', name: 'Tailgate', nodes: ['tailgate', 'tailgate_latch'], pose: { pivot: [0, 5.93, L - 10.29], axis: [1, 0, 0], deg: -90 }, faces: [0, 0, -1], time: 1.1,
    cables: [{ nodes: ['tailgate_cable_bed', 'tailgate_cable_gate'], from: [6.72, 9.5, L - 9.27], to: [6.72, 9.3, L - 9.65], fold: [6.72, 6.84, L - 9.49] }] },
];

export const shopSafety = {
  coolantHot: 'Let the engine cool completely before you open the radiator cap. Hot coolant sprays out and burns.',
  coolantPoison: 'Coolant is poisonous and tastes sweet. Keep children and pets away, catch all of it, and rinse spills off.',
  impactSensors: 'An airbag crash sensor sits just ahead of the radiator. Disconnect the battery first and do not bump or unplug it.',
  windowSpring: 'The regulator’s spring pushes hard on the arms. Never take the spring or the toothed part off, and keep fingers out of the arms.',
  glassFall: 'Tape the glass up before the regulator comes loose, or it drops into the door.',
};

export const shopTools = {
  socket8: { name: '8 mm socket' },
  socket27: { name: '27 mm deep socket' },
  socket516: { name: '5/16 in socket' },
  pressureTester: { name: 'Cooling system pressure tester (parts stores lend them)' },
  blockTester: { name: 'Combustion gas tester for coolant' },
  fanWrench: { name: 'Fan clutch wrench set' },
  clipTool: { name: 'Window crank clip tool, or a rag' },
  drillRivet: { name: 'Drill with a 3/16 in bit, and a punch' },
  rivetGun: { name: 'Rivet gun for 3/16 in rivets' },
  sealPuller: { name: 'Seal puller or pry bar' },
  slideHammer: { name: 'Slide hammer with an axle bearing puller' },
  sealDriver: { name: 'Seal and bearing driver' },
};

const away = (out, id, kind = 'pull') => ({ motion: { kind, out }, [kind === 'pull' ? 'removes' : 'fits']: [id] });
export const shopProcedures = L => {
  const wheel = { from: [20, 5.5, L + 3], at: [6.5, 3.6, L] }, cover = { from: [5, 2.5, L - 11], at: [0, 3.5, L] }, bed = ['bedOuter', 'spareTire', 'bumperRear', 'tailgate', 'muffler'], gears = { from: [-1.9, 4.9, L - 4.5], at: [0, 3.44, L] }, open = [...bed, 'rearAxle', 'diffCase'];
  const P = [[0, 0.5, 0.5], [0, 6, 1.5]], F = [[0, 0, 0.45], [0, 5.5, 0.9]], W = [[0, 0, 0.5], [0, 6, 1.2]], T = [[0, 0.5, 0], [0, 4, 0.5]], R = [[-0.6, 0, 0], [-4.5, 0.5, 0]], D = [[1, 0, 0], [4.5, 0, 0]], A = [[2, 0, 0], [8, 0, 0]];
  return {
    drainCoolant: { name: 'Drain the coolant', safety: ['coolantHot', 'coolantPoison', 'impactSensors', 'batteryShort'], steps: [
      { part: 'batteryNegCable', do: 'With the engine cold, take the negative battery cable off and tuck it away from the battery.', tools: ['wrench8?'], view: { from: [-11, 15, 9], at: [-5.2, 8.4, 4] } },
      { part: 'radiatorCap', do: 'Take off the radiator cap. Press down and turn it counterclockwise.', tools: ['rags'], ...away([[0, 0.4, 0], [0, 2.5, 0]], 'radiatorCap'), view: { from: [-6, 15, 13], at: [-3, 8.8, 5] } },
      { part: 'radiator', do: 'Put a pan under the radiator and open the drain at the bottom on the left side. No drain, or it is stuck? Loosen the lower hose instead.', tools: ['drainPan', 'pliers?', 'gloves'], specs: [['Whole system', '12.1 qt'], ['Thermostat only', 'About 1 gallon is enough']], view: { from: [9, 1.6, 10.5], at: [3.2, 5, 5] }, seeThrough: ['bumperFront', 'grille', 'fenderFront', 'wheelFront', 'frameRails'] },
    ] },
    fillCoolant: { name: 'Fill the coolant and check for leaks', safety: ['coolantPoison', 'batteryShort', 'running'], supplies: ['Green ethylene glycol coolant and distilled water. Never mix it with orange Dex-Cool'], steps: [
      { part: 'radiator', do: 'Close the drain. Fill the radiator slowly with half coolant and half water.', tools: ['funnel'], specs: [['Whole system', '12.1 qt (50/50)']], view: { from: [-6, 15, 13], at: [-1, 8.6, 5] } },
      { part: 'batteryNegCable', do: 'Connect the negative battery cable again.', tools: ['wrench8?'], view: { from: [-11, 15, 9], at: [-5.2, 8.4, 4] } },
      { part: 'radiator', do: 'Start the engine with the cap off. When the upper hose gets hot, the thermostat has opened. Top up as the level drops.', tools: ['key', 'funnel', 'gloves'], view: { from: [-6, 15, 13], at: [-1, 8.6, 5] } },
      { part: 'radiatorCap', do: 'Fit the cap, and fill the recovery tank to its mark.', tools: [], specs: [['Cap', '15 psi']], ...away([[0, 0.4, 0], [0, 2.5, 0]], 'radiatorCap', 'fit'), view: { from: [-6, 15, 13], at: [-3, 8.8, 5] } },
      { part: 'waterPump', do: 'Let it run and look for drips at every joint you opened. Check the level again once the engine is cold.', tools: ['flashlight'], view: pump, seeThrough: ['radiator', 'coolingFan'] },
    ] },
    fanBeltOff: { name: 'Take the fan and belt off', steps: [
      { part: 'radiator', do: 'Undo the bolts of the upper fan shroud and lift that half out. On this model it is part of the radiator.', tools: ['socket10?', 'ratchet'], view: top },
      { part: 'coolingFan', do: 'While the belt still holds the pulley, loosen the big nut that holds the fan clutch on the pump. Spin the fan off by hand and lift it out.', tools: ['fanWrench'], stuck: ['Hit the wrench with a few sharp blows, the way the nut loosens. Keep the fan off the radiator fins.'], ...away(F, 'coolingFan'), view: pump, seeThrough: ['radiator'] },
      { part: 'beltTensioner', do: 'Turn the tensioner against its spring and slip the belt off. Take a photo of its path first.', tools: ['breakerBar'], specs: [['Tensioner drive', '3/8 in square on a later S-10', 'check']], view: pump, seeThrough: ['radiator'] },
      { part: 'serpentineBelt', do: 'Lift the belt out. Replace it if the ribs are cracked or coolant has soaked it.', tools: [], ...away(P, 'serpentineBelt'), view: pump, seeThrough: ['radiator'] },
    ] },
    fanBeltOn: { name: 'Put the belt and fan back', steps: [
      { part: 'serpentineBelt', do: 'Lay the belt along its path, turn the tensioner and slip it on. Every rib has to sit in a groove.', tools: ['breakerBar'], ...away(P, 'serpentineBelt', 'fit'), view: pump, seeThrough: ['radiator'] },
      { part: 'coolingFan', do: 'Start the fan nut by hand and tighten it. Then bolt the upper shroud on.', tools: ['fanWrench', 'torqueFt', 'socket10?', 'ratchet'], specs: [['Torque', '17 ft-lb (23 N·m) for the fan nut on the pump'], ['Fan to clutch bolts', '24 ft-lb (33 N·m)']], ...away(F, 'coolingFan', 'fit'), view: pump, seeThrough: ['radiator'] },
    ] },
    swapWaterPump: { name: 'Replace the water pump', safety: ['coolantPoison'], supplies: ['Water pump for the 1995 4.3L VIN Z, and its two gaskets', 'Thread sealant for the pump bolts'], steps: [
      { part: 'waterPump', do: 'Undo the pulley bolts and take the pulley off.', tools: ['socket8?', 'socket13?', 'ratchet'], view: pump, seeThrough: ['radiator'] },
      { part: 'heaterHosePump', do: 'Slide the clamps back. Pull the heater hose off the top of the pump and the radiator hose off its side.', tools: ['pliers', 'drainPan'], stuck: ['Slit a hose that will not let go and fit a new one.'], view: pump, seeThrough: ['radiator'] },
      { part: 'waterPump', do: 'Undo the four bolts and lift the pump off. More coolant runs out. Note where each bolt came from.', tools: ['socket13?', 'ratchet', 'extension'], stuck: ['Oil the bolt and work it back and forth. Do not force it, because it can snap in the block.'], ...away(W, 'waterPump'), view: pump, seeThrough: ['radiator'] },
      { part: 'engineBlock', do: 'Scrape both sealing faces clean and wipe them dry. Clean the bolt threads.', tools: ['scraper', 'rags', 'wireBrush'], view: pump, seeThrough: ['radiator'] },
      { part: 'waterPump', do: 'Hold the new pump beside the old one: same height, same inlet, same shaft. Coat the bolt threads with sealant, set both gaskets, and tighten the bolts crosswise.', tools: ['socket13?', 'torqueFt'], specs: [['Torque', '33 ft-lb (45 N·m) in Haynes. A video of a later S-10 uses less', 'check']], ...away(W, 'waterPump', 'fit'), view: pump, seeThrough: ['radiator'] },
      { part: 'waterPump', do: 'Push both hoses on and set the clamps. Bolt the pulley on.', tools: ['pliers', 'socket8?', 'socket13?'], specs: [['Pulley bolts', 'No value found. Snug, by hand']], view: pump, seeThrough: ['radiator'] },
    ] },
    swapThermostat: { name: 'Replace the thermostat', safety: ['coolantHot'], supplies: ['195 °F thermostat with a new seal (GM 10190925)'], steps: [
      { part: 'thermostatHousing', do: 'Take the air intake off if it is in the way. Undo the two bolts and lift the housing. The radiator hose can stay on.', tools: ['socket13?', 'ratchet', 'extension'], stuck: ['Tap the side of the housing with a soft hammer. Do not pry between the faces.'], ...away(T, 'thermostatHousing'), view: top, seeThrough: ['airCleaner', 'radiator'] },
      { part: 'intakeManifold', do: 'Lift the old thermostat out. Note which end faced up. Stuff a rag in the hole and clean the face.', tools: ['scraper', 'rags'], view: top, seeThrough: ['airCleaner', 'radiator'] },
      { part: 'thermostatHousing', do: 'Take the rag out. Set the new thermostat with its spring down toward the engine, fit the seal, and bolt the housing on.', tools: ['socket13?', 'torqueFt'], specs: [['Torque', '18 ft-lb (24 N·m)'], ['Opens at', '195 °F']], ...away(T, 'thermostatHousing', 'fit'), view: top, seeThrough: ['airCleaner', 'radiator'] },
    ] },
    swapHeaterConnector: { name: 'Replace the heater hose connector', safety: ['coolantHot'], supplies: ['Heater hose quick connector, matched to the old one', 'Thread sealant'], steps: [
      { part: 'heaterHoseIntake', do: 'Squeeze the plastic collar and pull the hose off the connector beside the thermostat. If a bracket holds the hose, unbolt it first.', tools: ['pliers?', 'socket10?', 'ratchet'], stuck: ['The old collar often breaks. That is fine, the new connector has its own.'], view: top, seeThrough: ['airCleaner'] },
      { part: 'intakeManifold', do: 'Unscrew the connector. It is soft metal and often rots away, so push straight down and turn slowly.', tools: ['socket27?', 'ratchet'], stuck: ['If it snaps, collapse the stub inward with a chisel and pick it out. Stuff a rag below so nothing falls in.'], view: top, seeThrough: ['airCleaner', 'heaterHoseIntake'] },
      { part: 'heaterHoseIntake', do: 'Put sealant on the new connector, screw it in, and push the hose on until it clicks. Tug on it.', tools: ['socket27?', 'ratchet'], specs: [['Torque', 'No value found. Snug, by hand']], view: top, seeThrough: ['airCleaner'] },
    ] },
    openDoorPanel: { name: 'Take the door panel off', safety: ['windowSpring', 'glassFall'], steps: [
      { part: 'windowCrank', do: 'Roll the window all the way up. Push the plate behind the crank in and work the spring clip out, then pull the crank off.', tools: ['clipTool'], stuck: ['Saw a rag back and forth behind the crank. It catches the clip and throws it out, so watch where it goes.'], ...away(R, 'windowCrank'), view: inside, ...wheelAway },
      { part: 'doorPanel', do: 'Undo the armrest and handle screws, then pop the clips around the edge. Lift the panel off and peel the water shield back in one piece.', tools: ['trimTool', 'flat'], ...away(R, 'doorPanel'), view: inside, ...wheelAway },
      { part: 'doorGlass', do: 'Tape the glass to the top of the door frame on both sides. Use plenty of tape.', tools: ['tape'], view: { from: [18, 13, -12], at: [7, 11, -11] } },
    ] },
    swapRegulator: { name: 'Replace the window regulator', safety: ['windowSpring', 'glassFall'], supplies: ['Manual window regulator for the correct side (not the power one)', 'Four 3/16 in rivets', 'White lithium grease'], steps: [
      { part: 'windowRegulator', do: 'Punch the pins out of the four rivets and drill the rivets out. Hold the regulator with one hand.', tools: ['drillRivet', 'glasses'], specs: [['Drill', '3/16 in']], view: inside, ...doorAway },
      { part: 'windowRegulator', do: 'Slide the rollers out of the glass channel and the channel on the door. Fold the arms and take the regulator out through the big hole.', tools: ['workGloves', 'flashlight'], ...away(R, 'windowRegulator'), view: inside, ...doorAway },
      { part: 'windowRegulator', do: 'Grease the rollers and channels. Feed the new regulator in, slide the rollers into both channels, and rivet it on.', tools: ['rivetGun', 'workGloves'], specs: [['Rivets', '3/16 in, four']], ...away(R, 'windowRegulator', 'fit'), view: inside, ...doorAway },
    ] },
    closeDoorPanel: { name: 'Test the window and fit the door panel', steps: [
      { part: 'doorGlass', do: 'Take the tape off. Push the crank on and run the window down and up. It should move evenly and seal at the top.', tools: [], view: { from: [18, 13, -12], at: [7, 11, -11] } },
      { part: 'doorPanel', do: 'Press the water shield back on, because it keeps rain out of the cab. Snap the panel on and fit the armrest and handle screws.', tools: ['flat', 'tape'], ...away(R, 'doorPanel', 'fit'), view: inside, ...wheelAway },
      { part: 'windowCrank', do: 'Put the clip into the crank and push it onto the shaft until it snaps.', tools: [], ...away(R, 'windowCrank', 'fit'), view: inside, ...wheelAway },
    ] },
    raiseRearDrumOff: { name: 'Raise the rear and take the drum off', safety: ['wheels', 'stands'], steps: [
      { part: 'rearAxle', side: 'both', do: 'Chock both front wheels. Crack the lug nuts loose, jack under the axle, and set stands under the frame or axle tubes.', tools: ['chocks2', 'jack', 'stands', 'socket19?', 'breakerBar'], view: cover, seeThrough: bed },
      { part: 'wheelRear', do: 'Take the wheel off.', tools: ['socket19?', 'ratchet'], ...away(D, 'wheelRear'), view: wheel },
      { part: 'rearDrum', do: 'Release the parking brake and pull the drum off. Gear oil on the shoes means this seal leaks.', tools: ['rags'], stuck: ['Back off the star adjuster through the slot, then tap the drum between the studs.'], ...away(D, 'rearDrum'), view: wheel },
    ] },
    axleShaftOut: { name: 'Take the axle shaft out', steps: [
      { part: 'rearAxle', side: 'both', do: 'Put a pan under the differential. Undo the cover bolts, leave one at the top, and pry the bottom open to let the oil out. Then take the cover off.', tools: ['drainPan', 'socket13?', 'ratchet', 'scraper'], view: cover, seeThrough: bed },
      { part: 'diffLockBolt', side: 'both', do: 'Turn the wheel hub until the small lock bolt shows. Undo it and pull it out.', tools: ['socket516?', 'ratchet'], stuck: ['Use a 6-point socket. This bolt is known to snap.'], ...away([[-.3, 0, 0], [-1.6, 0, 0]], 'diffLockBolt'), view: gears, seeThrough: open },
      { part: 'diffPinionShaft', side: 'both', do: 'Slide the pinion shaft out. Do not turn the axle after that, or the small gears fall out.', tools: ['workGloves'], ...away([[0, -.3, 0], [0, -1.8, 0]], 'diffPinionShaft'), view: gears, seeThrough: open },
      { part: 'axleClips', do: 'Have a helper push the shaft inward. The C-shaped clip on its inner end comes loose: pick it out.', tools: ['helper', 'pliers?'], ...away([[0, 0, -.2], [0, 0, -1.6]], 'axleClips'), view: gears, seeThrough: open },
      { part: 'axleShaft', do: 'Pull the shaft straight out and hold it up so the splines do not cut the seal. Look at where the bearing runs: pits or grooves mean a new shaft.', tools: ['workGloves'], ...away(A, 'axleShaft'), view: wheel },
    ] },
    swapAxleSeal: { name: 'Replace the seal and bearing', supplies: ['Rear axle seal', 'Axle bearing, if the old one is rough or the shaft is marked', 'Brake shoes, if gear oil got on them'], steps: [
      { part: 'axleSeal', do: 'Pry the old seal out. If the bearing is rough or loose, pull it out with the slide hammer.', tools: ['sealPuller', 'slideHammer?'], ...away(D, 'axleSeal'), view: wheel },
      { part: 'axleSeal', do: 'Wipe the tube clean. Oil the new bearing and drive it in with its numbers facing out. Grease the lip of the seal and drive it in flush.', tools: ['sealDriver', 'rags'], specs: [['Seal depth', 'Flush with the end of the tube']], ...away(D, 'axleSeal', 'fit'), view: wheel },
    ] },
    axleShaftIn: { name: 'Fit the axle shaft and fill the axle', supplies: ['80W-90 GL-5 gear oil, about 2 qt', 'Differential cover gasket or RTV sealant', 'New pinion shaft lock bolt', 'Blue threadlocker'], steps: [
      { part: 'axleShaft', do: 'Slide the shaft in, held up off the seal, until its splines catch.', tools: ['workGloves'], ...away(A, 'axleShaft', 'fit'), view: wheel },
      { part: 'axleClips', do: 'Push the shaft in, fit the C-clip, and pull the shaft back out to seat the clip in the side gear.', tools: ['helper', 'pliers?'], ...away([[0, 0, -.2], [0, 0, -1.6]], 'axleClips', 'fit'), view: gears, seeThrough: open },
      { part: 'diffPinionShaft', side: 'both', do: 'Slide the pinion shaft in and line up its hole with the hole in the case.', tools: ['workGloves'], ...away([[0, -.3, 0], [0, -1.8, 0]], 'diffPinionShaft', 'fit'), view: gears, seeThrough: open },
      { part: 'diffLockBolt', side: 'both', do: 'Put in a new lock bolt with threadlocker and tighten it.', tools: ['socket516?', 'torqueFt'], specs: [['Torque', '27 ft-lb (36 N·m), 1994-95']], ...away([[-.3, 0, 0], [-1.6, 0, 0]], 'diffLockBolt', 'fit'), view: gears, seeThrough: open },
      { part: 'rearAxle', side: 'both', do: 'Clean both faces and bolt the cover on with a gasket or RTV. Fill through the side plug until oil reaches the bottom of the hole.', tools: ['scraper', 'socket13?', 'torqueFt', 'funnel'], specs: [['Oil', '80W-90 GL-5, about 2.0 qt'], ['Cover bolts', 'See your manual', 'check']], view: cover, seeThrough: bed },
    ] },
    drumOnLowerRear: { name: 'Fit the drum and wheel and lower the truck', safety: ['stands'], steps: [
      { part: 'rearDrum', do: 'Clean the drum with brake cleaner and slide it on.', tools: ['rags'], ...away(D, 'rearDrum', 'fit'), view: wheel },
      { part: 'wheelRear', do: 'Put the wheel on and snug the lug nuts.', tools: ['socket19?', 'ratchet'], ...away(D, 'wheelRear', 'fit'), view: wheel },
      { part: 'rearAxle', side: 'both', do: 'Lower the truck and torque the lug nuts in a star pattern. Press the brake pedal until it is firm, and drive a short way. Then look for oil at the wheel.', tools: ['jack', 'stands', 'torqueFt', 'socket19?', 'chocks2'], specs: [['Lug nuts', '95 ft-lb (129 N·m)']], view: cover, seeThrough: bed },
    ] },
  };
};

const cooling = (own, hood = ['openHood', 'drainCoolant']) => [...hood, ...own, 'fillCoolant', 'closeHood'];
const pumpWork = ['fanBeltOff', 'swapWaterPump', 'fanBeltOn'];
export const shopJobs = L => ({
  coolantLeak: { name: 'Find a coolant leak', area: 'bay', files: ['base', 'body'], part: 'waterPump', parts: [], procedures: [], related: [['waterPumpSwap', 'If you already know that the pump drips.']], view: engine },
  waterPumpSwap: { name: 'Water pump', area: 'bay', files: ['base', 'body'], part: 'waterPump', parts: ['waterPump'], procedures: cooling(pumpWork), related: [['coolantLeak', 'If you don’t know yet where the coolant comes from.'], ['thermostatSwap', 'A new thermostat is cheap while the coolant is out.']], view: pump },
  thermostatSwap: { name: 'Thermostat', area: 'bay', files: ['base', 'body'], part: 'thermostatHousing', parts: ['thermostatHousing'], procedures: cooling(['swapThermostat']), related: [['coolantLeak', 'If coolant is going missing too.']], view: top },
  windowLift: { name: 'Window crank and regulator', area: 'cabin', files: ['base', 'body'], part: 'windowRegulator', parts: ['windowRegulator', 'windowCrank'], sides: true, procedures: ['openDoorPanel', 'swapRegulator', 'closeDoorPanel'], view: inside },
  axleSealSwap: { name: 'Rear axle seal and bearing', area: 'bed', files: ['base', 'body', 'inside'], part: 'axleSeal', parts: ['axleSeal', 'axleShaft'], sides: true, procedures: ['raiseRearDrumOff', 'axleShaftOut', 'swapAxleSeal', 'axleShaftIn', 'drumOnLowerRear'], view: { from: [20, 5.5, L + 3], at: [6.5, 3.6, L] } },
});

const dry = no => ({ ask: 'Does the system hold its pressure, and is everything dry?', no });
export const shopChecks = {
  coolantLeak: {
    start: 'level', safety: ['coolantHot', 'coolantPoison', 'running'],
    steps: {
      level: { part: 'coolantReservoir', view: { from: [-12, 15, 8], at: [-5.5, 8, 1.4] }, do: 'With the engine cold, look at the level in the recovery tank. Then open the radiator cap and look inside.', tools: ['flashlight'], ask: 'What do you see?', answers: [['Low, or it keeps dropping', 'oil'], ['Oil or brown sludge in it', 'gas'], ['Full, and it stays full', 'fine']] },
      oil: { part: 'oilFillCap', view: engine, do: 'Pull the oil dipstick and look under the oil filler cap.', tools: ['rags'], stuck: ['A little pale foam under the cap can come from short trips in the cold.'], ask: 'How does the oil look?', answers: [['Like oil', 'carpet'], ['Milky, or the level has risen', 'gas']] },
      carpet: { part: 'heaterCore', area: 'cabin', view: { from: [-1, 9.5, -14], at: [-4.5, 7.2, -5] }, seeThrough: ['dashboard', 'gloveDoor', 'dashSpeakerCover', 'dashBezel', 'instrumentCluster', 'kneePanel'], do: 'Feel the carpet on the passenger side. Run the heater fan and smell the air.', tools: [], ask: 'Is it wet or sweet-smelling inside?', answers: [['Dry, no smell', 'press'], ['Wet carpet, sweet smell or foggy windshield', 'core']] },
      press: { part: 'radiatorCap', view: { from: [-6, 15, 13], at: [-3, 8.8, 5] }, do: 'Put the pressure tester on the radiator and pump it up. Wait ten minutes and watch the gauge.', tools: ['pressureTester'], specs: [['Never above', '15 psi']], stuck: ['No tester? Warm the engine up, switch it off, and look with a flashlight.'], ask: 'Where does coolant show up?', answers: [['At the front of the engine', 'front'], ['On top of the engine, by the thermostat', 'top'], ['At the radiator or its hoses', 'radiator'], ['Nowhere, but pressure drops', 'gas']] },
      front: { part: 'waterPump', view: pump, seeThrough: ['radiator', 'coolingFan'], do: 'Find the small weep hole in the water pump, behind the pulley. Then hold the pulley and rock it up and down.', tools: ['flashlight'], ask: 'What do you find?', answers: [['Drips or brown crust at the hole', 'pump'], ['The pulley wobbles', 'pump'], ['Both are fine, a hose is wet', 'hoses'], ['None of these', 'none']] },
      top: { part: 'thermostatHousing', view: top, seeThrough: ['airCleaner', 'radiator'], do: 'Dry the top of the intake manifold, then pressurize again and watch.', tools: ['rags', 'flashlight'], ask: 'Where does it start?', answers: [['Around the thermostat housing', 'stat'], ['At the heater hose connector', 'connector'], ['Along the edge of the intake manifold', 'intake'], ['None of these', 'none']] },
      gas: { part: 'radiator', view: { from: [-6, 15, 13], at: [-3, 8.8, 5] }, do: 'With the coolant a little low and the cap off, let the cold engine idle. Hold the gas tester over the filler neck for two minutes.', tools: ['blockTester', 'glasses', 'gloves'], specs: [['Exhaust gas', 'Turns the blue fluid yellow']], ask: 'What color is the fluid?', answers: [['Yellow or green', 'head'], ['Still blue, pressure still drops', 'none'], ['Still blue, oil and coolant were mixed', 'intake']] },
    },
    ends: {
      pump: { name: 'Water pump', why: 'Coolant at the weep hole or a loose shaft means the pump is worn out.', part: 'waterPump', parts: ['waterPump'], procedures: cooling(pumpWork), after: dry('press') },
      stat: { name: 'Thermostat seal', why: 'It starts at the joint of the thermostat housing.', part: 'thermostatHousing', parts: ['thermostatHousing'], procedures: cooling(['swapThermostat']), after: dry('press') },
      connector: { name: 'Heater hose connector', why: 'The quick connector in the intake manifold is wet. It is known to corrode.', part: 'heaterHoseIntake', parts: ['heaterHoseIntake'], procedures: cooling(['swapHeaterConnector']), after: dry('press') },
      hoses: { name: 'A hose or clamp', why: 'The pump is dry, but a hose is wet.', part: 'heaterHosePump', advice: ['Tighten or replace the clamp first, and test again.', 'Replace a hose that is soft, cracked or swollen. Heater hoses are sold by the foot.', 'Drain the coolant below that hose before you pull it off.'] },
      radiator: { name: 'Radiator, cap or radiator hose', why: 'The coolant shows up at the radiator.', part: 'radiator', advice: ['A wet hose end: replace the clamp or the hose.', 'A wet seam or wet fins: the radiator needs replacing.', 'A wet neck: fit a new 15 psi cap and test again.'] },
      core: { name: 'Heater core', why: 'Coolant inside the cab comes from the heater core or its pipes.', part: 'heaterCore', advice: ['To keep driving for now, join the two heater hoses in the engine bay. You lose the heat.', 'The core sits behind the dash on the passenger side. Plan a day for it.', 'Dry the carpet, because wiring runs under it.'] },
      intake: { name: 'Intake manifold gasket', why: 'The leak follows the edge of the intake manifold, or oil and coolant mix without exhaust gas.', part: 'intakeManifold', advice: ['Do not drive with milky oil. It ruins the bearings.', 'The intake manifold has to come off for new gaskets, and the oil needs changing after.'] },
      head: { name: 'Head gasket or a cracked head', why: 'Exhaust gas is getting into the coolant.', part: 'engineBlock', advice: ['Stop driving the truck.', 'A compression or leak-down test shows which cylinder it is.', 'Get a price from a shop before you buy parts.'] },
      fine: { ok: true, name: 'No leak', why: 'The level stays where it should.' },
      none: { name: 'Cause not found', advice: ['Write down what each check showed.', 'Add UV dye to the coolant, drive for a day, and look with a UV light.', 'Freeze plugs at the sides and back of the block can leak too.'] },
    },
  },
};
