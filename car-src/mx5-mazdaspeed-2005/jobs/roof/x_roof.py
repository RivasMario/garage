"""Soft top latches, latch caps, strikers on the outside's windshield frame, and the front bow of the top -> work/x_roof.blend, anchors.json, notes.json
Latch axes, cm, driver's side: s = rearward from the cap screw, v = inboard from the cap's middle, w = up from the latch's upper face.
The bow is a section (s, w) swept along one curve C(x); at x = LX the section axes are the latch axes."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg,json
from csg import M,m,union,cut,rod,hull,cs,paint,rev,prism
np.random.seed(1)
mat('latchblk',(46,46,48),.5,0,'cast',.28,uvs=1.0);mat('capblk',(66,65,67),.6,0,'cast',.45,uvs=1.3);mat('phos',(100,99,98),.4,.7,'cast',.15,uvs=1.0)
mat('topcloth',(48,49,53),.82,0,'weave',.8,uvs=.5);mat('seal',(38,38,40),.7,0,'rubber',.4,uvs=.3);mat('windshield',(150,175,170),.06,0,alpha=.22);mat('trimblk',(74,74,78),.6,0,'cast',.35,uvs=.35);mat('bowpaint',(60,60,63),.5,0,'cast',.15,uvs=.4);mat('frit',(10,10,11),.35)
UP=(0,0,1);S_=(1,0,0)
# ------------------------------------------------ place in the car
LX=45.0;PITCH=math.radians(24.2)   # underside of windshield_frame: flat, 24.2 degrees up to the rear
def Fr(x):
    t=np.array([1,2*8.74e-4*x,-2*2.667e-3*x]);t/=np.linalg.norm(t);s=np.array([0,math.cos(PITCH),math.sin(PITCH)]);s=s-t*(s@t);s/=np.linalg.norm(s);return t,s,np.cross(t,s)
def C(x):   # E = rear lower edge of the frame, measured; it lies at s = -1.75, w = .32
    t,s,w=Fr(x);return np.array([x,133.98+8.74e-4*x*x,42.74-2.667e-3*x*x])+1.75*s-.32*w
T_,SS,WW=Fr(LX);R=np.c_[SS,-T_,WW];C0=C(LX)
def car(p):return C0+R@np.array(p,float)
def tocar(g):return g.transform(np.c_[R,C0])
def sweep(pts,x0,x1,n=60):
    """section polygon (s,w) along the curve"""
    c=pts if isinstance(pts,m.CrossSection) else cs(pts);g=c.extrude(1,n)
    def f(q):
        o=np.empty_like(q)
        for z in np.unique(np.round(q[:,2],9)):
            i=np.abs(q[:,2]-z)<1e-8;x=x0+(x1-x0)*z;t,s,w=Fr(x);o[i]=C(x)+q[i,0:1]*s+q[i,1:2]*w
        return o
    g=g.warp_batch(f)
    if g.volume()<0:raise SystemExit('inside out')
    return g
# ------------------------------------------------ small tools in latch axes
def bx(s0,s1,v0,v1,w0,w1):return M.cube((s1-s0,v1-v0,w1-w0)).translate((s0,v0,w0))
def cy(s,v,w0,w1,r,n=32,r2=-1):return rod((s,v,w0),(s,v,w1),r,n,r2)
def ax(s,w,v0,v1,r,n=24):return rod((s,v0,w),(s,v1,w),r,n)
def rnd(c,r):return c.offset(-r,m.JoinType.Round,2,20).offset(r,m.JoinType.Round,2,20)
def grow(c,r):return c.offset(r,m.JoinType.Round,2,20)
def circ(s,v,r,n=48):return m.CrossSection.circle(r,n).translate((s,v))
def sq(s0,s1,v0,v1):return m.CrossSection.square((s1-s0,v1-v0)).translate((s0,v0))
def ex(c,w0,w1):return c.extrude(w1-w0).translate((0,0,w0))
def both(g):return union([g,g.mirror((0,1,0))])
def side(pts_or_c,v0,v1):
    """profile in (s,w) between two v"""
    c=pts_or_c if isinstance(pts_or_c,m.CrossSection) else cs(pts_or_c);g=c.extrude(v1-v0);return g.transform(np.array([[1,0,0,0],[0,0,-1,v1],[0,1,0,0]],float))
def dh(*cir):return m.CrossSection.batch_hull([m.CrossSection.circle(r,28).translate((s,w)) for s,w,r in cir])
def cross(p,d,r,dp):
    """phillips recess seen from outside, d points out of the head"""
    B=csg.basis(d);a=[]
    for k in(0,1):
        b=hull(M.cube((2*r,.36*r,.01),True).translate((0,0,.02)),M.cube((.7*r,.22*r,.01),True).translate((0,0,-dp)));a.append(b.rotate((0,0,90*k+20)))
    a.append(M.cylinder(dp*1.0,r*.18,r*.45,12).translate((0,0,-dp)));return union(a).transform(np.c_[B,np.array(p,float)])
def screw(p,d,hr,hh,r,L,flat=False,washer=0,pitch=.1):
    """phillips screw: p = under the head, d = towards the head's top"""
    p=np.array(p,float);d=np.array(d,float);n=36
    if flat:h=rev([(0,-.03),(r*.9,-.03),(r,0),(hr,hh*.75),(hr,hh*.92),(hr*.96,hh),(0,hh)],p,d,n)
    else:h=rev([(0,-.02),(hr*.96,0),(hr,hh*.12),(hr,hh*.35),(hr*.9,hh*.68),(hr*.68,hh*.92),(hr*.4,hh),(0,hh)],p,d,n)
    if washer:h=union([h,rev([(0,-.01),(washer*.97,0),(washer,.03),(washer*.97,.07),(0,.07)],p,d,n)])
    h=cut(h,[cross(p+d*hh,d,hr*.52,hh*.7)]);return union([h,csg.thread(p+d*.02,p-d*L,r,pitch,'phos',14)])
def coil(a,b,r,wire,turns,n=10,k=14):
    a=np.array(a,float);b=np.array(b,float);B=csg.basis(b-a);t=np.linspace(0,1,int(turns*k)+1);q=2*np.pi*turns*t
    return csg.pipe(a+(b-a)*t[:,None]+r*(np.cos(q)[:,None]*B[:,0]+np.sin(q)[:,None]*B[:,1]),wire,n,raw=True)
def eclip(s,v,w,r,th=.06):
    c=circ(0,0,r)-circ(0,0,r*.42);c=c-sq(-r*.27,r*.27,-2*r,0)-circ(r*.62,r*.35,r*.16,14)-circ(-r*.62,r*.35,r*.16,14);g=c.extrude(th)
    return g.transform(np.array([[1,0,0,s],[0,0,-1,v+th/2],[0,1,0,w]],float))
OBJ={}
ALONE=[n+k for n in('roof_cap','roof_striker') for k in('','_screw','_bolts')]+['roof_latch_'+k for k in('base','screws','handle','hook','nut','protector','lock','pins','spring')]   # shaded on their own: they come off and are looked at from the side that was covered
def put(name,g,mt,org,late=0,ang=36,tol=0):
    OBJ[name]=dict(g=g.simplify(tol) if tol else g,mt=mt,org=np.array(org,float),late=late,ang=ang)
# ------------------------------------------------ key points of the latch (s, w)
H=(2.0,-1.05);P=(2.5,-1.11);Q=(-2.93,-1.10);A=(-.85,-1.10);AXW=-1.10;HOLE=(2.9,0,1.97);SCR=[(.03,-2.4),(.5,3.26),(2.7,2.7)];STUD=[(1.19,-2.82),(1.85,3.32)];BP=(3.05,-.24);SG=(-.98,-.74);SA=(1.05,-.92);OPEN=125.0;PRESS=14.0;HOOK=62.0
# ------------------------------------------------ cap
def snout(o=0,s0=-1.2,top=.07,tip=0):
    """blunt snout, grown by o"""
    def sec(s,hw,b,t,r,q=None):
        q=max((q or r)+o,.03);r=max(r+o,.03);hw+=o;b-=o;t+=o;c=m.CrossSection.batch_hull([circ(k*(hw-r),b+r,r,24) for k in(-1,1)]+[circ(k*(hw-q),t-q,q,24) for k in(-1,1)]);g=c.extrude(.002);return g.transform(np.array([[0,0,1,s],[1,0,0,0],[0,1,0,0]],float))
    return hull(sec(s0,.65,-.93,top,.24,.05),sec(-1.72,.65,-.93,top,.24,.07),*[sec(-1.72-.55*u,.65-.24*(1-(1-u**1.8)**.62),-.93+.26*(1-(1-u**1.8)**.62),top-.21*(1-(1-u**1.7)**.62),.24-.08*u,.07+.09*u) for u in(.25,.45,.6,.72,.82,.9,.96)],sec(-2.27-o-tip,.42,-.68,top-.2,.16),sec(-2.3-o-tip,.38,-.64,top-.24,.14))
def stad(r,s0=-1.6):return m.CrossSection.batch_hull([circ(0,0,r),sq(s0,s0+.1,-r,r)])
def bev(c,w0,w1,b):return union([ex(c,w0,w1-b)]+[M.batch_hull([ex(grow(c,-b*(1-math.cos(a))),w1-b+b*math.sin(a)-.002,w1-b+b*math.sin(a)) for a in np.linspace(0,math.pi/2,6)])])
cap=union([snout(),bev(stad(.65,-1.25),-.15,.07,.05),ex(stad(.49,-1.35),-.23,-.1)])
cav=snout(-.17,-1.1,.07).translate((0,0,0));cap=cut(cap,[cav.translate((.0,0,-.0)),bx(-1.35,-1.1,-.48,.48,-.76,-.16),cy(0,0,-1,1,.2),cy(0,0,-.075,.3,.355,36)])
put('roof_cap',cap,'capblk',(0,0,0),late=1,ang=32)
put('roof_cap_screw',screw((0,0,-.075),UP,.33,.11,.165,.44,pitch=.075),'phos',(0,0,0),late=2)
# ------------------------------------------------ latch base
OUT=rnd(cs([(-1.17,-2.95),(-.45,-3.32),(3.5,-3.24),(4.6,-3.2),(5.55,-2.6),(6.22,-.85),(6.45,1.35),(6.05,2.6),(1.05,4.3),(-.1,4.34),(-1.02,3.4),(-1.17,1.6)]),.5)
rr=[(3.5,-3.24),(4.75,-3.0),(5.75,-2.15),(6.32,-.5),(6.45,1.2),(6.05,2.5),(4.9,3.15),(3.0,3.68)]
OUT=rnd(cs([(-1.17,-2.95),(-.45,-3.32),(1.5,-3.29)]+[tuple(q) for q in csg.spline([(*q,0) for q in rr],6)[:,:2]]+[(1.05,4.2),(.2,4.36),(-.45,4.12),(-.92,3.5),(-1.12,2.6),(-1.17,1.6)]),.5)
OP=OUT.to_polygons()[0];REAR=rnd(OUT^sq(1.25,9,-9,9),.25).to_polygons()[0]
f1=csg.f_prism(OP,.56,(0,0,-.56),UP,S_,.13);f2=csg.f_prism(REAR,.95,(0,0,-.95),UP,S_,.24)
base=csg.field([(f1,.2),(f2,.35)],(-1.5,-3.7,-1.2),(6.8,4.7,.2),.075,.006)
inn=grow(OUT,-.26);ring=circ(HOLE[0],0,2.24,64)
wing=rnd((inn^sq(2.0,9,1.0,9))-ring-circ(*SCR[2],.85)-sq(2,3.0,0,2.3),.12)
rearp=(inn^sq(3.7,9,-9,.85))-ring-cs([(4.4,-1.35),(9,-2.2),(9,-2.0),(4.4,-1.1)])
front=rnd((inn^sq(-9,1.95,1.62,9))-circ(*SCR[1],.8)-circ(*SCR[2],.9)-circ(*STUD[1],.42),.08)
fslots=[ex(rnd(sq(.72,1.28,1.15,1.42),.04),-.42,1),ex(rnd(cs([(-1.0,-1.82),(-.42,-1.52),(-.42,-1.70),(-.80,-1.92),(-.42,-2.13),(-.42,-2.30),(-1.0,-2.02)]),.03),-.42,1),
 ex((circ(*SCR[1],.92)-circ(*SCR[1],.78))^sq(-3,.35,2.4,9)^inn,-.4,1),ex(rnd(sq(1.25,1.75,1.75,2.15),.05),-.42,1),ex(cs([(1.5,3.75),(1.95,3.62),(2.6,3.5),(2.6,3.6),(1.95,3.74),(1.55,3.86)]),-.3,1)]
base=cut(base,[cy(HOLE[0],0,-3,1,HOLE[2],72),bx(1.0,3.0,-1.42,1.42,-3,1),ex(wing,-.74,1),ex(rearp,-.74,1),ex(front,-.24,1)]+fslots
 +[ex(stad(.69,-1.6),-.15,1),ex(stad(.53,-1.6),-.235,1),bx(-3,-1.17,-.76,.76,-3,1)]+[cy(s,v,-3,1,.34) for s,v in SCR]+[cy(s,v,-3,-.3,.6,40) for s,v in SCR]+[cy(s,v,-.6,-.45,.72,40,.62) for s,v in SCR[:2]]+[cy(*SCR[2],-1.2,-.82,.76,40,.62)])
hin=(-1.45,-1.95)
lug=union([side(m.CrossSection.batch_hull([dh((H[0],H[1],.40)),sq(1.45,2.5,-.5,-.3)]),1.45,1.95),bx(1.3,2.55,1.55,2.0,-.6,-.12)])
notch=ex(circ(HOLE[0],0,HOLE[2]-.0)^sq(0,9,-1.449,1.449),-3,1)
peg=union([hull(bx(-1.98,-1.9,-.3,.3,-.68,-.3),bx(-1.8,-1.1,-.4,.4,-.74,-.22),),hull(bx(-1.25,-.95,-.4,.4,-.74,-.25),bx(-.9,-.3,-.4,.4,-.5,-.3))])
rib=union([hull(bx(-1.1,-.85,1.42,1.6,-1.3,-1.2),bx(-1.1,-.55,1.42,1.6,-.5,-.45))])
post=union([ax(*SG,1.24,1.5,.07,16),ax(*SG,1.24,1.28,.1,16)])
studs=[union([rev([(0,-.2),(.3,-.2),(.3,.03),(.21,.05),(.21,.2),(.15,.22),(.15,.24),(0,.24)],(s,v,0),UP,24),csg.thread((s,v,.2),(s,v,.62),.17,.1,'latchblk',14),rev([(0,.6),(.12,.6),(.12,.7),(.08,.76),(0,.76)],(s,v,0),UP,16)]) for s,v in STUD]
wearing=[]
base=union([base^bx(-9,9,-9,9,-9,0),both(lug),peg,both(rib),post])
base=cut(base,[cy(0,0,-.9,0,.168),ax(*H,-1.96,1.96,.142),ax(*BP,-2.17,2.17,.112),ax(*BP,2.0,2.17,.112,16)])
base=union([base]+studs)
put('roof_latch_base',base,'latchblk',(0,0,0),late=3,ang=34,tol=.002)
# ------------------------------------------------ fixing screws, from below
put('roof_latch_screws',union([screw((s,v,-.3),(0,0,-1),.42,.27,.24,1.3,washer=.54) for s,v in SCR]),'phos',(*SCR[0],-.3),late=4)
# ------------------------------------------------ handle: tray, dome at the hinge end
def houtl(o=0):
    a=[(-2.25-(1.95-o)*math.sin(t),(1.95-o)*math.cos(t)) for t in np.linspace(math.pi,0,40)][::1]
    n=1.39-o;w_=1.95-o;r=[(.35,w_),(.62,w_-.03),(.85,(w_+n)/2+.02),(1.05,n+.04),(1.3,n),(3.3,n)];return a+r+[(s,-v) for s,v in r[::-1]]
def fh(q):
    a=csg.f_prism(houtl(),2.4,(0,0,-2.02),UP,S_,.42)(q);t=q[:,0]>H[0];b=np.where(t,np.hypot(np.maximum(q[:,0]-H[0],0),np.minimum(q[:,2]-H[1],0)+np.maximum(q[:,2]-H[1],0))-.97,-9);k=np.maximum(.12-np.abs(a-b),0)/.12;return np.maximum(a,b)+k*k*.12*.25
tray=csg.field([(fh,.1)],(-4.35,-2.15,-2.2),(3.2,2.15,.1),.07,.005)
keep=union([bx(-5,H[0],-3,3,-3,-1.05),bx(H[0]-.001,4,-3,3,-3,-.5),both(side(dh((H[0],H[1],.42),(P[0],P[1],.36)),1.1,1.5))])
inner=cs(houtl(.2));cavity=union([ex(inner^sq(-9,2.0,-9,9),-1.76,1),side(dh((H[0],H[1],.77)),-1.13,1.13),bx(2.0,2.6,-1.13,1.13,-1.05,1)])
tray=cut(tray^keep,[cavity])
pads=[bx(-3.7,-.4,-.95,.95,-1.8,-1.69),bx(-3.2,-1.9,-.62,.62,-1.8,-1.645),bx(.95,1.5,-1.0,1.0,-1.8,-1.66)]+[cy(-3.2,s*1.15,-1.8,-1.73,.14,20) for s in(-1,1)]+[cy(-.9,s*1.4,-1.8,-1.73,.14,20) for s in(-1,1)]
pk=[bx(-3.62,-3.3,-.35,.4,-1.9,-1.6+.3),bx(-2.75,-2.4,.3,.7,-1.86,-1.3),bx(-1.95,-1.6,-.75,.1,-1.86,-1.3),bx(-1.35,-.55,-.2,-.14,-1.8,-1.3),bx(-1.35,-.55,.6,.66,-1.8,-1.3),bx(-1.38,-1.32,-.2,.66,-1.8,-1.3)]
tray=cut(union([tray]+[p^ex(inner,-1.9,1) for p in pads]),pk+[ax(*H,-3,3,.142),both(ax(*P,1.0,1.36,.135)),bx(2.8,3.2,-.55,.55,-.97,-.6)])
tray=cut(tray,[both(ex(sq(-3.2,.2,1.62,1.68),-1.09,-1))]) if False else tray
put('roof_latch_handle',tray,'latchblk',(H[0],0,H[1]),late=6,ang=34,tol=.002)
# ------------------------------------------------ hook: two arms, bar, front block, rear bridge, threaded rod with its eye
prof=m.CrossSection.batch_hull([dh((Q[0],Q[1],.3)),dh((A[0],A[1],.33))])+m.CrossSection.batch_hull([dh((A[0],A[1],.33)),dh((1.0,AXW,.27))])
prof=rnd(prof-m.CrossSection.batch_hull([circ(.0,AXW,.1,20),circ(.6,AXW,.1,20)]),.02)
arm=side(prof,.98,1.13);arm=union([arm,ax(-2.35,-1.29,1.0,1.2,.1),ax(*SA,1.1,1.4,.07,14)])
washers=union([ax(*A,1.12,1.18,.3,28),eclip(A[0],1.19,A[1],.25,.04),ax(*A,1.1,1.22,.13)])
bar=union([ax(*Q,-1.16,1.16,.17,28),both(rev([(0,0),(.24,0),(.24,.04),(.2,.08),(0,.08)],(Q[0],1.12,Q[1]),(0,1,0),24)),ax(Q[0],Q[1],-.96,.96,.17,28)])
blk=cut(union([bx(-1.12,-.5,-.99,.99,-1.38,-.86)]),[bx(-1.3,-.98,-.55,.55,-1.5,-.7),bx(-.75,-.4,.52,.8,-1.5,-.7),bx(-.75,-.4,-.8,-.52,-1.5,-.7),rod((-1.5,0,AXW),(0,0,AXW),.172,20)])
brg=cut(bx(.86,1.1,-1.0,1.0,-1.34,-.86),[rod((0,0,AXW),(2,0,AXW),.21,24),both(bx(.7,1.2,.5,.8,-1.5,-1.2))])
eye=cut(union([ax(*P,-.7,.7,.215,28),hull(ax(*P,-.3,.3,.2,24),rod((1.95,0,AXW),(2.1,0,AXW),.2,24))]),[])
hook=union([both(arm),both(washers),bar,blk,brg,eye,ax(*P,-1.36,1.36,.13),csg.thread((-1.0,0,AXW),(1.9,0,AXW),.16,.09,'phos',16),rod((1.85,0,AXW),(2.1,0,AXW),.16,20)])
put('roof_latch_hook',hook,'phos',(P[0],0,P[1]),late=5)
nut_=union([rod((-.47,0,AXW),(-.34,0,AXW),.3,32),place_ if False else rod((-.35,0,AXW),(.6,0,AXW),.36,6),rod((.59,0,AXW),(.66,0,AXW),.36,6,.31),rod((.65,0,AXW),(.84,0,AXW),.27,32)])
# hexagon with two flats facing sideways: corners up and down
def hexx(s0,s1,r0,r1):
    f=lambda s,r:cs([(r*math.cos(math.pi/2+i*math.pi/3),r*math.sin(math.pi/2+i*math.pi/3)) for i in range(6)]).extrude(.002).transform(np.array([[0,0,1,s],[1,0,0,0],[0,1,0,AXW]],float));return hull(f(s0,r0),f(s1,r1))
nut_=cut(union([rod((-.47,0,AXW),(-.3,0,AXW),.28,32),hexx(-.36,-.31,.32,.36),hexx(-.31,.55,.36,.36),hexx(.55,.61,.36,.32),rod((.58,0,AXW),(.84,0,AXW),.26,32)]),[rod((-1,0,AXW),(2,0,AXW),.166,24)])
put('roof_latch_nut',nut_,'phos',(.12,0,AXW),late=5)
pc=[bx(-.44,.8,-.56,.56,-1.58,-1.5),both(bx(-.3,.55,.325,.42,-1.52,-.92)),both(hull(bx(-.2,.45,.30,.42,-.90,-.88),bx(-.2,.45,.325,.42,-.98,-.96))),hull(bx(.74,.82,-.56,.56,-1.58,-1.5),bx(.80,.85,-.5,.5,-1.42,-1.36))]+[both(bx(-.44+.36*i,-.36+.36*i,.42,.55,-1.52,-1.3)) for i in range(1,3)]+[both(bx(-.74,-.4,.54,.78,-1.58,-1.5)),both(bx(-.73,-.66,.55,.77,-1.52,-1.0))]
prot=cut(union(pc),[both(bx(.05,.2,.3,.6,-1.2,-.7))]);put('roof_latch_protector',prot,'latchblk',(.12,0,AXW),late=6)
# ------------------------------------------------ lock button, pins, springs
bs,bw=BP
lb=union([ax(bs,bw,-.78,.78,.17,32),side(m.CrossSection.batch_hull([dh((bs,bw-.02,.13)),dh((bs-.02,-.72,.09))]),-.5,.5),side(cs([(bs-.02,-.64),(bs-.12,-.64),(2.88,-.72),(2.855,-.84),(2.9,-.87),(bs+.04,-.80)]),-.48,.48),
 side(m.CrossSection.batch_hull([dh((bs+.05,bw-.05,.11)),dh((3.95,-.52,.09))]),-.78,.78),ex(rnd(sq(3.85,4.55,-.78,.78),.2),-.66,-.48),hull(ex(sq(3.85,3.95,-.7,.7),-.62,-.45),side(dh((bs+.05,bw-.05,.1)),-.7,.7))]+[ax(4.0+.13*i,-.66,-.55,.55,.045,10) for i in range(4)])
lb=cut(lb,[ax(bs,bw,-2,2,.115)]);put('roof_latch_lock',lb,'latchblk',(bs,0,bw),late=6)
pins=union([both(union([ax(*H,1.14,1.96,.138),rev([(0,0),(.1,0),(.06,.05),(0,.05)],(H[0],1.955,H[1]),(0,1,0),16)])),ax(bs,bw,-2.14,2.14,.108),eclip(bs,-.95,bw,.2)])
put('roof_latch_pins',pins,'phos',(H[0],0,H[1]),late=5)
def loop(s,v,w,r,wire):t=np.linspace(0,2*math.pi*.93,18);return csg.pipe(np.c_[s+r*np.cos(t),np.full(18,v),w+r*np.sin(t)],wire,8,raw=True)
a_=np.array((SG[0],1.34,SG[1]));b_=np.array((SA[0],1.30,SA[1]));dd=(b_-a_)/np.linalg.norm(b_-a_)
spr=union([coil(a_+dd*.17,b_-dd*.17,.095,.025,22,8,12),loop(a_[0],a_[1],a_[2],.1,.026),loop(b_[0],b_[1],b_[2],.1,.026),rod(a_+dd*.08,a_+dd*.2+np.array((0,.06,0)),.025,8),rod(b_-dd*.08,b_-dd*.2+np.array((0,.06,0)),.025,8),
 coil((bs,.82,bw),(bs,1.12,bw),.15,.027,4.5,8,16),rod((bs,.85,bw-.15),(bs+.62,.85,bw-.22),.027,8),rod((bs+.6,.87,bw-.22),(bs+.6,.6,bw-.24),.027,8)])
put('roof_latch_spring',spr,'steel',tuple(a_),late=5)
# ------------------------------------------------ striker
pl=rnd(cs([(-1.5,-1.3),(-1.5,1.3),(-1.9,2.1),(-2.7,2.5),(-3.7,2.45),(-3.85,2.1),(-3.6,1.1),(-3.0,.95),(-3.0,-.95),(-3.6,-1.1),(-3.85,-2.1),(-3.7,-2.45),(-2.7,-2.5),(-1.9,-2.1)]),.14)
cup=hull(ex(rnd(sq(-2.74,-1.5,-.9,.9),.1),-.3,.2),ex(rnd(sq(-2.74,-1.5,-.9,.9),.1),-1.0,-.9),ex(rnd(sq(-2.68,-1.56,-.72,.72),.1),-1.2,-1.1))
lip=hull(bx(-2.95,-2.88,-.7,.7,-1.36,-1.29),bx(-2.7,-2.5,-.75,.75,-1.36,-1.29),bx(-2.7,-2.5,-.75,.75,-1.1,-1.0))
flare=hull(snout(.06,-1.5),snout(.14,-1.44).translate((.0,0,0))^bx(-1.5,-1.3,-2,2,-2,.121)) 
stk=union([ex(pl,.12,.32),cup,lip,both(hull(bx(-2.6,-1.8,.85,.9,-.6,.15),bx(-2.6,-1.8,1.2,1.24,.1,.15)))])
stk=cut(stk,[snout(.06,-1.3)^bx(-5,0,-2,2,-2,.121)]+[cy(-3.05 if False else -3.3,s*1.75,-1,1,.27) for s in(-1,1)]+[ax(Q[0],Q[1],-.97,.97,.17)])
put('roof_striker',stk,'phos',(-2.1,0,.32),late=1)
put('roof_striker_bolts',union([screw((-3.3,s*1.75,.12),(0,0,-1),.43,.27,.25,1.0) for s in(-1,1)]),'phos',(-3.3,1.75,.12),late=2)
# ------------------------------------------------ car parts: swept sections
def two(f):
    """latch side geometry for both sides, in car axes"""
    g=tocar(f);return [g,g.mirror((1,0,0))]
BX=54.5
bow=sweep(cs([(-.58,.02),(6.7,.02),(7.4,.5),(7.6,3.6),(-.58,3.6)]),-BX,BX,100)
# trimmed under the soft top's inner side, 1 mm of air for the lining
sk=np.load(WORK+'/skin.npz');zz=sk['Z'].copy();ys_=sk['ys'];xs_=sk['xs'];lo=zz.copy()
for k in range(1,3):lo[:,k:]=np.minimum(lo[:,k:],zz[:,:-k]);lo[:,:-k]=np.minimum(lo[:,:-k],zz[:,k:])
for i in range(len(xs_)):   # in front of the lip: as high as the lip's lower edge
    f=np.nonzero(lo[i]<90)[0]
    if not len(f):continue
    lo[i,:f[0]]=lo[i,f[0]];h=lo[i]>90;lo[i,h]=lo[i,f[-1]]
def sky(q):
    o=q.copy();ax_=np.abs(q[:,0]);i=np.clip(ax_,0,61.999);i0=i.astype(int);f=i-i0;j=np.clip((q[:,1]-ys_[0])/.2,0,len(ys_)-1.001);j0=j.astype(int);g=j-j0
    z=(1-f)*((1-g)*lo[i0,j0]+g*lo[i0,j0+1])+f*((1-g)*lo[i0+1,j0]+g*lo[i0+1,j0+1])-GAPT;b=q[:,2]<.5;o[b,2]=z[b];return o
GAPT=.1
nx,ny=114,64;X_,Y_=np.linspace(-57,57,nx+1),np.linspace(133,149,ny+1);vs=[];
for z in(0,60):vs+=[(x,y,z) for x in X_ for y in Y_]
vs=np.array(vs,float);N=(nx+1)*(ny+1);I=lambda a,b:a*(ny+1)+b;tr=[]
for a in range(nx):
    for b in range(ny):p,q_,r_,s_=I(a,b),I(a+1,b),I(a+1,b+1),I(a,b+1);tr+=[(p,r_,q_),(p,s_,r_),(N+p,N+q_,N+r_),(N+p,N+r_,N+s_)]
for a in range(nx):
    for b,k in((0,1),(ny,-1)):p,q_=I(a,b),I(a+1,b);f=[(p,q_,N+q_),(p,N+q_,N+p)];tr+=f if k>0 else [t[::-1] for t in f]
for b in range(ny):
    for a,k in((0,-1),(nx,1)):p,q_=I(a,b),I(a,b+1);f=[(p,q_,N+q_),(p,N+q_,N+p)];tr+=f if k>0 else [t[::-1] for t in f]
vs=sky(vs);above=M(m.Mesh(np.array(vs,'f'),np.array(tr,'u4')));print('SKY',above.status(),above.volume()>0)
bow=cut(bow,[above])
# and kept 2.5 mm behind the windshield frame
Yr=sk['Yr'];zs_=sk['zs'];hi=Yr.copy()
for k in range(1,3):hi[:,k:]=np.maximum(hi[:,k:],Yr[:,:-k]);hi[:,:-k]=np.maximum(hi[:,:-k],Yr[:,k:])
X2,Z2=np.linspace(-57,57,nx+1),np.linspace(33,46.9,ny+1);wv=[]
for y in(120,1):
    for x in X2:
        for z in Z2:
            i=int(round(min(abs(x),61)));j=(z-zs_[0])/.2;j0=int(j);wv.append((x,120. if y==120 else max(121,(1-j+j0)*hi[i,j0]+(j-j0)*hi[i,min(j0+1,len(zs_)-1)]+.25),z))
wall=M(m.Mesh(np.array(wv,'f'),np.array([t[::-1] for t in tr],'u4')));print('WALL',wall.status(),wall.volume()>0)
bow=max(cut(bow,[wall]).decompose(),key=lambda g:g.volume())
bow=union([bow]+two(ex(rnd(grow(OUT,.12)^sq(-.56,6.6,-9,9),.1),0,.3)))
bc=[ex(grow(OUT,.3),-.6,0),ex(stad(.75,-1.4),-.1,.15)]+[cy(s,v,-.2,1.35,.243,20) for s,v in SCR]+[cy(s,v,-.2,.9,.25,20) for s,v in STUD]+[cy(s,v,-.01,.05,.36,24) for s,v in SCR+STUD]
bow=cut(bow,sum([two(b) for b in bc],[])+[wall]);bow=max(bow.decompose(),key=lambda g:g.volume());put('roof_bow',bow,'bowpaint',None,ang=20,tol=.002)
# ------------------------------------------------ write
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
col=bpy.context.scene.collection;out=[];LOCAL={}
SINGLE=('roof_bow','windshield_frame','soft_top')
for n,d in OBJ.items():
    g=d['g']
    if n not in SINGLE:LOCAL[n]=g;g=tocar(g);org=car(d['org'])
    else:org=(0,*C(0)[1:])
    d['world']=g;o=csg.make(n,g,d['mt'],col,MATS,d['ang'])
    if n=='roof_latch_base':   # the machined-flat upper face ends in a crisp line
        me=o.data;up=V(WW.tolist());fl=[p.normal.dot(up)>.9995 for p in me.polygons];e2={}
        for p in me.polygons:
            for k in p.edge_keys:e2.setdefault(k,[]).append(p.index)
        for e in me.edges:
            f=e2.get(e.key,[])
            if len(f)==2 and fl[f[0]]!=fl[f[1]]:e.use_edge_sharp=True
    org=V([float(q) for q in org]);o.data.transform(Matrix.Translation(-org));o.location=org;o['late']=d['late'];o['sys']='roof';o['alone']=int(n in ALONE);out.append(o)
    if n not in SINGLE:
        r=bpy.data.objects.new(n+'_r',o.data);r.location=(-org.x,org.y,org.z);r.scale=(-1,1,1);r['late']=d['late'];r['sys']='roof';col.objects.link(r);out.append(r)
bpy.context.view_layer.update();bpy.data.libraries.write(WORK+'/x_roof.blend',set(out),fake_user=True)
for o in out:
    if not o.name.endswith('_r'):print('PART',o.name,len(o.data.polygons),'pieces',len(OBJ[o.name]['g'].decompose()))
print('SAVED',len(out),'objects',sum(len(o.data.polygons) for o in out if not o.name.endswith('_r')),'triangles')
def vec(a):return [round(float(x),4) for x in a]
def app(p):return [round(float(p[0])/10,4),round(float(p[2])/10,4),round(-float(p[1])/10,4)]
def appd(p):return [round(float(p[0]),4),round(float(p[2]),4),round(-float(p[1]),4)]
json.dump(dict(origin=vec(C0),s=vec(SS),v=vec(-T_),w=vec(WW)),open(WORK+'/frame.json','w'))
def popen_(d):
    a=math.radians(d);x=P[0]-H[0];z=P[1]-H[1];return (H[0]+math.cos(a)*x-math.sin(a)*z,0,H[1]+math.sin(a)*x+math.cos(a)*z)
OUTB=T_    # hinge direction: right-hand turn about it swings the handle forward, down, rearward
hm=car(popen_(OPEN))-car((P[0],0,P[1]))
sa=math.degrees(math.atan2(0,1))
poses=[dict(what='lock button pressed in: first',parts=['roof_latch_lock'],pivot=vec(car((BP[0],0,BP[1]))),axis=vec(OUTB),deg=PRESS,move=[0,0,0]),
 dict(what='main handle swings down and back',parts=['roof_latch_handle'],pivot=vec(car((H[0],0,H[1]))),axis=vec(OUTB),deg=OPEN,move=[0,0,0]),
 dict(what='hook, nut and protector follow the handle, off the striker',parts=['roof_latch_hook','roof_latch_nut','roof_latch_protector'],pivot=vec(car((P[0],0,P[1]))),axis=vec(OUTB),deg=HOOK,move=vec(hm))]
ro=lambda p:np.array(popen_(OPEN))[[0,2]]+np.array([[math.cos(math.radians(HOOK)),-math.sin(math.radians(HOOK))],[math.sin(math.radians(HOOK)),math.cos(math.radians(HOOK))]])@(np.array(p)-np.array(P))
u0=np.array(SA)-SG;u1=ro(SA)-SG;sd=(math.degrees(math.atan2(u1[1],u1[0])-math.atan2(u0[1],u0[0])));sd=(sd+180)%360-180
print('SPRING length closed',np.linalg.norm(u0).round(3),'open',np.linalg.norm(u1).round(3),'turn',round(sd,1))
poses.append(dict(what='hook spring follows the hook',parts=['roof_latch_spring'],pivot=vec(car((SG[0],1.34,SG[1]))),axis=vec(OUTB),deg=round(sd,1),move=[0,0,0]))
# joints. at/dir given in latch axes, written in car axes
JT={}
def J(i,a,b,ty,at,d,size,src,**k):JT[i]=dict(a=a,b=b,type=ty,on='',at=vec(car(at)),dir=vec(R@np.array(d,float)),size=size,src=src,**k)
L_='roof_latch_'
J('roof.bow.latch','roof_bow',L_+'base','face',(2.6,0,0),(0,0,-1),[7.6,7.5],'manual, size estimate from photo',bolts=[vec(R@np.array((s-2.6,v,0))) for s,v in SCR],bolt=.5,open=False)
for k,(s,v) in enumerate(SCR):J(f'roof.latch.screw.{k+1}',L_+'base',L_+'screws','thread',(s,v,-.3),(0,0,-1),.5,'photo',through='roof_bow')
for k,(s,v) in enumerate(STUD):J(f'roof.bow.stud.{k+1}','roof_bow',L_+'base','bore',(s,v,0),(0,0,-1),.5,'photo')
J('roof.cap.seat',L_+'base','roof_cap','face',(0,0,-.15),(0,0,1),[1.3,1.3],'photo',open=False)
J('roof.cap.peg',L_+'base','roof_cap','bore',(-1.6,0,-.48),(-1,0,0),1.0,'photo')
J('roof.cap.screw','roof_cap','roof_cap_screw','thread',(0,0,-.075),(0,0,1),.33,'photo',through=L_+'base')
J('roof.cap.striker','roof_striker','roof_cap','bore',(-1.5,0,-.43),(1,0,0),[1.3,1.0],'estimate',gap=.05)
J('roof.striker.seat','windshield_frame','roof_striker','face',(-2.7,0,.32),(0,0,-1),[2.3,5.0],'manual, size estimate',open=False)
for k,q in enumerate((-1.75,1.75)):J(f'roof.striker.bolt.{k+1}','roof_striker','roof_striker_bolts','thread',(-3.3,q,.12),(0,0,-1),.5,'estimate (manual draws one per striker)',through='windshield_frame')
J('roof.hook.bar','roof_striker',L_+'hook','rest',(Q[0]+.17,0,Q[1]),(-1,0,0),1.9,'manual, place estimate')
for k,q in enumerate((-1.45,1.45)):J(f'roof.handle.hinge.{k+1}',L_+'base',L_+'pins','bore',(H[0],q*1.1,H[1]),(0,1,0),.28,'photo, place estimate')
for k,q in enumerate((-1.25,1.25)):J(f'roof.handle.pin.{k+1}',L_+'pins',L_+'handle','bore',(H[0],q,H[1]),(0,1,0),.28,'photo, place estimate')
for k,q in enumerate((-1.25,1.25)):J(f'roof.handle.link.{k+1}',L_+'handle',L_+'hook','bore',(P[0],q,P[1]),(0,1,0),.27,'photo, place estimate')
J('roof.hook.nut',L_+'hook',L_+'nut','thread',(.15,0,AXW),(1,0,0),.33,'manual')
J('roof.nut.protector',L_+'nut',L_+'protector','rest',(.12,0,AXW),(0,0,-1),[.9,.8],'manual, shape estimate')
J('roof.hook.protector',L_+'hook',L_+'protector','rest',(-.6,0,-1.45),(0,0,-1),[.6,1.6],'manual, shape estimate')
J('roof.lock.pin',L_+'pins',L_+'lock','bore',(bs,0,bw),(0,1,0),.23,'photo, place estimate')
for k,q in enumerate((-2.05,2.05)):J(f'roof.lock.pinhole.{k+1}',L_+'base',L_+'pins','bore',(bs,q,bw),(0,1,0),.23,'photo, place estimate')
J('roof.lock.catch',L_+'handle',L_+'lock','rest',(2.88,0,-.8),(1,0,0),1.0,'estimate',gap=.08)
J('roof.lock.spring',L_+'pins',L_+'spring','clamp',(bs,.97,bw),(0,1,0),.35,'estimate')
J('roof.lock.springleg',L_+'lock',L_+'spring','rest',(bs+.6,.7,-.47),(0,0,1),.3,'estimate')
J('roof.hook.spring.front',L_+'base',L_+'spring','clamp',(SG[0],1.34,SG[1]),(0,1,0),.3,'photo, place estimate')
J('roof.hook.spring.rear',L_+'hook',L_+'spring','clamp',(SA[0],1.30,SA[1]),(0,1,0),.3,'photo, place estimate')
def Jx(i,a,b,ty,sw,d,size,src,**k):
    t0,s0_,w0_=Fr(0);JT[i]=dict(a=a,b=b,type=ty,on='',at=vec(C(0)+s0_*sw[0]+w0_*sw[1]),dir=vec(s0_*d[0]+w0_*d[1]),size=size,src=src,**k)
t0,s0_,w0_=Fr(0);yb=C(0)[1]+2.;jb=np.interp(yb,ys_,lo[0]);JT['roof.bow.top']=dict(a='roof_bow',b='soft_top',type='face',on='',at=vec((0,yb,jb-.05)),dir=[0,-.14,.99],size=[100,4],src='estimate: the outside has no front bow',open=False,gap=.25)
ALLJ=dict(JT)
for i,j in list(JT.items()):
    if j['a'] in SINGLE and j['b'] in SINGLE:continue
    f=lambda v:[-v[0],v[1],v[2]];k=dict(j);k['a'],k['b']=[n if n in SINGLE else n+'_r' for n in(j['a'],j['b'])];k['at'],k['dir']=f(j['at']),f(j['dir'])
    if 'bolts' in j:k['bolts']=[f(b) for b in j['bolts']]
    if 'through' in j:k['through']=j['through'] if j['through'] in SINGLE else j['through']+'_r'
    ALLJ[i+'_r']=k
json.dump(ALLJ,open(ROOT+'/anchors.json','w'),indent=1)
def aposes(l):return [dict(what=p['what'],parts=p['parts'],pivot=app(p['pivot']),axis=appd(p['axis']),deg=p['deg'],move=app(p['move'])) for p in l]
dn=R@np.array((0,0,-1.));off=lambda parts,d,why:dict(parts=parts,dir=vec(d),dir_app=appd(d),how=why)
json.dump(dict(units='cm, car axes: x driver side, y rearward, z up. *_app = app units (x, z, -y)/10. Driver side; passenger side is the mirror image (x -> -x, turning angles change sign with the mirrored axis)',
 handle=dict(hinge=vec(car((H[0],0,H[1]))),axis=vec(OUTB),open_deg=OPEN,hinge_app=app(car((H[0],0,H[1]))),axis_app=appd(OUTB),src='estimate, swing as in the photos'),
 latch_axes=dict(origin=vec(C0),rearward=vec(SS),inboard=vec(-T_),up=vec(WW),note='origin = cap screw on the upper face of the latch'),
 nut_axis=dict(at=vec(car((.12,0,AXW))),dir=vec(SS)),
 comes_off=[off(['roof_latch_screws'],dn,'unscrew downward; all three heads are clear of the closed handle'),
  off(['roof_latch_base','roof_latch_handle','roof_latch_hook','roof_latch_nut','roof_latch_protector','roof_latch_lock','roof_latch_pins','roof_latch_spring','roof_cap','roof_cap_screw'],dn,'whole latch straight down off the bow. First release the hook and lift the front of the top: closed, the cap sits in the striker cup and can not drop'),
  off(['roof_cap_screw'],WW,'cap screw comes out of the upper face, only with the latch off the bow'),
  off(['roof_cap'],-SS+WW*.25,'cap slides forward off the peg'),
  off(['roof_latch_protector'],dn,'clip pulls down off the nut, handle open'),
  off(['roof_striker_bolts'],dn,'unscrew downward'),off(['roof_striker'],dn,'down off the header')],
 open_pose=poses,open_pose_app=aposes(poses)),open(WORK+'/notes.json','w'),indent=1)
if __name__=='__main__' :
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'x_roof_check.py')).read())
