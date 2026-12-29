"""Places where fastener heads and shoulders lie on the parts they hold: body/contacts.json for spec/allowed_contacts.json.   ./b.sh body/contacts.py -- TREE"""
import bpy,json,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=sys.argv[sys.argv.index('--')+1];N='crossmember_bolts front_crossbar subframe crossmember_nuts engine_mount_bolts engine_mount_left engine_mount_right engine_mount_nuts steering_gear_bolts steering_gear_clamps'.split()
PAIRS=dict([(('crossmember_bolts','front_crossbar'),'head and shank of the bolt in the crossbar'),(('crossmember_bolts','subframe'),'shank of the bolt in the crossmember'),(('crossmember_nuts','subframe'),'flange of the nut on the crossmember'),(('engine_mount_bolts','engine_mount_left'),'shank of the bolt in the bracket'),(('engine_mount_bolts','engine_mount_right'),'shank of the bolt in the bracket'),(('engine_mount_nuts','subframe'),'flange of the nut under the mount seat'),(('steering_gear_bolts','steering_gear_clamps'),'flange of the bolt on the clamp'),(('steering_gear_clamps','subframe'),'feet of the clamp on the seat')])
with bpy.data.libraries.load(W+'/work/solids.blend') as(a,b):b.objects=list(N)
M={}
for n,o in zip(N,b.objects):
    o.data.calc_loop_triangles();bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for n,o in zip(N,b.objects):
    v=np.array([o.matrix_world@q.co for q in o.data.vertices]);f=np.array([t.vertices[:] for t in o.data.loop_triangles]);M[n]=(v,f,BVHTree.FromPolygons([Vector(x) for x in v],f.tolist()))
rng=np.random.default_rng(2);out=[]
for (a,b_),why in PAIRS.items():
    v,f,_=M[a];Q=M[b_][2];t=v[f];w=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);k=rng.choice(len(t),40000,p=w/w.sum());u=rng.random((40000,2));o=u.sum(1)>1;u[o]=1-u[o];q=np.vstack([t[k,0]+u[:,:1]*(t[k,1]-t[k,0])+u[:,1:]*(t[k,2]-t[k,0]),v])
    H=np.array([x for x in q if Q.find_nearest(Vector(x),.07)[0] is not None])
    while len(H):
        g=H[np.linalg.norm(H-H[0],axis=1)<5];c=(g.min(0)+g.max(0))/2;r=max(np.linalg.norm(g-c,axis=1))+.4;out.append(dict(a=a,b=b_,at=[round(float(x),2) for x in c],r=round(float(r),1),why=why));H=H[np.linalg.norm(H-c,axis=1)>r]
    print(a,b_,[(c['at'],c['r']) for c in out if (c['a'],c['b'])==(a,b_)])
json.dump(out,open('/root/m/body/contacts.json','w'),indent=1);print(len(out))
