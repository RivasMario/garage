"""our joined set (w/all.pkl) against trim, seats, belts, retractors: vertices of ours inside, or edge depth, per place. trim.py [prefixes]"""
import bpy,pickle,sys,numpy as np
from mathutils.bvhtree import BVHTree as B
from mathutils import Vector as V
A=pickle.load(open('w/all.pkl','rb'));N={**{k:v[:2] for k,v in pickle.load(open('r3/w/all.pkl','rb')).items()},**{k:v[:2] for k,v in pickle.load(open('r4/w/nb.pkl','rb')).items()}}
pre=tuple(sys.argv[1].split(',')) if len(sys.argv)>1 else('trim_','belt_','seat')
for n,(v,t) in N.items():
    if not n.startswith(pre) or n in A:continue
    T=B.FromPolygons(v.tolist(),t.tolist());lo,hi=v.min(0),v.max(0)
    for m,(w,s) in A.items():
        if (w.min(0)>hi).any() or (w.max(0)<lo).any():continue
        o=B.FromPolygons(w.tolist(),s.tolist()).overlap(T)
        if not o:continue
        I=np.unique(s[[a for a,_ in o]]);c=w[s[[a for a,_ in o]]].mean(1);pl=[]
        # depth: our vertices behind the surface that are nearest to it, by parity of three rays
        def inside(p):
            k=0
            for d in((.31,.52,.79),(-.7,.2,-.68),(.1,-.9,.4)):
                q=V(p);d=V(d).normalized();c_=0
                while c_<60:
                    h=T.ray_cast(q,d)
                    if h[0] is None:break
                    c_+=1;q=h[0]+d*1e-4
                k+=c_&1
            return k>=2
        near=np.flatnonzero(((w>lo)&(w<hi)).all(1));from_=[]
        from scipy.spatial import cKDTree as K
        near=near[K(c).query(w[near])[0]<1.2]
        dep=[(T.find_nearest(V(w[i]))[3],i) for i in near if inside(w[i])]
        for p in c:
            if not pl or min(np.linalg.norm(p-x) for x in pl)>2:pl.append(p)
        b=max(dep,default=(0,0));print(f'{m:26s}{n:24s} crossings {len(o):4d} deepest {b[0]:.2f}',w[b[1]].round(1).tolist() if dep else '',[x.round(1).tolist() for x in pl][:6])
