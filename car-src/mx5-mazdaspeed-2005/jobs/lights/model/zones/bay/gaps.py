"""signed gaps: middle line of every wire and loom to the neighbours' surfaces minus its radius"""
import sys;sys.path.insert(0,'/root/pl/z4/f1')
import pickle,numpy as np,json,solve as S
from scipy.spatial import cKDTree
U,O=pickle.load(open('/root/pl/z4/f1/w/solved.pkl','rb'));LM=pickle.load(open('/root/pl/z4/f1/w/looms.pkl','rb'));N=pickle.load(open('/root/pl/z4/f1/w/nb.pkl','rb'))
sk=('abs_harness','wire_');P=np.concatenate([u['Q'] for u in U.values()]);SP,SO,SN=S.surf({k:v for k,v in N.items() if not k.startswith(sk)},P,rad=2.5,step=.12);K=cKDTree(SP);out={}
A=[(n[0],u['Q'],np.full(len(u['Q']),u['r'])) for n,u in U.items() if n[0][0]!='~']+[(f'{n}[{i}]',c,R.max(1)) for n,L in LM.items() for i,(c,R,_) in enumerate(L)]
for n,c,R in A:
    for a,I in enumerate(K.query_ball_point(c,R+.15)):
        if not I:continue
        d=np.linalg.norm(SP[I]-c[a],axis=1)-R[a]
        for o in set(SO[I]):
            g=d[SO[I]==o].min();k=(n,SN[o]);e=min(a,len(c)-1-a)*.25
            if '['not in n and e<1.2:continue
            if k not in out or g<out[k][0]:out[k]=(g,c[a].round(1).tolist())
lim=float(sys.argv[1]) if len(sys.argv)>1 else .1
for k,v in sorted(out.items(),key=lambda q:q[1][0]):
    if v[0]<lim:print(f'{k[0]:28s}{k[1]:28s}{v[0]:6.2f} at {v[1]}')
