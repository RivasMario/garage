"""Rear brake caliper, driver's side. Built in the caliper's own frame (x across the car, U away from the axle, T up along the disc edge)
and put on the car with hp.RC. Shapes after manual 554363494, 554859008, 556310084."""
from ch import *
import json
from csg import *
from csg import bolt as hexb,pipe as cpipe
mat('rcal_copper',(186,112,74),.34,.9,'cast',.06,uvs=.5);mat('rcal_seal',(38,36,35),.6,0,'rubber',.25,uvs=.4)
mat('rcal_iron',(112,111,108),.52,.6,'cast',.5,uvs=.35);mat('rcal_shim',(172,174,176),.3,.9)
C0=np.array(hp.RC(0,0,0));AX=np.c_[np.array(hp.RC(1,0,0))-C0,np.array(hp.RC(0,1,0))-C0,np.array(hp.RC(0,0,1))-C0]
def loc(w):return AX.T@(np.array(w,float)-C0)
def dloc(w):return AX.T@np.array(w,float)
def W(p):return [round(float(v),3) for v in C0+AX@np.array(p,float)]
def D(d):d=AX@np.array(d,float);return [round(float(v),3) for v in d/np.linalg.norm(d)]
col=bpy.context.scene.collection;G={}
def put(name,g,mt,ang=36):
    if name not in('rear_brake_caliper','rear_brake_caliper_support'):g=g.simplify(.004)
    G[name]=g;make(name,g.transform(np.c_[AX,C0]),mt,col,MATS,ang)
def bx(x0,x1,u0,u1,t0,t1):return M.cube((x1-x0,u1-u0,t1-t0)).translate((x0,u0,t0))
def XP(pts,x0,x1,bev=0):return prism(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0),bev)              # outline (U,T) along x
def UP(c,u0,u1):return place(c.extrude(u1-u0),(0,u0,0),(0,1,0),(1,0,0))                    # outline (x,-T) along U
def ring(x0,x1,U,T,r0,r1,n=32):return X(x0,x1,U,T,r1,n)-X(x0-1,x1+1,U,T,r0,n)
def fX(prof,U,T,rd=0):return f_rev(prof,(0,U,T),(1,0,0),rd)
def fXP(pts,x0,x1,rd):return f_prism(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0),rd)
# ---------------------------------------------------------------- hardpoints in the local frame
DI,DO=hp.RD['ring_x'];DR=hp.RD['od']/2;EI,EO=hp.RC_EAR;SO=hp.RC_SUPPORT[1]
BL=[loc(p) for p in hp.RC_BOLTS];EU,ET=BL[1][1],BL[1][2];TR=hp.RC_BOLT['thread']/2
GAP,FR,BK,SH=.02,.5,.5,.06
P_IN=(DI-GAP,DI-GAP-FR,DI-GAP-FR-BK);SIN=P_IN[2]-SH                                          # friction face, backing, back; back of the shim
P_OUT=(DO+GAP,DO+GAP+FR,DO+GAP+FR+BK);SOUT=P_OUT[2]+SH
PU=11.4                                                                                      # piston axis
SU,ST=13.6,7.0                                                                               # slides at T +ST (fixed pin) and -ST (lock bolt)
TI=4.0                                                                                       # inner faces of the support arms
NU0,NU1,NT=13.55,14.55,4.85;TK=.05                                                           # notch for the pad ears
FACE=SIN-.37                                                                                 # open end of the cylinder
LX=63.0;LU0,LU1=6.9,7.28;JOG=.45;HK=np.array((63.3,(LU0+LU1)/2+JOG,-4.2))                    # lever shaft (along U), lever plate, cable hook
SHU=5.75                                                                                     # free end of the lever shaft: drive shaft side
BF=-2.75;BB=(63.0,11.9)                                                                      # bracket face and bolt
TAB=59.5;BT=.25
HB=np.array((62.4,13.4,2.3));PLUG=np.array((61.4,11.9,.35))
BD=np.array((-.25,-.12,1.));BD/=np.linalg.norm(BD);BP=np.array((64.5,11.3,2.95))             # bleeder: seat of its hexagon side of the boss
sg=(-1,1)
# ================================================================ caliper body
it=[(fX([(0,64.3),(2.0,64.3),(2.4,64.9),(2.4,68.7),(2.62,69.0),(2.62,FACE+.3),(0,FACE+.3)],PU,0,0),.3),
    (f_rev([(0,8.2),(1.13,8.2),(1.13,12.7),(0,12.7)],(LX,0,0),(0,1,0),.2),.6),
    (fX([(0,PLUG[0]-.3),(.86,PLUG[0]-.3),(.98,64.5),(0,64.5)],PLUG[1],PLUG[2]),.45),
    (fX([(0,HB[0]-.3),(.93,HB[0]-.3),(1.0,65.6),(0,65.6)],HB[1],HB[2]),.7),
    (f_chain([BP-BD*2.2,BP+BD*.3],[1.0,.72]),.5),
    (f_chain([(BB[0],BB[1],-.6),(BB[0],BB[1],BF-.3)],[1.15,.95]),.5),
    (f_prism([(66.3,13.0),(66.9,14.7),(69.0,16.15),(74.5,16.15),(75.35,15.4),(75.45,14.2),(73.3,14.2),(70.2,14.2),(69.6,12.8)],6.7,(0,0,-3.35),(0,0,1),(1,0,0),.22),.55),
    (fXP([(15.9,-3.2),(15.9,3.2),(13.6,3.7),(10.2,3.55),(9.15,2.9),(9.15,-2.9),(10.2,-3.55),(13.6,-3.7)],73.35,75.45,.24),.4)]
for s in sg:
    it+=[(fX([(0,64.05),(.92,64.05),(1.12,64.3),(1.12,67.6),(0,67.6)],SU,ST*s,.03),.0001 if 0 else .1),
         (f_chain([(66.1,12.9,1.9*s),(65.8,13.95,4.4*s),(65.8,13.7,6.6*s)],[1.0,.72,.8]),.6),
         (f_chain([(68.3,14.9,2.6*s),(66.9,14.35,4.6*s),(66.4,14.0,6.2*s)],[.55,.42,.35]),.6),
         (f_prism([(65.9,s*2.2),(68.9,s*2.2),(68.9,s*3.0),(66.4,s*6.0),(65.6,s*6.0)],.55,(0,13.95,0),(0,1,0),(1,0,0) if s<0 else (1,0,0),.1),.35),
         (f_chain([(66.4,PU+1.5,1.5*s),(69.2,PU+2.0,1.9*s)],[.4,.6]),.5)]                   # corner ribs from the cylinder into the bridge
it+=[(f_chain([(69.7,16.12,s*2.55),(73.6,16.12,s*2.55)],.27),.18) for s in sg]+[(f_chain([(74.9,15.3,s*2.45),(75.42,10.4,s*2.35)],.3),.35) for s in sg]
it+=[(f_chain([(75.9,12.9,0),(75.9,15.0,0)],.75),-.3),                                       # recess in the outboard corner
     (fXP([(8,-1.05),(8,1.05),(11.9,.95),(12.5,.5),(12.5,-.5),(11.9,-.95)],72,77,.1),-.35)]  # gap between the fingers
f0=field(it,(60.6,7.7,-8.5),(76.1,16.9,8.5),.125,.021)
P=lambda g,n='alu':paint(g,n)
cuts=[P(bx(FACE,SOUT,4,14.55,-9,9)),P(X(60,PLUG[0],PLUG[1],PLUG[2],1.6)),P(X(60,HB[0],HB[1],HB[2],1.25)),P(rod(BP,BP+BD*2,1.4)),P(rod((*BB,BF),(*BB,BF-2),1.5)),
      P(bx(60,66,7,8.0,-2,2)),bx(70,SOUT-.001,13,14.65,-4,4),
      place(cs(disc_outline([(70.35,0,.72),(72.9,0,.72)])).extrude(4),(0,13.5,0),(0,1,0),(1,0,0)),                                            # window over the pads
      paint(X(FACE-.45,FACE+1,PU,0,2.02,48),'alu'),paint(X(FACE-.9,FACE+1,PU,0,1.7,48),'bore'),
      paint(rod((LX,7,0),(LX,10.6,0),.612,28),'bore'),
      paint(X(63,68.5,SU,-ST,.515,24),'bore'),paint(X(64.95,68.5,SU,ST,.515,24),'bore'),P(X(67.55,69,SU,ST,1.4)),P(X(67.55,69,SU,-ST,1.4)),
      paint(X(60,PLUG[0]+1.3,PLUG[1],PLUG[2],.5,18),'bore'),paint(X(60,HB[0]+1.5,HB[1],HB[2],.5,18),'bore'),paint(rod(BP-BD*1.6,BP+BD*2,.4,18),'bore'),
      paint(rod((*BB,BF+1.5),(*BB,BF-2),TR,18),'bore')]
b=cut(f0,cuts)
b=max(b.decompose(),key=lambda s:s.volume())
q=FACE
seal=paint(rev([(1.68,q-.5),(2.06,q-.5),(2.06,q-.02),(2.0,q+.12),(1.9,q+.05),(1.84,q+.17),(1.76,q+.2),(1.68,q+.12)],(0,PU,0),(1,0,0),48),'rcal_seal')
piston=paint(rev([(0,q-.95),(1.72,q-.95),(1.72,SIN-.05),(1.67,SIN),(1.27,SIN),(1.2,SIN-.05),(1.2,SIN-.8),(0,SIN-.8)],(0,PU,0),(1,0,0),48),'steel')
def bellows(s):
    a,e=67.35,EO-.02;pr=[(.51,a),(.9,a),(.9,67.55),(1.1,67.58),(1.14,67.68),(1.1,67.8)]
    n=3;L=e-.3-67.85
    for i in range(n):y=67.85+L*i/n;w=L/n;pr+=[(.72,y+.06*w),(.72,y+.2*w),(.99,y+.5*w),(1.02,y+.62*w),(.99,y+.74*w)]
    return paint(rev(pr+[(.72,e-.26),(.78,e-.22),(.78,e-.03),(.75,e),(.51,e)],(0,SU,s*ST),(1,0,0),30),'rcal_seal')
sboot=paint(rev([(.605,7.6),(.86,7.6),(.95,7.66),(.95,7.8),(.86,7.86),(.98,7.94),(.98,8.02),(.605,8.02)],(LX,0,0),(0,1,0),30),'rcal_seal')
lugx=LX-1.55
lug=field([(f_chain([(LX-.9,8.75,.75),(lugx-.05,8.7,.75)],.36),.1)],(60,7.8,0),(63.5,9.6,1.6),.1,.012)                                       # cast lug the return spring leans on
body=union([b,seal,piston,bellows(1),bellows(-1),sboot,cut(lug,[rod((LX,7,0),(LX,10.6,0),.612,28)])])
put('rear_brake_caliper',body,'calcast')
# ================================================================ mounting support
it=[(f_scroll(spline([(69.98,10.9,-5.0),(69.98,8.85,-3.8),(69.98,7.85,-2.0),(69.98,7.55,0),(69.98,7.85,2.0),(69.98,8.85,3.8),(69.98,10.9,5.0)],5),.72,(1,0,0),.78),.3)]
for s in sg:
    sq=lambda u0,u1,t0,t1:[(u0,s*t0),(u1,s*t0),(u1,s*t1),(u0,s*t1)]
    it+=[(fX([(0,69.0),(1.22,69.0),(1.22,SO-.03),(0,SO-.03)],EU,s*ET,.03),.4),(fXP(sq(11.2,16.2,3.7,6.2),69.1,71.2,.25),.35),
         (fXP(sq(13.9,16.2,3.7,6.3),69.1,74.2,.25),.25),(fXP(sq(12.15,16.2,3.7,5.9),72.9,74.2,.25),.25),
         (fX([(0,69.0),(1.1,69.0),(1.1,71.9),(.85,72.2),(0,72.2)],SU,s*ST,.05),.6),
         (f_chain([(73.95,15.2,s*5.2),(73.95,12.9,s*5.0)],[.5,.42]),.3)]
f1=field(it,(68.8,6.6,-8.4),(74.8,16.5,8.4),.12,.015)
sc=[P(bx(68,EO,5,18,-9,9)),P(bx(68,76,9.2,17,-TI,TI)),P(bx(70.45,72,5,9.3,-TI,TI)),bx(68,76,15.9,18,-9,9),P(X(DI-.35,DO+.35,0,0,DR+.35,160)),bx(DI-.35,DO+.35,5,DR+.2,-TI-.2,TI+.2)]
for s in sg:
    a,c=sorted((s*(TI-.5),s*NT));sc+=[P(bx(68,76,NU0,NU1,a,c)),paint(X(68,73,EU,s*ET,TR,20),'bore')]
    # chamfers on the arm ends
    sc+=[prism([(16.2,s*6.5),(16.2,s*5.7),(15.2,s*6.5)],8,(68,0,0),(1,0,0),(0,1,0))]
sc+=[paint(X(68,71.7,SU,-ST,.4,20),'bore')]
sup=cut(f1,sc);sup=max(sup.decompose(),key=lambda s:s.volume())
pin=union([paint(rev([(0,65.15),(.38,65.15),(.5,65.3),(.5,EO+.05),(.42,EO+.05),(.42,EO+1.2),(0,EO+1.2)],(0,SU,ST),(1,0,0),28),'steel')])
sup=union([sup,pin]);put('rear_brake_caliper_support',sup,'rcal_iron')
# ---- two bolts with spring washers, head inboard
def sw(p,d,r0,r1,h,m='zinc'):
    p=np.array(p,float);d=np.array(d,float);g=rod(p,p+d*h,r1,28)-rod(p-d,p+d*2,r0,24);n=basis(d)[:,0]
    k=M.cube((.09,r1*1.2,h*3),True).rotate((28,0,0)).translate((0,r1*.75,0));return paint(g-place(k,p+d*h/2,d),m)
def screw(p,d,L,r,hr,m='zinc',wf=1.32,ts=0):
    """bolt: head on p facing d, shank and thread L back from p"""
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);o=[hexb(p,d,hr,None,wf,m)]
    if ts:o.append(paint(rod(p+d*.02,p-d*ts,r,20),m))
    o+=[thread(p-d*(max(ts,.0)-.02),p-d*(L-.12),r,.2,m,12),paint(rod(p-d*(L-.14),p-d*L,r*.86,16,r*.66),m)];return union(o)
o=[]
for p in BL:
    a=np.array((EI,p[1],p[2]));o+=[screw(a-(.2,0,0),(-1,0,0),SO-EI+.2+.12,TR,hp.RC_BOLT['af']/2/math.cos(math.pi/6),ts=1.5),sw(a,(-1,0,0),TR-.02,.88,.21)]
put('rear_caliper_support_bolts',union(o),'zinc')
# ================================================================ lock bolt and its cap
hx=63.42
lb=[paint(rev([(0,63.98),(.45,63.98),(.5,64.04),(.5,EO),(.39,EO),(.39,EO+.1),(0,EO+.1)],(0,SU,-ST),(1,0,0),28),'steel'),paint(rev([(0,0),(.52,0),(.6,.07),(.6,.6),(0,.6)],(hx,SU,-ST),(1,0,0),6),'steel'),
    thread((EO+.05,SU,-ST),(71.6,SU,-ST),.4,.2,'steel',12)]
put('rear_caliper_lock_bolt',union(lb),'steel')
cp=rev([(0,62.95),(.72,62.95),(.86,63.03),(.92,63.2),(.96,64.0),(1.0,64.12),(1.16,64.16),(1.2,64.24),(1.2,64.42),(1.16,64.5),(1.0,64.5),(.9,64.3),(.8,64.02),(.76,64.0),(.76,63.2),(.7,63.14),(0,63.14)],(0,SU,-ST),(1,0,0),36)
cp=cut(cp,[f0]);put('rear_caliper_bolt_cap',max(cp.decompose(),key=lambda s:s.volume()),'bushrub')
# ================================================================ pads
def arc(r,t0,t1,n=14,dU=0):return [(math.sqrt(r*r-t*t)+dU,t) for t in np.linspace(t0,t1,n)]
half=lambda s:[(13.62,s*3.62),(NU0+TK,s*3.8),(NU0+TK,s*(NT-TK)),(14.3,s*(NT-TK)),(NU1-TK-.02,s*(NT-TK-.12)),(NU1-TK-.02,s*3.55),(14.35,s*3.42),(13.72,s*3.42),(13.62,s*3.3),(13.62,s*3.0),(13.9,s*2.85)]
bk=arc(8.95,-3.35,3.35)+[(8.62,3.7)]+[(12.9,3.7)]+half(1)+half(-1)[::-1]+[(12.9,-3.7),(8.62,-3.7)]
fr=arc(9.15,-3.3,3.3)+[(8.95,3.5)]+[(12.9,3.5)]+arc(13.6,3.3,-3.3)+[(12.9,-3.5),(8.95,-3.5)]
def pad(xf,xb,xk,n):
    s=1 if xk>xf else -1;a=cs(bk);lo,hi=min(xb,xk),max(xb,xk);e=.05
    pl=union([place(a.offset(-e,m.JoinType.Miter,2,0).extrude(hi-lo),(lo,0,0),(1,0,0),(0,1,0)),place(a.extrude(hi-lo-2*e),(lo+e,0,0),(1,0,0),(0,1,0))])
    lo,hi=sorted((xf,xb+s*.02));f=place(cs(fr).extrude(hi-lo),(lo,0,0),(1,0,0),(0,1,0))
    ch=[bx(*sorted((xf-s*.1,xf+s*.36)),8,14,-.1,.1)]
    for q in sg:ch.append(hull(*[bx(*sorted((xf-s*.1,xf+s*.001)),8,14,*sorted((q*2.95,q*4))),bx(*sorted((xf,xf+s*.28)),8,14,*sorted((q*3.47,q*4)))]))
    # rivet-like moulding plugs of the friction block, seen on the back
    rv=[paint(X(*sorted((xk-s*.12,xk-s*.004)),11.3,t,.34,20),'padfric') for t in(-2.1,2.1)]
    put(n,union([cut(paint(pl,'metalblk'),[X(*sorted((xk-s*.12,xk+s)),11.3,t,.34,20) for t in(-2.1,2.1)]),*rv,paint(cut(f,ch),'padfric')]),'metalblk')
from csg import m
pad(*P_IN,'rear_brake_pad_inner');pad(*P_OUT,'rear_brake_pad_outer')
# ---- shims: thin sheet on the back of each pad, tabs folded over its edges
def shim(xk,s):
    e=.0;out=[(math.sqrt(9.2**2-t*t),t) for t in np.linspace(-3.3,3.3,12)]+[(12.9,3.5),(13.5,3.2),(13.9,2.6),(13.9,-2.6),(13.5,-3.2),(12.9,-3.5)]
    a=place(cs(out).extrude(SH),(min(xk,xk+s*SH),0,0),(1,0,0),(0,1,0));g=[]
    L=sorted((xk+s*SH,xk-s*.4))
    for t in(-2.0,2.0):g.append(bx(*L,13.9,13.9+SH,t-.42,t+.42))
    for t in(-1.6,1.6):
        u=math.sqrt(8.95**2-t*t)-.02;g+=[bx(*L,u-SH-.05,u-.05,t-.35,t+.35),bx(*sorted((xk,xk+s*SH)),u-SH-.05,u+.45,t-.35,t+.35)]
    h=[X(xk-1,xk+1,11.3,t,.45,24) for t in ()]
    return cut(union([a,*g]),h)
put('rear_brake_shims',paint(union([shim(P_IN[2],-1),shim(P_OUT[2],1)]),'rcal_shim'),'rcal_shim')
# ---- guide plates in the notches of the support
o=[]
for s in sg:
    x0,x1=70.15,74.12;B=lambda a,b,u0,u1,t0,t1:bx(a,b,u0,u1,*sorted((s*t0,s*t1)));q=TI-TK
    o+=[B(x0,x1,NU0,NU0+TK,q,NT),B(x0,x1,NU1-TK,NU1,q,NT),B(x0,x1,NU0,NU1,NT-TK,NT),B(x0,x1,NU1-TK,NU1+.3,q,TI),B(x0,x0+.95,12.75,NU0+TK,q,TI),B(x1-1.0,x1,12.75,NU0+TK,q,TI),
        B(71.75,72.45,NU1,15.95,q,TI),B(71.75,72.45,15.9,15.95,q,5.1)]
put('rear_pad_guide_plates',paint(union(o),'rcal_shim'),'rcal_shim')
# ================================================================ parking brake lever
CS=m.CrossSection;ci=lambda r,x,t,n=32:CS.circle(r,n).translate((x,-t));hx_,hu,ht=HK
arm=CS.batch_hull([ci(1.02,LX,0),ci(.52,LX-.05,-1.7)])+CS.batch_hull([ci(.52,LX-.05,-1.7),ci(.42,LX+.05,-2.9)])+CS.batch_hull([ci(.42,LX+.05,-2.9),ci(.34,LX-.18,-3.75)])+CS.batch_hull([ci(1.0,LX,.05),ci(.4,LX+.35,1.55)])
hook=ci(.72,hx_,ht)-ci(.3,hx_,ht)
mouth=cs([(hx_,-ht),(hx_+1.3,-ht-.32),(hx_+1.3,-ht+.32)]);mouth=CS.batch_hull([ci(.27,hx_+.05,ht),ci(.33,hx_+1.2,ht+.55)])
pl=(arm+hook)-mouth-ci(.3,hx_,ht);pl=pl.offset(-.12,m.JoinType.Round,2,16).offset(.2,m.JoinType.Round,2,16).offset(-.08,m.JoinType.Round,2,16)-ci(.3,hx_,ht,28)
k=pl.simplify(.004);h=LU1-LU0;e=.045
g=place(union([k.extrude(h-2*e).translate((0,0,e)),k.offset(-e,m.JoinType.Miter,2,0).extrude(h)]),(0,LU0,0),(0,1,0),(1,0,0)).refine_to_length(.45)
def jog(v):
    v=np.array(v);t=np.clip((-v[:,2]-1.35)/1.0,0,1);v[:,1]+=JOG*t*t*(3-2*t);return v
g=g.warp_batch(jog)
sh=rev([(0,SHU),(.36,SHU),(.45,SHU+.09),(.45,LU0-.12),(.45,LU0),(.6,LU0+.02),(.6,10.45),(.5,10.55),(0,10.55)],(LX,0,0),(0,1,0),32)-rod((LX,SHU-.1,0),(LX,SHU+.12,0),.16,16,.1)
wl=paint(rev([(.4,LU0-.1),(.52,LU0-.1),(.58,LU0+.03),(.4,LU0+.03)],(LX,0,0),(0,1,0),28),'steel')
put('rear_parking_brake_lever',union([paint(g,'zinc'),paint(sh,'steel'),wl]),'zinc')
# ---- return spring: coils round the shaft end, one leg on the inboard edge of the lever, the other on the cast lug
wr=.1;R0=.6;pt=[];turn=3.35;u1=LU0-wr-.1;u0=SHU+.12;a0=math.pi                                   # starts at the inboard side of the coil, next to the lever
LE=LX-.05-.65
pt+=[(LE-.02,LU1+.18,-1.6),(LE-.02,LU1-.1,-1.6),(LE-.02,u1+.12,-1.57),(LE,u1,-1.25),(LX-R0,u1,-.35)]
N=int(turn*20)
for i in range(N+1):
    a=a0-(-1)*2*math.pi*turn*i/N;u=u1+(u0-u1)*i/N;pt.append((LX+R0*math.cos(a),u,-R0*math.sin(a)))
a=a0+2*math.pi*turn;tx=np.array((-math.sin(a),0,-math.cos(a)))
E=np.array(pt[-1]);lx_=lugx-.36-.05-wr+.02
pt+=[tuple(E+tx*.35)] if 0 else []
pt+=[(lx_+.5,u0+.02,.78),(lx_+.12,u0+.08,.8),(lx_,u0+.3,.8),(lx_,7.4,.78),(lx_,9.0,.76)]
pt=np.array(pt);sp=cpipe(pt,wr,8,2);put('rear_parking_brake_spring',paint(sp,'steel'),'steel')
# ================================================================ cable bracket with its bolt
c=lambda r,x,u:CS.circle(r,24).translate((x,u))
outl=(CS.batch_hull([c(1.0,*BB),c(.8,61.9,11.0)])+CS.batch_hull([c(.8,61.9,11.0),c(.5,60.0,9.5),c(.5,60.6,8.7)])+CS.batch_hull([c(.4,58.6,9.4),c(.4,58.6,6.6),c(.5,60.6,8.7),c(.35,60.6,6.65),c(.5,60.0,9.5)]))
outl=outl.offset(.3,m.JoinType.Round,2,24).offset(-.3,m.JoinType.Round,2,24).simplify(.004)
fl=outl.extrude(10).translate((0,0,-8))
r=.32;n=7;ou=[(65,BF),(TAB+r,BF)]+[(TAB+r-r*math.sin(a),BF-r+r*math.cos(a)) for a in np.linspace(0,math.pi/2,n)]+[(TAB,-5.35),(TAB+BT,-5.35)]+[(TAB+r-(r-BT)*math.sin(a),BF-r+(r-BT)*math.cos(a)) for a in np.linspace(math.pi/2,0,n)]+[(65,BF-BT)]
sec=place(cs([(x,t) for x,t in ou]).extrude(14),(0,16,0),(0,-1,0),(1,0,0))                    # (x, T) section along U
br=sec^fl
slot=CS.batch_hull([CS.circle(.43,24).translate((HK[1],ht)),CS.circle(.47,24).translate((HK[1],-6.5))])
br=cut(br,[place(slot.extrude(2),(TAB-1,0,0),(1,0,0),(0,1,0)),rod((*BB,-2),(*BB,-5),TR+.03,20),
    place((CS.square((8,3.6)).translate((5,-6.6))-CS.batch_hull([CS.circle(.35,20).translate((HK[1]+z,t)) for z in(-.78,.78) for t in(-5.0,-3.6)]+[CS.circle(.1,8).translate((9.7,-3.0)),CS.circle(.1,8).translate((6.4,-3.0))])).extrude(1.0),(TAB-.5,0,0),(1,0,0),(0,1,0))])
rib=field([(f_chain([(TAB+.62,9.05,BF-BT+.03),(61.7,10.3,BF-BT+.03)],.16),.1)],(59,8,-3.6),(63,11.5,BF-BT/2),.07,.01)
put('rear_parking_brake_bracket',union([paint(br,'zinc'),paint(rib,'zinc'),screw((*BB,BF-BT),(0,0,-1),1.7,TR,.78,'zinc')]),'zinc')
# ---- adjuster plug with sealing washer
pg=[screw(PLUG-(.14,0,0),(-1,0,0),1.25,.5,.69,'zinc',1.0),paint(ring(PLUG[0]-.14,PLUG[0],PLUG[1],PLUG[2],.48,.86),'rcal_copper')]
put('rear_adjuster_plug',union(pg),'zinc')
# ================================================================ bleeder and cap
bl=lambda h:BP+BD*h
nz=rev([(0,-1.5),(.12,-1.5),(.3,-1.28),(.3,-1.0),(.3,.0),(.46,.0),(.5,.03),(.5,.1),(.33,.14),(.33,.82),(.29,.86),(.24,1.0),(.24,1.5),(.31,1.64),(.33,1.74),(.31,1.82),(.2,2.12),(.17,2.14),(.09,2.14),(.09,1.5),(0,1.5)],BP,BD,28)
hxg=rev([(0,.1),(.44,.1),(.5,.15),(.5,.72),(.43,.78),(0,.78)],BP,BD,6)
nz=union([paint(nz,'zinc'),paint(hxg-rod(bl(-1),bl(2),.2,12),'zinc'),thread(bl(-1.05),bl(.0),.4,.12,'zinc',18)])
cd=rod(bl(-.3),bl(.45),.07,10);cr=np.cross(BD,(1,0,0));cr/=np.linalg.norm(cr)
put('rear_bleeder',nz,'zinc')
k=[(.245,1.02),(.4,1.0),(.45,1.05),(.45,1.2),(.4,1.26),(.42,1.8),(.4,2.14),(.4,2.2),(.47,2.24),(.49,2.31),(.47,2.38),(.36,2.43),(.2,2.46),(0,2.46),(0,2.2),(.18,2.18),(.32,1.86),(.335,1.74),(.315,1.62),(.245,1.48)]
put('rear_bleeder_cap',paint(rev(k,BP,BD,30),'bushrub'),'bushrub')
# ================================================================ brake hose
hb=HB;w=.15;x1=hb[0]-w;x0=x1-.95;xm=(x0+x1)/2
eye=rev([(.5,x0),(.86,x0),(.9,x0+.05),(.9,x0+.2),(.84,x0+.28),(.84,x1-.28),(.9,x1-.2),(.9,x1-.05),(.86,x1),(.5,x1)],(0,hb[1],hb[2]),(1,0,0),36)
ps=[(xm,hb[1],hb[2]+.68),(xm,hb[1],hb[2]+1.7),(xm-.12,hb[1]+.02,hb[2]+2.25),(xm-.6,hb[1]+.08,hb[2]+2.66),(xm-1.2,hb[1]+.15,hb[2]+2.78),(xm-2.2,hb[1]+.27,hb[2]+2.82)]
tubeM=cpipe(ps,.33,18,5);col0=rod((xm,hb[1],hb[2]+.6),(xm,hb[1],hb[2]+1.15),.5,24,.4)
prong=cpipe([(xm+.1,hb[1]+.72,hb[2]-.2),(xm+.12,hb[1]+1.1,hb[2]-.3),(xm+.45,hb[1]+1.14,hb[2]-.31),(hb[0]+.3,hb[1]+1.15,hb[2]-.31)],.13,10,4)
S=np.array(ps[-1]);sd=np.array(ps[-1])-np.array(ps[-2]);sd/=np.linalg.norm(sd)
crimp=lambda p,d,L=1.7:rev([(.3,0),(.44,0),(.52,.08),(.52,.3),(.62,.36),(.62,.5),(.55,.56),(.55,.68),(.62,.74),(.62,.88),(.55,.94),(.55,1.06),(.62,1.12),(.62,L-.12),(.58,L),(.3,L)],p,d,28)
H=loc(hp.R_HOSE_BODY);up=dloc((0,0,1))
hx0=H-up*.95                                                                                   # underside of the hexagon; its shoulder at H lies under the body's bracket
Cr=crimp(S,sd);Ce=crimp(hx0+up*.05,-up)
A=S+sd*1.5;Z_=hx0-up*1.45
hp_=[A,A+sd*.9,A+sd*2.2+np.array((0,.35,-.6)),(55.1,15.1,2.0),(54.4,16.3,-1.6),(52.9,17.6,-4.1),(50.7,18.6,-4.4),(49.35,19.0,-2.6),Z_-up*.6,Z_]
hose=cpipe(hp_,.5,18,8)
AF=1.7;fit=union([rev([(0,0),(AF/2/math.cos(math.pi/6)-.06,0),(AF/2/math.cos(math.pi/6),.06),(AF/2/math.cos(math.pi/6),.9),(AF/2/math.cos(math.pi/6)-.05,.95),(0,.95)],hx0,up,6),
    rev([(0,.9),(.6,.9),(.6,1.17),(.5,1.17),(.5,1.33),(.6,1.33),(.6,1.75),(.54,1.82),(.3,1.82),(.3,1.3),(0,1.3)],hx0,up,28)])
bs=basis(up,(1,0,0));cl=CS.square((1.9,1.7),True).offset(.12,m.JoinType.Round,2,16)-CS.batch_hull([CS.circle(.49,24),CS.circle(.49,24).translate((0,-2))])
clip=place(cl.extrude(.14),H+up*.225,up,(1,0,0));clip=union([clip,place(CS.square((1.2,.14),True).translate((0,.92)).extrude(.5),H+up*.225,up,(1,0,0))])
hz=paint(union([cut(union([eye,cut(union([tubeM,col0]),[X(x0-1,x1+1,hb[1],hb[2],.6,24)])]),[]),prong,Cr,Ce,fit]),'zinc')
hoseG=union([hz,paint(clip,'steel'),paint(hose,'rubber')])
put('rear_brake_hose',hoseG,'rubber')
hbolt=[screw((x0-w,hb[1],hb[2]),(-1,0,0),w*2+.95+1.2,.495,.75,'zinc',ts=.4),paint(ring(hb[0]-w,hb[0],hb[1],hb[2],.47,.78),'rcal_copper'),paint(ring(x0-w,x0,hb[1],hb[2],.47,.78),'rcal_copper')]
put('rear_brake_hose_bolt',union(hbolt),'zinc')
# ================================================================ parking brake cable
u_,t_=HK[1],HK[2];cx=lambda pr,n=28,mt='zinc':paint(rev(pr,(0,u_,t_),(1,0,0),n),mt)
dr=rev([(0,-.62),(.2,-.62),(.28,-.56),(.28,.56),(.2,.62),(0,.62)],HK,(0,1,0),24)
fk=[]
for s in sg:
    c=CS.batch_hull([ci(.33,hx_,t_,20),ci(.24,hx_-1.0,t_,16)]);a,b_=sorted((s*.24,s*.42));fk.append(UP(c,u_+a,u_+b_))
fk.append(rod((hx_-1.22,u_-.42,t_),(hx_-1.22,u_+.42,t_),.24,18));fk+=[UP(CS.batch_hull([ci(.24,hx_-1.0,t_,16),ci(.24,hx_-1.22,t_,16)]),u_+a,u_+b_) for a,b_ in((-.42,-.24),(.24,.42))]
rodin=X(TAB-.2,hx_-1.2,u_,t_,.17,14)
bw=[(.0,61.75),(.26,61.75),(.3,61.7)];n=4;L=61.65-60.55
for i in range(n):y=61.65-L*i/n;q=L/n;ri=.42+.04*i;bw+=[(ri-.13,y-.05*q),(ri-.13,y-.25*q),(ri+.13,y-.5*q),(ri+.13,y-.7*q)]
bw+=[(.44,60.5),(.5,60.46),(.5,60.3),(0,60.3)]
bel=cx(bw,28,'rcal_seal')
hxn=lambda a,b,r=.72:cx([(0,a),(r-.07,a),(r,a+.05),(r,b-.05),(r-.07,b),(0,b)],6)
ca=[paint(union([dr,*fk,rodin]),'zinc'),bel,hxn(TAB+BT+.08,60.32),cx([(0,TAB+BT),(.82,TAB+BT),(.82,TAB+BT+.09),(0,TAB+BT+.09)]),cx([(0,TAB-.09),(.82,TAB-.09),(.82,TAB),(0,TAB)]),hxn(TAB-.62,TAB-.08),
    thread((57.5,u_,t_),(60.4,u_,t_),.4,.13,'zinc',18),hxn(56.95,57.6,.68),cx([(0,56.3),(.5,56.3),(.56,56.36),(.56,57.0),(0,57.0)]),
    cx([(0,53.9),(.45,53.9),(.47,54.05),(.6,55.7),(.62,56.0),(.62,56.4),(.57,56.46),(0,56.46)],28,'rcal_seal')]
F=loc(hp.R(38,-32,6))
cp=[(54.1,u_,t_),(52.6,u_+.02,t_),(50.0,8.35,-4.3),(46.2,11.6,-4.0),(42.6,17.4,-2.6),(39.9,24.5,-.4),F]
ca.append(paint(cpipe(cp,.38,14,7),'plastic'))
q=np.array(cp,float);sp_=spline(q,8);fd=sp_[-1]-sp_[-3];fd/=np.linalg.norm(fd)
sdv=np.cross(fd,(1,0,0));sdv/=np.linalg.norm(sdv);sdv*=np.sign(sdv@up)
c0=F-fd*.55;cb=rod(c0-fd*.55,c0+fd*.55,.5,24)                                                    # clamp round the cable, tab bolted to the body
nn=np.cross(fd,sdv)
tab=place(CS.batch_hull([CS.square((.9,1.1),True).translate((.45,0)),CS.circle(.62,24).translate((1.55,0))]).extrude(.2),c0+nn*.3,nn,sdv)
bp=c0+sdv*1.55+nn*.3
ca+=[paint(union([cb,tab]),'zinc'),screw(bp,-nn,1.3,.4,.6,'zinc'),paint(rod(F-fd*.1,F+fd*.5,.17,12),'steel')]
put('rear_parking_brake_cable',union(ca),'plastic')
# ================================================================ joints (from the numbers above)
J={}
def jt(b,s,a,ty,at,d,size,src,by):J[f'{b}.{s}']=dict(a=a,b=b,type=ty,at=W(at),dir=D(d),size=round(size,3),src=src,by=by if isinstance(by,str) else list(by))
CA,SP='rear_brake_caliper','rear_brake_caliper_support';XP_=(1,0,0);XN=(-1,0,0)
jt(SP,'knuckle','rear_knuckle','face',(EO,EU,ET),XP_,2.4,'manual 556310084',['rear_caliper_support_bolts'])
jt('rear_caliper_support_bolts','support',SP,'thread',(EO,EU,ET),XN,TR*2,'manual 556310084','itself')
jt(CA,'support',SP,'bore',(67.6,SU,ST),XN,1.0,'manual 556310084',['rear_caliper_lock_bolt'])
jt('rear_caliper_lock_bolt','support',SP,'thread',(EO,SU,-ST),XN,.8,'manual 556310084','itself')
jt('rear_caliper_bolt_cap','caliper',CA,'plug',(64.1,SU,-ST),XN,1.8,'manual 556310084','itself')
jt('rear_pad_guide_plates','support',SP,'clamp',((P_IN[1]+P_IN[2])/2,14.05,NT),(0,0,-1),1.0,'manual 556310084','itself')
for n,q,f in(('inner',P_IN,-1),('outer',P_OUT,1)):
    jt('rear_brake_pad_'+n,'guides','rear_pad_guide_plates','rest',((q[1]+q[2])/2,NU0+TK,4.4),(0,1,0),.8,'manual 556310084','rests')
    jt('rear_brake_pad_'+n,'caliper',CA,'clamp',(q[2]+f*SH,PU if n=='inner' else 11.4,1.5 if n=='inner' else 2.3),(-f,0,0),3.4,'manual 554859008','itself')
    jt('rear_brake_shims',n,'rear_brake_pad_'+n,'clamp',(q[2],PU,1.5),(f,0,0),3.0,'manual 556310084','itself')
jt('rear_bleeder','caliper',CA,'thread',BP,BD,.8,'manual 554363494','itself')
jt('rear_bleeder_cap','bleeder','rear_bleeder','plug',bl(1.74),BD,.66,'photo','itself')
jt('rear_adjuster_plug','caliper',CA,'thread',PLUG,XN,1.0,'manual 554859008','itself')
jt('rear_parking_brake_lever','caliper',CA,'bore',(LX,8.0,0),(0,-1,0),1.2,'manual 554363494','itself')
jt('rear_parking_brake_spring','lever','rear_parking_brake_lever','clamp',(LX,LU0,-R0),(0,-1,0),1.2,'manual 554363494','itself')
jt('rear_parking_brake_bracket','caliper',CA,'face',(*BB,BF),(0,0,-1),2.0,'manual 554363494','itself')
jt('rear_brake_hose','caliper',CA,'face',HB-np.array((w,0,0)),XN,1.7,'manual 556310084',['rear_brake_hose_bolt'])
jt('rear_brake_hose_bolt','caliper',CA,'thread',HB,XN,1.0,'manual 556310084','itself')
jt('rear_brake_hose','body','body','clamp',H,-up,1.2,'estimate','itself')
jt('rear_parking_brake_cable','lever','rear_parking_brake_lever','clamp',HK,XN,.56,'manual 556310084','itself')
jt('rear_parking_brake_cable','bracket','rear_parking_brake_bracket','clamp',(TAB,u_,t_),XN,.8,'manual 556310084','itself')
jt('rear_parking_brake_cable','body','body','clamp',bp+nn*.2,-nn,.8,'estimate','itself')
json.dump(J,open(ROOT+'/../joints/rcal.json','w'),indent=1)
# ================================================================ own checks: overlaps, disc, limits
if '--check' in sys.argv:
    N=list(G)
    disc=union([X(DI,DO,0,0,DR,120),X(DO,hp.RD['hat_x'][1],0,0,hp.RD['hat_od']/2,80)]);G['DISC']=disc;G['SHAFT']=X(45,66,0,0,hp.R_SHAFT_R,60)
    for s_ in sg:G[f'EAR{s_}']=X(EI,EO,EU,s_*ET,1.4,40)-X(EI-1,EO+1,EU,s_*ET,TR+.02,24)
    for nm,A_ in(('LOW',hp.R_LOW),('UP',hp.R_UP)):
        o_=A_['out'];dy=(-7.5 if nm=='LOW' else -5.0);G[nm]=rod(loc((o_[0],o_[1]+dy,o_[2])),loc(A_['front']),2.0,24)
    L=list(G)
    for i,a in enumerate(L):
        for b2 in L[i+1:]:
            if b2 in N or a in N:
                v=(G[a]^G[b2]);vv=v.volume()
                if vv>1e-4:bb=v.bounding_box();print('OVERLAP',a,b2,round(vv,4),[round(q,2) for q in bb])
                elif G[a].min_gap(G[b2],.6)<.6:print('  gap',a,b2,round(G[a].min_gap(G[b2],.6),3))
    for n in N:
        v=G[n].to_mesh().vert_properties[:,:3];print(n,'r max',round(float(np.hypot(v[:,1],v[:,2]).max()),2),'x max',round(float(v[:,0].max()),2))
save('rcal')
