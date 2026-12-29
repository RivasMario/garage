export default {
  removeMirrorGlass: {
    name: 'Remove the mirror glass', safety: ['mirrorGlass'],
    steps: [
      { part: 'mirror_glass', with: ['mirror_glass_holder'], do: 'Push the top edge of the glass in.', tools: ['workGloves', 'glasses'],
        stuck: ['Push until the glass stops. The bottom edge comes toward you.', 'Warm the mirror first in cold weather. Cold plastic breaks easily.'], pose: { parts: ['mirror_glass', 'mirror_glass_holder', 'mirror_pivot_plate'], pivot: [8.836, 0.988, -13.127], axis: [0.86, 0, -0.511], deg: -7 }, view: { from: [7.788, 0.399, -16.275], at: [8.738, 0.919, -13.225] }, was: { mirror_glass: [8.75, 1, -13.26] } },
      { part: 'mirror_glass', with: ['mirror_glass_holder'], do: 'Pull the bottom edge out until the clips let go, then take the glass off.', tools: ['workGloves', 'glasses'], specs: [['Clips', '4']],
        stuck: ['Put your fingers behind the bottom edge and pull evenly.', 'If wires go to the glass, unplug them before you take it away.'], pose: { parts: ['mirror_glass', 'mirror_glass_holder', 'mirror_pivot_plate'], pivot: [8.836, 0.988, -13.127], axis: [0.86, 0, -0.511], deg: 0 }, motion: { kind: 'pull', out: [[-0.154, 0.015, -0.259], [-0.77, 0.25, -1.296]] }, removes: ['mirror_glass', 'mirror_glass_holder'], view: { from: [7.788, 0.399, -16.275], at: [8.738, 0.919, -13.225] }, was: { mirror_glass: [8.75, 1, -13.26] } },
    ],
  },
  fitMirrorGlass: {
    name: 'Fit the mirror glass', safety: ['mirrorGlass'],
    steps: [
      { part: 'mirror_glass_holder', with: ['mirror_glass'], do: 'Set the glass on the frame and press the bottom until the lower clips snap in.', tools: ['workGloves', 'glasses'], specs: [['Clips', '2 lower']],
        stuck: ['Line up all four clips with the openings in the frame first.', 'Press through a cloth, with your palm.'], motion: { kind: 'fit', out: [[-0.154, 0.015, -0.259], [-0.77, 0.25, -1.296]] }, fits: ['mirror_glass', 'mirror_glass_holder'], view: { from: [7.788, 0.399, -16.275], at: [8.738, 0.919, -13.225] }, was: { mirror_glass_holder: [8.75, 1, -13.26] } },
      { part: 'mirror_glass_holder', with: ['mirror_glass'], do: 'Press the top until the upper clips snap in.', tools: ['workGloves', 'glasses', 'rags'], specs: [['Clips', '2 upper']],
        stuck: ['The gap around the glass should be even.', 'Pull lightly on each corner. No corner should come off.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, seeThrough: ['mirror_glass'], was: { mirror_glass_holder: [8.75, 1, -13.26] } },
    ],
  },
  seatMirrorFrame: {
    name: 'Seat the mirror frame', safety: [],
    steps: [
      { part: 'mirror_pivot_plate', do: 'Press the frame in at the bottom until it snaps onto the lower drive pin.', tools: [], specs: [['Location', 'Below the middle screw']],
        stuck: ['Look in from the side to line up the ball on the pin with the frame.', 'If the ball or its socket is broken, the frame won’t stay on. The mirror needs replacing.'], view: { from: [8.207, -0.301, -15.792], at: [8.787, 0.899, -13.192] }, was: { mirror_pivot_plate: [8.81, 0.99, -13.16] } },
      { part: 'mirror_pivot_plate', do: 'Press the frame in at the outer side until it snaps onto the outer drive pin.', tools: [], specs: [['Location', 'On the side away from the door']],
        stuck: ['Tilt the frame toward the outer side while you press.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_pivot_plate: [8.81, 0.99, -13.16] } },
      { part: 'mirror_pivot_plate', do: 'Rock the frame and check that it stays on both pins.', tools: [], stuck: ['If it lifts off again, the ball or its socket is worn.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_pivot_plate: [8.81, 0.99, -13.16] } },
    ],
  },
  tightenMirrorFrame: {
    name: 'Tighten the pivot screw', safety: [],
    steps: [
      { part: 'mirror_pivot_screw', do: 'Tighten the middle screw a little until the frame stops wobbling.', tools: ['phillips'], specs: [['Torque', 'No value given. Snug, by hand'], ['Turn', 'A quarter turn at a time', 'check']],
        stuck: ['The screw works against a spring. Don’t tighten it all the way down.', 'If it keeps turning without getting tight, the thread is stripped and the mirror needs replacing.'], motion: { kind: 'turn', deg: -90 }, view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_pivot_screw: [8.86, 0.99, -13.08] } },
      { part: 'mirror_pivot_plate', do: 'Tilt the frame by hand in all four directions.', tools: [], stuck: ['It should tilt with light resistance. If it sticks, loosen the screw a little.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_pivot_plate: [8.81, 0.99, -13.16] } },
    ],
  },
  unplugMirror: {
    name: 'Unplug the mirror', safety: [],
    steps: [
      { part: 'mirror_door_connector', do: 'Squeeze the lock clip and pull the two connectors apart.', tools: [], specs: [['Location', 'Behind the door speaker']],
        stuck: ['Pull on the connectors, not on the wires.', 'The connector may be taped or clipped inside the door.'], pose: { parts: ['mirror_door_connector'], pivot: [7.397, -1.087, -8.736], axis: [1, 0, 0], deg: -9 }, view: { from: [4.7, -2.343, -9.54], at: [7.8, -2.843, -9.09] }, seeThrough: [], was: { mirror_door_connector: [7.67, -2.04, -8.89] } },
    ],
  },
  plugInMirror: {
    name: 'Plug in the mirror', safety: [],
    steps: [
      { part: 'mirror_door_connector', do: 'Push the two connectors together until they click.', tools: [], specs: [['Location', 'Behind the door speaker']],
        stuck: ['Pull lightly on the connectors. They should stay together.'], pose: { parts: ['mirror_door_connector'], pivot: [7.397, -1.087, -8.736], axis: [1, 0, 0], deg: 0 }, view: { from: [4.7, -2.343, -9.54], at: [7.8, -2.843, -9.09] }, was: { mirror_door_connector: [7.67, -2.04, -8.89] } },
    ],
  },
  removeMirror: {
    name: 'Remove the mirror', safety: [],
    steps: [
      { part: 'mirror_housing', do: 'Fold the mirror forward.', tools: [], stuck: ['Push the outer end toward the front of the car. The two screws come into view in the base.'], pose: { parts: ['mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires'], pivot: [7.852, 0.477, -12.535], axis: [0.24, 0.971, 0], deg: -75 }, view: { from: [10.425, 1.899, -15.106], at: [8.025, 0.499, -12.506] }, was: { mirror_housing: [8.67, 1.01, -12.96] } },
      { part: 'mirror_screw_rear', do: 'Remove the rear screw.', tools: ['phillips?'], stuck: ['Hold the mirror so it doesn’t fold back.', 'Cover the paint around the base with a cloth.'], motion: { kind: 'turn', deg: 300, lift: 0.34 }, removes: ['mirror_screw_rear'], view: { from: [8.33, 3.47, -13.13], at: [7.84, 0.25, -12.85] }, was: { mirror_screw_rear: [7.84, 0.25, -12.85] } },
      { part: 'mirror_screw_front', do: 'Hold the mirror and remove the front screw.', tools: ['phillips?'], stuck: ['The mirror can tip once this screw is out.'], motion: { kind: 'turn', deg: 300, lift: 0.34 }, removes: ['mirror_screw_front'], view: { from: [10.001, 2.499, -13.865], at: [7.971, 0.449, -12.315] }, seeThrough: ['mirror_housing', 'mirror_arm', 'mirror_base'], was: { mirror_screw_front: [7.84, 0.25, -12.19] } },
      { part: 'mirror_base', with: ['mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires', 'mirror_base_gasket', 'mirror_cable', 'mirror_connector'], do: 'Lift the mirror off and pull its cable up out of the door.', tools: [], stuck: ['Turn the connector lengthwise to get it through the hole.', 'Guide the cable from inside the door.'],
        motion: { kind: 'pull', out: [[0.1, 0.4, 0], [0.5, 1.8, 0]] }, removes: ['mirror_base', 'mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires', 'mirror_base_gasket', 'mirror_cable', 'mirror_connector'], view: { from: [11.533, 2.599, -16.018], at: [8.333, 0.749, -12.318] }, was: { mirror_base: [7.84, 0.48, -12.52] } },
    ],
  },
  fitMirror: {
    name: 'Fit the mirror', safety: [],
    steps: [
      { part: 'mirror_base', with: ['mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires', 'mirror_base_gasket', 'mirror_cable', 'mirror_connector'], do: 'Feed the cable into the door and set the mirror on its base.', specs: [['Gasket', 'Between the base and the door']], stuck: ['Put the connector through the hole first.', 'Check that the gasket lies flat and the cable isn’t pinched.'],
        motion: { kind: 'fit', out: [[0.1, 0.4, 0], [0.5, 1.8, 0]] }, fits: ['mirror_base', 'mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires', 'mirror_base_gasket', 'mirror_cable', 'mirror_connector'], view: { from: [11.533, 2.599, -16.018], at: [8.333, 0.749, -12.318] }, was: { mirror_base: [7.84, 0.48, -12.52] } },
      { part: 'mirror_screw_front', do: 'Fit the front screw and turn it in a few turns.', tools: ['phillips?'], stuck: ['Start it by hand so it doesn’t go in crooked.'], motion: { kind: 'turn', deg: -300, lift: 0.34, fit: true }, fits: ['mirror_screw_front'], view: { from: [10.001, 2.499, -13.865], at: [7.971, 0.449, -12.315] }, seeThrough: ['mirror_housing', 'mirror_arm', 'mirror_base'], was: { mirror_screw_front: [7.84, 0.25, -12.19] } },
      { part: 'mirror_screw_rear', do: 'Fit the rear screw, then tighten both screws.', tools: ['phillips?'], specs: [['Torque', 'No value given. Snug, by hand']], stuck: ['Tighten them until the base sits firmly. More force can strip the thread.'], motion: { kind: 'turn', deg: -300, lift: 0.34, fit: true }, fits: ['mirror_screw_rear'], view: { from: [8.33, 3.47, -13.13], at: [7.84, 0.25, -12.85] }, was: { mirror_screw_rear: [7.84, 0.25, -12.85] } },
      { part: 'mirror_housing', do: 'Fold the mirror back until it clicks into place.', tools: [], stuck: ['The mirror should cover both screws.'], pose: { parts: ['mirror_housing', 'mirror_arm', 'mirror_actuator', 'mirror_actuator_screws', 'mirror_pin_outer', 'mirror_pin_lower', 'mirror_pivot_plate', 'mirror_pivot_screw', 'mirror_glass_holder', 'mirror_glass', 'mirror_head_wires'], pivot: [7.852, 0.477, -12.535], axis: [0.24, 0.971, 0], deg: 0 }, view: { from: [10.425, 1.899, -15.106], at: [8.025, 0.499, -12.506] }, was: { mirror_housing: [8.67, 1.01, -12.96] } },
    ],
  },
  removeMirrorSwitch: {
    name: 'Remove the mirror switch', safety: [],
    steps: [
      { part: 'mirror_switch', with: ['mirror_switch_knob', 'mirror_switch_connector'], do: 'Reach behind the switch, squeeze its left and right sides and push it out.', tools: [], specs: [['Location', 'Left of the center panel']],
        stuck: ['Squeeze both sides at the same time to free the clips.'], pose: { parts: ['mirror_switch', 'mirror_switch_knob', 'mirror_switch_connector'], pivot: [1.862, -1.022, -10.864], axis: [1, 0, 0], deg: 0, move: [0, 0.17, -0.47] }, view: { from: [0.623, -0.055, -12.371], at: [1.883, -1.005, -10.921] }, was: { mirror_switch: [1.8, -0.98, -10.71] } },
      { part: 'mirror_switch_connector', do: 'Press the lock tab and pull the connector off the switch.', tools: [], stuck: ['Pull on the connector, not on the wires.'], pose: { parts: ['mirror_switch_connector'], pivot: [1.862, -1.022, -10.864], axis: [1, 0, 0], deg: 0, move: [0, 0.04, -0.12] }, view: { from: [0.623, -0.055, -12.371], at: [1.883, -1.005, -10.921] }, seeThrough: ['mirror_switch', 'mirror_switch_knob', 'dash_lower'], was: { mirror_switch_connector: [1.66, -1.12, -10.2] } },
    ],
  },
  fitMirrorSwitch: {
    name: 'Fit the mirror switch', safety: [],
    steps: [
      { part: 'mirror_switch_connector', do: 'Push the connector onto the switch until it clicks.', tools: [], stuck: ['The connector only fits one way.'], pose: { parts: ['mirror_switch_connector'], pivot: [1.862, -1.022, -10.864], axis: [1, 0, 0], deg: 0, move: [0, 0.17, -0.47] }, view: { from: [0.623, -0.055, -12.371], at: [1.883, -1.005, -10.921] }, seeThrough: ['mirror_switch', 'mirror_switch_knob', 'dash_lower'], was: { mirror_switch_connector: [1.66, -1.12, -10.2] } },
      { part: 'mirror_switch', with: ['mirror_switch_knob', 'mirror_switch_connector'], do: 'Push the switch into the dashboard until its clips snap in.', tools: [], stuck: ['Tuck the wires in first so they don’t get pinched.'], pose: { parts: ['mirror_switch', 'mirror_switch_knob', 'mirror_switch_connector'], pivot: [1.862, -1.022, -10.864], axis: [1, 0, 0], deg: 0 }, view: { from: [1.553, -0.283, -12.967], at: [1.863, -1.013, -10.867] }, was: { mirror_switch: [1.8, -0.98, -10.71] } },
    ],
  },
  fitMirrorFuse: {
    name: 'Replace the fuse', supplies: ['Blade fuse, 10 A'], safety: [],
    steps: [
      { side: 'both', do: 'Push a new 10 amp fuse into the RADIO slot.', tools: ['fusePuller'], specs: [['Location', 'Fuse panel under the dashboard, driver’s side'], ['Fuse', 'No. 8, RADIO, 10 A']], stuck: ['Never fit a stronger fuse.', 'If the new fuse blows too, there is a short in the circuit. Have the wiring checked.'], view: { from: [1.553, -0.283, -12.967], at: [1.863, -1.013, -10.867] } },
    ],
  },
  testMirror: {
    name: 'Test the mirror', safety: [],
    steps: [
      { part: 'mirror_glass', do: 'Turn the ignition to ACC and move the mirror in all four directions.', specs: [['Switch', 'Left of the center panel'], ['Selector', 'Slide it to the side you’re testing']], stuck: ['Hold each direction for about 3 seconds.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_glass: [8.75, 1, -13.26] } },
      { part: 'mirror_glass', do: 'Sit in the driver’s seat and adjust the mirror to your view.', stuck: ['You should just see the side of the car at the inner edge of the glass.'], view: { from: [7.888, 1.549, -16.475], at: [8.738, 0.919, -13.225] }, was: { mirror_glass: [8.75, 1, -13.26] } },
    ],
  },
};
