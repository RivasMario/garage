"""Rear bumper: cover with plate recess, Mazdaspeed rear lip, valance, reinforcement, fasteners, side markers, trunk lock cylinder.
Run: python3 /tmp/w/s2/x_rbumper.py     writes rbumper.blend and rbumper.json next to it.
cm; x driver's side, y rearward, z up. Outer skin and seams from shell.py. A sheet is built from patches that share their edge points
(skin trimmed on the seams, rolled edges, flanges), welded, and gets its wall by an inner copy. Normals are those of the surfaces.
Flat drawing of a skin: u = K * angle round the axis x 0, y 225;  v = z."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_rbumper/model']
from base import *
import csg,shell_build as shell,nose
from csg import M,rod,union,paint,rev
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator,CubicSpline,UnivariateSpline
mat('paint',(88,87,97),.30,.6,coat=1);mat('redlens',(168,16,20),.12,0,alpha=.86,coat=1);mat('trim',(24,25,27),.55,0)
if '--clay' in sys.argv:mat('paint',(88,87,97),.30,.6,coat=1)
T_=.30;K=90.;RO=.25;GAP=.2;OUT=[];PT={}          # wall, cm per radian, edge radius, seam gap, objects, places of the holes: name -> (point, outward normal)
class cur:O=None;R=None;rec=False;sgn=1
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
unit=lambda v:v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def res(p,step,n=None):
    """polyline resampled evenly through a cubic"""
    p=np.asarray(p,float);p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-4]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    n=n or max(2,int(round(s[-1]/step))+1);return CubicSpline(s,p)(np.linspace(0,s[-1],n)) if len(p)>3 else np.stack([np.interp(np.linspace(0,s[-1],n),s,p[:,i]) for i in range(p.shape[1])],1)
def resa(p,step,ang=.11,lo=.35):
    """like res, closer together where the line bends"""
    q=res(p,.1);t=unit(np.gradient(q,axis=0));k=np.linalg.norm(np.gradient(t,axis=0),axis=1)/.1;w=np.clip(k/ang,1/step,1/lo)
    for _ in range(12):w=np.convolve(np.pad(w,2,'edge'),np.ones(5)/5,'valid')
    c=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)];n=int(round(c[-1]*.1))+1;x=np.interp(np.linspace(0,c[-1],max(3,n)),c,np.arange(len(q)));i=np.arange(len(q));return np.stack([np.interp(x,i,q[:,j]) for j in range(q.shape[1])],1)
def segd(q,l,closed=False):
    """distance of points to a polyline, and place along it"""
    q=np.atleast_2d(np.asarray(q,float));l=np.asarray(l,float);b=np.roll(l,-1,0) if closed else l[1:];a=l if closed else l[:-1];e=b-a;L=np.linalg.norm(e,axis=1);s0=np.r_[0,np.cumsum(L)[:-1]];D=[];U_=[]
    for i in range(0,len(q),2000):
        w=q[i:i+2000,None]-a;t=np.clip((w*e).sum(-1)/np.maximum(1e-18,L*L),0,1);d=np.linalg.norm(w-t[...,None]*e,axis=-1);k=d.argmin(1);j=np.arange(len(k));D.append(d[j,k]);U_.append(s0[k]+t[j,k]*L[k])
    return np.concatenate(D),np.concatenate(U_)
def isin(q,l):
    """points inside a polygon"""
    q=np.atleast_2d(np.asarray(q,float));a=np.asarray(l,float);b=np.roll(a,-1,0);o=[]
    for i in range(0,len(q),2000):
        x,y=q[i:i+2000,:1],q[i:i+2000,1:];k=(a[:,1]>y)!=(b[:,1]>y);dy=np.where(b[:,1]==a[:,1],1,b[:,1]-a[:,1]);o.append(((k&(x<(b[:,0]-a[:,0])*(y-a[:,1])/dy+a[:,0])).sum(1)%2)==1)
    return np.concatenate(o)
def ccw(l):l=np.asarray(l,float);b=np.roll(l,-1,0);return (l[:,0]*b[:,1]-l[:,1]*b[:,0]).sum()>0
def segm(l,step):
    l=np.asarray(l,float);o=[l[:1]]
    for a,b in zip(l,l[1:]):n=max(1,int(math.ceil(np.linalg.norm(b-a)/step)));o.append(a+(b-a)*np.arange(1,n+1)[:,None]/n)
    return np.vstack(o)
class Sheet:
    def __init__(s):s.p=[];s.n=[];s.i=[];s.f=[];s.m=[];s.b=[];s.k=0
    def add(s,p,n,f,m='paint',inn=None):
        p=np.asarray(p,float);n=unit(np.asarray(n,float));s.p.append(p);s.n.append(n);s.i.append(np.full(p.shape,np.nan) if inn is None else inn)
        s.f+=[tuple(x+s.k for x in q) for q in f];s.m+=[m]*len(f);s.b+=[len(s.p)]*len(f);s.k+=len(p)
    def grid(s,P,Nn,m='paint',I=None,closed=False):
        """rows x columns x 3; each face is turned to its normals when the sheet is closed"""
        a,b=P.shape[:2];f=[]
        for i in range(a-1):
            for j in range(b if closed else b-1):
                j2=(j+1)%b;f+=[(i*b+j,i*b+j2,(i+1)*b+j2,(i+1)*b+j)]
        s.add(P.reshape(-1,3),Nn.reshape(-1,3),f,m,None if I is None else I.reshape(-1,3))
def cdt(loops,pts,lines=(),near=.4):
    """triangles inside the loops (first outer, then holes); loop points are kept as they are"""
    P=[];E_=[]
    for l in loops:b=len(P);P+=[tuple(q) for q in l];E_+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    nb=len(P);ing=lambda q:isin(q,loops[0])&~np.any([isin(q,l) for l in loops[1:]]+[np.zeros(len(q),bool)],axis=0);safe=lambda q:ing(q)&np.all([segd(q,l,True)[0]>near for l in loops],axis=0)
    keep=[]
    for l in lines:
        ok=safe(np.asarray(l));b=len(P);P+=[tuple(q) for q in l];E_+=[(b+i,b+i+1) for i in range(len(l)-1) if ok[i] and ok[i+1]]
        keep+=list(ok);
    if len(pts):P+=[tuple(q) for q in np.asarray(pts)[safe(np.asarray(pts))]]
    ok=np.ones(len(P),bool);ok[nb:nb+len(keep)]=keep;mp=np.cumsum(ok)-1;P=[q for q,o in zip(P,ok) if o];E_=[(mp[a],mp[b]) for a,b in E_]
    v,_,f,ov,_,_=delaunay_2d_cdt([V(q) for q in P],E_,[],0,1e-6);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);c=v[f].mean(1);f=f[ing(c)]
    a=v[f];ar=np.cross(np.c_[a[:,1]-a[:,0],0*a[:,0,0]],np.c_[a[:,2]-a[:,0],0*a[:,0,0]])[:,2];f=f[np.abs(ar)>1e-7]
    first=[(o[0] if len(o) else -1) for o in ov];return v,f,first,nb
def beta(n,c,f):return np.arctan2(-(f*n).sum(1),(f*c).sum(1))
def strip(uz,F,r=RO,seg=3,tails=(1.0,),closed=False,mid=(),m='paint',L=None):
    """rounding over the edge, then straight along F. Returns the rows"""
    p,n,c=frame_(uz,closed,mid);f=unit(F(p,n,c));b=beta(n,c,f);cen=p-r*n;n2=np.cos(b)[:,None]*n+np.sin(b)[:,None]*c
    k=cen-(T_-r)*(n+n2)/(1+(n*n2).sum(1))[:,None];P=[];Q=[];I=[]
    for i in range(seg+1):a=(b*i/seg)[:,None];q=np.cos(a)*n+np.sin(a)*c;P.append(cen+r*q);Q.append(q);I.append(k)
    e=P[-1]
    for l in tails:x=e+f*(l if L is None else l*L[:,None]);P.append(x);Q.append(n2);I.append(x-n2*T_)
    P,Q,I=map(np.array,(P,Q,I));cur.O.grid(P,Q,m,I,closed);return P,Q,I,f
def meet(a,b):
    """two chains cut at their crossing: end of a = start of b"""
    x=lambda q,e:np.vstack([q,q[-1]+unit(q[-1]-q[-2])*e]);A=x(a,3);B=x(b[::-1],3)[::-1];best=None
    for i in range(len(A)-1):
        u=A[i+1]-A[i]
        for j in range(len(B)-1):
            w=B[j+1]-B[j];de=u[0]*w[1]-u[1]*w[0]
            if abs(de)<1e-12:continue
            d=B[j]-A[i];t=(d[0]*w[1]-d[1]*w[0])/de;v=(d[0]*u[1]-d[1]*u[0])/de
            if 0<=t<=1 and 0<=v<=1:
                g=A[i]+u*t;e=np.linalg.norm(g-a[-1])
                if best is None or e<best[0]:best=(e,g,np.vstack([A[:i+1],g]) if t>1e-6 else np.vstack([A[:i],g]),np.vstack([g,B[j+1:]]) if v<1-1e-6 else np.vstack([g,B[j+2:]]))
    assert best,'chains do not meet';return best[2],best[3]
def corner(A,B,k=4,mt="paint"):
    """closes the corner between the end of strip A and the start of strip B, first k rows"""
    for a,b in((A,B),):
        P=np.stack([a[0][:k,-1],unit(a[0][:k,-1]+b[0][:k,0])*0+(a[0][:k,-1]+b[0][:k,0])/2,b[0][:k,0]],1);Q=np.stack([a[1][:k,-1],unit(a[1][:k,-1]+b[1][:k,0]),b[1][:k,0]],1)
        I=np.stack([a[2][:k,-1],(a[2][:k,-1]+b[2][:k,0])/2,b[2][:k,0]],1);d=np.linalg.norm(P[:,0]-P[:,2],axis=1);P[:,1]+=Q[:,1]*(d*.13)[:,None];cur.O.grid(P,Q,mt,I)
def circ(c,r,n=14):a=-np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def weld(p,tol=2e-3):
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q=cKDTree(p).query_pairs(tol,output_type='ndarray');return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
def finish(name,parts,mats=('paint','plastic')):
    """welds the sheets of `parts` = [(Sheet, +1 driver's side or -1 mirrored)], gives them the wall, writes surface normals"""
    p=[];n=[];I=[];F=[];Mi=[];Bk=[];k0=0
    for q_,(sh,sg) in enumerate(parts):
        mir=np.array([sg,1,1]);p.append(np.vstack(sh.p)*mir);n.append(np.vstack(sh.n)*mir);I.append(np.vstack(sh.i)*mir)
        for q,m_,b_ in zip(sh.f,sh.m,sh.b):
            for t in([q] if len(q)==3 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]):F.append([a+k0 for a in t]);Mi.append(m_);Bk.append(b_+1000*q_)
        k0+=sh.k
    p=np.vstack(p);n=np.vstack(n);I=np.vstack(I);F=np.array(F);Mi=np.array(Mi);Bk=np.array(Bk);p[np.abs(p[:,0])<2e-3,0]=0
    kn,w=weld(p);W=np.zeros((kn,3));np.add.at(W,w,p);cnt=np.bincount(w)[:,None];W/=cnt
    have=~np.isnan(I[:,0]);J=np.zeros((kn,3));jc=np.zeros(kn);np.add.at(J,w[have],I[have]);np.add.at(jc,w[have],1)
    nw=np.zeros((kn,3));np.add.at(nw,w,n);nw=unit(nw);inn=np.where(jc[:,None]>0,J/np.maximum(1,jc)[:,None],W-nw*T_)
    G_=w[F];good=(G_[:,0]!=G_[:,1])&(G_[:,1]!=G_[:,2])&(G_[:,0]!=G_[:,2]);F=F[good];G_=G_[good];Mi=Mi[good];Bk=Bk[good]
    fn=np.cross(W[G_[:,1]]-W[G_[:,0]],W[G_[:,2]]-W[G_[:,0]]);avg=n[F].sum(1);_,bi=np.unique(Bk,return_inverse=True);fl_=(np.bincount(bi,(fn*avg).sum(1))<0)[bi];F[fl_]=F[fl_][:,::-1];G_[fl_]=G_[fl_][:,::-1]
    # every inner edge must have exactly two faces running opposite ways
    ed={}
    for i,t in enumerate(G_):
        for a,b in((0,1),(1,2),(2,0)):ed.setdefault((t[a],t[b]),[]).append((i,a,b))
    bad=[k_ for k_,v_ in ed.items() if len(v_)>1];print('edges used twice the same way:',len(bad),[W[a].round(1).tolist() for a,b in bad[:12]])
    rim_=[(k_,v_[0]) for k_,v_ in ed.items() if (k_[1],k_[0]) not in ed]
    vs=np.vstack([W,inn]);fs=[];ns=[];ms=[]
    for t,f_,m_ in zip(G_,F,Mi):fs.append(tuple(t));ns.append(n[f_]);ms.append(mats.index(m_))
    for t,f_ in zip(G_,F):fs.append((t[2]+kn,t[1]+kn,t[0]+kn));ns.append(-n[f_][::-1]);ms.append(len(mats)-1)
    for (a,b),(i,x_,y_) in rim_:
        q=(b,a,a+kn,b+kn);nq=np.cross(vs[q[1]]-vs[q[0]],vs[q[3]]-vs[q[0]]);nq=nq/max(1e-9,np.linalg.norm(nq))
        for t in((b,a,a+kn),(b,a+kn,b+kn)):fs.append(t);ns.append(np.tile(nq,(3,1)));ms.append(ms[i])
    # drop what has collapsed in the inner corners
    kn2,w2=weld(vs,1.5e-3);X=np.zeros((kn2,3));np.add.at(X,w2,vs);X/=np.bincount(w2)[:,None];fs=w2[np.array(fs)];ns=np.array(ns);ms=np.array(ms)
    ok=(fs[:,0]!=fs[:,1])&(fs[:,1]!=fs[:,2])&(fs[:,0]!=fs[:,2]);fs,ns,ms=fs[ok],ns[ok],ms[ok]
    used=np.zeros(kn2,bool);used[fs]=True;mp=np.cumsum(used)-1;X=X[used];fs=mp[fs]
    me=bpy.data.meshes.new(name);me.from_pydata(X.tolist(),[],fs.tolist());[me.materials.append(MATS[x_]) for x_ in mats];me.polygons.foreach_set('material_index',ms);me.polygons.foreach_set('use_smooth',[True]*len(fs))
    ob=bpy.data.objects.new(name,me);lib.col.objects.link(ob) if getattr(lib,'col',None) else bpy.context.scene.collection.objects.link(ob)
    assert len(me.polygons)==len(fs)
    at_={}
    for i,t in enumerate(fs):
        for a in range(3):at_.setdefault((min(t[a],t[(a+1)%3]),max(t[a],t[(a+1)%3])),[]).append((i,a))
    sharp=[]
    for e_ in me.edges:
        v_=at_[tuple(sorted(e_.vertices))];s=len(v_)!=2
        if not s:
            (i,a),(j,b)=v_
            for vv in e_.vertices:
                x_=ns[i][list(fs[i]).index(vv)];y_=ns[j][list(fs[j]).index(vv)];s|=x_@y_<.9994
        sharp.append(s)
    me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',[bool(x) for x in sharp])
    gn=np.array([q.normal for q in me.polygons]);flip=(gn*ns.mean(1)).sum(1)<.15;ns[flip]=gn[flip][:,None]
    uv=me.uv_layers.new(name='UVMap')
    for q in me.polygons:
        ax=max(range(3),key=lambda i:abs(q.normal[i]))
        for l_ in q.loop_indices:c_=me.vertices[me.loops[l_].vertex_index].co;uv.data[l_].uv=(c_[(ax+1)%3]*.15,c_[(ax+2)%3]*.15)
    me.normals_split_custom_set([tuple(x) for x in ns.reshape(-1,3)]);assert not me.validate(verbose=True),'mesh had to be repaired'
    multi=[k_ for k_,v_ in at_.items() if len(v_)!=2]
    print('triangles',len(fs),'open or multiple edges',len(multi),[X[a].round(1).tolist() for a,b in multi[:10]],'pieces',__import__('scipy.sparse.csgraph',fromlist=['x']).connected_components(__import__('scipy.sparse',fromlist=['x']).coo_matrix((np.ones(3*len(fs)),(fs.ravel(),np.roll(fs,1,1).ravel())),(len(X),)*2),False)[0])
    gn=np.array([q.normal for q in me.polygons]);print('faces against their normals',int(((gn*ns.mean(1)).sum(1)<0).sum()),'box',X.min(0).round(2),X.max(0).round(2))
    OUT.append(ob);return ob
# ------------------------------------------------------------------ skins
s5=lambda t:np.clip(t,0,1)**3*(10-15*np.clip(t,0,1)+6*np.clip(t,0,1)**2)
_z=np.linspace(-21,8,117);_y=shell.rear_y(28.,_z);_w=s5((-.3-_z)/2.4)*s5((_z+21.)/9.);_l=shell.rear_y(28.,-1.)+.325*(-1-_z)
DEL=CubicSpline(_z,_w*(_l-_y),bc_type='clamped');DEL=(lambda f:lambda z:np.where((z>-21)&(z<0),f(np.clip(z,-21,8)),0.))(DEL)
def Rcover(th,z):
    """shell, with the shelf under the lamps drawn a little firmer (p7, p8, p10): it swells .9 below z -15 and is back on the shell at the lip, the fender seam and the arch"""
    th=np.abs(np.asarray(th,float));z=np.asarray(z,float);th,z=np.broadcast_arrays(th,z);q=shell.rear(th,z);r=np.hypot(q[...,0],q[...,1]-225)
    x=r*np.sin(th);r=r+DEL(z)*(1-s5((x-27.)/12.3))*(x<40)     # the strip between recess and lamp: straight and more upright than the shell (p8, p10); on the shell again at the lamp and the lid
    return r+SHELF*np.exp(-((z+21.)/5.)**2)*s5((-14.6-z)/5.)*(1-s5((th-.72)/.42))
SHELF=1.1;FACE=1.6
def side_z(x):return .6-1.*(np.abs(x)/41)**2                       # lower edge of the trunk lid
TOP=lambda x:side_z(x)-.6                                          # the cover ends .6 below it, p7
YF0,YF1=321.4,.27                                                 # floor of the plate recess: y at z 0, and how much it leans
class Outline:
    """right half of a U: straight side, round corner, level bottom"""
    def __init__(s,a,b,r):
        a=np.array(a,float);b=np.array(b,float);d=(b-a)/np.linalg.norm(b-a);s.n1=np.array([-d[1],d[0]]);s.n1*=np.sign(s.n1[0]);s.n2=np.array([0,-1.]);s.r=r
        # centre: distance r inside both lines
        A=np.stack([s.n1,s.n2]);s.c=np.linalg.solve(A,np.array([s.n1@a-r,s.n2@b-r]));s.d=d
    def dist(s,x,z):
        v=np.stack([x-s.c[0],z-s.c[1]],-1);a=v@s.n1;b=v@s.n2;t1=v@s.d;t2=v[...,0]
        return np.where((t1>0)&(t2>0),np.hypot(v[...,0],v[...,1]),np.where(t1<=0,np.where(t2<=0,np.maximum(a,b),a),b))-s.r
    def path(s,zt,n1=12,na=8,n2=12,e=0.):
        """points from height zt down, round the corner, to the middle; e outward"""
        r=s.r+e;p1=s.c+s.n1*r;p0=p1-s.d*(zt-p1[1])/(-s.d[1]) if s.d[1] else p1;a0=np.arctan2(*s.n1[::-1]);a=np.linspace(a0,-math.pi/2,na+1);arc=s.c+r*np.c_[np.cos(a),np.sin(a)]
        w=np.linspace(0,1,n1+1)[:-1,None];q=np.linspace(0,1,n2+1)[1:,None];return np.vstack([p0*(1-w)+p1*w,arc,arc[-1]*(1-q)+np.array([0,arc[-1,1]])*q])
FLO=Outline((26.35,0),(25.85,-16.5),2.6);RIM=Outline((29.15,0),(26.6,-17.95),4.0)
def recess(p):
    """pushes skin points in to the plate recess (y only)"""
    x=np.abs(p[...,0]);z=p[...,2];m=(x<33)&(z>-21)
    if not m.any():return p
    p=p.copy();X,Z=x[m],z[m];a=FLO.dist(X,Z);b=RIM.dist(X,Z);W=np.maximum(a-b,.3);t=a/W;q=lambda t,w:np.where(t<-w,0,np.where(t>w,t,(t+w)**2/(4*w)));s=q(t,.3/W)-q(t-1,.55/W)
    yf=YF0-YF1*Z;y=p[...,1][m];Y=p[...,1];Y[m]=yf+(y-yf)*s;return p
def S(uz):
    uz=np.asarray(uz,float);th,z=uz[...,0]/K,uz[...,1];r=cur.R(th,z);p=np.stack([r*np.sin(th),225+r*np.cos(th),z],-1);return recess(p) if cur.rec else p
def N(uz,h=.012):
    uz=np.asarray(uz,float);e=np.array([h,0]);g=np.array([0,h]);return unit(-np.cross(S(uz+e)-S(uz-e),S(uz+g)-S(uz-g)))
def flat(x,z):
    """(u, z) of the skin point with these x and z (seen from behind)"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));t=np.arcsin(np.clip(x/105,-1,1))
    for _ in range(14):t=t+(x-cur.R(t,z)*np.sin(t))/90
    return np.stack([t*K,z],-1)
def prm(p):
    p=np.asarray(p,float);o=np.stack([np.arctan2(p[...,0],p[...,1]-225)*K,p[...,2]],-1)
    if cur.rec:
        m=(np.abs(p[...,0])<34)&(p[...,2]>-21.5)
        if m.any():o[m]=flat(p[...,0][m],p[...,2][m])
    return o
def frame_(uz,closed=False,mid=()):
    """points on the skin, normal n and direction c out over the edge (domain on the left of the chain)"""
    p=S(uz);n=N(uz);t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0)
    for i in mid:t[i]=[np.sign(t[i][0]),0,0];n[i][0]=0
    n=unit(n);return p,n,unit(np.cross(n,unit(t)))
def pull(E,F,gap,r,closed=False,mid=()):
    """seam (u, z) -> where the skin ends and the rounding starts"""
    p,n,c=frame_(E,closed,mid);b=beta(n,c,F(p,n,c));q=p-c*(gap+r*np.minimum(1,np.tan(np.clip(b,.1,1.6)/2)))[:,None];return prm(q)
# directions of the flanges
fIn=lambda p,n,c:-n
def fSide(p,n,c):
    "level, towards the middle of the car; straight across it near the arch"
    r=unit(np.c_[-p[:,0],225-p[:,1],0*p[:,0]]);w=sst((np.abs(np.arctan2(p[:,0],p[:,1]-225))-.62)/.25)[:,None];return unit(r*(1-w)+np.c_[-np.sign(p[:,0]+1e-9),0*p[:,0],0*p[:,0]]*w)
def fArch(p,n,c):return np.c_[-np.sign(p[:,0]),0*p[:,0],0*p[:,0]]
def fTop(p,n,c):return np.tile([0,-1.,0],(len(p),1))
def hole(name,p,n):PT[name]=(np.array(p),np.array(n))
def tail(st,L,holes,m='paint',step=0):
    """flat part of an edge flange, L long, with holes (name, place along the edge 0..1 or ('x',x) or ('z',z), distance from the bend, radius)"""
    e,n,f=st[0][-1],st[1][-1],st[3];s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))];ip=lambda a,x:np.stack([np.interp(x,s_,a[:,i]) for i in range(3)],-1);hs=[];L=np.broadcast_to(L,s_.shape)
    for nm,w,l,rh in holes:
        x=np.linspace(0,s_[-1],3000);q=ip(e,x);sx=w*s_[-1] if not isinstance(w,tuple) else x[np.argmin(np.abs(q[:,'xyz'.index(w[0])]-w[1]))]
        if l is None:     # over the hole w of the part above
            q=q+0;d=PT[w[2]][0]-q;fx=unit(ip(f,x));ll=(d*fx).sum(1);i=int(np.argmin(np.linalg.norm(d-fx*ll[:,None],axis=1)));sx,l=x[i],ll[i]
        hs.append(circ((sx,l),rh,12));hole(nm,ip(e,np.array([sx]))[0]+l*unit(ip(f,np.array([sx])))[0],unit(ip(n,np.array([sx])))[0])
    lp=np.vstack([np.c_[s_,0*s_],np.c_[s_,L][::-1]]);pts=[]
    if step:pts=[(a,b*np.interp(a,s_,L)) for a in np.arange(step/2,s_[-1],step) for b in(.33,.67)]
    v,fc,_,_=cdt([lp]+hs,pts,near=.3);p=ip(e,v[:,0])+unit(ip(f,v[:,0]))*v[:,1:];nn=unit(ip(n,v[:,0]));cur.O.add(p,nn,fc,m,p-nn*T_)
def slot(lx,ly,n=9):
    r=ly/2;a=lx/2-r;v=np.linspace(-math.pi/2,math.pi/2,n);q=np.r_[np.c_[a+r*np.cos(v),r*np.sin(v)],np.c_[-a-r*np.cos(v),-r*np.sin(v)]]
    l=np.linspace(0,1,6)[1:-1,None];return np.vstack([q[:n],q[n-1]*(1-l)+q[n]*l,q[n:],q[-1]*(1-l)+q[0]*l])
def rows(st,offs_,nrm,m='paint'):
    """further rows after a closed strip: list of (points), normals"""
    cur.O.grid(np.array(offs_),np.array(nrm),m,None,True)
# ------------------------------------------------------------------ the lower edge of the lip: hook corners as on p7 and p8, else shell.C['lipbot_rear']
lb=shell.C['lipbot_rear'];tl=np.arctan2(lb[:,0],lb[:,1]-225);thx=lambda x,z:float(flat(x,z)[0]/K)
cur.R=Rcover
lb_t=[0,thx(20,-39.4),thx(42,-39.5),thx(47.5,-39.75),thx(51.2,-40.35),thx(53.8,-41.5),thx(56,-43.3),thx(58.2,-45.6),thx(59.4,-46.75),thx(60.8,-47.35),thx(63,-47.75)]
lb_z=[-39.4,-39.4,-39.5,-39.75,-40.35,-41.5,-43.3,-45.6,-46.75,-47.35,-47.75];k=tl>lb_t[-1]+.03;o_=np.argsort(tl[k]);tq=np.r_[lb_t,tl[k][o_]];zq=np.r_[lb_z,lb[k,2][o_]]
zlb=PchipInterpolator(np.r_[tq,tq[-1]+.06],np.r_[zq,zq[-1]-.4]);ZLB=lambda th:zlb(np.minimum(np.abs(th),tq[-1]+.06))
lt=shell.C['liptop_rear'];tt=np.arctan2(lt[:,0],lt[:,1]-225);o_=np.argsort(tt);tt=tt[o_];lt=lt[o_];tt[0]=0
def smooth(t,y,s):q=UnivariateSpline(np.r_[-t[::-1],t[1:]],np.r_[y[::-1],y[1:]],k=4,s=s*2*len(t));return lambda th:q(np.clip(np.abs(th),0,t[-1]+.05))
ZLT=smooth(tt,lt[:,2],.004);RLT=smooth(tt,np.hypot(lt[:,0],lt[:,1]-225),.004)
def Rlip(th,z):
    """the lip's face: from its upper edge down, slightly bowed, leaning in by .15 per cm near the arch, upright in the middle"""
    a=np.abs(th);d=ZLT(a)-z;return np.maximum(RLT(a),Rcover(a,ZLT(a))+.75)-.15*sst((a-.25)/.6)*np.maximum(d,-1)-.012*d*d*(1-.6*sst((a-.3)/.4))
# ------------------------------------------------------------------ cover
D=.6;C=shell.C;ZR=[-48,-45,-42,-39,-36,-33,-30,-27.5,-25.5,-24,-22.8,-21.7,-20.6,-19.5,-18.4,-17.4,-16.5,-15.5,-14.4,-13,-11,-9,-7,-5,-3]
def cover(passenger):
    cur.O=Sheet();cur.R=Rcover;cur.rec=True;F=lambda p:np.stack([np.arctan2(p[:,0],p[:,1]-225)*K,p[:,2]],-1)
    ar=F(C['archrear'][C['archrear'][:,1]>254]);ar=ar[np.argsort(ar[:,1])];ar=np.vstack([ar[:1]+[.12,-1.5],ar]);arch=res(ar,D)                                      # bottom -> top
    sd=F(C['bumperfender']);sd=np.vstack([sd,sd[-1]+unit(sd[-1]-sd[-4])*np.array([[3.],[7.]])]);side=res(sd,D)                                                          # arch -> lamp
    lx=C['lamp_xz'][:-1];la=np.stack([np.arctan2(lx[:,0],shell.rear_y(lx[:,0],lx[:,1 if lx.shape[1]==2 else 2])-225)*K,lx[:,1 if lx.shape[1]==2 else 2]],-1)
    i0=int(la[:,0].argmax());la=np.roll(la,-i0,0);la=la if la[8,1]<la[0,1] else np.roll(la[::-1],1,0);j=int(np.argmin(np.hypot(la[:,0]-flat(44,.9)[0],la[:,1]-.9)));lamp=res(la[:j+1],D)                 # outer end, under the lamp, to its inner tip
    xt=np.r_[np.linspace(46,30.4,14),np.linspace(29.9,25.4,19),np.linspace(24.5,0,15)];top=flat(xt,TOP(xt))
    side=pull(side,fSide,GAP,RO);arch=pull(arch,fArch,0,RO);lamp=pull(lamp,fIn,GAP,RO)
    p,n,c=frame_(top,mid=(-1,));top=np.c_[top[:,0],top[:,1]-RO*(np.abs(c[:,2])**0)];top[-1,0]=0
    th=np.linspace(0,1.0,400);bt=np.c_[th*K,ZLB(th)];bt=res(bt[bt[:,1]>-51.2],D);bot=pull(bt,fSide,.36,RO,mid=(0,));bot[0,0]=0
    bot,arch=meet(bot,arch);arch,side=meet(arch,side);side,lamp=meet(side,lamp);lamp,top=meet(lamp,top)
    bot=resa(bot,3.,.15,.6);bot[0,0]=0;arch=resa(arch,2.6,.14);side=res(side,3.2);lamp=resa(lamp,2.4,.14);keep=top.copy()
    zr=[-14.4,-12.1,-9.8,-7.5,-5.2,-2.9]+[FLO.path(1.6,9,7,9,e)[-1,1] for e in(-.32,-.15,0,.15,.32)]+[RIM.path(1.6,9,7,9,e)[-1,1] for e in(-.58,-.3,0,.3,.58,1.3)]+[-16.85,-17.1];zr=np.sort(np.r_[zr,[z for z in ZR if z<-20]])[::-1];zm=zr[(zr<top[-1,1]-.4)&(zr>bot[0,1]+.4)];mid=np.c_[0*zm,zm];outer=np.vstack([bot[:-1],arch[:-1],side[:-1],lamp[:-1],top[:-1],top[-1:],mid])
    # holes in the skin, clockwise
    H=[];mt=np.arctan2(shell.P['RM'][0],shell.P['RM'][1]-225);mz=shell.P['RM'][2];a=S([mt*K+.5,mz])-S([mt*K-.5,mz]);q=slot(15.56,4.36)[::-1];p0=S([mt*K,mz]);n0=N(np.array([[mt*K,mz]]))[0];uu=unit(np.cross((0,0,1),n0));mk=prm(p0-q[:,:1]*uu+q[:,1:]*np.cross(n0,uu));H.append(mk)
    fl=lambda x,z,r,n:flat(x+r*np.cos(-np.arange(n)*2*math.pi/n),z+r*np.sin(-np.arange(n)*2*math.pi/n))
    ps=fl(8.9,-3.,.45,12);H.append(ps)
    if passenger:lk=fl(-LOCK[0],LOCK[2],1.5,24);H.append(lk)
    # inner points
    g=np.array([(u,z) for z in ZR for u in np.arange(3.3,112,3.3)])
    x=S(g)[:,0];g=g[RIM.dist(np.abs(x),g[:,1])>2.9]
    xx=np.linspace(0,32,3201);st=[]
    for z in ZR:
        q=RIM.dist(xx,0*xx+z);k=np.where(q<1.9)[0]
        if len(k):st.append((flat(xx[k[-1]],z)[0],z))
    g=np.vstack([g,st]);g=g[np.lexsort((g[:,0],g[:,1]))]
    for h in H[1:]:g=g[segd(g,h,True)[0]>1.]
    fi=np.array([(x_,z) for z in np.arange(-14.4,-1,2.3) for x_ in np.arange(1.3,24.8,2.5)]);fi=flat(fi[:,0],fi[:,1])
    for h in H[1:]:fi=fi[segd(fi,h,True)[0]>.9]
    ln=[]
    for e in(-.32,-.15,0,.15,.32):q=FLO.path(1.6,9,7,9,e);ln.append(flat(q[:,0],q[:,1]))
    A=FLO.path(1.6,9,7,9,.32);B=RIM.path(1.6,9,7,9,-.58)
    for w in(.33,.67):q=A+(B-A)*w;ln.append(flat(q[:,0],q[:,1]))
    for e in(-.58,-.3,0,.3,.58,1.3):q=RIM.path(1.6,9,7,9,e);ln.append(flat(q[:,0],q[:,1]))
    for l in ln:l[-1,0]=0
    ln=[l[:-1] for l in ln]+[g[g[:,1]==z] for z in ZR]                       # level rows: the highlight of the shelf runs along them
    v,f,_,nb=cdt([outer]+H,fi,ln,near=.5);n=N(v);n[v[:,0]==0,0]=0;cur.O.add(S(v),n,f)
    # edges
    sB=strip(bot,fSide,tails=(),mid=(0,));sA=strip(arch,fArch,tails=());sS=strip(side,fSide,tails=());sL=strip(lamp,fIn,tails=(1.,));sT=strip(top,fTop,tails=(),mid=(-1,))
    corner(sB,sA);corner(sA,sS);corner(sS,sL);corner(sL,sT)
    u=bot[:,0]/K;LB=5.2-2.9*sst((u-.42)/.2);k=len(bot);LB=np.minimum(LB,1.2+(k-1-np.arange(k))*1.2);X=lambda i,x:('x',x)
    tail(sB,LB,[('clip',('x',13.),3.6,.4),('lip1',('x',6.),1.3,.27),('lip2',('x',21.),1.3,.27),('lip3',('x',36.),1.3,.27),('low',('x',66.),1.2,.33)],'plastic',3.4)
    k=len(arch);LA=np.minimum(1.8,np.minimum(.8+np.arange(k)*.6,.9+(k-1-np.arange(k))*.6));tail(sA,LA,[('arch1',('z',-19.),.95,.25),('arch2',('z',-26.),.95,.25),('arch3',('z',-34.),.95,.25),('arch',('z',-45.5),1.1,.35)])
    k=len(side);LS=np.minimum(2.,np.minimum(1.+np.arange(k)*.6,1.+(k-1-np.arange(k))*.5));tail(sS,LS,[('corner',.13,1.05,.33)])
    ye=sT[0][-1][:,1];LT=np.minimum(np.maximum(ye-319.7,1.),.9+np.arange(len(ye))*1.1);tail(sT,LT,[],'paint',2.5)
    strip(mk,lambda p,n,c:np.tile(-N(np.array([[mt*K,mz]]))[0],(len(p),1)),r=.15,seg=3,tails=(.6,),closed=True)
    n0=N(flat(np.array([8.9]),np.array([-3.])))[0];strip(ps,lambda p,n,c:np.tile(-n0,(len(p),1)),r=.12,seg=2,tails=(.35,),closed=True);hole('plate',S(flat(np.array([8.9]),np.array([-3.])))[0],n0)
    if passenger:
        n1=N(flat(np.array([-LOCK[0]]),np.array([LOCK[2]])))[0];c0=S(flat(np.array([-LOCK[0]]),np.array([LOCK[2]])))[0];P,Q,I,_=strip(lk,lambda p,n,c:np.tile(-n1,(len(p),1)),r=.2,seg=3,tails=(.12,),closed=True)
        d=unit((P[-1]-c0)-((P[-1]-c0)@n1)[:,None]*n1);r0=np.linalg.norm((P[-1]-c0)-((P[-1]-c0)@n1)[:,None]*n1,axis=1).mean();h0=((P[-1]-c0)@n1).mean();R=[P[-1]];Nn=[unit(-d+n1*.9)]
        for r_,h_,a_ in((r0-.38,h0-.5,(-1,.9)),(1.17,h0-.72,(-1,.5)),(1.12,h0-.95,(-1,0)),(1.12,h0-1.6,(-1,0))):R.append(c0+d*r_+n1*h_);Nn.append(unit(d*a_[0]+n1*a_[1]))
        cur.O.grid(np.array(R),np.array(Nn),'paint',None,True);hole('lock',c0+n1*(h0-1.),n1)
    return cur.O
def lock_place():
    "where the camera of p7 sees the lock, on the recess floor"
    c=json.load(open('/tmp/w/cal/cams3.json'))['p7'];a=np.array(c['C']);p=shell.P['LOCK'];d=unit(p-a);t=(YF0-YF1*a[2]-a[1])/(d[1]+YF1*d[2]);return a+d*t
LOCK=lock_place()+[0,-YF1*.5,.5];print('lock',LOCK.round(2))
a=cover(False);b=cover(True);print('cover');finish('rear_bumper_cover',[(a,1),(b,-1)])
# ------------------------------------------------------------------ lip
def lip():
    cur.O=Sheet();cur.R=Rlip;cur.rec=False;F=lambda p:np.stack([np.arctan2(p[:,0],p[:,1]-225)*K,p[:,2]],-1)
    ar=C['archrear'];ar=ar[(ar[:,2]<-30)&(ar[:,1]>250)];t=unit(np.gradient(ar,axis=0));ar=ar+np.c_[0*t[:,0],-np.abs(t[:,2]),-np.abs(t[:,1])]*.32
    q=F(ar)                                                    # on the lip's own skin at the same y and z
    for _ in range(20):q[:,0]+=np.clip((S(q)[:,1]-ar[:,1])/np.maximum(.3,np.sin(q[:,0]/K)),-3,3)*.9
    ar=q;ar=ar[np.argsort(ar[:,1])];ar=np.vstack([ar[:1]+[.12,-2.],ar]);arch=res(ar,D)
    th=np.linspace(1.02,0,500);top=res(np.c_[th*K,ZLT(th)],D);bt=np.c_[th[::-1]*K,ZLB(th[::-1])];bt=res(bt[bt[:,1]>-51.4],.4)
    def fLed(p,n,c):r=unit(np.c_[-p[:,0],225-p[:,1],0*p[:,0]]);return unit(r+[0,0,.42])
    RT=.32;top=pull(top,fLed,0,RT,mid=(-1,));top[-1,0]=0;bot=pull(bt,fSide,0,RO,mid=(0,));bot[0,0]=0;arch=pull(arch,fArch,0,RO)
    bot,arch=meet(bot,arch);arch,top=meet(arch,top);bot=resa(bot,2.6,.14,.55);bot[0,0]=0;arch=res(arch,1.7);top=resa(top,2.5,.13);top[-1,0]=0
    zm=np.linspace(top[-1,1],bot[0,1],4)[1:-1];outer=np.vstack([bot[:-1],arch[:-1],top[:-1],top[-1:],np.c_[0*zm,zm]])
    ln=[]
    for w in(.12,.38,.68,.9):
        t=np.linspace(0,arch[0,0]/K-.012,56)[1:];a,b=ZLT(t)-RT,ZLB(t)+RO;ln.append(np.c_[t*K,a+(b-a)*w])
    v,f,_,_=cdt([outer],[],ln,near=.3);n=N(v);n[v[:,0]==0,0]=0;cur.O.add(S(v),n,f)
    sB=strip(bot,fSide,tails=(),mid=(0,));sA=strip(arch,fArch,tails=())
    # ledge: runs in to the cover's skin
    p,n,c=frame_(top,mid=(-1,));f=fLed(p,n,c);b=beta(n,c,f);e=p-RT*n+RT*(np.cos(b)[:,None]*n+np.sin(b)[:,None]*c);L=np.zeros(len(e))
    for _ in range(40):
        q=e+f*L[:,None];g=np.hypot(q[:,0],q[:,1]-225)-Rcover(np.arctan2(q[:,0],q[:,1]-225),q[:,2])-.08;L+=np.clip(g,-.5,.5)*.8
    print('ledge',L.round(2)[::6]);sT=strip(top,fLed,r=RT,seg=4,tails=(0.5,1.),mid=(-1,),L=np.maximum(L,.1))
    corner(sB,sA);corner(sA,sT)
    u=bot[:,0]/K;k=len(bot);LB=np.minimum(3.1,1.+(k-1-np.arange(k))*.8);PT_=dict(PT);tail(sB,LB,[('_'+q,('x',PT[q][0][0],q),None,r_) for q,r_ in(('lip1',.27),('lip2',.27),('lip3',.27),('low',.33))],'paint',2.6)
    k=len(arch);LA=np.minimum(3.1,.8+np.arange(k)*.7);tail(sA,LA,[('_arch',('z',-45.5,'arch'),None,.35)]);return cur.O
a=lip();print('lip');finish('rear_lip',[(a,1),(a,-1)])
# ------------------------------------------------------------------ valance: black panel under the lip, cut round the tail pipe on the passenger's side
PIPE=(-50.3,-46.6,5.7)
def valance():
    cur.O=Sheet();cur.rec=False
    def Rv(th,z):
        a=np.abs(np.asarray(th,float));z=np.asarray(z,float);d=-40.2-z;x=105*np.sin(a);r0=RLT(a)-1.05-.16*d-.02*d*d
        return r0+.9*np.exp(-((a*K-FIN)/.42)**2)*s5((d+.2)/4.6)
    FIN=20.6;cur.R=Rv
    F=lambda x,z:flat(np.asarray(x,float),np.asarray(z,float))
    ZV=lambda x:-44.55+.25*sst((np.abs(x)-12)/10)-.35*sst((x-40)/18)
    x=np.linspace(-46,59.5,240);bot=F(x,ZV(x));th=np.linspace(1.0,-.66,900);top=np.c_[th*K,ZLB(th)-.08-1e-5*(th*K)**2]
    a=np.linspace(math.radians(75),math.radians(200),90);arc=F(PIPE[0]+PIPE[2]*np.cos(a),PIPE[1]+PIPE[2]*np.sin(a))
    # downwards round the pipe, on the side towards the middle
    a=np.linspace(math.radians(100),math.radians(-5),90);arc=F(PIPE[0]+PIPE[2]*np.cos(a),PIPE[1]+PIPE[2]*np.sin(a))
    fB=lambda p,n,c:unit(fSide(p,n,c)*[1,1,1]+[0,0,.12])
    top=res(top[top[:,1]>-46.5],.4);bot=pull(res(bot,.5),fB,0,RO);top=pull(top,fSide,0,.12);arc=pull(res(arc,.4),fIn,0,RO)
    bot,top=meet(bot,top);top,arc=meet(top,arc);arc,bot=meet(arc,bot)
    def fin(l,step):
        q=resa(l,step,.14,.6);fx=np.array([s*FIN+d for s in(-1,1) for d in(-.9,-.55,-.28,0,.28,.55,.9)]);q=q[np.min(np.abs(q[:,:1]-fx),axis=1)>.25];o=np.argsort(l[:,0]);z=np.interp(fx,l[o,0],l[o,1])
        q=np.vstack([q,np.c_[fx,z]]);return q[np.argsort(q[:,0])] if l[-1,0]>l[0,0] else q[np.argsort(-q[:,0])]
    e0,e1=bot[0],bot[-1];bot=fin(bot,2.6);bot[0]=e0;bot[-1]=e1;top=resa(top,2.7,.12,.7);arc=resa(arc,1.5,.16,.8)
    ln=[np.c_[np.full(5,s*FIN+d),np.linspace(-40.4,-44.2,5)] for s in(-1,1) for d in(-.9,-.55,-.28,0,.28,.55,.9)]
    g=np.array([(u,z) for z in(-41.,-42.6) for u in np.arange(-44,54,2.6)]);g=g[np.min(np.abs(np.abs(g[:,:1])-FIN),axis=1)>1.8]
    v,f,_,_=cdt([np.vstack([bot[:-1],top[:-1],arc[:-1]])],g,ln,near=.3);cur.O.add(S(v),N(v),f,'trim')
    sB=strip(bot,fB,tails=(1.3,),m='trim');sT=strip(top,fSide,r=.12,seg=2,tails=(),m='trim');sA=strip(arc,fIn,tails=(1.,),m='trim');corner(sT,sA,3,'trim') if 0 else None
    k=len(top);L=np.minimum(2.6,np.minimum(.6+np.arange(k)*.7,.6+(k-1-np.arange(k))*.5));P0=dict(PT)
    for q in('lip1','lip2','lip3'):PT[q+'m']=(PT[q][0]*[-1,1,1],PT[q][1]*[-1,1,1])
    tail(sT,L,[('v_'+q,('x',PT[q][0][0],q),None,.27) for q in('lip1','lip2','lip3','lip1m','lip2m','lip3m')],'trim',2.45);return cur.O
a=valance();print('valance');finish('rear_valance',[(a,1)],('trim',))
# ------------------------------------------------------------------ solids
def add(name,g,m='zinc',ang=36,col=None):
    ob=csg.make(name,g.simplify(1e-3),m,bpy.context.scene.collection,MATS,ang);OUT.append(ob);return ob
def both(g):return [g,g.mirror((1,0,0))]
P3=lambda q:PT[q][0];Nn=lambda q:PT[q][1]
def hexhead(p,d,r,w,h=1.):
    q=lambda k:p+d*k;return union([rod(q(0),q(.09),w,16),rod(q(.08),q(.2),w*.93,16,r*1.02),rod(q(.1),q(h*r*1.25),r,6)])-rod(q(h*r*.8),q(h*r*1.4),r*.55,8,r*.7)
def screw(p,d,r=.42,L=1.7,rs=.24,w=.75):
    """washer-head screw: its face lies on p, head along d, thread the other way"""
    p=np.array(p,float);d=np.array(d,float);return paint(union([hexhead(p+d*.005,d,r,w),rod(p+d*.05,p-d*L,rs,8)]),'zinc')
def nut_(p,d,r,rs,L=.5):
    p=np.array(p,float);d=np.array(d,float);return paint(union([rod(p,p+d*.13,r*1.4,16),rod(p+d*.1,p+d*r*1.35,r,6),rod(p,p+d*(r*1.35+L),rs,8)]),'zinc')
def rivet(p,d,s=1.,L=1.6):
    """push clip: flat round head, centre pin, barbed foot"""
    return paint(rev([(0,-L),(.15*s,-L),(.36*s,-L*.62),(.3*s,-.32),(.3*s,.0),(.85*s,.0),(.82*s,.12),(.45*s,.24),(.38*s,.17),(0,.25)],p,d,14),'dark')
UP=np.array([0,0,1.])
def sets(name,keys,f,m):add(name,union([h for q in keys for h in both(f(q))]),m)
bv=lambda q:'v_'+q if 'v_'+q in PT else '_'+q
drop=lambda q,k:P3(q)+[0,0,-k]
# lip screws: from below through valance, lip and cover into the clip nut on the cover's flange; the screws at the arch and near it reach the body
sets('rear_lip_screws',('lip1','lip2','lip3'),lambda q:screw(P3('v_'+q)-np.array([0,0,T_]),(0,0,-1),.4,1.75,.22,.72),'zinc')
sets('rear_lip_nuts',('lip1','lip2','lip3'),lambda q:nut_(P3(q)+UP*(T_+.005),UP,.42,.22,.2),'zinc')
sets('rear_bumper_lower_bolts',('low',),lambda q:screw(P3('_'+q),Nn('_'+q),.5,2.3,.27,.95),'zinc')
sets('rear_bumper_arch_bolts',('arch',),lambda q:screw(P3('_'+q),Nn('_'+q),.5,2.3,.27,.95),'zinc')
sets('rear_bumper_corner_clips',('corner',),lambda q:rivet(P3(q)-Nn(q)*T_,-Nn(q),1.,1.5),'dark')
sets('rear_bumper_beam_clips',('clip',),lambda q:rivet(P3(q),Nn(q),1.1,1.75),'dark')
sets('rear_bumper_plate_screws',('plate',),lambda q:screw(P3(q),Nn(q),.42,2.4,.27,.8),'zinc')
# ------------------------------------------------------------------ reinforcement: closed box beam, four feet with two stud nuts each
cur.R=lambda th,z:np.hypot(*(np.moveaxis(shell.rear(th,z),-1,0)[:2]-np.array([0,225.]).reshape((2,)+(1,)*np.ndim(np.broadcast_arrays(th,z)[0]))))
ZB=PT['clip'][0][2]+T_;ZT=ZB+11.2;xs=np.linspace(-52,52,27);yo=np.array([S(flat(x,-36.5))[1] for x in xs])-3.7;yo=np.polyval(np.polyfit(xs,yo,6),xs);DB=5.6
def boxrow(x,y,g,r):
    a=np.array([(0-g,ZT-g),(-DB+g,ZT-g),(-DB+g,ZB+g),(0-g,ZB+g)]);o=[]
    for i in range(4):
        p,q,w=a[i],a[i-1],a[(i+1)%4];d1=unit(q-p);d2=unit(w-p);c=p+(d1+d2)*r
        for t in np.linspace(0,1,5):b=t*math.pi/2;v=-d2*math.cos(b)-d1*math.sin(b);o.append((x,y+(c+v*r)[0],(c+v*r)[1]))
    return o
beam=csg.loft([boxrow(x,y,0,.7) for x,y in zip(xs,yo)]);inner=csg.loft([boxrow(x,y,.28,.45) for x,y in zip(xs,yo)][:9]);cav=[inner,inner.mirror((1,0,0))]
cav=[c^M.cube((7,60,30)).translate((s*49-3.5+s*.2,290,-45)) for c,s in zip(cav,(-1,1))]          # the ends are open and show the rib
Yb=float(np.interp(33,xs,yo))-DB-4.;NU=[];feet=[]
rib=[M.cube((8,DB-.3,.28)).translate((s*48.9-4,float(np.interp(49,xs,yo))-DB+.15,(ZB+ZT)/2)) for s in(-1,1)];rib=[r^csg.loft([boxrow(x,y,.1,.6) for x,y in zip(xs,yo)]) for r in rib]
for s in(-1,1):
    for x in(29.,38.5):
        yr=float(np.interp(x,xs,yo))-DB+.4;w=2.5;z0,z1=ZT-7.2,ZT+3.1
        web=[(Yb,z0),(Yb,z1),(Yb+.8,z1),(yr,ZT-.6),(yr,z0+.6)]
        for sx in(-1,1):g=csg.cs(web).extrude(.25);g=g.transform(np.array([[0,0,1,s*x+sx*w-(.25 if sx>0 else 0)],[1,0,0,0],[0,1,0,0]],float));feet.append(g)
        pl=M.cube((2*w,.28,z1-z0)).translate((s*x-w,Yb,z0));hz=(z0+1.6,z1-1.5)
        for z in hz:pl=pl-rod((s*x,Yb-1,z),(s*x,Yb+1,z),.45,16);NU.append((s*x,Yb+.28,z))
        feet.append(pl)
ys=float(np.interp(0,xs,yo));tr=[(-15,ys-DB+.6),(15,ys-DB+.6),(15,ys-1.4),(-15,ys-1.4)];step=csg.prism([(a,b) for a,b in tr],1.5,(0,0,ZT-.2),(0,0,1),(1,0,0),.3)
step=step-csg.prism([(-14.2,ys-DB+1.4),(14.2,ys-DB+1.4),(14.2,ys-2.2),(-14.2,ys-2.2)],2,(0,0,ZT+.95),(0,0,1),(1,0,0))
g=cut_=csg.cut(union([beam]+feet+[step]),cav);g=union([g]+rib)
g=g-union([rod((s*P3('clip')[0],P3('clip')[1],ZB-1),(s*P3('clip')[0],P3('clip')[1],ZB+.9),.36,14) for s in(-1,1)])
print('beam pieces',len(g.decompose()));add('rear_bumper_reinforcement',g,'metalblk',34)
add('rear_bumper_reinforcement_nuts',union([nut_(p,(0,1,0),.62,.36,.7) for p in NU]),'zinc')
# ------------------------------------------------------------------ side marker, as in front
cur.R=Rcover;MA,MB=7.5,1.9;mp=shell.P['RM'];mu=prm(mp);p0=S(mu);n0=N(mu[None])[0];uu=unit(np.cross((0,0,1),n0));vv=np.cross(n0,uu);sg=1 if uu[1]>0 else -1
def on_skin(q):
    q=np.asarray(q,float);p=p0+q[:,:1]*uu+q[:,1:2]*vv;t=prm(p);return S(t)+q[:,2:]*N(t)
def rrect(a,b,r,seg=9):return np.array([(sx*(a-r)+r*math.cos(t),sy*(b-r)+r*math.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in np.linspace(t0*math.pi/2,(t0+1)*math.pi/2,seg)])
def bun(a,b,r,lv):return csg.loft([np.c_[rrect(a-i,b-i,max(r-i,.05)),np.full(36,h)] for i,h in lv])
def marker():
    kx,ky=MA/5.5,MB/1.6;fr=lambda a:a*sg                                         # a runs towards the rear
    g=bun(MA,MB,MB-.12,[(0,-.3),(0,.12),(.04,.22),(.12,.305),(.24,.35)])
    def box(a0,a1,b0,b1,h0,h1):return M.cube((abs(a1-a0)*kx,(b1-b0)*ky,h1-h0)).translate((min(fr(a0),fr(a1))*kx,b0*ky,h0))
    g=g-(box(-.1,3.7,-1.02,1.02,.30,1)-box(-.3,1.35,-.42,.42,.2,1));g=g-union([box(-a-.05,-a,-1.05,1.05,.32,1) for a in np.arange(.5,3.75,.27)])
    for s in(-1,1):g=g-rod((s*(MA-1.05),0,.12),(s*(MA-1.05),0,1),.36,14)
    g=paint(g.refine_to_length(4),'redlens')
    hs=[paint(bun(MA-.6,MB-.42,MB-.5,[(0,-1.7),(0,-.25)]).refine_to_length(4),'plastic'),paint(bun(MA+.6,MB+.45,MB+.3,[(0,-1.32),(0,-1.12)]).refine_to_length(4),'plastic'),paint(rod((fr(1.8)*kx,0,-2.6),(fr(1.8)*kx,0,-1.6),.8,14),'plastic')]
    ob=csg.make('side_marker_rear',union([g]+hs).simplify(1e-3).warp_batch(on_skin),'redlens',bpy.context.scene.collection,MATS,34);OUT.append(ob)
    t=bpy.data.objects.new('side_marker_rear_r',ob.data);t.scale=(-1,1,1);bpy.context.scene.collection.objects.link(t);OUT.append(t)
    sc=[]
    for s in(-1,1):
        q=lambda h:on_skin(np.array([[s*(MA-1.05),0,h]]))[0];d=unit(q(.3)-q(.1));sc.append(paint(union([rev([(0,-.02),(.31,-.02),(.31,.06),(.2,.14),(0,.15)],q(.125),d,12),rod(q(.0),q(-1.9),.14,6)])-M.cube((.4,.07,.2),True).transform(np.c_[csg.basis(d,uu),q(.265)])-M.cube((.07,.4,.2),True).transform(np.c_[csg.basis(d,uu),q(.265)]),'zinc'))
    add('side_marker_rear_screws',union([h for x in sc for h in both(x)]),'zinc');PT['marker']=(p0,n0);PT['marker_s1']=(on_skin(np.array([[-(MA-1.05),0,.1]]))[0],n0);PT['marker_s2']=(on_skin(np.array([[(MA-1.05),0,.1]]))[0],n0)
marker()
# snap clips C: hold the cover's side to the body above the marker, on the cover's inner face
cu=flat(72.,-18.5) if 0 else np.array([math.atan2(75.,300-225.)*K,-18.8]);pc=S(cu);nc=N(cu[None])[0];b=pc-nc*(T_+.09);PT['snap']=(b,-nc)
sn=paint(rev([(0,0),(1.0,0),(1.0,.18),(.55,.22),(.5,.6),(.85,.75),(.85,1.),(.5,1.15),(.5,1.7),(.72,1.85),(.72,2.1),(.3,2.9),(0,2.9)],b,-nc,16),'dark');add('rear_bumper_snaps',union(both(sn)),'dark')
# ------------------------------------------------------------------ trunk lock cylinder, passenger's side
def lock():
    p=P3('lock')*[-1,1,1];d=Nn('lock')*[-1,1,1];up=np.array([0,0,1.]);R=csg.basis(d,up)
    body=rev([(0,-4.2),(.75,-4.2),(.75,-3.6),(1.1,-3.5),(1.1,.0),(1.02,.09),(.86,.09),(.8,.02),(.8,-.12),(0,-.12)],p,d,32)
    plug=rev([(0,-1),(.72,-1),(.72,-.03),(.66,.03),(0,.03)],p,d,28)-M.cube((.95,.17,.8),True).transform(np.c_[R,p+d*.1])
    cam=M.cube((2.6,.8,.25),True).transform(np.c_[R,p-d*4.1-up*.8]);g=union([paint(body,'steel'),paint(plug,'steel'),paint(cam,'steel')]);add('trunk_lock_cylinder',g,'steel',34)
    PT['lockc']=(p,d)
lock()
# ------------------------------------------------------------------ joints, driver's side only for pairs
J={}
def joint(k,a,b,typ,q,size,src,by,p=None,d=None):
    P,D=(PT[q] if q else (p,d));J[k]=dict(a=a,b=b,type=typ,at=[round(float(x),3) for x in P],dir=[round(float(x),4) for x in unit(np.array(D,float))],size=size,src=src,by=by)
MM='manual 668602019';E_='estimate'
joint('rbumper.corner','rear_fender','rear_bumper_cover','face','corner',1.7,MM,['rear_bumper_corner_clips']);joint('rbumper_corner_clip','rear_fender','rear_bumper_corner_clips','plug','corner',.6,MM,'itself');joint('rbumper_corner_clip.seat','rear_bumper_cover','rear_bumper_corner_clips','rest','corner',1.6,MM,'rests',) 
J['rbumper_corner_clip.seat']['at'][2]=round(J['rbumper_corner_clip.seat']['at'][2]-T_,3)
arch_in=(P3('arch')-Nn('arch')*T_,Nn('arch'));PT['arch_in']=arch_in;PT['low_in']=(P3('low')-Nn('low')*T_,Nn('low'));PT['plate_in']=(P3('plate')-Nn('plate')*T_,Nn('plate'));PT['clip_in']=(P3('clip')-Nn('clip')*T_,Nn('clip'))
joint('rbumper.arch','body','rear_bumper_cover','face','arch_in',1.9,MM,['rear_bumper_arch_bolts']);joint('rbumper_arch_bolt','body','rear_bumper_arch_bolts','thread','arch_in',.54,MM,'itself');joint('rbumper_arch_bolt.seat','rear_lip','rear_bumper_arch_bolts','rest','_arch',1.9,MM,'rests')
joint('rbumper.low','body','rear_bumper_cover','face','low_in',1.9,MM,['rear_bumper_lower_bolts']);joint('rbumper_low_bolt','body','rear_bumper_lower_bolts','thread','low_in',.54,MM,'itself');joint('rbumper_low_bolt.seat','rear_lip','rear_bumper_lower_bolts','rest','_low',1.9,MM,'rests')
joint('rbumper.plate','body','rear_bumper_cover','face','plate_in',1.6,MM,['rear_bumper_plate_screws']);joint('rbumper_plate_screw','body','rear_bumper_plate_screws','thread','plate_in',.54,MM,'itself');joint('rbumper_plate_screw.seat','rear_bumper_cover','rear_bumper_plate_screws','rest','plate',1.6,MM,'rests')
joint('rbumper.beam','rear_bumper_reinforcement','rear_bumper_cover','face','clip_in',1.9,MM,['rear_bumper_beam_clips']);joint('rbumper_beam_clip','rear_bumper_reinforcement','rear_bumper_beam_clips','plug','clip_in',.66,MM,'itself');joint('rbumper_beam_clip.seat','rear_bumper_cover','rear_bumper_beam_clips','rest','clip',1.9,MM,'rests')
PT['snap_b']=(P3('snap')+Nn('snap')*1.9,Nn('snap'));joint('rbumper_snap','rear_bumper_cover','rear_bumper_snaps','face','snap',2.,MM,'itself');joint('rbumper_snap.body','body','rear_bumper_snaps','plug','snap_b',1.4,MM,'itself')
n=0
for x,y,z in NU:
    if x>0:
        n+=1;joint('rbeam.%d'%n,'body','rear_bumper_reinforcement','face',None,2.,MM,['rear_bumper_reinforcement_nuts'],(x,Yb,z),(0,-1,0));joint('rbeam_nut.%d'%n,'body','rear_bumper_reinforcement_nuts','thread',None,.72,MM,'itself',(x,Yb+.28,z),(0,1,0));joint('rbeam_nut.%d.seat'%n,'rear_bumper_reinforcement','rear_bumper_reinforcement_nuts','rest',None,1.7,MM,'rests',(x,Yb+.28,z),(0,1,0))
for i in(1,2,3):
    q='lip%d'%i;PT[q+'t']=(P3(q)+UP*T_,UP);PT[q+'v']=(P3('v_'+q)-UP*T_,-UP)
    joint('rlip.%d'%i,'rear_bumper_cover','rear_lip','face',q,1.4,E_,['rear_lip_screws']);joint('rvalance.%d'%i,'rear_lip','rear_valance','face','_'+q,1.4,E_,['rear_lip_screws'])
    joint('rlip_nut.%d'%i,'rear_bumper_cover','rear_lip_nuts','clamp',q+'t',1.1,E_,'itself');joint('rlip_screw.%d'%i,'rear_lip_nuts','rear_lip_screws','thread',q+'t',.43,E_,'itself');joint('rlip_screw.%d.seat'%i,'rear_valance','rear_lip_screws','rest',q+'v',1.4,E_,'rests')
joint('rlip.arch','rear_bumper_cover','rear_lip','face','arch',1.9,E_,['rear_bumper_arch_bolts']);joint('rlip.low','rear_bumper_cover','rear_lip','face','low',1.9,E_,['rear_bumper_lower_bolts'])
joint('side_marker_rear','rear_bumper_cover','side_marker_rear','face','marker',15.,'photo p8',['side_marker_rear_screws'])
for i in(1,2):joint('side_marker_rear_screw.%d'%i,'rear_bumper_cover','side_marker_rear_screws','thread','marker_s%d'%i,.28,E_,'itself');joint('side_marker_rear_screw.%d.seat'%i,'side_marker_rear','side_marker_rear_screws','rest','marker_s%d'%i,.62,E_,'rests')
joint('trunk_lock_cylinder','rear_bumper_cover','trunk_lock_cylinder','bore','lockc',2.2,'photo p7','itself')
json.dump(J,open('/tmp/w/s2/rbumper.json','w'),indent=1);print('joints',len(J))

bpy.data.libraries.write('/tmp/w/s2/rbumper.blend',set(OUT),fake_user=True);print('SAVED',sum(len(p.vertices)-2 for o in OUT for p in o.data.polygons)
)
for o in OUT:c=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);print('%-32s %6d'%(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)),c.min(0).round(1),c.max(0).round(1))
#[0].round(2).tolist(),v[1].round(2).tolist()) for k,v in PT.items()})
