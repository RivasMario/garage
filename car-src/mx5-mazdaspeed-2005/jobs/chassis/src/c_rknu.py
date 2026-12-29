"""Rear knuckle, dust cover and ABS sensor, driver's side. Manual 288772242 (knuckle, cover pressed on: no bolts), 216021319 (sensor)."""
from ch import *
from csg import *
import csg,json
col=bpy.context.scene.collection
mat('rknu_iron',(74,73,72),.6,.4,'cast',.7,uvs=.35);mat('rknu_mach',(158,156,150),.36,.85,'cast',.12,uvs=.4);mat('rknu_plast',(24,25,27),.5,0,'cast',.12,uvs=.4);mat('rknu_sheet',(40,41,43),.42,.35,'cast',.12,uvs=.2);mat('rknu_pick',(120,118,112),.4,.85)
_,CY,CZ=hp.REAR_WHEEL
def Q(x,y,z):return (x,CY+y,CZ+z)
def cir(r,a,x):a=math.radians(a);return Q(x,r*math.cos(a),r*math.sin(a))
B0,B1=hp.RH['bearing_x'];BR=hp.RH['bearing_r'];XI=66.0;SEAT=69.7;NOSE=71.2;NR=5.0        # ring casting: inboard face, seat of the dust cover, end and radius of the nose
RI='rknu_mach'
def mach(g):return paint(g,RI)
UP=np.array(hp.R_UP['out'],float);LO=np.array(hp.R_LOW['out'],float);UR=hp.R_UP['out_r'];UL=hp.R_UP['out_len'];HL=(UL-.6)/2
LL=5.1                                                                                     # hardpoints: +-5.1 between the steel sleeves of the lower arm's outer bushings (its tubes end at +-5.4)
LR=2.1
EARS=[np.array(p,float) for p in hp.RC_BOLTS];EI,EO=hp.RC_EAR
SA=15;SE=np.array((0,math.cos(math.radians(SA)),math.sin(math.radians(SA))));ST=np.array((0,-SE[2],SE[1]));SF=7.0     # sensor: direction from the axle, along the disc, distance of its seat
def S(x,e,t):return np.array((0,CY,CZ))+np.array((x,0,0))+SE*e+ST*t
SB=[S(67.75,SF,t) for t in(-1.05,1.05)]
BB=np.array(Q(67.0,3.3,7.4))                                                              # seat of the cable bracket on the knuckle, bolt from above
# ================= knuckle
def leg_items():
    a=np.array(Q(67.4,-.5,4.6));b=np.array(UP)+(0.25,0,-1.5);d=(b-a)/np.linalg.norm(b-a);n=np.array((-d[2],0,d[0]));n/=-np.linalg.norm(n)
    y=np.array((0,1.,0));P=lambda t,v:a+(b-a)*t+y*v
    web=f_scroll([P(0,0),P(.45,.05),P(1,0)],[2.7,1.95,1.6],n,.42)
    r1=f_chain([P(-.05,2.9),P(.4,1.75),P(1.0,1.45)],[.95,.8,.75]);r2=f_chain([P(-.05,-2.9),P(.4,-1.8),P(1.0,-1.45)],[.95,.8,.75])
    return [(web,.5),(r1,.45),(r2,.45)],(a,d,n)
legs,(La,Ld,Ln)=leg_items()
it=[(f_rev([(0,66.32),(5.25,66.32),(5.65,66.75),(5.65,68.9),(5.45,69.45),(0,69.45)],(0,CY,CZ),(1,0,0),.15),.4)]
it+=legs+[(f_rev([(0,-HL+.12),(UR-.17,-HL+.12),(UR-.17,HL-.12),(0,HL-.12)],UP,(0,1,0),.12),.9)]
it+=[(f_prism([(-1.0,-.75),(1.0,-.75),(1.0,.75),(-1.0,.75)],1.3,UP+(1.0,-1.35,-2.75),(0,0,1),(0,1,0),.15),.4)]       # square cast lug under the front end of the tube
for e in EARS:it.append((f_rev([(0,.1),(1.25,.1),(1.4,.35),(1.4,1.6),(0,1.6)],(EI,e[1],e[2]),(1,0,0),.08),.35))
e0,e1=EARS;xm=68.35
yz=lambda e:(xm-.05,e[1],e[2])
it+=[(f_scroll([yz(e0),Q(68.05,-7.6,-3.5),Q(67.9,-3.6,-3.4)],[1.15,1.35,2.1],(1,0,0),.62),.9),(f_scroll([yz(e1),Q(68.05,-6.9,5.5),Q(67.9,-2.4,4.4)],[1.15,1.35,2.2],(1,0,0),.62),.9)]
it+=[(f_prism([(CY-4.5,CZ-4.5),(CY-7.9,CZ-3.3),(CY-7.0,CZ-.4),(CY-6.9,CZ+2.0),(CY-7.3,CZ+5.2),(CY-3.5,CZ+5.5)],1.0,(67.9,0,0),(1,0,0),(0,1,0),.12),.5)]     # web between the ears
it+=[(f_chain([Q(67.2,-5.0,4.4),Q(67.35,-8.8,5.7)],[.5,.38]),.45),(f_chain([Q(67.2,-4.8,-3.0),Q(67.35,-9.4,-3.6)],[.5,.38]),.45)]                 # stiffening ribs behind the ears
# lower leg: two side walls, web, cross ribs, tube
LT=LO-(0,CY,CZ)
it+=[(f_rev([(0,-LL+.12),(LR-.17,-LL+.12),(LR-.17,LL-.12),(0,LL-.12)],LO,(0,1,0),.12),.7)]
for s in(-1,1):it.append((f_scroll([Q(67.3,s*3.5,-3.9),Q(67.2,s*3.45,-6.6),Q(66.6,s*(LL-1.15),-11.4)],[1.35,1.05,1.05],(0,1,0),.62),.55))
it+=[(f_prism([(CY-3.4,CZ-3),(CY+3.4,CZ-3),(CY+3.5,CZ-7),(CY+LL-1,CZ-12.3),(CY-LL+1,CZ-12.3),(CY-3.5,CZ-7)],.85,(66.75,0,0),(1,0,0),(0,1,0),.12),.5)]
it+=[(f_chain([Q(66.4,-3.2,-8.2),Q(66.4,3.2,-8.2)],.42),.4),(f_chain([Q(66.6,0,-5.0),Q(66.2,0,-11)],.36),.4),(f_chain([Q(67.75,0,-5.2),Q(67.4,0,-11.2)],[.42,.5]),.5)]
# sensor block behind, bracket boss on top
it+=[(f_prism([(66.3,-1.9),(68.95,-1.9),(68.95,1.9),(66.3,1.9)],SF+.08-3.6,S(0,3.6,0),SE,(1,0,0),.18),.5)]
it+=[(f_chain([Q(67.3,2.5,4.4),BB-(0,0,1.0)],[1.5,.95]),.6),(f_chain([BB-(0,0,1.0),BB-(0,0,.3)],.92),.2)]
lo,hi=(60.6,CY-14,CZ-15.1),(69.8,CY+LL+3.6,CZ+16.1)
body=field(it,lo,hi,.17,.03);seam=field(it,lo,hi,.17,.045,inset=-.05)
# parting line: a thin raised seam in the middle plane of the plate, and along the leg
pl=np.array(Q(67.75,0,6.6));T=.055
flat=M.cube((2*T,40,40),True).translate((68.0,CY,CZ-13.4));flat2=M.cube((2*T,20,20),True).translate((67.05,CY,CZ-16));sl=place(M.cube((30,30,2*T),True),UP,Ln)
low=union([seam^flat^M.cube((9,40,40),True).translate((68,CY,CZ-13.4)),seam^sl^M.cube((9,30,14),True).translate((64,CY,CZ+14.6))])
g=union([body,low])-X(60,66.17,CY,CZ,5.6,64)
A=lambda x,t,r,n=64:X(x,t,CY,CZ,r,n)
# machined pieces that are added
g=union([g,mach(A(SEAT-.7,NOSE-.12,NR)),mach(rod((NOSE-.121,CY,CZ),(NOSE,CY,CZ),NR,64,NR-.12)),A(SEAT-1.2,SEAT,5.75),mach(rod((XI,CY,CZ),(XI+.1,CY,CZ),4.45,64,4.55)),mach(A(XI+.09,XI+.6,4.55)),*[mach(X(EO-.5,EO,e[1],e[2],1.3,36)) for e in EARS],
 Y(UP[1]-HL-.1,UP[1]+HL+.1,UP[0],UP[2],UR,44),Y(LO[1]-LL-.1,LO[1]+LL+.1,LO[0],LO[2],LR-.02,40)])
slab=lambda x0,x1,y0,y1,z0,z1:M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
CUT=[mach(slab(EO,EO+3,CY-20,CY+20,CZ-20,CZ+20)-A(60,75,6.35)),mach((A(SEAT,SEAT+3,7.5)-A(60,75,NR))),      # ear faces, cover seat, room for the drive shaft joint
 mach(A(B0,NOSE+1,BR)),mach(A(XI-1,B0+.5,3.2)),mach(rod((NOSE-.18,CY,CZ),(NOSE+.02,CY,CZ),BR,64,BR+.2)),mach(rod((XI-.02,CY,CZ),(XI+.14,CY,CZ),3.34,64,3.2)),
 mach(A(B1,B1+.19,BR+.19)),                                                                       # groove of the retaining ring, outboard of the bearing
 mach(slab(55,75,UP[1]-HL-3,UP[1]-HL,UP[2]-2.35,UP[2]+4)),mach(slab(55,75,UP[1]+HL,UP[1]+HL+3,UP[2]-2.35,UP[2]+4)),mach(Y(UP[1]-9,UP[1]+9,UP[0],UP[2],1.78,40)),
 mach(slab(60,69,LO[1]-LL-4,LO[1]-LL,LO[2]-3,LO[2]+3.4)),mach(slab(60,69,LO[1]+LL,LO[1]+LL+4,LO[2]-3,LO[2]+3.4)),mach(Y(LO[1]-9,LO[1]+9,LO[0],LO[2],.606,24))]
for s in(-1,1):CUT.append(mach(rod((LO[0],LO[1]+s*(LL+.01),LO[2]),(LO[0],LO[1]+s*(LL-.12),LO[2]),.74,24,.6)))
er=hp.RC_BOLT['thread']/2+.05
for e in EARS:CUT+=[mach(X(EI-2,EI,e[1],e[2],1.12,28)),mach(X(EI-1,EO+1,e[1],e[2],er,24)),mach(rod((EO+.01,e[1],e[2]),(EO-.1,e[1],e[2]),er+.1,24,er))]
CUT+=[mach(prism([(66,-2.5),(69.4,-2.5),(69.4,2.5),(66,2.5)],2,S(0,SF,0),SE,(1,0,0))),mach(rod(BB,BB+(0,0,2),1.25,28))]
for p in SB:CUT+=[mach(rod(p-SE*1.9,p+SE,.4,16)),mach(rod(p+SE*.01,p-SE*.09,.49,16,.4))]
CUT+=[mach(rod(BB-(0,0,1.9),BB+(0,0,1),.4,16)),mach(rod(BB+(0,0,.01),BB-(0,0,.09),.49,16,.4))]
g=cut(g,CUT)
# upper bushing: rubber with lips, steel sleeve
v=lambda r,h:(r,h)
rub=paint(rev([(.9,-HL-.24),(1.55,-HL-.24),(1.95,-HL-.12),(1.95,-HL+.001),(1.8,-HL+.02),(1.8,HL-.02),(1.95,HL-.001),(1.95,HL+.12),(1.55,HL+.24),(.9,HL+.24)],UP,(0,1,0),40),'bushrub')
slv=paint(rev([(.61,-UL/2),(.9,-UL/2),(.96,-UL/2+.06),(.96,UL/2-.06),(.9,UL/2),(.61,UL/2)],UP,(0,1,0),32),'steel')
g=union([g,rub-Y(UP[1]-5,UP[1]+5,UP[0],UP[2],.93,32),slv]).simplify(.018)
g=max(g.decompose(),key=lambda s:s.volume())
make('rear_knuckle',g,'rknu_iron',col,MATS)
KN=g
# ================= dust cover: pressed sheet, collar pressed on the nose of the knuckle
MID=180-6;TH=.14;RO=14.5
def ss(t):t=min(1,max(0,t));return t*t*(3-2*t)
def dang(a,b):return (a-b+180)%360-180
BEADS=[(MID-64,.42,7.6,12.9),(MID-93,.42,7.2,12.9),(MID-124,.42,7.2,12.9),(MID-155,.42,7.2,12.9),(MID+175,.42,7.2,12.9),(MID+146,.42,7.2,12.9),(MID+118,.42,7.2,12.9),(MID+89,.42,7.2,12.9),(MID+63,.42,7.6,12.9)]
def outer(a):
    d=abs(dang(a,MID));up=dang(a,MID)<0                     # up: above the caliper
    k0,k1=(44,58) if up else (46,59)
    return 6.4+(RO-.2-6.4)*ss((d-k0)/(k1-k0))**.8 if d<k1 else RO-.2
ang=[];a=0
while a<360:
    d=min(abs(dang(a,b[0])) for b in BEADS);e=abs(dang(a,MID));ang.append(a);a+=1.0 if 40<e<60 else 1.5 if d<6 else 3.0
rings_=[]
for a in ang:
    R=outer(a);w=max(ss((R-14.05)/.22),.06);P=[(NR+TH/2,70.7),(NR+TH/2,69.98),(NR+TH/2+.05,SEAT+.13),(NR+TH/2+.18,SEAT+TH/2),(5.8,SEAT+TH/2)]
    for k in range(19):
        r=5.95+(R-5.95)*k/18;x=SEAT+TH/2+.68*ss((r-6.1)/2.0)+.12*ss((r-12.6)/1.2)
        for b,wd,r0,r1 in BEADS:
            y=r*math.radians(dang(a,b));
            if abs(y)<wd*2:x+=.36*(math.cos(math.pi*y/(wd*2))*.5+.5)*ss((r-r0)/.7)*ss((r1-r)/.7)
        P.append((r,x))
    x=P[-1][1];q=.2*min(1,w*1.2);P+=[(R+q*.7,x+.06*w),(R+q,x+.22*w),(R+q,x+1.45*w),(R+q+.09*w,x+1.58*w),(R+q+.2*w,x+1.6*w)]
    P=np.array(P);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;n=np.c_[-t[:,1],t[:,0]]*TH/2
    loop=np.r_[P+n,(P-n)[::-1]];c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    rings_.append([(x,CY+r*c,CZ+r*s) for r,x in loop])
rr=np.array(rings_);N,K,_=rr.shape;f=[]
for i in range(N):
    for j in range(K):p,q,u,w=i*K+j,i*K+(j+1)%K,(i+1)%N*K+j,(i+1)%N*K+(j+1)%K;f+=[(p,q,w),(p,w,u)]
f=np.array(f);vv=rr.reshape(-1,3)
if (np.cross(vv[f[:,1]],vv[f[:,2]])*vv[f[:,0]]).sum()<0:f=f[:,::-1]
g=M(m.Mesh64(vv,f.astype('uint64')));assert not g.is_empty(),g.status()
def slot(a,r,hw,hl):
    c=np.array(cir(r,a,68.5));d=np.array(cir(r+1,a,68.5))-c;return prism([(-hl,-hw),(hl,-hw),(hl,hw),(-hl,hw)],4,c,(1,0,0),d)
g=cut(g,[slot(MID+189.5,9.4,.33,.33)]+[slot(MID+161+k*4.6,8.6,.17,.62) for k in(-1,0,1)]).simplify(.024)       # one square hole and three slots (photo)
make('rear_dust_cover',max(g.decompose(),key=lambda s:s.volume()),'rknu_sheet',col,MATS,30)
# ================= ABS sensor
pr=lambda pts,e0,e1,m,b=.08:paint(prism(pts,e1-e0,S(0,e0,0),SE,(1,0,0),b),m)
EAR=.42
ear=pr(disc_outline([(66.9,-1.45,.45),(66.9,1.45,.45),(68.1,-1.2,.68),(68.1,1.2,.68)],16),SF,SF+EAR,'zinc',.05)
bd=[pr([(63.95,-1.0),(64.35,-1.4),(65.95,-1.4),(65.95,1.4),(64.35,1.4),(63.95,1.0)],6.25,8.6,'rknu_plast',.12),pr([(65.6,-1.4),(66.75,-1.4),(66.75,1.4),(65.6,1.4)],SF,8.25,'rknu_plast',.12),
 paint(rod(S(65,6.0,0),S(65,6.4,0),.78,24),'rknu_plast'),paint(rod(S(65,5.12,0),S(65,6.1,0),.5,24),'rknu_pick'),paint(rod(S(65,8.55,-.45),S(65,8.72,-.45),.48,20),'rknu_plast')]
o=csg.M.batch_boolean([ear]+bd,m.OpType.Add)
o=cut(o,[paint(rod(p-SE*.1,p+SE*1,.44,18),'steel') for p in SB]+[paint(rod(p+SE*(EAR+.0),p+SE*3,.97,22),'rknu_plast') for p in SB]+[paint(rod(S(65,8.6,-.45),S(65,8.9,-.45),.22,6),'bore')])
c0=S(65,7.55,1.2);c1=S(65,7.55,3.1)
bx=lambda c,s,m,R=np.eye(3):paint(M.cube(s,True).transform(np.c_[np.array(R),np.array(c,float)]),m)
CP=np.array(Q(64.75,3.3,8.75))                                              # cable in the bracket of the knuckle
XB=47.0;PB=np.array(Q(XB,-15.4,3.6));CB=PB+(.75,0,2.75);CON=np.array(Q(XB,-14.4,11.4))              # wall of the body: bracket and connector lie on x=47
way=[S(65,7.55,1.6),S(65,7.55,3.1),Q(64.9,6.75,6.6),Q(64.8,5.5,8.35),CP,Q(63.9,1.2,8.7),Q(62.4,-1.4,8.3),Q(60.2,-4.6,7.7),Q(56.6,-8.6,7.0),Q(52.4,-12.6,6.0),Q(49.4,-14.9,6.1),CB+(.45,.05,-.1),CB,
     CB+(-.02,.05,1.0),Q(48.35,-15.2,7.4),Q(49.6,-14.8,8.6),Q(49.5,-14.62,9.2),CON+(1.7,0,0)]
way[-5:]=[Q(48.3,-15.2,8.0),Q(49.1,-15.0,9.3),Q(50.2,-14.7,10.25),Q(50.65,-14.45,11.1),CON+(2.3,0,0)]
wp=spline(way,7);cab=paint(pipe(wp,.27,12,raw=True),'rubber')
def near(p):return int(np.argmin(np.linalg.norm(wp-np.array(p),axis=1)))
def sleeve(p,L,r,m,prof=None,n=14):
    i=near(p);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(wp,axis=0),axis=1))];s=np.linspace(max(0,d[i]-L/2),d[i]+L/2,9 if prof is None else 21)
    q=np.stack([np.interp(s,d,wp[:,k]) for k in range(3)],1);return paint(pipe(q,r if prof is None else prof,n,raw=True),m),q
relief,_=sleeve(way[1],0,1,'rubbersh') if 0 else (paint(rev([(0,-.5),(.82,-.5),(.82,0),(.72,.25),(.66,.6),(.58,1.2),(.46,2.1),(.52,2.12),(.52,2.4),(.4,2.42),(0,2.42)],c0,c1-c0,18),'rubbersh'),0)
tb,q1=sleeve(CP,3.6,.4,'zinc')                                              # steel tube of the sensor bracket round the cable
lips=[sleeve(q1[k],.35,.5,'rubbersh')[0] for k in(0,-1)]
# bracket on the knuckle: tab under the bolt, upstand, saddle
t=.2;tab=paint(union([rod(BB,BB+(0,0,t),.95,24),slab(CP[0]-.1,BB[0],BB[1]-.95,BB[1]+.95,BB[2],BB[2]+t),slab(CP[0]-.1,CP[0]+t-.1,BB[1]-.95,BB[1]+.95,BB[2],CP[2]-.1),Y(BB[1]-.95,BB[1]+.95,CP[0],CP[2],.52,16)]),'zinc')
tab=cut(tab,[paint(rod(BB-(0,0,1),BB+(0,0,.6),.44,18),'steel')])
# bracket on the body: plate with two bolts, tongue and saddle; rubber sleeves on both sides (manual 216021319)
BO=[PB+(t,0,z) for z in(-.95,.95)]
CS=np.array(CB)
pls=paint(prism(disc_outline([(-1.35,-.6,.4),(-1.35,.6,.4),(1.35,-.6,.4),(1.35,.6,.4)],12)[::1],t,PB,(1,0,0),(0,0,1)),'zinc')
tong=paint(union([slab(XB,XB+t,PB[1]-.7,PB[1]+.7,PB[2]+1.2,CS[2]+.6)]),'zinc')
i=near(CS);dc=wp[i+1]-wp[i-1];dc/=np.linalg.norm(dc)
PB2=PB
sad=paint(union([hull(rod(CS-dc*.45,CS+dc*.45,.47,18),slab(XB,XB+t,CS[1]-.55,CS[1]+.55,CS[2]-.45,CS[2]+.5))]),'zinc')
pls=cut(pls,[paint(rod(b-(1,0,0),b+(1,0,0),.44,18),'steel') for b in BO])
k=near(CS);s1,_=sleeve(wp[near(CS)-5],2.0,0,'rubbersh',lambda u:.36+.1*(u>.86 or u<.1));s2,_=sleeve(wp[near(CS)+8],1.5,0,'rubbersh',lambda u:.36+.1*(u>.86 or u<.1))
gm,_=sleeve(way[-4],1.2,0,'rubbersh',lambda u:.42+(.26 if .28<u<.42 or .58<u<.72 else 0))      # grommet with its groove
# connector: plugged into the body side, latch on top
con=union([bx(CON+(.72,0,0),(1.44,1.7,1.25),'connector'),bx(CON+(1.55,0,0),(.7,1.35,1.0),'connector'),bx(CON+(.85,0,.72),(1.3,.6,.22),'connector'),bx(CON+(1.3,0,.86),(.35,.6,.22),'connector')]+[bx(CON+(.75,s*.86,z),(1.1,.1,.14),'connector') for s in(-1,1) for z in(-.35,0,.35)]+[paint(rod(CON+(1.8,0,0),CON+(2.35,0,0),.42,16,.34),'rubbersh')])
o=union([o,relief,cab,tb,*lips,tab,pls,tong,sad,s1,s2,gm,con]).simplify(.008)
print('sensor pieces',len(o.decompose()))
make('rear_abs_sensor',o,'rknu_plast',col,MATS)
# bolts: two on the sensor, one on the knuckle bracket, two on the body bracket (all number 3 in manual 216021319)
def screw(p,d,L):p=np.array(p,float);d=np.array(d,float);return union([csg.bolt(p,d,.68,None,1.3),thread(p-d*L,p+d*.02,.4,.21,n=10)])
make('rear_abs_sensor_bolt',union([screw(p+SE*EAR,SE,1.7) for p in SB]+[screw(BB+(0,0,t),(0,0,1),1.5)]+[screw(b,(1,0,0),1.2) for b in BO]).simplify(.012),'zinc',col,MATS)
# ================= joints
L=lambda p:[round(float(c),3) for c in p]
J={
"rear_knuckle.lower_arm":dict(a="rear_lower_arm",b="rear_knuckle",type="bore",at=L(LO),dir=[0,1,0],size=hp.R_LOW['out_bolt'],src="manual 580736093",by=["rear_lower_arm_outer_bolt"]),
"rear_knuckle.upper_arm":dict(a="rear_upper_arm",b="rear_knuckle",type="bore",at=L(UP),dir=[0,1,0],size=hp.R_UP['out_bolt'],src="manual 580820987",by=["rear_upper_arm_outer_bolt"]),
"rear_dust_cover.knuckle":dict(a="rear_knuckle",b="rear_dust_cover",type="face",at=L(Q(SEAT,0,5.4)),dir=[1,0,0],size=NR*2,src="manual 288772242",by="itself"),
"rear_abs_sensor.knuckle":dict(a="rear_knuckle",b="rear_abs_sensor",type="face",at=L((SB[0]+SB[1])/2),dir=L(SE),size=2.6,src="manual 216021319",by=["rear_abs_sensor_bolt"]),
"rear_abs_sensor.bracket":dict(a="rear_knuckle",b="rear_abs_sensor",type="face",at=L(BB+(-.7,0,0)),dir=[0,0,1],size=1.9,src="manual 288772242",by=["rear_abs_sensor_bolt"]),
"rear_abs_sensor.body":dict(a="body",b="rear_abs_sensor",type="plug",at=L(CON),dir=[1,0,0],size=1.7,src="estimate",by="itself"),
"rear_abs_sensor_bolt.knuckle":dict(a="rear_knuckle",b="rear_abs_sensor_bolt",type="thread",at=L(SB[1]),dir=L(SE),size=.8,src="manual 216021319",by="itself")}
json.dump(J,open(ROOT+'/../joints/rknu.json','w'),indent=1)
if 1:
    for a,b in(('rear_knuckle','rear_dust_cover'),('rear_knuckle','rear_abs_sensor'),('rear_dust_cover','rear_abs_sensor'),('rear_dust_cover','rear_abs_sensor_bolt'),('rear_knuckle','rear_abs_sensor_bolt'),('rear_abs_sensor','rear_abs_sensor_bolt')):
        w=solid(bpy.data.objects[a])^solid(bpy.data.objects[b]);print('overlap',a,b,round(w.volume(),4))
save('rknu')
