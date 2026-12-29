"""Clutch pedal assembly (key pedals): bracket, pedal, pad, push rod, clevis, switches. cm, car axes.
./b.sh model/pd_clutch.py [check] -> work/pd_clutch.blend, work/pd_clutch_joints.json
Shapes from the service manual: exploded view 527236538, side view 527130944 (big.png). Q(X,Y) turns a pixel of the side view into (y, z).
Where the two drawings give no size (everything along x, small radii, sheet thickness) it is an estimate and marked so in the joints."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json
from base import *
import csg
from csg import M,m,paint,union,cut,place,rod,hull,ball,rev,loft,pipe,thread,X as Xr,Y as Yr,spline as cspline
from scipy.interpolate import PchipInterpolator as Pch
# everything is drawn in the frame of the manual's side view (rod axis 61.66, wall sheet at y 57.55) and moved by SH3 to its place in the car at the end of build(); joints get it when they are written
A=np.array;PL=json.load(open(H+'/place_pedals.json'));CL=PL['clutch']
Q=lambda X,Y:(57.4+(X-372)/54.5,-14.4-(Y-557)/54.5)
PX=61.66;SH3=A(CL['shift'],float);DX,DY,DZ=(float(v) for v in SH3);RZ=CL['rod_z']-DZ;PY,PZ=CL['pivot'][0]-DY,CL['pivot'][1]-DZ;CY,CZ=CL['rod_pin'][0]-DY,CL['rod_pin'][1]-DZ;PADX=CL['pad_x']-DX;ST=[(s[0]-DX,s[1]-DZ) for s in CL['bracket_studs_xz']];STROKE=CL['stroke_deg']
WJ=json.load(open('/mnt/project-files/garage-app/incoming/clutch-pedal/second/wall_joints.json'))      # joints to the car's sheet: agreed with the body thread, copied unchanged
# ---------- shapes
def area(P):P=A(P);x,y=P[:,0],P[:,1];return .5*(x*np.roll(y,-1)-np.roll(x,-1)*y).sum()
def inset(P,b):
    """every point of a counterclockwise outline moved b into the shape (mitre). A clockwise one is a hole: it grows"""
    P=A(P,float);a=P-np.roll(P,1,0);c=np.roll(P,-1,0)-P;a/=np.linalg.norm(a,axis=1)[:,None];c/=np.linalg.norm(c,axis=1)[:,None]
    na=np.c_[-a[:,1],a[:,0]];nc=np.c_[-c[:,1],c[:,0]];s=na+nc;return P+b*s/np.maximum(.35,1+(na*nc).sum(1))[:,None]
def fil(pts,r=.2,n=5):
    """outline with rounded corners: points (x, y) or (x, y, own radius)"""
    if area([p[:2] for p in pts])<0:pts=pts[::-1]
    o=[];k=len(pts)
    for i,p in enumerate(pts):
        R=p[2] if len(p)>2 else r;q=A(p[:2],float);u=A(pts[i-1][:2])-q;v=A(pts[(i+1)%k][:2])-q;lu,lv=np.linalg.norm(u),np.linalg.norm(v);u/=lu;v/=lv
        c=np.clip(u@v,-1,1);t=math.acos(c)
        if R<=0 or t>math.pi-.05:o.append(q);continue
        d=min(R/math.tan(t/2),lu*.48,lv*.48);R=d*math.tan(t/2);w=(u+v)/np.linalg.norm(u+v);C=q+w*R/math.sin(t/2);a=q+u*d-C;b=q+v*d-C
        a0=math.atan2(a[1],a[0]);da=(math.atan2(b[1],b[0])-a0+math.pi)%(2*math.pi)-math.pi;K=max(1,round(n*abs(da)/1.57))
        o+=[C+R*A((math.cos(a0+da*j/K),math.sin(a0+da*j/K))) for j in range(K+1)]
    return A(o)
def circ(x,y,r,n=24):return A([(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)])
def slab(P,h,holes=(),prof=None,b=.05):
    """outline P (with holes) h thick along z, edges bevelled by b, or shaped by prof [(z, inset)]"""
    P=A(P,float);P=P[::-1] if area(P)<0 else P;H=[A(q,float)[::-1] if area(q)>0 else A(q,float) for q in holes]
    prof=prof or [(0,b),(b,0),(h-b,0),(h,b)];C=[P]+H;v=[];f=[];off=np.cumsum([0]+[len(c) for c in C]);N=off[-1]
    for z,i in prof:
        for c in C:q=inset(c,i) if i else c;v.append(np.c_[q,np.full(len(q),z)])
    for l in range(len(prof)-1):
        for k,c in enumerate(C):
            n=len(c);a=off[k]+np.arange(n);d=off[k]+(np.arange(n)+1)%n;lo=l*N;f+=[np.c_[a+lo,d+lo,d+lo+N],np.c_[a+lo,d+lo+N,a+lo+N]]
    for l in(0,len(prof)-1):t=A(m.triangulate([x[:,:2] for x in v[l*len(C):(l+1)*len(C)]]))+l*N;f.append(t if l else t[:,::-1])
    g=M(m.Mesh64(np.vstack(v),np.vstack(f).astype('uint64')));assert not g.is_empty(),g.status();return g
def round_ends(h,r,k=4):
    s=[(r-r*math.cos(a),r-r*math.sin(a)) for a in np.linspace(0,math.pi/2,k+1)];return s+[(h-z,i) for z,i in s[::-1]]
yz=lambda g,x:place(g,(x,0,0),(1,0,0),(0,1,0))        # drawn in (y, z), goes to +x from x
xz=lambda g,y:place(g,(0,y,0),(0,-1,0),(1,0,0))       # drawn in (x, z), goes to -y from y
def cbox(lo,hi,b=.05,r=0):
    """box between two corners, edges bevelled, corners of the x-y outline rounded by r"""
    lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);P=fil([(lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1])],r) if r else [(lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1])]
    return slab(P,hi[2]-lo[2],b=b).translate((0,0,float(lo[2])))
def tube_(a,b,r,ri,n=40,c=.04):
    a,b=A(a,float),A(b,float);L=np.linalg.norm(b-a);return rev([(ri+c,0),(r-c,0),(r,c),(r,L-c),(r-c,L),(ri+c,L),(ri,L-c),(ri,c)],a,b-a,n)
def cyl(a,b,r,n=32,c=.04):
    a,b=A(a,float),A(b,float);L=np.linalg.norm(b-a);return rev([(0,0),(r-c,0),(r,c),(r,L-c),(r-c,L),(0,L)],a,b-a,n)
def hexa(p,d,af,h,ri=0,fl=0,fh=.12,up=None,both=True):
    """hexagon (nut or head) from p along d with turned corners, optional flange, optional bore"""
    d=A(d,float);d/=np.linalg.norm(d);p=A(p,float);c=af/2/math.cos(math.pi/6);k=c-af/2*.96
    g=place(M.cylinder(h,c,c,6),p,d,up)^rev([(0,0),(c-(k if both and not fl else 0),0),(c+.01,k*.6),(c+.01,h-k*.6),(c-k,h),(0,h)],p,d,48)
    if fl:g=union([g,rev([(0,0),(fl-.02,0),(fl,.03),(fl,fh*.6),(af*.5,fh*1.6),(0,fh*1.6)],p,d,40)])
    if ri:g=cut(g,[rod(p-d*.1,p+d*(h+.1),ri,28),rod(p-d*.001,p+d*.07,ri+.07,28,ri),rod(p+d*(h-.07),p+d*(h+.001),ri,28,ri+.07)])
    return g
def bead(ps,r,closed=False,mt='metalblk',n=8,seed=1):
    """weld bead: a slightly uneven round string"""
    q=cspline([A(p,float) for p in ps],3 if len(ps)>9 else 8) if len(ps)>2 else np.linspace(A(ps[0],float),A(ps[1],float),14)
    return paint(pipe(q,lambda t:r*(1+.16*math.sin(t*len(q)*.95+seed))*(1 if .03<t<.97 else .7),n,raw=True),mt)
def ringbead(p,ax,R,r,mt='metalblk',k=36):
    B=csg.basis(ax);a=np.linspace(0,2*math.pi*.985,k);return bead([A(p)+R*(B[:,0]*math.cos(t)+B[:,1]*math.sin(t)) for t in a],r,mt=mt)
O={};ORG={};MT={};BEV={}
def ob(name,g,mt,org,bev=0):
    g=union(g) if isinstance(g,(list,tuple)) else g;O[name]=g;ORG[name]=tuple(float(v) for v in org);MT[name]=mt;BEV[name]=bev
# ---------- switch axis: F = middle of the front face of the body, a = down to the front, v = square to it, up to the front
XS=60.4;_t=math.radians(CL['switch_axis_down_to_front_deg']);F=A((XS,*Q(1280,490)));aS=A((0,-math.cos(_t),-math.sin(_t)));vS=A((0,-math.sin(_t),math.cos(_t)))
S=lambda s,x=0,v=0:F+aS*s+A((x,0,0))+vS*v
def on_axis(g,s):return place(g,S(s),aS,(1,0,0))      # drawn in (x, v), goes along the axis from s
TAB_R,TAB_F,SHANK,TIP=1.95,2.25,2.75,2.95              # along the axis: bracket tab, end of the thread, tip of the plunger = stopper
# clutch switch connector: its cable is fixed at the splice P and turns there when it is unplugged, about vS, away from the socket
PLUGM=S(-4.2);SPL=5.5;SPLICE=PLUGM+A((-SPL,0,0));SPD=A((-.6,0,0))+aS*.8;UNPLUG=20      # SPD: the way the harness leaves P
PL2=lambda x,b:PLUGM+A((x,0,0))-aS*b                    # plug plane: x sideways, b backwards along the axis
def swing(v,deg):t=math.radians(deg);v=A(v,float);return v*math.cos(t)+np.cross(vS,v)*math.sin(t)+vS*(vS@v)*(1-math.cos(t))
# x places along the pivot
WO=(62.60,62.82);WI=(58.88,59.10);ARM=(61.36,61.96);SH=.22
HUB=(59.27,62.43)
# ---------- master cylinder nose, wall tube, piston
def nose():
    c=A((PX,0,RZ));P=lambda y:c+(0,y,0);g=[]
    body=rev([(.72,55.5),(1.0,55.5),(1.0,58.62),(.95,58.70),(.80,58.70),(.76,58.66),(.76,58.60),(.80,58.60),(.80,58.45),(.72,58.45),(.72,55.6)],c,(0,1,0),48)
    g.append(paint(body,'alu'))
    g.append(paint(rev([(.97,57.42),(1.16,57.42),(1.18,57.45),(1.18,59.03),(1.16,59.10),(1.09,59.10),(1.07,59.06),(1.07,57.60),(.97,57.60)],c,(0,1,0),48),'zinc'))
    g.append(paint(rev([(1.12,57.55),(1.60,57.55),(1.62,57.58),(1.60,57.67),(1.26,57.71),(1.12,57.71)],c,(0,1,0),48),'zinc'))                  # lip on the wall round the opening of 2.76 (estimate)
    a=[math.radians(t) for t in np.linspace(-58,238,40)];g.append(paint(cut(rev([(.68,58.47),(.81,58.47),(.81,58.58),(.68,58.58)],c,(0,1,0),48),[Yr(58.4,58.7,PX,RZ-.72,.2,12)]),'steel'))
    for s in(-1,1):e=(PX+s*.27,58.525,RZ-.60);g.append(paint(cut(Yr(58.47,58.58,e[0],e[2],.13,16),[Yr(58.4,58.7,e[0],e[2],.055,12)]),'steel'))
    ob('pedal_master_nose',g,'alu',(PX,57.4,RZ))
    ob('pedal_master_piston',[paint(rev([(0,57.48),(.66,57.48),(.70,57.52),(.70,57.95),(.60,58.0),(.60,58.36),(.56,58.40),(.43,58.40),(.40,58.34),(.40,58.02),(.34,57.90),(.20,57.845),(0,57.83)],c,(0,1,0),40),'steel'),
        paint(rev([(.6,57.52),(.715,57.55),(.715,57.72),(.6,57.76)],c,(0,1,0),40),'rubber')],'steel',(PX,57.83,RZ))
# ---------- bracket
SLOPE=(A(Q(1642,238))-A(Q(1060,495)));SLOPE/=np.linalg.norm(SLOPE);NUP=A((-SLOPE[1],SLOPE[0]))
def bracket():
    zlow=-21
    up=[(*Q(400,391),0),(*Q(600,350),1),(*Q(666,330),.25),(*Q(653,246),.62),(*Q(800,214),3),(*Q(950,190),3),(*Q(1130,170),3),(*Q(1800,167),0),(Q(1800,0)[0],zlow,0),(Q(400,0)[0],zlow,0)]
    P=fil(up,.3,6);w=WO[1]-WI[0];outer=yz(slab(P,w,prof=round_ends(w,.42)),WI[0])
    I=inset(P,SH);I[I[:,1]<-20,1]=-22;yb=Q(497,0)[0]
    wi=w-2*SH;inner=yz(slab(I,wi,prof=round_ends(wi,.2)),WI[0]+SH)
    lo=[(*Q(480,737),0),(*Q(700,714),.6),(*Q(742,690),.5),(*Q(744,560),.5),(*Q(765,520),.3),(*Q(800,497),.4),(*Q(1060,496),.6),(*Q(1650,235),0),(85,0,0),(58,0,0)]
    li=[(*Q(480,612),0),(*Q(640,570),1),(*Q(790,500),1),(*Q(1060,480),1),(*Q(1650,219),0),(85,0,0),(58,0,0)]
    keep=union([yz(m.CrossSection([fil(lo,.3,5)]).extrude(3),61.0),yz(m.CrossSection([fil(li,.3,5)]).extrude(3),58.0)])
    sh=(outer-inner)^keep^M.cube((20,Q(1642,0)[0]-yb+.05,40)).translate((52,yb-.05,-30))
    # long bead pressed out of the outer wall, below the pivot
    za,zb=-13.13,-12.10;bp=lambda g_:slab(fil([(60.35,za+g_),(66.4,za+g_),(66.4,zb-g_),(60.35,zb-g_)],.5-g_,6),1,prof=[(0,0),(.5,0),(.62,.03),(.68,.13)])
    b_out=yz(slab(fil([(60.2,za),(66.6,za),(66.6,zb),(60.2,zb)],.5,7),.40,prof=[(0,0),(.2,0),(.30,.10),(.34,.16)]),WO[1]-.2)
    b_in=yz(slab(fil([(60.2,za),(66.6,za),(66.6,zb),(60.2,zb)],.5,7),.40,prof=[(0,.10),(.2,.10),(.30,.20),(.34,.26)]),WO[0]-.2)
    sh=(sh+(b_out^yz(M.cube((40,30,1.0)).translate((50,-30,0)),WO[0]+.05)))-b_in
    top=lambda pts,r=.25,n=5:m.CrossSection([fil([(x,y,*k) for y,x,*k in pts],r,n)]).extrude(8).translate((0,0,-10.2))     # cut through the top sheet, given as (y, x)
    X0=WO[1]
    sh=cut(sh,[top([(65.8,X0-1.15,.3),(66.35,X0-2.75,.3),(69.95,X0-2.95,.3),(69.6,X0-1.3,.3)]),
        top([(72.1,X0-1.15,.3),(72.6,X0-2.85,.35),(77.7,X0-2.85,.3),(77.75,X0-2.2,.18),(79.6,X0-2.1,.3),(79.6,X0-1.3,.35),(77.8,X0-1.3,.2),(77.1,X0-.85,.3)]),
        M.cylinder(8,.21,.21,20).translate((X0-1.87,64.45,-10.2))])
    holes=[Xr(WO[0]-.4,WO[1]+.4,PY,PZ,.52,32),Xr(WI[0]-.4,WI[1]+.4,PY,PZ,.52,32)]
    sh=cut(sh,holes);g=[sh]
    # outward flange along the sloping lower edge, wider at the rear where a hole sits
    o=A(Q(1060,495));L=np.linalg.norm(A(Q(1642,238))-o)
    fl=fil([(.15,-.12,0),(.55,.55,.3),(7.6,.62,.8),(8.4,1.75,.7),(L-.02,1.75,.7),(L-.02,-.12,0)],.3,6)
    g.append(place(slab(fl,SH,holes=[circ(L-1.15,1.05,.33)],b=.035),(WO[1]-.10,*(o-NUP*.10)),(0,*NUP),(0,*SLOPE)))   # local x along the slope, y inboard: turned below
    f=g.pop();R=np.c_[A((0,*SLOPE)),A((1,0,0)),A((0,*SLOPE)) if False else np.cross((0,*SLOPE),(1,0,0))]
    d3=R[:,2];p0=A((WO[1]-.10,*(o+NUP*.02)));p0=p0-(d3*SH if d3[2]>0 else 0);g.append(slab(fl,SH,holes=[circ(L-1.15,1.05,.33)],b=.035).transform(np.c_[R,p0]))
    # front plate with studs, standoff collars, small hole
    cir=[(64.05,-12.25,1.19),(64.1,-17.0,.9),(62.35,-19.9,.57),(60.95,-19.9,.57),(59.15,-16.55,1.12),(59.2,-12.05,1.1)]
    pl=csg.disc_outline(cir,40);yb,yf=Q(497,0)[0],Q(465,0)[0]
    g.append(xz(slab(pl,yb-yf,holes=[circ(PX,RZ,.92,32),circ(63.75,-17.05,.24,20),circ(59.6,-13.6,.24,20)],b=.07),yb))
    for x,z in ST:
        g.append(paint(tube_((x,57.55,z),(x,yf+.01,z),.80,.42,36,.05),'zinc'));g.append(paint(cyl((x,yb-.02,z),(x,yb+.13,z),.62,32,.05),'zinc'))
        g.append(paint(rod((x,55.35,z),(x,yf+.1,z),.385,20),'zinc'));g.append(thread((x,55.4,z),(x,53.15,z),.40,.125,'zinc',20))
    # stop for the pressed pedal, folded strip welded to the plate
    c=[A(Q(494,806)),A(Q(556,871)),A(Q(640,818))];t=.13
    n1=A((c[1]-c[0])[::-1]*(-1,1));n1/=np.linalg.norm(n1);n2=A((c[2]-c[1])[::-1]*(-1,1));n2/=np.linalg.norm(n2);n1*=np.sign(n1[1]);n2*=np.sign(n2[1])
    nm=(n1+n2);nm/=1+n1@n2
    sp=fil([c[0]+n1*t,c[1]+nm*t,c[2]+n2*t,c[2]-n2*t,c[1]-nm*t,c[0]-n1*t],.0)
    sp=fil([(*(c[0]+n1*t),0),(*(c[1]+nm*t),.2),(*(c[2]+n2*t),0),(*(c[2]-n2*t),0),(*(c[1]-nm*t),.45),(*(c[0]-n1*t),0)],.1,5)
    g.append(yz(slab(sp,1.9,b=.045),PX-.95))
    g.append(bead([(PX-.85,yb+.02,c[0][1]+.17),(PX+.85,yb+.02,c[0][1]+.17)],.13))
    # tab for the clutch switch: plate square to the switch axis, leg on the inside of the outer wall
    tb=[(WI[1]-XS,-.45,0),(WI[1]-XS,1.70,0),(WO[0]-XS,1.70,0),(WO[0]-XS,-.45,0),(1.15,-1.12,.25),(-.75,-1.12,.25)]
    g.append(on_axis(slab(fil(tb,.1,4),TAB_F-TAB_R,holes=[circ(0,0,.52,28)],b=.04),TAB_R))
    leg=[(*(S(TAB_R+.04,0,1.7)[1:]),0),(*(S(TAB_R+.04,0,-.40)[1:]),.1),(*(S(3.05,0,.15)[1:]),.3),(*(S(3.05,0,1.7)[1:]),.2)]
    g.append(yz(slab(fil(leg,.1,4),.22,b=.035),WO[0]-.21))
    g.append(cut(hexa(S(TAB_R+.01),-aS,1.4,.55,.505,up=(1,0,0)),[]))                                                   # weld nut
    # studs for the interlock switch, welds
    for y,z in IL_ST:g+=[paint(rod((WO[0]-.05,y,z),(WO[1]+1.35,y,z),.235,20),'zinc'),thread((WO[1]+1.3,y,z),(65.02,y,z),.25,.08,'zinc',20),paint(cyl((WO[1]-.01,y,z),(WO[1]+.07,y,z),.42,28,.03),'zinc'),paint(cyl((WO[0]-.06,y,z),(WO[0]+.02,y,z),.30,24,.03),'zinc')]
    g.append(bead([(WO[1]+.02,yb+.04,z) for z in(-16.8,-15,-13.6)],.14,seed=2));g.append(bead([(WI[0]-.02,yb+.04,z) for z in(-14.7,-13.4,-12.0)],.14,seed=3));g.append(bead([(x,yb+.05,Q(0,366)[1]) for x in(59.6,61,62.3)],.14,seed=4))
    ob('pedal_bracket',g,'metalblk',(ST[0][0],57.4,ST[0][1]),.03)
IL_ST=[Q(550,673),Q(695,673)]
# ---------- pivot
def pivot():
    c=A((0,PY,PZ));p=lambda x:c+(x,0,0)
    ob('pedal_pivot_bolt',[hexa(p(WI[0]),(-1,0,0),1.4,.62,0,.92,.12,up=(0,0,1)),rod(p(WI[0]-.02),p(62.75),.495,28),thread(p(62.70),p(64.15),.495,.125,'zinc',28)],'zinc',p(WI[0]))
    nx=WO[1]+.24
    lw=cut(tube_(p(WO[1]+.01),p(nx),.88,.53,40,.03),[place(M.cube((.14,1.2,1)).translate((-.07,.3,-.5)),p(62.93),(1,.0,0),(0,.96,.28))])
    ob('pedal_pivot_nut',[hexa(p(nx),(1,0,0),1.4,.80,.505,0,up=(0,0,1)),lw],'zinc',p(WO[1]))
    ob('pedal_pivot_spacer',tube_(p(WI[1]+.003),p(WO[0]-.003),.70,.53,44,.05),'steel',p(WO[0]))
    b=[]
    for x,d in((HUB[0],1),(HUB[1],-1)):
        q=lambda h:p(x+d*h);g=rev([(.71,-.155),(1.0,-.155),(1.03,-.125),(1.03,-.03),(1.0,-.003),(.855,-.003),(.845,.02),(.845,1.12),(.81,1.18),(.71,1.18)],p(x),(d,0,0),44)
        b.append(cut(g,[place(M.cube((.09,.8,1.6)).translate((-.045,.5,-.2)),p(x),(d,0,0),(0,1,0))]))
    ob('pedal_bushings',b,'cloud',p(PX))
# ---------- pedal arm
FRONT=[(830,283),(805,303),(812,345),(850,430),(866,482),(890,512),(905,560),(926,604),(940,640),(950,690),(955,740),(945,800),(925,865),(890,985)],[(890,985),(912,1000),(915,1080),(930,1155),(955,1230),(990,1320),(1040,1470),(1130,1600),(1230,1700),(1310,1748)]
REAR=[(992,262),(1040,358),(1095,470),(1133,560),(1142,640),(1130,740),(1108,825),(1080,900)],[(1080,900),(1040,915),(1031,975),(1033,1040),(1055,1130),(1090,1230),(1125,1320),(1200,1520),(1290,1585),(1385,1685),(1430,1748)]
TH=.60
def edge(parts,start):
    a=[]
    for i,s in enumerate(parts):
        s=[p for k,p in enumerate(s) if k==0 or p[1]>s[k-1][1]];a.append((s[0][1],s[-1][1],Pch([p[1] for p in s],[p[0] for p in s])))
    def f(Y):
        for y0,y1,g in a:
            if Y<=y1:return float(g(max(Y,y0)))
        return float(a[-1][2](a[-1][1]))
    return f
fr=edge(FRONT,0);re_=edge(REAR,0)
SHIFT=PADX+.35-PX                                       # sideways set of the lower arm, inboard
def lat(Y):
    t=min(1,max(0,(Y-880)/(1450-880)));return SHIFT*t*t*(3-2*t)
def arm():
    ys=sorted(set([262,268,276,283,290,303]+[k for s in FRONT+REAR for _,k in s if 303<=k<=1748]+list(range(310,1745,13))+[697+d for d in(0,2,6,12,20)]+[1540-d for d in(0,2,6,12,20)]))
    ys=[y for i,y in enumerate(ys) if i==0 or y-ys[i-1]>=2 or y in(283,303)]
    top=lambda Y:925-(Y-243)*2.4 if Y<283 else fr(Y);tr=lambda Y:re_(Y)
    R=[]
    B0,B1,HW=697,1540,24
    for Y in ys:
        xf,xr=top(Y),tr(Y)
        if Y<=283:xf=min(xf,xr-90)
        s=(lat(Y+4)-lat(Y-4))/(8/54.5);th=TH*math.sqrt(1+s*s);z=Q(0,Y)[1];o=PX+lat(Y);yf,yr=Q(xf,0)[0],Q(xr,0)[0]
        d=0;hw=0
        if B0<Y<B1:
            e=min(Y-B0,B1-Y);hw=HW/54.5*(1 if e>HW else math.sqrt(1-(1-e/HW)**2))*min(1,(xr-xf)/190+.15)
        mid=(yf+yr)/2;hw=max(hw,.015);h2=th/2;c=.07;dp=.20*min(1,max(0,hw-.02)/.18);iw=max(hw-.12,hw*.4)
        out=[(yf,-h2+c),(yf,h2-c),(yf+c,h2),(yf+.17,h2),(mid-hw-.03,h2),(mid-iw,h2-dp),(mid,h2-dp*1.05),(mid+iw,h2-dp),(mid+hw+.03,h2),(yr-.17,h2),(yr-c,h2),(yr,h2-c),(yr,-h2+c),(yr-c,-h2),(yr-.17,-h2),(mid+hw+.16,-h2),(mid+iw+.05,-h2-dp),(mid,-h2-dp),(mid-iw-.05,-h2-dp),(mid-hw-.16,-h2),(yf+.17,-h2),(yf+c,-h2)]
        R.append([(o+x,y,z) for y,x in out])
    return loft(R),R
def bend(g,R,C):
    """local (x, down along the pad, out of the pad) laid on the curved pad surface; C = middle of the finished surface"""
    t=A((0,*PL['toe_dir'][1:]));t/=np.linalg.norm(t);n=A((0,-t[2],t[1]))
    def f(v):
        v=np.asarray(v);a=v[:,1]/R;r=R+v[:,2];return A(C)+v[:,:1]*A((1.,0,0))+(r*np.sin(a))[:,None]*t+((r*np.cos(a))-R)[:,None]*n
    return g.warp_batch(f)
PADC=(PADX,CL['pad_mid_rest'][0]-DY,CL['pad_mid_rest'][1]-DZ);PR=13.0
def pad_at(x,u,w=0):
    t=A((0,*PL['toe_dir'][1:]));t/=np.linalg.norm(t);n=A((0,-t[2],t[1]));a=u/PR;d=n*math.cos(a)+t*math.sin(a);return A(PADC)-n*PR+A((x,0,0))+d*(PR+w),d
WELD_END=1.45
SCR=[(-1.42,-2.25),(1.50,2.25)]                        # studs on the back of the cover, nuts behind the pad plate (no fastener shows on the front in the scan)
def pad_outline(g=0):return fil([(-2.12,-3.25,.8),(2.12,-3.25,.8),(2.12,3.25,.8),(-2.12,3.25,.8)],.8,7)
# local x of the pad is car x, local y is down: outline seen from the driver is (x, -y)
TA,TP,RUB=.42,.28,.10                                  # cover (sheet and rubber mat), pad plate of the pedal, rubber standing proud (the rubber is the finished surface)
PADL=4.35;SLOTS=[(y,x,1.55) for y in(3.35,1.9,.45,-2.15,-3.45) for x in(-1.17,1.17)]      # ten slots as in the photos; the plain band at -.85 carries lettering on the car
def pedal():
    g,R=arm();c=A((0,PY,PZ));p=lambda x:c+(x,0,0)
    wtop=-RUB-TA
    pp=slab(pad_outline(),TP,holes=[circ(x,u,.28,20) for x,u in SCR],b=.06).translate((0,0,wtop-TP)).refine_to_length(.45);pp=bend(pp,PR,PADC)
    lid=bend(slab([(-3.4,-3.20),(3.4,-3.20),(3.4,6),(-3.4,6)],6).translate((0,0,wtop-TP+.06)).refine_to_length(.6),PR,PADC)     # what lies beyond the back of the plate is cut off the arm
    seats=[rod(q-d*(TA+TP-.016),q-d*(TA+TP+.3),.60,28) for q,d in(pad_at(x,u,-RUB) for x,u in SCR)];g=g-lid-yz(m.CrossSection([[Q(1200,1790),Q(1500,1790),Q(1500,1656),Q(1300,1748)][::-1]]).extrude(6),56);parts=[g,cut(pp,seats)]
    parts.append(tube_(p(HUB[0]),p(HUB[1]),1.05,.80,48,.05))
    parts+=[ringbead(p(ARM[1]+.03),(1,0,0),1.09,.10),ringbead(p(ARM[0]-.03),(1,0,0),1.09,.10,)]
    # tab for the stopper: face square to the switch axis, leg on the inboard side of the arm
    s0,s1=TIP+.25,TIP+.47;x0,x1=59.72-XS,ARM[0]-XS+.02
    parts.append(on_axis(slab(fil([(x0,.95,.22),(x1,.95,.03),(x1,-1.05,.03),(x0,-1.05,.35)],.1,5),s1-s0,holes=[circ(0,0,.262,20)],b=.035),s0))
    leg=[(*S(s0+.03,0,.95)[1:],.05),(*S(s0+.03,0,-1.05)[1:],.05),(*S(s0+1.35,0,-1.05)[1:],.3),(*S(s0+1.35,0,.95)[1:],.3)]
    parts.append(yz(slab(fil(leg,.1,4),.24,b=.035),ARM[0]-.22))
    parts.append(bead([A((ARM[0]-.02,*S(s0+1.38,0,v)[1:])) for v in(-.8,0,.75)],.08,seed=5))
    # welds between arm and pad plate, both sides
    for sx in(-1,1):
        R=[];us=np.linspace(-2.72,WELD_END,17)
        for u in us:                                       # even fillet: flat legs on the plate and on the arm, slightly hollow face, run-out at both ends
            a,d=pad_at(0,u,wtop-TP);a=a+A((SHIFT+PX-PADX+sx*TH/2,0,0));e=min(u-us[0],us[-1]-u)/.22;k=.21*(math.sqrt(max(0,1-(1-e)**2)) if e<1 else 1)+.012
            q=[(-.05,-.05),(k,-.05)]+[(k*(1-.13*math.sin(2*t))*math.cos(t),k*(1-.13*math.sin(2*t))*math.sin(t)) for t in np.linspace(0,math.pi/2,6)]+[(-.05,k)]
            R.append([a+A((sx*x,0,0))-d*y for x,y in q])
        parts.append(loft(R))
    g=cut(union(parts),[rod(p(HUB[0]-.1),p(HUB[1]+.1),.855,44),rod(p(HUB[0]-.001),p(HUB[0]+.05),.905,44,.855),rod(p(HUB[1]-.05),p(HUB[1]+.001),.855,44,.905),Xr(60,63,CY,CZ,.54,32),Xr(ARM[1]-.05,ARM[1]+.01,CY,CZ,.54,32,.60),Xr(ARM[0]-.01,ARM[0]+.05,CY,CZ,.60,32,.54)])
    ob('pedal_clutch',max(g.decompose(),key=lambda s:s.volume()),'metalblk',(PX,PY,PZ))
def pad():
    import pd_covers as PC
    al,ru=PC.cover(lambda g:bend(g,PR,PADC),lambda v:0.,lambda v:2.40,-PADL,PADL,SLOTS,r=.75)
    ru=cut(ru,[bend(M.cylinder(1,.45,.45,24).translate((x,u,-RUB-TA-.87)),PR,PADC) for x,u in SCR]);s=[al,ru]
    for x,u in SCR:
        p,d=pad_at(x,u,-RUB);q=lambda h:p+d*h
        s+=[paint(rev([(0,0),(.44,0),(.44,.08),(.26,.16),(.24,.2),(.24,.62),(0,.62)],q(-TA+.16),-d,20),'zinc'),thread(q(-.84),q(-1.35),.245,.08,'zinc',20)]
    ob('pedal_pad',s,'alu',PADC)
    ob('pedal_pad_nuts',[hexa(q_,-d,.8,.45,.25,.55,.10) for q_,d in ((pad_at(x,u,-RUB)[0]-pad_at(x,u,-RUB)[1]*(TA+TP-.014),pad_at(x,u,-RUB)[1]) for x,u in SCR)],'zinc',pad_at(*SCR[0],-RUB-TA-TP)[0])
def stopper():
    s=TIP;ob('pedal_stopper',rev([(0,0),(.42,0),(.56,.05),(.60,.13),(.60,.20),(.56,.245),(.255,.245),(.24,.27),(.24,.50),(.33,.56),(.33,.62),(.16,.86),(0,.88)],S(s+.002),aS,36),'rubbersh',S(s))
DECK=(59.52,61.9,-10.78)
# ---------- return spring. fold: how far the pedal is pressed (deg): the long leg goes with it
def spring_path(fold=0):
    rc,rw=1.215,.14;c=A((0,PY,PZ));f=math.radians(fold)
    x0,x1,N=60.93,59.52,4;P=[]
    h=A((0,Q(866,0)[0]-rw-.005,-13.0));h[1]=float(Q(fr(557-(-13.0+14.4)*54.5),0)[0])-rw-.01
    d=h[1:]-c[1:];d=A((d[0]*math.cos(f)+d[1]*math.sin(f),-d[0]*math.sin(f)+d[1]*math.cos(f)));hk=c[1:]+d
    P+=[(62.12,*hk),(61.6,*hk),(61.18,*hk),(61.0,*(hk+A((0,.10))@A(((math.cos(f),-math.sin(f)),(math.sin(f),math.cos(f)))))) ]
    P=[A(p) for p in P];ang=lambda a:A((math.cos(a),math.sin(a)))     # (y, z) round the pivot, clockwise from the front over the top to the rear
    a0=math.pi+f;first=c+A((x0,*(ang(a0)*rc)));P=cspline(P+[P[-1]+(first-P[-1])*.25+A((-.03,0,0)),P[-1]+(first-P[-1])*.7],6).tolist()
    k=N*26;P+=[(x0+(x1-x0)*i/k,*(c[1:]+ang(a0-(2*math.pi*N+f)*i/k)*rc)) for i in range(k+1)]
    e=A((x1,PY-rc,PZ));P+=cspline([e+(0,0,.12),e+(0,0,.55),e+(0,-.12,.80),e+(0,-.42,.86),A((x1,64.0,-10.33)),A((x1,Q(655,0)[0],Q(0,357)[1])),A((x1,61.45,-11.07)),A((x1,61.25,-11.23))],6).tolist()
    return P,rw
def spring():
    P,rw=spring_path();ob('pedal_return_spring',pipe(P,rw,10,raw=True),'steel',(PX,PY,PZ))
# ---------- push rod, locknut, clevis
WEB=(66.48,66.78);NOSE=66.10;BZ=Q(0,571)[1];BX=64.30;HEAD=Q(860,0)[0];EAR=.30;GAP=.50
def rodparts():
    c=A((PX,0,RZ));P=lambda y:c+(0,y,0)
    t=lambda r,y:(r,y)
    ob('pedal_push_rod',[rev([t(0,57.84),t(.17,57.87),t(.235,57.96),t(.25,58.06),t(.25,60.2),t(.36,60.42),t(.375,60.46),t(.375,64.12),(0,64.12)],c,(0,1,0),32),hexa(P(64.1),(0,1,0),1.0,.60,0,up=(0,0,1)),rod(P(64.68),P(64.82),.32,24),thread(P(64.80),P(66.84),.395,.125,'zinc',28)],'zinc',P(57.84))
    ob('pedal_push_rod_locknut',hexa(P(65.50),(0,1,0),1.2,.598,.402,0,up=(0,0,1)),'zinc',P(65.8))
    zt,zb=RZ+.80,RZ-.80;hd=[]
    side=lambda x:cut(yz(slab(fil([(WEB[0],zt,.05),(WEB[0],zb,.05),(CY-.35,CZ-.85,.3),(CY+.62,CZ-.85,.60),(CY+.86,CZ,.8),(CY+.62,CZ+.85,.60),(CY-.35,CZ+.85,.3)],.1,7),EAR,b=.04),x),[Xr(x-.1,x+EAR+.1,CY,CZ,.415,28)])
    g=[side(PX-GAP-EAR),side(PX+GAP)]
    U=[(PX-GAP-EAR,66.9),(PX-GAP-EAR,WEB[0],.32),(PX+GAP+EAR,WEB[0],.32),(PX+GAP+EAR,66.9),(PX+GAP,66.9),(PX+GAP,WEB[1],.1),(PX-GAP,WEB[1],.1),(PX-GAP,66.9)]
    g=[x-M.cube((3,.36,3)).translate((PX-1.5,WEB[0]-.05,RZ-1.5)) for x in g]+[slab(fil(U,0,5),zt-zb,b=.04).translate((0,0,zb))]
    g.append(rev([(0,NOSE),(.60,NOSE),(.65,NOSE+.05),(.65,WEB[0]+.02),(0,WEB[0]+.02)],c,(0,1,0),36))
    # ear folded outboard from the outer cheek, with the bolt that presses the interlock switch
    y0=HEAD+.62;y1=y0+.28;xe=65.12;zc=BZ;xs=PX+GAP+EAR
    e=xz(slab(fil([(xs-.12,zc+.85,0),(xs-.12,zc-.85,0),(xe,zc-.85,.35),(xe,zc+.85,.35)],.1,6),y1-y0,b=.04),y1);g.append(cut(e,[Yr(y0-.1,y1+.1,BX,BZ,.26,20)]))
    g.append(yz(slab(fil([(y0+.0,zc+.85,0),(y0+.0,zc-.85,0),(CY-.52,zc-.75,.1),(CY-.52,zc+.95,.1)],.05,3),.16,b=.03),xs-.17))
    br=hull(*[rod((xs-.02,y0+.28+.0,zc+s*.8),(xs-.02,y0+.28,zc+s*.81),.01,8) for s in(-1,1)])
    g.append(cut(M.cube((.22,.22,1.6)).translate((xs-.02,y1-.02,zc-.8)),[Z_(xs+.20,y1+.20,.215,zc)]))     # inner radius of the fold
    q=lambda h:A((BX,HEAD+h,BZ));dy=(0,1,0)
    bolt_=[rev([(0,0),(.52,0),(.68,.06),(.70,.12),(.70,.34),(.66,.38),(.46,.42),(.44,.64),(0,.64)],q(0),dy,40),rod(q(.6),q(.70),.258,20),thread(q(.68),q(1.45),.255,.08,'zinc',20)]
    g=union(g);g=cut(g,[rod(P(NOSE-.1),P(WEB[1]+.05),.402,28),rod(P(NOSE-.001),P(NOSE+.07),.47,28,.402)])
    ob('pedal_clevis',[g]+[paint(x,'zinc') if i<2 else x for i,x in enumerate(bolt_)],'zinc',(PX,CY,CZ))
def Z_(x,y,r,z):return M.cylinder(4,r,r,24).translate((x,y,z-2))
def pinparts():
    c=A((0,CY,CZ));p=lambda x:c+(x,0,0);xi=PX-GAP-EAR;xo=PX+GAP+EAR
    gz=xo+.14                                               # groove of the clip
    ob('pedal_clevis_pin',rev([(0,xi-.45),(.52,xi-.45),(.60,xi-.38),(.60,xi-.07),(.55,xi-.002),(.405,xi-.002),(.405,gz),(.30,gz),(.30,gz+.09),(.405,gz+.09),(.405,gz+.26),(.35,gz+.33),(0,gz+.33)],c,(1,0,0),36),'zinc',p(PX))
    ob('pedal_clevis_spacer',tube_(p(PX-GAP+.01),p(PX+GAP-.01),.53,.415,36,.04),'steel',p(PX))
    w=tube_(p(0),p(.045),.66,.43,48,.012).refine_to_length(.2)
    def wv(v):v=np.asarray(v).copy();a=np.arctan2(v[:,2]-CZ,v[:,1]-CY);v[:,0]+=xo+.045+.042*np.sin(3*a);return v
    ob('pedal_clevis_washer',w.warp_batch(wv),'steel',p(xo))
    r=m.CrossSection([circ(0,0,.72,40)])-m.CrossSection([circ(0,0,.50,40)]);cut_=m.CrossSection([[(-.27,-2),(.27,-2),(.27,0),(-.27,0)]]);r=r-cut_
    lug=lambda a:m.CrossSection([[(-.13,-.60),(.13,-.60),(.10,-.315),(-.10,-.315)][::1]]).rotate(a)
    r=r+(lug(75)^m.CrossSection([circ(0,0,.72,40)]))+lug(180)+lug(-75);r=r-m.CrossSection([circ(0,0,.308,32)])
    ob('pedal_clevis_clip',place(r.extrude(.075),p(gz+.007),(1,0,0),(0,1,0)),'steel',p(gz))
# ---------- clutch switch
def clswitch():
    ax=lambda P,s,h,**k:place(slab(P,h,**k),S(s),-aS,(-1,0,0))      # backwards along the axis. local y = +v
    rr=lambda w,h,r,cx=0,cy=0,n=4:A(rrect(w,h,r,n))+A((cx,cy))
    g=[ax(rr(1.9,2.44,.18),0,2.95,b=.07)]
    g.append(cut(ax(rr(1.62,2.06,.16),-2.9,1.68,b=.05),[ax(rr(1.30,1.70,.10),-3.45,1.4,b=.01)]))                 # socket shell, open to the rear
    g.append(ax(rr(.5,.26,.05,0,1.09),-3.7,.42,b=.04))                                                            # catch for the plug
    g+=[hull(rod(S(-.02,sx*.93),S(-1.0,sx*.93),.17,16),ball(S(-1.05,sx*.93),.17,12)) for sx in(-1,1)]              # half round ribs of the body
    g.append(paint(cyl(S(-.02),S(.12),.72,32,.03),'dark'))
    g+=[paint(rod(S(.02),S(.2),.44,24),'zinc'),thread(S(.15),S(SHANK),.497,.125,'zinc',28),paint(rev([(0,SHANK-.05),(.24,SHANK-.05),(.24,TIP-.08),(.16,TIP-.015),(0,TIP)],S(0),aS,24),'steel')]
    g+=[paint(place(M.cube((.07,.16,.85),True),S(-3.80,sx*.32,.30),-aS,(-1,0,0)),'brass') for sx in(-1,1)]
    ob('pedal_clutch_switch',g,'connector',S(TIP))
    ob('pedal_clutch_switch_nut',hexa(S(TAB_R-.55-.002),-aS,1.4,.55,.503,up=(1,0,0)),'zinc',S(TAB_R-.55-.28))
    # plug: sits in the socket, tapers to its loom that bends inboard to the harness
    h=[ax(rr(1.19,1.64,.09),-3.50,1.3,b=.05),ax(rr(1.62,2.06,.16),-4.63,.55,b=.06),ax(rr(1.2,1.5,.2),-5.15,.45,b=.08)]
    h=[cut(union(h),[place(M.cube((.18,.21,1.04),True),S(-3.80,sx*.32,.30),-aS,(-1,0,0)) for sx in(-1,1)])]
    lt=[S(-4.0,0,1.31),S(-4.75,0,1.31)];h.append(place(slab(rr(.46,.12,.03),1.05,b=.03),S(-4.05,0,1.30),-aS,(-1,0,0)));h.append(place(slab(rr(.46,.36,.05,0,1.17),.28,b=.03),S(-4.80),-aS,(-1,0,0)))
    path=[PL2(*q) for q in((0,1.25),(0,1.75),(-.32,2.42),(-1.10,2.88),(-2.25,2.84),(-3.55,2.2),(-4.75,1.0),(-5.14,.48),(-5.5,0))]
    h.append(paint(pipe(path,.35,14,6),'tapeblk'))
    h.append(paint(union([ball(SPLICE,.50,36),rod(SPLICE-SPD*.35,SPLICE-SPD*.95,.45,24,.355)]),'rubber'))            # moulded ball end in the holder of the harness;h.append(paint(union([rod(S(-5.5),S(-5.85),.42,24,.36)]),'rubbersh'))
    ob('pedal_clutch_switch_plug',h,'plastic',S(-3.5))
# ---------- interlock switch
ILC=(66.0,61.9,-8.9)                                       # mouth of the connector on its pigtail (mating half = pwr_interlock_plug of the lights wiring)
def interlock():
    xb=WO[1]+.80;(y0,zt),(y1,zb)=Q(505,515),Q(735,620);zl=Q(0,708)[1];xo=xb+1.38;yc=(y0+y1)/2
    lug=yz(slab(fil([(y0+.02,zt-.3),(y0+.02,zl,.55),(y1-.02,zl,.55),(y1-.02,zt-.3)],.05,6),.50,holes=[circ(y,z,.26,20) for y,z in IL_ST],b=.05),xb)
    g=[yz(slab(fil([(y0,zt),(y0,zb),(y1,zb),(y1,zt)],.10,3),xo-xb,b=.07),xb),lug]
    rec=yz(slab(fil([(y0+.3,zt-.3),(y0+.3,zb+.3),(y0+2.75,zb+.3),(y0+2.75,zt-.3)],.1,3),1,b=.02),xo-.10);g=[cut(union(g),[rec])]
    g.append(paint(yz(slab(fil([(y0+.33,zt-.33),(y0+.33,zb+.33),(y0+2.72,zb+.33),(y0+2.72,zt-.33)],.08,3),.12,b=.02),xo-.17),'dark'))
    q=lambda h:A((BX,y1+h,BZ));tip=HEAD-1.62-.015-y1
    g.append(rev([(0,-.05),(.46,-.05),(.46,.10),(.42,.14),(.30,.22),(0,.22)],q(0),(0,1,0),32));g.append(paint(rev([(0,0),(.21,0),(.21,tip-.07),(.15,tip),(0,tip)],q(0),(0,1,0),24),'white' if False else 'cloud'))
    e=A(ILC)
    c0=A((xo-.1,y0+.95,-14.55));g.append(paint(rev([(0,0),(.46,0),(.46,.10),(.36,.18),(.34,.45),(0,.45)],c0,(1,0,0),28),'rubbersh'))
    path=[c0+(.2,0,0),c0+(.62,0,-.02),c0+(.98,.05,-.45),c0+(1.05,.35,-1.25),(66.08,61.75,-16.45),(66.1,62.35,-15.75),(66.06,62.45,-14.4),(66.02,62.15,-12.9),(66,61.92,-11.8),(66,61.9,-11.0)]
    g.append(paint(pipe(path,.26,12,7),'loom'))
    bx=lambda w,d_,z0,z1,b=.05:slab(A(rrect(w,d_,.12,3))+e[:2],z1-z0,b=b).translate((0,0,z0))
    sh=cut(bx(1.5,1.1,e[2]-1.75,e[2]),[bx(1.22,.82,e[2]-1.15,e[2]+.5,.01)]);g+=[paint(union([sh,bx(1.0,.75,e[2]-2.15,e[2]-1.7),bx(.55,1.36,e[2]-.75,e[2]-.45,.05)]),'connector')]
    g+=[paint(M.cube((.07,.16,.8)).translate((e[0]+s*.3-.035,e[1]-.08,e[2]-1.2)),'brass') for s in(-1,1)]
    ob('pedal_interlock_switch',g,'plastic',(xb,IL_ST[0][0],IL_ST[0][1]))
    ob('pedal_interlock_spacers',[tube_((WO[1]+.003 if False else WO[1]+.075,y,z),(xb-.003,y,z),.46,.262,32,.04) for y,z in IL_ST],'zinc',(xb,*IL_ST[0]))
    ob('pedal_interlock_nuts',[hexa((xb+.503,y,z),(1,0,0),.8,.50,.255,.55,.11,up=(0,0,1)) for y,z in IL_ST],'zinc',(xb+.5,*IL_ST[0]))
J={}
def joint(i,a,b,t,at,d,size,src='estimate',**k):J['pedal.'+i]=dict(a=a,b=b,type=t,on='',at=[round(float(x),3) for x in A(at,float)+SH3],dir=[round(float(x),4) for x in A(d,float)/np.linalg.norm(A(d,float))],size=size,src=src,**k)
def joints():
    side,ex='manual 527130944','manual 527236538';p=lambda x:(x,PY,PZ);c=lambda x:(x,CY,CZ);r=lambda y:(PX,y,RZ);b=lambda n:'pedal_'+n
    X_=(1,0,0);XM=(-1,0,0);Yd=(0,1,0);xb=WO[1]+.80
    joint('master_nose','clutch_master_cylinder',b('master_nose'),'bore',r(55.6),Yd,2.0,side+', length into the cylinder estimate')
    joint('master_piston',b('master_nose'),b('master_piston'),'bore',r(57.62),Yd,1.43,'manual 526620904, diameter estimate')
    J.update({k:v for k,v in WJ.items() if k.startswith('pedal.')})
    for n,(x,z) in enumerate(ST,1):
        joint(f'bracket_nut.{n}',b('bracket'),'clutch_master_cylinder_nuts','thread',(x,54.1,z),(0,-1,0),.8,'manual 526490910, 19-25 N m; nut = bay part')
    joint('pivot_bolt',b('bracket'),b('pivot_bolt'),'face',p(WI[0]),XM,1.5,ex)
    joint('pivot_nut',b('pivot_bolt'),b('pivot_nut'),'thread',p(63.45),X_,1.0,ex+', 20-34 N m, thread estimate')
    joint('pivot_nut_seat',b('bracket'),b('pivot_nut'),'face',p(WO[1]),X_,1.4,ex)
    joint('pivot_spacer',b('pivot_bolt'),b('pivot_spacer'),'bore',p(61),X_,1.02,ex)
    for n,x in((1,60.0),(2,61.8)):
        joint(f'bushing_spacer.{n}',b('pivot_spacer'),b('bushings'),'bore',p(x),X_,1.41,ex);joint(f'bushing_hub.{n}',b('clutch'),b('bushings'),'bore',p(x),X_,1.70,ex)
    q,d=pad_at(0,-.55,-RUB-TA);joint('pad',b('clutch'),b('pad'),'face',q,d,2.6,ex)
    for n,(x,u) in enumerate(SCR,1):
        q,d=pad_at(x,u,-RUB);joint(f'pad_nut.{n}',b('pad'),b('pad_nuts'),'thread',q-d*(TA+TP+.25),-d,.5,'nut '+ex+', 4.0-5.8 N m; stud on the back of the cover: estimate, no screw shows on the front in the scan');joint(f'pad_nut_seat.{n}',b('clutch'),b('pad_nuts'),'face',q-d*(TA+TP),-d,.95,ex)
    joint('stopper',b('clutch'),b('stopper'),'bore',S(TIP+.36),aS,.50,ex);joint('stopper_switch',b('stopper'),b('clutch_switch'),'rest',S(TIP),-aS,.25,side)
    rc,rw=1.215,.14;hy=Q(fr(557-(-13.0+14.4)*54.5),0)[0]
    joint('return_spring',b('clutch'),b('return_spring'),'rest',p(60.3),X_,2.12,ex);joint('return_spring_pedal',b('clutch'),b('return_spring'),'rest',(61.66,hy,-13.0),(0,-1,0),.12,side+' (hidden lines)')
    joint('return_spring_bracket',b('bracket'),b('return_spring'),'rest',DECK,(0,0,-1),.12,side+' (hidden lines)')
    joint('push_rod_piston',b('master_piston'),b('push_rod'),'rest',r(57.835),Yd,.12,side)
    joint('push_rod_locknut',b('push_rod'),b('push_rod_locknut'),'thread',r(65.8),Yd,.8,side+', 11.8-16.6 N m, 12 mm wrench')
    joint('push_rod_clevis',b('push_rod'),b('clevis'),'thread',r(66.4),Yd,.8,side);joint('locknut_clevis',b('clevis'),b('push_rod_locknut'),'face',r(NOSE),(0,-1,0),1.08,side)
    joint('clevis_pin.1',b('clevis'),b('clevis_pin'),'bore',c(PX-GAP-.15),X_,.82,ex);joint('clevis_pin.2',b('clevis'),b('clevis_pin'),'bore',c(PX+GAP+.15),X_,.82,ex)
    joint('clevis_spacer',b('clevis_pin'),b('clevis_spacer'),'bore',c(PX),X_,.82,ex);joint('clevis_pedal',b('clutch'),b('clevis_spacer'),'bore',c(PX),X_,1.07,side)
    joint('clevis_washer',b('clevis'),b('clevis_washer'),'rest',c(PX+GAP+EAR),X_,1.1,ex,pads=[[0,.545*math.cos(a),.545*math.sin(a)] for a in (math.pi/2,math.pi/2+2.0944,math.pi/2+4.1888)])
    joint('clevis_clip',b('clevis_pin'),b('clevis_clip'),'bore',c(PX+GAP+EAR+.185),X_,.61,ex,pads=[[0,.305*math.cos(math.radians(a)),.305*math.sin(math.radians(a))] for a in(-15,90,195)]);joint('clevis_washer_clip',b('clevis_washer'),b('clevis_clip'),'rest',c(PX+GAP+EAR+.14),X_,1.1,ex,pads=[[0,.545*math.cos(a),.545*math.sin(a)] for a in (math.pi/6,math.pi/6+2.0944,math.pi/6+4.1888)])
    joint('clutch_switch',b('bracket'),b('clutch_switch'),'thread',S(TAB_R+.12),-aS,1.0,side);joint('clutch_switch_nut',b('clutch_switch'),b('clutch_switch_nut'),'thread',S(TAB_R-.8),-aS,1.0,side+', 13.8-17.6 N m, size estimate');joint('clutch_switch_nut_seat',b('bracket'),b('clutch_switch_nut'),'face',S(TAB_R-.55),-aS,1.25,side)
    joint('clutch_switch_plug',b('clutch_switch'),b('clutch_switch_plug'),'plug',S(-4.58),-aS,1.8,'socket '+ex+', plug estimate')
    for n,(y,z) in enumerate(IL_ST,1):
        joint(f'interlock_spacer.{n}',b('bracket'),b('interlock_spacers'),'face',(WO[1]+.07,y,z),X_,.7,ex);joint(f'interlock_seat.{n}',b('interlock_spacers'),b('interlock_switch'),'face',(xb,y,z),X_,.7,ex)
        joint(f'interlock_nut.{n}',b('bracket'),b('interlock_nuts'),'thread',(xb+.75,y,z),X_,.5,ex+', 4.0-5.8 N m');joint(f'interlock_nut_seat.{n}',b('interlock_switch'),b('interlock_nuts'),'face',(xb+.5,y,z),X_,.95,ex)
    K={'pedal.interlock_plug':dict(a='pedal_interlock_switch',b='pwr_interlock_plug',type='plug',on='',at=[round(float(v),3) for v in A(ILC)+SH3],dir=[0,0,1],size=[1.2,.8],src='mouth of the switch connector; plug = lights wiring, manual A-04',by='itself')}
    K['harness.clutch_switch']=dict(a='pedal_clutch_switch_plug',b='pedal_harness',type='plug',on='',at=[round(float(v),3) for v in SPLICE+SH3],dir=[round(float(v),4) for v in SPD],size=.7,src='estimate',
        note='splice: the cable of the clutch switch connector (dia 0.7) is held here by the harness; it turns about this point, axis = swing_axis, when it is unplugged',swing_axis=[round(float(v),4) for v in vS],swing_deg=UNPLUG)
    open(WORK+'/pd_clutch_joints.json','w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k,v in {**J,**K}.items())+'\n}\n')
def build():
    for f in(nose,bracket,pivot,pedal,pad,stopper,spring,rodparts,pinparts,clswitch,interlock):f()
    for n in O:O[n]=O[n].translate((DX,DY,DZ));ORG[n]=tuple(float(v) for v in A(ORG[n])+SH3)
def tidy(o,w):
    """crisp but not knife-sharp edges on the pressed parts"""
    me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(1),verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'});bm.to_mesh(me);bm.free()
    if w>.001:b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=1;b.limit_method='ANGLE';b.angle_limit=math.radians(55);b.use_clamp_overlap=True;b.offset_type='OFFSET';app(o)
FINE={'zinc':3,'alu':5,'connector':3.5,'plastic':3,'rubber':2.5,'steel':1}
def finish(o):
    """finer grain than in the engine bay (small parts, seen close), normals weighted by face size"""
    me=o.data;l=me.uv_layers[0]
    for p in me.polygons:
        mt=me.materials[p.material_index];k=mt.get('uvs',.18)*FINE.get(mt.name,1);n=p.normal;i=max(range(3),key=lambda i:abs(n[i])*(1,1.13,.89)[i])     # skewed, so 45 degree bevels stay on one projection
        for j in p.loop_indices:q=me.vertices[me.loops[j].vertex_index].co;l.data[j].uv=(q[(i+1)%3]*k,q[(i+2)%3]*k)
    me.set_sharp_from_angle(angle=math.radians(38));w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=60;app(o)
def round_pad(o,n):
    """exact normals on the curved faces of pad and pad plate, or long thin faces shade unevenly"""
    if n not in('pedal_pad','pedal_clutch'):return
    me=o.data;t=A((0,*PL['toe_dir'][1:]));t/=np.linalg.norm(t);C=A(PADC)+(0,DY,DZ)-A((0,-t[2],t[1]))*PR;N=[tuple(q.vector) for q in me.corner_normals]
    for f in me.polygons:
        if abs(f.normal[0])>.12:continue
        q=[A(me.vertices[i].co)-C for i in f.vertices];rr_=[math.hypot(v[1],v[2]) for v in q]
        if max(rr_)-min(rr_)>.03 or not PR-RUB-TA-TP-.05<min(rr_)<PR+.05:continue
        for l,v in zip(f.loop_indices,q):
            d=A((0,v[1],v[2]));d/=np.linalg.norm(d);k=float(A(f.normal)@d)
            top=any(abs(q_-PR+h)<.004 for q_ in rr_[:1] for h in(RUB,.005)) and max(rr_)-min(rr_)<.004
            if top or abs(k)>.985 or max(rr_)-min(rr_)<.006 and abs(k)>.3:N[l]=tuple(d if top else d*np.sign(k))
    me.normals_split_custom_set(N)
def objects():
    for n,g in O.items():
        o=csg.make(n,g,MT[n],lib.col,MATS,38)
        if BEV[n]:tidy(o,BEV[n])
        finish(o);round_pad(o,n);c=V(ORG[n]);o.data.transform(Matrix.Translation(-c));o.location=c
if __name__=='__main__':
    build();joints();objects()
    for n in O:print(f'{n:28s} tris {sum(len(p.vertices)-2 for p in bpy.data.objects[n].data.polygons):6d}  origin {tuple(round(v,3) for v in ORG[n])}  shells {len(O[n].decompose())}')
    print('TOTAL',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.name in O))
    bpy.context.view_layer.update();bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=WORK+'/pd_clutch.blend',compress=True)
