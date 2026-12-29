"""Power steering gear: rack housing with pinion and valve housing, boots, inner ends of the tie rods (the suspension brings the rest), two cylinder pipes; two clamps; four bolts"""
from start import *
import ps_hoses as H
from csg import field,f_chain,f_rev,f_prism,smin,ball,hull,bolt,thread,basis,cs,prism,disc_outline
A=lambda *v:np.array(v,float)
un=lambda v:np.array(v,float)/np.linalg.norm(v)
# drawn with the rack's middle line at y 0; everything goes to its place in the car (DY) at the end, joints and hose ports are taken back by DY
DY=CM['rack_y'];car=lambda g:g.translate((0,DY,0));B=lambda i:A(*at(i))-A(0,DY,0)
Y0,Z0=0.,CM['rack_z'];C=lambda x:A(x,Y0,Z0)
SEATS=[at(f'subframe.steering_gear.{k}').x for k in(1,2)];RS=at('steering_gear.steering_gear_clamps.1').z-Z0      # 2.6: outside of the rubber bush
RT=2.2                                                    # rack tube
D=un((.2,.6,.77));F=un(np.cross((1,0,0),D));F=F if F[2]>0 else -F;E1=np.cross(D,F);E1=E1 if E1[0]<0 else -E1        # pinion axis; towards the front and up; inboard
PX=27.0;O=A(PX,1.0,-56.2);P=lambda t,e=0,f=0:O+D*t+E1*e+F*f
UF=un((0,-1,1))                                           # side of the tube on which the long pipe runs
def bent(ps,r,step=16):
    """straight runs with round bends of radius r (one number, or one per corner), like a tube out of a bender"""
    ps=[A(*p) for p in ps];o=[ps[0]]
    for i in range(1,len(ps)-1):
        a,b,c=ps[i-1:i+2];u,v=un(a-b),un(c-b);h=math.acos(np.clip(u@v,-1,1))/2;R=r[i-1] if isinstance(r,(list,tuple)) else r
        t=min(R/math.tan(h),.48*np.linalg.norm(a-b),.48*np.linalg.norm(c-b));R=t*math.tan(h);m=b+un(u+v)*R/math.sin(h);p,q=b+u*t,b+v*t;w=math.pi-2*h;n=max(2,int(math.degrees(w)/step)+1)
        for k in range(n+1):
            s=k/n;o.append(m+(math.sin((1-s)*w)*(p-m)+math.sin(s*w)*(q-m))/math.sin(w))
    return np.array(o+[ps[-1]])
def flare(p,d,r=.67):
    """flare nut from p along d, with the collar of the pipe"""
    d=un(d);return paint(union([rod(p-d*.1,p+d*.12,r*.8,18),rod(p+d*.1,p+d*.86,r,6),rod(p+d*.8,p+d*1.0,r*.78,18,r*.5)]),'zinc')
G=[]                                                      # everything of the gear
# ---------------- rack tube with its end, retaining collars beside the rubber
G.append(rod(C(-28.8),C(12),RT,32))
for x in(-27.6,):G.append(rev([(0,0),(RT+.1,0),(RT+.28,.15),(RT+.28,1.0),(RT+.1,1.15),(0,1.15)],C(x+.9),(1,0,0),32))
for x in(SEATS[1]-2.75,SEATS[1]+2.35):G.append(rev([(RT-.2,0),(RT+.12,0),(RT+.22,.1),(RT+.22,.3),(RT+.12,.4),(RT-.2,.4)],C(x),(1,0,0),32))
# ---------------- gear housing: one casting
def tubef(a,b,r,rd=.15):
    a,b=A(*a),A(*b);L=np.linalg.norm(b-a);return f_rev([(-r,rd),(r-rd,rd),(r-rd,L-rd),(-r,L-rd)],a,b-a,rd)
XB=30.9
it=[(tubef(C(9.4),C(XB),2.3,.12),.3),(tubef(C(9.4),C(10.6),2.72,.2),.3),(f_chain([C(17.2),C(22),C(28.6)],[2.35,2.62,2.62]),.7),
    (tubef(P(-1.05),P(4.55),2.2,.3),.8),(tubef(C(PX),C(PX)+F*3.35,2.12,.2),.8),
    (f_prism(disc_outline([(-2.6,0,.74),(0,0,2.25),(2.6,0,.74)],24),1.0,P(3.55),D,.88*E1+.475*F,.12),.35)]
for a in(-52,0,52,128,180,232):                           # ribs along the casting between the clamp and the pinion
    q=A(0,math.sin(math.radians(a)),math.cos(math.radians(a)));it.append((f_chain([C(17.0)+q*2.25,C(23.6)+q*2.72],.17),.22))
for k in(17.6,):it.append((tubef(C(k-.35),C(k+.35),2.62,.15),.25))
case=field(it,(8.8,-5.4,-59),(31.4,7.8,-49.5),.17,.045)
case=case-rod(P(4.48),P(6),1.75,40)
G.append(paint(case,'castdk'))
# ---------------- adjusting cover of the rack yoke with its locknut
c=C(PX);G+=[paint(union([rod(c+F*3.3,c+F*3.45,1.95,40),rod(c+F*3.4,c+F*4.05,2.0,6),rod(c+F*4.05,c+F*4.16,2.0,6,1.8)])-rod(c+F*4.0,c+F*4.4,1.62,40),'zinc'),
    paint(rod(c+F*3,c+F*4.0,1.7,40)+rod(c+F*3.9,c+F*4.5,1.52,40)+rod(c+F*4.5,c+F*4.6,1.52,40,1.42)-rod(c+F*4.0,c+F*5,.85,6),'steel')]
# ---------------- valve housing: casting with the two hose ports and the two pipe ports
pr,re=A(*H.PRESS)-A(0,DY,0),A(*H.RET)-A(0,DY,0);T1,T2=6.25,7.85
def web(p,r,h,t,w):                                       # port boss (upright, seat at p) and the neck that joins it to the housing
    m=p-A(0,0,h*.55);return [(tubef(p-A(0,0,h),p+A(0,0,.02),r,.08),.45),(f_chain([m,P(t)],[w,w*1.25]),.5)]
it=[(tubef(P(4.62),P(11.7),1.95,.2),.3),(tubef(P(4.62),P(5.45),2.25,.12),.3),(tubef(P(8.75),P(9.05),2.08,.1),.2),(tubef(P(6.72),P(6.98),2.08,.1),.2),
    (f_prism(disc_outline([(-2.6,0,.72),(0,0,2.2),(2.6,0,.72)],24),.85,P(4.6),D,.88*E1+.475*F,.12),.35)]
it+=web(pr,1.3,1.6,9.7,.8)+web(re,1.12,1.25,8.0,.72)
for t in(T1,T2):it.append((tubef(P(t,1),P(t,2.45),.98,.1),.4))
vh=field(it,(23.8,1.2,-55),(33.2,11,-45.5),.15,.04)
for p,r in((pr,1.35),(re,1.2)):vh=vh-rod(p,p+A(0,0,1.0),r+.35,28)      # machined seats
G.append(paint(vh,'castdk'))
G.append(paint(union([rod(p-A(0,0,.6),p,r,32) for p,r in((pr,1.27),(re,1.06))]),'alu'))
G.append(rod(P(4),P(5),1.7,32))
b=un(.88*E1+.475*F)
for s in(-1,1):                                           # two socket bolts
    p=P(5.45)+b*2.6*s;G.append(paint(rod(p-D*1.7,p+D*.05,.35,12)+rod(p,p+D*.54,.54,20)+rod(p+D*.53,p+D*.6,.54,20,.46)-rod(p+D*.25,p+D,.29,6),'zinc'))
# dust cover, input shaft with splines and the groove for the pinch bolt of the joint
G.append(paint(rev([(0,0),(1.72,0),(1.72,.25),(1.98,.25),(2.0,.35),(2.0,.75),(1.85,.95),(1.5,1.0),(1.42,1.25),(1.28,1.3),(1.2,1.7),(1.05,1.8),(0,1.8)],P(11.4),D,40),'rubber'))
sp=[((.76 if k%4 in(1,2) else .67)*A(math.cos(2*math.pi*k/80),math.sin(2*math.pi*k/80))) for k in range(80)]
sh=rod(P(12.8),P(13.7),.78,28)+prism(sp,2.6,P(13.6),D,E1)+rod(P(16.15),P(16.4),.66,28,.55)
sh=sh-rev([(.6,-.32),(1.2,-.32),(1.2,.32),(.6,.32)],P(15.1),D,28)
G.append(paint(sh,'steel'))
# ---------------- pipes from the valve to both ends of the cylinder
RP=.28;pi=lambda ps,r:pipe(bent(ps,r),RP,8,raw=True)
xo=-24.6;xi=4.0
G.append(rev([(0,0),(1.15,0),(1.0,.35),(.92,.5),(.92,1.28),(.86,1.34),(0,1.34)],C(xo)+UF*1.75,UF,28));q=C(xo)+UF*3.05;G.append(flare(q,UF))
p1,p2=P(T1,2.42),P(T2,2.42);G+=[flare(p1,E1),flare(p2,E1)]
u=C(0)+UF*3.72;U_=lambda x:A(x,u[1],u[2])
long_=[q+UF*.5,C(xo)+UF*4.75,C(-22.9)+UF*4.75,U_(-21.7),U_(19.6),A(21.9,1.9,-52.25),p1+E1*1.9,p1+E1*.5]
yf=Y0-3.52
short=[A(xi,yf,Z0),A(9.0,yf,Z0),A(10.6,yf,-54.6),A(20.9,yf,-54.6),A(22.6,-2.7,-52.3),A(23.3,2.2,-51.0),p2+E1*1.7,p2+E1*.5]
G+=[paint(pi(long_,[.9,.9,1.5,2,1.6,1.1]),'steel'),paint(pi(short,[1.5,1.5,1.6,1.8,2,1.1]),'steel')]
fr=A(0,-1,0);b0=C(xi)                                     # banjo at the inner end of the cylinder, bolt and two washers
G+=[rev([(0,0),(1.25,0),(1.05,.4),(.98,.55),(.98,1.12),(0,1.12)],b0+fr*1.85,fr,28),paint(rod(b0+fr*2.95,b0+fr*3.09,.86,28),'brass'),paint(rod(b0+fr*3.07,b0+fr*3.97,.82,28),'zinc'),paint(rod(b0+fr*3.95,b0+fr*4.09,.86,28),'brass'),bolt(b0+fr*4.08,fr,.76)]
# ---------------- rubber bushes: round, with square shoulders on the flats of the carrier, on the tube for good; lips beside the brackets
for x in SEATS:
    o=[(RS*math.cos(a)*(.976 if abs(math.cos(a))>.5 else 1),RS*math.sin(a)) for a in np.radians(np.arange(-20,201,10))]+[(-RS*.976,-1.98),(-1.7,-1.98)]+[(RS*math.cos(q),RS*math.sin(q)) for q in np.radians(np.arange(-130,-49,10))]+[(1.7,-1.98),(RS*.976,-1.98)]
    g=prism(o,4.4,C(x)-A(2.2,0,0),(1,0,0),(0,1,0))
    o=[((RS+.3)*math.cos(a),(RS+.3)*math.sin(a)) for a in np.radians(np.arange(-12,193,12))]
    for d in(-2.2,1.62):g=g+prism(o,.58,C(x)+A(d,0,0),(1,0,0),(0,1,0),.12)
    G.append(paint(g,'rubber'))
# ---------------- boots, bands, tie rods, tie-rod ends
def mid(s,x):k=max(0,(abs(x)-31.5)/25.5);return A(s*abs(x),Y0-1.5*k,Z0+.4*k)
def bellows(s,pts,n=28):
    a=np.arange(n)*2*math.pi/n;return csg.loft([mid(s,x)+r*(np.cos(a)[:,None]*A(0,1,0)+np.sin(a)[:,None]*A(0,0,1)) for x,r in pts])
for s,x0 in((1,29.7),(-1,27.7)):
    x1=x0+1.7;xe=41.0;N=10;pt=[(x0,2.3),(x0,2.56),(x0+.12,2.62),(x0+.42,2.62),(x0+.5,2.52),(x0+.95,2.52),(x0+1.03,2.62),(x0+1.4,2.62)]
    w=(xe-x1)/N;ro=lambda x:2.92 if x<x1+3 else 2.92-.75*((x-x1-3)/(xe-x1-3))**1.4
    for k in range(N):
        a=x1+k*w;R=ro(a+w/2);v=R-.62
        pt+=[(a+.03,v),(a+.12*w,v),(a+.38*w,R-.07),(a+.56*w,R),(a+.74*w,R-.07)]
    pt+=[(xe-.02,1.55),(xe+.1,1.35),(xe+.25,1.14),(xe+.35,1.08),(xe+1.0,1.08),(xe+1.08,1.16),(xe+1.25,1.16),(xe+1.33,1.08),(xe+1.33,.6)]
    G.append(paint(bellows(s,pt),'rubber'))
    ax=A(s,0,0);m=C(s*(x0+.72));n_=un(A(0,-.72,.7));tn=np.cross(ax,n_)   # wire wound round the boot, ends twisted
    G.append(paint(rev([(2.45,-.17),(2.66,-.12),(2.6,0),(2.66,.12),(2.45,.17)],m,(1,0,0),36),'steel'))
    tw=[m+n_*(2.5+.16*k)+(ax*math.cos(k*1.25)+tn*math.sin(k*1.25))*.09 for k in range(9)];tv=[m+n_*(2.5+.16*k)-(ax*math.cos(k*1.25)+tn*math.sin(k*1.25))*.09 for k in range(9)]
    G+=[paint(pipe(t,.085,6,2),'steel') for t in(tw,tv)]
    e=mid(s,57)-mid(s,40);e=un(e);b=mid(s,xe+.68)                       # spring band on the small end, two ears
    G.append(paint(rev([(.98,-.3),(1.17,-.3),(1.17,.3),(.98,.3)],b,e,32),'clamp'))
    ref=un(A(0,.2,1));t_=np.cross(e,ref)
    for k in(-1,1):G.append(paint(prism([(-.26,-.07),(.26,-.07),(.26,.07),(-.26,.07)],.75,b+ref*1.08+t_*k*.24,ref+t_*k*.35,e),'clamp'))
    q=lambda x:mid(s,x)
    rd=union([rod(q(40),q(45.4),.72,24),rod(q(45.4),q(45.7),.72,24,.62)])
    for k in(-1,1):rd=rd-prism([(-.55,-1),(.55,-1),(.55,1),(-.55,1)],1,q(44.3)+t_*0+ref*k*.58 if k>0 else q(44.3)-ref*.58,ref*k,e)
    G+=[paint(rd,'steel'),thread(q(45.5),q(47.6),.62,.25,'steel',12)]
if '--count' in sys.argv:
    for i,g in enumerate(G):print(i,g.num_tri(),[round(v,1) for v in g.bounding_box()])
gear=make('steering_gear',car(union(G).simplify(.002)),'metalblk')
# ---------------- clamps: pressed U with feet and a bead
TH=.35;ZF=at('subframe.steering_gear_bolts.1').z-TH          # foot plane
def strap(t0,t1,rise,yo,w,xc):
    """section of the bracket between offsets t0 and t1 from its inside, width w"""
    k=[(yo,ZF),(RS+1.0,ZF)]                                   # inside line, one half: foot, bend, leg, arc
    o=[]
    def off(t):
        L=[(yo,ZF+t)];rb=.12+(TH-t) if t<=TH else .12-(t-TH)*.5;cy,cz=RS+TH+.12,ZF+TH+.12
        L+=[(cy-rb*math.sin(a),cz-rb*math.cos(a)) for a in np.radians(np.arange(0,91,15))]
        L+=[((RS+t)*math.cos(a),Z0-ZF+ZF+(RS+t)*math.sin(a)) for a in np.radians(np.arange(0,90.1,6))];return L
    a,b=off(t0),off(t1);h=a+b[::-1];full=a+[(-y,z) for y,z in a[::-1]][1:]+[(-y,z) for y,z in b]+b[::-1][1:]
    return prism(full,w,(xc-w/2,Y0,0),(1,0,0),(0,1,0))
CL=[];BO=[];N=0
for x in SEATS:
    g=strap(0,TH,0,5.15,3.1,x)
    plan=union([prism(disc_outline([(-4.1,-.35,.95),(-4.1,.35,.95),(-2.4,-.4,.95),(-2.4,.4,.95)]+[(4.1,-.35,.95),(4.1,.35,.95),(2.4,.4,.95),(2.4,-.4,.95)],20),9,(x,Y0,-60),(0,0,1),(0,1,0))])
    g=g^plan
    bead=strap(TH-.1,TH+.15,0,3.35,.8,x)-M.cube((2,20,2),True).translate((x,Y0,ZF+1.0-1));g=g+bead
    for s in(-1,1):g=g-rod((x,Y0+4.1*s,ZF-1),(x,Y0+4.1*s,ZF+1),.57,24)
    CL.append(g)
clamps=make('steering_gear_clamps',car(union(CL).simplify(.002)),'metalblk')
for k in range(1,5):
    p=B(f'subframe.steering_gear_bolts.{k}');BO.append(bolt(p+A(0,0,.045),(0,0,1),.8,washer=1.22)+paint(rod(p-A(0,0,1.5),p+A(0,0,.1),.5,16),'zinc')+thread(p-A(0,0,2.4),p-A(0,0,1.4),.5,.25,'zinc',12))
bolts_=make('steering_gear_bolts',car(union(BO)),'zinc')
for o in(gear,clamps,bolts_):o.data.calc_loop_triangles();print(o.name,'triangles',len(o.data.loop_triangles))
save('steering_gear',[gear,clamps,bolts_])
