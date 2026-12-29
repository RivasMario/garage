"""Trunk lid lock, its opener parts, and the door lock control module. Manual 4553, 4434, 4521, 4437, 4435.
From the drawings: shape and arrangement of the parts. Estimated: every size and position (spec/anchors_locks_trunk.json)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg
from csg import M,m,union,cut,rod,hull,ball,prism,paint,rev,thread,Y,X,Z
begin('x_locks');NAMES=[]
mat('trimfelt',(62,63,67),.85,0,'rubber',.35,uvs=.3);mat('paintgrey',(142,145,150),.36,.45,'cast',.04,uvs=.1,coat=.4);mat('relayblk',(52,54,58),.5,0,'rubber',.15,uvs=.3);mat('diecast',(150,150,148),.46,.7,'cast',.06,uvs=.3);mat('natural',(196,192,176),.5,0,'rubber',.1,uvs=.3)
mat('wgreen',(70,170,90),.45);mat('worange',(224,120,30),.45);mat('wyellow',(214,186,40),.45);mat('wblue',(40,90,190),.45);mat('wred',(180,34,36),.45);mat('wblack',(26,26,28),.5);mat('wwhite',(208,208,204),.45)
# ---------------- flat work
CS=m.CrossSection;RJ=m.JoinType.Round
def P(pts):
    c=CS([[(float(a),float(b)) for a,b in pts]]);return c if not c.is_empty() else CS([[(float(a),float(b)) for a,b in pts][::-1]])
def C(x,z,r,n=20):return CS.circle(r,n).translate((x,z))
def rnd(c,r,n=12):return c.offset(-r,RJ,2,n).offset(2*r,RJ,2,n).offset(-r,RJ,2,n)
def RR(x0,x1,z0,z1,r=.2,n=12):return P([(x0,z0),(x1,z0),(x1,z1),(x0,z1)]).offset(-r,RJ,2,0).offset(r,RJ,2,n)
def ch(*q,n=14):return CS.batch_hull([C(*k,n) for k in q])
def chain(q,n=20):return CS.batch_boolean([CS.batch_hull([C(*a,n),C(*b,n)]) for a,b in zip(q,q[1:])],m.OpType.Add)
def T3(c,h,R,o,**k):return c.extrude(h,**k).transform(np.c_[np.array(R,float).T,np.array(o,float)])
def xz(c,y0,y1):return T3(c,y1-y0,((1,0,0),(0,0,1),(0,1,0)),(0,y0,0))
def yz(c,x0,x1,**k):return T3(c,x1-x0,((0,1,0),(0,0,1),(1,0,0)),(x0,0,0),**k)
def xy(c,z0,z1):return c.extrude(z1-z0).translate((0,0,z0))
def fil(pts,r,n=4,closed_=False):
    p=[np.array(q,float) for q in pts];o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);w=math.acos(np.clip(u@v,-1,1))
        if w>3.1:o.append(b);continue
        t=min(r/math.tan(w/2),.49*np.linalg.norm(a-b),.49*np.linalg.norm(c-b));A=b+u*t;B=b+v*t
        for i in range(n+1):s=i/n;o.append(A*(1-s)**2+2*b*s*(1-s)+B*s*s)
    return o+[p[-1]]
def bent(pts,t,r=.25,n=4):
    """section of folded sheet, thickness t, along its middle line"""
    p=np.array(fil(pts,r,n));d=np.diff(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];e=np.vstack([d[:1],(d[1:]+d[:-1]),d[-1:]]);e/=np.linalg.norm(e,axis=1)[:,None]
    k=np.r_[1,1/np.maximum(.3,(e[1:-1]*d[1:]).sum(1)),1];q=np.c_[-e[:,1],e[:,0]]*(t/2*k)[:,None];return P(list(map(tuple,p+q))+list(map(tuple,(p-q)[::-1])))
def bx(x0,x1,y0,y1,z0,z1,b=.08):
    f=lambda i,j,k:M.cube((x1-x0-2*i,y1-y0-2*j,z1-z0-2*k)).translate((x0+i,y0+j,z0+k))
    return hull(f(0,b,b),f(b,0,b),f(b,b,0)) if b else f(0,0,0)
def emb(c,y0,y1,h,sl=.35):
    """stamped bead in a sheet that lies between y0 and y1, coming forward by h (back if h<0): (add, take away)"""
    t=y1-y0;s=1 if h>0 else -1;h=abs(h);e=.002;a,b=(y0,y1) if s>0 else (y1,y0);c2=c.offset(-sl,RJ,2,0)
    lay=lambda q,y:xz(q,y-e,y+e)
    H=lambda A,ya,B,yb:union([hull(lay(g,ya),lay(k,yb)) for g,k in zip(A.decompose(),B.decompose())])
    return H(c,b-s*.02,c2,a-s*(h-.002)),H(c.offset(-t*.9,RJ,2,0),b+s*.05,c2.offset(-t*.9,RJ,2,0),b-s*h)
def pp(ps,r,mt,n=6,k=4):return paint(csg.pipe(ps,r,n,k),mt)
def coil(a,b,r,w,turns,mt='steel',n=4,s=8):
    a=np.array(a,float);b=np.array(b,float);R=csg.basis(b-a);t=np.linspace(0,1,int(turns*s)+1)
    return paint(csg.pipe([a+(b-a)*q+R[:,0]*r*math.cos(2*math.pi*turns*q)+R[:,1]*r*math.sin(2*math.pi*turns*q) for q in t],w,n,raw=True),mt)
def hexbolt(p,d,r,L,sh,wa=1.4,mt='zinc'):
    """flange bolt: seat at p, head along d, threaded shank r=sh going L the other way with a pilot point"""
    p=np.array(p,float);d=np.array(d,float);return union([csg.bolt(p+d*.05*r,d,r,washer=wa,mat=mt),paint(rod(p+d*.05,p-d*.35,sh*.98,8),mt),thread(p-d*.3,p-d*(L-.25),sh,.2,mt,8),paint(rod(p-d*(L-.27),p-d*L,sh*.8,12,sh*.55),mt)])
def wallclip(x,y,z,r,ax,w=.7,mt='relayblk'):
    """strap round a cable or loom of radius r at (x,y,z) with its foot on the wall face y=WALL and a push-in stud"""
    a=np.array((x,y,z),float);u=np.array(ax,float);u/=np.linalg.norm(u);k=lambda s:a+u*s
    g=union([rod(k(-w/2),k(w/2),r+.1,18),Y(y,WALL-.13,x,z,.32,12),Y(WALL-.14,WALL-.01,x,z,.62,18),Y(WALL-.02,WALL+.5,x,z,.19,10),Y(WALL+.2,WALL+.5,x,z,.23,10,.12)])
    return paint(cut(g,[rod(k(-w),k(w),r-.02,16)]),mt)
def loom(ps,r,mt='tapeblk',k=6,n=9):
    """taped harness with visible turns of tape and cut end"""
    q=csg.spline(ps,k);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];S=np.arange(0,L[-1],.42);q2=[];R=[]
    for s in S:
        for ds,dr in((0,0),(.37,-.025)):
            if s+ds<L[-1]:q2.append([np.interp(s+ds,L,q[:,i]) for i in range(3)]);R.append(r+dr)
    return paint(csg.pipe(q2,lambda t:float(np.interp(t*(len(R)-1),range(len(R)),R)),n,raw=True),mt)
BIG=('lock_trunk_lid','lock_trunk_panel','lock_trunk_trim')
def split(o,L):
    """finalize() for the wide sheets, which keep longer edges"""
    bm=bmesh.new();bm.from_mesh(o.data)
    for _ in range(3):
        big=[e for e in bm.edges if e.calc_length()>L]
        if not big:break
        bmesh.ops.subdivide_edges(bm,edges=big,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data);bm.free()
def make(n,g,mt,o,ang=40):
    ob=csg.make(n,g.simplify(.006 if n in BIG else .002),mt,bpy.context.scene.collection,MATS,ang);ob['sys']='x_locks';split(ob,99 if n==BIG[0] else 16) if n in BIG else finalize(ob);o=V([float(q) for q in o])
    ob.data.transform(Matrix.Translation(-o));ob.location=o;NAMES.append(ob);return ob
# ---------------- places
WALL=322.;WT=.12;YF=319.0;TP=.18                                     # trunk side of the end panel, its thickness; front face and thickness of the lock plate
P1=(1.3,-1.35);P2=(-1.1,-1.9);SX=.6;SZ=.55;SR=.4                     # claw pivot, pawl pivot, striker bar
BL=((-3.8,.3),(4.3,-1.6));KC=(-20.,-13.);KB=((-21.75,-12.1),(-18.25,-13.9));KR=(-19.0,-11.7);LR=(.2,-5.6)
CZ=-5.9;CY=320.0;GR=(27.,308.,-9.);TF=((-12,2.85),(12,2.85),(-14.5,-16),(14.5,-16))
W1=(4.,-13.4);W2=(18.,-13.);HR=(9.,-10.5);HA=(-17.5,-4.6)           # cable clips, relay loom clip, actuator loom clip
slot=CS.batch_boolean([CS.batch_hull([C(SX,.3,.65,24),C(SX,1.8,.65,24)]),P([(-.05,1.8),(1.25,1.8),(1.55,3.4),(-.35,3.4)])],m.OpType.Add)
# ---------------- lock plate with its levers
def latch():
    y0,y1=YF,YF+TP;hat=bent([(-5.3,WALL-.1),(-1.86,WALL-.1),(-1.86,YF+.09),(2.71,YF+.09),(2.71,WALL-.1),(5.5,WALL-.1)],TP,.3)
    top=P([(-1.95,-1.15),(-1.95,2.2),(-1.3,2.9),(-.2,2.9),(1.4,2.7),(2.2,2.7),(2.85,1.7),(2.85,-3.3),(2.5,-4),(2.5,-6.8),(-.6,-6.8),(-1.5,-5.0),(-1.5,-1.15)])
    earl=rnd(P([(-5.2,1.1),(-3.4,1.2),(-1.6,2.0),(-1.6,-.95),(-5.2,-.95)]),.35);earr=rnd(P([(2.6,.6),(3.6,-.2),(5.4,-.5),(5.4,-2.75),(2.6,-3.25)]),.35)
    o=rnd(top+earl+earr,.12)-slot;g=xy(hat,-9,4)^xz(o,315,325)
    low=rnd(P([(-2.9,-1.35),(-1,-1.35),(-1,-4),(.6,-4),(.6,-6.75),(-.9,-6.75),(-2.5,-6.25),(-4.7,-6.7),(-5.75,-6.7),(-5.75,-5.35),(-4.7,-5.3),(-2.9,-5.05)]),.25);tng=RR(.8,2.2,-8.5,-6.5,.12)
    g=union([g,xz(low,y0,y1),xz(tng,y0,y1),bx(-5.76,-5.58,y0,320.95,-6.7,-5.35,.03)])
    g=union([g,hull(bx(-1.25,-.25,y0,y0+.1,2.74,2.9,0),bx(-1.1,-.35,y0+.9,y0+.95,2.62,2.78,0))])                                        # lip folded back at the top
    a,b=emb(rnd(P([(-1.1,-3.0),(2.0,-3.0),(2.0,-4.2),(.4,-5.3),(-.6,-5.3)]),.35),y0,y1,.1,.12);g=cut(union([g,a]),[b])
    F=[Y(y0-1,WALL+1,x,z,.36,20) for x,z in BL]+[bx(2.4,3.1,y0+.45,y0+1.1,-1.75,2.0,0)]                                                    # bolt holes, window for the claw
    F+=[xz(ch((-.25,-1.05+3.1,.13),(-1.0,-1.05+3.1,.13)),y0-1,y0+.5),Y(y0-1,y0+.6,2.05,-3.0+.6,.16),xz(ch((.9,-6.1,.14),(1.6,-6.1,.14)),y0-1,y0+.6)]
    F+=[X(-6,-5,CY,CZ,.32,16),bx(-6,-5,CY-.32,CY+.32,-7,CZ,0)]                                                                              # fork for the cable end
    g=cut(g,F);bk=ch((*P1,1.0),(*P2,.75),(1.35,-4.2,.65),(-1.35,.9,.45),(2.15,.9,.45))-slot;g=union([g,cut(xz(bk,320.3,320.45),[Y(320,321,.3,-3.4,.35)])])
    x=[]
    for (a,c),r in((P1,.33),(P2,.3)):                                                                                                      # riveted pivots, ring-shaped heads
        x+=[Y(y0,320.7,a,c,r,20),rev([(0,y0-.12),(.2,y0-.12),(.3,y0-.2),(.42,y0-.2),(.58,y0-.08),(.6,y0+.02),(0,y0+.02)],(a,0,c),(0,1,0),24),Y(320.44,320.6,a,c,.5,20,.42)]
    x+=[Y(y1-.01,319.58,*P1,.52,20),Y(319.97,320.31,*P1,.52,20)]
    x+=[Y(y0-.08,319.42,a,c,.13,10) for a,c in((-2.45,-2.05),(-2.45,-4.35))]+[Y(y0-.1,y0,a,c,.2,14,.28) for a,c in((-2.45,-2.05),(-2.45,-4.35))]
    g=paint(union([g]+x),'zinc')
    lv=[xz(chain([(*P2,.48),(-1.3,-4.6,.34),(-1.3,-5.6,.32)]),319.38,319.52),cut(bx(-1.78,-1.63,319.38,320.45,-6.45,-5.35,.02),[bx(-2,-1.5,CY-.13,CY+.13,-7,CZ+.1,0)]),bx(-1.78,-1.3,319.38,319.52,-6.3,-5.4,.02)]
    lv+=[xz(chain([(*P2,.45),(.22,-2.2,.2)])+chain([(*P2,.4),(-1.9,-3.2,.26)]),319.6,319.95),Y(319.7,320.24,-1.9,-3.2,.12,10)]              # pawl
    kl=xz(chain([(1.35,-4.2,.42),(*LR,.42)]),320.5,320.62)-Y(320,321,*LR,.21,16);lv+=[kl,Y(320.4,320.75,1.35,-4.2,.2,14)]                    # lever the key's rod works on
    return union([g]+[paint(q,'steel') for q in lv]+[coil((-.75,320.12,-2.3),(1.1,320.12,-3.9),.17,.05,8),paint(union([Y(319.8,320.31,1.1,-3.9,.1,8),Y(319.8,320.31,-.75,-2.3,.1,8)]),'steel')])
make('lock_trunk_latch',latch(),'zinc',(0,WALL,-.65))
cl=chain([(*P1,.72),(1.6,.3,.42),(1.2,1.33,.38),(.1,1.36,.33)],24)+chain([(*P1,.72),(.6,-.33,.4),(-.15,-.27,.3)],24)+chain([(*P1,.72),(.8,-2.2,.32)],24)
make('lock_trunk_claw',xz(rnd(cl,.09)-C(SX,SZ,SR+.05,28)-C(*P1,.35,20),319.6,319.95),'steel',(P1[0],319.78,P1[1]))
# ---------------- actuator: solenoid in its bracket
def actuator():
    y=319.19;w=.14;web=xz(RR(-11.7,-1.95,-4.8,-1.5,.25),y,y+w);x=-11.7
    br=union([web,cut(yz(bent([(y+w/2,-1.6),(y+w/2,-4.73),(321.6,-4.73),(321.6,-4.3)],w,.2),x,-4.3),[bx(-4.9,-4,320.6,322,-5,-4,0)]),xy(bent([(-10.5,y+w/2),(x+.07,y+w/2),(x+.07,321.5)],w,.2),-4.75,-1.5)])
    F=[Y(318,320,a,c,.15,12) for a,c in((-2.45,-2.05),(-2.45,-4.35))]+[Y(319,319.5,-11.0,-2.3,.17,12)]+[xz(RR(-4.4,-3.1,c,c+.16,.06,8),319,319.5) for c in(-3.55,-2.95,-2.35)]
    F+=[xz(RR(-5.9,-5.1,-3.9,-2.5,.1,8)-RR(-5.75,-4.9,-3.72,-2.68,.08,8),319,319.5)]
    g=paint(cut(br,F),'zinc');zc=-3.27;yc=320.5;yk=[bx(-10.3,-5.3,yc-.75,yc+.75,-4.665,-4.48,.03),bx(-10.3,-5.3,yc-.75,yc+.75,-2.05,-1.87,.03),bx(-10.3,-10.1,yc-.75,yc+.75,-4.6,-1.9,.03),bx(-5.5,-5.3,yc-.75,yc+.75,-4.6,-1.9,.03)]
    o=[g,paint(union(yk),'steel'),paint(X(-10.1,-9.9,yc,zc,1.17,20)+X(-5.7,-5.5,yc,zc,1.17,20),'natural'),paint(rev([(0,-9.95),(1.0,-9.95),(1.02,-9.8),(1.02,-8.4),(1.05,-8.35),(1.05,-7.2),(1.02,-7.15),(1.02,-5.65),(0,-5.65)],(0,yc,zc),(1,0,0),20),'tapeblk')]
    o+=[paint(X(-5.31,-3.5,yc,zc,.34,20),'steel'),paint(X(-3.95,-3.8,yc,zc,.62,20),'steel'),coil((-5.28,yc,zc),(-3.92,yc,zc),.47,.055,5),paint(cut(union([xz(chain([(-3.6,zc,.3),(-1.9,-3.2,.27)]),320.02,320.14),bx(-3.75,-3.35,320.02,320.6,zc-.28,zc+.28,.04)]),[Y(319,321,-1.9,-3.2,.14,12)]),'steel')]
    o+=[paint(union([Y(319.1,319.3,-9.2,-4.0+.0,.2,12),Y(319.3,319.85,-9.2,-4.0,.3,12)]),'steel')]
    s=bx(-12.75,-11.62,319.95,321.05,-4.05,-2.65,.07);s=cut(union([s,bx(-12.6,-11.7,320.2,320.8,-2.7,-2.45,.04)]),[bx(-13,-11.95,320.1,320.9,-3.9,-2.8,0),bx(-13,-11.95,320.32,320.68,-3,-2.6,0)])
    o+=[paint(s,'relayblk')]+[paint(bx(-12.6,-11.8,320.42,320.58,q-.04,q+.04,0),'brass') for q in(-3.62,-3.1)]
    o+=[pp([(-10.05,320.9,-2.2),(-10.7,321.0,-2.3),(-11.3,320.8,-2.9),(-11.66,320.6,-3.1)],.09,'wred',6,4),pp([(-10.05,320.9,-4.3),(-10.8,321.0,-4.1),(-11.66,320.6,-3.6)],.09,'wblack',6,4)]
    return union(o)
make('lock_trunk_actuator',actuator(),'zinc',(-2.45,319.19,-3.2))
def plugx(x,y,z,s,hy,hz,L,wires,ends,lm,lr,fl,pins=()):
    """wire connector whose mating end is at x and which sits L long towards s (+1/-1). wires: [(dy,dz,colour)], ends: way of the wires to the loom"""
    q=lambda a,b:(min(x+s*a,x+s*b),max(x+s*a,x+s*b));o=[bx(*q(0,L),y-hy,y+hy,z-hz,z+hz,.05),bx(*q(.85,L-.1),y-hy-.1,y+hy+.1,z-hz-.1,z+hz+.1,.06)]
    o+=[hull(bx(*q(.1,.2),y-.16,y+.16,z+hz-.02,z+hz+.05,0),bx(*q(.95,1.1),y-.16,y+.16,z+hz+.04,z+hz+.24,0)),bx(*q(.95,L-.15),y-.16,y+.16,z+hz,z+hz+.27,.03),bx(*q(L-.45,L-.2),y-.3,y+.3,z+hz+.08,z+hz+.33,.04)]
    g=cut(union(o),[bx(*q(-.1,.95),y+a-.1,y+a+.1,z+b-.16,z+b+.16,0) for a,b in pins]);o=[paint(g,'natural')]
    for a,b,c in wires:o+=[paint(X(x+s*(L-.05),x+s*(L+.16),y+a,z+b,.15,10),'wblue'),pp([(x+s*(L-.1),y+a,z+b),(x+s*(L+.5),y+a,z+b)]+ends(a,b),.095,c,6,4)]
    return o+[loom(lm,lr)]+fl
make('lock_trunk_actuator_plug',union(plugx(-12.0,320.5,-3.35,-1,.36,.5,1.9,[(0,.25,'wred'),(0,-.25,'wblack')],lambda a,b:[(-15.0,320.75,-3.7+b*.5),(-15.6,321.0,-4.0+b*.35)],[(-15.3,320.9,-3.85),(-16.2,321.2,-4.35),(-17.5,321.35,-4.6),(-19,321.35,-4.7),(-20.6,321.35,-4.7)],.2,[wallclip(HA[0],321.35,HA[1],.21,(1,0,-.04))],[(0,.25),(0,-.25)])),'natural',(-12.0,320.5,-3.35))
make('lock_trunk_bolts',union([hexbolt((x,WALL-.2,z),(0,-1,0),.52,1.6,.3,1.45) for x,z in BL]),'zinc',(BL[1][0],WALL-.2,BL[1][1]))
# ---------------- relay on the tongue of the lock plate
def relay():
    b=bx(-.7,3.3,315.95,318.72,-10.3,-7.0,.14);sl=bx(.45,2.55,318.6,319.52,-9.1,-7.0,.07)
    g=union([b,sl,bx(3.2,4.15,316.3,318.4,-9.9,-7.75,.07),bx(3.3,4.0,317.05,317.65,-7.8,-7.45,.04)])
    F=[bx(.76,2.24,YF-.04,YF+TP+.04,-8.85,-6.9,0),bx(3.45,4.3,316.45,318.25,-9.75,-7.9,0),bx(3.45,4.3,317.17,317.53,-8,-7.6,0)]
    F+=[xz(RR(.95,2.05,-8.75,-7.35,.05,8)-RR(1.1,1.9,-8.8,-7.5,.05,8),319.3,319.7),bx(1.1,1.9,319.42,320,-8.3,-7.4,0)]                       # spring hook of the sleeve
    F+=[bx(-.2,2.8,315.9,315.99,-9.4,-7.7,.0)]
    return union([paint(cut(g,F),'relayblk')]+[paint(bx(3.3,4.0,317.35+a-.04,317.35+a+.04,c-.13,c+.13,0),'brass') for a,c in RP])
RP=[(a,c) for a in(-.48,.48) for c in(-9.25,-8.4)]
make('lock_trunk_relay',relay(),'relayblk',(1.5,YF+.09,-7.0))
make('lock_trunk_relay_plug',union(plugx(3.5,317.35,-8.825,1,.85,.87,2.0,[(a,c+8.825,k) for (a,c),k in zip(RP,('worange','worange','wred','wred'))],lambda a,b:[(6.8,318.6+a*.4,-9.6+b*.35),(7.3,319.8+a*.22,-10.1+b*.22)],[(7.1,319.3,-9.9),(7.6,320.5,-10.25),(9,321.3,-10.5),(11,321.3,-10.5),(12.4,321.3,-10.5)],.27,[wallclip(HR[0],321.3,HR[1],.28,(1,0,0))],[(a,c+8.825) for a,c in RP])),'natural',(3.5,317.35,-8.825))
# ---------------- opener cable, rod, key cylinder
def cable():
    o=[paint(ball((-1.34,CY,CZ),.27,14),'steel'),pp([(-7,CY,CZ),(-4,CY,CZ),(-1.4,CY,CZ)],.075,'steel',8,3)]
    fe=[(0,-7.7),(.36,-7.7),(.42,-7.6),(.42,-7.3),(.36,-7.22),(.42,-7.14),(.42,-6.9),(.36,-6.82),(.42,-6.74),(.42,-6.3),(.5,-6.2),(.5,-5.8),(.3,-5.79),(.3,-5.55),(.5,-5.54),(.5,-5.3),(.36,-5.15),(.2,-5.1),(.2,-4.9),(0,-4.9)]
    o+=[paint(rev(fe,(0,CY,CZ),(1,0,0),20),'relayblk')]
    ps=[(-7.6,CY,CZ),(-9.1,CY,-6.5),(-10.4,320.25,-9.1),(-8.9,320.75,-12.1),(-5,320.9,-13.4),(4,320.9,-13.4),(11,320.9,-13.3),(18,320.9,-13.0),(24,320.1,-11.6),(26.6,316.5,-9.7),(27,312,-9),(27,308.6,-9),(27,307.4,-9),(27,305.6,-9)]
    o+=[pp(ps,.3,'rubbersh',10,5),wallclip(W1[0],320.9,W1[1],.3,(1,0,0),.9),wallclip(W2[0],320.9,W2[1],.3,(1,-.03,.07),.9)]
    o+=[paint(rev([(.25,309.0),(.6,309.0),(.95,308.35),(1.25,308.3),(1.25,308.09),(.98,308.08),(.98,307.92),(1.2,307.91),(1.0,307.6),(.55,306.9),(.25,306.9)],(GR[0],0,GR[2]),(0,1,0),24),'rubber'),paint(Y(305.0,305.7,27,-9,.36,14),'zinc'),pp([(27,305.1,-9),(27,304.6,-9),(27,304.3,-9)],.075,'steel',8,3)]
    return union(o)
make('lock_trunk_cable',cable(),'rubbersh',(-5.67,CY,CZ))
rp=[(LR[0],320.33,LR[1]),(LR[0],321.15,LR[1]),(-1.7,321.15,-6.7),(-9,321.15,-9.0),(-17,321.15,-11.5),(KR[0],321.15,KR[1]),(KR[0],320.3,KR[1])]
rb=paint(csg.pipe(np.array(fil(rp,.45,4)),.19,12,raw=True),'zinc')
make('lock_trunk_rod',union([rb]+[paint(union([Y(y1,320.93,x,z,.36,16),hull(Y(320.85,321.3,x,z,.3,12),Y(320.9,321.3,x-.6*s,z-.25*s,.27,12))]),'natural') for x,z,y1,s in((*LR,320.63,1),(*KR,320.66,-1))]),'zinc',(LR[0],320.56,LR[1]))
def keycyl():
    x,z=KC;fl=ch((x,z,1.55),*[(a,b,.75) for a,b in KB]);o=[xz(fl,WALL+WT,WALL+WT+.35),rev([(0,322.4),(1.45,322.4),(1.45,323.4),(1.3,323.6),(1.3,325.6),(0,325.6)],(x,0,z),(0,1,0),32),hull(bx(x-.35,x+.35,322.2,325,z-1.7,z-1.2,.05),bx(x-.2,x+.2,322.2,324.4,z-1.75,z-1.2,.05))]
    o+=[Y(322.3,323.3,a,b,.55,16) for a,b in KB];g=paint(cut(union(o),[Y(321,324,a,b,.32,16) for a,b in KB]),'diecast')
    f=paint(cut(rev([(0,325.4),(1.42,325.4),(1.42,326.1),(1.3,326.25),(1.05,326.25),(1.0,326.12),(0,326.12)],(x,0,z),(0,1,0),36),[bx(x-.08,x+.08,325.6,327,z-.48,z+.48,0),bx(x-.13,x+.13,326.02,327,z-.55,z+.55,0)]),'alu')
    l=cut(union([Y(320.35,322.6,x,z,.4,18),Y(320.35,320.5,x,z,.52,6),xz(chain([(x,z,.6),(*KR,.42)]),320.5,320.65)]),[Y(320,321,*KR,.21,16)])
    return union([g,f,paint(l,'zinc'),paint(bx(x-.07,x+.07,325.55,325.7,z-.47,z+.47,0),'bore')])
make('lock_trunk_key_cylinder',keycyl(),'diecast',(KC[0],WALL+WT,KC[1]))
make('lock_trunk_key_bolts',union([hexbolt((x,WALL-.01,z),(0,-1,0),.46,1.3,.28,1.45) for x,z in KB]),'zinc',(KB[0][0],WALL,KB[0][1]))
# ---------------- lid with striker
LZ=4.95;SB=((-1.35,319.75),(2.55,319.75))
def striker():
    base=cut(xy(rnd(ch((SB[0][0],SB[0][1],.85),(SB[1][0],SB[1][1],.85))+RR(-.45,1.65,317.4,322.1,.4),.3),4.70,4.885),[Z(4,6,x,y,.36,18) for x,y in SB])
    a,b=318.3,321.2;w=csg.pipe(np.array(fil([(SX,a,4.8),(SX,a,SZ),(SX,b,SZ),(SX,b,4.8)],.55,6)),SR,16,raw=True)
    return union([paint(base,'zinc'),paint(w,'steel')]+[paint(Z(4.55,4.72,SX,y,.5,18,.62),'steel') for y in(a,b)])
make('lock_trunk_striker',striker(),'zinc',(SX,319.75,4.885))
make('lock_trunk_striker_bolts',union([hexbolt((x,y,4.69),(0,0,-1),.46,1.25,.3,1.45) for x,y in SB]),'zinc',(SB[0][0],SB[0][1],4.70))
def lid():
    t=.12;sk=bent([(302.2,7.42),(300.2,7.62),(300.4,7.9),(310,7.75),(318,7.15),(323,6.5),(325.6,5.9),(325.9,LZ),(311.5,LZ),(309.6,7.3),(306.0,7.45)],t,.35,4)
    g=yz(sk,-25,25,n_divisions=9)
    def crown(p):
        w=min(1,max(0,(p[2]-LZ-.3)/1.0));return (p[0],p[1],p[2]+w*.9*(1-(p[0]/25)**2))
    g=g.warp(crown);n=[Z(LZ+.05,LZ+.6,x,y,.55,6) for x,y in SB];pad=xy(RR(-2.7,3.9,317.0,322.6,.5),LZ-.06,LZ+.14)
    g=union([g,pad]+n);h=[Z(LZ-1,LZ+1.2,x,y,.32,16) for x,y in SB]+[xy(ch((x,318,1.1),(x*1.22,318,1.1)),LZ-1,LZ+1) for x in(-15,-8.5,8.5,15)]
    return paint(cut(g,h),'paintgrey')
make('lock_trunk_lid',lid(),'paintgrey',(0,300.2,7.6))
# ---------------- end panel of the trunk opening
def panel():
    y0,y1=WALL,WALL+WT;ym=WALL+WT/2;side=xy(bent([(-29.9,319.8),(-29.9,ym),(30,ym),(30,GR[1]),(24.6,GR[1]),(24.6,GR[1]+1)],WT,.7),-24,4)
    g=side-yz(P([(300,-3),(309.5,-3),(320.5,3.8),(320.5,9),(300,9)]),-40,40)
    g=union([g,yz(bent([(y0+.06,1),(y0+.06,3.94),(325.2,3.94),(325.2,2.7)],WT,.35),-29.9,30),yz(bent([(y0+.06,-20),(y0+.06,-23.94),(309,-23.94)],WT,.6),-29.9,30)])
    E=[ch((-25,-19.5,.8),(23,-19.5,.8)),ch((-26.5,-9,.8),(-26.5,.5,.8)),ch((22.5,-7.5,.8),(22.5,.5,.8)),ch((14.5,-8,.8),(14.5,-.5,.8)),RR(-12.5,-11,-13.5,-15.6,.3) if 0 else ch((-24.5,-16.8,.6),(-19,-16.8,.6))]
    for c in E:a,b=emb(c,y0,y1,.4,.45);g=cut(union([g,a]),[b])
    nuts=[Y(y1-.02,y1+.6,x,z,.62,6) for x,z in BL];g=union([g]+nuts)
    F=[Y(320,324,x,z,.32,16) for x,z in BL]+[Y(320,324,x,z,.36,14) for x,z in KB]+[Y(320,324,*KC,.75,24)]+[Y(320,324,x,z,.24,12) for x,z in(W1,W2,HR,HA)]+[Y(320,324,x,z,.3,12) for x,z in TF]
    F+=[Y(307,309,GR[0],GR[2],1.0,28)]+[xz(ch((a,b,r),(c,d,r),n=20),320,324) for a,b,c,d,r in((-26.5,-14,-26.5,-15,.7),(8.5,-3,8.5,-6.5,1.1),(20,-16.5,24,-16.5,.6),(-8.5,-16.2,-5.5,-16.2,.9),(5,-16.2,8,-16.2,.9))]
    seal=yz(C(323.75,4.36,.4,10)+RR(323.35,324.15,3.99,4.2,.05,8),-29.8,29.9)-yz(C(323.75,4.4,.26,8),-31,31)
    return union([paint(cut(g,F),'paintgrey'),paint(seal,'rubber')])
make('lock_trunk_panel',panel(),'paintgrey',(0,WALL,-10))
# ---------------- trim over the lock
def trim():
    t=.25;yf=317.0;y0,y1=yf-t/2,yf+t/2
    g=yz(bent([(WALL-.14,3.55),(WALL-.14,1.8),(yf,.9),(yf,-18),(318.1,-18.2)],t,.5,5),-17,17)
    prof=P([(WALL-.02,3.55),(WALL-.02,1.85),(yf+1.2,1.15),(yf+1.2,-18.2),(yf-.05,-18.2),(yf-.05,.85),(WALL-.2,1.75),(WALL-.2,3.55)]);g=union([g]+[yz(prof,x,x+.25) for x in(-17,16.75)])
    a,b=emb(RR(-6.2,9.6,-12.6,-4.8,1.6),y0,y1,1.75,.9);g=cut(union([g,a]),[b])
    for x,z in TF[2:]:a,b=emb(C(x,z,2.0,28),y0,y1,-(WALL-.01-y1),.95);g=cut(union([g,a]),[b])
    a,b=emb(ch((-14.8,-2,.7),(-14.8,-12,.7)),y0,y1,.3,.3);g=cut(union([g,a]),[b]);a,b=emb(ch((13.6,-2,.7),(13.6,-12,.7)),y0,y1,.3,.3);g=cut(union([g,a]),[b])
    F=[xz(RR(-2.9,3.9,.1,6,.6),300,330)]+[Y(300,330,x,z,.3,16) for x,z in TF];return cut(g,F)
make('lock_trunk_trim',trim(),'trimfelt',(0,WALL-.02,2.85))
def pin(x,z,seat):
    """push-in fastener: wide washer head, cross slot, split shank with barbs behind the panel"""
    g=rev([(0,seat-.42),(.45,seat-.42),(.55,seat-.32),(.58,seat-.12),(.64,seat-.1),(.64,seat-.01),(.24,seat-.01),(.24,WALL+WT+.12),(.285,WALL+WT+.18),(.27,WALL+WT+.5),(.14,WALL+1.3),(0,WALL+1.3)],(x,0,z),(0,1,0),20)
    return cut(g,[bx(x-.3,x+.3,seat-.6,seat-.27,z-.05,z+.05,0),bx(x-.05,x+.05,seat-.6,seat-.27,z-.3,z+.3,0),bx(x-.05,x+.05,WALL+.2,WALL+1.4,z-.5,z+.5,0)])
make('lock_trunk_trim_fasteners',paint(union([pin(x,z,WALL-.27 if z>0 else WALL-.26) for x,z in TF]),'relayblk'),'relayblk',(TF[0][0],WALL-.27,TF[0][1]))
# ---------------- door lock control module under the dash
MX,MY,MZ=json.load(open(ROOT+"/spec/anchors_locks_trunk.json"))["module.bracket"]["at"];FW=58.05;BZ=MZ-2.7;LC=MZ-6.0
def bracket():
    t=.15;yp=59.13;g=yz(bent([(FW+.075,MZ-9.9),(FW+.075,MZ-8.9),(yp,MZ-8.0),(yp,MZ),(MY+1,MZ)],t,.45,5),MX-1.75,MX+1.75)
    o=rnd(P([(MX-1.75,MY-2),(MX+1.75,MY-2),(MX+1.75,50),(MX-1.75,50)]),.1);bl=[RR(MX+s*.95-.35,MX+s*.95+.35,MY-3,MY+1,.15) for s in(-1,1)]
    g=g^union([xy(o+bl[0]+bl[1],MZ-.3,MZ+.3),bx(MX-2,MX+2,50,MY-3,MZ-12,MZ+1,0)])
    rib=P([(yp,MZ),(MY-2.4,MZ),(MY-2.6,MZ-.45),(yp+1.6,MZ-.6),(yp+.55,MZ-1.7),(yp+.45,MZ-7.2),(yp,MZ-7.6)]);g=union([g]+[yz(rib,MX+s*1.68-.07,MX+s*1.68+.07) for s in(-1,1)])
    a,b=emb(ch((MX,MZ-4.3,.45),(MX,MZ-4.9,.45)),yp-.075,yp+.075,.15,.12);g=union([g,Y(FW,yp,MX,BZ,.6,24)])
    return paint(cut(g,[Y(50,62,MX,BZ,.36,20),Y(58.6,60.6,MX,LC,.24,12)]+[Z(MZ-1,MZ+1,MX,q,.45,20) for q in(61.53,)]),'zinc')
make('lock_module_bracket',bracket(),'zinc',(MX,FW,BZ))
make('lock_module_bracket_bolt',hexbolt((MX,59.22,BZ),(0,1,0),.52,59.22-FW-.005,.3,1.4),'zinc',(MX,59.205,BZ))
CV=[(a*.38,b) for b in(-.33,.33) for a in range(-3,4)]
def module():
    zt=MZ-.4;b=[bx(MX-1.8,MX+1.8,MY-1.7,MY+1.7,zt-5.2,zt,.2),bx(MX-1.86,MX+1.86,MY-1.76,MY+1.76,zt-4.75,zt-4.45,.06),bx(MX-1.5,MX+1.5,MY-.8,MY+.8,zt-6.65,zt-5,.06),bx(MX-.25,MX+.25,MY+.7,MY+.95,zt-6.0,zt-5.75,.04)]
    b+=[bx(MX+s*.95-.62,MX+s*.95+.62,MY-1.35,MY+1.4,zt-.1,MZ+.36,.09) for s in(-1,1)];F=[bx(MX+s*.95-.39,MX+s*.95+.39,MY-2,MY+1.12,MZ-.12,MZ+.12,0) for s in(-1,1)]
    F+=[bx(MX+s*.95-.22,MX+s*.95+.22,MY-2,MY-.2,MZ+.1,MZ+.5,0) for s in(-1,1)]+[bx(MX-1.35,MX+1.35,MY-.65,MY+.65,zt-8,zt-5.6,0),bx(MX-1.35,MX+1.35,MY+1.67,MY+2,zt-3.9,zt-1.3,0)]
    return union([paint(cut(union(b),F),'relayblk')]+[paint(bx(MX+a-.05,MX+a+.05,MY+c-.05,MY+c+.05,zt-6.5,zt-5.5,0),'brass') for a,c in CV])
make('lock_module',module(),'relayblk',(MX,MY,MZ))
def mplug():
    zt=MZ-5.75;zb=zt-2.9;g=bx(MX-1.72,MX+1.72,MY-1.02,MY+1.02,zb,zt,.08)
    lt=[hull(bx(MX-.3,MX+.3,MY+1.0,MY+1.12,zt-.5,zt-.3,0),bx(MX-.3,MX+.3,MY+1.05,MY+1.32,zt-1.9,zt-1.7,0)),bx(MX-.3,MX+.3,MY+.98,MY+1.3,zt-2.3,zt-1.7,.04)]
    core=bx(MX-1.3,MX+1.3,MY-.6,MY+.6,zb+.3,zt-.35,.03)                                               # terminal block inside the hood
    g=cut(g,[bx(MX-1.53,MX+1.53,MY-.83,MY+.83,zt-1.35,zt+.2,0),bx(MX-.28,MX+.28,MY+.8,MY+.98,zt-.9,zt+.2,0)]);g=cut(union([g,core]+lt),[bx(MX+a-.08,MX+a+.08,MY+c-.08,MY+c+.08,zt-1.2,zt,0) for a,c in CV]+[Z(zb-1,zb+.2,MX+a,MY+c,.15,8) for a,c in CV])
    o=[paint(g,'natural')];k=[(0,'wred'),(1,'wgreen'),(2,'wblue'),(3,'wyellow'),(5,'worange'),(8,'wblack'),(10,'wwhite'),(12,'wgreen')]
    for i,c in k:a,q=CV[i];o.append(pp([(MX+a,MY+q,zb+.3),(MX+a,MY+q,zb-.35),(MX+a*.55,MY+q*.6,zb-1.1),(MX+a*.22,MY+q*.4-.1,zb-1.9)],.09,c,6,4))
    z=LC;o.append(loom([(MX,MY-.05,zb-1.6),(MX,MY-.4,zb-2.4),(MX,MY-2.2,zb-3.6),(MX,MY-4.6,zb-3.2),(MX,60.23,zb-1.2),(MX,59.83,zb+.6),(MX,59.83,z),(MX,59.83,z+1.3)],.34))
    w=59.205;c=cut(union([Z(z-.4,z+.4,MX,59.83,.44,18),Y(w+.01,59.63,MX,z,.3,12),Y(w+.01,w+.12,MX,z,.6,18),Y(58.63,w+.1,MX,z,.19,10)]),[Z(z-1,z+1,MX,59.83,.32,16)]);return union(o+[paint(c,'relayblk')])
make('lock_module_plug',mplug(),'natural',(MX,MY,MZ-6.0))
# ---------------- save
for o in NAMES:o.data.calc_loop_triangles();print(f'{o.name:28s}{len(o.data.loop_triangles):6d}')
print('TRIANGLES',sum(len(o.data.loop_triangles) for o in NAMES))
bpy.data.libraries.write(WORK+'/x_locks_trunk.blend',set(NAMES),fake_user=True)
