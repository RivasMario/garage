"""Fuel vapor (EVAP) parts under the shelf behind the seats: charcoal canister in its pressed cradle, leak detection pump, air filter, evaporative chamber, hoses (manual 445172214; space and ports: BRIEF3.md)."""
from ch import *
import json,manifold3d as m,lib
c=csg;M_=c.M;A_=lambda *p:np.array(p,float);CS=m.CrossSection;RJ=m.JoinType.Round
mat('evap_can',(25,26,28),.5,0,'rubber',.22,uvs=.2);mat('evap_weld',(38,39,41),.38,0,'rubber',.1,uvs=.2);mat('evap_steel',(128,128,124),.46,.7,'cast',.12,uvs=.3);mat('evap_filt',(66,68,71),.5,0,'rubber',.2,uvs=.25)
mat('evap_pump',(33,34,36),.42,0,'rubber',.12,uvs=.3);mat('evap_sol',(150,146,132),.4,.8,'cast',.1,uvs=.4);mat('evap_lbl',(206,206,198),.5);mat('evap_pipe',(56,58,60),.4,.6,'cast',.1,uvs=.3)
SHELF=-33.6;TH=.18;WALL=201.17;PINZ=-30.5                                            # shelf underside; sheet of the brackets; shelf's rear wall
CB=[(-1,187),(17,187),(-1,197),(17,197)];PB=[(-8,187.5),(-19,187.5)];BR=.3
# ports given by the neighbours
TANKN=A_(-24.0,197.0,-41.0);PURGE=A_(-22.6,184.5,-41.0)
# our own ports: where a hose is pushed on (tip of the nipple, direction out of the part, nipple radius, hose radius)
CX0,CX1=-3.0,19.0
cP=A_(-5.3,187.2,-39.25);cM=A_(-5.5,192.0,-38.4);cT=A_(-5.3,195.2,-39.35)  # canister: purge, pump, tank
PC=A_(-16.2,190.9,0);pL=A_(-11.0,189.6,-39.0);pU=A_(-10.9,191.6,-36.1)      # pump: lower and upper port
FC=A_(0,196.9,-36.2);FX0,FX1,FR=-19.6,-11.6,2.5;fI=A_(-9.5,196.9,-36.2);fO=A_(-21.6,196.9,-35.3)   # filter
CH=A_(-28.5,201.95,-34.7);chN=A_(-28.5,201.95,-36.2)                      # chamber: middle of its floor, nipple's lower end
RM,RT,RP,RC=.95,.68,.7,.85                                               # hose radii: pump hoses, tank vapor, purge, chamber
NM,NT,NP,NC=.72,.5,.4,.62                                                # nipple radii
def rr(x0,x1,y0,y1,r,n=32):return CS([[(x0+r,y0+r),(x1-r,y0+r),(x1-r,y1-r),(x0+r,y1-r)]]).offset(r,RJ,2,n) if r else CS([[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]])
def ci(x,y,r,n=20):return CS.circle(r,n).translate((x,y))
def soft(s,a,n=24):return s.offset(-a,RJ,2,n).offset(2*a,RJ,2,n).offset(-a,RJ,2,n).simplify(.004)
def exz(s,z0,z1):return s.extrude(z1-z0).translate((0,0,z0))
def exx(s,x0,x1):return s.extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))     # section (y, z) along x
def bx(x0,x1,y0,y1,z0,z1):return M_.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def slabx(s,x0,x1,bev,ends=(1,1)):
    """section along x with rounded-off end edges"""
    L=[(x0,-bev if ends[0] else 0),(x0+bev*.3,-bev*.3 if ends[0] else 0),(x0+bev,0),(x1-bev,0),(x1-bev*.3,-bev*.3 if ends[1] else 0),(x1,-bev if ends[1] else 0)]
    e=.002;s=s.simplify(.004);return c.union([M_.batch_hull([exx(s.offset(o0,RJ,2,40),a,a+e),exx(s.offset(o1,RJ,2,40),b-e,b)]) for (a,o0),(b,o1) in zip(L,L[1:])])
def nip(base,tip,r,wall=.13,n=20,bead=.07):
    """hose nipple with a rolled bead near its tip; returns (solid, bore)"""
    a,b=A_(*base),A_(*tip);L=np.linalg.norm(b-a);d=(b-a)/L
    return c.rev([(0,0),(r-.02,0),(r-.02,L-.62),(r+bead-.02,L-.46),(r+bead-.02,L-.36),(r-.06,L-.05),(r-.1,L),(0,L)],a,d,n),c.rod(b-d*min(L*.92,2.2),b+d,r-wall,14)
def lb(p,r=.56,L=1.15,tr=BR,dn=(0,0,-1)):
    """light flange bolt: head on p facing down, thread up"""
    p=A_(*p);d=A_(*dn);q=lambda h:p+d*h
    h=c.paint(c.union([c.rod(q(0),q(.1),r*1.42,22,r*1.36),c.rod(q(.08),q(.17),r*1.36,22,r*1.02),c.rod(q(.05),q(.58),r,6),c.rod(q(.58),q(.66),r,6,r*.84)])-c.rod(q(.56),q(.9),r*.5,12,r*.62),'zinc')
    return c.union([h,c.thread(q(.02),q(-L),tr,.24,'zinc',9)])
def hose(pts,r,n=20,step=13):
    """round hose along straight pieces with true arcs: pts = [(point, bend radius)]"""
    P=[A_(*p) for p,_ in pts];R=[b for _,b in pts];st=[(P[0],P[1]-P[0])]
    for i in range(1,len(P)-1):
        u=P[i]-P[i-1];lu=np.linalg.norm(u);u=u/lu;w=P[i+1]-P[i];lw=np.linalg.norm(w);w=w/lw;a=math.acos(np.clip(u@w,-1,1));t=R[i]*math.tan(a/2)
        assert t<lu and t<lw,(i,t,lu,lw)
        k=np.cross(u,w);k/=np.linalg.norm(k);s=P[i]-u*t;nn=np.cross(k,u);C=s+nn*R[i]
        for q in np.linspace(0,a,max(3,int(math.degrees(a)/step)+2)):T=u*math.cos(q)+nn*math.sin(q);st.append((C-R[i]*(nn*math.cos(q)-u*math.sin(q)),T))
    st.append((P[-1],P[-1]-P[-2]))
    for (a,_),(b,_t) in zip(st,st[1:]):assert np.linalg.norm(b-a)>1e-3
    # the two rims are rounded off a little
    T0=st[0][1]/np.linalg.norm(st[0][1]);T1=st[-1][1]/np.linalg.norm(st[-1][1])
    q=[(st[0][0],T0,r-.07),(st[0][0]+T0*.07,T0,r)]+[(p,t/np.linalg.norm(t),r) for p,t in st[1:-1]]+[(st[-1][0]-T1*.07,T1,r),(st[-1][0],T1,r-.07)]
    x=c.basis(T0)[:,0];a=np.arange(n)*2*math.pi/n;G=[]
    for p,t,rad in q:x=x-t*(x@t);x/=np.linalg.norm(x);G.append(p+rad*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*np.cross(t,x)))
    return c.loft(G)
def bored(h,ends):
    """hollow ends that sit on their nipples: [(mouth, direction into the hose, nipple radius, depth)]"""
    return c.cut(h,[c.rod(A_(*p)-A_(*d)*.2,A_(*p)+A_(*d)*L,r,20) for p,d,r,L in ends])
def sclamp(p,ax,r,ref,w=.85):
    """spring clamp: band with two bent-up ears that pliers press together"""
    R_=c.basis(ax,ref);h=w/2;b=c.cs([(r-.015,-h),(r+.08,-h),(r+.08,h),(r-.015,h)]).revolve(22)
    win=bx(r-.3,r+.3,.16,r*1.05,-w*.17,w*.17);b=b-win                       # slot the narrow tongue runs in
    g=[b,c.cs([(r-.012,-w*.12),(r+.06,-w*.12),(r+.06,w*.12),(r-.012,w*.12)]).revolve(22)]
    for s,ww in((-1,w),(1,w*.42)):
        g.append(M_.batch_hull([bx(r-.0,r+.08,s*.13-.05,s*.13+.05,-ww/2,ww/2),bx(r+.42,r+.45,s*.24-.045,s*.24+.045,-ww/2,ww/2)]));g.append(M_.batch_hull([bx(r+.38,r+.46,s*.24-.045,s*.24+.045,-ww/2,ww/2),bx(r+.46,r+.53,s*.44-.03,s*.44+.03,-ww/2,ww/2)]))
    return c.paint(c.union(g),'clamp').transform(np.c_[R_,A_(*p)])
def make(n,g,mt,tol=.003,ang=38):
    b=g.decompose();print(n,g.num_tri(),'pieces',len(b),[round(q.volume(),3) for q in b][:9]);return c.make(n,g.simplify(tol),mt,lib.col,MATS,ang)
# ================================================ canister
Y0,Y1,Z0,Z1=185.4,197.0,-40.85,-34.05                                    # walls of the box
SEC=rr(Y0,Y1,Z0,Z1,1.7,32)
def flute(x,y,s):
    """upright channel in a long side, so that the bolt can be reached from below"""
    yo=Y0-3 if s<0 else Y1+3;return m.CrossSection.batch_hull([ci(x,y,.98,28),rr(x-.98,x+.98,min(y,yo),max(y,yo),0)])
plan=soft(rr(CX0-3,CX1+3,Y0-.5,Y1+.5,0)-(flute(*CB[0],-1)+flute(*CB[1],-1)+flute(*CB[2],1)+flute(*CB[3],1)),.24)
box_=exx(SEC,CX0+.6,18.1)^exz(plan,-50,-20)
# end with the ports: rim and slightly raised plate
ends=[slabx(SEC.offset(.17,RJ,2,32),CX0+.38,CX0+.86,.1),slabx(SEC.offset(-.35,RJ,2,32),CX0,CX0+.7,.3,(1,0))]
# lid: two welded flanges with a bead of melted plastic between them, rounded lid with a raised panel (drawing)
lid=[slabx(SEC.offset(.34,RJ,2,32),18.03,18.27,.05),slabx(SEC.offset(.34,RJ,2,32),18.33,18.6,.07),slabx(SEC.offset(-.02,RJ,2,32),18.2,18.88,.26,(0,1)),slabx(SEC.offset(-1.15,RJ,2,32),18.6,CX1,.1,(0,1)),c.paint(slabx(SEC.offset(.27,RJ,2,32),18.24,18.36,.02),'evap_weld')]
def rib(p,d,w,h,up,L):return c.prism([(-.0,-w/2),(h,-w/2*.72),(h,w/2*.72),(0,w/2)],L,p,d,up)
ribs=[]
for x in(1.4,3.8,6.2,9.8,12.2,14.6):ribs.append(rib((x,Y0+.03,Z0+1.5),(0,0,1),.26,.25,(0,-1,0),Z1-Z0-3.0))              # upright ribs, front
ribs+=[rib((1.4,Y0+.03,(Z0+Z1)/2+k),(1,0,0),.24,.2,(0,-1,0),13.2) for k in(-1.45,1.45)]
XB=(2.6,5.0,11.0,13.4)                                                   # the cradle's two straps under the box
for y in(187.4,189.6,191.2,192.8,195.0):ribs.append(rib((XB[1]+.35,y,Z0+.03),(1,0,0),.24,.22,(0,0,-1),XB[2]-XB[1]-.7))
ribs+=[rib((x,187.3,Z0+.03),(0,1,0),.24,.22,(0,0,-1),7.8) for x in(XB[1]+.45,8.0,XB[2]-.45)]
for x in(.9,15.1):ribs.append(rib((x,187.6,Z0+.03),(0,1,0),.24,.22,(0,0,-1),7.2))
for x in(1.35,):ribs.append(rib((x,187.8,Z1-.03),(0,1,0),.24,.16,(0,0,1),1.2))
lab=[c.paint(exz(rr(6.6,10.0,188.6,192.6,.3,16),Z1-.05,Z1+.02),'evap_lbl')]                                             # label field on the top (drawn there)
po=[];bo=[]
for tip,r in((cP,NP),(cM,NM),(cT,NT)):
    b=A_(CX0+.3,tip[1],tip[2]);g,h=nip(b,tip,r);po+=[g,c.rev([(0,0),(r+.5,0),(r+.5,.42),(r+.16,.62),(0,.62)],b,(-1,0,0),24)];bo.append(h)
    for k in range(4):a=k*math.pi/2+math.pi/4;v=A_(0,math.cos(a),math.sin(a));po.append(c.hull(c.rod(b+v*(r*.6),b+v*(r*.6)+A_(-1.0,0,0),.07,6),c.rod(b+v*(r+.4),b+v*(r+.4)+A_(-.3,0,0),.07,6)))
can=c.cut(c.union([box_]+ends+lid+ribs+lab+po),bo);can=can^bx(-9,CX1,180,200,-41.2,-33.62)
make('charcoal_canister',can,'evap_can')
# ================================================ its cradle: rear wall with a two-hole flange above, two rounded arms, two straps below that end in feet (drawing)
zp=(SHELF-TH,SHELF);zt=(Z1,Z1+TH);zb=(Z0-TH,Z0)
fl=soft(rr(CB[2][0]-1.15,CB[3][0]+1.15,195.95,198.0,.7),.02)
WX=(1.2,14.8);wall=exz(rr(WX[0],WX[1],Y1,Y1+TH,0),Z0-TH,SHELF)
win=[c.prism([tuple(q) for q in rr(-1.75,1.75,-2.0,2.0,.9,24).to_polygons()[0]],3,(x,Y1-1,(Z0+Z1)/2-.2),(0,1,0),(0,0,1)) for x in(5.2,10.8)]
wb=[c.hull(*[c.ball((x,Y1+TH-.12,z),.3,12) for z in(Z0+1.3,Z1-1.0)]) for x in(2.2,8.0,13.8)]                      # beads pressed outwards
wb=[g^bx(-9,30,Y1+.02,205,-60,0) for g in wb]
arm=[]
tp=soft(rr(2.4,13.6,189.2,Y1+TH,.5)-rr(5.0,11.0,187.0,194.0,.9),.4)
for x,y in CB[:2]:
    s=1 if x>8 else -1;k=8+s*4.35;a=A_(k,190.4);b=A_(x,y);d=(b-a)/np.linalg.norm(b-a);n=A_(-d[1],d[0])
    jog=lambda t,w,z:exz(CS([[tuple(a+d*t+n*w),tuple(a+d*t-n*w),tuple(a+d*(t+.02)-n*w),tuple(a+d*(t+.02)+n*w)]]) if d[0]*n[1]-d[1]*n[0]<0 else CS([[tuple(a+d*t-n*w),tuple(a+d*(t+.02)-n*w),tuple(a+d*(t+.02)+n*w),tuple(a+d*t+n*w)]]),*z)
    L=np.linalg.norm(b-a);arm+=[c.hull(jog(-.3,.98,zt),jog(L-2.7,.98,zt)),c.hull(jog(L-2.72,.98,zt),jog(L-1.75,.98,zp)),c.hull(jog(L-1.77,.98,zp),exz(ci(x,y,1.05,28),*zp))]
    arm.append(c.hull(c.ball(tuple(a+d*.4)+(zt[1]-.1,),.26,10),c.ball(tuple(a+d*(L-3.0))+(zt[1]-.1,),.26,10))^bx(-9,30,180,205,zt[0]+.05,0))   # stiffening bead
strap=[];feet=[]
for x0,x1 in(XB[:2],XB[2:]):
    xm=(x0+x1)/2;s=rr(x0,x1,186.2,Y1+TH,0)+m.CrossSection.batch_hull([rr(x0+.2,x1-.2,185.6,186.3,0),rr(x0+.2,x1-.2,184.25,184.9,.3,16)])
    strap.append(exz(s,*zb));feet.append((xm,184.88))
    # upturned hooks on both sides of the foot, following the box's lower corner, keep the box from sliding out
    for q0,q1 in((x0,x0+.55),(x1-.55,x1)):strap.append(exx((SEC.offset(TH,RJ,2,32)-SEC)^rr(180,187.5,-50,Z0+1.75,0),q0,q1))
    strap.append(c.hull(c.ball((xm,188.4,Z0-.02),.2,10),c.ball((xm,194.8,Z0-.02),.2,10))^bx(-9,30,180,205,Z0-.3,Z0-.05))
tie=exz(soft(rr(XB[0],XB[3],195.6,Y1+TH,0),.01),*zb)
frame_=[bx(XB[0],XB[3],Y1-.05,Y1+TH,Z0-TH,Z0)]
cr=c.union([exz(fl,*zp),wall,exz(tp,*zt),tie]+arm+strap+frame_+wb)
cr=c.cut(cr,win+[c.Z(-36,-30,x,y,BR+.05,20) for x,y in CB]+[c.Z(-43,Z0,x,y,.26,16) for x,y in feet]+[c.Z(-34.5,-30,x,y,.8,24) for x,y in()])
cr=cr^bx(-9,30,180,198.05,-41.2,SHELF)
cr=cr-c.union([slabx(SEC,CX0+.86,18,.01)^exz(plan,-50,-20)]+[g for g in ribs])
make('charcoal_canister_bracket',cr,'evap_steel')
make('charcoal_canister_bolts',c.union([lb((x,y,zp[0])) for x,y in CB]),'zinc')
# ================================================ air filter: drum with a domed cap on the hose side, a wider seam behind it (drawing)
F_=lambda pr,d=(1,0,0),n=38:c.rev(pr,(0,FC[1],FC[2]),d,n)
drum=F_([(0,FX0),(FR-.55,FX0),(FR-.3,FX0+.08),(FR-.14,FX0+.3),(FR-.05,FX0+1.2),(FR-.02,FX1-2.3),(FR-.02,FX1-1.62),(FR+.13,FX1-1.56),(FR+.13,FX1-1.36),(FR+.05,FX1-1.33),(FR+.05,FX1-1.27),(FR+.13,FX1-1.24),(FR+.13,FX1-1.02),(FR-.06,FX1-.96),(FR-.14,FX1-.5),(FR-.4,FX1-.18),(FR-.9,FX1),(0,FX1)])
g1,h1=nip((FX1-.2,FC[1],FC[2]),fI,NM);g2,h2=nip((FX0+.2,fO[1],fO[2]),fO,NC)
col_=c.rev([(0,0),(1.25,0),(1.25,.22),(1.02,.34),(1.02,.5),(0,.5)],(FX1-.05,FC[1],FC[2]),(1,0,0),28);co2=c.rev([(0,0),(.95,0),(.95,.16),(.8,.3),(0,.3)],(FX0+.05,fO[1],fO[2]),(-1,0,0),24)
fr=[c.hull(c.X(FX1-.25,FX1+.02,FC[1]+1.35*math.cos(a),FC[2]+1.35*math.sin(a),.07,8),c.X(FX1-.45,FX1-.12,FC[1]+1.95*math.cos(a),FC[2]+1.95*math.sin(a),.07,8)) for a in np.arange(8)*math.pi/4]
SX=(-16.6,-14.4)                                                          # where the bracket's strap sits
stops=[F_([(FR-.2,q-.1),(FR+.12,q-.1),(FR+.12,q+.1),(FR-.2,q+.1)]) for q in(SX[0]-.14,SX[1]+.14)]
wrap=F_([(FR-.1,SX[0]),(FR,SX[0]),(FR,SX[1]),(FR-.1,SX[1])])
flt=c.cut(c.union([drum,g1,g2,col_,co2,wrap]+fr+stops),[h1,h2]);make('evap_air_filter',flt,'evap_filt')
# ================================================ leak detection pump: valve body, crimped diaphragm housing, solenoid with socket
Pz=lambda pr,n=34:c.rev(pr,(PC[0],PC[1],0),(0,0,1),n)
zm=-34.45                                                                # underside of the bracket's lowered plate
pu=[Pz([(0,-41.05),(1.5,-41.05),(1.62,-40.95),(1.62,-40.7),(2.2,-40.7),(2.42,-40.5),(2.5,-40.2),(2.5,-38.35),(2.7,-38.2),(3.0,-38.15),(3.05,-38.1),(3.05,-37.86),(2.98,-37.82),(2.98,-37.72),(3.05,-37.68),(3.05,-37.4),(2.98,-37.34),(2.66,-37.3),(2.6,-37.1),(2.6,-35.75),(2.45,-35.4),(2.1,-35.22),(1.3,-35.22),(1.2,-35.05),(0,-35.05)])]
for i in range(8):                                                       # snap hooks that hold the two halves
    a=i*math.pi/4+.39;v=A_(math.cos(a),math.sin(a),0);w=A_(-v[1],v[0],0);q=lambda r,z:A_(PC[0],PC[1],z)+v*r
    pu.append(c.hull(*[M_.cube((.1,.1,.1),True).translate(tuple(q(r,z)+w*s)) for r,z in((3.02,-38.25),(3.02,-37.3),(3.1,-38.1),(3.1,-37.45)) for s in(-.3,.3)]))
for i in range(12):                                                      # ribs on the valve body
    a=i*math.pi/6+.13;v=A_(math.cos(a),math.sin(a),0)
    if v[0]>.75 or v[0]<-.8:continue
    p=A_(PC[0],PC[1],0)+v*2.45;pu.append(c.hull(c.Z(-40.45,-38.3,p[0],p[1],.09,8),c.Z(-38.4,-38.25,p[0]+v[0]*.42,p[1]+v[1]*.42,.09,8)))
lo_,hl=nip((-15.6,pL[1],pL[2]),pL,NM);up__,hu=nip((-15.6,pU[1],pU[2]),pU,NM)
pu+=[lo_,up__,c.X(-15.8,-13.35,pL[1],pL[2],.92,24),c.X(-15.8,-13.2,pU[1],pU[2],.92,24)]
PS=[(PC[0]+1.75*math.cos(a),PC[1]+1.75*math.sin(a)) for a in np.radians((100,220,340))]                                 # three posts to the bracket
for x,y in PS:pu+=[c.Z(-35.6,zm,x,y,.5,18),c.paint(c.Z(zm-.05,-33.75,x,y,.2,10),'steel'),c.paint(c.union([c.Z(zm+TH,zm+TH+.1,x,y,.5,16),c.Z(zm+TH+.05,zm+TH+.42,x,y,.4,6)]),'zinc')]
# solenoid can in a yoke, with vacuum filter cap below and the socket towards the front
sx,sy=-20.45,191.0;sp=lambda pr,n=28:c.rev(pr,(sx,sy,0),(0,0,1),n)
pu+=[c.paint(sp([(0,-39.75),(1.22,-39.75),(1.28,-39.65),(1.28,-36.9),(1.22,-36.8),(0,-36.8)]),'evap_sol'),sp([(0,-40.35),(.8,-40.35),(.95,-40.2),(.95,-39.95),(1.1,-39.9),(1.1,-39.7),(0,-39.7)]),sp([(0,-36.85),(1.05,-36.85),(1.05,-36.5),(.7,-36.35),(.55,-36.1),(0,-36.1)])]
pu+=[c.hull(bx(sx-.2,-18.1,189.6,192.4,-37.12,-36.84),bx(sx-.9,sx,190.3,191.7,-37.12,-36.84)),bx(sx+.6,-18.0,189.9,192.1,-39.9,-39.62),bx(sx+1.1,-18.2,190.0,192.0,-39.8,-36.9)]
kx=-20.95;kz=-38.15
sock=c.hull(bx(kx-.62,kx+.62,187.25,189.9,kz-.62,kz+.62),bx(kx-.72,kx+.72,187.25,189.9,kz-.5,kz+.5));sock=c.cut(sock,[bx(kx-.56,kx+.56,186.9,188.7,kz-.45,kz+.45),bx(kx-.2,kx+.2,186.9,188.4,kz+.4,kz+.56)])
pu+=[sock,bx(kx-.78,kx+.78,188.95,189.15,kz-.68,kz+.68),c.hull(bx(kx-.25,kx+.25,187.65,187.8,kz+.58,kz+.82),bx(kx-.25,kx+.25,187.65,188.3,kz+.58,kz+.62))]+[c.paint(bx(kx+q-.12,kx+q+.12,187.6,189.0,kz-.05,kz+.05),'brass') for q in(-.28,.28)]
pump=c.cut(c.union(pu),[hl,hu]);make('evap_leak_detection_pump',pump,'evap_pump')
# ================================================ one bracket for both
mid=soft(rr(-19.6,-12.8,189.1,193.3,.6),.02);yf=188.45
front=soft(m.CrossSection.batch_hull([ci(PB[0][0],PB[0][1]+.05,1.1,26),ci(PB[0][0]-3.6,187.55,1.1,26)])+rr(-19.8,-11.0,186.4,188.65,.8)+ci(PB[1][0],PB[1][1],1.1,26),.35)
rear=soft(rr(-19.6,-12.8,193.95,198.2,.7),.02)
sl=lambda y0,z0,y1,z1:c.hull(bx(-19.0,-13.4,y0-.03,y0+.03,z0,z0+TH),bx(-19.0,-13.4,y1-.03,y1+.03,z1,z1+TH))
br=[exz(front,*zp),exz(mid,zm,zm+TH),exz(rear,*zp),sl(188.5,zp[0],189.2,zm),sl(193.2,zm,194.1,zp[0])]
br+=[c.hull(bx(q-.09,q+.09,188.3,188.45,zp[0]-.0,zp[1]),bx(q-.09,q+.09,189.0,189.7,zm,zm+TH)) for q in(-18.2,-14.2)]    # gussets pressed into the step
br+=[c.hull(bx(-17.6,-9.6,186.4,186.58,zp[0],zp[1]),bx(-17.3,-9.9,186.4,186.58,zp[0]-.55,zp[0]-.5))]                    # turned-down front edge
st=F_([(FR,SX[0]),(FR+TH,SX[0]),(FR+TH,SX[1]),(FR,SX[1])]);xm=sum(SX)/2
gz=FC[2]-FR;st=st-bx(-30,0,FC[1]-.42,FC[1]+.42,gz-1,gz+1.2)
ear=[]
for s in(-1,1):
    y=FC[1]+s*(.42+TH/2);ear.append(c.hull(bx(SX[0],SX[1],y-TH/2,y+TH/2,gz-.12,gz+.06),c.Y(y-TH/2,y+TH/2,xm,gz-.95,.62,20)))
leg=c.hull(bx(xm-1.0,xm+1.0,FC[1]-1.1,FC[1]+1.1,FC[2]+FR+.02,FC[2]+FR+.12),bx(xm-1.0,xm+1.0,FC[1]-1.1,FC[1]+1.1,zp[0]-.01,zp[0]+.03))-F_([(0,-30),(FR+.02,-30),(FR+.02,0),(0,0)])
# the front ear reaches down and curls round the tank's vapor pipe
yq=FC[1]-.42-TH/2;pz,py=TANKN[2],TANKN[1];xs=(xm-.55,xm+.55)
curl=c.X(xs[0],xs[1],py,pz,NT+.15,24)-c.X(-40,0,py,pz,NT,24);curl=curl-c.hull(c.X(-40,0,py,pz,.05,6),bx(-40,0,py+.9,py+1.6,pz-.12,pz+1.2),)
tail=c.hull(bx(xs[0],xs[1],yq-TH/2,yq+TH/2,gz-.9,gz-.8),bx(xs[0],xs[1],yq-TH/2-.02,yq+TH/2-.02,pz,pz+.05))
sz=gz-.95;scr=c.union([c.rod((xm,yq-TH/2,sz),(xm,FC[1]+.42+TH+.5,sz),.2,10),c.paint(c.union([c.rod((xm,yq-TH/2,sz),(xm,yq-TH/2-.36,sz),.42,14,.34)]),'zinc'),c.paint(c.rod((xm,FC[1]+.42+TH,sz),(xm,FC[1]+.42+TH+.36,sz),.42,6),'zinc')])
slot=bx(xm-.3,xm+.3,yq-TH/2-.6,yq-TH/2-.22,sz-.05,sz+.05)
pbk=c.cut(c.union(br+[st,leg,tail,curl]+ear),[c.Z(-34.2,-30,x,y,BR+.05,20) for x,y in PB]+[c.Z(-36,-33.6,x,y,.21,14) for x,y in PS]+[c.X(-40,0,py,pz,NT,24)]+[exz(rr(-18.6,-13.9,194.75,195.6,.42,16),-34,-30)])
pbk=c.union([pbk,scr-slot]);make('evap_pump_bracket',pbk,'evap_steel')
make('evap_pump_bracket_bolts',c.union([lb((x,y,zp[0])) for x,y in PB]),'zinc')
# ================================================ evaporative chamber: capped breather, held by a push pin in the shelf's rear wall
cv=lambda pr,n=30:c.rev([(a*.85 if a>.95 else a,CH[2]+(b-CH[2])*(.8 if b>CH[2] else 1)) for a,b in pr],(CH[0],CH[1],0),(0,0,1),n);z=CH[2]
g3,h3=nip((CH[0],CH[1],z+.2),chN,NC)
ch=[cv([(0,z),(1.12,z),(1.22,z+.1),(1.22,z+1.9),(1.28,z+1.95),(1.28,z+2.2),(1.2,z+2.32),(.98,z+2.36),(.95,z+2.5),(.98,z+2.56),(.95,z+2.8),(.75,z+3.0),(.42,z+3.1),(.38,z+3.4),(.3,z+3.5),(0,z+3.5)]),cv([(0,z-.22),(.86,z-.22),(.9,z-.1),(.9,z+.05),(0,z+.05)]),g3]
ch+=[c.rod((CH[0]+1.0*math.cos(a),CH[1]+1.0*math.sin(a),z+.25),(CH[0]+1.0*math.cos(a),CH[1]+1.0*math.sin(a),z+1.45),.09,6) for a in np.arange(12)*math.pi/6]
bk=[tuple(q) for q in rr(-1.1,1.1,-1.35,1.35,.4,20).to_polygons()[0]]
ch+=[c.prism(bk,.22,(CH[0],WALL,PINZ),(0,1,0),(1,0,0)),bx(CH[0]-.45,CH[0]+.45,WALL+.02,WALL+.3,z+1.0,PINZ+.6)]
pin=c.rev([(0,-.1),(.3,-.1),(.3,.12),(.38,.2),(.3,.42),(.38,.48),(.27,.72),(.33,.78),(.14,1.1),(0,1.1)],(CH[0],WALL,PINZ),(0,-1,0),14)
ch=c.cut(c.union(ch+[pin]),[h3]+[c.rod(A_(CH[0],CH[1],z+2.14)+A_(math.cos(a),math.sin(a),0)*.72,A_(CH[0],CH[1],z+2.14)+A_(math.cos(a),math.sin(a),0)*1.1,.09,8) for a in np.arange(6)*math.pi/3+.5]);make('evap_chamber',ch,'evap_pump')
# ================================================ hoses. IN = how far a hose is pushed over its nipple
hp_=c.paint;IN=1.9
W1=[((-12.95,pL[1],pL[2]),0),((-10.0,pL[1],pL[2]),2.2),((-7.5,cM[1],cM[2]),2.2),((-3.68,cM[1],cM[2]),0)]                 # pump - canister
W2=[((-12.8,pU[1],pU[2]),0),((-6.55,pU[1],pU[2]),2.6),((-6.55,fI[1],fI[2]),2.6),((-11.08,fI[1],fI[2]),0)]                 # pump - filter: the U
W3=[((-19.9,fO[1],fO[2]),0),((-21.9,fO[1],fO[2]),2.0),((-24.9,CH[1],-37.6),1.9),((CH[0],CH[1],-37.6),1.6),((CH[0],CH[1],CH[2]-.24),0)]   # filter - chamber
W4=[((PURGE[0],PURGE[1]-IN,PURGE[2]),0),((PURGE[0],184.7,PURGE[2]),3.0),((PURGE[0],187.0,-40.2),1.7),((-9.2,186.75,-40.1),4),((-6.9,cP[1],cP[2]),2.8),((-3.68,cP[1],cP[2]),0)] # purge
W5=[((-11.4,TANKN[1],TANKN[2]),0),((-8.0,TANKN[1],TANKN[2]),2.2),((-6.1,cT[1],cT[2]),1.6),((-3.68,cT[1],cT[2]),0)]        # tank vapor
xp=-9.5
def H(W,r,r0,L0,r1,L1,n=20):
    a,b=A_(*W[0][0]),A_(*W[-1][0]);da=A_(*W[1][0])-a;db=A_(*W[-2][0])-b;return bored(hose(W,r,n),[(a,da/np.linalg.norm(da),r0,L0),(b,db/np.linalg.norm(db),r1,L1)])
hs=[H(W1,RM,NM,pL[0]+12.95,NM,-3.68-cM[0]),H(W2,RM,NM,pU[0]+12.8,NM,fI[0]+11.08),H(W3,RC,NC,-19.9-fO[0],NC,CH[2]-.24-chN[2]),H(W4,RP,NP,IN,NP,-3.68-cP[0],18),H(W5,RT,NT,1.9,NT,-3.68-cT[0],20)]
# beads of the nipples press into the rubber
hs=c.union(hs)-c.union([g for g in(po[0],po[6],po[12])]+[lo_,up__,g1,g2,g3])
vp=c.rev([(0,0),(NT-.05,0),(NT,.06),(NT,.42),(NT+.07,.5),(NT+.07,.6),(NT,.7),(NT,2.55),(NT+.2,2.55),(NT+.2,2.72),(NT,2.72),(NT,xp-TANKN[0]),(0,xp-TANKN[0])],TANKN,(1,0,0),22)      # steel pipe the tank's vapor hose is pushed on: bead and stop collar
vp=c.cut(vp,[c.X(TANKN[0]-1,TANKN[0]+2.4,TANKN[1],TANKN[2],NT-.11,16)])
hs=c.union([hs,c.paint(vp,'evap_pipe')]);make('evap_hoses',hs,'rubbersh')
CL=[((-12.1,pL[1],pL[2]),(1,0,0),RM,(0,-1,-.35)),((-4.4,cM[1],cM[2]),(1,0,0),RM,(0,-.5,-1)),((-12.0,pU[1],pU[2]),(1,0,0),RM,(0,-1,.35)),((-10.3,fI[1],fI[2]),(1,0,0),RM,(0,.55,-1)),
    ((-20.75,fO[1],fO[2]),(1,0,0),RC,(0,-.4,-1)),((CH[0],CH[1],-35.55),(0,0,1),RC,(-1,.4,0)),((PURGE[0],183.5,PURGE[2]),(0,1,0),RP,(1,0,.6)),((-4.4,cP[1],cP[2]),(1,0,0),RP,(0,-1,.3)),
    ((-10.5,TANKN[1],TANKN[2]),(1,0,0),RT,(0,1,.35)),((-4.4,cT[1],cT[2]),(1,0,0),RT,(0,.6,1))]
make('evap_hose_clamps',c.union([sclamp(*q) for q in CL]),'clamp')
# ================================================ joints
P=lambda v:[round(float(x),3) for x in v];J={};MN='manual 445172214';ES='estimate'
def j(k,a,b,ty,at,dr,size,src,by):J[k]=dict(a=a,b=b,type=ty,at=P(at),dir=P(dr),size=round(float(size),2),src=src,by=by)
B='rear_floor';D=(0,0,-1);x_=(-1,0,0)
j('charcoal_canister_bracket.floor',B,'charcoal_canister_bracket','face',(8,197.5,SHELF),D,2.0,MN,['charcoal_canister_bolts'])
j('charcoal_canister_bolts.floor',B,'charcoal_canister_bolts','thread',(*CB[0],SHELF),D,.6,MN,'itself')
j('charcoal_canister.bracket','charcoal_canister_bracket','charcoal_canister','face',(3.8,191,Z0),(0,0,1),2.4,ES,'itself')
j('evap_pump_bracket.floor',B,'evap_pump_bracket','face',(-13.5,187.5,SHELF),D,2.2,ES,['evap_pump_bracket_bolts'])
j('evap_pump_bracket_bolts.floor',B,'evap_pump_bracket_bolts','thread',(*PB[0],SHELF),D,.6,ES,'itself')
j('evap_leak_detection_pump.bracket','evap_pump_bracket','evap_leak_detection_pump','face',(*PS[0],zm),D,1.0,ES,'itself')
j('evap_air_filter.bracket','evap_pump_bracket','evap_air_filter','clamp',(xm,FC[1],FC[2]),(1,0,0),2*FR,ES,'itself')
j('evap_chamber.wall','rear_bulkhead','evap_chamber','plug',(CH[0],WALL,PINZ),(0,1,0),.6,ES,'itself')
CO='evap_hose_clamps'
for k,a,at,dr,r in(('pump_canister_a','evap_leak_detection_pump',W1[0][0],(1,0,0),RM),('pump_canister_b','charcoal_canister',W1[-1][0],x_,RM),('pump_filter_a','evap_leak_detection_pump',W2[0][0],(1,0,0),RM),('pump_filter_b','evap_air_filter',W2[-1][0],(1,0,0),RM),
    ('chamber_a','evap_air_filter',W3[0][0],x_,RC),('chamber_b','evap_chamber',W3[-1][0],D,RC),('purge_a','underbody_vapor_pipe',W4[0][0],(0,1,0),RP),('purge_b','charcoal_canister',W4[-1][0],x_,RP),('tank','charcoal_canister',W5[-1][0],x_,RT)):j('evap_hoses.'+k,a,'evap_hoses','nipple',at,dr,2*r,MN,[CO])
j('evap_hoses.tank_pipe','evap_pump_bracket','evap_hoses','clamp',(xm,TANKN[1],TANKN[2]),(1,0,0),2*NT+.3,ES,'itself')
for i,(p,ax,r,_) in enumerate(CL):j(f'evap_hose_clamps.{i+1}','evap_hoses','evap_hose_clamps','clamp',p,ax,2*r,ES,'itself')
json.dump(J,open(ROOT+'/../joints3/evap.json','w'),indent=1)
save('evap')
