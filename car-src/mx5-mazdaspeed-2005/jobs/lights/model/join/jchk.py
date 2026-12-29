"""every joint against the final models: distance from the joint's point to the surface of both parts"""
import bpy,json,numpy as np,glob
from mathutils.bvhtree import BVHTree
from mathutils import Vector
J=json.load(open('/root/pl/z4/i/work/joints.json'));J={**J['power'],**J['lights'],**J['grommet']}
need={x for j in J.values() for x in(j['a'],j.get('b')) if x};T={}
F=['/root/pl/z4/i/work/x_power.blend','/root/pl/z4/i/work/x_lights.blend','/root/pl/z4/i/work/x_grommet.blend','i/nb/body.blend','i/nb/x_rear_floor.blend','i/nb/x_rear_trunk.blend','ref/w4/x_wiring.blend','i/nb/x_dash.blend','ref/fin/x_cluster.blend','ref/fin/pedals2/x_pedals.blend','ref/fin/x_gearbox.blend','ref/fin/x_exterior.blend','ref/fin/parts/headlamps.blend','k/out/x_locks.blend','ref/solids.blend']
import pickle
N=pickle.load(open('/root/pl/z4/f1/w/nb0.pkl','rb'))
for x in('fuse_box',):T[x]=BVHTree.FromPolygons(N[x][0].tolist(),[list(map(int,q)) for q in N[x][1]])
for f in F:
    with bpy.data.libraries.load(f) as(a,b):n=[x for x in a.objects if x in need and x not in T];b.objects=list(n)
    for x,o in zip(n,b.objects):
        if o.type!='MESH':continue
        bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=o.data;T[x]=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[p.vertices for p in me.polygons]) if len(me.polygons) else None
print('not found',sorted(need-set(T)))
bad=[]
for i,j in J.items():
    if 'at' not in j:continue
    s=j.get('size') or .5;s=max(s) if isinstance(s,list) else s
    for k in'ab':
        t=T.get(j.get(k))
        if t:
            d=t.find_nearest(Vector(j['at']))[3]
            if d>s/2+.35:bad.append((round(d,2),k,j[k],i,j['at'],s))
for b in sorted(bad,reverse=True,key=lambda b:b[0]):print(*b)
print(len(J),'joints',len(bad),'far')
