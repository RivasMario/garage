"""last fit of the five strands past X-07: moves only them, keeps every other strand. solved_z2.pkl (before) -> solved.pkl, lines.json / wires.json
python3 w/shift5.py; then x_cabin.py, x_back.py"""
import sys,os,pickle,json,shutil,numpy as np;sys.path.insert(0,'/root/pl/r1');import solve as S
from scipy.spatial import cKDTree as K
P='/root/pl/z4/'
for z in('r4','r3'):
    if not os.path.exists(P+z+'/w/solved_z2.pkl'):shutil.copy(P+z+'/w/solved.pkl',P+z+'/w/solved_z2.pkl')
N={k:v[:2] for k,v in pickle.load(open(P+'r4/w/nb.pkl','rb')).items()}
def near(v,lo,hi):return ((v>=lo)&(v<=hi)).all(1).any()
# the neighbours' harness as its owner will shift it within 3 cm of both holes
HP=np.array((68.45,191.05,-24.9));HR=np.array((66.18,203.9,-23.2))
def theirs(v,on,h,ax,c,to):
    v=v.copy();d=np.linalg.norm(v-h,axis=1);w=np.where(d<1.3,1,np.where(d<3,.5+.5*np.cos((d-1.3)/1.7*np.pi),0));v[:,ax]+=w*(to-c)
    along=1 if ax==0 else 0;m=h.copy();m[ax]=to;e=v-m;e[:,along]=0;q=np.linalg.norm(e,axis=1);u=np.where(abs(v[:,along]-h[along])<.5,1,np.clip(1.6-1.2*abs(v[:,along]-h[along]),0,1))*(d<3);v+=e*(np.minimum(1,.6/np.maximum(q,1e-6))-1)[:,None]*u[:,None];return v      # and round, radius .6, in the hole
def mid(names,h,axis,ax):
    p=np.concatenate([N[n][0] for n in names]);q=p[(np.linalg.norm(p-h,axis=1)<1.5)&(abs(p[:,axis]-h[axis])<.5)];return (q[:,ax].min()+q[:,ax].max())/2
c1=mid(['wire_loom_front'],HP,1,0);c2=mid(['wire_loom_rear'],HR,0,2);print('their middle now: x',c1.round(2),'z',c2.round(2))
for n in list(N):
    if n.startswith(('wire_f_rear','wire_loom_front')):N[n]=(theirs(N[n][0],n,HP,0,c1,68.95),N[n][1])
    if n.startswith(('wire_r_','wire_loom_rear')):N[n]=(theirs(N[n][0],n,HR,2,c2,-23.7),N[n][1])
pickle.dump({k:N[k] for k in N if k.startswith(('wire_f_rear','wire_r_','wire_loom_front','wire_loom_rear'))},open(P+'w/theirs.pkl','wb'))
SK=('wire_x07','lamp_','pwr_','belt_','trim_seat')if 0 else('wire_x07','lamp_','pwr_')
NBS={k:v for k,v in N.items() if not k.startswith(SK) and len(v[1])}
F0=[('lamp_stop_f',0),('lamp_turn_rear_f',1),('lamp_turn_rear_f',0),('lamp_plate_feed_f',0),('lamp_tail_f',0)]
B0=[('lamp_stop_r',0),('lamp_turn_rear_right',0),('lamp_turn_rear_left',0),('lamp_plate_feed_r',0),('lamp_tail_r',0)]
def guide(G,q,k):                                    # smooth curve through the nodes, by k (sorting value per node)
    from scipy.interpolate import PchipInterpolator as C
    G=np.array(G,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))];f=C(s,G);t=np.linspace(0,s[-1],int(s[-1]/.05));return f(t)
def fit(Q,R,win,G,pins,plug,IT=2200,pull=.012):
    """Q strands, win: which points may move, G guide of the middle, pins [(middle,axis,offsets)] ; plug: strand end that stays straight"""
    X=[];g=guide(G,0,0);KG=K(g)
    for i,(q,m) in enumerate(zip(Q,win)):
        a,b=np.flatnonzero(m)[[0,-1]];L0=np.linalg.norm(np.diff(q[a-1:b+2],axis=0),axis=1);X.append((a,b))
    Y=[]
    for i,(q,(a,b)) in enumerate(zip(Q,X)):             # start: guide + pinned offset, ends blended into the old line
        nn=int(max(8,np.linalg.norm(np.diff(g,axis=0),axis=1).sum()/.25));t=np.linspace(0,1,nn+2);j=(t*(len(g)-1)).astype(int);y=g[j].copy()
        off=np.zeros_like(y)
        PT=[(0,q[a-1]-g[0])]+sorted((K(g[j]).query(np.array(c))[1],np.array(o[i])) for c,o in pins)+[(len(y)-1,q[b+1]-g[-1])]
        for d in range(3):off[:,d]=np.interp(np.arange(len(y)),[p for p,_ in PT],[o[d] for _,o in PT])
        Y.append(y+off)
    A=np.concatenate(Y);SP,SO,SN=S.surf(NBS,A,rad=2.2,step=.07);T=K(SP);own=np.concatenate([np.full(len(y),i) for i,y in enumerate(Y)]);r=R[own];se=np.concatenate([np.arange(len(y)) for y in Y]);le=np.array([len(y) for y in Y])[own]
    pre=np.array([Q[i][X[i][0]-3:X[i][0]] for i in range(5)]);post=np.array([Q[i][X[i][1]+1:X[i][1]+4] for i in range(5)])
    fix=np.zeros(len(A),bool);tgt=A.copy();fr=se/(le-1);end=np.minimum(se,le-1-se)<3
    pinI=[];
    for c,o in pins:
        for i in range(5):
            I=np.flatnonzero(own==i);pinI.append((I,np.array(c)+o[i]))
    for it in range(IT):
        h=min(1,1.5*(1-it/IT)+.15);D=np.zeros_like(A)
        for i in range(5):
            I=np.flatnonzero(own==i);p=np.r_[pre[i][-3:],A[I][1:-1],post[i][:3]];p=np.r_[pre[i][:3],A[I][1:-1],post[i][:3]]
            l=p[1:-1]-(p[:-2]+p[2:])/2;b=l.copy();b[1:-1]-=(l[:-2]+l[2:])/2;D[I[1:-1]]-=.55*b[2:-2][:len(I)-2] if 0 else .2*b[1+1:1+1+len(I)-2]+.02*l[2:2+len(I)-2]
        d,j=KG.query(A);D+=pull*(g[j]-A)*np.clip((d-.3)/np.maximum(d,1e-6),0,1)[:,None]*(~end)[:,None]*np.clip(np.minimum(se,le-1-se)/12,0,1)[:,None]
        A=A+D
        if it>IT-12:continue                             # the last rounds only smooth
        for k_ in range(2):
            pr=K(A).query_pairs(.36,output_type='ndarray');m=own[pr[:,0]]!=own[pr[:,1]];a,b=pr[m].T;v=A[a]-A[b];q=np.linalg.norm(v,axis=1);w=np.maximum(0,r[a]+r[b]+.012-q);v=v/np.maximum(q,1e-6)[:,None]*(w*.25)[:,None];np.add.at(A,a,v);np.add.at(A,b,-v)
            e,j=T.query(A,k=6);w=np.maximum(0,(r+GAP)[:,None]-e);v=(A[:,None]-SP[j])/np.maximum(e,1e-6)[...,None]*w[...,None];n=(w>0).sum(1);A+=v.sum(1)/np.maximum(n,1)[:,None]*.6
        for I,c in pinI:
            k=np.linalg.norm(A[I]-c,axis=1).argmin();v=c-A[I[k]]
            for u in range(-6,7):
                if 0<=k+u<len(I):A[I[k+u]]+=v*.35*(1-abs(u)/7)
        for i in range(5):
            I=np.flatnonzero(own==i);A[I[0]]=Q[i][X[i][0]-1];A[I[-1]]=Q[i][X[i][1]+1]
            if it%50==49:A[I]=S.resample(A[I]) if 0 else np.c_[tuple(np.interp(np.linspace(0,1,len(I)),(lambda s:s/s[-1])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A[I],axis=0),axis=1))]),A[I][:,x]) for x in range(3))]
    e,j=T.query(A);bad=e-r;o=[]
    for n in np.unique(SO[j]):
        m=SO[j]==n;k=np.flatnonzero(m)[bad[m].argmin()];print('  nearest',SN[n],bad[k].round(3),A[k].round(2),'strand',own[k])
    for i in range(5):o.append(np.r_[Q[i][:X[i][0]-1],A[own==i],Q[i][X[i][1]+2:]]);print('  bend',S.bend(A[own==i]))
    return o
GAP=.12
def ringoff(order,r,ax,sgn=1,ph=0):                  # five round the middle; order: strand index per place
    o=np.zeros((5,3));rr=.28
    for p,i in enumerate(order):
        a=ph+p*2*np.pi/5;u=rr*np.cos(a);w=rr*np.sin(a);o[i][(1,0)[ax] if ax==0 else 0]=u;o[i][2]=w
    return o
U,OU=pickle.load(open(P+'r4/w/solved_z2.pkl','rb'));V,OV=pickle.load(open(P+'r3/w/solved_z2.pkl','rb'))
# ---- front: sill lane, corner, pillar hole
R=np.array([U[n]['r'] for n in F0]);Q=[];PL={0:198,1:270,2:342,4:54,3:126}   # sill: round bundle, middle (63.82, -46.85)
for i_,n in enumerate(F0):
    q=U[n]['Q'].copy();t=np.clip((q[:,1]-85)/7,0,1)*(q[:,2]<-44)*(q[:,1]<180);t=t*t*(3-2*t);a_=np.radians(PL[i_]);q[:,0]+=(63.82+.265*np.cos(a_)-q[:,0])*t*(q[:,1]<169);q[:,2]+=(-46.85+.265*np.sin(a_)-q[:,2])*t*(q[:,1]<169);Q.append(q)
win=[(q[:,1]>167.5)&(q[:,1]<194.45)&(np.arange(len(q))<len(q)-3) for q in Q]
m0=np.mean([q[np.flatnonzero(w)[0]-1] for q,w in zip(Q,win)],0);m1=np.mean([q[np.flatnonzero(w)[-1]+1] for q,w in zip(Q,win)],0);print('front',m0.round(2),m1.round(2))
GF=[m0,(64.03,170,-46.8),(64.4,171.6,-46.66),(64.8,173,-46.2),(65.1,174.4,-45.35),(65.35,176,-43.85),(65.7,178.5,-40.8),(66.25,182.5,-35.7),(66.75,187,-29.9),(67.2,189.,-27.),(67.47,190.1,-25.55),(67.7,191.05,-24.9),(67.95,191.9,-24.45),(68.3,192.9,-23.5),m1]
import itertools
q0=np.array([q[abs(q[:,1]-188.)[:].argmin()] for q in Q]);q0=q0-q0.mean(0);tx=np.array([.33,-.33,-.2,.2,0])
pf=ringoff([0,1,2,4,3],R,1,ph=np.radians(195))
nf=fit(Q,R,win,GF,[((67.73,191.05,-24.88),pf)],1)
for n,q in zip(F0,nf):U[n]['Q']=q
# ---- back: X-07, hole below the retractor
R=np.array([V[n]['r'] for n in B0]);Q=[V[n]['Q'].copy() for n in B0]
win=[(np.arange(len(q))>3)&(np.cumsum(np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)])<17) for q in Q]
for q,w in zip(Q,win):print('  back ends',q[4].round(2),q[np.flatnonzero(w)[-1]+1].round(2))
m0=np.mean([q[np.flatnonzero(w)[0]-1] for q,w in zip(Q,win)],0);m1=np.mean([q[np.flatnonzero(w)[-1]+1] for q,w in zip(Q,win)],0)
GB=[m0,(69.1,201.7,-22.95),(69.3,203.0,-22.95),(68.7,204.1,-22.6),(67.5,204.3,-22.4),(66.18,203.9,-22.45),(65.1,204.4,-22.5),(64.3,206.,-22.6),(63.3,208.6,-23.1),m1]
q0=np.array([q[np.linalg.norm(q-(63.3,208.6,-23.1),axis=1).argmin()] for q in Q]);q0=q0-q0.mean(0);ty=np.array([.3,-.3,-.15,.15,0]);import itertools   # places in the hole: as they come from X-07 and as they go on
pb=min((ringoff(o,R,0,ph=np.radians(h)) for o in itertools.permutations(range(5)) for h in range(0,72,12)),key=lambda o:((o[:,1]-ty)**2).sum()+.7*((o[:,1]-q0[:,0])**2+(o[:,2]-q0[:,2])**2).sum())
nb=fit(Q,R,win,GB,[((66.18,203.9,-22.45),pb)],0,pull=.03)
for n,q in zip(B0,nb):V[n]['Q']=q
pickle.dump((U,OU),open(P+'r4/w/solved.pkl','wb'));pickle.dump((V,OV),open(P+'r3/w/solved.pkl','wb'))
rd=lambda p:[[round(float(x),3) for x in q] for q in p]
L=json.load(open(P+'r4/lines.json'));W=json.load(open(P+'r3/w/wires.json'))
for n in F0:L['wires'][n[0]][n[1]]['pts']=rd(U[n]['Q'])
for n in B0:W[n[0]][n[1]]['pts']=rd(V[n]['Q'])
json.dump(L,open(P+'r4/lines.json','w'));json.dump(W,open(P+'r3/w/wires.json','w'))
def cross(D,ns,c,ax):
    for n in ns:
        q=D[n]['Q'];o=[]
        for i in np.flatnonzero((q[1:,ax]-c[ax])*(q[:-1,ax]-c[ax])<=0):
            f=(c[ax]-q[i,ax])/(q[i+1,ax]-q[i,ax]);p=q[i]+f*(q[i+1]-q[i])
            if np.linalg.norm(p-c)<3:o.append((p.round(2).tolist(),round(float(np.linalg.norm(p-c)+D[n]['r']),2)))
        print(n,o)
cross(U,F0,HP,1);cross(V,B0,HR,0)
