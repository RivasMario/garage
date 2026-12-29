"""Driver's door shell: skin, inner panel, sash, quarter glass, seals, hinges, stay, grommet"""
from x_common import *
import json,lib,functools
from scipy.interpolate import CubicSpline
from csg import m,M
HO=json.load(open(os.path.join(H,'door_holes.json')));A=np.array;add0=add
def add(n,g,*a,**k):return add0(n,g if n=='door_shell' else g.simplify(8e-3),*a,**k)
mat('d_frame',(24,24,26),.45,0,'cast',.03,uvs=.5,coat=.2)      # black frame of the quarter window
mat('d_inner_smooth',(98,102,108),.42,.45,'cast',.015,uvs=.1,coat=.3)          # d_inner with a quarter of its bump: large flat sheet
XS=m.CrossSection;JT=m.JoinType
T=.14;SK=.12;IX=INNER_X;SX=70.3                                   # panel gauge, skin gauge, cabin face, shoulder face
# ---------------------------------------------------------------- outlines (y,z)
def fil(pts,r,n=4,skip=()):
    "round every corner of a closed outline"
    o=[];k=len(pts);P=[A(p,float) for p in pts]
    for i in range(k):
        a,b,c=P[i-1],P[i],P[(i+1)%k];u=a-b;v=c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v);u/=lu;v/=lv
        an=math.acos(max(-1,min(1,u@v)));R=r[i] if isinstance(r,(list,tuple)) else r
        if i in skip or an>math.radians(176) or R<=0:o.append(b);continue
        d=min(R/math.tan(an/2),.46*lu,.46*lv);R=d*math.tan(an/2);w=(u+v)/np.linalg.norm(u+v);ce=b+w*R/math.sin(an/2)
        p0=b+u*d-ce;p1=b+v*d-ce;t=math.acos(max(-1,min(1,p0@p1/R/R)));q=max(1,min(n,int(math.degrees(t)/9)+1))
        for j in range(q+1):s=j/q;o.append(ce+(p0*math.sin((1-s)*t)+p1*math.sin(s*t))/math.sin(t))
    return np.array(o)
def nrm(P):
    "outward normals of a closed outline"
    P=np.array(P);e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];ar=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);s=1 if ar>0 else -1
    q=np.c_[e[:,1],-e[:,0]]*s;p=np.roll(q,1,0);h=q+p;return h/np.maximum(.35,(h*h).sum(1)/2)[:,None]
def thin(P,ang=8,far=14):
    "keep only the points of a curve that turn it"
    P=np.array([tuple(p) for p in P],float);o=[0];acc=0
    for i in range(1,len(P)-1):
        u=P[i]-P[i-1];v=P[i+1]-P[i];acc+=math.degrees(math.acos(max(-1,min(1,u@v/np.linalg.norm(u)/np.linalg.norm(v)))))
        if acc>=ang or np.linalg.norm(P[i]-P[o[-1]])>far:o.append(i);acc=0
    return P[o+[len(P)-1]]
OL=thin(lib.spline([(0,a,b) for a,b in OUTLINE[:NOUT]],.4),4.2,9)[:,1:]     # open: front top corner .. bottom .. rear top corner
OLC=np.vstack([OL,[(150,1.2)]])
W=fil([(102.5,1.2),(99,-2.0),(92.5,-3.0),(89.5,-8.5),(89.5,-38),(90.1,-43),(91.7,-47.6),(93.7,-49.8),(96.5,-50.5),(163,-50.5),(168,-48.8),(175,-48.8),(180.2,-45.4),(185.5,-40.3),(189,-33.6),(190.4,-27),(190.4,-5.5),(189.9,-2.6),(188.2,1.2)],[0,2,3,3,4,5,4,4,4,6,6,8,8,8,8,8,4,4,0])
F=fil([(104.5,1.2),(100.5,-3.8),(93,-4.5),(89.5,-8.5),(89.5,-37),(90.4,-42),(92.4,-45.2),(95.5,-47),(100,-47.4),(161,-47.3),(166.5,-46),(171.5,-42.5),(174.6,-38.2),(179.5,-25.5),(183.6,-13),(183.6,1.2)],[0,2,3,3,4,5,4,4,6,8,8,8,8,10,6,0])
wF=np.clip((F[:,0]-90.2)/3.5,0,1);wF[F[:,1]>-6]=np.where(F[F[:,1]>-6][:,0]<106,0,1)
def at(x,P):return np.c_[np.full(len(P),x),P]
def ring(P,o,w=None):
    n=nrm(P);q=P+n*(o if w is None else (o*w)[:,None]);t=np.abs(P[:,1]-1.2)<1e-6;q[t,1]=1.2+min(0,o if w is None else 0);return q
def body(t):
    """solid block of the inner panel; t = how far inside"""
    a=C.loft([at(SX+t,ring(W,-.5-t)),at(SX+.15+t,ring(W,-.15-t)),at(SX+.5+t,ring(W,-t)),at(90,ring(W,-t))])
    def f(o):
        n=nrm(F);q=F+n*((o*wF if o>0 else np.full(len(F),o))-t)[:,None];k=np.abs(F[:,1]-1.2)<1e-6;q[k,1]=1.2-t;return q
    b=C.loft([at(IX+t,f(-.28)),at(IX+.08+t,f(-.08)),at(IX+.28+t,f(.06)),at(SX+t+.02,f(.5)),at(SX+1.2+t,f(.6))]);return C.union([a,b])
# ---------------------------------------------------------------- outer skin
MP=dict(c=A((78.2,MY,skin_z(78.2,MY))),n=A((.24,0,.971)))      # middle of the mirror's foot, on the skin
PZ=[-53.5,-51,-47,-43.5,-40,-36,-31,-25,-19,-13,-9,-6.5,-4.7,-3.5,-2.6,-1.8,-1.2,-.65,-.2,.2,.55,.85,1.05,1.2]
PY=[83,87,91.5,96,101,106.5,112.5,116.5,121,123.8,126,130.5,135,137.3,143,152,161,168,175,181,186,190.5,196]
sst=lambda u:(lambda u:u*u*(3-2*u))(min(1,max(0,u)))
def prof(y):
    q=[]
    for z in PZ:
        q.append((skin_x(y,z),z))
    return np.array(q)
def offs(P,d):
    "profile moved inboard along its normal"
    t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[t[:,1],-t[:,0]];return P-n*d
from door_shape import _smooth
PR=[prof(y) for y in PY]
def inside(d):
    "everything inboard of the skin's outer face moved in by d"
    R=[]
    for y,P in zip(PY,PR):
        q=offs(P,d);q=np.vstack([q,[(73.2,1.2-d)],[(50,1.2-d)],[(50,-60)],[(q[0][0],-60)]]);R.append(np.c_[q[:,0],np.full(len(q),y),q[:,1]])
    return C.loft(R)
S0,S1,S2,S3=inside(0),inside(SK),inside(SK+T-.01),inside(2*SK+T)
def plate(P,x0=50,x1=95):
    c=XS([[(float(a),float(b)) for a,b in P]]) if not isinstance(P,XS) else P
    if c.is_empty():c=C.cs(P)
    return C.place(c.extrude(x1-x0),(x0,0,0),(1,0,0),(0,1,0))
olx=C.cs(OLC);Bx=lambda a,b:M.cube(tuple(float(q-p) for p,q in zip(a,b))).translate(tuple(map(float,a)))
topkeep=XS([[(100.5,-1.2),(200,-1.2),(200,5),(100.5,5)]])
hemr=.19;inn=olx.offset(-hemr,JT.Round,2,16)+(olx^topkeep.translate((0,1.0)))+(olx.offset(-.02)^XS([[(90.5,-3.2),(106,-1.5),(106,3),(90.5,3)]]))
skin=(S0-S1)^plate(inn)
# hem: rounded fold all round and the turned-back layer that grips the panel flange
def surf(y,z,d=0):
    P=prof(y);P=offs(P,d) if d else P;return A((np.interp(z,P[:,1],P[:,0]),y,z))
ON=nrm(OLC)[:-1];hp=[]
for (y,z),(ny,nz) in zip(OL,ON):
    y-=ny*hemr;z-=nz*hemr;hp.append(surf(y,min(z,1.0),hemr))
hem=C.pipe(np.array(hp),hemr,6,raw=True)
ret=(S2-S3)^plate(olx.offset(-hemr,JT.Round,2,16)-olx.offset(-1.05,JT.Round,2,16))^Bx((50,80,-60),(95,200,-.6))
wx=C.cs(W)
flange=(S1-S2)^plate(olx.offset(-hemr,JT.Round,2,16)-wx.offset(-T,JT.Round,2,16))^Bx((50,80,-60),(95,200,.6))
cy0,cz0=174.0,-12.6
co=fil([(165.5,-14.2),(167.2,-15.7),(181,-15.7),(182.5,-14.2),(182.5,-11),(181,-9.5),(169,-9.5),(165.5,-11.6)],1.3,5)
hx=C.cs(co)
for k,n in((1,(165.4,-12.6)),(2,(182.4,-9.6))):
    y,z=HO[f'handle_{k}']['at'][1:];hx=hx-XS.batch_hull([XS.circle(.72,20).translate((y,z)),XS.circle(1.0,12).translate(n)])
cuts=[plate(hx,79,90)]+[C.X(79,90,*HO[f'handle_{k}']['at'][1:],.3,16) for k in(1,2)]
mp=lambda y,r:C.rod(A((78.2,MY+y,skin_z(78.2,MY+y)-1.2)),A((78.2,MY+y,skin_z(78.2,MY+y)+1.5)),r,24)
cuts+=[mp(-3.3,.275),mp(3.3,.275),mp(0,1.2)]
lip=Bx((73.8,133.3,-.9),(73.94,187.4,1.12))^S0
paint_=C.union([skin,hem,ret,lip])-Bx((40,70,-70),(73.8,210,10));paint_=C.cut(paint_,cuts)
C.paint(paint_,'d_paint')
# ---------------------------------------------------------------- inner panel
def px(u,v):
    "_c.png -> y,z"
    b=440+57*(u-90)/990;e=1020-30*(u-145)/995;return 86+(1165-u)*.0977,1.2-(v-b)/(e-b)*53.2
def bead(pts,w,d=.5):
    "stamped groove: flat outline of circles hull, sloped sides. (outer cut, void cut)"
    c=lambda r:XS.batch_hull([XS.circle(r,12).translate(p) for p in pts])
    def g(e,x):
        o=np.array(c(w/2+e).to_polygons()[0]);i=np.array(c(w/2+e-.4).to_polygons()[0]);k=len(o);return M.batch_hull([plate(o,IX-1,x+.02),plate(i,IX-1,x+d)])
    return g(0,IX),g(.1,IX+T)
def dish(p,r0,r1,d=.2):
    y,z=p;f=lambda e,x:C.rev([(r0-e,-1),(r1+e,-1),(r1+e,0),(r1-.14+e,d),(r0+.14-e,d),(r0-e,0)],(x,y,z),(1,0,0),16);return f(0,IX),C.rev([(r0-.06,-1),(r1+.06,-1),(r1+.06,0),((r0+r1)/2,d+.04),(r0-.06,0)],(x,y,IX+T) if 0 else (IX+T,y,z),(1,0,0),16)
hole_up=fil([px(*q) for q in((256,612),(275,603),(425,606),(452,617),(482,737),(296,745),(288,735),(291,668),(262,650),(254,630))],[1.2,1.2,1.4,1.4,.9,.8,.6,1.2,1.4,1.2],4)
hole_fr=fil([px(*q) for q in((641,742),(652,703),(800,708),(829,836),(797,866),(684,875))],[2,2,1.3,1,1,2.2],5)
hole_lo=fil([(158.6,-33.2),(171.2,-33.2),(168.8,-42.3),(165.6,-44),(158.2,-43.6),(160.6,-38.4)],[1,1.3,1.2,1.2,1.2,1.2],4)
ov=C.disc_outline([(142.2,-23.8,1.75),(142.6,-25.0,1.75)],20)
a=math.atan2(7.6,2.4);mo=XS.circle(5,32).translate((111.5,-25))+XS.batch_hull([XS.circle(1.15,16).translate((111.5+math.cos(a)*q,-25+math.sin(a)*q)) for q in(3,7.0)])
mo=mo.offset(-.5,JT.Round,2,16).offset(.5,JT.Round,2,16)
sp=XS.circle(7.6,40).translate((97.8,-33));ih=C.cs(fil([(118,-10),(126.6,-10),(126.6,-5),(118,-5)],1.1,4))
beads=[bead([(128.5,-9.6),(147,-9.6)],2.0),bead([(152.6,-9.2),(166.5,-9.4)],2.0),bead([(150.2,-30.2),(174,-29.8)],2.2),bead([(148.8,-33.5),(146.8,-42.6)],2.2),bead([(113.5,-43.4),(134.5,-43.4)],2.2),bead([(153.2,-35),(151.4,-44.4)],2.2),
       bead([(122.5,-14.2),(147.6,-15.0)],2.2),bead([(146.6,-19.5),(148.4,-26.5)],2.2),bead([(99.5,-15.5),(103,-19.3)],1.9)]
beads+=[dish(HO[k]['at'][1:],a_,b_) for k,a_,b_ in(('reg_upper_1',1.55,2.2),('reg_upper_2',1.55,2.2),('rear_guide_upper',1.45,2.0),('stopper_front',1.7,2.3),('stopper_rear',1.7,2.3))]
B0=C.cut(body(0),[b[0] for b in beads])^C.union([S1,Bx((50,80,-60),(73.2,200,1.2))])
opens=[C.cs(q) if not isinstance(q,XS) else q for q in(hole_up,hole_fr,hole_lo,ov,mo,sp,ih)]
rims=[(plate(q.offset(T,JT.Miter,2)-q,IX+.02,IX+.62)) for i,q in enumerate(opens) if i not in(3,4)]
lat=C.cs(fil([(71.6,-16.0),(76.2,-16.0),(76.2,-23.8),(71.6,-23.8)],.9,4))+XS([[(60,-21.5),(73,-21.5),(73,-17.7),(60,-17.7)]])       # latch opening x 71.6..76.2, and the way in for the striker bar from the cabin side
lat=lat.offset(.3,JT.Round,2,16).offset(-.3,JT.Round,2,16)
void=C.cut(body(T),[b[1] for b in beads])
def slab_y(c,y0,y1):   # outline in x,z pushed along y
    return C.place(c.extrude(y1-y0),(0,y1,0),(0,-1,0),(1,0,0))
def screw(n,h=1.5):
    e=HO[n];p,d=A(e['at']),A(e['dir'],float)
    if 'slot' in e:
        a_,b_=e['slot'];r=min(a_,b_)/2;q=max(a_,b_)/2-r;u=A((0,1,0)) if a_>b_ else A((0,0,1));return C.hull(*[C.rod(p-d*h+u*s*q,p+d*h,r,14).translate((0,0,0)) if 0 else C.rod(p-d*h+u*s*q,p+d*h+u*s*q,r,10) for s in(-1,1)])
    return C.rod(p-d*h,p+d*h,e['d']/2,12)
HY,GR,CK=(-13.0,-37.0),(77.4,-20.6),(78.4,-26.0)         # hinge heights; grommet and stay in the front face (x,z)
pan=C.union([B0-void]+rims+[flange])
bosses=[]
for z in HY:bosses.append(C.hull(Bx((72.6,89.62,z-3.3),(79.2,89.86,z+3.3))))                       # reinforcement behind the hinges
bosses.append(Bx((71.46,133.3,-1.5),(71.62,187.0,1.15)))                                                  # turned-down edge of the slot
bosses.append(Bx((71.5,133.05,-1.5),(73.9,133.22,1.15)));bosses.append(Bx((71.5,186.95,-1.5),(73.9,187.1,1.15)))
pan=C.union([pan]+bosses)
pc=[plate(q,IX-1,IX+1.2) for q in opens]+[slab_y(lat,187.9,192)]
pc+=[screw(k) for k in HO if not k.startswith('handle') and k!='grommet']
pc+=[Bx((71.6,133.2,-.0),(73.82,186.95,3))]
pc+=[C.Y(88,92,GR[0],GR[1],1.45,24),slab_y(XS.square((1.5,2.5),True).translate(CK),88,92)]
pc+=[C.Y(88,92,x,z+s,.42,12) for z in HY for x,s in((77.2,2.1),(77.2,-2.1))]+[C.Y(88,92,CK[0],CK[1]+s,.33,14) for s in(-1.85,1.85)]
pc+=[C.hull(*[C.Z(-53,-48.2,75.6,y+s,.35,12) for s in(-1.1,1.1)]) for y in(104,126,157)]+[C.Z(-51,-46,72.6,173.5,.3,12)]
pc+=[C.rod((74,183.2,-34),(74,192,-42),1.0,24)]
pan=C.cut(pan,pc);C.paint(pan,'d_inner_smooth')
# ---------------------------------------------------------------- sash
gx=glass_x;QR=lambda z:GE(z)-2.5                                     # front edge of the front glass guide
so=np.array([(p[1],p[2]) for p in lib.spline([(0,99.0,-1.05),(0,105.5,4.9),(0,113.3,11.4),(0,120,16.9),(0,125.3,21.0),(0,129.8,24.1),(0,133.7,26.5),(0,137,28.0),(0,140,28.9),(0,144.6,29.5)],3.4)])
st=np.gradient(so,axis=0);st/=np.linalg.norm(st,axis=1)[:,None];sn=np.c_[st[:,1],-st[:,0]]        # to the inner edge
SW=3.0;SEC=[(0,-1.05),(.15,-1.2),(1.45,-1.2),(1.58,-1.08),(1.62,-.5),(2.86,-.45),(3.0,-.3),(3.0,.75),(2.86,.98),(2.55,1.1),(.45,1.1),(.15,.98),(0,.75)]
def srow(i):y,z=so[i];n=sn[i];return [(gx(z+n[1]*(SW-w))+t,y+n[0]*(SW-w),z+n[1]*(SW-w)) for w,t in SEC]
sash=C.loft([srow(i) for i in range(len(so))])
cutg=lambda s,a_,b_:plate([(QR(z_)+s,z_) for z_ in range(-10,46,5)]+[(200,45),(200,-10)],a_,b_)
sash=sash-cutg(0,50,95)
rowz=[-3,3,9,15,21,27,33,40]
bent=lambda a_,b_:C.loft([[(gx(z)+a_,70,z),(gx(z)+b_,70,z),(gx(z)+b_,200,z),(gx(z)+a_,200,z)] for z in rowz])
si=so+sn*(SW-.02);si=np.vstack([si[:1]-(si[1]-si[0])*2,si])                                                         # inner edge of the sash
UP=113.5
tri=C.cs([(103,-.9)]+[tuple(q) for q in si if q[0]<UP+3.2 and q[1]>-.3]+[(UP+3.2,-.9)])^XS([[(80,-.9),(UP,-.9),(UP,40),(80,40)]])
fill=(plate(tri)^bent(-.35,.35))+(plate(tri^XS([[(UP-1.0,.6),(UP,.6),(UP,40),(UP-1.0,40)]]))^bent(-1.2,1.1))
foot=C.union([S1^plate(olx.offset(-.03,JT.Round,2,16)^XS([[(a_,z0),(b_,-1.0),(b_,3),(a_,3)]]),x0,82) for a_,b_,z0,x0 in((90.6,101.5,-3.2,74.5),(101,118,-1.2,72.75),(103,118,-1.2,70.95))])
sash=C.union([sash-Bx((60,80,-60),(95,150,-1.0)),fill])
gsc=A((gx(26.8)-1.2,QR(26.8)-1.15,26.8));SCd=A((-1.,0,0))                   # screw of the front guide's tab
isc=int(np.argmin(np.abs(so[:,0]-133.0)));sc=A((gx((so[isc]+sn[isc]*.75)[1])-.45,*(so[isc]+sn[isc]*.75)))      # screw C of the weatherstrip, in the rebate
sash=sash-C.rod(gsc-SCd*1.2,gsc+SCd,.17,10)-C.rod(sc-SCd*1.1,sc+SCd,.17,10)
sash=C.paint(sash,'d_frame')
print({k:v.num_tri() for k,v in dict(skin=skin,hem=hem,ret=ret,flange=flange,paint=paint_,B0=B0,void=void,pan=pan,sash=sash,Bv=B0-void,rims=C.union(rims)).items()},[C.union([paint_,pan,sash]).simplify(t).num_tri() for t in(4e-4,1e-3,2e-3,4e-3,8e-3)])
shell=C.union([paint_,pan,foot,sash-foot]).simplify(6e-3)
o=add('door_shell',shell,'d_paint',ang=32)
# true normals of the skin on the painted outside, so reflections do not show the mesh
PF=np.linspace(0,len(PZ)-1,300)
@functools.lru_cache(None)
def fine(y):
    "profile at y, finely: smooth curve through its points, and its slope along the curve"
    P=prof(y);t=np.arange(len(P));d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=CubicSpline(d,P);u=np.interp(PF,t,d);return f(u),f(u,1)
def surf_n(x,y,z):
    y=round(y,2);P,D=fine(y);q=((P-(x,z))**2).sum(1);i=int(np.argmin(q));a,b=fine(round(y-.3,2))[0][i],fine(round(y+.3,2))[0][i];n=np.cross((D[i][0],0,D[i][1]),((b[0]-a[0])/.6,1,(b[1]-a[1])/.6));n=V(n).normalized();return (n if n.x>0 else -n),q[i]**.5
def true_normals(o):
    me=o.data;N=np.array([c.vector[:] for c in me.corner_normals]);pi=[i for i,q in enumerate(me.materials) if q.name.startswith('d_paint')][0];co_=np.array([v.co[:] for v in me.vertices]);n=0
    for f in me.polygons:
        if f.material_index!=pi:continue
        for l in f.loop_indices:
            x,y,z=map(float,co_[me.loops[l].vertex_index])
            if x<75.9 or z<-51.8:continue
            g,e=surf_n(x,y,z)
            if e<.05 and g.dot(f.normal)>.93:N[l]=g;n+=1
    me.normals_split_custom_set([tuple(v) for v in N]);print('normals set',n)
true_normals(o)
# ---------------------------------------------------------------- quarter glass and its seal
reg=C.cs([tuple(q) for q in si if q[0]<152]+[(200,28),(200,-9)])^XS([[(UP,1.2)]+[(QR(z_),z_) for z_ in(1.2,8,15,22,28,34,40)]+[(UP,40)]])
reg=max(reg.decompose(),key=lambda c:c.area());reg=reg.offset(-.4,JT.Round,2,20).offset(.4,JT.Round,2,20).simplify(.02)
qg=plate(reg.offset(-.55,JT.Round,2,24))^bent(-.2,.2)
ra=plate(reg.offset(0,JT.Round),50,95);ri=reg.offset(-1.15,JT.Round,2,24)
seal=C.union([(plate(reg-ri)^bent(-.62,.62)),plate(reg.offset(-.18)-reg.offset(-.95,JT.Round,2,24))^bent(-.8,.8)])-qg
add('door_quarter_glass',qg,'d_glass',ang=30);add('door_quarter_glass_weatherstrip',seal,'rubbersh',ang=40)
# ---------------------------------------------------------------- belt molding
MS=[(73.8,-.75),(73.62,-.7),(73.56,.8),(72.95,1.25),(72.72,1.62),(72.82,1.74),(73.15,1.72),(73.7,1.5),(74.2,1.38),(74.32,1.27),(74.3,1.16),(73.95,1.18),(73.8,1.1)]
yy=[138.1,138.3,152,187.4,187.6]
def mrow(y,i):
    s=.82 if i in(0,4) else 1;return [(73.8+(a_-73.8)*s,y,.5+(b_-.5)*(s if b_>1.2 else 1)) for a_,b_ in MS]
mo_=C.loft([mrow(y,i) for i,y in enumerate(yy)]);fr=C.loft([[(73.4,y,1.12),(73.4,y,1.34),(73.5,y,1.42),(74.1,y,1.36),(74.3,y,1.27),(74.3,y,1.12)] for y in(113.7,124,138.5)])
add('door_belt_molding',C.union([mo_-Bx((73.8,100,-5),(80,200,1.16)),fr]),'rubber',ang=40)
# ---------------------------------------------------------------- door weatherstrip
exec(open(os.path.join(H,'x_shell_seal.py')).read())
exec(open(os.path.join(H,'x_shell_hw.py')).read())
save('shell')
# ---------------------------------------------------------------- joints
def J(i,a,b,t,at,d,size,src,**k):JJ.append(dict(id='shell_'+i,a=a,b=b,type=t,at=[round(float(v),3) for v in at],dir=[round(float(v),3) for v in d],size=size,src=src,**k))
JJ=[];S_='door_shell';e_='estimate'
J('qseal',S_,'door_quarter_glass_weatherstrip','press',(gx(1.2),124,1.2),(0,0,1),[1.24,19],'manual 4098')
J('qglass','door_quarter_glass_weatherstrip','door_quarter_glass','press',(gx(1.75),124,1.75),(0,0,1),[.4,18],'manual 4098')
J('belt',S_,'door_belt_molding','press',(75.6,155,1.18),(0,0,1),[.5,60],e_)
J('strip',S_,'door_weatherstrip','press',(SX,150,-49),(-1,0,0),[1.0,1.0],'manual 4098')
J('strip_plate',S_,'door_weatherstrip','face',(SX,187.0,-5.2),(-1,0,0),[2.4,2.4],'manual 4098',bolts=['door_weatherstrip_clip'])
J('strip_clip',S_,'door_weatherstrip_clip','bolt',(SX,CL[1],CL[2]),(-1,0,0),.54,'manual 4098')
J('strip_screw',S_,'door_weatherstrip_screw','bolt',sc,(-1,0,0),.34,'manual 3076, 4098')
for n_,z in(('upper',HY[0]),('lower',HY[1])):J('hinge_'+n_,S_,'door_hinge_'+n_,'face',(76.6,FY,z),(0,-1,0),[4.0,6.0],e_,bolts=['door_hinge_bolts']);J('hinge_bolts_'+n_,'door_hinge_'+n_,'door_hinge_bolts','bolt',(77.2,FY-.42,z+2.1),(0,-1,0),.66,e_)
J('check',S_,'door_check','face',(cx,FY,cz),(0,-1,0),[2.0,4.9],e_,bolts=['door_check_bolts']);J('check_bolts','door_check','door_check_bolts','bolt',(cx,FY-.24,cz+1.85),(0,-1,0),.56,e_)
J('grommet_pillar','door_grommet','front_pillar_left','press',(gxx,PFY,gz),(0,1,0),[1.0,2.6],e_)
for n_,z in(('upper',HY[0]),('lower',HY[1])):J('pillar_hinge_'+n_,'front_pillar_left','door_hinge_'+n_,'face',(74.6,PFY,z),(0,1,0),[4.0,5.8],e_,bolts=['door_hinge_bolts']);J('pillar_bolts_'+n_,'front_pillar_left','door_hinge_bolts','bolt',(75.55,PFY,z+1.75),(0,1,0),.66,e_)
J('pillar_check','front_pillar_left','door_check','face',(cx,PFY,cz),(0,1,0),[1.5,3.8],e_,bolts=['door_check_bolts']);J('pillar_check_bolts','front_pillar_left','door_check_bolts','bolt',(cx,PFY,cz+1.45),(0,1,0),.56,e_)
J('grommet',S_,'door_grommet','press',(gxx,FY,gz),(0,-1,0),2.9,e_)
json.dump(JJ,open(os.path.join(ROOT,'spec/x_shell.json'),'w'),indent=1)
