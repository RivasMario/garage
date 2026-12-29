"""Moves the first model of vents, cluster, lid and mirror switch to their final places: work/n_*.blend"""
import bpy,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import place
W=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work/')
def go(src,dst,f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(W+src) as(s,d):d.objects=list(s.objects)
    keep=set()
    for o in d.objects:
        if o.type!='MESH':continue
        g=f(o.name)
        if g:
            if o.parent:o.parent=None
            place.move(o,g);keep.add(o)
    bpy.data.libraries.write(W+dst,keep,fake_user=True);print(dst,len(keep))
go('n_vents_first.blend','n_vents.blend',lambda n:'end_l' if n.startswith('vent_l_') else 'end_r' if n.startswith('vent_r_') else 'center')
go('n_cluster_first.blend','n_cluster.blend',lambda n:'column' if n.startswith(('cluster_column','cluster_cover','cluster_stalk','cluster_steer','cluster_switch')) else 'cluster')
go('n_conlock_first.blend','n_conlock.blend',lambda n:'lid')
