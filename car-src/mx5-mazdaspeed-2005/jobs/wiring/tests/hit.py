# parts of the wiring model that cross the dash
import pickle,bpy,sys,numpy as np;sys.path.insert(0,'/root/w/b')
import nb as NB
from mathutils.bvhtree import BVHTree
nb=NB.stage2(pickle.load(open('/root/w/b/nb.pkl','rb')));D={k:BVHTree.FromPolygons(v.tolist(),t.tolist()) for k,(v,t) in nb.items() if k.startswith(('dash_','lock_module','mirror_','door_window_switch','cluster_col','cluster_sw','body'))}
for f in('a/x_wiring_parts','b/x_wiring_wires'):
    with bpy.data.libraries.load(f'/root/w/{f}.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if not o or o.type!='MESH':continue
        bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();v,t=NB.tris(o);T=BVHTree.FromPolygons(v.tolist(),t.tolist());c=v[t].mean(1)
        for k,d in D.items():
            h=T.overlap(d)
            if h:
                p=c[[i for i,_ in h]];print(o.name,'x',k,len(h),p.min(0).round(1),p.max(0).round(1))
