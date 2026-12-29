"""Cabin floor behind the front body with tunnel, ramp and shelf (rear_floor), and the two hollow rails under it (floor_rail_left/_right).
The sheet is a grid: points along the section (index j), sections along the car. Everything pressed, cut or welded on follows as exact solids."""
from start import *
import body_if as FB,bmesh,ast
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
B,K='body','bodydk'
YE=RISER_Y;XG=FLOOR_X;XG2=66.05-T;ZF=-50.0;ZTOP=SILL_TOP+T   # rear edge; cabin face of the side flange on the sill and of the one on the quarter; flange height; sheet lying on the sill
ease=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
smax=lambda a,b,k:np.maximum(a,b)+np.maximum(k-np.abs(np.asarray(a)-b),0)**2/(4*k)
def sheet(rows,t):
    """as sheet() in start.py, but every quad is split along its shorter diagonal, and on the ramp along the fold between ramp and tunnel, which runs toward the middle: no saw teeth there"""
    a=np.array(rows,float);n,k,_=a.shape;u=np.gradient(a,axis=0);w=np.gradient(a,axis=1);nm=np.cross(u,w);nm/=np.maximum(np.linalg.norm(nm,axis=2,keepdims=True),1e-9);b=a+nm*t
    v=np.vstack([a.reshape(-1,3),b.reshape(-1,3)]);o=n*k;f=[];D=lambda A,B:np.linalg.norm(A-B,axis=-1);E=D(a[:-1,:-1],a[1:,1:])<=D(a[:-1,1:],a[1:,:-1])+1e-6
    c=(a[1:,1:]+a[:-1,:-1])/2;g=lambda A,B:(A[...,1]>B[...,1])==(abs(A[...,0])<abs(B[...,0]));R=np.where((c[...,0]>0)==(a[0,0,0]>0),g(a[1:,1:],a[:-1,:-1]),~g(a[1:,:-1],a[:-1,1:]));E=np.where((c[...,1]>168)&(abs(c[...,0])<28)&(abs(c[...,0])>.3),R,E)
    for i in range(n-1):
        for j in range(k-1):
            p,q,r,s=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j;Q=[(p,r,q),(p,s,r)] if E[i,j] else [(p,s,q),(q,s,r)];f+=Q+[(o+x,o+z,o+y) for x,y,z in Q]
    rim=[(0,j) for j in range(k)]+[(i,k-1) for i in range(1,n)]+[(n-1,j) for j in range(k-2,-1,-1)]+[(i,0) for i in range(n-2,0,-1)]
    for (i,j),(x,y) in zip(rim,rim[1:]+rim[:1]):p,q=i*k+j,x*k+y;f+=[(p,q,o+q),(p,o+q,o+p)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
# ---------------- height of the flat part, with round bends
def fl(y):
    P=FLOOR_PROFILE;v=floor(y)
    for (a,za),(b,zb),(c,zc) in zip(P,P[1:],P[2:]):
        d=2.0;t=abs(y-b)
        if t<d:v+=((zc-zb)/(c-b)-(zb-za)/(b-a))*(d-t)**2/(4*d)
    return float(v)
def un(y):s=(fl(y+.01)-fl(y-.01))/.02;return fl(y)-T*math.sqrt(1+s*s)       # underside straight below y
# ---------------- sections
def smooth(p,s=.45,h=.05):
    p=np.array(p,float);l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=np.arange(0,l[-1],h);q=np.c_[np.interp(t,l,p[:,0]),np.interp(t,l,p[:,1])];k=int(3*s/h);w=np.exp(-.5*(np.arange(-k,k+1)*h/s)**2);w/=w.sum()
    e=np.vstack([2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]]);return np.c_[np.convolve(e[:,0],w,'valid'),np.convolve(e[:,1],w,'valid')]
def along(q,f):
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];l/=l[-1];return np.c_[np.interp(f,l,q[:,0]),np.interp(f,l,q[:,1])]
NA,NB,NF=10,2,6;R1,R2=.85,.6
XW=TUNNEL[-1][0];ZS=TUNNEL[-3][1]
fA=np.r_[.2,.38,.45,np.linspace(.525,1,NA-4)]           # close together only where the section bends
sec0=smooth([(-7.5,TUNNEL[1][1])]+TUNNEL[:6]+[(XW-R1,ZS)]);i0=int(abs(sec0[:,0]).argmin());sec0=sec0[i0:];XS=TUNNEL[5][0]+1.5;i1=int(abs(sec0[:,0]-XS).argmin())
TA=along(sec0[:i1+1],fA);TA[-1]=(XS,ZS);TB=np.c_[np.linspace(XS,XW-R1,NB+1)[1:],np.full(NB,ZS)]
def corner(xw,zs,zf,s=1):
    """top bend, wall, foot bend: 3 + 3 + 4 points"""
    a=np.linspace(0,math.pi/2,4)[1:];o=[(xw-R1+R1*math.sin(t),zs-R1+R1*math.cos(t)) for t in a];lo,hi=zf+R2,zs-R1
    o+=[(xw,hi+(lo-hi)*t) for t in(.25,.5,.75)]+[(xw+R2-R2*math.cos(t),zf+R2-R2*math.sin(t)) for t in np.linspace(0,math.pi/2,4)];return np.array(o)
CN=corner(XW,ZS,FLOOR);NC=len(CN);FR=(CN[:,1]-FLOOR)/(ZS-FLOOR)
def turnup(xe,zf,h):
    """last 3 points of a section: bend up into a flange of height h whose inner face is xe; h 0 = flat to the edge"""
    k=float(ease(h/1.0));a=min(1.,h/1.3)                # first fold 34 degrees: a clean shading edge, then round
    return [(xe-.7+f*(1-k)+b*k,zf+a*c) for f,b,c in((.24,.447,.301),(.48,.7,.777))]+[(xe,zf+h)]
def outer(zf,x0,h=None):
    """floor out to the side, with the bend up into the flange"""
    return np.array([(x,zf) for x in np.linspace(x0,XG-.7,NF+1)[1:]]+turnup(XG,zf,ZF-zf if h is None else h))
YC=min((y for y in np.arange(168,182,.01)),key=lambda y:abs(fl(y)-ZTOP))     # here the ramp passes the top of the sill
def rise(y):return max(0.,float(np.interp(y,[167.5,YC-2.5],[ZF,ZTOP-.05]))-fl(y))
CX,CZ,CR,_=FB.TUN;CR=CR-.9+T                                           # the round tunnel of the front body where it ends
def front(s):
    """section of `body` at its rear edge, top face, its floor 5 lower"""
    q=lambda a:(s*(CX+CR*math.cos(a)),CZ+CR*math.sin(a));xc=abs(CX)
    c=math.asin(CX/CR);t0=math.pi/2+c
    if s>0:
        zs=-43.06;xw=25.1+T;a1=math.asin((zs+1.05-CZ)/CR);p=smooth([q(t) for t in np.linspace(t0+.25,a1,40)]+[(12.0,-42.62),(13.1,zs),(xw-R1,zs)],.25);p=p[int(abs(p[:,0]).argmin()):];i=int(abs(p[:,0]-XS).argmin())
        A_=along(p[:i+1],fA);A_[-1]=(XS,zs);B_=np.c_[np.linspace(p[i,0],xw-R1,NB+1)[1:],np.full(NB,zs)];C=corner(xw,zs,FLOOR)
    else:
        xw=11.5+T;p=smooth([q(t) for t in np.linspace(t0-.25,math.radians(176),50)]+[(11.45,-48.9),(xw,FLOOR+R2)],.2);p=p[int(abs(p[:,0]).argmin()):]
        m=grown(14.75)[:NA-1+NB+NC-4];m=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([[0,TUNNEL[0][1]],m]),axis=0).T))];r=along(p,m[1:]/m[-1]);r=np.vstack([r,[(xw+R2-R2*math.cos(t),FLOOR+R2-R2*math.sin(t)) for t in np.linspace(0,math.pi/2,4)]]);A_=r[:NA-1];B_=r[NA-1:NA-1+NB];C=r[NA-1+NB:]
    return np.vstack([A_,B_,C,outer(FLOOR,C[-1,0])])
def pocket(y):y0=TUNNEL_HANGER[1];return .95*float(ease((4.6-abs(y-y0))/2.4))      # wall pressed out beside the exhaust hanger
def rear(y,s):
    """section behind y 87"""
    f=fl(y);z=smax(TA[:,1],f,1.3);zs=float(smax(ZS,f,1.3));h=zs-f;k=float(ease((h-.1)/4.5));b=pocket(y) if s>0 else 0
    Bx=TB[:,0]+b*np.linspace(0,1,NB+1)[1:];full=corner(XW+b,zs,f) if h>R1+R2+.2 else None
    flat=np.linspace(XW-R1,XW+R2+.9*(1-k),NC+1)[1:];x=CN[:,0]+b;x=flat+(x-flat)*k
    zc=full[:,1]*k+(f+h*FR)*(1-k) if full is not None else f+h*FR*k+(1-k)*h*(1-ease(np.linspace(0,1,NC+1)[1:]))
    return np.vstack([np.c_[TA[:,0],z],np.c_[Bx,np.full(NB,zs)],np.c_[x,zc],outer(f,x[-1],rise(y))])
XW0=14.75
def grown(xw):
    """plain section whose shoulder reaches only out to a wall at xw"""
    xe=min(XS,xw-R1-.02);i=int(abs(sec0[:,0]-xe).argmin());a=along(sec0[:i+1],fA);a[-1]=(xe,sec0[i,1]);b=np.c_[np.linspace(xe,xw-R1,NB+1)[1:],np.linspace(sec0[i,1],ZS,NB+1)[1:]];c=corner(xw,ZS,FLOOR);return np.vstack([a,b,c,outer(FLOOR,c[-1,0])])
FRONT={s:front(s) for s in(1,-1)};NJ=len(FRONT[1]);iC=NA-1+NB;iF=iC+NC
Y1=Y0+.65
CROWN=(CZ+math.sqrt(CR**2-CX**2))
def half(y,s):
    """driver's side: `body` and the plain section are alike, one slow change. Passenger's side: `body` has no shoulder there. First, before the power plant frame begins (y 81.8), the wall steps out to XW0, then the shoulder widens"""
    if s>0 or y>87:r=rear(max(y,87.),s);w=ease((y-Y1+.25)/(86.8-Y1+.25))
    else:
        xw=XW0+(XW-XW0)*float(ease((y-80.9)/6.0));r=grown(xw);z0=CROWN-TUNNEL[0][1];up=z0*(1-float(ease((y-Y1+.25)/(86.8-Y1+.25))))
        r[:NA-1,1]+=up*(1-ease(r[:NA-1,0]/9.0));w=ease((y-Y1+.25)/(81.45-Y1+.25))
    return FRONT[s]*(1-w)+r*w
def section(y):
    r=rear(max(y,87.),1);c=(0.,CROWN+(float(smax(TUNNEL[0][1],fl(y),1.3))-CROWN)*float(ease((y-Y1+.25)/(86.8-Y1+.25))));a=half(y,-1)[::-1]*(-1,1);return np.vstack([a,[c],half(y,1)])
def lipdir(p):
    d=np.gradient(p,axis=0);d/=np.hypot(*d.T)[:,None];return np.c_[-d[:,1],d[:,0]]
def lips():
    """front edge: rolled up like the edge of `body`, so that the two lie face to face and are welded"""
    p=section(Y1);n=lipdir(p);x=abs(p[:,0]);m=len(p)//2;isF=np.r_[np.arange(m)[::-1]>=iF-1,[False],np.arange(m)>=iF-1];n[isF]=(0,1);size=np.where(isF,1.24,.75);y0=Y0-.24*np.interp(p[:,1],[-52.9,-51.9],[0,1]);y0[p[:,0]<0]=Y0-.24*np.interp(p[p[:,0]<0,1],[-52.2,-50.6],[0,1]);y0[isF]=Y0
    # inside of the foot bends the edge stays low, or it would fold; the same towards the side flange and where the wiring loom passes
    for s in(1,-1):
        f=FRONT[s][iC+NC-3];d=np.hypot(p[:,0]-s*f[0],p[:,1]-f[1]);k=ease((d-.5)/1.2);size=np.where(p[:,0]*s>0,size*k+.1*(1-k),size)
    k=ease((XG-.75-x)/1.2);size*=k;k=ease((abs(p[:,0]-55.3)-1.3)/1.0);size=size*k+.0*(1-k);size=np.maximum(size,.02);R=[]
    for t in(90,60,30):
        a=math.radians(t);r=np.minimum(.4,size);R.append(np.c_[(p+n*(r*(1-math.cos(a)))[:,None]),y0+.65-.4*math.sin(a)][:,[0,2,1]])
    k=np.minimum(.4,size);top=np.c_[p+n*np.maximum(size,k+.01)[:,None],y0+.25][:,[0,2,1]];return [top]+R
RAMP=[161.2,162.8,164.8,166.6,168,169.3,170.7,172.4,174.1,175.6,176.7,177.7,179.2,180.7,181.9,183.1,184.5,186.3,187.6,188.9,190.4,192.9,195.4,198.0]      # sections shared by floor and rail, so the two lie flat on each other
EDGE=((.319,.215),(.5,.555))                                             # rear edge turned down: first fold 34 degrees, then round
def grid():
    Y=[Y1,80.95,81.25,81.8,82.5,83.3,84.2,85.2,86.6]+list(np.linspace(89.2,159.2,27))+sorted(RAMP+[177.2,178.2,178.7])
    rows=lips()+[np.c_[section(y),np.full(2*NJ+1,y)][:,[0,2,1]] for y in Y]
    # rear edge turned down: the riser stands against its rear face
    e=rows[-1].copy();r=.5
    for a,b in EDGE:q=e.copy();q[:,1]=YE-r+a;q[:,2]-=b;rows.append(q)
    rows[-3][:,1]=YE-r
    x=e[:,0];dn=np.where((abs(x)>19.9)&(abs(x)<50),.66,1.6);q=rows[-1].copy();q[:,2]=e[:,2]-dn;rows.append(q)
    return np.array(rows)
G=grid();TOPS=BVHTree.FromPolygons([tuple(p) for p in G.reshape(-1,3)],[(i*G.shape[1]+j,i*G.shape[1]+j+1,(i+1)*G.shape[1]+j+1,(i+1)*G.shape[1]+j) for i in range(G.shape[0]-1) for j in range(G.shape[1]-1)])
UPS=1 if TOPS.find_nearest((40,130,FLOOR))[1].z>0 else -1
# ---------------- pressed and welded details; frames on the floor: point, normal, way along the car
def fine(o,m=2.9,n=None):
    """closed outline with points on its long sides, so that no strip gets longer than the baked shading allows"""
    o=np.array(o,float);q=[]
    for i,(a,b) in enumerate(zip(o,np.roll(o,-1,0))):k=n[i] if n is not None else max(1,math.ceil(np.linalg.norm(b-a)/m));q+=[a+(b-a)*j/k for j in range(k)]
    return q
def rect(x0,x1,y0,y1,r,z,k=4,n=None):
    r=min(r,(x1-x0)/2-1e-3,(y1-y0)/2-1e-3);o=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):o+=[(cx+r*math.cos(math.radians(a+90*i/k)),cy+r*math.sin(math.radians(a+90*i/k)),z) for i in range(k+1)]
    if n is None:return o
    c=np.ones(len(o),int);c[k::2*(k+1)]=n[0];c[2*k+1::2*(k+1)]=n[1];return fine(o,n=c)        # points on the sides along x and along y
def nn(w,l,m=2.85):return max(1,math.ceil(w/m)),max(1,math.ceil(l/m))
class Spot:
    def __init__(s,x,y,z=None):
        d=(fl(y+.01)-fl(y-.01))/.02;s.p=np.array((x,y,fl(y) if z is None else z));n=np.array((0,-d,1.)) if z is None else np.array((0,0,1.));s.n=n/np.linalg.norm(n);s.u=np.cross(s.n,(1,0,0))
    def solid(s,w,l,r,prof,k=4):return loft([[s.p+np.array((1,0,0))*a+s.u*b+s.n*c for a,b,c in rect(-w/2-o,w/2+o,-l/2-o,l/2+o,max(r+o,.03),h,k,nn(w-2*r+.0,l-2*r))] for o,h in prof])
ADD=[];CUT=[];LATE=[];LAST=[]
def bead(x,y,w,l,h=.45,mat=B):                                          # over the rail the hollow side is out of sight and left away
    f=Spot(x,y);g=lambda e,lo:f.solid(w-2*e,l-2*e,w/2-e,[(0,lo),(-.02,0),(-.28,h*.66),(-.62,h)],3)
    ADD.append(paint(g(0,-.1),mat))
    if abs(x)>46:CUT.append(paint(f.solid(w-.36,l-.36,w/2-.18,[(.0,-T-.3),(-.5,h-T)],2),K))
def spot(p,n,m=B,r=.3):p=np.array(p,float);n=np.array(n,float)/np.linalg.norm(n);ADD.append(paint(rod(p-n*.05,p+n*.05,r,4,r-.1),m))
def plug(x,y,r):
    f=Spot(x,y);LATE.append(paint(rod(f.p-f.n,f.p+f.n,r*.9,16),B));p=f.p
    LAST.append(paint(rev([(0,-.42),(r*.9,-.42),(r*.9+.012,-.02),(r*1.16,-.02),(r*1.12,.12),(r*.62,.17),(r*.52,.08),(0,.08)],p,f.n,16),'rubber'))
def weldnut(p,n,r,h,af=None,blind=False,plain=True):
    """weld nut standing on p, its axis n, with a thread right through sheet and nut"""
    p=np.array(p,float);n=np.array(n,float);R=af or r*1.75
    ADD.append(paint(union([rod(p-n*.04,p+n*.16,R*1.08,14),rod(p,p+n*h,R,6)]),'zinc'));q=p-n*1.2;pr=[(0,0),(r+.02,0)];k=int((h+(.0 if blind else 1.3))/.16)
    LATE.append(paint(rod(p-n*(.6 if plain else 3),p+n*(h-.02 if blind else h+.3) if plain else p-n*.1,r+(0 if plain else .03),14),'steel'))
    if plain:return
    z0=1.05;pr=[(0,z0)]
    for i in range(k):pr+=[(r+.02,z0+.16*i),(r-.05,z0+.16*(i+.5))]
    pr+=[(r+.02,z0+.16*k),(0,z0+.16*k)];LATE.append(paint(rev(pr,q,n,12),'steel'))
BT=.2;SEATS=[];SEAT_TOP=-46.75;MOUNT_Z=-33.0
def under_tunnel(s,a,b):
    """what lies under the driver's or passenger's tunnel wall, to trim the beam's end with"""
    Y=np.linspace(a-.5,b+.5,15);w=lambda y:XW-.12+(pocket(y) if s>0 else 0);return loft([[(s*x,y,z) for x,z in((10,-58),(w(y),-58),(w(y),-44),(10,-44))] for y in Y])
BH=SEAT_TOP-FLOOR;PASS=(55.5,60.5,2.5)                                # height of the seat beams; passage for the wiring loom beside the sill: |x| from, to, height
def beam(s,a,b):
    """pressed hat section across the floor, from the tunnel wall to the sill: sloped walls with a long bead each, a groove along the top between the flat pads of the seat bolts, at the sill a passage for the wiring loom"""
    X=[24.6,27.4,30.8,31.5,32.2,32.9,37.6,42.3,47.0,51.6,52.3,53.0,53.7,56.4,59.2,60.3,61.4,62.6];R=[]
    def half(x):
        k=float(ease((x-30.8)/2.1)*ease((53.7-x)/2.1));h=BH-.8*float(ease((x-59.2)/3.2));w=lambda f,d=0:(1.28+.57*f+d*k,.45+(h-.85)*f)
        return [(1.28,.0),w(0),w(.3),w(.4,.3),w(.65,.3),w(.75),w(1),(1.98,h-.12),(2.3,h),(2.8,h),(3.15,h-.3*k)]
    ring=lambda x:[(a+u,v) for u,v in half(x)]+[(b-u,v) for u,v in half(x)[::-1]]
    full=loft([[(s*x,y,FLOOR+v) for y,v in ring(x)] for x in X])
    # inside: a plainer hollow, .2 or a little more below the outside; nobody looks in. Flanges with their fold as strips
    hol=loft([[(s*x,y,FLOOR+v) for u,v in((1.85,-.5),(1.85,.5),(2.3,h-.62),(2.5,h-BT)) for y in(a+u,)]+[(s*x,b-u,FLOOR+v) for u,v in((2.5,h-BT),(2.3,h-.62),(1.85,.5),(1.85,-.5))] for x,h in((23,BH-.0),(31.0,BH),(32.9,BH-.3),(51.6,BH-.3),(53.5,BH),(59.2,BH),(62.4,BH-.8),(64,BH-.8))])
    lo=min(s*X[0],s*X[-1]);fg=[prism([(y0+d*u,FLOOR+v) for u,v in((0,0),(0,.2),(1.0,.2),(1.1,.23),(1.34,.55),(1.5,.55),(1.5,0))],X[-1]-X[0],(lo,0,0),(1,0,0),(0,1,0)) for y0,d in((a,1),(b,-1))]
    core=M.cube((19.2,20,20)).translate((33 if s>0 else -52.2,a-6,FLOOR-10))      # hollow only round the bolts and at the ends; the closed middle is solid to save triangles
    g=union([full-(hol-core)]+fg)
    x0,x1,ph=PASS
    def arch_(o,r):                                                      # the passage as a solid along the car
        c=[(x0-o,-2.),(x1+o,-2.)]+[(cx+(r+o)*math.cos(t),ph-r+(r+o)*math.sin(t)) for cx,t0 in((x1-r,0),(x0+r,math.pi/2)) for t in np.linspace(t0,t0+math.pi/2,4)]
        return loft([[(s*x,y,FLOOR+v) for x,v in c] for y in(a-1,b+1)])
    g=g-M.cube((1,20,10)).translate((62.42 if s>0 else -63.42,a-6,ZF-.02-10))      # below z -50 the side flange of the floor stands between beam and sill
    g=union([g-arch_(0,.8),(arch_(BT,.8)^full)-arch_(0,.8)])
    ADD.append(paint(g-under_tunnel(s,a,b),B))
    for x,y in SEAT_BOLTS:
        if a<y<b:p=np.array((s*x,y,SEAT_TOP));weldnut(p-(0,0,BT),(0,0,-1.),.5,1.15,blind=True);SEATS.append(tuple(float(v) for v in p.round(2)))
    for x in list(np.arange(31.8,54,6.2))+[61.4]:
        for y in(a+.5,b-.5):spot((s*x,y,FLOOR+.2),(0,0,1),r=.26)
PX=(-21.3,19.3);PY=183.5;PT=fl(190)-.02                                # the shelf reaches forward to here for the front mounts of canister and pump: |ramp| would be 1.9 too low there
def shelf_front():
    """raised step in the ramp at shelf height, so that all six threads under the shelf lie at one height"""
    r=lambda o,dz:rect(PX[0]+o,PX[1]-o,PY+o,190.0,max(1.2-o,.3),PT-dz,4,(12,2))
    out=loft([r(-.45*5.4,5.4),r(-.45*2.,2.),r(0,.35),r(.12,.12),r(.42,0)])
    Y=np.linspace(176,191,46);low=prism([(y,fl(y)-.6*T) for y in Y]+[(191,-50),(176,-50)],60,(-30,0,0),(1,0,0),(0,1,0))
    ADD.append(paint(out-low,B));o=T*1.08;zt=T-.02+.03
    CUT.append(paint(loft([r(o-.45*(5.4-T),5.4),r(o-.45*(2.-T),2.),r(o,.35+zt),r(o+.1,.1+zt),r(o+.35,zt)]),K))
    for x,y in CANISTER+PUMP:
        LAST.append(paint(rod((x,y,MOUNT_Z),(x,y,MOUNT_Z+.12),.85,16)-rod((x,y,MOUNT_Z-1),(x,y,MOUNT_Z+1),.3,14),K));weldnut((x,y,fl(190) if y>190 else PT),(0,0,1.),.3,.55,blind=True)
def wing():
    """where the ramp is higher than the sill: the floor reaches out over the sill to the quarter's side wall. In front a flat lip on the sill, outboard an upturned flange on rear_quarter_inner, which closes the space below"""
    yb=YE-.5;Y=[YC-2.4,YC-1.4,YC-.7,YC-.2,YC+.3,YC+.9,YC+1.5]+[y for y in RAMP if YC+2.2<y<yb-.1]+[yb];P=[(y,float(smax(fl(y),ZTOP,.5))) for y in Y]
    P+=[(yb+a,fl(yb)-b) for a,b in EDGE];P+=[(YE,P[-1][1]-1.05)];R=[]
    for y,z in P:
        h=1.2*float(ease((y-YC-1)/4));c=np.array([(x,z) for x in np.linspace(XG-.03,XG2-.7,2)]+turnup(XG2,z,h));R.append(np.c_[c[:,0],np.full(len(c),y),c[:,1]])
    n=len(R)-3
    for i in(1,2,3):                                                  # behind the bend only the sheet turns down, not its side flange
        R[n-1+i][:,2]=R[n-1][:,2]+(P[n-1+i][1]-P[n-1][1])
    g=sheet(R,T);g=g if g.bounding_box()[3]>66.04 else sheet(R,-T)
    ADD.append(paint(g,B));ADD.append(paint(g.mirror((1,0,0)),B))
    for s in(1,-1):
        for x in(63.4,65.0):spot((s*x,YC-1.6,ZTOP),(0,0,1),r=.26)
        for y in np.arange(193.4,198,2.):spot((s*XG2,y,fl(y)+.85),(-s,0,0),r=.22)
def build_floor():
    g=paint(sheet(G[:,::-1],T),B)
    if g.bounding_box()[4]>YE+.05:g=paint(sheet(G[:,::-1],-T),B)
    mid=lambda a,b:((a+b)/2,b-a);wing()
    for s in(1,-1):
        for a,b in SEAT_BEAMS:beam(s,a,b)
        for x in(31.2,39.4,50.4):                     # beads run along the car; above the rail they are raised, so the rail still lies on the sheet between them
            for a,b in((85.6,111.6),(126.6,155.6)):c,l=mid(a,b);bead(s*x,c,2.6,l)
        for x,y,r in((56.0,97.0,1.5),(56.0,137.0,1.5),(56.0,152.0,1.1)):plug(s*x,y,r)
        for x in(31.2,39.4,50.4,57.6):bead(s*x,175.6,2.6,12.5,.4)       # ramp
        for y in list(np.arange(84.4,114,9.4))+list(np.arange(127,157,9.4)):
            for x in(27.6,44.4):spot((s*x,y,FLOOR),(0,0,1))                # through to the rail
        for y in np.arange(171.5,195,7.2):
            for x in(27.6,44.4):
                if s>0 or x<40 or y<188:f=Spot(s*x,y);spot(f.p,f.n)
        for x in np.arange(5,65,7.):spot((s*x,YE-1.0,fl(YE-1.0)),(0,0,1))
        for y in list(np.arange(84,167,9.0)):spot((s*XG,y,-50.8),(-s,0,0),r=.26)     # side flange on the sill
        # parking brake lever: flat pads on the shoulder, a stiffening plate below, two weld nuts
        ADD.append(paint(M.cube((4.6,11.6,.21)).translate((s*18.0-2.3,149.7,ZS-T-.16)),K))
        for x,y in BRAKE_LEVER:weldnut((s*x,y,ZS-T-.16),(0,0,-1.),.4,.75);
        for x,y in((16.3,150.3),(19.7,150.3),(16.3,155.5),(19.7,155.5),(16.3,160.7),(19.7,160.7)):spot((s*x,y,ZS),(0,0,1),r=.26)
    # exhaust hanger: a small hat bracket under the shoulder, weld nut inside
    hx,hy,hz=TUNNEL_HANGER;t=.25;zu=ZS-T+.02;yz=lambda P,x0,x1:prism([(hy+u,z) for u,z in P],x1-x0,(x0,0,0),(1,0,0),(0,1,0))
    ADD.append(paint(yz([(-1.55,hz),(1.55,hz),(1.95,zu-t),(1.95,zu),(1.65,zu),(1.33,hz+t),(-1.33,hz+t),(-1.65,zu),(-1.95,zu),(-1.95,zu-t)],22.4,25.6),K))
    for q in(-1,1):ADD.append(paint(yz([(q*1.7,zu-t),(q*3.0,zu-t),(q*3.0,zu),(q*1.7,zu)],22.4,24.9),K));spot((23.6,hy+q*2.45,ZS),(0,0,1),r=.26)
    weldnut((hx,hy,hz+t),(0,0,1.),.4,.72,blind=True)
    # hole for the parking brake lever's cable, edge rolled down
    x,y,z=LEVER_HOLE;q=1.3;ADD.append(paint(rev([(q-.1,-.8),(q+.17,-.8),(q+.22,-.7),(q+.25,-.1),(q-.1,-.1)],(x,y,z),(0,0,1),24),K))
    LATE.append(paint(rev([(0,-2),(q,-2),(q,-.3),(q+.04,-.17),(q+.12,-.06),(q+.27,.0),(q+.27,.3),(0,.3)],(x,y,z),(0,0,1),24),B))
    # clips of the pipes in the tunnel: the wall itself is the pad, plate and weld nut on the cabin side
    for x,y,z in PIPE_CLIPS:p=np.array((x-T,y,z));ADD.append(paint(rod(p+(.05,0,0),p-(.14,0,0),1.15,18),B));weldnut(p-(.14,0,0),(-1.,0,0),.3,.55,blind=True)
    shelf_front()
    # opening for the shift lever, its edge rolled down; holes for the two console screws
    for x in(-4,4):LATE.append(paint(rod((x,147.0,-40),(x,147.0,-37.5),.42,12),B))
    # SHIFTER: round opening further back, edge rolled down, four weld nuts below for the boot's frame
    x,y,q=SHIFTER;zt=TOPS.ray_cast((x+q+.5,y,-30),(0,0,-1))[0].z;ADD.append(paint(rev([(q-.1,-.85),(q+.17,-.85),(q+.22,-.75),(q+.25,-.1),(q-.1,-.1)],(x,y,zt),(0,0,1),36),K))
    LATE.append(paint(rev([(0,-2),(q,-2),(q,-.35),(q+.05,-.18),(q+.14,-.06),(q+.3,.0),(q+.3,.3),(0,.3)],(x,y,zt),(0,0,1),36),B))
    for a in(45,135,225,315):
        u,v=x+6.6*math.cos(math.radians(a)),y+6.6*math.sin(math.radians(a));weldnut((u,v,TOPS.ray_cast((u,v,-30),(0,0,-1))[0].z-T),(0,0,-1.),.3,.55)
    if '-v' in sys.argv:print('grid',g.num_tri(),'add',sum(q.num_tri() for q in ADD),'cut',sum(q.num_tri() for q in CUT),'late',sum(q.num_tri() for q in LATE))
    g=union([g]+ADD);g=cut(g,CUT+LATE);g=union([g]+LAST);return g
# ================ rails
RT=.2;ZB0=-64.8                                                         # ZB0: bottom of frame_rail where it ends, 5 lower than now
def rwall(y,s):
    a,b,u,_=frail(y);return a,b,max(u,ZB0),un(min(y,YE-.6))
def rring(y,s,e=0,n=3):
    a,b,u,t=rwall(y,s);a+=e;b-=e;u+=e;t-=e;o=[]
    for cx,cz,r,w in((a,u,.85,180),(b,u,.4,270),(b,t,.18,0),(a,t,.8,90)):
        r=max(r-e,.12);sx=1 if cx==a else -1;sz=1 if cz==u else -1;m=n if cx==a else 2
        o+=[(cx+sx*r+r*math.cos(math.radians(w+90*i/m)),y,cz+sz*r+r*math.sin(math.radians(w+90*i/m))) for i in range(m+1)]
    c=np.ones(len(o),int);c[3]=7;c[6]=8;c[9]=7;c[13]=7;return fine(o,n=c)
BR=((86.,112.),(122.,147.),(155.,181.))                                 # beads in the bottom
NOTCH=(37.8,189.6,-36.3)                                                # passenger's side: from this |x|, y and z on the rail is stepped down, the fuel hoses lie there
def notch(e):
    x,y,z=NOTCH;x-=e;y-=e;z-=e;r=.5
    return M.hull_points(np.array([(x+r-r*math.sin(t),yy,z+r-r*math.cos(t)) for t in np.linspace(0,math.pi/2,4) for yy in(y,200)]+[(q,yy,w) for q,w in((52,z),(52,-30),(x,-30)) for yy in(y,200)]))
def rail(s):
    y9=FRAIL[-1][0];Y=sorted({80.0,150.0,184.5,y9}|{float(y) for y in np.linspace(Y0,150,25)}|{float(y) for y in np.linspace(152.7,161,4)}|{float(y) for y in RAMP if y<y9-.4})
    A=[];C=[];L=[];N=[];g=paint(loft([rring(y,s) for y in Y]),K)
    Yi=[y for y in Y if y>Y0+3.5 and y<y9-.3];H=loft([rring(Y0+3.2,s,RT)]+[rring(y,s,RT) for y in Yi]+[[(x,y9-RT,z) for x,_,z in rring(y9,s,RT)]]);MOUTH=paint(loft([[(x,y,z) for x,_,z in rring(Y0,s,RT)] for y in(Y0-1,Y0+2.9)]),K);BL=[]
    if s<0:H=H-notch(RT)
    H=paint(H,K);zb=lambda y:rwall(y,s)[2]
    xl=FRAIL[0][2]                                                       # outer lip under the floor, as on the frame rail in front
    for a,b in zip(Y,Y[1:]):A.append(paint(M.hull_points(np.array([(x,y,rwall(y,s)[3]-d) for y in(a,b) for x in(xl-.4,xl+1.05) for d in(0,T)])),K))
    def rr(x,y,w,l,prof):return loft([[(p,q,zb(q)+h) for p,q,_ in rect(x-w/2-o,x+w/2+o,y-l/2-o,y+l/2+o,max(min(w,l)/2+o-.01,.03),0,4,nn(0.1,l-w))] for o,h in prof])
    IN=[]
    for a,b in BR:
        y=(a+b)/2;IN.append(paint(rr(36.2,y,7.6,b-a,[(0,.03),(0,RT),(-.35,RT+.3),(-.55,RT+.36)]),K));C.append(paint(rr(36.2,y,7.2,b-a-.4,[(.02,-.6),(.0,-.0),(-.5,.36)]),K))
        for q in(a+4,b-4):L.append(paint(rr(36.2,q,2.2,3.4,[(0,-1),(0,1.5)]),'bore'));BL.append(rr(36.2,q,2.6,3.8,[(0,.05),(0,1.7)]))
    for y in(84.,117.,151.,184.):xd=29.4 if y<180 else 41;z=zb(y);L.append(paint(rod((xd,y,z-1),(xd,y,z+1.1),.5,10),'bore'));BL.append(rod((xd,y,z+.05),(xd,y,z+1.3),.7,8))   # drain holes
    for y,zc in((96.,-59.8),(134.,-59.8),(171.,-56.6)):                  # openings in the outer wall
        L.append(paint(M.hull_points(np.array([(x,y+q*1.0+1.1*math.cos(t),zc+1.1*math.sin(t)) for x in(xl-.8,xl+.5) for q in(-1,1) for t in np.arange(0,6.28,.52)])),'bore'));BL.append(M.cube((1.2,5,3)).translate((xl-1.3,y-2.5,zc-1.5)))
    def nutat(p,r,h):
        p=np.array(p,float);N.append(paint(union([rod(p+(0,0,RT-.05),p+(0,0,RT+.16),r*1.95,20),rod(p+(0,0,RT),p+(0,0,h),r*1.75,6)]),'zinc'));L.append(paint(rev([(0,-.4),(r+.08,-.4),(r+.08,.02),(r,.1),(r,h-.12),(0,h-.12)],p,(0,0,1),16),'steel'))
    nutat(CROSSBAR_PAD,.6,2.65)                                          # crossbar: flat pad, weld nut inside
    # tab for the crossmember bracket: a plate on the inner wall and the closed end, stiffened by a turned-up edge
    bx,by,bz=BRACKET_PAD;t=.3;xi=lambda y:rwall(min(y,y9),s)[0];y0,y1=by-1.8,by+1.8
    P=[(19.6,y0+.5),(20.1,y0),(22.4,y0-.3),(xi(by-8),by-6.8),(xi(by-8)+.1,by-6.8),(xi(y9)+.1,y9-.1),(30.5,y9-.1),(30.5,y9+.6),(27.0,y1),(20.1,y1),(19.6,y1-.5)]
    A.append(paint(prism([(x,-y) for x,y in P],t,(0,0,bz+t),(0,0,-1),(1,0,0)),K))
    A.append(paint(M.hull_points(np.array([(x,y,z) for x,y in((30.5,y9-.05),(30.5,y9+.6),(30.25,y9-.05),(30.25,y9+.5)) for z in(bz+.1,bz+1.5)]+[(30.5,y9-.05,bz+2.4),(30.25,y9-.05,bz+2.4)])),K))
    A.append(paint(M.hull_points(np.array([(x,y,z) for x,y in((23.6,y1-.25),(27.,y1-.25),(27.,y1),(23.6,y1)) for z in(bz+.1,bz+1.2)]+[(22.6,y1-.25,bz+.2),(22.6,y1,bz+.2)])),K))
    A.append(paint(M.hull_points(np.array([(x,y,z) for a,b in(((27.,y1),(30.5,y9+.6)),) for x,y in(a,b,(a[0]-.15,a[1]-.25),(b[0]-.25,b[1]-.1)) for z in(bz+.1,bz+1.2)])),K))
    A.append(paint(prism([(by-6.7,bz+.1),(y9-.02,bz+.1),(y9-.02,bz+2.2),(by-1.7,bz+2.5),(by-6.,bz+1.4)],.25,(xi(by)-.22,0,0),(1,0,0),(0,1,0)),K))                              # its flange up the inner wall
    nutat((bx,by,bz),.5,2.3)
    if s>0:                                                              # tab for the parking brake cables, a foot along the car welded to the inner wall
        (x0,x1),yc,(z0,z1),t=(CABLE_TAB[k] for k in('x','y','z','t'));w=CABLE_TAB['w']/2;zc=(z0+z1)/2;o=[(x1+.05,z0),(x1+.05,z1),(x0+.8,z1),(x0+.23,z1-.23),(x0,z1-.8),(x0,z0+.3),(x0+.3,z0)]
        for c in CABLE_TAB['slots']:o+=[(c-w,z0)]+[(c-w*math.cos(q),zc+w*math.sin(q)) for q in np.linspace(0,math.pi,9)]+[(c+w,z0)]
        A.append(paint(prism([(x,z) for x,z in o],t,(0,yc+t/2,0),(0,-1,0),(1,0,0)),K))
        A.append(paint(M.cube((.35,1.75,z1-z0-.4)).translate((x1-.3,yc-t/2,z0+.2)),K))
    if s<0:                                                              # weld nut inside the inner wall for the clip of the brake pipe
        p=np.array(BRAKE_CLIP);p[0]=xi(p[1]);N.append(paint(rod(p+(RT-.05,0,0),p+(RT+.6,0,0),.55,6),'zinc'));L.append(paint(rod(p-(.4,0,0),p+(RT+.45,0,0),.3,16),'steel'))
    g=union([g]+A)
    if s<0:g=cut(g,[paint(notch(0),K)])
    g=cut(g,[H,MOUTH]);g=union([g]+IN+N+[paint(q,K) for q in BL]);g=cut(g,C+L)
    return g if s>0 else g.mirror((1,0,0))
# the mesher of the firewall: flat areas meshed anew, no edge over LM (the baked shading needs that)
CS=m3.CrossSection;JR=m3.JoinType.Round;LM=2.95;_s=open(ROOT+'/body/firewall.py').read().replace('g=4.3;G=','g=2.95;G=')
for _q in ast.parse(_s).body:
    if isinstance(_q,ast.FunctionDef) and _q.name in('inside','split','mesh2','even','f_tris'):exec(ast.get_source_segment(_s,_q))
def thin(o,deg=4.,off=.006):
    """takes out points that carry no shape: a point moves onto a neighbor when every face round it keeps its direction, no edge gets over LM and the surface stays within `off`. Slivers go first"""
    me=o.data;v=[tuple(q.co) for q in me.vertices];F=[list(p.vertices) for p in me.polygons];mt=[p.material_index for p in me.polygons];L=[set() for _ in v];cs=math.cos(math.radians(deg))
    for i,f in enumerate(F):
        for a in f:L[a].add(i)
    def nrm(a,b,c):
        x,y,z=b[0]-a[0],b[1]-a[1],b[2]-a[2];p_,q,r=c[0]-a[0],c[1]-a[1],c[2]-a[2];n=(y*r-z*q,z*p_-x*r,x*q-y*p_);l=math.sqrt(n[0]**2+n[1]**2+n[2]**2);return (n[0]/l,n[1]/l,n[2]/l,l/2) if l>1e-9 else None
    qual=lambda a,b,c,ar:ar/max(math.dist(a,b),math.dist(b,c),math.dist(c,a))**2
    live=[True]*len(F)
    for turn in range(4):
        n0=0
        for a in range(len(v)):
            fs=L[a]
            if not fs or len({mt[i] for i in fs})>1:continue
            old={i:nrm(*(v[k] for k in F[i])) for i in fs};nb={k for i in fs for k in F[i]}-{a};q0=min((qual(*(v[k] for k in F[i]),old[i][3]) if old[i] else 0) for i in fs);best=None
            for w in nb:
                sh=[i for i in fs if w in F[i]]
                if len(sh)!=2 or len(nb&{k for i in L[w] for k in F[i]}-{w})!=2:continue
                qn=9
                for i in fs:
                    if i in sh:continue
                    t=[w if k==a else k for k in F[i]];P_=[v[k] for k in t];n=nrm(*P_);m=old[i]
                    if n is None or m and n[0]*m[0]+n[1]*m[1]+n[2]*m[2]<cs or max(math.dist(v[w],q) for q in P_)>LM or abs(sum((v[a][k]-v[w][k])*n[k] for k in range(3)))>off:qn=-1;break
                    qn=min(qn,qual(*P_,n[3]))
                if qn>max(.06,0) or qn>q0>0 and qn>.01:
                    # the two faces that vanish must be alike one that stays
                    if all(old[i] is None or any(old[i][0]*old[j_][0]+old[i][1]*old[j_][1]+old[i][2]*old[j_][2]>cs for j_ in fs if j_ not in sh and old[j_]) for i in sh) and (best is None or qn>best[0]):best=(qn,w,sh)
            if best:
                _,w,sh=best;n0+=1
                for i in sh:
                    live[i]=False
                    for k in F[i]:L[k].discard(i)
                for i in list(L[a]):F[i]=[w if k==a else k for k in F[i]];L[w].add(i)
                L[a]=set()
        if n0<40:break
    use=sorted({k for i,f in enumerate(F) if live[i] for k in f});ix={k:i for i,k in enumerate(use)};nw=bpy.data.meshes.new(me.name);nw.from_pydata([v[k] for k in use],[],[[ix[k] for k in f] for i,f in enumerate(F) if live[i]]);nw.update()
    for m_ in me.materials:nw.materials.append(m_)
    n=len(nw.polygons);nw.polygons.foreach_set('material_index',[m_ for m_,l in zip(mt,live) if l]);nw.polygons.foreach_set('use_smooth',[True]*n);nw.set_sharp_from_angle(angle=math.radians(32));o.data=nw;print('THIN',n)
def finish(name,g,mat,sh=False):
    o=make(name,g.simplify(.008),mat,32)
    if sh:shade(o)
    even(o,32);thin(o);o.data.uv_layers.new(name='UVMap');return o
def shade(o):
    """silver above, dark below"""
    N=[m.name for m in o.data.materials]
    if K not in N:o.data.materials.append(MATS[K]);N.append(K)
    for f in o.data.polygons:
        if N[f.material_index]!=B or f.center.y<Y0+.6:continue
        h=TOPS.find_nearest(f.center)
        if h[3]>.08 and (f.normal.z<-.25 or f.center.z<h[0].z-.05 and f.normal.dot(h[1])*UPS<.2 and abs(f.center.x)<XG-.3):f.material_index=N.index(K)
    return o
if __name__=='__main__':
    O=[];g=build_floor();d=sorted((round(q.volume(),3) for q in g.decompose()),reverse=True);print('floor pieces',[(round(q.volume(),2),np.round(q.bounding_box(),1).tolist()) for q in g.decompose()][:8],'tris',g.num_tri());O.append(finish('rear_floor',g,B,True))
    for s in(1,-1):g=rail(s);print(FB.SIDE[s],'pieces',sorted((round(q.volume(),3) for q in g.decompose()),reverse=True)[:8],'tris',g.num_tri());O.append(finish('floor_rail_'+FB.SIDE[s],g,K))
    print('seat bolts',SEATS);save('floor',O)
