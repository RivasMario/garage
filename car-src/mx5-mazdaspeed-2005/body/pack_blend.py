"""All body/out/*.blend -> one file. ./b.sh body/pack_blend.py -- OUT.blend"""
import bpy,sys,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True);O=[]
for f in sorted(glob.glob(R+'/body/out/*.blend')):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        o.name=o.name.split('.')[0];O.append(o);o['sys']='solids'
        for s in o.material_slots:
            n=s.material.name.split('.')[0];s.material=bpy.data.materials.get(n) or s.material
            if s.material.name!=n:s.material.name=n
bpy.data.libraries.write(sys.argv[sys.argv.index('--')+1],set(O),fake_user=True,compress=True)
print(len(O),'objects',sum(len(o.data.polygons) for o in O));[print(' ',o.name,len(o.data.polygons)) for o in O]
