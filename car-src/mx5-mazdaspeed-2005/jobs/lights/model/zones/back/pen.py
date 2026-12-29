import sys,pickle,numpy as np
from scipy.spatial import cKDTree as K
N=pickle.load(open('w/all.pkl','rb'));W=pickle.load(open('w/wires.pkl','rb'))
def smp(v,t,s=.12):
    o=[v]
    for a,b,c in v[t]:
        k=int(max(np.linalg.norm(b-a),np.linalg.norm(c-a),np.linalg.norm(c-b))/s)+1
        k=min(k,60)
        i,j=np.mgrid[0:k+1,0:k+1];m=i+j<=k;i=i[m]/k;j=j[m]/k;o.append(a+(b-a)*i[:,None]+(c-a)*j[:,None])
    return np.vstack(o)
looms=pickle.load(open('w/looms.pkl','rb'))
for l,n,at in(('lamp_loom_rear','fuel_filler_pipe',(52.7,233.6,-12)),('pwr_loom_rear','body',(-23.9,64.3,-54.3)),('pwr_loom_rear','rear_floor',(-21.8,187.6,-36.2)),('pwr_loom_rear','rear_quarter_inner_right',(-55.9,200.6,-25.2)),('lamp_loom_lid','trunk_hinges_r',(-41.8,256.2,7.6)),('lamp_loom_rear','lamp_tail_sockets',(52.9,295.3,-6.4))):
    if n in N:v,t=N[n][:2]
    else:v,t=[np.array(q) for q in pickle.load(open('w/rear.pkl','rb'))[n][:2]]
    at=np.array(at);c=v[t];m=((c.max(1)>at-6)&(c.min(1)<at+6)).all(1);k=smp(v,t[m]);T=K(k)
    for i,(C,R,_) in enumerate(looms[l]):
        d,j=T.query(C);r=R.mean(1) if R.ndim>1 else R;g=d-r;q=np.linalg.norm(C-at,axis=1)<8
        if q.any():
            b=np.where(q)[0][g[q].argmin()];
            if g[b]<.25:
                print(l,i,n,'gap',g[b].round(2),'at',C[b].round(1),'r',r[b].round(2),'metal',k[j[b]].round(2),'away',((C[b]-k[j[b]])/d[b]).round(2),[C[a].round(1).tolist() for a in np.where(q&(g<.1))[0][::6]][:8])
