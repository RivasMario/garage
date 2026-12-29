"""Neighbours of the cabin at their final places -> w/nb.pkl {name:(verts,tris)}"""
import bpy,pickle,numpy as np
R='/root/pl/ref/'
F=[R+'second/body.blend',R+'new/x_rear_floor.blend',R+'w4/x_wiring.blend',R+'cabin/x_interior.blend',R+'new/x_rear_trunk.blend',R+'fin/x_dash.blend',R+'fin/x_cluster.blend',R+'fin/pedals2/x_pedals.blend',R+'fin/x_locks.blend',R+'fin/x_gearbox.blend',R+'fin/n_mirror.blend',R+'fin/n_vents.blend',R+'fin/n_wsw.blend',R+'fin/parts/brakes.blend',R+'fin/parts/clutch_master_cylinder.blend']
def W(o):
    m=o.matrix_basis
    return m if o.parent is None else W(o.parent)@o.matrix_parent_inverse@m
def geo(o):
    m=np.array(W(o));me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t)
    return v.reshape(-1,3)@m[:3,:3].T+m[:3,3],t.reshape(-1,3)
if __name__=='__main__':
    N={}
    for f in F:
        with bpy.data.libraries.load(f) as (s,d):d.objects=s.objects
        for o in d.objects:
            if o is None or o.type!='MESH' or o.name.startswith(('lock_trunk','lock_pillar','cluster_old','dash_center_panel_cut')):continue
            v,t=geo(o)
            if len(v) and len(t):N[o.name]=(v,t)
    pickle.dump(N,open('/root/pl/z4/r4/w/nb.pkl','wb'))
    for n,(v,t) in N.items():
        if n.startswith(('dash','cluster','pedal','lock','mirror','vent_l','brake','wire_fuse_block','clutch','gearbox')):print(n,len(t),v.min(0).round(1).tolist(),v.max(0).round(1).tolist())
