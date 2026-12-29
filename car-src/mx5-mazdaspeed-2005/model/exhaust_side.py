"""Exhaust manifold, its heat shield, joint pipe, front oxygen sensor and catalytic converter. Pages 2008 and 5677 (drawings).
Estimated: runner curves, wall and flange thickness, bolt sizes, rib and bead shapes, sensor plug position, converter length."""
from csg import *
import anchors
import turbo_side as T
from anchors import at
HX=at('cylinder_head.exhaust_manifold').x;FX=HX+.12;PY=(8.0,17.0,26.0,35.0);PZ=-14.45                                                       # head face, port centres
# nine studs, as on the gasket of page 2008: four above, four below, one between ports 2 and 3
HOLES=[(5.1,-11.5),(15.2,-11.4),(27.1,-11.4),(36.8,-11.6),(5.1,-17.4),(12.2,-17.6),(30.7,-17.6),(36.9,-17.4),(21.6,-14.45)]
FT=np.array(tuple(at('exhaust_manifold.turbocharger')))+(0,0,.1);OUTZ=FT[2]                                      # turbo flange, follows the turbocharger
# ---------------- numbers to adjust when better photos come (all in car cm)
LOG=[(14.2,8.5,-14.7),(15.2,11.8,-14.8),(15.55,16,-15.0),(15.8,20,-15.3),(16.7,23.6,-16.0),(18.6,26.8,-17.8),(19.9,28.6,-20.4),(20.0,28.8,-23.0)]   # one arched body, front to turbo
REAR=[(FX,35.0,PZ),(13.6,34.8,-14.6),(15.6,33.4,-15.2),(17.6,31.0,-17.0),(19.4,29.4,-19.6)]             # rear port joins from behind
# shield bolts: a point near each and the way its head faces; the seat is found on the pressed surface
TOPB=((14.3,11.8),(14.9,31.2))
SIDEB=(((15.8,-17.0),(1,-.08,.12)),((34.4,-14.6),(1,.12,.25)),((30.2,-20.6),(1,0,.1)))                 # (y, z), outward direction
# heat shield, upper pressing: chains of (x, y, z, radius) that it is blown over; EDGE = its lower rim (y, z)
SH_FRONT=[(13.9,11.7,-12.7,2.5),(15.4,15.4,-13.0,2.7),(15.3,18.2,-13.2,2.9)];SH_FRONT_LOW=[(17.0,15.9,-17.2,2.75),(16.6,17.6,-17.6,2.8)]
SH_REAR=[(14.6,21.5,-12.6,3.0),(16.1,25.0,-12.0,3.4),(17.0,29.0,-11.9,3.75),(17.1,32.7,-11.9,3.6)]
SH_REAR_LOW=[(18.3,26.0,-17.6,3.6),(20.1,29.0,-19.6,4.3),(20.0,31.4,-19.6,4.2),(18.6,33.0,-15.5,3.75)]
EDGE=[(5,-12.0),(11.6,-12.0),(13.0,-18.6),(17.9,-18.9),(19.3,-15.6),(22.6,-15.6),(24.6,-18.8),(27.0,-20.9),(28.6,-21.7),(31.6,-21.7),(33.4,-19.4),(35.2,-16.6),(40,-16.0)]
# lower pressing over the turbine housing and the front of the joint pipe: rim (y, z) and depth points (y, z, x)
LOW=[(25.7,-34.9),(26.2,-31.0),(28.0,-29.0),(27.6,-25.6),(27.0,-21.5),(28.2,-20.3),(32.2,-20.0),(35.2,-21.2),(38.2,-26.6),(42.8,-35.0),(46.3,-43.0),(44.2,-51.3),(42.2,-51.6),(35.6,-39.6),(30.2,-36.2)]
LOWX=[(28.6,-23.0,26.7),(27.6,-20.6,26.3),(32,-20.4,25.9),(29.5,-26,28.3),(32.3,-26,28.3),(32.3,-32.5,28.3),(28.6,-29.5,28.2),(34.2,-32,28.0),(33,-36.5,27.4),(27.2,-32.6,27.1),(26,-34.8,26.9),(36.2,-28.4,26.8),(35.2,-28.2,26.9),(37.2,-28.6,26.6),(36.2,-29.6,26.8),(36.2,-27.2,26.8),(35.0,-22,25.6),(40.5,-34,25.2),(40.5,-42.8,25.2),(46,-43,24.7),(43.5,-51,24.9),(37,-39,26.4)]
LOWB=((36.2,-28.4),(40.2,-42.4))                                                                        # its two bolts on the joint pipe (y, z); the other two sit on the turbine housing (turbo_side.BOSS)
# joint pipe centre line from the turbocharger to its lower flange
JPATH=[(20.3,35.3,-30.1),(20.6,38.0,-31.0),(21.0,41.3,-35.0),(20.9,44.6,-40.8),(20.4,49.2,-46.4)];JO=np.array((19.8,54.4,-51.6));JD=np.array((-.08,.72,-.69));JD/=np.linalg.norm(JD)
def oval(w,h,y=0,z=0,n=24):return disc_outline([(y-(w-h)/2,z,h/2),(y+(w-h)/2,z,h/2)],n)
def ch(c):return [p[:3] for p in c],[p[3] for p in c]
def smooth(c,n=3):
    q=spline([p[:3] for p in c],n);return f_chain(q,np.interp(np.linspace(0,len(c)-1,len(q)),range(len(c)),[p[3] for p in c]))
def pressed():
    return [(smooth(SH_FRONT),.1),(smooth(SH_FRONT_LOW),1.8),(smooth(SH_REAR),1.8),(smooth(SH_REAR_LOW),2.2),(f_chain([(12.4,14,-14.5),(12.4,33,-15)],3.0),1.2),
            (f_chain([(17.6,26.2,-8.6),(18.4,31.5,-8.4)],.4),.7)]
def seat(p,d,items,t=.17,deep=.45):
    """where the ray p + d*s leaves the pressed surface; the bolt seat lies a little inside it"""
    d=np.array(d,float);d/=np.linalg.norm(d);s=np.arange(0,14,.02);q=np.array(p,float)+s[:,None]*d;D=None
    for f,k in items:v=f(q);D=v if D is None else smin(D,v,k)
    return q[np.nonzero(D<0)[0][-1]]-d*(deep+t),d
_P=pressed()
POST=[seat((x,y,-13),(0,0,1),_P) for x,y in TOPB];SIDE=[seat((16.5,y,z),d,_P) for (y,z),d in SIDEB]          # underside of the sheet at each bolt
def manifold():
    lg=spline(LOG,5);L=len(lg)-1;w=np.interp(np.linspace(0,1,L+1),[0,.12,.45,.7,1],[2.05,2.35,2.45,2.7,2.45])
    re=spline(REAR,5);b=[(f_scroll(lg,w,(1,0,0),.84),.1),(f_scroll(re,np.linspace(1.75,2.3,len(re)),(1,0,0),.9),1.6)]
    for y in PY[:3]:b.append((f_scroll(spline([(FX,y,PZ),(13.2,y+.2,PZ-.1),(15.0,y+.8,PZ-.6)],4),np.linspace(1.5,1.9,9),(0,1,0),1.15),1.3))
    ins=lambda p,k:np.array(p,float)+(np.array(k,float)-np.array(p,float))
    for (p,d) in POST:b.append((f_chain([p-d*.3,(p[0]+.3,p[1],-15.0)],[.8,1.15]),.7))
    for (p,d),t in zip(SIDE,((15.6,15.9,-15.6),(15.6,33.2,-15.4),(20.2,29.6,-20.0))):b.append((f_chain([p-d*.3,t],[.75,1.15]),.7))
    b+=[(f_chain([(13.2,36.0,-14.6),(13.5,39.6,-14.6)],1.0),.7)]                                           # exhaust gas recirculation port
    for s in(-1,1):
        for t in(-1,1):b.append((f_chain([(FT[0]+s*1.9,FT[1]+t*1.9,-21.6),(FT[0]+s*1.0,FT[1]+t*1.0,-18.8)],.5),.7))      # webs down to the flange corners
    for y,z in HOLES[:-1]:b.append((f_chain([(FX+.7,y,z),(FX+.7,y,PZ)],[.85,.9]),.45))
    g=field(b,(11.2,3,-24),(24.6,42,-7.5),.13)
    g=cut(g,[X(8,FX,21,-15,40,8),Z(-30,OUTZ,FT[0],FT[1],12,8),Y(40.1,45,13.5,-14.6,1.6,12)]+[X(FX+1.2,14.45,y,z,.95,24) for y,z in HOLES]+[rod(p,p+d*3,1.5,24) for p,d in SIDE+POST])
    # head flange: port plates joined by a thin rail, round ears at the studs
    pl=[prism(oval(6.9,5.0,y,PZ),1.25,(FX,0,0),(1,0,0),(0,1,0),.08) for y in PY]+[prism(oval(33.4,2.6,21.4,PZ),1.0,(FX,0,0),(1,0,0),(0,1,0),.08)]
    pl+=[hull(X(FX,FX+1.22,y,z,.92,24),X(FX,FX+1.05,y+(.7 if y<6 else -.5 if y>36 else 0),PZ+(1 if z>-14 else -1),1.5,24)) for y,z in HOLES[:-1]]+[X(FX,FX+1.22,21.6,PZ,1.15,24)]
    sq=disc_outline([(s*2.62,t*2.62,.9) for s in(-1,1) for t in(-1,1)],24);pl.append(prism(sq,1.25,FT,(0,0,1),(1,0,0),.08))
    g=paint(union([g]+pl),'iron')
    cu=[paint(prism(oval(3.5,2.5,y,PZ),1.6,(FX-.4,0,0),(1,0,0),(0,1,0)),'bore') for y in PY]+[paint(X(5,FX,21,-15,40,8),'castdk'),paint(Z(-30,OUTZ,FT[0],FT[1],12,8),'castdk'),paint(Z(-24,OUTZ+1.6,FT[0],FT[1],1.9,40),'bore')]
    ex=[]
    for y,z in HOLES:ex.append(nut((FX+1.2,y,z),(1,0,0),.62,.36))
    ex.append(paint(rev([(0,0),(1.02,0),(1.02,.35),(.8,.4),(.8,.5),(0,.5)],(13.5,40.05,-14.6),(0,1,0),32),'steel'));ex.append(paint(Y(40.5,41.0,13.5,-14.6,.62,6),'steel'))
    for x,y in((s*2.62+FT[0],t*2.62+FT[1]) for s in(-1,1) for t in(-1,1)):ex.append(paint(Z(OUTZ,OUTZ+1.3,x,y,.4,16),'steel'))
    # gasket strip that shows between flange and head
    ga=union([prism(oval(7.1,5.2,y,PZ),FX-HX,(HX,0,0),(1,0,0),(0,1,0)) for y in PY]+[prism(oval(33.6,2.9,21.4,PZ),FX-HX,(HX,0,0),(1,0,0),(0,1,0))]+[X(HX,FX,y,z,.94,20) for y,z in HOLES]);ga=cut(ga,[prism(oval(3.5,2.5,y,PZ),1.0,(11.2,0,0),(1,0,0),(0,1,0)) for y in PY])
    ga2=prism(disc_outline([(s*2.62,t*2.62,.95) for s in(-1,1) for t in(-1,1)],24),.1,FT,(0,0,-1),(1,0,0))
    lines=paint(pipe([p+np.array((r*.84-.02,0,0)) for i,(p,r) in enumerate(zip(lg,w)) if 2<i<L*.62],.07,6,raw=True),'iron')
    return union([cut(g,cu),paint(ga,'steel'),paint(ga2,'steel'),lines]+ex)
def cups(g,solid,seats,mat='shield',t=.17,r=1.12):
    """pressed dishes: the sheet steps in to a flat seat at each bolt. Returns sheet and bolts."""
    ex=[]
    for p,d in seats:
        well=rod(p-d*.02,p+d*4,r,36,r+1.4);cup=rod(p,p+d*4,r+t,36,r+t+1.4);g=cut(g,[cup])
        g=union([g,cut(cup,[rod(p+d*t,p+d*4.1,r,36,r+1.4)])^solid]);g=cut(g,[rod(p-d,p+d,.42,20)]);ex.append(bolt(p+d*t,d,.55))
    return g,ex
def relief(rim,pts,t=.17,step=.3,rnd=.9,lip=.35):
    """a pressed panel seen from the side: rim outline (y, z), depth x through pts. Edge turned in."""
    from scipy.interpolate import RBFInterpolator
    P=np.array(pts,float);h=RBFInterpolator(P[:,:2],P[:,2],kernel='thin_plate_spline',smoothing=.15)
    c=cs(rim).offset(-rnd,m.JoinType.Round,2,40).offset(rnd,m.JoinType.Round,2,40);R=np.array(rim);lo=R.min(0)-1;n=((R.max(0)+1-lo)/step).astype(int)+2
    G=np.stack(np.meshgrid(*[np.arange(k)*step for k in n],indexing='ij'),-1).reshape(-1,2)+lo;H=h(G);N=len(G)
    # vertical bead and a raised field, as pressed into the real sheet
    for a,b_,w,k in (((29.2,-34.2),(34.6,-34.6),1.1,.3),((39.4,-35.5),(43.4,-44.0),1.5,.4),((42.3,-47.6),(43.6,-44.0),1.2,.3)):
        a=np.array(a);b_=np.array(b_);e=b_-a;u=np.clip((G-a)@e/(e@e),0,1);q=np.linalg.norm(G-a-u[:,None]*e,axis=1);H=H+k*np.clip(1.6*(1-(q/w)**2),0,1)
    def slab(x0,x1):
        v=np.vstack([np.c_[H+x0,G],np.c_[H+x1,G]]);f=[]
        I=np.arange(N).reshape(n);a,b,c_,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel()
        f+=[np.c_[a,c_,b],np.c_[a,d,c_],np.c_[a,b,c_]+N,np.c_[a,c_,d]+N]
        ring=np.concatenate([I[:,0],I[-1,1:],I[-2::-1,-1],I[0,-2:0:-1]]);r2=np.roll(ring,-1);f+=[np.c_[ring,ring+N,r2+N][:,[0,2,1]],np.c_[ring,r2+N,r2][:,[0,2,1]]]
        f=np.vstack(f);vol=(np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()
        if vol<0:f=f[:,::-1]
        g=M(m.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
    full=c.to_polygons()[0];inn=c.offset(-t,m.JoinType.Round,2,40).to_polygons()[0];ex=lambda q:prism(q,40,(5,0,0),(1,0,0),(0,1,0))
    g=union([slab(0,t)^ex(full),cut(slab(-lip,t)^ex(full),[ex(inn)])]);big=slab(-6,t)^ex(full)
    return g,big,lambda y,z:float(h(np.array([[y,z]]))[0])
def lower_seats():
    """bolts of the lower panel: two on the turbine housing, two on the joint pipe"""
    return [(np.array(p,float)+T.SHIFT,np.array((1.,0,0))) for p,d,l in T.BOSS[:2]]+[(np.array((x,y,z)),np.array((1.,0,0))) for (y,z),x in zip(LOWB,(26.3,24.7))]
def shield():
    big=(10.5,6.4,-24);end=(26.6,39,-6);lvl=lambda o:field(_P,big,end,.14,.012,o)                     # o: how far inside the pressed surface
    A,B,C=lvl(0),lvl(.17),lvl(-.38);px=lambda q:prism(q,30,(0,0,0),(1,0,0),(0,1,0))
    under=lambda k:px([(5,-40)]+[(y,z+k) for y,z in EDGE]+[(40,-40)][:1]) 
    side=X(5,12.0,21,-12,40,8);egr=hull(Y(34.6,45,13.4,-14.6,2.3,28),Y(34.6,45,10,-18,3,20))
    lo,hi_=under(0),under(.16)
    rim=cut(C^hi_,[lo,side]);rim2=cut(C^X(12.0,12.16,21,-12,40,8),[lo])
    inb=place(cs([(5,13.2),(14.3,13.2),(16.4,17.2),(17.4,19.4),(20.6,20.6),(21.2,26),(5,26)]).extrude(60),(0,-5,0),(0,1,0),(1,0,0))   # (x, -z) open towards the engine
    g=cut(union([cut(A,[lo,side]),rim,rim2]),[B,egr,inb,pipe([(9,35.4,PZ)]+REAR[1:4],2.55,20,4),X(11,13.4,35.0,PZ,3.45,32)]);g=max(g.decompose(),key=lambda s:s.volume())
    g,ex=cups(g,cut(A,[lo,side]),list(SIDE)+list(POST))
    p,bigp,h=relief(LOW,LOWX);p,e2=cups(p,bigp,lower_seats())
    return union([paint(g,'shield'),paint(p,'shield')]+ex+e2)
# ---------------- behind the turbocharger. Drawn in the turbocharger's frame (S0 = its shift) up to its flange, in car cm after that
S0=T.SHIFT;CX,CZ=T.AX+S0[0],T.AZ+S0[2];Y0=43.72+S0[1];WX,WZ=T.WG[0]+S0[0],T.WG[2]+S0[2];SD_=[(x+S0[0],z+S0[2]) for x,z in T.STUD]
TRI=[(3.55*math.cos(a),3.55*math.sin(a)) for a in(math.pi/2,math.pi*7/6,math.pi*11/6)]
SB=np.array((18.0,40.6,-28.6));SDIR=np.array((-.5,.35,.8));SDIR/=np.linalg.norm(SDIR)                       # front oxygen sensor seat
def joint_pipe():
    p=spline(JPATH+[JO-JD*.3],6);sb,sd=SB,SDIR;ls=[s for s in lower_seats()[2:]]
    df=disc_outline([(0,0,3.0),(WX-CX,WZ-CZ,1.85)],56);b=[(f_prism(df,1.9,(CX,Y0+1.78,CZ),(0,-1,0),(1,0,0),.3),.1),(f_chain(p,np.interp(np.linspace(0,1,len(p)),[0,.35,1],[2.8,2.95,2.5])),1.2),(f_chain([(WX-.3,Y0+.2,WZ),(22.8,38.0,-32.2),(21.9,40.6,-35.6)],[1.85,1.8,1.5]),1.1),
       (f_chain([sb-sd*.2,sb-sd*2.6],1.05),.6)]                                                              # sensor boss
    for q,d in ls:
        k=p[np.argmin(np.linalg.norm(p-q,axis=1))];e=(k-q)/np.linalg.norm(k-q);b.append((f_chain([q-d*.3,q-d*1.1,q+e*(np.linalg.norm(k-q)-1.5)],[.75,.75,1.0]),.8))
    g=field(b,(14.5,34.6,-54),(27,57.5,-25.5),.14)
    g=cut(g,[Y(28,Y0,20,-30,16,8),place(M.cube((14,14,8),True).translate((0,0,4)),JO,JD),rod(sb,sb+sd*3,1.6,12)]+[rod(q,q+d*3,1.5,16) for q,d in ls])
    df=disc_outline([(0,0,3.2),(WX-CX,WZ-CZ,2.0)],56)
    fl=[prism(df,1.0,(CX,Y0+1,CZ),(0,-1,0),(1,0,0),.06)]+[hull(Y(Y0+.08,Y0+.94,x,z,.8,20),Y(Y0+.08,Y0+.94,CX+(x-CX)*.5,CZ+(z-CZ)*.5,1.2,20)) for x,z in SD_]+[Y(Y0,Y0+1,x,z,.86,28) for x,z in SD_]
    fl.append(prism(disc_outline([(x,y,1.0) for x,y in TRI]+[(0,0,3.0)],28),1.1,JO,-JD,(1,0,0),.08))
    g=paint(union([g]+fl),'iron')
    cu=[paint(hull(Y(Y0-1,Y0+1.5,CX,CZ,2.5,40),Y(Y0-1,Y0+1.5,WX,WZ,1.35,24)),'bore'),paint(rod(JO-JD*2.2,JO+JD,2.1,40),'bore'),rod(sb-sd*1.2,sb+sd,.72,24)];ex=[]
    ga=[paint(cut(union([prism(df,.12,(CX,Y0,CZ),(0,-1,0),(1,0,0))]+[Y(Y0-.12,Y0,x,z,.9,24) for x,z in SD_]),[hull(Y(Y0-1,Y0+1,CX,CZ,2.5,40),Y(Y0-1,Y0+1,WX,WZ,1.35,24))]),'steel')]
    g=cut(g,cu+[Y(Y0-1,Y0+1.3,x,z,.45,16) for x,z in SD_])
    nu=[cut(nut((x,Y0+1,z),(0,1,0),.62,.36),[Y(Y0,Y0+1.7,x,z,.355,14)]) for x,z in SD_]
    return union([g]+ga+nu+ex),sb,sd
def sensor(sb,sd,mid=((13.9,44.0,-24.2),(11.0,47.2,-28.2)),a=(9.4,49.6,-31.55),fl=1,foot=None):
    """foot: joint on the gearbox where the bracket of the plug is bolted on"""
    a=np.array(a)
    q=lambda h:sb+sd*h;g=[paint(union([rod(q(-1.15),q(.05),.7,24),rod(q(.02),q(.18),1.0,28),rod(q(.15),q(1.0),1.1,6),rod(q(1.0),q(1.12),.85,24),rod(q(1.1),q(3.3),.66,28),rod(q(3.3),q(3.55),.66,28,.5)]),'steel'),
       paint(union([rod(q(2.35),q(2.5),.72,28),rod(q(2.8),q(2.95),.72,28)]),'steel'),paint(rod(q(3.45),q(4.3),.5,20,.36),'rubber')]
    e=q(4.2)
    w=pipe([e-sd*.2,e+sd*.9,*mid,a],.27,12,10);g.append(paint(w,'loom'))
    g.append(paint(union([pad3(a,(1.5,2.6,1.1)),pad3(a+np.array((0,1.7,0)),(1.75,1.3,1.35)),pad3(a+np.array((0,.6,.62*fl)),(.5,1.4,.25))]),'plastic'))
    g.append(paint(union([pad3(a+np.array((0,.6,-.75*fl)),(1.2,2.6,.2)),pad3(a+np.array((0,1.6,-1.0*fl)),(.5,.6,.7))]),'zinc'))
    if foot:
        f=np.array(anchors.at(foot));n=np.array(anchors.axis(foot));p=a+np.array((0,1.6,-1.25*fl));s=p-f;s-=n*(s@n);s/=np.linalg.norm(s);w=np.cross(n,s)*.5;k=[f+s*.55+n*.13,p]      # flat strip from the foot to the clip of the plug
        g.append(paint(union([rod(f-n*.12,f+n*.25,.85,24),rod(f+n*.2,f+n*.65,.5,6),hull(*[ball(c+w*e,.12,8) for c in k for e in(-1,1)])]),'zinc'))
    return union(g)
def pad3(c,s,r=.14):
    c=np.array(c);h=np.array(s)/2;return hull(*[ball(c+(h-min(r,h.min()*.95))*np.array(k),min(r,h.min()*.95),8) for k in((i,j,l) for i in(-1,1) for j in(-1,1) for l in(-1,1))])
C0=np.array((19.45,60.6,-54.3));AXC=np.array((-.1,1,.0));AXC/=np.linalg.norm(AXC)                          # catalytic converter: front of the case and its direction
RD=np.array((-.42,0,.9));RD/=np.linalg.norm(RD);RS=C0+AXC*13.6+RD*5.2                       # rear sensor seat
def converter():
    s=JO+JD*.12;pt=[s,s+JD*2.0,(19.55,58.6,-54.15),(19.5,60.0,-54.3),C0+AXC*.3]
    g=[paint(pipe(pt,2.35,28,7),'steel')]
    fl=prism(disc_outline([(x,y,1.0) for x,y in TRI]+[(0,0,2.9)],28),.9,s,JD,(1,0,0),.06);R=basis(-JD,(1,0,0))
    R2=basis(JD,(1,0,0));g.append(paint(fl,'castiron'));g.append(paint(prism(disc_outline([(x,y,1.05) for x,y in TRI]+[(0,0,3.0)],28),.12,JO,JD,(1,0,0)),'steel'))
    g.append(paint(rod(s+JD*.85,s+JD*1.15,2.62,28,2.36),'weld'))
    for x,y in TRI:
        # the joint pipe flange is laid out against the pipe direction, so one axis flips
        w=JO+basis(-JD,(1,0,0))@np.array((x,y,0));g+=[paint(rod(w-JD*1.75,w+JD*1.1,.36,16),'steel'),nut(w+JD*1.02,JD,.66,.36)]
    c0=C0;ax=AXC
    body=[(2.35,-.4),(2.5,.1),(2.5,.4),(3.3,1.4),(4.2,2.4),(4.5,3.0),(4.5,15.6),(4.3,16.2),(3.2,17.6),(2.45,18.6),(2.35,19.2),(2.35,22.4),(0,22.4),(0,-.4)]
    g.append(paint(rev(body,c0,ax,56),'steel'))
    # pressed heat shield halves: long bosses, side seam
    sh=rev([(4.85,3.2),(4.85,16.2),(4.66,16.5),(4.5,16.5),(4.5,2.9),(4.66,2.9)],c0,ax,56);rb=[]
    B=basis(ax,(1,0,0))
    for a in np.radians((55,125,235,305)):rb.append(hull(*[ball(c0+ax*d+B@np.array((math.cos(a),math.sin(a),0))*4.6,.42,10) for d in(4.4,15.2)]))      # long pressed ribs
    for h in(5.6,9.6,13.6):
        for s_ in(-1,1):e=B@np.array((s_*5.12,0,0));u_=np.cross(ax,e);u_/=np.linalg.norm(u_);rb.append(rod(c0+ax*h+e-u_*.24,c0+ax*h+e+u_*.24,.26,12))                 # rivets in the seam
    se=[hull(*[rod(c0+ax*h+B@np.array((s_*4.8,0,0)),c0+ax*h+B@np.array((s_*5.35,0,0)),.14,8) for h in(3.4,16.0)]) for s_ in(-1,1)]
    g.append(paint(union([sh]+rb+se),'shield'))
    g.append(paint(rod(RS-RD*1.0,RS,1.05,24),'steel'))
    # hanger strap to the gearbox, one bolt
    h=lambda x,y,z,r:X(x,x+.35,y,z,r,20)
    arm=[(17.15,57.8,-53.8,.8),(17.15,60.4,-54.0,.8)],[(14.2,59.4,-52.2,.8)],[(8.3,59.6,-50.0,1.05)]                         # two feet on the pipe, one bolt on the gearbox
    g.append(paint(union([hull(*[h(*q) for q in arm[0]],h(*arm[1][0])),hull(h(*arm[1][0]),h(*arm[2][0])),X(8.03,8.7,59.6,-50.0,1.05,24)]),'steel'));g.append(bolt((8.7,59.6,-50.0),(1,0,0),.62))
    e=c0+ax*22.4;hb=[(0,0,2.75),(3.7,0,1.0),(-3.7,0,1.0)]
    fl=cut(prism(disc_outline(hb,28),.9,e,-ax,(1,0,0),.06),[rod(e+B@np.array((s_*3.7,0,0))-ax*2,e+B@np.array((s_*3.7,0,0))+ax,.5,18) for s_ in(-1,1)])
    g.append(paint(fl,'castiron'));g=cut(union(g),[paint(rod(e-ax*3,e+ax,2.05,32),'bore')])
    return g
def parts():
    j,sb,sd=joint_pipe();c=converter()
    return [('exhaust_manifold',manifold(),'iron'),('exhaust_heat_shield',shield(),'shield'),('joint_pipe',j,'iron'),('oxygen_sensor_front',sensor(sb,sd,foot='gearbox.oxygen_sensor_front'),'steel'),('catalytic_converter',c,'steel'),('oxygen_sensor_rear',sensor(RS,RD,((12.6,73.4,-44.6),(9.5,71.4,-44.9)),(6.2,70.6,-45.04)),'steel')]
if __name__=='__main__':
    for n,g,_ in parts():print(n,g.num_tri(),[round(x,2) for x in g.bounding_box()],[round(s.volume(),2) for s in g.decompose()])
