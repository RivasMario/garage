"""Lid of the storage box between the seats: outer shell, underside panel, rubber buttons, hinge pin, finger latch with its plate, spring and screw.
Everything is closed. The app turns the lid (all but the hinge pin) 88 degrees round the hinge axis: driver's side edge up.
Run:  ./b.sh model/x_conlock_lid.py      writes work/x_conlock_lid.blend and spec/anchors_lid.json, prints the checks
Numbers below are measured from "origin" of spec/conlock.json (x = driver's side, y = rearward, z = up, cm)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json
from base import *
import csg
from csg import M,m,union,cut,rod,loft,rev,thread,pipe
mat('conlock_trim',(36,37,39),.66,0,'rubber',.22,uvs=1.1)
SPEC=json.load(open(ROOT+'/spec/conlock.json'));ORG=np.array(SPEC['origin'],float);L_=SPEC['local']
HX,HZ=L_['hinge_axis']['x'],L_['hinge_axis']['z']           # hinge axis
SX=L_['latch_slot']['center'][0]                            # slot for the tongue of the latch
# ---- SIZES
HW=8.7;HL=11.0;ROLL=HX+HW;ROLL_Z=-.75;TANG=34          # passenger side: roll round the hinge axis, radius, lower end, angle from the top where the arch leaves it
CROWN=3.2;EDGE=.3;WALL=.25                   # outer shell: half width, half length, top, straight part of the long edge, thickness
BAND=.05;LAND=.30;MID=.50;T=.22                             # undersides: edge bands, flat panel with the strap seat, recess in the middle; thickness of the panel
IL=10.75;GAP=.05                                            # half length of the panel, gap to the shell
AX,AZ=6.45,1.50                                             # turning axis of the latch
PT,PB=1.66,1.46;BX=5.2;BY=1.7                               # latch plate top and bottom, row of its bosses
CX,CY=7.4,9.6                                               # rubber buttons
HOOKS=[(1,y) for y in(-8.4,-4.5,4.5,8.4)]+[(-1,y) for y in(-6,-3,0,3,6)]       # snap hooks, the same count as before
SEAT=(-4.0,2.5);SCREWS=(-2.5,1.3);PINS=(-3.3,0.0);YS=9.7                  # seat of the strap piece, its screws and locating pins
KR=1.15;RM=(-4.35,3.9,6.8)                                                # radius of the hinge knuckles; recess in the middle: x from, to, half length
LATCH_TURN=6.0
CS=m.CrossSection;RJ=m.JoinType.Round
def poly_(p):return csg.cs(p)
def grow(c,d,n=32):return c.offset(d,RJ,2,n)
def opened(c,r,n=32):return grow(grow(c,-r,n),r,n)                # round the convex corners
def rect(x0,x1,z0,z1):return poly_([(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
def along_y(c,y0,y1):
    """section in the x,z plane, run from y0 to y1"""
    return c.extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
def bx(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def pts(c):return max(c.to_polygons(),key=len)
def arch(n=30):
    """section of the skin. Driver's side: superellipse. Passenger side: the same kind of curve running into the roll round the hinge axis"""
    a=np.linspace(0,math.pi/2,n)[1:];x=HW*np.cos(a)**(2/2.6);x=np.r_[HW,x];z=EDGE+(CROWN-EDGE)*np.sqrt(np.clip(1-(x/HW)**2.6,0,1));x[-1]=0
    t=math.radians(TANG);tx,tz=HX-ROLL*math.sin(t),HZ+ROLL*math.cos(t);k=math.tan(t)*-tx/(CROWN-tz)                  # power k gives the same slope as the roll there
    u=np.linspace(0,1,24)[1:-1]**.8*-tx
    r=[(HW,-4)]+list(zip(x,z))+[(-q,CROWN-(CROWN-tz)*(q/-tx)**k) for q in u]
    r+=[(HX+ROLL*math.cos(q),HZ+ROLL*math.sin(q)) for q in np.radians(np.linspace(90+TANG,230,27))]
    e=r[-1];q=math.radians(230);l=(e[1]+4)/-math.cos(q);return [(float(a),float(b)) for a,b in r]+[(e[0]-l*math.sin(q),-4.)]
P0=poly_(arch())
_ax={}
def arx(d,z):
    """x of the driver's side of the arch, d inside its skin, at height z"""
    k=round(d,4)
    if k not in _ax:
        p=np.array(pts(grow(P0,-d) if d else P0));p=p[(p[:,0]>=0)];p=p[np.argsort(p[:,1])];_ax[k]=p
    p=_ax[k];return np.interp(z,p[:,1],p[:,0])
def polar(r,deg):return HX+r*math.cos(math.radians(deg)),HZ+r*math.sin(math.radians(deg))
def pillow(c,y,r,n=5):
    """section c run from -y to y, its end edges rounded by r. c must be convex"""
    q=[]
    for i in range(n):
        a=math.pi/2*i/(n-1);s=pts(grow(c,-r*(1-math.sin(a))) if i<n-1 else c);yy=y-r*(1-math.cos(a));q+=[(u,s_*yy,v) for u,v in s for s_ in(-1,1)]
    return M.hull_points(np.array(q))
def rr(x0,x1,y0,y1,r,o=0,n=6):
    """rounded rectangle, o larger all round, always the same number of points. r = one radius or four: +x+y, -x+y, -x-y, +x-y"""
    R=r if isinstance(r,(tuple,list)) else(r,)*4;p=[]
    for (cx,sx,cy,sy,a0),q in zip(((x1,-1,y1,-1,0),(x0,1,y1,-1,90),(x0,1,y0,1,180),(x1,-1,y0,1,270)),R):
        for i in range(n+1):
            a=math.radians(a0+90*i/n);p.append((cx+sx*q+(q+o)*math.cos(a),cy+sy*q+(q+o)*math.sin(a)))
    return p
def stack(f,levels):
    """solid through outlines f(o) at heights z: levels [(o, z)]"""
    return loft([[(x,y,z) for x,y in f(o)] for o,z in levels])
QUART=[(1-math.sin(a),1-math.cos(a)) for a in np.linspace(0,math.pi/2,5)]     # rounding, from the skin (1,0) to the wall (0,1)
def through_edge(f,r,x_in,skin=0):
    """cutter for an opening in the driver's side edge: outline f(o) in y,z; the edge at the skin of the arch is rounded by r"""
    R=[[(x_in,y,z) for y,z in f(0)]]+[[(arx(skin+r*b,z),y,z) for y,z in f(r*a)] for a,b in QUART[::-1]]+[[(12,y,z) for y,z in f(r)]]
    return loft(R)
# ---------------- outer shell
CUTW,CUTH=2.9,1.9
OPEN=lambda o:rr(-CUTW,CUTW,-1,CUTH,(1.0,1.0,.1,.1),o,9)
def outer():
    skin=pillow(opened(P0^poly_([(HW+.3,0),(HW+.3,5),(-9,5),(-9,ROLL_Z),(-8.6,ROLL_Z),(HW,0)]),.07),HL,.16)-bx(0,9,-12,12,-1,0)
    g=skin-along_y(grow(P0,-WALL),-HL+.22,HL-.22)-along_y(grow(P0,-WALL-.30),-HL-1,HL+1)
    room=along_y(grow(P0,-.10),-HL+.1,HL-.1);add=[]
    # latch mount: two bosses with locating pegs, the web between them carries the screw
    for s in(-1,1):
        add+=[rod((BX,s*BY,PT),(BX,s*BY,3.2),.36,24,.42),rod((BX,s*BY,PB+.03),(BX,s*BY,PT+.1),.165,16),rod((BX,s*BY,PB-.02),(BX,s*BY,PB+.031),.12,16,.165)]
        add+=[bx(BX-1.15,BX+.9,s*BY-.07,s*BY+.07,PT+.25,3.2)-rod((BX+1.05,-3,PT+.12),(BX+1.05,3,PT+.12),.36,20)]
    add+=[bx(BX-.08,BX+.08,-BY,BY,PT+.12,3.2),rod((BX,0,PT),(BX,0,3.2),.34,24,.40),bx(BX-1.0,BX,-.07,.07,PT+.25,3.2)]
    # snap hooks: flat on top, sloped below
    for s,y in HOOKS:
        if s<0:       # on the roll: square to its wall, level with the hinge axis
            w=HX-ROLL+WALL-.08;pr=[(w,.25),(w+.43,.25),(w+.45,.21),(w+.43,.16),(w+.17,-.10),(w,-.14)];add.append(along_y(poly_([(a,HZ+b) for a,b in pr]),y-.4,y+.4));continue
        x1=float(arx(WALL-.08,.7));pr=[(x1,.79),(8.10,.79),(8.08,.75),(8.10,.70),(8.34,.44),(x1,.40)];pr=[(s*a,b) for a,b in pr]
        add.append(along_y(poly_(pr),y-.4,y+.4))
    g=union([g]+[a^room for a in add])
    return cut(g,[through_edge(OPEN,.09,5.9),rod((BX,0,PT-.5),(BX,0,2.42),.13,16),rod((BX,0,PT-.02),(BX,0,PT+.05),.2,16,.13)]).simplify(1e-4)
# ---------------- underside panel
BZ,BS=.02,.33                                               # hinge band: height where it starts, slope
def band(x):return BZ+BS*(x+4.66)
def recess_():
    """all that lies below the underside of the panel: driver's edge band, flat panel, step, hinge band, roll"""
    f=[(12,BAND),(5.98,BAND),(5.90,BAND+.012),(5.82,BAND+.05),(5.62,LAND-.05),(5.54,LAND-.012),(5.46,LAND),(-4.28,LAND),(-4.35,LAND-.015),(-4.41,LAND-.06),(-4.52,BZ+.09),(-4.58,BZ+.04),(-4.66,BZ)]
    q=polar(ROLL-.02,207);t=math.radians(207);d=(-math.sin(t),math.cos(t));k=(band(q[0])-q[1])/(d[1]-BS*d[0]);c=(q[0]+k*d[0],q[1]+k*d[1])          # corner of roll and band
    solid_=opened(poly_([(-4.66,BZ),(-4.66,3)]+[polar(ROLL-.02,a) for a in np.linspace(120,207,40)]+[c]),.5,64)                                       # the corner made round
    low=np.array(pts(solid_));low=low[(low[:,0]<-4.67)&(low[:,1]<polar(ROLL,202)[1])];low=low[np.argsort(np.arctan2(low[:,1]-HZ-1,low[:,0]-HX-1))][::-1]
    return poly_(f+[tuple(p) for p in low if p[1]<BZ-1e-3]+[(-9.5,polar(ROLL,202)[1]),(-9.5,-4),(12,-4)])
def knuckle(s):
    """hollow bulge round the hinge axis, open to the inside of the lid, with the bearing tube on ribs. Returns room inside, solid"""
    ys=[(IL,KR-.05),(IL-.05,KR)]+[((9.1,1.0) if s<0 else (8.9,2.2))] ;y1,run=ys.pop();ys+=[(y1,KR)]
    for t in np.linspace(0,1,9)[1:]:ys.append((y1-run*t,KR-.75*(1-math.cos(math.pi/2*t)) if s<0 else KR-.75*(1-math.cos(math.pi*t))/2))
    def body_(d,yo):return union([M.batch_hull([rod((HX,s*a,HZ),(HX,s*(a-.001),HZ),r-d,48),rod((HX,s*(b+.001),HZ),(HX,s*b,HZ),q-d,48)]) for (a,r),(b,q) in zip(ys,ys[1:])])^bx(-9,-4.7,*sorted((s*5,s*yo)),-3,.12)
    K=body_(0,IL);C=body_(.2,IL-.2)+rod((HX,s*(IL-.2),HZ),(HX,s*8.9,HZ),KR-.2,48)^bx(-9,-4,-12,12,-3,3)
    add=[rod((HX,s*7.75,HZ),(HX,s*(IL+.10),HZ),.56,32),rod((HX,s*(IL+.10),HZ),(HX,s*(IL+.15),HZ),.56,32,.51)]
    w=[bx(HX-.05,HX+.05,*sorted((s*7.75,s*IL)),HZ-KR,HZ),bx(HX-KR,HX+KR,*sorted((s*9.6,s*9.7)),HZ-KR,HZ+.1),bx(HX-KR,HX+KR,*sorted((s*7.75,s*7.85)),HZ-KR,HZ+.1)]
    return C,union([K-C]+[r^(K+C) for r in w]+add)
def inner():
    A=opened(grow(P0,-WALL-GAP)^poly_([(9,BAND),(9,5),(-9,5),(-9,-1.75),(-8,-1.75),(8.4,BAND)]),.30);body=pillow(A,IL,.09);hollow=pillow(grow(A,-T),IL-T,.05)
    R=recess_();Ry=along_y(R,-13,13);Rd=along_y(grow(R,T),-13,13)
    # lip that carries the roll on below the edge of the shell
    lip=along_y(poly_([polar(ROLL-.02,a) for a in np.linspace(205.5,235,14)]+[polar(1.1,235),polar(1.1,205.5)]),-IL,IL)
    x0,x1,yr=RM;f2=lambda o:rr(x0+o,x1,-yr,yr,(.5,.12,.12,.5),o)
    R2=stack(f2,[(.72,-1),(.72,LAND-.002),(.64,LAND+.012),(.52,LAND+.045),(.14,MID-.05),(.05,MID-.013),(-.05,MID)]);R2d=stack(lambda o:rr(x0-T,x1,-yr,yr,.5,o),[(.92,0),(.92,LAND+T-.04),(.82,LAND+T),(.36,MID+T-.03),(.26,MID+T)])
    # box of the pen holder flap
    fl=(-4.2,-.1,-3.75,3.75);ff=lambda o:rr(*fl,(.38,.04,.04,.38),o);ft=lambda o:rr(-4.9,-2.75,-1.95,1.95,(.3,.02,.02,.3),o);td=stack(ft,[(.16,MID),(.16,1.02)])^bx(-4.5,9,-5,5,0,2)
    g=(body-cut(hollow,[Rd,R2d,td]))+lip
    inside=pillow(grow(A,-.05),IL-.05,.05)
    # ribs on the hidden side
    rib=[bx(-9,9,y-.06,y+.06,-.6,.95) for y in(-7.35,-3.95,3.95,7.35)]+[bx(x-.06,x+.06,y0,y1,-.6,.95) for x,y0,y1 in((-5.35,-11,11),(5.75,-11,-3.5),(5.75,3.5,11),(1.6,-11,11))]
    # screw bosses and holes for the locating pins of the strap piece
    for x in SCREWS:rib+=[rod((x,9.7,.2),(x,9.7,1.45),.42,24,.36),bx(x-.05,x+.05,9.7,10.7,.2,1.3)]
    for x in PINS:rib+=[rod((x,9.7,.2),(x,9.7,1.02),.36,24,.33)]
    rib+=[bx(PINS[0],SCREWS[1],9.65,9.75,.2,.9)]
    # collar round the finger opening
    fo=lambda o:rr(6.72,9.6,-CUTW,CUTW,(.1,.55,.55,.1),o,7);col=stack(fo,[(.17,.1),(.17,.72)])
    g=cut(g,[bx(-9,9,-IL+T,IL-T,1.05,5)])
    # soft edge along both ends of the underside, from the flat panel over the step to the hinge band
    q=[(5.4,LAND),(-4.28,LAND),(-4.41,LAND-.06),(-4.52,BZ+.09),(-4.58,BZ+.04),(-4.66,BZ),(-8.1,band(-8.1))]
    soft=[M.hull_points(np.array([(x,e*(IL+u),z+v) for x,z in w for u,v in((.01,-.09),(.01,.06),(-.06,-.09),(-.06,0),(-.02,.02))])) for e in(-1,1) for w in zip(q,q[1:])]
    g=cut(union([g]+[r^inside for r in rib+[col]]),[Ry,R2]+soft);kn=[knuckle(1),knuckle(-1)]
    g=union([cut(g,[k[0] for k in kn])]+[k[1]^along_y(grow(P0,-WALL-GAP),-12,12) for k in kn])
    # shallow finger trough between the latch and the flap
    g=cut(g,[M.batch_hull([csg.ball((4.95,-2.1,-.10),.5,32),csg.ball((4.95,2.3,-.10),.5,32),csg.ball((5.0,-2.8,-.2),.5,32)])])
    # flap: a flat tongue with a thick rounded grip along its driver's side edge, a deep gap round it, a finger opening at its root
    top=MID+.16;grip=[(-1.80,top),(-1.80,.33),(-1.5,.235),(-1.25,.14),(-.98,.08),(-.70,.055),(-.45,.07),(-.26,.125),(-.13,.23),(-.1,.34),(-.1,top)]
    flap=pillow(poly_([(-4.2,top),(-4.2,.41),(-4.13,.37),(-1.5,.335),(-1.5,top)]),3.75,.07)+pillow(poly_(grip),3.75,.13,7)
    flap=flap^union([M.hull_points(np.array([(x,y,z) for x,y in ff(0) for z in(-1,top)]))])
    g=cut(g,[stack(ff,[(.13,-1),(.13,MID),(.11,MID+.02),(.11,MID+.12)])^bx(-4.32,1,-5,5,-2,2)])+flap
    g=cut(g,[stack(ft,[(.05,-1),(.05,LAND+.12),(0,LAND+.18),(0,MID+.24),(-.05,MID+.29)])^bx(fl[0]-.12,9,-5,5,-2,2)])
    # seat outlines at both ends
    for s in(-1,1):
        fs=lambda o:rr(*SEAT,*sorted((s*8.6,s*11.2)),.38,o);g=cut(g,[stack(fs,[(.03,0),(.03,LAND+.035)])-stack(fs,[(-.03,-1),(-.03,1)])])
    # openings
    cu=[stack(fo,[(.06,-1),(.06,BAND)]+[(.06*a,BAND+.06*b) for a,b in QUART[1:]]+[(0,3)]),stack(lambda o:rr(6.42,7.6,-.75,.75,.12,o),[(.04,-1),(.04,BAND),(0,BAND+.05),(0,3)])]
    for s,y in HOOKS:cu.append(bx(7.95,9,y-.46,y+.46,.36,.82) if s>0 else bx(-9,HX-ROLL+.67,y-.46,y+.46,HZ-.2,HZ+.31))
    for y in(-CY,CY):cu+=[rod((CX,y,-1),(CX,y,BAND+.07),.47,28),rod((CX,y,0),(CX,y,1),.20,16)]
    for x in SCREWS:cu+=[rod((x,9.7,0),(x,9.7,1.30),.15,16),rod((x,9.7,LAND-.01),(x,9.7,LAND+.06),.23,16,.15)]
    for x in PINS:cu+=[rod((x,9.7,0),(x,9.7,LAND+.55),.19,16),rod((x,9.7,LAND-.01),(x,9.7,LAND+.05),.24,16,.19)]
    cu+=[rod((HX,7.9,HZ),(HX,12,HZ),.31,32),rod((HX,IL+.10,HZ),(HX,IL+.151,HZ),.31,32,.36)]
    g=cut(g,cu)
    peg=rev([(0,.2),(.36,.2),(.36,-.0),(.30,-.03),(.30,-.52),(.24,-.60),(0,-.60)],(HX,-IL-.15,HZ),(0,1,0),32)
    return (g+peg).simplify(8e-4)
# ---------------- small parts
def cushions():
    o=[]
    for y in(-CY,CY):
        a=rev([(0,.05),(.20,.045),(.30,.012),(.33,0),(.38,0),(.42,.018),(.45,.055),(.45,.10),(.44,.115),(.175,.115),(.175,.30),(.26,.30),(.265,.33),(.17,.50),(.12,.52),(0,.52)],(CX,y,0),(0,0,1),32)
        c=bx(-.27,.27,-.045,.045,-1,.095)+bx(-.045,.045,-.27,.27,-1,.095);o.append(a-c.rotate((0,0,20)).translate((CX,y,0)))
    return union(o)
def hinge_pin():
    p=[(0,8.0),(.20,8.0),(.255,8.04),(.30,8.22),(.30,11.27),(.33,11.30),(.47,11.30),(.50,11.33),(.50,11.44),(.47,11.48),(.40,11.50),(.385,11.62),(.35,11.76),(.28,11.88),(.17,11.96),(0,12.0)]
    g=rev(p,(HX,0,HZ),(0,1,0),36)
    # two flats that save plastic along the shank
    return cut(g,[M.hull_points(np.array([(HX+x,y,HZ+s*z) for x in(-.09,.09) for y,z in((8.55,.4),(10.75,.4),(8.7,.20),(10.6,.20))])) for s in(-1,1)])
def handle():
    f=lambda o:rr(-2.8,2.8,.15,1.72,(.92,.92,.28,.28),o,9);q=[]
    for x,o in((6.85,-.16),(6.88,-.08),(6.95,-.02),(7.03,0)):q+=[(x,y,z) for y,z in f(o)]
    for a,b in QUART:q+=[(float(arx(.07+.07*b,z)),y,z) for y,z in f(-.07*a)]
    fc=lambda o:rr(-2.59,2.59,.36,1.51,(.71,.71,.34,.34),o,9)      # the hollow for the fingers
    R=[[(7.12+.16*(z-.15)/1.57,y,z) for y,z in fc(-.23)],[(7.15+.16*(z-.15)/1.57,y,z) for y,z in fc(-.12)],[(7.25+.16*(z-.15)/1.57,y,z) for y,z in fc(-.03)]]
    R+=[[(max(7.5,float(arx(.07+.08*b,z))),y,z) for y,z in fc(.08*a)] for a,b in QUART[::-1]]+[[(12,y,z) for y,z in fc(.08)]]
    cup=M.hull_points(np.array(q))-loft(R)
    add=[]
    for s in(-1,1):
        y0,y1=sorted((s*1.5,s*2.2));e=rod((AX,y0,AZ),(AX,y1,AZ),.30,28)+bx(AX+.1,7.0,y0,y1,1.22,1.69)
        e=cut(e,[rod((AX,-3,AZ),(AX,3,AZ),.145,20),M.hull_points(np.array([(AX+a,y,AZ+b) for y in(-3,3) for a,b in((-.02,-.10),(.16,-.02),(-.02,-.5),(.24,-.5))]))]);add.append(e)
    # tongue with its nose, and the foot that carries it
    tg=along_y(opened(poly_([(SX-.25,.3),(SX+.25,.3),(SX+.25,-.62),(SX+.12,-.75),(SX-.30,-.75),(SX-.42,-.62),(SX-.42,-.55),(SX-.25,-.42)]),.03,16),-.55,.55)
    tg=tg^M.hull_points(np.array([(x,y,z) for x in(6,9) for y,z in((-.55,.4),(.55,.4),(.55,-.66),(.46,-.75),(-.46,-.75),(-.55,-.66))]))
    add+=[tg,M.hull_points(np.array([(x,s*y,z) for s in(-1,1) for x,y,z in((SX-.33,.62,.17),(SX+.33,.62,.17),(SX-.25,.55,.06),(SX+.25,.55,.06),(SX-.25,.55,.2),(SX+.25,.55,.2))]))]
    g=union([cup]+add);return cut(g,[bx(6.7,7.24,-.24,.24,1.655,2)])
def latch_base():
    pl=stack(lambda o:rr(4.55,6.02,-2.6,2.6,.18,o),[(-.03,PB),(0,PB+.03),(0,PT-.03),(-.03,PT)]);add=[pl,rod((AX,-2.6,AZ),(AX,2.6,AZ),.13,20)]
    lug=lambda y0,y1:M.batch_hull([rod((AX,y0,AZ),(AX,y1,AZ),.19,20),bx(5.8,5.9,y0,y1,PB+.01,PT-.01)])
    for s in(-1,1):add+=[lug(*sorted((s*.36,s*1.38))),lug(*sorted((s*2.32,s*2.6))),bx(4.75,5.85,s*2.42-.06,s*2.42+.06,PB-.18,PB+.05),bx(4.75,5.85,s*.95-.06,s*.95+.06,PB-.18,PB+.05)]
    g=union(add);c=[rod((BX,s*BY,0),(BX,s*BY,3),.20,20) for s in(-1,1)]+[rod((BX,0,0),(BX,0,3),.20,20),bx(5.80,6.2,-.30,.30,1,2)]
    return cut(g,c).simplify(5e-4)
def spring():
    r=.20;w=.036;N=3;p=[(5.72,-.17,AZ+r),(5.95,-.16,AZ+r),(6.25,-.15,AZ+r)]
    p+=[(AX+r*math.sin(a),-.14+.28*a/(2*math.pi*N),AZ+r*math.cos(a)) for a in np.linspace(0,2*math.pi*N,14*N+1)]
    p+=[(6.65,.15,AZ+r),(6.9,.16,AZ+r),(7.12,.17,AZ+r)];return pipe(p,w,8,raw=True)
def screw():
    p=(BX,0,PB);d=(0,0,-1)
    h=rev([(0,0),(.46,0),(.47,.02),(.47,.05),(.45,.065),(.33,.065),(.345,.10),(.335,.17),(.29,.235),(.20,.275),(0,.29)],p,d,32)
    x=union([M.hull_points(np.array([(a*k,b*k,z) for a in(-.2,.2) for b in(-.035,.035) for k,z in((1,.32),(.55,.10))]+[])).rotate((0,0,t)) for t in(0,90)])
    h=h-csg.place(x,p,d);return h+thread((BX,0,PB-.03),(BX,0,2.28),.165,.115,'steel',14)+rod((BX,0,2.27),(BX,0,2.38),.13,14,.04)
# ---------------- put together
PARTS=[('conlock_lid_outer',outer,'conlock_trim',(HX,0,HZ)),('conlock_lid_inner',inner,'conlock_trim',(HX,0,HZ)),('conlock_cushions',cushions,'rubbersh',(CX,0,BAND)),('conlock_hinge_pin',hinge_pin,'plastic',(HX,11.3,HZ)),
 ('conlock_latch',handle,'conlock_trim',(AX,0,AZ)),('conlock_latch_base',latch_base,'plastic',(BX,0,PT)),('conlock_latch_spring',spring,'steel',(AX,0,AZ)),('conlock_latch_screw',screw,'steel',(BX,0,PB))]
def arch_uv(o):
    """grain of the shell runs over the bend without a seam: length along the arch, and y"""
    p=np.array(arch());p=p[1:-1];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=MATS['conlock_trim']['uvs'];me=o.data;uv=me.uv_layers[0].data
    d=p[1:]-p[:-1];l2=(d*d).sum(1);co=np.array([v.co for v in me.vertices]);q=co[:,[0,2]];best=np.full(len(q),9e9);S=np.zeros(len(q))
    for i in range(len(d)):
        t=((q-p[i])@d[i])/l2[i];t=np.clip(t,0,1);e=np.linalg.norm(q-p[i]-t[:,None]*d[i],axis=1);b=e<best;best[b]=e[b];S[b]=(s[i]+t*math.sqrt(l2[i]))[b]
    for f in me.polygons:
        n=f.normal
        if abs(n.y)<.7 and all(best[v]<.03 for v in f.vertices):
            for li in f.loop_indices:v=me.loops[li].vertex_index;uv[li].uv=(S[v]*k,co[v][1]*k)
def tidy(o,h=2e-4):
    """no triangles without area: short edges are closed, needles are turned over their longest edge"""
    bm=bmesh.new();bm.from_mesh(o.data)
    if any(len(f.verts)>3 for f in bm.faces):bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for _ in range(12):
        bad=0
        for f in list(bm.faces):
            if not f.is_valid:continue
            e=max(f.edges,key=lambda e:e.calc_length());l=e.calc_length()
            if 2*f.calc_area()/max(l,1e-9)>h:continue
            bad+=1;c=min(f.edges,key=lambda e:e.calc_length())
            if c.calc_length()<8e-4:
                a,b=c.verts;A={x.other_vert(a) for x in a.link_edges};B={x.other_vert(b) for x in b.link_edges}
                if len(A&B)==2:bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=a.co);continue
            # the middle corner lies on a straight line: move it into the nearer end; else turn the needle
            m_=next(x for x in f.verts if x not in e.verts);ok=0
            for z in sorted(e.verts,key=lambda x:(x.co-m_.co).length):
                A={x.other_vert(m_) for x in m_.link_edges};B={x.other_vert(z) for x in z.link_edges}
                if len(A&B)==2 and all(q.calc_area()<1e-7 or abs((z.co-m_.co).dot(q.normal))<2e-4 for q in m_.link_faces):
                    fl=0
                    for q in m_.link_faces:
                        if z in q.verts or q.calc_area()<1e-7:continue
                        c3=[z.co if x==m_ else x.co for x in q.verts];fl+=(c3[1]-c3[0]).cross(c3[2]-c3[0]).dot(q.normal)<1e-7
                    if not fl:bmesh.ops.pointmerge(bm,verts=[m_,z],merge_co=z.co);ok=1;break
            if ok:continue
            v=[x for q in e.link_faces for x in q.verts if x not in e.verts]
            if len(v)==2 and v[0]!=v[1] and not any(x.other_vert(v[0])==v[1] for x in v[0].link_edges):bmesh.utils.edge_rotate(e,True)
        if not bad:break
    bm.normal_update();bm.to_mesh(o.data);bm.free();me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(32))
def boxuv(o):
    me=o.data;uv=me.uv_layers[0].data
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:q=me.vertices[me.loops[j].vertex_index].co;uv[j].uv=(q[(i+1)%3]*k,q[(i+2)%3]*k)
def build():
    out={}
    for n,f,mt,org in PARTS:
        o=csg.make(n,f(),mt,lib.col,MATS,ang=32);tidy(o);finalize(o);tidy(o);boxuv(o)
        if n=='conlock_lid_outer':arch_uv(o)
        o.data.transform(Matrix.Translation(-V(org)));o.data.update();o.location=V(ORG)+V(org);o.name=o.data.name=n;o['sys']='conlock';out[n]=o
    return out
def anchors_():
    J={};r=lambda v:[round(float(q),4) for q in v]
    H0=(HX,11.3,HZ);J['conlock.lid_hinge']=dict(a='dash_console',b='conlock_hinge_pin',type='bore',on='',at=r(ORG+H0),dir=[0,-1,0],size=.6,src='estimate',note='axis of the lid, parallel y; the lid opens 88 degrees, driver side edge up')
    def j(i,a,b,t,at,d,size,**k):
        if 'pads' in k:k['pads']=[r(np.array(p)-at) for p in k['pads']]
        J['conlock.'+i]=dict(a=a,b=b,type=t,on='conlock.lid_hinge',at=r(np.array(at)-H0),dir=list(d),size=size,**k,src='estimate')
    I,O,C='conlock_lid_inner','conlock_lid_outer','dash_console';UP=(0,0,1);DN=(0,0,-1)
    j('hinge_rear',I,'conlock_hinge_pin','bore',(HX,IL+.15,HZ),(0,1,0),.62,sink=2.9)
    j('hinge_front',C,I,'bore',(HX,-IL-.15,HZ),(0,1,0),.6,sink=.6)
    j('lid_rest',C,O,'rest',(HW-.12,0,0),UP,.2,pads=[(HW-.12,y,0) for y in(-8,8)],note='only the driver side edge rests on the rim; the roll on the other side hangs free round the hinge')
    for i,y in((1,-CY),(2,CY)):
        j(f'cushion.{i}',I,'conlock_cushions','plug',(CX,y,BAND),DN,.9);j(f'cushion_rest.{i}',C,'conlock_cushions','rest',(CX,y,0),UP,.9)
    for i,(s,y) in enumerate(HOOKS,1):j(f'lid_hook.{i}',O,I,'rest',(8.2,y,.80) if s>0 else (HX-ROLL+.45,y,HZ+.28),(0,0,1),.8)
    for i,s in((1,-1),(2,1)):j(f'latch_boss.{i}',O,'conlock_latch_base','face',(BX,s*BY,PT),DN,.72,open=False)
    j('latch_screw_post',O,'conlock_latch_base','face',(BX,0,PT),DN,.68,open=False)
    j('latch_screw_thread',O,'conlock_latch_screw','thread',(BX,0,PT),DN,.33,sink=.72);j('latch_screw_head','conlock_latch_base','conlock_latch_screw','face',(BX,0,PB),DN,.94,open=False)
    for i,s in((1,-1),(2,1)):j(f'latch_eye.{i}','conlock_latch_base','conlock_latch','bore',(AX,s*1.85,AZ),(0,s,0),.29,note='turns on the rod')
    j('latch_spring_plate','conlock_latch_base','conlock_latch_spring','rest',(5.85,-.16,PT),UP,.1);j('latch_spring_handle','conlock_latch','conlock_latch_spring','rest',(7.0,.16,1.66),UP,.1)
    j('latch_tongue',C,'conlock_latch','rest',tuple(L_['latch_slot']['center']),UP,L_['latch_slot']['size'],note='tongue goes through the slot, its nose catches under the box side edge of the slot')
    return J
def turned(g,deg,p):
    """lid opening: x turns towards z, round an axis parallel to y through p (x,z)"""
    return g.translate((-p[0],0,-p[1])).rotate((0,-deg,0)).translate((p[0],0,p[1]))
def checks(P):
    print('--- CHECKS');G={};tot=0
    for n,o in P.items():
        bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);v=bm.calc_volume(signed=True);dg=sum(f.calc_area()<1e-7 for f in bm.faces);bm.free();t=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=t
        G[n]=csg.solid(o).translate(tuple(np.array(o.location)-ORG));b=G[n].bounding_box()
        print(f'{n:22}{t:6} tris  non-manifold edges {bad}  volume {v:7.3f}  pieces {len(G[n].decompose())}  flat faces {dg}  box '+' '.join(f'{q:.2f}' for q in b),'' if v>0 else 'INSIDE OUT')
    print('TRIANGLES',tot)
    N=list(G);ov=lambda a,b:(a^b).volume()
    for i,a in enumerate(N):
        for b in N[i+1:]:
            q=ov(G[a],G[b])
            if q>1e-7:print(f'overlap {a} / {b}: {q:.5f}')
    pin=G['conlock_hinge_pin'];w=0
    for d in range(0,89,4):w=max([w]+[ov(turned(G[n],d,(HX,HZ)),pin) for n in N if n!='conlock_hinge_pin'])
    print(f'lid turned 0..88 in steps of 4 against the hinge pin: largest overlap {w:.6f}')
    for d in(2,4,LATCH_TURN):print(f'latch pulled {d} degrees:',' '.join(f'{n[8:]} {ov(turned(G["conlock_latch"],d,(AX,AZ)),G[n]):.5f}' for n in N if n!='conlock_latch'))
    t=turned(G['conlock_latch']^bx(6,9,-1,1,-1,-.35),LATCH_TURN,(AX,AZ)).bounding_box();print(f'nose at {LATCH_TURN} degrees: x {t[0]:.2f}..{t[3]:.2f}, slot {SX-.3:.2f}..{SX+.3:.2f}')
    # room of the strap piece: plate, pins, block, strap as an arc of radius 3.9 round the hinge axis
    ring=rod((HX,9.4,HZ),(HX,10.4,HZ),4.1,96)-rod((HX,9,HZ),(HX,11,HZ),3.7,96);ring=ring^bx(-9,-2.8,9,11,-6,LAND)
    st=union([bx(-3.9,2.4,8.7,10.7,-.05,LAND),bx(-1.6,.2,8.8,10.9,-1.85,LAND),ring]+[rod((x,YS,LAND-.1),(x,YS,LAND+.5),.175,20) for x in PINS])
    print('room of strap piece against the lid:',' '.join(f'{n[8:]} {ov(st,G[n]):.6f}' for n in N))
    # console stand-in: long side walls, front and rear wall under the arch with the holes for pin and peg
    lid=[n for n in N if n!='conlock_hinge_pin'];ends=[along_y(P0^rect(-9,9,-6,5),*sorted((s*11.1,s*11.4)))-rod((HX,-12,HZ),(HX,12,HZ),.31,32) for s in(-1,1)]
    wp=bx(-8.7,-8.4,-11.1,11.1,-6,-.9);wd=bx(8.4,8.7,-11.1,11.1,-6,0);free=rod((HX,-11.1,HZ),(HX,11.1,HZ),L_['hinge_clearance']['radius'],96)
    print('lid against the console stand-in, overlap in cm3. A: passenger wall as in the brief, 0.3 thick up to z -0.9. B: the same wall with hinge_clearance of conlock.json cut out. Then front and rear wall, driver side wall. C: lid outside radius 1.7, below z -0.2, inboard of x -8.7')
    big=rod((HX,-12,HZ),(HX,12,HZ),1.7,128);W=np.zeros(5)
    for d in range(0,89,4):
        g=[turned(G[n],d,(HX,HZ)) for n in lid];f=lambda w:sum(ov(q,w) for q in g)
        out_=sum(((q^bx(-8.7,HX,-11.05,11.05,-9,HZ))-big).volume() for q in g)
        r=np.array([f(wp),f(wp-free),f(ends[0])+f(ends[1]),f(wd),out_]);W=np.maximum(W,r);print(f'  {d:2} deg  A {r[0]:.5f}  B {r[1]:.5f}  ends {r[2]:.5f}  driver {r[3]:.5f}  C {r[4]:.5f}')
    print('  largest: A %.5f  B %.5f  ends %.5f  driver %.5f  C %.5f'%tuple(W))
    b=[turned(union([G['conlock_lid_outer'],G['conlock_lid_inner']]),d,(HX,HZ)) for d in range(0,89,4)]
    print('space the opening lid needs: x from %.2f; below z -0.9 x from %.2f, down to z %.2f'%(min(q.bounding_box()[0] for q in b),min((q^bx(-20,20,-20,20,-20,-.9)).bounding_box()[0] for q in b),min((q^bx(-20,20,-20,20,-20,0)).bounding_box()[2] for q in b)))
    return G
if __name__=='__main__':
    P=build();f=WORK+'/x_conlock_lid.blend';bpy.data.libraries.write(f,set(P.values()),fake_user=True);json.dump(anchors_(),open(ROOT+'/spec/anchors_lid.json','w'),indent=1)
    checks(P);print('SAVED',f,len(P),'objects')
