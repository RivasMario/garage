"""front_splash_shield (driver's side) and front_splash_shield_r, with front_splash_shield_fasteners (+ _r), in CAR coordinates.
Run: python3 /tmp/w/s2/x_shield.py   writes shield.blend and shield.json here. Fasteners after manual 684730710; the form is an estimate.
The side towards the wheel is a height h(u,x) over a line B(u) in the y-z plane: round the wheel, down in front of it, a folded air deflector, then the floor forward to the bumper cover.
Its edge lies on the back of the lips of fender and bumper cover. Helpers and method: x_ffender.py"""
import sys;sys.path[:0]=['/tmp/w/shn','/tmp/w/ms_shield/model']
from base import *
import csg,shell
from manifold3d import CrossSection as CS,JoinType
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator,CubicSpline
T_=.3;RO=.3;CY,CZ,R0=17.7,-45.3,36.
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
def cs2(l):l=np.asarray(l,float);l=l if ccw(l) else l[::-1];return CS([l.tolist()])
def big(c):return max((np.array(q) for q in c.to_polygons()),key=lambda q:abs((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()))
def offs(l,d,n=48):return big(cs2(l).offset(d,JoinType.Round,2,n))
def segm(l,step):
    l=np.asarray(l,float);o=[l[:1]]
    for a,b in zip(l,l[1:]):n=max(1,int(math.ceil(np.linalg.norm(b-a)/step)));o.append(a+(b-a)*np.arange(1,n+1)[:,None]/n)
    return np.vstack(o)
def thin(l,tol):
    """Douglas-Peucker"""
    l=np.asarray(l,float)
    if len(l)<3:return l
    d=segd(l,l[[0,-1]])[0];k=int(d.argmax());return np.vstack([thin(l[:k+1],tol)[:-1],thin(l[k:],tol)]) if d[k]>tol else l[[0,-1]]

# ------------------------------------------------------------------ the line B(u)
rad=np.radians;TH0=-13.6;Y1=-18.3;UR=.8;ZB=-58.7
_zt=PchipInterpolator([17,21,27,30,34,39,42.5,43.5,48.2,55],np.array([-56.21,-56.25,-56.07,-55.93,-55.73,-55.37,-55.12,-55.02,-54.61,-54.0])+.03)   # top of the cover's lower flange, over -y
a=rad(np.arange(TH0,180.01,.5));L_=[np.c_[CY+R0*np.cos(a),CZ+R0*np.sin(a)]]
L_.append(np.c_[np.full(80,Y1),np.linspace(CZ,ZB+UR,81)[1:]])
a=np.linspace(0,np.pi,25)[1:];L_.append(np.c_[Y1-UR+UR*np.cos(a),ZB+UR-UR*np.sin(a)])
yb=Y1-2*UR;RB=.6;zb=float(_zt(-(yb-RB)));L_.append(np.c_[np.full(6,yb),np.linspace(ZB+UR,zb-RB,7)[1:]])
a=np.linspace(0,np.pi/2,14)[1:];L_.append(np.c_[yb-RB+RB*np.cos(a),zb-RB+RB*np.sin(a)])
yy=np.arange(yb-RB-.3,-53.6,-.3);L_.append(np.c_[yy,_zt(-yy)])
_B=np.vstack(L_);_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_B,axis=0),axis=1))];_bs=[PchipInterpolator(_s,_B[:,i]) for i in(0,1)]
_uu=np.arange(0,_s[-1],.04);_t=np.stack([b(_uu,1) for b in _bs],1);_t=np.stack([np.convolve(np.pad(_t[:,i],3,'edge'),np.ones(7)/7,'valid') for i in(0,1)],1);_t=unit(_t)
def Bp(u):return np.stack([b(u) for b in _bs],-1)
def Bt(u):return unit(np.stack([np.interp(u,_uu,_t[:,i]) for i in(0,1)],-1))
uth=lambda th:R0*rad(np.asarray(th,float)-TH0);US=float(uth(180.));uz=lambda z:US+(CZ-np.asarray(z,float));UB=float(uz(ZB+UR));UE=UB+np.pi*UR+(zb-RB-ZB-UR)+RB*np.pi/2      # end of the last bend
ufl=lambda y:UE+(yb-RB-np.asarray(y,float))*1.0005                                    # place on the floor
# ------------------------------------------------------------------ lips of fender and cover, measured in sections round the wheel: angle, inner edge x, outer x, back of the lip r
LIP=np.array([(-15,73.65,75.26,37.72),(-10,76.98,78.57,36.88),(-5,79.08,80.61,36.07),(0,79.82,81.32,35.33),(5,79.95,81.44,34.68),(10,79.95,81.39,34.07),(15,79.8,81.3,33.58),(20,79.75,81.2,33.15),(25,79.59,81.09,32.78),(30,79.5,80.99,32.44),(35,79.41,80.91,32.16),(40,79.35,80.85,31.93),(45,79.33,80.82,31.79),(50,79.32,80.82,31.68),(55,79.35,80.84,31.58),(60,79.39,80.88,31.54),(65,79.45,80.94,31.53),(70,79.52,81.02,31.5),(75,79.61,81.1,31.55),(80,79.72,81.21,31.59),(85,79.85,81.34,31.5),(90,80,81.49,31.53),(95,80.15,81.64,31.65),(100,80.32,81.82,31.75),(105,80.28,81.81,31.96),(110,79.83,81.34,32.29),(115,79.15,80.65,32.69),(120,78.48,79.97,33.18),(125,77.88,79.38,33.77),(130,77.31,79.39,34.12),(135,77.64,79.71,34.43),(140,77.77,79.83,34.76),(145,77.62,79.68,35.06),(150,77.31,79.38,35.34),(155,76.95,79.02,35.6),(160,76.4,78.47,35.79),(165,75.68,77.76,35.9),(170,75.21,77.27,36.05),(175,74.96,77.03,36.31),(180,74.7,76.76,36.51),(185,74.27,76.32,36.59),(187,73.3,74.47,36.09)])
_lu=np.where(LIP[:,0]<=180,uth(LIP[:,0]),US-CZ*0+LIP[:,3]*np.sin(rad(LIP[:,0]-180)));_lh=np.where(LIP[:,0]<=180,LIP[:,3]-R0,Y1-(CY-LIP[:,3]*np.cos(rad(LIP[:,0]-180))))
_li=PchipInterpolator(np.r_[_lu,_lu[-1]+3],np.r_[LIP[:,1],70.]);_lx=PchipInterpolator(_lu,LIP[:,2]);_lr=PchipInterpolator(np.r_[_lu,uz(-52.5),uz(-54),UB+90],np.r_[_lh,0,0,0])
_ri=PchipInterpolator(np.r_[uth([-14,-10,-5,0,5,15,30,60,90,120,135,150,160,170,180]),uz(-49),uz(-53),UB+90],[1.55,.75,-.05,-.72,-1.05,-1.35,-1.5,-1.45,-1.4,-1.25,-.5,.6,1.15,1.3,1.35,1.2,0,0])
RIBS=[(2.,.42),(24.5,.42),(47.,.42),(69.,.42),(91.,.42),(112.,.42)]                       # formed ribs across the arch: angle, height away from the wheel
FR=[(-24.6,.5),(-29.6,.5),(-34.6,.5)]                                                    # ribs of the floor
PAN=(52.3,62.,-51.6,-37.2)                                                                # raised field of the front wall: x, x, z, z
rib=lambda d:1-sst((np.abs(d)-.35)/.75)
def h(u,x):
    l=_lr(u);d=_li(np.minimum(u,_lu[-1]+3))-.45-x;f=l+(_ri(u)-l)*sst(d/3.6);on=u<UB
    f=np.where(on,f,0.)
    f=f+np.where(on,.09*np.exp(-((u-uz(-47.8))/1.7)**2)*sst((x-72.6)/1.)*1.3,0)+np.where(on,.04*np.exp(-((u-uth(76))/6.)**2)*sst((x-79)/.5),0)
    for t,a_ in RIBS:f=f+a_*rib(u-uth(t))*sst((d-1.1)/1.1)*sst((x-69.3)/1.)
    f=f+.65*sst((x-PAN[0])/1.)*sst((PAN[1]-x)/1.)*sst((uz(PAN[2])-u)/1.)*sst((u-uz(PAN[3]))/1.)
    y=Bp(u)[...,0]
    for t,a_ in FR:f=f+np.where(u>UE,a_*rib(y-t)*sst((x-51.2)/1.1)*sst((63.2-x)/1.1),0)
    return f
def S(uv):
    uv=np.asarray(uv,float);u=np.clip(uv[...,0],0,_s[-1]-.05);x=-uv[...,1];b=Bp(u);t=Bt(u);q=h(u,x);return np.stack([x,b[...,0]+t[...,1]*q,b[...,1]-t[...,0]*q],-1)
def N(uv,e=.06):
    uv=np.asarray(uv,float);E=np.array([e,0]);g=np.array([0,e]);return unit(np.cross(S(uv+E)-S(uv-E),S(uv+g)-S(uv-g)))
def uvof(p):
    """(u, v) of a point near the surface"""
    p=np.asarray(p,float);k=np.linalg.norm(Bp(_uu)-p[1:],axis=1).argmin();return np.array([_uu[k],-p[0]])
class Sheet:
    def __init__(s):s.p=[];s.n=[];s.i=[];s.f=[];s.m=[];s.b=[];s.k=0
    def add(s,p,n,f,m='plastic',inn=None):
        p=np.asarray(p,float);n=unit(np.asarray(n,float));s.p.append(p);s.n.append(n);s.i.append(np.full(p.shape,np.nan) if inn is None else inn)
        s.f+=[tuple(x+s.k for x in q) for q in f];s.m+=[m]*len(f);s.b+=[len(s.p)]*len(f);s.k+=len(p)
    def grid(s,P,Nn,m='plastic',I=None,closed=False):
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
def frame_(uz,closed=False,mid=()):
    """points on the skin, normal n and direction c out over the edge (domain on the left of the chain)"""
    p=S(uz);n=N(uz);t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0)
    for i in mid:t[i]=[np.sign(t[i][0]),0,0];n[i][0]=0
    n=unit(n);c=unit(np.cross(unit(t),n));return p,n,c
def beta(n,c,f):return np.arctan2(-(f*n).sum(1),(f*c).sum(1))
def strip(uz,F,r=RO,seg=3,tails=(1.0,),closed=False,mid=(),m='plastic',L=None):
    """rounding over the edge, then straight along F. Returns the rows"""
    p,n,c=frame_(uz,closed,mid);f=unit(F(p,n,c));b=beta(n,c,f);cen=p-r*n;n2=np.cos(b)[:,None]*n+np.sin(b)[:,None]*c
    k=cen-(T_-r)*(n+n2)/(1+(n*n2).sum(1))[:,None];P=[];Q=[];I=[]
    for i in range(seg+1):a=(b*i/seg)[:,None];q=np.cos(a)*n+np.sin(a)*c;P.append(cen+r*q);Q.append(q);I.append(k)
    e=P[-1]
    for l in tails:x=e+f*(l if L is None else l*L[:,None]);P.append(x);Q.append(n2);I.append(x-n2*T_)
    P,Q,I=map(np.array,(P,Q,I));O.grid(P,Q,m,I,closed);return P,Q,I,f
def weld(p,tol=2e-3):
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q=cKDTree(p).query_pairs(tol,output_type='ndarray');return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
def circ(c,r,n=14):a=-np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
O=Sheet()
# ------------------------------------------------------------------ outline: outer edge, front of the floor, inner edge, rear end
o=[]
for t in np.r_[TH0,np.arange(-10,180.1,2.5)]:
    x=float(_lx(uth(t)))-.55
    if t<-11:x-=.25
    if 121<t<132.5:x=min(x,np.interp(t,[121,124,126,128,130,132,132.5],[79.3,77.9,76.6,76.25,75.8,75.6,75.6]))            # free of the fender's upright flange at the seam
    o.append((uth(t),x))
o+=[(uz(-47.5),float(_lx(uz(-47.5)))-.6),(uz(-49.6),73.6),(uz(-50.9),73.0),(uz(-52.4),71.8),(uz(-53.4),70.7),(uz(-54.3),69.45),(uz(-55.2),68.35),(uz(-55.75),66.9),(uz(-55.95),65.3),(uz(-56.6),65.0),(UB,65.0),(UB+2.9,65.0),(UE-.7,65.0),(UE-.2,65.6)]
o+=[(ufl(y),x) for x,y in((66.8,-21.3),(66.7,-26.5),(66.55,-29.9),(66.1,-31.4),(65.2,-33.8),(63.6,-37.1),(61.75,-41.2),(60.75,-43.6),(60.2,-44.45),(59.45,-44.4),(58.9,-43.3),(57.4,-43.2),(55.4,-45.3),(53.,-47.0),(50.5,-48.5),(48.0,-49.8))]
i_=[(uth(-0.),68.6),(uth(TH0),68.6)]
inn_=[(uz(-55.),48.),(uz(-49.0),48.),(uz(-49.0),62.6),(uth(158.3),62.6),(uth(158.3),66.3),(uth(155.5),67.3),(uth(130),67.35),(uth(119),68.6)]
loop=np.array(o+inn_+i_);loop=np.c_[loop[:,0],-loop[:,1]]
def rnd(l,a,b):l=offs(l,-a);l=offs(l,a+b);return offs(l,-b)
loop=rnd(loop,.55,.9);loop=loop if ccw(loop) else loop[::-1]
e0=int(np.argmin(np.abs(loop[:,0]-uth(TH0+.0))+np.abs(loop[:,1]+float(_lx(uth(TH0)))-.8)));loop=np.roll(loop,-e0,0)
cut=int(np.argmin(np.hypot(loop[:,0]-ufl(-49.8),loop[:,1]+48.)));LO=np.vstack([loop[:cut+1]]);LT=np.vstack([loop[cut:],loop[:1]])
LO=resa(segm(LO,.6),2.5,.13,.3);LT=resa(segm(LT,.6),2.8,.13,.3);LT[:,1]=np.where(LT[:,1]>-47,LT[:,1],LT[:,1])
def bendrows(l):
    """points of an edge in the bends of B(u)"""
    m=(l[:,0]>UB-.2)&(l[:,0]<UE+.2)
    if not m.any():return l
    i=np.where(m)[0];lo,hi=i[0]-1,i[-1]+1;a,b=l[lo],l[hi];us=BR if a[0]<b[0] else BR[::-1];us=us[(us>min(a[0],b[0])+.2)&(us<max(a[0],b[0])-.2)];q=l[lo:hi+1];k=np.argsort(q[:,0]);return np.vstack([l[:lo+1],np.c_[us,np.interp(us,q[k,0],q[k,1])],l[hi:]])
BR=np.r_[UB+np.linspace(0,np.pi*UR,9),UE-RB*np.pi/2+np.linspace(0,RB*np.pi/2,5)]
LO,LT=bendrows(LO),bendrows(LT);LO[-1]=LT[0];LT[-1]=LO[0]
outer=np.vstack([LO[:-1],LT[:-1]])
# ------------------------------------------------------------------ holes and slots
def lipuv(th,x):return np.array([float(uth(th)) if th<=180 else 0,-x])
CLIPS={'arch.1':uvof((77.62,-15.12,-32.13))}
def at_arch(p):
    a=np.degrees(np.arctan2(p[2]-CZ,p[1]-CY));return lipuv(a,p[0])
OLD=[np.array([78.79,-7.8,-22.26]),np.array([77.62,-15.12,-32.13]),np.array([75.85,-18.3,-43.61])]                       # bumper_arch_clips
FEN=[np.array([79.43,40.59,-23.41]),np.array([79.81,48.88,-34.35]),np.array([79.99,51.15,-39.56]),np.array([78.41,53.73,-50.11])]   # holes in the fender's lip
LOWB=[(65.99,-29.81),(60.14,-44.09)]   # bumper_under_screws. The drawing has a third at (50.45, -52.39): there the cover's upturned inner edge is in the way of the floor
# clips to the body: place on the body's sheet, direction of the head. Rows of two on the radiator support's corner plate and three on the frame rail
MY={'inner.1':((69.6,-14.,-18.),(0,1,0)),'inner.4':((69.6,-14.,-13.),(0,1,0)),'inner.2':((46.4,-22.4,-34.5),(1,0,0)),'inner.3':((46.4,-18.9,-34.5),(1,0,0)),'inner.5':((46.4,-15.4,-34.5),(1,0,0))}
holes=[];ringp=[]
for p in OLD:c=at_arch(p);holes.append(circ(c,.47,12));ringp.append(circ(c,.85,12))
for p in FEN:c=at_arch(p);holes.append(circ(c,.40,12));ringp.append(circ(c,.8,12))
for x,y in LOWB:c=np.array([ufl(y),-x]);holes.append(circ(c,.31,12))
def slot(x,z0,z1,w,sk):
    f=lambda z:float(uz(-45.3)-R0*np.arcsin((z-CZ)/R0)) if z>CZ else float(uz(z))
    a,b=f(z0),f(z1);q=np.array([(a,-x+w/2-sk),(a+.5,-x-w/2-sk),(b,-x-w/2+sk),(b-.5,-x+w/2+sk)]);q=offs(offs(q,-.55),.55);q=resa(segm(np.vstack([q,q[:1]]),.3),1.8,.25,.3)[:-1];return q[::-1] if ccw(q) else q
SL=[slot(71.1,-31.,-42.5,2.3,.35),slot(66.0,-36.5,-49.5,2.6,.35)]
# ------------------------------------------------------------------ points inside
g=[];ln_=[]
blk=[]
def row(u,free=False):
    xl=float(_li(min(u,_lu[-1]+3)))-.45 if u<uz(-50) else 65.
    xs=xl-np.array([-.3,.5,1.5,2.5,3.6]) if u<uz(-50) else np.array([67,64.9]);xs=np.r_[xs,np.arange(xs[-1]-2.4,47,-2.8)];return np.c_[np.full(len(xs),u),-xs]
rr=[]
for t,_ in RIBS:
    for d in(-1.1,-.72,-.35,.35,.72,1.1):
        u=float(uth(t))+d;xl=float(_li(u))-.45;ln_.append(np.c_[np.full(6,u),-(xl-np.array([.8,1.2,2.2,4.,5.8,8.])).clip(69.2)] if False else np.c_[np.full(6,u),-np.linspace(xl-1.1,69.4,6)]);rr.append(u)
for t,_ in FR:
    for d in(-1.1,-.72,-.35,.35,.72,1.1):u=float(ufl(t))+d;ln_.append(np.c_[np.full(9,u),-np.r_[63.3,62.6,62.,59.5,57,54.5,52.4,51.8,51.1]]);rr.append(u)
for u in BR:ln_.append(np.c_[np.full(8,u),-np.linspace(64,49,8)]);rr.append(u)
rr=np.array(rr);u=1.6
while u<ufl(-49):
    if np.abs(rr-u).min()>.8:g.append(row(u))
    u+=2.75
g=np.vstack(g)
def box(x0,x1,u0,u1,m):
    us=np.arange(u0+m,u1-m+.01,(u1-u0-2*m)/max(1,round((u1-u0-2*m)/2.4)));xs=np.linspace(x0+m,x1-m,max(2,int(round((x1-x0-2*m)/2.4))+1));q=np.vstack([np.c_[us,0*us-xs[0]],np.c_[np.full(len(xs),us[-1]),-xs],np.c_[us,0*us-xs[-1]][::-1],np.c_[np.full(len(xs),us[0]),-xs][::-1]]);return q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-6]]
pu0,pu1=float(uz(PAN[3])) ,float(uz(PAN[2]));bx=[box(PAN[0],PAN[1],pu0,pu1,m) for m in(0.,.3,.7,1.)];ins=lambda q,m:(q[:,0]>pu0+m)&(q[:,0]<pu1-m)&(-q[:,1]>PAN[0]+m)&(-q[:,1]<PAN[1]-m)
g=g[~ins(g,-.7)|ins(g,1.7)]
for m in(0,):
    k=[~((np.abs(g[:,0]-float(ufl(t)))<1.6)&(g[:,1]>-64)&(g[:,1]<-50.5)) for t,_ in FR];g=g[np.all(k,axis=0)]
near_=np.min([np.hypot(*(g-c.mean(0)).T)-np.hypot(*(c[0]-c.mean(0))) for c in ringp],axis=0);g=g[near_>.6]
ln_=ln_+bx
v,f,_,_=cdt([outer]+holes+SL,np.vstack([g]+ringp),ln_,near=.42);O.add(S(v),N(v),f,'plastic');print('face',len(f),'triangles')
# ------------------------------------------------------------------ turned edges
def fIn(p,n,c):return -n
s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LT,axis=0),axis=1))];Lf=.85*sst((s_-.3)/1.5)*sst((s_[-1]-s_-.6)/2.2)+.02
ub=(LT[:,0]>UB-3.5)&(LT[:,0]<UE+1.2);Lf[ub]=np.minimum(Lf[ub],.02+.83*sst(np.maximum(UB-1.2-LT[ub,0],LT[ub,0]-UE+.0)/1.8));Lf=np.where((LT[:,0]>uz(-53))&(LT[:,0]<UE+.2),np.minimum(Lf,.02),Lf)
strip(LT,fIn,RO,3,(1.,),L=Lf)
def fDuct(p,n,c):return unit(-n+[.95,0,0])                                              # ducts lead outwards, so nobody looks through them
for q in SL:strip(q,fDuct,.2,2,(1.9,),closed=True)
# ------------------------------------------------------------------ weld, wall
p=np.vstack(O.p);n=np.vstack(O.n);I=np.vstack(O.i);F=[];Bk=[]
for q,b_ in zip(O.f,O.b):
    for t in([q] if len(q)==3 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]):F.append(t);Bk.append(b_)
F=np.array(F);Bk=np.array(Bk);kn,w=weld(p);W=np.zeros((kn,3));np.add.at(W,w,p);W/=np.bincount(w)[:,None]
have=~np.isnan(I[:,0]);J=np.zeros((kn,3));jc=np.zeros(kn);np.add.at(J,w[have],I[have]);np.add.at(jc,w[have],1);nw=np.zeros((kn,3));np.add.at(nw,w,n);nw=unit(nw);inn=np.where(jc[:,None]>0,J/np.maximum(1,jc)[:,None],W-nw*T_)
G_=w[F];good=(G_[:,0]!=G_[:,1])&(G_[:,1]!=G_[:,2])&(G_[:,0]!=G_[:,2]);Bk=Bk[good];F=F[good];G_=G_[good]
fn=np.cross(W[G_[:,1]]-W[G_[:,0]],W[G_[:,2]]-W[G_[:,0]]);_,bi=np.unique(Bk,return_inverse=True);fl_=(np.bincount(bi,(fn*n[F].sum(1)).sum(1))<0)[bi];F[fl_]=F[fl_][:,::-1];G_[fl_]=G_[fl_][:,::-1]
ed={}
for i,t in enumerate(G_):
    for a,b in((0,1),(1,2),(2,0)):ed.setdefault((t[a],t[b]),[]).append((i,a,b))
bad=[k_ for k_,v_ in ed.items() if len(v_)>1];print('edges used twice the same way:',len(bad),[W[a].round(1).tolist() for a,b in bad[:12]])
rim_=[(k_,v_[0]) for k_,v_ in ed.items() if (k_[1],k_[0]) not in ed];vs=np.vstack([W,inn]);fs=[];ns=[]
for t,f_ in zip(G_,F):fs.append(tuple(t));ns.append(n[f_])
for t,f_ in zip(G_,F):fs.append((t[2]+kn,t[1]+kn,t[0]+kn));ns.append(-n[f_][::-1])
for (a,b),_ in rim_:
    q=(b,a,a+kn,b+kn);nq=np.cross(vs[q[1]]-vs[q[0]],vs[q[3]]-vs[q[0]]);nq=nq/max(1e-9,np.linalg.norm(nq))
    for t in((b,a,a+kn),(b,a+kn,b+kn)):fs.append(t);ns.append(np.tile(nq,(3,1)))
kn2,w2=weld(vs,1.5e-3);X=np.zeros((kn2,3));np.add.at(X,w2,vs);X/=np.bincount(w2)[:,None];fs=w2[np.array(fs)];ns=np.array(ns)
ok=(fs[:,0]!=fs[:,1])&(fs[:,1]!=fs[:,2])&(fs[:,0]!=fs[:,2]);fs,ns=fs[ok],ns[ok];used=np.zeros(kn2,bool);used[fs]=True;mp=np.cumsum(used)-1;X=X[used];fs=mp[fs]
def mesh(name,X,fs,ns,m):
    me=bpy.data.meshes.new(name);me.from_pydata(X.tolist(),[],fs.tolist());me.materials.append(MATS[m]);me.polygons.foreach_set('use_smooth',[True]*len(fs));at_={}
    for i,t in enumerate(fs):
        for a in range(3):at_.setdefault((min(t[a],t[(a+1)%3]),max(t[a],t[(a+1)%3])),[]).append((i,a))
    sharp=[]
    for e_ in me.edges:
        v_=at_[tuple(sorted(e_.vertices))];s=len(v_)!=2
        if not s:
            (i,a),(j,b)=v_
            for vv in e_.vertices:s|=ns[i][list(fs[i]).index(vv)]@ns[j][list(fs[j]).index(vv)]<.9994
        sharp.append(bool(s))
    me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',sharp)
    gn=np.array([q.normal for q in me.polygons]);flip=(gn*ns.mean(1)).sum(1)<.15;ns[flip]=gn[flip][:,None];uv=me.uv_layers.new(name='UVMap')
    for q in me.polygons:
        ax=max(range(3),key=lambda i:abs(q.normal[i]))
        for l_ in q.loop_indices:c_=me.vertices[me.loops[l_].vertex_index].co;uv.data[l_].uv=(c_[(ax+1)%3]*.15,c_[(ax+2)%3]*.15)
    me.normals_split_custom_set([tuple(x) for x in ns.reshape(-1,3)]);assert not me.validate(verbose=True),'mesh had to be repaired'
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    print(name,'triangles',len(fs),'open or multiple edges',[(X[a].round(1).tolist(),len(v_)) for (a,b),v_ in at_.items() if len(v_)!=2][:10],'pieces',cc(coo_matrix((np.ones(3*len(fs)),(fs.ravel(),np.roll(fs,1,1).ravel())),(len(X),)*2),False)[0],'turned over',int(flip.sum()),X[fs[flip]].mean(1).round(1)[:8].tolist(),'box',X.min(0).round(2),X.max(0).round(2));return me
OUT=set()
def both(name,me):
    for nm,sx in((name,1),(name+'_r',-1)):o=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(o);o.scale=(sx,1,1);OUT.add(o)
W_=mesh('front_splash_shield',X,fs,ns,'plastic')
# ------------------------------------------------------------------ tabs that carry the shield on the body
def tab(poly,hole,put):
    """plate of thickness T_ over a rounded outline (a, b), with clip holes; put maps (a, b, height) to the car"""
    c=cs2(poly).offset(-.6,JoinType.Round,2,32).offset(.6,JoinType.Round,2,32)
    for a,b in hole:c-=CS.circle(.40,16).translate((a,b))
    return c.extrude(T_).refine_to_length(1.2).warp(lambda p:tuple(float(q) for q in put(*p)))
foot=float(CZ+np.sqrt((R0+.6)**2-(-13.9-CY)**2))                                          # height of the arch below the corner plate
corner=tab([(68.5,foot-.3),(70.7,foot-.3),(70.7,-11.9),(68.5,-11.9)],[(p[0],p[2]) for k,(p,d) in MY.items() if d[1]],lambda a,b,h:(a,-14.+T_-h,b))
rail=tab([(-23.6,-35.5),(-20.9,-37.),(-20.9,-53.),(-18.1,-53.),(-18.1,-37.),(-14.2,-35.5),(-14.2,-33.4),(-23.6,-33.4)],[(p[1],p[2]) for k,(p,d) in MY.items() if d[0]],lambda a,b,h:(46.4+h+1.7*float(sst((-37.-b)/11.)),a,b))
t_=csg.make('tabs',corner+rail,'plastic',bpy.context.scene.collection,MATS)
a_=bpy.data.objects.new('front_splash_shield_join',W_);bpy.context.scene.collection.objects.link(a_)
bpy.ops.object.select_all(action='DESELECT');t_.select_set(True);a_.select_set(True);bpy.context.view_layer.objects.active=a_;bpy.ops.object.join();W_=a_.data;bpy.data.objects.remove(a_);print('materials',[m.name for m in W_.materials])
both('front_splash_shield',W_);NT=len(fs)
# ------------------------------------------------------------------ fasteners: head towards the wheel, legs through the sheet
from csg import union,rod
def flat(d):return [round(float(x),3) for x in d]
def fast(p,d,t):
    """p on the face under the head, d out of the head, t = thickness held"""
    q=lambda s:p+d*s;return union([rod(q(0),q(.12),.92,16,.92),rod(q(.12),q(.24),.92,16,.6),rod(q(.2),q(.34),.42,10,.36),rod(q(.02),q(-t-.08),.29,8),rod(q(-t-.05),q(-t-.45),.34,8,.47),rod(q(-t-.45),q(-t-1.15),.47,8,.14)])
J_={};B=[];M='manual 684730710'
def jt(a,b,t,p,d,s,by,src):return dict(a=a,b=b,type=t,at=flat(p),dir=flat(d),size=s,src=src,by=by)
SELF='front_splash_shield';FN='front_splash_shield_fasteners'
for i,p in enumerate(FEN,1):                                                                   # through the fender's lip and the shield on its back
    c=at_arch(p);q,n=S(c),N(c);lp=q+n*.30;B.append(fast(lp,n,T_+.30));print('fender hole',i,'off by %.2f'%np.linalg.norm(lp-p))
    J_[SELF+'.fender.%d'%i]=jt('front_fender',SELF,'face',q,n,1.6,[FN],'estimate');J_[FN+'.fender.%d'%i]=jt('front_fender',FN,'plug',lp,n,.7,'itself','estimate')
for i,p in enumerate(OLD,1):c=at_arch(p);J_[SELF+'.cover.%d'%i]=jt('front_bumper_cover',SELF,'face',S(c),N(c),1.6,['bumper_arch_clips'],M);J_['bumper_arch_clips.shield.%d'%i]=jt(SELF,'bumper_arch_clips','plug',S(c),N(c),.72,'itself',M)
for i,(x,y) in enumerate(LOWB,1):c=np.array([ufl(y),-x]);J_[SELF+'.under.%d'%i]=jt('front_bumper_cover',SELF,'face',S(c),N(c),1.3,['bumper_under_screws'],M);J_['bumper_under_screws.shield.%d'%i]=jt(SELF,'bumper_under_screws','thread',S(c),N(c),.5,'itself',M)
for k,(p,d) in MY.items():
    p,n=np.array(p),np.array(d,float);q=p+n*T_;B.append(fast(q,n,T_+.12));a_='radiator_support' if d[1] else 'frame_rail_left'
    J_[SELF+'.'+k]=jt(a_,SELF,'face',p,n,1.8,[FN],'estimate');J_[FN+'.'+k]=jt(a_,FN,'plug',p,n,.8,'itself','estimate');J_[FN+'.'+k+'.seat']=jt(SELF,FN,'rest',q,n,1.8,'rests',M)
g_=union(B[:1])
for b in B[1:]:g_=g_+b
o_=csg.make(FN,g_,'dark',bpy.context.scene.collection,MATS);me=o_.data;bpy.data.objects.remove(o_);both(FN,me);n2=sum(len(q.vertices)-2 for q in me.polygons);print(FN,n2,'pieces',len(B),'total',NT+n2)
json.dump(J_,open('/tmp/w/s2/shield.json','w'),indent=1);bpy.data.libraries.write('/tmp/w/s2/shield.blend',OUT,fake_user=True);print('SAVED',sorted(o.name for o in OUT))
