"""Factory scissor jack, its crank handle, the wing bolt and bracket that hold it in the trunk, and the lug wrench.
Run: python3 jobs/spare/model/x_spare_tools.py   (from model-src; opens work/solids.blend for the materials only)
Writes work/x_spare_tools.blend and jobs/spare/model/poses.json, after checking the poses on the finished parts.
World cm, x driver's side, y rearward, z up. The car stays, ground and jack base go down by LIFT.

The jack is drawn once in its own frame: X along the screw (+X = the eye for the handle), Y across, Z up, 0 in the middle
between the two trunnions at the height of the screw. Seen from the end with the eye a right-hand thread: clockwise raises."""
import os,sys;sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__));SRC=os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0]=[SRC+'/model',SRC+'/jobs/jacking/model']
import json
# ================================================================== PLACES: change them here, everything follows
GROUND=-74.5                              # car on its wheels
LIFT=11.0                                 # so much lower is the ground when the car is up
LOW=1.5                                   # saddle this much under the seam: the jack slides in and out
SEAM=(70.3,-61.0);SILL_Y=dict(front=95.0,rear=193.9)          # lower edge of the sill's seam: x, z; middle between the notches
WHEEL=dict(front=(70.75,17.7,-45.3),rear=(72.0,244.2,-45.3))  # wheel centers
NUT=(6.35,3.5355,3.5355)                  # from the wheel center: where the wrench's mouth stands on the upper rear lug nut (hexagon from 6.07 to 7.78, corners along y)
STOW=(-29.35,288.95,-30.45);STOW_X=(-2.2,28.1,-6.0)           # jack in the trunk: its middle, direction of the screw. It lies on its side, saddle towards the spare (scan)
FLOOR=((262,-33),(272,-36),(282,-37),(290,-39),(300,-40),(308,-40.3))                  # trunk floor beside the spare: y, z
HAND=((-29.5,269.2,-30.2),(-27.3,266.7,-29.4),(-19.4,292.6,-25.35),(-33.3,299.1,-29.95),(-32.6,305.2,-29.4))      # stowed handle, middle of the rod: tip of the hook, corner of the hook, two bends, end of the grip (scan; last point estimate)
WRENCH=(58.0,296.0,-32.9)                 # stowed lug wrench: middle, floor surface (estimate)
SPARE=(2.6,288.6,-29.9);SPARE_AX=(.009,.129,.992);HEAD=.55;HEAD_AT=17;GRIP=1.1         # spare: middle, axis; top of the hold-down bolt's head above it (x_spare_wheel.py), degrees from x to a corner of its hexagon; how far the socket reaches over the head
# ------------------------------------------------------------------ sizes of the jack
HALF=14.1                                 # closed: middle to trunnion
PV=1.4;PZ=1.55                            # gear pivots: from the middle, from the screw when closed
FOOT=2.35;SLOT=2.15                       # sole under the lower pivots; bottom of the saddle's slot over the upper pivots
SX=1.2                                    # the slot sits this far towards the eye
RR=.47;BR=.97                             # handle: radius of the rod, of the bend in its hook
PITCH=.48                                 # thread of the screw (estimate, coarser than the real one)
EYE=2.45                                  # middle of the screw's eye from its trunnion
# ==================================================================
from math import sin,cos,asin,degrees,radians,pi,hypot,sqrt
ARM=hypot(HALF-PV,PZ)
def angle(h):
    """angle of the arms when the slot's bottom is h above the ground"""
    return asin((h-FOOT-SLOT)/2/ARM)
H0=SEAM[1]-GROUND
ANG=dict(closed=asin(PZ/ARM),low=angle(H0-LOW),home=angle(H0),up=angle(H0+LIFT))
def spots(k):
    """jack frame, height above the ground: pivots, trunnions, slot"""
    a=ANG[k];s=ARM*sin(a);c=PV+ARM*cos(a)
    return dict(lower_a=(-PV,FOOT),lower_b=(PV,FOOT),upper_a=(-PV,FOOT+2*s),upper_b=(PV,FOOT+2*s),nut_a=(-c,FOOT+s),nut_b=(c,FOOT+s),saddle=(SX,FOOT+2*s+SLOT),base=(0,0))
from base import *
import csg,manifold3d as m3
from csg import M,rod,union,paint,rev,hull,ball,pipe
import x_jacking as J                     # its drawing helpers; they expect these names
for n_ in('np','math','lib','csg','m3','M','rev','pipe','bpy','bmesh'):setattr(J,n_,globals()[n_])
from x_jacking import fil,ccw,circ,oval,off,plate,fr,rbox,cyl,split_
K,Z_,S_,G_='sp_black','sp_plated','sp_steel','sp_wrench'
def mats():
    mat(K,(27,27,29),.42,.15,'cast',.12,uvs=.4,coat=.2);mat(Z_,(176,172,160),.38,.9,'cast',.10,uvs=.6);mat(S_,(150,150,150),.34,.95);mat(G_,(74,75,78),.46,.7,'cast',.12,uvs=.5)
ccut=lambda g,c:g-union(c)
both=lambda g:union([g,g.mirror((0,1,0))])
def flat(p,y,t,bev=.05,holes=()):
    """outline (X, Z) as a sheet from y to y+t"""
    return fr(plate(p,t,bev,holes),(0,y+t,0),(1,0,0),(0,0,1))
# sheets from outside to inside: base and saddle, lower arms, upper arms
T=.22;YB=2.50;YL=2.24;YU=1.98
# ================================================================== arms: u from the gear pivot to the trunnion, v towards the web (away from the screw)
def gear(r0,r1,n,phase,lo,hi):
    """toothed sector, angles in degrees; one tooth stands at phase"""
    p=[];s=360/n;k=int(np.ceil((lo-phase)/s))
    while phase+k*s<=hi:
        c=phase+k*s;p+=[(r0,c-10.2),(r1-.17,c-5.0),(r1,c-3.0),(r1,c+3.0),(r1-.17,c+5.0),(r0,c+10.2)];k+=1
    return [(r*cos(radians(a)),r*sin(radians(a))) for r,a in p]
def arm(low,phase):
    y=YL if low else YU;w=y+T;L=ARM;RT=1.3
    # cheek: teeth, inner edge, eye round the trunnion, outer edge, back round the pivot
    t=gear(1.13,1.62,12,phase+180+degrees(ANG['closed']),146,268)
    eye=[(L+RT*cos(a),RT*sin(a)) for a in np.linspace(-2.2,2.35,17)]
    back=[(1.2*cos(a),1.2*sin(a)) for a in np.linspace(.9,2.45,7)]
    o=ccw(t+[(1.6,-.95),(2.4,-.66),(3.0,-.6),(9.6,-.6),(10.6,-.7)]+eye+[(L-2.3,.95),(2.2,.95)]+back)
    G=[flat(o,y,T,.04,[circ((0,0),.44,16),circ((L,0),.57,18)])]
    # web with rounded corners, cut out in an arc at both ends
    s=fil([(w,-.1),(w,1.22,.36),(-w,1.22,.36),(-w,-.1),(-w+T,-.1),(-w+T,1.22-T,.16),(w-T,1.22-T,.16),(w-T,-.1)],3)
    ch=plate(s,L-3.6,.02).transform(np.array([[0,0,1,1.7],[1,0,0,0],[0,1,0,0]],float))
    ch=ccut(ch,[rod((1.4,0,.2),(1.4,0,3),1.75,24),rod((L-1.5,0,.2),(L-1.5,0,3),1.75,24)])
    ch=ch-plate(oval((4.6,0),(L-4.8,0),.62,6),.3,.001).translate((0,0,1.12));ch=ch+plate(oval((4.6,0),(L-4.8,0),.72,6),.12,.03).translate((0,0,.93))                 # pressed bead along the web
    G=[both(g) for g in G]+[ch]
    # folded lip on the free edge: outwards on the lower arm, inwards on the upper one
    lp=[(3.3,0),(3.9,.36 if low else .3),(9.0,.36 if low else .3),(9.6,0),(9.6,-.12),(3.3,-.12)]
    q=plate(ccw(lp),.17,.03)
    q=fr(q,(0,w-.05,-.6),(1,0,0),(0,1,0)) if low else fr(q,(0,y+.05,-.6+.17),(1,0,0),(0,-1,0))
    G.append(both(q))
    if low:G.append(both(rib(3.2,L-3.0,.2,.27,w)))
    return paint(union(G),K)
def rib(a,b,v,r,w):
    """pressed bead on the outside of a cheek"""
    return M.batch_hull([M.sphere(1,12).scale((r,.13,r)).translate((x,w-.01,v)) for x in(a,b)])
def put(g,k,a):
    """arm k at angle a, pivot at 0"""
    s=-1 if k[-1]=='a' else 1;z=1 if k[:5]=='lower' else -1;c,n=cos(a),sin(a)
    return g.transform(np.array([[s*c,0,s*n,0],[0,1,0,0],[z*n,0,-z*c,0]],float))
# ================================================================== the other parts, each round its own origin
def pins(z):
    """two pivot pins with riveted heads"""
    g=[]
    for s in(1,-1):
        h=[(0,0),(.74,0),(.76,.07),(.66,.17),(.42,.2),(.36,.14),(0,.13)];w=YB+T
        g+=[rod((s*PV,-w-.02,z),(s*PV,w+.02,z),.40,14),rev(h,(s*PV,w-.01,z),(0,1,0),16),rev(h,(s*PV,-w+.01,z),(0,-1,0),16)]
    return g
def base_():
    """origin: middle of the sole"""
    e=6.0;m=2.95;w=4.4;o=fil([(-e,-w,.7),(-3.6,-w+.25,1.2),(-1.9,-m,1.2),(1.9,-m,1.2),(3.6,-w+.25,1.2),(e,-w,.7),(e,w,.7),(3.6,w-.25,1.2),(1.9,m,1.2),(-1.9,m,1.2),(-3.6,w-.25,1.2),(-e,w,.7)],3)
    G=[plate(o,.24,.07,[circ((0,0),.7,16),circ((-4.4,0),.45,12),circ((4.4,0),.45,12)])]
    c=fil([(-5.6,.1,.1),(5.6,.1,.1),(5.6,.75,.35),(2.65,3.0,.9),(2.35,3.7,.7),(-2.35,3.7,.7),(-2.65,3.0,.9),(-5.6,.75,.35)],3)
    G+=[both(flat(c,YB,T,.05,[circ((0,1.55),.36,12)]))]
    r=.26;f=fil([(YB+T-.05,.2),(YB+T+r,.2),(YB+T+.07,.27),(YB+T,.2+r),(YB+T-.05,.2+r)],1)
    G+=[both(union([fr(plate(ccw(f),11.1,.02),(-5.55,0,0),(0,1,0),(0,0,1)),fr(plate(ccw([(2*YB+T-a,b) for a,b in f]),11.1,.02),(-5.55,0,0),(0,1,0),(0,0,1))]))]        # bend between sole and cheeks
    for s in(1,-1):                                                                      # ends of the sole turned up, a rib from there to the middle
        G+=[rbox((s*e-.24 if s>0 else -e,-3.6,.05),(e if s>0 else -e+.24,3.6,.62),.07,1)]
    G+=[both(M.batch_hull([M.sphere(1,10).scale((.3,.3,.16)).translate((x,3.55,.22)) for x in(s*3.9,s*5.3)])) for s in(1,-1)]
    return union([paint(union(G),K),paint(union(pins(FOOT)),Z_)])
def saddle_():
    """origin: bottom of the slot, middle of its width"""
    a,b=-2.45-SX,3.15-SX;top=1.5;h=.575;pz=-SLOT
    o=fil([(a,pz-.7,.7),(a+.9,pz-1.0,.8),(b-1.1,pz-1.0,.8),(b,pz-.4,.8),(b,top,.3),(h+.2,top,.08),(h,top-.25,.08),(h,0,.35),(-h,0,.35),(-h,top-.25,.08),(-h-.2,top,.08),(a+.15,top,.3)],3)
    G=[both(flat(o,YB,T,.05,[oval((-SX+.05,pz+.35),(-SX+.05,pz+1.35),.23,5)]))]
    w=YB+T
    for lo,hi in((a+.17,-h-.02),(h+.02,b-.02)):                                          # upper face, folded over between the cheeks, with ribs that grip
        G+=[rbox((lo,-w+.05,top-T),(hi,w-.05,top),.05,1)]
        G+=[rbox((lo+.12,y-.13,top-.1),(hi-.12,y+.13,top+.09),.05,1) for y in(-1.5,-.5,.5,1.5)]
    G+=[rbox((a+.02,-w+.05,-.55),(a+.02+T,w-.05,top-.05),.05,1),rbox((b-T,-w+.05,-.9),(b,w-.05,top-.05),.05,1)]                                               # end walls
    p=[g.translate((-SX,0,0)) for g in pins(pz)]
    p+=[(cyl((s*PV-SX,q*(YU+T+.02),pz),(s*PV-SX,q*(YB+.02),pz),.68,.04,16)) for s in(1,-1) for q in(1,-1)]
    return union([paint(union(G),K),paint(union(p),Z_)])
def trunnion(nut):
    """origin: crossing of screw and pin"""
    G=[cyl((0,-1.9,0),(0,1.9,0),.92,.08,22),rod((0,-2.6,0),(0,2.6,0),.54,16)]
    hd=[(0,0),(1.02,0),(1.06,.08),(1.0,.2),(.8,.25),(.66,.12),(0,.1)]
    G+=[rev(hd,(0,s*2.49,0),(0,s,0),24) for s in(1,-1)]
    if nut:G+=[cyl((-1.25,0,0),(1.0,0,0),.86,.1,6)]
    else:G+=[cyl((-.93,0,0),(.93,0,0),.84,.05,20)]
    return ccut(paint(union(G),K if not nut else Z_),[paint(rod((-3,0,0),(3,0,0),.58,16),'bore')])
def helix(x0,x1,r,rt,p,n=12):
    """right-hand thread along X, one closed solid"""
    N=int(round((x1-x0)/p*n));v=[];f=[];c=lambda i:2*i;q=lambda i:2*i+1
    for i in range(N+n+1):
        a=2*pi*i/n;x=x0+p*(i/n-.5)                                                        # turning from Y to Z while going +X: right-hand
        v+=[(x,r*cos(a),r*sin(a)),(x+p/2,rt*cos(a),rt*sin(a))]
    e=N+n
    for i in range(e):f+=[(c(i),q(i),q(i+1)),(c(i),q(i+1),c(i+1))]
    for i in range(N):f+=[(q(i),c(i+n),c(i+n+1)),(q(i),c(i+n+1),q(i+1))]
    A=len(v);v+=[(x0-.1,0,0),(x1+p+.1,0,0)];l=[c(i) for i in range(n+1)]+[q(0)]
    f+=[(A,a,b) for a,b in zip(l,l[1:]+l[:1])]
    l=[q(e-n+i) for i in range(n+1)]+[c(e)];f+=[(A+1,b,a) for a,b in zip(l,l[1:]+l[:1])]
    g=J.mesh(v,f);return g.trim_by_plane((1,0,0),x0).trim_by_plane((-1,0,0),-x1)
def screw_():
    """origin: middle of the trunnion at the eye"""
    a=-2*HALF-1.6;b=-15.5
    G=[helix(a+.25,b,.55,.42,PITCH),cyl((a,0,0),(a+.6,0,0),.42,.1,14),rod((b-.1,0,0),(1.4,0,0),.47,14)]
    G+=[cyl((.96,0,0),(1.18,0,0),.98,.04,22),cyl((-1.22,0,0),(-.96,0,0),.78,.04,16),cyl((-1.09,-.92,0),(-1.09,.92,0),.13,.03,8)]          # thrust washer, collar with pin
    G+=[rev([(0,1.17),(.62,1.17),(.62,1.3),(.42,1.62),(0,1.62)],(0,0,0),(1,0,0),14)]
    s=[(1.05+.27*cos(t),.27*sin(t)) for t in np.arange(8)*2*pi/8];G+=[csg.cs(s).revolve(20).translate((EYE,0,0))]
    return paint(union(G),Z_)
# ------------------------------------------------------------------ handle: one bent rod in a plane. o = out of the hook, h = across; the rod's middle passes through 0 along h
def hand2d():
    """corner points in the plane, from the scan"""
    p=[np.array(q,float) for q in HAND];A,B,C,D=p[1:];s=(B-A)/np.linalg.norm(B-A);t=(C-B)-s*((C-B)@s);t/=np.linalg.norm(t)
    q=[((x-A)@s,(x-A)@t) for x in p];q[1]=(0,0)
    tl=hypot(*q[0]);S=np.array((sqrt(3)/2,.5));N=np.array((.5,-sqrt(3)/2))                # shaft 30 degrees over o, bends towards -h
    V0=np.array((-BR,0.));f=lambda e:V0+S*e[0]+N*e[1]
    return [V0+tl*np.array((sqrt(3)/2,-.5)),V0,f(q[2]),f(q[3]),f(q[4])],(A,s,t,V0,S,N)
def bent(pts,rad,step=16):
    """polyline with round corners"""
    o=[np.array(pts[0],float)]
    for a,b,c,r in zip(pts,pts[1:],pts[2:],rad):
        a,b,c=(np.array(q,float) for q in(a,b,c));u=(a-b)/np.linalg.norm(a-b);w=(c-b)/np.linalg.norm(c-b);g=np.arccos(u@w)/2;d=r/np.tan(g);m=b+(u+w)/np.linalg.norm(u+w)*r/np.sin(g)
        n=max(2,int(round(degrees(pi-2*g)/step)));e1=b+u*d-m;e2=b+w*d-m;th=pi-2*g
        o+=[m+(e1*sin(th*(1-i/n))+e2*sin(th*i/n))/sin(th) for i in range(n+1)]
    return np.array(o+[np.array(pts[-1],float)])
def handle_():
    """origin: where the rod goes through the eye. In use: o = x, h = z"""
    p,_=hand2d();q=bent(p,(BR,1.7,1.5),15);q=np.c_[q[:,0],np.zeros(len(q)),q[:,1]]
    d0=q[0]-q[1];d1=q[-1]-q[-2];d0/=np.linalg.norm(d0);d1/=np.linalg.norm(d1)
    q=np.vstack([q[:1],q[:1]-d0*.12,q[1:-1],q[-1:]-d1*.12,q[-1:]]);n=len(q)
    return paint(pipe(q,lambda u:RR*(.74 if u in(0,1) else 1),12,raw=True),Z_)
# ------------------------------------------------------------------ lug wrench: origin = mouth of the socket, socket along X to the outside, bar forward (-Y) and 10 degrees out
WA=radians(100);WS,WL=9.3,20.5;WR=.75
def wrench_():
    s=np.array((1.,0,0));b=np.array((sin(radians(10)),-cos(radians(10)),0));E=s*WS;p=bent([s*2.6,E,E+b*WL],(2.0,),14)
    d=b;G=[pipe(p,WR,14,raw=True)]
    # end: flattened to a blade for the center caps
    tip=E+b*WL;G[0]=union([G[0],M.batch_hull([rod(tip-d*.2,tip-d*.1,WR,14),fr(plate(lib.rrect(.22,1.9,.09,1),.05,.01),tip+d*3.0,np.cross(d,(0,0,1)),(0,0,1))])])
    so=rev([(0,0),(1.38,0),(1.48,.1),(1.48,2.6),(1.36,2.85),(.95,3.5),(.75,3.75),(0,3.75)],(0,0,0),(1,0,0),28)
    hx=lambda r:[(r*cos(radians(60*i)),r*sin(radians(60*i))) for i in range(6)]          # corners along Y, 21.4 mm across the flats
    cu=[fr(plate(hx(1.236),2.6,.001),(-.05,0,0),(0,1,0),(0,0,1)),rod((-.01,0,0),(.13,0,0),1.36,24,1.2)]
    return union([paint(ccut(G[0],[rod((0,0,0),(2.7,0,0),1.2,12)]),G_),ccut(paint(so,G_),cu)])
# ------------------------------------------------------------------ wing bolt and bracket, in the jack's frame (jack on its side: Y is up)
BX=SX;BZ=PZ+SLOT+.45;YS=-(YB+T)-.03                                                      # bolt lies on the bottom of the slot; upper face of the bracket
def wing_():
    """origin: under its collar"""
    up=(0,1,0);y0=YB+T;L=y0-YS+.25+1.55
    G=[csg.thread((0,-L,0),(0,-L+2.9,0),.4,.24,Z_,12),rod((0,-L+2.8,0),(0,.05,0),.37,12)]
    G+=[rev([(0,0),(1.05,0),(1.1,.06),(1.1,.16),(1.0,.22),(.72,.26),(.66,.9),(.58,1.2),(.4,1.32),(0,1.34)],(0,0,0),up,22)]
    wg=fil([(.35,.35,.1),(.75,.4,.2),(1.5,.85,.6),(2.25,1.75,.45),(2.0,2.4,.42),(1.45,2.35,.4),(.95,1.45,.7),(.35,1.15,.1)],4)
    w=fr(plate(wg,.36,.12,seg=2),(0,0,-.18),(1,0,0),(0,1,0));G+=[w,w.mirror((1,0,0))]
    return paint(union(G),Z_)
def frame_stow():
    X=np.array(STOW_X,float);X/=np.linalg.norm(X);Z=np.array((-X[1],X[0],0))*-1;Z/=np.linalg.norm(Z);return np.c_[X,np.cross(Z,X),Z]
def bracket_():
    """jack frame with the bolt at 0; hat-shaped strap on the sloped floor"""
    from shapely.geometry import LineString
    R=frame_stow();C=np.array(STOW,float);t=.25;z0=2.5-BZ;z1=5.1-BZ;zm=(z0+z1)/2+BZ
    fy,fz=zip(*FLOOR);A=R[1:,:2]
    def at(y,h):                                                                          # point at car y, h over the floor -> frame of the bolt
        q=np.array((y,np.interp(y,fy,fz)+h))-C[1:]-R[1:,2]*zm;X,Y=np.linalg.solve(A,q);return (X-BX,Y)
    ym=(C+R@np.array((BX,YS-5,zm)))[1];c=.08+t/2;s=YS-t/2
    u=[at(ym-4.9,c),at(ym-3.1,c),(-1.95,s),(1.95,s),at(ym+3.3,c),at(ym+5.1,c)]
    p=bent([np.array(q) for q in u],(.5,.55,.55,.5),22);o=np.array(LineString(p).buffer(t/2,cap_style=2,join_style=2).exterior.coords)[:-1]
    g=fr(plate(ccw(o),z1-z0,.05),(0,0,z0),(1,0,0),(0,1,0))
    G=[g]
    for i,j in((1,2),(4,3)):                                                             # stiffening bead down each leg
        a,b=np.array(u[i]),np.array(u[j]);d=(b-a)/np.linalg.norm(b-a);n=np.array((-d[1],d[0]))*(1 if i==1 else -1);q=lambda e:a+d*e+n*(t/2-.02);L_=np.linalg.norm(b-a)
        G.append(M.batch_hull([M.sphere(1,10).scale((.17,.17,.34)).translate((*q(e),(z0+z1)/2)) for e in(.9,L_-1.0)]))
    for i,j in((0,1),(5,4)):                                                             # spot welds
        a,b=np.array(u[i]),np.array(u[j]);m=(a*.6+b*.4);d=(b-a)/np.linalg.norm(b-a);n=np.array((-d[1],d[0]));n*=np.sign(n[1])
        G+=[rev([(0,0),(.34,0),(.3,.05),(.18,.03),(0,.02)],(*(m+n*(t/2-.01)),z),(*n,0),12) for z in(z0+.75,z1-.75)]
    n0=YS-t+.02;nu=rev([(0,0),(.88,0),(.88,.12),(.82,.18),(0,.18)],(0,n0,0),(0,-1,0),18)
    hx=rod((0,n0-.1,0),(0,n0-.95,0),.8,6)
    return ccut(union([paint(union(G),K),paint(union([nu,hx]),Z_)]),[paint(rod((0,YS-3,0),(0,YS+1,0),.42,14),'bore')])
# ================================================================== build
PARTS=('base','lower_a','lower_b','upper_a','upper_b','saddle','nut_a','nut_b','screw')
def solids():
    """every part of the jack round its own origin; the arms lie along u"""
    lo=[arm(True,p) for p in(15,0)];up=[arm(False,p) for p in(15,0)]
    return dict(base=base_(),lower_a=lo[0],lower_b=lo[1],upper_a=up[0],upper_b=up[1],saddle=saddle_(),nut_a=trunnion(True),nut_b=trunnion(False),screw=screw_())
def posed(S,k):
    """parts turned for pose k, and where their origins are (jack frame, z from the ground)"""
    a=ANG[k];s=spots(k);s['screw']=s['nut_b'];return {n:(put(g,n,a) if 'er_' in n else g) for n,g in S.items()},{n:np.array((s[n][0],0,s[n][1])) for n in S}
def poses():
    """app units: rotate about pivot (home place) by deg, right-handed about axis, then add move"""
    app=lambda p:[round(float(p[0])/10,5)+0.,round(float(p[2])/10,5)+0.,round(-float(p[1])/10,5)+0.];r={}
    for side,y in SILL_Y.items():
        P=r[side]={};h=spots('home');h['screw']=h['nut_b'];h['handle']=(h['nut_b'][0]+EYE+.28,h['nut_b'][1]);O=np.array((SEAM[0]-SX,y,GROUND))
        for k in('home','low','up'):
            q=spots(k);q['screw']=q['nut_b'];q['handle']=(q['nut_b'][0]+EYE+.28,q['nut_b'][1]);g=np.array((0,0,-LIFT if k=='up' else 0));d=degrees(ANG[k]-ANG['home']);P[k]=[]
            for n in(*PARTS,'handle'):
                s={'lower_a':1,'lower_b':-1,'upper_a':-1,'upper_b':1}.get(n,0);a=np.array((h[n][0],0,h[n][1]));b=np.array((q[n][0],0,q[n][1]))
                P[k].append(dict(parts=[f'sill_jack_{side}_{n}'],pivot=app(O+a),axis=[0,0,-1],deg=round(s*d,4)+0.,move=app(b-a+g)))
    tr=lambda a,b:round((spots(a)['nut_a'][0]-spots(b)['nut_a'][0])*-2/PITCH,1)
    return dict(_note='App units [x/10, z/10, -y/10] of car cm. From the home place: turn about pivot by deg (right-handed about axis), then add move. Driver\'s side; mirror it for the parts with _r. home = car on its wheels, saddle at the seam; low = slides in and out; up = ground and base LIFT lower.',
        lift_cm=LIFT,arm_angle={k:round(degrees(v),3) for k,v in ANG.items()},ground_move=dict(home=[0,0,0],low=[0,0,0],up=[0,-LIFT/10,0]),
        crank=dict(note='Turning the screw: axis x through the pivot of the screw, clockwise seen from outside raises.',turns_low_to_home=abs(tr('low','home')),turns_home_to_up=abs(tr('home','up'))),**r)
def verify(S,P):
    """applies poses.json to the finished parts: arms stay pinned, saddle stays at the seam, sole flat on the ground, nothing cuts into its neighbour"""
    ca=lambda p:np.array((p[0]*10,-p[2]*10,p[1]*10));g0,o0=posed(S,'home');g0['handle']=S_HAND;bad=0
    o0['handle']=o0['nut_b']+np.array((EYE+.28,0,0));O=np.array((SEAM[0]-SX,0,GROUND))
    for side,y in SILL_Y.items():
        for k in('home','low','up'):
            W={};X={}
            for e in P[side][k]:
                n=e['parts'][0].split('_',3)[3];ax=ca(e['axis'])/10;ax/=np.linalg.norm(ax);R=np.array(Matrix.Rotation(radians(e['deg']),3,V(ax)));pv=ca(e['pivot']);mv=ca(e['move']);o=o0[n]+O+(0,y,0)
                X[n]=(lambda R,pv,mv:lambda p:R@(np.array(p,float)-pv)+pv+mv)(R,pv,mv);t=X[n](o);W[n]=g0[n].transform(np.c_[R,t])
            h=spots('home');pt=lambda q:np.array((SEAM[0]-SX+q[0],y,GROUND+q[1]));dist=lambda a,b,q:float(np.linalg.norm(X[a](pt(h[q]))-X[b](pt(h[q]))))
            e=[dist('lower_a','nut_a','nut_a'),dist('upper_a','nut_a','nut_a'),dist('lower_b','nut_b','nut_b'),dist('upper_b','nut_b','nut_b'),dist('lower_a','base','lower_a'),dist('lower_b','base','lower_b'),dist('upper_a','saddle','upper_a'),dist('upper_b','saddle','upper_b'),dist('screw','handle','nut_b')]
            sd=X['saddle'](pt(h['saddle']));gr=GROUND-(LIFT if k=='up' else 0);bz=W['base'].bounding_box()[2]
            N=list(W);cl=[(a,b,round((W[a]^W[b]).volume(),3)) for i,a in enumerate(N) for b in N[i+1:] if (W[a]^W[b]).volume()>.002]
            print(f'{side:5s} {k:4s} pins off by {max(e):.4f}  slot at x {sd[0]:.3f} z {sd[2]:.3f}  sole {bz-gr:+.4f} over the ground  overlaps {cl}')
            bad+=max(e)>.002 or abs(sd[2]-SEAM[1]+(LOW if k=='low' else 0))>.002 or abs(bz-gr)>.002 or bool(cl)
    if bad:raise SystemExit('POSES WRONG')
def done(n,g,mt,tol=.03,edge=8.0):
    """origin at 0"""
    g=g.simplify(tol);k=len(g.decompose());o=csg.make(n,g,mt,lib.col,MATS,38);split_(o,edge);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=80;app(o);o.data.name=n
    bm=bmesh.new();bm.from_mesh(o.data);e=sum(not x.is_manifold for x in bm.edges);bm.free();print(f'{n:26s}{sum(len(p.vertices)-2 for p in o.data.polygons):6d} tri {k} piece(s)'+(f'  OPEN EDGES {e}' if e else ''));return o
def twin(o,n):q=bpy.data.objects.new(n,o.data);lib.col.objects.link(q);return q
def pose_ob(o,R,p):o.rotation_mode='XYZ';o.rotation_euler=Matrix(np.array(R).tolist()).to_euler();o.location=[float(c) for c in p]
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection;had=set(bpy.data.objects)
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials});mats()
    S=solids();S_HAND=handle_();P=poses();json.dump(P,open(HERE+'/poses.json','w'),indent=1);verify(S,json.load(open(HERE+'/poses.json')))
    # ---- in use at the sill: four sets from one
    g,o=posed(S,'home');ob={n:done('sill_jack_front_'+n,g[n],K if n not in('nut_a','screw') else Z_) for n in PARTS};ob['handle']=done('sill_jack_front_handle',S_HAND,Z_,.004,9.0);o['handle']=o['nut_b']+np.array((EYE+.28,0,0))
    for side,y in SILL_Y.items():
        for sx in(1,-1):
            for n,b in ob.items():
                nm=f'sill_jack_{side}_{n}'+('' if sx>0 else '_r');q=b if nm==b.name else twin(b,nm);p=o[n]+(SEAM[0]-SX,y,GROUND);q.location=(sx*p[0],p[1],p[2]);q.scale=(sx,1,1)
    # ---- stowed: closed jack in one piece, on its side
    g,o=posed(S,'closed');g['screw']=g['screw'].rotate((90,0,0));m=o['nut_b'][2];R=frame_stow();C=np.array(STOW,float)
    fill=[rod((x,-2.6,z),(x,2.6,z),r,10) for x,z,r in((PV,PZ,.5),(-PV,PZ,.5),(PV,-PZ,.5),(-PV,-PZ,.5),(HALF,0,.6),(-HALF,0,.6))]+[rod((x-.8,0,0),(x+.8,0,0),.62,10) for x in(HALF,-HALF)]      # one piece: no play in the joints
    pose_ob(done('spare_jack',union([g[n].translate(tuple(o[n]-(0,0,m))) for n in PARTS]+[paint(union(fill),Z_)]),K,.07,10.0),R,C)
    pose_ob(done('spare_jack_wing_bolt',wing_(),Z_),R,C+R@np.array((BX,YB+T+.01,BZ)))
    br=bracket_();pose_ob(done('spare_jack_bracket',br,K),R,C+R@np.array((BX,0,BZ)))
    _,(A,s,t,V0,Sh,N)=hand2d();F=np.c_[s,t,np.cross(s,t)]@np.linalg.inv(np.c_[(Sh[0],0,Sh[1]),(N[0],0,N[1]),np.cross((Sh[0],0,Sh[1]),(N[0],0,N[1]))])
    pose_ob(twin(ob['handle'],'spare_jack_handle'),F,A-F@np.array((V0[0],0,V0[1])))
    # ---- lug wrench: on the front and rear wheel, in the trunk, on the spare's bolt
    w=done('lug_wrench_front',wrench_(),G_,.01,12.0)
    for side,c in WHEEL.items():
        for sx in(1,-1):
            n=f'lug_wrench_{side}'+('' if sx>0 else '_r');q=w if n==w.name else twin(w,n);q.location=(sx*(c[0]+NUT[0]),c[1]+NUT[1],c[2]+NUT[2]);q.scale=(sx,1,1)
    b=np.array((sin(radians(10)),-cos(radians(10)),0));v=np.array([q.co for q in w.data.vertices])
    # lying on the floor: the bar along the car, socket at the rear, pointing to the middle of the car
    r=np.radians(180-10);R1=np.array(((cos(r),-sin(r),0),(sin(r),cos(r),0),(0,0,1)));al=asin((1.48-WR)/WL*.9);R1=np.array(Matrix.Rotation(al,3,'X'))@R1
    vv=v@R1.T;p=np.array(WRENCH)-(vv.min(0)+vv.max(0))/2;p[2]=WRENCH[2]+.03-vv[:,2].min();pose_ob(twin(w,'spare_lug_wrench'),R1,p);print('stowed wrench',(vv.min(0)+p).round(1),(vv.max(0)+p).round(1))
    a=np.array(SPARE_AX,float);a/=np.linalg.norm(a);d=np.array((1.,0,0));d-=a*(a@d);d/=np.linalg.norm(d);d=d*cos(radians(HEAD_AT))+np.cross(a,d)*sin(radians(HEAD_AT));R2=np.c_[a,-d,np.cross(a,-d)]
    pose_ob(twin(w,'spare_hold_wrench'),R2,np.array(SPARE)+a*(HEAD-GRIP))
    mine=[q for q in bpy.data.objects if q not in had]
    for q in mine:q['sys']='spare';q['alone']=q.data.name
    bpy.context.view_layer.update();bpy.data.libraries.write(WORK+'/x_spare_tools.blend',set(mine),fake_user=True,compress=True)
    d={q.data.name:sum(len(p.vertices)-2 for p in q.data.polygons) for q in mine};print(len(mine),'objects, unique triangles',sum(d.values()))
