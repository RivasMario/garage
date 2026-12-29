"""Power mirror, part group C: dash switch (car axes) and the cable with its two plugs in the driver's door (M frame). cm.
cd /root/w/g && python3 model/mirror_c.py [pictures: a b c ... or all]"""
from mx import *
import manifold3d as m3
newmat('plugorange',(206,92,30),.45,0,'rubber',.1,uvs=.3);newmat('plugdark',(66,70,71),.5,0,'rubber',.12,uvs=.3);newmat('wiregrn',(24,120,84),.45)
A=np.array
# ---------- small tools: everything local is (a right, b up, c out of the face that you look at)
def rr(w,h,r,n=5,ab=(0,0)):
    "rounded rectangle outline"
    r=max(r,.004);o=[]
    for k,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):t=math.pi/2*(k+i/n);o.append((ab[0]+x*(w/2-r)+r*math.cos(t),ab[1]+y*(h/2-r)+r*math.sin(t)))
    return o
def slab(w,h,r,prof,n=5,ab=(0,0)):
    "rounded block through (c, inset) sections"
    return csg.loft([[(x,y,c) for x,y in rr(w-2*i,h-2*i,r-i if r>i else .004,n,ab)] for c,i in prof])
def box(a0,a1,b0,b1,c0,c1):return Man.cube((a1-a0,b1-b0,c1-c0)).translate((a0,b0,c0))
def ext(P,c0,c1):return csg.cs(P).extrude(c1-c0).translate((0,0,c0))
def side(P,a0,a1):"outline in (b,c), thick along a";return csg.place(csg.cs(P).extrude(a1-a0),(a0,0,0),(1,0,0),(0,1,0))
def flat(P,b0,b1):"outline in (c,a), thick along b";return csg.place(csg.cs(P).extrude(b1-b0),(0,b0,0),(0,1,0),(0,0,1))
def rad(q,h,n=4):"rounded edge: sections (c, inset) from c=q outwards by h";return [(q+h*math.sin(t),h*(1-math.cos(t))) for t in [math.pi/2*i/n for i in range(n+1)]]
class Fr:
    "local frame -> model"
    def __init__(s,p,c,up):
        s.p=A(p,float);c=A(c,float);c/=np.linalg.norm(c);b=A(up,float);b-=c*(b@c);b/=np.linalg.norm(b);s.R=np.c_[np.cross(b,c),b,c]
    def __call__(s,g):return g.transform(np.c_[s.R,s.p])
    def at(s,q):return s.p+s.R@A(q,float)
def way(ps,step):
    "even points on the round curve through ps"
    q=A([tuple(v) for v in spline([V(p) for p in ps],.05)]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(2,int(round(L[-1]/step)));t=np.linspace(0,L[-1],n+1)
    return np.stack([np.interp(t,L,q[:,k]) for k in range(3)],1)
def curve(ps,turn=11,far=1.3):
    "points on the round curve through ps: close together in the bends, wide apart where it runs straight"
    q=way(ps,.05);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];o=[0];a=s=0.
    for i in range(1,len(q)-1):
        a+=math.degrees(math.acos(min(1,float(T[i]@T[i-1]))));s+=.05
        if (a>turn or s>far) and (len(q)-1-i)*.05>.15:o.append(i);a=s=0.
    return q[o+[len(q)-1]]
def bit(ps,a,b,step):
    "piece of a curve from length a to b (negative: from the end)"
    q=way(ps,.05);L=.0+np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];E=L[-1];a=a if a>=0 else E+a;b=E if b is None else (b if b>=0 else E+b)
    t=np.linspace(a,b,max(2,int(round((b-a)/step)))+1);return np.stack([np.interp(t,L,q[:,k]) for k in range(3)],1)
def dome(q,r,cap=.12,ends=(1,1),n=14):
    "round bar on points q with softened ends: the ring next to the end is full, the last one smaller"
    q=A(q,float);o=list(q);rs=[r]*len(q)
    if ends[0]:d=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]);o=[q[0],q[0]+d*cap*.35,q[0]+d*cap]+o[1:];rs=[r-cap,r-cap*.3,r]+rs[1:]
    if ends[1]:d=(q[-2]-q[-1])/np.linalg.norm(q[-2]-q[-1]);o=o[:-1]+[q[-1]+d*cap,q[-1]+d*cap*.35,q[-1]];rs=rs[:-1]+[r,r-cap*.3,r-cap]
    return tub(o,rs,n)
def frames(q):
    q=A(q,float);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];x=csg.basis(T[0])[:,0];o=[]
    for t in T:x=x-t*(x@t);x/=np.linalg.norm(x);o.append((x.copy(),np.cross(t,x)))
    return q,o
def tub(q,rs,n=14):
    q,F=frames(q);rs=[rs]*len(q) if np.isscalar(rs) else rs;t=np.arange(n)*2*math.pi/n
    return csg.loft([p+r*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y) for p,r,(x,y) in zip(q,rs,F)])
def wire(q,r,m,stripe=None,see=(0,0,1),n=8):
    "insulated wire, with its coloured trace lying in the skin"
    g=[csg.paint(tub(q,r,n),m)]
    if stripe:
        p,F=frames(q);x,y=F[len(F)//2];ang=math.atan2(y@A(see,float),x@A(see,float));t=[ang-.42,ang,ang+.42];R=[]
        for c,(x,y) in zip(p,F):R.append([c+k*r*(math.cos(s)*x+math.sin(s)*y) for k,s in((1.06,t[0]),(1.09,t[1]),(1.06,t[2]),(.6,t[1]))])
        g.append(csg.paint(csg.loft(R),stripe))
    return g
def wrap(q,r,pitch=.75,lift=.035,n=14,end=True):
    "cloth tape wound round a bundle: every turn laps the last one. The far end is folded shut"
    q=A(q,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];S=[];R=[];k=0;E=L[-1]
    while k*pitch<E-.35:
        a=k*pitch;S+=[a,a+pitch*.86];R+=[r+lift,r];k+=1
    z=[(a,b) for a,b in zip(S,R) if a<E-.34];S=[a for a,_ in z];R=[b for _,b in z];S+=[E-.3,E-.12,E];R+=[r+lift*.5,r*.82,r*.42]
    S,i=np.unique(S,return_index=True);R=A(R)[i];p=np.stack([np.interp(S,L,q[:,j]) for j in range(3)],1)
    return csg.paint(tub(p,R,n),'tapeblk')
# =============================================================== 1. mirror switch, car axes
SF=(0,.94,.34);SP=(16.6,80.0,-10.9);sw=Fr(SP,SF,(0,0,1))          # a = -X (the driver's right), b = up, c = to the driver
HB=-.25;COLA=[1.08,.36,-.36,-1.08];ROWB=(HB+.41,HB-.41)            # seen from the rear the columns run left to right
PINSW={'G':(0,0),'C':(2,0),'A':(3,0),'H':(0,1),'F':(1,1),'D':(2,1),'B':(3,1)}
WCOL={'G':('wireblue','dark'),'H':('sheath',None),'C':('wiregreen','wirered'),'A':('wiregrn','dark'),'F':('wirebrown',None),'D':('wirebrown','dark'),'B':('wirebrown','yellow')}
FL=-2.9;HR=-4.2                                                    # floor and rear edge of the connector housing
def switch():
    g=[]
    bez=slab(4.75,4.75,.34,[(-.35,.05),(-.31,.0)]+[(c,i) for c,i in rad(-.12,.12,3)],5)-slab(3.98,3.98,.3,[(-.3,0),(-.05,0),(.05,.0-.06)],4)
    rock=slab(3.76,3.76,.26,[(-.45,.0)]+rad(-.0,.1,3),4)
    WW,WH=1.42,1.14
    lip=slab(WW+.24,WH+.24,.14,[(.05,0),(.105,.0),(.13,.03)],3)                           # raised frame round the window
    win=slab(WW,WH,.08,[(-.36,0),(.3,0)],3)
    slot=box(-.42,.42,-.13,.13,-.42,-.3)                                                  # guide slot of the selector in the window floor
    body=slab(4.3,4.24,.12,[(-2.3,.04),(-2.26,0),(-.3,0)],3)-slab(3.98,3.92,.08,[(-2.5,0),(-.8,0)],2)
    hw,hh=3.4,1.98
    core=slab(hw,hh,.1,[(HR,.03),(HR+.03,0),(-.7,0)],3,(0,HB))
    lk=.36                                                                                # the lock sits over the empty place
    boss=box(lk-.72,lk+.72,HB+.9,HB+1.42,-3.4,-.7)
    steps=[box(-1.25,-.85,HB+.95,HB+1.1,-3.3,-.7),box(-1.6,-1.2,HB-1.12,HB-.95,-3.6,-.7),box(1.2,1.6,HB-1.12,HB-.95,-3.6,-.7)]   # guide ribs
    shell=csg.union([bez,rock,lip,body,core,boss]+steps)
    cuts=[win,slot,slab(3.1,1.68,.06,[(-5,0),(FL,0)],2,(0,HB)),
          box(lk-.5,lk+.5,HB+.8,HB+1.26,-3.26,FL),box(lk-.5,lk+.5,HB+.8,HB+1.1,-3.45,FL),box(lk-.5,lk+.5,HB+.8,HB+1.6,-4.4,-3.4),
          box(lk-.3,lk+.3,HB+1.2,HB+1.6,-3.2,-2.98)]
    for s in(-1,1):
        for b in(-1.12,1.12):                                                             # tongue cut free on three sides
            x0,x1=sorted((s*1.9,s*2.3));cuts+=[box(x0,x1,b-.5,b-.42,-1.75,-.62),box(x0,x1,b+.42,b+.5,-1.75,-.62),box(x0,x1,b-.5,b+.5,-.7,-.62)]
            P=[(2.02,-.7),(2.38,-.7),(2.4,-.78),(2.15,-1.5),(2.02,-1.5)]
            h=csg.hull(*[Man.cube((.004,.6,.004)).translate((s*x-.002,b-.3,z)) for x,z in P]);g.append(h)
    # shallow mould windows behind the bezel, top and bottom
    for s in(-1,1):cuts+=[box(-1.5,-.7,*sorted((s*2.06,s*2.3)),-2.0,-1.2),box(.7,1.5,*sorted((s*2.06,s*2.3)),-2.0,-1.2)]
    s=csg.paint(csg.union([csg.cut(shell,cuts)]+g),'plastic')
    o=[s]
    for k in range(4):                                                                    # four ivory triangles, let into the plate
        t=k*math.pi/2;P=[(1.58,0),(1.2,.17),(1.2,-.17)];o.append(csg.paint(ext([(x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t)) for x,y in P],0,.108),'cream'))
    for k,(i,j) in PINSW.items():
        a,b=COLA[i],ROWB[j];o.append(csg.paint(csg.hull(box(a-.23,a+.23,b-.04,b+.04,FL-.75,FL+.1),box(a-.15,a+.15,b-.018,b+.018,FL-.86,FL)),'steel'))
    o.append(csg.paint(box(-.3,.3,-.1,.1,-.5,-.4),'bore'))
    return sw(csg.union(o))
def knob():
    b=slab(.86,.98,.1,[(-.36,0)]+rad(.1,.07,3),3)-csg.rod((.13,-.36,.6),(.13,.36,.6),.55,28)
    ribs=[slab(.055,.76,.02,[(.1,0),(.2,.008)],1,(a,0)) for a in(-.33,-.24,-.15)]
    return sw(csg.paint(csg.union([b]+ribs),'dome'))
def switch_plug():
    lk=.36;R=-5.15
    b=slab(3.0,1.58,.08,[(R,.03),(R+.03,0),(-3.0,0),(FL,.05)],3,(0,HB))
    cuts=[box(lk-.46,lk+.46,HB+.62,HB+1,R-.1,-3.2)]                                       # low middle under the lock
    for i,a in enumerate(COLA):
        for j,bb in enumerate(ROWB):
            bb=bb-(.1 if i==1 and j==0 else 0)
            cuts+=[box(a-.27,a+.27,bb-.08,bb+.08,FL-.98,FL+.1),box(a-.24,a+.24,bb-.2,bb+.2,R-.1,R+.42)]
        if i:cuts+=[box((COLA[i-1]+a)/2-.025,(COLA[i-1]+a)/2+.025,HB-1,HB-.7,R-.1,-4.3)]                 # draw marks between the chambers
    arm=[box(lk-.36,lk+.36,HB+.55,HB+1.0,-3.12,-2.96),box(lk-.36,lk+.36,HB+.88,HB+1.02,-4.9,-2.96),
         side([(HB+.95,-3.24),(HB+1.2,-3.24),(HB+1.2,-3.16),(HB+.95,-2.98)],lk-.3,lk+.3),
         csg.place(csg.loft([[(x,y,z) for x,y in rr(.84-2*i,.78-2*i,.16,3)] for z,i in((0,.03),(.05,0),(.2,0),(.26,.05))]),(lk,HB+.88,-4.72),(0,1,0),(1,0,0)),
         box(lk-.42,lk-.31,HB+.5,HB+.95,-5.08,-4.62),box(lk+.31,lk+.42,HB+.5,HB+.95,-5.08,-4.62)]
    arm[4]=box(lk-.42,lk-.31,HB+.72,HB+.95,-5.08,-4.62);arm[5]=box(lk+.31,lk+.42,HB+.72,HB+.95,-5.08,-4.62)
    o=[csg.paint(csg.union([csg.cut(b,cuts)]+arm),'nylon')]
    ks=list(PINSW);LO=[(0,HB,-8.4),(0,HB-.05,-9.3),(0,HB-.7,-10.4),(0,HB-2.0,-10.95),(0,HB-3.7,-10.75)]
    for n,k in enumerate(ks):
        i,j=PINSW[k];a,bb=COLA[i],ROWB[j];t=n*2*math.pi/6;rr_=.0 if k=='F' else .235;e=(rr_*math.cos(PH[k]),HB+rr_*math.sin(PH[k]))
        sag=(-.12,.18,.02,.1,-.2,.06,-.05)[n]
        p=[(a,bb,R+.4),(a,bb,R-.12),(a*.88+.02,bb*.98+sag*.6,R-.95),((a+e[0])/2*.8,(bb+e[1])/2+sag,-7.1),(e[0],e[1],-8.3),(e[0],e[1],-8.8)]
        o+=wire(way(p,.33),.095,*WCOL[k],see=(.25,1,-.35) if j==0 else (-1,.5,-.6) if k=='B' else (0,.9,-1),n=8)
        o.append(csg.paint(csg.rod((a,bb,R+.18),(a,bb,R+.44),.19,8),'bore'))
    o.append(wrap(way(LO,.05),.42,.62,.035,16))
    return sw(csg.union(o))
PH={'G':.55,'H':-.5,'C':1.6,'A':2.65,'F':0,'D':-1.55,'B':-2.6}
# =============================================================== 2. cable and plugs in the door, M frame
MF=(-.2,-21.5,-33.08);pl=Fr(MF,(0,-1,0),(0,0,1))                   # a = +X, b = up, c = -Y: you look into the mirror's plug
CA=(-.68,0,.68);CB=(.42,-.42);BK=-2.95                             # chambers; rear end of the mirror's plug
def mplug():
    W_,H_=2.86,2.16
    o=slab(W_,H_,.58,[(-1.75,.1),(-1.68,0),(-.12,0),(-.1,-.05),(-.03,-.05),(0,-.02)],6)
    back=slab(2.3,1.72,.4,[(BK,.05),(BK+.05,0),(-1.6,0)],4)
    lo=[o,back,box(-.62,.62,.8,1.0,-2.6,-1.6)]
    for s in(-1,1):
        lo+=[slab(.26,.34,.03,[(-.72,.04),(-.68,0),(-.42,0),(-.38,.04)],1,(s*1.52,.0)),box(*sorted((s*1.1,s*1.27)),-.3,.3,-2.5,-1.6)]  # lock ears, side ribs
        lo+=[box(s*.38-.05,s*.38+.05,-1.27,-1.0,-1.35,-.75)]                                                                              # two feet below
    sh=csg.cut(csg.union(lo),[slab(2.56,1.86,.44,[(-1.45,0),(.2,0)],6)]+[csg.rod((a,b,BK-.1),(a,b,BK+.75),.2,10) for a in CA for b in CB]+[box(-.22,.22,.9,1.1,-2.4,-2.0)])
    g=[csg.paint(sh,'plugdark')]
    ins=[slab(2.5,1.8,.41,[(-1.5,0),(-1.32,0),(-1.28,.04)],5)];c=[]
    for a in CA:
        for b in CB:c+=[box(a-.17,a+.17,b-.2,b+.2,-1.38,-1.2)]+[box(a+s*.255-.045,a+s*.255+.045,b-.07,b+.07,-1.38,-1.2) for s in(-1,1)]
    g.append(csg.paint(csg.cut(ins[0],c),'plugorange'));g+=[csg.paint(x^box(-2,2,-2,2,-1.45,-1.37),'bore') for x in c]
    for s in(-1,1):g.append(csg.paint(slab(.13,1.24,.05,[(-1.4,0),(-.62,0),(-.56,.03)],2,(s*.34,0)),'plugorange'))
    for a in CA:g.append(csg.paint(csg.hull(box(a-.115,a+.115,CB[1]-.035,CB[1]+.035,-1.5,-.5),box(a-.06,a+.06,CB[1]-.015,CB[1]+.015,-.42,-.41)),'brass'))
    for a in CA:g.append(csg.paint(csg.rod((a,CB[0],BK+.2),(a,CB[0],BK+.8),.22,10),'plugorange'))                                      # blind plugs in the empty chambers
    for a in CA:g.append(csg.paint(csg.rod((a,CB[1],BK+.74),(a,CB[1],BK+.8),.22,10),'bore'))
    return pl(csg.union(g))
CUT_IN=-1.24
def dplug():
    g=[];nose=slab(2.46,1.76,.4,[(CUT_IN,.06),(CUT_IN+.06,0),(.1,0)],5)
    main=slab(2.74,2.04,.5,[(0,.04),(.05,0),(1.5,0),(1.56,.1),(2.55,.14),(2.6,.18)],5)
    rl=[box(*sorted((s*1.2,s*1.44)),-.62,-.5,.15,1.45) for s in(-1,1)]+[box(-.75,.75,-1.08,-.95,.2+.22*k,.3+.22*k) for k in range(5)]+[box(-.8,.8,.95,1.12,.25,1.95)]
    c=[box(s*.34-.095,s*.34+.095,-.68,.68,CUT_IN-.1,-.5) for s in(-1,1)]
    for a in CA:
        for b in CB:c+=[box(a-.15,a+.15,b-.07,b+.07,CUT_IN-.1,-.3),csg.rod((a,b,2.0),(a,b,2.8),.19,10)]
    g.append(csg.paint(csg.cut(csg.union([nose,main]+rl),c),'plastic'))
    # grey lock clip: a saddle on top, legs down both sides, their tips lie beside the ears of the other plug
    T=1.1;cl=[slab(1.9,.2,.08,[(.35,.03),(.38,0),(1.82,0),(1.85,.03)],2,(0,T+.09))]
    cl+=[box(-.55,.55,T+.15,T+.27,.62+.24*k,.74+.24*k) for k in range(5)]
    for s in(-1,1):
        P=[(s*.8,T-.0),(s*.8,T+.19),(s*1.3,T+.19),(s*1.72,T-.28),(s*1.72,-.42),(s*1.56,-.42),(s*1.56,T-.36),(s*1.24,T)]
        cl+=[ext(P,.5,1.7)]
        leg=lambda b0,b1:box(*sorted((s*1.56,s*1.72)),b0,b1,-.62,.6)
        cl+=[leg(.23,.42),leg(-.42,-.23),box(*sorted((s*1.3,s*1.6)),-.36,.36,.9,1.3)]
        cl+=[box(*sorted((s*1.7,s*1.79)),-.36,.5,.62+.24*k,.74+.24*k) for k in range(5)]                                                  # finger grip
    g.append(csg.paint(csg.union(cl),'grey'))
    # wires and loom to the front
    a0=pl;LO=[(-.55,-26.1,-33.28),(-1.2,-27.8,-32.8),(-2.1,-28.1,-30.6),(-2.4,-26.8,-26.6),(-2.6,-26.0,-21.1),(-3.7,-26.0,-16.8),(-4.23,-25.8,-14.98)]   # behind the speaker, up between it and the door check, to the door harness
    d=A(LO[1])-A(LO[0]);d/=np.linalg.norm(d);u=np.cross(d,(0,0,1));u/=np.linalg.norm(u);w=np.cross(u,d)
    for a,col in zip(CA,(('wirebrown',None),('wiregreen','wirered'),('wirebrown','dark'))):
        e=A(LO[0])+(u*(-.13 if a<0 else .13 if a>0 else 0)*-1+w*(.12 if a==0 else -.06))
        g+=wire(way([a0.at((a,CB[1],2.05)),a0.at((a,CB[1],2.75)),a0.at((a*.62-.08,CB[1]+.12*(a==0),3.6)),e,e+d*.5],.22),.1,*col,see=(-.8,0,.6),n=8)
        g.append(csg.paint(csg.rod((0,0,0),(0,0,.1),.21,10),'bore').transform(np.c_[a0.R,a0.at((a,CB[1],1.95))]))
        g.append(csg.paint(csg.rod((0,0,0),(0,0,.42),.21,10),'plugorange').transform(np.c_[a0.R,a0.at((a,CB[0],1.95))]))
    q=way(LO,.08);g[:2]=[pl(x) for x in g[:2]];g.append(wrap(q,.3,.6,.03,12))
    g.append(csg.paint(csg.union([csg.rod(q[i],q[i+1],.4,16) for i in range(int(len(q)*.95),len(q)-1)]),'tapeblk'))                       # taped to the door harness
    return csg.union(g)
SEAM=A(PV);n_=A(N);TOP=SEAM+3.5*n_;PADP=SEAM-n_*float(PV.dot(N))
BACK=[pl.at((a,CB[1],BK)) for a in CA]
CPL=[TOP,SEAM,PADP,PADP-n_*1.6,(-1.5,-2,-6),(-.6,-6,-14),(0,-11,-23),(.1,-16.7,-29.5),(-.2,-15.1,-31.7),(-.2,-15.9,-33.33)]   # the last loop turns the cable to the front, into the plug
def cable():
    q=curve(CPL,8,1.2);g=[csg.paint(tub(q,.35,14),'sheath')]
    for a,b in((6.6,14.2),(-9.6,-3.2)):g.append(csg.paint(dome(bit(CPL,a,b,.62),.75,.13,n=16),'foam'))
    g.append(csg.paint(dome(bit(CPL,-.75,None,.3),.39,.03,n=14),'tapeblk'))                       # tape collars where the wires leave the sheath
    e=q[-1];d=q[-1]-q[-2];d/=np.linalg.norm(d)
    for a,m,s in zip(CA,('wirebrown','wireblue','sheath'),(-.15,0,.15)):                            # to the plug
        k=e+A((s,0,.07 if s else -.1));h=pl.at((a,CB[1],BK));g+=wire(way([k-d*.4,k+d*.12,(k+h)/2+A((a*.12,.0,-.12 if s else .1)),h+A((0,.35,0)),h-A((0,.6,0))],.2),.105,m,n=8)
    return csg.union(g)
def head_wires():
    g=[];n_=A(tuple(N))
    # head end: out of the spigot, over the neck and along the bracket's back to the actuator
    u_,v_,w_=(A(tuple(x)) for x in(GU,GV,GN));G=lambda *a:A(tuple(g_(*a)));dn=.5*u_-.86*v_;cr=.86*u_+.5*v_;y_=A((0,1.,0));o_=np.cross(y_,n_)
    # stations of the three wires (middle, two directions across): spigot, over the tube's rim, upper edge of the arm, its clip, round to the back, the plug in the actuator's back
    ST=[(TOP-n_*.35,y_,o_),(TOP+n_*.35,y_,o_),(TOP+n_*1.25+o_*-.15,y_,o_),(A((2.6,-.35,7.4)),y_,v_),(A((3.85,-.52,8.22)),w_,v_),(A((5.0,-.55,9.0)),w_,v_),
        (G(-5.15,2.6,-2.72),w_,v_),(G(-4.15,2.62,-2.74),w_,v_),(G(-3.72,2.68,-3.4),(w_+u_)*.7,v_),(G(-3.6,2.55,-4.4),u_,(v_-w_)*.7),(G(-3.3,1.75,-5.05),cr,-w_),(G(-2.3,.3,-5.12),cr,-w_),(G(-1.68,-.75,-5.3),cr*1.5,-w_*.8),
        (G(-1.53,-1.33,-5.42),u_*2.22,-w_*.2),(G(-1.5,-1.5,-5.18),u_*2.22,0*v_),(G(-1.5,-1.5,-4.9),u_*2.22,0*v_),(G(-1.5,-1.5,-4.55),u_*2.22,0*v_)]
    for m,(a,b) in zip(('wirebrown','wireblue','sheath'),((-.108,0),(.108,0),(0,.17))):g+=wire(curve([p+x*a+y*b for p,x,y in ST],12,1.3),.1,m,n=8)
    return csg.union(g)
g_=g
# =============================================================== build, tests, pictures
def tests(S):
    v=lambda a,b:(a^b).volume();print('--- tests (overlap volume in cm3, 0 = clear)')
    mp,dp,ca=S['mirror_connector'],S['mirror_door_connector'],S['mirror_cable'];print('plugs seated',round(v(mp,dp),5),'| gap at mating face',round(mp.min_gap(dp,1),4))
    print('mating planes: mirror plug front Y',round(mp.bounding_box()[1],3))
    print('pulled apart along -Y',[(d,round(v(mp,dp.translate((0,-d,0))),5)) for d in(.05,.1,.2,.4,.6,.8,1.,1.3,1.6,2.2)]);print('door loom while seated: cable',round(v(ca,dp),5),'mirror plug/cable',round(v(ca,mp),5))
    door=csg.rod(A((0,0,0))-n_*.6,A((0,0,0))+n_*.6,3,48)-csg.rod(A((0,0,0))-n_*1,A((0,0,0))+n_*1,1.2,48);print('cable hole 2.4: overlap',round(v(ca,door),5),'gap',round(ca.min_gap(door,2),3))
    sp=csg.rod(SEAM-n_*1.8,TOP,1.3,48)-csg.rod(SEAM-n_*3,TOP+n_,.7,48);print('spigot bore 0.7: overlap',round(v(ca,sp),5),'gap',round(ca.min_gap(sp,2),3))
    pan=box(-9.4,-9.2,-45,-5,-50,-10)-csg.rod((-10,-23.2,-33.6),(-9,-23.2,-33.6),7.6,48);print('inner panel: overlap',round(v(dp,pan),5),'gap',round(dp.min_gap(pan,2),4),'| mirror plug and cable',round(v(mp+ca,pan),5))
    s,k,c=S['mirror_switch'],S['mirror_switch_knob'],S['mirror_switch_connector'];print('switch/knob',[(t,round(v(s,k.translate((t,0,0))),5)) for t in(-.25,0,.25)],'gap',round(s.min_gap(k,1),4),'| switch/connector',round(v(s,c),5),'gap',round(s.min_gap(c,1),4))
    f=-A(sw.R[:,2]);dn=-A(sw.R[:,1])
    print('connector out to the rear, lock pressed 0: ',[(d,round(v(s,c.translate(tuple(f*d))),4)) for d in(.05,.2,.6,1.2)])
    dash=sw(slab(9,9,.2,[(-.6,0),(-.35,0)],2)-slab(4.4,4.4,.12,[(-1,0),(0,0)],3));print('dash opening 4.4, 0.25 thick: overlap',round(v(s,dash),5),'gap',round(s.min_gap(dash,1),4))
    for n,x in S.items():print('  pieces',n,len([p for p in x.decompose() if p.volume()>0]))
if __name__=='__main__':
    fresh();S={}
    for n,f,o in(('mirror_switch',switch,SP),('mirror_switch_knob',knob,sw.at((0,0,-.1))),('mirror_switch_connector',switch_plug,sw.at((0,HB,FL))),('mirror_cable',cable,TOP),('mirror_head_wires',head_wires,TOP),('mirror_connector',mplug,MF),('mirror_door_connector',dplug,MF)):
        S[n]=f().simplify(3e-4);make(n,S[n],origin=o)
    check();tests(S);save('c')
    want=sys.argv[1:];OUT=WORK+'/c/'
    def L(e):return tuple(sw.at(e))
    P={'a':lambda:shot(OUT+'a.jpg',L((-5,4,13)),L((0,0,-.3)),29,only=['mirror_switch']),
       'b':lambda:shot(OUT+'b.jpg',L((6,6,-15)),L((0,-.6,-4)),36,only=['mirror_switch']),
       'c':lambda:shot(OUT+'c.jpg',L((13,2,-1)),L((0,-1,-5)),44,only=['mirror_switch']),
       'd':lambda:shot(OUT+'d.jpg',L((3,3,-12)),L((0,HB,-3)),36,only=['mirror_switch'],hide=['mirror_switch_connector']),
       'e':lambda:shot(OUT+'e.jpg',tuple(pl.at((3,3,9))),tuple(pl.at((0,0,-1))),24,only=['mirror_connector','mirror_cable']),
       'f':lambda:shot(OUT+'f.jpg',(-19,-24,-24),(-7,-23.5,-30.5),34,only=['mirror_c','mirror_door']),
       'g':lambda:shot(OUT+'g.jpg',(-40,-45,0),(0,-12,-12),46,only=['mirror_c','mirror_door']),
       'h':lambda:shot(OUT+'h.jpg',tuple(pl.at((3,2.5,-9))),tuple(pl.at((0,0,1))),30,only=['mirror_door']),
       'j':lambda:shot(OUT+'j.jpg',(-16,-40,-24),(-8.3,-31.5,-30),34,only=['mirror_door']),
       'k':lambda:shot(OUT+'k.jpg',(-18,-6,-20),(-6.6,-18,-28.5),40,only=['mirror_c','mirror_door']),
       'i':lambda:shot(OUT+'i.jpg',(6,-22,17),(6,-1,5),40,only=['mirror_cable']),
       'l':lambda:shot(OUT+'l.jpg',L((-9,5,11)),L((0,-.6,-4)),46,only=['mirror_switch']),
       'm':lambda:shot(OUT+'m.jpg',(-30,20,-6),(-3,-9,-14),44,only=['mirror_c','mirror_door'])}
    for k in P:
        if k in want or 'all' in want:
            P[k]()
