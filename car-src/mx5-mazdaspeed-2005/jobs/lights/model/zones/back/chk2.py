import sys;sys.path.insert(0,'/root/pl/z4/r3')
import bpy,pickle,json,numpy as np,collections
from mathutils.bvhtree import BVHTree as B
from scipy.spatial import cKDTree as K
P='/root/pl/z4/r3/';N=pickle.load(open(P+'w/all.pkl','rb'));M={}
for f in('battery','rear','wires'):M.update({n:(np.array(q[0]),np.array(q[1])) for n,q in pickle.load(open(P+f'w/{f}.pkl','rb')).items()})
tb=lambda v,t:B.FromPolygons(v.tolist(),t.tolist(),epsilon=0)
T={n:tb(*q) for n,q in M.items()};L={n:(v,t) for n,(v,t,_) in N.items() if len(t)}
skip=('speaker_deck','lock_trunk_panel','lock_trunk_lid','lock_pillar')
def ov(A,tree,v,t,lo,hi):
    c=v[t];m=((c.max(1)>=lo)&(c.min(1)<=hi)).all(1)
    if not m.any():return
    s=t[m];o=tree.overlap(tb(v,s));return (len(o),v[s[[b for a,b in o]]].mean((0,1)).round(1).tolist()) if o else None
print('PART/NEIGHBOUR')
for n,(v,t) in M.items():
    r=[]
    for k,(a,b) in L.items():
        if k.startswith(skip):continue
        x=ov(None,T[n],a,b,v.min(0),v.max(0))
        if x:r.append((k,)+x)
    if r:print(n,r)
print('MINE/MINE')
ks=list(M)
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        if 'loom' in a+b and ('lamp_' in a+b) and not('sock' in a+b or 'plug' in a+b or 'batt' in a+b or a.count('loom')+b.count('loom')==4):pass
        o=T[a].overlap(T[b])
        if o and not (('loom' in a)!=('loom' in b) and False):print(' ',a,b,len(o),M[a][0][M[a][1][[x for x,_ in o]]].mean((0,1)).round(1).tolist())
