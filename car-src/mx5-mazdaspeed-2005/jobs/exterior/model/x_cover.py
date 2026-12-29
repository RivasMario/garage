"""front_bumper_cover: painted bumper cover, one connected sheet with 0.3 wall.
Run: python3 /tmp/w/ext/x_cover.py    writes /tmp/w/ext/cover.blend
The driver's half of the OUTER face is built from patches that share their edge points (skin trimmed on the seams, rolled edges, flanges, fog pocket),
mirrored, welded, then given its wall by an inner copy. Normals are those of the surfaces, not of the triangles.
Skin: r(theta, z) = nose.cover, 0.8 deeper where the lip lies on it, swinging out to the lip at the under edge."""
import sys;sys.path[:0]=['/tmp/w/ext','/tmp/w/ms_cover/model']
from base import *
import csg,nose
import numpy as np
from manifold3d import CrossSection as CS,JoinType
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator,CubicSpline
mat('paint',(88,87,97),.30,.6,coat=1);mat('amber',(214,98,10),.18,0,alpha=.95,coat=1);mat('lens',(150,155,160),.08,.1,alpha=.5,coat=1);mat('reflector',(205,207,210),.12,1);mat('emblem',(196,198,202),.14,1)
AN=json.load(open('/tmp/w/ext/anchors.json'));at=lambda k:np.array(AN[k]['at'])
T_=.30;K=82.;RO=.25;GAP=.2                    # wall, cm per radian of the flat drawing (u = K theta), edge radius, seam gap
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
def prm(p):t,z=nose.where(p);return np.stack([t*K,z],-1)
C={k:nose.curve(k) for k in nose._J['curves']}
# ------------------------------------------------------------------ flat geometry (polygons and polylines as n x 2 arrays)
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
def cs2(l):l=np.asarray(l,float);l=l if ccw(l) else l[::-1];return CS([l.tolist()])
def big(c):return max((np.array(q) for q in c.to_polygons()),key=lambda q:abs((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()))
def offs(l,d,n=48):return big(cs2(l).offset(d,JoinType.Round,2,n))
def rect(x0,y0,x1,y1,r=0):q=CS.square((x1-x0,y1-y0)).translate((x0,y0));return q.offset(-r,JoinType.Round,2,24).offset(r,JoinType.Round,2,24) if r else q
def segm(l,step):
    l=np.asarray(l,float);o=[l[:1]]
    for a,b in zip(l,l[1:]):n=max(1,int(math.ceil(np.linalg.norm(b-a)/step)));o.append(a+(b-a)*np.arange(1,n+1)[:,None]/n)
    return np.vstack(o)
def thin(l,tol):
    """Douglas-Peucker"""
    l=np.asarray(l,float)
    if len(l)<3:return l
    d=segd(l,l[[0,-1]])[0];k=int(d.argmax());return np.vstack([thin(l[:k+1],tol)[:-1],thin(l[k:],tol)]) if d[k]>tol else l[[0,-1]]
def upto(l,s,rest=False):
    """polyline up to length s, or from there on"""
    l=np.asarray(l,float);a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];p=np.array([[np.interp(s,a,l[:,i]) for i in(0,1)]]);return np.vstack([p,l[a>s+1e-6]]) if rest else np.vstack([l[a<s-1e-6],p])
# ------------------------------------------------------------------ the skin
lb=C['lipbot'];_o=np.argsort(nose.where(lb)[0]);_t=nose.where(lb)[0][_o];_t[0]=min(_t[0],0)
f_zlb=PchipInterpolator(_t,lb[_o,2]);f_rlb=PchipInterpolator(_t,np.hypot(lb[_o,0],lb[_o,1]-20))
cl=lambda th:np.clip(np.abs(th),0,_t[-1])
zb=lambda th:f_zlb(cl(th))+.9                 # under edge: lower face of the under flange
lt=C['liptop'];_a=np.argsort(nose.where(lt)[0]);_lt=nose.where(lt)[0][_a];f_zlt=PchipInterpolator(_lt,lt[_a,2]);zlt=lambda th:f_zlt(np.clip(th,_lt[0],_lt[-1]))
def seamline():
    """where the skin starts to step in, (u, z), from H over G and R to the arch"""
    H=prm(nose.P['H']);G=prm(nose.P['G']);ar=prm(C['arm']);ar=ar[np.argsort(-ar[:,1])];ar=ar[ar[:,1]<G[1]-.6]
    top=[H+[-4,0],H,G+[-.35,0]];sh=.15+.35*sst((G[1]-ar[:,1])/3)
    arm=ar-np.c_[sh,0*sh];th=np.linspace(_lt[0],1.35,60);z=zlt(th);d=nose.radius('lip',th,z)-nose.radius('cover',th,z);z=z+.05-.60*sst(d/1.5)
    arm=arm[arm[:,1]>z[0]+.5];return np.vstack([top,arm,np.c_[th*K,z]])
SEAM=seamline();COVERED=offs(offs(np.vstack([SEAM,[[1.35*K,-66],[-10,-66],[-10,-44],[SEAM[0,0],-44]]]),-.3),.3)
SW=.36                                        # width of the step
ca=np.array([36.05,-18.6]);cb=np.array([29.6,-29.6]);cu=unit(cb-ca);cn=np.array([-cu[1],cu[0]])
if cn[0]<0:cn=-cn
def crease(th,z,r):
    x=r*np.sin(np.abs(th));q=np.stack([x-ca[0],z-ca[1]],-1);a=q@cu;d=q@cn;w=.09+.045*np.clip(a,0,14)
    kink=w*np.logaddexp(0,d/w)*np.exp(-np.clip(d,-5,60)/2.2);return -.80*kink*(1-sst((a-1)/11.5))*sst((a+5)/4)
def low(th,z):return np.minimum(nose.radius('lip',th,z)-.8,f_rlb(cl(th))-1.65)
def R(th,z):
    th=np.asarray(th,float);z=np.asarray(z,float);a=np.abs(th);c=nose.radius('cover',a,z);c=c+crease(a,z,c)
    q=np.stack([a*K,z],-1);sh_=a.shape;q=q.reshape(-1,2);s=np.where(isin(q,COVERED),segd(q,COVERED,True)[0],0.).reshape(sh_);k=sst(s/SW);L=low(a,z)
    inn=np.minimum(c-.8,nose.radius('lip',a,z)-.65);H=np.clip(zlt(a)-.3-zb(a),1.3,3.2)
    w=np.maximum(1-sst((z-zb(a)-.5)/(H-.5)),1-sst((a-.36)/.16));return c+k*(inn+(L-inn)*w-c)
def S(uz):
    uz=np.asarray(uz,float);th,z=uz[...,0]/K,uz[...,1];r=R(th,z);return np.stack([r*np.sin(th),20-r*np.cos(th),z],-1)
def N(uz,h=.012):
    uz=np.asarray(uz,float);e=np.array([h,0]);g=np.array([0,h]);return unit(np.cross(S(uz+e)-S(uz-e),S(uz+g)-S(uz-g)))
# ------------------------------------------------------------------ sheet collector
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
O=Sheet()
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
# ------------------------------------------------------------------ edges
def frame_(uz,closed=False,mid=()):
    """points on the skin, normal n and direction c out over the edge (domain on the left of the chain)"""
    p=S(uz);n=N(uz);t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0)
    for i in mid:t[i]=[np.sign(t[i][0]),0,0];n[i][0]=0
    n=unit(n);c=unit(np.cross(unit(t),n));return p,n,c
def beta(n,c,f):return np.arctan2(-(f*n).sum(1),(f*c).sum(1))
def pull(E,F,gap,r,closed=False,mid=()):
    """seam (u, z) -> where the skin ends and the rounding starts"""
    p,n,c=frame_(E,closed,mid);b=beta(n,c,F(p,n,c));q=p-c*(gap+r*np.minimum(1,np.tan(np.clip(b,.1,1.6)/2)))[:,None]
    return prm(q)
def strip(uz,F,r=RO,seg=3,tails=(1.0,),closed=False,mid=(),m='paint',L=None):
    """rounding over the edge, then straight along F. Returns the rows"""
    p,n,c=frame_(uz,closed,mid);f=unit(F(p,n,c));b=beta(n,c,f);cen=p-r*n;n2=np.cos(b)[:,None]*n+np.sin(b)[:,None]*c
    k=cen-(T_-r)*(n+n2)/(1+(n*n2).sum(1))[:,None];P=[];Q=[];I=[]
    for i in range(seg+1):a=(b*i/seg)[:,None];q=np.cos(a)*n+np.sin(a)*c;P.append(cen+r*q);Q.append(q);I.append(k)
    e=P[-1]
    for l in tails:x=e+f*(l if L is None else l*L[:,None]);P.append(x);Q.append(n2);I.append(x-n2*T_)
    P,Q,I=map(np.array,(P,Q,I));O.grid(P,Q,m,I,closed);return P,Q,I,f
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
def corner(A,B,k):
    """closes the corner between the end of strip A and the start of strip B, first k rows"""
    for a,b in((A,B),):
        P=np.stack([a[0][:k,-1],unit(a[0][:k,-1]+b[0][:k,0])*0+(a[0][:k,-1]+b[0][:k,0])/2,b[0][:k,0]],1);Q=np.stack([a[1][:k,-1],unit(a[1][:k,-1]+b[1][:k,0]),b[1][:k,0]],1)
        I=np.stack([a[2][:k,-1],(a[2][:k,-1]+b[2][:k,0])/2,b[2][:k,0]],1);d=np.linalg.norm(P[:,0]-P[:,2],axis=1);P[:,1]+=Q[:,1]*(d*.13)[:,None];O.grid(P,Q,'paint',I)
fIn=lambda p,n,c:-n
def fSide(p,n,c):return unit(np.c_[-(p[:,0]),20-p[:,1],0*p[:,0]])                              # level, towards the middle of the car
def fArch(p,n,c):return np.tile([-1.,0,0],(len(p),1))
def fHood(p,n,c):return np.tile(unit(np.array([0,.10,-1.])),(len(p),1))
def fGr(p,n,c):return np.tile(unit(np.array([0,1.,.08])),(len(p),1))
D=.6                                                                                              # dense step while the chains are fitted
side=prm(C['side']);side=side[np.argsort(-side[:,0])];side=res(side,D)                            # A -> S
arch=prm(C['arch']);arch=arch[np.argsort(arch[:,1])];arch=res(arch,D)                             # LT -> A
la=prm(C['lamp']);i0=min(range(len(la)),key=lambda i:np.hypot(*(la[i]-prm(nose.P['S']))));i1=min(range(len(la)),key=lambda i:np.hypot(*(la[i]-prm(nose.P['T']))))
lamp=np.array([la[i%len(la)] for i in range(i0,i1+(len(la) if i1<i0 else 0)+1)]);lamp=res(lamp,D)     # S -> T
hood=prm(C['hoodseam']);hood=hood[np.argsort(-hood[:,0])];hood=np.vstack([hood[hood[:,0]>.4],[0,hood[-1,1]]]);hood=res(hood,D)     # T -> middle
gr=prm(C['grtop']);gr=gr[np.argsort(gr[:,0])];gr=np.vstack([[0,gr[0,1]],gr[gr[:,0]>.4]]);gr=res(gr,D)                             # middle -> H
side=pull(side,fSide,GAP,RO);arch=pull(arch,fArch,0,RO);lamp=pull(lamp,fIn,GAP,RO);hood=pull(hood,fHood,GAP,RO,mid=(-1,));hood[-1,0]=0;gr=pull(gr,fGr,0,RO,mid=(0,));gr[0,0]=0
arch,side=meet(arch,side);side,lamp=meet(side,lamp);lamp,hood=meet(lamp,hood)
zlow=float(zb(arch[0,0]/K-.013))+RO;a0=arch[0];archlow=np.array([[nose.where(nose.P['LB'])[0]*K-1.0,zlow],[a0[0]-1.75,(zlow+a0[1])/2-.8],[a0[0]-1.05,a0[1]-1.8],[a0[0]-.35,a0[1]-1.05],[a0[0],a0[1]-.35]]);archlow=np.vstack([segm(archlow[:2],1.3),archlow[2:],[a0]])
zs=SEAM[-1,1];fine=np.vstack([archlow,arch[1:]]);fine=np.array([[np.interp(z,fine[:,1],fine[:,0]),z] for z in zs+np.array([-.75,-.42,-.28,-.14,-.02,.12,.45])]);dn=arch;arch=resa(arch[arch[:,1]>zs+1.],1.9);side=res(side,2.8);lamp=resa(lamp,2.3);hood=res(hood,1.8);gr=res(gr,1.9)
A_all=np.vstack([archlow[archlow[:,1]<zs-1.2],fine,arch])
# the opening: 1.0 outside the lip's edge at the side, bar 2.5 high below
gb=prm(C['grbot']);gb=gb[np.argsort(-gb[:,0])];gb=res(gb,.5);t=unit(np.gradient(gb,axis=0));gb=gb+(1.6+.9*sst((gb[:,1:]*-1-42.)/1.5))*np.c_[-t[:,1],t[:,0]]*np.where((np.c_[-t[:,1],t[:,0]]*[1,-1]).sum(1)>0,1.,-1.)[:,None]
gb=gb[(gb[:,1]<gr[-1,1]-.9)&(gb[:,0]>1)];gb[:,1]=np.maximum(gb[:,1],-55.35);gb[:,1]=np.minimum(gb[:,1],-55.35+4*sst((gb[:,0]-26)/9)**1.)if 0 else gb[:,1]
gb=np.vstack([gb,[0,gb[-1,1]]]);k=np.argmin(np.abs(gb[:,0]-27));gside=np.vstack([gr[-1:],gr[-1]+[[.1,-.5],[.6,-.85],[1.7,-1.05]],res(gb[:k+1][gb[:k+1,1]<gr[-1,1]-1.7],1.5)]);gbar=res(gb[k:],1.7);gbar[-1,0]=0
# bottom chain
tb=np.linspace(0,A_all[0,0],int(A_all[0,0]/1.9)+1);bot=np.c_[tb,zb(tb/K)+RO];bot[-1]=A_all[0]
zm=np.linspace(hood[-1,1],gr[0,1],16)[1:-1];mid1=np.c_[0*zm,zm];zm=np.linspace(gbar[-1,1],bot[0,1],5)[1:-1];mid2=np.c_[0*zm,zm]
outer=np.vstack([bot[:-1],A_all[:-1],side[:-1],lamp[:-1],hood[:-1],hood[-1:],mid1,gr[:-1],gside[:-1],gbar[:-1],gbar[-1:],mid2])
# holes: fog pocket and side marker, clockwise
fog=prm(C['fog']);fog=fog[::-1] if ccw(fog) else fog
fog=np.vstack([fog,fog[:1]]);fog=resa(fog,1.35,.16,.5)[:-1]
SEAT=np.array([54.5,-36.5,-47.0]);RS=4.7
def fFog(p,n,c):q=SEAT-p;q=np.c_[q[:,0]*.18,np.full(len(p),1.),q[:,2]*.18];return unit(q)
fogP=pull(fog,fFog,0,RO,True)
def slot(lx,ly,n=9):
    r=ly/2;a=lx/2-r;v=np.linspace(-math.pi/2,math.pi/2,n);q=np.r_[np.c_[a+r*np.cos(v),r*np.sin(v)],np.c_[-a-r*np.cos(v),-r*np.sin(v)]]
    l=np.linspace(0,1,6)[1:-1,None];return np.vstack([q[:n],q[n-1]*(1-l)+q[n]*l,q[n:],q[-1]*(1-l)+q[0]*l])
Mk=nose.P['M'];mt,mz=nose.where(Mk);ex=nose.cover(mt+.01,mz)-nose.cover(mt-.01,mz);q=slot(15.4+.3,4.2+.3)[::-1]
mk=np.c_[(mt+q[:,0]*.02/np.linalg.norm(ex))*K,mz+q[:,1]]                                          # rounding of 0.15 starts 0.15 outside the slot
# grid of the skin
us=np.arange(1.35,108,2.7);g=[]
for j,z in enumerate(np.arange(-57,-17,2.05)):g+=[(u+(1.3 if j%2 else 0),z) for u in us]
g=np.array(g);d=segd(g,COVERED,True)[0];inside=isin(g,COVERED);g=g[~((d<1.)|(inside&(g[:,1]<zlt(g[:,0]/K)-.4)&(g[:,0]>40)))]
lines=[]
for s_ in(-.05,.07,.18,.29,.42):
    o=offs(COVERED,-s_);bx=prm(nose.P['H'])[0]-2;ok=(o[:,0]>bx)&(o[:,0]<1.34*K)&(o[:,1]>-58);k=int(np.where(~ok)[0][0]);o=np.roll(o,-k,0);ok=np.roll(ok,-k)
    for a in np.where(ok&~np.roll(ok,1))[0]:
        b=a
        while b<len(ok) and ok[b]:b+=1
        if b-a>3:lines.append(segm(thin(o[a:b],.012),1.5))
wl=[]
for f_ in(.02,.25,.42,.58,.75,.98):
    th=np.linspace(gbar[0,0]/K,1.1,46);H=np.clip(zlt(th)-.3-zb(th),1.3,3.2);wl.append(np.c_[th*K,zb(th)+.5+(H-.5)*f_])
for x in wl:lines.append(x)
def xz(x,z):th=np.arcsin(np.clip(x/78,-1,1));return np.array([th*K,z])
cr=[]
for off_ in(-1.2,-.35,0,.35,1.2,2.6):
    a=np.linspace(-.3,12.5,9);q=ca+cu*a[:,None]+cn*(off_*(1+.12*np.clip(a,0,14)))[:,None];r=nose.radius('cover',.45,q[:,1]);cr.append(np.c_[np.arcsin(q[:,0]/r)*K,q[:,1]])
cz=np.vstack([cr[0],cr[-1][::-1]]);g=g[~isin(g,offs(cz,.5))]
ring=offs(fogP,.9);ring=res(np.vstack([ring,ring[:1]]),1.5)[:-1]
g=g[~isin(g,offs(fogP,1.7))];ring=ring[~isin(ring,offs(COVERED,.4))]
lines+=cr;P_=np.vstack([g,ring]);v,f,_,nb=cdt([outer,fogP,mk],P_,lines,near=.33)
O.add(S(v),np.where((v[:,:1]==0)*[1,0,0],0,N(v)),f)
# ------------------------------------------------------------------ roundings and flanges
LA=np.r_[1-.85*sst((a0[1]+.5-A_all[:,1])/2.2)]
sA=strip(A_all,fArch,tails=());sS=strip(side,fSide,tails=());sL=strip(lamp,fIn,tails=(.95,));sH=strip(hood,fHood,tails=(.35,),mid=(-1,))
corner(sA,sS,4);corner(sS,sL,4);corner(sL,sH,4)
def tail(st,L,keys,rh,m='paint'):
    """flat part of an edge flange, with the holes at the joints `keys`"""
    e,n,f=st[0][-1],st[1][-1],st[3];s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))];ip=lambda a,x:np.stack([np.interp(x,s_,a[:,i]) for i in range(3)],-1);hs=[]
    for k_ in keys:
        x=np.linspace(0,s_[-1],4000);d=at(k_)-ip(e,x);l=(d*ip(f,x)).sum(1);q=np.linalg.norm(d-ip(f,x)*l[:,None],axis=1);j=int(q.argmin());hs.append(circ((x[j],l[j]),rh,12));print('  joint',k_,'off the flange by %.2f, %.2f from its edge'%(q[j],l[j]))
    lp=np.vstack([np.c_[s_,0*s_],np.c_[s_,L][::-1]]);v,fc,_,_=cdt([lp]+hs,[],near=.3);p=ip(e,v[:,0])+ip(f,v[:,0])*v[:,1:];nn=unit(ip(n,v[:,0]));O.add(p,nn,fc,m,p-nn*T_)
def circ(c,r,n=14):a=-np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
tail(sA,1.75*LA,['bumper_arch_clips.d%d'%i for i in(1,2,3)],.37);tail(sS,0*side[:,0]+1.7,['bumper_side_screws.d1','bumper_side_screws.d2'],.29)
def bend(P0,rows,nrm,m,closed=False):
    """further rows of points (list of arrays) after a strip; normals given"""
    P=np.array([P0]+rows);O.grid(P,np.array(nrm),m,None,closed);return P[-1]
def plan(loop,holes,zf,up,m,step,lines=(),t=T_,ends=None,extra=()):
    """flange seen from above: chain points in `loop` that already exist keep their height (ends = dict index -> (point, normal))"""
    lp=np.array(loop,float);x0,y0=lp.min(0);x1,y1=lp.max(0);q=np.array([(x,y) for x in np.arange(x0+step/2,x1,step) for y in np.arange(y0+step/2,y1,step)]);q=np.vstack([q,*extra]) if len(extra) else q
    v,f,first,nb=cdt([lp]+holes,q,lines,near=min(.3,step/3));h=.02;z=lambda a,b:zf(a,b);p=np.c_[v,z(v[:,0],v[:,1])]
    gx=(z(v[:,0]+h,v[:,1])-z(v[:,0]-h,v[:,1]))/2/h;gy=(z(v[:,0],v[:,1]+h)-z(v[:,0],v[:,1]-h))/2/h;n=np.c_[-gx,-gy,0*gx+1]*(1 if up else -1);n[v[:,0]==0,0]=0;n=unit(n)
    for i,(a,b) in (ends or {}).items():
        j=int(np.argmin(np.linalg.norm(v-a[:2],axis=1)));assert np.linalg.norm(v[j]-a[:2])<1e-3;p[j]=a;n[j]=unit(b)
    tt=t(v[:,0],v[:,1]) if callable(t) else np.full(len(v),t);O.add(p,n,f,m,p-n*tt[:,None])
def circ(c,r,n=14):a=-np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def halfcirc(r,cy,n=8,up=1):a=np.linspace(math.pi/2,-math.pi/2,n);return np.c_[r*np.cos(a),cy+r*np.sin(a)]
# --- under the hood: wall down, bend back, flange with steps and the two ears
EX,EY=at('bumper.ear.d')[:2];ZE=-20.0+T_
bmp=lambda x,a,b,w:sst((x-a+w)/w)*(1-sst((x-b)/w))
def zH(x,y):
    a=np.abs(x);z=-20.5+.42*bmp(a,20.6,23.4,.35)*sst((-43.25-y)/.4+.9)+.42*bmp(a,12.4,15.4,.35)-.28*(1-sst((a-9.2)/.5));e=bmp(a,EX-1.5,EX+1.5,.7);return z+(ZE-z)*e
w0=sH[0][-1];fr=[];FR=.3;n0=sH[1][-1];rows=[];nr=[n0]
yw=w0[:,1];zt=zH(w0[:,0],yw+.4);FR=np.clip((w0[:,2]-zt)*.8,.06,.3)                                                                  # the wall ends FR above the flange (concave fillet)
for i in range(4):
    a=i/3*math.pi/2;y=yw+.08+FR*(1-math.cos(a));z=zt+FR*(1-math.sin(a));rows.append(np.c_[w0[:,0],y,z]);nr.append(np.c_[0*y,np.full(len(y),math.cos(a)),np.full(len(y),math.sin(a))])
nr[0]=n0;fl=bend(w0,rows,nr,'paint')
fl0=fl[::-1]                                                                                      # x 0 -> T
xt=fl0[-1,0];yb=lambda x:-43.5-.9*(1-sst((abs(x)-9.2)/.5))
back=[(xt,max(fl0[-1,1]+.35,-42.6)),(33.4,-42.7),(EX+1.5,-42.3),(EX+1.5,EY)]+[(EX+1.5*math.cos(a),EY+1.5*math.sin(a)) for a in np.linspace(0,math.pi,11)[1:-1]]+[(EX-1.5,EY),(EX-1.5,-42.6),(EX-1.9,-43.3),(EX-2.6,-43.5)]
back+=[(x,yb(x)) for x in np.r_[np.arange(26.5,10.5,-1.6),9.9,9.7,9.5,9.3,9.2,8.,6.,4.,2.,0]]
ym=np.linspace(back[-1][1],fl0[0,1],4)[1:-1]
loop=np.vstack([fl0[:,:2],back,np.c_[0*ym,ym]]);keepx=[20.25,20.6,23.4,23.75,12.05,12.4,15.4,15.75,EX-2.2,EX-1.8,EX+1.8,EX+2.2]
ln=[np.c_[np.full(6,x),np.linspace(-46.6,-42.4,6)] for x in keepx]
plan(loop,[circ((EX,EY),.36),circ((18.,-44.6),.4),circ((26.,-44.2),.3,10)],zH,True,'paint',1.5,ln,ends={i:(q,(0,0,1)) for i,q in enumerate(fl0)})
# --- above the mouth: back 3 cm, up, level flange under the beam
sG=strip(gr,fGr,tails=(2.45,),mid=(0,));e=sG[0][-1];x=e[:,0];ZG=-38.95-T_;taper=1-sst((x-30.6)/6.5)
zt=e[:,2]+np.maximum(.16,(ZG-e[:,2])*taper);rr=np.minimum(.35,(zt-e[:,2])*.45);rows=[];nr=[sG[1][-1]]
for i in range(1,4):a=i/3*math.pi/2;rows.append(np.c_[x,e[:,1]+rr*np.sin(a),e[:,2]+rr*(1-np.cos(a))]);nr.append(np.c_[0*x,0*x+math.sin(a),0*x-math.cos(a)])
y1=rows[-1][:,1]
for i in range(4):a=i/3*math.pi/2;rows.append(np.c_[x,y1+.02+rr*(1-np.cos(a)),zt-rr*(1-np.sin(a))]);nr.append(np.c_[0*x,0*x+math.cos(a),0*x-math.sin(a)])
nr=[np.array(q) for q in nr];nr[1:4]=[unit(q*[1,-1,1]*[1,-1,1]) for q in nr[1:4]]
top=bend(e,rows,nr,'paint');ks=x<30.9;fc=top[ks];xe=fc[-1,0]
bk=[(xe,-48.3),(xe-.25,-47.75),(xe-.8,-47.5)]+[(q,-47.5) for q in np.linspace(28,0,15)];ym=np.linspace(-47.5,fc[0,1],5)[1:-1]
c0=halfcirc(.42,-51.);loop=np.vstack([fc[:,:2],bk,[[0,-49.]],c0[:1]*[0,1],c0[1:-1],c0[-1:]*[0,1],[[0,(c0[-1,1]+fc[0,1])/2]]])
plan(loop,[circ(at('bumper.beam.d')[:2],.36),circ(at('bumper_grille_clips.3')[:2],.42)],lambda a,b:0*a+ZG,False,'plastic',2.0,ends={i:(q,(0,0,-1)) for i,q in enumerate(fc)})
# --- bar behind the lip under the mouth
strip(gbar,lambda p,n,c:np.tile(unit(np.array([0,1.,-.05])),(len(p),1)),tails=(.8,),mid=(-1,),m='plastic')
# --- fog pocket
p,Q,I,ff=strip(fogP,fFog,seg=4,tails=(),closed=True);e=p[-1];a=np.arctan2(e[:,2]-SEAT[2],e[:,0]-SEAT[0]);cs_=np.c_[np.cos(a),0*a,np.sin(a)]
RT=RS+.95;end=SEAT+cs_*RT-[0,.35,0];L=np.linalg.norm(end-e,axis=1)[:,None];rows=[e];ts=np.linspace(0,1,7)[1:]
for t in ts:rows.append(e*(2*t**3-3*t*t+1)+ff*L*(t**3-2*t*t+t)*1.0+end*(-2*t**3+3*t*t)+np.array([0,1,0])*L*(t**3-t*t)*.8)
for i in range(1,4):b=i/3*math.pi/2;rows.append(SEAT+cs_*(RT-.35*(1-math.cos(b)))-[0,.35*(1-math.sin(b)),0])
rows.append(SEAT+cs_*RS);G=np.array(rows);du=np.roll(G,-1,1)-np.roll(G,1,1);dv=np.gradient(G,axis=0);nn=unit(np.cross(du,dv));mid_=nn*0+[SEAT[0],0,SEAT[2]]
s_=np.sign(((mid_-G*[1,0,1])*nn).sum(-1).sum());nn*=s_;nn[0]=Q[-1]
for i in range(4):b=i/3*math.pi/2;nn[7-1+i]=unit(-cs_*math.cos(b)+np.array([0,-math.sin(b),0]))
nn[-1]=[0,-1,0];O.grid(G,nn,'paint',G-nn*T_,True)
# --- side marker
strip(mk,lambda p,n,c:np.tile(-unit(np.array(AN['side_marker.d']['dir'])),(len(p),1)),r=.15,seg=3,tails=(.55,),closed=True)
# --- under flange with the tabs for the undertray
sB=strip(bot,lambda p,n,c:unit(np.c_[-p[:,0],20-p[:,1],0*p[:,0]]),tails=(.06,),mid=(0,),m='plastic');e=sB[0][-1].copy();lbl=np.vstack([[(0,lb[_o[0],1])],lb[_o][:,:2]]);lbl=lbl[np.r_[True,np.linalg.norm(np.diff(lbl,axis=0),axis=1)>1e-6]]
lbz=np.interp(np.arange(len(lbl)),np.arange(len(lbl)),np.r_[lb[_o[0],2],lb[_o][:,2]][-len(lbl):]);lbs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(lbl,axis=0),axis=1))]
tabs=[(0.,-51.5),(25.5,-51.5)];ZT=-57.4-.25
def zU(x,y):
    s=segd(np.c_[x,y],lbl)[1];z=np.interp(s,lbs,lbz)+.9
    for tx,_ in tabs:
        yi=-55.7 if tx==0 else -52.05;k=sst((y-yi)/.75)*(np.abs(x-tx)<1.9);z=z+(ZT-z)*k
    return z
full=np.vstack([lbl*[-1,1],lbl[::-1]])[1:];full=np.vstack([lbl[::-1]*[-1,1],lbl[1:],[(lbl[-1,0],25),(-lbl[-1,0],25)]]);inner=cs2(full).offset(-4.05,JoinType.Round,2,48)
far=cs2(np.vstack([e[:,:2]*[1,1],[(0,e[-1,1])]]));bandg=(far-inner)+rect(-1.8,-57,1.8,-48.5,.4)+rect(23.7,-54,27.3,-48.5,.4);bandg=bandg^rect(0,-70,80,e[-1,1])
r_=big(bandg);cc=r_ if ccw(r_) else r_[::-1]
# free rim after the chain, from the arch back to the middle
j0=int(np.argmin(np.linalg.norm(cc-e[-1,:2],axis=1)));cc=np.roll(cc,-j0,0);j1=int(np.argmin(np.linalg.norm(cc-e[0,:2],axis=1)));rim=cc[1:j1]
rim=segm(thin(np.vstack([e[-1,:2],rim,e[0,:2]]),.01),1.8)[1:-1]
kx=np.where(rim[:,0]<1e-6);rim[kx,0]=0
def cuthole(lp,cy,r):
    """a hole on the middle line becomes a bay of the half outline"""
    c=halfcirc(r,cy);c[[0,-1],0]=0;x0=np.where((lp[:,0]==0))[0];ys_=lp[x0,1];lp=np.array([q for q in lp if not(q[0]==0 and abs(q[1]-cy)<r+.12 and len(lp)and not np.isclose(q[1],e[0,1]))])
    for i in range(len(lp)):
        a,b=lp[i],lp[(i+1)%len(lp)]
        if a[0]==0 and b[0]==0 and a[1]>cy>b[1]:return np.vstack([lp[:i+1],c,lp[i+1:]])
    raise SystemExit('hole misses the middle')
loop=np.vstack([e[:,:2],rim]);loop=cuthole(cuthole(loop,at('lip.screw.3')[1],.29),-50.,.35)
hs=[circ(at(k)[:2],.29,10) for k in('lip.screw.4','lip.screw.5','lip.under.d1','lip.under.d2','lip.under.d3')]+[circ((25.5,-50.),.35)]
ln=[np.c_[np.linspace(a+.1,b-.1,4),np.full(4,yy)] for a,b,y0 in((0,1.8,-55.7),(23.7,27.3,-52.05)) for yy in y0+np.array([0,.25,.5,.75])]
plan(loop,hs,zU,False,"plastic",2.9,ln,t=lambda x,y:np.where(zU(x,y)<ZT+.05,.25,T_),ends={i:(q,(0,0,-1)) for i,q in enumerate(e)})
# ------------------------------------------------------------------ mirror, weld, wall
p=np.vstack(O.p);n=np.vstack(O.n);I=np.vstack(O.i);F=[];Mi=[];Bk=[]
for q,m_,b_ in zip(O.f,O.m,O.b):
    for t in([q] if len(q)==3 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]):F.append(t);Mi.append(m_);Bk.append(b_)
F=np.array(F);Mi=np.array(Mi);k=len(p);mir=np.array([-1,1,1]);p=np.vstack([p,p*mir]);n=np.vstack([n,n*mir]);I=np.vstack([I,I*mir]);F=np.vstack([F,F+k]);Mi=np.r_[Mi,Mi]
p[np.abs(p[:,0])<2e-3,0]=0
def weld(p,tol=2e-3):
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q=cKDTree(p).query_pairs(tol,output_type='ndarray');return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
kn,w=weld(p);W=np.zeros((kn,3));np.add.at(W,w,p);cnt=np.bincount(w)[:,None];W/=cnt
have=~np.isnan(I[:,0]);J=np.zeros((kn,3));jc=np.zeros(kn);np.add.at(J,w[have],I[have]);np.add.at(jc,w[have],1)
nw=np.zeros((kn,3));np.add.at(nw,w,n);nw=unit(nw);inn=np.where(jc[:,None]>0,J/np.maximum(1,jc)[:,None],W-nw*T_)
G_=w[F];good=(G_[:,0]!=G_[:,1])&(G_[:,1]!=G_[:,2])&(G_[:,0]!=G_[:,2]);Bk=np.r_[Bk,np.array(Bk)+1000];F=F[good];G_=G_[good];Mi=Mi[good];Bk=Bk[good]
fn=np.cross(W[G_[:,1]]-W[G_[:,0]],W[G_[:,2]]-W[G_[:,0]]);avg=n[F].sum(1);_,bi=np.unique(Bk,return_inverse=True);fl_=(np.bincount(bi,(fn*avg).sum(1))<0)[bi];F[fl_]=F[fl_][:,::-1];G_[fl_]=G_[fl_][:,::-1]
# every inner edge must have exactly two faces running opposite ways
ed={}
for i,t in enumerate(G_):
    for a,b in((0,1),(1,2),(2,0)):ed.setdefault((t[a],t[b]),[]).append((i,a,b))
bad=[k_ for k_,v_ in ed.items() if len(v_)>1];print('edges used twice the same way:',len(bad),[W[a].round(1).tolist() for a,b in bad[:12]])
rim_=[(k_,v_[0]) for k_,v_ in ed.items() if (k_[1],k_[0]) not in ed]
vs=np.vstack([W,inn]);fs=[];ns=[];ms=[]
for t,f_,m_ in zip(G_,F,Mi):fs.append(tuple(t));ns.append(n[f_]);ms.append(0 if m_=='paint' else 1)
for t,f_ in zip(G_,F):fs.append((t[2]+kn,t[1]+kn,t[0]+kn));ns.append(-n[f_][::-1]);ms.append(1)
for (a,b),(i,x_,y_) in rim_:
    q=(b,a,a+kn,b+kn);nq=np.cross(vs[q[1]]-vs[q[0]],vs[q[3]]-vs[q[0]]);nq=nq/max(1e-9,np.linalg.norm(nq))
    for t in((b,a,a+kn),(b,a+kn,b+kn)):fs.append(t);ns.append(np.tile(nq,(3,1)));ms.append(ms[i])
# drop what has collapsed in the inner corners
kn2,w2=weld(vs,1.5e-3);X=np.zeros((kn2,3));np.add.at(X,w2,vs);X/=np.bincount(w2)[:,None];fs=w2[np.array(fs)];ns=np.array(ns);ms=np.array(ms)
ok=(fs[:,0]!=fs[:,1])&(fs[:,1]!=fs[:,2])&(fs[:,0]!=fs[:,2]);fs,ns,ms=fs[ok],ns[ok],ms[ok]
used=np.zeros(kn2,bool);used[fs]=True;mp=np.cumsum(used)-1;X=X[used];fs=mp[fs]
me=bpy.data.meshes.new('front_bumper_cover');me.from_pydata(X.tolist(),[],fs.tolist());me.materials.append(MATS['paint']);me.materials.append(MATS['plastic']);me.polygons.foreach_set('material_index',ms);me.polygons.foreach_set('use_smooth',[True]*len(fs))
ob=bpy.data.objects.new('front_bumper_cover',me);lib.col.objects.link(ob) if getattr(lib,'col',None) else bpy.context.scene.collection.objects.link(ob)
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
bpy.data.libraries.write('/tmp/w/ext/cover.blend',{ob},fake_user=True);print('SAVED')
