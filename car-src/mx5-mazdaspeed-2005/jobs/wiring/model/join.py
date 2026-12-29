import bpy,json,sys
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in('a/x_wiring_parts','b/x_wiring_wires','d/x_wiring_door'):
    with bpy.data.libraries.load(f'/root/w/{f}.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o and o.type=='MESH':
            s.collection.objects.link(o)
            if 'loom' in o.name:o['late']=1
            elif o.name.startswith('wire_ground') and 'bolt' in o.name:o['late']=2
bpy.ops.wm.save_as_mainfile(filepath='/root/w/ms3/jobs/wiring/x_wiring.blend',compress=True)
# door wires are built at the first door's place: door_fit.py takes them to the measured door
DF='/mnt/project-files/garage-app/incoming/power-windows/';sys.path.insert(0,DF);import door_fit as DO;names=[o.name for o in s.objects]
import subprocess;print(subprocess.run([sys.executable,DF+'door_fit.py','blend','/root/w/ms3/jobs/wiring/x_wiring.blend'],capture_output=True,text=True).stdout[-300:])
A=json.load(open('/root/w/a/anchors_parts.json'));B=json.load(open('/root/w/b/anchors_wires.json'));E=json.load(open('/root/w/d/anchors_door.json'))
A['wire.d_speaker.x10']={'a':'wire_x10','b':'wire_d_speaker','type':'plug','at':[77.4,82.3,-20.6],'dir':[0,1,0],'size':.6,'src':'manual 3608, through the door wiring boot','by':'itself'}
import re,math
for k,v in B.items():
    q=v.get('bolts')                                    # a joint of several strands: its place is the strand nearest the middle
    if q and v['type']=='plug':v['at']=min(q,key=lambda p:math.dist(p,v['at']));v['bolts']=[[round(p[i]-v['at'][i],3) for i in range(3)] for p in q]          # all strands measured from it, its own too: the checks look only at this list
    if re.search(r'^wire\.clip\.\d+\.strap$',k):v['size']=round(v['size']+.26,2)          # over the strap
    if '.on.' in k:v['type']='plug'                     # inside the taped loom
for n,p,z in(('wire_loom_front',(-62,55.3,-18),1.08),('wire_f_feed',(-62.2,55.4,-17.6),.32),('wire_f_key_feed',(-62.4,55.3,-18.2),.32),('wire_f_room_feed',(-62,54.8,-18.2),.32)):
    A['wire.firewall_grommet.'+n[5:]]={'a':'wire_firewall_grommet','b':n,'type':'plug','at':list(p),'dir':[0,1,0],'size':z,'src':'estimate','by':'rests'}
A['wire.d_speaker.x10']['at']=[77.53,82.3,-20.6];A['wire.d_speaker.x10']['size']=.2
B['wire.i_rear_power.a']['size']=.9                      # the taped zone of the splice
for n,w,p,d in(('window_tail','wire_f_window_power',[.02,141.22,-31.57],(0,1,0)),('lock_tail','wire_f_lock_power',[50.05,60.72,-14.38],(0,0,1)),('door_right','wire_f_door_right',[-71.21,66.76,-16.37],(1,0,0)),('lock_right','wire_f_lock_right',[-61.2,74.65,-11.14],(.6,.8,0)),('mirror_right','wire_f_mirror_right',[-69.28,67.24,-17.55],(-1,0,0))):
    B['wire.loom_front.wrap.'+n]={'a':w,'b':'wire_loom_front','type':'plug','at':p,'dir':list(d),'size':.5,'src':'estimate, tape wound round the wires','by':'itself'}      # windings that sit on the wires alone, away from the main bundle
A['wire.x07_f.clip']['at'][0]=66.3                         # on the sheet, the plug stands .35 off it, clear of the pressed bead
print('double ids',set(A)&set(B),set(E)&(set(A)|set(B)));A.update(B);A.update(E);[v.update(at=DO.joint(v)) for v in A.values() if any(v[k].startswith(('wire_d_','wire_loom_door')) for k in'ab')];[json.dump(A,open(p,'w'),indent=1) for p in('/root/w/anchors.json','/root/w/ms3/jobs/wiring/anchors.json')]
n=sorted(names);print(len(n),len(A))
N=set(n);print('ends elsewhere',sorted({v[k] for v in A.values() for k in'ab'}-N),'by',{str(v.get('by')) for v in A.values()})
