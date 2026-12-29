"""parts a + parts b + wires -> zone_bay.blend, anchors.json, cavities.json"""
import bpy,json,os
O=os.path.dirname(os.path.abspath(__file__))+'/';bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;tot=0
for f in('w/a.blend','w/b.blend','x_bay_wires.blend'):
    with bpy.data.libraries.load(O+f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o.name not in S.collection.objects:S.collection.objects.link(o)
for m in list(bpy.data.materials):
    b=m.name.split('.')[0]
    if b!=m.name:
        if b in bpy.data.materials:m.user_remap(bpy.data.materials[b]);bpy.data.materials.remove(m)
        else:m.name=b
for n,k in(('lamp_loom_clips',.7),('pwr_loom_clips',.7),('pwr_starter',.8),('wire_firewall_grommet',.8)):          # under 130 000 triangles
    o=bpy.data.objects[n];bpy.context.view_layer.objects.active=o;w=o.modifiers.new('d','DECIMATE');w.ratio=k;w.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
for o in S.objects:o.data.calc_loop_triangles();tot+=len(o.data.loop_triangles);assert '.' not in o.name and tuple(o.scale)==(1,1,1),o.name;o.data.name=o.name
J={}
for f in('w/anc_a.json','w/anc_b.json','anchors.json.wires'):
    for k,v in json.load(open(O+f)).items():assert k not in J,k;J[k]=v
N={o.name for o in S.objects};L=json.load(open(O+'lines.json'))['wires'];import numpy as np
for k,v in J.items():
    if '.on.' in k and v['a'] in L:
        q=np.concatenate([s['pts'] for s in L[v['a']]]);d=np.linalg.norm(q-v['at'],axis=1);i=int(d.argmin())
        if d[i]>.3:v['at']=[round(float(x),3) for x in q[i]]
json.dump(J,open(O+'anchors.json','w'),indent=1,ensure_ascii=False)
C={**json.load(open(O+'w/cav_a.json')),**{k:v for k,v in json.load(open(O+'w/cav_b.json')).items()}};json.dump(C,open(O+'cavities.json','w'),indent=1)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=O+'zone_bay.blend',compress=True)
print('ZONE',len(N),'objects',tot,'triangles',len(J),'joints; materials',sorted(m.name for m in bpy.data.materials));print('partners outside:',sorted({v[s] for v in J.values() for s in'ab'}-N))
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
import pickle,numpy as np
P=pickle.load(open(O+'w/nb.pkl','rb'));T={}
def tr(n):
    if n not in T:
        if n in N:me=bpy.data.objects[n].data;T[n]=BVHTree.FromPolygons([q.co[:] for q in me.vertices],[q.vertices[:] for q in me.loop_triangles])
        elif n in P:T[n]=BVHTree.FromPolygons(P[n][0].tolist(),P[n][1].tolist())
        else:T[n]=None
    return T[n]
for k,v in J.items():
    w=v['size'];w=max(w) if isinstance(w,list) else w
    for s in'ab':
        t=tr(v[s])
        if t is None:print('no mesh for',v[s],k);continue
        d=t.find_nearest(V(v['at']))[3]
        if d>w/2+.3:print('FAR',k,v[s],round(d,2))
