"""Power mirror, inside of the head: arm, actuator, drive pins, pivot plate, glass holder, glass.
Everything is modelled in the glass frame (u outboard, v up, w towards the driver, 0 = glass face) and put into M at the end."""
from mx import *
import manifold3d as m3
J=m3.JoinType.Round;T=np.c_[np.array(GU),np.array(GV),np.array(GN),np.array(GC)]
def put(s):return s.transform(T)
def loc(p):d=V(p)-GC;return np.array([d.dot(GU),d.dot(GV),d.dot(GN)])
W0=-1.7;P0=loc(PV);PD=np.array([PA.dot(GU),PA.dot(GV),PA.dot(GN)])                        # pivot ball depth; folding axis
def ax(h):return P0+PD*h
def pr(o,w0,w1,bev=0):return csg.prism(o,w1-w0,(0,0,w0),(0,0,1),(1,0,0),bev)              # outline in (u,v), between two depths
def sec(c,w0,w1):return c.extrude(abs(w1-w0)).translate((0,0,min(w0,w1)))
def cyl(u,v,r,w0,w1,n=24,r2=-1):return Man.cylinder(w1-w0,r,r2,n).translate((u,v,w0))
def spin(P,u=0,v=0,n=48):return csg.cs(P).revolve(n).translate((u,v,0))                    # P = (radius, depth w)
def octo(h,c,r=.15):return max(csg.cs([(h,h-c),(h-c,h),(c-h,h),(-h,h-c),(-h,c-h),(c-h,-h),(h-c,-h),(h,c-h)]).offset(-r,J).offset(r,J,2,16).to_polygons(),key=len)
def rnd(P,r,n=16):return csg.cs(P).offset(-r,J,2,n).offset(2*r,J,2,n).offset(-r,J,2,n)
def rect(u,v,a,b,t=0):
    c=m3.CrossSection.square((a,b),True);return (c.rotate(t) if t else c).translate((u,v))
def diag(k):return (k[0]*2**-.5,k[1]*2**-.5)
CORN=[(1,1),(-1,1),(-1,-1),(1,-1)]
def dbox(k,d0,d1,half,w0,w1,off=0):
    "block in a corner: d = distance from the middle along the diagonal, half = half its length across, off = moved across"
    a=diag(k);b=(-a[1],a[0]);q=[(a[0]*d+b[0]*(t+off),a[1]*d+b[1]*(t+off)) for d,t in((d0,-half),(d1,-half),(d1,half),(d0,half))];return pr(q,w0,w1)
def rib(a,b,top,base,th=.17):
    "upright wall from a to b (u,v); top and base = lists of (share of the way, depth)"
    a=np.array([*a,0.]);b=np.array([*b,0.]);L=np.linalg.norm(b-a);x=(b-a)/L;P=[(t*L,w) for t,w in top]+[(t*L,w) for t,w in base][::-1]
    g=csg.cs(P).extrude(th).translate((0,0,-th/2));return g.transform(np.c_[x,(0,0,1.),np.cross(x,(0,0,1.)),a])
def phillips(p,r,h,n=18):
    "pan head on the seat p, facing +w, with a cross recess"
    u,v,w=p;d=spin([(0,w),(r,w),(r,w+.3*h),(r*.93,w+.62*h),(r*.7,w+.88*h),(r*.36,w+h),(0,w+h)],u,v,n);a=.95*r
    x=[Man.batch_hull([Man.cube((a*1.25,.27*r,.01),True).rotate((0,0,t)).translate((u,v,w+h+.01)),Man.cube((a*.6,.2*r,.01),True).rotate((0,0,t)).translate((u,v,w+.3*h))]) for t in(35,125)];return csg.cut(d,x)
AXC=lambda h0,h1,r,n=48:csg.rod(ax(h0),ax(h1),r,n)
S1,S2,S3=(-1.75,1.75),(-1.4,-2.76),(2.45,2.25);SEATS=[S1,S2,S3];PINO,PINL=PINS['outer'],PINS['lower'];PP=[PINO,PINL]
PLUG=(-.24,0,.24)                                     # wires of the plug behind the actuator (mirror_c ends them at u -1.5, v -1.5, w -4.55)
EARS=[(4.35,1.55),(4.25,-1.95)]
# ---------------------------------------------------------------- arm
SIDE=np.array([PD[1],-PD[0],0]);SIDE/=np.linalg.norm(SIDE);FR=np.cross(PD,SIDE);FR=FR if FR[2]>0 else -FR
def q(h,s,f):return ax(h)+SIDE*s+FR*f                                                          # round the tube: height, outboard, towards the driver
# room round the folding axis inside the housing's neck (measured on mirror_a), every 30 degrees from outboard over the driver's side
ROOM={.25:[1.46,2.1,3,3,2.7,1.9,1.74,2.15,3,3,2.6,1.55],1:[1.48,2.15,3,3,2.65,1.88,1.74,2.15,3,3,2.7,1.52],2:[1.8,3,3,3,2.45,1.84,1.74,2.15,3,3,3,1.94],3:[3,3,3,2.7,2.2,1.79,1.69,2.1,3,3,3,3],4:[3,3,3,2.35,1.95,1.69,1.64,2.05,3,3,3,3],4.65:[3,3,3,2.25,1.8,1.59,1.59,1.95,3,3,3,3]}
def tube():
    from scipy.interpolate import CubicSpline
    A=np.arange(48)*2*math.pi/48;K=sorted(ROOM);R=[]
    lim=[np.interp(np.degrees(A),np.arange(13)*30,ROOM[k]+ROOM[k][:1]) for k in K];lim=[np.minimum.reduce([np.roll(l,i) for i in(-1,0,1)]) for l in lim]
    for h,r in((.25,1.80),(.3,1.86),(.58,1.86),(.64,1.80),(.66,1.7),(1.1,1.7),(1.6,1.7),(2.1,1.7),(2.6,1.7),(3.1,1.7),(3.6,1.7),(4.1,1.7),(4.55,1.7),(4.6,1.66)):
        l=np.array([np.interp(h,K,[x[i] for x in lim]) for i in range(48)]);rr=np.clip(np.minimum(r,l-.12),1.36,9);rr=np.minimum.reduce([np.roll(rr,i) for i in range(-3,4)])
        for _ in range(9):rr=(np.roll(rr,1)+2*rr+np.roll(rr,-1))/4
        R.append([q(h,rr[i]*math.cos(A[i]),rr[i]*math.sin(A[i])) for i in range(48)])
    # mouth as in the photo: the driver's half lower than the back half, with a step on each side
    return csg.cut(csg.loft(R),[csg.hull(*[csg.rod(q(4.3,a,f),q(5.2,a,f),.02,6) for a in(-2.6,2.6) for f in(.25,3)]),csg.hull(*[csg.rod(q(4.05,a,f),q(5.2,a,f),.02,6) for a in(.9,2.6) for f in(-.1,.3)]),csg.hull(*[csg.rod(q(4.05,a,f),q(5.2,a,f),.02,6) for a in(-.9,-2.6) for f in(-.1,.3)])])
def slope(u0,w0,u1,w1,up):
    "everything in front of (up) or behind a plane that slants along u"
    n=np.array([-(w1-w0),0,u1-u0],float);n/=np.linalg.norm(n);n=n if (n[2]>0)==up else -n;return csg.rod((u0,0,w0),np.array([u0,0,w0])+n*9,30,6)
def arm():
    O=octo(3.72,1.5,.3);I=octo(3.42,1.4,.22)
    dish=csg.union([pr(O,-4.0,-2.92),pr(octo(3.86,1.56,.34),-3.08,-2.86,.05),csg.hull(pr(O,-4.02,-3.98),pr(octo(3.45,1.45,.3),-4.27,-4.25))])
    web=rnd([(-3.3,2.32),(-5.4,2.17),(-7.9,.5),(-9.05,-1.6),tuple(ax(3.4)[:2]),tuple(ax(1.6)[:2]),(-9.6,-2.6),(-3.2,-2.84)],.12);band_=web-web.offset(-.18,J)
    up=csg.cs([(-3.62,1.5),(-3.62,4),(-10,4),(-10,-1.9),(-8.75,-1.9),(-7.3,.2)]);low=csg.cs([(-3.62,-2.2),(-3.62,-4),(-10.6,-4),(-10.6,-2.2)])
    B=[sec(web,-3.17,-2.95),csg.cut(sec(band_^up,-5,-2.74),[slope(-3.6,-4.42,-9,-3.75,False)]),csg.cut(sec(band_^low,-3.1,-1),[slope(-3.6,-2.86,-8.6,-1.95,True)])]
    # front: two diagonal ribs and a step beside the tube
    B+=[rib((-3.6,.35),(-9.4,-1.6),[(0,-2.9),(.83,-1.95),(1,-1.5)],[(0,-3.1),(1,-3.1)]),rib((-3.6,.05),(-9.6,-2.4),[(0,-2.9),(.83,-1.95),(1,-1.4)],[(0,-3.1),(1,-3.1)]),
        rib((-7.0,.85),(-8.3,-1.5),[(0,-2.86),(1,-2.86)],[(0,-3.0),(1,-3.0)],.3)]
    # back: the fan of ribs
    B+=[rib((3.2,.45),(-10.2,-2.75),[(0,-4.24),(.3,-4.62),(.52,-4.75),(1,-3.45)],[(0,-4.1),(.51,-4.1),(.52,-3.0),(1,-3.0)]),
        rib((3.2,.45),(-3.75,2.2),[(0,-4.24),(.5,-4.56),(1,-4.4)],[(0,-4.1),(1,-4.1)]),
        rib((1.4,-2.75),(-9.3,-1.5),[(0,-4.2),(.25,-4.55),(.46,-4.7),(1,-3.6)],[(0,-4.1),(.46,-4.1),(.47,-3.0),(1,-3.0)]),
        rib((-1.6,-3.0),(-9.8,-2.42),[(0,-4.2),(.25,-4.5),(1,-3.3)],[(0,-4.1),(.24,-4.1),(.25,-3.0),(1,-3.0)])]
    # tube on the folding axis with its collar, and the lug
    B+=[tube(),csg.hull(csg.rod(q(.76,.75,.8),q(.76,.75,2.05),.44,24),csg.rod(q(1.3,.75,.8),q(1.3,.75,2.05),.44,24),csg.rod(q(1.0,-.2,.8),q(1.0,-.2,1.55),.5,16)),csg.rod(q(1.03,.75,1.9),q(1.03,.75,2.13),.33,24,.3),
        csg.hull(csg.rod(q(1.5,.75,1.0),q(1.5,.75,1.98),.1,10),csg.rod(q(2.7,.75,1.0),q(2.7,.75,1.45),.1,10))]
    # ears for the housing
    for u,v in EARS:B+=[pr(csg.disc_outline([(u,v,.42),(u-1.1,v+.12*(1 if v<0 else -1),.62)],32),-3.72,-3.42,.04),cyl(u,v,.34,-3.9,-3.3,24)]
    # bosses behind the actuator screws
    for u,v in SEATS:B.append(cyl(u,v,.34,-4.75,-4.1,20,.4))
    # cable clip on the upper edge: two posts and a hook between them, the wires lie across
    x0,y0=-4.55,2.2
    B+=[pr([(x0+.62,y0-.25),(x0+.62,y0+.3),(x0-.62,y0+.3),(x0-.62,y0-.25)],-3.17,-2.95)]
    for d in(-.5,.5):B.append(csg.hull(csg.rod((x0+d,y0+.18,-3.1),(x0+d,y0+.18,-2.25),.12,12),csg.rod((x0+d,y0+.0,-3.1),(x0+d,y0+.0,-2.75),.1,12)))
    B+=[csg.rod((x0,y0+.2,-3.1),(x0,y0+.2,-2.3),.09,12),csg.hull(csg.ball((x0,y0+.2,-2.26),.12,12),csg.ball((x0,y0+.36,-2.3),.08,10))]
    b=csg.union([dish]+B)
    C=[pr(I,-3.98,-2.7),AXC(-1,6,1.25),csg.rod(q(1.03,.75,1.4),q(1.03,.75,2.6),.16,16)]
    C+=[cyl(u,v,.2,-4.5,-3,16) for u,v in EARS]+[cyl(u,v,.135,-5.2,-3.5,16) for u,v in SEATS]
    C+=[pr([(-2.06,-1.82),(-.94,-1.82),(-.94,-1.18),(-2.06,-1.18)],-4.6,-3.5)]                # window for the plug of the actuator
    return csg.cut(b,C)
# ---------------------------------------------------------------- actuator
def actuator():
    lo=[pr(octo(3.24,1.32,.2),-3.95,-2.62,.05),pr(octo(3.3,1.34,.2),-3.3,-3.18),pr(octo(3.12,1.27,.2),-2.7,-2.32,.05),pr(octo(2.98,1.35,.25),-2.4,-2.1,.05)]
    ringb=spin([(0,-3.4),(1.5,-3.4),(1.5,-1.95),(1.46,-1.84),(1.36,-1.77),(1.0,-1.77),(0,-1.77)],n=56)
    B=lo+[ringb]
    for s in range(4):
        for d in(-.33,.33):
            g_=Man.cube((.5,.3,.7),True).translate((1.66,d,-2.23));B.append(g_.rotate((0,0,90*s)))
    for u,v in PP:B+=[spin([(0,-3),(.66,-3),(.66,-2.2),(.62,-2.12),(.5,-2.08),(0,-2.08)],u,v,32)]
    for (u,v),l in((S3,3.12),(S2,3.2)):B.append(pr(csg.disc_outline([(u,v,.47),(u*.8,v*.8,.55)],28),-3,-2.12,.03)^pr(octo(l,1.3,.2),-3.5,-2))
    # stiffening ribs on the shoulder and two mould pads
    for x in(-1.9,-1.1,.9,1.7):B.append(Man.cube((.09,.5,.12),True).translate((x,2.45,-2.08)))
    B+=[pr([(1.2,-1.5),(2.3,-1.5),(2.3,-2.3),(1.9,-2.7),(1.2,-2.7)],-2.2,-2.04,.03)]
    b=csg.union(B)
    C=[Man.sphere(1.14,56).translate((0,0,W0))]
    for u,v in PP:C+=[cyl(u,v,.3,-3.55,-1,24),cyl(u,v,.4,-2.16,-1,24,.44)]
    for u,v in SEATS:C+=[cyl(u,v,.17,-4.5,-2,16),cyl(u,v,.33,-2.5,-1.5,24)]
    B2=csg.paint(csg.cut(pr([(-2.0,-1.76),(-1.0,-1.76),(-1.0,-1.24),(-2.0,-1.24)],-4.86,-3.8,.04),[cyl(-1.5+d,-1.5,.118,-5,-4.5,12) for d in PLUG]),'metalblk')
    b=csg.cut(b,C)
    post=csg.cut(csg.union([cyl(0,0,.3,-3.1,-2.52,24)]),[cyl(0,0,.15,-3.5,-2,16)])
    b=csg.cut(csg.union([b,post]),[cyl(0,0,.15,-3.45,-2,16)])
    seal=csg.cut(pr(octo(3.38,1.37,.2),-2.98,-2.7,.05),[pr(octo(3.2,1.3,.2),-3.2,-2.5)])
    return csg.union([B2,csg.cut(b,[pr(octo(3.38,1.37,.2),-2.98,-2.7,.05)-pr(octo(3.2,1.3,.2),-3.2,-2.5)]),csg.paint(seal,'rubber')])
def act_screws():
    o=[]
    for u,v in SEATS:o+=[phillips((u,v,-2.49),.27,.19),csg.thread((u,v,-4.7),(u,v,-2.45),.13,.34,'zinc',8)]
    return csg.union([csg.paint(csg.union(o),'zinc')])
# ---------------------------------------------------------------- drive pins
WB=-1.45                                              # depth of the ball centres
def pin(u,v):
    P=[(0,-3.4),(.2,-3.4),(.24,-3.34)]
    for i in range(4):w=-3.3+i*.2;P+=[(.27,w+.04),(.27,w+.1),(.22,w+.15)]
    P+=[(.24,-2.4),(.24,-1.98),(.15,-1.86),(.14,-1.72)]
    a0=math.asin(.14/.3);P+=[(.3*math.sin(a),WB-.3*math.cos(a)) for a in np.linspace(a0,math.pi,8)];P[-1]=(0,WB+.3)
    return spin(P,u,v,16)
# ---------------------------------------------------------------- pivot plate
DB=3.98;RB=.14;WBAR=-1.27                             # the bars in the corners
def plate():
    B0,F0=-1.45,-1.3;full=csg.cs(octo(3.5,1.15,.05));fr_=csg.cs(octo(2.86,.95,.25))
    B=[sec(full,B0,F0)]
    B+=[sec(csg.cs(octo(2.86,1.0,.3))-csg.cs(octo(2.7,.94,.26)),B0,-1.04)]                                # inner frame wall
    edge=sec(full-full.offset(-.13,J),B0,-1.16);B.append(edge)
    # lattice in the four corners, inside the frame
    reg=csg.cs(octo(2.75,.96,.26))-m3.CrossSection.circle(1.8,48);L=[]
    for t in(45,-45):
        for k in range(-5,6):
            if k==0:continue
            c=rect(0,k*.8+(.4 if k<0 else -.4),9,.12,t);L.append(c)
    lat=m3.CrossSection.batch_boolean(L,m3.OpType.Add)^reg;keep=m3.CrossSection.batch_boolean([rect(k[0]*2.05,k[1]*2.05,2.5,2.5) for k in CORN],m3.OpType.Add)
    B.append(sec(lat^keep,B0,-1.1))
    for s in range(4):                                                                                     # walls beside the slots
        for d in(-.79,.79):B.append(Man.cube((1.75,.1,.4),True).translate((1.95,d,-1.25)).rotate((0,0,90*s)))
    B.append(spin([(1.0,B0),(1.86,B0),(1.86,-1.12),(1.8,-1.06),(1.2,-1.06),(1.12,-1.12),(1.0,-1.16)],n=48))                      # flat ring
    B=[csg.cut(csg.union(B),[cyl(u,v,.78,F0,0,28) for u,v in PP])]
    B.append(csg.cut(csg.hull(cyl(*S2,.5,B0,-1.06,24),cyl(S2[0],-3.4,.5,B0,-1.06,24)),[pr([(-4,-6),(4,-6),(4,-3.5),(-4,-3.5)],-3,0)]))
    B.append(pr([(-.55,2.9),(.55,2.9),(.55,3.32),(-.55,3.32)],B0,-1.24,.03))
    # sockets
    for u,v in PP:
        B.append(spin([(0,-1.58),(.5,-1.58),(.56,B0),(.8,B0),(.8,-1.09),(.76,-1.04),(.68,-1.04),(.64,-1.09),(.6,-1.18),(.5,-1.2)]+[(.5*math.sin(a),WB+.5*math.cos(a)) for a in np.linspace(1.05,0,6)],u,v,28))
        B.append(Man.cube((.34,.09,.08),True).rotate((0,0,20)).translate((u,v,-.95)))
    b=csg.union(B);C=[]
    for k in CORN:C.append(dbox(k,3.34,4.6,.52,-2,0))
    for s in range(4):                                                                                     # slots
        c=[(1.2,-.42),(1.38,-.62),(1.78,-.62),(1.78,.62),(1.38,.62),(1.2,.42)];C.append(pr(c,-2,0).rotate((0,0,90*s)))
    C+=[cyl(*S1,.5,-2,0,28),csg.hull(cyl(*S2,.4,-2,0,24),cyl(S2[0],-4,.46,-2,0,24)),cyl(0,0,1.02,-2.9,0,48)]
    C+=[Man.sphere(.33,24).translate((u,v,WB)) for u,v in PP]+[cyl(u,v,.3,-1.7,WB,24,.3) for u,v in PP]
    b=csg.cut(b,C)
    A=[csg.cut(spin([(.49,B0),(.62,B0),(.62,-1.08),(.58,-1.04),(.49,-1.04)],*S1,28),[pr(octo(1.0,.4),-3,-2.9)])]
    for s in range(4):A.append(Man.cube((.64,.2,.16),True).translate((1.49,0,-1.34)).rotate((0,0,90*s)))
    for k in CORN:                                                                                         # bar, and the ears that hold it
        a=np.array(diag(k));c=np.array((-a[1],a[0]));p=a*DB
        A.append(csg.rod((*(p-c*.62),WBAR),(*(p+c*.62),WBAR),RB,14))
        for s in(-1,1):
            e=p+c*s*.68;A.append(csg.hull(cyl(*(e+a*.0),.15,B0,-1.12,12),cyl(*(e+a*.2-c*s*.0),.09,B0+.03,-1.16,10),cyl(*(e-a*.45),.12,B0,-1.12,12)))
    # pivot: ball ring, hub and six small ribs, all round the ball centre
    R=1.10;sph=[(R*math.sin(a),W0-R*math.cos(a)) for a in np.linspace(math.asin(.93/R),math.pi/2,6)]
    A.append(spin(sph+[(1.1,-1.06),(1.06,-1.02),(.97,-1.02),(.93,-1.06)],n=48))
    A.append(spin([(.34,-2.4),(.62,-2.52),(.7,-2.5),(.7,-1.2),(.66,-1.16),(.58,-1.16),(.56,-1.2),(.56,-2.26),(.34,-2.26)],n=32))
    for i in range(6):
        t=60*i+15;A.append(csg.cs([(.62,-2.35),(.8,-2.3),(1.0,-1.95),(1.0,-1.2),(.62,-1.2)]).extrude(.1).translate((0,0,-.05)).rotate((90,0,0)).rotate((0,0,t)))
        A.append(csg.rod((.93*math.cos(math.radians(t)),.93*math.sin(math.radians(t)),-1.6),(.93*math.cos(math.radians(t)),.93*math.sin(math.radians(t)),-1.13),.085,8))
    A.append(csg.cut(spin([(1.0,B0),(1.25,B0),(1.25,-1.2),(1.0,-1.2)]),[pr([(1.2,-.62),(1.38,-.62),(1.38,.62),(1.2,.62)],-2,0).rotate((0,0,90*s)) for s in range(4)]))
    return csg.union([b]+A)
HD=-1.52
def pivot_screw():
    h=csg.paint(csg.union([phillips((0,0,HD),.3,.22,28),csg.thread((0,0,-3.4),(0,0,HD+.05),.14,.24,'steel',8)]),'steel')
    cup=csg.paint(spin([(.13,HD-.07),(.13,HD),(.34,HD),(.46,HD+.07),(.52,HD+.06),(.52,HD+.01),(.38,HD-.07)],n=28),'steel')
    a=np.linspace(0,1,4*9+1);z=HD-.055-(a*.62);sp=csg.pipe([(.4*math.cos(t*8*math.pi),.4*math.sin(t*8*math.pi),w) for t,w in zip(a,z)],.045,5,raw=True)
    return csg.union([h,cup,csg.paint(sp,'steel')])
# ---------------------------------------------------------------- glass holder, glass
import mx;GS=ring(mx._K,4)
def inset(d,n=24):return csg.cs(GS).offset(-d,J,2,n)
def band(prof):
    "closed ring that follows the glass outline; prof = (distance outward, depth)"
    P=np.array(GS);t=np.roll(P,-1,0)-np.roll(P,1,0);n=np.c_[t[:,1],-t[:,0]];n/=np.linalg.norm(n,axis=1)[:,None]
    if (n*P).sum()<0:n=-n
    K=len(P);k=len(prof);v=np.array([[*(P[i]+n[i]*d),w] for i in range(K) for d,w in prof]);f=[]
    for i in range(K):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;c,d=((i+1)%K)*k+j,((i+1)%K)*k+(j+1)%k;f+=[(a,b,d),(a,d,c)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g_=Man(m3.Mesh64(v,f.astype('uint64')));assert not g_.is_empty(),g_.status();return g_
def ridge(P,w0,w1,th=.14):
    "low wall along open points (u,v)"
    return csg.union([csg.hull(cyl(*a,th/2,w0,w1,8),cyl(*b,th/2,w0,w1,8)) for a,b in zip(P,P[1:])])
def holder(hooks=True):
    bk,ft=-.42,-.21;op=csg.cs(octo(3.02,1.3,.12))
    B=[sec(inset(.12)-op,bk,ft)]
    B.append(band([(-.235,-.02),(-.2,.03),(-.12,.05),(-.05,.02),(-.012,-.06),(-.012,-.2),(-.05,-.32),(-.13,-.42),(-.3,-.48),(-.42,-.46),(-.46,-.4),(-.235,-.21)]))
    fo=(csg.cs(octo(3.88,1.1,.18))^inset(.46)).offset(-.3,J,2,16).offset(.3,J,2,16);B.append(sec(fo-fo.offset(-.2,J,2,16),bk-.02,-1.0));B.append(sec(fo.offset(.1,J,2,16)-fo.offset(-.3,J,2,16),bk-.1,ft))
    B.append(sec((csg.cs(octo(3.16,1.34,.14))-op),bk-.12,ft))                                             # lip round the opening
    # ridges on the back: long wall down the inboard side, teardrop at the outer end, step on the inboard side
    B.append(ridge([(-3.77,-2.7),(-3.95,-3.6),(-4.0,-4.55)],-.75,ft));B.append(ridge([(3.77,-2.7),(3.77,-3.7)],-.75,ft))
    B.append(ridge([tuple(q) for q in csg.spline([(3.9,-2.35),(5.3,-1.9),(6.2,-1.2),(6.45,-.4),(6.1,.5),(5.0,1.6),(3.9,2.3)],3)],-.52,ft,.1))
    B.append(cyl(-4.75,-4.2,.24,-.6,ft,16));B.append(cyl(-7.75,1.3,.12,-.56,ft,12))
    tab=csg.cs([(-3.7,1.05),(-4.7,1.05),(-4.7,.7),(-4.95,.7),(-4.95,-.45),(-4.4,-.45),(-4.2,-.75),(-3.7,-.75)]);B.append(sec(tab-tab.offset(-.18,J),-.9,ft))
    b=csg.union(B)
    b=csg.cut(b,[sec(tab.offset(-.18,J)+rect(-3.6,.15,.6,.75),-1.2,bk+.06),cyl(-4.75,-4.2,.11,-1,-.3,12)])
    A=[]
    for k in CORN:
        gi,go=DB-RB-.02,DB+RB+.02;w1=ft-.1;we=-1.5
        for o in(-.24,.24):
            A.append(dbox(k,gi-.16,gi,.15,we,w1,o))                                                        # two inner fingers
            A.append(dbox(k,gi-.32,gi-.1,.045,-1.0,w1,o))                                                  # rib behind each finger
        A.append(dbox(k,go,go+.15,.4,we+.04,w1))                                                            # outer jaw
        A.append(dbox(k,gi-.05,go+.05,.4,-1.09,w1) )                                                        # seat on the bar
        A.append(dbox(k,gi-.4,go+.24,.5,bk-.16,w1))
        if hooks:
            for o in(-.24,.24):
                a=diag(k);c=(-a[1],a[0]);d=gi-.01;p=[a[0]*d+c[0]*o,a[1]*d+c[1]*o]
                A.append(csg.rod((p[0]-c[0]*.15,p[1]-c[1]*.15,-1.44),(p[0]+c[0]*.15,p[1]+c[1]*.15,-1.44),.05,8))
    tape=csg.paint(sec(csg.cs(octo(3.1,1.33,.12)),-.3,-.215),'tapegrey')
    arcs=[]
    for a0,c in((0,(0,1.75)),(180,(0,-1.75)),(-90,(1.75,0))):                                              # round marks pressed into the tape
        arcs.append(ridge([(c[0]+1.0*math.cos(math.radians(a0+t)),c[1]+1.0*math.sin(math.radians(a0+t))) for t in range(0,181,20)],-.325,-.25,.05))
    arcs=csg.paint(csg.union(arcs),'tapegrey')
    return csg.union([csg.cut(csg.union([b]+A),[sec(csg.cs(octo(3.1,1.33,.12)),-.3,-.1)]),tape,arcs])
def glass():
    c=inset(.25,32);i=inset(.28,32);return csg.union([sec(c,-.2,-.03),sec(i,-.2,0)])
# ---------------------------------------------------------------- build
newmat('tapegrey',(74,74,72),.9,0,'cast',.5,uvs=.5)
def main():
    fresh();S={'arm':arm(),'actuator':actuator(),'actuator_screws':act_screws(),'pin_outer':pin(*PINO),'pin_lower':pin(*PINL),'pivot_plate':plate(),'pivot_screw':pivot_screw(),'glass_holder':holder(),'glass':glass()}
    M_={'arm':'plastic','actuator':'cream','actuator_screws':'zinc','pin_outer':'nylon','pin_lower':'nylon','pivot_plate':'nylon','pivot_screw':'steel','glass_holder':'plastic','glass':'mirror'}
    Og={'arm':PV,'actuator':AC,'actuator_screws':AC,'pin_outer':g(*PINO,-2.08),'pin_lower':g(*PINL,-2.08),'pivot_plate':BC,'pivot_screw':g(0,0,HD),'glass_holder':GC,'glass':GC}
    for k,s in S.items():
        s=s.simplify(2e-4);S[k]=s;n=len([c for c in s.decompose() if c.volume()>0]);print(f'{k:16s} pieces {n}');make('mirror_'+k,put(s),M_[k],Og[k])
    check();tests(S);return S
def tilt(s,x,y):return s.translate((0,0,-W0)).rotate((x,y,0)).translate((0,0,W0))
def vol(a,b):return max(0,(a^b).volume())
def tests(S):
    print('--- overlaps at rest (cm3)');K=list(S)
    for i,a in enumerate(K):
        for b in K[i+1:]:
            x=vol(S[a],S[b])
            if x>1e-6:print(f'  {a} / {b}: {x:.5f}')
    print('--- glass off along +GN');h0=holder(False);L=[S[k] for k in('pivot_plate','pivot_screw','actuator','arm','pin_outer','pin_lower','actuator_screws')]
    for d in(0,.1,.3,.6,1,1.6,3):print(f'  moved {d}: without hooks {sum(vol(h0.translate((0,0,d)),s) for s in L):.5f}  with hooks {sum(vol(S["glass_holder"].translate((0,0,d)),s) for s in L):.5f}')
    print('--- plate + holder + glass tilted 8 degrees')
    for x,y in((8,0),(-8,0),(0,8),(0,-8)):
        P=tilt(S['pivot_plate'],x,y);H=tilt(S['glass_holder'],x,y);print(' ',(x,y),*[f'{k}: plate {vol(P,S[k]):.5f} holder {vol(H,S[k]):.5f};' for k in('actuator','arm','actuator_screws','pivot_screw')],'gap to actuator %.3f'%P.min_gap(S['actuator'],.5))
    print('--- arm on spigot r 1.15:',f"{vol(S['arm'],AXC(-.5,6,1.15)):.6f}",'lowest point above the seam %.3f'%min((np.array(S['arm'].to_mesh64().vert_properties)[:,:3]-P0)@PD))
    sh=sec(csg.cs(grow(GLASS,3))-csg.cs(grow(GLASS,.3)),-.6,.4);print('--- gap to a shell at grow .3: holder %.3f glass %.3f'%(S['glass_holder'].min_gap(sh,1),S['glass'].min_gap(sh,1)))
    for k,s in S.items():
        o=(s-sec(csg.cs(grow(GLASS,0)),-6.5,.2));q=o.bounding_box() if o.volume()>1e-6 else None;print(f'  {k}: depth {s.bounding_box()[2]:.2f}..{s.bounding_box()[5]:.2f} outside the space:',None if q is None else [round(v,2) for v in q])
def eye(u,v,w):return g(u,v,w)
VIEWS={'cable':((-10,9,12),(-6.2,.8,-3),26,(),('mirror_glass',)),'backflat':((-14,-14,-26),(-4,-.8,-3),28,(),()),'edge':((-12,7,9),(-7.6,3.6,0),20,(),()),'front':((-1,0,42),(-1.5,0,-2),26,(),('mirror_glass',)),'front34':((14,14,28),(-1.5,0,-2.5),26,(),('mirror_glass',)),'back':((-2,4,-42),(-3,0,-3),26,(),()),'back34':((-22,14,-28),(-3,-.3,-3),25,(),()),
 'close':((3,-4,20),(0,0,-1.5),24,(),('mirror_glass',)),'holder':((3,-6,-30),(0,0,0),34,('mirror_glass',),()),'clip':((5,1,-9),(2.4,2.2,-.8),26,('mirror_glass_holder','mirror_pivot_plate'),()),'act':((-6,12,20),(0,0,-3),26,('mirror_arm','mirror_actuator','mirror_pin'),()),
 'tube':((-20,8,14),(-9.0,-2.0,-2),30,(),('mirror_glass',)),'face':((-3,4,34),(0,0,0),32,(),()),'sidecut':((2,-26,1),(0,0,-2),24,(),()),
 'parts':((-6,12,20),(0,0,-3),26,('mirror_arm','mirror_actuator'),())}
def pics(L,**k):
    for n in L:e,t,f,o,h=VIEWS[n];shot(WORK+f'/b/{n}.jpg',g(*e),g(*t),f,900,680,12,o or None,h)
if __name__=='__main__':
    S=main();save('b');pics(sys.argv[1:])
