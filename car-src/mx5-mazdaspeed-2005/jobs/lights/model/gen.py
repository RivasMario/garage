"""writes wires.json, parts.js, details.js and circuits.json one folder up (app data of the exterior light wiring).
circuits.js is written by hand. Run: python3 gen.py"""
import json,re,subprocess,os
M=os.path.dirname(os.path.abspath(__file__))+'/';H=os.path.dirname(M[:-1])+'/';SET='lights'
SRC=json.load(open(M+SET+'.json'))
N=dict(B='black',BR='brown',G='green',GY='gray',L='blue',LG='light green',O='orange',P='pink',R='red',V='violet',W='white',Y='yellow')
HARNESS=dict(F='front',E='engine',EM='emission',I='dash',R='rear')
W={'about':'Every wire of the exterior lights, one entry per object. colors: base/stripe as on the manual\'s diagram; the first is the base. od in cm is drawn, not measured. `cut` = the end is a splice on another wire object. from and to name the ends, not the direction of the current: that is in parts.js.','codes':N,'wires':{n:{**w,'harness':HARNESS[w['harness']]} for n,w in SRC.items()}}
json.dump(W,open(H+'wires.json','w'),indent=1,ensure_ascii=False)
def words(cs):
    s=', '.join('/'.join(N[x] for x in c.split('/')) for c in cs);return s[0].upper()+s[1:]
q=lambda s:"'"+s.replace("'",'’')+"'"
P=[];D=[];HAVE={}
# spec: [name, value] or [name, value, 'check'] = still to be confirmed on the car
def part(i,name,nodes,does,specs=(),**k):
    assert i not in HAVE,i
    HAVE[i]=nodes
    sp=', '.join('['+', '.join(map(q,x))+']' for x in specs)
    more=''.join(f', {a}: {b}' for a,b in k.items() if a not in('fr','to'))
    P.append(f"  {i}: {{ name: {q(name)}, file: {q(SET)}, nodes: [{', '.join(map(q,nodes))}]{more}"+(f", specs: [{sp}]" if sp else '')+' },')
    e=[f"does: {q(does)}"]+[f"{a}: {q(v)}" for a,v in(('from',k.get('fr')),('to',k.get('to'))) if v]
    D.append(f"  {i}: {{ {', '.join(e)} }},")
P.append('  // relays')
part('lampRelayBracket','Light relay bracket',['lamp_relay_bracket'],'Holds the headlight relay, the parking light relay and one more relay next to the engine bay fuse box.')
part('lampRelayBracketFasteners','Light relay bracket fasteners',['lamp_relay_bracket_fasteners'],'Hold the relay bracket on the body.',[['Nuts','1'],['Bolts','1']],axis='[0, 1, 0]')
part('lampRelayCover','Light relay cover',['lamp_relay_cover'],'Keeps water off the relays.')
part('lampHeadRelay','Headlight relay',['lamp_head_relay'],'A switch worked by the light lever. It gives both headlights power. The lever completes the ground side of its coil.',[['Location','Next to the engine bay fuse box']])
part('lampHeadRelayPlug','Headlight relay connector',['lamp_head_relay_plug'],'Connects the headlight relay to the front wiring.',[['Wires','4']])
part('lampTnsRelay','Parking light relay',['lamp_tns_relay'],'A switch worked by the light lever. It gives power to the parking, side marker, tail, license plate and dash lights.',[['Also called','TNS relay'],['Location','Next to the engine bay fuse box']])
part('lampTnsRelayPlug','Parking light relay connector',['lamp_tns_relay_plug'],'Connects the parking light relay to the front wiring.',[['Wires','4']])
part('lampFogRelay','Fog light relay',['lamp_fog_relay'],'A switch worked by the fog light switch. It gives both fog lights power.',[['Location',"Under the dash, driver's side"]])
part('lampFogRelayPlug','Fog light relay connector',['lamp_fog_relay_plug'],'Connects the fog light relay to its four wires.',[['Wires','4']])
part('lampFogRelayBracket','Fog light relay bracket',['lamp_fog_relay_bracket'],'Holds the fog light relay on the dash crossbar.')
part('lampFogRelayBracketBolt','Fog light relay bracket bolt',['lamp_fog_relay_bracket_bolt'],'Holds the fog light relay bracket on the dash crossbar.',axis='[0, 0, -1]')
P.append('  // front lamps')
part('lampHighPlug','High beam connector',['lamp_high_plug'],'Feeds the high beam bulb in the headlight.',[['Wires','2'],['Color','Black'],['Location','Back of the headlight, one on each side']])
part('lampLowPlug',"Low beam connector, driver's side",['lamp_low_plug'],'The original low beam connector. Here it switches on the xenon headlight harness.',[['Wires','2'],['Color','Black'],['Works','Both xenon low beams','check']])
part('lampLowPlugRight',"Low beam connector, passenger's side",['lamp_low_plug_r'],'The original low beam connector. The xenon headlight harness doesn’t use it.',[['Wires','2'],['Color','Black'],['In use','No','check']])
part('lampLowInput','Xenon harness input',['lamp_low_input'],'The socket for the original low beam connector. It brings the switching signal to the xenon headlight harness.',[['Location',"Driver's side headlight",'check']])
part('lampLowRest','Low beam connector holder',['lamp_low_rest_r'],'Holds and closes the unused low beam connector.',[['Location',"Passenger's side headlight",'check']])
part('lampTurnPlug','Front turn signal and parking light connector',['lamp_turn_plug'],'Feeds the bulb for the front turn signal and the parking light.',[['Wires','3'],['Location','Back of the headlight, one on each side']])
part('lampMarkerSocket','Side marker bulb socket',['lamp_marker_socket'],'Holds the bulb of the front side marker light.',[['Bulb','3.8 W']])
part('lampMarkerPlug','Side marker connector',['lamp_marker_plug'],'Feeds the front side marker light.',[['Wires','2']])
part('lampFogPlug','Fog light connector and cord',['lamp_fog_plug'],'A connector with a short cord that feeds the fog light.',[['Color','Gray'],['Bulb','55 W'],['Location','Front frame rail, one on each side','check']])
P.append('  // switches')
part('lampColumnPlug','Light lever connector',['lamp_column_plug'],'Joins the light and turn signal lever to the front wiring.',[['Color','Black'],['Location','Steering column']])
part('lampColumnSocket','Light lever lead',['lamp_column_socket'],'Joins the light and turn signal lever to its connector.')
part('lampBrakeSwitchPlug','Brake switch connector',['lamp_brake_switch_plug'],'Connects the switch on the brake pedal that turns on the brake lights.',[['Wires','2'],['Location','Brake pedal']])
part('lampHazardPlug','Hazard switch connector',['lamp_hazard_plug'],'Connects the hazard warning switch to the dash wiring.',[['Location','Center of the dash']])
part('lampFogSwitch','Fog light switch',['lamp_fog_switch'],'Turns on the fog lights by completing the ground side of the fog light relay. A small light in the switch comes on with them.',[['Location',"Dash, driver's side"]])
part('lampFogSwitchPlug','Fog light switch connector',['lamp_fog_switch_plug'],'Connects the fog light switch to the dash wiring.',[['Version','Without cruise control','check']])
part('lampReverseSwitch','Back-up light switch',['lamp_reverse_switch'],'Screwed into the transmission. It closes when you shift into reverse.',[['Location',"Passenger's side of the transmission",'check'],['Torque','25 to 34 N·m (18 to 25 ft·lbf)']],axis='[-1, 0, 0]')
part('lampReverseSwitchPlug','Back-up light switch connector',['lamp_reverse_switch_plug'],'Connects the back-up light switch to the engine wiring.',[['Wires','2'],['Color','Black']])
# the switch is lamp_trunk_switch_body, lamp_trunk_switch is its wire
part('lampTrunkSwitch','Trunk light switch',['lamp_trunk_switch_body'],'Closes when the trunk is open and turns on the trunk light.',[['Location','Trunk latch','check']])
part('lampTrunkSwitchPlug','Trunk light switch connector',['lamp_trunk_switch_plug'],'Connects the trunk light switch to the rear wiring.',[['Wires','2']])
P.append('  // turn signals')
part('lampFlasher','Flasher module',['lamp_flasher'],'Makes the turn signals and the hazard lights blink. It gets its power from the HAZARD fuse.',[['Location',"Behind the dash, driver's side"],['HAZARD fuse blown','Hazard lights off, turn signals off too','check']])
part('lampFlasherPlug','Flasher module connector',['lamp_flasher_plug'],'Joins the flasher module to the front wiring.',[['Wires','7']])
part('lampFlasherBracket','Flasher module bracket',['lamp_flasher_bracket'],'Holds the flasher module on the dash crossbar.')
part('lampFlasherBracketBolt','Flasher module bracket bolt',['lamp_flasher_bracket_bolt'],'Holds the flasher module bracket on the dash crossbar.',axis='[0, 0.766, 0.643]')
P.append('  // rear lamps')
part('lampX17','Back-up light wiring connector',['lamp_x17_e','lamp_x17_rear'],'Joins the engine wiring to the rear wiring. The back-up light wire passes through it.',[['Location',"Trunk, passenger's side",'check']])
part('lampTailSockets','Tail lamp bulb sockets',['lamp_tail_sockets'],'Hold the bulbs for the brake and tail light, the turn signal and the back-up light.',[['Sockets','3 per lamp'],['Brake light','21 W'],['Tail light','5 W'],['Turn signal','21 W'],['Back-up light','21 W']])
part('lampTailPlug','Tail lamp connector',['lamp_tail_plug'],'Feeds all the lights in the tail lamp. One ground wire serves all of them.',[['Wires','5'],['Location','Trunk, one on each side']])
part('lampHighBrakeSocket','Third brake light bulb socket',['lamp_high_brake_socket'],'Holds the bulb of the third brake light.',[['Bulb','21 W']])
part('lampHighBrakePlug','Third brake light connector',['lamp_high_brake_plug'],'Feeds the third brake light.',[['Wires','2']])
part('lampPlateLight','License plate light',['lamp_plate_light'],'Lights the license plate at night. It also lights the trunk while the lid is open.',[['Bulb','5 W'],['Lights','2']])
part('lampPlateSocket','License plate light bulb socket',['lamp_plate_socket'],'Holds the bulb of the license plate light.')
part('lampPlatePlug','License plate light connector',['lamp_plate_plug'],'Feeds the license plate light.',[['Wires','2']])
part('lampPlateRelay','Trunk light relay',['lamp_plate_relay'],'Chooses the power for the license plate lights. At rest they work with the tail lights. With the trunk open they get constant power.',[['Location',"Trunk, driver's side",'check']])
part('lampPlateRelayPlug','Trunk light relay connector',['lamp_plate_relay_plug'],'Connects the trunk light relay to the rear wiring.',[['Wires','5']])
part('lampPlateRelayBracket','Trunk light relay bracket',['lamp_plate_relay_bracket'],'Holds the trunk light relay.')
part('lampPlateRelayBracketBolt','Trunk light relay bracket bolt',['lamp_plate_relay_bracket_bolt'],'Holds the trunk light relay bracket on the body.',axis='[-0.1, 0.995, 0]')
P.append('  // grounds')
part('lampGroundLeft',"Front ground connector, driver's side",['lamp_ground_left'],"Joins the ground wires of the front lights on the driver's side to the body, the way back to the battery.",[['Location',"Front frame rail, driver's side",'check']])
part('lampGroundLeftBolt',"Front ground bolt, driver's side",['lamp_ground_left_bolt'],'Clamps the ground terminal to bare metal.',axis='[0, 1, 0]')
part('lampGroundRight',"Front ground connector, passenger's side",['lamp_ground_right'],"Joins the ground wires of the front lights on the passenger's side to the body, the way back to the battery.",[['Location',"Front frame rail, passenger's side",'check']])
part('lampGroundRightBolt',"Front ground bolt, passenger's side",['lamp_ground_right_bolt'],'Clamps the ground terminal to bare metal.',axis='[0, 1, 0]')
part('lampGroundRear','Rear lamp ground',['lamp_ground_rear'],'Joins the ground wires of all the rear lights to the body, the way back to the battery.',[['Location',"Behind the package shelf, passenger's side"]])
part('lampGroundRearBolts','Rear lamp ground bolts',['lamp_ground_rear_bolts'],'Clamp the ground terminals to bare metal.',[['Bolts','2']],axis='[0.07, 0.568, 0.82]')
OUT=dict(fuseBox='Engine bay fuse box',wireFuseBlock='Interior fuse box',wireX03='Ignition switch connector',wireX05="Dash connector, driver’s side",wireX06="Dash connector, passenger’s side",wireX07='Rear wiring connector',wireGroundJoint='Ground connector',wireGroundDash='Dash ground',clusterPlug1='Cluster connector, left',clusterPlug2='Cluster connector, middle',pwrX08='Engine wiring connector')
BOTH='Tail lamp connectors, both sides'
ON='12 V, always on';HEAD='12 V with the headlights on';PARK='12 V with the parking lights or headlights on';KEYON='12 V with the key ON';STOP='12 V with the brake pedal pressed';REV='12 V in reverse with the key ON';FOG='12 V with the fog lights on';GND='Ground'
wires=[
('lampTnsFeedE','lamp_tns_feed_e','Parking light supply wire, engine',ON,'fuseBox','pwrX08','Feeds the parking light relay and the fog light relay.',{'fuse':'BTN 1, 30 A'}),
('lampHeadFeedE','lamp_head_feed_e','Headlight supply wire, engine',ON,'fuseBox','pwrX08','Feeds the headlight relay.',{'fuse':'HEAD, 40 A'}),
('lampTnsFeed','lamp_tns_feed','Parking light supply wire, front',ON,'pwrX08','lampTnsRelayPlug','Feeds the coil and the contact of the parking light relay.',{'fuse':'BTN 1, 30 A'}),
('lampHeadFeed','lamp_head_feed','Headlight supply wire, front',ON,'pwrX08','lampHeadRelayPlug','Feeds the coil and the contact of the headlight relay.',{'fuse':'HEAD, 40 A'}),
('lampHeadSwitch','lamp_head_switch','Headlight switching wire','Ground with the headlights on','lampHeadRelayPlug','lampColumnPlug','The light lever grounds this wire to close the headlight relay.'),
('lampHeadPower','lamp_head_power','Headlight relay output wire',HEAD,'lampHeadRelayPlug','wireFuseBlock','Takes power from the headlight relay to the two headlight fuses.'),
('lampHeadLeft','lamp_head_left',"Driver's side headlight power wire",HEAD,'wireFuseBlock','lampHighPlug',"Feeds the low and high beam on the driver's side. The fog light relay also gets its signal from it.",{'fuse':'HEAD.LH, 15 A','b':"High and low beam connectors, driver’s side"}),
('lampHeadRight','lamp_head_right',"Passenger's side headlight power wire",HEAD,'wireFuseBlock','lampHighPlug',"Feeds the low and high beam connectors on the passenger's side and the high beam indicator.",{'fuse':'HEAD.RH, 15 A','b':"High and low beam connectors, passenger’s side"}),
('lampHighReturn','lamp_high_return','High beam switching wire','Ground on high beam','lampHighPlug','lampColumnPlug','The ground side of both high beam bulbs. The light lever grounds it to turn them on.',{'a':'High beam connectors, both sides'}),
('lampHighSignFeed','lamp_high_sign_feed','High beam indicator power wire',HEAD,'lampHeadRight','clusterPlug1',"Branches off the passenger's side headlight wire and feeds the high beam indicator.",{'fuse':'HEAD.RH, 15 A'}),
('lampHighSignReturn','lamp_high_sign_return','High beam indicator return wire','Ground on high beam','clusterPlug1','lampHighReturn','Joins the high beam switching wire, so the indicator comes on with the high beams.'),
('lampSwitchGround','lamp_switch_ground','Light lever ground wire',GND,'lampColumnPlug','wireGroundJoint','The return path for everything the light lever switches. If it breaks, the headlights, parking lights and tail lights all stay off.'),
('lampLowGround','lamp_low_ground',"Low beam ground wire, driver's side",GND,'lampLowPlug','lampGroundLeft',"Return path of the driver's side low beam connector."),
('lampLowGroundRight','lamp_low_ground_right',"Low beam ground wire, passenger's side",GND,'lampLowPlugRight','lampGroundRight',"Return path of the passenger's side low beam connector.",{'specs':[['In use','No','check']]}),
('lampTnsSwitch','lamp_tns_switch','Parking light switching wire','Ground with the parking lights or headlights on','lampTnsRelayPlug','lampColumnPlug','The light lever grounds this wire to close the parking light relay.'),
('lampTailPower','lamp_tail_power','Parking light relay output wire',PARK,'lampTnsRelayPlug','wireFuseBlock','Takes power from the parking light relay to the TAIL fuse.'),
('lampParkLeft','lamp_park_left',"Parking light wire, driver's side",PARK,'wireFuseBlock','lampTurnPlug',"Feeds the parking light and the front side marker on the driver's side.",{'fuse':'TAIL, 15 A','b':"Parking light and side marker connectors, driver’s side"}),
('lampParkRight','lamp_park_right',"Parking light wire, passenger's side",PARK,'lampParkLeft','lampTurnPlug',"Branches off the driver's side wire at the interior fuse box. It feeds the parking light and the front side marker on the passenger's side.",{'fuse':'TAIL, 15 A','b':"Parking light and side marker connectors, passenger’s side"}),
('lampFrontGroundLeft','lamp_front_ground_left',"Front lamp ground wire, driver's side",GND,'lampTurnPlug','lampGroundLeft','Return path of the parking light, the front turn signal and the side marker.',{'a':"Turn signal and side marker connectors, driver’s side"}),
('lampFrontGroundRight','lamp_front_ground_right',"Front lamp ground wire, passenger's side",GND,'lampTurnPlug','lampGroundRight','Return path of the parking light, the front turn signal and the side marker.',{'a':"Turn signal and side marker connectors, passenger’s side"}),
('lampTailF','lamp_tail_f','Tail light wire, cabin',PARK,'lampParkLeft','wireX07','Branches off the parking light wire at the interior fuse box. It takes tail light power to the back of the car.',{'fuse':'TAIL, 15 A'}),
('lampTailR','lamp_tail_r','Tail light wire, rear',PARK,'wireX07','lampTailPlug','Feeds both tail lights and the trunk light relay.',{'fuse':'TAIL, 15 A','b':'Tail lamp connectors and trunk light relay connector'}),
('lampPlatePower','lamp_plate_power','License plate light wire','12 V with the parking lights or headlights on, or with the trunk open','lampPlateRelayPlug','lampPlatePlug','Feeds both license plate lights.',{'b':'License plate light connectors, both sides'}),
('lampPlateFeedF','lamp_plate_feed_f','Trunk light supply wire, cabin',ON,'wireFuseBlock','wireX07','Takes constant power to the back for the trunk light.',{'fuse':'ROOM, 10 A'}),
('lampPlateFeedR','lamp_plate_feed_r','Trunk light supply wire, rear',ON,'wireX07','lampPlateRelayPlug','Feeds the coil and one contact of the trunk light relay.',{'fuse':'ROOM, 10 A'}),
('lampTrunkSwitchWire','lamp_trunk_switch','Trunk light switching wire','Ground with the trunk open','lampPlateRelayPlug','lampTrunkSwitchPlug','The trunk light switch grounds this wire to switch the relay.'),
('lampTrunkSwitchGround','lamp_trunk_switch_ground','Trunk light switch ground wire',GND,'lampTrunkSwitchPlug','lampGroundRear','Return path of the trunk light relay coil.'),
('lampTurnFeed','lamp_turn_feed','Turn signal lever power wire',KEYON,'wireFuseBlock','lampColumnPlug','Feeds the turn signal contacts in the lever.',{'fuse':'TURN, 7.5 A'}),
('lampTurnKey','lamp_turn_key','Ignition supply wire',KEYON,'wireX03','wireFuseBlock','Feeds the TURN, METER, ENGINE and A/B fuses once the key is turned.',{'fuse':'IG KEY, 60 A'}),
('lampTurnSwitch','lamp_turn_switch','Turn signal switching wires','12 V while the lever is in a turn position','lampColumnPlug','lampFlasherPlug',"Tell the flasher module which side to blink. Green/yellow is the driver's side, black/red is the passenger's side."),
('lampHazardFeed','lamp_hazard_feed','Flasher module power wire',ON,'wireFuseBlock','lampFlasherPlug','Feeds the flasher module. The hazard lights work without the key.',{'fuse':'HAZARD, 10 A'}),
('lampHazardSwitchF','lamp_hazard_switch_f','Hazard switching wire, cabin','Ground with the hazard switch on','lampFlasherPlug','wireX06','Takes the hazard signal from the flasher module toward the hazard switch.'),
('lampHazardSwitchI','lamp_hazard_switch_i','Hazard switching wire, dash','Ground with the hazard switch on','wireX06','lampHazardPlug','The hazard switch grounds this wire to start all the turn signals.'),
('lampHazardGround','lamp_hazard_ground','Hazard switch ground wire',GND,'lampHazardPlug','wireGroundDash','Return path of the hazard switch.'),
('lampFlasherGround','lamp_flasher_ground','Flasher module ground wire',GND,'lampFlasherPlug','lampSwitchGround','Return path of the flasher module. It joins the light lever ground wire.'),
('lampTurnLeft','lamp_turn_left',"Turn signal wire, driver's side",'12 V in pulses','lampFlasherPlug','lampTurnPlug',"Feeds the front turn signal on the driver's side. The wires to the rear and to the indicator branch off it.",{'b':"Front turn signal connector, driver’s side"}),
('lampTurnRight','lamp_turn_right',"Turn signal wire, passenger's side",'12 V in pulses','lampFlasherPlug','lampTurnPlug',"Feeds the front turn signal on the passenger's side. The wires to the rear and to the indicator branch off it.",{'b':"Front turn signal connector, passenger’s side"}),
('lampTurnSign','lamp_turn_sign','Turn signal indicator wires','12 V in pulses','lampTurnLeft','clusterPlug2',"Feed the two turn signal indicators in the gauge cluster.",{'a':'Turn signal wires, both sides'}),
('lampTurnRearF','lamp_turn_rear_f','Rear turn signal wires, cabin','12 V in pulses','lampTurnLeft','wireX07','Take the turn signal power to the back of the car.',{'a':'Turn signal wires, both sides'}),
('lampTurnRearLeft','lamp_turn_rear_left',"Rear turn signal wire, driver's side",'12 V in pulses','wireX07','lampTailPlug',"Feeds the rear turn signal on the driver's side.",{'b':"Tail lamp connector, driver’s side"}),
('lampTurnRearRight','lamp_turn_rear_right',"Rear turn signal wire, passenger's side",'12 V in pulses','wireX07','lampTailPlug',"Feeds the rear turn signal on the passenger's side.",{'b':"Tail lamp connector, passenger’s side"}),
('lampStopFeedE','lamp_stop_feed_e','Brake light supply wire, engine',ON,'fuseBox','pwrX08','Feeds the brake switch and the horn relay.',{'fuse':'STOP, 15 A'}),
('lampStopFeed','lamp_stop_feed','Brake light supply wire, cabin',ON,'pwrX08','lampBrakeSwitchPlug','Takes power to the switch on the brake pedal.',{'fuse':'STOP, 15 A'}),
('lampStopF','lamp_stop_f','Brake light wire, cabin',STOP,'lampBrakeSwitchPlug','wireX07','Takes brake light power to the back of the car.'),
('lampStopR','lamp_stop_r','Brake light wire, rear',STOP,'wireX07','lampTailPlug','Feeds all three brake lights.',{'b':'Tail lamp connectors and third brake light connector'}),
('lampReverseFeedF','lamp_reverse_feed_f','Back-up light supply wire, cabin',KEYON,'wireFuseBlock','pwrX08','Takes power from the METER fuse to the engine bay.',{'fuse':'METER, 15 A'}),
('lampReverseFeedE','lamp_reverse_feed_e','Back-up light supply wire, engine',KEYON,'pwrX08','lampReverseSwitchPlug','Feeds the back-up light switch in the transmission.',{'fuse':'METER, 15 A'}),
('lampReverseE','lamp_reverse_e','Back-up light wire, engine',REV,'lampReverseSwitchPlug','lampX17','Takes power from the back-up light switch to the rear.'),
('lampReverseR','lamp_reverse_r','Back-up light wire, rear',REV,'lampX17','lampTailPlug','Feeds both back-up lights.',{'b':BOTH}),
('lampRearGroundLeft','lamp_rear_ground_left',"Rear lamp ground wire, driver's side",GND,'lampTailPlug','lampGroundRear',"Return path of all four lights in the driver's side tail lamp.",{'a':"Tail lamp connector, driver’s side"}),
('lampRearGroundRight','lamp_rear_ground_right',"Rear lamp ground wire, passenger's side",GND,'lampTailPlug','lampGroundRear',"Return path of the passenger's side tail lamp, the license plate lights and the third brake light.",{'a':"Tail lamp connector on the passenger’s side, license plate and third brake light connectors"}),
('lampFogFeed','lamp_fog_feed','Fog light relay supply wire',ON,'lampTnsFeed','lampFogRelayPlug','Branches off the parking light supply wire and feeds the contact of the fog light relay.',{'fuse':'BTN 1, 30 A'}),
('lampFogCoil','lamp_fog_coil','Fog light relay signal wire',HEAD,'lampHeadLeft','lampFogRelayPlug',"Branches off the driver's side headlight wire. It feeds the relay coil and the light in the fog light switch, so the fog lights only work with the headlights.",{'fuse':'HEAD.LH, 15 A','b':"Fog light relay connector and dash connector, driver’s side"}),
('lampFogSwitchF','lamp_fog_switch_f','Fog light switching wires, cabin','Ground with the fog lights on','lampFogRelayPlug','lampColumnPlug','Pink/blue joins the relay to the dash connector. Red goes from there to the light lever, which grounds it only on low beam.',{'specs':[['On the way','Dash connector, driver’s side']]}),
('lampFogSwitchI','lamp_fog_switch_i','Fog light switch wires, dash','Red/yellow: 12 V with the headlights on. Pink/blue and red: ground with the fog lights on','wireX05','lampFogSwitchPlug','Red/yellow feeds the light in the switch. Pink/blue and red carry the switching signal through the switch.'),
('lampFogPower','lamp_fog_power','Fog light relay output wire',FOG,'lampFogRelayPlug','wireFuseBlock','Takes power from the fog light relay to the F.FOG fuse.'),
('lampFogLeft','lamp_fog_left',"Fog light wire, driver's side",FOG,'wireFuseBlock','lampFogPlug',"Feeds the driver's side fog light.",{'fuse':'F.FOG, 15 A','b':"Fog light connector, driver’s side"}),
('lampFogRight','lamp_fog_right',"Fog light wire, passenger's side",FOG,'lampFogLeft','lampFogPlug',"Branches off the driver's side wire at the interior fuse box. It feeds the passenger's side fog light.",{'fuse':'F.FOG, 15 A','b':"Fog light connector, passenger’s side"}),
('lampFogGroundLeft','lamp_fog_ground_left',"Fog light ground wire, driver's side",GND,'lampFogPlug','lampGroundLeft',"Return path of the driver's side fog light.",{'a':"Fog light connector, driver’s side"}),
('lampFogGroundRight','lamp_fog_ground_right',"Fog light ground wire, passenger's side",GND,'lampFogPlug','lampGroundRight',"Return path of the passenger's side fog light.",{'a':"Fog light connector, passenger’s side"}),
('lampGroundLink','lamp_ground_link','Ground link wire',GND,'lampFogGroundRight','lampGroundLeft','Joins both front ground connectors to the one under the dash. If one bolt is loose, current can return through the others.',{'a':"Front ground connector, passenger’s side",'specs':[['On the way','Ground connector']]}),
]
LOOMS=[ # id, name, [objects], text, specs
('lampLoomFrontLeft',"Front light harness, driver's side",['lamp_loom_front_left'],"The bundle in the engine bay that feeds the front lights on the driver's side.",[]),
('lampLoomFrontRight',"Front light harness, passenger's side",['lamp_loom_front_right'],"The bundle in the engine bay that feeds the relays and the front lights on the passenger's side.",[]),
('lampLoomCabin','Light harness, cabin',['lamp_loom_cabin'],"The bundle under the dash that joins the fuses, the switches and the flasher module. A branch takes the rear light wires along the driver's side to the back.",[]),
('lampLoomDash','Light harness, dash',['lamp_loom_dash'],'The bundle that runs to the hazard switch and the fog light switch.',[]),
('lampLoomRear','Rear light harness, trunk',['lamp_loom_rear'],'The bundle in the trunk that feeds the tail lamps. A branch goes to the trunk lid harness.',[]),
('lampLoomLid','Trunk lid harness',['lamp_loom_lid'],'The bundle that feeds the third brake light and the license plate lights in the trunk lid. The loop at the hinge lets the lid open.',[]),
('lampLoomClips','Light harness clips',['lamp_loom_clips','lamp_loom_cabin_clips','lamp_loom_dash_clips','lamp_loom_rear_clips','lamp_loom_lid_clips'],'Hold the light harnesses on the body.',[]),
('lampFirewallGrommet',"Firewall grommet, driver's side",['lamp_firewall_grommet'],'A rubber ring that protects the wires where they go through the firewall. The cable of the clutch switch has its own opening in it.',[]),
('lampFenderGrommet','Inner fender grommet',['lamp_fender_grommet'],'A rubber ring that protects the light wires where they go through the inner fender.',[]),
('lampQuarterGrommet','Light harness grommet, trunk',['lamp_quarter_grommet'],'A rubber ring that protects the light wires where they go into the trunk.',[]),
('lampGroundGrommet','Rear ground grommet',['lamp_ground_grommet'],'A rubber ring that protects the ground wires where they go through the bulkhead.',[]),
('lampLidGrommet','Trunk lid grommet',['lamp_lid_grommet'],'A rubber ring that protects the wires where they go into the trunk lid.',[]),
]
PAGES=dict(headLow='manual 3591',headHigh='manual 3591, 3589',parking='manual 3591, 3593',plate='manual 3593',turn='manual 3596, 3589',hazard='manual 3596',brakeLights='manual 3598',reverse='manual 3597',fog='manual 3594, 3591',frontGrounds='manual 3591, 3593, 3594, 3596, 3625',rearGrounds='manual 3593, 3596-3598, 3625')
names={l.split(':')[0].strip():l.split("name: '")[1].split("'")[0] for l in P if 'name:' in l}
names.update(OUT);names.update({w[0]:w[2].replace("'",'’') for w in wires})
assert {w[1] for w in wires}==set(W['wires']),set(W['wires'])^{w[1] for w in wires}
# a wire: id, object, name, what it carries, from, to (in the direction of the current), text, more: fuse, ends = words for several ends
P.append('  // wires. `colors`: base/stripe, codes in circuits.js')
for i,n,name,carries,f,t,does,*x in wires:
    x=x[0] if x else {};c=W['wires'][n]['colors']
    part(i,name,[n],does,[['Runs from',x.get('a',names[f])],['Runs to',x.get('b',names[t])],['Color' if len(c)==1 else 'Colors',words(c)],['Carries',carries]]+([['Fuse',x['fuse']]] if 'fuse' in x else [])+x.get('specs',[]),colors='['+', '.join(map(q,c))+']',fr=f,to=t)
# harness covers and clips from LOOMS; an entry without an object is left out
P.append('  // harnesses: tape or tube round the wires, and clips')
OPEN=[]
for i,name,nodes,does,specs in LOOMS:
    if nodes:part(i,name,nodes,does,specs)
    else:OPEN.append(i)
open(H+'parts.js','w').write('\n'.join(['export default {']+P+['};'])+'\n')
open(H+'details.js','w').write('\n'.join(['export default {']+D+['};'])+'\n')
# circuits.json: the same paths as plain object names, with the wire colors
js=subprocess.run(['node','--input-type=module','-e',f"import('file://{H}circuits.js').then(c=>console.log(JSON.stringify(c.default)))"],capture_output=True,text=True,check=True).stdout
out={}
for k,c in json.loads(js).items():
    for l in c['legs']:
        S=[s if isinstance(s,dict) else {'node':s} for s in l['path']]
        out[k+('/'+l['name'] if l.get('name') else '')]={'path':[s['node'] for s in S if s.get('node')],'wires':[s.get('colors') or W['wires'][s['node']]['colors'] for s in S if s.get('node') in W['wires']],'src':PAGES[k]}
json.dump(out,open(H+'circuits.json','w'),indent=1,ensure_ascii=False)
print(len(HAVE),'parts,',len(W['wires']),'wires,',len(out),'legs; no name yet:',OPEN)
