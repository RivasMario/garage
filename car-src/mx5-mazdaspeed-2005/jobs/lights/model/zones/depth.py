"""how deep our wires and looms sit in every neighbour: radius minus distance of the middle line to the surface. python3 w/depth.py cabin|back [limit]"""
import sys,pickle,numpy as np;sys.path.insert(0,'/root/pl/r1');import solve as S
from scipy.spatial import cKDTree as K
z=sys.argv[1];lim=float(sys.argv[2]) if len(sys.argv)>2 else 0.;D='/root/pl/z4/'+('r4' if z=='cabin' else 'r3')+'/w/'
N={k:v[:2] for k,v in pickle.load(open('/root/pl/z4/r3/w/all.pkl','rb')).items() if not k.startswith(('lock_pillar','speaker_deck','lock_trunk_l','lock_trunk_p','rear_bumper'))}
if z=='cabin':N={**{k:v[:2] for k,v in pickle.load(open(D+'nb.pkl','rb')).items() if k!='pedal_harness'},**N}
U,_=pickle.load(open(D+'solved.pkl','rb'));T=[('  '+n[0]+f'#{n[1]}',u['Q'],np.full(len(u['Q']),u['r']+.0)) for n,u in U.items() if n[0][0]!='~']
for n,L in pickle.load(open(D+'looms.pkl','rb')).items():T+=[(f'{n} {i}',np.asarray(c),np.asarray(R).mean(1) if np.ndim(R)>1 else np.asarray(R)) for i,(c,R,_) in enumerate(L)]
P=np.concatenate([t[1] for t in T]);SP,SO,SN=S.surf(N,P,rad=1.4,step=.09);out={}
for n,c,r in T:
    I=K(SP).query_ball_point(c[2:-2],r[2:-2]-lim) if 0 else None
    kt=globals().setdefault('KT',K(SP));I=kt.query_ball_point(c,np.maximum(r-lim,.01))
    e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];e=np.minimum(e,e[-1]-e)
    for a,l in enumerate(I):
        if not l or (n[0]==' ' and e[a]<1.2):continue
        l=np.array(l);d=r[a]-np.linalg.norm(SP[l]-c[a],axis=1);o=SO[l]
        for k in np.unique(o):
            v=d[o==k].max();q=(n,SN[k]);x=out.setdefault(q,[v,c[a],c[a],c[a]]);x[2]=np.minimum(x[2],c[a]);x[3]=np.maximum(x[3],c[a])
            if v>x[0]:x[0]=v;x[1]=c[a]
for q,(v,p,lo,hi) in sorted(out.items(),key=lambda q:-q[1][0]):print(f'{q[0]:30s}{q[1]:28s}{v:5.2f}',p.round(1).tolist(),'range',lo.round(1).tolist(),hi.round(1).tolist())
