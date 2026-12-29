"""Closed soft top seen from outside: cloth with hems, seams and stitches, rear window, rain rail with set plates and nuts, beltline covers.
DROP lowers the middle of the roof (cm) without touching the edges: 0 = the profile of BRIEF.md; the photos p7, p8, p3, main and p12 ask for about 3.5, together with the windshield header."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_stop/model']
from base import *
import csg,shell_build as shell,json,os
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator,RectBivariateSpline
from scipy.ndimage import gaussian_filter1d
from mathutils.geometry import delaunay_2d_cdt
DROP=float(os.environ.get('DROP',0));OUT=os.environ.get('OUT','/tmp/w/s2/stop')
mat('fabric',(26,27,29),.92,0);mat('trim',(24,25,27),.55,0)
MATS.pop('glass',None);_g=bpy.data.materials.get('glass')
if _g:bpy.data.materials.remove(_g)
mat('glass',(170,190,188),.04,0,alpha=.28,coat=1)
A=np.array;unit=lambda a:a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def res(p,t,k=3):
    "curve through p at fractions t of its length"
    p=A(p,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];f=CubicSpline(s,p);q=f(np.linspace(0,s[-1],600));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    return np.stack([np.interp(np.asarray(t)*l[-1],l,q[:,i]) for i in range(3)],-1)
smooth=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# ------------------------------------------------------------------ the cloth: rows from the middle (v 0) to the side edge (v 1)
VS=.55                                                          # column of the long seams
tb=shell.C['topbase'][::-1].copy();tn=np.gradient(tb,axis=0);tn=unit(np.stack([-tn[:,1],tn[:,0],0*tn[:,0]],-1));tn*=np.sign(tn[:,1:2]+tn[:,:1]);tn[0]=(0,1,0)   # outward, flat
GAP=.35
ROW=[[(0,133.4,47.1),(16,133.6,46.3),(31,134.05,44.25),(45,135.0,41.35),(52.6,135.2,39.2),(56.4,135.1,37.4),(58.2,135.0,35.7)],
     [(0,142.9,48.6),(16,143,48.25),(32,143.6,47.0),(46,144.6,44.2),(53.3,145.5,41.4),(57.2,146.2,39.2),(58.9,146.8,36.9)],
     [(0,167.3,50.1),(16,167.2,49.7),(32,166.8,48.4),(47,165.8,45.3),(53.6,165.4,42.6),(57.8,165.2,40.4),(59.6,165,37.8)],
     [(0,195,48.9),(16,194.8,48.5),(32,193.6,47.2),(47,190.4,44.2),(53.3,187.8,41.6),(57.3,185.8,39.0),(59.1,184,35.8)],
     [(0,208.9,45.9),(16,208.8,45.5),(32,207.8,44.1),(47.4,203.8,40.7),(54,198.9,38.2),(57.9,194.2,36.0),(59.6,188.5,32.8)]]
XS=[46,46.5,47,47,47.4]
def row(p,xs,v):
    q=res(p,np.linspace(0,1,1500));i=np.argmin(abs(q[:,0]-xs));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];s=np.where(v<=VS,np.interp(np.minimum(v,VS)/VS*q[i,0],q[:i+1,0],l[:i+1]),l[i]+(np.clip(v,VS,1)-VS)/(1-VS)*(l[-1]-l[i]))
    return np.stack([np.interp(s,l,q[:,k]) for k in range(3)],-1)
V_=np.linspace(0,1,241)
# columns are smoothed where the two pitches meet at the seam
def warp(v):return v
crown=lambda x:1-smooth(np.abs(x)/62.)
R=[row(p,x,V_) for p,x in zip(ROW,XS)]
base=tb-tn*GAP;base[0,0]=0;base[:,2]+=.05
j=np.argmin(abs(base[:,0]-51.5));RB=row(base,51.5,V_)
for r in R:r[:,2]-=DROP*crown(r[:,0])
MID=A([(208.9,45.9),(213.9,41.2),(222.9,34.4),(236.2,26.4),(247.8,17.3),(base[0,1],base[0,2])])     # middle profile behind the last bow
EDGE=A([(59.6,188.5,32.8),(62.4,189.3,26.8),(65.3,189.3,20.2),(68.8,189.1,14.2),(71.8,189.1,10.0),(RB[-1,0],RB[-1,1],RB[-1,2])])
mt=(MID[:,0]-208.9)/(MID[-1,0]-208.9);fm=PchipInterpolator(mt,MID);el=np.r_[0,np.cumsum(np.linalg.norm(np.diff(EDGE,axis=0),axis=1))];fe=CubicSpline(el/el[-1],EDGE)
def rear_rows(w):
    w=np.asarray(w,float)[:,None];L=(1-w)[...,None]*R[4]+w[...,None]*RB;d0=np.zeros((len(w),1,3));m=fm(w[:,0]);m0=fm(0.);m1=fm(1.);d0[:,0,1]=m[:,0]-((1-w[:,0])*m0[0]+w[:,0]*m1[0]);d0[:,0,2]=m[:,1]-((1-w[:,0])*m0[1]+w[:,0]*m1[1])
    d1=(fe(w[:,0])-L[:,-1])[:,None];a=(1-smooth(V_/.8))[None,:,None];b=(np.clip((V_-.45)/.55,0,1)**2.2)[None,:,None];return L+.75*d0*a+d1*b      # the measured line is the outline of the cloth, a quarter of its waviness is taken out
# along the car: straight cloth between the bows with a little slack, bows rounded
LEN=[0]
for a,b in zip(R,R[1:]):LEN.append(LEN[-1]+np.linalg.norm(b[0]-a[0]))
UB=LEN[-1];UR=52.6;UM=UB+UR;SAG=[.08,.5,.55,.22];N_=1400;U_=np.linspace(0,UM,N_);G=np.zeros((N_,241,3))
nr=[unit(np.cross(np.gradient(r,axis=0),r*0+A([0,1.,0]))) for r in R]
for r in nr:r*=np.sign(r[:,2:3]+1e-9)
for i in range(4):
    m=(U_>=LEN[i])&(U_<LEN[i+1]+1e-9);t=((U_[m]-LEN[i])/(LEN[i+1]-LEN[i]))[:,None,None];G[m]=(1-t)*R[i]+t*R[i+1]-SAG[i]*4*t*(1-t)*(1-(V_**4)[None,:,None])*(nr[i]+nr[i+1])/2
m=U_>=UB;G[m]=rear_rows((U_[m]-UB)/UR)
sg=1.15/(UM/N_);k=int(sg*4);pad=np.concatenate([2*G[:1]-G[k:0:-1],G,2*G[-1:]-G[-2:-k-2:-1]]);G=gaussian_filter1d(pad,sg,axis=0)[k:-k]
G=np.concatenate([(G*[-1,1,1])[:,40:0:-1],G],1);V2=np.r_[-V_[40:0:-1],V_]
G[:,40+np.arange(1,241)]=gaussian_filter1d(np.concatenate([G,2*G[:,-1:]-G[:,-2:-22:-1]],1),5,axis=1)[:,41:281]   # no kink across the seam column
G[:,40,0]=0;G[:,281-1]=G[:,280]
SP=[RectBivariateSpline(U_,V2,G[...,i],kx=3,ky=3) for i in range(3)]
def S(u,v):return np.stack([s.ev(u,v) for s in SP],-1)
def dS(u,v):return np.stack([s.ev(u,v,dx=1) for s in SP],-1),np.stack([s.ev(u,v,dy=1) for s in SP],-1)
def Nn(u,v):a,b=dS(u,v);return unit(np.cross(b,a)*-1.) if False else unit(np.cross(b,a))*NS
NS=1.;NS=np.sign(Nn(A(30.),A(.2))[2])
def push(u,v,d):
    "moves the parameters by the vector d (cm) lying in the cloth"
    a,b=dS(u,v);aa=(a*a).sum(-1);bb=(b*b).sum(-1);ab=(a*b).sum(-1);p=(a*d).sum(-1);q=(b*d).sum(-1);D=aa*bb-ab*ab;return u+(p*bb-q*ab)/D,v+(q*aa-p*ab)/D
def xv(x,u):
    "column at |x| on row u, in front of the long seam"
    x=np.asarray(x,float);u=np.broadcast_to(u,x.shape);lo=np.zeros(x.shape);hi=np.full(x.shape,.62)
    for _ in range(30):m=(lo+hi)/2;g=S(u,m)[...,0]>x;hi=np.where(g,m,hi);lo=np.where(g,lo,m)
    return (lo+hi)/2
# ------------------------------------------------------------------ mesh collector
class Part:
    def __init__(s):s.v=[];s.f=[];s.n=[];s.m=[];s.k=0
    def add(s,v,f,n,m):
        "v points, f triangles, n normal of every corner"
        v=A(v,float);f=A(f,int);s.v.append(v);s.f.append(f+s.k);s.n.append(A(n,float));s.m+=[m]*len(f);s.k+=len(v)
    def auto(s,v,f,m,ang=40,fix=None):
        "corner normals by crease angle; fix = {vertex: normal}"
        v=A(v,float);f=A([t for q in f for t in ((q,) if len(q)==3 else [(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)])]);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(c,axis=1)>1e-9;f=f[ok];c=c[ok];u=unit(c);at={}
        key=np.round(v,4);_,w=np.unique(key,axis=0,return_inverse=True);w=w.reshape(-1);W=w[f]
        for i,t in enumerate(W):
            for a in t:at.setdefault(a,[]).append(i)
        n=np.zeros((len(f),3,3));co=math.cos(math.radians(ang))
        for i,t in enumerate(W):
            for a in range(3):
                l=at[t[a]];n[i,a]=c[[j for j in l if u[j]@u[i]>co]].sum(0)
        n=unit(n)
        if fix:
            for i,t in enumerate(f):
                for a in range(3):
                    if t[a] in fix and fix[t[a]]@n[i,a]>.6:n[i,a]=fix[t[a]]
        s.add(v,f,n,m)
    def mirror(s):
        for v,f,n in list(zip(s.v,s.f,s.n)):
            b=s.k;f0=f.min();s.v.append(v*[-1,1,1]);s.f.append((f-f0*0)[:,::-1]);s.n.append(n[:,::-1]*[-1,1,1])
        h=len(s.v)//2;s.f[h:]=[f+s.k for f in s.f[h:]];s.m=s.m*2;s.k*=2
    def build(s,name,tol=1e-3):
        v=np.vstack(s.v);f=np.vstack(s.f);n=np.vstack(s.n);m=A([list(dict.fromkeys(s.m)).index(x) for x in s.m]);ms=list(dict.fromkeys(s.m));v[abs(v[:,0])<2e-3,0]=0
        from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        q=cKDTree(v).query_pairs(tol,output_type='ndarray');kn,w=connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(v),)*2),False) if len(q) else (len(v),np.arange(len(v)))
        X=np.zeros((kn,3));np.add.at(X,w,v);X/=np.bincount(w)[:,None];f=w[f];ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f,n,m=f[ok],n[ok],m[ok]
        _,i=np.unique(np.sort(f,1),axis=0,return_index=True);i.sort();f,n,m=f[i],n[i],m[i];us=np.zeros(kn,bool);us[f]=1;f=(np.cumsum(us)-1)[f];X=X[us]
        gn=unit(np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]));bad=((gn*n.mean(1)).sum(1)<0).sum()
        me=bpy.data.meshes.new(name);me.from_pydata(X.tolist(),[],f.tolist());[me.materials.append(MATS[x]) for x in ms];me.polygons.foreach_set('material_index',m.astype('i'));me.polygons.foreach_set('use_smooth',[True]*len(f));E={}
        for i,t in enumerate(f):
            for a in range(3):E.setdefault(tuple(sorted((t[a],t[(a+1)%3]))),[]).append(i)
        sh=[]
        for e in me.edges:
            l=E[tuple(sorted(e.vertices))];q=len(l)!=2
            if not q:
                for x in e.vertices:q|=n[l[0]][list(f[l[0]]).index(x)]@n[l[1]][list(f[l[1]]).index(x)]<.9994
            sh.append(bool(q))
        me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',sh);uv=me.uv_layers.new(name='UVMap')
        for q in me.polygons:
            ax=max(range(3),key=lambda i:abs(q.normal[i]))
            for l in q.loop_indices:c=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(c[(ax+1)%3]*.15,c[(ax+2)%3]*.15)
        me.normals_split_custom_set(n.reshape(-1,3).tolist());assert not me.validate(),name+' repaired'
        o=bpy.data.objects.new(name,me);lib.col.objects.link(o);op=[k for k,l in E.items() if len(l)!=2];print(f'{name:22s} tris {len(f):6d}  turned faces {bad}  open edges {len(op)}',X[[a for a,b in op[:4]]].round(1).tolist(),X.min(0).round(1).tolist(),X.max(0).round(1).tolist());return o
def cdt(pts,edges,keep):
    "constrained triangulation of 2d points; keep(centres) says which triangles stay"
    r=delaunay_2d_cdt([V(p) for p in pts],edges,[],0,1e-7);q=A([tuple(p) for p in r[0]]);t=A([x for x in r[2] if len(x)==3]);c=q[t].mean(1);t=t[keep(c)];d=q[t];e=d[:,1]-d[:,0];g=d[:,2]-d[:,0];a=e[:,0]*g[:,1]-e[:,1]*g[:,0];t[a<0]=t[a<0][:,::-1];return q,t
def inside(P,q):
    x,y=q[:,0],q[:,1];r=np.zeros(len(q),bool)
    for a,b in zip(P,np.roll(P,-1,0)):
        c=(a[1]>y)!=(b[1]>y)
        with np.errstate(all='ignore'):r^=c&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return r
def dist(P,q,closed=True):
    d=np.full(len(q),1e9)
    for a,b in zip(P if closed else P[:-1],np.roll(P,-1,0) if closed else P[1:]):e=b-a;t=np.clip((q-a)@e/(e@e+1e-12),0,1);d=np.minimum(d,np.linalg.norm(q-a-t[:,None]*e,axis=1))
    return d
def sweep(P,n,path,O,N_,prof,m,closed=False,cap=True,ang=40):
    "profile (along O, along N) carried along a path"
    k=len(prof);pr=A(prof,float);v=(path[:,None]+O[:,None]*pr[None,:,:1]+N_[:,None]*pr[None,:,1:]).reshape(-1,3);L=len(path);f=[]
    for i in range(L if closed else L-1):
        for j in range(k):a=i*k+j;b=i*k+(j+1)%k;c=((i+1)%L)*k+(j+1)%k;d=((i+1)%L)*k+j;f.append((a,b,c,d))
    if cap and not closed:
        q,t=cdt(pr,[(i,(i+1)%k) for i in range(k)],lambda c:inside(pr,c));f+=[tuple(x) for x in t]+[tuple(int(y)+(L-1)*k for y in x[::-1]) for x in t]
    g=[(t[0],t[i],t[i+1]) for t in f for i in range(1,len(t)-1)];g=A(g);vol=(np.cross(v[g[:,1]],v[g[:,2]])*v[g[:,0]]).sum()
    c=v-0
    if closed or cap:
        if vol<0:f=[t[::-1] for t in f]
    P.auto(v,f,m,ang)
# ------------------------------------------------------------------ window outline, in (x, distance down the slope from the last bow)
W0,W1=.247*UR,.872*UR                                          # p7: upper and lower edge of the glass
def outline(off,n=30):
    "right half of the rounded outline, from the middle on top to the middle below; off = outside the edge of the glass"
    c=[(37.4,W0,9.),(39.6,W1,7.)];p=[]
    top=lambda x:W0+.9*(x/37)**2;bot=lambda x:W1-.5*(x/39)**2
    P=[(x,top(x)) for x in np.linspace(0,26,9)];r=8.2;a0=np.linspace(0,1,9)[1:]
    q0=A((27.5,top(27.5)));q1=A((37.0,W0+.6));q2=A((37.9,W0+11.0));P+=[tuple((1-t)**2*q0+2*t*(1-t)*q1+t*t*q2) for t in a0]
    P+=[(37.9+1.55*math.sin(t*math.pi/2*.9),W0+11+t*(W1-W0-19)) for t in np.linspace(0,1,7)[1:]]
    q0=A(P[-1]);q1=A((39.7,W1-.9));q2=A((31,bot(31)));P+=[tuple((1-t)**2*q0+2*t*(1-t)*q1+t*t*q2) for t in a0];P+=[(x,bot(x)) for x in np.linspace(28,0,9)]
    P=A(P);P[0,0]=P[-1,0]=0;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=CubicSpline(s,P);t=np.linspace(0,s[-1],400);q=f(t);d=np.gradient(q,axis=0);d[0]=(1,0);d[-1]=(-1,0);d=unit(d);q=q+np.stack([d[:,1],-d[:,0]],-1)*off
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];d=unit(np.gradient(q,axis=0));k=np.linalg.norm(np.gradient(d,axis=0),axis=1)/np.maximum(1e-9,np.gradient(l));g=np.r_[0,np.cumsum(np.diff(l)*(1+16*gaussian_filter1d(k,6)[1:]))];tt=np.interp(np.linspace(0,g[-1],n),g,l);q=np.stack([np.interp(tt,l,q[:,i]) for i in(0,1)],-1);q[0,0]=q[-1,0]=0;return q
def wpt(q):
    "window coordinates -> parameters"
    u=UB+q[:,1];return u,xv(q[:,0],u)
top=Part()
# ------------------------------------------------------------------ outer and inner cloth
def grid(nu,nv,near):
    "row and column places: closer at the bows"
    g=lambda u:1+sum(near*np.exp(-((u-b)/2.2)**2) for b in LEN[1:]);t=np.linspace(0,UM,2000);c=np.r_[0,np.cumsum((g(t)[1:]+g(t)[:-1])/2)];u=np.interp(np.linspace(0,c[-1],nu),c,t);return u,np.r_[np.linspace(0,VS,nv//2+1),np.linspace(VS,1,nv-nv//2+1)[1:]]
UU,VV=grid(54,24,2.6);SC=88.                                    # v -> about cm
bd=[(u,1.) for u in UU];fr=[(0.,v) for v in VV];lo=[(UM,v) for v in VV]
hole=outline(1.6,40);hu,hv=wpt(hole)
def skin(nu,nv,near,side):
    u,v=grid(nu,nv,near);Q=[(a,b) for a in u[1:-1] for b in v[:-1]];Q=A(Q);H=np.stack([hu,hv*SC],-1);HH=np.vstack([H]);q=Q*[1,SC];d=dist(HH,q,False);ins=inside(np.vstack([H,[(H[-1,0],-1),(H[0,0],-1)]]),q);Q=Q[~ins&(d>.62*(u[-1]-u[-2] if False else 1.0))]
    # borders, in order: front (0..1), side, base back to the middle, middle up to the hole, hole, middle to the front
    B=fr+bd[1:]+lo[::-1][1:];nb=len(B);mids=sorted([a for a in u if hu[-1]+.8<a<UM-.3],reverse=True);mid2=sorted([a for a in u if .3<a<hu[0]-.8],reverse=True)
    loop=B+[(a,0.) for a in mids]+[(hu[i],hv[i]) for i in range(len(hu))][::-1]+[(a,0.) for a in mid2]
    loop=A(loop);Q=Q[Q[:,1]>1e-6];al=np.vstack([loop,Q]);L=len(loop);P2=al*[1,SC];pl=loop*[1,SC]
    q,t=cdt(P2,[(i,(i+1)%L) for i in range(L)],lambda c:inside(pl,c));uu,vv=q[:,0],q[:,1]/SC;p=S(uu,vv);n=Nn(uu,vv);p[vv<1e-6,0]=0;n[vv<1e-6,0]=0;n=unit(n)
    if side<0:p=p-np.where(np.arange(len(p))<L,.25,.42)[:,None]*n;n=-n
    g=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);fl=(g*n[t].sum(1)).sum(1)<0;t[fl]=t[fl][:,::-1];top.add(p,t,n[t],'fabric');return p,n
skin(54,24,2.6,1);skin(24,14,0,-1)
hp=S(hu,hv);hn=Nn(hu,hv);hp[[0,-1],0]=0;hn[[0,-1],0]=0;hn=unit(hn);K=len(hu);v=np.vstack([hp,hp-.25*hn]);f=[(i,i+1,i+1+K,i+K) for i in range(K-1)]
w0=UB+(W0+W1)/2;c0=S(A(w0),A(0.));t=f[5];g=np.cross(v[t[1]]-v[t[0]],v[t[3]]-v[t[0]]);f=[x[::-1] for x in f] if g@(c0-v[t[0]])<0 else f;top.auto(v,f,'fabric')
# ------------------------------------------------------------------ hems: front edge, edge over the door, tail that goes down inside the body
B=A(fr+bd[1:]+lo[::-1][1:]);p=S(B[:,0],B[:,1]);n=Nn(B[:,0],B[:,1]);a,b=dS(B[:,0],B[:,1]);nf,ns_=len(fr),len(bd);iC=nf-1;iD=nf+ns_-2
O=np.zeros_like(p);e=np.gradient(p,axis=0);e[1:-1]=unit(p[1:-1]-p[:-2])+unit(p[2:]-p[1:-1])
e[iC]=unit(p[iC]-p[iC-1])+unit(p[iC+1]-p[iC]);e=unit(e);O=unit(np.cross(e,n));O*=np.sign((O[5]*A([0,-1,0])).sum());zz=A([0,0,-1.])
i_=np.arange(len(p));wt=smooth((i_-(iD-7))/7.);D=unit(-n*(1-wt)[:,None]+zz*wt[:,None]);FL=1.2+wt*3.9;r=.3
O=unit(O*(1-wt)[:,None]+wt[:,None]*unit(a))                                  # the tail follows the slope of the cloth
for q in(p,n,O,D):q[[0,-1],0]=0
# free edges: rolled in, 1.2 deep. Edge at the body: over the lip of the fender (leans inward along the sides), then straight down behind the rain rail's flange
ty=np.interp(p[:,0],tb[:,0],np.arange(len(tb)));nh=np.stack([np.interp(ty,np.arange(len(tb)),tn[:,i]) for i in range(3)],-1);nh[:iD]=nh[iD];nh=unit(nh);LEAN=lambda x:smooth((np.abs(x)-55.5)/7.);wl=LEAN(p[:,0])[:,None]
fa=[p+O*r*(2*t*(1-t)+t*t)+D*r*t*t for t in(1/3,2/3,1.)]+[p+O*r+D*(r+x) for x in(.4,.8,1.2)]
hv=lambda st,le:p+((1-wl)*st[0]+wl*le[0])*nh-zz*((1-wl)*st[1]+wl*le[1])
fb=[hv((.13,-.12),(.02,-.16)),hv((.18,-.32),(-.2,-.38)),hv((.08,-.7),(-.5,-.66)),hv((-.1,-1.2),(-.92,-1.12)),hv((-.14,-1.65),(-.99,-1.6)),hv((-.14,-5.1),(-.99,-5.1))]
q=[p]+[a+(b-a)*wt[:,None] for a,b in zip(fa,fb)];pr=list(q);m_=len(q);ins=[]
for i in range(1,m_):
    t=unit(q[min(i+1,m_-1)]-q[i-1]);T=unit(np.cross(t,e));T*=np.sign((T*np.where(wt[:,None]>.5,nh,O)).sum(1))[:,None];ins.append(q[i]-T*.25)
pr+=[ins[-1],ins[-3],ins[-4],p-.25*n];pr=[x.copy() for x in pr]
for x in pr:x[[0,-1],0]=0
k=len(pr);v=np.stack(pr,1).reshape(-1,3);L=len(p);f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(L-1) for j in range(k-1)]
t=f[3];g=np.cross(v[t[1]]-v[t[0]],v[t[3]]-v[t[0]]);f=[x[::-1] for x in f] if g@O[0]<0 else f;top.auto(v,f,'fabric',50,{i*k:n[i] for i in range(L)})
# ------------------------------------------------------------------ rubber seal under the edge, over the door glass
sl=np.arange(iC,iD+1);sl=sl[p[sl,2]>9.4];ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[sl],axis=0),axis=1))];kk=np.linalg.norm(np.gradient(unit(np.gradient(p[sl],axis=0)),axis=0),axis=1);gg=np.r_[0,np.cumsum(np.diff(ss)*(1+0*ss[1:]))]+3.*np.r_[0,np.cumsum(14*(kk[1:]+kk[:-1])/2)];ts=np.interp(np.linspace(0,gg[-1],46),gg,ss)/ss[-1]
ip=lambda q:np.stack([np.interp(ts*ss[-1],ss,q[sl][:,i]) for i in range(3)],-1)
O2=O.copy();O2[iC]=O[iC+1];sp=ip(p);sp[0]+=.12*unit(sp[1]-sp[0]);so=unit(ip(O2));sn=unit(ip(n));so=unit(so-sn*(so*sn).sum(1)[:,None])
import door_glass_shape as DG                                    # the strip reaches the inner face of the side glass along its rear edge
gx=A([DG.glass_x(z) for z in sp[:,2]])-.4;face=sp[:,0]-.36*sn[:,0]+1.7*so[:,0];w_=smooth((sp[:,1]-165)/15.);sh=np.clip(gx-face,-.25,2.2)*w_;sh=gaussian_filter1d(sh,1.5);print('strip out by',[(round(float(a),1),round(float(b),2)) for a,b in zip(sp[::4,2],sh[::4])]);sp=sp+sh[:,None]*A([1.,0,0])
prof=[(.22,-.75),(.5,-.5),(1.2,-.36),(2.2,-.42),(3.15,-.7),(3.25,-1.15),(2.7,-1.6),(1.2,-1.7),(.22,-1.6)];sweep(top,0,sp,so,sn,prof,'rubber')
# ------------------------------------------------------------------ sewn seams
def strip(q,prof,m,stitch=None,ang=50,sides=(-.42,.42),tail=False,head=False):
    "q parameters of the middle line; prof (across, height)"
    q=A(q,float);P=S(q[:,0],q[:,1]);t=np.gradient(P,axis=0);n=Nn(q[:,0],q[:,1]);t=unit(t-n*(t*n).sum(1)[:,None]);c=np.cross(n,t);v=[]
    for x,h in prof:u,w=push(q[:,0],q[:,1],c*x);v.append(S(u,w)+n*h)
    v=np.stack(v,1)
    if tail:a=unit(dS(q[-1:,0],q[-1:,1])[0]);v=np.concatenate([v,v[-1:]+a*.2+[0,0,-.12],v[-1:]+a*.26+[0,0,-.34]])
    if head:a=-unit(dS(q[:1,0],q[:1,1])[0]);v=np.concatenate([v[:1]+a*.33-n[0]*1.1,v[:1]+a*.33-n[0]*.36,v[:1]+a*.2-n[0]*.1,v])
    k=len(prof);L=len(v);f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(L-1) for j in range(k-1)];v=v.reshape(-1,3);g=np.cross(v[f[1][1]]-v[f[1][0]],v[f[1][3]]-v[f[1][0]])
    if g@n[0]<0:f=[x[::-1] for x in f]
    top.auto(v,f,m,ang)
    if stitch:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];M=int(s[-1]/stitch);at=(np.arange(M)+.5)/M*s[-1];hh=max(h for _,h in prof)
        for sd in sides:
            vv=[];ff=[]
            for z in at:
                g=A([np.interp([z-.27,z+.27],s,q[:,i]) for i in(0,1)]).T;pp=S(g[:,0],g[:,1]);nn=Nn(g[:,0],g[:,1]);tt=unit(pp[1]-pp[0]);cc=np.cross(nn[0],tt);o_=[]
                for e_,nz in zip(pp,nn):u,w=push(*A([np.interp(z,s,q[:,i]) for i in(0,1)]),cc*sd);o_.append(S(u,w)+(e_-pp.mean(0)))
                b=len(vv);h=.105*0+hh-.02;vv+=[o_[0]-cc*.075+nn[0]*h,o_[0]+cc*.075+nn[0]*h,o_[1]+cc*.075+nn[0]*h,o_[1]-cc*.075+nn[0]*h,o_[0]+tt*.12+nn[0]*(h+.06),o_[1]-tt*.12+nn[0]*(h+.06)];ff+=[(b,b+1,b+4),(b+1,b+2,b+5,b+4),(b+2,b+3,b+5),(b+3,b,b+4,b+5)]
            g=A(ff[0]);x=np.cross(vv[g[1]]-vv[g[0]],vv[g[2]]-vv[g[0]]);n0=Nn(A(q[len(q)//2,0]),A(q[len(q)//2,1]));top.auto(vv,[f[::-1] for f in ff] if x@(A(vv[4])-A(vv[2]))>0 else ff,'trim',20)
LAP=[(-.72,-.02),(-.66,.09),(0,.11),(.66,.09),(.72,-.02)]
strip([(u,VS) for u in np.linspace(0,UB-.1,56)],LAP,'fabric',1.55,head=True)
def surf_near(P,u,v):
    "parameters of the cloth point nearest to P"
    for _ in range(25):
        d=P-S(u,v);n=Nn(u,v);u,v=push(u,v,d-n*(d*n).sum(-1,keepdims=True));u=np.clip(u,0,UM);v=np.clip(v,0,1)
    return u,v
# seam of the quarter: along the last bow, over the corner and down to the body 9 cm behind the door (p8)
uq=np.r_[np.full(16,UB),[UB+1.2,UB+5.5,UB+13.,UB+24.,UB+38.,UB+UR]];vq=np.r_[np.linspace(0,VS+.03,16),[.655,.735,.80,.85,.888,.905]]
s=np.linspace(0,1,64);t=np.r_[np.linspace(0,.5,16),.5+.5*A([.12,.24,.4,.6,.82,1.])];q=np.stack([PchipInterpolator(t,uq)(s),PchipInterpolator(t,vq)(s)],-1);q[1:-1]=gaussian_filter1d(q,1.6,axis=0,mode='nearest')[1:-1];QS=q
strip(q,LAP,'fabric',1.55,tail=True)
# edge of the panel that carries the window (dark line in p7): over the window, then down to the body
z=outline(3.7,34);i=np.argmax(z[:,1]>W0+4.5);z=z[:i];x0,y0=z[-1];z=np.vstack([z,[(x0+(46.8-x0)*(t*1.25-.25*t*t),y0+(UR-.05-y0)*t) for t in(.2,.4,.6,.8,1.)]]);f=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(z,axis=0),axis=1))],z);z=f(np.linspace(0,f.x[-1],46));u,v=wpt(z)
strip(np.stack([u,v],-1),[(-.26,-.02),(-.2,.12),(0,.2),(.2,.12),(.26,-.02)],'trim',ang=70,tail=True)
top.mirror();TOP=top.build('soft_top')
# ------------------------------------------------------------------ rear window
win=Part()
def full(q):return np.vstack([q,(q*[-1,1])[-2:0:-1]])
def wall(q,h=0):
    u,v=wpt(np.abs(q));P=S(u,v)+Nn(u,v)*np.asarray(h)[...,None];P[:,0]*=np.where(q[:,0]<0,-1,1);n=Nn(u,v)*np.where(q[:,:1]<0,A([[-1,1,1]]),1.);return P,n
c=full(outline(0,46));P,n=wall(c);e=unit(np.roll(P,-1,0)-np.roll(P,1,0));o=np.cross(e,n);o*=np.sign((o[0]*(P[0]-P.mean(0))).sum())
frame_=[(2.7,-.03),(2.68,.2),(2.46,.38),(2.1,.38),(1.75,.2),(.35,.07),(0,.03),(0,-.06),(1.,-.06),(1.,-.48),(1.55,-.48),(1.55,-.03)]
def ring(prof,m):sweep(win,0,P,o,n,prof,m,closed=True,ang=45)
ring(frame_,'trim')
gl=full(outline(.95,34));gy=np.arange(W0+.6,W1+.6,2.9);Q=A([(x,y) for y in gy for x in np.linspace(-38,38,18)]);Q=Q[inside(gl,Q)&(dist(gl,Q)>1.2)];al=np.vstack([gl,Q]);L=len(gl);q,t=cdt(al,[(i,(i+1)%L) for i in range(L)],lambda c:inside(gl,c))
for h,s in((-.09,1),(-.42,-1)):
    p_,n_=wall(q,h);n_=n_*s;g=np.cross(p_[t[:,1]]-p_[t[:,0]],p_[t[:,2]]-p_[t[:,0]]);tt=t.copy();fl=(g*n_[t].sum(1)).sum(1)<0;tt[fl]=tt[fl][:,::-1];win.add(p_,tt,n_[tt],'glass')
a_,n_=wall(gl,-.09);b_,_=wall(gl,-.42);v=np.vstack([a_,b_]);f=[(i,(i+1)%L,(i+1)%L+L,i+L) for i in range(L)];g=np.cross(v[1]-v[0],v[L]-v[0]);f=[x[::-1] for x in f] if g@(v[0]-v[:L].mean(0))<0 else f;win.auto(v,f,'glass')
# black print round the edge and the heater, on the inner face
def ribbon(q,wd,m,h=-.445,closed=False):
    q=A(q,float);d=np.gradient(q,axis=0) if not closed else np.roll(q,-1,0)-np.roll(q,1,0);d=unit(d);o=np.stack([-d[:,1],d[:,0]],-1);a,na=wall(q+o*wd/2,h);b,_=wall(q-o*wd/2,h);a2=a+na*.02;b2=b+na*.02;K=len(q);v=np.stack([a,b,b2,a2],1).reshape(-1,3);f=[]
    for i in range(K if closed else K-1):
        for j in range(4):
            if j==2 or j==0:f.append((i*4+j,i*4+(j+1)%4,((i+1)%K)*4+(j+1)%4,((i+1)%K)*4+j))
    g=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][3]]-v[f[0][0]]);f=[x[::-1] for x in f] if g@na[0]>0 else f;win.auto(v,f,m,30)
ribbon(full(outline(-.75,44)),1.7,'dark',-.065,closed=True)
hx=lambda y:np.interp(y,*(lambda z:(z[np.argmax(z[:,0]>30):-9,1],z[np.argmax(z[:,0]>30):-9,0]))(outline(-2.6,90)))
Y_=np.linspace(W0+4.6,W1-3.8,14);h_=hx;hx=lambda y:np.minimum(h_(y),31.9+2.6*(y-Y_[0])/(Y_[-1]-Y_[0]))
for y in Y_:x=float(hx(y));ribbon([(t,y+.5*(t/37)**2) for t in np.linspace(-x,x,15)],.09,'trim')
for s in(-1,1):ribbon([(s*float(hx(y)),y+.5) for y in np.linspace(Y_[0]-.3,Y_[-1]+.3,14)],.7,'dark',-.065)
WIN=win.build('soft_top_window',5e-4)
# ------------------------------------------------------------------ rain rail: flange behind the tail of the cloth, gutter below, hooked upper lip; follows the opening of the body
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(tb,axis=0),axis=1))];TL=s[-1]
def along(d):
    "point of the body's edge and its outward direction, d cm from the middle"
    d=np.asarray(d,float);a=np.abs(d);q=np.stack([np.interp(a,s,tb[:,i]) for i in range(3)],-1);n=np.stack([np.interp(a,s,gaussian_filter1d(tn[:,i],3,mode='nearest')) for i in range(3)],-1);sg_=np.where(d<0,-1,1);q[...,0]*=sg_;n[...,0]*=sg_;n=unit(n);return q-n*.85*LEAN(q[...,0])[...,None],n
RE=TL-5.
rail=Part();d=np.linspace(-RE,RE,61);q,n=along(d);up=np.zeros_like(n);up[:,2]=1
t0=-.765                                                         # outer face of the flange, just inside the cloth
railp=[(t0,-1.1),(t0-.12,-.8),(t0-.45,-.7),(t0-.5,-.85),(t0-.27,-1.0),(t0-.27,-6.2),(t0-.55,-6.9),(t0-1.2,-7.2),(t0-2.4,-7.2),(t0-3.0,-6.8),(t0-3.1,-5.9),(t0-3.35,-5.9),(t0-3.28,-6.95),(t0-2.5,-7.47),(t0-1.1,-7.47),(t0-.35,-7.1),(t0,-6.35)]
sweep(rail,0,q,n,up,railp,'plastic',ang=35)
RAIL=rail.build('rain_rail',1e-4)
# set plates: one behind the window, one each side; 9 + 3 + 3 nuts (counted in the drawing)
PL=[(-55,55,np.linspace(-51,51,9)),(57,RE-1,np.linspace(60,RE-5,3))];PL.append((-PL[1][1],-PL[1][0],-PL[1][2][::-1]));ZN=-4.
pls=Part();NUTS=[];fl=t0-.27;TH=.2
for a,b,st in PL:
    NUTS+=list(st);d=np.linspace(a,b,int((b-a)/2.2)+1);d=np.unique(np.r_[d,[x+e for x in st for e in(-2.,-1.2,1.2,2.)]]);d=d[(d>=a)&(d<=b)];d=d[np.r_[True,np.diff(d)>.12]];q,n=along(d)
    w=np.max([1-smooth((np.abs(d-x)-1.2)/.8) for x in st],0);K=len(d);v=[]
    for x,z0 in((fl,0),(fl,1),(fl-TH,1),(fl-TH,0)):h=np.where(z0==0,ZN+1.,ZN-.45-w*.75);v.append(q+n*x+up[:1]*h[:,None])
    v.insert(2,None);v.pop(2);v=np.stack(v,1).reshape(-1,3);f=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(K-1) for j in range(4)]+[(0,1,2,3),(K*4-1,K*4-2,K*4-3,K*4-4)]
    g=A([(x[0],x[i],x[i+1]) for x in f for i in(1,2)]);vol=(np.cross(v[g[:,1]],v[g[:,2]])*v[g[:,0]]).sum();pls.auto(v,[x[::-1] for x in f] if vol<0 else f,'zinc',30)
PLATES=pls.build('rain_rail_plates',1e-4)
nu=[];J={}
def jt(id_,a,b,ty,at,dr,size,src,by):J[id_]=dict(a=a,b=b,type=ty,at=[round(float(x),2) for x in at],dir=[round(float(x),3) for x in dr],size=size,src=src,by=by)
def conv(g,name):
    me=g.to_mesh64();v=np.array(me.vert_properties)[:,:3];f=np.array(me.tri_verts);w=Part();w.auto(v,f,name,35);return w
def solids(name,gs):
    P=Part()
    for g,m in gs:w=conv(g,m);P.v+=[x for x in w.v];P.f+=[x+P.k for x in w.f];P.n+=w.n;P.m+=w.m;P.k+=w.k
    return P.build(name,1e-5)
seat=[]
for i,x in enumerate(NUTS):
    q,n=along(x);c=q+n*(fl-TH)+A([0,0,ZN]);seat.append((x,c,n));d=-n;w=lambda h,c=c,d=d:c+d*h
    nu.append((csg.union([csg.rod(w(0),w(.13),.78,12),csg.rod(w(.1),w(.62),.578,6),csg.rod(w(.62),w(.7),.578,6,.48)]),'zinc'));nu.append((csg.union([csg.rod(w(-(abs(fl-TH)-.42)),w(1.05),.29,8),csg.rod(w(1.05),w(1.12),.29,8,.2)]),'zinc'))
NUT=solids('rain_rail_nuts',nu)
# ------------------------------------------------------------------ beltline covers at the front corners of the opening, one screw each, and a clip at the end of the cloth
M=csg.M
bx=lambda a,b,r=.35:M.batch_hull([M.sphere(r,12).translate((x,y,z)) for x in(a[0]+r,b[0]-r) for y in(a[1]+r,b[1]-r) for z in(a[2]+r,b[2]-r)])
CT=(-1.3,0,-.9)
SCR=A((61.2,190.6,5.35))
body_=M.batch_hull([M.sphere(.4,12).translate(tuple(x)) for x in [(66,187.2,5.9),(71.7,187.2,6.0),(72.0,192.4,6.1),(66,193.0,6.0),(66,187.2,2.6),(71.6,187.2,2.6),(71.9,192.4,2.6),(66,193.0,2.6)]])
hol=M.batch_hull([M.sphere(.2,8).translate(tuple(x)) for x in [(66.0,187.2,5.85),(71.6,187.2,5.9),(71.9,192.4,6.0),(66,193.0,5.9),(66.0,187.2,1),(71.6,187.2,1),(71.9,192.4,1),(66,193.0,1)]])
tab=csg.hull(csg.rod((61.2,190.6,5.0),(61.2,190.6,5.35),1.7,28),csg.rod((67,189.3,5.0),(67,189.3,5.35),1.5,20),csg.rod((67,191.3,5.0),(67,191.3,5.35),1.5,20))
ribs=[bx((63.4,y,5.2),(66.4,y+.5,6.1),.12) for y in(188.9,191.2)]
cov=csg.cut(csg.union([body_-hol,tab-csg.rod((66.6,190,4),(66.6,190,6),.01,4),*ribs]),[csg.rod((61.2,190.6,4),(61.2,190.6,6),.32,18),csg.rod((61.2,190.6,5.22),(61.2,190.6,5.6),.78,20)])
cov=cov.translate(CT);COV=solids('beltline_covers',[(cov,'plastic')])
w=lambda h:A((61.2,190.6,5.22))+A((0,0,1.))*h
scr=csg.cut(csg.union([csg.rod(w(0),w(.12),.68,20),csg.rod(w(.12),w(.36),.62,20,.42),csg.rod(w(-1.7),w(.05),.25,12),csg.rod(w(-2.1),w(-1.7),.06,12,.25)]),[csg.union([bx((61.2-.33,190.6-.07,5.4),(61.2+.33,190.6+.07,5.9),.02),bx((61.2-.07,190.6-.33,5.4),(61.2+.07,190.6+.33,5.9),.02)])])
scr=scr.translate(CT);SC_=solids('beltline_cover_screws',[(scr,'zinc')])
obs=[TOP,WIN,RAIL,PLATES,NUT,COV,SC_]
for o in(COV,SC_):
    r=bpy.data.objects.new(o.name+'_r',o.data);r.scale=(-1,1,1);lib.col.objects.link(r);obs.append(r)
# ------------------------------------------------------------------ joints
MAN='manual 723339420'
jt('soft_top.header','windshield_frame','soft_top','rest',(0,133.0,46.2-DROP),(0,1,0),3,'photo p11','rests')
q,n=along(0.);jt('rain_rail.top','soft_top','rain_rail','face',q+n*(t0+.015)+A([0,0,-3.]),-n,4,'manual 723354207',['rain_rail_nuts'])
jt('soft_top_window.frame','soft_top','soft_top_window','weld',S(A(UB+W1+2.),A(0.)),Nn(A(UB+W1+2.),A(0.)),2,'photo p7','weld')
jt('rain_rail.plate','rain_rail','rain_rail_plates','face',q+n*fl+A([0,0,ZN+.5]),-n,2,MAN,['rain_rail_nuts'])
for i,(x,c,n) in enumerate(sorted(seat,key=lambda t:t[0])):
    if x<-1e-6:continue
    a=round(x);p_=c-n*(-TH-abs(0));wq,wn=along(x);bp=wq+wn*(-.49)+A([0,0,ZN])
    jt(f'soft_top.body.{a}','body','soft_top','face',bp,-wn,1.6,MAN,['rain_rail_nuts'])
    jt(f'rain_rail_nuts.{a}','body','rain_rail_nuts','thread',bp,-wn,.58,MAN,'itself');jt(f'rain_rail_nuts.seat.{a}','rain_rail_plates','rain_rail_nuts','rest',c,-wn,1.56,MAN,'rests')
jt('beltline_covers.d','body','beltline_covers','face',(59.9,190.6,4.1),(0,0,1),2.6,MAN,['beltline_cover_screws'])
jt('beltline_cover_screws.d','body','beltline_cover_screws','thread',(59.9,190.6,4.1),(0,0,1),.5,MAN,'itself');jt('beltline_cover_screws.seat.d','beltline_covers','beltline_cover_screws','rest',(59.9,190.6,4.32),(0,0,1),1.3,MAN,'rests')
json.dump(J,open(OUT+'.json','w'),indent=0)
for o in obs:o.data.name=o.name if not o.name.endswith('_r') else o.data.name
print('all',sum(len(o.data.polygons) for o in obs[:7]));bpy.data.libraries.write(OUT+'.blend',set(obs),fake_user=True)
