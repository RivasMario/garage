import bpy,pickle,numpy as np
from mathutils.bvhtree import BVHTree as B
from scipy.spatial import cKDTree as K
N=pickle.load(open('w/all.pkl','rb'));L=pickle.load(open('w/looms.pkl','rb'));W=pickle.load(open('w/wires.pkl','rb'))
print([ (k,v[0].min(0).round(1).tolist(),v[0].max(0).round(1).tolist()) for k,v in N.items() if 'hinge' in k])
v,t=N['trunk_hinges_r'][:2]
# pin: loose pieces
import collections
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
n=len(v);g=coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n));k,lab=cc(g,False)
for i in range(k):q=v[lab==i];print(i,len(q),q.min(0).round(2).tolist(),q.max(0).round(2).tolist())
C,R,_=L['lamp_loom_lid'][0];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
i0=np.linalg.norm(C-(-47,249.5,-1.2),axis=1).argmin();i1=np.linalg.norm(C-(-42.45,256,8),axis=1).argmin();print('slack',s[i1]-s[i0],C[i0],C[i1])
P=np.array((249.6,3.3))
def rot(p,a):
    a=np.radians(a);q=np.array(p,float).copy();y,z=(p[:,1]-P[0]),(p[:,2]-P[1]);q[:,1]=P[0]+y*np.cos(a)-z*np.sin(a);q[:,2]=P[1]+y*np.sin(a)+z*np.cos(a);return q
lidn=[k for k in N if k.startswith(('trunk_lid','high_brake','badge','trunk_emb','rear_spoiler'))]
for a in(0,20,40,60,80):print(a,'dist',np.linalg.norm(rot(C[i1:i1+1],a)-C[i0]).round(2),end=' ');print('hinge arm end',end='')or print()
st=[k for k in N if k not in lidn and not k.startswith(('lock_trunk_l','lock_trunk_p','trunk_hinge','soft','speaker','lock_pillar'))]
V=np.vstack([N[k][0][(np.abs(N[k][0]-(-40,270,5))<(45,60,40)).all(1)] for k in st])
nm=np.concatenate([[k]*int((np.abs(N[k][0]-(-40,270,5))<(45,60,40)).all(1).sum()) for k in st]);T=K(V)
E=C[i1:][::4];r=R.mean(1)[i1:][::4] if R.ndim>1 else R[i1:][::4]
M=[W[k][:2] for k in('lamp_loom_rear','pwr_loom_rear')];mt=K(np.vstack([m[0] for m in M]))
for a in range(0,81,10):
    q=rot(E,a);d,j=T.query(q);g=d-r;b=g.argmin();d2=mt.query(q)[0]-r;print(a,'static',g[b].round(2),nm[j[b]],q[b].round(1),'other loom',d2.min().round(2))
# lid against static looms
lv=np.vstack([N[k][0] for k in lidn if 'lid' in k]);
for a in range(0,81,10):
    d,j=mt.query(rot(lv,a));print(a,'lid to fixed looms',d.min().round(2),rot(lv,a)[d.argmin()].round(1))
