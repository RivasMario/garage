"""centre lines of the register against the finished solids: how deep each line cuts into a solid away from its ends, and how far each end is from any solid"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from mathutils.bvhtree import BVHTree
os_=load([]);T={};B={}
for o in os_:B[o.name]=[(min(c),max(c)) for c in zip(*[v.co for v in o.data.vertices])];T[o.name]=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
DR=[U((.93,.31,.21)),U((-.25,.95,.17)),U((.13,-.29,.95)),U((-.61,-.55,-.57)),U((.4,-.8,-.44))]
def inside(t,q):
    v=0
    for d in DR:
        k=0;c=q
        for _ in range(60):
            h=t.ray_cast(c,d)[0]
            if h is None:break
            k+=1;c=h+d*1e-3
        v+=k&1
    return v>=3
owner=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else None
for i,l in REG.items():
    if owner and l['owner'] not in owner:continue
    p=spline(path(i),.4);r=l['od']/2;L=[0]
    for a,b in zip(p,p[1:]):L.append(L[-1]+(b-a).length)
    hit={};near={n:t for n,t in T.items() if all(min(q[k] for q in p)-r-1<B[n][k][1] and max(q[k] for q in p)+r+1>B[n][k][0] for k in range(3))}
    for q,s in zip(p,L):
        if min(s,L[-1]-s)<max(2.0,l['od']*.8):continue
        for n,t in near.items():
            c,no,_,d=t.find_nearest(q,r+3)
            if c is None:continue
            g=-d-r if (q-c).dot(no)<0 and inside(t,q) else d-r
            if g<.03 and g<hit.get(n,(9,))[0]:hit[n]=(round(g,2),[round(x,1) for x in q])
    e=[]
    for q in(p[0],p[-1]):
        b=min(((t.find_nearest(q)[3],n) for n,t in T.items()));e.append(f'{b[1]} {b[0]:.1f}')
    print(('HIT ' if hit else 'ok  ')+l['owner'],i,'| ends:',' / '.join(e),'|',hit or '')
