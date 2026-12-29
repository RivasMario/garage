"""Front knuckle with spindle, dust cover, ABS sensor, tie rod and its end (driver's side)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ch import *
import json
from csg import *
AX,AY,AZ=hp.FRONT_WHEEL;P=lambda x,y,z:np.array((x,AY+y,AZ+z),float);A=lambda q:np.array(q,float)
unit=lambda d:A(d)/np.linalg.norm(A(d));ang=lambda r,a,x:P(x,r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
mat('fknu_mach',(176,174,168),.36,.9,'cast',.06,uvs=.5);mat('fknu_cover',(34,35,37),.48,.25,'cast',.12,uvs=.25)
mat('fknu_forge',(96,92,86),.55,.6,'cast',.45,uvs=.4);mat('fknu_cable',(24,25,27),.5,0,'rubber',.2,uvs=.4)
MACH=lambda g:paint(g,'fknu_mach')
FH=hp.FH;SEAT=FH['spindle_seat']
# ---- own sizes
XF=65.2                                   # machined pads the dust cover lies on (inboard face of the cover)
TS=.12                                    # sheet
RT=5.6;TABS=(80,-25,230)                  # dust cover bolts: radius, degrees from the rear, upwards
RBM=.40                                   # M8
SENS=ang(4.75,160,0);SBOLT=SENS+A((0,.08,1.95));XS=63.2   # sensor axis along x; its ear lies on the inboard face of a boss at XS
TIP=FH['abs_ring_x'][0]-.10
ux=A((1,0,0))
def boss(b):p=A(b['boss']);d=unit(b['stud']);return p,d,b['boss_h'],b['boss_r']
UB,LB,TB=boss(hp.F_UBJ),boss(hp.F_LBJ),boss(hp.F_TIE)
TAPER={'u':(.80,.67),'l':(.86,.72),'t':(.72,.60)}   # hole radius at the ball side and at the nut side, about 1:8 on the diameter
CLIPP=UB[0]+A((.25,-UB[3]+.02,-.05))       # cable clip on the front of the upper boss
# ================= knuckle casting
def bar(p,q,w,s0,s1,rd=.35):
    """slab-like arm: w = width direction, s = (half width, half thickness) at both ends"""
    p,q,w=A(p),A(q),A(w);d=q-p;L=np.linalg.norm(d);d=d/L;u=w-d*(w@d);u/=np.linalg.norm(u);v=np.cross(d,u);s0,s1=A(s0),A(s1)
    def f(Q):
        g=Q-p;t=g@d;k=np.clip(t/L,0,1)[:,None];s=s0+(s1-s0)*k-rd
        c=np.stack([np.abs(g@u)-s[:,0],np.abs(g@v)-s[:,1],np.abs(t-L/2)-L/2-s0.min()*.3],1)
        return np.minimum(c.max(1),0)+np.linalg.norm(np.maximum(c,0),axis=1)-rd
    f.line=(p,q);return f
def pin(p,d,h,r,rd=.15,ext=.12):
    p=A(p);d=unit(d);f=f_rev([(-r,-h/2-ext+rd),(r-rd,-h/2-ext+rd),(r-rd,h/2+ext-rd),(-r,h/2+ext-rd)],p,d,rd);f.line=(p-d*.01,p+d*.01);return f
e1,e0=[A(b) for b in(hp.FC_BOLTS[1],hp.FC_BOLTS[0])];XE=hp.FC_EAR;em=(XE[0]+XE[1])/2;RE=1.5
ear=lambda e:pin((em,e[1],e[2]),ux,XE[1]-XE[0],RE,.2,.1)
W=(0,1,0);Z_=(0,0,1)
def sweep(p,sc,w,rd):
    """distance to one continuous slab along a fine middle line p with sections sc"""
    p=A(p);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];w=A(w)
    def f(Q):
        bd=np.full(len(Q),1e9);I=np.zeros(len(Q),int);K=np.zeros(len(Q))
        for i in range(len(p)-1):
            e=p[i+1]-p[i];t=np.clip((Q-p[i])@e/(e@e),0,1);v=((Q-p[i]-t[:,None]*e)**2).sum(1);k=v<bd;bd=np.where(k,v,bd);I=np.where(k,i,I);K=np.where(k,t,K)
        L=lambda a:a[I]+(a[I+1]-a[I])*K[:,None]
        c=L(p);t=L(T);t/=np.linalg.norm(t,axis=1)[:,None];s=L(sc)-rd;u=w-t*(t@w)[:,None];u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(t,u);g=Q-c
        q=np.stack([np.abs((g*u).sum(1))-s[:,0],np.abs((g*v).sum(1))-s[:,1],np.abs((g*t).sum(1))-.35*s.min(1)],1);f.x=c[:,0]
        return np.minimum(q.max(1),0)+np.linalg.norm(np.maximum(q,0),axis=1)-rd
    return f
def arm(pts,w,sec,n=5,rd=.38):return sweep(spline(pts,n),spline([(a,b,0) for a,b in sec],n)[:,:2],w,rd)
AL=[P(63.0,-.2,-2.2),P(62.8,-.8,-6.4),P(63.1,-1.3,-9.4),P(63.6,-1.4,-11.15)];AT=[P(63.1,-2.0,-1.8),P(63.3,-5.4,-3.9),P(63.9,-8.6,-5.5),TB[0]+A((-.1,1.0,.05))]
AE=[P(63.0,2.0,-1.1),P(64.0,6.2,-2.3),P(66.0,9.4,-3.2),A((em,e0[1]-.7,e0[2]+.1))];AU=[P(63.2,3.2,3.9),P(64.2,6.0,5.5),P(65.9,8.4,6.4),A((em,e1[1]-.7,e1[2]-.1))]
arms=[
 (arm([P(62.9,1.0,1.2),P(63.1,2.7,4.4),P(62.9,3.2,6.2),P(62.4,2.6,7.3)],W,[(3.0,1.8),(2.1,1.45),(1.6,1.15),(1.5,1.0)]),1.2),(arm([P(62.6,2.9,7.5),UB[0]],Z_,[(.95,1.5),(1.0,1.7)],1),.5),
 (arm(AU,Z_,[(1.8,1.0),(1.45,.9),(1.3,.85),(1.3,.88)]),.9),(arm(AE,Z_,[(1.9,1.05),(1.35,.9),(1.2,.85),(1.25,.88)]),.9),
 (arm(AL,W,[(3.0,1.6),(2.0,1.25),(1.75,1.1),(1.8,1.05)]),1.2),(arm([P(63.4,-1.4,-11.2),LB[0]],W,[(1.85,1.0),(1.9,1.0)],1),.6),
 (arm(AT,Z_,[(1.8,1.2),(1.3,1.0),(1.0,.95),(.85,.95)]),1.0)]
def channel(pts,sec,w,k0,k1,depth=.42):
    """shallow pocket in the inboard face of an arm, leaves a flange along both edges"""
    p=spline(pts,6);sc=spline([(a,b,0) for a,b in sec],6)[:,:2];N=len(p);i0,i1=int(k0*(N-1)),int(k1*(N-1));q=p[i0:i1+1]-A((1,0,0))*sc[i0:i1+1,1:2]
    g=sweep(q,np.c_[np.maximum(.25,sc[i0:i1+1,0]-.62),np.full(len(q),depth)],w,.22);return lambda Q:g(Q)
chans=[channel(AL,[(3.0,1.6),(2.0,1.25),(1.75,1.1),(1.8,1.05)],W,.34,.80),channel(AT,[(1.8,1.2),(1.3,1.0),(1.0,.95),(.85,.95)],Z_,.28,.82,.34),channel(AE,[(1.9,1.05),(1.35,.9),(1.2,.85),(1.25,.88)],Z_,.25,.62,.32),channel(AU,[(1.8,1.0),(1.45,.9),(1.3,.85),(1.3,.88)],Z_,.25,.6,.32)]
hubf=f_rev([(-4,60.9-AX+.35),(1.6,60.9-AX+.35),(3.7,61.9-AX+.3),(3.95,62.6-AX+.35),(3.95,65.0-AX-.35),(-4,65.0-AX-.35)],(AX,AY,AZ),ux,.35);hubf.line=(P(63.4,0,0),P(63.4,.1,0))
bosses=[(pin(*UB,rd=.2),.7),(pin(*LB,rd=.2),.7),(pin(*TB,rd=.2),.6),(ear(e1),.6),(ear(e0),.6)]
out2=lambda g,n=20,base=.95:[(a,b) for a,b in disc_outline([(0,0,base+g),(SBOLT[2]-SENS[2],-(SBOLT[1]-SENS[1]),.85+g)],n)]   # along z, across -y (looking along +x)
sbf=f_prism(out2(.03,12),1.9,(XS-.12,SENS[1],SENS[2]),ux,(0,0,1),.12);sbf.line=((63.9,*SENS[1:]),(63.9,*SBOLT[1:]))
tabs=[(f_rev([(-1,63.0-AX),(.78,63.0-AX),(.78,64.9-AX),(-1,65.05-AX)],ang(RT,a,AX),ux,.1),.45) for a in TABS]
ribs=[bar(P(60.75,.3,.6),P(61.25,2.5,4.6),(1,0,0),(.5,.3),(.4,.24),.16),bar(P(60.75,-.1,-.6),P(61.15,-.6,-5.2),(1,0,0),(.5,.3),(.45,.24),.16),
      bar(P(60.75,-.6,-.3),P(61.85,-4.6,-3.4),(1,0,0),(.5,.3),(.4,.24),.16),bar(P(60.75,.6,-.1),P(62.45,5.0,-1.95),(1,0,0),(.5,.3),(.4,.24),.16),f_rev([(-1,0),(.95,0),(.95,1.2),(-1,1.2)],P(60.32,0,0),ux,.12)]
nutu=f_chain([UB[0]+UB[1]*2.75,UB[0]+UB[1]*(1.72)],1.62);nutu2=rod(UB[0]+UB[1]*UB[2]/2,UB[0]+UB[1]*3.6,1.45,28)
nutl=f_chain([LB[0]+LB[1]*6.6,LB[0]+LB[1]*2.75],1.62)
def body(q):
    d=None;ws=0;xs=0
    for f,k in arms+[(hubf,1.4)]+bosses+[(sbf,.6)]:
        v=f(q)
        if hasattr(f,'x'):x=f.x
        else:p0,p1=[A(t) for t in f.line];g=p1-p0;x=p0[0]+np.clip((q-p0)@g/max(g@g,1e-9),0,1)*g[0]
        w=np.exp(-np.clip(v,-1,8)*3.5);ws=ws+w;xs=xs+w*x;d=v if d is None else smin(d,v,k)
    d=d-.055*np.exp(-((q[:,0]-xs/ws)/.15)**2)                                                # parting line
    for f in chans:d=-smin(-d,f(q),.25)
    for f in ribs:d=smin(d,f(q),.25)
    for f,k in tabs:d=smin(d,f(q),k)
    d=-smin(-d,np.maximum(q[:,0]-63.42,q[:,2]-(LB[0][2]+.12)),.3)                             # room for the neck of the lower ball joint
    r=np.hypot(q[:,1]-AY,q[:,2]-AZ)
    for f in(nutu,nutl):d=-smin(-d,f(q),.3)
    k=np.maximum(65.0-q[:,0],(r-6.75))                                                       # room for the cover plate (3 pads stand proud of it)
    pads=np.min([np.hypot(q[:,1]-c[1],q[:,2]-c[2]) for c in[ang(RT,a,0) for a in TABS]],0)-.95
    k=np.where(q[:,0]<65.25,np.maximum(k,-pads),k);return np.maximum(d,-k)
import time;t0=time.time()
LO,HI=P(59.8,-14,-13.2),P(68.6,14.2,10)
def quick(q):
    """exact near the skin only: coarse grid first"""
    from scipy.interpolate import RegularGridInterpolator as RG
    h=.42;ax=[np.arange(LO[i]-.1,HI[i]+h+.3,h) for i in range(3)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);d=RG(ax,body(g).reshape([len(a) for a in ax]))(q)
    k=np.abs(d)<.5;d[k]=body(q[k]);return d
kn=field([(quick,1)],LO,HI,.135,.036);print('field',kn.num_tri(),round(time.time()-t0,1),'s')
kn=paint(kn,'castiron')
def face(p,d,r=2.6,h=1.2):p=A(p);d=unit(d);return MACH(rod(p,p+d*h,r,40))
cuts=[]
for (p,d,h,r),k in((UB,'u'),(LB,'l'),(TB,'t')):
    a,b=TAPER[k];s=(a-b)/h;q=lambda t:p+d*t
    cuts+=[face(q(-h/2),-d,r+(1.6 if k=='u' else .25),.9),face(q(h/2),d,1.38 if k!='t' else r+.25,.8),MACH(rod(q(-h/2-.1),q(h/2+.1),a+s*.1,24,b-s*.1)),MACH(rod(q(-h/2-.01),q(-h/2+.06),a+.07,24,a)),]
for e in(e0,e1):
    c=lambda x,r,x2,r2=-1:X(x,x2,e[1],e[2],r,24,r2)
    cuts+=[MACH(c(XE[1],RE+.3,XE[1]+.6)),MACH(c(XE[0],1.5,XE[0]-1.6)),MACH(c(65,hp.FC_BOLT['thread']/2+.05,69)),MACH(c(XE[1]-.08,.65,XE[1]+.02,.75))]
for a in TABS:
    c=ang(RT,a,0);cuts+=[MACH(X(XF,XF+.3,c[1],c[2],1.0,28)),MACH(X(XF-1.6,XF+.1,c[1],c[2],RBM,20)),MACH(X(XF-.05,XF+.01,c[1],c[2],RBM,20,RBM+.06))]
sp=lambda g,x0,x1:prism(out2(g),x1-x0,(x0,SENS[1],SENS[2]),ux,(0,0,1))
cuts+=[MACH(sp(.13,XS-2.6,XS)),MACH(X(XS-.1,66,SENS[1],SENS[2],.66,28)),MACH(X(XS-.1,XS+1.5,SBOLT[1],SBOLT[2],RBM,20)),MACH(rod(CLIPP-A((0,.4,0)),CLIPP+A((0,.6,0)),.22,14))]
cuts.append(MACH(rod(CLIPP,CLIPP-A((0,.5,0)),.62,20)))
kn=cut(union([kn,paint(prism(out2(.11,20),1.72,(XS-.06,SENS[1],SENS[2]),ux,(0,0,1),.1),'castiron')]+[paint(X(XF-1.5,XF-.05,*ang(RT,a,0)[1:],.95,24),'castiron') for a in TABS]+[MACH(union([X(XF-.07,XF-.06,*ang(RT,a,0)[1:],.95,24),X(XF-.061,XF,*ang(RT,a,0)[1:],.95,24,.89)])) for a in TABS]),cuts)
S0=64.4;SE=FH['spindle_end'];rs=FH['spindle_r'];TH0=73.0;RTH=1.0
prof=[(0,S0),(3.85,S0),(3.85,65.38),(3.77,65.46),(3.3,65.46),(3.3,65.36),(2.95,65.36),(2.95,SEAT-.08),(2.87,SEAT),(rs+.07,SEAT),(rs,SEAT+.07),(rs,69.0),(rs-.03,69.03),(rs-.03,71.2),(rs,71.23),(rs,TH0-.45),(rs-.08,TH0-.37),(RTH+.06,TH0-.37),(RTH-.12,TH0-.3),(RTH-.12,TH0+.03),(0,TH0+.03)]
spi=MACH(rev([(r,x-AX) for r,x in prof],(AX,AY,AZ),ux,36));thr=thread((TH0,AY,AZ),(SE-.12,AY,AZ),RTH,.17,'fknu_mach',16)
tip=MACH(union([X(SE-.13,SE-.08,AY,AZ,RTH*.86,28),X(SE-.08,SE,AY,AZ,RTH*.86,28,RTH*.74)]))
spi=cut(union([spi,thr,tip]),[MACH(X(SE-.3,SE+.01,AY,AZ,0.02,16,.32)),MACH(prism([(-.2,-.2),(.6,-.2),(.6,.2),(-.2,.2)],SE-74.0+.5,(74.0,AY,AZ+RTH-.12),ux,(0,0,1)))])
kn=union([kn,spi]).simplify(.004)
make('front_knuckle',kn,'castiron',col,MATS)
# ================= dust cover: pressed sheet, x as a function of radius and angle
fu,ft=A(hp.FC_U)[1:],A(hp.FC_T)[1:]
cutUT=[(5.6,-4.05),(6.35,-2.75),(6.8,-1.3),(6.9,0),(6.8,1.3),(6.35,2.75),(5.6,4.05),(5.2,5.0),(5.5,6.3),(6.6,7.6),(8.3,8.5),(11.2,9.0),(13,9.2),(17,9.3),(17,-9.3),(13,-9.2),(11.2,-9.0),(8.3,-8.5),(6.6,-7.6),(5.5,-6.3),(5.2,-5.0)]
cutUT=[tuple(q[:2]) for q in spline([(a,b,0) for a,b in cutUT],3)]
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));wrap=lambda a:(a+180)%360-180
def step(v,a,b):return ss((v-a)/(b-a))
XO=69.02
def shape(y,z):
    r=np.hypot(y,z);a=np.degrees(np.arctan2(z,y));x=XF+(XO-XF)*step(r,6.62,7.95)
    def sector(c,h,r0,r1,wa=.6,wr=.5):
        k=np.abs(wrap(a-c));return ss((h-k)/3.6+.5)*step(r,r0,r0+wr)*(1-step(r,r1-wr,r1))
    x=x-.30*sector(268,33,8.5,12.6)+.18*sector(268,24,9.2,12.1)           # lower pan with its inner field
    x=x+.28*sector(86,21,7.9,12.75)                                       # raised strap to the top
    for c in(128.4,150,196.8,214.8):x=x-.22*np.exp(-(wrap(a-c)/1.9)**2)*step(r,8.4,9.0)*(1-step(r,12.2,12.8))   # beads
    x=x+.10*np.exp(-(wrap(a-173)/6)**4)*step(r,8.4,8.8)*(1-step(r,12.2,12.6))
    x=x+.62*(1-np.sqrt(np.clip(1-((r-13.15)/.62).clip(0,1)**2,0,1)))        # rolled edge
    d=np.abs(poly2(np.stack([y*fu[0]+z*fu[1],y*ft[0]+z*ft[1]],-1).reshape(-1,2),A(cutUT))).reshape(r.shape);x=x+.20*ss(1-d/.8)*step(r,8.0,8.9);return x
RI=3.92;rows=np.r_[RI,5.0,6.3,np.linspace(6.6,8.0,10),np.linspace(8.2,12.9,24),np.linspace(13.05,13.75,6)];na=240
an=np.arange(na)*2*np.pi/na;Yg=rows[:,None]*np.cos(an);Zg=rows[:,None]*np.sin(an);Xg=shape(Yg,Zg);n=len(rows)
# offset along the surface normal so the steep wall stays a true sheet
dr=np.gradient(Xg,axis=0)/np.gradient(rows)[:,None];nr=np.stack([np.ones_like(dr),-dr*np.cos(an),-dr*np.sin(an)],-1);nr/=np.linalg.norm(nr,axis=-1)[...,None]
nr[rows<6.65]=(1,0,0);lo_=np.stack([Xg,AY+Yg,AZ+Zg],-1);hi_=lo_+nr*TS;v=np.vstack([lo_.reshape(-1,3),hi_.reshape(-1,3)]);f=[]
i,j=np.meshgrid(np.arange(n-1),np.arange(na),indexing='ij');i=i.ravel();j=j.ravel();k=(j+1)%na;a0,a1,b1,b0=i*na+j,i*na+k,(i+1)*na+k,(i+1)*na+j;N=n*na
f=np.vstack([np.c_[a0,a1,b1],np.c_[a0,b1,b0],np.c_[a0+N,b1+N,a1+N],np.c_[a0+N,b0+N,b1+N]]);j=np.arange(na);k=(j+1)%na;t=(n-1)*na
f=np.vstack([f,np.c_[j,j+N,k+N],np.c_[j,k+N,k],np.c_[t+j,t+k,t+k+N],np.c_[t+j,t+k+N,t+j+N]])
cv=M(m.Mesh64(v,f.astype('uint64')))
if cv.volume()<0:cv=M(m.Mesh64(v,f[:,::-1].astype('uint64')))
print('cover',cv.status(),cv.num_tri(),cv.volume());cv=paint(cv.simplify(.036),'fknu_cover')
UT=lambda u,t,x:A((x,AY+u*fu[0]+t*ft[0],AZ+u*fu[1]+t*ft[1]))
yz=[UT(u,t,0) for u,t in cutUT];cc=[prism([(q[2]-AZ,-(q[1]-AY)) for q in yz],12,(62,AY,AZ),ux,(0,0,1))]
for a in TABS:c=ang(RT,a,0);cc.append(X(64,67,c[1],c[2],RBM+.05,20))
cc+=[X(64,66,SENS[1],SENS[2],.74,24),hull(X(64,66,SENS[1],SENS[2],.5,16),X(64,66,SENS[1]*.6+AY*.4,SENS[2]*.6+AZ*.4,.5,16))]
for s in(-.75,.75):                                                          # two slots in the strap
    e=lambda r:P(0,r*math.cos(math.radians(86))+s*math.sin(math.radians(86)),r*math.sin(math.radians(86)));p,q=e(9.4),e(11.6);cc.append(hull(X(66,72,p[1],p[2],.24,14),X(66,72,q[1],q[2],.24,14)))
q=ang(9.9,303,0);cc.append(X(66,72,q[1],q[2],.32,16))
cv=cut(cv,cc);make('front_dust_cover',cv,'fknu_cover',col,MATS,30)
def screw(p,d,L,r=RBM,R=.66,h=1.0):
    p=A(p);d=unit(d);q=lambda h:p+d*h;hd=paint(union([rev([(0,0),(R*1.36,0),(R*1.36,.11),(R*1.22,.17),(0,.26)],p,d,18),rod(q(.1),q(R*1.2),R,6)^rev([(0,0),(R*1.2,0),(R*1.2,R*1.02),(R*.84,R*1.2),(0,R*1.2)],p,d,18)])-rod(q(R*1.08),q(R*1.4),R*.45,10,R*.6),'zinc')
    return union([hd,rod(p+d*.02,p-d*(L-.95),r*.9,8),thread(p-d*(L-.12),p-d*.35,r,.27,'zinc',8),paint(rod(p-d*L,p-d*(L-.14),r*.55,12,r*.8),'zinc')])
make('front_dust_cover_bolts',union([screw(ang(RT,a,XF+TS),ux,1.6) for a in TABS]),'zinc',col,MATS)
# ================= ABS sensor
sx=lambda x0,x1,r,n=28,r2=-1:X(x0,x1,SENS[1],SENS[2],r,n,r2);XB=XS-.3
pl=lambda g:paint(g,'plastic')
se=[pl(union([sx(XB-1.0,TIP-.28,.63),sx(TIP-.28,TIP-.16,.63,28,.52),sx(XB-1.0,XB-.75,.72),sx(XB-.45,XB,.74)])),MACH(sx(TIP-.3,TIP,.27,16)),paint(sx(XS+.55,XS+.75,.655),'rubber')]
eo=[(a,b) for a,b in disc_outline([(0,0,.93),(SBOLT[2]-SENS[2],-(SBOLT[1]-SENS[1]),.80)],24)]
earp=cut(prism(eo,.3,(XB,SENS[1],SENS[2]),ux,(0,0,1),.05),[X(60,66,SBOLT[1],SBOLT[2],RBM+.04,20)]);se.append(paint(earp,'steel'))
EC=A(hp.F_HOSE_BODY)+A((-.4,-3.2,2.0))        # where the connector starts, just in front of and above the brake hose's bracket
cab=[(XB-.6,*SENS[1:]),P(61.3,-4.5,1.75),P(60.75,-4.75,2.6),P(60.6,-4.55,4.2),P(61.4,-3.4,6.2),CLIPP+A((0,-.62,0)),P(62.35,-2.4,9.6),P(62.2,-3.2,11.6),P(61.9,-2.4,14.2),P(61.5,.8,15.8),P(60.9,5.8,16.1),P(59.3,11.2,16.5),EC+A((1.9,-1.9,-.25)),EC+A((.75,-.25,0)),EC]
cable=lambda r,n:pipe(cab,r,n,5);cl=spline(cab,8);RC_=.26
se.append(paint(cable(RC_,11),'fknu_cable'))
def sleeve(i0,i1,r,ribs=4,mt='rubber'):
    p=cl[i0:i1+1];k=len(p);q=[p[0]]
    p=spline(p,4 if k<5 else 3);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    def R(t):
        s=t*ribs%1;e=min(t,1-t);return RC_+.02+(r-RC_)*(min(1,e*10)**.5)*(.72 if .38<s<.62 and .1<t<.9 else 1)
    return paint(pipe(p,R,12,raw=True),mt)
se.append(sleeve(3,8,.46,3))                 # boot where the cable leaves the sensor
ic=5*8;se.append(sleeve(ic-3,ic+4,.40,1))       # grommet in the clip
# clip: band round the grommet and a push-in stem in the knuckle
td=unit(cl[ic+1]-cl[ic-1]);c0=cl[ic]
se.append(pl(union([rod(c0-td*.35,c0+td*.35,.52,20),rod(c0,CLIPP-A((0,.02,0)),.32,14),rod(CLIPP-A((0,.14,0)),CLIPP,.48,18),rod(CLIPP-A((0,.1,0)),CLIPP+A((0,.55,0)),.21,12)])))
se.append(sleeve(9*8-1,9*8+5,.40,1))
# connector and body grommet at the end, pointing inboard
q=lambda h,dy=0,dz=0:EC+A((-h,dy,dz))
bx=lambda h0,h1,wy,wz,oz=0,b=.06:prism([(wz+oz,wy),(-wz+oz,wy),(-wz+oz,-wy),(wz+oz,-wy)],h1-h0,q(h0),(-1,0,0),(0,0,1),b)
CONN=EC+A((-2.5,0,0));gr=rev([(0,-.75),(.34,-.75),(.42,-.3),(.95,-.12),(1.05,0),(1.05,.12),(.8,.16),(.8,.34),(1.0,.38),(.9,.55),(.4,.62),(0,.62)],EC,(-1,0,0),28);se.append(paint(gr,'rubber'))
con=cut(union([bx(.5,2.5,.62,.48),bx(.9,1.1,.72,.58),bx(1.2,2.2,.2,.12,.56,.04),bx(1.95,2.15,.2,.12,.64,.03)]),[bx(2.2,3,.5,.36,0,0)]);se.append(paint(con,'connector'))
se.append(MACH(union([bx(2.0,2.42,.06,.06,0,0).translate((0,s*.2,0)) for s in(-1,1)]+[bx(2.0,2.25,.3,.1,0,0)])))
se=union(se).simplify(.002);make('front_abs_sensor',se,'plastic',col,MATS)
make('front_abs_sensor_bolt',screw((XB,*SBOLT[1:]),-ux,1.65),'zinc',col,MATS)
# ================= tie rod
IN,BALL=A(hp.F_TIE_IN),A(hp.F_TIE['ball']);D=unit(BALL-IN);LR=float(np.linalg.norm(BALL-IN));T=lambda s:BALL-D*s    # s = distance from the ball
SL0,SL1=6.6,2.2;NUTJ=.75;rt=.70
fr=lambda pts,s0,n=28:rev([(r,s0-s) for r,s in pts],T(s0),D,n)          # (radius, distance from ball), going outwards
k0=LR-.22;sh=[(0,k0),(.66,k0),(.80,k0-.14),(.80,LR-1.2),(.74,LR-1.5),(.74,12.2),(.86,11.9),(.86,10.4),(.66,10.15),(.66,9.6),(0,9.6)]
fl=[prism([(-2,.70),(2,.70),(2,2),(-2,2)],1.15,T(11.75),D,(0,0,1)),prism([(-2,-2),(2,-2),(2,-.70),(-2,-.70)],1.15,T(11.75),D,(0,0,1))]
ro=union([paint(cut(fr(sh,k0,20),fl),'fknu_mach'),thread(T(9.7),T(6.2),rt,.2,'fknu_mach',12),MACH(rod(T(6.3),T(3.4),rt,14))]);make('front_tie_rod',ro,'fknu_mach',col,MATS)
# tie rod end: forging, plug below, boot, stud, jam nut
zb=BALL[2];BB=TB[0][2]-TB[2]/2;BT=TB[0][2]+TB[2]/2;up=A((0,0,1));B2=lambda h:BALL+up*h;HT=1.0
sl=f_rev([(-1.2,-1.8),(.88,-1.8),(.98,-1.65),(.98,.4),(.78,1.6),(-1.2,1.6)],T(4.8),D,.08)
fo=field([(f_rev([(-1.5,-1.35),(1.45,-1.35),(1.62,-1.15),(1.62,.55),(1.4,.9),(-1.5,.9)],BALL,up,.1),1),(bar(T(4.4),T(.9),(0,0,1),(.80,.86),(.86,1.25),.4),.5),(sl,.35),(bar(T(3.6)+up*.0,T(1.5),(0,0,1),(.88,.18),(.93,.18),.1),.3)],T(7.2)+A((-.5,-3.2,-2.2)),BALL+A((2.2,2.2,1.6)),.12,.03)
fo=paint(fo,'fknu_forge');fo=cut(fo,[MACH(rod(T(SL0+1),T(SL0),1.6,28)),MACH(rod(T(SL0+.1),T(3.2),rt,18)),MACH(rod(T(SL0+.01),T(SL0-.1),rt+.1,24,rt)),MACH(rod(B2(-1.6),B2(-1.28),1.3,36)),MACH(rod(B2(1.5),B2(HT),2.2,36))])
plug=MACH(rev([(0,-1.38),(.7,-1.38),(.85,-1.30),(1.1,-1.30),(1.1,-1.36),(1.36,-1.36),(1.36,-1.2),(0,-1.2)],BALL,up,26))
bt=BB-zb;boot=paint(rev([(0,HT-.1),(1.25,HT-.1),(1.4,HT),(1.42,HT+.14),(1.3,HT+.2),(1.38,HT+.34),(1.32,HT+.5),(1.12,HT+.62),(1.10,HT+.70),(1.12,HT+.78),(1.04,bt-.2),(.9,bt-.12),(.96,bt-.06),(.96,bt),(0,bt)],BALL,up,26),'rubbersh')
ring=MACH(rev([(1.30,HT+.16),(1.42,HT+.13),(1.42,HT+.22),(1.30,HT+.22)],BALL,up,26))
a,b=TAPER['t'];zt=BT-zb;hz=zt+1.42                                  # cotter pin height
stud=union([MACH(rev([(0,bt-.4),(a,bt-.4),(a,bt),(b,zt),(0,zt)],BALL,up,28)),thread(B2(zt-.02),B2(zt+1.75),b,.18,'fknu_mach',12),MACH(rod(B2(zt+1.75),B2(zt+1.85),b*.8,18,b*.65))])
CD=unit((1,0,0));stud=stud-rod(B2(hz)-CD*2,B2(hz)+CD*2,.13,10)
jp=[prism([(1.27*math.cos(i*math.pi/3),1.27*math.sin(i*math.pi/3)) for i in range(6)],NUTJ,T(SL0+NUTJ-.01),D,(0,0,1))];jc=union([rod(T(SL0+NUTJ+.0),T(SL0+NUTJ/2),1.09,32,1.40),rod(T(SL0+NUTJ/2+.001),T(SL0-.02),1.40,32,1.09)])
jam=paint(jp[0]^jc,'zinc')-rod(T(SL0+2),T(SL0-1),rt,18)
en=union([fo,plug,boot,ring,stud,jam]).simplify(.002);make('front_tie_rod_end',en,'fknu_forge',col,MATS)
# castle nut and cotter pin
rh=1.05;hx=prism([(rh*math.cos(i*math.pi/3),rh*math.sin(i*math.pi/3)) for i in range(6)],1.05,B2(zt),up,(1,0,0));cr=rod(B2(zt+1.0),B2(zt+1.62),.86,28)
nt=cut(union([hx^rod(B2(zt),B2(zt+1.05),1.06,32,1.04)^union([rod(B2(zt),B2(zt+.16),.92,32,1.06),rod(B2(zt+.159),B2(zt+.9),1.06,32),rod(B2(zt+.899),B2(zt+1.05),1.06,32,.92)]),cr]),
  [rod(B2(zt-.1),B2(zt+2),b,18)]+[prism([(-.15,-2),(.15,-2),(.15,2),(-.15,2)],1,B2(zt+1.27),up,(-math.sin(t),math.cos(t),0)) for t in(0,math.pi/3,2*math.pi/3)])
cw=.105;cp=[B2(hz)-A((1.02,0,0)),B2(hz)+A((.9,0,0))]
leg=[pipe([B2(hz)+A((-.9,s*.05,0)),B2(hz)+A((.5,s*.05,0)),B2(hz)+A((.88,s*.07,-.01)),B2(hz)+A((1.02,s*.14,-.12*1)),B2(hz)+A((1.12+(.06 if s>0 else 0),s*.55,-.22)),B2(hz)+A((.98,s*.92,-.24))],.075,8,4) for s in(-1,1)]
eye=pipe([B2(hz)+A((-.85,-.05,0)),B2(hz)+A((-1.0,-.06,0)),B2(hz)+A((-1.15,-.2,0)),B2(hz)+A((-1.38,-.17,0)),B2(hz)+A((-1.46,0,0)),B2(hz)+A((-1.38,.17,0)),B2(hz)+A((-1.15,.2,0)),B2(hz)+A((-1.0,.06,0)),B2(hz)+A((-.85,.05,0))],.075,8,3)
# the pin rests on the floor of the slot
drop=A((0,0,-(hz-.075-(zt+1.27))-.012));pinz=paint(union(leg+[eye]).translate(tuple(drop)),'steel')
make('front_tie_rod_nut',union([paint(nt,'zinc'),pinz]),'zinc',col,MATS)
# ================= joints, from hardpoints
L=lambda v:[round(float(q),3) for q in v];J={}
def j(k,a,b_,t,at,d,size,src,by):J[k]=dict(a=a,b=b_,type=t,at=L(at),dir=L(unit(d)),size=round(size,2),src=src,by=by)
j('front_knuckle.lower','front_lower_arm','front_knuckle','bore',LB[0],LB[1],TAPER['l'][0],'manual 288448921',['front_lower_ball_joint_nut'])
j('front_knuckle.upper','front_upper_arm','front_knuckle','bore',UB[0],UB[1],TAPER['u'][0],'manual 288448921',['front_upper_ball_joint_nut'])
c=ang(RT,TABS[0],XF);j('front_dust_cover.knuckle','front_knuckle','front_dust_cover','face',c,ux,.95,'manual 288448921',['front_dust_cover_bolts'])
j('front_dust_cover_bolts.knuckle','front_knuckle','front_dust_cover_bolts','thread',c,ux,RBM,'manual 288448921','itself')
j('front_abs_sensor.knuckle','front_knuckle','front_abs_sensor','face',(XS,*SENS[1:]),-ux,.9,'manual 215899700',['front_abs_sensor_bolt'])
j('front_abs_sensor.clip','front_knuckle','front_abs_sensor','clamp',CLIPP,(0,-1,0),.48,'estimate','itself')
j('front_abs_sensor.body','body','front_abs_sensor','plug',CONN,(1,0,0),.6,'manual 215899700, place estimate','itself')
j('front_abs_sensor_bolt.knuckle','front_knuckle','front_abs_sensor_bolt','thread',(XS,*SBOLT[1:]),-ux,RBM,'manual 215899700','itself')
j('front_tie_rod.rack','steering_rack','front_tie_rod','face',T(LR-.22),D,.72,'manual 576451233','itself')
j('front_tie_rod_end.rod','front_tie_rod','front_tie_rod_end','thread',T(SL0),D,rt,'manual 576451233','itself')
j('front_tie_rod_end.knuckle','front_knuckle','front_tie_rod_end','bore',TB[0],-TB[1],TAPER['t'][0],'manual 576368812',['front_tie_rod_nut'])
j('front_tie_rod_nut.end','front_tie_rod_end','front_tie_rod_nut','thread',(TB[0][0],TB[0][1],BT),up,TAPER['t'][1],'manual 576368812','itself')
json.dump(J,open(os.path.join(ROOT,'..','joints','fknu.json'),'w'),indent=1)
save('fknu')
