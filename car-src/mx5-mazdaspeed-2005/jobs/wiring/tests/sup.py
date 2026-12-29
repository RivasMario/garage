import bpy,numpy as np
from mathutils.bvhtree import BVHTree
I='/mnt/project-files/garage-app/incoming/'
def ld(f,pre):
    with bpy.data.libraries.load(f) as(a,b):b.objects=[n for n in a.objects if n.startswith(pre)]
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();r={}
    for o in b.objects:
        if o.type!='MESH' or not len(o.data.vertices):continue
        o.data.calc_loop_triangles();r[o.name]=(np.array([o.matrix_world@q.co for q in o.data.vertices]),[tuple(t.vertices) for t in o.data.loop_triangles])
    return r
bpy.ops.wm.read_factory_settings(use_empty=True)
P=ld(I+'clutch-pedal/second/x_pedals.blend','pedal_');P.update(ld(I+'gauge-cluster/x_cluster.blend','cluster_'));P.update(ld(I+'clutch-pedal/second/lock_module_moved.blend','lock_'))
W=ld('/root/w/ms5/jobs/wiring/x_wiring.blend','wire_')
B={k:BVHTree.FromPolygons(v.tolist(),t) for k,(v,t) in P.items()}
for w,(v,t) in W.items():
    T=BVHTree.FromPolygons(v.tolist(),t)
    for k,b in B.items():
        if 'cluster_old' in k:continue
        x=T.overlap(b)
        if x:q=v[np.array([t[i] for i,_ in x])].reshape(-1,3);print(w,'x',k,len(x),q.min(0).round(1),q.max(0).round(1))
v=P['pedal_column_support'][0]
for z in range(-22,-7,2):
    m=v[(v[:,2]>=z)&(v[:,2]<z+2)]
    if len(m):print(z,m.min(0).round(1),m.max(0).round(1))
