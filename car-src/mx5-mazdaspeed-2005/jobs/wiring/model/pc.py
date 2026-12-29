import sys,pickle,numpy as np;sys.path.insert(0,'/root/w/b')
import bpy,nb as NB
from mathutils.bvhtree import BVHTree
d=pickle.load(open('/root/w/n/nb.pkl','rb'));T={k:BVHTree.FromPolygons(v.tolist(),t.tolist()) for k,(v,t) in d.items() if len(t)}
bpy.ops.wm.open_mainfile(filepath='/root/w/a/x_wiring_parts.blend');bpy.context.view_layer.update();O=[]
for o in bpy.data.objects:
    if o.type!='MESH':continue
    v,t=NB.tris(o);b=BVHTree.FromPolygons(v.tolist(),t.tolist());O.append((o.name,v,t,b))
for n,v,t,b in O:
    for k,q in list(T.items())+[(m,c) for m,_,_,c in O if m>n]:
        c=b.overlap(q)
        if c:p=v[t[[i for i,_ in c]]].mean(1);print('P',n,'x',k,len(c),p.min(0).round(1),p.max(0).round(1))
