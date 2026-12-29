"""Engine undertray ("under cover") with everything it bolts to.
Run:  ./b.sh model/x_undertray.py      opens work/solids.blend (materials, body rails, subframe), writes work/x_undertray.blend and work/x_undertray_anchors.json
Needs shapely, scipy and manifold3d (csg.py). Export: ./b.sh model/export_area.py -- undertray - 48 0   (no thinning: it wrinkles the ribs and tilts normals at the edges)

The sheet is one surface S(p, y): p is the way across the car along the sheet from the centre line (on the floor p = x), y is the car's y.
Floor -> fillet -> wing -> (at the tabs) fold outwards. Outlines, holes and cuts are drawn in (p, y), so the tray, both offcuts and the trap door
lie on exactly the same surface. Normals come from the surface itself, not from the triangles.
Shape: read off two photos of the genuine tray (loose from above, fitted from below) through cameras solved together with its bolt holes: 46 cm from the front to the rear bolts, walls 21-29 cm high.
The mounting points are those of the new body (incoming/body/outline.py: TRAY_SIDE, TRAY_CORNER, CM['tray']); they lie up to 2.6 cm beside the holes in the photos.
Also writes work/x_rails_standin.blend: simple rails, crossmember beam, lower radiator bar and bumper tabs for tests and pictures only, never exported."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,shapely
from base import *
import csg
from csg import M,rod,union,cut as ccut,paint
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,LineString,Point,box as sbox,MultiPolygon
from shapely.ops import unary_union,split as ssplit
# ------------------------------------------------------------------ sizes and places, cm
T=.25                                    # sheet
ZF=-65.90                                # floor, middle of the sheet
LIP=-63.20                               # upper face of the front lip = lower face of the air guide's clip nuts
# the three bolt points on the frame rail, driver's side: x, y, height of the rail's underside = upper face of the tab. Change them here, everything follows
CORNER=(42.4,-42.0,-43.0)                # nut on the stud of the rail's front bracket
SIDE2=(43.4,-26.5,-37.0)                 # front side bolt
SIDE1=(43.4,-12.8,-37.0)                 # rear side bolt
FLAT=((-46.5,-40.0),(-29.4,-24.4),(-15.7,-4.0))      # y from, to: the wing's top is level here, slopes between
SEATT=-59.45                             # upper face of the rear tongue's pads (under the weld nuts of the crossmember's tab, whose face is TABZ)
TABZ=-59.0
R1=1.15;R2=.42                            # fillet floor/wing, fold wing/tab
FRONT=[(-30.5,-39.2),(0.0,-39.2),(23.5,-39.2)]
REAR=(24.2,5.4)
PANEL=[(-26.42,-55.85),(0.0,-55.85),(26.42,-55.85)];PANELZ=-56.23;PTAB=.25      # air guide on the three tabs of the bumper cover: upper face of the tabs, their thickness
TRAP=(27.9,-4.8)                         # bolt of the trap door
OVAL=(.5,-26.6)                          # middle of the oval hole
D0=(21.1,35.3,-24.8,-6.4)                # trap door opening: x from, x to, y front, y rear (top of the arch)
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def ramp(y,a,b):return sst((y-a)/(b-a))
def bump(x,a,b,s):return ramp(x,a-s,a)*(1-ramp(x,b,b+s))
def pchip(xs,ys):
    from scipy.interpolate import PchipInterpolator
    f=PchipInterpolator(xs,ys);return lambda y:f(np.clip(y,xs[0],xs[-1]))
WY=pchip([-46,-41,-37,-33,-29,-24,-16,8],[35.3,35.4,36.0,37.0,38.3,39.2,39.6,39.2])       # x of the wing at its foot
XT=pchip([-46,-41,-37,-33.5,-29.5,-24.5,-20,-17,-15.4,-13.7,-11,-8.8,-7.2,8],[40.2,40.2,40.25,40.35,40.5,40.6,42.8,43.9,43.0,41.3,41.0,41.0,41.0,40.6])    # x of the wing at the height of the rail
LH=pchip([-46,-40,-32,-24,-16,8],[18,18,18.5,15,13,13])                                          # the wing has leant out to XT this far above its foot
_rz=[(y,q[2]) for q,f in zip((CORNER,SIDE2,SIDE1),FLAT) for y in f]
def rail_z(y):
    """face the wing's top lies against: bracket of the corner stud, then up to the underside of the frame rail"""
    o=np.full(np.shape(y),_rz[0][1],float)
    for (a,u),(b,v) in zip(_rz,_rz[1:]):
        if u!=v:o=o+(v-u)*ramp(np.asarray(y,float),a,b)
    return o
def lin(y,a,b,k):
    """straight ramp 0..1 from a to b with rounded ends"""
    g=lambda t:k*np.logaddexp(0,t/k);return (g(y-a)-g(y-b))/(b-a)
def zf(y):
    """floor along the car: front lip, flat floor, climb towards the crossmember"""
    return ZF+(LIP-T/2-ZF)*(1-ramp(y,-37.9,-36.3))+CLIMB*lin(y,-3.9,2.2,.3)
CLIMB=2.4
def zt(y):
    """height of the tabs (tight under the rail) and of the rim between them (a little lower)"""
    return rail_z(y)-T/2-.4*bump(y,-24.0,-16.1,.4)
Q1=math.pi/2*R1;Q2=math.pi/2*R2
def qfold(y):return zt(y)-R2-zf(y)-R1+Q1
def Pz(y,z):
    """p of the wing at height z (middle of the sheet)"""
    return float(WY(y)-R1+Q1+z-zf(y)-R1)
def Px(y,x):
    """p of a tab at distance x from the centre line"""
    return float(WY(y)-R1+qfold(y)+Q2+x-(XT(y)+R2))
# ---- pressed shapes of the floor
def fillet_line(pts,r,n=8):
    o=[V(pts[0])]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        a,b,c=V(a),V(b),V(c);u=(a-b).normalized();w=(c-b).normalized();t=min(r/math.tan(u.angle(w)/2),.45*(a-b).length,.45*(c-b).length)
        o+=[(b+u*t)*(1-s)**2+b*2*s*(1-s)+(b+w*t)*s*s for s in (i/n for i in range(n+1))]
    return LineString([tuple(q) for q in o+[V(pts[-1])]])
def arch(x0,x1,yf,yr,front=False,n=14):
    """trap door outline: straight front, sides, rear corners rounded wide, like the photo"""
    w=(x1-x0)/2;c=(x0+x1)/2;h=min(6.6,w*.98);p=[(x0,yf),(x0,yr-h)]
    p+=[(c-w*math.cos(a)**.82,yr-h+h*math.sin(a)**.82) for a in (math.pi/2*i/n for i in range(1,n))]+[(c,yr)]
    p+=[(2*c-q[0],q[1]) for q in p[-2::-1]];return p
DOOR=Polygon(arch(*D0))
RL=LineString(arch(19.75,36.35,-22.2,-3.45))
s0,s1=(RL.project(Point(TRAP[0]+k,-3.45))/RL.length for k in(-2.7,2.7))
RIBS=[ # path, half width, height
 (fillet_line([(.35,1.7),(-11.9,-17.9),(-34.4,-18.8)],3.0),.95,.72),(fillet_line([(.35,1.7),(13.4,-17.5),(18.6,-19.6)],3.0),.95,.72),
 (LineString([(.55,-3.0),(.5,-18.9)]),.85,.66),(LineString([(-4.2,.8),(-23.0,-6.8)]),.85,.62),(LineString([(5.8,.9),(18.9,-4.6)]),1.15,.66),
 (LineString([(-21.0,-30.9),(-5.6,-31.0)]),1.05,.70),(LineString([(6.8,-31.1),(25.5,-31.4)]),1.05,.70),(LineString([(-10.8,-19.9),(-3.6,-20.3)]),1.25,.66),
 (shapely.ops.substring(RL,0,s0,True),.75,.55),(shapely.ops.substring(RL,s1,1,True),.75,.55)]
DR=arch(D0[0]+1.9,D0[1]-1.9,D0[2]+2.0,D0[3]-2.6)
DOORRIBS=[(LineString(DR+[DR[0]]),.60,.45)]
WRIBS=[(-24.6,1.0,.40),(-32.6,.9,.40)]                                                 # upright beads of the front wings: y, half width, how far they stand out
DARTS=[(-16.3,.75,.55),(-35.0,.8,.55)]                                                 # stiffening darts across the fillet at the foot of the wing: y, half width, height
OV=LineString([(OVAL[0],OVAL[1]-1.75),(OVAL[0],OVAL[1]+1.75)]);OVR=2.3
STEP_=T+.03                                                                             # the door's tongue passes under the tray
# ---- the air guide: a ribbed panel, its own surface
ZG=PANELZ+.1+T/2                                                                        # its front part, middle of the sheet; the clip nuts' lower legs (.1) lie between
def zg(y):return LIP+.1+T/2+(PANELZ-LIP)*(1-lin(y,PANEL[0][1]+1.5,-41.2,.25))+.35*(1-ramp(y,PANEL[0][1]-4,PANEL[0][1]-1.6))
GBANDS=[(LineString([(38.0*s,-48.5),(36.9*s,-43.2)]),1.9,.45) for s in(1,-1)]
prof=lambda t:1-sst((t-.28)/.72)
def rib(p,y,ribs):
    q=shapely.points(p,y);h=np.zeros(len(p))
    for l,w,a in ribs:h=np.maximum(h,a*prof(shapely.distance(q,l)/w))
    return h
def dz(p,y,part):
    """pressed relief of the floor, up +"""
    h=rib(p,y,DOORRIBS if part=='door' else RIBS)
    if part=='door':
        k=np.maximum(bump(p,D0[0]+2.2,D0[0]+4.6,.01),bump(p,D0[1]-4.6,D0[1]-2.2,.01));h=h+.27*k*(1-ramp(y,D0[2]+.03,D0[2]+.65))     # hooks over the edge of the opening
        return h-STEP_*bump(p,TRAP[0]-1.7,TRAP[0]+1.7,.01)*ramp(y,D0[3]-.95,D0[3]-.25)                                        # tongue under the tray, held by the bolt
    h=h-.42*(1-sst((shapely.distance(shapely.points(p,y),OV)-OVR-1.0)/.9))
    # rear tongue: low band, two high pads with the bolt holes, two pressed bumps with a dimple
    a=np.abs(p);band=1.05*ramp(y,1.7,3.2)
    e=SEATT-T/2-(ZF+CLIMB+1.05)
    pad=e*bump(a,23.05,40,.75)*ramp(y,2.5,4.1)
    b1=bump(p,-10.6,-3.1,.9)*ramp(y,2.2,3.8);b2=bump(p,1.6,9.6,.9)*ramp(y,2.2,3.8)
    dim=sum(np.exp(-((p-c)/.55)**2-((y-3.4)/.6)**2) for c in(-6.9,5.4))
    return h+np.where(a<27.6,band+pad+(e+.12)*np.maximum(b1,b2)-.45*dim,0)
def S(p,y,part='tray'):
    p=np.asarray(p,float);y=np.asarray(y,float)
    if part=='guide':return np.stack([p,y*np.ones_like(p),zg(y)-rib(p,y,GBANDS)],-1)
    sg=np.where(p<0,-1.,1.);a=np.abs(p);W=WY(y);z0=zf(y);q=a-(W-R1)
    x=np.minimum(a,W-R1);z=np.array(z0)
    th=np.clip(q/R1,0,math.pi/2);x=x+R1*np.sin(th);z=z+R1*(1-np.cos(th))
    qf=qfold(y);up=np.clip(np.minimum(q,qf)-Q1,0,None)
    soft_=(LIP-T/2-ZF)*((1-ramp(y,-37.9,-36.3))-(1-ramp(y,-43.5,-30.7)))*sst(up/9)              # the step of the floor behind the front lip fades out going up, no crease in the wing
    t=np.clip((up+soft_)/LH(y),0,1);x=x+(XT(y)-W)*(.55*sst(t)+.45*(1-(1-t)**2));z=z+up
    f=np.clip((q-qf)/R2,0,math.pi/2);x=x+R2*(1-np.cos(f));z=z+R2*np.sin(f);x=x+np.clip(q-qf-Q2,0,None)
    fl=1-sst(q/1.2+1);z=z+dz(p,y,part)*fl
    for c,w,h in WRIBS:x=x-h*prof(np.abs(y-c)/w)*sst((q-2.2)/2)*(1-sst((up-9)/5))           # beads bulge inwards, to the engine bay side
    for c,w,h in DARTS:d=h*np.exp(-((y-c)/w*1.5)**2)*np.exp(-((q-Q1/2)/1.0)**2);x=x-.7*d;z=z+.7*d
    return np.stack([sg*x,y*np.ones_like(x),z],-1)
def Sn(p,y,part='tray',h=.015):
    p=np.asarray(p,float);y=np.asarray(y,float);a=S(p+h,y,part)-S(p-h,y,part);b=S(p,y+h,part)-S(p,y-h,part);n=np.cross(a,b);return S(p,y,part),n/np.linalg.norm(n,axis=1)[:,None]
# ------------------------------------------------------------------ outline in (p, y)
def rnd(g,ro,ri=None):
    """round outer corners by ro and inner corners by ri"""
    ri=ro if ri is None else ri;k=dict(quad_segs=6);g=g.buffer(-ro,**k).buffer(ro,**k) if ro else g;return g.buffer(ri,**k).buffer(-ri,**k) if ri else g
FRONTEDGE=((-40.5,-62.6),(-45.6,-43.6))                                                 # front edge of the wing: y, z at the lip and at the corner tab
def soft(P,k=8):
    """smooth curve through the points of P"""
    return [tuple(v)[1:] for v in spline([(0,*q) for q in P],.35)]
def run(P):
    """(y, z) on the wing or ('x', y, x) on a tab -> (p, y), in steps of .1 so that it stays a straight line on the car"""
    o=[]
    for a,b in zip(P,P[1:]):
        if len(a)!=len(b):o.append(a);continue
        n=max(1,int(math.dist(a[-2:],b[-2:])/.1));o+=[(*a[:-2],a[-2]+(b[-2]-a[-2])*i/n,a[-1]+(b[-1]-a[-1])*i/n) for i in range(n)]
    return [(Px(q[1],q[2]),q[1]) if len(q)==3 else (Pz(*q),q[0]) for q in o+[P[-1]]]
def side_outline():
    """driver's side beyond p = 30, front to rear"""
    z=lambda y,k:float(zt(y))-k;x=lambda *P:[('x',a,b) for a,b in P]
    P=[*FRONTEDGE]+x((-45.6,41.3),(-45.45,43.9),(-41.0,44.2),(-39.6,44.2),(-38,44.0),(-36.3,43.7),(-35.6,42.6))                 # corner tab, rim
    P+=soft([(-35.0,z(-35.0,.8)),(-34.3,z(-34.3,1.75)),(-33.2,z(-33.2,2.3)),(-32.0,z(-32.0,2.3)),(-30.9,z(-30.9,1.75)),(-30.1,z(-30.1,.75))])                # round notch in the rim
    P+=x((-29.5,41.6),(-29.1,42.6),(-28.2,45.1),(-24.85,45.1),(-24.6,41.6))                                                       # front side tab
    P+=soft([(-24.5,-40.4),(-24.55,-42.6),(-24.35,-46),(-23.3,-49.6),(-21.7,-52.5),(-19.7,-53.8),(-17.6,-53.2),(-16.1,-51.3),(-15.5,-48.8),(-15.7,-45.8),(-16.7,-42.8),(-17.9,-40.7),(-18.6,-39.6)])   # deep gap: the stabilizer bar passes here
    P+=[(-18.6,z(-18.6,.6)),(-15.9,z(-15.9,.6))]
    P+=x((-15.35,44.6),(-15.2,46.1),(-14.7,46.0),(-14.3,45.2),(-13.6,44.8),(-12.8,44.7),(-12.0,44.8),(-11.25,44.6),(-11.05,41.7))      # rear side tab
    P+=[(-10.9,-38),(-10.5,-41)]+soft([(-10.1,-43.2),(-9.6,-44.1),(-8.9,-43.9)])+[(-5.7,-41.7),(-4.4,-41.9),(-3.2,-43.7),(-1.1,-45.9),(1.4,-46.0)]
    P+=soft([(2.4,-48.4),(2.1,-50.2),(.4,-51.5),(-1.7,-52.7),(-3.2,-54.6),(-4.0,-57.2),(-4.1,-60),(-3.8,-62.2),(-3.0,-63.6)])    # fin, round cutout for the steering gear
    return [(30,-40.5),(33.6,-40.5)]+run(P)+[(36.6,-1.7),(34,-1.0),(30,-.7)]
def slot(c,lx,ly):
    """oblong hole, lx by ly overall"""
    r=min(lx,ly)/2;a=lx/2-r;b=ly/2-r;return LineString([(c[0]-a,c[1]-b),(c[0]+a,c[1]+b)]).buffer(r,quad_segs=7) if a or b else Point(c).buffer(r,quad_segs=7)
HOLE=(.65,-.95)                            # small hole in the middle
def reg_outline():
    d=Polygon(side_outline());d=d.buffer(0);m=shapely.affinity.scale(d,-1,1,origin=(0,0))
    mid=sbox(-31,-40.5,31,-.7);ton=Polygon([(-26.3,-2),(26.3,-2),(26.0,6.5),(22.6,6.5),(22,6.05),(16,5.95),(15.6,5.6),(10.8,5.7),(10,6.5),(1.9,6.5),(1.1,5.7),(-2.4,5.7),(-3,6.5),(-10.6,6.5),(-11.4,5.7),(-16.5,5.7),(-17,5.5),(-21.6,5.6),(-22,6.05),(-22.6,6.5),(-26.0,6.5)])
    g=unary_union([d,m,mid,ton]);g=rnd(g,.5,.35)
    c=[slot(q,1.05,.76) for q in FRONT]+[slot((s*REAR[0],REAR[1]),.95,.76) for s in(-1,1)]
    for s in(-1,1):c+=[slot((s*Px(CORNER[1],CORNER[0]),CORNER[1]),.80,1.10),slot((s*Px(SIDE2[1],SIDE2[0]),SIDE2[1]),1.05,.80),slot((s*Px(SIDE1[1],SIDE1[0]),SIDE1[1]),.80,.80)]
    c+=[Point(*HOLE).buffer(.45,quad_segs=7),OV.buffer(OVR,quad_segs=12)]
    return g.difference(unary_union(c+[rnd(DOOR,.3,0),slot(TRAP,.76,.76)]))
def door_outline():
    g=rnd(DOOR.buffer(-.1),.4,0);hk=[rnd(sbox(a,D0[2]-1.5,b,D0[2]+1.5),.45,0) for a,b in((D0[0]+2.45,D0[0]+4.35),(D0[1]-4.35,D0[1]-2.45))]
    tg=rnd(sbox(TRAP[0]-1.35,D0[3]-4,TRAP[0]+1.35,TRAP[1]+1.45),.6,0)
    return rnd(unary_union([g,tg]+hk),0,.12).difference(slot(TRAP,.80,.80))
def cut_line(side):
    """edge of the opening for the charge pipe, open at the top, in (p, y): 1.5 cm round the driver's pipe, less at the front, where the corner tab and its nut have to stay.
    The passenger's pipe still runs higher, where the rail will be (2 cm above the tray): it gets the same opening, for a pipe that passes under the rail"""
    a=[('x',*q) for q in((-40.5,46.0),(-40.5,43.3),(-40.56,42.6),(-40.75,41.9),(-41.05,41.35),(-41.4,40.9))]
    b=soft([(-42.3,-43.9),(-43.1,-45.2),(-43.55,-46.6),(-43.6,-48.1),(-43.0,-49.8),(-41.7,-51.0),(-39.6,-51.3),(-37.8,-50.9),(-36.3,-49.9),(-34.9,-48.4),(-33.8,-46.8),(-33.1,-45.0),(-32.7,-43.0),(-32.5,-41.0),(-32.4,-39.0)])
    return LineString([(side*p,y) for p,y in run(a+b)])
def halves(g,line,gap=.02):
    """g cut along line -> (rest, piece nearest the top of the wing)"""
    a=sorted(g.difference(line.buffer(gap/2,cap_style='flat',quad_segs=2)).geoms,key=lambda q:q.area);return a[-1],a[-2] if len(a)>1 else None
# ------------------------------------------------------------------ mesh
def loops(g):return [np.array(r.coords)[:-1] for r in [shapely.geometry.polygon.orient(g).exterior,*shapely.geometry.polygon.orient(g).interiors]]
def dense(L,step):
    o=[]
    for a,b in zip(L,np.roll(L,-1,0)):
        n=max(1,int(math.ceil(np.linalg.norm(b-a)/step)));o+=[a+(b-a)*i/n for i in range(n)]
    o=np.array(o);keep=np.linalg.norm(o-np.roll(o,1,0),axis=1)>.012;return o[keep]
def inward(L,e):
    """loop moved by e into the material (material on its left)"""
    a=L-np.roll(L,1,0);b=np.roll(L,-1,0)-L;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None];na=np.c_[-a[:,1],a[:,0]];nb=np.c_[-b[:,1],b[:,0]];n=na+nb;n/=np.maximum(.35,np.linalg.norm(n,axis=1))[:,None]
    return L+n*e/np.maximum(.7,(n*na).sum(1))[:,None],n
def quad(g,part,big=1.7,tol=.015):
    """points that follow the curvature of the surface (ribs come from their own contour lines)"""
    x0,y0,x1,y1=g.bounds;nx=int((x1-x0)/big)+1;ny=int((y1-y0)/big)+1
    C=[(x0+i*big,y0+j*big,big) for i in range(nx) for j in range(ny)];pts=set();global RIBS,DOORRIBS
    keep=(RIBS,DOORRIBS);RIBS,DOORRIBS=[],[]
    while C:
        c=np.array(C);x,y,h=c.T;f=lambda u,v:S(x+u*h,y+v*h,part);a,b,d,e=f(0,0),f(1,0),f(0,1),f(1,1);m=f(.5,.5)
        k=np.max([np.linalg.norm(m-(a+b+d+e)/4,axis=1),np.linalg.norm(f(.5,0)-(a+b)/2,axis=1),np.linalg.norm(f(0,.5)-(a+d)/2,axis=1),np.linalg.norm(f(.5,1)-(d+e)/2,axis=1),np.linalg.norm(f(1,.5)-(b+e)/2,axis=1)],0)
        go=(k>tol)&(h>.28)
        for (X,Y_,H_),q in zip(C,go):
            if not q:pts.update([(round(X,4),round(Y_,4)),(round(X+H_,4),round(Y_,4)),(round(X,4),round(Y_+H_,4)),(round(X+H_,4),round(Y_+H_,4))])
        C=[(X+i*H_/2,Y_+j*H_/2,H_/2) for (X,Y_,H_),q in zip(C,go) if q for i in(0,1) for j in(0,1)]
    RIBS,DOORRIBS=keep;return np.array(sorted(pts))
E=.045                                                                                  # rounding of the edges
def sheet(n,g,m,part='tray',uvk=.35):
    """real thickness, rounded edges"""
    g=shapely.simplify(g,.004);LP=[dense(l,.7) for l in loops(g)];LI=[inward(l,E) for l in LP]
    inner=Polygon(LI[0][0],[l[0] for l in LI[1:]]).buffer(0);safe=inner.buffer(-.09);P=[];Ed=[]
    for l,_ in LI:b=len(P);P+=[tuple(q) for q in l];Ed+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    nb=len(P);R=dict(door=DOORRIBS,guide=GBANDS).get(part,RIBS)
    for t in(0,.28,.42,.56,.70,.84,1.0,1.2):
        if t==0:gs=[l for l,w,a in R];
        else:gs=[unary_union([l.buffer(t*w,quad_segs=7) for l,w,a in R]).boundary] if R else []
        for c in gs:
            c=shapely.segmentize(shapely.simplify(c,.007),1.6).intersection(safe)
            for q in getattr(c,'geoms',[c]):
                if q.geom_type!='LineString' or q.length<.1:continue
                b=len(P);co=list(q.coords);P+=co;Ed+=[(b+i,b+i+1) for i in range(len(co)-1)]
    if part=='tray':                                                                    # recess of the oval hole
        for t in(1.0,1.25,1.45,1.65,1.9):
            c=shapely.segmentize(OV.buffer(OVR+t,quad_segs=14).exterior,1.0);b=len(P);co=list(c.coords)[:-1];P+=co;Ed+=[(b+i,b+(i+1)%len(co)) for i in range(len(co))]
    zone=unary_union([l.buffer(w*1.3) for l,w,a in R]) if R else Point(1e3,0).buffer(1)
    if part!='guide' and g.bounds[2]-g.bounds[0]>0:                                      # lines along the fold wing/tab, so that the rounding stays clean where the wing's top climbs
        y_=np.arange(g.bounds[1],g.bounds[3]+.35,.35);kl=[]
        for t in(-.35,0,.2,.4,.6,.8,1.0,1.5):
            for sg in(1,-1):
                c=LineString(np.c_[sg*(WY(y_)-R1+qfold(y_)+Q2*t),y_]);kl.append(c);c=c.intersection(safe)
                for q in getattr(c,'geoms',[c]):
                    if q.geom_type!='LineString' or q.length<.1:continue
                    b=len(P);co=list(q.coords);P+=co;Ed+=[(b+i,b+i+1) for i in range(len(co)-1)]
        for c0,w,_ in WRIBS:                                                             # and along the upright beads
            for t in(-1.05,-.85,-.68,-.52,-.38,-.2,0,.2,.38,.52,.68,.85,1.05):
                for sg in(1,-1):
                    y1=c0+t*w;a0=float(WY(y1))-R1;c=LineString([(sg*(a0+2.0+k*.5),y1) for k in range(28)]);kl.append(c);c=c.intersection(safe)
                    for q in getattr(c,'geoms',[c]):
                        if q.geom_type!='LineString' or q.length<.1:continue
                        b=len(P);co=list(q.coords);P+=co;Ed+=[(b+i,b+i+1) for i in range(len(co)-1)]
        zone=unary_union([zone]+[k.buffer(.13) for k in kl])
    q=quad(g,part);sp=shapely.points(q[:,0],q[:,1]);ok=shapely.contains(safe,sp)&~shapely.contains(zone,sp);P+=[tuple(x) for x in q[ok]]
    v,e,f,ov,_,_=delaunay_2d_cdt([V(x) for x in P],Ed,[],0,1e-5);v=np.array([tuple(x) for x in v]);f=np.array([x for x in f])
    cen=v[f].mean(1);f=f[shapely.contains_xy(inner,cen[:,0],cen[:,1])]
    a=v[f];u_=a[:,1]-a[:,0];w_=a[:,2]-a[:,0];ar=u_[:,0]*w_[:,1]-u_[:,1]*w_[:,0];f=f[np.abs(ar)>1e-7];ar=ar[np.abs(ar)>1e-7];f[ar<0]=f[ar<0][:,::-1]
    new={};[new.setdefault(o,i) for i,os_ in enumerate(ov) for o in os_]
    used=np.zeros(len(v),bool);used[f]=True;used[[new[i] for i in range(nb)]]=True;mp=np.cumsum(used)-1;v=v[used];f=mp[f]
    s,nr=Sn(v[:,0],v[:,1],part);k=len(v);vs=[s+nr*T/2,s-nr*T/2];ns=[nr,-nr];uv=[v,v];fs=[f,f[:,::-1]+k];b=2*k;off_=0
    for (li,_),lo in zip(LI,LP):
        c=len(lo);ix=np.array([mp[new[off_+i]] for i in range(c)]);off_+=c;so,no=Sn(lo[:,0],lo[:,1],part);si=s[ix];d=so-si;d/=np.linalg.norm(d,axis=1)[:,None]
        rows=[ix]
        for sd,ang in((1,45),(1,90),(-1,90),(-1,45)):
            w=math.radians(ang);nn=d*math.sin(w)+no*sd*math.cos(w);vs.append(si+d*E*math.sin(w)+no*sd*(T/2-E+E*math.cos(w)));ns.append(nn);uv.append(lo);rows.append(np.arange(b,b+c));b+=c
        rows.append(ix+k);j=np.roll(np.arange(c),-1)
        for r0,r1 in zip(rows,rows[1:]):fs.append(np.c_[r0,r1,r1[j]]);fs.append(np.c_[r0,r1[j],r0[j]])
    vs=np.concatenate(vs);ns=np.concatenate(ns);uv=np.concatenate(uv)*uvk;fs=np.concatenate(fs)
    o=obj(n,vs,fs.tolist(),m,uv=[tuple(x) for x in uv]);o.data.normals_split_custom_set_from_vertices([tuple(x) for x in ns]);o['sheet']=1;return o
def paint_line(n,ls,m):
    """white line painted on both faces, on the tray's side of the cut"""
    os_=[]
    for l,sg in ls:
        q=np.array(shapely.segmentize(shapely.simplify(l,.003),.3).coords);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.c_[-t[:,1],t[:,0]]*sg
        def way(q,ref):                                                                 # one cm across the line on the sheet itself, not in (p, y): they differ where the floor steps
            e=.02;A=(S(q[:,0]+e,q[:,1])-S(q[:,0]-e,q[:,1]))/2/e;B=(S(q[:,0],q[:,1]+e)-S(q[:,0],q[:,1]-e))/2/e;w3=np.cross(np.cross(A,B),t3);w3/=np.linalg.norm(w3,axis=1)[:,None]
            m2=np.array([np.linalg.lstsq(np.c_[a,b],w,rcond=None)[0] for a,b,w in zip(A,B,w3)]);return m2*np.sign((m2*ref).sum(1))[:,None]
        s3=S(q[:,0],q[:,1]);t3=np.gradient(s3,axis=0);t3/=np.linalg.norm(t3,axis=1)[:,None];Q_=[(0.,q)]          # walk across in small steps
        for k in range(1,16):Q_.append((k*.0215,Q_[-1][1]+.0215*way(Q_[-1][1],nn)))
        at_w=lambda w:Q_[int(w/.0215)][1]+(w%.0215)*way(Q_[int(w/.0215)][1],nn)
        for f in(1,-1):
            vs=[];ns=[]
            for w,h in((.055,.004),(.075,.035),(.29,.035),(.31,.004)):
                a=at_w(w);s,nr=Sn(a[:,0],a[:,1]);u=(nr[:,2]*f>.8)*(s[:,2]>CORNER[2]-1)*(1-ramp(a[:,1],-40.85,-40.55));vs.append(s+nr*f*(T/2+h*(1-u)-.06*u)[:,None])     # no paint between the tab and the bracket it is bolted to
                ns.append(nr*f)
            c=len(q);F=[(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j) for i in range(3) for j in range(c-1)]
            vs=np.concatenate(vs);ns=np.concatenate(ns);a,b,d=(vs[F[0][i]] for i in range(3))
            if np.dot(np.cross(b-a,d-a),ns[0])<0:F=[x[::-1] for x in F]
            o=obj(n,vs,F,m);os_.append(o)
    return join(n,os_)
# ------------------------------------------------------------------ fasteners
def origin(o,p):
    p=V(p);o.data.transform(Matrix.Translation(-p));o.location=p;return o
def thr(p,d,r,L,m='tray_zinc',seg=14,pitch=.14,tip=True):
    """threaded shank from p along d"""
    k=max(5,int(L/pitch));k=min(k,8);pr=[(r*.86,0)]
    for i in range(k):a=L*(i+.1)/k*.94;s=L/k*.94;pr+=[(r*.84,a),(r,a+.38*s),(r,a+.52*s),(r*.84,a+.9*s)]
    pr+=[(r*.84,L*.95),(r*.6,L),(0,L)];return lathe('t',pr,p,d,m,seg)
def screw(p,L=1.75,af=1.0,wr=.98,r=.3,m='tray_zinc'):
    """flanged hex bolt with captive washer, seen from below: washer seats at p, shank goes up"""
    p=V(p);dn=V((0,0,-1))
    a=lathe('w',[(r*.8,0),(wr-.03,0),(wr,.03),(wr-.01,.10),(wr-.05,.135),(.72,.16),(.72,.16)],p,dn,m,32)
    f=lathe('f',[(.71,.15),(.71,.20),(.62,.27),(.45,.30)],p,dn,m,28);x,y,z=frame(dn);rr=af/2/math.cos(math.pi/6)
    h=poly('h',[(rr*math.cos(i*math.pi/3),rr*math.sin(i*math.pi/3)) for i in range(6)],.50,m,.05,Matrix((x,y,z)).transposed(),p+dn*.22)
    c=lathe('c',[(.36,.70),(.33,.722),(.28,.66),(0,.66)],p,dn,m,20)
    return [a,f,h,c,thr(p-dn*0,(0,0,1),r,L,m)]
def fnut(p,af=1.0,fr=.88,r=.3,m='tray_nut',d=(0,0,-1)):
    """flange nut, flange seats at p, body along d; real bore"""
    p=V(p);x,y,z=frame(d);R=Matrix((x,y,z)).transposed();rr=af/2/math.cos(math.pi/6);n=36
    hexr=lambda a:rr*math.cos(math.pi/6)/math.cos((a+math.pi/6)%(math.pi/3)-math.pi/6)
    rows=[(lambda a:r*1.12,0),(lambda a:fr-.03,0),(lambda a:fr,.03),(lambda a:fr-.02,.11),(lambda a:max(.60,hexr(a)+.03),.20),(lambda a:hexr(a),.23),(lambda a:hexr(a),.60),(lambda a:min(hexr(a),af/2*1.03),.66),(lambda a:r*1.35,.66),(lambda a:r*1.0,.58),(lambda a:r*1.0,.08),(lambda a:r*1.12,0)]
    vs=[p+R@V((f(2*math.pi*j/n)*math.cos(2*math.pi*j/n),f(2*math.pi*j/n)*math.sin(2*math.pi*j/n),h)) for f,h in rows for j in range(n)]
    fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    o=obj('n',vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,28);return o
def weldnut(p,h,m='tray_zinc',flange=1.15,plate=.0,r=.3):
    """round weld nut hanging under a metal face at p: its lower end, h below, is the seat of the tray"""
    dn=(0,0,-1);return lathe('n',[(flange,-.02),(flange,.07),(flange-.05,.10),(.80,.12),(.76,.16),(.76,h-.04),(.72,h),(r*1.25,h),(r,h-.07),(r,.02)],p,dn,m,32),lathe('n',[(r,h-.07),(r,.015),(0,.015)],p,dn,'bore',20)
# ------------------------------------------------------------------ air guide, stand-ins
def wn(o):
    """flat faces stay flat next to their rounded edges"""
    bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=90;app(o);return o
def clipnut(x,y,edge,zl):
    """spring clip pushed over the panel's edge (at y = edge): lower leg's underside at zl, .1 thick, panel T above it, nut on the upper leg"""
    s=1 if edge>y else -1;w=1.0;far=y-s*1.15;a,b=sorted((far,edge+s*.14));t=.1
    g=M.cube((2*w,b-a,2*t+T)).translate((x-w,a,zl));c,d=sorted((far-s*1,edge+s*.03))
    g=ccut(g,[M.cube((4*w,d-c,T+.001)).translate((x-2*w,c,zl+t-.0005)),rod((x,y,zl-1),(x,y,zl+1),.40,24)])
    n=ccut(rod((x,y,zl+t+T+.02),(x,y,zl+t+T+.72),.55,20),[rod((x,y,zl-1),(x,y,zl+3),.3,20)])
    return paint(union([g,n]),'tray_zinc')
_gy=lambda y:y if y>-41 else -41+(y+41)*(-41-PANEL[0][1])/6 if y>-47 else PANEL[0][1]+y+47          # drawn with its front holes at y -47, stretched to the bumper's tabs; the edge ahead of them keeps its size
def guide_outline():
    h=[(0,-49.7),(8,-49.65),(17,-49.25),(27,-48.3),(35,-47.0),(40.2,-45.8),(41.5,-45.0),(41.2,-43.9),(39.1,-41.4),(35.4,-41.1),(34.8,-40.5),(34.6,-38.1),(0,-38.1)];h=[(x,_gy(y)) for x,y in h]
    g=rnd(Polygon(h+[(-x,y) for x,y in h[-2:0:-1]]),.5,.4)
    nt=[rnd(sbox(x-1.95,-70,x+1.95,y-1.0),.4,0) for x,y in PANEL]                       # room for the tabs of the bumper cover
    return rnd(g.difference(unary_union(nt)),.25,0).difference(unary_union([slot(q,.95,.95) for q in FRONT+PANEL]))
GY=tuple(np.linspace(PANEL[0][1]+3.1,-42.2,4))                                                                 # the three long ribs, evenly spaced between the bumper tabs and the front bolts
GRIBL=[[(-w,y),(w,y)] for w,y in zip((30.0,30.8,31.6,32.4),GY)]+[[(s*a,b),(s*c,d)] for s in(1,-1) for a,b,c,d in((29.6,-46.6,33.0,-41.0),(26.0,-44.9,26.3,-40.8),(18.6,-47.3,16.2,-40.8),(10.4,-47.5,10.4,-40.8),(18.2,-46.6,10.4,-41.8),(33.4,-46.4,30.0,-44.9))]+[[(s*4.6,-47.5),(s*3.2,-40.8)] for s in(1,-1)]
GRIBL=[[(a,_gy(b)),(c,_gy(d))] if b!=d else [(a,b),(c,d)] for (a,b),(c,d) in GRIBL]
def guide_rib(a,b,h=.75,w=.09):
    """upright rib under the panel, follows its slope, ends fade out"""
    L=math.dist(a,b);n=max(4,int(L/1.4));R=[];u=np.array([b[0]-a[0],b[1]-a[1]])/L;m=np.array([-u[1],u[0]])
    for i in range(n+1):
        t=i/n;p=np.array(a)*(1-t)+np.array(b)*t;z=float(S(np.array([p[0]]),np.array([p[1]]),'guide')[0,2]);k=h*min(1,.35+min(t,1-t)*L/.9)
        R.append([(*(p+m*c),z+e) for c,e in((-w*1.25,0),(w*1.25,0),(w,-T/2-k),(-w,-T/2-k))])
    return csg.loft(R)
def air_guide():
    """ribbed plastic panel ahead of the tray: the tray's three front bolts go into clips on its rear edge, its front edge lies on three tabs of the bumper cover"""
    o=[sheet('guide',guide_outline(),'tray_pp','guide')]
    o.append(wn(csg.make('ribs',paint(union([guide_rib(a,b) for a,b in GRIBL]),'tray_pp'),'tray_pp',lib.col,MATS,40)))
    c=[clipnut(x,y,-38.1,LIP) for x,y in FRONT]+[clipnut(x,y,y-1.0,PANELZ) for x,y in PANEL]
    o.append(wn(csg.make('clips',union(c),'tray_zinc',lib.col,MATS,40)));return join('tray_air_guide',o)
RAIL=[(-44,38.6,46.4,-27.5,-37),(-20,38.6,46.4,-27.5,-37),(-14,36.5,46.4,-27.5,-37),(31.5,36.5,46.4,-27.5,-37),(45.5,26,46.4,-45,-54),(55.4,26,46.4,-47,-54),(60.5,26,46.4,-50,-60),(80,26,46.4,-50,-60)]   # incoming/body/outline.py
def rails_standin():
    """stand-ins from the numbers in incoming/body/outline.py until the real parts exist: rails with corner bracket, stud and stabilizer pad; crossmember beam with two tabs; lower radiator bar; bumper tabs"""
    O=[];X=lambda s,a,b:sorted((s*a,s*b));bx=lambda x,y,z:M.cube((x[1]-x[0],y[1]-y[0],z[1]-z[0])).translate((x[0],y[0],z[0]))
    def out(nm,g,m,more=()):
        o=wn(csg.make(nm,g,m,lib.col,MATS,40));o=join(nm,[o,*more]) if more else o;o.name=o.data.name=nm;O.append(o)
    for s,nm in((1,'left'),(-1,'right')):
        g=csg.loft([[(a,y,zb),(b,y,zb),(b,y,zt_),(a,y,zt_)] for y,i,o_,zt_,zb in RAIL for a,b in[X(s,i,o_)]])
        for x,y,z in(SIDE2,SIDE1):g=ccut(g,[rod((s*x,y,z-1),(s*x,y,z+.18),.42,24),rod((s*x,y,z),(s*x,y,z+2.2),.30,20)])
        x,y,z=CORNER;t=.25;xs=X(s,x-1.7,x+1.7);ys=(y-1.6,y+1.05)
        br=[bx(xs,ys,(z,z+t)),bx(X(s,x-1.7,x-1.7+t),ys,(z,-36.9)),bx(X(s,x+1.7-t,x+1.7),ys,(z,-36.9))]
        pad=ccut(bx(X(s,35.9,39.9),(-12.2,-4.6),(-42.8,-36.9)),[rod((s*37.9,q,-43),(s*37.9,q,-40.6),.42,20) for q in(-10.9,-5.9)])
        out('frame_rail_'+nm,union([g,pad]+br),'bodydk',[thr((s*x,y,z+.1),(0,0,-1),.3,1.45)])
    x,y,z=REAR[0],REAR[1],TABZ;tabs=[ccut(bx(X(s,x-1.8,x+1.8),(y-1.6,7.0),(z,z+.25)),[rod((s*x,y,z-1),(s*x,y,z+1),.42,24)]) for s in(1,-1)]
    out('subframe',union([bx((-36,36),(6.8,14.0),(-60.4,-53.6))]+tabs),'bodydk')
    out('radiator_support',bx((-34,34),(-29,-22),(-64.5,-61)),'bodydk')
    tb=[ccut(bx((x-1.85,x+1.85),(y-1.55,y+1.55),(PANELZ-PTAB,PANELZ)),[rod((x,y,-70),(x,y,-40),.42,24)]) for x,y in PANEL]
    out('front_bumper_cover',union(tb+[bx((-30,30),(PANEL[0][1]-2.4,PANEL[0][1]-1.5),(PANELZ-1.2,PANELZ))]),'red')
    return O
def build():
    mat('tray_pp',(66,68,71),.5,0,'cast',.10,uvs=.35)
    mat('tray_zinc',(196,198,194),.36,.9,'cast',.10,uvs=.6)
    mat('tray_nut',(62,62,66),.34,.8,'cast',.10,uvs=.6)
    R=reg_outline();assert R.geom_type=='Polygon',R.geom_type
    ld,lp=cut_line(1),cut_line(-1);c,od=halves(R,ld);c,op=halves(c,lp)
    O={}
    def add(o,p,late):
        o=origin(o,p);o.data.name=o.name;o['late']=late;o['sys']='undertray';
        if o.name.startswith(('tray_cover','tray_off','tray_trap_door')):o['alone']='sheet'
        O[o.name]=o;return o
    n_=lambda x,y,z:(x,y,z)
    add(sheet('tray_cover',c,'tray_pp'),(0,FRONT[1][1],LIP),3)
    for nm,g,s in(('tray_offcut_d',od,1),('tray_offcut_p',op,-1)):
        q=g.representative_point();add(sheet(nm,g,'tray_pp'),S(np.array([q.x]),np.array([q.y]))[0],4)
    pl=[]
    for l,s in((ld,1),(lp,-1)):
        k=l.intersection(R.buffer(-.06));k=max(getattr(k,'geoms',[k]),key=lambda q:q.length);m=k.interpolate(.5,normalized=True);a=np.array(k.interpolate(.49,normalized=True).coords[0]);b=np.array(k.interpolate(.51,normalized=True).coords[0]);t=b-a;nn=np.array((-t[1],t[0]));nn/=np.linalg.norm(nn);pl.append((k,1 if c.contains(Point(m.x+nn[0]*.4,m.y+nn[1]*.4)) else -1))
    add(paint_line('tray_cut_lines',pl,'markw'),S(np.array([pl[0][0].interpolate(.5,normalized=True).x]),np.array([pl[0][0].interpolate(.5,normalized=True).y]))[0],5)
    zfl=float(zf(np.array(TRAP[1])));add(sheet('tray_trap_door',door_outline(),'tray_pp','door'),(*TRAP,zfl-STEP_-T/2),5)
    tz=zfl-STEP_-T/2;add(join('tray_trap_bolt',screw((*TRAP,tz),1.30)),(*TRAP,tz),6)
    nz=zfl+T/2;add(join('tray_trap_nut',[fnut((*TRAP,nz),d=(0,0,1),fr=.80)]),(*TRAP,nz),2)
    def many(nm,ps,late,**k):
        q=[]
        for p in ps:q+=screw(p,**k)
        add(join(nm,q),V(ps[0]) if len(ps)<3 else V(ps[1]),late)
    many('tray_bolts_front',[(x,y,LIP-T) for x,y in FRONT],6,L=1.35)
    many('tray_panel_bolts',[(x,y,PANELZ-PTAB) for x,y in PANEL],6,L=1.35)
    for k,s in(('d',1),('p',-1)):many('tray_bolts_side_'+k,[(s*x,y,z-T) for x,y,z in(SIDE2,SIDE1)],6)
    many('tray_bolts_rear',[(s*REAR[0],REAR[1],SEATT-T) for s in(1,-1)],6,L=.68)  # short: they end inside the weld nuts
    C=lambda s,d=0:(s*CORNER[0],CORNER[1],CORNER[2]-d)
    add(join('tray_nuts_corner',[fnut(C(s,T)) for s in(1,-1)]),C(1,T),6)
    add(air_guide(),(0,FRONT[1][1],LIP),2)
    q=[]
    for s in(1,-1):q+=weldnut(V((s*REAR[0],REAR[1],TABZ)),TABZ-SEATT)
    add(join('tray_rear_nuts',q),(REAR[0],REAR[1],TABZ),1)
    return O,(R,c,od,op,ld,lp)
def joints_():
    J={}
    def j(i,a,b,ty,at_,d,size,src,by,**k):J[i]=dict(a=a,b=b,type=ty,on='',at=[round(float(q),3) for q in at_],dir=list(d),size=size,src=src,by=by,**k)
    up,dn=(0,0,1),(0,0,-1);ring_=lambda r:[[round(r*math.cos(a),2),round(r*math.sin(a),2),0] for a in np.arange(6)*math.pi/3]
    ph='photo: bolt holes solved from two photos of the genuine tray, moved onto the mounting points of the new body (outline.py)';hole=lambda r:dict(pads=ring_(r),bolts=[[0,0,0]],bolt=.6)
    for k,s,r in(('d',1,'frame_rail_left'),('p',-1,'frame_rail_right')):
        at=lambda q,d=0:(s*q[0],q[1],q[2]-d);B='tray_bolts_side_'+k
        j(f'{r}.tray_cover.corner',r,'tray_cover','face',at(CORNER),dn,1.9,ph,['tray_nuts_corner'],**hole(.8))
        j(f'{r}.tray_nuts_corner',r,'tray_nuts_corner','thread',at(CORNER,T),dn,.6,ph,'itself')
        j(f'{r}.tray_cover.side_front',r,'tray_cover','face',at(SIDE2),dn,1.9,ph,[B],**hole(.8))
        j(f'{r}.tray_cover.side_rear',r,'tray_cover','face',at(SIDE1),dn,1.9,ph,[B],**hole(.8))
        j(f'{r}.{B}.1',r,B,'thread',at(SIDE2),dn,.6,ph,'itself');j(f'{r}.{B}.2',r,B,'thread',at(SIDE1),dn,.6,ph,'itself')
        j(f'subframe.tray_rear_nuts.{k}','subframe','tray_rear_nuts','weld',(s*REAR[0],REAR[1],TABZ),dn,2.3,'photo: height from the crossmember tab','weld',open=False)
        j(f'subframe.tray.{k}','tray_rear_nuts','tray_cover','face',(s*REAR[0],REAR[1],SEATT),dn,1.4,ph,['tray_bolts_rear'],**hole(.6))
        j(f'tray_rear_nuts.tray_bolts_rear.{k}','tray_rear_nuts','tray_bolts_rear','thread',(s*REAR[0],REAR[1],SEATT),dn,.6,ph,'itself')
    for nm,ps in(('front',[(x,y,LIP-T) for x,y in FRONT]),('rear',[(s*REAR[0],REAR[1],SEATT-T) for s in(1,-1)]),('side_d',[(x,y,z-T) for x,y,z in(SIDE2,SIDE1)]),('side_p',[(-x,y,z-T) for x,y,z in(SIDE2,SIDE1)])):
        for i,q in enumerate(ps):j(f'tray_cover.tray_bolts_{nm}.{i+1}','tray_cover','tray_bolts_'+nm,'face',q,dn,1.9,ph,'rests',open=False)
    for k,s,r in(('d',1,'frame_rail_left'),('p',-1,'frame_rail_right')):
        j(f'tray_cover.tray_nuts_corner.{k}','tray_cover','tray_nuts_corner','face',(s*CORNER[0],CORNER[1],CORNER[2]-T),dn,1.7,ph,'rests',open=False)
        j(f'{r}.tray_offcut_{k}',r,f'tray_offcut_{k}','rest',(s*(CORNER[0]-1.25),CORNER[1]+.9,CORNER[2]),dn,.5,'estimate','rests',open=False)
    for i,(x,y) in enumerate(FRONT):
        j(f'tray_air_guide.tray_cover.{i+1}','tray_air_guide','tray_cover','face',(x,y,LIP),dn,1.9,ph,['tray_bolts_front'],**hole(.8))
        j(f'tray_air_guide.tray_bolts_front.{i+1}','tray_air_guide','tray_bolts_front','thread',(x,y,LIP),dn,.6,ph,'itself')
    pp='photo: tabs of the bumper lip, fitted tray from below'
    for i,(x,y) in enumerate(PANEL):
        j(f'front_bumper_cover.tray_air_guide.{i+1}','front_bumper_cover','tray_air_guide','face',(x,y,PANELZ),up,1.9,pp,['tray_panel_bolts'],**hole(.8))
        j(f'front_bumper_cover.tray_panel_bolts.{i+1}','front_bumper_cover','tray_panel_bolts','face',(x,y,PANELZ-PTAB),dn,1.9,pp,'rests',open=False)
        j(f'tray_air_guide.tray_panel_bolts.{i+1}','tray_air_guide','tray_panel_bolts','thread',(x,y,PANELZ),dn,.6,pp,'itself')
    z=ZF;zs=z-STEP_
    j('tray_cover.tray_trap_door.bolt','tray_cover','tray_trap_door','face',(*TRAP,z-T/2),dn,1.4,'photo',['tray_trap_bolt'],open=False)
    j('tray_cover.tray_trap_door.hooks','tray_cover','tray_trap_door','rest',((D0[0]+D0[1])/2,D0[2]-.7,z+T/2),up,[D0[1]-D0[0]-4.4,1.4],'estimate','rests',pads=[[s*(D0[1]-D0[0]-6.8)/2,0,0] for s in(-1,1)])
    j('tray_trap_nut.tray_trap_bolt','tray_trap_nut','tray_trap_bolt','thread',(*TRAP,z+T/2),dn,.6,'photo','itself')
    j('tray_cover.tray_trap_nut','tray_cover','tray_trap_nut','face',(*TRAP,z+T/2),up,1.5,'photo','weld',open=False)
    j('tray_trap_door.tray_trap_bolt','tray_trap_door','tray_trap_bolt','face',(*TRAP,zs-T/2),dn,1.9,'photo','rests',open=False)
    n='same sheet as the tray before the opening is cut'
    for k,s in(('d',1),('p',-1)):
        l=cut_line(s).interpolate(.5,normalized=True);q=S(np.array([l.x]),np.array([l.y]))[0];j(f'tray_cover.tray_offcut_{k}','tray_cover',f'tray_offcut_{k}','rest',q,up,[1,9],'photo: '+n,'itself',open=False);j(f'tray_cover.tray_cut_lines.{k}','tray_cover','tray_cut_lines','rest',q,(s,0,0),[9,1],'photo: painted line, '+n,'itself',open=False)
    return J
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection;had=set(bpy.data.objects)
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials});materials()
    for im in bpy.data.images:                                                              # solids.blend may have been saved from another folder
        q=H+'/tex/'+os.path.basename(im.filepath)
        if os.path.exists(q) and im.users and im.name.split('.')[0] in('cast','cast.png'):im.filepath=q;im.reload();im.packed_file or im.pack()
    O,_=build();mine=set(O.values());bpy.data.libraries.write(WORK+'/x_undertray.blend',mine,fake_user=True,compress=True)
    rs=rails_standin();bpy.data.libraries.write(WORK+'/x_rails_standin.blend',set(rs),fake_user=True,compress=True)
    json.dump(joints_(),open(WORK+'/x_undertray_anchors.json','w'),indent=1)
    extra=[o.name for o in bpy.data.objects if o not in had and o not in mine and o not in rs]
    for n,o in O.items():print(f'{n:20s} {len(o.data.polygons):6d} faces',[round(x,2) for x in o.location])
    print('LEFT OVER',extra)
