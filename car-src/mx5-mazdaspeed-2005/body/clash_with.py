"""./b.sh body/clash_with.py -- FILE.blend [FILE.blend]   where objects of other jobs cut the new body parts (joint planes included)"""
import bpy,sys,os,glob,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.read_factory_settings(use_empty=True)
def get(f):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    L=[o for o in b.objects if o and o.type=='MESH']
    for o in L:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();r=[]
    for o in L:
        o.data.calc_loop_triangles();v=[o.matrix_world@q.co for q in o.data.vertices];t=[tuple(x.vertices) for x in o.data.loop_triangles]
        if t:r.append((o.name.split('.')[0],np.array(v),np.array(t),BVHTree.FromPolygons(v,t)))
    return r
B=[x for f in sorted(glob.glob(R+'/body/out/*.blend')) for x in get(f)]
for f in sys.argv[sys.argv.index('--')+1:]:
    for n,v,t,T in get(f):
        for m,w,s,S in B:
            if (v.min(0)>w.max(0)).any() or (w.min(0)>v.max(0)).any():continue
            ov=T.overlap(S)
            if not ov:continue
            c=np.concatenate([v[t[[a for a,_ in ov]]].mean(1)]);d=0
            for i in np.unique(t[[a for a,_ in ov]])[:400]:
                p=Vector(v[i]);h,no,_,q=S.find_nearest(p)
                if (p-h).dot(no)<0:d=max(d,q)
            print(f'{n} x {m}: depth {d:.2f}',c.min(0).round(1),c.max(0).round(1),len(ov))
