"""distance of the three objects to everything on the car: overlaps and the smallest gaps under .3"""
import bpy,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R='/root/rb/'
def load(f):
    with bpy.data.libraries.load(f) as (a,b):b.objects=a.objects
    r={}
    for o in b.objects:
        if o is None or o.type!='MESH':continue
        M=np.array(o.matrix_basis);v=np.array([w.co for w in o.data.vertices]).reshape(-1,3)@M[:3,:3].T+M[:3,3];r[o.name]=(v,[list(p.vertices) for p in o.data.polygons])
    return r
Q=load(R+'ms/rear/out/floor.blend');T={n:BVHTree.FromPolygons([V(p) for p in v],f) for n,(v,f) in Q.items()};box={n:(v.min(0)-.4,v.max(0)+.4) for n,(v,f) in Q.items()}
def near(n,v,f):
    for m,t in T.items():
        lo,hi=box[m];k=((v>lo)&(v<hi)).all(1)
        o=BVHTree.FromPolygons([V(p) for p in v],f);ov=o.overlap(t);best=(9,None)
        for p in v[k][:20000]:
            h=t.find_nearest(V(p),.4)
            if h[0] is not None and h[3]<best[0]:best=(h[3],p.round(1).tolist())
        a=Q[m][0];l2,h2=v.min(0)-.4,v.max(0)+.4
        for p in a[((a>l2)&(a<h2)).all(1)]:
            h=o.find_nearest(V(p),.4)
            if h[0] is not None and h[3]<best[0]:best=(h[3],p.round(1).tolist())
        if ov or best[0]<.3:
            s='' 
            if ov:
                c=np.array([v[f[i]].mean(0) for i in{i for i,_ in ov}]);s=f'OVERLAP {len(ov)} box {c.min(0).round(1).tolist()} {c.max(0).round(1).tolist()}'
            print(f'  {n} / {m}: gap {best[0]:.2f} at {best[1]} {s}')
for f in('chassis/x_rear_underside','chassis/x_rear_corner','chassis/x_wheels','w/speakers','w/dash','w/locks','w/wiring','ms/parts/body','ms/parts/engine_set','ms/parts/remodel','w/door'):
    print(f)
    for n,(v,F) in load(R+f+'.blend').items():
        if len(v) and any((v.max(0)>l).all() and (v.min(0)<h).all() for l,h in box.values()):near(n,v,F)
n=list(Q);print('floor/rails overlaps',[len(T[n[0]].overlap(T[m])) for m in n[1:]])
