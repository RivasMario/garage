"""Fuel tank, pump cover, filler pipe with cap, high-pressure filter and the hoses between them (manual 205415772, 450798477, 450799994, 450811770; photo of an NB tank taken out)."""
from ch import *
import json,manifold3d as m
c=csg;T=hp.TANK;A_=lambda *p:np.array(p,float)
mat('tank_blk',(27,28,30),.42,.15,'cast',.12,uvs=.12,coat=.25);mat('tank_foam',(44,44,45),.88,0,'rubber',.5,uvs=.3);mat('tank_filt',(196,192,178),.36,.8,'cast',.06,uvs=.3);mat('tank_plast',(222,220,208),.45,0,'rubber',.12,uvs=.3)
mat('tank_yz',(186,174,136),.38,.8,'cast',.12,uvs=.4);mat('tank_pipe',(52,53,55),.4,.5,'cast',.12,uvs=.25)
FZ=T['flange_z'];XW=T['x'][1];Y0=T['y'][0];TOP=T['top'];px,py=T['pump'];REC=TOP-2.65;SEAT=REC+.04      # REC: lower level of the top round the pump; SEAT: flat ring the cover lies on
FT=.4;XS=XW-1.9;YF=Y0+1.3;YR=T['y'][1]-1.6;XR=33.0;YN=T['step_y']+2.5      # shell at the seam: half width, front, rear, half width beside the rear body rails, start of that narrowing
def fillet(pts,seg=8):
    """outline (x, y, corner radius)"""
    o=[];K=len(pts)
    for i in range(K):
        p=A_(*pts[i][:2]);a=A_(*pts[i-1][:2])-p;b=A_(*pts[(i+1)%K][:2])-p;a/=np.linalg.norm(a);b/=np.linalg.norm(b);r=pts[i][2]
        h=math.acos(np.clip(a@b,-1,1))/2;C=p+(a+b)/np.linalg.norm(a+b)*r/math.sin(h);u=p+a*r/math.tan(h)-C;v=p+b*r/math.tan(h)-C;w=math.atan2(u[0]*v[1]-u[1]*v[0],u@v)
        for t in np.linspace(0,w,seg):o.append(tuple(C+A_(u[0]*math.cos(t)-u[1]*math.sin(t),u[0]*math.sin(t)+u[1]*math.cos(t))))
    return o
RF,RB=10.,9.
PLAN=fillet([(-XS,YF,RF),(XS,YF,RF),(XS,YN,3.2),(XR,YN,2.6),(XR,YR,RB),(-XR,YR,RB),(-XR,YN,2.6),(-XS,YN,3.2)])
DEEP=fillet([(-XS,YF,RF),(XS,YF,RF),(XS,T['step_y'],4),(-XS,T['step_y'],4)])
def pan(P,z0,z1,rd,draft=0,zr=FZ):
    P=np.array(P)
    def f(q):
        n=int(np.argmax(q[:,1]!=q[0,1]));a=np.repeat(poly2_(q[::n,:2],P),n)+draft*np.abs(q[:,2]-zr)+rd;b=np.abs(q[:,2]-(z0+z1)/2)-(z1-z0)/2+rd
        return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-rd
    return f
poly2_=c.poly2
rr=lambda x0,x1,y0,y1,r:fillet([(x0,y0,r),(x1,y0,r),(x1,y1,r),(x0,y1,r)],6)
# the lower level of the top: round the pump cover, open to the front and to the driver's side (the winding step in the manual drawing)
cs2=c.cs;R=m.CrossSection.circle(10.2,40).translate((px,py))+cs2([(px-10.2,180),(px+4,180),(px+4,py),(px-10.2,py)])+cs2([(px,180),(60,180),(60,py+7.6),(px,py+9.4)])
R=R.offset(-2.2,m.JoinType.Round,2,40).offset(4.4,m.JoinType.Round,2,40).offset(-2.2,m.JoinType.Round,2,40).simplify(.03);RECP=np.array(max(R.to_polygons(),key=len))
bead=lambda ps,r,axis,fl:c.f_scroll(ps,r,axis,fl)
bot=T['bottom_front'];br=T['bottom_rear']
items=[(pan(PLAN,FZ-2.5,TOP,2.6,.075),0),(pan(PLAN,br,FZ+2.5,2.0,.09),.8),(pan(DEEP,bot,FZ+2.0,2.8,.10),3.2),(pan(rr(-33,33,YF+3.2,T['step_y']-1.2,4),bot-1.7,bot+3,1.6,.25,bot),2.4),
  (pan(RECP,REC,TOP+9,.3),-1.9)]
items+=[(pan(rr(-34.5,-24.5,219.0,226.6,2.2),TOP-.55,TOP+4,.3),-.9),(pan(rr(-12,18,227.2,228.6,.65),TOP-.4,TOP+4,.1),-.5)]          # pressed fields on top
for x in(-32,-25.5,25.5,32):items.append((bead([(x,208.6,bot),(x,214.8,bot)],1.0,(0,0,1),.62),.8))                                  # stiffening beads, bottom
for x in(-12,0,12):items.append((bead([(x,209.8,bot-1.7),(x,214.6,bot-1.7)],1.0,(0,0,1),.62),.8))
for x in(-22,-11,0,11,22):items.append((bead([(x,221.6,br),(x,227.0,br)],.85,(0,0,1),.62),.7))
for x in(-20,20):items.append((bead([(x-10,YF+.45,FZ-5.0),(x+10,YF+.45,FZ-5.0)],.85,(0,1,0),.5),.7))
lo,hi=(-XW-.6,YF-.9,bot-3.0),(XW+.6,YR+.9,TOP+.9)
def even(g,n):
    """fewer triangles of an even shape (no slivers that would be split again)"""
    # flat areas are bent a little while thinning out, so that they keep evenly sized triangles, then bent back
    def bend(p,s,a=.012):
        p=np.array(p,float);p-=(0,217,-27)
        for i in((2,1,0) if s>0 else(0,1,2)):j,k=(i+1)%3,(i+2)%3;p[:,i]+=s*a*(p[:,j]**2+p[:,k]**2)*(.35 if i==0 else 1)
        return p+(0,217,-27)
    r=g.refine_to_length(.9).to_mesh64();me=bpy.data.meshes.new('q');me.from_pydata(bend(np.array(r.vert_properties)[:,:3],1).tolist(),[],np.array(r.tri_verts).tolist());o=bpy.data.objects.new('q',me);bpy.context.scene.collection.objects.link(o)
    k=o.modifiers.new('d','DECIMATE');k.ratio=n/len(me.polygons);app(o);v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);o.data.vertices.foreach_set('co',bend(v.reshape(-1,3),-1).ravel());r=c.solid(o);bpy.data.objects.remove(o);return r
body=even(c.field(items,lo,hi,.42,.003),5000);infl=even(c.field(items[:5],lo,hi,.5,.003,-.24),2200)
print('volume',round(body.volume()/1000,1),'litres')
# ---------------- seam flange with its six tabs; flange bolts go up into the floor
RC_=lambda R0,x,y,k:(x+k[0]*(R0+2.15)*.7071,y+k[1]*(R0+2.15)*.7071)
def lb(p,d,r):
    """light flange bolt head on p facing d"""
    p=A_(*p);d=A_(*d);q=lambda h:p+d*h;return c.paint(c.union([c.rod(q(-.03*r),q(.2*r),r*1.34,14,r*1.24),c.rod(q(.1*r),q(1.05*r),r,6),c.rod(q(1.05*r),q(1.2*r),r,6,r*.82)]),'zinc')
BOLTS=[RC_(RF+.35,s*(XS-RF),YF+RF,(s,-1)) for s in(-1,1)]+[(s*(XS+3.6),YN-5.0) for s in(-1,1)]+[RC_(RB+.3,s*(XR-RB),YR-RB,(s,1)) for s in(-1,1)]
def tabs(off,rt):
    F=cs2(PLAN).offset(off,m.JoinType.Round,2,60)
    for i,(x,y) in enumerate(BOLTS):
        q=m.CrossSection.circle(rt,18).translate((x,y));s=1 if x>0 else -1
        if i in(2,3):q=m.CrossSection.batch_hull([q,cs2([(s*(XS+off-.5),y-3.2),(s*(XS+off-.5),y+3.0),(s*(XS-2),y)])])
        else:C=A_(s*(XS-RF),YF+RF) if i<2 else A_(s*(XR-RB),YR-RB);d=A_(x,y)-C;d/=np.linalg.norm(d);n=A_(-d[1],d[0]);b=C+d*((RF if i<2 else RB)-.3);q=m.CrossSection.batch_hull([q,cs2([tuple(b+n*3.4),tuple(b-n*3.4),tuple(b-d*2)])])
        F=F+q
    return F.offset(-.8,m.JoinType.Round,2,40).offset(.8,m.JoinType.Round,2,40).offset(.8,m.JoinType.Round,2,40).offset(-.8,m.JoinType.Round,2,40).simplify(.07)
up_,dn=tabs(1.85,1.55),tabs(1.68,1.4)
fl=c.union([up_.extrude(.19).translate((0,0,FZ-.19)),dn.extrude(.22).translate((0,0,FZ-FT))])
bol=[c.Z(FZ-1,FZ+1,x,y,.45,16) for x,y in BOLTS]
fl=c.cut(fl,bol)
# ---------------- foam strips stuck on the upper shell against rattling (manual drawing and photo)
bx=lambda x0,x1,y0,y1,z0,z1:M_.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
M_=c.M;foam=[bx(-50,50,190,210.0,-24.6,-22.1)+bx(-50,-30,190,204,-24.6,-22.1)]+[bx(x-1.1,x+1.1,190,YF+3.4,-25.8,TOP+2) for x in(-31,-19.5)]+[bx(x-1.1,x+1.1,190,YF+3.4,-25.8,TOP+2) for x in(20,)]+[bx(-9,-5.5,224.5,229.4,-20,-10)]
low_=[]
foam=c.paint(infl^c.union(foam+low_),'tank_foam')
# ---------------- openings, stubs
zS=(FZ+REC)/2+.12;FILL=A_(XS-.4,211.0,zS);BRE=A_(XS-.3,216.2,zS+.75);r1=1.9
def stub(p,q,r,ri,bead_=.12):
    """plain pipe stub with a rolled lip at its end q; p is inside the tank wall"""
    p,q=A_(*p),A_(*q);L=np.linalg.norm(q-p);return c.rev([(0,0),(r,0),(r,L-.75),(r+bead_,L-.55),(r+bead_,L-.4),(r,L-.2),(r-.06,L),(0,L)],p,q-p,28 if r>1 else 16),c.rod(q-(q-p)/L*min(3.2,L),q+(q-p),ri,24 if r>1 else 12)
collar=lambda p,d,r,h=.35,w=.45:c.rev([(0,-1.2),(r+w,-1.2),(r+w,-.05),(r+w*.6,.12),(r+.12,h),(0,h)],p,d,28)
s1,b1=stub(FILL-(1.5,0,0),FILL+(4.4,0,0),r1,r1-.16);s2,b2=stub(BRE-(1.5,0,0),BRE+(3.2,0,0),.5,.36,.08)
VAP=A_(-15.5,215.5,TOP);vz=TOP+.93                                        # vapor stub: elbow out of the top, pointing to the passenger's side
s3=c.union([c.pipe([VAP-(0,0,1),VAP+(0,0,.0),VAP+(-.35,0,.62),VAP+(-1.0,0,.93),VAP+(-1.8,0,.93),VAP+(-3.4,0,.93)],.5,14,5),c.rev([(0,-.4),(.95,-.4),(.95,.05),(.6,.2),(0,.2)],VAP,(0,0,1),18)]);b3=c.X(VAP[0]-6,VAP[0]-2.2,VAP[1],vz,.36,12)
ears=lambda d,n,R0:[(R0*math.cos(math.radians(a)),R0*math.sin(math.radians(a))) for a in d]
SCR=[(px+6.3*math.cos(math.radians(a)),py+6.3*math.sin(math.radians(a))) for a in range(-3,357,30) if a!=297]                      # 12 divisions, the one towards the front corner left empty as drawn: 11
ringseat=c.rev([(0,-2),(7.6,-2),(7.6,-.16),(7.4,0),(0,0)],(px,py,SEAT),(0,0,1),44)
hole_=c.Z(SEAT-4.2,SEAT+3,px,py,5.6,32);floor=c.paint(c.Z(SEAT-4.4,SEAT-4.1,px,py,5.7,32),'bore');wall=c.paint(c.Z(SEAT-4.3,SEAT-.35,px,py,5.72,32),'dark')
tank=c.cut(c.union([body,fl,s1,s2,s3,ringseat,collar(FILL+(.35,0,0),(1,0,0),r1),collar(BRE+(.2,0,0),(1,0,0),.5,.25,.3)]),[c.Z(SEAT-4.2,SEAT-.35,px,py,5.72,32)])
tank=c.cut(c.union([tank,wall,floor,foam]),[hole_,b1,b2,b3]+[c.Z(SEAT-1.0,SEAT+1,x,y,.21,8) for x,y in SCR])
import lib
def make(n,g,mt,tol=.008):
    a=g.num_tri();b=g.decompose();v=max(q.volume() for q in b);g=c.union([q for q in b if q.volume()>v*.02]);g=g.simplify(tol);print(n,a,'->',g.num_tri(),'pieces',[(round(q.volume(),3),[round(k,1) for k in q.bounding_box()]) for q in g.decompose()][:3]);return c.make(n,g,mt,lib.col,MATS,46)
def cnt(n,g):
    o=c.make('zz',g,'tank_blk',lib.col,MATS);finalize(o);print('  after splitting',n,g.num_tri(),'->',sum(len(p.vertices)-2 for p in o.data.polygons));bpy.data.objects.remove(o)
if '--count' in sys.argv:cnt('body',body);cnt('flange',fl);cnt('body+flange',body+fl);cnt('foam',foam)
print('body',body.num_tri(),'foam',foam.num_tri(),'flange',fl.num_tri())
make('fuel_tank',tank,'tank_blk',.025)
make('fuel_tank_bolts',c.union([c.union([lb((x,y,FZ-FT),(0,0,-1),.68),c.thread((x,y,FZ-FT-.05),(x,y,FZ+1.7),.42,.36,'zinc',8)]) for x,y in BOLTS]),'zinc')
# ================================================ pump cover: plate with raised middle, feed and return pipes, regulator, plug
P0=A_(px,py,SEAT);d=(0,0,1);t=.16
plate=c.rev([(0,0),(7.05,0),(7.05,t-.04),(7.0,t),(5.55,t),(5.3,t+.17),(0,t+.17)],P0,d,44)
lug=c.hull(c.Z(SEAT,SEAT+t,SCR[-2][0],SCR[-2][1],.62,16),c.Z(SEAT,SEAT+t,px+7.2*math.cos(math.radians(327)),py+7.2*math.sin(math.radians(327)),.62,16))      # locating ear at the drawn place
zt=SEAT+t+.17;hz=SEAT+2.0
RET=A_(px-1.6,py-3.6,hz);FEE=A_(px-2.0,py+.6,hz);C0=1.55                 # elbows: foot, then towards the passenger's side
elb=lambda q:c.pipe([(q[0],q[1],SEAT+.1),(q[0],q[1],hz-.85),(q[0]-.28,q[1],hz-.24),(q[0]-.9,q[1],hz),(q[0]-1.6,q[1],hz),(q[0]-C0-1.75,q[1],hz)],.4,11,3)
foot=lambda q:c.rev([(0,-.1),(.78,-.1),(.78,.12),(.5,.3),(0,.3)],(q[0],q[1],zt),d,14)
lip=lambda q:c.X(q[0]-C0-.02,q[0]-C0+.14,q[1],hz,.56,16)                 # bead of the pipe the connector stops at (manual 450799994)
reg=A_(px+1.7,py+2.9,zt)
regu=c.union([c.paint(c.rev([(0,-.1),(1.0,-.1),(1.0,.55),(1.35,.7),(1.35,1.25),(1.62,1.3),(1.62,1.62),(1.3,1.68),(1.3,2.35),(1.15,2.55),(0,2.55)],reg,d,22),'tank_yz'),c.paint(c.rev([(0,2.5),(.34,2.5),(.34,2.95),(.26,3.02),(0,3.02)],reg,d,14),'steel')])
clip=c.paint(c.cut(c.hull(c.Z(zt+.42,zt+.56,reg[0],reg[1],1.35,24),c.Z(zt+.42,zt+.56,reg[0]+2.4,reg[1]-.6,.5,14)),[]),'zinc');post=c.paint(c.union([c.Z(zt-.05,zt+.6,reg[0]+2.4,reg[1]-.6,.34,14),c.Z(zt+.55,zt+.85,reg[0]+2.4,reg[1]-.6,.42,6)]),'zinc')
bxr=lambda ce,s,b=.1:c.hull(*[M_.cube(tuple(np.array(s)-2*b*np.array(k)),True).translate(tuple(np.array(ce,float))) for k in((0,1,1),(1,0,1),(1,1,0))])
e=A_(px+2.2,py-2.4,zt)                                                    # electrical socket lying on the cover, mouth towards the driver's side
plug=c.union([c.paint(c.union([bxr(e+(0,0,.12),(3.0,2.3,.4)),bxr(e+(.35,0,.95),(2.9,1.7,1.3),.14),bxr(e+(.1,0,1.66),(1.0,.55,.24),.05),bxr(e+(-1.35,0,.7),(.5,1.2,.9),.1)])-M_.cube((1.6,1.34,.94),True).translate(tuple(e+(1.5,0,.95))),'plastic')]+[c.paint(M_.cube((1.3,.08,.2),True).translate(tuple(e+(1.0,k,.95))),'brass') for k in(-.42,0,.42)])
wires=[c.paint(c.pipe([e+(-1.5,k,.75),e+(-2.2,k*1.1,.7),e+(-2.6,k*1.2,.25),e+(-2.65,k*1.2,-.15)],.13,6,3),w) for k,w in((-.3,'wirered'),(0.02,'tapeblk'),(.34,'yellow'))]
cov=c.union([plate,lug,elb(RET),elb(FEE),foot(RET),foot(FEE),lip(RET),lip(FEE),regu,clip,post,plug]+wires)
cov=c.cut(cov,[c.Z(SEAT-1,SEAT+t+.05,x,y,.25,8) for x,y in SCR]+[c.X(q[0]-C0-3,q[0]-C0-.7,q[1],hz,.28,10) for q in(RET,FEE)])
make('fuel_pump_cover',cov,'tank_yz')
def screw(x,y):
    z=SEAT+t;h=c.rev([(0,-.02),(.47,-.02),(.47,.07),(.4,.1),(.3,.28),(0,.33)],(x,y,z),d,10);a=[M_.cube(s,True).translate((x,y,z+.32)) for s in((.42,.09,.24),(.09,.42,.24))]
    return c.union([h-a[0]-a[1],c.Z(z-.95,z,x,y,.2,7)])
make('fuel_pump_cover_screws',c.union([screw(*q) for q in SCR]),'zinc')
# ================================================ lines: quick release connectors, hoses, clamps
def qc(p,dr,up=(0,0,1),mt='plastic'):
    """quick release connector: mouth at p over the pipe, hose leaves along dr (3.3 long)"""
    R_=c.basis(dr,up);tf=lambda g:g.transform(np.c_[R_,A_(*p)])
    pr=[(.72,-.45),(.72,.45),(.45,.72),(-.45,.72),(-.72,.45),(-.72,-.45),(-.45,-.72),(.45,-.72)]
    b=c.cs(pr).extrude(1.55)-M_.cube((.5,.62,.7),True).translate((.68,0,.75))-M_.cube((.62,.3,.5),True).translate((0,.72,.7))-M_.cube((.62,.3,.5),True).translate((0,-.72,.7))
    w=c.paint(M_.cube((.2,.7,.75),True).translate((.45,0,.75)),'tank_plast')
    n=c.cs([(0,1.5),(.62,1.5),(.62,2.15),(.53,2.2),(.53,2.35),(.6,2.45),(.6,2.6),(.53,2.7),(.53,2.8),(.6,2.9),(.6,3.05),(.55,3.12),(.55,3.21),(0,3.21)]).revolve(10)
    return tf(c.union([c.paint(b,mt),w,c.paint(n,mt)])-c.Z(-1,1.95,0,0,.42,10))
ho=lambda ps,r,k=3,n=10:c.paint(c.pipe(ps,r,n,k),'rubbersh')
def band(p,ax,r,ref,w=1.1,small=False):
    """worm clamp: band with rolled edges, housing and screw standing towards ref. Inner radius = hose radius"""
    ax=A_(*ax);ax/=np.linalg.norm(ax);R_=c.basis(ax,ref);h=w/2;n=14 if small else 26;q=1 if not small else .62
    b=c.cs([(r-.02,-h),(r+.09,-h),(r+.14*q+.02,-h+.08),(r+.08,-h+.16),(r+.08,h-.16),(r+.14*q+.02,h-.08),(r+.09,h),(r-.02,h)]).revolve(n)
    ho_=c.hull(M_.cube((.62*q,1.5*q,w*1.02),True).translate((r+.36*q,0,0)),M_.cube((.1,1.9*q,w*.9),True).translate((r+.08,0,0)))
    s=c.union([c.rod((r+.38*q,-.9*q,0),(r+.38*q,1.15*q,0),.27*q,10),c.rod((r+.38*q,1.1*q,0),(r+.38*q,1.6*q,0),.42*q,6)])-M_.cube((.1*q,.3,1),True).translate((r+.38*q,1.62*q,0))
    tail=c.hull(M_.cube((.08,.2,w*.7),True).translate((r+.1,-.9*q,0)),M_.cube((.08,.1,w*.7),True).translate((r+.22,-1.7*q,0)))
    return c.paint(c.union([b,ho_,s,tail]),'clamp').transform(np.c_[R_,A_(*p)])
# filter first: its ends are where the lines go
Fc=A_(-55.0,209.0,FZ-5.7);FR=2.85;FL=5.4;fx1,fx0=Fc[0]+FL,Fc[0]-FL
UPX=fx1+2.5;DO=A_(0,-.72,-.69);DO/=np.linalg.norm(DO);OUT=A_(fx0-1.7,Fc[1],Fc[2])+DO*.9                             # inlet pipe curls up at the tank's end (as drawn), outlet pipe turns forward
zl=TOP+.72;yr,yf,yv=206.7,208.95,211.5;xd=-43.7;Fin=lambda *p:A_(*p)-A_(*REAR)            # a point given at its final place, in the frame of this script
QF,QR=Fin(-30.0,198.4,-36.6),Fin(-30.0,198.4,-38.9)      # beads of the floor pipe's two nipples (c_ufuel.YN): filter outlet and regulator hose stop there, coming from -x
CAN=Fin(-24.0,197.0,-41.0);CO=2.4         # tip of the charcoal canister's nipple, pointing to -x, and how far the vapor hose goes over it
q0=lambda q:A_(q[0]-C0,q[1],hz)
Lret=[q0(RET)+(-3.1,0,0),q0(RET)+(-3.8,-.05,.3),(-5.0,209.7,zl+.1),(-9.5,208.0,zl),(-15,yr+.1,zl),(-27,yr,zl),(-34.5,yr,zl-.12),(-39.6,yr,zl-1.6),(-42.6,yr,-20.0),(xd,yr,-24.5),(xd-.1,yr-.2,-29),(xd+.05,205.6,-33.4),(xd+.7,203.0,-37.3),(xd+2.4,200.9,-39.2),(-38.8,QR[1],QR[2]),(QR[0]-5.6,QR[1],QR[2]),(QR[0]-3.8,QR[1],QR[2]),tuple(QR-(3.1,0,0))]
Lfee=[q0(FEE)+(-3.1,0,0),q0(FEE)+(-3.8,-.05,.3),(-5.0,212.9,zl+.1),(-9.5,210.2,zl),(-15,yf-.5,zl),(-27,yf-.95,zl),(-34.5,yf-.6,zl-.1),(-40.6,yf,zl-1.6),(-43.6,yf,-20.0),(xd-1.0,yf,-24.0),(UPX,Fc[1],Fc[2]+6.2),(UPX,Fc[1],Fc[2]+5.7)]
VE=VAP+(-1.9,0,.93)
Lvap=[VE,VE+(-1.6,0,0),(-26,214.2,TOP+.75),(-34,212.2,TOP+.95),(-39.6,yv,TOP-.2),(-43.0,yv,-20.0),(xd-.3,yv,-24.5),(xd-.1,yv-.1,-29.2),(xd+.2,209.3,-33.4),(xd+.6,207.2,-37.4),(xd+1.6,203.6,-40.6),(xd+4.4,200.2,CAN[2]),(-35.6,CAN[1],CAN[2]),(-31.0,CAN[1],CAN[2]),(-27.0,CAN[1],CAN[2]),tuple(CAN-(.6,0,0)),tuple(CAN+(CO,0,0))]
Lout=[OUT+DO*4.2,OUT+DO*4.9+(.15,0,.05),OUT+DO*6.4+(1.8,-.5,.9),(-55.5,200.4,QF[2]+.3),(-49.5,200.2,QF[2]),(-43.0,QF[1],QF[2]),(-37.0,QF[1],QF[2]),(QF[0]-3.8,QF[1],QF[2]),tuple(QF-(3.1,0,0))]
hoses=[ho(Lret,.44),ho(Lfee,.44),ho(Lout,.44),c.cut(ho(Lvap,.68,3,11),[c.rod(VE-(-.1,0,0),VE+(-1.5,0,0),.5,14),c.rod(CAN-(.4,0,0),CAN+(CO+.4,0,0),.5,14)])]
hoses+=[qc(q0(RET),(-1,0,0)),qc(q0(FEE),(-1,0,0)),qc((UPX,Fc[1],Fc[2]+2.5),(0,0,1),(0,-1,0)),qc(OUT+DO*1.1,DO)]
hoses+=[qc(QR,(-1,0,0),(0,-1,0)),qc(QF,(-1,0,0),(0,-1,0))]
def comb(cen,ax,pts,t_=.8):
    """plastic holder: a bar with a closed eye round every line"""
    ax=A_(*ax);ax=ax/np.linalg.norm(ax);p=[A_(*q) for q,r in pts];o=[c.rod(q-ax*t_/2,q+ax*t_/2,r+.17,12) for q,(_,r) in zip(p,pts)]
    for a,b in zip(p,p[1:]):o.append(c.hull(c.rod(a-ax*t_*.35,a+ax*t_*.35,.24,10),c.rod(b-ax*t_*.35,b+ax*t_*.35,.24,10)))
    return c.paint(c.union(o),'tank_plast')
def at(ps,k,v):
    s=c.spline(ps,24);i=int(np.argmin(np.abs(s[:,k]-v)));return s[i]
def atz(ps,z):
    s=c.spline(ps,24);s=s[s[:,0]<-38];return s[int(np.argmin(np.abs(s[:,2]-z)))]
hoses+=[comb(0,(1,0,0),[(at(Lret,0,-13),.44),(at(Lfee,0,-13),.44)]),comb(0,(1,0,0),[(at(Lret,0,-31),.44),(at(Lfee,0,-31),.44)]),comb(0,(0,0,1),[(atz(Lret,-23.4),.44),(atz(Lfee,-23.4),.44),(atz(Lvap,-23.4),.68)])]
xq=-37.6;hoses+=[comb(0,(1,0,0),[(at(ps,0,xq),r) for ps,r in((Lout,.44),([q for q in Lret if q[0]<-30],.44),([q for q in Lvap if q[0]<-26],.68))],.7)]
make('fuel_tank_hoses',c.union(hoses),'rubbersh',.016)
c1=VE+(-.75,0,0);sv=c.spline(Lvap,6);HC=[(c1,(1,0,0),.68,(0,1,.25)),(CAN+(CO-.95,0,0),(1,0,0),.68,(0,-.15,1))]
make('fuel_tank_hose_clamps',c.union([band(*q[:4],w=.8,small=True) for q in HC]),'clamp')
# ---------------- filter and bracket
can=c.rev([(0,-FL),(.9,-FL),(1.05,-FL+.18),(2.3,-FL+.22),(2.62,-FL+.4),(2.7,-FL+.8),(2.98,-FL+.86),(2.98,-FL+1.2),(FR,-FL+1.3),(FR,FL-1.3),(2.98,FL-1.2),(2.98,FL-.86),(2.7,FL-.8),(2.62,FL-.4),(2.3,FL-.22),(1.05,FL-.18),(.9,FL),(0,FL)],Fc,(1,0,0),36)
pin=c.pipe([(fx1-.3,Fc[1],Fc[2]),(fx1+.9,Fc[1],Fc[2]),(fx1+1.7,Fc[1],Fc[2]+.12),(UPX-.12,Fc[1],Fc[2]+.8),(UPX,Fc[1],Fc[2]+1.6),(UPX,Fc[1],Fc[2]+2.6),(UPX,Fc[1],Fc[2]+4.2)],.4,11,3)
pou=c.pipe([(fx0+.3,Fc[1],Fc[2]),(fx0-.7,Fc[1],Fc[2]),(fx0-1.35,Fc[1]-.05,Fc[2]-.05),tuple(OUT-DO*.35),OUT+DO*.5,OUT+DO*1.1,OUT+DO*2.8],.4,11,3)
hexes=[c.X(fx1-.05,fx1+.55,Fc[1],Fc[2],.8,6),c.X(fx0-.55,fx0+.05,Fc[1],Fc[2],.8,6)]
stops=[c.Z(Fc[2]+2.34,Fc[2]+2.5,UPX,Fc[1],.56,16),c.rod(OUT+DO*.94,OUT+DO*1.1,.56,16)]
lab=c.paint(c.rev([(FR-.1,-1.95+4.0-.9),(FR+.012,-1.95+4.0-.9),(FR+.012,3.0),(FR-.1,3.0)],Fc,(1,0,0),36),'white')
flt=c.cut(c.union([can,lab]+[c.paint(g,'steel') for g in [pin,pou]+hexes+stops]),[c.Z(Fc[2]+3.3,Fc[2]+5,UPX,Fc[1],.28,10),c.rod(OUT+DO*2.2,OUT+DO*4,.28,10)])
make('fuel_filter',flt,'tank_filt')
rb=FR;bw=1.35;y1=Fc[1]+rb;zc=Fc[2];th=.22;bz=FZ-.25;BB=[(Fc[0]+s*3.6,y1+2.3) for s in(-1,1)]
strap=c.rev([(rb,-bw),(rb+th,-bw),(rb+th,bw),(rb,bw)],Fc,(1,0,0),36)
gap=M_.cube((2*bw+1,2,.75),True).translate((Fc[0],Fc[1]-rb-.4,zc-.2))      # split at the front, two ears drawn together by a screw
ear=[c.hull(M_.cube((2*bw,.1,th),True).translate((Fc[0],Fc[1]-rb-.14,zc-.2+s*(.375+th/2))),c.Z(zc-.2+s*(.375+th/2)-th/2,zc-.2+s*(.375+th/2)+th/2,Fc[0],Fc[1]-rb-1.35,.75,12)) for s in(-1,1)]
ex,ey_=Fc[0],Fc[1]-rb-1.3;scr=[lb((ex,ey_,zc-.2-.375-th),(0,0,-1),.45),c.thread((ex,ey_,zc-1.0),(ex,ey_,zc+1.2),.25,.18,'zinc',8),c.paint(c.Z(zc-.2+.375+th-.03,zc-.2+.375+th+.4,ex,ey_,.45,6),'zinc')]
web=c.union([c.prism(fillet([(-bw,-.6,.3),(bw,-.6,.3),(4.7,zc*0+4.3,.6),(4.7,bz+.25-zc,.05),(-4.7,bz+.25-zc,.05),(-4.7,4.3,.6)],5),th,(Fc[0],y1+th,zc),(0,-1,0),(1,0,0))])
topf=c.hull(*[c.Z(bz,FZ,x,y,1.05,18) for x,y in BB]+[M_.cube((9.4,.2,.25),True).translate((Fc[0],y1+.1,FZ-.125))])
rib=c.hull(M_.cube((.24,th,3.6),True).translate((Fc[0],y1+th/2,FZ-2.0)),M_.cube((.24,2.0,.1),True).translate((Fc[0],y1+1.1,FZ-.3)))
brk=c.cut(c.union([strap,web,topf,rib]),[gap]+[c.Z(bz-1,FZ+1,x,y,.36,14) for x,y in BB]+[c.X(Fc[0]-9,Fc[0]+9,Fc[1],Fc[2],FR,36),c.X(Fc[0]-9,Fc[0]-bw,Fc[1],Fc[2],rb+.35,24),c.X(Fc[0]+bw,Fc[0]+9,Fc[1],Fc[2],rb+.35,24),M_.cube((1.6,2,1.0),True).translate((Fc[0]-2.9,y1,FZ-1.9)),M_.cube((1.6,2,1.0),True).translate((Fc[0]+2.9,y1,FZ-1.9))])
ear=[g-c.Z(zc-3,zc+3,ex,ey_,.24,10) for g in ear]
bb=[c.union([lb((x,y,bz),(0,0,-1),.55),c.thread((x,y,bz-.03),(x,y,FZ+1.2),.34,.3,'zinc',8)]) for x,y in BB]
make('fuel_filter_bracket',c.union([c.union([brk]+ear)]+scr+bb),'tank_pipe')
# ================================================ filler pipe
DN=A_(.40,.09,.91);DN/=np.linalg.norm(DN);MO=A_(*T['filler'])+DN*2.1              # T['filler']: middle of the floor of the pocket behind the fuel door (exterior thread). Mouth and its direction, up and outward
S0=FILL+(4.4,0,0)
way=[FILL,FILL+(3,0,0),S0+(1.2,.05,.0),(50.0,213.1,FILL[2]+.3),(53.2,217.6,-21.7),(54.6,224,-20.4),(55.2,230,-18.4),Fin(56.4,234.5,-14.0),Fin(57.0,241,-10.4),Fin(57.3,248,-7.9),Fin(57.4,255,-6.6),Fin(57.3,261,-5.4),Fin(57.3,264.8,-2.9),MO-DN*7.0,MO-DN*4.4,MO-DN*2.5,MO]
W=c.spline(way,14);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W,axis=0),axis=1))]
def on(s):return A_(*[np.interp(s,sl,W[:,i]) for i in range(3)])
def tan(s):v=on(s+.2)-on(s-.2);return v/np.linalg.norm(v)
seg_=lambda a,b,n:[on(s) for s in np.linspace(a,b,n)]
def reach(s,r,ang=150):return s
HS,HE=2.2,12.4;VS=HE;PS=HE-2.6                                            # hose from HS to HE along the way; valve ring behind it; pipe begins inside the hose
n_=18;END=sl[-1];pw=np.array(seg_(PS,END,48));rad=lambda t:(lambda s:r1-.02 if s<END-4.6 else r1+(2.45-r1)*min(1,(s-END+4.6)/1.4))(PS+t*(END-PS))
outer=c.pipe(pw,rad,n_,raw=True);inner=c.union([c.pipe([on(PS)-tan(PS)*.3,on(PS+.3),on(PS+.66)],r1-.18,18,raw=True),(lambda k:c.pipe(list(pw[k:-1])+[MO+DN*.3],lambda t:rad(min(1,(k+t*(len(pw)-1-k))/(len(pw)-1)))-.16,18,raw=True))(len(pw)-12)])
valve=c.paint(c.union([c.rod(on(VS+.02),on(VS+.02)+tan(VS+.45)*.95,2.34,30),c.rod(on(VS+.35),on(VS+.35)+tan(VS+.45)*.3,2.5,30)]),'plastic')    # nonreturn valve body: ring at the end of the hose
flap=c.paint(c.union([c.rod(on(PS+.55),on(PS+.75),r1-.1,24),c.rod(on(PS+.45),on(PS+.62),.4,12)]),'tank_plast')
fp=MO-DN*2.1;Rn=c.basis(DN,(0,1,0));FA=[45+90*k for k in range(4)]
fla=c.rev([(2.3,0),(5.0,0),(5.0,.14),(4.85,.2),(3.2,.2),(2.9,.36),(2.3,.36)],fp,DN,36);fh=[c.rod(fp+Rn@A_(4.1*math.cos(a),4.1*math.sin(a),-1),fp+Rn@A_(4.1*math.cos(a),4.1*math.sin(a),1),.28,12) for a in np.radians(FA)]
rim=c.rev([(2.2,-.35),(2.62,-.35),(2.66,-.2),(2.62,0),(2.29,0)],MO,DN,22)
thr=c.union([c.rev([(2.2,z-.13),(2.32,z-.13),(2.32,z+.13),(2.2,z+.05)],MO,DN,18) for z in(-.55,-1.1)])
# breather pipe beside it, welded in below the mouth's flange
off=lambda s:(lambda u:u/np.linalg.norm(u)*3.3)((lambda t,k:(lambda v:v-t*(v@t))(A_(-.75,0,.75)*(1-k)+A_(-1,-.25,.1)*k))(tan(s),np.clip((s-(END-17))/10,0,1)))
BS=HE+1.6;bp=[on(s)+off(s) for s in np.linspace(BS,END-8.2,26)];bend=on(END-5.6)+off(END-5.6)*.66;bp+=[on(END-7.0)+off(END-7.0)*.93,bend,on(END-4.9)+off(END-4.9)*.25]
brp=c.pipe(bp,.5,10,2);brb=c.pipe([bp[0]-(bp[1]-bp[0])*.3,bp[0]+(bp[1]-bp[0])*.4,bp[1]],.36,10,raw=True)
ti=[]
for s in(HE+4.5,HE+15,HE+26,HE+37):
    a,b=on(s)+off(s)*.5,on(s)+off(s)*1.0;w=tan(s)*.6;ti.append(c.hull(c.rod(a-w,a+w,.16,8),c.rod(b-w,b+w,.16,8)))      # small saddles welded between the two pipes
# body bracket under the bend: saddle plate with two wings, one hole each (manual drawing)
sb=HE+3.4;Cb=on(sb);tb=tan(sb);sd=np.cross(tb,(0,0,1));sd/=np.linalg.norm(sd);dn_=np.cross(sd,tb);dn_=-dn_ if dn_[2]>0 else dn_
pc=lambda a,b,h:Cb+sd*a+tb*b+dn_*h
sad=c.cut(c.hull(c.rod(pc(0,-1.6,0),pc(0,1.6,0),r1+.2,28),c.rod(pc(0,-1.6,1.0),pc(0,1.6,1.0),1.5,20)),[c.hull(c.rod(pc(0,-3,0),pc(0,3,0),r1-.1,28))])
wing=c.hull(*[c.rod(pc(a,b,r1+.42),pc(a,b,r1+.64),.5,12) for a in(-3.9,3.9) for b in(-1.5,1.5)])
wh=[c.rod(pc(a,0,0),pc(a,0,4),.36,14) for a in(-3.3,3.3)]
g=c.union([outer,fla,rim]);g=c.union([c.cut(c.union([g,brp]+ti+[sad,wing]),[inner,brb]+fh+wh),thr,valve-c.rod(on(VS-.5),on(VS+2),r1-.1,24),flap])
make('fuel_filler_pipe',g,'tank_pipe')
# screws through the flange into the floor of the fuel door's pocket (rear_fender)
FS=[fp+Rn@A_(4.1*math.cos(a),4.1*math.sin(a),.2) for a in np.radians(FA)]
make('fuel_filler_pipe_screws',c.union([lb(tuple(p),tuple(DN),.4) for p in FS]+[c.thread(tuple(p),tuple(p-DN*1.1),.25,.2,'zinc',8) for p in FS]),'zinc')
# joint hose, rubber, slipped 2.2 over the stub and 2.6 over the pipe, with clamps
hw=np.array(seg_(HS,HE,14));RH=r1+.4
hs=c.pipe(hw,lambda t:RH,26,raw=True);core=c.pipe([on(HS)-tan(HS)*.3]+list(hw[1:-1])+[on(HE)+tan(HE)*.3],r1,22,raw=True)
make('fuel_filler_hose',hs-core,'rubber')
be=BRE+(3.2,0,0);bs=bp[0];bt=(bp[1]-bp[0])/np.linalg.norm(bp[1]-bp[0]);BI=2.0
bh=[BRE+(1.2,0,0),BRE+(2.2,0,0),be+(.3,0,0),be+(1.6,.02,.15),be*.42+(bs-bt*1.6)*.58+(.5,-.35,.1),bs-bt*1.3,bs-bt*.2,bs+bt*.8,bs+bt*BI]
g=c.pipe(bh,.76,14,4);k=c.pipe([bh[0]-(.3,0,0)]+bh[1:-1]+[bh[-1]+bt*.3],.5,10,4)
# the bore follows the pipe exactly where it sits on it
k=c.union([k,c.X(BRE[0]+.5,be[0],BRE[1],BRE[2],.5,16),brp])
make('fuel_breather_hose',g-k,'rubber')
CL=[(on(HS+1.0),tan(HS+1.0),RH,(0,-.3,.95),1.2,False),(on(HE-1.0),tan(HE-1.0),RH,(.55,-.75,.35),1.2,False),(BRE+(2.0,0,0),(1,0,0),.76,(0,.55,.8),.8,True),(bs+bt*.9,bt,.76,(-.3,0,1),.8,True)]
make('fuel_filler_hose_clamps',c.union([band(p,a,r,f,w,s) for p,a,r,f,w,s in CL]),'clamp')
# cap: knob with grip bar, seal, threaded plug
G=22;kn=[];
for i in range(G*2):a=i*math.pi/G;q=3.35+(.07 if i%2 else -.07);kn.append((q*math.cos(a),q*math.sin(a)))
pl=lambda g,h:g.transform(np.c_[Rn,MO+DN*h])
skirt=c.cs(kn).extrude(1.0);dome=c.cs([(0,.9),(3.2,.9),(3.2,1.13),(3.0,1.29),(2.5,1.4),(0,1.46)]).revolve(40);base=c.cs([(0,.02),(3.05,.02),(3.22,.13),(3.22,.42),(0,.42)]).revolve(40)
bar=c.hull(*[M_.sphere(q,12).translate((x*h,y,z)) for x in(-1,1) for h,y,z,q in((2.75,.32,1.2,.2),(2.75,-.32,1.2,.2),(2.55,.14,2.3,.2),(2.55,-.14,2.3,.2))]);dip=c.union([c.hull(M_.sphere(.8,24).scale((2.6,1.05,1)).translate((0,s*1.55,1.8))) for s in(-1,1)])
kno=c.union([skirt.translate((0,0,.12)),dome,base])-dip
sea=c.paint(c.cs([(1.9,-.0),(2.6,-.0),(2.64,.1),(2.6,.2),(1.9,.2)]).revolve(24),'orange')
plug_=c.cs([(0,-2.6),(1.55,-2.6),(1.75,-2.4),(1.95,-2.2),(1.95,-1.75),(2.12,-1.7),(2.12,-1.4),(1.97,-1.35),(1.97,-.95),(2.12,-.9),(2.12,-.72),(1.97,-.67),(1.97,.2),(0,.2)]).revolve(24)
make('fuel_filler_cap',c.union([pl(kno+bar+plug_,0),pl(sea,0)]),'capbody')
if __name__=='__main__':
    P=lambda v:[round(float(x),3) for x in v];J={}
    def j(k,a,b,ty,at_,dr,size,src,by):J[k]=dict(a=a,b=b,type=ty,at=P(at_),dir=P(dr),size=round(float(size),2),src=src,by=by)
    MN='manual 205415772';HI='manual 450799994'
    x,y=BOLTS[1]
    j('fuel_tank.body','rear_body','fuel_tank','face',(x-1.0,y,FZ),(0,0,-1),1.4,'estimate',['fuel_tank_bolts']);j('fuel_tank_bolts.body','rear_body','fuel_tank_bolts','thread',(x,y,FZ),(0,0,-1),.84,MN,'itself')
    x,y=SCR[3];j('fuel_pump_cover.tank','fuel_tank','fuel_pump_cover','face',(px+5.9,py-.3+.9,SEAT),(0,0,1),7.0,MN,['fuel_pump_cover_screws']);j('fuel_pump_cover_screws.tank','fuel_tank','fuel_pump_cover_screws','thread',(x,y,SEAT),(0,0,1),.4,MN,'itself')
    j('fuel_filler_hose.tank','fuel_tank','fuel_filler_hose','nipple',S0,(1,0,0),2*r1,MN,['fuel_filler_hose_clamps']);j('fuel_filler_hose.pipe','fuel_filler_pipe','fuel_filler_hose','nipple',on(PS),-tan(PS),2*r1,MN,['fuel_filler_hose_clamps'])
    j('fuel_breather_hose.tank','fuel_tank','fuel_breather_hose','nipple',be,(1,0,0),1.0,MN,['fuel_filler_hose_clamps']);j('fuel_breather_hose.pipe','fuel_filler_pipe','fuel_breather_hose','nipple',bs,-bt,1.0,MN,['fuel_filler_hose_clamps'])
    j('fuel_filler_hose_clamps.hose','fuel_filler_hose','fuel_filler_hose_clamps','clamp',CL[0][0],CL[0][1],2*RH,MN,'itself')
    j('fuel_filler_pipe.pocket','rear_fender','fuel_filler_pipe','face',tuple(fp+Rn@A_(3.6,0,0)),tuple(DN),2.0,MN,['fuel_filler_pipe_screws']);j('fuel_filler_pipe_screws.pocket','rear_fender','fuel_filler_pipe_screws','thread',tuple(FS[0]-DN*.2),tuple(DN),.5,MN,'itself')
    j('fuel_filler_pipe.body','rear_body','fuel_filler_pipe','face',pc(-3.3,.8,r1+.64),-dn_,1.0,MN,'itself');j('fuel_filler_cap.pipe','fuel_filler_pipe','fuel_filler_cap','thread',MO,DN,4.4,MN,'itself')
    j('fuel_filter.bracket','fuel_filter_bracket','fuel_filter','clamp',Fc,(1,0,0),2*FR,MN,'itself');j('fuel_filter_bracket.body','rear_body','fuel_filter_bracket','face',(Fc[0],BB[0][1],FZ),(0,0,-1),1.0,MN,'itself')
    for n,q in(('return',RET),('feed',FEE)):j(f'fuel_tank_hoses.{n}','fuel_pump_cover','fuel_tank_hoses','nipple',q0(q),(-1,0,0),.8,HI,'itself')
    j('fuel_tank_hoses.filter_in','fuel_filter','fuel_tank_hoses','nipple',(UPX,Fc[1],Fc[2]+2.5),(0,0,1),.8,HI,'itself');j('fuel_tank_hoses.filter_out','fuel_filter','fuel_tank_hoses','nipple',OUT+DO*1.1,DO,.8,HI,'itself')
    j('fuel_tank_hoses.vapor','fuel_tank','fuel_tank_hoses','nipple',VAP+(-3.4,0,.93),(-1,0,0),1.0,MN,['fuel_tank_hose_clamps']);j('fuel_tank_hose_clamps.vapor','fuel_tank_hoses','fuel_tank_hose_clamps','clamp',c1,(-1,0,0),1.36,MN,'itself')
    j('fuel_tank_hoses.pipe_filter','underbody_fuel_pipe','fuel_tank_hoses','nipple',QF,(-1,0,0),.8,'manual 260333549','itself');j('fuel_tank_hoses.pipe_regulator','underbody_fuel_pipe','fuel_tank_hoses','nipple',QR,(-1,0,0),.8,'manual 260333549','itself')
    j('fuel_tank_hoses.canister','evap_hoses','fuel_tank_hoses','nipple',CAN+(CO,0,0),(-1,0,0),1.36,'manual 445172214',['fuel_tank_hose_clamps']);j('fuel_tank_hose_clamps.canister','fuel_tank_hoses','fuel_tank_hose_clamps','clamp',CAN+(CO-.95,0,0),(-1,0,0),1.36,'manual 445172214','itself')
    json.dump(J,open(ROOT+'/../joints2/tank.json','w'),indent=1)
    print('mouth',P(MO),'way length',round(END,1),'bolts',[P(b) for b in BOLTS],'filter bolts',BB,'wing holes',[P(w) for w in(pc(-3.3,0,r1+.42),pc(3.3,0,r1+.42))])
    save('tank')
