import bpy,sys,numpy as np
src=open('/tmp/sup.py').read().split("bpy.ops.wm")[0];exec(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
P=ld(I+'cabin/x_interior.blend','');W=ld('/root/w/b/x_wiring_wires.blend','wire_');P.update(ld(I+'exterior/x_exterior.blend','rear_fender'))
import pickle;pickle.dump({k:(v,t) for k,(v,t) in P.items()},open('/tmp/cabin.pkl','wb'))
B={k:(BVHTree.FromPolygons(v.tolist(),t),v.min(0),v.max(0)) for k,(v,t) in P.items()}
for k,(b,l,h) in B.items():
    pass
for w,(v,t) in W.items():
    T=None
    for k,(b,l,h) in B.items():
        if (l>v.max(0)).any() or (h<v.min(0)).any():continue
        T=T or BVHTree.FromPolygons(v.tolist(),t);x=T.overlap(b)
        if x:q=v[np.array([t[i] for i,_ in x])].reshape(-1,3);print(w,'x',k,len(x),q.min(0).round(1),q.max(0).round(1))
