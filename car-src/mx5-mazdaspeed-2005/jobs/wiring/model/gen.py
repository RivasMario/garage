"""writes out/parts.js, out/details.js (app data of the wiring) from wires.json"""
import json
W=json.load(open('/root/w/wires.json'));N=W['codes']
def words(cs):
    t=[]
    for c in cs:t.append('/'.join(N[x] for x in c.split('/')))
    s=', '.join(t);return s[0].upper()+s[1:]
q=lambda s:"'"+s.replace("'",'’')+"'"
P=[];D=[]
def part(i,name,nodes,does,specs=(),**k):
    sp=', '.join('['+', '.join(map(q,x))+']' for x in specs)
    more=''.join(f', {a}: {b}' for a,b in k.items() if a not in('fr','to'))
    P.append(f"  {i}: {{ name: {q(name)}, file: 'wiring', nodes: [{', '.join(map(q,nodes))}]{more}"+(f", specs: [{sp}]" if sp else '')+' },')
    e=[f"does: {q(does)}"]+[f"{a}: {q(v)}" for a,v in(('from',k.get('fr')),('to',k.get('to'))) if v]
    D.append(f"  {i}: {{ {', '.join(e)} }},")
P.append('  // fuses, relay, amplifier')
part('wireFuseBlock','Interior fuse box',['wire_fuse_block'],'Splits the power from the engine bay fuse box between the circuits in the cabin.',[['Location','Under the dash, driver\'s side'],['Fuses','20']])
part('wireFuses','Interior fuses',['wire_fuses'],'Each one protects a circuit. Too much current melts it and cuts the power.',[['Fuses','15']])
part('wireFuseAudio','Audio fuse',['wire_fuse_audio'],'Protects the power wire to both amplifiers.',[['Rating','20 A'],['Position','20']])
part('wireFuseRoom','Room fuse',['wire_fuse_room'],'Protects the radio\'s constant power, which keeps its clock and settings.',[['Rating','10 A'],['Position','22']])
part('wireFuseRadio','Radio fuse',['wire_fuse_radio'],'Protects the power that comes on with the key and turns the radio on.',[['Rating','10 A'],['Position','8']])
part('wireFuseWindow','Power window fuse',['wire_fuse_window'],'Protects the power wire to the window switch.',[['Rating','30 A'],['Position','16']])
part('wireFuseLock','Door lock fuse',['wire_fuse_lock'],'Protects the power wire to the lock control module.',[['Rating','10 A'],['Position','19']])
part('wireRelay','Audio relay',['wire_relay'],'A switch worked by the radio. It gives both amplifiers power only while the radio is on.',[['Location','Under the dash, driver\'s side']])
part('wireRelayPlug','Audio relay connector',['wire_relay_plug'],'Connects the audio relay to its four wires.',[['Wires','4']])
part('wireRelayBracket','Relay bracket',['wire_relay_bracket'],'Holds the audio relay and three more relays under the dash.')
part('wireRelayScrews','Relay bracket bolts',['wire_relay_bracket_screws'],'Hold the relay bracket on the dash frame.')
part('wireAmp','Door speaker amplifier',['wire_amp'],'Makes the radio\'s weak signal strong enough for the door speakers.',[['Brand','Bose'],['Location','Behind the center of the dash'],['Nuts','4']])
part('wireAmpPlug','Door amplifier connector',['wire_amp_plug'],'Brings power and signal in, and takes the sound out to both doors.',[['Wires','11']])
part('wireAmpHanger','Amplifier bracket',['wire_amp_hanger'],'Hangs the amplifier under the dash frame.')
part('wireAmpNuts','Amplifier nuts',['wire_amp_nuts'],'Hold the amplifier on its bracket.',[['Nuts','4']])
P.append('  // connectors between the harnesses')
part('wireX05','Dash connector, driver\'s side',['wire_x05_f','wire_x05_i'],'Joins the cabin wiring to the dash wiring. Most of the wires for the radio and the mirrors pass through it.',[['Location','Under the dash, driver\'s side']])
part('wireX06','Dash connector, passenger\'s side',['wire_x06_f','wire_x06_i'],'Joins the cabin wiring to the dash wiring. The passenger\'s door speaker and mirror are wired through it.',[['Location','Under the dash, passenger\'s side']])
part('wireX07','Rear wiring connector',['wire_x07_f','wire_x07_rear'],'Joins the cabin wiring to the wiring behind the seats.',[['Location','Behind the driver\'s door']])
part('wireX10','Door wiring connector',['wire_x10'],'Joins the cabin wiring to the wires in the door.',[['Location','Door pillar, one on each side']])
part('wireX03','Ignition switch connector',['wire_x03'],'Takes power to the ignition switch and back.',[['Location','Steering column']])
P.append('  // grounds')
part('wireGroundDash','Dash ground',['wire_ground_dash'],'Joins the ground wires of the audio relay and the mirror switch to the body, the way back to the battery.',[['Location','Dash frame, driver\'s side']])
part('wireGroundDashBolt','Dash ground bolt',['wire_ground_dash_bolt'],'Clamps the ground terminal to bare metal.',axis='[0, 0, -1]')
part('wireGroundJoint','Ground connector',['wire_ground_joint'],'Joins the ground wires of the windows and the locks to the body, the way back to the battery.',[['Location','Dash frame, driver\'s side']])
part('wireGroundJointBolt','Ground connector bolt',['wire_ground_joint_bolt'],'Clamps the ground terminal to bare metal.',axis='[0, 0, -1]')
part('wireGroundConsole','Console ground',['wire_ground_console'],'Joins the ground wires of the radio and the windbreaker to the body, the way back to the battery.',[['Location','Behind the console, passenger\'s side']])
part('wireGroundConsoleBolt','Console ground bolt',['wire_ground_console_bolt'],'Clamps the ground terminal to bare metal.',axis='[-1, 0, 0]')
P.append('  // harnesses: the tape round the wires')
part('wireLoomFront','Cabin wiring harness',['wire_loom_front'],'The bundle that runs from the engine bay fuse box, under the dash and along the driver\'s door sill to the back.')
part('wireLoomDash','Dash wiring harness',['wire_loom_dash'],'The bundle behind the dash. It feeds the radio, the relay and the door speaker amplifier.')
part('wireLoomRear','Rear wiring harness',['wire_loom_rear'],'The bundle behind the seats. It feeds the windbreaker.')
part('wireLoomClips','Harness clips',['wire_loom_clips'],'Hold the harnesses on the body.')
part('wireLoomDoor','Door lock wiring harness',['wire_loom_door'],'The bundle inside the door that feeds the lock and its switches.')
part('wireLoomDoorClips','Door harness clips',['wire_loom_door_clips'],'Hold the harness on the inside of the door.',[['Clips','5']])
part('wireGrommet','Firewall grommet',['wire_firewall_grommet'],'Seals the hole where the wires pass from the engine bay into the cabin.')
P.append('  // wires. `colors`: base/stripe, codes in circuits.js')
R='dash_radio_plug'
wires=[
('wireFeed','wire_f_feed','Audio and lock supply wire','12 V, always on','fuseBox','wireFuseBlock','Feeds the audio fuse and the door lock fuse.'),
('wireRoomFeed','wire_f_room_feed','Room fuse supply wire','12 V, always on','fuseBox','wireFuseBlock','Feeds the room fuse.'),
('wireKeyFeed','wire_f_key_feed','Ignition switch supply wire','12 V, always on','fuseBox','wireX03','Feeds the ignition switch.'),
('wireKey','wire_f_key','Accessory wire','12 V with the key at ACC or ON','wireX03','wireFuseBlock','Feeds the radio fuse once the key is turned.'),
('wireAudio','wire_f_audio','Audio fuse wire','12 V, always on','wireFuseBlock','wireX05','Takes power from the audio fuse toward the relay.'),
('wireRadioBattery','wire_f_radio_battery','Radio constant power wire, cabin','12 V, always on','wireFuseBlock','wireX05','Keeps the radio\'s clock and settings.'),
('wireRadioKey','wire_f_radio_key','Radio key power wire, cabin','12 V with the key at ACC or ON','wireFuseBlock','wireX05','Turns the radio on with the key.'),
('wireRearSignal','wire_f_rear_signal','Windbreaker signal wires, cabin','Weak sound signal','wireX05','wireX07','Take the rear sound along the driver\'s door sill to the back.'),
('wireRearPower','wire_f_rear_power','Windbreaker power wire, cabin','12 V while the radio is on','wireX05','wireX07','Takes power from the relay to the back.'),
('wireRearGround','wire_f_rear_ground','Windbreaker ground wire, cabin','Ground','wireX07','wireX05','Return path of the windbreaker amplifier.'),
('wireDoorLeft','wire_f_door_left','Driver\'s door speaker wires, cabin','Amplified sound','wireX05','wireX10','Take the sound to the driver\'s door.'),
('wireDoorRight','wire_f_door_right','Passenger\'s door speaker wires, cabin','Amplified sound','wireX06','wireX10','Take the sound to the passenger\'s door.'),
('wireRelayFeed','wire_i_relay_feed','Relay supply wire','12 V, always on','wireX05','wireRelayPlug','Feeds the audio relay.'),
('wireAmpPower','wire_i_amp_power','Door amplifier power wire','12 V while the radio is on','wireRelayPlug','wireAmpPlug','Powers the door speaker amplifier.'),
('wireRearPowerDash','wire_i_rear_power','Windbreaker power wire, dash','12 V while the radio is on','wireAmpPower','wireX05','Branches off the door amplifier\'s power wire and goes to the windbreaker.'),
('wireTurnOn','wire_i_turn_on','Relay switching wire','12 V while the radio is on',R,'wireRelayPlug','The radio switches the audio relay through this wire. Without it both amplifiers stay off.'),
('wireRelayGround','wire_i_relay_ground','Relay ground wire','Ground','wireRelayPlug','wireGroundDash','Return path of the relay\'s switching side.'),
('wireRadioBatteryDash','wire_i_radio_battery','Radio constant power wire, dash','12 V, always on','wireX05',R,'Keeps the radio\'s clock and settings.'),
('wireRadioKeyDash','wire_i_radio_key','Radio key power wire, dash','12 V with the key at ACC or ON','wireX05',R,'Turns the radio on with the key.'),
('wireRadioGround','wire_i_radio_ground','Radio ground wire','Ground',R,'wireGroundConsole','Return path of the radio.'),
('wireRearGroundDash','wire_i_rear_ground','Windbreaker ground wire, dash','Ground','wireX05','wireGroundConsole','Return path of the windbreaker amplifier.'),
('wireRearSignalDash','wire_i_rear_signal','Windbreaker signal wires, dash','Weak sound signal',R,'wireX05','Take the rear sound from the radio toward the windbreaker.'),
('wireDoorSignal','wire_i_door_signal','Door signal wires','Weak sound signal',R,'wireAmpPlug','Take the front sound from the radio to the door speaker amplifier.'),
('wireDoorLeftDash','wire_i_door_left','Driver\'s door speaker wires, dash','Amplified sound','wireAmpPlug','wireX05','Take the sound toward the driver\'s door.'),
('wireDoorRightDash','wire_i_door_right','Passenger\'s door speaker wires, dash','Amplified sound','wireAmpPlug','wireX06','Take the sound toward the passenger\'s door.'),
('wireRearSignalBack','wire_r_signal','Windbreaker signal wires, rear','Weak sound signal','wireX07','speaker_car_harness','Take the rear sound to the windbreaker.'),
('wireRearPowerBack','wire_r_power','Windbreaker power wire, rear','12 V while the radio is on','wireX07','speaker_car_harness','Powers the windbreaker amplifier.'),
('wireRearGroundBack','wire_r_ground','Windbreaker ground wire, rear','Ground','speaker_car_harness','wireX07','Return path of the windbreaker amplifier.'),
('wireDoorSpeaker','wire_d_speaker','Door speaker wires','Amplified sound','wireX10','door_speaker_connector','Take the sound through the door to the speaker.'),
('wireWindowFeed','wire_f_window_feed','Window fuse supply wire','12 V with the key ON','wireX03','wireFuseBlock','Feeds the power window fuse once the key is turned.'),
('wireWindowPower','wire_f_window_power','Window switch power wire','12 V with the key ON','wireFuseBlock','door_window_switch_connector','Powers the window switch and, through it, both motors.'),
('wireWindowGround','wire_f_window_ground','Window switch ground wire','Ground','door_window_switch_connector','wireGroundJoint','Return path of both window motors.'),
('wireWindowLeft','wire_f_window_left','Driver\'s window wires','12 V, reversed to change direction','door_window_switch_connector','wireX10','Take power from the switch to the driver\'s window motor.'),
('wireWindowRight','wire_f_window_right','Passenger\'s window wires','12 V, reversed to change direction','door_window_switch_connector','wireX10','Take power from the switch to the passenger\'s window motor.'),
('wireLockPower','wire_f_lock_power','Lock module power wire','12 V, always on','wireFuseBlock','lock_module_plug','Powers the lock control module.'),
('wireLockLeft','wire_f_lock_left','Driver\'s lock wires, cabin','12 V for a moment, reversed to unlock','lock_module_plug','wireX10','Take power from the module to the driver\'s lock actuator.'),
('wireLockRight','wire_f_lock_right','Passenger\'s lock wires, cabin','12 V for a moment, reversed to unlock','lock_module_plug','wireX10','Take power from the module to the passenger\'s lock actuator.'),
('wireLockSignal','wire_f_lock_signal','Driver\'s lock switch wires, cabin','Switch signal','wireX10','lock_module_plug','Tell the module that the driver\'s key or lock switch was used.'),
('wireLockSignalRight','wire_f_lock_signal_right','Passenger\'s key switch wire, cabin','Switch signal','wireX10','lock_module_plug','Tells the module that the passenger\'s key was used.'),
('wireLockGround','wire_f_lock_ground','Lock module ground wire','Ground','lock_module_plug','wireGroundJoint','Return path of the lock control module.'),
('wireKeyGroundRight','wire_f_key_ground_right','Passenger\'s key switch ground wire','Ground','wireX10','wireGroundJoint','Return path of the passenger\'s key switch.'),
('wireMirrorLeft','wire_f_mirror_left','Driver\'s mirror wires, cabin','12 V, reversed to change direction','wireX05','wireX10','Take power to the two motors in the driver\'s mirror.'),
('wireMirrorRight','wire_f_mirror_right','Passenger\'s mirror wires, cabin','12 V, reversed to change direction','wireX06','wireX10','Take power to the two motors in the passenger\'s mirror.'),
('wireMirrorCommon','wire_f_mirror_common','Shared mirror wire','12 V, reversed to change direction','wireMirrorLeft','wireX10','Branches off the driver\'s mirror wires and goes to the passenger\'s mirror.'),
('wireMirrorPower','wire_i_mirror_power','Mirror switch power wire','12 V with the key at ACC or ON','wireRadioKeyDash','mirror_switch_connector','Branches off the radio\'s key power wire and powers the mirror switch.'),
('wireMirrorGround','wire_i_mirror_ground','Mirror switch ground wire','Ground','mirror_switch_connector','wireRelayGround','Return path of both mirrors. It ends at the dash ground.'),
('wireMirrorLeftDash','wire_i_mirror_left','Driver\'s mirror wires, dash','12 V, reversed to change direction','mirror_switch_connector','wireX05','Take power from the mirror switch toward the driver\'s mirror.'),
('wireMirrorRightDash','wire_i_mirror_right','Passenger\'s mirror wires, dash','12 V, reversed to change direction','mirror_switch_connector','wireX06','Take power from the mirror switch toward the passenger\'s mirror.'),
('wireDoorLock','wire_d_lock','Lock actuator wires, door','12 V for a moment, reversed to unlock','wireX10','lock_actuator_plug','Take power through the door to the lock actuator.'),
('wireDoorKey','wire_d_key','Key switch wires, door','Switch signal','lock_key_switch_plug','wireX10','Tell the module that the key was turned in the door.'),
('wireDoorLockSwitch','wire_d_lock_switch','Lock switch wires, door','Switch signal','lock_switch','wireX10','Tell the module that the lock switch was pressed.'),
]
names={l.split(':')[0].strip():l.split("name: '")[1].split("'")[0] for l in P if 'name:' in l};names.update(fuseBox='Engine bay fuse box',speaker_car_harness='Windbreaker supply wires',door_speaker_connector='Speaker connector',dash_radio_plug='Radio connectors',door_window_switch_connector='Window switch connector',lock_module_plug='Lock control module plug',lock_actuator_plug='Lock actuator plug',lock_key_switch_plug='Key switch plug',lock_switch='Lock switch',mirror_switch_connector='Mirror switch connector')
assert {w[1] for w in wires}==set(W['wires']),set(W['wires'])^{w[1] for w in wires}
names.update({w[0]:w[2] for w in wires})
for i,n,name,carries,f,t,does in wires:
    c=W['wires'][n]['colors']
    part(i,name.replace("'",'’'),[n],does,[['Runs from',names.get(f)],['Runs to',names.get(t)],['Color' if len(c)==1 else 'Colors',words(c)],['Carries',carries]],colors='['+', '.join(map(q,c))+']',fr=f,to=t)
open('out/parts.js','w').write('\n'.join(['export default {']+P+['};'])+'\n')
open('out/details.js','w').write('\n'.join(['export default {']+D+['};'])+'\n')
