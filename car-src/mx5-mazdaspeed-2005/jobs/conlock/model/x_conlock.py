"""Console lid lock, all parts: builds the lid file and the lock file, joins them into work/x_conlock.blend and spec/anchors_conlock.json.
./b.sh model/x_conlock.py"""
import json,os,subprocess,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if '--join' not in sys.argv:
    for n in ('lid','lock'):subprocess.run([sys.executable,f'{ROOT}/model/x_conlock_{n}.py'],check=True,cwd=ROOT)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);P=[]
for n in ('lid','lock'):
    with bpy.data.libraries.load(f'{ROOT}/work/x_conlock_{n}.blend') as (a,b):b.objects=a.objects
    P+=[o for o in b.objects if o and o.type=='MESH']
one={}
for o in P:
    for s in o.material_slots:
        if s.material:s.material=one.setdefault(s.material.name.split('.')[0],s.material)
    o['late']=0
# shading order: what covers another part gets the lower number, so its inside isn't baked black
LATE=dict(latch=1,latch_base=1,latch_spring=1,latch_screw=1,lid_inner=2,cushions=2,stay=3,stay_screws=3,key=4)
for o in P:o['late']=LATE.get(o.name.removeprefix('conlock_'),0)
bpy.data.libraries.write(f'{ROOT}/work/x_conlock.blend',set(P),fake_user=True)
J={}
for n in ('lid','lock'):
    d=json.load(open(f'{ROOT}/spec/anchors_{n}.json'));assert not set(J)&set(d),'joint named twice';J.update(d)
json.dump(J,open(f'{ROOT}/spec/anchors_conlock.json','w'),indent=1)
print('SAVED',len(P),'objects',sum(len(o.data.polygons) for o in P),'faces',len(J),'joints',sorted(one))
