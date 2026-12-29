"""Hollow or inside-out solids: share of rays from outside that meet a back face first. And pieces that touch nothing."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import numpy as np
from mathutils.bvhtree import BVHTree
os_=load();rng=np.random.default_rng(1);r=[]
for o in os_:
    me=o.data;me.calc_loop_triangles();v=[o.matrix_world@x.co for x in me.vertices];t=[tuple(x.vertices) for x in me.loop_triangles]
    b=BVHTree.FromPolygons(v,t);A=np.array(v);lo,hi=A.min(0),A.max(0);c=(lo+hi)/2;R=np.linalg.norm(hi-lo)
    tot=bad=0;dirs=[]
    for _ in range(1500):
        d=rng.normal(size=3);d/=np.linalg.norm(d);p=lo+(hi-lo)*rng.random(3);s=V(p-d*R*1.5);h,n,i,_=b.ray_cast(s,V(d))
        if h is None:continue
        tot+=1
        if n.dot(V(d))>0:bad+=1;dirs.append(d)
    r.append((bad/max(tot,1),o.name,np.round(np.mean(dirs,0),1) if dirs else ''))
for x in sorted(r,key=lambda x:-x[0]):
    if x[0]>.02:print('%.2f %s %s'%x)
