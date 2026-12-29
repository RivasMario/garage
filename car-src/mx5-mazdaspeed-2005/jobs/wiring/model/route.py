"""shortest clear way between two points: A* on a 0.5 cm grid, clearance from obs.pkl"""
import pickle,numpy as np,heapq,sys
from scipy.spatial import cKDTree
P,N,names=pickle.load(open('/root/w/obs.pkl','rb'))
a,b=np.array([45.7,79,-29.]),np.array([57.4,62,-14.]);t=np.linspace(0,1,60)[:,None];L=a+(b-a)*t
G=.5
def field(lo,hi,skip=()):
    m=~np.isin(N,[i for i,n in enumerate(names) if any(k in n for k in skip)]);K=cKDTree(P[m]);ax=[np.arange(l,h+.01,G) for l,h in zip(lo,hi)]
    g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d=K.query(g.reshape(-1,3),distance_upper_bound=3,workers=4)[0].reshape(g.shape[:3]);d=np.minimum(d,3);c=cKDTree(L).query(g.reshape(-1,3))[0].reshape(g.shape[:3]);return g,d,c
def go(p,q,r,F,lo,cone=3.5):
    g,d,c=F;s=tuple(np.round((np.array(p)-lo)/G).astype(int));e=tuple(np.round((np.array(q)-lo)/G).astype(int));S=d.shape
    cost=1+6*np.clip(1-(d-r-.15)/.8,0,1)**2+np.where(c<cone,3,0);cost=np.where(d<r+.12,200,cost)
    D={s:0};pr={};H=[(0,s)];nb=[(i,j,k) for i in(-1,0,1) for j in(-1,0,1) for k in(-1,0,1) if (i,j,k)!=(0,0,0)]
    while H:
        f,u=heapq.heappop(H)
        if u==e:break
        if f>D[u]+np.linalg.norm(np.subtract(u,e))+1e-6:continue
        for v in nb:
            w=(u[0]+v[0],u[1]+v[1],u[2]+v[2])
            if min(w)<0 or w[0]>=S[0] or w[1]>=S[1] or w[2]>=S[2]:continue
            k=D[u]+cost[w]*(v[0]**2+v[1]**2+v[2]**2)**.5
            if k<D.get(w,1e9):D[w]=k;pr[w]=u;heapq.heappush(H,(k+np.linalg.norm(np.subtract(w,e)),w))
    o=[e]
    while o[-1]!=s:o.append(pr[o[-1]])
    o=o[::-1];X=np.array([g[i] for i in o]);C=np.array([d[i] for i in o]);return X,C
if __name__=='__main__':
    lo=np.array([20,57,-50.]);hi=np.array([72,85,-3.]);F=field(lo,hi,skip=('wire_fuse','lock_module_plug') )
    jobs={'x05f-over':((49,75,-9),(57,64.5,-5.5),.95),'over-J':((44.5,61.5,-7.5),(64.5,66.5,-12),1.0),'J-fb':((64.5,66.5,-12),(60,67,-25),.8),'J-h2':((64.5,66.5,-12),(66,69,-42),.7),'h2-s0':((66,69,-42),(63.5,84,-48),.7),'J-e':((64.5,66.5,-12),(66.5,61.5,-15.5),.6),
     'relay-x05i':((49,75,-20),(40,75,-9),.5),'relay-d0':((49,75,-20),(33,69.5,-10.5),.5),'relay-gnd':((48.4,75.5,-20),(44.5,71.6,-7.5),.2),'plug-gl':((50,60,-16),(44.5,61,-7.5),.5),'x05i-d0':((40,75,-9),(33,69.5,-10.5),.8),'relay-back':((48.5,80,-17),(33,69.5,-10.5),.5)}
    from concurrent.futures import ProcessPoolExecutor as E
    import multiprocessing as mp
    with E(4,mp_context=mp.get_context('fork')) as ex:
        f={k:ex.submit(go,*j,F,lo) for k,j in jobs.items()}
        for k in jobs:
            X,C=f[k].result();i=[0];
            while i[-1]<len(X)-1:                                 # few points
                j=len(X)-1
                while j>i[-1]+1:
                    seg=X[i[-1]]+(X[j]-X[i[-1]])*np.linspace(0,1,j-i[-1]+1)[:,None]
                    if np.linalg.norm(seg-X[i[-1]:j+1],axis=1).max()<.6:break
                    j-=1
                i.append(j)
            print(k,'len',round(float(np.linalg.norm(np.diff(X,axis=0),axis=1).sum()),1),'min clear',C.min().round(2),'at',X[C.argmin()].tolist(),'|',[(X[q].tolist(),round(float(C[q]),1)) for q in i])
