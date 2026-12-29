"""Front brake caliper, driver's side ("sport" brake). Built in the caliper's own frame (x, U away from axle, T up along the disc edge), then moved to the car."""
from ch import *
from csg import *
from csg import bolt as cbolt
from scipy.interpolate import CubicSpline
import json
C=bpy.context.scene.collection
mat('fcal_pad',(30,30,32),.55,.2,'cast',.3,uvs=.4);mat('fcal_stainless',(196,196,192),.28,.95);mat('fcal_shim',(150,150,150),.46,.85,'cast',.04,uvs=.4);mat('fcal_copper',(186,104,66),.34,.9);mat('fcal_yzinc',(172,164,140),.36,.85,'cast',.08,uvs=.6)
# ---------------- frame
O=np.array(hp.FC(0,0,0));EU=np.array(hp.FC_U);ET=np.array(hp.FC_T);RW=np.c_[(1,0,0),EU,ET];TW=np.c_[RW,O]
world=lambda g:g.transform(TW)
loc=lambda p:RW.T@(np.array(p,float)-O)
UP=RW.T@np.array((0,0,1.))
xp=lambda pts,a,b,bev=0:prism(pts,b-a,(a,0,0),(1,0,0),(0,1,0),bev)      # outline (U,T) between two x
fx=lambda pts,a,b,rd=0:f_prism(pts,b-a,(a,0,0),(1,0,0),(0,1,0),rd)
sym=lambda half:half+[(u,-t) for u,t in half[::-1]]
def rbox(a,b):
    a,b=np.minimum(a,b),np.maximum(a,b);return M.cube(tuple(float(v) for v in b-a)).translate(tuple(float(v) for v in a))
# ---------------- numbers (local)
Xe0,Xe1=hp.FC_EAR;Xs0,Xs1=hp.FC_SUPPORT;D0,D1=hp.FD['ring_x'];RD=hp.FD['od']/2
BL=[loc(p) for p in hp.FC_BOLTS];BU=BL[0][1];BT=BL[1][2]
GAP,FR,BK,SH=.02,.60,.55,.06
i1=D0-GAP;i2=i1-FR;i3=i2-BK;i4=i3-SH                                     # inner pad: friction face, backing, shim, piston face
o1=D1+GAP;o2=o1+FR;o3=o2+BK;o4=o3+SH                                     # outer pad ... finger face
CU=11.15;PR=2.7                                                          # piston middle and radius (54 mm)
XF=67.6                                                                  # mouth of the cylinder
PU,PT=14.4,6.7                                                           # guide pins
AB=4.72;CL=.05;PE=4.62                                                   # abutment face, clip thickness, pad edge
LU0,LU1,LT=12.35,13.12,5.36                                              # pad ears
ear0,ear1=64.75,66.05
# ---------------- pads
def backing(o=0):
    h=[(13.6-.02*t*t+o,t) for t in(0,1,2,3,4,4.3)]+[(LU1+o,4.5+o),(LU1+o,LT+o),(LU0-o,LT+o),(LU0-o,PE+o),(9.9-o*.6,PE+o),(9.0-o,4.0+o*.6)]
    h+=[(math.sqrt((8.6-o)**2-t*t),t) for t in(3.3,2.4,1.6,.8,0)]
    return h[:-1]+[h[-1]]+[(u,-t) for u,t in h[1:-1][::-1]]
def fric():
    R=RD-.12;h=[(math.sqrt(R*R-t*t),t) for t in(0,.8,1.6,2.4,3.2,3.9)]+[(12.3,4.4),(10.3,4.4),(9.2,3.75)]+[(math.sqrt(8.72**2-t*t),t) for t in(3.1,2.4,1.6,.8,0)]
    return h+[(u,-t) for u,t in h[1:-1][::-1]]
def pad(name,a,b,c):                                                      # a disc side, b joint, c back
    s=1 if c>a else -1;lo,hi=sorted((b,c));back=paint(xp(backing(),lo,hi),'fcal_pad')
    lo,hi=sorted((a,b+s*.0));f=xp(fric(),lo,hi)
    k=[rbox((a+s*.42,7,-.14),(a-s*.1,15,.14))]                           # middle groove
    for t in(1,-1):k.append(hull(*[rod((x,7,y),(x,15,y),.005,4) for x,y in((a-s*.05,4.6*t),(a+s*.3,4.6*t),(a-s*.05,3.8*t))]))
    f=paint(cut(f,k),'padfric')
    rv=[]                                                                # friction pegs seen on the back plate
    for u,t in((11.1,3.55),(11.1,-3.55)):rv.append(X(c-s*.05,c-s*.0,u,t,.38,20))
    # rivet-like recesses in the back
    back=cut(back,rv);return make(name,world(union([back,f])),'fcal_pad',C,MATS)
pad('front_brake_pad_inner',i1,i2,i3);pad('front_brake_pad_outer',o1,o2,o3)
# ---------------- shims with folded tabs
def shim(b,c,flip=1):
    s=1 if c>b else -1;h=[(13.48-.02*t*t,t) for t in(0,1,2,3,3.9)]+[(12.7,4.45),(10.0,4.45),(9.12,3.9)]+[(math.sqrt(8.72**2-t*t),t) for t in(3.2,2.4,1.6,.8,0)]
    h=h+[(u,-t) for u,t in h[1:-1][::-1]];lo,hi=sorted((b,c));g=[xp(h,lo,hi)]
    for u,t,w,d in((13.6-.02*2.9**2,2.9,.36,1),(13.6-.02*2.9**2,-2.9,.36,1),(8.6,0,.42,-1)):
        g+=[rbox((lo,u-d*.35,t-w),(hi,u+d*.05,t+w)),rbox((c,u+d*.0,t-w),(b-s*.34,u+d*.05,t+w)),rbox((b-s*.34,u,t-w),(b-s*.40,u+d*.10,t+w))]
    return union(g)
# keep the folded tabs clear of the arc of the plate edge: they lie on it at their middle
make('front_brake_shims',world(union([shim(i3,i4),shim(o3,o4)])),'fcal_shim',C,MATS,30)
# ---------------- mounting support
def tower(s):return [(9.7,(AB-.02)*s),(14.7,(AB-.02)*s),(15.45,5.6*s),(15.6,6.7*s),(15.2,7.6*s),(14.2,7.85*s),(12.6,7.25*s),(11.0,6.95*s),(9.9,6.45*s)]
XO=74.85
bar=[(7.55,-3.2),(7.5,-1.6),(7.48,0),(7.5,1.6),(7.55,3.2),(7.82,4.2),(8.4,5.1),(9.9,6.5),(12.0,6.9),(12.6,6.2),(12.6,4.5),(10.4,4.4),(9.4,3.7),(8.6,2.4),(8.44,1.2),(8.44,-1.2),(8.6,-2.4),(9.4,-3.7),(10.4,-4.4),(12.6,-4.5),(12.6,-6.2),(12.0,-6.9),(9.9,-6.5),(8.4,-5.1),(7.82,-4.2)]
def smooth(p,n=4):                                                       # closed outline with rounded run
    q=np.array(p,float);q=np.vstack([q[-1:],q,q[:2]]);return [tuple(v) for v in spline(q,n)[n:-n-0][:len(p)*n]]
def obar():
    a=[(8.42,0)]+[(math.sqrt(8.42**2-t*t),t) for t in(1,2,3)]+[(8.12,3.7),(8.7,4.35),(9.6,4.85),(10.6,4.95),(11.2,4.95),(11.2,6.95),(10.6,6.85),(9.9,6.55),(9.2,6.1),(8.5,5.45),(7.9,4.7),(7.45,3.95)]+[(math.sqrt(7.74**2-t*t),t) for t in(3,2,1)]+[(7.74,0)]
    return a+[(u,-t) for u,t in a[1:-1][::-1]]
it=[(fx(bar,Xs0-.3,Xs1,.12),0)]
for s in(1,-1):
    it+=[(fx(tower(s),Xs0-.3,XO,.18),.35),(f_rev([(0,Xs0-.3),(1.22,Xs0-.3),(1.22,XO-.1),(.8,XO+.22),(0,XO+.22)],(0,PU,PT*s),(1,0,0),0),.35)]
    it+=[(f_rev([(0,Xs0-.3),(1.3,Xs0-.3),(1.3,Xs1),(0,Xs1)],(0,BU,BT*s),(1,0,0)),.3)]
it.append((fx(smooth(obar(),3),D1+.42,74.75,.14),.45))
g=field(it,(67.3,6.2,-8.4),(75.6,16.2,8.4),.13,.02)
def pocket(o):                                                           # room for the pads between the abutments
    a=[(16.5,AB),(13.3,AB),(13.22,AB+.05),(13.22,LT+.12),(LU0-.10,LT+.12),(LU0-.10,AB),(9.95,AB),(8.93,4.08)]
    a+=[(math.sqrt((8.6-o)**2-t*t),t) for t in(3.4,2.4,1.6,.8,0)];return a+[(u,-t) for u,t in a[:-1][::-1]]
xax=lambda a,b,r,n:X(a,b,0,0,r,n)
k=[rbox((60,-20,-20),(Xs0,20,20)),cut(xax(Xs1+.0,D1+.38,RD+.42,160),[]),X(Xs0-1,68.5,CU,0,3.0,72),X(Xs0-1,i4-.03,CU,0,2.93,72),xp(pocket(.14),i4-.10,Xs1+.3),xp(pocket(.14),D1+.3,76)]
k[1]=xax(D0-.42,D1+.38,RD+.42,160)
for b in BL:k+=[X(Xs0-.5,69.36,b[1],b[2],hp.FC_BOLT['thread']/2,24),X(Xs0-.01,Xs0+.1,b[1],b[2],.71,24,.6)]
for s,e in((1,73.4),(-1,73.0)):k+=[X(Xs0-.5,e,PU,PT*s,.53,24),X(Xs0-.5,Xs0+.34,PU,PT*s,.80,32)]
sup=cut(g,k)
liners=[paint(X(e-.05,e+.03,PU,PT*s,.55,18),'bore') for s,e in((1,73.4),(-1,73.0))]
sup=max(union([sup]+liners).decompose(),key=lambda q:q.volume())
make('front_brake_caliper_support',world(sup.simplify(.006)),'castiron',C,MATS)
# ---------------- pad guide plates: thin W clips on the abutments
def clip(s,a,b,fold):
    q=[(11.0,AB),(LU0-.10,AB),(LU0-.10,LT+.12),(13.22,LT+.12),(13.22,AB),(14.05,AB)]
    inn=[(11.0,AB-CL),(LU0-.10+CL,AB-CL),(LU0-.10+CL,LT+.12-CL),(13.22-CL,LT+.12-CL),(13.22-CL,AB-CL),(14.05,AB-CL)]
    p=[(u,t*s) for u,t in q+inn[::-1]];g=[xp(p,a,b)]
    c=1 if fold>a+.01 else -1;f0,f1=sorted((fold,fold+c*CL))
    for u0,u1 in((11.25,12.0),(13.35,13.9)):g.append(rbox((f0,u0,(AB-CL)*s),(f1,u1,(AB+.42)*s)))     # tongues folded over the edge of the abutment
    # spring leaf: bent up at the lower end, runs to the pad's back
    x0,x1=(a+.15,b-.15);g.append(hull(rbox((x0,10.98,(AB-CL)*s),(x1,11.03,(AB)*s)),rbox((x0,10.62,(AB-CL)*s),(x1,10.66,AB*s))))
    return union(g)
plates=[]
for s in(1,-1):plates+=[clip(s,i4-.05,D0-.42,D0-.42),clip(s,D1+.38,XO+.0,XO)]
make('front_pad_guide_plates',world(union(plates)),'fcal_stainless',C,MATS,30)
# ---------------- caliper body
cyl=[(0,61.95),(2.2,61.95),(2.95,62.3),(3.32,63.0),(3.32,65.9),(3.52,66.2),(3.52,XF),(0,XF)]
bridge=[(14.03,-4.38),(14.6,-4.38),(15.12,-3.85),(15.36,-2.6),(15.46,-1.2),(15.46,1.2),(15.36,2.6),(15.12,3.85),(14.6,4.38),(14.03,4.38)]
it=[(f_rev(cyl,(0,CU,0),(1,0,0),0),0),(fx(bridge,65.0,75.35,.22),.9)]
for s in(1,-1):
    ear=disc_outline([(PU,PT*s,1.15),(13.3,2.6*s,1.2),(14.2,2.4*s,1.2)],24)
    it+=[(fx(ear,ear0+.05,ear1+.02,.14),.5),(f_rev([(0,ear0-.1),(1.2,ear0-.1),(1.2,ear1+.2),(0,ear1+.2)],(0,PU,PT*s),(1,0,0)),.3)]
it.append((fx(sym([(9.25,.9),(9.25,3.1),(9.75,3.55),(11.6,3.78),(13.2,4.3),(14.6,4.36),(15.0,3.9)][::-1]),o4-.25,75.1,.22),.35))
it.append((fx(sym([(13.95,4.32),(14.6,4.36),(15.14,3.85),(15.4,2.6),(15.5,1.2)][::-1]),o4-.3,75.42,.2),.25))                                        # straight edged band of the outer face
bz=np.array((63.25,13.35,3.42));it.append((f_chain([bz-(0,.1,1.6),bz+(0,0,.05)],.98),.45))                              # hose boss
vb=np.array((63.35,10.55,3.0));vd=np.array((-.30,-.16,1.));vd/=np.linalg.norm(vd);it.append((f_chain([vb-vd*.8,vb+vd*.75],[1.0,.74]),.5))   # bleeder boss
it.append((f_rev([(0,61.7),(1.25,61.7),(1.4,61.85),(1.4,62.4),(0,62.4)],(0,CU-.2,-.3),(1,0,0)),.12))                       # casting pad on the back
it+=[(f_chain([(65.6,14.9,s*2.9),(72.8,15.32,s*2.9)],.26),.45) for s in(1,-1)]                                          # two low ribs along the bridge
g=field(it,(61.4,7.1,-8.2),(75.9,16.2,8.2),.13,.022)
SV=vb+vd*1.12                                                            # bleeder seat
k=[xp([(5,-9),(14.0,-9),(14.0,9),(5,9)],XF,o4),                          # machined finger faces and mouth
   X(66.9,XF+.5,CU,0,3.06,72),X(66.4,XF+.5,CU,0,PR+.04,72),              # step for the dust seal, gap round the piston
   rod(bz+(0,0,0),bz+(0,0,3),1.6,24),rod(bz-(0,0,1.25),bz+(0,0,1),.5,24),rod(bz-(0,0,.12),bz+(0,0,.01),.5,24,.62),
   rod(SV,SV+vd*2,1.2,24),rod(SV-vd*1.2,SV+vd,.4,20),rod(SV-vd*.1,SV+vd*.01,.4,20,.5)]
for s in(1,-1):k+=[X(60,ear0,PU,PT*s,1.32,32),X(ear1,67.5,PU,PT*s,1.45,32),X(ear0-1,ear1+1,PU,PT*s,.6,24)]
win=disc_outline([(70.5,.85,.5),(70.5,-.85,.5),(72.2,.85,.5),(72.2,-.85,.5)],24)
k.append(prism(win,6,(0,13,0),(0,1,0),(1,0,0)))                          # window in the bridge (across = -T, symmetric)
# u-shaped top of the opening between the fingers
nt=[(8,2.05)]+[(11.75+1.8*math.sin(a),1.8*math.cos(a)) for a in np.linspace(.12,math.pi/2,14)]
k.append(xp(nt+[(u,-t) for u,t in nt[:-1][::-1]],o4-.4,76))
k.append(hull(*[rod((x,u,-6),(x,u,6),.01,4) for x,u in((75.12,13.75),(76.5,13.75),(74.45,9.0),(76.5,8.0),(74.3,8.0))]))          # the fingers get thinner towards their tips
k.append(hull(*[rod((x,u,-6),(x,u,6),.01,4) for x,u in((74.75,8.9),(74.15,8.9),(74.75,9.9))]))
body=cut(g,k)
body=max(body.decompose(),key=lambda q:q.volume()).simplify(.006)
piston=paint(rev([(0,64.5),(PR,64.5),(PR,68.35),(PR-.1,68.38),(PR-.1,68.62),(PR,68.65),(PR,i4-.08),(PR-.08,i4),(2.12,i4),(2.05,i4-.07),(2.05,66.6),(1.9,66.4),(0,66.4)],(0,CU,0),(1,0,0),72),'chrome')
seal=paint(rev([(2.6,66.85),(3.07,66.85),(3.07,XF+.02),(3.12,XF+.05),(3.1,XF+.16),(2.92,XF+.22),(2.92,XF+.30),(2.88,XF+.38),(2.80,XF+.48),(2.86,XF+.62),(2.84,XF+.8),(2.72,XF+.92),(2.6,XF+.94)],(0,CU,0),(1,0,0),72),'rubber')
mz=[paint(rod(bz-(0,0,1.28),bz-(0,0,1.2),.52,18),'bore'),paint(rod(SV-vd*1.24,SV-vd*1.16,.42,18),'bore')]
make('front_brake_caliper',world(union([body,piston,seal]+mz)),'calcast',C,MATS)
# ---------------- support bolts with washers
gs=[]
for b in BL:
    q=lambda x:(x,b[1],b[2]);W=.24
    gs.append(union([cbolt(q(Xe0-W),(-1,0,0),hp.FC_BOLT['af']/math.sqrt(3),washer=1.2,mat='fcal_yzinc'),paint(rev([(.55,0),(1.18,0),(1.22,.04),(1.22,W-.04),(1.18,W),(.55,W)],q(Xe0-W),(1,0,0),32),'steel'),paint(X(Xe0-W-.1,67.75,b[1],b[2],.575,20),'fcal_yzinc'),thread(q(67.7),q(69.3),.6,mat='fcal_yzinc',n=18)]))
make('front_caliper_support_bolts',world(union(gs)),'fcal_yzinc',C,MATS)
# ---------------- lock bolt and guide pin with boots
def pin(name,s,end,pr):
    q=lambda x:(x,PU,PT*s);a,b=ear1,Xs0
    boot=[(pr-.05,a+.02),(.72,a+.02),(.80,a+.07),(.80,a+.24),(.66,a+.32)]
    n=4;w=(b-.12-a-.36)/n
    for i in range(n):x=a+.36+i*w;boot+=[(.70,x+.04*w),(.92,x+.32*w),(.96,x+.5*w),(.92,x+.68*w),(.70,x+.96*w)]
    boot+=[(.86,b-.10),(.90,b-.02),(.79,b),(.79,b+.32),(pr-.05,b+.32)]
    pinp=[(0,a-.1),(pr,a-.1),(pr,end-1.2)]+([(pr-.05,end-1.15),(pr-.05,end-.12)] if s>0 else [(pr-.09,end-1.15),(pr-.09,end-.12)])+[(pr-.2,end),(0,end)]
    g=union([cbolt(q(ear0),(-1,0,0),hp.FC_BOLT['af']/math.sqrt(3),mat='fcal_yzinc'),thread(q(ear0-.05),q(ear1),.6,mat='fcal_yzinc',n=18),paint(rev(pinp,(0,PU,PT*s),(1,0,0),24),'steel'),paint(rev(boot,(0,PU,PT*s),(1,0,0),32),'rubber')])
    make(name,world(g),'fcal_yzinc',C,MATS)
pin('front_caliper_guide_pin',1,73.2,.5);pin('front_caliper_lock_bolt',-1,72.7,.5)
# ---------------- bleeder and cap
v=lambda h:SV+vd*h
bl=[thread(v(-.95),v(.12),.4,.1,'fcal_yzinc',18),paint(rev([(0,-1.12),(.1,-1.12),(.3,-.93),(.3,0),(.33,.05),(.33,.22),(0,.22)],SV,vd,24),'fcal_yzinc'),
    paint(rod(v(.16),v(.80),.8/math.sqrt(3),6)^rev([(0,.16),(.42,.16),(.47,.21),(.47,.74),(.41,.80),(0,.80)],SV,vd,36),'fcal_yzinc'),
    paint(rev([(0,.75),(.30,.75),(.30,.95),(.235,1.02),(.235,1.18),(.33,1.38),(.33,1.44),(.25,1.66),(.235,1.7),(.09,1.7),(.09,.9),(0,.9)],SV,vd,28),'fcal_yzinc')]
make('front_bleeder',world(union(bl)),'fcal_yzinc',C,MATS,30)
cp=[(.305,.84),(.45,.84),(.49,.88),(.49,.98),(.45,1.02),(.45,1.06),(.485,1.10),(.485,1.18),(.445,1.22),(.44,1.26),(.47,1.30),(.47,1.37),(.435,1.41),(.42,1.72),(.38,1.86),(.28,1.94),(.14,1.965),(0,1.97),(0,1.74),(.25,1.74),(.262,1.66),(.338,1.44),(.338,1.37),(.245,1.18),(.245,1.02),(.305,.96)]
make('front_bleeder_cap',world(rev(cp,SV,vd,36)),'rubber',C,MATS)
# ---------------- hose
WS,EH=.1,1.05                                                            # copper washer, eye height
bp=lambda h:bz+(0,0,h);hd=np.array((-.5,.866,0.));hd/=np.linalg.norm(hd)
eye=[cut(rev([(0,0),(.88,0),(.95,.07),(.95,EH-.07),(.88,EH),(0,EH)],bp(WS),(0,0,1),40),[rod(bp(0),bp(2),.56,28)])]
mid=bp(WS+EH/2);e=lambda h:mid+hd*h
stem=cut(union([loft([[tuple(e(h)+w*math.cos(a)*np.cross(hd,(0,0,1))+z*math.sin(a)*np.array((0,0,1.))) for a in np.arange(20)*math.pi/10] for h,w,z in((.6,.62,.46),(1.0,.5,.44),(1.35,.42,.42),(1.75,.42,.42))])]),[rod(bp(0),bp(2),.56,28)])
def crimp(q,L,r=.66):
    p=[(0,0),(r-.08,0),(r,.08)]
    n=3;w=(L-.5)/n
    for i in range(n):x=.25+i*w;p+=[(r,x),(r-.09,x+.08),(r-.09,x+w-.16),(r,x+w-.08)]
    return p+[(r,L-.1),(r-.06,L),(0,L)]
fer=rev(crimp(0,1.9),e(1.65),hd,28);HR=.5
met=paint(union(eye+[stem,fer]),'fcal_yzinc')
def w2(p):return RW@np.array(p)+O
B=np.array(hp.F_HOSE_BODY,float);dn=np.array((0,0,-1.))                  # underside of the bracket on the body; fitting points up through it
P0=w2(e(3.45));T0=RW@hd;P1=B+dn*2.9;T1=-dn
# relaxed shape of a hose of fixed length: a chain of points with least bending, a little sag, clear of the tire
from scipy.optimize import minimize
HOSE_L=19.0;NP=26;hh=HOSE_L/(NP-1)
def chain(x):return np.vstack([P0-T0*hh,P0,x.reshape(-1,3),P1,P1+T1*hh])
def bend(x):
    p=chain(x);e_=np.diff(p,axis=0);l=np.linalg.norm(e_,axis=1);k=(np.diff(e_,axis=0)**2).sum(1)/hh**4;r=np.hypot(p[:,1]-hp.FRONT_WHEEL[1],p[:,2]-hp.FRONT_WHEEL[2])
    return k.sum()*hh+40*(k**3).sum()+300*((l-hh)**2).sum()+.01*p[:,2].mean()+(np.maximum(p[:,0]-58.9,0)**2*np.clip(r-18.1,0,1)).sum()
def start(d):
    t=np.linspace(0,1,NP)[1:-1,None];return (P0*(1-t)+P1*t+np.sin(math.pi*t)*np.array(d,float)).ravel()
sol_=min((minimize(bend,start(d),method='L-BFGS-B',options=dict(maxiter=400,maxfun=60000)) for d in((0,5,-5),(-4,4,-5),(0,7,0))),key=lambda q:q.fun)
cq=chain(sol_.x)[1:-1];ts=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cq,axis=0),axis=1))];HL=ts[-1]
hosep=CubicSpline(ts,cq,bc_type=((1,T0),(1,T1)))(np.linspace(0,HL,64));print('hose energy %.3f'%sol_.fun,'extent',hosep.min(0).round(1),hosep.max(0).round(1))
full=np.vstack([P0-T0*.5,hosep,P1+T1*.5]);rub=paint(pipe(full,HR,20,raw=True),'rubber')
z=lambda h:B+(0,0,h)
top=[rev([(a,b) for a,b in crimp(0,1.75)],z(-3.0),(0,0,1),28),rod(z(-1.3),z(-1.15),.6,24),rod(z(-1.2),z(-.35),1.7/math.sqrt(3),6)^rev([(0,-1.2),(.86,-1.2),(.99,-1.12),(.99,-.43),(.86,-.35),(0,-.35)],B,(0,0,1),36),
     rev([(0,-.4),(.98,-.4),(1.02,-.34),(1.02,-.05),(.98,0),(.62,0),(.62,.28),(.5,.30),(.5,.50),(.62,.52),(.62,.92),(.56,1.0),(.36,1.0),(.33,.95),(.33,.2),(0,.05)],B,(0,0,1),32)]
topm=paint(union(top),'fcal_yzinc')
# spring clip in the groove above the bracket plate (plate 0.2 thick): two legs, bent-up grip
Bx=lambda a,b:rbox(tuple(B+np.array(a)),tuple(B+np.array(b)))
cl=cut(Bx((-.95,-.95,.32),(.95,1.15,.44)),[Bx((-.5,-1.2,0),(.5,0,1)),rod(z(0),z(1),.5,24)])
grip=union([Bx((-.6,1.03,.32),(.6,1.15,1.05)),Bx((-.6,1.03,.95),(.6,1.5,1.05))])
feet=[hull(Bx((s*.62-.2,-.95,.32),(s*.62+.2,-.9,.44)),Bx((s*.62-.2,-1.25,.20),(s*.62+.2,-1.2,.32))) for s in(1,-1)]
spr=[hull(Bx((s*.78-.17,y-.12,.3),(s*.78+.17,y+.12,.34)),Bx((s*.78-.17,y-.04,.2),(s*.78+.17,y+.04,.24))) for s in(1,-1) for y in(-.35,.6)]     # humps that press on the plate
clp=paint(union([cl,grip]+feet+spr),'fcal_stainless')
make('front_brake_hose',union([world(met),rub,topm,clp]),'rubber',C,MATS,32)
# ---------------- hose bolt with 2 copper washers
wash=[paint(rev([(.46,h),(.80,h),(.83,h+.03),(.83,h+WS-.03),(.80,h+WS),(.46,h+WS)],bz,(0,0,1),32),'fcal_copper') for h in(0,WS+EH)]
make('front_brake_hose_bolt',world(union(wash+[cbolt(bp(2*WS+EH),(0,0,1),1.4/math.sqrt(3),mat='fcal_yzinc'),paint(rod(bp(-.1),bp(2*WS+EH),.5,24),'fcal_yzinc'),thread(bp(-1.1),bp(0),.5,.12,'fcal_yzinc',18)])),'fcal_yzinc',C,MATS,30)
# ---------------- checks
n=lambda a,b:np.linalg.norm(np.array(a)-np.array(b))
sa,sb=np.array(hp.F_SHOCK['eye'],float),np.array(hp.F_SHOCK['top'],float);sd=(sb-sa)/n(sb,sa)
dist=lambda p,a,d:np.linalg.norm(np.cross(p-a,d),axis=-1)
ka,kb=np.array(hp.F_LBJ['ball'],float),np.array(hp.F_UBJ['ball'],float);kd=(kb-ka)/n(ka,kb)
def turn(p,deg):a=math.radians(deg);w=p-ka;return ka+w*math.cos(a)+np.cross(kd,w)*math.sin(a)+kd*(kd@w)*(1-math.cos(a))
print('hose rubber %.1f cm, nearest to shock axis %.1f (coil 5.8)'%(HL,dist(hosep,sa,sd).min()-HR),'| reach needed at lock:',[(d,round(n(turn(P0,d),P1),1)) for d in(-36,0,36)],'crimp to shock axis at lock',[round(float(dist(turn(P0,d),sa,sd)),1) for d in(-36,0,36)])
d1=np.gradient(hosep,axis=0);d2=np.gradient(d1,axis=0);print('tightest bend radius %.1f'%(1/(np.linalg.norm(np.cross(d1,d2),axis=1)/np.linalg.norm(d1,axis=1)**3)[2:-2].max()))
ax=np.array(hp.FRONT_WHEEL)
sol={}
for o in bpy.data.objects:
    if o.type!='MESH':continue
    p=np.array([v.co for v in o.data.vertices]);r=np.hypot(p[:,1]-ax[1],p[:,2]-ax[2]);m=p[:,0]>60
    print(f'{o.name:28} max radius {r[m].max() if m.any() else 0:.2f}  max x {p[:,0].max():.2f}')
    try:sol[o.name]=solid(o)
    except AssertionError as e:print('solid?',e)
disc=xax(D0,D1,RD,160)+xax(D1,hp.FD['hat_x'][1],hp.FD['hat_od']/2,96);sol['DISC']=world(disc)
nm=list(sol)
for i,a in enumerate(nm):
    for b in nm[i+1:]:
        v=sol[a]^sol[b]
        if v.volume()>1e-4:q=v.bounding_box();print('OVERLAP',a,b,[round(float(t),2) for t in (loc(q[:3]))],[round(float(t),2) for t in loc(q[3:])],'%.4f cm3'%v.volume(),'thin side %.3f'%min(q[k+3]-q[k] for k in range(3)))
# ---------------- joints
L=lambda x,U_,T_:[round(float(v),3) for v in hp.FC(x,U_,T_)];Dv=lambda d:[round(float(v),4) for v in RW@np.array(d,float)]
fc='front_brake_caliper';sp='front_brake_caliper_support';J={}
def jt(b,s,a,ty,at,d,size,src,by):J[f'{b}.{s}']=dict(a=a,b=b,type=ty,at=at,dir=d,size=size,src=src,by=by)
jt(sp,'knuckle','front_knuckle','face',[round(v,3) for v in hp.FC_BOLTS[1]],[1,0,0],2.6,'manual 556089111',['front_caliper_support_bolts'])
jt('front_caliper_support_bolts','support',sp,'thread',L(Xs0,BU,BT),[1,0,0],1.2,'manual 556089111','itself')
jt(fc,'pin',sp,'bore',L(Xs0,PU,PT),[-1,0,0],1.0,'manual 556089111',['front_caliper_guide_pin'])
jt(fc,'lock',sp,'bore',L(Xs0,PU,-PT),[-1,0,0],1.0,'manual 556089111',['front_caliper_lock_bolt'])
jt('front_caliper_guide_pin','caliper',fc,'thread',L(ear0,PU,PT),[1,0,0],1.2,'manual 556089111','itself')
jt('front_caliper_lock_bolt','caliper',fc,'thread',L(ear0,PU,-PT),[1,0,0],1.2,'manual 554764914','itself')
jt('front_pad_guide_plates','support',sp,'clamp',L((i4+D0-.42)/2,11.6,AB),Dv((0,0,-1)),1.0,'manual 556089111','itself')
for w,a,b,s in(('inner',i2,i3,-1),('outer',o2,o3,1)):
    m=(a+b)/2;n_=f'front_brake_pad_{w}'
    jt(n_,'plate_up','front_pad_guide_plates','rest',L(m,11.6,AB-CL),Dv((0,0,-1)),1.0,'manual 556089111','rests')
    jt(n_,'plate_low','front_pad_guide_plates','rest',L(m,11.6,-AB+CL),Dv((0,0,1)),1.0,'manual 556089111','rests')
    jt(n_,'caliper',fc,'clamp',L(i4 if s<0 else o4,CU+(PR-.3 if s<0 else 0),0 if s<0 else 2.6),[-s,0,0],5.4 if s<0 else 2.0,'manual 556089111','itself')
jt('front_brake_shims','inner','front_brake_pad_inner','plug',L(i3,11.1,0),[-1,0,0],4.0,'manual 554764914','itself')
jt('front_brake_shims','outer','front_brake_pad_outer','plug',L(o3,11.1,0),[1,0,0],4.0,'manual 554764914','itself')
jt('front_bleeder','caliper',fc,'thread',L(*SV),Dv(vd),.8,'manual 554109863','itself')
jt('front_bleeder_cap','bleeder','front_bleeder','plug',L(*(SV+vd*1.41)),Dv(vd),.66,'manual 554109863','itself')
jt('front_brake_hose','caliper',fc,'face',L(*bp(WS)),Dv((0,0,1)),1.6,'manual 556089111',['front_brake_hose_bolt'])
jt('front_brake_hose_bolt','caliper',fc,'thread',L(*bz),Dv((0,0,-1)),1.0,'manual 556089111','itself')
jt('front_brake_hose','body','body','clamp',[round(float(q),3) for q in B],[0,0,-1],2.0,'manual 556089111','itself')
json.dump(J,open(os.path.join(ROOT,'..','joints','fcal.json'),'w'),indent=1)
print('SV',L(*SV),'highest cylinder point up',round(float(UP@np.array((63.4,CU,PR))),2),'bleeder',round(float(UP@SV),2),'hose',round(float(UP@bz),2))
save('fcal')
