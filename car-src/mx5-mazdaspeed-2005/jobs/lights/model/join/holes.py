"""is there metal in the way at every hole we ask for? prints per clip/grommet/thread joint: closed (hole missing) or open"""
import bpy,json;from mathutils.bvhtree import BVHTree;from mathutils import Vector as V
J=json.load(open('/root/pl/z4/i/work/joints.json'));J={k:v for s in J.values() for k,v in s.items()}
T={}
for f in('i/nb/body.blend','i/nb/x_rear_floor.blend','i/nb/x_rear_trunk.blend','i/nb/x_dash.blend','ref/fin/x_gearbox.blend'):
    with bpy.data.libraries.load('/root/pl/z4/'+f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o.type=='MESH':
            bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();T[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
out={}
for k,v in J.items():
    if v['a'] in T and v['type'] in('plug','bore','thread'):
        p=V(v['at']);d=V(v['dir']).normalized();t=T[v['a']];hit=t.ray_cast(p-d*1.2,d,2.4)[0];out.setdefault((v['a'],'closed' if hit else 'open'),[]).append(k)
for k,l in sorted(out.items()):print(k,len(l),l)
