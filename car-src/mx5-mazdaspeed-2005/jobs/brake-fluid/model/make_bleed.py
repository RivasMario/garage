"""Builds x_bleed.blend (what is only there during the job) and master.blend (brake_master_cylinder without its cap, brake_reservoir_cap).
python3 make_bleed.py OUT [--tank dx,dy,dz] [--front dx,dy,dz] [--rear dx,dy,dz]     cm, added to the places in res.blend (booster axis x 50) and kit.blend (wheel centers y 19.6 and 246.1, z -46)"""
import bpy,sys,os
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1:];OUT=A[0]
opt=lambda k:Vector([float(v) for v in A[A.index(k)+1].split(',')]) if k in A else Vector((0,0,0))
TEX=os.environ.get('TEX','/root/w/model-src/model/tex/')
D={'tank':opt('--tank'),'front':opt('--front'),'rear':opt('--rear')}
find=lambda n:next(p for p in (f'{H}/{n}.blend',f'{H}/res/{n}.blend',f'{H}/kit/{n}.blend') if os.path.exists(p))
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True);G=[]
    for n in ('res','kit'):
        with bpy.data.libraries.load(find(n)) as (s,d):d.objects=s.objects
        G+=[o for o in d.objects if o and o.type=='MESH']
    for o in G:
        bpy.context.scene.collection.objects.link(o);k='front' if '_front' in o.name else 'rear' if '_rear' in o.name else 'tank'
        v=D[k].copy();v.x*=-1 if o.name.endswith('_r') else 1;o.location+=v
    return G
for f,mine in (('x_bleed',lambda n:n.startswith('bleed_')),('master',lambda n:not n.startswith('bleed_'))):
    for o in load():
        if not mine(o.name):bpy.data.objects.remove(o)
        elif o.name in('bleed_fluid_old','bleed_fluid_low','bleed_fluid_new','bleed_syringe'):o['alone']=True
    for i in bpy.data.images:   # textures travel inside the file
        p=TEX+os.path.basename(i.filepath.replace('\\','/'))
        if not i.packed_file and os.path.exists(p):i.filepath=p;i.reload();i.pack()
    bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{f}.blend',compress=True);print(f,sorted(o.name for o in bpy.data.objects))
