"""writes wires.json, parts.js, details.js and circuits.json one folder up (app data of the starting and charging wiring).
circuits.js is written by hand. Run: python3 gen.py"""
import json,re,subprocess,os
M=os.path.dirname(os.path.abspath(__file__))+'/';H=os.path.dirname(M[:-1])+'/';SET='power'
SRC=json.load(open(M+SET+'.json'))
N=dict(B='black',BR='brown',G='green',GY='gray',L='blue',LG='light green',O='orange',P='pink',R='red',V='violet',W='white',Y='yellow')
HARNESS=dict(F='front',E='engine',EM='emission',I='dash',R='rear')
W={'about':'Every wire of the starting and charging systems, one entry per object. colors: base/stripe as on the manual\'s diagram; the first is the base. od in cm is drawn, not measured. `cut` = the end is a splice on another wire object. from and to name the ends, not the direction of the current: that is in parts.js.','codes':N,'wires':{n:{**w,'harness':HARNESS[w['harness']]} for n,w in SRC.items()}}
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
NM=lambda n,f:f'{n} N·m ({f})'
P.append('  // starter')
part('pwrStarter','Starter',['pwr_starter'],"An electric motor that turns the engine until it runs by itself. A magnetic switch on top connects the motor to the battery cable.",[['Location',"Passenger's side of the engine, below the intake manifold"],['Held by','3 bolts']])
part('pwrStarterHousing','Starter mount',['pwr_starter_housing'],'The part of the transmission housing that holds the starter. The starter also gets its ground here.')
part('pwrStarterBolts','Starter bolts',['pwr_starter_bolts'],'Hold the starter on the transmission housing.',[['Bolts','3'],['Torque',NM('44 to 60','32 to 44 ft·lbf')]])
part('pwrStarterBoltNut','Lower starter bolt nut',['pwr_starter_bolt_nut'],'Holds the lower starter bolt on the transmission side.',axis='[0, 0, -1]')
part('pwrStarterNut','Starter terminal nut',['pwr_starter_nut'],'Clamps the cable end to terminal B of the starter. Disconnect the battery before you loosen it.',[['Terminal','B'],['Torque',NM('9.9 to 11.7','87 to 104 in·lbf')]],axis='[0, 0, 1]')
part('pwrStarterBoot','Starter cable end',['pwr_starter_boot'],'Joins two black cables on terminal B of the starter. The rubber boot covers the metal, because it always carries battery power.',[['Cables','2, on one ring']])
part('pwrStarterPlug','Starter signal connector',['pwr_starter_plug'],'Brings the start signal to terminal S of the starter.',[['Wires','1'],['Terminal','S']])
P.append('  // alternator connections')
part('pwrAltRing','Alternator cable end',['pwr_alt_ring'],'Joins the white charging wire to terminal B of the alternator. It always carries battery power.',[['Terminal','B']])
part('pwrAltNut','Alternator terminal nut',['pwr_alt_nut'],'Clamps the charging wire to the alternator. Disconnect the battery before you loosen it.',[['Terminal','B'],['Torque',NM('9.9 to 14.7','87 to 130 in·lbf')]],axis='[0, 0, -1]')
part('pwrAltPlug','Alternator control connector',['pwr_alt_plug'],'Joins the alternator to the engine computer.',[['Wires','2'],['Color','Gray']])
P.append('  // battery')
part('pwrBattery','Battery',['pwr_battery'],'Stores the power that starts the engine. It also supplies the car while the engine is off.',[['Voltage','12 V'],['Location',"Trunk, passenger's side"]])
part('pwrBatteryTray','Battery tray',['pwr_battery_tray'],'Keeps the battery in place on the trunk floor.')
part('pwrBatteryMounts','Battery hold-down brackets',['pwr_battery_mounts'],'Hold both ends of the battery hold-down rod.')
part('pwrBatteryClamp','Battery hold-down rod',['pwr_battery_clamp'],'Presses the battery onto its tray so it can’t move.')
part('pwrBatteryClampBolt','Battery hold-down bolt',['pwr_battery_clamp_bolt'],'Tightens the rod over the battery.',[['Bolts','1'],['Torque',NM('8.9 to 13.7','79 to 121 in·lbf')]],axis='[0, 1, 0]')
part('pwrBatteryVent','Battery vent hose',['pwr_battery_vent'],'Leads battery gas out of the trunk. The gas can explode, so the hose must stay connected.',[['Opening','Below the trunk floor','check']])
part('pwrBatteryPlus','Battery positive terminal',['pwr_battery_plus'],'Joins the main cable to the positive post of the battery. A cover protects it from touching metal.')
part('pwrBatteryMinus','Battery negative terminal',['pwr_battery_minus'],'Joins the ground cable to the negative post. Disconnect this one first when you work on the electrical system.')
part('pwrGroundBatteryBolt','Battery ground bolt',['pwr_ground_battery_bolt'],'Clamps the battery ground cable to bare metal. All the current in the car returns to the battery here.',[['Location','Trunk floor, next to the battery','check']],axis='[0, 1, 0]')
P.append('  // connectors and engine computer')
part('pwrX08','Engine wiring connector',['pwr_x08_f','pwr_x08_e'],'Joins the front wiring to the engine wiring. Wires for starting, charging and the lights pass through it.',[['Location','Next to the engine bay fuse box']])
part('pwrX04','Engine computer wiring connector',['pwr_x04_f','pwr_x04_em'],'Joins the front wiring to the wiring of the engine computer.',[['Location',"Behind the dash, driver's side"]])
part('pwrX04Bracket','Connector bracket',['pwr_x04_bracket'],'Holds the engine computer wiring connector on the dash crossbar.')
part('pwrX04BracketBolt','Connector bracket bolt',['pwr_x04_bracket_bolt'],'Holds the connector bracket on the dash crossbar.',axis='[0, 0.766, 0.643]')
part('pwrPcm','Engine computer',['pwr_pcm'],'Runs the engine. It also controls the alternator and turns on the charge warning light.',[['Location',"Driver's footwell, below the interior fuse box"]])
part('pwrPcmPlug','Engine computer connectors',['pwr_pcm_plug'],'Join the engine computer to its wiring.',[['Connectors','3']])
part('pwrPcmBracket','Engine computer bracket',['pwr_pcm_bracket'],'Holds the engine computer on the firewall.')
part('pwrPcmFasteners','Engine computer fasteners',['pwr_pcm_fasteners'],'Hold the bracket on the firewall and the engine computer on the bracket.',[['Bolts','3','check'],['Screws','4','check']],axis='[0, 0, -1]')
part('pwrInterlockPlug','Starter interlock connector',['pwr_interlock_plug'],'Connects the switch on the clutch pedal. Without this connection the starter gets no signal.',[['Wires','2'],['Location','Clutch pedal']])
OUT=dict(fuseBox='Engine bay fuse box',wireFuseBlock='Interior fuse box',wireX03='Ignition switch connector',clusterPlug1='Cluster connector, left',clusterPlug2='Cluster connector, middle')
ON='12 V, always on'
wires=[
('pwrCableBattery','pwr_cable_battery','Battery cable',ON,'pwrBatteryPlus','pwrStarterBoot','The main cable from the battery to the starter. All power from the battery goes through it. No fuse protects it, so disconnect the battery before you work near it.'),
('pwrCableFuse','pwr_cable_fuse','Fuse box supply cable',ON,'pwrStarterBoot','fuseBox','Takes battery power from the starter terminal to the engine bay fuse box. No fuse protects it.'),
('pwrGroundBattery','pwr_ground_battery','Battery ground cable','Ground','pwrGroundBatteryBolt','pwrBatteryMinus','Joins the car body to the negative post of the battery. If it is loose, nothing works right.'),
('pwrCharge','pwr_charge','Charging wire','12 V, always on. Charging current while the engine runs','pwrAltRing','fuseBox','Takes the alternator’s power to the engine bay fuse box. From there it supplies the car and goes through the MAIN fuse to the battery.',{'fuse':'MAIN, 100 A'}),
('pwrAltControlE','pwr_alt_control_e','Alternator control wires, engine','Control signals','pwrAltPlug','pwrX08','The gray wire reports the alternator output to the engine computer. The gray/red wire brings back the signal that sets how much it charges.'),
('pwrAltControlF','pwr_alt_control_f','Alternator control wires, cabin','Control signals','pwrX08','pwrX04','Take the alternator signals from the engine bay into the cabin.'),
('pwrAltControlEm','pwr_alt_control_em','Alternator control wires, engine computer','Control signals','pwrX04','pwrPcmPlug','Take the alternator signals to the engine computer.'),
('pwrStartKey','pwr_start_key','Start signal wire, ignition switch','12 V with the key at START','wireX03','pwrInterlockPlug','Takes the start signal from the ignition switch to the switch on the clutch pedal.',{'fuse':'IG KEY, 60 A'}),
('pwrStartSense','pwr_start_sense','Start signal fuse wire','12 V with the key at START','pwrStartKey','wireFuseBlock','Branches off the start signal wire and feeds the ST SIG fuse.'),
('pwrStartCluster','pwr_start_cluster','Start signal wire, gauge cluster','12 V with the key at START','wireFuseBlock','clusterPlug1','Turns on the brake warning light while the starter runs. This shows that the bulb works.',{'fuse':'ST SIG, 7.5 A'}),
('pwrStartF','pwr_start_f','Start signal wire, cabin','12 V with the key at START and the clutch pedal down','pwrInterlockPlug','pwrX08','Takes the start signal from the clutch pedal into the engine bay.'),
('pwrStartE','pwr_start_e','Start signal wire, engine','12 V with the key at START and the clutch pedal down','pwrX08','pwrStarterPlug','Takes the start signal to the starter.'),
('pwrChargeLampF','pwr_charge_lamp_f','Charge warning light wire, cabin','Ground while the light is on','clusterPlug2','pwrX04','Comes from the charge warning light in the gauge cluster.'),
('pwrChargeLampEm','pwr_charge_lamp_em','Charge warning light wire, engine computer','Ground while the light is on','pwrX04','pwrPcmPlug','The engine computer grounds this wire to turn on the charge warning light.'),
]
LOOMS=[ # id, name, [objects], text, specs
('pwrLoomBay','Starter and alternator harness',['pwr_loom_engine'],'The bundle in the engine bay that feeds the starter and the alternator.',[]),
('pwrLoomCabin','Engine computer harness',['pwr_loom_cabin'],'The bundle under the dash that runs to the engine computer.',[]),
('pwrLoomBattery','Battery cable cover',['pwr_loom_battery','pwr_loom_rear'],'Protects the battery cable on its way from the trunk to the starter.',[]),
('pwrLoomClips','Power harness clips',['pwr_loom_clips','pwr_loom_rear_clips'],'Hold the starting and charging wires on the body.',[]),
('pwrFloorGrommet','Battery cable grommet, floor',['pwr_floor_grommet'],'A rubber ring that protects the battery cable and keeps water out where the cable goes through the floor.',[]),
('pwrQuarterGrommet','Battery cable grommet, trunk',['pwr_quarter_grommet'],'A rubber ring that protects the battery cable where it goes into the trunk.',[]),
]
PAGES=dict(startCable='manual 3583',startKey='manual 3583, 3576, 3588',charging='manual 3583, 2338, 2341, 3588',mainPower='manual 3576-3578, 3583',batteryGround='manual 3583, 3625')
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
