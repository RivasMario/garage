"""Shared solver for the wire routers: named places + way of every strand -> lines (each strand its own place in the bundle, no crossing).
Same method as ref/wiring/model/x_wiring_wires.py (pack, slots carried from stretch to stretch, rounding by diffusion, pushing apart), one strand = one unit.
solve(CFG) -> {(wire,i): {...'Q': points}}. CFG keys:
 STR  list of dicts {w:wire, c:color, od, a:END, b:END, way:'N1 N2 ..', exa, exb (straight cm out of the ends), sig}
      END = 'object:key' (from CAV) | ('at',label,point,out) | ('splice',(wire,i),near_point,+1/-1)  (splice only as a; direction along the host's line)
 NODE {name:point}   CAV cavities.json contents merged   NB {name:(verts,tris)}   ROOT [(n1,n2)]   FIX {(n1,n2):{(wire,i):(x,y,z offset)}}
 GHOST [{way, r, name, off}]  places kept free in the bundle   """
import numpy as np,math
from scipy.spatial import cKDTree
from scipy.linalg import solveh_banded
DS=.25;GAP=.03
nrm=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
A_=lambda *p:np.array(p,float)
def pack(r,p0,gap,it=400,fix=None):
    p=np.array(p0,float)+np.random.default_rng(3).normal(size=(len(r),2))*1e-3;r=np.array(r);n=len(r)
    if n==1:return p*0
    for i in range(it):
        p-=p*(.04*(1-i/it))
        if fix is None:p-=(p*r[:,None]**2).sum(0)/(r**2).sum()
        for _ in range(4):
            d=p[:,None]-p[None];L=np.linalg.norm(d,axis=-1)+np.eye(n);o=np.maximum(0,r[:,None]+r[None]+gap-L)*(1-np.eye(n));p+=(d/L[...,None]*o[...,None]).sum(1)*.45
            if fix is not None:p[fix]=0
    return p
def frm(t,ref):
    x=ref-t*ref.dot(t)
    if np.linalg.norm(x)<1e-3:x=np.cross(t,A_(.3,.5,.8))
    x=nrm(x);return x,np.cross(t,x)
def rotto(a,b):
    v=np.cross(a,b);c=float(a@b)
    if c<-.9999:return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def resample(p,ds=DS):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(8,int(round(L[-1]/ds)));s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,p[:,k]) for k in range(3)],1)
def smooth(p,sig,keep):
    """softest line near p (smoothing spline); the first keep[0] and last keep[1] cm stay straight"""
    n=len(p);s=np.arange(n)*DS;L=s[-1];w=np.where((s<=keep[0])|(s>=L-keep[1]),1e6,1.);w[:2]=w[-2:]=1e6;l=(sig/DS)**4;AB=np.zeros((3,n))
    for c in range(1,n-1):
        for i,x in((-1,1.),(0,-2.),(1,1.)):
            for j,y in((-1,1.),(0,-2.),(1,1.)):
                if j>=i:AB[2-(j-i),c+j]+=l*x*y
    AB[2]+=w;return solveh_banded(AB,p*w[:,None])
def tang(p):return nrm(np.gradient(p,axis=0))
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def surf(NB,pts,rad=4.,step=.22):
    """points on the neighbours' surfaces near the wires"""
    K=cKDTree(pts);out=[];own=[];names=list(NB);g=np.random.default_rng(1);lo,hi=pts.min(0)-rad,pts.max(0)+rad
    for q,n in enumerate(names):
        v,t=NB[n];c=v[t];m=((c.max(1)>lo)&(c.min(1)<hi)).all(1);c=c[m]
        if not len(c):continue
        a=np.linalg.norm(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=1)/2;k=np.ceil(a/step**2*1.3).astype(int).clip(1,60000);i=np.repeat(np.arange(len(c)),k);r=g.random((len(i),2));f=r.sum(1)>1;r[f]=1-r[f];p=c[i,0]+(c[i,1]-c[i,0])*r[:,:1]+(c[i,2]-c[i,0])*r[:,1:]
        p=p[(p>lo).all(1)&(p<hi).all(1)]
        if len(p):p=p[K.query(p,distance_upper_bound=rad)[0]<rad]
        if len(p):out.append(p);own.append(np.full(len(p),q))
    return np.concatenate(out),np.concatenate(own),names
def solve(C,IT=300,clear=.2,verbose=True):
    NODE={k:A_(*v) for k,v in C['NODE'].items()};U={};CAV=C['CAV'];cnt={}
    for s in C['STR']:
        i=cnt.get(s['w'],0);cnt[s['w']]=i+1;U[(s['w'],i)]=dict(s,r=s['od']/2,way=s['way'].split())
    for g in C.get('GHOST',[]):U[('~'+g['name'],0)]=dict(g,way=g['way'].split(),w='~'+g['name'],ghost=1,a=None,b=g.get('b'))
    def end(u,e):
        E=u[e]
        if E is None or E[0]=='splice':return None
        if E[0]=='at':return A_(*E[2]),nrm(A_(*E[3]))
        o,k=E.split(':',1);c=CAV[o];return A_(*c['cavities'][k])-.3*nrm(A_(*c['out'])),nrm(A_(*c['out']))
    for u in U.values():u['ea'],u['eb']=end(u,'a'),end(u,'b')
    adj={}
    for n,u in U.items():
        for p,q in zip(u['way'],u['way'][1:]):adj.setdefault(tuple(sorted((p,q))),[]).append(n)
    EF={};SLOT={};todo=set(adj)
    roots=[tuple(sorted(r)) for r in C.get('ROOT',[])]
    while todo:
        r=next((q for q in roots if q in todo),None) or max(todo,key=lambda e:len(adj[e]));Q=[(r,None,None)]
        while Q:
            e,par,nd=Q.pop(0)
            if e not in todo:continue
            todo.discard(e);t=nrm(NODE[e[1]]-NODE[e[0]]);us=adj[e];FX=C.get('FIX',{}).get(e)
            if par is None:x,y=frm(t,A_(0,0,1))
            else:
                tp=nrm(NODE[par[1]]-NODE[par[0]]);s=1 if (par[1]==nd)==(e[0]==nd) else -1;R=rotto(tp*s,t);x,y=frm(t,R@EF[par][0])
            EF[e]=(x,y);p0=[]
            for u in us:
                if FX and u in FX:v=A_(*FX[u]);p0.append([v@x,v@y])
                elif par and u in SLOT[par]:v=R@SLOT[par][u];p0.append([v@x,v@y])
                else:                                      # a strand that joins here: on the side it comes from / goes to
                    wy=U[u]['way'];i,j=wy.index(e[0]),wy.index(e[1]);v=A_(0,0,0)
                    for a,b in((i,j),(j,i)):
                        k=a+(a-b);pt=NODE[wy[k]] if 0<=k<len(wy) else (lambda q:q[0] if q else NODE[wy[a]])(U[u]['ea' if k<0 else 'eb'])
                        d=pt-NODE[wy[a]];v=v+d/max(1,np.linalg.norm(d)/3)
                    p=A_(v@x,v@y);p0.append(p/max(1,np.linalg.norm(p))*(1. if par else .6))
            rr=[U[u]['r'] for u in us];gh=next((i for i,u in enumerate(us) if 'ghost' in U[u]),None);P=pack(rr,p0,GAP,fix=gh if e in roots else None)
            if FX:P=np.array(p0)
            SLOT[e]={u:x*P[i][0]+y*P[i][1] for i,u in enumerate(us)}
            for m in e:
                for f in sorted([f for f in adj if m in f and f in todo],key=lambda f:-len(set(adj[f])&set(us))):Q.append((f,e,m))
    def line(n):
        u=U[n];pts=[];keep=[1.,1.];ea,eb=u.get('exa',1.6),u.get('exb',1.6);wy=u['way']
        if u['a'] is not None and u['a'][0]=='splice':
            _,h,pt,st=u['a'];H=U[h]['C'];i=int(np.linalg.norm(H-A_(*pt),axis=1).argmin());i=min(max(i,8 if st<0 else 0),len(H)-(9 if st>0 else 1));u['spl']=(h,i,st);pts=[H[i],H[i+4*st],H[i+7*st]];keep[0]=1.
        elif u['ea']:m,o=u['ea'];pts=[m,m+o*ea];keep[0]=u.get('ka',min(ea*.75,max(.3,ea-.1)))
        for p in wy[:1] if len(wy)==1 else []:pts.append(NODE[p])
        for p,q in zip(wy,wy[1:]):
            o=SLOT[tuple(sorted((p,q)))][n];a,b=NODE[p]+o,NODE[q]+o;L=np.linalg.norm(b-a);k=min(.3,.7/L);pts+=[a+(b-a)*k,b-(b-a)*k]
        if u['eb']:m,o=u['eb'];pts+=[m+o*eb,m];keep[1]=u.get('kb',min(eb*.75,max(.3,eb-.1)))
        p=resample(np.array(pts));return resample(smooth(p,u.get('sig',C.get('SIG',1.6)),keep))
    for n in sorted(U,key=lambda n:0 if U[n]['a'] is None or U[n]['a'][0]!='splice' else 1 if U[U[n]['a'][1]]['a'][0]!='splice' else 2):U[n]['C']=line(n);U[n]['D']=U[n]['C']*0
    ID=list(U);OW=np.concatenate([np.full(len(U[n]['C']),i) for i,n in enumerate(ID)]);R=np.concatenate([np.full(len(U[n]['C']),U[n]['r']) for n in ID]);SI=np.concatenate([np.arange(len(U[n]['C'])) for n in ID])
    b=0
    for n in ID:N=len(U[n]['C']);U[n]['sl']=slice(b,b+N);b+=N
    ALL=np.concatenate([U[n]['C'] for n in ID]);SP,SO,SN=surf(C['NB'],ALL);
    for hp,hr in C.get('HOLES',[]):m=np.linalg.norm(SP-A_(*hp),axis=1)>hr;SP,SO=SP[m],SO[m]                 # where the harness goes through sheet metal
    KT=cKDTree(SP);W=[]
    for n in ID:
        u=U[n];s=np.arange(len(u['C']))*DS;L=s[-1];wa=np.clip((s-u.get('ka',u.get('exa',1.6)*.7))/1.,0,1) if u['ea'] else s*0+1;wb=np.clip((L-s-u.get('kb',u.get('exb',1.6)*.7))/1.,0,1) if u['eb'] else s*0+1;u['wt']=wa*wb;W.append(u['wt'])
    W=np.concatenate(W);SPQ=[(ID.index(n),ID.index(u['spl'][0])) for n,u in U.items() if 'spl' in u]
    sib={}                                                                # strands spliced close together on one host may touch too
    for it in range(IT):
        P=np.concatenate([U[n]['C']+U[n]['D'] for n in ID]);T=np.concatenate([tang(U[n]['C']+U[n]['D']) for n in ID])
        pr=cKDTree(P).query_pairs(1.3,output_type='ndarray');i,j=pr[:,0],pr[:,1];m=(OW[i]!=OW[j])&(np.linalg.norm(P[i]-P[j],axis=1)<R[i]+R[j]+.15);i,j=i[m],j[m];d=P[i]-P[j];a=(d*T[j]).sum(1);d-=np.clip(a,-DS*.6,DS*.6)[:,None]*T[j];L=np.linalg.norm(d,axis=1);need=R[i]+R[j]+GAP;m=L<need
        for x,y in((i,j),(j,i)):
            for q,h in SPQ:m&=~((OW[x]==q)&(OW[y]==h)&(SI[x]<9))
        i,j,d,L,need=i[m],j[m],d[m],L[m],need[m];push=np.zeros_like(P);c=np.zeros(len(P))
        if len(i):
            wi,wj=W[i]+1e-3,W[j]+1e-3;f=d/np.maximum(L,1e-4)[:,None]*(need-L)[:,None];np.add.at(push,i,f*(wi/(wi+wj))[:,None]);np.add.at(push,j,-f*(wj/(wi+wj))[:,None]);np.add.at(c,i,1);np.add.at(c,j,1);push/=np.maximum(1,c)[:,None]**.6
        if it%3==0:
            cl=clear*np.minimum(1,W*1.);d,k=KT.query(P,distance_upper_bound=2.5,workers=2);ok=np.isfinite(d);g=np.zeros(len(P));g[ok]=np.maximum(0,(R+cl)[ok]-d[ok]);k=np.where(ok,k,0);push+=(P-SP[k])/np.maximum(d,1e-3)[:,None]*(g*.8)[:,None]*np.isfinite(d)[:,None] if len(d) else 0
        push=np.nan_to_num(push)
        for n in ID:
            u=U[n];D=u['D'];w=u['wt'][:,None];D+=push[u['sl']]*1.2*np.minimum(1,w*3)
            for _ in range(3 if it<IT*.6 else 1):D[1:-1]+=.5*((D[2:]+D[:-2])/2-D[1:-1])*np.minimum(1,w)[1:-1]
            D*=np.where(w<1,w*.2+.8,1)
            if 'spl' in u:
                h,i0,st=u['spl'];H=U[h]['C']+U[h]['D'];c8=7;tg=H[i0+st*np.arange(c8)]-u['C'][:c8];wt=ss((c8-np.arange(c8))/3.)[:,None];D[:c8]=tg*wt+D[:c8]*(1-wt)
        if verbose and (it%100==0 or it==IT-1):print('it',it,'worst strand overlap',round(float((need-L).max()-GAP) if len(L) else 0,3),'pairs',len(L),flush=True)
    for n in ID:
        u=U[n];p=u['C']+u['D'];w=u['wt'].copy()
        if 'spl' in u:w*=np.clip((np.arange(len(p))-6)/4,0,1)
        for _ in range(14):
            for f in(.5,-.51):p[1:-1]+=f*w[1:-1,None]*((p[2:]+p[:-2])/2-p[1:-1])
        u['Q']=p
    return U,dict(P=SP,own=SO,names=SN,slot=SLOT,ids=ID)
def bend(p,k=3):
    """smallest bend radius and where"""
    a,b,c=p[:-2*k],p[k:-k],p[2*k:];A=np.linalg.norm(b-a,axis=1);B=np.linalg.norm(c-b,axis=1);D=np.linalg.norm(c-a,axis=1);S=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;r=A*B*D/np.maximum(4*S,1e-9);i=int(r.argmin());return float(r[i]),b[i]
