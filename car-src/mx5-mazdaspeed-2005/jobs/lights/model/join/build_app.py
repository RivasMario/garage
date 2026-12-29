"""merge both sets into a copy of the app:  python3 build_app.py CLEAN_APP OUT_APP POWER_DIR LIGHTS_DIR TOOLS_DIR"""
import sys,os,shutil,subprocess,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from glbedit import *
A0,A,PW,LI,T=[os.path.abspath(x) for x in sys.argv[1:6]];shutil.rmtree(A,ignore_errors=True);shutil.copytree(A0,A)
def sub(f,a,b):
    s=open(f'{A}/{f}').read();assert a in s,(f,a[:60]);open(f'{A}/{f}','w').write(s.replace(a,b,1))
for k,d in(('power',PW),('lights',LI)):
    subprocess.run([sys.executable,T+'/merge.py',A,k,d],check=True);shutil.copy(f'{d}/{k}.glb.txt',f'{A}/model/');shutil.copy(f'{d}/circuits.js',f'{A}/data/{k}/circuits.js')
s=open(A+'/data/circuits.js').read();i=s.index('export default {');e=s.rindex('\n};');s="import power from './power/circuits.js';\nimport lights from './lights/circuits.js';\n"+s[:e]+'\n  ...power,\n  ...lights,'+s[e:];open(A+'/data/circuits.js','w').write(s)
sub('data/areas.js',"  wiring: { name: 'wiring',","  power: { name: 'starting and charging wiring', area: 'cabin', model: 'model/power.glb.txt' },\n  lights: { name: 'exterior light wiring', area: 'cabin', model: 'model/lights.glb.txt' },\n  wiring: { name: 'wiring',")
# wires of all sets are drawn wide enough to see
sub('js/viewer.js',"if (n.startsWith('wire_') || /harness/.test(n))","if (n.startsWith('wire_') || /harness/.test(n) || parts[owner[n]]?.colors)")
OLD=['front_harness_left','front_harness_left_fittings','front_harness_right','front_harness_right_fittings','front_harness_left_open_sheath','front_harness_left_open_sheath_fittings']
print('old objects out:',sorted(drop(A+'/model/bay.glb.txt',set(OLD))))
sub('data/lines.js',"frontHarness: ['Front wiring harness', null, 'Fuse box', 'Front lights and fans', { nodes: ["+', '.join(f"'{n}'" for n in ['front_harness_left_open_sheath','front_harness_left_open_sheath_fittings','front_harness_right','front_harness_right_fittings','front_harness_left','front_harness_left_fittings'])+", 'fan_harness'","frontHarness: ['Fan wiring harness', null, 'Front light harness', 'Fans', { nodes: ['fan_harness'")
sub('data/details.js',"frontHarness: { does: 'Powers the lights, fans and other equipment at the front of the car.', from: 'fuseBox', to: 'fans' }","frontHarness: { does: 'Powers the cooling fans.', from: 'lampLoomFrontRight', to: 'fans' }")
sub('data/details.js',"from: 'abs', to: 'frontHarness'","from: 'abs', to: 'lampLoomFrontRight'")
# texts of the finished wiring set that become too narrow
for a,b in (('wireFeed',"Feeds the audio, door lock and hazard fuses."),('wireFuseRoom',"Protects the radio’s constant power, the trunk light and the interior light."),('wireRoomFeed',"Feeds the room fuse and the rear defroster fuse."),
 ('wireGroundJoint',"Joins the ground wires of the windows, the locks, the light lever and the flasher module to the body, the way back to the battery."),('wireGroundDash',"Joins the ground wires of the audio relay, the mirror switch and the hazard switch to the body, the way back to the battery."),
 ('wireX05',"Joins the cabin wiring to the dash wiring. The wires for the radio, the mirrors and the fog light switch pass through it."),('wireX06',"Joins the cabin wiring to the dash wiring. The passenger’s door speaker, the mirror and the hazard switch are wired through it."),('wireX07',"Joins the cabin wiring to the wiring behind the seats. The rear lights are wired through it.")):
    f=A+'/data/wiring/details.js';s=open(f).read();s,n=re.subn(r"(\n  "+a+r": \{ does: ')[^']*'",lambda m:m[1]+b+"'",s);assert n==1,a;open(f,'w').write(s)
