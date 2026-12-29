import bpy,numpy as np,sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
I='/mnt/project-files/garage-app/incoming/'
SRC=[('/root/w/ms/work/solids.blend',0),(I+'power-windows/x_door.blend',0),(I+'windbreaker-speakers/x_speakers.blend',0),(I+'gauge-cluster/x_cluster.blend',9),(I+'central-locking/x_locks.blend',0)]
def tris(o):
    me=o.data;me.calc_loop_triangles();n=len(me.vertices);v=np.zeros(n*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];t=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);return v,t.reshape(-1,3)
def load(link=False,only=None):
    out={}
    for f,dy in SRC:
        with bpy.data.libraries.load(f) as (s,d):d.objects=[n for n in s.objects if only is None or only(n)]
        for o in d.objects:
            if o.type!='MESH':continue
            bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in d.objects:
            if o.type!='MESH':continue
            v,t=tris(o);v[:,1]+=dy;out[o.name]=(v,t)
            if dy:o.matrix_world.translation.y+=dy
            if not link:bpy.context.scene.collection.objects.unlink(o)
    return out
def stage2(nb):
    """window switch and its plug 9 cm back to their final place, lock module where its own job has it now, mirror switch added"""
    if 'mirror_switch' in nb:return nb
    for k in('door_window_switch','door_window_switch_connector'):v,t=nb[k];nb[k]=(v+np.array([0,9.,0]),t)
    with bpy.data.libraries.load(I+'central-locking/module-final/x_locks.blend') as(s,d):d.objects=[n for n in s.objects if n.startswith('lock_module')]      # moved after nb.pkl was made
    for o in d.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:nb[o.name]=tris(o);bpy.data.objects.remove(o)
    with bpy.data.libraries.load('/root/w/ms2/jobs/mirrors/x_mirrors.blend') as(s,d):d.objects=[n for n in s.objects if n.startswith('mirror_switch')]
    for o in d.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:v,t=tris(o);nb[o.name]=(v+np.array([0,9.,0]),t);bpy.data.objects.remove(o)
    # pedals, at rest and pressed (clutch and brake in four places)
    with bpy.data.libraries.load(I+'clutch-pedal/x_pedals.blend') as(s,d):d.objects=list(s.objects)
    for o in d.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:
        if o.type=='MESH' and len(o.data.polygons):nb[o.name]=tris(o)
        bpy.data.objects.remove(o)
    for n in('pedal_clutch','pedal_pad','pedal_clevis','pedal_brake','pedal_brake_pad'):
        for g in(6,12,18,23.5):
            a=np.radians(g);v,t=nb[n];y,z=v[:,1]-67.45,v[:,2]+10.51;nb[f'{n}.{g}']=(np.stack([v[:,0],67.45+y*np.cos(a)+z*np.sin(a),-10.51-y*np.sin(a)+z*np.cos(a)],1),t)
    return nb
if __name__=='__main__':
    import pickle
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pickle.dump(load(),open('/root/w/b/nb.pkl','wb'))
