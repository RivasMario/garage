"""Contact places of the sheet-to-sheet joints, measured on the finished sheets (work/body.blend): body/pads_second.json, read by joints_second.py. ./b.sh body/contact_pads.py"""
import bpy,sys,json
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
with bpy.data.libraries.load('/root/s/work/body.blend') as(a,b):b.objects=list(a.objects)
O={o.name.split('.')[0]:o.data for o in b.objects}
def tree(m):return BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
out={}
J=json.load(open('/root/s/spec/anchors.json'))
for i in('inner_fender_left.cowl','inner_fender_right.cowl','inner_fender_left.strut_tower_left','inner_fender_right.strut_tower_right','body.frame_rail_left','body.frame_rail_right','body.front_pillar_left','body.front_pillar_right'):
    j=J[i];A,B=O[j['a']],O[j['b']];t=tree(B);ta=tree(A);P=[]
    rng=np.random.default_rng(1)
    tris=[([A.vertices[k].co for k in p.vertices][:3],p) for p in A.polygons]
    for q,p in tris:
        n=max(1,min(60,int(p.area/.15)))
        for _ in range(n):
            r=rng.random(2);r=1-r if r.sum()>1 else r
            c=q[0]+(q[1]-q[0])*float(r[0])+(q[2]-q[0])*float(r[1])
            h=t.find_nearest(c,.06)
            if h[0] is not None and abs(h[1].dot(p.normal))>.9:P.append((*c,*p.normal))
    P=np.array(P);print(i,'joint',j['at'],j['dir'],'size',j['size'],'contact samples',len(P))
    if len(P):
        X=P[:,:3];c=np.array(j['at'])
        N=P[:,3:]@np.array(j['dir']);X=X[abs(N)>.9]
        den=np.array([(np.linalg.norm(X-x,axis=1)<.8).sum() for x in X]);X=X[den>=np.percentile(den,45)]
        L=[X[np.argmax(np.linalg.norm(X-X.mean(0),axis=1))]]
        while len(L)<8:
            d=np.min([np.linalg.norm(X-l,axis=1) for l in L],axis=0);L.append(X[np.argmax(d)])
        out[i]=[[round(float(v),2) for v in l-c] for l in L]
json.dump(out,open('/root/s/body/pads_second.json','w'),indent=0);print(out)
