"""Overlaps between this job's parts and the dashboard (work/x_dash.blend), as volumes.   ./b.sh model/meet_dash.py"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,manifold3d as m3
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True);G=[]
for k in('x_cluster',sys.argv[-1] if sys.argv[-1].startswith('x_') else 'x_dash'):
    with bpy.data.libraries.load(f'{ROOT}/work/{k}.blend') as(a,b):b.objects=a.objects
    L=[o for o in b.objects if o and o.type=='MESH']
    for o in L:bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update();G.append(L)
def solid(o):
    me=o.data;me.calc_loop_triangles();v=np.array([o.matrix_world@q.co for q in me.vertices]);f=np.array([t.vertices for t in me.loop_triangles]);v=np.round(v,4)
    _,i,j=np.unique(v,axis=0,return_index=True,return_inverse=True);f=j.reshape(-1)[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];
    try:g=m3.Manifold(m3.Mesh64(v[i],f.astype('uint64')))
    except Exception:g=m3.Manifold()
    return g,v[i],f
D=[(o,*solid(o)) for o in G[1]]
if '-l' in sys.argv:
    for o,g,v,f in D:print(o.name,len(f),g.status(),v.min(0).round(1),v.max(0).round(1))
for o in G[0]:
    if '_new_' in o.name:continue
    g,v,f=solid(o);t=None
    for d,gd,vd,fd in D:
        if (v.max(0)<vd.min(0)).any() or (vd.max(0)<v.min(0)).any():continue
        t=t or BVHTree.FromPolygons(v.tolist(),f.tolist());x=t.overlap(BVHTree.FromPolygons(vd.tolist(),fd.tolist()))
        if not x:continue
        c=v[f[[i for i,_ in x]]].mean(1);vol='?'
        if not g.is_empty() and not gd.is_empty():vol=round((g^gd).volume(),3)
        print('MEETS',o.name,d.name,len(x),'cm3',vol,c.min(0).round(1),c.max(0).round(1))
