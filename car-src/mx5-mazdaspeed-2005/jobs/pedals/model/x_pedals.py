"""Joins the two halves of the clutch pedal job into work/x_pedals.blend and writes out/anchors.json from the joint lists of both scripts.
./b.sh model/x_pedals.py      after model/pd_clutch.py and model/pd_floor.py
late: what comes off first has the highest number (shadow baking)."""
import os,sys,json,re
import bpy
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True);J={}
for f in('pd_clutch','pd_floor'):
    p=f'{ROOT}/work/{f}.blend'
    if not os.path.exists(p):print('MISSING',p);continue
    with bpy.data.libraries.load(p) as(a,b):b.objects=a.objects
    for o in b.objects:
        if o.type=='MESH':bpy.context.scene.collection.objects.link(o)
        else:bpy.data.objects.remove(o)
    j=json.load(open(f'{ROOT}/work/{f}_joints.json'));twice=set(j)&set(J)
    if twice:raise SystemExit('JOINT IN BOTH FILES: '+', '.join(twice))
    J.update(j)
names=[o.name for o in bpy.data.objects];bad=[n for n in names if '.' in n or not n.startswith('pedal_')]
if bad:raise SystemExit('BAD NAMES: '+', '.join(bad))
for o in bpy.data.objects:                                  # one copy of every shared material
    for i,m in enumerate(o.data.materials):
        k=re.sub(r'\.\d{3}$','',m.name)
        if k!=m.name and k in bpy.data.materials:o.data.materials[i]=bpy.data.materials[k]
    if max(abs(x) for x in o.rotation_euler)>1e-6 or max(abs(x-1) for x in o.scale)>1e-6:raise SystemExit('TRANSFORM LEFT ON '+o.name)
# the carpet is baked bare, then what is bolted on, then what the job takes off, last what comes off first
LATE={'pedal_carpet':1,'pedal_steering_boot':2,'pedal_harness':2,'pedal_brake':2,'pedal_accelerator':2,'pedal_column_support':2,'pedal_footrest':2,'pedal_bracket':3,'pedal_master_nose':3,'pedal_master_piston':3,
 'pedal_clutch':4,'pedal_bushings':4,'pedal_pivot':4,'pedal_return_spring':5,'pedal_pad':-1,'pedal_stopper':5,'pedal_push_rod':5,'pedal_clevis':5,'pedal_pad_nuts':-1,'pedal_clevis_pin':6,'pedal_clevis_spacer':6,
 'pedal_push_rod_locknut':6,'pedal_clutch_switch':6,'pedal_interlock_switch':6,'pedal_interlock_spacers':5,'pedal_clevis_washer':7,'pedal_clevis_clip':8,'pedal_clutch_switch_nut':7,'pedal_clutch_switch_plug':7,'pedal_interlock_nuts':7}
for o in bpy.data.objects:
    k=max((k for k in LATE if o.name.startswith(k)),key=len,default=None)
    if k is None:raise SystemExit('NO BAKE ORDER FOR '+o.name)
    o['late']=LATE[k]
    if o.name in('pedal_footrest','pedal_accelerator','pedal_brake_pad','pedal_pad'):o['plain']='pdpad'
    if k in('pedal_pad','pedal_pad_nuts'):o.visible_shadow=False      # they come apart in the job: baked bare (nothing else is there at -1), and they leave no marks on what they sit on
for i,m in enumerate(bpy.data.objects['pedal_pad'].data.materials) if 'pedal_pad' in bpy.data.objects else ():      # both pads in the same satin aluminum
    if m.name=='alu':bpy.data.objects['pedal_pad'].data.materials[i]=bpy.data.materials['pdpad']
for m in bpy.data.materials:                                # and of every picture
    for n in (m.node_tree.nodes if m.node_tree else ()):
        if n.type=='TEX_IMAGE' and n.image:
            k=re.sub(r'\.\d{3}$','',n.image.name)
            if k!=n.image.name and k in bpy.data.images and tuple(bpy.data.images[k].size)==tuple(n.image.size):n.image=bpy.data.images[k]
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/x_pedals.blend',compress=True)
os.makedirs(ROOT+'/out',exist_ok=True)
open(ROOT+'/out/anchors.json','w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k,v in J.items())+'\n}\n')
print(len(bpy.data.objects),'objects,',sum(len(p.vertices)-2 for o in bpy.data.objects for p in o.data.polygons),'triangles,',len(J),'joints,',len(bpy.data.materials),'materials')
for i in bpy.data.images:print('image',i.name,i.size[0],i.size[1])
