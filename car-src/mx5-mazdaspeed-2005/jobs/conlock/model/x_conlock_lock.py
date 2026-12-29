"""Key lock of the console lid: strap piece on the lid, lock housing, key barrel, pin, screws, key. Closed and unlocked.
Run:  ./b.sh model/x_conlock_lock.py     writes work/x_conlock_lock.blend and spec/anchors_lock.json, prints its checks
All places come from spec/conlock.json (origin + local). Shapes are written in local cm: x driver's side, y rearward, z up."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json
from base import *
import csg as c, manifold3d as m
SPEC=os.environ.get('CONLOCK_SPEC',ROOT+'/spec/conlock.json');SP=json.load(open(SPEC));O=V(SP['origin']);LO=SP['local']
mat('conlock_trim',(36,37,39),.66,0,'rubber',.22,uvs=1.1)
mat('conlock_diecast',(142,143,146),.44,.75,'cast',.22,uvs=.7)
rad=math.radians
# ---- PLACES from the spec
HX,HZ=LO['hinge_axis']['x'],LO['hinge_axis']['z']              # hinge axis of the lid
SX,SY,SZ=LO['strap_slot']['center'];SW,SD=LO['strap_slot']['size']
PX,_,PZ=LO['pin_hole']['center'];HW,HH=LO['pin_hole']['size']                # pin axis
KX,KY,_=LO['key_hole']['center'];POSTS=[p['at'] for p in LO['lock_screw_posts']];ZF=POSTS[0][2]
# ---- SIZES
ZT=.30;PT=.35;X0,X1=-3.9,2.4;Y0,Y1=8.7,10.7;ZB=ZT-PT            # plate of the strap piece
SCREWS=[(-2.5,9.7),(1.3,9.7)];PINS=[(-3.3,9.7),(0.0,9.7)]
BX=(PX-.9,PX+.9);BY=(8.72,10.9);PW,PH,PD=1.3,1.0,1.2;BZ=PZ-PH/2-.25  # block and its pocket
# strap: flat band, its broad side square to the hinge axis, circle round that axis through the slot.
# Photos: about 1.0 broad (radial), 0.45 thick (y). It gets as broad as the slot allows with PLAY on each side, at most 1.0
OPEN=88;R=math.hypot(SX-HX,SZ-HZ);PLAY=.05;DZ=HZ-SZ;TOWER=.2     # TOWER: thickness of the slot's edge, estimate
RO=min(R+.5,math.hypot(SX+SW/2-PLAY-HX,DZ)-.009);RI=max(R-.5,math.hypot(SX-SW/2+PLAY-HX,DZ)+.009);TY=min(.46,SD-2*PLAY)
AS=math.degrees(math.atan2(SZ-HZ,SX-HX));AL=-math.degrees(math.asin((DZ+TOWER)/RI))-OPEN-.8;AE=AL-4  # slot; inner lip of the hook, 0.8 degrees under the slot's edge when open; end
RL=max(3.33,RI-.28)                                             # how far the hook reaches in, free zone starts at 3.3
TIP=11.2;TRAVEL=1.1;BW,BH=.7,.55;TAIL=(13.5,14.4);TX=(PX-.35,PX+.47)   # pin and its broad tail
YF,YB=11.95,14.92;CX=(PX-.52,PX+.67);DR=.98;CB=-1.495;RIM=-1.66;CT=-.42   # guide channel front, rear, sides; radius of the D; seat of the cover, rim, top of the case
EC=TRAVEL/math.sqrt(2);RP=.13;SL=.30                           # cam: 90 degrees move its peg by TRAVEL
PLUG=.675;ZTOP=2.70;G=.02                                      # key plug
# ---- HELPERS
def rbox(lo,hi,r=.05,n=8):
    lo=np.array(lo,float);hi=np.array(hi,float);s=m.Manifold.sphere(r,n)
    return c.hull(*[s.translate(tuple(np.where([i&1,i&2,i&4],hi-r,lo+r))) for i in range(8)])
def bx(lo,hi):return m.Manifold.cube(tuple(float(b-a) for a,b in zip(lo,hi))).translate(tuple(float(v) for v in lo))
def ybar(pts,y0,y1):
    """outline in x,z drawn out along y"""
    return c.cs([(x,-z) for x,z in pts]).extrude(float(y1-y0)).transform(np.array([[1,0,0,0],[0,0,1,y0],[0,-1,0,0]],float))
def zplate(cir,z0,z1,b=.04,n=28):
    """rounded plate: hull of circles (x,y,r) with bevelled edges"""
    f=lambda d,z:c.hull(*[c.Z(z,z+1e-3,x,y,r-d,n) for x,y,r in cir]);return c.hull(f(b,z0),f(0,z0+b),f(0,z1-b),f(b,z1-1e-3))
def fillet(x,z,sx,r,y0,y1,n=6):
    """concave corner between a wall at x (free side sx) and a face at z that looks down; sinks .03 into both"""
    a=[(x+sx*(r-r*math.cos(t)),z-r+r*math.sin(t)) for t in np.linspace(0,math.pi/2,n+1)]
    return ybar([(x-sx*.03,z+.03),(x-sx*.03,z-r)]+a+[(x+sx*r,z+.03)],y0,y1)
def polar(a,r,y):return (HX+r*math.cos(rad(a)),y,HZ+r*math.sin(rad(a)))
def arcbar(a0,a1,sec,step=4):
    """section [(y, radius)] turned round the hinge axis from a0 to a1"""
    k=max(2,int(abs(a1-a0)/step));return c.loft([[polar(a,r,y) for y,r in sec] for a in np.linspace(a0,a1,k+1)])
def rsec(y0,y1,r0,r1,b=.045):
    return [(y0+b,r0),(y1-b,r0),(y1-b*.3,r0+b*.3),(y1,r0+b),(y1,r1-b),(y1-b*.3,r1-b*.3),(y1-b,r1),(y0+b,r1),(y0+b*.3,r1-b*.3),(y0,r1-b),(y0,r0+b),(y0+b*.3,r0+b*.3)]
def screw(x,y,z,L,r,head,hh,up=1,washer=0,matn='steel'):
    """self-tapping pan head screw: head sits on the face at height z and looks down, shank L goes up. cross recess"""
    pr=[(0,0)];q=0;w=0
    if washer:w=.05;pr=[(0,-w),(washer-.02,-w),(washer,-w+.02),(washer,-.012),(washer-.012,0),(r*.8,0)]
    else:pr=[(0,0),(r*.8,0)]
    body=c.rev([(0,-w-hh)]+[(head*math.sin(t),-w-hh*.42-hh*.58*math.cos(t)) for t in np.linspace(.18,math.pi/2,8)]+[(head,-w-.03),(head-.03,-w+.004),(0,-w+.004)],(0,0,0),(0,0,1),40)
    if washer:body=c.union([body,c.rev([(0,-w)]+pr[1:]+[(0,.01)],(0,0,0),(0,0,1),40)])
    core=r*.74;n=int(L*.8/.125);th=[(0,-.02),(core,-.02)]
    for i in range(n):
        h=.06+i*.125;f=1 if h<L*.62 else max(.45,1-(h-L*.62)/(L*.6));th+=[(core*f,h),(r*f,h+.05),(r*f,h+.066),(core*f,h+.115)]
    th+=[(core*.34,L-.03),(core*.12,L),(0,L)]
    sh=c.rev(th,(0,0,0),(0,0,1),18);g=c.union([body,sh]);d=hh*.62;zb=-w-hh
    arm=lambda a:c.hull(bx((-head*.60,-.045,zb-.02),(head*.60,.045,zb)),bx((-head*.24,-.03,zb+d-.01),(head*.24,.03,zb+d))).rotate((0,0,a))
    g=g-(arm(20)+arm(110));return g.translate((x,y,z-.005))
# ---- PARTS
def xbar(pts,x0,x1):
    """outline in y,z drawn out along x"""
    return c.cs(pts).extrude(float(x1-x0)).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
def slab(pts,y0,y1,b=.03):
    """convex outline in x,z between y0 and y1, bevelled round both sides"""
    k=np.array(pts,float);q=k.mean(0);d=np.linalg.norm(k-q,axis=1)[:,None];i=q+(k-q)*(1-b*1.3/d)
    return c.hull(ybar(i,y0,y1),ybar(k,y0+b,y1-b))
def stay():
    b=.05;pl=lambda x0,x1,y0,y1,r:c.hull(*[c.Z(z,z+1e-3,x,y,r-d,24) for x in(x0+r,x1-r) for y in(y0+r,y1-r) for d,z in((b,ZB),(0,ZB+b),(0,ZT-.03),(.03,ZT-1e-3))])
    # plate: full width at the block, front edge set back on the driver's side, rear edge set back on the passenger side
    add=[pl(X0,BX[1]-.02,Y0,Y1-.22,.15),pl(BX[0]+.3,X1,Y0+.26,Y1,.18)]
    for x,y in PINS:add.append(c.rev([(0,-.05),(.215,-.05),(.215,.0),(.18,.03),(.175,.05),(.175,.36),(.155,.43),(.10,.48),(0,.5)],(x,y,ZT),(0,0,1),24))
    add.append(rbox((BX[0],BY[0],BZ),(BX[1],BY[1],ZB+.12),.035,12))   # block, sharp edged
    add+=[fillet(BX[0],ZB,-1,.10,BY[0]+.05,Y1-.25),fillet(BX[1],ZB,1,.56,Y0+.29,Y1-.03,12)]   # plate rises in a curve into the driver's side of the block
    # strap: front face with two channels (three ribs) down to AC, flat after that
    y0,y1=SY-TY/2,SY+TY/2;W=RO-RI;AC=-76.;e=max(.075,.13*W);k=(W-3*e)/2;dp=.17
    st=[arcbar(9.,AE+9,rsec(y0,y1,RI,RO,.03),3)]
    chan=[]
    for r0 in(RI+e,RI+2*e+k):
        f=lambda a,q,r0=r0:[polar(a,r0+q,y0-.05),polar(a,r0+k-q,y0-.05),polar(a,r0+k-q-.02,y0+dp),polar(a,r0+q+.02,y0+dp)]
        chan.append(c.loft([f(a,0) for a in np.linspace(-4.5,AC,26)]))
    # window with the spring tab: free at the upper end, grows out of the hook end, bump on the front that catches the edge of the slot
    a1,a0=AL+16.5,AL+3.5;g=.045;bp=min(.12,SD/2-TY/2-PLAY);m0=max(.07,.17*W)
    win=arcbar(a1,a0,[(y0-.2,RI+m0),(y1+.2,RI+m0),(y1+.2,RO-m0),(y0-.2,RO-m0)],2)
    t=[(a0-1.2,y0+.03,y0+.25),(a0+3,y0+.02,y0+.20),(a0+5,y0-.02,y0+.19),(a0+7.5,y0-bp,y0+.19),(a0+9.3,y0-bp,y0+.19),(a0+10.1,y0-.02,y0+.19),(a0+11.4,y0+.0,y0+.19)]
    tab=c.loft([[polar(a,r,y) for y,r in((u,RI+m0+g),(v,RI+m0+g),(v,RO-m0-g),(u,RO-m0-g))] for a,u,v in t])
    # end: hook that looks in to the hinge, outer corner cut off at a slant
    xz=lambda a,r:(HX+r*math.cos(rad(a)),HZ+r*math.sin(rad(a)))
    hook=[slab([xz(AE+9.6,RI),xz(AE+9.6,RO),xz(AE+7.0,RO),xz(AE,RI+.42*W),xz(AE,RI)],y0,y1),slab([xz(AL,RI+.4*W),xz(AL,RL),xz(AL-1.6,RL-.0),xz(AE,RL+.09),xz(AE,RI+.42*W)],y0,y1)]
    strap=c.cut(c.union(st+hook),chan+[win])+tab
    strap=strap^bx((-20,0,-12),(X0+12,20,ZT-.02))
    # root of the strap, rounded into the plate; clear of the washer beside it
    xi,xo=xz(0,RI)[0],xz(0,RO)[0];ff=lambda y,s,r:[(y-s*.03,ZB+.03),(y-s*.03,ZB-r)]+[(y+s*(r-r*math.cos(t)),ZB-r+r*math.sin(t)) for t in np.linspace(0,math.pi/2,6)]+[(y+s*r,ZB+.03)]
    root=[fillet(xi+.004,ZB,-1,.22,y0+.03,y1-.03),fillet(xo-.004,ZB,1,.12,y0+.03,y1-.03),xbar(ff(y0+.02,-1,.10),xi+.03,xo-.03),xbar(ff(y1-.02,1,.12),xi+.03,xo-.03)]
    strap=c.union([strap,*root])-c.Z(ZB-.55,ZB-1e-4,*SCREWS[0],.445,40)
    g=c.union(add+[strap]);cu=[]
    for x,y in SCREWS:cu+=[c.Z(ZB-.3,ZT+1,x,y,.225,28),c.Z(ZB-.01,ZB+.05,x,y,.275,28,.225),c.Z(ZT-.04,ZT+.01,x,y,.225,28,.265)]
    # pocket for the pin with a chamfered mouth, and the small window low in the front face that leads into it
    x0,x1,z0,z1=PX-PW/2,PX+PW/2,PZ-PH/2,PZ+PH/2;y1=BY[1]
    cu+=[rbox((x0,y1-PD,z0),(x1,y1+.6,z1),.05,8),c.hull(bx((x0,y1-.06,z0),(x1,y1-.055,z1)),bx((x0-.06,y1,z0-.06),(x1+.06,y1+.01,z1+.06)))]
    cu.append(bx((PX-.52,BY[0]-1,z0-.02),(PX+.52,y1-PD+.2,z0+.40)))
    return c.cut(g,cu)
def body():
    r1=.95;ztop=2.35;cz1=-.42;cb=-1.50
    add=[c.rev([(0,-.6),(r1,-.6),(r1,.70),(1.02,.79),(1.14,.80),(1.14,.99),(.95,1.0),(.93,1.03),(.93,ztop-.07),(.86,ztop),(0,ztop)],(KX,KY,0),(0,0,1),64)]
    for x,y,_ in POSTS:                                         # flange with two ears
        add.append(zplate([(x,y,.44),(KX,KY,1.14)],ZF-.22,ZF,.035))
        add.append(c.Z(ZF-.30,ZF-.2,x,y,.40,28))                  # seat of the screw head
    # case under the sleeve: a D, its round end towards the passenger side, across the guide channel of the pin that runs front to rear and is longer than the D
    q=.05;D=lambda d:[(KX,KY,DR-d),(CX[1]-.2,KY-DR+.12,.12-d),(CX[1]-.2,KY+DR-.12,.12-d)];C=lambda d:[(x+s*(-.08),y+t*(-.08),.08-d) for x,s in((CX[0],-1),(CX[1],1)) for y,t in((YF,-1),(YB,1))]
    add+=[zplate(D(0),RIM,CT,q,48),zplate(C(0),RIM,CT-.08,.04,16)]
    add.append(c.hull(bx((CX[1]-.1,KY-.70,CT-.12),(CX[1]-.09,KY-.02,CT-.02)),bx((POSTS[0][0]-.40,POSTS[0][1]-.12,ZF-.24),(POSTS[0][0]-.38,POSTS[0][1]+.12,ZF-.05)),bx((KX+.7,KY-.6,ZF-.24),(KX+.72,KY-.1,ZF-.05))))   # neck to the ear on the driver's side
    for a,b,th,z0,z1 in(((KX-.25,KY-.8),(KX-.25,KY-1.12),.14,-.55,ZF-.1),((KX+.05,KY+.8),(KX+.05,KY+1.10),.14,-.55,ZF-.1),((KX-.74,KY+.40),(POSTS[1][0]+.48,POSTS[1][1]-.27),.14,-.55,ZF-.1)): # ribs under the flange
        d=U((b[0]-a[0],b[1]-a[1],0));s=d.cross(V((0,0,1)))*th/2;P=lambda q,z,k:c.ball((q[0]+s.x*k,q[1]+s.y*k,z),.02,6)
        add.append(c.hull(*[P(a,z,k) for z in(z0,z1) for k in(-1,1)],*[P(b,z1,k) for k in(-1,1)],*[P(b,z1-.12,k) for k in(-1,1)]))
    g=c.union(add)
    y0t,y1t=TAIL[0]-TRAVEL-.06,TAIL[1]+.06
    cu=[c.Z(-.95,ztop+1,KX,KY,PLUG+.015,64),c.Z(ztop-.05,ztop+.01,KX,KY,PLUG+.015,64,PLUG+.07)]
    cu.append(c.hull(c.Z(CB-.03,-.56,KX,KY,.47,40),*[c.Z(CB-.03,-.56,KX+EC*math.cos(rad(a)),KY+EC*math.sin(rad(a)),.21,20) for a in(50,25,0,-25,-50)]))   # cam room
    cu.append(bx((TX[0]-.03,y0t,CB-.03),(TX[1]+.03,y1t,-.885)))         # tail room
    cu+=[bx((PX-BW/2-G,YF-1,PZ-BH/2-G),(PX+BW/2+G,y1t,PZ+BH/2+G)),bx((PX-BW/2-G,YF+.13,CB-.03),(PX+BW/2+G,y1t,PZ))]  # guide of the pin, open below behind the front wall
    cu.append(c.hull(bx((PX-BW/2-G,YF+.05,PZ-BH/2-G),(PX+BW/2+G,YF+.055,PZ+BH/2+G)),bx((PX-BW/2-.07,YF-.01,PZ-BH/2-.07),(PX+BW/2+.07,YF,PZ+BH/2+.07))))
    dc=[(KX,KY,DR-.12),(TX[1]-.10,KY-DR+.22,.10),(TX[1]-.10,KY+DR-.22,.10)];cc=[(x,y,.05) for x in(CX[0]+.17,TX[1]-.02) for y in(YF+.17,YB-.17)]   # recess that takes the cover: what stays is the raised rim
    cu+=[c.hull(*[c.Z(RIM-.1,CB,x,y,r,48 if r>.5 else 16) for x,y,r in s]) for s in(dc,cc)]
    for x,y,_ in POSTS:cu.append(c.Z(ZF-1,ZF+1,x,y,.18,24))
    g=c.cut(g,cu)
    # pressed steel cover, D-shaped with two tabs in the ends of the channel, lies in the recess; two cast pegs through it are riveted over. The window shows pin and cam
    gp=.018;lay=lambda s,z0,z1,o=0:c.hull(*[c.Z(z0,z1,x,y,r-gp-o,48 if r>.5 else 16) for x,y,r in s]);zb=CB-.062
    tabs=[(x+(.05 if x<PX else 0),y,r) for x,y,r in cc]
    cover=c.union([lay(dc,zb+.012,CB+.003),lay(dc,zb,zb+.02,.012),lay(tabs,zb+.012,CB+.003),lay(tabs,zb,zb+.02,.012)])
    xr=TX[1]-.115
    cover=c.union([cover,c.hull(*[c.ball((xr,y,zb+.03),.075,12).scale((1,1,1)) for y in(KY-.72,KY+.72)])])                 # stiffening bead beside the window
    wx=(PX-.30,xr-.10);hole=[c.hull(*[c.Z(-3,0,x,y,.05,12) for x in(wx[0]+.05,wx[1]-.05) for y in(KY-.30,KY+.72)])]   # window
    hole+=[bx((x0,y-.02,-3),(x1,y+.02,0)) for x0,x1 in((CX[0]+.1,CX[0]+.36),(TX[1]-.09,TX[1]+.1)) for y in(KY-DR+.10,KY+DR-.10)]   # relief cuts beside the tabs
    trough=bx((xr-.2,KY-1,CB+.0031),(xr+.2,KY+1,CB+.2))
    cover=c.paint(c.cut(cover,[*hole,trough]),'steel')
    pegs=[c.rev([(0,.12),(.07,.12),(.07,-.05),(.135,-.06),(.13,-.085),(.10,-.10),(0,-.105)],(x,y,CB),(0,0,1),24) for x,y in((KX-.04,KY-.63),(PX-.02,YB-.27))]
    return c.union([g,cover,*pegs])
def barrel():
    z=lambda v:v-ZTOP                                            # relative heights
    g=c.rev([(0,-.62),(.40,-.62),(.40,-.20),(.62,-.12),(PLUG,-.06),(PLUG,2.60),(PLUG-.07,ZTOP-.015),(PLUG-.11,ZTOP),(.52,ZTOP),(.485,ZTOP-.05),(0,ZTOP-.05)],(KX,KY,0),(0,0,1),72)
    a=rad(45);px,py=KX+EC*math.cos(a),KY+EC*math.sin(a)
    arm=c.hull(*[c.Z(z0,z0+1e-3,x,y,r-d,28) for x,y,r in((KX,KY,.42),(px,py,.18)) for d,z0 in((.02,-.875),(0,-.855),(0,-.62),(.02,-.60))])
    peg=c.rev([(0,-1.44),(RP-.03,-1.44),(RP,-1.41),(RP,-.8),(0,-.8)],(px,py,0),(0,0,1),24)
    raise_=c.hull(rbox((KX-.16,KY-.46,ZTOP-.10),(KX+.16,KY+.46,ZTOP-.004),.02,6))                                # raised frame of the key slot
    g=c.union([g,arm,peg,raise_])
    slot=rbox((KX-.115,KY-.385,.22),(KX+.115,KY+.385,ZTOP+.5),.02,6)
    mouth=c.hull(bx((KX-.115,KY-.385,ZTOP-.05),(KX+.115,KY+.385,ZTOP-.045)),bx((KX-.145,KY-.42,ZTOP),(KX+.145,KY+.42,ZTOP+.01)))
    pocket=bx((KX+.05,KY-.36,ZTOP-.95),(KX+.20,KY+.36,ZTOP-.04))     # room for the dust shutter, swung down by the key
    g=c.cut(g,[slot,mouth,pocket])
    flap=c.paint(c.union([rbox((KX+.135,KY-.33,ZTOP-.86),(KX+.175,KY+.33,ZTOP-.12),.015,6),c.Y(KY-.375,KY+.375,KX+.158,ZTOP-.115,.035,12)]),'brass')
    lining=c.paint(bx((KX-.13,KY-.40,.19),(KX+.13,KY+.40,.23)),'bore')
    return c.union([g,flap,lining])
def pin():
    x0,x1,z0,z1=PX-BW/2,PX+BW/2,PZ-BH/2,PZ+BH/2;e=.03
    prof=lambda y,d:c.hull(*[bx((x0+d+(e if k else 0),y,z0+d+(0 if k else e)),(x1-d-(e if k else 0),y+1e-3,z1-d-(0 if k else e))) for k in(0,1)])
    g=c.hull(prof(TIP,.13),prof(TIP+.16,0),prof(TAIL[0]+.1,0))
    t=rbox((TX[0],TAIL[0],z0),(TX[1],TAIL[1],z1),.04,8);gus=c.hull(bx((x0+.03,TAIL[0]-.0,z0+.04),(x1-.03,TAIL[0]+.01,z1-.04)),bx((x0+.05,TAIL[0]+.1,z0+.04),(TX[1]-.05,TAIL[0]+.11,z1-.04)))
    pyc=KY+EC*math.sin(rad(45));xa=KX+EC*math.cos(rad(45));xb=KX+EC
    s=c.hull(*[c.Z(z0-1,z1+1,x,pyc,SL/2,20) for x in(xa-.02,xb+.02)]);sc=c.hull(*[c.Z(z1-.04,z1+.001,x,pyc,SL/2,20,SL/2+.04) for x in(xa-.02,xb+.02)])
    lt=c.hull(bx((x0+.16,TIP+.75,z1-.05),(x1-.16,TAIL[0]-.15,z1+.1)))                                          # shallow groove on top, as cast
    return c.cut(c.union([g,t,gus]),[s,sc,lt])
def key():
    zs=ZTOP+.015;zt=.34;w=.355;t=.085                             # blade in the plane x = KX, wide along y
    n=9;cut_=[.0,.09,.05,.13,.07,.02,.11,.06,.0];up=[(-w,zs+.1)];lz=np.linspace(zs-.45,zt+.45,n)
    L=[(-w,zs-.2)]+[(-w+d,z) for d,z in zip(cut_,lz)]+[(-w+.05,zt+.25),(-.10,zt)];Rr=[(w,zs-.2)]+[(w-d,z) for d,z in zip(cut_,lz)]+[(w-.05,zt+.25),(.10,zt)]
    out=[(y,z) for y,z in L]+[(y,z) for y,z in Rr[::-1]]+[(w,zs+.75),(-w,zs+.75)]
    pl=lambda pts,x0,x1:c.cs(pts).extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,KY],[0,1,0,0]],float))
    b=pl(out,KX-t,KX+t)
    for s,y0 in((1,.06),(-1,-.18)):b=b-rbox((KX+(t-.035 if s>0 else -t-.2),KY+y0-.05,zt-.2),(KX+(t+.2 if s>0 else -t+.035),KY+y0+.09,zs-.03),.015,6)   # milled grooves
    neck=c.hull(*[rbox((KX-a,KY-d,z0),(KX+a,KY+d,z0+.1),.03,6) for a,d,z0 in((.15,.46,zs),(.15,.46,zs+.5))])
    # head: flat rounded bow, wider at the top, dished on both sides, hole for the ring
    H0=zs+.42
    def bow(s,h,o=0):   # outline of circles in y,z
        q=[(-.62,H0+.42,.42),(.62,H0+.42,.42),(-.88,H0+1.75,.62),(.88,H0+1.75,.62),(0,H0+1.12,1.38)]
        return [c.X(KX+h,KX+h+1e-3,KY+y,z,r-s-o,28) for y,z,r in q]
    th=.29;head=c.hull(*bow(.12,-th),*bow(.03,-th+.05),*bow(0,-th+.14),*bow(0,th-.14),*bow(.03,th-.05),*bow(.12,th-1e-3))
    dish=[c.hull(*bow(.36,s*th*.80 if s>0 else -th*.80),*bow(.24,s*(th+.02))) for s in(-1,1)]
    ribs=[rbox((KX+s*(th-.03)-.04,KY-.5+.0,H0+.55+i*.22),(KX+s*(th-.03)+.04,KY+.5,H0+.62+i*.22),.025,6) for s in(-1,1) for i in range(4)]
    ring=c.X(KX-1,KX+1,KY,H0+2.0,.23,28);rch=[c.X(KX+s*(th*.80-.03),KX+s*(th*.80+.06),KY,H0+2.0,.22,28,.32) for s in(-1,1)]
    head=c.cut(c.union([c.cut(head,dish),*ribs,neck]),[ring,*rch])
    return c.union([c.paint(b,'steel'),c.paint(head-b,'plastic')])
LS=ZF-.30                                                          # seat of the lock screws under the ears
def solids_():
    """name: (solid in local cm, joint or turning axis, material)"""
    return {'conlock_stay':(stay(),((X0+X1)/2,(Y0+Y1)/2,ZT),'conlock_trim'),
     'conlock_stay_screws':(c.union([screw(x,y,ZB,1.25,.19,.34,.24,washer=.42) for x,y in SCREWS]),(sum(x for x,_ in SCREWS)/2,SCREWS[0][1],ZB),'steel'),
     'conlock_lock_body':(body(),(KX,KY,ZF),'conlock_diecast'),
     'conlock_lock_barrel':(barrel(),(KX,KY,ZTOP),'steel'),
     'conlock_lock_pin':(pin(),(PX,TIP,PZ),'steel'),
     'conlock_lock_screws':(c.union([screw(x,y,LS,1.0,.155,.26,.2,washer=.34) for x,y,_ in POSTS]),(sum(p[0] for p in POSTS)/2,sum(p[1] for p in POSTS)/2,LS),'steel'),
     'conlock_key':(key(),(KX,KY,ZTOP),'steel')}
# ---- CHECKS
def turn(g,deg,p,ax):
    """turned round an axis through p; ax 'y': + opens the lid (driver's side goes up), 'z': + is clockwise seen from above"""
    p=np.array(p,float);return g.translate(tuple(-p)).rotate((0,-deg,0) if ax=='y' else (0,0,-deg)).translate(tuple(p))
def shift(d):return EC*math.sin(rad(45))-EC*math.sin(rad(45-d))    # way of the pin when the key has turned d degrees
def checks(S):
    N=list(S);bad=0;vol=lambda a,b:abs((a^b).volume())
    def pairs(T,skip=(),tag=''):
        nonlocal bad;w=[]
        for i,a in enumerate(N):
            for b in N[i+1:]:
                v=vol(T[a],T[b])
                if v>1e-6 and (a,b) not in skip:w.append(f'{a} / {b} {v:.5f}')
        bad+=len(w);print(f'overlaps {tag}:','; '.join(w) or '0')
    pairs(S,tag='closed, unlocked')
    worst=0
    for d in range(0,91,5):
        T=dict(S);T['conlock_lock_pin']=S['conlock_lock_pin'].translate((0,-shift(d),0))
        for k in('conlock_lock_barrel','conlock_key'):T[k]=turn(S[k],d,(KX,KY,0),'z')
        for i,a in enumerate(N):
            for b in N[i+1:]:worst=max(worst,vol(T[a],T[b]))
    print(f'key turned 0..90 in steps of 5, pin driven by the cam 0..{shift(90):.3f}: largest overlap {worst:.6f}');bad+=worst>1e-6
    pairs(T,tag='locked')
    pn=T['conlock_lock_pin'].bounding_box();print(f'locked pin: tip y {pn[1]:.2f}, {BY[1]-pn[1]:.2f} inside the pocket, {pn[1]-(BY[1]-PD):.2f} before its floor; room above {PZ+PH/2-pn[5]:.3f} below {pn[2]-(PZ-PH/2):.3f}')
    v=vol(turn(S['conlock_stay'],3,(HX,0,HZ),'y'),T['conlock_lock_pin']);print(f'locked, lid lifted 3 degrees: pin and block overlap {v:.4f} (over 0 = the lock holds)');bad+=v<=0
    # lid parts turn, lock parts stay
    w=0
    for d in range(0,OPEN+1,4):
        for a in('conlock_stay','conlock_stay_screws'):
            g=turn(S[a],d,(HX,0,HZ),'y')
            for b in N[2:]:w=max(w,vol(g,S[b]))
    print(f'lid 0..{OPEN} in steps of 4 against the lock: largest overlap {w:.6f}');bad+=w>1e-6
    # strap through the slot: section of the strap in the plane of the slot, on the driver's side of the hinge
    side=0;ys=0;none=[]
    for d in range(0,OPEN+1,2):
        g=turn(S['conlock_stay'],d,(HX,0,HZ),'y')^bx((HX,SY-1,SZ-.005),(HX+4,SY+1,SZ+.005))
        g=[q for q in g.decompose() if q.volume()>1e-7]
        if not g:none.append(d);continue
        q=np.array([q.bounding_box() for q in g]);side=max(side,q[:,3].max()-SX,SX-q[:,0].min());ys=max(ys,q[:,4].max()-SY,SY-q[:,1].min())
    ok=not none and side<=SW/2-.0499 and ys<=SD/2-.0499;bad+=not ok
    print(f'strap in the slot, lid 0..{OPEN} in steps of 2: sideways at most {side:.3f} of {SW/2:.3f} (play {SW/2-side:.3f}), along y {ys:.3f} of {SD/2:.2f} (play {SD/2-ys:.3f}); lid positions without strap in the slot: {none or "none"}')
    # free zone under the slot, and a simple console: side walls, rear wall with the pin hole
    st=S['conlock_stay']^bx((-20,0,-12),(20,20,-.35));st=max(st.decompose(),key=lambda q:-q.bounding_box()[0]);bb=st.bounding_box()
    ring=c.Y(9.2,10.6,HX,HZ,4.7,160)-c.Y(9,11,HX,HZ,3.3,160);v1=(st-ring).volume();v2=(st^bx((-20,0,-12),(-9.0,20,2))).volume();bad+=(v1>1e-6)+(v2>1e-6)
    print(f'strap closed: middle radius {(RI+RO)/2:.3f}, {RO-RI:.3f} broad by {TY:.2f} thick, end at {AE:.1f} degrees; x from {bb[0]:.2f}, z down to {bb[2]:.2f}. Outside radius 3.3..4.7, y 9.2..10.6: {v1:.5f}; beyond x -9.0: {v2:.5f}')
    con={'passenger side wall':bx((-8.7,-11,-14),(-8.4,18,-.9)),'driver side wall':bx((8.4,-11,-14),(8.7,18,0)),'rear wall':c.cut(bx((-8.7,11.0,-6),(8.7,11.3,.4)),[bx((PX-HW/2,10,PZ-HH/2),(PX+HW/2,12,PZ+HH/2))])}
    for n,w in con.items():
        T=dict(S);T['conlock_lock_pin']=S['conlock_lock_pin'].translate((0,-TRAVEL,0));r={}
        for a in N[2:]:r[a]=max(vol(S[a],w),vol(T[a],w))
        for d in range(0,OPEN+1,4):
            for a in N[:2]:
                v=vol(turn(S[a],d,(HX,0,HZ),'y'),w)
                if v>r.get(a,0):r[a]=v;r[a+' at']=d
        o=[f'{a} {v:.4f}'+(f' (worst at lid {r[a+" at"]})' if a+' at' in r else '') for a,v in r.items() if not a.endswith(' at') and v>1e-6];bad+=len(o);print(f'console stand-in, {n}:','; '.join(o) or '0')
    for k in N[2:6]:
        b=S[k].bounding_box();print(f'{k}: x {b[0]:.2f}..{b[3]:.2f} y {b[1]:.2f}..{b[4]:.2f} z {b[2]:.2f}..{b[5]:.2f}')
    return bad
def anchors_():
    J={};r=lambda v:[round(float(q),4) for q in v];K=V(LO['key_hole']['center']);b='conlock.lock.key_hole'
    J[b]=dict(a='dash_console',b='conlock_lock_body',type='bore',on='',at=r(O+K),dir=[0,0,-1],size=1.9,src='estimate',note='sleeve of the lock in the collar on the back of the deck; all joints of the lock are measured from here')
    def j(i,a,b2,t,at,d,size,**x):J['conlock.lock.'+i]=dict(a=a,b=b2,type=t,on=b,at=r(V(at)-K),dir=d,size=size,**x,src='estimate')
    bd='conlock_lock_body';ba='conlock_lock_barrel';st='conlock_stay'
    for n,p in enumerate(POSTS,1):
        j(f'post.{n}','dash_console',bd,'face',p,[0,0,-1],.8,open=False);j(f'screw.{n}','dash_console','conlock_lock_screws','thread',p,[0,0,-1],.31);j(f'screw_head.{n}',bd,'conlock_lock_screws','rest',(p[0],p[1],LS),[0,0,-1],.68)
    j('barrel',bd,ba,'bore',(KX,KY,2.35),[0,0,1],2*PLUG,sink=2.4);j('key',ba,'conlock_key','bore',(KX,KY,ZTOP),[0,0,1],[.2,.72],sink=2.4)
    j('cam',ba,'conlock_lock_pin','rest',(KX+EC*math.cos(rad(45)),KY+EC*math.sin(rad(45)),PZ),[0,-1,0],.26,note='turns with the barrel, 90 degrees clockwise seen from above; pushes the pin 1.1 along -y')
    j('pin_guide',bd,'conlock_lock_pin','bore',(PX,YF,PZ),[0,-1,0],[BW,BH],sink=1.0);j('pin_hole','dash_console','conlock_lock_pin','bore',LO['pin_hole']['center'],[0,-1,0],[HW,HH],open=True)
    j('pocket',st,'conlock_lock_pin','bore',(PX,BY[1],PZ),[0,1,0],[PW,PH],open=True,note='only when locked: the pin goes 0.8 in')
    j('stay','conlock_lid_inner',st,'face',((X0+X1)/2,(Y0+Y1)/2,ZT),[0,0,-1],[round(X1-X0,2),2.0],open=False)
    for n,(x,y) in enumerate(SCREWS,1):j(f'stay_screw.{n}','conlock_lid_inner','conlock_stay_screws','thread',(x,y,ZT),[0,0,-1],.38);j(f'stay_screw_head.{n}',st,'conlock_stay_screws','rest',(x,y,ZB),[0,0,-1],.84)
    for n,(x,y) in enumerate(PINS,1):j(f'stay_pin.{n}','conlock_lid_inner',st,'bore',(x,y,ZT),[0,0,-1],.35,sink=.5)
    j('strap_slot','dash_console',st,'bore',(SX,SY,SZ),[0,0,1],[SW,SD],open=True,note=f'the strap slides through; it turns with the lid round x {HX}, z {HZ}')
    return J
def clean(o):
    """no zero-area triangles: melt very short edges, turn the edge of flat slivers"""
    bm=bmesh.new();bm.from_mesh(o.data)
    for _ in range(6):
        bad=[f for f in bm.faces if f.calc_area()<1e-7]
        if not bad:break
        sh=[e for f in bad for e in f.edges if e.calc_length()<1.5e-3]
        if sh:bmesh.ops.dissolve_degenerate(bm,dist=1.5e-3,edges=list(set(sh)))
        bad=[f for f in bm.faces if f.calc_area()<1e-7 and len(f.verts)==3];used=set();fl=[]
        for f in bad:
            e=max(f.edges,key=lambda q:q.calc_length())
            if not used&set(e.link_faces):fl.append(e);used|=set(e.link_faces)
        if fl:bmesh.ops.rotate_edges(bm,edges=fl,use_ccw=False)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(o.data);bm.free()
def build():
    S={k:(g.simplify(4e-4),o,mt) for k,(g,o,mt) in solids_().items()};P={}
    for k,(g,o,mt) in S.items():
        ob=c.make(k,g.translate(tuple(-v for v in o)),mt,lib.col,MATS,34);ob.location=O+V(o);P[k]=ob
    return P,{k:s[0] for k,s in S.items()}
if __name__=='__main__':
    P,S=build();T=bad=0
    for n,o in P.items():
        finalize(o);clean(o);bm=bmesh.new();bm.from_mesh(o.data);e=sum(not q.is_manifold for q in bm.edges);sh=[];todo=set(bm.faces)
        while todo:
            s=[todo.pop()];q=list(s)
            while q:
                for ed in q.pop().edges:
                    for f in ed.link_faces:
                        if f in todo:todo.remove(f);q.append(f);s.append(f)
            sh.append(len(s))
        vol=bm.calc_volume(signed=True);flip=sum(1 for q in bm.edges if not q.is_contiguous);tiny=sum(f.calc_area()<1e-8 for f in bm.faces);bm.free();t=sum(len(p.vertices)-2 for p in o.data.polygons);T+=t;want=2 if n.endswith('screws') else 1
        bad+=(tiny>0)+(e>0)+(len(sh)!=want)+(vol<=0)+(flip>0);print(f'{n:22}{t:7} tris  open or non-manifold edges {e}  turned faces {flip}  pieces {len(sh)}  zero-area {tiny}  volume {vol:.3f}')
    bad+=checks(S)
    if 'CONLOCK_SPEC' in os.environ:print('test spec, nothing written, problems',bad);sys.exit()
    json.dump(anchors_(),open(ROOT+'/spec/anchors_lock.json','w'),indent=1)
    f=WORK+'/x_conlock_lock.blend';bpy.data.libraries.write(f,set(P.values()),fake_user=True);print('SAVED',f,len(P),'objects',T,'triangles, problems',bad)
