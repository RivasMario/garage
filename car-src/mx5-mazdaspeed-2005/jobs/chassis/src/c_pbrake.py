"""Parking brake, lever to rear calipers. Shapes after manual 558086442 (lever), 557814753 (cables), 556310084 (caliper end); drawn at the final place.
The lever is drawn flat in the plane x = XC and its arm is then bent inboard to the grip by lean()."""
from ch import *
import json
from csg import *
from csg import bolt as hexb,pipe as cpipe,m
col=bpy.context.scene.collection;CS=m.CrossSection;G={}
mat('rcal_seal',(38,36,35),.6,0,'rubber',.25,uvs=.4);mat('pbrake_grip',(33,33,35),.52,0,'rubber',.35,uvs=.45);mat('pbrake_cover',(40,41,43),.58,0,'cast',.3,uvs=.4);mat('pbrake_lever',(34,35,37),.42,.3,'cast',.12,uvs=.3)
A3=lambda *p:np.array(p,float)
def unit(v):v=np.array(v,float);return v/np.linalg.norm(v)
LEV=-4.0                                                       # the lever stands this much ahead of the numbers below; the front cable is stretched behind the shoulder
def ahead(y):k=np.clip((np.asarray(y,float)-170.3)/3.2,0,1);return LEV*(1-k*k*(3-2*k))
def moved(name):return name.startswith(('parking_brake_lever','parking_brake_release','parking_brake_switch','parking_brake_adjusting','parking_brake_front'))
def stretch(v):
    v=np.array(v);v[:,1]+=ahead(v[:,1]);y=v[:,1];e=lambda k:(lambda k:k*k*(3-2*k))(np.clip(k,0,1))
    v[:,2]-=.45*e((y-164.0)/2.0)*(1-e((y-166.2)/7));return v             # dips under the rim of the hole
def put(name,g,mt,ang=36,tol=.003):
    g=g.simplify(tol) if tol else g
    if name=='parking_brake_front_cable':g=g.warp_batch(stretch)
    elif moved(name):G[name]=g.translate((0,LEV,0));return           # the lever in the app is the cabin thread's trim_hbrake (incoming/cabin); here only the cable's start is measured from it
    G[name]=g;make(name,g,mt,col,MATS,ang)
def bx(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def YZ(pts,x0,x1,bev=0):
    """outline (y, z), or a cross section, between two x"""
    if isinstance(pts,CS):return place(pts.extrude(x1-x0),(x0,0,0),(1,0,0),(0,1,0))
    return prism(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0)) if not bev else beveled(pts,x0,x1,bev)
def beveled(pts,x0,x1,b):
    """plate with broken edges, for any outline (csg.prism bevels only convex ones)"""
    q=np.array(pts,float);q=q[np.linalg.norm(q-np.roll(q,1,0),axis=1)>.01];area=.5*float((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum())
    if area<0:q=q[::-1]
    e=np.roll(q,-1,0)-q;e/=np.linalg.norm(e,axis=1)[:,None];n=np.c_[-e[:,1],e[:,0]];n0=np.roll(n,1,0);w=n+n0;w/=np.maximum(.35,1+(n*n0).sum(1))[:,None];k=len(q)       # inwards, mitred
    L=[(x0,q+w*b),(x0+b,q),(x1-b,q),(x1,q+w*b)];v=np.vstack([np.c_[np.full(k,x),c] for x,c in L]);f=[]
    for i in range(3):
        for j in range(k):a,c=i*k+j,i*k+(j+1)%k;f+=[(a,c,c+k),(a,c+k,a+k)]
    t=np.array(m.triangulate([q+w*b]));f=np.array(f+[tuple(z) for z in t[:,::-1]]+[tuple(z+3*k) for z in t])
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
ci=lambda r,a,b,n=32:CS.circle(r,n).translate((float(a),float(b)))
def rnd(c,ro,ri=0):
    c=c.offset(-ro,m.JoinType.Round,2,24).offset(ro,m.JoinType.Round,2,24)
    return (c.offset(ri,m.JoinType.Round,2,24).offset(-ri,m.JoinType.Round,2,24) if ri else c).simplify(.003)
def way(ps,rs,da=7,L=2.9):
    """straight pieces with true arcs of the given radii at the corners"""
    ps=[A3(*p) for p in ps];o=[ps[0]];free=[]
    for i in range(1,len(ps)-1):
        a,b=unit(ps[i-1]-ps[i]),unit(ps[i+1]-ps[i]);th=math.pi-math.acos(np.clip(a@b,-1,1));R=rs[i-1];t=R*math.tan(th/2);free.append((i,t));c=ps[i]+unit(a+b)*(R/math.cos(th/2))
        s0=ps[i]+a*t;s1=ps[i]+b*t;n=max(2,int(math.degrees(th)/da));u=unit(s0-c);w=unit((s1-c)-u*((s1-c)@u))
        o+=[c+R*(u*math.cos(th*k/n)+w*math.sin(th*k/n)) for k in range(n+1)]
    for (i,t),(j,q) in zip([(0,0)]+free,free+[(len(ps)-1,0)]):
        if np.linalg.norm(ps[j]-ps[i])<t+q-1e-6:raise SystemExit(f'way: no room between corner {i} and {j}: {np.linalg.norm(ps[j]-ps[i]):.2f} < {t+q:.2f}')
    o.append(ps[-1]);r=[o[0]]
    for p in o[1:]:
        d=np.linalg.norm(p-r[-1])
        if d<1e-4:continue
        k=max(1,int(d/L)) if d>2*L else 1;r+=[r[-1]+(p-r[-1])*(j/k) for j in range(1,k+1)]
    return np.array(r)
def bendr(p):
    """smallest bend radius of a row of points, and where"""
    d=np.linalg.norm(np.diff(p,axis=0),axis=1);s=np.r_[0,np.cumsum(d)];q=np.arange(0,s[-1],.5);v=np.c_[tuple(np.interp(q,s,p[:,k]) for k in range(3))];o=[]
    for i in range(3,len(v)-3):
        a,b=unit(v[i]-v[i-3]),unit(v[i+3]-v[i]);o.append((1.5/max(1e-6,math.acos(np.clip(a@b,-1,1))),v[i].round(1).tolist()))
    return min(o)
# ================================================================ places
SHEET=-42.6;ST=.3                                              # upper face of the shoulder, thickness of the sheet
B1,B2=A3(18,156,SHEET),A3(18,163,SHEET);TR=.4                  # lever bolts
HOLE=A3(18,168.5,SHEET);HR=1.3
GE=A3(9.4,140.5,-11.3);AW=math.radians(26)                     # front end of the grip, rise of the arm
XC=15.7;HW=1.3;PT=.2                                           # lever: middle, half width, sheet
XQ=XC-.35;SX=(XC+.55,XC+.9)                                    # plane of rod and quadrant; ratchet plate
RQ=4.4;SL=math.radians(28)                                     # quadrant for the cable, slope of the cable through the hole
SLOT=(A3(15.5,188,-46),A3(20,188,-46));TAB=(187.85,188.15);TOP=-43.0
EQ=A3(17.75,177.5,-45.75)
PY,PZ=161.0+RQ*math.sin(SL),HOLE[2]-ST/2+(HOLE[1]-161.0)*math.tan(SL)+RQ*math.cos(SL)          # lever pivot
RY_=PY-RQ                                                      # the threaded rod stands here
ax=A3(0,math.cos(AW),-math.sin(AW));nn=A3(0,math.sin(AW),math.cos(AW))                          # along the arm towards the pivot, square to it
def arm(t,h=0):q=GE+ax*t+nn*h;return (q[1],q[2])
T0,T1,YAW=9.5,20.5,.087
def lean(g,tp=0):
    """bend the arm inboard: x shift as a smooth function of the way t along the arm"""
    def f(v):
        v=np.array(v);t=(v[:,1]-GE[1])*ax[1]+(v[:,2]-GE[2])*ax[2];E=XC-GE[0];s0=-E+YAW*T0
        k=np.clip((t-T0)/(T1-T0),0,1);h=s0*(2*k**3-3*k**2+1)+YAW*(T1-T0)*(k**3-2*k**2+k);v[:,0]=XC+(v[:,0]-XC)*(1-tp*np.clip((T1-1-t)/6.5,0,1));v[:,0]+=np.where(t<T0,-E+YAW*t,h);return v
    return f(g) if isinstance(g,np.ndarray) else g.warp_batch(f)
def Lp(t,h=0,x=0):y,z=arm(t,h);return A3(XC+x,y,z)
LX=lambda p:lean(np.array([p],float))[0]
def upper(g,l=.55,tp=0):
    """refine and bend only what lies above the plate"""
    c=Lp(T1+.02);a,b=g.split_by_plane(tuple(-ax),float(-(c@ax)));a=a.refine_to_length(l);return union([lean(a,tp),b])
print('pivot',round(PY,2),round(PZ,2),'rod y',round(RY_,2))
# ---- middle line of the front cable: rod, round the quadrant, through the hole, to the equalizer
ex=A3(XQ,161.0,PZ-RQ*math.cos(SL));dn=A3(0,math.cos(SL),-math.sin(SL));CR=.23
arc=[A3(XQ,PY+RQ*math.cos(a),PZ+RQ*math.sin(a)) for a in np.linspace(math.pi,1.5*math.pi-SL,11)]
E1=EQ-A3(0,2.0,0);th=math.radians(6);d2=A3(0,math.cos(th),-math.sin(th));E2=EQ-d2*2.2
# corner where the line through the hole meets the line through the equalizer
s=np.linalg.solve(np.c_[dn[1:],d2[1:]],(EQ-ex)[1:])[0];K=ex+dn*s
run=way([ex,K,EQ],[9.0],4,.8);pts=np.array([(XQ,RY_,-34.0)]+arc[:-1]+list(run))
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];ie=11;sx0,sx1=d[ie]-1.4,d[ie]+9.0
def smo(k):k=np.clip(k,0,1);return k*k*(3-2*k)
dx=HOLE[0]-XQ;pts[:,0]=XQ+dx*smo((d-sx0)/(sx1-sx0))+(EQ[0]-HOLE[0])*smo((d-sx1)/(d[-1]-1.5-sx1))
FCP=pts;print('front cable bend',bendr(pts[1:]),'at the hole',[round(float(np.interp(HOLE[1],pts[12:,1],pts[12:,k])),2) for k in(0,2)],'length',round(float(d[-1]),1))
# ================================================================ lever: moving channel
sm2=lambda ps,n=7:[tuple(p) for p in spline([(*q,0) for q in ps],n)[:,:2]]                     # smooth outline through a few points
rear=[arm(12,1.2)]+sm2([arm(16.5,1.38),arm(19.2,1.42),(161.6,-21.6),(164.2,-25.6),(165.8,-30.6),(166.0,-35.0),(165.0,-37.9)])
bot=[(PY+4.95*math.cos(a),PZ+4.95*math.sin(a)) for a in np.radians(np.linspace(256,176,15))]
front=sm2([(157.9,-32.0),(157.75,-28.5),(157.3,-25.2),arm(18.2,-1.9),arm(15.8,-1.45),arm(12,-1.15)])
O=rnd(cs(rear+bot+front),1.0,1.2)
I=O.offset(-PT,m.JoinType.Round,2,24);sw=CS.batch_boolean([I.translate((-.09*k,-.13*k)) for k in range(0,34)],m.OpType.Add)
ch=YZ([tuple(p) for p in O.to_polygons()[0]],XC-HW,XC+HW,.16)
arch=cut(ch,[YZ(sw,XC-HW+PT,XC+HW-PT),YZ(cs([arm(3,-3),arm(3,3),arm(12.4,3),arm(12.4,-3)]),0,40)])
S1=(161.25,-24.6)                                              # cover screw
win=rnd(CS.batch_hull([ci(.5,158.75,-26.6),ci(.5,160.0,-26.9),ci(.5,158.75,-29.2),ci(.5,159.6,-29.3)]),.2)       # window over the adjusting nut
holes=[YZ(win,XC-HW-1,XC-HW+.6),YZ(ci(.28,*S1,20),XC-HW-1,XC+HW+1),YZ(ci(.62,160.6,-35.0,24),XC+HW-.5,XC+HW+1),YZ(ci(.6,164.35,-31.2,24),XC+HW-.5,XC+HW+1),
       YZ(CS.batch_hull([ci(.36,159.0,-31.5),ci(.36,159.35,-28.6)]),XC+HW-.5,XC+HW+1),YZ(ci(.5,162.6,-38.2,24),XC-HW-1,XC-HW+.3)]
arch=cut(arch,holes)
def oval(t,w,h,n=2.7,N=28,dh=0):
    a=np.arange(N)*2*math.pi/N;c,s=np.cos(a),np.sin(a);X_=w*np.sign(c)*abs(c)**(2/n);H=h*np.sign(s)*abs(s)**(2/n)+dh
    return [Lp(t,b,x) for x,b in zip(X_,H)]
tubeA=loft([oval(t,w,h,n) for t,w,h,n in((9.3,1.02,1.12,2.2),(11.0,1.04,1.17,2.2),(12.3,1.1,1.24,2.5),(13.4,1.16,1.31,3.0),(14.5,1.18,1.33,3.6),(15.8,1.1,1.25,4.5),(16.6,.98,1.12,4.5))])
rodp=[Lp(16.0,-.1,.72),Lp(18.2,-.35,.72),(XC+.72,159.65,-23.4),(XC+.72,160.0,-26.4),(XC+.72,160.15,-28.0)]
rel=paint(cpipe(rodp,.16,10,6),'zinc')
lever=[paint(arch,'pbrake_lever'),paint(tubeA,'pbrake_lever'),rel]
# pivot pin, quadrant with cable groove, seat of the adjusting nut
pin=lambda y,z,r,h,rh,x0=XC-HW,x1=XC+HW:rev([(0,x0-h),(rh-.06,x0-h),(rh,x0-h+.06),(rh,x0),(r,x0),(r,x1),(rh,x1),(rh,x1+h-.06),(rh-.06,x1+h),(0,x1+h)],(0,y,z),(1,0,0),24)
lever.append(paint(pin(PY,PZ,.5,.15,.8),'zinc'))
q0,q1=XC-HW+.1,XQ+.6
prof=[(.3,q0),(RQ+.42,q0),(RQ+.42,XQ-.4)]+[(RQ-.31*math.sin(a)+.02,XQ-.31*math.cos(a)) for a in np.linspace(0,math.pi,9)]+[(RQ+.42,XQ+.4),(RQ+.42,q1-.08),(RQ+.34,q1),(RQ-.75,q1),(RQ-.95,q1-.3),(1.25,q1-.3),(1.15,q1),(.3,q1)]
quad=rev(prof,(0,PY,PZ),(1,0,0),72);fan=cs([(PY+.9,PZ+1.3)]+[(PY+7*math.cos(a),PZ+7*math.sin(a)) for a in np.radians(np.linspace(172,262,12))])
quad=cut(quad^YZ(fan+ci(1.25,PY,PZ),q0-.1,q1+.1),[YZ(ci(.62,PY-2.4,PZ-1.6),XQ,q1+1)])
quad=cut(quad,[cpipe(pts[4:26],CR+.02,14,1,True)])                 # the groove opens sideways where the cable leaves it
lever.append(paint(quad,'zinc'))
SEAT=-30.1
seat=YZ(rnd(cs([(RY_-.8,SEAT-.75),(RY_+.95,SEAT-.75),(RY_+.95,SEAT),(RY_-.8,SEAT)]),.12),XC-HW+.05,XQ+.72)-Z(SEAT-2,SEAT+1,XQ,RY_,.34,20)
lever.append(paint(seat,'zinc'))
# ratchet plate with feet: fixed part
RT=5.4;NT_=10;ta=[]
for i in range(NT_):
    a0=119-i*5.0
    ta+=[(RT-.36,a0),(RT,a0-1.0),(RT-.05,a0-2.2)]
ta.append((RT-.36,119-NT_*5.0))
teeth=[(PY+r*math.cos(math.radians(a)),PZ+r*math.sin(math.radians(a))) for r,a in ta]
FT=.35;pl=teeth+[(164.9,-33.5),(165.2,-36.6),(167.7,-36.9),(167.7,-39.3),(161.9,-39.3),(161.9,-41.0),(162.6,-41.5),(164.3,-41.7),(164.3,SHEET),(154.7,SHEET),(154.8,-41.2),(156.4,-38.0),(159.0,-34.6),(159.8,-32.0)]
SW=(167.0,-38.4)                                               # switch bolt
plate=cut(YZ(pl,*SX,.04),[YZ(ci(.75,160.0,-38.6),SX[0]-1,SX[1]+1),YZ(ci(.31,*SW,16),SX[0]-1,SX[1]+1)])
foot=[]
for b in(B1,B2):
    c=rnd(CS.batch_hull([CS.square((.4,2.6),True).translate((SX[0]+.2,b[1])),ci(1.22,b[0],b[1])]),.1);foot.append(c.extrude(FT).translate((0,0,SHEET)))
foot.append(bx(SX[0],SX[1]+.55,155.5,163.4,SHEET,SHEET+FT))
r=.35                                                          # bend between plate and feet
bend=place((CS.square((r,r))-ci(r,r,r,24)).extrude(164.25-154.75),(0,0,0),(0,1,0),(1,0,0)).mirror((0,0,1)).translate((SX[1],154.75,SHEET+FT))
feet=cut(union(foot+[bend]),[Z(SHEET-1,SHEET+2,b[0],b[1],TR+.03,20) for b in(B1,B2)])
rib=field([(f_chain([(SX[1],157.4,-41.9),(SX[1],159.4,-37.2)],.22),.1),(f_chain([(SX[1],161.6,-41.6),(SX[1],162.0,-37.6)],.22),.1)],(SX[1]-.3,156.8,-42.3),(SX[1]+.4,162.5,-36.6),.09,.02)
lever.append(paint(union([plate,feet,rib]),'zinc'));lever.append(paint(X(XC+.1,XC+HW,PY,PZ,.8,24),'zinc'))
# pawl on its pin
PW=(162.35,-28.55);tip=(PY+5.12*math.cos(math.radians(113.6)),PZ+5.12*math.sin(math.radians(113.6)))
pw=CS.batch_hull([ci(.55,*PW),ci(.3,160.9,-29.0)])+CS.batch_hull([ci(.3,160.9,-29.0),ci(.27,160.15,-28.1)])+CS.batch_hull([ci(.34,161.15,-28.95),ci(.07,*tip,8)])
lever+=[paint(YZ(pw,SX[0]-.02,SX[1]+.02),'steel'),paint(pin(*PW,.24,.12,.42),'zinc')]
# grip with a bore for the button
BR=.95
gp=[(0,1.18,1.2,2.1,0),(.12,1.36,1.42,2.1,0),(.45,1.46,1.55,2.15,0),(1.5,1.52,1.65,2.2,0),(3.5,1.58,1.74,2.25,.02),(6.0,1.56,1.72,2.25,0),(8.0,1.48,1.6,2.25,-.02),(9.3,1.44,1.66,2.2,-.16),(10.1,1.42,1.74,2.2,-.27),(10.6,1.36,1.6,2.2,-.18),(10.85,1.2,1.36,2.2,-.06),(10.9,1.18,1.3,2.2,0),(11.2,1.18,1.3,2.2,0),(11.25,1.32,1.44,2.2,0),(11.75,1.32,1.44,2.2,0),(11.85,1.22,1.34,2.2,0),(12.0,.9,1.0,2.2,0)]
t_=np.array([g[0] for g in gp]);tt=sorted(set(np.r_[t_,np.linspace(.8,10.3,8)].round(3)));N=32
grip=loft([oval(t,*[float(np.interp(t,t_,[g[k] for g in gp])) for k in(1,2,3)],N,float(np.interp(t,t_,[g[4] for g in gp]))) for t in tt])
grip=cut(grip,[rod(Lp(-1),Lp(4.2),BR+.03,32)]+[rod(Lp(-.3),Lp(.07),BR+.17,32,BR+.03)])
seamg=lambda s:hull(*[ball(Lp(t,-.02,s*1.75),.03,4) for t in(.6,10)])
lever.append(paint(grip,'pbrake_grip'))
L=union([upper(lever[0],.8,.14),*[lean(g) for g in(lever[1],lever[2],lever[-1])],*lever[3:-1]])
put('parking_brake_lever',L,'pbrake_lever')
# ================================================================ release button with its spring
btn=rev([(0,-1.25),(.72,-1.25),(.86,-1.2),(.93,-1.05),(BR,-.85),(BR,1.7),(.6,1.7),(.6,.4),(0,.4)],Lp(0),ax,32)
k=[];R_=.47;n=5.5;l0,l1=1.55,4.12
for i in range(int(n*12)+1):a=i*math.pi/6;k.append(Lp(l0+(l1-l0)*i/(n*12))+R_*(math.cos(a)*A3(1,0,0)+math.sin(a)*nn))
g=union([paint(btn,'pbrake_grip'),paint(rev([(0,.3),(.5,.3),(.5,1.65),(.4,1.75),(0,1.75)],Lp(0),ax,20),'zinc'),paint(cpipe(k,.075,6,1,True),'steel')])
put('parking_brake_release_button',lean(g),'pbrake_grip')
# ================================================================ cover: two halves on the side plates, held by one screw
GAP,CT=.2,.2;ci_=HW+GAP;co=ci_+CT
cr=sm2([arm(15.2,1.62),arm(19.3,1.68),(161.85,-21.45),(164.42,-25.5),(166.03,-30.55),(166.25,-34.6)])
cb=sm2([(165.95,-35.6),(164.3,-36.9),(162.0,-37.1),(159.6,-36.2),(158.0,-34.4),(157.3,-32.0),(157.0,-28.5),(156.75,-25.0),arm(17.9,-1.35),arm(15.2,-.6)]);cf=[]
CI=rnd(cs(cr+cb+cf),.4,1.0);CO=CI.offset(CT,m.JoinType.Round,2,24)
back=cs([(150,-10),(175,-10),(175,-34.8),(160,-24),arm(15.2,.3),(150,-15)])
outer=YZ([tuple(p) for p in CO.to_polygons()[0]],XC-co,XC+co,.12)
swp=CS.batch_boolean([CI.translate((-.09*k,-.13*k)) for k in range(0,50)],m.OpType.Add)
cv=cut(outer,[YZ(swp,XC-ci_,XC+ci_),bx(XC-ci_,XC+ci_,150,170,-45,-34.7)])
cut_front=YZ(cs([arm(8,-4),arm(8,5),arm(15.6,5),arm(15.6,-4)]),0,40)
ins=CI.offset(-.75,m.JoinType.Round,2,24)-CI.offset(-1.0,m.JoinType.Round,2,24);cv=cut(cv,[cut_front]+[YZ(ins,*sorted((XC+s*(co-.07),XC+s*(co+1)))) for s in(-1,1)])
seam=union([outer^bx(XC-.03,XC+.03,150,170,-40,-12)])-YZ(CO.offset(-.08,m.JoinType.Round,2,24)+CO.offset(-.08,m.JoinType.Round,2,24).translate((-1,-1.4)),0,40)
nk=[bx(XC-.03,XC+.38,y-.03,y+.03,-40,-12)^(outer-YZ(CO.offset(-.08,m.JoinType.Round,2,24),0,40)) for y in(162.9,163.9,164.9,165.7)]
cv=cut(cv,[seam]+nk)
boss=[YZ(ci(.62,*S1,24),XC-co+.02,XC-HW),YZ(ci(.55,*S1,24),XC+HW,XC+co+.05)]
dish=[rev([(0,0),(.62,0),(.62,.12),(0,.12)],(XC-co-.1,*S1),(1,0,0),24)]
cv=cut(union([cv]+boss),dish+[X(XC-co-1,XC-HW+1,*S1,.29,20),X(XC+HW-1,XC+co-.02,*S1,.25,20)])
put('parking_brake_lever_cover',upper(cv,.9),'pbrake_cover')
def pan(p,d,r,h,k):
    p=A3(*p);g=rev([(0,0),(r,0),(r,h*.35),(r*.8,h*.85),(r*.5,h),(0,h)],p,d,20);c=[place(M.cube((r*1.1,r*.2,h),True),p+unit(d)*h,d).rotate((0,0,0)) if 0 else place(M.cube((r*1.1,r*.2,h),True).rotate((0,0,a)),p+unit(d)*h,d) for a in(0,90)];return cut(g,c)
xs=XC-co+.02
put('parking_brake_lever_cover_screw',union([paint(pan((xs,*S1),(-1,0,0),.52,.3,0),'zinc'),paint(X(xs-.02,XC+.6,*S1,.245,14),'zinc'),thread((XC+.55,*S1),(XC+co-.06,*S1),.25,.13,'zinc',12)]),'zinc')
# ================================================================ lever bolts
o=[]
for b in(B1,B2):
    p=b+A3(0,0,FT);o+=[hexb(p,(0,0,1),.75,None,1.28),paint(rod(p+A3(0,0,.02),p-A3(0,0,.5),TR,18),'zinc'),thread(p-A3(0,0,.45),p-A3(0,0,1.85),TR,.2,'zinc',10),paint(rod(p-A3(0,0,1.84),p-A3(0,0,2.1),TR*.84,14,TR*.6),'zinc')]
put('parking_brake_lever_bolts',union(o),'zinc')
# ================================================================ switch on the rear ear of the ratchet plate; its plunger feels the edge of the outer side plate
sx=SX[1];body=YZ(rnd(cs([(165.35,-39.15),(167.6,-39.15),(167.6,-37.75),(166.9,-37.35),(165.35,-37.35)]),.18),sx,sx+1.05)
ef=O.offset(0);py=165.75;ys=[p for p in O.to_polygons()[0]];PLX=XC+HW-PT/2
zz=float((O^cs([(py-.02,-45),(py+.02,-45),(py+.02,-20),(py-.02,-20)])).bounds()[1])
sw_=[paint(body,'connector'),paint(rod((PLX,py,-37.5),(PLX,py,-37.05),.3,16),'connector'),paint(rod((PLX,py,-37.3),(PLX,py,zz-.1),.17,14)+ball((PLX,py,zz-.15),.17,14),'steel'),
     paint(bx(sx-.0,sx+1.12,SW[0]-.42,SW[0]+.42,SW[1]-.42,SW[1]+.42),'zinc'),
     paint(cut(bx(sx+.2,sx+.95,167.5,168.35,-38.95,-38.2),[bx(sx+.28,sx+.87,167.7,168.5,-38.87,-38.28)]),'connector'),paint(bx(sx+.53,sx+.62,167.4,168.25,-38.72,-38.42),'brass')]
sw_=cut(union(sw_),[X(sx-.1,sx+1.0,*SW,.27,16)])
put('parking_brake_switch',sw_,'connector')
p=A3(SX[0],*SW);put('parking_brake_switch_bolt',union([hexb(p,(-1,0,0),.52,None,1.32),thread(p-A3(.02,0,0),p+A3(1.25,0,0),.3,.2,'zinc',9)]),'zinc')
# ================================================================ adjusting nut with its clip
NH=(SEAT,-26.75);NR=.56;q=(XQ,RY_,0)
nt=rev([(.29,NH[0]),(NR-.07,NH[0]),(NR,NH[0]+.07),(NR,NH[1]-.07),(NR-.07,NH[1]),(.36,NH[1]),(.29,NH[1]-.07)],q,(0,0,1),6)
nt=union([nt])
hx=CS.circle(NR,6);bd=(hx.offset(.075,m.JoinType.Miter,2,0)-hx.offset(-.02,m.JoinType.Miter,2,0))-CS.square((3,.72),True).translate((1.5+.1,0))
ear=CS()
for s in(-1,1):ear=ear+CS.batch_hull([ci(.04,.12,s*.52,8),ci(.04,.55,s*.62,8)])+CS.batch_hull([ci(.04,.55,s*.62,8),ci(.04,.66,s*.86,8)])
ear=ear+CS.batch_hull([ci(.04,-.53,-.4,8),ci(.04,-.53,.4,8)])
clip=(bd+ear).extrude(.62).translate((XQ,RY_,NH[1]-.95));top=(CS.batch_hull([ci(.04,-.56,-.3,8),ci(.04,-.56,.3,8),ci(.04,-.36,.3,8),ci(.04,-.36,-.3,8)])).extrude(.06).translate((XQ,RY_,NH[1]-.01))
tg=(CS.square((.06,.6),True)).extrude(.62).translate((XQ-.555,RY_,NH[1]-.57))
put('parking_brake_adjusting_nut',union([paint(nt,'zinc'),paint(union([clip,top,tg]),'steel')]),'zinc')
# ================================================================ front cable
i=int(np.argmin(abs(pts[:,1]-HOLE[1])+(np.arange(len(pts))<11)*99));dh=unit(pts[i+1]-pts[i-1]);hc=pts[i]
grm=[rev([(0,.2),(1.42,.2),(1.55,.12),(1.55,0),(HR-.01,0),(HR-.01,-ST),(1.55,-ST),(1.55,-ST-.12),(1.42,-ST-.2),(0,-ST-.2)],HOLE,(0,0,1),32),
     *[rev([(0,0),(.98,0),(.92,.45),(.62,.75),(.58,.95),(.5,1.0),(.46,1.45),(.4,1.55),(0,1.55)],hc,q*dh,24) for q in(1,-1)]]
fcab=[thread((XQ,RY_,-32.9),(XQ,RY_,-26.0),.3,.25,'zinc',11),paint(rod((XQ,RY_,-26.02),(XQ,RY_,-25.85),.24,14,.18),'zinc'),paint(rod((XQ,RY_,-34.1),(XQ,RY_,-32.85),.31,18),'zinc'),
      paint(rod((XQ,RY_,-34.75),(XQ,RY_,-34.05),.3,18),'steel'),paint(cpipe(pts[:-1],CR,12,1,True),'steel'),]
def at(y):return A3(*[float(np.interp(y,pts[12:,1],pts[12:,k])) for k in range(3)])
f0,f1=at(172.9),at(176.2);fd=unit(EQ-at(174.5));
fcab+=[paint(rev([(0,0),(.3,0),(.36,.07),(.36,1.1),(.3,1.17),(0,1.17)],EQ-fd*3.9,fd,20),'zinc'),paint(rev([(0,0),(.46,0),(.53,.07),(.53,.63),(.46,.7),(0,.7)],EQ-fd*2.75,fd,6),'zinc'),paint(rod(EQ-fd*2.2,EQ-fd*.7,.3,18),'zinc'),
       paint(rev([(.33,-.34),(.64,-.34),(.7,-.28),(.7,.28),(.64,.34),(.33,.34)],EQ,(0,0,1),28),'zinc')]
fc=union(fcab).trim_by_plane((0,0,-1),-SHEET)                   # starts in the lever's grommet, at the hole in the shoulder
fc=cut(max(fc.decompose(),key=lambda q:q.volume()),[Z(EQ[2]-1,EQ[2]+1,EQ[0],EQ[1],.33,24)])
put('parking_brake_front_cable',fc,'steel')
# ================================================================ equalizer: two pressed plates, a cup for each cable, pin in the middle
EH=.36;TP=.2;cups=[A3(s[0],EQ[1],EQ[2]) for s in SLOT];CUP=.46
xy=lambda c,z0,z1:c.extrude(z1-z0).translate((0,0,z0))
o2=ci(.98,EQ[0],EQ[1])
for c in cups:o2=o2+CS.batch_hull([ci(.55,EQ[0],EQ[1]-.2),ci(.62,c[0],c[1])])+ci(.82,c[0],c[1])
o2=rnd(o2,.1,.5).simplify(.01)+CS.batch_hull([ci(.45,EQ[0],EQ[1]+.6),ci(.42,EQ[0],EQ[1]+1.3)])
def plate_(z0,z1,lug):
    c=o2 if lug else o2-CS.square((2,2),True).translate((EQ[0],EQ[1]+1.99));e=.04;return union([xy(c.offset(-e,m.JoinType.Round,2,12),z0,z1),xy(c,z0+e,z1-e)])
eq=[plate_(EQ[2]+EH,EQ[2]+EH+TP,1),plate_(EQ[2]-EH-TP,EQ[2]-EH,0)]
for c in cups:eq.append(rev([(CUP,-.72),(.74,-.72),(.8,-.66),(.8,.7),(.74,.76),(CUP,.76)],c,(0,0,1),24))
eq=cut(union(eq),[Z(EQ[2]-2,EQ[2]+2,c[0],c[1],CUP,16) for c in cups]+[bx(c[0]-.21,c[0]+.21,c[1],c[1]+2,EQ[2]-.24,EQ[2]+2) for c in cups]+[Z(EQ[2],EQ[2]+2,EQ[0],EQ[1]+1.3,.16,16)])
floorc=[Z(EQ[2]-.74,EQ[2]-.62,c[0],c[1],.6,24) for c in cups]                                    # the ball end rests on the closed bottom of the cup
pn=rev([(0,-.78),(.42,-.78),(.48,-.72),(.48,-.55),(.325,-.55),(.325,.55),(.5,.55),(.5,.7),(.42,.78),(0,.78)],EQ,(0,0,1),24)
put('parking_brake_equalizer',paint(union([eq,pn,*floorc]),'zinc'),'zinc')
# ================================================================ return spring: equalizer to the upper edge of the tab
h0=EQ+A3(0,1.3,EH+TP/2);WR=.085
e1=A3(EQ[0],187.0,TOP+.02);a0=h0+A3(0,1.15,.18);sd=unit(e1-a0);c0=a0+sd*.5;c1=e1-sd*.9;sr=.4;sn=A3(1,0,0);su=np.cross(sd,sn)
nT=16;k=[h0+A3(0,-.17,.32),h0+A3(0,-.14,-.03),h0+A3(0,-.02,-.24),h0+A3(0,.14,-.13),h0+A3(0,.24,.2),a0+A3(0,0,.05),c0-sd*.12+su*.1]
LN=np.linalg.norm(c1-c0)
for i in range(nT*7+1):a=i*2*math.pi/7+math.pi/2;k.append(c0+sd*LN*i/(nT*7)+sr*(math.cos(a)*sn+math.sin(a)*su))
Y0,Y1=TAB
k+=[c1+sd*.15+su*.12,e1-sd*.2,A3(EQ[0],Y0-.3,TOP+.06),A3(EQ[0],Y0+.02,TOP+WR),A3(EQ[0],Y1-.02,TOP+WR),A3(EQ[0],Y1+WR+.03,TOP-.06),A3(EQ[0],Y1+WR+.01,TOP-.5)]
put('parking_brake_spring',paint(cpipe(k,WR,6,2),'steel'),'steel',50)
# ================================================================ fork clips in the grooves of the sheath ends
CLT=.15;o=[]
for s in SLOT:
    c=rnd(CS.batch_hull([ci(.3,s[0]-.6,s[2]-1.3),ci(.3,s[0]+.6,s[2]-1.3),ci(.2,s[0]-.62,s[2]+.95),ci(.2,s[0]+.62,s[2]+.95)]),.1)
    mouth=CS.batch_hull([ci(.45,s[0],s[2]),ci(.43,s[0],s[2]+.4)])+CS.batch_hull([ci(.4,s[0],s[2]+.35),ci(.62,s[0],s[2]+1.6)])
    c=rnd(c-mouth,.05);w=place(c.extrude(CLT),(0,Y0,0),(0,-1,0),(1,0,0))
    # (x, z) outline along -y: basis gives y' = d x up = (0,-1,0)x(1,0,0) = (0,0,1)
    r=.42;zb=s[2]-1.42;h=[(Y0,zb+.25),(Y0,zb)]+[(Y0-r+r*math.cos(a),zb-r*math.sin(a)) for a in np.linspace(0,math.radians(100),8)[1:]]
    t=np.array(h);h2=[(Y0-CLT,zb+.25),(Y0-CLT,zb)]+[(Y0-r+(r-CLT)*math.cos(a),zb-(r-CLT)*math.sin(a)) for a in np.linspace(0,math.radians(100),8)[1:]]
    tail=[(h[-1][0]-.5,h[-1][1]+.12),(h2[-1][0]-.5,h2[-1][1]+.12)]
    o+=[w,YZ(h+[tail[0],tail[1]]+h2[::-1],s[0]-.75,s[0]+.75)]
put('parking_brake_cable_clips',paint(union(o),'steel'),'steel')
# ================================================================ rear cables: the finished caliper end as it is, continued to the equalizer
_ids=int(M.reserve_ids(64)) if hasattr(M,'reserve_ids') else 0
def solid_m(ob):
    """closed mesh with its materials as a solid in car coordinates"""
    global _ids
    me=ob.data;me.calc_loop_triangles();v=np.array([ob.matrix_world@w.co for w in me.vertices]);t=np.array([list(q.vertices) for q in me.loop_triangles]);mi=np.array([q.material_index for q in me.loop_triangles])
    if ob.matrix_world.determinant()<0:t=t[:,::-1]
    od=np.argsort(mi,kind='stable');t=t[od];mi=mi[od];u=list(np.unique(mi));ix=[0]+[int((mi<=j).sum())*3 for j in u];ids=[]
    for j in u:COL[_ids]=me.materials[int(j)].name.split('.')[0];ids.append(_ids);_ids+=1
    q=m.Mesh64(v,t.astype('uint64'),run_index=np.array(ix,'uint64'),run_original_id=np.array(ids,'uint32'));q.merge();g=M(q);assert not g.is_empty(),(ob.name,g.status());return g
rc=json.load(open(ROOT+'/../joints/rcal.json'));FIN=lambda p:A3(*p)+A3(0,2.6,0)+A3(*hp.MOVE)       # rcal.json is in the frame with the front axle at y 17
CB=FIN(rc['rear_parking_brake_cable.body']['at']);CD=-unit(rc['rear_parking_brake_cable.body']['dir'])  # tab on the rail, CD goes into the rail
f=lambda p:A3(p[0],p[1]+hp.MOVE[1],p[2]+hp.MOVE[2])
loc_=[(42.6,17.4,-2.6),(39.9,24.5,-.4)];FL=np.array(hp.R(38,-32,6));C0=np.array(hp.RC(0,0,0))
def rcw(p):return np.array(hp.RC(*p),float)
Q=[f(rcw(p)) for p in loc_]+[f(FL)];sp=spline(np.array(Q),8);Fd=unit(sp[-1]-sp[-3]);F=Q[-1]
print('clamp',CB.round(2),'into rail',CD.round(3),'sheath end',F.round(2),Fd.round(3))
MX=np.diag([-1.,1,1])
def fitting(s):
    y=lambda pr,n=22,mt='zinc':paint(rev(pr,(s[0],0,s[2]),(0,1,0),n),mt)
    a=[(0,190.75),(.42,190.75),(.5,190.68),(.5,190.5)]
    for q in(190.35,189.95,189.55):a+=[(.5,q),(.44,q-.06),(.44,q-.16),(.5,q-.22)]
    a+=[(.5,188.95),(.62,188.85),(.62,Y1+.28),(.86,Y1+.28),(.9,Y1+.24),(.9,Y1+.04),(.86,Y1),(.6,Y1),(.6,Y0),(.42,Y0),(.42,Y0-CLT),(.76,Y0-CLT),(.8,Y0-CLT-.05),(.8,Y0-.45),(.74,Y0-.5),(.4,Y0-.5),(.36,186.4),(0,186.4)]
    b=[(0,187.25),(.5,187.25),(.56,187.2),(.56,186.9),(.5,186.84)];n=6;L=186.8-184.1
    for i in range(n):q=186.8-L*i/n;w=L/n;r=.5-.025*i;b+=[(r-.14,q-.05*w),(r-.14,q-.2*w),(r+.08,q-.5*w),(r+.08,q-.7*w)]
    b+=[(.3,184.1),(.34,184.02),(.34,183.75),(.27,183.68),(0,183.68)]
    return [y(a),y(b,20,'rcal_seal')]
def inner(s,c):
    p=[A3(s[0],186.4,s[2]),A3(s[0],183.8,s[2]),A3(c[0],c[1],c[2])]
    e=rev([(0,-.6),(.36,-.6),(.42,-.54),(.42,.54),(.36,.6),(0,.6)],c,(0,0,1),18);return [paint(cpipe(way(p,[14.0],4,2),.15,10,1,True),'steel'),paint(union([e,rod(c+A3(0,.25,0),c+A3(0,1.35,(s[2]-c[2])*.2),.21,14)]),'steel')]
SR=.38
for name,side in(('rear_parking_brake_cable',1),('rear_parking_brake_cable_r',-1)):
    with bpy.data.libraries.load(f'{WORK}/c_RCcable.blend') as(x,y):y.objects=[name]
    ob=y.objects[0];col.objects.link(ob);bpy.context.view_layer.update();old=solid_m(ob);bpy.data.objects.remove(ob);ob=None
    mir=(lambda p:np.array(p)*A3(side,1,1));cb,cd=mir(CB),mir(CD);out=cb-cd*.2                      # out = face of the tab under the screw head
    # screw out of the old mesh (it's an object of its own now), end of the tab anew with a hole
    old=cut(old,[rod(cb-cd*1.5,cb+cd*1.6,1.02,24)]);old=max(old.decompose(),key=lambda s:s.volume()).simplify(.006)
    eye=place(CS.circle(.92,28).extrude(.2),out,cd)
    neck=hull(rod(out,cb,.6,20),rod(out+mir(sdv_:=unit((F-Fd*.55)-CB+CD*(((CB-(F-Fd*.55))@CD))))*1.12,cb+mir(sdv_)*1.12,.45,12))
    eye=cut(paint(union([eye,neck]),'zinc'),[rod(out-cd,cb+cd,.43,20)])
    F_,D_=mir(F),mir(Fd);s=SLOT[0 if side<0 else 1];c=cups[0 if side<0 else 1];a=F_-D_*.45;TA=4.35
    if side>0:P=way([a,F_+D_*TA,(35.6,198.3,-42.6),(20,198.3,-46),(20,190.6,-46)],[6.2,6.3,7.3],5)
    else:
        R1,R2=6.3,7.6;yb=190.6;xe=-20.0;ye=184.0;yg=200.0;zc=-42.1
        for _ in range(200):
            al=math.atan2(yg-ye,s[0]-xe);t=math.tan((math.pi/2+al)/2);yg=yb+R2*t;ye=198.5-R1*1.01-R1*t
        P=way([a,F_+D_*TA,(-35.8,198.5,zc-.45),(xe,198.5,zc-.4),(xe,ye,zc-.1),(s[0],yg,zc),(s[0],yb,zc)],[6.2,R1,R1,R1,R2],5)
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        P=np.vstack([[np.interp(q,d,P[:,k]) for k in range(3)] for q in np.unique(np.r_[d,np.arange(d[-1]-22,d[-1],1.1)])]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        i=int(np.argmin(np.hypot(P[:,0]-3.6,(P[:,1]<188)*9)));k_=smo((d-d[i])/(d[-1]-d[i]));P[:,2]=P[:,2]+(s[2]-zc)*k_
    keep=[P[0]]
    for q in P[1:]:
        if np.linalg.norm(q-keep[-1])>.12:keep.append(q)
    keep[-1]=P[-1];P=np.array(keep);print(name,'bend',bendr(P),'new length',round(float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()),1))
    np.save(f'/tmp/pb_{side}.npy',P)
    g=union([old,eye,paint(cpipe(np.vstack([P,[P[-1]+A3(0,-.5,0)]]),SR,14,1,True),'plastic'),*fitting(s),*inner(s,c)])
    put(name,g,'plastic',40,.004)
o=[]
for q in(1,-1):
    cb,cd=CB*A3(q,1,1),CD*A3(q,1,1);out=cb-cd*.2
    o+=[hexb(out,-cd,.68,None,1.3),paint(rod(out-cd*.02,out+cd*.4,TR,18),'zinc'),thread(out+cd*.35,out+cd*1.5,TR,.2,'zinc',10),paint(rod(out+cd*1.49,out+cd*1.7,TR*.84,14,TR*.6),'zinc')]
put('parking_brake_cable_clamp_bolts',union(o),'zinc')
# ================================================================ joints
J={}
def jt(b,s,a,ty,at,d,size,src,by='itself'):at=A3(*at)+A3(0,ahead(at[1]) if moved(a) or moved(b) else 0,0);J[f'{b}.{s}']=dict(a=a,b=b,type=ty,at=[round(float(v),3) for v in at],dir=[round(float(v),3) for v in unit(d)],size=round(float(size),3),src=src,by=by)
PL='parking_brake_lever';FCN='parking_brake_front_cable';M1,M2='manual 558086442','manual 557814753'
jt(PL,'floor','rear_floor','face',B1,(0,0,1),2.4,M1,['parking_brake_lever_bolts'])
jt('parking_brake_lever_bolts','floor','rear_floor','thread',B1,(0,0,1),.8,M1)
jt('parking_brake_release_button','lever',PL,'bore',LX(Lp(0)),lean(np.array([Lp(-1),Lp(0)]))[0]-LX(Lp(0)),1.9,M1)
jt('parking_brake_lever_cover','lever',PL,'face',(XC-HW,*S1),(-1,0,0),1.24,M1,['parking_brake_lever_cover_screw'])
jt('parking_brake_lever_cover_screw','cover','parking_brake_lever_cover','thread',(XC+HW,*S1),(-1,0,0),.5,M1)
jt('parking_brake_switch','lever',PL,'face',(SX[1],*SW),(1,0,0),.84,M1,['parking_brake_switch_bolt'])
jt('parking_brake_switch_bolt','switch','parking_brake_switch','thread',(SX[1],*SW),(-1,0,0),.6,M1)
jt('parking_brake_adjusting_nut','lever',PL,'face',(XQ,RY_,SEAT),(0,0,1),1.1,M1,[FCN])
jt(FCN,'nut','parking_brake_adjusting_nut','thread',(XQ,RY_,SEAT),(0,0,-1),.6,M1)
jt(FCN,'lever','trim_hbrake','plug',HOLE,(0,0,1),2*CR,'estimate')
jt(FCN,'equalizer','parking_brake_equalizer','bore',EQ,(0,0,1),.65,M2)
jt('parking_brake_spring','equalizer','parking_brake_equalizer','plug',h0,(0,0,1),.17,M2)
jt('parking_brake_spring','tab','floor_rail_left','plug',(EQ[0],188,TOP),(0,0,1),.17,'estimate')
jt('parking_brake_cable_clips','tab','floor_rail_left','plug',(SLOT[1][0]+.72,Y0,SLOT[1][2]),(0,-1,0),1.7,M2)
for n,q,i in(('rear_parking_brake_cable',1,1),('rear_parking_brake_cable_r',-1,0)):
    r='_r' if q<0 else '';mi=A3(q,1,1);s=SLOT[i]
    for k in('lever','bracket'):
        z=rc[f'rear_parking_brake_cable.{k}'];jt(n,k,z['a']+r,'plug' if k=='lever' else z['type'],FIN(z['at'])*mi,A3(*z['dir'])*mi,z['size'],z['src'])
    jt(n,'body','rear_frame_rail_'+('right' if q<0 else 'left'),'face',CB*mi,-CD*mi,1.84,M2,['parking_brake_cable_clamp_bolts'])
    jt('parking_brake_cable_clamp_bolts','rail'+r,'rear_frame_rail_'+('right' if q<0 else 'left'),'thread',CB*mi,-CD*mi,.8,M2)
    jt(n,'slot','floor_rail_left','clamp',(s[0],Y1,s[2]),(0,1,0),1.3,M2,['parking_brake_cable_clips']);jt(n,'equalizer','parking_brake_equalizer','bore',cups[i],(0,0,1),.84,M2)
os.makedirs(ROOT+'/../joints3',exist_ok=True);J={k:v for k,v in J.items() if v['b']==FCN or not moved(v['b'])};J.pop(FCN+'.nut')
json.dump(J,open(ROOT+'/../joints3/pbrake.json','w'),indent=1)
# ================================================================ own checks:  ./b.sh model/c_pbrake.py --check
if '--check' in sys.argv:
    from mathutils.bvhtree import BVHTree
    G['FLOOR']=M.cube((0,0,0)) if 0 else cut(bx(14,24.4,150,176,SHEET-ST,SHEET),[Z(-45,-40,18,168.5,HR,48)]+[Z(-45,-40,b[0],b[1],TR,20) for b in(B1,B2)])
    G['TAB']=cut(bx(13,22.5,Y0,Y1,-49,TOP),[bx(s[0]-.65,s[0]+.65,187,189,s[2],-40)+Y(187,189,s[0],s[2],.65,32) for s in SLOT])
    N=list(G)
    for i,a in enumerate(N):
        for b in N[i+1:]:
            vv=(G[a]^G[b]).volume()
            if a=='parking_brake_lever' and b=='parking_brake_lever_cover':[print('OVERLAP   part',round(q.volume(),5),[round(v,2) for v in q.bounding_box()]) for q in (G[a]^G[b]).decompose()[:6]]
            if vv>1e-5:q=(G[a]^G[b]).bounding_box();print('OVERLAP',a,b,round(vv,5),[round(v,2) for v in q])
            else:
                g_=G[a].min_gap(G[b],.5)
                if g_<.5:print('  gap',a,b,round(g_,3))
    for key in('RU','RC','evap','ubrake','ufuel'):
        with bpy.data.libraries.load(f'{WORK}/c_{key}.blend') as(x,y):y.objects=[n for n in x.objects if not n.startswith('rear_parking_brake_cable')]
        obs=[o for o in y.objects if o and o.type=='MESH'];[col.objects.link(o) for o in obs];bpy.context.view_layer.update()
        T=[(o.name,BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])) for o in obs]
        for n in N[:-2]:
            v=G[n].refine_to_length(.5).to_mesh().vert_properties[:,:3]
            for on,t in T:
                best=(9,None)
                for p in v[::2]:
                    h=t.find_nearest(V(p),2.0)
                    if h[0] is not None and h[3]<best[0]:best=(h[3],p.round(1).tolist())
                if best[1]:print(f'  {key} {n} - {on}: {best[0]:.2f} at {best[1]}')
        for o in obs:bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if not me.users:bpy.data.meshes.remove(me)
save('pbrake')
