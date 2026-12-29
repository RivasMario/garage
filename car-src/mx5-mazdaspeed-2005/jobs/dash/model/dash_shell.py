"""Dashboard shell of the NB: soft upper pad, airbag cover, hazard switch, lower dash with cheeks, glovebox, driver's knee panel.
The skins are smooth functions of two surface coordinates; dense triangles are laid on them with exact openings and rolled edges, and the exact normals are kept.
FRAME: the numbers here are in the shell's own frame, car = shell + SH (the third round of measuring moved the face as a whole). Joints and interface numbers are read in car coordinates and turned into
the shell's frame right below; main() moves the finished parts to the car. Points of the front edge under the windshield are written in car coordinates through E_(), and crossbar() works in car coordinates."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dashlib
SH=(0,-4.6,2.4);_b=lambda p:[p[i]-SH[i] for i in range(3)]
for _j in dashlib.J.values():
    if not _j.get('on'):_j['at']=_b(_j['at'])
    if 'hole' in _j:_j['hole']=_b(_j['hole'])
for _w in dashlib.IF['vents'].values():_w['center']=_b(_w['center'])
dashlib.PO-=dashlib.V(SH)
from dashlib import *
E_=lambda *q:[(y+4.6,z-2.4) for y,z in q]                       # car (y, z) -> shell
from scipy.interpolate import PchipInterpolator,RectBivariateSpline
from scipy.ndimage import gaussian_filter1d,minimum_filter,gaussian_filter
from scipy.spatial import cKDTree
from dashlib import J as J_
from csg import union,cut,rod,paint,prism,place,hull,rev,cs,M as MF
import manifold3d as m3
A=lambda *p:np.array(p,float)
FAST='--fast' in sys.argv;TOL=.06;KEEP=set()
rng=np.random.default_rng(7);REGN=[]
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
ZR=-5.5;CT,ST_=math.cos(TILT),math.sin(TILT);yp=lambda z:115.5+(ZR-z)*math.tan(TILT)                        # y of the center panel plane at height z
# ------------------------------------------------------------------ skins
class Skin:
    """smooth surface P(u,v) from a grid of points; u, v are close to real centimetres"""
    def __init__(s,u,v,P,flip=False,k=1.5):
        s.u,s.v,s.k=u,v,k;s.f=[RectBivariateSpline(u,v,P[:,:,i]) for i in range(3)];s.sg=-1 if flip else 1
        U,W=np.meshgrid(u,v,indexing='ij');s.UV=np.stack([U,W],-1).reshape(-1,2);s.P=P;s.tree=cKDTree(P.reshape(-1,3));s.tree2=cKDTree(P.reshape(-1,3)[:,[0,2]])
        N=s.n(s.UV).reshape(*U.shape,3);J=s.J(s.UV);lu,lv=[np.linalg.norm(J[:,:,i],axis=1).reshape(U.shape) for i in(0,1)]
        ku=np.linalg.norm(np.gradient(N,u,axis=0),axis=2)/lu;kv=np.linalg.norm(np.gradient(N,v,axis=1),axis=2)/lv
        s.st=RectBivariateSpline(u,v,gaussian_filter(np.clip(np.maximum(lu,lv),1.15,4)/1.15,2),kx=1,ky=1)
        s.kap=RectBivariateSpline(u,v,gaussian_filter(np.maximum(ku,kv),2),kx=1,ky=1)
    def p(s,q,d=0):
        q=np.asarray(q,float);r=np.stack([f(q[...,0],q[...,1],grid=False) for f in s.f],-1);return r+(s.n(q)*d if np.ndim(d) or d else 0) if not np.ndim(d) else r+s.n(q)*np.asarray(d)[...,None]
    def J(s,q):q=np.asarray(q,float);return np.stack([np.stack([f(q[...,0],q[...,1],dx=a,dy=b,grid=False) for f in s.f],-1) for a,b in((1,0),(0,1))],-1)
    def n(s,q):j=s.J(q);return unit(np.cross(j[...,0],j[...,1]))*s.sg
    def inv(s,P,it=6):
        """nearest surface coordinates of points in space"""
        P=np.atleast_2d(np.asarray(P,float));q=s.UV[s.tree.query(P)[1]].copy()
        for _ in range(it):q+=np.einsum('nij,nj->ni',np.linalg.pinv(s.J(q)),P-s.p(q));q[:,0]=np.clip(q[:,0],s.u[0],s.u[-1]);q[:,1]=np.clip(q[:,1],s.v[0],s.v[-1])
        return q
    def xz(s,X,vmin=-1e9,vmax=1e9,c=(0,2)):
        """surface coordinates of points given as seen from behind the car (x, z), or from above with c=(0,1)"""
        c=list(c);X=np.atleast_2d(np.asarray(X,float));ok=(s.UV[:,1]>=vmin)&(s.UV[:,1]<=vmax);t=cKDTree(s.P.reshape(-1,3)[ok][:,c]);q=s.UV[ok][t.query(X)[1]].copy()
        for _ in range(8):
            j=s.J(q)[:,c,:];q+=np.clip(np.einsum('nij,nj->ni',np.linalg.pinv(j),X-s.p(q)[:,c]),-1,1);q[:,0]=np.clip(q[:,0],s.u[0],s.u[-1]);q[:,1]=np.clip(q[:,1],s.v[0],s.v[-1])
        return q
def odd(a,sig,ax):
    """gaussian smoothing that keeps the ends where they are"""
    a=np.moveaxis(a,ax,0);n=int(4*sig)+1;n=min(n,len(a)-1);b=np.concatenate([2*a[:1]-a[n:0:-1],a,2*a[-1:]-a[-2:-n-2:-1]]);return np.moveaxis(gaussian_filter1d(b,sig,axis=0)[n:-n],0,ax)
def net(us,vs,C,su,sv,du=.25,dv=.2):
    """control points C[iu][iv]=(x,y,z) -> smooth dense grid"""
    C=np.array(C,float);u=np.linspace(us[0],us[-1],int((us[-1]-us[0])/du)+1);v=np.linspace(vs[0],vs[-1],int((vs[-1]-vs[0])/dv)+1)
    G=PchipInterpolator(vs,C,axis=1)(v);G=PchipInterpolator(us,G,axis=0)(u);return u,v,odd(odd(G,su/du,0),sv/dv,1)
# ------------------------------------------------------------------ outlines
def smooth_loop(pts,r,step=.45):
    """closed outline with rounded corners (r one number or one per point), points about step apart, counter-clockwise"""
    P=np.array(pts,float)
    if np.ndim(r)==0:r=[r]*len(P)
    if (P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum()<0:P=P[::-1];r=list(r)[::-1]
    o=[]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)];u,w=unit(a-b),unit(c-b);an=math.acos(np.clip(u@w,-1,1))
        if r[i]<.02 or an>3.1:o.append(b);continue
        t=min(r[i]/math.tan(an/2),.49*min(np.linalg.norm(a-b),np.linalg.norm(c-b)));R=t*math.tan(an/2);m=b+unit(u+w)*R/math.sin(an/2);p0,p1=b+u*t-m,b+w*t-m;ph=math.pi-an
        n=max(2,int(math.ceil(max(R*ph/step,ph/.33))))
        for k in range(n+1):f=k/n;o.append(m+(p0*math.sin((1-f)*ph)+p1*math.sin(f*ph))/math.sin(ph))
    return dense(o,step)
def dense(o,step):
    q=[];o=[np.array(p) for p in o]
    for a,b in zip(o,o[1:]+o[:1]):
        L=np.linalg.norm(b-a)
        if L<1e-3:continue
        n=max(1,int(math.ceil(L/step-.05)));q+=[a+(b-a)*k/n for k in range(n)]
    return np.array(q)
def cspline(pts,step=.45,closed=True):
    """smooth curve through points"""
    P=[np.array(p,float) for p in pts];q=[P[-1]]+P+P[:2] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];n=max(2,int(np.linalg.norm(c-b)/step+.5))
        for k in range(n):t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o if closed else o+[P[-1]])
def ccw(P):return P if (P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum()>0 else P[::-1]
def inside(q,L):
    x,y=q[:,0][:,None],q[:,1][:,None];a=L;b=np.roll(L,-1,0);o=np.zeros(len(q),bool)
    for i in range(0,len(L),200):
        A_,B=a[i:i+200],b[i:i+200];c=(A_[:,1]>y)!=(B[:,1]>y);xx=A_[:,0]+(y-A_[:,1])*(B[:,0]-A_[:,0])/np.where(B[:,1]==A_[:,1],1e-12,B[:,1]-A_[:,1]);o^=((c&(x<xx)).sum(1)%2).astype(bool)
    return o
def shift(S,L,d,inn=True):
    """outline moved d cm (in space) to its left on the skin"""
    if not np.any(d):return L.copy()
    t=np.roll(L,-1,0)-np.roll(L,1,0);J=S.J(L);T=unit(np.einsum('nij,nj->ni',J,unit(t)));n=S.n(L)*S.sg
    w=np.cross(n,T);j=np.einsum('nij,ni->nj',J,w)
    G=np.einsum('nji,njk->nik',J,J);return L+np.linalg.solve(G,j[:,:,None])[:,:,0]*d
def crossing(P,ln):
    b=0;E=[]
    for n in ln:E+=[(b+i,b+(i+1)%n) for i in range(n)];b+=n
    E=np.array(E);p=P[E[:,0]];r=P[E[:,1]]-p
    for i in range(len(E)):
        d=r[i,0]*r[:,1]-r[i,1]*r[:,0];d=np.where(abs(d)<1e-3,1e9,d);e=p-p[i];t=(e[:,0]*r[:,1]-e[:,1]*r[:,0])/d;u=(e[:,0]*r[i,1]-e[:,1]*r[i,0])/d
        w=np.where((t>1e-5)&(t<1-1e-5)&(u>1e-5)&(u<1-1e-5)&(E[:,0]!=E[i,0])&(E[:,1]!=E[i,0])&(E[:,0]!=E[i,1]))[0]
        for j in w[:1]:print('   crossing at',np.round(p[i],2),np.round(p[j],2))
    raise SystemExit('outlines cross')
def cdt(P,loops):
    from mathutils.geometry import delaunay_2d_cdt
    ed=[];b=0
    for n in loops:ed+=[(b+i,b+(i+1)%n) for i in range(n)];b+=n
    v,_,f,ov,_,_=delaunay_2d_cdt([V((float(x),float(y))) for x,y in P],ed,[],0,1e-7)
    mp=[o[0] if o else -1 for o in ov];-1 in mp and (print('   new points',[tuple(np.round(tuple(v[i]),3)) for i,x in enumerate(mp) if x<0][:5]),crossing(P,loops));return np.array([[mp[i] for i in t] for t in f])
def fill(S,loops,hmin,hmax,tol,grow=.45,relax=14,feat=None):
    """points and triangles between outlines (first = outer, rest = holes)"""
    out,holes=loops[0],loops[1:];lo,hi=out.min(0),out.max(0);B=np.vstack(loops);bs=np.concatenate([np.linalg.norm(np.roll(l,-1,0)-l,axis=1) for l in loops]);nf=0
    if feat is not None:                                         # rows of points along a crease
        q,w=feat;ok=inside(q,out)&(cKDTree(B).query(q)[0]>.3)
        for l in holes:ok&=~inside(q,l)
        B=np.vstack([B,q[ok]]);bs=np.r_[bs,w[ok]];nf=int(ok.sum())
    bt=cKDTree(B)
    def h(q):
        k=np.maximum(S.kap(q[:,0],q[:,1],grid=False),1e-4);m_=S.st(q[:,0],q[:,1],grid=False);a=np.clip(np.sqrt(8*tol/k),hmin,hmax)/m_;d,i=bt.query(q);return np.minimum(a,np.maximum(bs[i],hmin*.8)+grow*d)
    n=int((hi-lo).prod()/hmin**2*9);C=rng.random((min(n,160000),2))*(hi-lo)+lo;C=C[inside(C,out)]
    for l in holes:C=C[~inside(C,l)]
    H=h(C);d,_=bt.query(C);ok=d>.72*H;C,H=C[ok],H[ok];od=np.argsort(H+rng.random(len(H))*.02);cell=hmax;grid={};keep=[]
    for i in od:
        c=C[i];r=.86*H[i];g=(int(c[0]//cell),int(c[1]//cell));bad=False
        for a in(-1,0,1):
            for b in(-1,0,1):
                for x,y in grid.get((g[0]+a,g[1]+b),()):
                    if (x-c[0])**2+(y-c[1])**2<r*r:bad=True;break
                if bad:break
            if bad:break
        if not bad:grid.setdefault(g,[]).append((c[0],c[1]));keep.append(i)
    P=np.vstack([B,C[keep]]);nb=len(B)+nf;ln=[len(l) for l in loops]
    def tri():
        T=cdt(P,ln);c=P[T].mean(1);a=P[T[:,1]]-P[T[:,0]];b=P[T[:,2]]-P[T[:,0]];k=inside(c,out)&(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-6)
        for l in holes:k&=~inside(c,l)
        return T[k]
    for r in range(relax):
        if r%4==0:T=tri();E=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0)
        H=h(P)
        w=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/(.5*(H[E[:,0]]+H[E[:,1]]))
        s=np.zeros_like(P);c=np.zeros(len(P))
        for a,b in((0,1),(1,0)):np.add.at(s,E[:,a],P[E[:,b]]*w[:,None]);np.add.at(c,E[:,a],w)
        Q=s/np.maximum(c,1e-9)[:,None];P[nb:]+=.6*(Q[nb:]-P[nb:])
    return P,tri(),ln
def solidof(v,t):
    t=np.asarray(t)
    try:g=MF(m3.Mesh64(np.asarray(v,float),t.astype('uint64')))
    except Exception as x:
        print('   bad solid',x);e={}
        for a in t:
            for i in range(3):k=(a[i],a[(i+1)%3]);e[k]=e.get(k,0)+1
        print('   open edges',sum(1 for k in e if (k[1],k[0]) not in e),'double',sum(1 for k in e if e[k]>1));print([(k,np.round(v[k[0]],2),np.round(v[k[1]],2)) for k in e if (k[1],k[0]) not in e or e[k]>1][:8],len(v));raise SystemExit(1)
    return g if g.volume()>0 else solidof(v,t[:,::-1])
def sheet(S,outer,holes=(),T=.35,roll=.3,hrolls=None,steps=3,hmin=.35,hmax=2.1,tol=.012,back=2.2,lift=None,base=0,mat='dashpad',feat=None,sag=0,btol=.14):
    """closed plate on skin S: outline and holes with rolled edges on the seen side. lift(uv): extra height. Returns an exact solid"""
    if FAST:tol*=3;hmin*=1.6
    L=[ccw(np.array(outer))]+[ccw(np.array(h))[::-1] for h in holes];st=[steps]*len(L) if np.ndim(steps)==0 else list(steps);R=[roll]+(list(hrolls) if hrolls is not None else [roll]*len(holes));lf=lift or (lambda q:np.zeros(len(q)))
    V_,N_,Q_,rings=[],[],[],[];n0=0
    for l,r,ns in zip(L,R,st):
        rr=[]
        for k in range(ns+1):
            th=math.pi/2*(1-(k/max(ns,1)));d=r*(1-math.sin(th));q=shift(S,l,d)
            n=S.n(q);J=S.J(l);t=unit(np.einsum('nij,nj->ni',J,unit(np.roll(l,-1,0)-np.roll(l,1,0))));o=-np.cross(S.n(l)*S.sg,t);o=unit(o-n*(o*n).sum(1)[:,None])
            V_.append(S.p(q)+n*(lf(q)+base-r*(1-math.cos(th)))[:,None]);N_.append(n*math.cos(th)+o*math.sin(th));Q_.append(q);rr.append(np.arange(n0,n0+len(l)));n0+=len(l)
        rings.append(rr)
    F=[]
    def strip(a,b):
        n=len(a);i=np.arange(n);j=(i+1)%n;F.append(np.c_[a[i],a[j],b[j]]);F.append(np.c_[a[i],b[j],b[i]])
    for rr in rings:
        for a,b in zip(rr,rr[1:]):strip(a,b)
    inn=[Q_[i-1] for i in np.cumsum([n+1 for n in st])]
    P,tr,ln=fill(S,inn,hmin,hmax,tol,feat=feat);mp=np.concatenate([rr[-1] for rr in rings]+[np.arange(n0,n0+len(P)-sum(ln))]);q=P[sum(ln):]
    n=S.n(q)
    if lift:
        e=1e-3;g=np.stack([(lf(q+A(e,0))-lf(q-A(e,0)))/2/e,(lf(q+A(0,e))-lf(q-A(0,e)))/2/e],-1);Ji=np.linalg.pinv(S.J(q));n2=unit(n-np.einsum('nij,ni->nj',Ji,g))
    else:n2=n
    V_.append(S.p(q)+n*(lf(q)+base)[:,None]);N_.append(n2);Q_.append(q);F.append(mp[tr]);n0+=len(q)
    # back side: coarser, same outline points
    bl=[shift(S,l,0) for l in L];P2,t2,_=fill(S,bl,hmin*back,hmax*1.0,max(btol,tol*2.2 if btol==.14 else 0),relax=8);b0=n0;dp=np.full(len(P2),T);dp[sum(len(l) for l in L):]+=sag;V_.append(S.p(P2)+S.n(P2)*(base-dp)[:,None]);F.append(t2[:,::-1]+b0);o=0
    for rr,l in zip(rings,L):n=len(l);strip(np.arange(b0+o,b0+o+n),rr[0]);o+=n
    f=np.vstack(F);v=np.vstack(V_)
    if '--count' in sys.argv:print('   sheet: rolled edges',sum(len(x) for x in F[:-1-2*len(L)-1]),'front',len(tr),'back',len(t2),'walls',2*sum(len(l) for l in L))
    if S.sg<0:f=f[:,::-1]
    REGN.append((v[:b0],np.vstack(N_),np.vstack(Q_),S));return paint(solidof(v,f),mat)
def band(S,L,ds,hs,mat='dashhard',keep=0):
    """closed collar along an outline: ds=(d of one side, d of the other side) to the left of the outline, hs=(top, bottom) heights along the normal"""
    L=ccw(np.array(L));a,b=shift(S,L,ds[0]),shift(S,L,ds[1]);n=len(L);v=np.vstack([S.p(a)+S.n(a)*hs[0],S.p(b)+S.n(b)*hs[0],S.p(b)+S.n(b)*hs[1],S.p(a)+S.n(a)*hs[1]]);i=np.arange(n);j=(i+1)%n;F=[]
    for k in range(4):p,q=k*n,((k+1)%4)*n;F+=[np.c_[p+i,p+j,q+j],np.c_[p+i,q+j,q+i]]
    g=paint(solidof(v,np.vstack(F)),mat);keep and KEEP.add(g.original_id());return g
def bx(c,s,R=None,bev=0):
    """box with small chamfers: middle c, sizes s, R columns = its axes"""
    if not bev:return MF.cube(tuple(s),True).transform(np.c_[np.eye(3) if R is None else np.array(R),np.array(c,float)])
    a,b,h=[q/2 for q in s];e=min(bev,a*.6,b*.6,h*.6);g=MF.batch_hull([MF.cube((2*(a-(k!=0)*e),2*(b-(k!=1)*e),2*(h-(k!=2)*e)),True) for k in range(3)])
    R=np.eye(3) if R is None else np.array(R);return g.transform(np.c_[R,np.array(c,float)])
def plate(pts,h,p,x,y,mat='dashhard'):
    """flat outline pts in the axes x,y from p, thick h along x cross y"""
    x,y=unit(A(*x)),unit(A(*y));g=cs(pts).extrude(h);return paint(g.transform(np.c_[x,y,np.cross(x,y),np.array(p,float)]),mat)
def slab(loops,h,p,x,y,mat='dashhard'):
    """flat plate with an even net of triangles: outline and holes in the axes x, y from p, thick h along x cross y"""
    x,y=unit(A(*x)),unit(A(*y));L=[ccw(np.array(l,float)) for l in loops];L=[dense(l,2.7) for l in L];B=np.vstack(L);lo,hi=B.min(0),B.max(0);q=np.array([(a+(1.3 if k%2 else 0),b) for k,b in enumerate(np.arange(lo[1]+.9,hi[1],2.2)) for a in np.arange(lo[0]+.9,hi[0],2.6)]).reshape(-1,2)
    ins=lambda q:inside(q,L[0])&np.all([~inside(q,l) for l in L[1:]]+[np.ones(len(q),bool)],0);q=q[ins(q)];q=q[cKDTree(dense_all(L)).query(q)[0]>1.0] if len(q) else q;P=np.vstack([B,q]);ln=[len(l) for l in L];T=cdt(P,ln);d=P[T[:,1]]-P[T[:,0]];e=P[T[:,2]]-P[T[:,0]];T=T[ins(P[T].mean(1))&(np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])>1e-7)];n=len(P)
    z=np.cross(x,y);v0=np.array(p,float)+P[:,:1]*x+P[:,1:]*y;v=np.vstack([v0,v0+z*h]);F0=np.vstack([T,T[:,::-1]+n])
    # walls turned so that every edge is used once each way
    want={(a,b) for t in F0 for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))};o=0;W_=[]
    for k in ln:
        i=np.arange(o,o+k);j=np.r_[i[1:],i[0]];o+=k
        for a,b in zip(i,j):W_+=[(b,a,a+n),(b,a+n,b+n)] if (a,b) in want else [(a,b,b+n),(a,b+n,a+n)]
    g=paint(solidof(v,np.vstack([F0,np.array(W_)])),mat);KEEP.add(g.original_id());return g
def dense_all(L):return np.vstack([dense(l,.5) for l in L])
def polys(c):
    """pieces of a cross-section as lists of outlines for slab()"""
    return [sorted((np.array(p) for p in q.to_polygons()),key=lambda p:-np.ptp(p[:,0])*np.ptp(p[:,1])) for q in c.decompose()]
def build(name,g,m,ang=38,smooth=()):
    """object from a solid, with the exact normals and even grain on the skins"""
    if '--count' in sys.argv and isinstance(g,Many):
        q=[]
        for x in g.g:z=csg.make('zz',x if x.original_id() in KEEP else x.simplify(2e-4),m,lib.col,MATS,ang);finalize(z);q.append((x.num_tri(),sum(len(p.vertices)-2 for p in z.data.polygons),tuple(np.round(x.bounding_box()).astype(int).tolist())));bpy.data.objects.remove(z)
        print('   pieces',repr(sorted(q,key=lambda a:-a[1])))
    o=csg.make(name,g.simplify(2e-4),m,lib.col,MATS,ang);finalize(o);me=o.data;nv=len(me.vertices);v=np.empty(nv*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    nl=len(me.loops);li=np.empty(nl,int);me.loops.foreach_get('vertex_index',li);cn=np.empty(nl*3);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);uvl=me.uv_layers[0];uv=np.empty(nl*2);uvl.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    fs=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_start',fs);ft=np.empty(len(me.polygons),int);me.polygons.foreach_get('loop_total',ft);fi=np.repeat(np.arange(len(fs)),ft);fn=np.empty(len(fs)*3);me.polygons.foreach_get('normal',fn);fn=fn.reshape(-1,3)[fi];mk=[x.get('uvs',.3) for x in me.materials];mi=np.empty(len(fs),int);me.polygons.foreach_get('material_index',mi);mk=np.array(mk)[mi][fi]
    for P,N,Q,S in REGN:
        d,i=cKDTree(P).query(v[li]);w=np.where((d<2e-4)&((fn*N[i]).sum(1)>.7))[0];cn[w]=N[i[w]]
        near=(d<3)&((fn*N[i]).sum(1)>.6);full=np.zeros(len(fs),int);np.add.at(full,fi,near.astype(int));w=near&(full[fi]==ft[fi])
        q=Q[i[w]]+np.einsum('nij,nj->ni',np.linalg.pinv(S.J(Q[i[w]])),v[li[w]]-P[i[w]]);uv[w]=q*mk[w][:,None]
    uvl.data.foreach_set('uv',uv.ravel());me.normals_split_custom_set([tuple(x) for x in cn]);print('  ',name,len(me.polygons),flush=True);return o
# ================================================================== upper pad
ZS=-7.6;_ys=PchipInterpolator([0,11.7,14.7,17.3,19.6,22,25,38,57,64.1],[116.25,115.95,114.4,112.35,111.45,111.1,110.9,110.8,110.5,109.6]);YS=lambda x:float(_ys(abs(x)))      # seam between pad and lower dash
XS=[0,11.7,14.7,17.3,22,30,38,44,47,55,59.7,64]
def mk_pad():
    # sections (y, z) from the edge under the windshield over the top to the seam; the last column also gives x: the dash gets narrower to the front, between the windshield posts
    c0=E_((71.4,6.0),(71.75,7.5),(73.6,9.5),(78,11.5),(85.4,12.1))+[(97,9.75),(102.7,9.05),(107.6,7.75),(111,5.8),(113.15,3.3),(114.5,0),(115.2,-2.9),(115.95,-6.3)]
    c12=E_((72.1,5.9),(72.45,7.4),(74,9.2),(78,11.2),(85.4,11.6))+[(97,8.75),(102.6,7.65),(107.2,5.5),(110.4,3.2),(112.8,.2),(114.4,-3),(115.15,-4.8),(115.8,-6.42)]
    p15=E_((72.5,5.8),(72.85,7.4),(74.6,9.2),(78.4,10.9),(85.4,11.0))+[(97,7.5),(102.5,6.2),(106.7,4.4),(109.5,1.7),(111.8,-1.4),(113.3,-4),(113.95,-5.5),(114.4,-6.75)]
    p17=E_((72.85,5.8),(73.2,7.4),(75,9.1),(78.8,10.55),(85.4,10.5))+[(97,6.9),(102.3,5.6),(106.2,3.9),(108.8,1.4),(110.8,-1.5),(111.8,-4),(112.2,-5.9),(YS(17.3),ZS)]
    p22=E_((73.85,5.7),(74.2,7.2),(76.1,8.9),(79.8,10.2),(85.4,10.0))+[(96.8,6.2),(102.2,4.95),(106,3.2),(108.4,.8),(110.1,-1.8),(110.9,-4.1),(111.2,-5.9),(YS(22),ZS)]
    p30=E_((75.9,5.4),(76.25,6.8),(77.8,8.45),(80.9,9.75),(85.9,9.6))+[(96.8,5.8),(102.2,4.5),(106,2.9),(108.4,.5),(110,-2),(110.75,-4.2),(110.95,-5.9),(YS(30),ZS)]
    p38=E_((77.6,6.0),(77.95,6.85),(79.3,7.8),(82.2,9.3),(86.6,9.5))+[(97,5.6),(102.3,4.3),(106,2.7),(108.4,.3),(110,-2.1),(110.7,-4.2),(110.9,-5.9),(YS(38),ZS)]
    p44=E_((79.9,6.3),(80.25,6.6),(81.4,7.5),(83.7,8.7),(87.4,9.1))+[(97.1,5.5),(102.3,4.23),(106,2.63),(108.4,.23),(110,-2.17),(110.7,-4.2),(110.87,-5.9),(YS(44),ZS)]
    p47=E_((82.5,5.6),(82.9,6.7),(83.9,8.0),(85.7,8.8),(88.2,8.95))+[(97.2,5.45),(102.3,4.2),(106,2.6),(108.4,.2),(110,-2.2),(110.7,-4.2),(110.85,-5.9),(YS(47),ZS)]
    p55=E_((86.35,5.6),(86.75,6.7),(87.8,7.55),(88.9,8.25),(90.4,8.55))+[(97.7,5.2),(102.3,4.05),(105.8,2.5),(108.1,.2),(109.7,-2.2),(110.4,-4.2),(110.6,-5.9),(YS(55),ZS)]
    p60=E_((89.6,5.0),(89.9,5.8),(90.35,6.35),(90.9,6.8),(91.7,7.1))+[(98,5.0),(102.2,3.9),(105.5,2.4),(107.8,.1),(109.4,-2.2),(110,-4.2),(110.2,-5.9),(YS(59.7),ZS)]
    end=[*[(x,y+4.6,z-2.4) for x,y,z in((61.2,90.75,4.2),(61.4,91.1,4.55),(61.6,91.5,4.8),(61.85,92.0,5.0),(62.1,92.9,5.2))],(63.2,99.9,3.45),(64.6,101.4,3.5),(65.0,104.5,2.1),(64.75,106.7,0),(64.4,108.3,-2.2),(64.15,109,-4.2),(64.1,109.35,-5.9),(64.1,YS(64.1),ZS)]
    H=[c0,c12,p15,p17,p22,p30,p38,p44,p47,p55,p60];H=[[(x,*q) for q in s] for x,s in zip(XS,H)]+[end];C=[[(-q[0],*q[1:]) for q in s] for s in H[:0:-1]]+H;X_=[-x for x in XS[:0:-1]]+XS
    r=np.array(p38);vs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]
    u,v,P=net(X_,vs,C,1.3,.9)
    B=Skin(u,v,P);q=B.UV;p0=B.p(q);n=B.n(q);SD=[]
    # raised pods of the four round vents, running forward into the pad
    for k,w in IF['vents'].items():SD.append((A(*w['center']),unit(A(*w['dir'])),5.0))
    def pod(p,c,d,Rf,wf=.14,rc=1.05):
        w=(p-c)@d;b=np.maximum(wf-w,0);t=A(-d[0]*.4,-1,.02);t=t/(-(t@d));ax=c+d*wf+b[:,None]*t
        ax=np.where((w<wf)[:,None],ax,c+d*w[:,None]);e=p-ax;e=e-(e@d)[:,None]*d;rho=np.linalg.norm(e,axis=1);qx=rho-(Rf+.07*np.minimum(b,9)-rc);qy=w-(wf-rc)
        return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-rc
    def g(h):
        o=h.copy();pp=p0+n*h[:,None]
        for c,d,R in SD:o=csg.smin(o,pod(pp,c,d,R)+np.maximum(0,c[1]-(14 if abs(c[0])<20 else 9)-pp[:,1])*.5,1.9)          # the pods fade out in the deep top
        return o
    lo,hi=np.full(len(q),-.6),np.full(len(q),7.)
    for _ in range(34):m=(lo+hi)/2;s=g(m)>0;hi=np.where(s,m,hi);lo=np.where(s,lo,m)
    P=p0+n*((lo+hi)/2)[:,None]
    def flat(P,c,d,w0,r0,r1):
        """even seat for a round part"""
        a=P-c;w=a@d;r=np.linalg.norm(a-w[:,None]*d,axis=1);f=(1-ss((r-r0)/(r1-r0)))*(np.abs(w-w0)<3);return P+d*((w0-w)*f)[:,None]
    P=P.reshape(*B.P.shape);P=odd(odd(P,1.2,0),1.5,1).reshape(-1,3)
    for c,d,R in SD:P=flat(P,c,d,.14,4.3,7.0)
    hz=at('dash.hazard');P=flat(P,A(*hz),A(*axis('dash.hazard')),.05,2.4,3.6)
    P=P.reshape(*B.P.shape);P=odd(odd(P,3,0),3.6,1).reshape(-1,3)
    for c,d,R in SD:P=flat(P,c,d,.14,4.35,5.9)
    P=flat(P,A(*hz),A(*axis('dash.hazard')),.05,2.4,3.7);P=P.reshape(*B.P.shape);return Skin(u,v,odd(odd(P,.8,0),1,1))
PAD=mk_pad();VE=PAD.v[-1];VF,VT=VE-17.4,VE-6.4;DV=VE-43.4                     # the face begins 17.4 above the seam, the top ends 6.4 above it
def circ(S,c,d,r,n):
    x,y,z=frame(d);c=V(c);return S.inv([c+(x*math.cos(a)+y*math.sin(a))*r for a in np.arange(n)*2*math.pi/n])
W_=23.72;NT=-2.76                                             # center panel plus its gap
def pxz(x,z):return PAD.xz([(x,z)],vmin=VF)[0]
def ucut(S,x0,x1,z0,zt,r,step=.5,**k):
    """points of a notch seen from behind: up at x0, over at height zt, down at x1 (rounded top corners r)"""
    L=smooth_loop([(x0,z0-9),(x0,zt),(x1,zt),(x1,z0-9)],[0,r,r,0],step);L=L[::-1] if (x0>x1) else L
    i=int(np.argmin(np.hypot(L[:,0]-x0,L[:,1]-(z0-9))));L=np.roll(L,-i,0)
    if abs(L[1][0]-x0)>.01:L=np.roll(L[::-1],1,0)
    L=np.array([p for p in L if p[1]>z0]);return S.xz(L,**k)
def NOTCH():
    L=smooth_loop([(W_/2,-20),(W_/2,NT),(-W_/2,NT),(-W_/2,-20)],[0,2.3,2.3,0],1.9);L=L[L[:,1]>-5.5];return sorted(L.tolist(),key=lambda p:math.atan2(p[1]+9.5,p[0]))
def pt(x,y):return PAD.xz([(x,y)],vmax=VT,c=(0,1))[0]           # place on the top, seen from above
def pz(x,z):return PAD.xz([(x,z)],vmin=VF)[0]                    # place on the face, seen from the seats
# seam of the instrument hood on the pad (x from its middle 36): over the top as seen from above, down the face as seen from the seats
HS_R=[(0,82.7),(4,82.2),(6.75,82.9),(8.2,84.4),(9.65,86.5),(11.5,89.5),(12.7,92.5),(13.9,96.6),(15.35,100.6),(16.5,104.6)];HF_R=[(17.45,1.1),(17.95,-1.4),(18.45,-4.2),(18.8,-6.3)]
HS_L=[(4,83.4),(6.7,84.5),(8.3,85.5),(9.95,87),(11.95,89.6),(13.5,92.5),(14.95,96.6),(16.1,100.6),(16.95,104.6)];HF_L=[(17.65,1.1),(18.05,-1.4),(18.5,-4.2),(18.8,-6.3)]      # in front it keeps a strip for the defroster slots
def hoodseam():
    """from the seam beside the center panel, over the top, down to the seam under the end vent"""
    P=[pz(36-a,z) for a,z in HF_R[::-1]]+[pt(36-a,y) for a,y in HS_R[::-1]]+[pt(36+a,y) for a,y in HS_L]+[pz(36+a,z) for a,z in HF_L];return cspline(P,1.3,False)
def padedge():
    """outline of the pad: ends, front, seam with the notches for the center panel and for the cluster under its hood"""
    b=ucut(PAD,W_/2,-W_/2,-5.0,NT,2.3,.95,vmin=VF);h=hoodseam()[::-1]
    o=[(-64,0),(64,0),(64,VE)];r=[1.6,1.6,1.0]
    for n,q in((h,.9),(b,.62)):o+=[(n[0][0],VE),*map(tuple,n),(n[-1][0],VE)];r+=[q]+[0]*len(n)+[q]
    L=smooth_loop(o+[(-64,VE)],r+[1.0],1.35);k=((L[:,1]<.02)|(L[:,1]>VE-.02))&(np.abs(L[:,0])<58);k&=np.roll(k,1)&np.roll(k,-1);return L[~(k&(np.arange(len(L))%2==0))]
def loops_of(c,step=.45,rmin=.3,dev=.03):
    """contours of a cross-section, outer first, with even points"""
    P=sorted((np.array(p) for p in c.to_polygons()),key=lambda p:-abs((p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum()));o=[]
    def thin(p,e):
        a,b=p[0],p[-1];d=b-a;L=np.linalg.norm(d);h=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/L if L>1e-9 else np.linalg.norm(p-a,axis=1);i=int(np.argmax(h))
        return np.vstack([thin(p[:i+1],e)[:-1],thin(p[i:],e)]) if h[i]>e and 0<i<len(p)-1 else np.vstack([a,b])
    for p in P:
        i=int(np.argmax(np.linalg.norm(p-p[0],axis=1)));k=np.vstack([thin(p[:i+1],dev)[:-1],thin(np.vstack([p[i:],p[:1]]),dev)[:-1]]);q=[k[0]]
        for a in k[1:]:
            if np.linalg.norm(a-q[-1])>rmin:q.append(a)
        if np.linalg.norm(q[-1]-q[0])<rmin:q.pop()
        o.append(ccw(dense(q,step)))
    return o
def soft(c,a,b=None):
    """round the corners of a cross-section: outer corners by a, inner corners by b"""
    b=a if b is None else b;J=m3.JoinType.Round;c=c.offset(-a,J,2,24).offset(a+b,J,2,24).offset(-b,J,2,24);return c
def long(pts,x0,x1,n,mat,sx=2.3,sy=1.98):
    """profile (y, z) drawn from x0 to x1 in n even steps"""
    pts=dense([np.array(p) for p in pts],sy);n=int(math.ceil((x1-x0)/sx));g=paint(cs(pts).extrude(x1-x0,n-1).transform(np.c_[A(0,1,0),A(0,0,1),A(1,0,0),A(x0,0,0)]),mat);KEEP.add(g.original_id());return g
def quad(rings,mat='dashhard'):
    """solid through a row of four-cornered (or more) sections, open row"""
    return paint(csg.loft(rings),mat)
def beam(rings,mat='dashhard'):
    """like quad(), with sections every 2.6 cm; stays as it is"""
    r=[np.array(q,float) for q in rings];o=[]
    for a,b in zip(r,r[1:]):n=max(1,int(math.ceil(np.linalg.norm(b-a,axis=1).max()/2.6)));o+=[a+(b-a)*k/n for k in range(n)]
    g=quad(o+[r[-1]],mat);KEEP.add(g.original_id());return g
def comp(g,c=()):
    """pieces of one moulding: each is cut by the cutters that reach it, then all are kept together"""
    o=[]
    for x in g:
        if x.original_id() in KEEP:o.append(x);continue
        b=x.bounding_box();k=[y for y in c if all(b[i]<y.bounding_box()[i+3] and y.bounding_box()[i]<b[i+3] for i in range(3))];x=cut(x,k) if k else x
        if not x.is_empty():o.append(x.simplify(5e-4))
    return Many(o)
class Many:
    """several closed pieces kept as one part, without cutting them against each other"""
    def __init__(s,g):s.g=[q for x in g for q in (x.g if isinstance(x,Many) else [x])]
    def simplify(s,t):return Many([x if x.original_id() in KEEP else x.simplify(t) for x in s.g])
    def to_mesh64(s):
        class R:pass
        r=R();v=[];t=[];r.run_original_id=[];r.run_index=[0];n=k=0
        for x in s.g:
            m=x.to_mesh64();a=np.array(m.vert_properties)[:,:3];b=np.array(m.tri_verts).astype(int);v.append(a);t.append(b+n);n+=len(a)
            for i,o in enumerate(m.run_original_id):r.run_original_id.append(o);r.run_index.append(k+int(m.run_index[i+1]))
            k+=3*len(b)
        r.vert_properties=np.vstack(v);r.tri_verts=np.vstack(t);return r
def tubeloop(rs,mat,keep=0):
    """closed collar from rings of equal length: r0 -> r1 -> ... -> back to r0"""
    n=len(rs[0]);i=np.arange(n);j=(i+1)%n;F=[]
    for k in range(len(rs)):p,q=k*n,((k+1)%len(rs))*n;F+=[np.c_[p+i,p+j,q+j],np.c_[p+i,q+j,q+i]]
    g=paint(solidof(np.vstack(rs),np.vstack(F)),mat);keep and KEEP.add(g.original_id());return g
def slot8(S,q,s,h,top,spin=0):
    """cutter for a slot"""
    q=np.atleast_2d(q);p,n=S.p(q)[0],S.n(q)[0];x=S.J(q)[0][:,0];x=unit(x-n*(x@n));a,b=s[0]/2,s[1]/2;return place(cs([(a,b),(-a,b),(-a,-b),(a,-b)]).extrude(h),p+n*(top-h),n,x)
def on_skin(S,q,s,h,mat,top=0,spin=0,bev=0):
    """small box sitting on (h>0) or behind the skin at q: sizes s along x-ish and down-ish, from top-h to top along the normal"""
    q=np.atleast_2d(q);p,n=S.p(q)[0],S.n(q)[0];x=S.J(q)[0][:,0];x=unit(x-n*(x@n));y=np.cross(n,x);c_,s_=math.cos(spin),math.sin(spin);x,y=x*c_+y*s_,y*c_-x*s_
    return paint(bx(p+n*(top-h/2),(s[0],s[1],h),np.c_[x,y,n],bev),mat)
# ------------------------------------------------------------------ passenger airbag cover
DOOR_OUT=ccw(cspline([pz(-20.8,-3.9),pz(-26,-4.0),pz(-34,-4.0),pz(-42,-3.9),pz(-46.4,-3.5),pz(-48.8,-1.9),pz(-49.3,.7),pt(-49.1,105.4),pt(-48.5,101),pt(-47.6,96.5),pt(-46.2,92.7),pt(-43.4,90.9),pt(-38,90.4),pt(-30,90.3),pt(-22,90.5),pt(-17,90.9),pt(-14.6,92.3),pt(-13.6,95),pt(-13.45,99),pt(-13.7,103),pt(-14.2,106.4),pz(-14.9,1.7),pz(-15.7,-.2),pz(-16.8,-1.9),pz(-18.35,-3.25)],1.2))
def mk_door():
    L=cspline([pz(-22.6,-1.5),pz(-30,-1.75),pz(-40,-1.75),pz(-45.4,-1.3),pz(-47.0,.9),pt(-46.6,101),pt(-45.4,96),pt(-42.6,93.2),pt(-36,92.7),pt(-24,92.8),pt(-18,93.4),pt(-16.2,96),pt(-16.1,101),pt(-16.9,105.6),pz(-18.2,.9),pz(-20,-.7)],.25);q=PAD.UV;ok=(q[:,0]<-9)&(q[:,0]>-53);d=np.full(len(q),9.);d[ok]=csg.poly2(q[ok],L)
    global CREASE
    R=[(shift(PAD,ccw(L),x)[::4],w) for x,w in((-.55,.95),(.12,.65),(.76,.65),(1.15,.95))];CREASE=(np.vstack([r for r,_ in R]),np.concatenate([np.full(len(r),w) for r,w in R]))
    a=-d;h=.32*ss((a+.45)/1.05)+.05*np.exp(-((a-.62)/.42)**2);P=(PAD.p(q)+PAD.n(q)*np.where(ok,h,0)[:,None]).reshape(PAD.P.shape);return Skin(PAD.u,PAD.v,P)
DOOR=mk_door()
# ================================================================== lower dash: skins
US=[0,1.2,3.1,6.2,8.9,11.6,14.8,17.8,20.8,23.8,26.8,29.8,32.8,39.8,46.8,53.9];VS=[0,3.2,6.8,10.4,14.6,19,23.2,27];X0=10.2
def HW(z):return 11.6-2.3*max(0,((ZR-z)/CT-7)/16.5)**2             # half width of the center panel (same line as dash_panel.py)
def mk_cheek(low):
    """strip beside the center panel, down to the console: rows from the seam to the floor side. low: how fast it falls away to the front beside it"""
    e=lambda z:HW(z)+.12;Z6=(-6.4,-9.6,-13.6,-17.8,-21.6,-25.3)
    C=[[(e(z),yp(z)+.12,z) for z in Z6]+[(9.55,yp(-28.9)-.6,-28.9),(10.6,117.6,-36.4)],[(e(z)+1.2,yp(z)+.12,z) for z in Z6]+[(10.95,yp(-28.9)-.6,-28.9),(11.5,117.6,-36.4)]]
    return C+[[(x,yp(z)+d,z) for x,z,d in r] for r in low]
def mk_low():
    # driver's side: soft corner, a flat field for the mirror switch at x 18.5, then the even face; numbers = x, z, distance in front of the plane of the center panel
    C=mk_cheek([[(14.7,-6.7,YS(14.7)-yp(-6.7)),(14.7,-9.7,-1.35),(14.55,-13.6,-1.5),(14.3,-17.8,-1.75),(14.0,-21.5,-1.9),(13.6,-25.3,-2.0),(12.75,-29.3,-2.6),(12.4,-36.4,-5.7)],
        [(17.3,ZS,YS(17.3)-yp(ZS)),(17.3,-10.2,-2.75),(17.25,-13.6,-3.2),(17.0,-17,-4.3),(16.2,-20.2,-5.5),(15.2,-24.3,-6.8),(13.9,-30,-7),(13.1,-36.4,-9.4)],
        [(19.8,ZS,YS(19.8)-yp(ZS)),(19.8,-10.4,-4.2),(19.8,-13.7,-4.9),(19.6,-16.7,-6.9),(18.7,-19.0,-9.6),(16.9,-22.6,-11.4),(15.3,-29.2,-12),(13.8,-36.2,-14)],
        [(22.3,ZS,YS(22)-yp(ZS)),(22.3,-10.6,-5.25),(22.3,-13.9,-6.5),(22.2,-16.8,-9.4),(21.8,-18.5,-12.7),(19.4,-20.3,-16.4),(16.8,-27.2,-17),(15.1,-34.8,-18.5)]])
    b=[(YS(30),ZS),(111.0,-10.8),(110.1,-14.1),(107.8,-17),(104.2,-18.8),(100.1,-19.7),(96.2,-20.0),(92.7,-20.0)];B=[(YS(30),ZS),(111.0,-10.8),(110.2,-14.3),(108.0,-17.4),(104.5,-19.8),(100.4,-21.4),(96.4,-22.2),(92.9,-22.4)]      # belly round the steering column
    for x in(25,28,31,34,37,40,43,50):
        w=float(ss((12.5-abs(x-35.5))/9));q=[((1-w)*a[0]+w*c[0],(1-w)*a[1]+w*c[1]) for a,c in zip(b,B)];X=[x]*8 if x>25 else [25.1,25.1,25.1,25.1,25,24.5,23.4,21.8];C.append([(k,*p) for k,p in zip(X,q)])
    C.append([(57,y-.25,z) for y,z in b]);C.append([(64.1,y,z) for y,z in((109.6,ZS),(109.8,-10.8),(108.9,-14.1),(106.6,-16.9),(103.2,-18.4),(99.3,-19.1),(95.6,-19.3),(92.3,-19.3))])
    return C
def seat(S,c,n,r0,r1):
    """a flat round field in a skin: middle c, normal n"""
    P=S.P.reshape(-1,3);a=P-c;w=a@n;r=np.linalg.norm(a-w[:,None]*n,axis=1);f=(1-ss((r-r0)/(r1-r0)))*(np.abs(w)<4);P=(P-n*(w*f)[:,None]).reshape(S.P.shape);return Skin(S.u,S.v,odd(odd(P,2,0),2,1),flip=S.sg<0,k=S.k)
LOWD=Skin(*net(US,VS,mk_low(),.9,1.0,du=.2),k=.3)
q_=LOWD.xz([(18.5,-12.6)],-1,18);MC,MD=LOWD.p(q_)[0],unit(np.mean([LOWD.n(LOWD.xz([(18.5+a,-12.6+b)],-1,18))[0] for a in(-1.8,-.9,0,.9,1.8) for b in(-1.8,0,1.8)],0));MD=unit(MD*A(.6,1,1));LOWD=seat(LOWD,MC,MD,2.6,5.2)       # field of the mirror switch
MC=LOWD.p(LOWD.xz([(18.5,-12.6)],-1,18))[0]
_c=mk_cheek([[(14.5,-6.7,YS(14.5)-yp(-6.7)),(14.5,-9.7,-1.45),(14.4,-13.6,-1.9),(14.15,-17.8,-2.6),(13.9,-21.5,-3.2),(13.5,-25.3,-3.6),(12.7,-29.3,-4.0),(12.4,-36.4,-6.5)],
    [(17.3,ZS,YS(17.3)-yp(ZS)),(17.3,-10.4,-4.8),(17.3,-13.6,-6.4),(17.0,-16.8,-9.3),(16.6,-19.6,-12.4),(16.0,-23.4,-16.6),(14.6,-29,-18),(13.6,-36.2,-19)],
    [(20.0,ZS,YS(20)-yp(ZS)),(20,-10.5,-5.6),(20,-13.8,-7.2),(19.6,-17.0,-10.4),(18.9,-19.9,-14.1),(17.7,-23.6,-18.8),(15.6,-29,-21),(14.3,-36.2,-22)]])
LOWP=Skin(*net([0,1.2,3.2,8.6,11.6],VS,[[(-x,y,z) for x,y,z in r] for r in _c],.9,1.0,du=.2),flip=True,k=.3)      # passenger side: cheek and the leaf beside the glovebox
def mk_gp():
    b=[(110.8,ZS),(111.05,-10.4),(110.4,-13.6),(108.2,-16.9),(105,-20.1),(101.6,-23.2),(98.6,-25.3),(95.4,-26.1)];o=[];dy=lambda x:YS(x)-110.8
    for x in(14,17.4,22,29,38,47,52,57,64.1):o.append([(-x,y+(YS(max(x,18.5))-110.8)*(1 if i<4 else .7),z) for i,(y,z) in enumerate(b)])
    r=np.array(b);vs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))];return Skin(*net([14,17.4,22,29,38,47,52,57,64.1],vs,o,1.2,1.0),flip=True,k=.3)
GP=mk_gp()                                                       # passenger side: glovebox door and the end piece
CSX=m3.CrossSection
def CP(L):c=CSX([ccw(np.array(L)).tolist()]);return c
def rect(a,b,c,d):return CSX([[(a,b),(c,b),(c,d),(a,d)]])
def dz(x,z):return LOWD.xz([(x,z)],vmin=-1,vmax=12)[0]
def dy_(x,y):return LOWD.xz([(x,y)],vmin=11,vmax=27,c=(0,1))[0]
# cut-out for the steering column, open to the cluster above it; driver's knee panel (manual 3119) round it: a horn on each side, wraps under the edge
CX=36.;CC=35.5
COLN=CP(smooth_loop([(CC-8.5-X0,-3),(CC+8.5-X0,-3),dz(CC+8.5,-11.6),dz(CC+8.3,-14.1),dz(CC+7.0,-16.0),dz(CC+4,-16.85),dz(CC,-17.0),dz(CC-4,-16.85),dz(CC-7.0,-16.0),dz(CC-8.3,-14.1),dz(CC-8.5,-11.6)],[0,0,3,2,2,4,4,4,2,2,3],.5))
KNEE=CP(cspline([dz(24.2,-12.0),dz(25.2,-12.2),dz(25.9,-14.8),dz(27.6,-17.0),dz(31.2,-18.0),dz(35.5,-18.2),dz(39.8,-18.0),dz(43.4,-17.0),dz(45.1,-14.8),dz(46.2,-11.9),dz(48.4,-11.15),dz(50.4,-11.35),dz(51.6,-12.7),dz(51.9,-14.6),dz(51.4,-16.6),dy_(50.6,103.6),dy_(48.8,99.5),dy_(45.4,96.7),dy_(40.8,95.4),dy_(35.5,95.1),dy_(30.4,95.4),dy_(26.6,96.7),dy_(24.2,99.5),dy_(23.3,103.4),dz(22.9,-16.6),dz(23.1,-14.4),dz(23.5,-12.7)],.35))
CL='cluster.';BK={'dash_upper':[],'dash_lower':[]}
for k in range(1,8):BK[J[f'{CL}hood_clip.{k}']['a']].append(k)       # which part holds which clip of the hood
# === BUILD
begin()
def path_at(L,pts):
    """points of an outline nearest to the wanted surface places, with the outline's turn angle there"""
    L=np.array(L);o=[]
    for p in pts:i=int(np.argmin(np.hypot(*(L-np.array(p)).T)));t=L[(i+1)%len(L)]-L[i-1];o.append((L[i],math.atan2(t[1],t[0])))
    return o
def seamline(S,v,xs,y0,y1,z0,z1):
    """flat shelf along the seam: xs = surface u values, y measured back from the skin, z from the seam"""
    r=[];m_=2.88 if y1-y0<.5 else 2.55;n=max(2,int(math.ceil((xs[-1]-xs[0])/m_))+1) if min(abs(x) for x in xs)>18.5 else 0
    xs=np.linspace(xs[0],xs[-1],n) if n else [a+(b-a)*k/q for a,b in zip(xs,xs[1:]) for q in[max(1,int(math.ceil((b-a)/m_)))] for k in range(q)]+[xs[-1]]
    for u in xs:p=S.p(A(u,v));r.append([(p[0],p[1]-y0,p[2]+z0),(p[0],p[1]-y0,p[2]+z1),(p[0],p[1]-y1,p[2]+z1),(p[0],p[1]-y1,p[2]+z0)])
    return quad(r)
_t=lambda a,b:(lambda f:lambda d:float(f(min(d,16.4))))(PchipInterpolator(a,b))
HY=_t([0,2.4,4,6.7,8.8,10.5,12.1,14.2,16,17],[82.9,83.1,83.5,84.5,84.6,84.6,84.8,85.5,86.7,87.5]);HZ=_t([0,6.7,8.8,10.5,12.1,14.2,16,17],[6.5,6.4,5.9,5.3,4.5,3.0,1.05,.2])          # front edge of the hood, y and z over the distance from its middle
WY=lambda d:max(83.7+1.7*(d/11)**2,HY(d)+.35)                    # rear face of the bulkhead behind the cluster
_hy=_t([0,2,4,5,6,7,8,9,10,11,12,14,17],[y+4.6 for y in(78.15,78.41,78.81,79.12,79.46,79.95,80.48,81.15,81.9,82.6,83.2,84.2,85.7)])      # front edge of the hood on the driver's side
_wy=_t([0,1.2,3,8,9,10,11,12,14,16,17],[y+4.6 for y in(79.1,79.45,80.35,81.35,81.8,82.25,82.75,83.2,84.2,85.2,85.7)])
WYX=lambda x:WY(CX-x) if x<CX else max(WY(x-CX),_wy(x-CX))     # on the driver's side .3 behind the cowl
WYT=lambda x:WY(CX-x) if x<CX else max(WY(x-CX),_hy(x-CX)+.35)        # the same face above the step, right behind the hood's front edge
XD=28.                                                           # the duct of the slots ends before the instrument hood: only 1 cm is left in front of it
VS_=2.35                                                         # the row of defroster slots, from the front edge
def outlet(s):
    """outline of the window outlet above an end vent, seen from above: round towards the middle, drawn out along the door"""
    return PAD.xz(smooth_loop([(s*57.3,99.7),(s*60.6,99.0),(s*62.2,101.0),(s*61.9,103.2),(s*58.3,103.0),(s*57.0,101.6)],[1.4,.8,.5,.4,1.2,1.2],.62),vmax=VT,c=(0,1))
def under():
    """space above the back of the pad on the driver's side: what stands behind the pad is cut off there. Under the instrument hood it begins below the hood's skin"""
    u=np.linspace(15,57,64);v=np.linspace(0,VT,56);q=np.stack(np.meshgrid(u,v,indexing='ij'),-1).reshape(-1,2);h=hoodseam();H_=np.vstack([[h[0][0],VE+5],h,[h[-1][0],VE+5]]);P=PAD.p(q)+PAD.n(q)*np.where(inside(q,H_),-.42,-.25)[:,None]
    P=P.reshape(64,56,3);P=np.concatenate([P[:,:1]-A(0,0,9),P],1);nu,nv=P.shape[:2];P=P.reshape(-1,3);k=len(P);F=[];I=np.arange(k).reshape(nu,nv)
    a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel();F+=[np.c_[a,b,c],np.c_[a,c,d],np.c_[c,b,a]+k,np.c_[d,c,a]+k];e=np.r_[I[:-1,0],I[-1,:-1],I[:0:-1,-1],I[0,:0:-1]];n=np.roll(e,-1);F+=[np.c_[n,e,e+k],np.c_[n,e+k,n+k]]
    return solidof(np.vstack([P,P+A(0,-5,5)]),np.vstack(F))
def upper():
    hz,hd=at('dash.hazard'),axis('dash.hazard');vents=list(IF['vents'].values())
    hole=[circ(PAD,w['center'],w['dir'],4.02,32) for w in vents]+[circ(PAD,hz,hd,2.2,32),shift(PAD,DOOR_OUT,-.07),outlet(1),outlet(-1)]
    g=[sheet(PAD,padedge(),hole,hrolls=[.17]*4+[.3]+[.45,.24,.24],roll=.26,hmin=.85,hmax=2.2,tol=.14,back=2.6,btol=.1,sag=.08,steps=[2,2,2,2,2,2,2,2,2])];c=[]
    for n_,w in IF['vents'].items():                             # even seat 0.3 thick with a round opening; on its back a place for each of the two clips
        o,d=A(*w['center']),unit(A(*w['dir']));ro=w['opening_d']/2;g.append(rev([(ro,-.3),(4.62,-.3),(4.3,0),(ro,0)],o,d,24));x=unit(np.cross(A(0,0,1),d));y=np.cross(d,x);R_=np.c_[x,y,d]
        for s_ in(-1,1):
            for t in(-1,1):g.append(bx(o+x*s_*4.12+y*t*.56-d*.42,(.95,.16,.34),R_))
            g.append(rod(o+x*s_*4.12-d*.46,o+x*s_*4.12-d*.2,.09,5))
    g.append(rev([(1.8,-1.5),(2.5,-1.5),(2.5,-.29),(2.2,-.29),(2.2,-1.3),(1.8,-1.3)],hz,hd,28))
    # airbag recess: wall, ledge with hook slots, pan, two brackets (manual 2921)
    D=DOOR_OUT;D2=D[::2];g+=[band(PAD,D2,(-.6,-.27),(-.25,-2.35),'dashpad',1),band(PAD,D2,(-.4,.33),(-1.0,-1.28),keep=1),sheet(PAD,shift(PAD,D[::4],-.45),T=.3,roll=0,steps=0,hmax=2.7,base=-2.12,hmin=2.4,tol=.9,back=1.0,mat='dashhard')]
    L=shift(PAD,D,.5);HK[:]=path_at(L,[pt(-21,92),pt(-30,92),pt(-40,92),pt(-47,99),pz(-48.5,-.5),pz(-43,-3.4),pz(-34,-3.4),pz(-25,-3.4),pz(-17.6,-1.6),pt(-14.5,100)])
    for u in(-26.5,-39.5):
        q=pt(u,99);g+=[on_skin(PAD,q,(2.2,3.4),.5,'steelblk',-1.75),on_skin(PAD,q+A(0,2.2),(2.2,1.4),.28,'steelblk',-1.95)];p,n=PAD.p(q),PAD.n(q);c.append(rod(p-n*2,p-n*1.5,.28,14))
    # seat of the instrument hood in front: ledge under its front edge, bulkhead behind the dials with clip slots, pin hole, arms of the 4 screws, opening for the wires
    n0=len(g);ZB=-5.85;r=[]
    for x in np.linspace(CX-16.35,CX+16.35,16):
        d=abs(x-CX);w=float(ss((d-6.5)/3));hy=HY(d) if x<CX else max(HY(d),_hy(d));yf=hy-.6-.4*w if x<CX else hy-.5;zh=float(PAD.p(pt(x,hy))[2]);zp=float(PAD.p(pt(x,yf))[2])-.16;zl=min(HZ(d)-.25-.35*ss((d-3)/6),zh-.5-.45*w);zp=max(zp,zl+.04);yw=WYX(x);yo=max(WY(d),hy+.35);zs=min(3.4,zl-.4);yo=max(yo,yw-.04) if zs<3.35 else yo;yw=max(yw,yo+.04);r.append([(x,yf,zp),(x,yf+.3,zp),(x,yf+.3,zl),(x,yo,zl),(x,yo+.02,zs),(x,yw,zs-.02),(x,yw,ZB),(x,yw-.3,ZB),(x,yw-.3,zs-.32),(x,yo-.3,zs-.3),(x,yo-.3,zl-.3),(x,yf,zl-.3)])      # steps back over the rear edge of the cowl
    g.append(quad(r));c.append(prism(rrect(7.4,2.9,.7,3),6,(CX+3,81.6,.2),(0,1,0),(1,0,0)))
    for s in(-1,1):                                               # the two ends of the bulkhead reach up to the pad
        x=CX+s*(16.45 if s<0 else 16.2);d=abs(x-CX);yw=WYX(x);P=[(yw-.4,float(PAD.p(pt(x,yw-.4))[2])-.16),(yw+1.6,float(PAD.p(pt(x,yw+1.6))[2])-.16),(yw,1.1),(yw,ZB+1.4),(yw-.4,ZB+1.4),(yw-.4,.6)];g.append(plate(P,.25,(x-.125,0,0),(0,1,0),(0,0,1)))
    for x in(CX-13,CX-4.5):                            # ribs on the front of the bulkhead
        d=abs(x-CX);yw=WY(d)-.12;g.append(plate([(yw,ZB+.1),(yw,HZ(d)-1.9),(yw-.9,HZ(d)-1.9),(yw-.9,1.6),(yw-.6,ZB+.1)],.2,(x-.1,0,0),(0,1,0),(0,0,1)))
    for k in BK['dash_upper']:                                    # slots run along y through the wall and a socket in front of it
        p,(a_,b_)=at(f'{CL}hood_clip.{k}'),J[f'{CL}hood_clip.{k}']['size'];e_=1.1 if k==1 else 1.5;yw=WYT(p.x) if k==1 else WYX(p.x);g.append(bx((p.x,yw-e_/2,p.z),(a_+.7,e_,b_+(.4 if k==1 else .6))));y0=min(p.y-1.1,yw-.4);c.append(bx((p.x,(y0+p.y+1.9)/2,p.z),(a_,p.y+1.9-y0,b_)))
    p=at(CL+'hood_pin');yw=WYT(p.x);g+=[rod((p.x,yw-1.1,p.z),(p.x,yw,p.z),.47,10),bx((p.x,yw-.17,p.z-.85),(.7,.3,1.7))];c.append(rod((p.x,yw-.9,p.z),p+V((0,1.2,0)),J[CL+'hood_pin']['size']/2,20))
    T_=[under(),sheet(PAD,smooth_loop([(-47.4,VS_-.55),(XD+.1,VS_-.55),(XD+.1,VS_+.5),(-47.4,VS_+.5)],.4,2.8),T=1.1,roll=0,steps=0,base=-.1,hmin=1.6,hmax=2.6,tol=.3,back=1)];REGN.pop();g[n0:]=[cut(x,T_) for x in g[n0:]]      # all of the seat stays under the skin of the pad and out of the duct
    for k in(1,2,3,4):
        i=f'{CL}boss.{k}';p,d=A(*at(i)),A(*axis(i));q=p-d*2.2;x=p[0]
        g.append(rev([(0,-2.3),(.66,-2.3),(.6,-.06),(.54,0),(0,0)],p,d,14));c.append(rod(p-d*1.3,p+d*.5,J[i]['size']/2,12))
        if k<3:                                                   # arm along the axis of the screw, out of the bulkhead, with a deep rib
            x1=x+(CX-x)/abs(CX-x)*2.4;t=(p[1]-WYX(x1)+.15)/d[1];e=p-d*t;e[0]=x1;up=np.cross((1,0,0),d);S1=lambda o,w,h0,h1:[o+A(sx*w,0,0)+up*h for sx,h in((-1,h0),(1,h0),(1,h1),(-1,h1))]
            g.append(beam([S1(q,.5,-.5,.5),S1(p-d*4,.5,-.5,.5),S1(e+(q-e)*.45,.5,-.55,.55),S1(e,.62,-.7,.7)]));g.append(beam([S1(p-d*3,.11,-.5,.5),S1(p-d*7,.12,-1.0,1.0),S1(e,.12,-1.3,1.3)]))
        else:                                                     # flat channel through a gap of the floor, over the crossbar to the bulkhead
            z0,z1=-8.22,-7.12;yb=WYX(x)-.28;F_=lambda y:1.0*float(ss((93.1-y)/4));g.append(csg.hull(bx((x,101.05,(z0+z1)/2),(1.3,.7,z1-z0),None,.08),rod(p-d*2.3,p-d*1.6,.6,20)))
            W=lambda x0,x1,a,b:[(x0,a),(x1,a),(x1,b),(x0,b)]
            for x0,x1,a,b in((x-.8,x+.8,z0,z0+.26),(x-.8,x-.57,z0+.1,z1),(x+.57,x+.8,z0+.1,z1)):g.append(beam([[(X_,y,Z_+F_(y)) for X_,Z_ in W(x0,x1,a,b)] for y in np.linspace(yb,101.1,9)]))
            for y in(89.2,92.1,96.6):g.append(bx((x,y,(z0+z1)/2+F_(y)),(1.3,.2,.8)))
            g.append(bx((x,yb+.14,-6.5),(1.6,.28,1.5)))
    for s,F in((-1,HF_R),(1,HF_L)):                               # flanges beside the hood, from the face to the front
        F=[(a,z) for a,z in F]+[(18.95,-7.5)];r=[]
        for a,z in F:x=CX+s*a;y=float(PAD.p(pz(x+s*.35,z))[1])-.25;r.append([(CX+s*(a+.2),y,z),(CX+s*(a+.42),y,z),(CX+s*(a+.42),104.9,z),(CX+s*(a+.2),104.9,z)])
        g.append(quad(r))
    # defroster slots under the windshield, cover of the middle bolt, outlets for the side windows (manual 3116)
    for s in(-1,1):
        for k in range(11 if s<0 else 6):c.append(slot8(PAD,(s*(6.6+k*3.9),VS_),(3.2,.55),1.4,.5))
        T3=outlet(s);g.append(sheet(PAD,shift(PAD,ccw(T3),-.3),T=.2,roll=0,steps=0,base=-1.0,hmin=1,tol=.1,mat='dashhard'));g.append(band(PAD,T3,(-.32,-.02),(-.2,-1.15)))
        for y,a,b in((99.95,57.6,61.3),(100.75,57.25,62.0),(101.55,57.1,62.05),(102.35,57.6,61.95)):q0,q1=pt(s*(a+.12),y),pt(s*(b-.4),y);g.append(on_skin(PAD,(q0+q1)/2,(b-a-.5,.16),.85,'dashhard',-.3))
    c.append(on_skin(PAD,(0,VS_+.2),(2.9,1.7),.14,'dashpad',.02));C2=on_skin(PAD,(0,VS_+.2),(2.7,1.5),.5,'dashhard',.03,bev=.1)
    g.append(sheet(PAD,smooth_loop([(-47.7,VS_-.6),(XD+.4,VS_-.6),(XD+.4,VS_+.55),(-47.7,VS_+.55)],.5,2.7),T=.25,roll=0,steps=0,base=-.95,hmin=1.6,hmax=2.6,tol=.3,back=1,mat='dashhard'))      # duct behind the slots
    g.append(band(PAD,smooth_loop([(-47.7,VS_-.6),(XD+.4,VS_-.6),(XD+.4,VS_+.55),(-47.7,VS_+.55)],.5,2.8),(-.05,.2),(-.25,-1.15)))
    # shelf that rests on the lower dash
    A1,A2,A3=(-62.3,-52,-40,-28,-19,-17,-15.5,-14,-13.1,-12.3),(12.3,13.1,14,15.5,16.4),(55.9,58,60,62.3)
    for r in(A1,A2,A3):g.append(seamline(PAD,VE,r,.3,1.75,.065,.32));0
    for r in((-62.3,-57,-52.4),(-17.4,-15.5,-14,-13.1,-12.3),A2,A3):g.append(seamline(PAD,VE,r,1.57,1.79,-.36,.1))
    for s in(-1,1):Yb=lambda x,z:float(PAD.p(pz(s*x,z))[1])-.75;g.append(quad([[(s*x,Yb(x,-6.3),-6.3),(s*x,Yb(x,-6.3)+.25,-6.3),(s*x,Yb(x,-5)+.25,-5),(s*x,Yb(x,-5),-5)] for x in(12.1,12.9,13.7,14.4)]))
    # sockets for the two top clips of the center panel
    b=[(W_/2,-6.24),(W_/2,-5.71),*map(tuple,NOTCH()),(-W_/2,-5.71),(-W_/2,-6.24)];q=np.array([(-x,(ZR-z)/CT) for x,z in b]);t=unit(np.gradient(q,axis=0));nn=np.c_[-t[:,1],t[:,0]];nn=nn if nn[len(nn)//2][1]<0 else -nn
    o=q+nn*.72;ow=np.array([(V(PAD.p(PAD.xz([(-a,ZR-v*CT)],vmin=VF),-.28)[0])-PO).dot(PN) for a,v in o]);PQ=lambda a,w:PP(a[0],a[1],w)
    IN=lambda i:.08 if abs(q[i][0])>11.3 and q[i][1]>-2.2 else .5                 # beside the panel's side walls the shelf stops short of them
    g.append(quad([[PQ(q[i]+nn[i]*.86,-1.36),PQ(q[i]+nn[i]*.86,-1.06),PQ(q[i]-nn[i]*IN(i),-1.06),PQ(q[i]-nn[i]*IN(i),-1.36)] for i in range(0,len(q))]));g.append(quad([[PQ(q[i]+nn[i]*.86,-1.3),PQ(q[i]+nn[i]*.86,ow[i]),PQ(q[i]+nn[i]*.58,ow[i]),PQ(q[i]+nn[i]*.58,-1.3)] for i in range(0,len(q))]))
    up,rt=-PD,V((-1,0,0));w0=(at('panel.clip_b1')-PO).dot(PN);g+=[paint(bx(PP(u*2.7,-2.65,w0-.17),(2.7,2.3,.34),np.c_[rt,up,PN]),'dashhard') for u in range(-3,4)]
    for u in(-8.6,-2.7,2.7,8.6):g.append(paint(bx(PP(u,-3.2,(w0-.52)/2),(.3,.6,abs(w0+.12)),np.c_[rt,up,PN]),'dashhard'))
    for k in('panel.clip_b1','panel.clip_b2'):p=at(k);g.append(paint(bx(p-PN*.45,(1.7,1.15,.8),np.c_[rt,up,PN]),'dashhard'));c.append(bx(p-PN*.4,(1.1,.6,2),np.c_[rt,up,PN],.02))
    # ribs under the top
    for x,a,b in((-54,7,24+DV),(-11.9,8,25+DV),(0,8,24+DV),(11.9,8,25+DV),(15.2,8,27+DV),(57,8,20+DV)):
        v=np.linspace(a,b,9);o,i=PAD.p(np.c_[np.full(9,x),v],-.3),PAD.p(np.c_[np.full(9,x),v],-1.6);g.append(plate([(p[1],p[2]) for p in o]+[(p[1],p[2]) for p in i[::-1]],.22,(o[:,0].mean(),0,0),(0,1,0),(0,0,1)))
    return Many([comp(g,c),C2])
HK=[]
def airbag_door():
    L=shift(PAD,DOOR_OUT,.07);g=[sheet(DOOR,L,T=.35,roll=.38,hmin=.85,hmax=2.3,tol=.11,back=3,feat=CREASE)]
    for q,a in HK:g+=[on_skin(PAD,q,(1.0,.2),1.66,'dashhard',-.04,a),on_skin(PAD,q,(1.0,.3),.3,'dashhard',-1.34,a)]
    for x in(-22,-34,-44):
        for y in(95,106):q=pt(x,y);p,n=PAD.p(q),PAD.n(q);g.append(paint(rod(p-n*2.1,p+n*.1,.42,10,.55),'dashhard'))
    q=np.atleast_2d(pt(-34,100.5));p,n=PAD.p(q)[0],PAD.n(q)[0];y=unit(np.cross(n,(1,0,0)));X=np.cross(y,n);g.append(beam([[p+X*a+y*b+n*c_ for b,c_ in((-2.6+e,-1.65),(0,-1.65),(2.6-e,-1.65),(2.6-e,.05),(0,.05),(-2.6+e,.05))] for a,e in((-6.5,.3),(-6.2,0),(6.2,0),(6.5,.3))],'steelblk'))
    return comp(g)
def emboss(name,s,S,q0,size,h,m):
    """raised letters that follow the skin; q0 = middle, reading direction towards the passenger's door"""
    o=text('t',s,(0,0,0),size,m,Matrix.Identity(3),.02);me=o.data;q0=np.array(q0);q=[v.co.z for v in me.vertices]
    for v in me.vertices:
        x,y,z=v.co;w=q0+A(-x,-y);v.co=V(S.p(w)+S.n(w)*(h if z>0 else -.03))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(q[v.index]<0 for v in f.verts)],context='FACES');bm.to_mesh(me);bm.free();me.update();o.name=name;return o
def hazard():
    p,d=at('dash.hazard'),axis('dash.hazard');R=np.c_[(-1,0,0),(0,-d.z,d.y),A(*d)]
    g=[paint(rev([(1.41,-1),(2.17,-1),(2.17,.02),(2.09,.14),(1.96,.18),(1.88,.15),(1.66,-.18),(1.5,-.26),(1.41,-.28)],p,d,30),'dashhard'),paint(rev([(0,-2.2),(1.44,-2.2),(1.44,-.5),(1.33,-.5),(1.33,.16),(1.28,.27),(1.17,.35),(.9,.42),(.5,.465),(0,.48)],p,d,26),'plastic')]
    for r,t in((.74,.075),(.40,.06)):
        T=lambda k:[(k*math.cos(math.radians(a)),k*math.sin(math.radians(a))-.06) for a in(90,210,330)]
        c=cs(smooth_loop(T(r),.06,2))-cs(smooth_loop(T(r-2*t),0,2));g.append(paint(c.extrude(.3).transform(np.c_[R,A(*p)+A(*d)*.195]),'printred'))
    for x in(-1,1):g.append(paint(bx(p-d*1.75+V((x*1.55,0,0)),(.7,1,.35),R),'plastic'))
    return comp(g)
DF=lambda z:1.5 if HW(z)>11.2 else .8
def cheek(S,s):
    """what stands behind the strip beside the center panel: return flange, mounting pad of the center frame, ribs, end with the console screw, bolt cover. s=1 driver"""
    g,c=[],[];xs=lambda x:s*x
    zz=np.r_[np.linspace(-6.42,-28.7,9),-30.5];fr_=lambda z,a,w:(xs(HW(z)+a),yp(z)+w*CT,z+w*ST_);lp=lambda z:-.96 if HW(z)>9.75 else -.87 if z>-29.4 else -.7
    sk=S.p(S.xz([(xs(HW(z)+.35),z) for z in zz],-1,26))[:,1];tw=lambda z:min(-.1,float(np.interp(-z,-zz,sk)-yp(z))/CT-.16)
    aa=lambda z,a:a+(.35 if z<-28.8 and a<0 else 0);bb=lambda z,b:b+(.9 if z<-26.2 and b==.3 else 0)
    for a,b,w0,w1 in((.13,.45,-.1,None),(-.3,.3,'l','m')):
        KQ=quad([[fr_(z,aa(z,a),lp(z) if w0=='l' else tw(z)),fr_(z,bb(z,b),lp(z) if w0=='l' else tw(z)),fr_(z,bb(z,b),lp(z)-(.18 if not -27.5<z<-24.5 else .07) if w1=='m' else min(-DF(z),tw(z)-.3)),fr_(z,aa(z,a),lp(z)-(.18 if not -27.5<z<-24.5 else .07) if w1=='m' else min(-DF(z),tw(z)-.3))] for z in (zz if w0=='l' else zz[zz>-28.9])]);KEEP.add(KQ.original_id());g.append(KQ)
    fj=at('dash.frame_l' if s>0 else 'dash.frame_r');xf=abs(fj.x);z0,z1=fj.z+8,fj.z-8
    t=lambda z:min(fj.y+5.2,yp(z)-1.9);zl=np.linspace(z1,z0,7)                                             # pad of the center frame, laid in tiles
    hs=[cs([(y+.2*math.cos(k),z+.2*math.sin(k)) for k in np.arange(8)*math.pi/4]) for y in(fj.y-2.7,fj.y+2.0) for z in(z0-2.0,z1+1.35)];pd_=cs([(fj.y-4,a) for a in zl]+[(t(a),a) for a in zl[::-1]])
    for h_ in hs:pd_=pd_-h_
    for q in polys(pd_):g.append(slab(q,.4,(xf if s>0 else -xf-.4,0,0),(0,1,0),(0,0,1)))
    u=np.linspace(.35,9.5,10) if s>0 else np.linspace(.35,8.2,10);vv=np.linspace(0,26,160);y0=fj.y-3.9
    for z in(-8.9,-14.9,-19.6,-24.4):                             # ribs from the pad to the strip
        o=[]
        for a in u:
            r_=[]
            for zc in(z-.05,z+.3):
                P=S.p(np.c_[np.full(160,a),vv],-.42);i=int(np.argmax(P[:,2]<zc));r_.append(P[i] if i and abs(P[i][2]-zc)<.4 else None)
            if any(q is None for q in r_):break
            q=min(r_,key=lambda q:q[1])
            if abs(q[0])<(15.4 if z>-18 else 13.9) and q[1]>y0+1.5 and (not o or abs(q[0])>o[-1][0]+.1):o.append((abs(q[0]),q[1]))
        if len(o)<3:continue
        o=[(xf+.1,y0)]+[(xf+.1,yp(z)-1.35),(HW(z)+.3,yp(z)-.9)]+o+[(o[-1][0]-1.2,y0 if z>-20 else y0+1.6)];g.append(paint(cs([(xs(x),y) for x,y in o]).extrude(.25).translate((0,0,z)),'dashhard'))
    c.append(bx((xs(10.78),117.985,-27.15),(.6,.5,1.15)))          # room for the corner of the center frame
    p=at('console.screw_side_l' if s>0 else 'console.screw_side_r');X=V((s,0,0));q=p-X*.38;w=lambda a,b:(p.y+a,p.z+b);tp=smooth_loop([w(-6.1,-1.5),w(1.1,-1.5),w(1.6,-.3),w(.9,2.3),w(-6.1,2.9)],.7,.6);g+=[slab([tp,[w(.21*math.cos(k),.21*math.sin(k)) for k in np.arange(12)*math.pi/6]],.34,(11.38 if s>0 else -11.72,0,0),(0,1,0),(0,0,1)),rod(q-X*1.2,q,.6,14)];c.append(rod(p-X*2,p+X*.6,.21,14))
    q=S.inv([(xs(14.4),111.5,-29.6)])[0];COV.append(on_skin(S,q,(2.6,2.4),.5,'dashhard',.07,bev=.07));c.append(on_skin(S,q,(2.78,2.58),.12,'dashhard',.02))
    return g,c
COV=[]
def cap(S,ue,s):
    """end of the dash at the door with the two square bolt covers"""
    q=np.c_[np.full(26,s*63.9),np.linspace(24.5+DV,VE-.2,26)];a=PAD.p(q)-unit(PAD.n(q)*A(0,1,1))*.52;b=S.p(np.c_[np.full(10,ue),np.linspace(.3,S.v[-1]-.4,10)],-.12);x=63.7 if s>0 else -63.94
    P=[(p[1],p[2]) for p in a]+[(p[1],p[2]) for p in b]+[(93.6,-16.5),(94.4,-9),(97.6,-1)];pc=cs(P);BC=((100.6,-1.2),(98.2,-14.6))
    for y,z in BC:pc=pc-cs([(y+a*1.29,z+b*1.19) for a,b in((1,1),(-1,1),(-1,-1),(1,-1))])
    g=[slab(q,.24,(x,0,0),(0,1,0),(0,0,1)) for q in polys(pc)];c=[]
    for y,z in BC:
        X=s*63.94;c.append(bx((X,y,z),(.24,2.58,2.38),None,.02));COV.append(paint(bx((X-s*.12,y,z),(.36,2.4,2.2),None,.1),'dashhard'));g.append(bx((s*63.62,y,z),(.24,3.0,.4)));COV.append(paint(bx((X+s*.05,y,z-.8),(.1,.8,.14),None,.03),'dashhard'))
    for y,z,d in((104,-12,5),(98.5,-8,5)):g.append(bx((s*62.95,y,z),(1.6,d,.3)))
    return g,c
LEAF=[(-18.55,-8.05),(-18.85,-10),(-18.95,-12.2),(-18.85,-14.6),(-18.55,-17.0),(-18.0,-19.2),(-17.3,-21.4),(-16.6,-23.4)]      # gap between glovebox and leaf, from both photos
q_=GP.xz([*LEAF,(-16.2,-24.6)],-1,24);r_=GP.xz([(-50.75,-24.4),(-51.2,-19),(-51.5,-14),(-51.7,-8.05)],-1,24);VB=float(GP.xz([(-34,97.2)],14,27,(0,1))[0][1])
GDOOR=soft(CP([*q_,(16.1,VB),(50.4,VB),*r_]),.45)
def wall(P,t):
    """open outline (y, z) with thickness t to its right, as one closed outline"""
    P=np.array(P,float);d=np.gradient(P,axis=0);n=unit(np.c_[d[:,1],-d[:,0]]);return np.vstack([P,(P+n*t)[::-1]])
SHZ=-8.65                                                       # top of the ledge under the instrument hood
def lower():
    """the lower dash: driver's side, two cheeks, leaf beside the glovebox, glovebox recess, end pieces"""
    g,c=[],[];JR=m3.JoinType.Round
    # ---- driver's side in one sweep from the cheek to the door
    mc,md=A(*MC),A(*MD);xa=unit(A(1,0,0)-md*md[0]);za=np.cross(xa,md);za=-za if za[2]<0 else za                      # place of mirror_switch: joint of the mirror job
    sq=lambda w,r,st:smooth_loop([(a*w/2,b*w/2) for a,b in((1,1),(-1,1),(-1,-1),(1,-1))],r,st);ms=LOWD.inv([mc+xa*a+za*b for a,b in sq(5.02,.5,.8)])
    ue=53.75;D=soft(CP(smooth_loop([(0,.15),(4.6,.15),(6.75,.07),(6.95,1.02),(54.75-X0,1.02),(54.95-X0,.07),(ue,.07),(ue,26.7),(0,26.7)],[0,0,0,0,0,0,0,2.2,2.2],.6))-COLN-KNEE.offset(.05,JR,2,24),.45,.4)
    SW=[LOWD.xz(smooth_loop([(a,-9.15),(b,-9.15),(b,-11.75),(a,-11.75)],.45,.7),-1,16) for a,b in((54.6,58.7),(59.4,63.2))]        # the two switch places under the end vent
    L=loops_of(D,1.6);g.append(sheet(LOWD,L[0],[*L[1:],ms,*SW],hrolls=[.22]*(len(L)-1)+[.2,.15,.15],T=.34,roll=.24,hmin=.85,hmax=2.25,tol=TOL*2.9,back=2.8,steps=2,sag=.03,mat='dashhard'))
    R=np.c_[xa,za,md] if np.linalg.det(np.c_[xa,za,md])>0 else np.c_[-xa,za,md];o4,i4=cs(sq(5.5,.5,.8)),cs(sq(4.4,.25,.8));f=cut(union([(o4-i4).extrude(1.45).translate((0,0,-1.8)),(cs(sq(4.93,.4,.8))-i4).extrude(.4).translate((0,0,-.41))]),[MF.cube((4.9,.96,.97),True).translate((0,y,-.81)) for y in(-1.12,1.12)]).transform(np.c_[R,mc]);g.append(paint(f,'dashhard'))
    for l,(a,b),k in zip(SW,((54.6,58.7),(59.4,63.2)),(0,1)):
        g.append(band(LOWD,l,(-.32,.03),(.09,-.2)));q=dz((a+b)/2,-10.45);g.append(on_skin(LOWD,q,(b-a+.3,2.9),.25,'dashhard',-.42));m_=(b-a)/2
        if k==0:                                                  # toward the middle of the car: blank with the roller of the panel lights
            g.append(on_skin(LOWD,q+A(.92,0),(1.95,2.2),.3,'dashhard',-.12,bev=.08));g.append(on_skin(LOWD,q+A(-1.05,0),(1.55,1.9),.3,'panelblk',-.22,bev=.05));p,n=LOWD.p(q+A(-1.05,0)),LOWD.n(q+A(-1.05,0));X=A(1,0,0);up=unit(np.cross(n,X))
            g.append(paint(csg.rod(p-n*.72-up*.78,p-n*.72+up*.78,.72,28),'panelblk'))
            for j in range(-3,4):an=j*.2;d=n*math.cos(an)+X*math.sin(an);g.append(paint(bx(p-n*.72+d*.72,(.07,1.5,.07),np.c_[np.cross(up,d),up,d]),'panelblk'))
        else:                                                     # toward the door: blank half and push button of the headlamps
            g.append(on_skin(LOWD,q+A(.9,0),(1.75,2.2),.3,'dashhard',-.12,bev=.08));g.append(on_skin(LOWD,q+A(-.92,0),(1.65,2.2),.36,'panelblk',-.05,bev=.12))
    # ledge behind the knee panel with places for its tabs and pins
    LG=soft((KNEE.offset(.5,JR,2,24)-KNEE.offset(-.95,JR,2,24))-COLN.offset(.35,JR,2,24),.12,.12)
    for a in soft((KNEE.offset(.45,JR,2,24)-KNEE.offset(.2,JR,2,24))-COLN.offset(.35,JR,2,24),.05).decompose():
        l=loops_of(a,3,.4,.06);g.append(sheet(LOWD,l[0],l[1:],T=.4,roll=0,steps=0,base=-.28,hmin=2,tol=.3,back=1.2,mat='dashhard'))
    for a in LG.decompose():
        l=loops_of(a,3,1.1,.12);g.append(sheet(LOWD,l[0],l[1:],T=.26,roll=0,steps=0,base=-.58,hmin=2,tol=.3,back=1.2,mat='dashhard'))
    K=loops_of(KNEE.offset(-.5,JR,2,24),.5)[0]
    KT[:]=[(q,a,k) for (q,a),k in zip(path_at(K,[dz(24.0,-13.0),dz(49.6,-11.4),dz(51.8,-15.2),dz(22.9,-16.5),dz(51.5,-12.6),dz(23.1,-14.6)]),'AACCBB')]
    for q,a,k in KT:c.append(on_skin(LOWD,q,(1.7,.5) if k!='B' else (.72,.72),1.0,'dashhard',-.3,a))
    sj,sd=at('dash.lower_panel_screw'),axis('dash.lower_panel_screw');ks=sheet(LOWD,loops_of(soft(KNEE,.3),1.5)[0],T=.47,roll=.05,steps=1,hmin=.8,base=.05);REGN.pop();g+=[x-ks for x in(rod(sj-sd*1.5,sj,.58,20),bx(sj-sd*.9+V((0,-1.2,.1)),(1.8,4.6,.3)),bx(sj-sd*.9+V((0,-1.2,.5)),(.25,4.6,.9)),bx((sj.x,95.45,sj.z+.55),(1.8,.6,1.1)))];c.append(rod(sj-sd*1.4,sj+sd,.22,14));c.append(rod(sj,sj+sd*2,.95,24))
    # ---- passenger's side: cheek with the leaf, end piece, recess
    lf=LOWP.xz([(LEAF[0][0]+.11,-7.7),*[(a+.1,b+.05) for a,b in LEAF[1:]]],-1,24);lf[0][1]=.07;e_=lf[-1]
    P=soft(CP([(0,.07),*lf,(e_[0]-.1,e_[1]+1.3),(9.0,22.4),(8.6,24.4),(7.6,26.0),(2.4,26.6),(.6,26.0),(0,24.6)]),.5,.6);g.append(sheet(LOWP,loops_of(P,1.6)[0],T=.28,roll=.24,hmin=.72,tol=TOL*2.3,back=2.8,steps=2,sag=.03,mat='dashhard'))
    E=soft(CP(smooth_loop([(50,.07),(63.95,.07),(63.95,GP.v[-1]-.2),(50,GP.v[-1]-.2)],[0,0,2.2,.0],.6))-GDOOR.offset(.11,JR,2,24),.45);g.append(sheet(GP,loops_of(E,2)[0],roll=.24,hmin=1.2,tol=TOL*3,back=2,steps=2,mat='dashhard'))
    pj=at('dash.glovebox_pin_l');out=cspline([(109.9,-8.0),(108.4,-7.75),(107.2,-6.7),(105.4,-5.7),(102.8,-5.3),(99.8,-5.6),(97,-6.9),(94.9,-9.0),(93.7,-11.7),(93.3,-14.7),(93.2,-18),(93.2,-21.5),(93.5,-24.0),(94.6,-24.85),(96.6,-25.0)],2.3,False)
    x0,x1=-18.75,-50.2;g.append(paint(cs(wall(out,-.28)).extrude(x0-x1,15).transform(np.c_[A(0,1,0),A(0,0,1),A(1,0,0),A(x1,0,0)]),'dashhard'));KEEP.add(g[-1].original_id())
    for x in(x0-.02,x1-.28):
        X_=x if x<-30 else x-.3;fr=[(p[1],p[2]) for p in GP.p(GP.xz([(X_,z) for z in(-23.5,-20,-16.5,-13,-9.6)],-1,24),-.84)]
        pr=at('dash.glovebox_pin_r');w=cs([*map(tuple,out),*fr,(109.9,-8.1)])
        if x<-30:w=w-cs([(pr.y+.46*math.cos(k),pr.z+.46*math.sin(k)) for k in np.arange(14)*math.pi/7])-cs([(pr.y-.46,pr.z),(pr.y+.46,pr.z),(pr.y+.46,pr.z-2),(pr.y-.46,pr.z-2)])
        g+=[slab(q,.3,(x,0,0),(0,1,0),(0,0,1)) for q in polys(w)]
    v1,v2=[float(GP.xz([(-34,z)],-1,27)[0][1]) for z in(-24.9,-25.6)];ST=(GDOOR.offset(.5,JR,2,24)-(GDOOR.offset(-.55,JR,2,24)-(GDOOR-GDOOR.offset(-1.3,JR,2,24)^rect(48,-5,60,30))))^(rect(14.7,.03,20.2,v1)+rect(50.2,.03,53,v2))       # strips behind the two side gaps of the glovebox
    for a in(*ST.decompose(),):g.append(sheet(GP,loops_of(a,2.5,.4,.04)[0],T=.25,roll=0,steps=0,base=-.39,hmin=1.5,tol=.2,back=1.2,mat='dashhard'))
    # bearings of the glovebox pins
    pr=at('dash.glovebox_pin_r');X=V((1,0,0));xb=pj.x+.55;yb_=float(LOWP.p(LOWP.xz([(xb+a,pj.z+b) for a in(-.2,.2) for b in(-.5,.5)],-1,26))[:,1].min())-.15
    g+=[rod(pj,pj+X*1.1,.6,14),rod(pr,pr-X*1.1,.6,14),bx((xb,(pj.y-1.2+yb_)/2,pj.z),(.5,yb_-pj.y+1.2,1.2)),plate([(p[1],p[2]) for p in GP.p(GP.xz([(-51.8,y) for y in(95.9,97.2,98.5,99.8,101)],10,27,(0,1)),-.25)]+[(100.4,-22.9),(99.4,-23.1),(97.9,-23.1)],1.5,(-52.5,0,0),(0,1,0),(0,0,1))];c+=[rod(pj-X*.6,pj+X*1.6,.42,16),rod(pr+X*.6,pr-X*1.6,.42,16),rod(pj-X*1.6,pj,.8,20),rod(pr,pr+X*.7,.8,20)]
    # latch loop
    lx,ly,lz=-37.6,108.65,2.4;g.append(paint(csg.pipe([(lx+a,ly,b+lz) for a,b in((1,-10.4),(1,-11.35),(.92,-11.6),(.7,-11.72),(0,-11.74),(-.7,-11.72),(-.92,-11.6),(-1,-11.35),(-1,-10.4))],.17,8,1),'chrome'));g.append(paint(bx((lx,ly,-10.67+lz),(3.2,1.1,.14)),'steelblk'))
    LOOM=lambda k:max(float(at(f'cluster.loom_clip.{k}').y),95.6)      # the tube of the crossbar ends at car y 87.9: the plates for the wires stand behind it, at car y 91
    # floor of the binnacle: between the legs of the hood, tabs for its lower clips, wire openings, plates for the clips of the wires
    hw=lambda y:13.25+(y-88.1)*.4;yf=83.9;yr=100.02
    sh=cs(smooth_loop([(CX-hw(yf),yf),(CX+hw(yf),yf),(CX+hw(yr),yr),(CX-hw(yr),yr)],[.6,.6,.6,.6],99));ho=[cs(rrect(3.0,2.7,.6,2)).translate((float(at(f'cluster.loom_clip.{k}').x),LOOM(k)-.133)) for k in('left','right')];zc={k:float(at(f'cluster.hood_clip.{k}').z)-J_[f'cluster.hood_clip.{k}']['size'][1]/2-.1 for k in BK['dash_lower']};zt=max(zc.values())
    low=[k for k in zc if zc[k]<zt-.05];PK={k:cs(smooth_loop([(at(f'cluster.hood_clip.{k}').x+a,b) for a,b in((-.92,98.2),(.92,98.2),(.92,101.1),(-.92,101.1))],[.25,.25,0,0],9)) for k in low}      # lower clips sit in small pockets of the floor
    gr=cs([(-.92,yf-1),(.92,yf-1),(.92,101.1),(-.92,101.1)]);gs=[gr.translate((float(at(f'cluster.boss.{k}').x),0)) for k in(3,4)];fl=sh-ho[0]-ho[1]-gs[0]-gs[1]
    for k in low:fl=fl-PK[k]
    for q in polys(fl):g.append(slab(q,.28,(0,0,zt-.28),(1,0,0),(0,1,0)))
    for k in(3,4):                                                # bridges under the two gaps, clear of the channels of the pad
        x=float(at(f'cluster.boss.{k}').x)
        for y in(95.0,99.2):g.append(plate([(x-1.5,zt-.1),(x-1.15,zt-.1),(x-1.15,-8.4),(x+1.15,-8.4),(x+1.15,zt-.1),(x+1.5,zt-.1),(x+1.5,SHZ),(x-1.5,SHZ)],.8,(0,y+.8,0),(1,0,0),(0,0,1)))
    rm=sh-sh.offset(-.28,JR,2,12)-gs[0]-gs[1]
    for k in low:
        o_=PK[k].offset(.24,JR,2,16)^sh;rm=rm-o_;z0=zc[k]-.28;g.append(paint(o_.extrude(zt-.28-z0).translate((0,0,z0))-PK[k].extrude(3).translate((0,0,zc[k])),'dashhard'))
    for q in polys(rm):w=paint(cs(dense(q[0],2.8)).extrude(.2).translate((0,0,zt-.45)),'dashhard');KEEP.add(w.original_id());g.append(w)
    for k in BK['dash_lower']:
        p,(a_,b_)=at(f'cluster.hood_clip.{k}'),J_[f'cluster.hood_clip.{k}']['size'];x=p.x;w=a_/2+.42;h=p.z+b_/2+(.1 if k in low else .34);zk=zc[k]      # a low top at the pockets: the case of the cluster passes .06 above
        g.append(plate([(x-w,zk-.15),(x+w,zk-.15),(x+w,h-.25),(x+w-.25,h),(x-w+.25,h),(x-w,h-.25)],.3,(0,100.08,0),(1,0,0),(0,0,1)));c.append(bx(p,(a_,1.2,b_)))
        for t in(-1,1):g.append(plate([(99.8,zk-.1),(98.8,zk-.1),(99.8,h-.35)],.16,(x+t*(w-.1)-.08,0,0),(0,1,0),(0,0,1)))
    for k in('left','right'):
        i=f'cluster.loom_clip.{k}';p,d=A(*at(i)),A(*axis(i));p[1]=LOOM(k);h=p+A(0,.55,-1.5);X=A(1,0,0);up=np.cross(X,d);up=up if up[2]>0 else -up;L=(zt-.15-p[2])/up[2]
        e0,e1=(-.45,1.45) if k=='right' else(-1.45,.45)
        zz_=np.cross(X,up);g.append(slab([smooth_loop([(e0,-2.0),(e1,-2.0),(e1+(.25 if k=='right' else .1),L),(e0-(.1 if k=='right' else .25),L)],[.4,.4,0,0],.8),[((h-p)@X+J_[i]['hole_size']/2*math.cos(a),(h-p)@up+J_[i]['hole_size']/2*math.sin(a)) for a in np.arange(12)*math.pi/6]],.28,p-(d*.28 if zz_@d>0 else 0),X,up))
        for t in(e0+.15,e1-.15):g.append(quad([[p+X*(t+a)+up*v-d*w for a,w in((-.08,.2),(.08,.2),(.08,.2+e),(-.08,.2+e))] for v,e in((-1.6,.1),(L,1.0))]))
    # step from the floor down to the ledge under the hood, ledge back to the face on both sides of the column
    for a,b in((17.75,CC-8.5),(CC+8.5,54.4)):
        ys=lambda x:float(LOWD.p(dz(x,-9.0))[1])-.12;xx=np.linspace(a,b,5);g.append(slab([[(a,99.5),(b,99.5)]+[(x,ys(x)) for x in xx[::-1]]],.26,(0,0,SHZ-.26),(1,0,0),(0,1,0)))
        g.append(plate([(a+.3,SHZ-.2),(b-.45*(b>50),SHZ-.2),(b-.45*(b>50),zt-.15),(a+.3,zt-.15)],.26,(0,99.76,0),(1,0,0),(0,0,1)))
        for x in((a+.6,a+4.8,b-.12) if a<30 else (a+.12,b-4.8,b-.6)):g.append(plate([(99.7,SHZ-.2),(ys(x)-.05,SHZ-.2),(ys(x)-.05,SHZ-1.5),(107,SHZ-1.2),(99.7,SHZ-.7)],.22,(x-.11,0,0),(0,1,0),(0,0,1)));g.append(plate([(99.6,SHZ-.2),(99.6,zt-.2),(96.1,zt-.2),(96.1,zt-.6)],.22,(x-.11,0,0),(0,1,0),(0,0,1)))
    # shelf under the seam of the pad
    for S,r,b in((LOWD,(1.4,2.2,3,4,5,6.6),0),(LOWD,(45.1,47,50,53),0),(LOWP,(1.4,2.2,3,4.2,5.5,7,8.4),0),(GP,(18.9,24,32,40,50.2),1),(GP,(50.1,52,55,59,63.2),0)):g.append(seamline(S,.07,r,.95 if b else .32,1.8 if b else 1.35,-.32,-.05 if S is GP else -.17))
    g.append(beam([[(x,113.4,-32.9),(x,115.2,-32.9),(x,115.2,-32.65),(x,113.65,-32.65),(x,113.65,-32.15),(x,113.4,-32.15)] for x in(-11.55,11.55)]))
    for s,S,ue in((1,LOWD,53.0),(-1,GP,63.2)):
        a,b=cheek(LOWD if s>0 else LOWP,s);g+=a;c+=b;a,b=cap(S,ue,s);g+=a;c+=b
    return Many([comp(g,c),comp(COV)])
KT=[]
def knee():
    L=loops_of(soft(KNEE,.3),1.6)[0];g=[sheet(LOWD,L,T=.29,roll=.22,hmin=.7,tol=TOL*2.4,back=2.4,steps=2,mat='dashhard')];c=[]
    sj,sd=at('dash.lower_panel_screw'),axis('dash.lower_panel_screw');g.append(paint(rev([(0,.03),(1.35,.03),(1.3,.1),(.95,.36),(.86,.42),(0,.42)],sj,sd,18),'dashhard'));c+=[rod(sj-sd*1.9,sj+sd*2,.29,16)]
    for q,a,k in KT:
        if k=='A':g+=[on_skin(LOWD,q,(1.35,.24),1.3,'dashhard',-.24,a),on_skin(LOWD,q+A(math.sin(a),-math.cos(a))*.3,(1.35,.7),.2,'dashhard',-1.34,a)]
        elif k=='C':g+=[on_skin(LOWD,q,(1.2,.24),1.1,'dashhard',-.24,a),on_skin(LOWD,q,(1.2,.42),.2,'dashhard',-1.0,a)]
        else:p,n=LOWD.p(q),LOWD.n(q);g+=[paint(rod(p-n*1.1,p-n*.25,.3,10),'dashhard'),paint(rod(p-n*1.45,p-n*1.1,.12,10,.3),'dashhard')]
    for x,a,b in((27,11.7,20),(31.5,12.6,20.5),(39.5,12.6,20.5),(44,11.7,20),(48.5,6.4,17)):                                         # stiffening ribs on the back
        v=np.linspace(a,b,7);o,i=LOWD.p(np.c_[np.full(7,x-X0),v],-.25),LOWD.p(np.c_[np.full(7,x-X0),v],-.8);g.append(plate([(p[1],p[2]) for p in o]+[(p[1],p[2]) for p in i[::-1]],.18,(x,0,0),(0,1,0),(0,0,1)))
    return comp(g,c)
def screw(p,d,L,r=.25,m='steelblk'):
    """pan head screw with cross recess and washer; p = where the head sits"""
    p,d=V(p),V(d).normalized();h=rev([(0,.34),(.3,.33),(.45,.25),(.52,.1),(.52,.05),(.66,.05),(.68,.02),(.68,0),(0,0)],p,d,14);x,y,_=frame(d);R=np.c_[x,y,d]
    h=h-union([bx(p+d*.34,(.52,.1,.34),R,.01),bx(p+d*.34,(.1,.52,.34),R,.01)]);return Many([paint(h,m),csg.thread(p+d*.02,p-d*L,r,.5,m,7)])
def glovebox():
    O=GDOOR;H=lambda P:[(x,z+2.3) for x,z in P]
    hx=GP.xz(smooth_loop(H([(-28.9,-17.15),(-32.9,-13.95),(-40.9,-13.85),(-39.9,-15.6),(-36.3,-17.2)]),[.3,1.3,.7,1.2,.8],.85),-1,16)
    g=[sheet(GP,loops_of(O,1.8)[0],[hx],T=.33,roll=.26,hrolls=[.22],hmin=.8,hmax=2.55,tol=TOL*2.4,back=2.4,steps=2,mat='dashhard')];c=[]
    g+=[band(GP,hx,(-.35,-.05),(-.2,-1.5)),sheet(GP,shift(GP,ccw(hx),-.3),T=.25,roll=0,steps=0,base=-1.3,hmin=1.6,tol=.3,mat='dashhard')]
    pd=GP.xz(smooth_loop(H([(-31.9,-15.75),(-33.6,-14.3),(-40.3,-14.2),(-39.5,-15.45),(-38.7,-15.95)]),[.25,.9,.45,.6,.5],.85),-1,16);g.append(sheet(GP,pd,T=.3,roll=.18,base=-.3,hmin=.8,tol=.06,mat='plastic'));g.append(on_skin(GP,GP.xz(H([(-36.8,-14.6)]),-1,16)[0],(5.5,.5),.9,'plastic',-.5))
    # bin: its front wall follows the door 1.9 behind the skin (deep enough for the grip), open at the top
    fw=[(p[1],p[2]) for p in GP.p(GP.xz([(-34,z) for z in(-10.3,-12.6,-15,-17.6,-20.2,-22.4)],-1,24),-1.95)];o=[*fw,(97.6,-23.75),(95.6,-23.8),(94.3,-22.9),(94.0,-20.5),(94.3,-17.5),(95.4,-15.0),(97.6,-13.1)]
    w_=wall(o,.25);w_=w_ if cs(w_).area()<cs(o).area() else w_;o_=o;o=dense([np.array(p) for p in o],1.95);in_=cs(o).offset(-.25,m3.JoinType.Miter,2);w_=np.vstack([o,sorted_open(in_.to_polygons()[0],o)])
    g.append(paint(cs(w_).extrude(30.3,13).transform(np.c_[A(0,1,0),A(0,0,1),A(1,0,0),A(-49.5,0,0)]),'dashhard'));KEEP.add(g[-1].original_id())
    for x in(-49.5,-19.45):g.append(slab([o],.25,(x,0,0),(0,1,0),(0,0,1)))
    for x in(-19.6,-26.9,-34,-41.4,-49.4):
        k=[(a[1],a[2]) for a in GP.p(GP.xz([(x,z) for z in(-10.6,-12.4,-15,-17.6,-20.2,-22.6)],-1,24),-.28)];b=[(a-.1,b) for a,b in fw]
        if -42<x<-28:k=[(min(a,float(GP.p(GP.xz([(x,b)],-1,24),-1.62)[0][1])) if b>-15.5 else a,b) for a,b in k]
        g.append(plate(k+b[::-1],.22,(x,0,0),(0,1,0),(0,0,1)))
    top=[];yt=fw[0][0]
    for x in np.linspace(-49.2,-19.5,13):p=GP.p(GP.xz([(x,-9.75)],-1,16),-.28)[0];top.append([(x,yt-.2,-10.0),(x,p[1],p[2]-.2),(x,p[1],p[2]+.02),(x,yt-.2,-9.78)])
    g.append(beam(top));g.append(paint(bx((-37.6,109.3,-9.72),(1.6,2.0,.3)),'steelblk'));g.append(paint(bx((-37.6,108.45,-9.74),(1.2,.3,.36)),'steelblk'))
    pj,pr=at('dash.glovebox_pin_l'),at('dash.glovebox_pin_r');X=V((1,0,0))
    for p,s in((pj,1),(pr,-1)):
        g+=[paint(rod(p-X*s*1.7,p+X*s*.6,.38,20),'dashhard'),paint(rod(p-X*s*1.9,p-X*s*.75,.58,18),'dashhard'),paint(bx(p-X*s*1.35+V((0,-.35,-.45 if s<0 else -.75)),(1.1,1.0,.9 if s<0 else 1.2)),'dashhard')]
    for x in(-19.3,-49.4):g.append(paint(bx((x+(.12 if x>-30 else -.12),95.9,-17.5),(.5,.9,1.3)),'rubber'))           # stoppers
    return comp(g,c)
def sorted_open(q,o):
    """inner outline of the bin wall, running back from the end of the outer one to its start"""
    q=np.array(q);o=np.array(o);i=int(np.argmin(np.hypot(*(q-o[-1]).T)));j=int(np.argmin(np.hypot(*(q-o[0]).T)));n=len(q);a=[q[(i+k)%n] for k in range((j-i)%n+1)];b=[q[(i-k)%n] for k in range((i-j)%n+1)];return np.array(a if len(a)>len(b) else b)
TY,TZ,TR=86.0,-9.0,1.9
def crossbar():
    """steel tube behind the dash from door to door, plates at the ends, two struts to the cheeks beside the center frame, brackets that carry the steering column and the pedal column support"""
    m='steelblk';at=lambda i:dashlib.at(i)+V(SH);an=np.arange(12)*2*math.pi/12;T=[quad([[(x,TY+TR*math.cos(a),TZ+TR*math.sin(a)) for a in an] for x in np.linspace(p,q,n)],m) for p,q,n in((-65.7,29.5,38),(29.5,41.5,2),(41.5,65.7,11))]
    c=[rod((p.x,83,p.z),(p.x,86,p.z),J_['pedal.column_support_l']['size']/2,20) for p in(at('pedal.column_support_l'),at('pedal.column_support_r'))]+[rod(p-axis('cluster.column.mount_left')*2,p,J_['cluster.column.mount_left']['size']/2,14) for p in(at('cluster.column.mount_left'),at('cluster.column.mount_right'))]
    KEEP.update((T[0].original_id(),T[2].original_id()));g=[T[0],T[2],cut(T[1],c)];c=[];JR=m3.JoinType.Round
    def pl(pts,h,x,rr=.5,holes=()):
        q=cs(smooth_loop(pts,rr,3))
        for a,b,s in holes:q=q-cs([(a+s*math.cos(t),b+s*math.sin(t)) for t in np.arange(14)*2*math.pi/14])
        q=polys(q)[0];return slab(q,h,(x,0,0),(0,1,0),(0,0,1),m)
    for s in(-1,1):
        g.append(pl([(82.4,-12.8),(89.6,-12.8),(89.6,-5.2),(82.4,-5.2)],.35,65.65 if s>0 else -66.0,1.1))
        # foot: the end runs forward past the door trim and lies flat on the inner face of the front pillar (x 69.3), two bolts
        q=[(65.65,84.5),(65.65,82.6),(64.95,79.2),(65.1,78.3),(68.95,76.5),(68.95,71.2),(69.3,71.2),(69.3,76.72),(65.45,78.52),(65.31,79.2),(66.0,82.55),(66.0,84.5)]
        q=[(s*x,y) for x,y in q];g.append(slab([q],6.4,(0,0,-13.0),(1,0,0),(0,1,0),m))
        for z in(-11.6,-8.0):g.append(paint(rod((s*69.0,73.7,z),(s*68.3,73.7,z),.75,6),m))
        for y,z in((86,-6.6),(86,-11.4)):g.append(plate([(s*65.7,z+(1.4 if z>TZ else -1.4)),(s*65.7,TZ),(s*62.6,TZ)],.25,(0,86.125,0),(1,0,0),(0,0,1),m))      # gussets
        xp=abs(at('dash.frame_l').x)+.42;p=at('dash.crossbar_lower_l');g.append(pl([(84.8,-8.0),(87.2,-7.2),(p.y-4.6,p.z+1.7),(p.y+1.7,p.z+1.7),(p.y+1.7,p.z-1.7),(p.y-5.6,p.z-1.7),(85.4,-10.9)],.28,xp if s>0 else -xp-.28,.7))
        g.append(plate([(86,-8.35),(p.y-4.6,p.z+.65),(p.y+.4,p.z+.75),(p.y+.4,p.z+1.0),(p.y-4.6,p.z+1.2),(86,-7.6)],.75,(s*(xp+.2)-(0 if s>0 else .75),0,0),(0,1,0),(0,0,1),m))          # flange of the strut
        for y,z in((p.y,p.z-.55),):g.append(paint(rod((s*(xp+.2),y,z),(s*(xp+.8),y,z),.45,6),m))
    # bracket of the column: tilted plate under the tube with four webs
    a,b=at('cluster.column.mount_left'),at('cluster.column.mount_right');d=A(*axis('cluster.column.mount_left'));X=A(1,0,0);t=np.cross(X,d);t=t if t[1]>0 else -t;o=(A(*a)+A(*b))/2-d*.012;h=(a.x-b.x)/2
    P=cs(smooth_loop([(-h-1.6,-3.4),(h+1.6,-3.4),(h+1.6,1.7),(h-1.4,1.7),(h-1.9,.2),(-h+1.9,.2),(-h+1.4,1.7),(-h-1.6,1.7)],[.7,.7,.7,.5,.6,.6,.5,.7],3));zx=np.cross(X,t)
    for x in(-h,h):P=P-cs([(x+.38*math.cos(k),.38*math.sin(k)) for k in np.arange(14)*2*math.pi/14])
    g.append(slab(polys(P)[0],.32,o-(d*.32 if zx@d>0 else 0),X,t,m));e=lambda s_,w:tuple((o+t*s_-d*w)[1:])
    H_=[rod((p.x,83,p.z),(p.x,86.35,p.z),.45,20) for p in(at('pedal.column_support_l'),at('pedal.column_support_r'))]      # holes for the two bolts of the pedal column support
    for x in(-h-1.35,-h+1.25,h-1.25,h+1.35):g.append(cut(pl([e(-3.3,.1),e(1.5,.1),e(1.5,.8),(88.6,-8.2),(87,-7.2),(84.45,-8.0)],.28,o[0]+x-.14,.35),H_))
    for j_ in(a,b):p=A(*j_);g.append(paint(rod(p-d*1.25,p-d*.3,.72,6),m));c.append(rod(p-d*2,p+d*1,J_['cluster.column.mount_left']['size']/2,14))
    # flat tab in front for the pedal column support: face at y 84, two threads
    a,b=at('pedal.column_support_l'),at('pedal.column_support_r');y=a.y;q=cs(smooth_loop([(b.x-1.7,-10.65),(a.x+1.7,-10.65),(a.x+1.7,-7.3),(b.x-1.7,-7.3)],.8,2.5))
    for p in(a,b):q=q-cs([(p.x+.4*math.cos(k),p.z+.4*math.sin(k)) for k in np.arange(20)*math.pi/10])
    g.append(slab(polys(q)[0],.4,(0,y+.4,0),(1,0,0),(0,0,1),m))
    for p in(a,b):g.append(paint(rod((p.x,y+.35,p.z),(p.x,y+2.2,p.z),.72,6),m));c.append(rod((p.x,y-1,p.z),(p.x,y+2.0,p.z),J_['pedal.column_support_l']['size']/2,20))
    return comp(g,c)
def main():
    ONLY=[a[7:].split(',') for a in sys.argv if a.startswith('--only=')];ok=lambda k:not ONLY or k in ONLY[0]
    if ok('upper') or ok('door'):U=upper()
    if ok('upper'):u=build('dash_upper',U,'dashpad');origin(u,at('dash.seam'))
    if ok('door'):
        d=build('dash_airbag_door',airbag_door(),'dashpad')
        for t,z,sz in(('SRS',-.35,.62),('AIRBAG',-1.05,.55)):
            e=emboss('t',t,DOOR,pz(-39.2,z),sz,.075,'dashpad');d=join('dash_airbag_door',[d,e])
        origin(d,at('dash.airbag_door'))
    if ok('hazard'):h=build('dash_hazard_switch',hazard(),'plastic');origin(h,at('dash.hazard'))
    if ok('lower') or ok('knee'):l=lower()
    if ok('lower'):l=build('dash_lower',l,'dashhard');origin(l,at('dash.lower_panel'))
    if ok('knee'):
        k=build('dash_lower_panel',knee(),'dashhard');origin(k,at('dash.lower_panel'))
        sj,sd=at('dash.lower_panel_screw'),axis('dash.lower_panel_screw');k=build('dash_lower_panel_screw',screw(sj+sd*.43,sd,1.7),'steelblk');origin(k,sj)
    if ok('box'):b=build('dash_glovebox',glovebox(),'dashhard');origin(b,at('dash.glovebox_pin_l'))
    if ok('bar'):o=build('dash_crossbar',crossbar(),'steelblk');origin(o,(0,TY,TZ))
    for o in bpy.data.objects:                                    # to the car; the crossbar is built there
        if o.type=='MESH' and o.name!='dash_crossbar':o.location+=V(SH)
    end('shell' if not ONLY else 'part_'+'_'.join(ONLY[0]))
if __name__=='__main__':main()
