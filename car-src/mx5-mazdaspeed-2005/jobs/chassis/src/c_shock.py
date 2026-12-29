"""Shock absorbers, springs and top mounts, front and rear, driver's side.  ./b.sh model/c_shock.py
Lengths along a shock: s from the lower eye (0) up; h from the mount's upper face (0) up, both along the shock's axis."""
from ch import *
import json
import csg as C
mat('shock_red',(150,20,26),.4,0,'rubber',.1,uvs=.2,coat=.35);mat('shock_print',(34,35,38),.55);mat('shock_rod',(214,215,217),.16,1);mat('shock_gold',(168,146,96),.42,.85,'cast',.15,uvs=.5)
A=lambda *v:np.array(v,float);UP=A(0,0,1);J={};col=bpy.context.scene.collection
P=C.paint;U_=C.union
SHEETS=dict(front=.6,rear=.3)                                                    # shock tower sheet between mount and nuts
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def wedge(r0,r1,s0,s1,a0,a1,o,a,up,n=40):
    """thin curved patch on a tube: the painted labels"""
    N=max(3,int(abs(a1-a0)/9)+1);t=np.radians(np.linspace(a0,a1,N))
    pts=[(r1*math.cos(q),r1*math.sin(q)) for q in t]+[(r0*math.cos(q),r0*math.sin(q)) for q in t[::-1]]
    return C.prism(pts,s1-s0,o+a*s0,a,up)
def corner(k,S,seat,ear,coils,hand,sep_nut,clip,label,spring_turn,tb):
    SHEET=SHEETS[k];top=A(*S['top']);eye=A(*S['eye']);L=float(np.linalg.norm(top-eye));a=(top-eye)/L;at=lambda s:eye+a*s;ah=lambda h:top+a*h
    out=A(1,-.55,0);R=S['body_r'];Ru=R-.25;s0=seat*L;st=L-7.6;Rc=S['coil_r'];w=S['wire'];rr=.62;rt=.5
    lift=.7;TIP=2.7+.8+1.67                                  # rod shoulder; rod end 16.7 mm above the lower rod nut (manual 15.7 to 17.7)
    # ================= shock: tubes, welded dish, eye
    body=P(C.rev([(0,3.2),(1.95,3.2),(2.1,3.45),(2.12,4.4),(R-.08,4.75),(R,4.95),(R,s0-1.0),(R,s0+1.75),(Ru,s0+2.15),(Ru,st-1.55),(Ru-.12,st-1.42),(Ru-.12,st-1.22),(Ru,st-1.1),(Ru,st-.32),(Ru-.1,st-.12),(Ru-.32,st),(1.35,st),(1.35,st-.12),(0,st-.12)],eye,a,36),'bilsil')
    seal=P(C.rev([(0,st-.3),(1.28,st-.3),(1.28,st-.06),(1.05,st+.02),(.85,st+.16),(0,st+.16)],eye,a,18),'bushrub')
    dish=P(C.rev([(R-.2,s0+1.55),(R+.28,s0+1.55),(R+.5,s0+1.4),(R+.72,s0+1.1),(R+.8,s0+.0),(R+.95,s0-.36),(Rc+.18,s0-.36),(Rc+.3,s0-.24),(Rc+.3,s0+.32),(Rc+.36,s0+.38),(Rc+.48,s0+.38),(Rc+.54,s0+.3),(Rc+.54,s0-.42),(Rc+.4,s0-.62),(Rc-.5,s0-.74),(Rc-1.3,s0-1.05),(R+.55,s0-1.62),(R+.3,s0-1.78),(R-.2,s0-1.78)],eye,a,44),'bilsil')
    x0=np.cross(a,A(0,1,0));x0/=np.linalg.norm(x0);y0=np.cross(a,x0)
    # drain notches in the rim of the dish
    dirs=[x0*math.cos(q)+y0*math.sin(q) for q in np.radians((30,150,270))]
    dish=C.cut(dish,[C.prism([(-.4,-.55),(1,-.55),(1,.55),(-.4,.55)],1.2,at(s0-.25)+d*(Rc+.3),a,d) for d in dirs])
    weld=[P(C.rev([(R-.1,s-.2),(R+.08,s-.2),(R+.17,s-.06),(R+.1,s+.14),(R-.1,s+.16)],eye,a,18),'bilsil') for s in(s0-1.9,s0+1.66)]
    pad=P(C.rev([(R+.75,s0-.4),(Rc+.2,s0-.4),(Rc+.24,s0+.0),(Rc+.1,s0),(R+1.02,s0),(R+1.0,s0+.6),(R+.92,s0+.72),(R+.75,s0+.72)],eye,a,20),'bushrub')
    lo=eye-A(3,2.6,2.8);hi=eye+A(3,2.6,4.4);er=S['eye_r'];hl=1.5
    lug=C.field([(C.f_rev([(0,-hl),(er-.12,-hl),(er,-hl+.12),(er,hl-.12),(er-.12,hl),(0,hl)],eye,(0,1,0)),.1),(C.f_rev([(0,.6),(1.4,.6),(1.46,2.0),(1.75,2.5),(2.08,3.05),(2.08,3.7),(0,3.7)],eye,a),.45)],lo,hi,.14,.03)
    lug=P(lug-C.Y(eye[1]-3,eye[1]+3,eye[0],eye[2],1.62,36),'bilsil')
    rub=P(C.rev([(.8,-1.72),(1.2,-1.66),(1.36,-1.4),(1.64,-1.32),(1.64,1.32),(1.36,1.4),(1.2,1.66),(.8,1.72)],eye,(0,1,0),28),'bushrub')
    hs=S['eye_sleeve']/2;slv=P(C.rev([(.5,-hs),(.86,-hs),(.92,-hs+.06),(.92,hs-.06),(.86,hs),(.5,hs)],eye,(0,1,0),20),'steel')
    rod=P(C.rev([(0,st-.2),(rr,st-.2),(rr,L+lift-.06),(rr-.06,L+lift),(0,L+lift)],eye,a,24),'shock_rod')
    thr=C.thread(ah(3.6),ah(TIP-.42),rt,.17,'shock_gold',14)+P(C.rod(ah(lift-.05),ah(3.62),rt,14),'shock_gold');dog=P(C.rev([(0,TIP-.45),(.4,TIP-.45),(.4,TIP-.08),(.32,TIP),(0,TIP)],top,a,14),'shock_gold')
    g=[body,seal,dish,*weld,pad,lug,rub,slv,rod,thr,dog]
    # label: blue block, yellow block, white line, small stripes and the dark print above it
    sl,ang=label;up=out-a*(out@a);r0,r1=R-.05,R+.024
    def patch(s,e,b,c,m,r=r1):return P(wedge(r0,r,s,e,b,c,eye,a,up),m)
    g+=[patch(sl,sl+2.9,ang-52,ang+14,'lblblue'),patch(sl,sl+2.9,ang+16,ang+58,'lblyellow')]
    g+=[patch(sl+.35+.42*i,sl+.53+.42*i,ang-44,ang+(4 if i%2 else -8),'markw',r1+.014) for i in(1,2,3)]
    g+=[patch(sl+2.15,sl+2.5,ang+22,ang+50,'shock_print',r1+.014)]+[patch(sl+.35+.4*i,sl+.5+.4*i,ang+22,ang+(50 if i%2 else 42),'shock_print',r1+.014) for i in range(4)]
    s1=sl+3.7;q=[(0,.75),(.95,.3),(1.4,.3),(1.95,.55),(2.75,.3),(3.2,.7)]
    if s0-2.3-s1>1.4:
        for i,(d,h) in enumerate(q):
            if s1+d+h<s0-2.3:g.append(patch(s1+d,s1+d+h,ang-30,ang+(-8 if i%3==0 else 12),'shock_print'))
    if clip:                                                 # wire holder for the brake or sensor line on the rear face
        d=A(.35,1,0);d-=a*(d@a);d/=np.linalg.norm(d);c=[(7.4,R-.1),(7.4,R+.55),(7.75,R+.85),(8.4,R+.85),(8.7,R+1.05),(9.3,R+1.05),(9.6,R+.85),(10.25,R+.85),(10.6,R+.55),(10.6,R-.1)]
        g.append(P(C.pipe([at(s)+d*r for s,r in c],.17,8,2),'bilsil'))
        g+=[P(C.ball(at(s)+d*(R+.02),.3,8),'bilsil') for s in(7.4,10.6)]
    sh=U_(g)-C.Y(eye[1]-4,eye[1]+4,eye[0],eye[2],S['bolt']/2+.01,24)
    C.make(k+'_shock',sh.simplify(.01),'bilsil',col,MATS)
    # ================= top mount: pressed plate with studs, rubbers, retainer, two rod nuts
    ts=[A(x,y,0) for x,y in S['top_studs']];sd=ts[1]/np.linalg.norm(ts[1]);sr=float(np.linalg.norm(ts[1]));T=.25;zs=-(T+.4)
    ol=lambda e:C.disc_outline([(0,0,Rc+.62-e),(sr,0,1.3-e),(-sr,0,1.3-e)],32)
    fl=C.prism(ol(0),1.05,top,-UP,sd,.14)-C.prism(ol(T),1.2,top-UP*T,-UP,sd)
    fl+=C.prism(ol(-.16),.2,top-UP*.86,-UP,sd,.05)-C.prism(ol(T),.4,top-UP*.8,-UP,sd)            # turned-out edge of the skirt
    def dome(rs):
        o=[];e1=sd;e2=np.cross(UP,sd)
        for r,h,b in rs:
            n=UP*(1-b)+a*b;n/=np.linalg.norm(n);c=top+(UP*(1-b)+a*b)*h;x=e1-n*(e1@n);x/=np.linalg.norm(x);y=np.cross(n,x);t=np.arange(36)*2*math.pi/36;o.append(c+r*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y))
        return C.loft(o)
    do=dome([(4.3,-.2,0),(4.3,0,0),(4.18,.08,0),(4.05,.3,0),(3.85,.62,.2),(3.62,.8,.35),(3.3,.92,.5),(3.12,1.05,.6),(2.85,1.55,.9),(2.7,1.78,1),(2.5,1.9,1)])
    di=dome([(4.02,-1.6,0),(4.02,-.1,0),(3.85,.1,0),(3.78,.3,0),(3.6,.48,.2),(3.4,.6,.35),(3.08,.7,.5),(2.9,.8,.6),(2.62,1.3,.9),(2.48,1.53,1),(2.3,1.65,1)])
    pan=P((fl+do)-di-C.rod(ah(.5),ah(3),1.21,24),'armblk')
    ring=P(C.rev([(3.98,-T+.05),(Rc+.18,-T+.05),(Rc+.18,zs-.12),(Rc+.06,zs),*([(Rc-w-.02,zs),(Rc-w-.04,zs-.4),(3.86,zs-.4),(3.86,-T-.1)] if Rc-w>3.95 else [(Rc-w+.1,zs),(Rc-w+.1,-T-.1)])],top+a*(zs/a[2])*A(1,1,0),UP,28),'bushrub')
    lob=[((1.95+.13*math.cos(8*t))*math.cos(t),(1.95+.13*math.cos(8*t))*math.sin(t)) for t in np.linspace(0,2*math.pi,32,False)]
    bush=P(U_([C.prism(lob,.65,ah(1.87),a,sd,.08),C.rod(ah(1.6),ah(2),1.25,24),C.rev([(0,.9),(1.7,.9),(1.95,1.02),(1.98,1.4),(1.9,1.67),(0,1.67)],top,a,14)]),'bushrub')
    ret=P(C.rev([(0,2.5),(1.55,2.5),(1.8,2.56),(1.98,2.72),(2.08,2.74),(2.05,2.92),(1.88,2.9),(1.68,2.74),(1.2,2.7),(0,2.7)],top,a,32),'shock_gold')
    n1=P(U_([C.rod(ah(2.68),ah(2.82),1.08,28),C.rod(ah(2.82),ah(2.95),1.05,28,.84),C.rod(ah(2.8),ah(3.38),.84,6),C.rod(ah(3.38),ah(3.5),.84,6,.7)]),'shock_gold')
    n2=P(U_([C.rod(ah(3.49),ah(3.58),.72,6,.84),C.rod(ah(3.58),ah(3.95),.84,6),C.rod(ah(3.95),ah(4.05),.84,6,.7)]),'shock_gold')
    g=[pan,ring,bush,ret,n1,n2]
    for t in ts:
        p=top+t;g+=[C.thread(p-UP*.1,p+UP*2.05,.5,.26,'zinc',12),P(U_([C.rod(p+UP*2.0,p+UP*2.5,.41,14),C.rod(p+UP*2.5,p+UP*2.62,.41,14,.3),C.rod(p-UP*(T+.24),p-UP*T*.5,.78,20)]),'zinc')]
    mo=U_(g)-C.rod(ah(-2),ah(7),rt,14)
    C.make(k+'_shock_mount',mo.simplify(.01),'armblk',col,MATS)
    f=[]
    for t in ts:
        p=top+t+UP*SHEET;f.append(P(U_([C.rod(p,p+UP*.14,1.06,20),C.rod(p+UP*.14,p+UP*.28,1.03,20,.82),C.rod(p+UP*.12,p+UP*.86,.82,6),C.rod(p+UP*.86,p+UP*.98,.82,6,.68)])-C.rod(p-UP,p+UP*2,.5,14),'zinc'))
    C.make(k+'_shock_top_nuts',U_(f),'zinc',col,MATS)
    # ================= stopper casing, bound stopper, dust boot
    cas=P(C.rev([(rt,lift+.2),(2.15,lift+.2),(2.45,.78),(2.7,.5),(3.2,-.55),(3.5,-.72),(3.62,-.86),(3.56,-.98),(3.4,-.9),(3.05,-.72),(2.5,.42),(2.3,.6),(2.05,lift),(rt,lift)],top,a,24),'zinc')
    sb=s0+tb-L;pr=[(3.0,-.5)]                                 # boot: h of its lower end
    h=-1.55;pr+=[(3.06,-.75),(3.08,h)];n=int((h-.35-sb)/.82);pt=(h-.35-sb)/n
    for i in range(n):y=h-.1-i*pt;pr+=[(2.8,y-.15*pt),(3.2,y-.55*pt),(3.2,y-.72*pt)]
    pr+=[(2.8,sb+.3),(2.98,sb+.24),(2.98,sb),(2.62,sb),(2.62,-.7),(2.75,-.3)]
    bt=P(C.rev(pr,top,a,24),'bushrub')
    B=lambda r:max(r,rr+.2);bs=[(rr+.01,lift+.02),(1.9,lift+.02),(1.98,.4),(1.98,-.45),(1.66,-.9),(1.86,-1.35),(1.86,-1.75),(1.55,-2.15),(1.78,-2.6),(1.78,-3.0),(1.45,-3.4),(1.66,-3.85),(1.66,-4.2),(1.3,-4.65),(1.36,-5.3),(1.2,-5.7),(1.08,-5.65),(1.0,-3.4),(rr+.01,-2.4)]
    C.make(k+'_shock_boot',U_([cas,bt,P(C.rev(bs,top,a,14),'cloud')]).simplify(.006),'bushrub',col,MATS)
    # ================= spring: closed ground ends; lower coil square to the shock, upper coil flat under the mount
    cu=top+a*(zs/a[2]);H=float((cu-eye)@a)-s0;rc=Rc-w/2;N=coils;n=28;tt=np.linspace(0,N,int(N*n)+1);e=.15*w;q=1.0;z1=e+w*1.0+.05
    z=np.interp(tt,[0,q,N-q,N],[e,z1,H-z1,H-e]);
    for _ in range(3):z[1:-1]=np.convolve(np.pad(z,3,'edge'),np.ones(7)/7,'valid')[1:-1]*(tt[1:-1]>.35)*(tt[1:-1]<N-.35)+z[1:-1]*((tt[1:-1]<=.35)|(tt[1:-1]>=N-.35))
    b=smooth((z-z1)/(H-2*z1));th=np.radians(spring_turn)+hand*2*math.pi*tt
    hx=A(1,0,0);hy=A(0,1,0);lx=hx-a*(hx@a);lx/=np.linalg.norm(lx);ly=np.cross(a,lx)
    p=eye+a*s0+z[:,None]*a+rc*(np.cos(th)[:,None]*((1-b)[:,None]*lx+b[:,None]*hx)+np.sin(th)[:,None]*((1-b)[:,None]*ly+b[:,None]*hy))
    sp=C.pipe(p,w/2,10,raw=True);big=20
    sp=C.cut(sp,[C.rod(at(s0),at(s0-3),big,8),C.rod(cu,cu+UP*3,big,8)])
    C.make(k+'_spring',P(sp,'shock_red'),'shock_red',col,MATS,50)
    # ================= lower bolt from behind; front: own washer and nut, rear: weld nut on the arm
    y1=eye[1]+hs+ear[1];y0_=eye[1]-hs-ear[0];rb=S['bolt']/2;Y_=lambda u,v,r,n=20,r2=-1:C.Y(u,v,eye[0],eye[2],r,n,r2)
    tip=y0_-(1.75 if sep_nut else 1.45);f=[P(U_([Y_(y1,y1+.2,1.28,28),Y_(y1+.2,y1+.34,1.24,28,1.0),Y_(y1+.18,y1+.98,.98,6),Y_(y1+.98,y1+1.1,.98,6,.82)])-Y_(y1+.98,y1+1.3,.55,18,.62),'zinc'),P(Y_(y0_-.95,y1+.05,rb,20),'zinc'),C.thread((eye[0],tip,eye[2]),(eye[0],y0_-.9,eye[2]),rb,.17,'zinc',18)]
    if sep_nut:f+=[P(U_([Y_(y0_-.26,y0_,1.12,28)]),'steel'),P(U_([Y_(y0_-1.16,y0_-.25,1.05,6),Y_(y0_-1.28,y0_-1.16,.88,6,1.05)]),'zinc')]
    C.make(k+'_shock_bolt',U_(f),'zinc',col,MATS)
    # ================= joints
    l=lambda v:[round(float(c),3) for c in v];arm=k+'_lower_arm';man='manual 583882970' if k=='front' else 'manual 584153706'
    def j(n,A_,B_,t,p,d,s,src,by):J[n]=dict(a=A_,b=B_,type=t,at=l(p),dir=l(d),size=s,src=src,by=by)
    j(k+'_shock.lower_arm',arm,k+'_shock','bore',eye,(0,1,0),S['bolt'],man,[k+'_shock_bolt'])
    j(k+'_shock_bolt.lower_arm',arm,k+'_shock_bolt','thread',(eye[0],y0_,eye[2]),(0,1,0),S['bolt'],man,'itself')
    j(k+'_shock_mount.tower','body',k+'_shock_mount','face',top,(0,0,-1),2*sr,man,[k+'_shock_top_nuts'])
    j(k+'_shock_top_nuts.mount',k+'_shock_mount',k+'_shock_top_nuts','thread',top+ts[0]+UP*SHEET,(0,0,1),1.0,man,'itself')
    j(k+'_shock_mount.rod',k+'_shock',k+'_shock_mount','bore',ah(2.7),a,1.0,man,'itself')
    j(k+'_spring.seat',k+'_shock',k+'_spring','clamp',at(s0),a,2*rc,man+'; ends: manual 583906066','itself')
    j(k+'_shock_boot.rod',k+'_shock',k+'_shock_boot','plug',ah(lift),a,1.0,'manual 583906066, 583904351','itself')
    print(f'{k}: L {L:.2f} seat at {s0:.2f} = {at(s0).round(2)} (hp {S["seat"]*L:.2f}), spring {H:.2f} long, {N} coils, pitch {(H-2*z1)/(N-2):.2f}, dish r {Rc+.54:.2f}, tilt {math.degrees(math.acos(a[2])):.1f}')
# seat of the front: hp.F_SHOCK['seat'] puts the dish (r 5.74) into the upper arm's window (half_y 4.4), so it is raised until it clears the arm
FRONT_SEAT=max(hp.F_SHOCK['seat'],.55)
corner('front',hp.F_SHOCK,FRONT_SEAT,(.45,.45),6.6,1,True,False,(8.2,0),40,3.2)
corner('rear',hp.R_SHOCK,hp.R_SHOCK['seat'],(.4,.4),7.6,1,False,True,(11.0,0),40,4.2)
json.dump(J,open(ROOT+'/../joints/shock.json','w'),indent=1)
save('shock')
