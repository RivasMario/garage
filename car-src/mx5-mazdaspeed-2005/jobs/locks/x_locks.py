"""The whole `locks` file: driver's door parts, their mirrored twins (_r) for the passenger's door, trunk parts and the lock control module.
Run after x_locks_door.py and x_locks_trunk.py:  python3 model/x_locks.py   -> work/x_locks.blend, spec/anchors_locks.json
Twins share the driver's meshes, except the key switch and its plug. The door lock switch exists on the driver's door only."""
import bpy,json,os
from mathutils import Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
def bring(f):
    with bpy.data.libraries.load(f'{ROOT}/work/{f}.blend') as (s,d):d.objects=s.objects
    return [o for o in d.objects if o and o.type=='MESH']
door,trunk=bring('x_locks_door'),bring('x_locks_trunk');al=door+trunk
for o in al:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
# shade: what comes off before what (highest first)
LATE={1:'latch latch_claw latch_pawl actuator key_cylinder module trunk_latch trunk_claw trunk_actuator trunk_key_cylinder',2:'latch_screws cable_open cable_lock bellcrank rod_handle rod_key rod_bellcrank key_switch trunk_bolts trunk_key_bolts trunk_relay trunk_cable trunk_rod module_plug',3:'actuator_plug bellcrank_nut key_switch_plug trunk_actuator_plug trunk_relay_plug',4:'trunk_trim',5:'trunk_trim_fasteners',6:'trunk_lid trunk_striker trunk_striker_bolts'}
late={'lock_'+n:k for k,v in LATE.items() for n in v.split()};names={o.name for o in al};assert set(late)<=names,set(late)-names
for o in al:
    if o.name in late:o['late']=late[o.name]
twins=[]
for o in door:
    if o.name=='lock_switch':continue
    me=o.data
    if o.name in('lock_key_switch','lock_key_switch_plug'):                 # the passenger's signal wire is violet (manual 3613), so these two have a mesh of their own
        me=me.copy();me.name=o.name+'_r';V=next(m for m in bpy.data.materials if m.name.split('.')[0]=='wire_violet')
        for i,m in enumerate(me.materials):
            if m.name.split('.')[0] in('wire_redk','wire_blue'):me.materials[i]=V
    t=bpy.data.objects.new(o.name+'_r',me);bpy.context.scene.collection.objects.link(t);t.matrix_world=Matrix.Scale(-1,4,(1,0,0))@o.matrix_world
    if o.name in late:t['late']=late[o.name]
    twins.append(t)
bpy.context.view_layer.update()
al+=twins;tri=0
for o in al:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
print(len(al),'objects,',tri,'triangles drawn,',sum(len(m.loop_triangles) for m in {o.data for o in al}),'stored')
bpy.data.libraries.write(ROOT+'/work/x_locks.blend',set(al),fake_user=True)
A={};
for f in('door','trunk'):
    for k,v in json.load(open(f'{ROOT}/spec/anchors_locks_{f}.json')).items():assert k not in A,k;A[k]=v
open(ROOT+'/spec/anchors_locks.json','w').write('{\n'+',\n'.join(json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in A.items())+'\n}\n');print(len(A),'joints')
