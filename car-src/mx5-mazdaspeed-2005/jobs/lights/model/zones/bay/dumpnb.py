import bpy,numpy as np,sys,pickle
R='/root/pl/ref/'
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(R+f) as(s,d):d.objects=list(s.objects)
    for o in d.objects:
        if o:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();D={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        me=o.data;v=np.zeros(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];me.calc_loop_triangles();t=np.zeros(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);D[o.name]=(v,t.reshape(-1,3))
    return D
out={}
import glob
for f in sys.argv[2:]:
    out[f]=load(f)
    for n,(v,t) in out[f].items():
        if len(v):print(f'{f:32s}{n:40s}{len(t):7d}',v.min(0).round(1),v.max(0).round(1))
pickle.dump(out,open(sys.argv[1],'wb'))
