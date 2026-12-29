"""front_fender (driver's side) and front_fender_r, with bolts, nut and clip of manual 684739605.
Run: python3 /tmp/w/s2/x_ffender.py    writes ffender.blend and ffender.json here
The OUTER face is built from patches that share their edge points: skin trimmed on the seam curves (constrained triangulation in y and angle), rolled edges, flanges with holes.
Then it is welded and gets its wall by an inner copy. Shading normals are those of the surfaces, not of the triangles. Method and helpers: ext/x_cover.py
Skin = shell.body, moved in by up to 1 cm at the lamp's lower rear corner, so that it meets the bumper cover along the side seam."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_ffender/model']
from base import *
import csg,shell_build as shell,nose
from flank import w as cary,inv as bldy      # build frame <-> car, along y
import numpy as np
from manifold3d import CrossSection as CS,JoinType
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator,CubicSpline
mat('paint',(88,87,97),.30,.6,coat=1)
T_=.25;K=80.;RO=.25;GAP=.2                    # wall, cm per radian of the flat drawing (u = y, v = K ph), edge radius, seam gap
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
# ------------------------------------------------------------------ the skin
ang=lambda p:np.arctan2(p[...,2]+40,p[...,0])
_sd=nose.car(nose.snap('cover',nose.curve('side')));_sd=_sd[np.argsort(_sd[:,1])]
_dr=np.hypot(_sd[:,0],_sd[:,2]+40)-np.hypot(*np.moveaxis(shell.body(_sd[:,1],ang(_sd))[...,[0,2]],-1,0)[:2]*1.0+np.array([[0],[40]]))
_c=np.polyfit(_sd[:12,1]+26.92,_dr[:12],2);_ye=np.linspace(-31,-27.2,8)
_g=PchipInterpolator(np.r_[-36,_ye,_sd[::6,1],-3.9,0],np.r_[-1.35,np.maximum(np.polyval(_c,_ye+26.92),-1.3),_dr[::6]*np.clip((-4.5-_sd[::6,1])/6,0,1),0,0])
PS=float(ang(_sd[0]))                         # angle of the side seam
# Between the front wheel and the door shell.body has no data and swells to |x| 89 (the car is 84 at its widest): there the skin is spanned anew,
# stiff, through the hood gap, the door gap, the arch as measured in the photos and the trusted neighborhood. Round the arch runs the soft flare seen in p17 and p13.
_UY=np.arange(-14,106.1,2.);_UV=np.arange(-30,62.1,2.);_ny,_nv=len(_UY),len(_UV)
def _bl(y,v):
    a=np.clip((y-_UY[0])/2,0,_ny-1.001);b=np.clip((v-_UV[0])/2,0,_nv-1.001);i,j=a.astype(int),b.astype(int);a,b=a-i,b-j;M=np.zeros((len(y),_ny*_nv));k=np.arange(len(y))
    for di,dj,w in((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)):M[k,(i+di)*_nv+j+dj]=w
    return M
# foot of the windshield post: in p13 and main the fender's upper edge falls to z 4 there, shell.body climbs to 7
FOOT=np.array([(66.3,82,6.2),(68.6,85.5,5.05),(71.2,88.7,4.0),(73.6,89.75,3.65),(75.63,90,3.4)]);AFLARE=.6;WFL=5.5
def _span():
    af=np.array(json.load(open('/tmp/w/b/curves.json'))['af']);af=af[(af[:,1]>4)&(af[:,2]>-50)];C=shell.C;Q=[];W=[];R=[]
    def add(p,w):p=np.asarray(p,float);Q.append(np.c_[p[:,1],K*ang(p)]);R.append(np.hypot(p[:,0],p[:,2]+40));W.append(np.full(len(p),w))
    h=C['hoodfender'];add(h[h[:,1]<76.5],8.);add(FOOT,8.);d=C['door'];add(d[(d[:,1]<89.8)],3.5);sm=np.polyfit(np.arange(len(af)),af[:,0],2);a=af.copy();a[:,0]=np.polyval(sm,np.arange(len(af)))-AFLARE;add(a,.7)
    add([(73.07,52,-56.6),(74.1,57,-56.5),(74.6,63,-56.4),(74.5,73,-56.3),(74.18,85.4,-56.2)],3.);add([(76.81,84.9,-48.3)],6.)
    y,v=[g.ravel() for g in np.meshgrid(np.arange(-14,106,3.),np.arange(-28,60,3.),indexing='ij')];P=shell.body(y,v/K);z=P[:,2]
    ok=((y<34)&(z>-9))|((y<-2)&(z>-20))|((y<66)&(z>3.5))|((y>86)&(z<-2));add(P[ok&(P[:,0]>40)],.6)
    Q=np.vstack(Q);W=np.concatenate(W);R=np.concatenate(R);M=_bl(Q[:,0],Q[:,1])*W[:,None];b0=shell.body(*[g.ravel() for g in np.meshgrid(_UY,_UV/K,indexing='ij')]);y0=np.arange(_ny*_nv).reshape(_ny,_nv);E=np.eye(_ny*_nv);H=[]
    lam=1.15                                                                                           # bending stiffness
    H.append((E[y0[2:]]-2*E[y0[1:-1]]+E[y0[:-2]]).reshape(-1,_ny*_nv)*lam);H.append((E[y0[:,2:]]-2*E[y0[:,1:-1]]+E[y0[:,:-2]]).reshape(-1,_ny*_nv)*lam*.45);H.append((E[y0[1:,1:]]-E[y0[1:,:-1]]-E[y0[:-1,1:]]+E[y0[:-1,:-1]]).reshape(-1,_ny*_nv)*lam*1.2)
    base=lambda y,v:(np.abs(np.cos(v/K)/82.5)**3.6+np.abs(np.sin(v/K)/49.)**3.6)**(-1/3.6)
    H=np.vstack(H);A=M.T@M+H.T@H;x=np.linalg.solve(A,M.T@((R-base(Q[:,0],Q[:,1]))*W));e=(M@x)/W-(R-base(Q[:,0],Q[:,1]));n0=int((h[:,1]<76.5).sum());print('  new skin: hood gap %.2f foot %.2f door gap %.2f'%(abs(e[:n0]).max(),abs(e[n0:n0+len(FOOT)]).max(),abs(e[n0+len(FOOT):n0+len(FOOT)+int((d[:,1]<89.8).sum())]).max()))
    from scipy.interpolate import RectBivariateSpline;return RectBivariateSpline(_UY,_UV,x.reshape(_ny,_nv)),base
_NS,_NB=_span()
_ARC=np.c_[shell.C['archfront'][:,1],K*ang(shell.C['archfront'])];_AL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_ARC,axis=0),axis=1))][-1]
_amp=PchipInterpolator([0,3,14,_AL-26,_AL],[0,.05,1,1,.5])
def S(uv):
    uv=np.asarray(uv,float);y,v=uv[...,0],uv[...,1];p=v/K;P=shell.body(y,p);r=np.hypot(P[...,0],P[...,2]+40)
    r=r+np.where(y<-3.9,_g(np.clip(y,-36,0)),0)*(1-sst((p-PS)/.19))
    k=sst((y+3)/16);r=r+k*(_NS.ev(y,np.clip(v,-30,62))+_NB(y,v)-r)
    t,s=segd(uv.reshape(-1,2),_ARC);t=t.reshape(y.shape);s=s.reshape(y.shape);r=r+AFLARE*_amp(s)*np.clip(1-t/WFL,0,1)**3
    return np.stack([r*np.cos(p),y,-40+r*np.sin(p)],-1)
def N(uv,h=.15):
    uv=np.asarray(uv,float);e=np.array([h,0]);g=np.array([0,h]);return unit(np.cross(S(uv+e)-S(uv-e),S(uv+g)-S(uv-g)))
def prm(p):
    """nearest point of the skin as (y, K ph)"""
    p=np.asarray(p,float);q=np.stack([p[...,1],K*ang(p)],-1)
    for _ in range(6):
        h=.02;P=S(q);a=(S(q+[h,0])-P)/h;b=(S(q+[0,h])-P)/h;d=p-P;aa,bb,ab=(a*a).sum(-1),(b*b).sum(-1),(a*b).sum(-1);da,db=(d*a).sum(-1),(d*b).sum(-1);D=aa*bb-ab*ab
        q=q+np.stack([(da*bb-db*ab)/D,(db*aa-da*ab)/D],-1)
    return q
def prmyz(p):
    """the same place seen from the side: y and z stay, x follows the skin"""
    p=np.asarray(p,float);v=K*ang(p)
    for _ in range(12):h=.02;z=S(np.c_[p[:,1],v])[:,2];v=v-(z-p[:,2])/((S(np.c_[p[:,1],v+h])[:,2]-z)/h)
    return np.c_[p[:,1],v]
def prmxy(p):
    """the same place seen from above"""
    p=np.asarray(p,float);v=K*ang(p)
    for _ in range(12):h=.02;x=S(np.c_[p[:,1],v])[:,0];v=v-np.clip((x-p[:,0])/((S(np.c_[p[:,1],v+h])[:,0]-x)/h),-3,3)
    return np.c_[p[:,1],v]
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
def weld(p,tol=2e-3):
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q=cKDTree(p).query_pairs(tol,output_type='ndarray');return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
# ------------------------------------------------------------------ the outline, counterclockwise seen from outside
def fIn(p,n,c):return -n
def fLevel(p,n,c):return np.tile([-1.,0,0],(len(p),1))
def fJ(p,n,c):return unit(-n+[-.7,0,0])
def fDown(p,n,c):return np.tile([0,0,-1.],(len(p),1))
def fSide(p,n,c):return unit(np.c_[-p[:,0],20-p[:,1],0*p[:,0]])          # as the cover's flange below it
C=shell.C;D=.5
door=C['door'];kb=int(np.where((door[:,2]<-40)&(door[:,1]<C['silljoint'][0,1]))[0].max());doorl=np.vstack([C['silljoint'][:1],door[:kb+1][::-1]])
bot=C['sillbottom'];bot=np.vstack([bot[bot[:,1]<C['silljoint'][1,1]-.5],C['silljoint'][1:]])
corner_=C['hoodfender'][-1];foot=FOOT[::-1]
hoodl=C['hoodfender'][::-1].copy()
la=nose.car(nose.curve('lamp'));la=la[(la[:,1]>-31.2)&(la[:,0]>62.9)&(la[:,2]>-18.6)];la=la[np.argsort(-la[:,2])];la=np.vstack([hoodl[-1:],la])
ln={'bot':res(prmyz(bot),D),'joint':res(prmyz(res(C['silljoint'][::-1],D)),D),'door':res(np.vstack([prmyz(doorl[:-12]),prm(doorl[-12:])]),D),'post':res(prmxy(res(foot,D)),D),'hood':res(prmxy(hoodl),D),'lamp':res(prm(la),D),'side':res(prm(_sd),D),'arch':res(prmyz(C['archfront']),D)}
FD={'bot':fLevel,'joint':fJ,'door':fIn,'post':fDown,'hood':fDown,'lamp':fIn,'side':fSide,'arch':fLevel};GP={'bot':0,'arch':0};KS=list(ln)
ln={k:pull(v,FD[k],GP.get(k,GAP),RO) for k,v in ln.items()}
for a,b in zip(KS,KS[1:]+KS[:1]):ln[a],ln[b]=meet(ln[a],ln[b])
# Flange along the hood: height of its upper face, places along the car (y in car coordinates). It lies on the ledge of the new body
# (joints/anchors.json and outline.py of body/second: the ledge is up to 0.7 higher on the passenger's side, this is one mesh for both, so it lies between the two),
# level under the four bolts, and has to leave the hood's hem free. Bolts: y, distance of the hole from the bend
HB_=[(-21.9,1.12),(12.23,1.32),(39.93,1.72),(76.86,1.12)];HBY=[float(bldy(y)) for y,_ in HB_]
_top=[(-23.1,-9.605),(-20.7,-9.605),(-14.3,-4.45),(-8,-2.25),(0,-.62),(11.1,1.2),(13.3,1.2),(25,2.36),(38.8,3.0),(41.1,3.0),(47,3.34),(52,3.3),(62,2.75),(75.7,2.05),(78,2.05)]
_top=PchipInterpolator(*np.array(_top).T)
def denser(v,b):
    """more columns on the hood edge where the flange has its steps; the points of b stay"""
    d=res(v,.05);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(d,axis=0),axis=1))];k=segd(b,d)[1];o=[b[:1]]
    for i in range(len(b)-1):
        y=np.sort(cary(b[i:i+2,0]));n=max([1]+[int(math.ceil((y[1]-y[0])/h)) for y0,y1,h in[(-24.5,-12.5,.75)]+[(q-2.6,q+2.6,.75) for q,_ in HB_[1:]] if y[1]>y0 and y[0]<y1]);x=np.linspace(k[i],k[i+1],n+1)[1:-1]
        o+=[np.stack([np.interp(x,s,d[:,j]) for j in(0,1)],1),b[i+1:i+2]]
    return np.vstack(o)
STEP={'bot':2.,'joint':1.8,'door':1.9,'post':1.5,'hood':2.1,'lamp':1.3,'side':1.8,'arch':1.7}
ln={k:(denser(v,resa(v,STEP[k],.12,.4)) if k=='hood' else resa(v,STEP[k],.12,.4)) for k,v in ln.items()}
for k in KS:print('  %-6s %3d points %s -> %s'%(k,len(ln[k]),S(ln[k][0]).round(2),S(ln[k][-1]).round(2)))
outer=np.vstack([ln[k][:-1] for k in KS])
g=[];x0,y0=outer.min(0);x1,y1=outer.max(0);dv=1.75;du=2.1
for j,z in enumerate(np.arange(y0,y1,dv)):g+=[(x+(du/2 if j%2 else 0),z) for x in np.arange(x0,x1,du)]
g=np.array(g);ga=_ARC[8:];ga=res(np.vstack([ga]),1.5);t_=unit(np.gradient(ga,axis=0));t_=np.c_[t_[:,1],-t_[:,0]]*-1;d_=segd(g,_ARC)[0];g=g[d_>5.4]
g=[g]+[(ga+t_*w)[(i%2)::1] for i,w in enumerate((1.0,2.0,3.1,4.4))];v,f,_,_=cdt([outer],np.vstack(g),near=.75);O.add(S(v),N(v),f)
# ------------------------------------------------------------------ edges and flanges
JO={}                                          # places of the joints: name -> (point on the outer face, normal of the outer face)
def bump(s,c,w,h,e=.25):return h*np.clip(1-np.clip(np.abs(s-c)/(w+e),0,1)**2.4,0,1)**.5      # rounded lug
def ends(st):P,Q,I,F=st;return P[-1],Q[-1],F
class Ruled:
    """flat strip from the points e, normals n, along f"""
    def __init__(r,e,n,f):r.e,r.n,r.f=e,unit(n),unit(f);r.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]
    def ip(r,a,x):return np.stack([np.interp(x,r.s,a[:,i]) for i in range(3)],-1)
    def at(r,s,l,d=0):
        s=np.atleast_1d(np.asarray(s,float));l=np.asarray(l,float);n=unit(r.ip(r.n,s));return r.ip(r.e,s)+unit(r.ip(r.f,s))*np.reshape(l,(-1,1))+n*np.reshape(d,(-1,1)),n
    def find(r,axis,val):
        x=np.linspace(0,r.s[-1],4000);return float(x[np.abs(r.ip(r.e,x)[:,axis]-val).argmin()])
def circ(c,r,n=14):a=-np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def tail(r,L,holes=(),push=None,pts=(),same=False,span=None,near=.22):
    """last flat part of a flange. L(s) its depth, holes [(s, l, radius, name)] or ready loops, push(s,l) = pressed out along the normal. same: far edge has the points of the near one"""
    if span:r=Ruled(r.e[span[0]:span[1]+1],r.n[span[0]:span[1]+1],r.f[span[0]:span[1]+1])
    s=r.s
    if same:far=s
    else:
        x=np.linspace(0,s[-1],int(s[-1]/.05)+2);far=thin(np.c_[x,L(x)],.015);far=segm(far,2.2)[:,0]
    lp=np.vstack([np.c_[s,0*s],np.c_[far,L(far)][::-1]]);hs=[]
    for h in holes:
        if len(h)==4 and not isinstance(h,np.ndarray):
            hs.append(circ(h[:2],h[2]));P,n=r.at(h[0],h[1],push(np.array([h[0]]),np.array([h[1]])) if push else 0)
            if h[3]:JO[h[3]]=(P[0],n[0])
        else:hs.append(h)
    extra=[circ(h[:2],h[2]+.42,14) for h in holes if len(h)==4 and not isinstance(h,np.ndarray)]+list(pts)
    q=np.vstack(extra) if extra else [];v,f,_,_=cdt([lp]+hs,q,near=near);d=push(v[:,0],v[:,1]) if push else 0*v[:,0];P,n=r.at(v[:,0],v[:,1],d)
    if push:
        h=.03;a=r.at(v[:,0],v[:,1]+h,push(v[:,0],v[:,1]+h))[0]-r.at(v[:,0],v[:,1]-h,push(v[:,0],v[:,1]-h))[0]
        sa,sb=np.minimum(v[:,0]+h,s[-1]),np.maximum(v[:,0]-h,0);b=r.at(sa,v[:,1],push(sa,v[:,1]))[0]-r.at(sb,v[:,1],push(sb,v[:,1]))[0];m=unit(np.cross(a,b));n=m*np.sign((m*n).sum(1))[:,None]
    O.add(P,n,f,'paint',P-n*T_);return r
def turn(r,L,R=.3,k=4,span=None,true=False):
    """bend of a flange towards its outer face, after the depth L: returns the strip after it"""
    i,j=span or (0,len(r.s)-1);e=(r.e+r.f*np.reshape(L,(-1,1)))[i:j+1];f=r.f[i:j+1];n=r.n[i:j+1];n=unit(n-f*(n*f).sum(1)[:,None]);P=[];Q=[]
    for a in np.linspace(0,math.pi/2,k):P.append(e+R*(math.sin(a)*f+(1-math.cos(a))*n));Q.append(math.cos(a)*n-math.sin(a)*f)
    P,Q=np.array(P),np.array(Q)
    if true:                                   # the edge rises and falls: normals across the real direction of the edge
        t=np.gradient(P,r.s[i:j+1],axis=1);Q=unit(Q-t*((Q*t).sum(-1)/(t*t).sum(-1))[...,None])
    O.grid(P,Q,'paint',P-Q*T_);return Ruled(P[-1],Q[-1],n)
sidey=S(ln['side'])[:,1];st={}
for k in KS:
    kw={}
    if k=='hood':
        y=S(ln['hood'])[:,1];HD=1.0+1.75*sst((y+31.5)/6.)*sst((82.3-y)/5.)
        p_,n_,c_=frame_(ln[k]);b_=beta(n_,c_,fDown(p_,n_,c_));ez=(p_-RO*n_+RO*(np.cos(b_)[:,None]*n_+np.sin(b_)[:,None]*c_))[:,2];yc=cary(y)
        a_=sst((yc+26.)/2.9)*sst((82.-yc)/4.);HD=np.maximum(HD*(1-a_)+a_*(ez-.3-_top(np.clip(yc,-23.1,78))),.12);print('  hood flange, depth of the drop',HD.min().round(2),HD.max().round(2));kw=dict(tails=(.5,1.),L=HD)
    else:kw=dict(tails=())
    st[k]=strip(ln[k],FD[k],seg=3,**kw)
for a,b in zip(KS,KS[1:]+KS[:1]):corner(st[a],st[b],4)
R={k:Ruled(*ends(st[k])) for k in KS}
MB=.33                                         # hole for an M6 bolt
# sill: two bolts from below; sc = hole for the front clip of side_step_molding (rfender)
r=R['bot'];sb=[r.find(1,62.),r.find(1,78.5)];sc=r.find(1,57.);lc=float(r.ip(r.e,sc)[0]-73.23);tail(r,lambda s:.95+bump(s,sb[0],.8,2.4)+bump(s,sb[1],.8,1.35)+bump(s,sc,.85,1.0),[(sb[0],2.35,MB,'low.1'),(sb[1],1.3,MB,'low.2'),(sc,lc,.5,None)]);print('  clip hole %.2f in'%lc)
tail(R['joint'],lambda s:0*s+.95)
# door gap: bolt from behind at the top, tab with the nut further down
r=R['door'];sd=r.find(2,-3.2);sn=r.find(2,-21.5);tail(r,lambda s:.95+bump(s,sd,.8,1.35)+bump(s,sn,1.0,2.6,1.2),[(sd,1.3,MB,'rear'),(sn,2.3,.45,'nut')],pts=[np.c_[np.full(2,sn+q),[.9,1.7]] for q in(-1.2,1.2)])
tail(R['post'],lambda s:0*s+.45);tail(R['lamp'],lambda s:0*s+.95)
# arch: 1.5 deep, lugs with the holes of the splash shield
r=R['arch'];half=float(r.s[S(ln['arch'])[:,2].argmax()]);x=np.linspace(half,r.s[-1],3000);zz=r.ip(r.e,x)[:,2];sa=[float(x[np.abs(zz-z).argmin()]) for z in(-23.5,-34.4,-39.6,-50.2)]
tail(r,lambda s:1.25+sum(bump(s,c,.7,.75) for c in sa),[(c,1.15,.36,'splash.%d'%(i+1)) for i,c in enumerate(sa)])
# hood gap: ledge with the four upper bolts
r=turn(R['hood'],0*R['hood'].s,true=True);sh=[r.find(1,y) for y in HBY];Ls=lambda s:1.15+sum(bump(s,c,.85,l-.17) for c,(_,l) in zip(sh,HB_));tail(r,Ls,[(c,l,MB,'top.%d'%(i+1)) for i,(c,(_,l)) in enumerate(zip(sh,HB_))])
for i in range(4):JO['top.%d'%(i+1)]=(JO['top.%d'%(i+1)][0],np.array([0,0,1.]))
# side seam: flange pressed down onto the bumper cover at its two screws, then a strip turned down with the two front bolts
r=R['side'];AN=json.load(open('/tmp/w/deliver/anchors.json'));pads=[];LS=2.0
for i,(k,zc) in enumerate((('bumper_side_screws.d1',-19.0),('bumper_side_screws.d2',-18.67))):
    a=np.array(AN[k]['at']);x=np.linspace(0,r.s[-1],4000);w=a-r.ip(r.e,x);w[:,2]=0;fx=unit(r.ip(r.f,x));l=(w*fx).sum(1);q=np.linalg.norm(w-fx*l[:,None],axis=1);j=int(q.argmin());P,n=r.at(x[j],l[j]);pads.append((x[j],l[j],P[0,2]-zc));print('  pad',k,'along %.2f in %.2f down %.2f'%pads[-1])
push=lambda s,l:sum(d*(1-sst((np.hypot(s-a,l-b)-.68)/.45)) for a,b,d in pads)*sst(l/.25)*sst((LS-l)/.2)
ring=[circ((a,b),q,16) for a,b,d in pads for q in(.68,.83,.98,1.13)]
tail(r,lambda s:0*s+LS,[(a,b,.29,'cover.%d'%(i+1)) for i,(a,b,d) in enumerate(pads)],push,ring,same=True,near=.1)
ey=(r.e+r.f*LS)[:,1];i0=int(np.abs(ey+24.6).argmin());i1=int(np.abs(ey+12.6).argmin());r=turn(r,0*r.s+LS,.3,span=(i0,i1));m_=r.s[-1];sf=[1.7,m_-1.7]
def Lf(s):return .35+1.75*sst(s/.7)*sst((m_-s)/.7)-.5*sst((s-sf[0]-1.1)/.9)*sst((sf[1]-1.1-s)/.9)
sq=np.array([(-.35,-.35),(-.35,.35),(.35,.35),(.35,-.35)])+[m_/2,.8];tail(r,Lf,[(c,1.05,MB,'front.%d'%(i+1)) for i,c in enumerate(sf)]+[sq])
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
both('front_fender',mesh('front_fender',X,fs,ns,'paint'))
# ------------------------------------------------------------------ bolts, nut, clip, and the joints
def flat(d):return [round(float(x),3) for x in d]
from csg import union,rod
def hexbolt(p,d,L=1.7):
    q=lambda h:p+d*h;hd=union([rod(q(0),q(.12),.84,20,.8),rod(q(.1),q(.24),.8,20,.56),rod(q(.12),q(.51),.578,6),rod(q(.51),q(.58),.578,6,.48)])-rod(q(.47),q(.75),.3,12,.42)
    return union([hd,rod(q(.02),q(-L+.12),.3,12),rod(q(-L+.13),q(-L),.3,12,.2)])
WHO={'top.1':'radiator_support','top.2':'inner_fender_left','top.3':'inner_fender_left','front.1':'radiator_support','front.2':'radiator_support'};J_={};B=[];SRC='manual 684739605'
jt=lambda a,b,t,p,d,s,by:dict(a=a,b=b,type=t,at=flat(p),dir=flat(d),size=s,src=SRC,by=by)
order=['top.1','top.2','top.3','top.4','rear','front.1','front.2','low.1','low.2'];name_={}
for i,k in enumerate(order,1):
    p,d=JO[k];a=WHO.get(k,'body');back=p-d*T_;B.append(hexbolt(p,d))
    J_['front_fender.'+k]=jt(a,'front_fender','face',back,d,1.6,['front_fender_bolts']);J_['front_fender_bolts.%d'%i]=jt(a,'front_fender_bolts','thread',back,d,.6,'itself');J_['front_fender_bolts.%d.seat'%i]=jt('front_fender','front_fender_bolts','rest',p,d,1.6,'rests')
p,d=JO['nut'];rear=p+d*.12;fr=p-d*T_;q=lambda h:p+d*h
clip=union([rod(q(0),q(.12),.95,24),rod(q(.05),q(-T_),.44,20)])-rod(q(.3),q(-.6),.315,20)
s_=lambda h:fr-d*h
nut_=union([rod(s_(0),s_(.14),.86,20,.8),rod(s_(.12),s_(.68),.578,6),rod(s_(.68),s_(.75),.578,6,.48)])-rod(s_(-.1),s_(.9),.255,14)
J_['front_fender.nut']=jt('body','front_fender','face',rear,-d,1.8,['front_fender_nut']);J_['front_fender_nut.1']=jt('body','front_fender_nut','thread',rear,-d,.6,'itself');J_['front_fender_nut.1.seat']=jt('front_fender','front_fender_nut','rest',fr,-d,1.6,'rests');J_['front_fender_clip.1']=jt('front_fender','front_fender_clip','plug',p,d,.88,'itself')
stud=rod(q(.12),s_(1.0),.25,12)
nut_=union([nut_,rod(q(.0),s_(1.05),.25,12)])
for i in(1,2):p,d=JO['cover.%d'%i];J_['front_fender.cover_side.%d'%i]=dict(jt('front_fender','front_bumper_cover','face',p,d,1.3,['bumper_side_screws']),src='manual 3058')
for nm,g,m in(('front_fender_bolts',union(B),'zinc'),('front_fender_nut',nut_,'zinc'),('front_fender_clip',clip,'dark')):
    o=csg.make(nm,g,m,bpy.context.scene.collection,MATS);me=o.data;bpy.data.objects.remove(o);both(nm,me);print(nm,sum(len(q.vertices)-2 for q in me.polygons))
for k,(p,d) in JO.items():print('  ',k,p.round(2),d.round(2))
json.dump(J_,open('/tmp/w/s2/ffender.json','w'),indent=1);bpy.data.libraries.write('/tmp/w/s2/ffender.blend',OUT,fake_user=True);print('SAVED',sorted(o.name for o in OUT))
