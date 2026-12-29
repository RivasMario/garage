"""Window mechanism of the driver's door: glass, guides, regulator, motor, cables, harness, switch."""
from x_common import *
import json
M=C.M;U=C.union;cut=C.cut;rod=C.rod;hull=C.hull;paint=C.paint;A=np.array
HO=json.load(open(H+'/door_holes.json'));hp=lambda k:A(HO[k]['at'],float)
mat('m_cast',(182,184,187),.40,.85,'cast',.20,uvs=.75);mat('m_guide',(24,24,26),.45,0,'cast',.04,uvs=.5,coat=.3);mat('m_can',(66,68,71),.34,.55,'cast',.05,uvs=.9,coat=.25)      # die cast housing, painted motor can
mat('m_zinc',(158,143,110),.36,.85,'cast',.05,uvs=.9);mat('m_sheath',(23,23,25),.42,0,'rubber',.05,uvs=.5);mat('m_loom',(34,34,36),.6,0,'rubber',.12,uvs=.5)
mat('m_bushing',(90,140,95),.46,0,'rubber',.05,uvs=.4);mat('m_grease',(204,172,92),.16,0,alpha=.42)
def thread(a,b,r,pitch=.16,mat='steel',n=12):
    "light thread: one groove and one crest per turn"
    a=A(a,float);b=A(b,float);L=float(np.linalg.norm(b-a));k=max(2,int(round(L/.6)));p=[(0,0),(r*.84,0)]
    for i in range(k):p+=[(r,L*(i+.45)/k),(r*.84,L*(i+.97)/k)]
    return paint(C.rev(p[:-1]+[(r*.84,L),(0,L)],a,b-a,n),mat)
LAST={}
_add=add
def add(name,g,mt,ang=36,origin=None,tol=None):
    if tol is None:b=g.bounding_box();tol=.005 if max(b[3]-b[0],b[4]-b[1],b[5]-b[2])<4.6 else .012
    if os.environ.get('PIECES') and name in LAST:print(name,[(p.simplify(tol).num_tri(),p.simplify(tol*1.6).num_tri()) for p in LAST[name]])
    n=g.num_tri();q=g.simplify(tol);return _add(name,q if not q.is_empty() else g,mt,ang,origin)
XC=69.0;PT=.14;XP=XC+PT          # cabin face and outboard face of the inner panel
cph,sph=1/math.hypot(1,SLOPE),SLOPE/math.hypot(1,SLOPE);CX=G_X-G_R
TILT=math.degrees(math.atan(SLOPE))
# ---- frames. (e,u,w): e outboard from the middle of the glass, u rearward across the travel, w along the travel. The travel is a pure shift in w
def l2w(P,y0=RAIL):
    P=np.atleast_2d(A(P,float));e,u,w=P.T;s=w*cph-u*sph;t=(s-G_Z)/G_R;r=G_R+e;return np.c_[CX+r*np.cos(t),y0+u*cph+w*sph,G_Z+r*np.sin(t)]
def w2l(p,y0=RAIL):
    x,y,z=p;r=math.hypot(x-CX,z-G_Z);t=math.atan2(z-G_Z,x-CX);s=G_R*t+G_Z;d=y-y0;return A([r-G_R,cph*d-sph*s,sph*d+cph*s])
def pw(p,y0=RAIL):return l2w([p],y0)[0]
def dw(p,d,y0=RAIL):p=A(p,float);v=pw(p+A(d,float)*.01,y0)-pw(p-A(d,float)*.01,y0);return v/np.linalg.norm(v)
def bend(g,y0=RAIL,step=4.6,f=None,ax=(0,0,1),at=None):
    """bend a body drawn in (e,u,w) onto the travel of the glass"""
    f=f or (lambda P:l2w(P,y0));b=g.bounding_box();lo,hi=b[2],b[5];n=max(1,round((hi-lo)/step));o=[]
    for z_ in ([lo+(hi-lo)*k/n for k in range(1,n)] if at is None else [k for k in at if lo+.1<k<hi-.1]):
        q=g.split_by_plane(ax,z_);o.append(q[1]);g=q[0]
    o.append(g);return U([p.warp_batch(lambda v:f(np.asarray(v))) for p in o])
def bx(a,b):a,b=np.minimum(a,b),np.maximum(a,b);return M.cube(tuple(b-a)).translate(tuple(a))
def sheet(pl,t,n=6):
    """section of bent sheet metal along a polyline"""
    import manifold3d as m
    c=[m.CrossSection.circle(t/2,n).translate(tuple(p)) for p in pl];return m.CrossSection.batch_boolean([m.CrossSection.batch_hull([a,b]) for a,b in zip(c,c[1:])],m.OpType.Add)
def plate(pts,e0,e1,rnd=0):
    """outline in (u,w), from e0 to e1"""
    import manifold3d as m
    c=C.cs(pts)
    if rnd:c=c.offset(-rnd,m.JoinType.Miter,2,0).offset(rnd,m.JoinType.Round,2,16)
    return c.extrude(abs(e1-e0)).transform(A([[0,0,1,min(e0,e1)],[1,0,0,0],[0,1,0,0]],float))
def rr(w,h,r,n=4,c=(0,0)):return [(x+c[0],y+c[1]) for x,y in rrect(w,h,r,n)]
def flnut(p,d,r,ri,name='m_zinc'):      # the hole's inside is hidden by the stud: 10 sides
    """flange nut with its real hole; p on the seat, d pointing off it"""
    p=A(p,float);d=A(d,float);b=C.rev([(ri*1.1,0),(r*1.42,0),(r*1.42,.1),(r*.98,.26),(ri*1.1,.26)],p,d,24);q=lambda h:p+d*h
    hx=rod(q(.1),q(r*1.35),r,6)^rod(q(0),q(r*1.36),r*1.95,12,r*.86)
    return paint(U([b,hx])-rod(q(-.1),q(r*1.6),ri*.93,10),name)
def flbolt(p,d,r,rs,L,n=10):
    p=A(p,float);d=A(d,float);q=lambda h:p+d*h
    hx=(rod(q(.1),q(r*1.2),r,6)^rod(q(0),q(r*1.21),r*1.8,12,r*.86))-rod(q(r*1.02),q(r*1.3),r*.5,6,r*.62)
    return paint(U([C.rev([(0,-.35),(rs,-.35),(rs,0),(r*1.42,0),(r*1.42,.1),(r*.98,.26),(0,.26)],p,d,24),hx]),'m_zinc')+thread(p-d*.34,p-d*L,rs,.12,'m_zinc',n)
def weldnut(p,d,r,ri):p=A(p,float);d=A(d,float);return rod(p,p+d*.45,r,6)-rod(p-d*.1,p+d*.6,ri*.93,12)
nx=(-1,0,0)
def way_(ps,t0=None,t1=None,step=.9):
    "smooth curve through ps in even steps; t0, t1: direction at the ends"
    from scipy.interpolate import CubicSpline
    q=A([tuple(p) for p in ps],float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1)**.75)]
    e=lambda v,a,b:(2,np.zeros(3)) if v is None else (1,A(v,float)/np.linalg.norm(v)*np.linalg.norm(b[1]-a[1])/abs(b[0]-a[0]))
    f=CubicSpline(t,q,bc_type=(e(t0,(t[0],q[0]),(t[1],q[1])),e(t1,(t[-2],q[-2]),(t[-1],q[-1]))))
    d=f(np.linspace(0,t[-1],1500));l=np.linalg.norm(np.diff(d,axis=0),axis=1);T=np.gradient(d,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    k=np.linalg.norm(np.diff(T,axis=0),axis=1)/l;k=np.convolve(np.pad(k,60,'edge'),np.ones(121)/121,'valid')      # even steps, closer together in the bends
    L=np.r_[0,np.cumsum(l*(1/step+k/.3))];n=max(3,int(round(L[-1])));return A([np.interp(np.linspace(0,L[-1],n+1),L,d[:,k]) for k in range(3)]).T
def cord(ps,rd,name='',t0=None,t1=None,step=.9,n=14):
    q=way_(ps,t0,t1,step);u=np.diff(q,axis=0);l=np.linalg.norm(u,axis=1);u/=l[:,None];a=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1));k=int(a.argmax())
    print('cord',name,'length %.1f, tightest bend radius %.1f at'%(l.sum(),1/(a/((l[1:]+l[:-1])/2)).max()),np.round(q[k+1],1),len(q),'rings');return C.pipe(q,rd,n,raw=True)
HP=lambda ps:M.hull_points(A([tuple(p) for p in ps],float))
# ======================================================================= glass
def gmap(P):
    e,y,z=P.T;t=np.arcsin((z-G_Z)/G_R);r=G_R+e;return np.c_[CX+r*np.cos(t),y,G_Z+r*np.sin(t)]
gp=lambda e,y,z:gmap(A([[e,y,z]],float))[0]
def gd(y,z):t=math.asin((z-G_Z)/G_R);return A([math.cos(t),0,math.sin(t)])
PADS=[(hp('stopper_front')[1]-.95,-9.75),(hp('stopper_rear')[1]-.95,-9.75)];RPAD=(guide_y(REAR_GUIDE,-3.0),-3.0)
EARS=[(145.6,-10.45),(157.2,-10.45),(158.4,-3.5)]       # front lower, rear lower, rear upper
import manifold3d as m3
top=[(186.5,1),(187.9,8),(189.4,15.5),(190.2,20.5),(189.8,25),(187.2,28.9),(182,31.2),(167,32.2),(150,31.6),(144.5,30.2)]
fe_=lambda z:GE(z)-.02
ol=[tuple(q) for q in C.spline(top,3)]+[(fe_(z),z) for z in(28.6,20,10,0,-4)]+[(138.6,-12),(176.4,-11.5)]
gc=C.cs(ol).offset(-.7,m3.JoinType.Miter,3,0).offset(.7,m3.JoinType.Round,2,20)
def slab(c,a,b):return c.extrude(b-a).transform(A([[0,0,1,a],[1,0,0,0],[0,1,0,0]],float))
inn=gc.offset(-.09,m3.JoinType.Round,2,16)
glass=U([slab(gc,-.12,.12),M.batch_hull([slab(gc,-.1199,-.1189),slab(inn,-.2,-.199)]),M.batch_hull([slab(gc,.1189,.1199),slab(inn,.199,.2)])])
glass=cut(glass,[C.X(-1,1,y,z,.52,12) for y,z in EARS]+[C.X(-1,1,y,z,.42,10) for y,z in PADS+[RPAD]])
glass=bend(glass,f=gmap,step=6.8)
sq=[]
for y,z in EARS:     # square plastic nut that sits in the glass
    g=U([bx((.2,y-.8,z-.8),(.42,y+.8,z+.8)),C.X(-.2,.95,y,z,.52,12),C.X(.3,.95,y,z,.62,12)]);sq.append(paint(cut(g,[C.X(-.5,.8,y,z,.27,12)]).warp_batch(lambda v:gmap(np.asarray(v))),'d_nylon'))
p=gp(-.2,*RPAD);d=-gd(*RPAD)     # threaded plate of the guide bushing, outside of the glass
sq.append(paint(C.rev([(.275,-.41),(.7,-.41),(.7,-.7),(.62,-.78),(.42,-.78),(.4,-.9),(.275,-.9)],p,d,24),'d_nylon'))
add('door_glass',U([paint(glass,'d_glass')]+sq),'d_glass',30,origin=gp(0,155,-8),tol=.02)
for n_,(y,z) in zip(('front','rear'),PADS):     # round stop pad: button on the outside, held through the glass
    p=gp(-.2,y,z);d=-gd(y,z)
    add('door_glass_pad_'+n_,U([paint(C.rev([(0,-.42),(0,-.62),(.7,-.62),(.8,-.52),(.8,-.4),(.4,-.4),(.4,0),(1.3,0),(1.3,1.12),(1.18,1.24),(.7,1.24),(.62,1.05),(0,1.05)],p,d,24),'d_nylon'),paint(C.rev([(0,1.0),(.42,1.0),(.42,1.1),(.3,1.17),(0,1.17)],p,d,20),'m_zinc')]),'d_nylon',origin=p,tol=.005)
# bushing that runs in the rear guide: seat on the glass, neck between the lips of the channel, head inside it. Torx bolt from the channel's side
y,z=RPAD;p=gp(-.2,y,z);d=-gd(y,z);BU=(p,d)
bu=C.rev([(.31,-.36),(.4,-.36),(.4,0),(.9,0),(.9,.12),(.62,.16),(.6,.42),(.64,.46),(1.3,.46),(1.4,.56),(1.4,1.02),(1.28,1.16),(.74,1.16),(.68,1.1),(.68,.62),(.31,.62)],p,d,30)
add('door_glass_guide_bushing',paint(bu,'m_bushing'),'m_bushing',30,origin=p,tol=.003)
SBU=p+d*.62;tx=lambda r0,r1,n=36:[(r_*math.cos(a),r_*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False) for r_ in((r0+r1)/2+(r1-r0)/2*math.cos(6*a),)]
hb=C.rev([(0,-.3),(.27,-.3),(.27,0),(.58,0),(.6,.03),(.6,.13),(.57,.2),(.46,.28),(.3,.32),(0,.33)],SBU,d,24)-C.place(C.cs(tx(.2,.28)).extrude(1),SBU+d*.08,d)
add('door_glass_guide_bushing_bolt',U([paint(hb,'m_zinc'),thread(SBU-d*.29,SBU-d*1.32,.27,.12,'m_zinc',12)]),'m_zinc',30,origin=SBU,tol=.004)
# ======================================================================= rail
E0=-2.275;ET=-1.225;TS=.15;CU=-2.1               # base and lip of the rail section, line of the bare cable
R1=hp('reg_upper_1');R2=hp('reg_upper_2');pl=w2l((73.4,R2[1],R2[2]));RG=2.2;PU=CU-RG;PWc=-5.5      # pulley on the front stud
CE=-1.75;DL=-1.25;WT,WB=-2.0,-48.0+DL;WGT=PWc-RG-.32-.25       # cable plane, rail ends, top of the front track
print('pulley u,w',PU,PWc,'groove r',RG)
sec=[(ET-.62,1.95),(ET,1.95),(ET,1.1),(E0,1.1),(E0,-.5),(ET,-.5),(ET,-1.4),(E0,-1.4),(E0,-2.8),(ET,-2.8),(ET,-3.35)]
rl=sheet(sec,TS).extrude(WT-WB).translate((0,0,WB))
rl=cut(rl,[bx((-2.15,-9,WGT),(0,-1.55,2)),bx((-3,-9,-60),(0,-1.55,-46.7+DL)),C.X(-3,-1,.3,-20,.4,14),C.X(-3,-1,.3,-34,.4,14),C.X(-3,-1,.3,-6.4,.4,14)])
_n=max(1,round((WT-WB)/6));KN=[WB+(WT-WB)*k/_n for k in range(_n+1)];rail=[paint(bend(rl,at=KN),'d_silver')]
# upper bracket: pan behind the rail, deep feet to the inner panel
EB=E0-TS/2;w0=PWc
exA=math.atan2(-16.6,-27.2);                     # way of the outer cable, corrected below
def rel(p):return [(PU+a,w0+b) for a,b in p]
uo=[(3.0-PU,-2.7),(5.4-PU,-1.1),(5.4-PU,2.5),(3.0-PU,3.05),(-1.4,3.05),(-2.9,1.9),(-3.6,1.3),(-4.4,.3),(-4.65,-1.2),(-4.1,-2.3),(-2.9,-2.9),(-.1,-2.9)]
c=(C.cs(rel(uo))+m3.CrossSection.batch_hull([m3.CrossSection.circle(1.42,36).translate((PU-1.5,w0-4.25)),m3.CrossSection.circle(1.6,36).translate((PU-1.5,w0-1.4))])).offset(-.4,m3.JoinType.Miter,3,0).offset(.4,m3.JoinType.Round,2,16);ci=c.offset(-.15,m3.JoinType.Miter,3,0)
pan=U([slab(c,EB-.15,EB),slab(c,EB-.75,EB-.1)-slab(ci,EB-1,EB-.15)])
hood=(C.X(EB-.05,-1.42,PU,w0,RG+.6,30)-C.X(EB-1,-1,PU,w0,RG+.45,30))^plate([(PU-.6,w0),(PU-7,w0+1.3),(PU-7,w0+7),(PU+1.0,w0+5.5)],EB-.1,-1.4)
cone=lambda r:C.X(-9,-2,0,0,r)
bolted=C.X(EB-.1,CE-.42,PU,w0,1.0,32)
bc=(PU-1.5,w0-4.25);bolted=U([bolted,C.X(EB-.05,EB+.3,*bc,.6,24),(C.X(EB-.05,EB+.62,*bc,1.05,32)-C.X(EB-1,EB+1,*bc,.92,32))^plate([(bc[0]+1.9*math.cos(t),bc[1]+1.9*math.sin(t)) for t in np.radians(range(-175,16,27))],EB-.1,EB+1)])
rail+=[paint(bend(cut(pan,[C.X(-4,-2,PU+6.9,w0+1.2,.45,16)]),step=9),'d_silver'),paint(bend(U([hood,bolted]),step=9),'d_silver')]
# front foot = deep drawn cup in line with the pulley, rear foot = ear on a leg
a=pw((EB-.02,PU,w0));q=lambda x,r:C.X(x,x+.02,R2[1],R2[2],r,28);tcu,tcw=(PU+pl[1])/2+.1,(w0+pl[2])/2-.1;top_=lambda r,de=0:rod(pw((EB-.17-de,tcu,tcw)),pw((EB-.13-de,tcu,tcw)),r,28)
foot=hull(q(XP,1.05),top_(1.55))-hull(q(XP+.16,.9),rod(pw((EB-.17,tcu,tcw)),pw((EB+.3,tcu,tcw)),1.4,28));rail.append(paint(U([foot,C.X(XP,XP+.16,R2[1],R2[2],1.35,32)]),'d_silver'))
def ear(p,edge,t=.34,r=1.3):
    """round ear on the panel and a bent leg up to an edge (two world points)"""
    p=A(p,float);e=[A(k,float) for k in edge];m_=(e[0]+e[1])/2;v=(m_-p);v[0]=0;v/=np.linalg.norm(v);s=np.cross((1,0,0),v);X=A([1,0,0])
    disc=C.X(XP,XP+t,p[1],p[2],r,28);b=[p*A([0,1,1])+v*r*1.02+s*k*r*.8+X*(XP+t-.08) for k in(1,-1)]
    if np.dot(e[0]-e[1],s)<0:e=e[::-1]
    pad=hull(disc,*[C.ball(k,.08,6) for k in b])^bx((XP,-999,-999),(XP+t,999,999));leg=hull(*[C.ball(k,.08,6) for k in b+e]);return U([pad,leg])
g=ear(R1,(pw((EB-.6,5.32,w0+2.1)),pw((EB-.6,5.32,w0-.8))));rail.append(paint(g,'d_silver'))
def stud(p,d,r,L,seat=.0,out=0):
    p=A(p,float);d=A(d,float)
    pr=[(0,-out),(r*.98,-out),(r*.98,L*.6)]
    for i in range(2):pr+=[(r*.84,L*(.62+.18*i)),(r,L*(.71+.18*i))]
    return paint(C.rev(pr+[(r*.8,L),(0,L)],p,d,12),'m_zinc')
SR=HO['reg_upper_1']['stud']/2;assert SR==.4;NR=.6/math.cos(math.pi/6)      # M8, 12 across the flats
for p in(R1,R2):rail.append(stud((XP+.1,p[1],p[2]),nx,SR,1.35,out=.4));rail.append(paint(C.X(XP+.1,XP+.55,p[1],p[2],SR*1.7,16),'m_zinc'))
# lower bracket: plate under the rail, shelf on the door's bottom flange
L1,L2=hp('reg_lower_1'),hp('reg_lower_2');ZF=L1[2]+PT;WL=-47.9
lo_=[(a,b+DL) for a,b in[(2.7,-44.6),(2.9,-46),(2.9,WL-.9),(-5.45,WL-.9),(-5.45,-46.2),(-4.9,-45.6),(-3.4,-45.6),(-1.2,-43.9),(1.6,-43.9)]];lp=plate(lo_,EB-.15,EB,.45);win=plate([(-3.3+a,b+DL) for a,b in[(-.66,-48.3),(.66,-48.3),(.66,-47.25),(1.12,-47.25),(1.12,-46.3),(-1.12,-46.3),(-1.12,-47.25),(-.66,-47.25)]],EB-1,0,.08)
rail.append(paint(bend(cut(lp,[win]),step=9),'d_silver'))
yy=sorted((L1[1],L2[1]));sh=cut(bx((L1[0]-.95,yy[0]-1.15,ZF),(L1[0]+.75,yy[1]+1.15,ZF+.16)),[])
ed=[pw((EB-.075,2.6,WL-.8+DL)),pw((EB-.075,-5.2,WL-.8+DL))];sb=[(L1[0]+.72,yy[1]+1.05,ZF+.08),(L1[0]+.72,yy[0]-1.05,ZF+.08)]
rail.append(paint(U([sh,hull(*[C.ball(k,.077,6) for k in ed+sb])]),'d_silver'))
for p in(L1,L2):rail.append(stud((p[0],p[1],ZF+.05),(0,0,-1),SR,1.35,out=.26));rail.append(paint(C.Z(ZF+.1,ZF+.42,p[0],p[1],SR*1.7,20),'m_zinc'))
# stay for the outer cable
UTR=1.2;SU=CU-2*UTR;WC=-35.0
arm=U([plate([(.8,WC-.75),(.8,WC+.75),(-3.6,WC+.5),(SU-.5,WC+.5),(SU-.5,WC-.5),(-3.6,WC-.5)],EB-.15,EB,.2),C.X(EB-.22,EB,.2,WC,.35,14)])
ring=cut(rod((CE,SU,WC-.5),(CE,SU,WC+.5),.47,24),[rod((CE,SU,WC-1),(CE,SU,WC+1),.31,20),bx((CE,SU-.19,WC-1),(CE+1,SU+.19,WC+1))]);pst=bx((EB-.05,SU-.22,WC-.5),(CE-.36,SU+.22,WC+.5))
rail.append(paint(bend(U([arm,pst]),step=9),'d_silver'));rail.append(paint(bend(ring,step=9),'plastic'))
# pivot pin with its riveted head
pv=C.rev([(0,EB-.35),(.62,EB-.35),(.62,EB-.12),(.5,EB-.12),(.5,CE+.42),(1.02,CE+.42),(1.02,CE+.5),(.85,CE+.61),(0,CE+.64)],(0,PU,w0),(1,0,0),32);rail.append(paint(bend(pv,step=9),'steel'))
RO=pw((E0,0,-24));add('door_regulator_rail',U(rail),'m_zinc',34,origin=RO,tol=.018)
# pulley
rp=RG+.3;pr=[(.51,-.4),(1.25,-.4),(1.3,-.26),(1.75,-.26),(1.8,-.4),(rp,-.4),(rp,-.32),(RG-.1,0),(rp,.32),(rp,.4),(1.8,.4),(1.75,.26),(1.3,.26),(1.25,.4),(.51,.4)]
add('door_regulator_pulley',bend(C.rev(pr,(CE,PU,w0),(1,0,0),32),step=9),'d_nylon',30,origin=pw((CE,PU,w0)))
# ======================================================================= carrier
Z2L=lambda y,z:w2l(gp(-.5,y,z))[1:]
ears=[Z2L(y,z) for y,z in EARS];S0=WGT-.05;S1=S0-3.0;EG0,EG1=.36,1.02     # cable sockets under the pulley; the barrels lie EG0..EG1 from the middle
EP=-.95;zz=lambda *p:[tuple(Z2L(y,z)) for y,z in p]
yf,yr=EARS[0][0],EARS[1][0];zl=EARS[0][1]
out=zz((155.9,-1.9),(159.95,-1.9),(159.95,-4.8),(158.75,-6.2),(158.75,-8.6),(158.75,-11.35),(155.9,-11.35),(155.0,-11.9),(148.0,-11.9),(147.4,-11.35),(145.3,-11.35),(145.3,-9.4),(147.0,-9.3),(147.9,-7.0),(149.6,-5.6),(152.6,-5.3))
pt=plate(out,EP,EP+.15,.3)
cutears=[bx((-3,ears[0][0]-2.2,ears[0][1]-3),(0,ears[0][0]+1.05,ears[0][1]+3)),C.X(-3,0,*ears[1],1.05,20),C.X(-3,0,*ears[2],1.05,20)]
car=[]
def joggle(c,r=1.0,rb=1.35):  # raised round seat that meets the glass
    return cut(hull(C.X(-.36,-.2,*c,r,18),C.X(EP,EP+.05,*c,rb,18)),[hull(C.X(-.52,-.35,*c,r-.13,14),C.X(EP-.1,EP+.02,*c,rb-.13,14))])
body=cut(pt,[C.X(-3,0,*c,1.2,24) for c in ears])
body=U([body]+[joggle(c) for c in ears]);c0=C.cs(out).offset(.0,m3.JoinType.Miter,2,0)
rib=(slab(C.cs(out).offset(-.3,m3.JoinType.Miter,3,0),EP-.35,EP+.02)-slab(C.cs(out).offset(-.42,m3.JoinType.Miter,3,0),EP-1,EP+1))^bx((-3,-3.0,-9),(0,-1.0,-6))
body=cut(body,[C.X(-3,0,*c,.36,16) for c in ears]+[plate([(CU-.42,S1+.75),(CU+.42,S1+.75),(CU+.42,S1+1.75),(CU-.42,S1+1.75)],-3,0),C.X(-3,0,.9,-6.6,.3,14)])
car.append(paint(bend(body.simplify(.03),step=5),'d_silver'))
# nylon slider: J shaped shoe round the rear lip, ridge with the cable ends in the front track, claw on the front lip
wb,wt=-11.6,-3.2;cl=.05;lipo=ET+TS/2;lipi=ET-TS/2
sh=[bx((lipo+cl,-1.25,wb),(EP,2.72,wt)),bx((ET-1.05,1.95+TS/2+cl,wb),(EP,2.72,wt)),bx((ET-1.05,1.1+TS/2+cl,wb),(ET-.62-TS/2-cl,2.72,wt)),bx((ET-1.05,1.1+TS/2+cl,wb),(lipi-cl,1.95-TS/2-cl,wt))]
sh=cut(U(sh),[bx((-3,1.0,wb+2.3),(lipo+cl,3,wt-2.3)),bx((lipo+cl,-.9,wb+2.6),(EP-.01,.8,wt-2.6)),C.X(-3,0,2.3,-7.4,.3,12)])
sm_=(S0+S1)/2;GAP=.35
def blk(u0,u1,e0,w0_,w1_,b=.1):return hull(bx((e0+b,u0,w0_),(EP,u1,w1_)),bx((e0,u0+b,w0_),(EP,u1-b,w1_)))
rdg=U([blk(CU-.58,CU+.58,ET-.9,S1,sm_-GAP),blk(CU-.58,CU+.58,ET-.9,sm_+GAP,S0),bx((lipo+cl,CU-1.8,S1),(EP,CU+.8,S0)),bx((ET-.62,CU+.2,sm_-GAP-.1),(EP,CU+.58,sm_+GAP+.1))])      # two blocks with a gap: the barrel of each cable goes in through the gap and pulls into its own block
claw=U([bx((ET-.52,-4.0,S1),(EP,-3.35-TS/2-cl,S0)),bx((ET-.52,-4.0,S1),(lipi-cl,-2.8-TS/2-cl-.05,S0)),bx((lipo+cl,-4.0,S1),(EP,CU,S0))])
sock=[bx((ET-1,CU-.1,S1-1),(CE+.1,CU+.1,S0+1)),rod((CE,CU,S1-1),(CE,CU,S0+1),.1,12)]
for k in(-1,1):sock+=[rod((CE,CU,sm_),(CE,CU,sm_+k*(EG1+.01)),.225,20),bx((ET-1,CU-.225,min(sm_,sm_+k*(GAP+.25))),(CE,CU+.225,max(sm_,sm_+k*(GAP+.25))))]
nyl=cut(U([sh,rdg,claw]),sock);car.append(paint(bend(nyl,step=5),'d_nylon'))
for u_,w_ in((1.9,-4.0),(2.3,-7.4),(-.3,-10.9),(-3.2,S1+.5)):car.append(paint(bend(U([C.X(EP+.1,EP+.24,u_,w_,.34,10)]),step=9),'steel'))
LAST['door_regulator_carrier']=car
add('door_regulator_carrier',U(car),'m_zinc',34,origin=pw((EP,0,-7.5)),tol=.028)
for i,(y,z) in enumerate(EARS):
    d=-gd(y,z);p=gp(-.36,y,z);add(f'door_glass_bolt_{i+1}',flbolt(p,d,.5,.29,1.0),'m_zinc',origin=p)
# ======================================================================= cable guides
gd1=U([bx((EB,PU-.6,-.2),(-1.05,PU+.6,2.0))])
# ------- motor place
MO=A([XP,112.6,-25.6]);mw=lambda h,a,b:MO+A([h,a,b],float);HA=4.4
K=A([3.36,-.2]);bu,bd=math.radians(47),math.radians(-50);DU=A([math.cos(bu),math.sin(bu)]);DD=A([math.cos(bd),math.sin(bd)])
Tb,Tc=3.2,5.4;AG=.42;arm_p=lambda D,t,h=HA:mw(h,*(K+D*t))
v3=lambda D:A([0,*D])
# upper outer cable: from the adjuster to the guide beside the pulley
q0=arm_p(DU,Tc+.9);P0_=pw((CE,PU,w0));la=w2l(q0);v=A([la[1]-PU,la[2]-w0]);dist=np.linalg.norm(v);th=math.atan2(v[1],v[0])
al=math.radians(158)     # the cable leaves the pulley steeply enough to pass under the front glass stopper
tp=A([PU,w0])+RG*A([math.cos(al),math.sin(al)]);td=A([-math.sin(al),math.cos(al)]);print('tangent',math.degrees(al),tp,td)
gA=lambda t,e=CE:A([e,*(tp+td*t)])
side=A([0,-td[1],td[0]])
def obx(t0,t1,s0,s1,e0,e1):return HP([gA(t,e)+side*s for t in(t0,t1) for s in(s0,s1) for e in(e0,e1)])
T0,T1=.9,2.6
ugd=U([rod(gA(T0),gA(T1),.56,20),obx(T0,T1,-.56,.56,EB+.01,CE),obx(1.5,2.4,-.3,.3,EB-.45,EB+.05),obx(1.35,2.55,-.38,.38,EB-.42,EB-.18)])
ugd=cut(ugd,[C.X(-9,3,PU,w0,RG+.36,40),rod(gA(0),gA(4),.13,10),rod(gA(1.9),gA(4),.27,14),obx(0,1.95,-.1,.1,CE,0),obx(1.9,4,-.2,.2,CE,0)])
slot=obx(1.45,2.45,-.34,.34,EB-2,EB+1);gcut=U([rod(gA(-.5),gA(3.5),.6,16),obx(-.5,3.5,-.6,.6,EB+.005,CE)])
# the slot of the upper guide in the bracket
r_=KEEP.pop('door_regulator_rail');me_=r_.data;bpy.data.objects.remove(r_)
rail2=[]
for g in rail:rail2.append(g)
rail=[rail2[0]]+[paint(bend(cut(pan,[C.X(-4,-2,PU+6.9,w0+1.2,.45,16),slot]),step=9),'d_silver')]+[paint(bend(cut(U([hood,bolted]),[gcut]),step=9),'d_silver')]+rail2[3:]
LAST['door_regulator_rail']=rail
add('door_regulator_rail',U(rail),'m_zinc',34,origin=RO,tol=.018)
add('door_regulator_upper_guide',bend(ugd,step=9),'plastic',30,origin=pw(gA(2)))
# lower guide: half round body with the turn of the cable
WU=-47.35+DL;uc=(CU+SU)/2
lgb=U([hull(C.X(EB,-1.42,uc,WU,UTR+.5,32)^bx((-9,-9,-99),(9,9,WU+.1)),bx((EB,uc-UTR-.5,WU),(-1.42,uc+UTR+.5,WU+.55))),hull(rod((CE,SU,WU+.4),(CE,SU,WU+1.5),.5,20),bx((EB,SU-.45,WU+.4),(CE,SU+.45,WU+1.5))),bx((EB-.17,uc-.6,-48.2+DL),(EB+.05,uc+.6,-47.2+DL)),bx((EB-.42,uc-.5,-48.2+DL),(EB+.05,uc+.5,-47.75+DL)),
  hull(bx((EB-.36,uc-1.05,-47.85+DL),(EB-.165,uc+1.05,-47.3+DL)),bx((EB-.62,uc-.72,-47.75+DL),(EB-.5,uc+.72,-47.4+DL)))]+      # bridge that grips behind the bracket
  [U([bx((EB-.3,uc+k*.42-.09,-47.22+DL),(EB+.06,uc+k*.42+.09,-46.86+DL)),hull(bx((EB-.32,uc+k*.42-.09,-47.22+DL),(EB-.2,uc+k*.42+.09,-46.86+DL)),bx((EB-.56,uc+k*.6-.07,-47.18+DL),(EB-.5,uc+k*.6+.07,-46.9+DL)))]) for k in(-1,1)])      # two snap legs, pinched to let it go
tq=[(CE,CU,WU+2)]+[(CE,uc+UTR*math.cos(a),WU+UTR*math.sin(a)) for a in np.linspace(0,-math.pi,17)]+[(CE,SU,WU+2.2)]
lgb=cut(lgb,[C.pipe(tq,.13,10,raw=True)]+[hull(C.ball(A(a)+(0,0,0),.16,6),C.ball(b,.16,6),C.ball(A(a)+(1,0,0),.2,6),C.ball(A(b)+(1,0,0),.2,6)) for a,b in zip(tq,tq[1:])]+[rod((CE,SU,WU+.7),(CE,SU,WU+3),.29,18),bx((-1.62,uc-.55,WU-.55),(0,uc+.55,WU+.7))])
add('door_regulator_lower_guide',bend(lgb,step=9),'plastic',30,origin=pw((EB,uc,WU)))
# ======================================================================= motor, drawn in (h outboard from the panel, a rearward, b up) from the drum axis
F=[hp(f'motor_{k}')[1:]-MO[1:] for k in(1,2,3)];print('feet',F)
X_=C.X
def web(p0,p1,t,h0,h1a,h1b):
    """standing rib from p0 to p1, height falling from h1a to h1b"""
    p0,p1=A(p0,float),A(p1,float);n=A([-(p1-p0)[1],(p1-p0)[0]]);n=n/np.linalg.norm(n)*t/2
    return HP([(h,*(p+n*s)) for p,h1 in((p0,h1a),(p1,h1b)) for s in(1,-1) for h in(h0,h1)])
CA,CH=-3.4,2.7                                    # axis of the can: a, h
sect=lambda a0,a1,r,h0,h1:C.prism([(0,0)]+[(r*math.cos(t),r*math.sin(t)) for t in np.radians(np.linspace(a0,a1,3 if a1-a0<30 else 9))],h1-h0,(h0,0,0),(1,0,0),(0,1,0))
hs=[X_(.55,3.2,0,0,3.3,40),X_(3.1,5.9,0,0,3.15,40),X_(.4,.6,0,0,2.75,32),X_(.25,.45,0,0,1.0,28)]
hs+=[hull(C.Z(-3.3,2.7,CH,CA,1.35,20),bx((.75,CA-1.0,-2.6),(1.2,CA+1.3,2.7))),C.Z(-3.75,-3.2,CH,CA,.98,24),C.Z(-4.15,-3.7,CH,CA,.62,20)]
fl=C.prism([(x+CH,y+CA) for x,y in rrect(4.5,5.2,.55,4)],.55,(0,0,2.6),(0,0,1),(1,0,0));hs.append(fl)
hs.append(hull(bx((2.6,CA-2.1,.35),(4.3,CA+1.9,2.65)),bx((2.6,CA-1.9,.2),(4.15,CA+1.7,2.65))))
hs.append(bx((1.0,CA-1.3,-2.2),(2.2,-1.5,2.7)))
for i,f in enumerate(F):
    f=A(f);hs+=[X_(.9,1.75,*f,1.0,20),X_(1.7,1.9,*f,.8,20)]
    tgt={0:[(2.0,2.2),(3.0,-.2)],1:[(CA-1.0,2.6),(CA-.8,-.6)],2:[(-2.4,-1.9),(1.6,-2.4)]}[i]
    d=-f/np.linalg.norm(f);s=A([-d[1],d[0]])
    hs.append(hull(X_(.9,1.2,*f,1.0,20),*[X_(.9,1.2,*t,.3,10) for t in tgt]))
    for k,t in zip((1,-1),tgt):
        a=f+s*(k*.85 if np.dot(s,A(t)-f)>0 else -k*.85)
        n=A(t)-f;pn=A([-n[1],n[0]]);pn/=np.linalg.norm(pn);k2=1 if np.dot(pn,A(tgt[0])-A(tgt[1]))*(1 if t is tgt[0] else -1)>0 else -1
        hs.append(web(f+pn*k2*.86+n/np.linalg.norm(n)*.1,t,.26,.95,1.75,2.9))
    hs.append(web(f+d*.9,f+d*2.4,.24,1.0,1.7,2.6))
for t in range(0,360,45):hs.append(web((1.0*math.cos(math.radians(t)),1.0*math.sin(math.radians(t))),(2.6*math.cos(math.radians(t)),2.6*math.sin(math.radians(t))),.2,.27,.7,.7) if 0 else M())
# worm case ribs, lugs for the hooks of the cover, wire holders
for b in(-2.3,-1.1,.1):hs.append(C.Z(b-.11,b+.11,CH,CA,1.47,20)^bx((1.2,-9,-9),(9,9,9)))
HK=[84,152,287]
for t in HK:hs.append(sect(t-9,t+9,3.42,4.72,5.0)-X_(0,9,0,0,3.0,40))
WK=(1.35,-3.9)
hs.append(bx((2.3,WK[0]-.4,-4.55),(2.6,WK[0]+.4,-3.0)))
hc=[X_(3.2,9,0,0,2.86,40),sect(-62,62,5,3.2,9)^X_(3,9,0,0,3.6,40)-M()]
hc+=[X_(.2,2,0,0,.55,20),bx((3.4,CA-2.1,2.55),(4.4,CA-1.75,3.4)),bx((3.4,CA+1.55,2.55),(4.4,CA+1.9,3.4)),bx((4.2,CA-1.25,.7),(5,CA+.95,1.9))]
for f in F:hc.append(X_(.5,2.2,*f,.32,16))
for t in range(30,360,60):hc.append(X_(.3,.47,2.0*math.cos(math.radians(t)),2.0*math.sin(math.radians(t)),.34,12))
house=cut(U(hs),hc)
def rrp(h,a,b):return paint(bx((4.2,CA-1.15,.8),(4.24,CA+.85,1.8)),'markw')
mt=[paint(house,'m_cast'),rrp(0,0,0)]
mt.append(paint(X_(3.15,3.33,0,0,1.15,28)-X_(3.3,4,0,0,.9,24),'m_cast'));mt.append(paint(U([X_(3.0,4.75,0,0,.62,6),X_(4.7,4.9,0,0,.62,6,.48),X_(3.2,3.33,0,0,.85,20)]),'steel'))
# deep drawn can: round, with the two flats of drawing 677675155 (they face the cover and the panel), dome end with two bosses
cc_=(m3.CrossSection.circle(2.2,96)^C.cs([(-1.82,-4),(1.82,-4),(1.82,4),(-1.82,4)])).offset(-.95,m3.JoinType.Miter,2,0).offset(.95,m3.JoinType.Round,2,44).simplify(.004)
op=cc_.offset(0).to_polygons()[0];op=A(op);sl_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(op,-1,0)-op,axis=1))];cl_=np.r_[op,op[:1]]
an=np.arctan2(op[:,1],op[:,0]);sm=lambda t:A([np.interp(t%sl_[-1],sl_,cl_[:,k]) for k in(0,1)]);NC=36;pc_=[sm(sl_[-1]*k/NC) for k in range(NC)]
def nn(k):v=pc_[(k+1)%NC]-pc_[k-1];v=A([v[1],-v[0]]);v/=np.linalg.norm(v);return v if v@pc_[k]>0 else -v
lay=lambda k,z:[(CH+q[0],CA+q[1],z) for q in(pc_[i]-nn(i)*k for i in range(NC))]
can=U([C.loft([lay(-.17,3.1),lay(-.17,3.26),lay(-.02,3.3),lay(0,3.42)]+[lay(.7*(1-math.cos(a)),9.75+.7*math.sin(a)) for a in np.radians([0,24,46,67,88])]),
  C.rev([(0,10),(1.12,10),(1.12,10.72),(1.06,10.82),(.96,10.86),(.66,10.86),(.66,11.2),(.61,11.29),(.52,11.33),(0,11.33)],(CH,CA,0),(0,0,1),24)])
crimp=[]
for sg in(-1,1):
    for w_ in(-.55,.55):crimp.append(hull(bx((CH+w_-.16,CA+sg*2.13,3.46),(CH+w_+.16,CA+sg*2.6,3.86)),bx((CH+w_-.24,CA+sg*2.24,3.38),(CH+w_+.24,CA+sg*2.6,3.94))))     # crimps that hold the can on its plate
mt.append(paint(cut(can,crimp),'m_can'))
for s in(-1,1):mt.append(paint(U([bx((CH+1.62*s-.25,CA+1.35*s-.55,3.28),(CH+1.62*s+.25,CA+1.35*s+.55,3.4))]),'steel'));mt.append(paint(U([C.Z(3.3,3.62,CH+1.62*s,CA+1.35*s,.28,6)]),'m_zinc'))
for f in F:mt+=[paint(C.rev([(0,0),(.72,0),(.72,.32),(.6,.34),(.6,.5),(.72,.52),(.72,.92),(0,.92)],(0,*f),(1,0,0),16),'rubber'),paint(U([X_(-1.2,2.0,*f,.3,12),X_(-1.2,-1.12,*f,.25,12)]),'m_zinc'),paint(X_(1.86,2.02,*f,.45,16),'steel')]
pig=[(3.95,-3.75,.7),(4.36,-3.75,-.4),(4.4,-3.45,-1.7),(4.1,-2.2,-3.2),(3.75,-.5,-3.78),(2.95,1.35,-3.85),(2.4,2.6,-4.9),(1.9,3.0,-6.8),(1.6,2.0,-8.9),(1.35,.4,-10.1),(1.3,-1.1,-10.4)]
mt.append(paint(cord(pig,.25,'pigtail',step=1.6),'m_loom'))
mt.append(paint(cut(X_(2.5,3.35,WK[0],-3.85,.45,16),[bx((3.05,-9,-9),(9,9,9))]) if 0 else cut(C.Y(WK[0]-.35,WK[0]+.35,2.95,-3.88,.42,18),[C.Y(-1,3,2.95,-3.88,.25,14)]),'plastic'))
# plug half on the pigtail (2 pins, latch bar on top)
CZ,CHh=-10.4,1.3
ph=cut(U([bx((CHh-.75,-2.55,CZ-.95),(CHh+.75,-1.2,CZ+.95)),bx((CHh-.5,-1.25,CZ-.6),(CHh+.5,-.95,CZ+.6)),hull(bx((CHh+.7,-2.5,CZ-.3),(CHh+.95,-2.1,CZ+.3)),bx((CHh+.7,-1.9,CZ-.3),(CHh+.75,-1.85,CZ+.3)))]),[bx((CHh-.6,-3,CZ-.8),(CHh+.6,-1.65,CZ+.8))])
mt.append(paint(ph,'connector'))
for b in(-.35,.35):mt.append(paint(bx((CHh-.2,-2.4,CZ+b-.04),(CHh+.2,-1.6,CZ+b+.04)),'brass'))
mt[0]=mt[0].simplify(.055);LAST['door_window_motor']=mt
add('door_window_motor',U(mt).translate(tuple(MO)),'m_cast',34,origin=mw(0,*F[2]),tol=.012)
# drum
gr=[3.6,3.95,4.3,4.65,5.0];DR=2.62;prf=[(.75,3.36),(1.2,3.36),(1.2,3.5),(2.2,3.5),(2.2,3.36),(DR-.03,3.36),(DR,3.42)]
for h in gr:prf+=[(DR,h-.11 if h==3.6 else h-.17),(DR-.14,h)]
prf+=[(DR,5.28),(DR-.06,5.36),(2.35,5.36),(2.3,5.2),(1.25,5.2),(1.2,5.45),(.75,5.45)]
dr=C.rev(prf,(0,0,0),(1,0,0),28);dr=U([dr,X_(3.4,5.45,0,0,.95,24)])-X_(3,6,0,0,.66,6)-X_(5.3,6,0,0,.8,20)
RC=DR-.05;aU,aD=math.radians(-43),math.radians(40);NU=aU-math.radians(285);ND=aD+math.radians(115)
pk=[]
for t in range(10,360,36):
    if min(abs((t-math.degrees(q)+180)%360-180) for q in(NU,ND))<21:continue
    pk.append(sect(t-12,t+12,2.12,4.4,6)-X_(0,9,0,0,1.5,20))
rp2=lambda t,r,h:A([h,r*math.cos(t),r*math.sin(t)])
def pocket(t,h,s):  # recess where the cable end hooks in
    p=rp2(t,RC-.12,h);tn=A([0,-math.sin(t),math.cos(t)])*s;return hull(C.ball(p,.24,8),C.ball(p-tn*.55,.24,8),C.ball(rp2(t,RC+.5,h),.24,8),C.ball(rp2(t,RC+.5,h)-tn*.55,.24,8))
dr=cut(dr,pk+[pocket(NU,5.0,1),pocket(ND,3.95,-1)]);add('door_regulator_drum',dr.translate(tuple(MO)),'d_nylon',30,origin=mw(4.4,0,0),tol=.05)
# cover
hl=C.rev([(0,5.95),(2.9,5.95),(3.17,5.95),(3.2,5.3),(3.42,5.3),(3.42,5.98),(3.3,6.12),(2.7,6.14),(2.55,6.42),(2.4,6.48),(1.05,6.48),(.98,6.3),(.55,6.3),(.5,6.42),(0,6.42)],(0,0,0),(1,0,0),36)
Kp=lambda D,t:K+D*t
def armq(D,t0,t1,w):n=A([-D[1],D[0]]);return [tuple(Kp(D,t)+n*k) for t,k in((t0,-w),(t1,-w),(t1,w),(t0,w))]
prs=lambda c,h0,h1:c.extrude(h1-h0).transform(A([[0,0,1,h0],[1,0,0,0],[0,1,0,0]],float))
AW=.98;yc=m3.CrossSection.batch_boolean([C.cs(armq(D,-2.0,Tb-.02,AW-.06)) for D in(DU,DD)]+[m3.CrossSection.circle(3.3,48)],m3.OpType.Add).offset(1.5,m3.JoinType.Round,2,32).offset(-1.5,m3.JoinType.Round,2,32)      # hollow curve between the arms
yc=yc^C.cs([(1.2,-6),(9,-6),(9,6),(1.2,6)])
yb=[prs(yc,3.55,5.2),prs(yc.offset(-.1,m3.JoinType.Miter,2,0),5.15,5.3)]
for D in(DU,DD):      # box shaped arms
    yb.append(hull(*[prs(C.cs(armq(D,t0,t1,w)),h0,h1) for t0,t1,w,h0,h1 in((.6,Tb,AW,3.56,5.24),(.7,Tb-.1,AW-.14,3.42,5.38))]))
yb+=[hull(X_(5.2,6.1,2.6,1.5,.5,16),X_(5.2,6.1,2.6,-1.6,.5,16),X_(5.2,5.4,*(K+A([.75,.1])),.7,20))]
yb=cut(U(yb),[X_(3,5.55,0,0,2.72,40)]);yb=yb-X_(3,5.32,0,0,3.21,40)+(yb^X_(3.45,5.32,0,0,3.3,40)^sect(-58,58,5,3.4,5.6)-X_(3,5.55,0,0,2.74,40))
cc=[]
for D,hh in((DU,5.0),(DD,3.95)):
    tpt=-9
    a=A([HA,*Kp(D,1.7)]);t0=K-D*4
    cc.append(HP([(h,*(Kp(D,t)+A([-D[1],D[0]])*s)) for t in(-3.5,1.75) for s in(-.15,.15) for h in(3.3,5.25)]))
    cc+=[rod((HA,*Kp(D,1.5)),(HA,*Kp(D,4)),.14,12),rod((HA,*Kp(D,2.0)),(HA,*Kp(D,4)),.47,24)]
yb=yb+(sect(-61,61,3.4,3.35,5.6)-X_(0,9,0,0,2.86,40))
yb=cut(yb,cc+[bx((3.3,2.0,-1.1),(4.6,2.75,.7))]);cov=[hl,yb.simplify(.035)]
for t in HK:cov.append(U([sect(t-7,t+7,3.62,4.46,6.0)-X_(0,9,0,0,3.44,40),sect(t-7,t+7,3.62,4.46,4.69)-X_(0,9,0,0,3.17,40),sect(t-7,t+7,3.62,5.5,6.0)-X_(0,9,0,0,3.38,40)]))
LAST['door_regulator_drum_cover']=cov
add('door_regulator_drum_cover',U(cov).translate(tuple(MO)),'plastic',32,origin=mw(5.95,0,0),tol=.026)
# adjusting bolts with their springs
def adjuster(name,D):
    ax=A([0,*D]);o=A([HA,*K]);p=lambda t:o+ax*t
    f0=Tb+AG;f1=f0+.32;pr=[(.31,2.15),(.43,2.15),(.43,Tb-.2),(.36,Tb-.15)]      # threaded bolt with a knurled collar; between collar and arm is the gap A of drawing 677687571
    t=Tb-.15
    while t<f0-.05:pr+=[(.43,t+.04),(.43,t+.08),(.36,t+.14)];t+=.16
    b=C.rev(pr+[(.38,f0+.05),(.38,f1),(.47,f1),(.47,Tc-.45),(.43,Tc-.4),(.31,Tc-.4)],o,ax,16)
    kn=C.cs([(r_*math.cos(a),r_*math.sin(a)) for i in range(20) for r_,a in((.76,i*math.pi/10),(.85,(i+.5)*math.pi/10))]).extrude(f1-f0)
    b=U([b,C.place(kn-M.cylinder(1,.36,.36,12).translate((0,0,-.2)),p(f0),ax)])
    R=C.basis(ax);n=6;wr=.08;s0,s1=f1+wr,Tc-wr;h=[]
    for i in range(n*14+1):
        t=i/14;w=min(1,max(0,(t-.9)/(n-1.8)));r=.65;h.append(o+ax*(s0+min(t,.9)*.16*(t<n)*0+(s1-s0)*w)+R@A([r*math.cos(2*math.pi*t),r*math.sin(2*math.pi*t),0]))
    sp=paint(C.pipe(h,wr,4,raw=True),'steel');add(name,U([paint(b,'m_zinc'),sp]).translate(tuple(MO)),'m_zinc',34,origin=mw(HA,*Kp(D,Tb)),tol=.004)
adjuster('door_regulator_adjuster_up',DU);adjuster('door_regulator_adjuster_down',DD)
# cables
def cap(D):
    ax=A([0,*D]);return paint(C.rev([(0,3.6),(.28,3.6),(.28,Tc),(.76,Tc),(.76,Tc+.17),(.7,Tc+.22),(.45,Tc+.24),(.42,Tc+.75),(.33,Tc+.95),(0,Tc+.95)],A([HA,*K]),ax,18).translate(tuple(MO)),'plastic')
def drumwrap(tn,tt,h,n):return [mw(*rp2(t,RC,h)) for t in np.linspace(tn,tt,n)]
SR_=.25;BR=.085
o=lambda D,t,h=HA:mw(h,*Kp(D,t))
# up
sm_c=pw((CE,CU,sm_));cu=[cap(DU)];w1=drumwrap(NU,aU,5.0,22)+[o(DU,.2,4.85),o(DU,1.7,4.42),o(DU,2.0),o(DU,3.8)]
cu.append(paint(C.pipe(w1,BR,6,raw=True),'steel'));e0=mw(*rp2(NU,RC-.05,5.0));tn=A([0,-math.sin(NU),math.cos(NU)]);cu.append(paint(rod(e0-tn*.45,e0+tn*.02,.18,12),'steel'))
gE=pw(gA(1.95));p0=o(DU,Tc+.5);p1=o(DU,Tc+1.6)
ge2=pw(gA(3.3));mid=[A([73.5,126.8,-18.3]),A([73.4,133.8,-15.4]),A([73.35,140.2,-11.9])]
cu.append(paint(cord([p0,p1]+mid+[ge2,gE],SR_,'up',v3(DU),gE-pw(gA(2.6)),1.5),'m_sheath'))
arc=[A([CE,PU+RG*math.cos(a),w0+RG*math.sin(a)]) for a in np.linspace(al,0,18)]
cu.append(paint(C.pipe([pw(gA(2.1)),pw(gA(.8))]+[pw(k) for k in arc]+[pw((CE,CU,sm_+.9)),pw((CE,CU,sm_))],BR,6,raw=True),'steel'))      # the bare cables meet in the middle of the carrier, one straight line from the pulley to the lower guide
add('door_regulator_cable_up',U(cu),'m_sheath',40,origin=o(DU,Tc),tol=.003)
# down
cd=[cap(DD)];w1=drumwrap(ND,aD,3.95,14)+[o(DD,.2,4.0),o(DD,1.7,4.38),o(DD,3.8)]
cd.append(paint(C.pipe(w1,BR,6,raw=True),'steel'));e0=mw(*rp2(ND,RC-.05,3.95));tn=-A([0,-math.sin(ND),math.cos(ND)]);cd.append(paint(rod(e0-tn*.45,e0+tn*.02,.18,12),'steel'))
p1=o(DD,Tc+1.8);clp=[pw((CE,SU,w)) for w in(WC+.8,WC-.8,WC-4,WC-8,WU+1.6,WU+.75)]
way=[A([73.6,124.6,-35.2]),A([73.9,129.6,-36.4]),A([74.3,134.3,-34.8])]+[pw((CE,SU-3.0+3.0*math.cos(t),WC+1.0+3.0*math.sin(t))) for t in np.radians([112,75,38])]
cd.append(paint(cord([o(DD,Tc+.5),o(DD,Tc+1.4)]+way+clp,SR_,'down',v3(DD),clp[-1]-clp[-2],1.7),'m_sheath'))
bare=[pw((CE,SU,WU+1.0))]+[pw(t) for t in tq[1:-1][::-1]]+[pw((CE,CU,w)) for w in np.linspace(WU+1.5,sm_,9)]
cd.append(paint(C.pipe(bare,BR,6,raw=True),'steel'))
for n_,s_ in(('up',1),('down',-1)):add('door_regulator_cable_end_'+n_,paint(rod(pw((CE,CU,sm_+s_*EG0)),pw((CE,CU,sm_+s_*EG1)),.2,20),'steel'),'steel',origin=pw((CE,CU,sm_+s_*EG1)),tol=.004)      # barrel pressed on the cable, moves with the carrier
add('door_regulator_cable_down',U(cd),'m_sheath',40,origin=o(DD,Tc),tol=.003)
# nuts
for i,k in enumerate(('reg_upper_1','reg_upper_2','reg_lower_1','reg_lower_2')):p=hp(k);d=HO[k]['dir'];add(f'door_regulator_nut_{i+1}',flnut(p,d,NR,SR),'m_zinc',origin=p)
for i in(1,2,3):p=hp(f'motor_{i}');add(f'door_motor_nut_{i}',flnut(p,nx,.58,.3),'m_zinc',origin=p)
# ======================================================================= front guide
#                            # same line as the glass run in x_shell_seal.py
ZR=[-33,-24.5,-16,-7.5,1.21,8,16,20.5,24.8]              # bends in line with the weatherstrip leg of the shell file
def fmap(P):a,b,z=P.T;return np.c_[CX+np.sqrt(G_R**2-(z-G_Z)**2)+a,GE(z)+b,z]
fp=lambda a,b,z:fmap(A([[a,b,z]],float))[0]
FB=hp('front_guide_lower');zb=FB[2];ZT,ZB=28.4,-41.0;aw=.68
ch=sheet([(aw,1.02),(aw,-.64),(-aw,-.64),(-aw,1.02)],.12,6).extrude(ZT-ZB).translate((0,0,ZB))
bar=sheet([(aw,-.58),(aw,-2.05),(.42,-2.38),(-.42,-2.38),(-aw,-2.05),(-aw,-.58)],.12,6).extrude(26.4).translate((0,0,1.75))   # bar in front of it, carries the seal of the quarter glass
gfr=[paint(U([bend(ch,f=fmap,at=ZR),bend(bar,f=fmap,at=ZR)]),'m_guide')]
xo=fp(-aw,0,zb)[0];ya,yb_=FB[1]-1.0,FB[1]+1.0;yg=GE(zb)-.55
arm=[bx((XP,ya,zb-1.05),(XP+.18,yb_,zb+1.05)),bx((XP+.05,ya,zb+.87),(xo+.02,yb_,zb+1.05)),bx((XP+.05,ya,zb+.3),(xo+.02,ya+.15,zb+1.05)),bx((XP+.05,yb_-.15,zb+.3),(xo+.02,yb_,zb+1.05)),bx((xo-.17,ya,zb-1.2),(xo+.03,yb_+.6,zb+1.05)),X_(XP+.1,XP+.62,FB[1],zb,.6,6)]
gfr.append(paint(cut(U(arm),[X_(60,XP+2,FB[1],zb,.29,14)]),'m_guide'))
zc=26.8;gz_=glass_x(zc);QC=A([gz_-1.2,GE(zc)-2.5-1.15,zc]);ge=GE(zc)     # screw C: the hole in the window frame (gsc in x_shell.py)
tb=U([X_(gz_-1.70,gz_-1.21,QC[1],QC[2],.6,18),bx((gz_-1.42,QC[1],zc-.65),(gz_-1.26,ge-.52,zc+.65)),bx((gz_-1.37,ge-.70,zc-.65),(gz_-.45,ge-.54,zc+.65))])
gfr.append(paint(cut(tb,[X_(50,70,QC[1],QC[2],.2,12)]),'m_guide'))
add('door_front_guide',U(gfr),'m_guide',34,origin=(XP,FB[1],zb))
rn=sheet([(.535,1.0),(.535,-.49),(-.535,-.49),(-.535,1.0)],.12,3);fl=[sheet([(k*.56,.98),(k*.27,.30)],.09,3) for k in(1,-1)]+[sheet([(k*.56,1.07),(k*.77,1.07),(k*.77,.78)],.09,3) for k in(1,-1)]
for q in fl:rn=rn+q
add('door_front_guide_run',bend(rn.simplify(.01).extrude(ZT-ZB-2.2).translate((0,0,ZB+.3)),f=fmap,at=ZR),'d_felt',40,origin=(XP,FB[1],zb),tol=.01)
add('door_front_guide_bolt',flbolt((XC,FB[1],zb),nx,.58,.3,1.5),'m_zinc',origin=(XC,FB[1],zb))
d=A([-1.,0,0]);p=A([gz_-1.70,QC[1],QC[2]]);hd=C.rev([(0,-.02),(.5,-.02),(.5,.05),(.4,.2),(.2,.27),(0,.28)],p,d,18);R=C.basis(d)
cr=[HP([p+d*h+R@A([x*c_-y*s_,x*s_+y*c_,0]) for h in(.14,.4) for x in(-.2,.2) for y in(-.045,.045)]) for c_,s_ in((1,0),(0,1))]
p_c=p
add('door_front_guide_screw',U([paint(cut(hd,cr),'m_zinc'),thread(p+d*.02,p-d*1.2,.18,.15,'m_zinc',8)]),'m_zinc',origin=p)
# ======================================================================= rear guide
RGY=REAR_GUIDE;WTr,WBr=-2.0,-46.6
cs_=sheet([(-.5,.85),(-.5,1.64),(-1.56,1.64),(-1.56,-1.64),(-.5,-1.64),(-.5,-.85)],.12);ch=cs_.extrude(WTr-WBr).translate((0,0,WBr))
RU_=hp('rear_guide_upper');RL_=hp('rear_guide_lower');lu=w2l((73.5,RU_[1],RU_[2]),RGY);gr_=[paint(bend(ch,RGY,9.4),'d_silver')]
xb=pw((-1.6,lu[1],lu[2]),RGY)[0]
gr_.append(paint(U([X_(XP,XP+.22,RU_[1],RU_[2],1.05,24),X_(XP+.1,xb+.06,RU_[1],RU_[2],.62,16),rod((xb-.35,RU_[1],RU_[2]),(xb+.05,RU_[1],RU_[2]),.62,16,1.1)]),'d_silver'));gr_.append(stud((XP+.1,RU_[1],RU_[2]),nx,SR,1.35))
ZG=RL_[2]+PT
# foot: folded plate riveted on the back of the channel, with the stud through the door's lower flange
fb=plate([(-1.55,-46.8),(1.55,-46.8),(1.55,-41.9),(-1.55,-41.9)],-1.77,-1.61,.2);fb=U([fb]+[X_(-1.85,-1.7,0,w,.33,14) for w in(-42.8,-44.9)]);gr_.append(paint(bend(fb,RGY,9),'d_silver'))
sh=bx((RL_[0]-1.3,RL_[1]-1.35,ZG),(RL_[0]+.95,RL_[1]+1.15,ZG+.16));e_=[pw((-1.69,1.4,-46.7),RGY),pw((-1.69,-1.4,-46.7),RGY)]
gr_.append(paint(U([sh,hull(*[C.ball(k,.08,6) for k in e_+[(RL_[0]-1.22,RL_[1]+1.25,ZG+.08),(RL_[0]-1.22,RL_[1]-1.25,ZG+.08)]])]),'d_silver'))
for s in(-1,1):gr_.append(paint(hull(*[C.ball(k,.06,6) for k in(pw((-1.64,s*1.45,-46.5),RGY),pw((-.6,s*1.45,-46.5),RGY),(RL_[0]-1.2,RL_[1]+s*1.27,ZG+.08),(RL_[0]+.3,RL_[1]+s*1.27,ZG+.08))]),'d_silver'))
gr_+=[stud((RL_[0],RL_[1],ZG+.05),(0,0,-1),SR,1.35,out=.26),paint(C.Z(ZG+.1,ZG+.42,RL_[0],RL_[1],SR*1.7,20),'d_silver')]
fe=sheet([(-.62,1.53),(-1.45,1.53),(-1.45,-1.53),(-.62,-1.53)],.1).extrude(WTr-WBr-.6).translate((0,0,WBr+.3));gr_.append(paint(bend(fe,RGY,9.4),'d_felt'))
LAST['door_rear_guide']=gr_
add('door_rear_guide',U(gr_),'m_zinc',34,origin=(XP,RU_[1],RU_[2]))
for n,k in(('upper','rear_guide_upper'),('lower','rear_guide_lower')):p=hp(k);add(f'door_rear_guide_nut_{n}',flnut(p,HO[k]['dir'],NR,SR),'m_zinc',origin=p)
# ======================================================================= stoppers: angle bracket whose shelf the pad of the glass comes up against
for n,(py,pz) in zip(('front','rear'),PADS):
    p=hp('stopper_'+n);zt=gp(-1.2,py,pz)[2]+1.3;t=.18;xe=gp(-.2,py,zt)[0]-.35;y0,y1=p[1]-1.35,p[1]+1.35;zs=zt+.02
    g=U([C.prism([(a+0,b) for a,b in rr(2.7,p[2]+1.3-zs,.35,4,(p[1],(p[2]+1.3+zs)/2))],t,(XP+.24,0,0),(1,0,0),(0,1,0)),X_(XP,XP+.3,p[1],p[2],1.5,28),bx((XP+.24,y0,zs),(XP+.24+t,y1,zs+.6)),bx((XP+.24,y0,zs),(xe,y1,zs+t)),bx((xe-t,y0,zs),(xe,y1,zs+.55))]+
        [HP([(k[0],k[1]+e,k[2]) for e in(-.06,.06) for k in((XP+.32,yy_,p[2]-.6),(XP+.32,yy_,zs+.06),(xe-.05,yy_,zs+.06),(xe-.05,yy_,zs+.5))]) for yy_ in(y0+.06,y1-.06)]+[X_(XP+.3,XP+.88,p[1],p[2],.6,6)])
    add('door_glass_stopper_'+n,cut(g,[X_(60,80,p[1],p[2],.29,14)]),'m_zinc',34,origin=(XP,p[1],p[2]))
    add('door_glass_stopper_bolt_'+n,flbolt((XC,p[1],p[2]),nx,.58,.3,1.4),'m_zinc',origin=(XC,p[1],p[2]))
# ======================================================================= harness
cx,cz=XP+CHh,MO[2]+CZ;cy=MO[1]
hcn=U([bx((cx-.57,cy-3.3,cz-.77),(cx+.57,cy-1.75,cz+.77)),bx((cx-.8,cy-4.1,cz-1.0),(cx+.8,cy-2.57,cz+1.0)),bx((cx-.55,cy-4.45,cz-.7),(cx+.55,cy-4.0,cz+.7)),hull(bx((cx+.78,cy-4.0,cz-.35),(cx+1.0,cy-3.2,cz+.35)),bx((cx+.78,cy-2.3,cz-.28),(cx+1.06,cy-2.2,cz+.28)))])
hcn=cut(hcn,[bx((cx-.23,cy-2.45,cz+b-.1),(cx+.23,cy-1,cz+b+.1)) for b in(-.35,.35)]+[bx((cx+.76,cy-3.0,cz-.5),(cx+.86,cy-2.0,cz+.5))])
add('door_window_motor_connector',hcn,'white' if 0 else 'connector',30,origin=(cx,cy-2.57,cz))
gx=A([77.4-1.12,SHUT_FRONT+3.83,-20.6+3.6])          # end of the loom that comes through the grommet (x_shell_hw.py)
xh=XP+.42;hw=[gx+(0,-.03,-.25),(75.0,94.7,-14.6),(71.6,96.0,-15.4),(69.95,96.6,-17.4),(xh,96.9,-19.6),(xh,98.8,-22.6),(xh,102.6,-23.95),(xh+.05,105.0,-26.0),(xh+.1,106.35,-29.6),(xh+.2,106.0,-33.4),(cx-.2,106.6,-35.4),(cx,cy-4.42,cz)]
hr=[paint(cord(hw,.32,'harness',(0,.12,.85),(0,1,0),1.9),'m_loom'),paint(C.pipe([gx+(0,-.05,-.5),gx+(0,0,.1),gx+(0,.1,.6)],.62,20,1),'tapeblk')]
CLP=[]
for y,z,a in((97.4,-20.8,-22),(105.3,-26.4,-65)):    # clips glued to the outboard side of the panel
    s=way_(hw,(0,.12,.85),(0,1,0),.1);k=s[np.argmin(np.abs(s[:,1]-y)+np.abs(s[:,2]-z))];i=int(np.argmin(np.linalg.norm(s-k,axis=1)));t=s[i+1]-s[i-1];t[0]=0;t/=np.linalg.norm(t);k=A(k);CLP.append(k)
    n_=np.cross(A([1,0,0]),t);b0=k*A([0,1,1]);cr=lambda a,b,c:b0+A([a,0,0])+n_*b+t*c
    hr.append(paint(cut(U([HP([cr(a,b,c) for a in(XP,XP+.13) for b in(-.8,.8) for c in(-.6,.6)]),rod(k-t*.35,k+t*.35,.42,10),HP([cr(a,b,c) for a in(XP+.05,k[0]) for b in(-.3,.3) for c in(-.33,.33)])]),[rod(k-t,k+t,.31,10)]),'plastic'))
hr.append(paint(C.pipe([A([cx,cy-4.9,cz]),A([cx,cy-4.42,cz])],.37,10,1),'tapeblk'));add('door_harness',U(hr),'m_loom',40,origin=gx,tol=.005)
# ======================================================================= window switch in the console: frame, two rockers, body with clips
S=A([0,107.0,-27.0]);sw=[]
def ring_(w,h,r,z0,z1,w2=None,h2=None,r2=None):
    a=M(m3.CrossSection([rr(w,h,r,3)]).extrude(.001).to_mesh()) if 0 else m3.CrossSection([rr(w,h,r,3)]).extrude(.001).translate((0,0,z0));b=m3.CrossSection([rr(w2 or w,h2 or h,r2 or r,3)]).extrude(.001).translate((0,0,z1-.001));return hull(a,b)
fr=U([ring_(7.5,7.1,.9,0,.12),ring_(7.5,7.1,.9,.12,.34,7.1,6.7,.75),ring_(6.2,5.8,.5,-1.0,.05)])
well=ring_(5.2,4.9,.35,-1.1,.5,5.9,5.6,.6);fr=cut(fr,[well,ring_(5.2,4.9,.35,-1.2,.2)]);fr=U([fr,bx((-.09,-2.55,-1.0),(.09,2.55,.02))]);sw.append(paint(fr,'d_hard'))
body=U([ring_(5.7,5.3,.3,-3.1,-.95),ring_(5.1,3.6,.2,-3.5,-3.05)]);sw.append(paint(cut(body,[bx((-1.3,-.75,-4),(1.3,.75,-3.0))]+[bx((x-.5,2.55,-2.8),(x+.5,3,-1.3)) for x in(-1.4,1.4)]),'plastic'))
for x in(-.6,0,.6):
    for y in(-.33,.33):sw.append(paint(bx((x-.05,y-.05,-3.45),(x+.05,y+.05,-2.95)),'brass'))
for s in(-1,1):                                  # spring clips front and rear
    for x in(-1.5,1.5):sw.append(paint(U([bx((x-.45,s*2.88-.06,-2.2),(x+.45,s*2.88+.06,-.35)),hull(bx((x-.45,s*2.88-.06,-1.75),(x+.45,s*2.88+.06,-1.7)),bx((x-.45,s*3.0-.12,-.42),(x+.45,s*3.0+.12,-.36))),bx((x-.45,min(s*2.6,s*2.94),-2.25),(x+.45,max(s*2.6,s*2.94),-2.05))]),'d_hard'))
import numpy as _n
for s in(-1,1):
    x0,x1=sorted((s*.17,s*2.5));pf=[(-2.3,-.95),(-2.3,.02),(-2.05,.28),(-1.4,.42),(-.7,.38),(0,.3),(.7,.38),(1.4,.62),(1.9,.74),(2.2,.62),(2.34,.3),(2.34,-.95)]
    q_=C.spline([(0,a,b) for a,b in pf[1:-1]],3)[:,1:];g=C.prism([pf[0]]+[tuple(v) for v in q_]+[pf[-1]],x1-x0,(x0,0,0),(1,0,0),(0,1,0))
    g=cut(g,[C.prism([(-2.5,.5),(-1.9,.6),(-1.9,1),(-2.5,1)],0.01,(x0,0,0),(1,0,0),(0,1,0))]);sw.append(paint(g,'plastic'))
    for i in(-1,0,1):sw.append(paint(HP([((x0+x1)/2+i*.3+a,y,.62+(y-1.4)*.24+h) for a in(-.05,.05) for y in(1.42,1.86) for h in(-.1,.02)]),'markw'))
add('door_window_switch',U(sw).translate(tuple(S)),'d_hard',34,origin=S)
sc=[paint(cut(U([bx((-1.22,-.68,-4.3),(1.22,.68,-3.05)),bx((-1.35,-.82,-4.55),(1.35,.82,-3.62)),hull(bx((-.4,-1.1,-4.4),(.4,-.8,-4.2)),bx((-.4,-.92,-3.65),(.4,-.8,-3.63)))]),[bx((x-.09,y-.09,-3.6),(x+.09,y+.09,-2.9)) for x in(-.6,0,.6) for y in(-.33,.33)]),'connector')]
cols=['wirered','wirered','loom','wirebrown','markw','wiregreen'];n=0
for x in(-.6,0,.6):
    for y in(-.33,.33):sc.append(paint(C.pipe([(x,y,-4.5),(x,y,-4.9),(x*.35,y*.4+.1,-5.5),(x*.2,y*.2+.2,-5.75)],.075,4,2),cols[n]));n+=1
sc.append(paint(C.pipe([(0,.1,-5.45),(0,.42,-6.1),(0,1.1,-6.9),(0,2.2,-7.6)],.3,12,4),'tapeblk'));sc.append(paint(rod((0,2.1,-7.55),(0,2.5,-7.78),.36,14),'rubber'))
add('door_window_switch_connector',U(sc).translate(tuple(S)),'connector',34,origin=S+(0,0,-3.05))
# ======================================================================= grease films
GT=.018;import random;random.seed(5)
def onrail(P):      # the rail is straight between its rings; the film follows the same rings
    P=np.asarray(P);e,u,w=P.T;k=A(KN);i=np.clip(np.searchsorted(k,w)-1,0,len(k)-2);t=((w-k[i])/(k[i+1]-k[i]))[:,None];return l2w(np.c_[e,u,k[i]])*(1-t)+l2w(np.c_[e,u,k[i+1]])*t
def smear(u0,u1,w0_,w1_,e0,e1,amp=.19):
    """film on the rail's own surface inside a wavy outline"""
    n=max(4,int((w1_-w0_)/1.9));W=[w0_,w0_+.3]+[w0_+.3+(w1_-w0_-.6)*k/(n-2) for k in range(1,n-2)]+[w1_-.3,w1_];m_=(u0+u1)/2      # blunt, wavy ends and edges
    ed=lambda u:[(m_+(u-m_)*(.5 if i in(0,n) else 1)+random.uniform(-amp,amp)*(i not in(0,n)),W[i]) for i in range(n+1)];l,r=ed(u0),ed(u1)[::-1]
    o_=C.spline([(0,*q) for q in l+r+l[:1]],2)[:-1,1:];g=(sheet(sec,TS+2*GT).extrude(w1_-w0_).translate((0,0,w0_))^plate([tuple(q) for q in o_],e0,e1))-sheet(sec,TS-.01).extrude(w1_-w0_+2).translate((0,0,w0_-1))
    ps_=[];
    for z_ in [k for k in KN if w0_+.05<k<w1_-.05]:q=g.split_by_plane((0,0,1),z_);ps_.append(q[1]);g=q[0]
    return U([q.warp_batch(onrail) for q in ps_+[g]])
gz=[]
for a,b in((-30,-14.5),(-46.6,-31.5)):gz+=[smear(1.18,1.82,a,b,ET,ET+.3),smear(-1.32,-.6,a,b,ET,ET+.3)]
gz.append(smear(-2.45,-1.75,-46.4,-14.2,E0,E0+.3,.12))      # under the cable
gz.append(bend(C.rev([(RG-.1,-.07),(rp-.16,-.235),(RG-.09+GT,0),(rp-.16,.235),(RG-.1,.07)],(CE,PU,w0),(1,0,0),32),step=9))      # groove of the pulley
gz.append(C.rev([(.83,5.44),(1.17,5.44),(1.17,5.45+GT),(.83,5.45+GT)],MO,(1,0,0),24))      # hub of the drum
gz+=[rod(o(DU,.25,4.835),o(DU,1.6,4.45),BR+.02,10),rod(o(DD,.25,4.01),o(DD,1.6,4.355),BR+.02,10)]
gz.append(C.pipe([pw(t) for t in tq[1:-1:2]],BR+.02,8,raw=True))
gg=add('door_grease',paint(U(gz),'m_grease'),'m_grease',origin=RO,tol=.002)
gc_=add('door_grease_carrier',paint(U([rod(pw((CE,CU,sm_+k*(EG0+.05))),pw((CE,CU,sm_+k*(EG1-.05))),.216,20) for k in(-1,1)]+[rod(pw((CE,CU,sm_-GAP)),pw((CE,CU,sm_+GAP)),BR+.03,10)]),'m_grease'),'m_grease',origin=pw((EP,0,-7.5)),tol=.002)
for k in(gg,gc_):k.hide_render=True;k['hidden']=1
# clearances of the moving parts, by moving them down along the travel
if os.environ.get('CLEAR'):
    with bpy.data.libraries.load(WORK+'/x_shell.blend') as(q,b):b.objects=[n for n in q.objects if n in('door_shell','door_weatherstrip')]
    with bpy.data.libraries.load(WORK+'/x_trim.blend') as(q,b2):b2.objects=[n for n in q.objects if not n.startswith(('door_trim','door_screen'))]
    mv=[n for n in KEEP if n in('door_glass','door_glass_pad_front','door_glass_pad_rear','door_glass_guide_bushing','door_glass_guide_bushing_bolt','door_regulator_carrier','door_regulator_cable_end_up','door_regulator_cable_end_down') or n.startswith('door_glass_bolt')];SO=lambda o:C.solid(o).translate(tuple(o.location))
    fx={n:SO(o) for n,o in KEEP.items() if n not in mv and 'grease' not in n and 'switch' not in n};fx.update({o.name:SO(o) for o in list(b.objects)+list(b2.objects)})
    def travel(g,ds):
        t=ds/G_R
        def f(P):x,y,z=np.asarray(P).T;a,c=x-CX,z-G_Z;return np.c_[CX+a*math.cos(t)-c*math.sin(t),y+SLOPE*ds,G_Z+a*math.sin(t)+c*math.cos(t)]
        return g.warp_batch(f)
    bb=lambda g:A(g.bounding_box())
    for ds in(0,-7,-14,-21,-28,-TRAVEL):
        for n in mv:
            g=travel(SO(KEEP[n]),ds);o_=[]
            for k,h_ in fx.items():
                A0,B0=bb(g),bb(h_)
                if (A0[:3]>B0[3:]+1).any() or (B0[:3]>A0[3:]+1).any():continue
                v=(g^h_).volume();gap=g.min_gap(h_,1.0) if v<1e-4 else -1
                if gap<.6:
                    e=bb(g^h_) if v>1e-4 else None;o_.append(k.replace('door_','')+(f' HIT {v:.3f} at {np.round((e[:3]+e[3:])/2,1)} {np.round(e[3:]-e[:3],2)}' if e is not None else f' {gap:.2f}'))
            print('TRAVEL',ds,n,'|',' ; '.join(o_))
save('mech')
# ======================================================================= joints
J=[];rd=lambda v:[round(float(k),3) for k in v]
def jt(id,a,b,ty,at_,d,size,src,bolts=None):
    j=dict(id='door.'+id,a=a,b=b,type=ty,at=rd(at_),dir=rd(d),size=size,src=src)
    if bolts is not None:j['bolts']=[rd(q) for q in bolts]
    J.append(j)
OUT=(1,0,0);DN=(0,0,-1);L_=lambda e,u,w:pw((e,u,w));rail_='door_regulator_rail';sl=dw((0,0,-9),(0,0,1))
at0=lambda k,o=0:hp(k)+A([PT,0,0])
jt('rail.upper',rail_,'door_shell','face',(R1+R2)/2+(PT,0,0),nx,[2.6,2.6],'manual 4096',[R1,R2])
jt('rail.lower',rail_,'door_shell','face',(L1+L2)/2+(0,0,PT),DN,[1.7,8],'manual 4096',[L1,L2])
for i,k in enumerate(('reg_upper_1','reg_upper_2','reg_lower_1','reg_lower_2')):
    jt(f'rail.nut{i+1}',f'door_regulator_nut_{i+1}',rail_,'thread',hp(k),HO[k]['dir'],SR*2,'manual 4096');jt(f'rail.nut{i+1}.seat',f'door_regulator_nut_{i+1}','door_shell','seat',hp(k),HO[k]['dir'],1.6,'manual 4096')
jt('carrier.slide','door_regulator_carrier',rail_,'slide',L_(E0,0,-7.5),sl,[5.4,8.4],'manual 4096')
jt('pulley','door_regulator_pulley',rail_,'pivot',L_(CE,PU,w0),dw((CE,PU,w0),(1,0,0)),1.0,'manual 4096, 677672901')
jt('guide.upper','door_regulator_upper_guide',rail_,'clip',pw(gA(1.95)),dw(gA(1.95),(1,0,0)),[1.0,.7],'manual 4096, 677672901')
jt('guide.lower','door_regulator_lower_guide',rail_,'clip',L_(EB,uc,WU),dw((EB,uc,WU),(1,0,0)),[2.1,1.3],'manual 4096, 677670345')
for i in(1,2,3):
    f=hp(f'motor_{i}');jt(f'motor.foot{i}','door_window_motor','door_shell','seat',f+(PT,0,0),nx,1.44,'manual 4096')
    jt(f'motor.nut{i}',f'door_motor_nut_{i}','door_window_motor','thread',f,nx,.6,'manual 4096');jt(f'motor.nut{i}.seat',f'door_motor_nut_{i}','door_shell','seat',f,nx,1.6,'manual 4096')
jt('drum','door_regulator_drum','door_window_motor','pivot',mw(3.35,0,0),OUT,1.3,'manual 4096, 677675155');jt('drum.cover','door_regulator_drum_cover','door_window_motor','clip',mw(5.93,0,0),OUT,6.3,'manual 4096, 677667251')
for n,D in(('up',DU),('down',DD)):
    jt(f'adjuster.{n}',f'door_regulator_adjuster_{n}','door_regulator_drum_cover','thread',o(D,Tb),v3(D),.86,'manual 4096, 677684007')
    jt(f'cable.{n}.cap',f'door_regulator_cable_{n}',f'door_regulator_adjuster_{n}','plug',o(D,Tc),-v3(D),.6,'manual 4096, 677684007')
    jt(f'cable.{n}.drum',f'door_regulator_cable_{n}','door_regulator_drum','hook',mw(*rp2(NU if n=='up' else ND,RC,5.0 if n=='up' else 3.95)),OUT,.36,'manual 4096, 677675155')
    jt(f'cable.{n}.carrier',f'door_regulator_cable_{n}','door_regulator_carrier','hook',L_(CE,CU,sm_+(.4 if n=='up' else -.4)),sl if n=='up' else -sl,.38,'manual 4096, 677679683')
jt('cable.up.pulley','door_regulator_cable_up','door_regulator_pulley','rest',L_(CE,PU,w0+RG),sl,.17,'manual 4096')
jt('cable.up.guide','door_regulator_cable_up','door_regulator_upper_guide','plug',pw(gA(1.95)),-dw(gA(1.95),(0,*td)),.5,'manual 4096');jt('cable.down.guide','door_regulator_cable_down','door_regulator_lower_guide','plug',L_(CE,SU,WU+.7),-sl,.5,'manual 4096')
jt('cable.down.stay','door_regulator_cable_down',rail_,'clip',L_(CE,SU,WC),sl,.6,'manual 3496')
ga=[gp(-.2,y,z) for y,z in EARS];jt('glass.carrier','door_glass','door_regulator_carrier','face',sum(ga)/3,-gd(152,-8),[12,8],'manual 4098, 3076',ga)
for i,(y,z) in enumerate(EARS):jt(f'glass.bolt{i+1}',f'door_glass_bolt_{i+1}','door_glass','thread',gp(-.2,y,z),-gd(y,z),.58,'manual 3076');jt(f'glass.bolt{i+1}.seat',f'door_glass_bolt_{i+1}','door_regulator_carrier','seat',gp(-.36,y,z),-gd(y,z),1.4,'manual 3076')
for n,q in zip(('front','rear'),PADS):jt('glass.pad.'+n,'door_glass_pad_'+n,'door_glass','press',gp(-.2,*q),-gd(*q),.8,'manual 4098')
jt('glass.bushing','door_glass_guide_bushing','door_glass','seat',BU[0],BU[1],1.8,'manual 4098');jt('glass.bushing.bolt','door_glass_guide_bushing_bolt','door_glass','thread',BU[0]-BU[1]*.6,BU[1],.54,'manual 4098, size estimate');jt('glass.bushing.bolt.seat','door_glass_guide_bushing_bolt','door_glass_guide_bushing','seat',SBU,BU[1],1.2,'estimate')
for n,s_ in(('up',1),('down',-1)):jt('cable.end.'+n,'door_regulator_cable_end_'+n,'door_regulator_carrier','hook',pw((CE,CU,sm_+s_*EG1)),dw((CE,CU,sm_),(0,0,s_)),.4,'manual 4096, 677679683');jt('cable.end.crimp.'+n,'door_regulator_cable_end_'+n,'door_regulator_cable_'+n,'press',pw((CE,CU,sm_+s_*EG0)),dw((CE,CU,sm_),(0,0,s_)),.17,'manual 4096, 677679683')
jt('glass.pad.guide','door_glass_guide_bushing','door_rear_guide','slide',gp(-1.0,*RPAD),sl,2.8,'manual 4098')
jt('glass.run','door_glass','door_front_guide_run','slide',fp(0,0,10),sl,.5,'manual 4098')
jt('frontguide.run','door_front_guide_run','door_front_guide','press',fp(0,-.55,-5),(0,-1,0),[1.2,73],'estimate')
jt('frontguide.foot','door_front_guide','door_shell','face',(XP,*FB[1:]),nx,[2,2.1],'manual 4098',[FB]);jt('frontguide.top','door_front_guide','door_shell','face',(gz_-1.21,*QC[1:]),OUT,1.2,'manual 4098',[QC])
jt('frontguide.bolt','door_front_guide_bolt','door_front_guide','thread',FB+(PT+.1,0,0),nx,.6,'manual 4098');jt('frontguide.bolt.seat','door_front_guide_bolt','door_shell','seat',FB,nx,1.6,'manual 4098')
jt('frontguide.screw','door_front_guide_screw','door_shell','thread',(gz_-1.21,*QC[1:]),nx,.36,'manual 4098');jt('frontguide.screw.seat','door_front_guide_screw','door_front_guide','seat',p_c,nx,1.0,'manual 4098')
jt('rearguide.upper','door_rear_guide','door_shell','face',RU_+(PT,0,0),nx,2.1,'manual 4098',[RU_]);jt('rearguide.lower','door_rear_guide','door_shell','face',RL_+(0,0,PT),DN,[2.2,2.6],'manual 4098',[RL_])
for n,k in(('upper',RU_),('lower',RL_)):
    d_=HO['rear_guide_'+n]['dir'];jt(f'rearguide.nut.{n}',f'door_rear_guide_nut_{n}','door_rear_guide','thread',k,d_,SR*2,'manual 4098');jt(f'rearguide.nut.{n}.seat',f'door_rear_guide_nut_{n}','door_shell','seat',k,d_,1.6,'manual 4098')
for n,q in zip(('front','rear'),PADS):
    k=hp('stopper_'+n);jt(f'stopper.{n}','door_glass_stopper_'+n,'door_shell','face',k+(PT,0,0),nx,3.0,'manual 4098, 3496',[k]);jt(f'stopper.{n}.bolt',f'door_glass_stopper_bolt_{n}','door_glass_stopper_'+n,'thread',k+(PT+.3,0,0),nx,.6,'manual 4098');jt(f'stopper.{n}.bolt.seat',f'door_glass_stopper_bolt_{n}','door_shell','seat',k,nx,1.6,'manual 4098')
    jt(f'stopper.{n}.pad','door_glass_pad_'+n,'door_glass_stopper_'+n,'rest',gp(-1.0,q[0],q[1])+(0,0,1.3),(0,0,1),1.0,'manual 3496')
jt('motor.connector','door_window_motor_connector','door_window_motor','plug',(cx,cy-2.57,cz),(0,1,0),[1.6,2.0],'manual 4096, 772477956')
jt('harness.connector','door_harness','door_window_motor_connector','plug',(cx,cy-4.42,cz),(0,1,0),.64,'estimate')
jt('harness.grommet','door_harness','door_grommet','plug',gx,(0,0,-1),1.0,'estimate');kc=[kk*A([0,1,1])+A([XP,0,0]) for kk in CLP];jt('harness.clips','door_harness','door_shell','face',sum(kc)/2,nx,[1.6,1.2],'estimate',kc)
jt('switch','door_window_switch','dash_console','clip',S,(0,0,-1),[6.4,6.0],'manual 4102, size estimate');jt('switch.connector','door_window_switch_connector','door_window_switch','plug',S+(0,0,-3.5),(0,0,1),[2.4,1.4],'manual 4102, shape estimate')
jt('grease.carrier','door_grease_carrier','door_regulator_carrier','film',pw((CE,CU,sm_)),(1,0,0),1,'manual 4096, 677693426')
jt('grease','door_grease',rail_,'film',RO,(1,0,0),1,'manual 4096, 677693426')
json.dump(J,open(ROOT+'/spec/x_mech.json','w'),indent=0)
ob={k for j in J for k in(j['a'],j['b'])};print('NO JOINT',[n for n in KEEP if n not in ob]);seen={'door_shell','dash_console'}
while True:
    m_=seen|{j['a'] for j in J if j['b'] in seen}|{j['b'] for j in J if j['a'] in seen}
    if m_==seen:break
    seen=m_
print('NOT TIED',[n for n in KEEP if n not in seen],len(J),'joints')
