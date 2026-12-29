"""Front hub, studs, ABS sensor rotor, locknut, grease cap and vented disc (manual 288448921, 556089111). Sizes from hardpoints FH and FD."""
from ch import *
from csg import union,cut,rod,rev,prism,loft,paint,thread,field,f_rev,make
FH,FD=hp.FH,hp.FD;AX=np.array(hp.FRONT_WHEEL,float);P=np.array((0,AX[1],AX[2]));D=(1,0,0)
mat('fhub_grain',(176,176,173),.33,.95,'cast',.13,uvs=.35);mat('fhub_cap',(182,181,176),.4,.9,'cast',.06,uvs=.3);mat('fhub_ring',(120,116,108),.48,.8,'cast',.12,uvs=.4);mat('fhub_stud',(176,172,162),.36,.9,'cast',.08,uvs=.6);mat('fhub_mach',(168,166,161),.38,.9,'cast',.08,uvs=.4)
HF,WF,PR=FH['hub_face'],FH['wheel_face'],FH['pilot_r'];BR,BI=FH['barrel_r'],FH['barrel_in'];SR,SS=FH['spindle_r'],FH['spindle_seat'];PE=FH['pilot_end']
FR=6.6;BOSS=HF-1.35;SEAT=HF-.65;TH=1.1;SC=hp.WHEEL['pcd']/2;SH=hp.WHEEL['stud']/2;STAKE=90   # boss face, nut seat on the inner race, locknut thread radius (M22, as on the spindle of fknu), stud circle, stud radius, staked spot of the collar (degrees, 90 = up)
CAPB=2.25                                                                                    # bore in the pilot that the cap is pressed into
def at(r,a,x):return (x,P[1]+r*math.cos(math.radians(a)),P[2]+r*math.sin(math.radians(a)))
def R(pts,n=64):return rev([(r,x) for r,x in pts],P,D,n)
def S(x0,x1,r,a,rr,n=20,r2=-1):return rod(at(r,a,x0),at(r,a,x1),rr,n,r2)
def put(n,g,m,ang=36):return make(n,g,m,col,MATS,ang)
# ---- joints, from hardpoints alone
J={'front_hub.knuckle':dict(a='front_knuckle',b='front_hub',type='bore',at=[SS,*P[1:]],dir=[1,0,0],size=2*SR,src='manual 288448921',by=['front_hub_locknut']),
'front_hub_locknut.knuckle':dict(a='front_knuckle',b='front_hub_locknut',type='thread',at=[SEAT,*P[1:]],dir=[1,0,0],size=2*TH,src='manual 288448921, size estimate',by='itself'),
'front_wheel_studs.hub':dict(a='front_hub',b='front_wheel_studs',type='plug',at=[*at(SC,FH['stud_angles'][0],BOSS)],dir=[1,0,0],size=2*SH,src='manual 288448921',by='itself'),
'front_abs_ring.hub':dict(a='front_hub',b='front_abs_ring',type='plug',at=[FH['abs_ring_x'][1],*P[1:]],dir=[-1,0,0],size=2*BR,src='manual 288448921',by='itself'),
'front_hub_cap.hub':dict(a='front_hub',b='front_hub_cap',type='plug',at=[PE,*P[1:]],dir=[1,0,0],size=2*CAPB,src='manual 288448921',by='itself'),
'front_brake_disc.hub':dict(a='front_hub',b='front_brake_disc',type='face',at=[HF,*P[1:]],dir=[1,0,0],size=2*FR,src='manual 556089111',by=['lug_nuts_front'])}
for j in J.values():j['at']=[round(float(c),4) for c in j['at']]
json.dump(J,open(ROOT+'/../joints/fhub.json','w'),indent=1)
# ---- hub: forged body with blended bosses, then the turned faces
x0=FH['abs_ring_x'][1]+.45
cb=[(f_rev([(0,x0),(BR-.12,x0),(BR-.12,70.6),(3.72,71.5),(3.72,HF),(0,HF)],P,D,.1),0),(f_rev([(0,HF-.85),(FR+.4,HF-.85),(FR+.4,HF+.3),(0,HF+.3)],P,D,.06),1.1)]
cb+=[(f_rev([(0,BOSS-.1),(1.0,BOSS-.1),(1.12,HF-.3),(0,HF-.3)],at(SC,a,0),D,.08),.45) for a in FH['stud_angles']]
cb+=[(f_rev([(0,HF-3),(2.75,HF-3),(2.75,HF-.5),(0,HF-.5)],at(8.75,a+45,0),D,.05),-.25) for a in FH['stud_angles']]          # the back is scooped out between the bosses
body=paint(field(cb,(x0-.1,P[1]-FR-.6,P[2]-FR-.6),(HF+.1,P[1]+FR+.6,P[2]+FR+.6),.16,.035),'castiron')
env=paint(R([(0,x0),(FR-.12,x0),(FR-.12,HF-1.6),(FR-.12,HF-.85),(FR,HF-.73),(FR,HF-.12),(FR-.12,HF),(0,HF)],104),'fhub_mach')
body=body^env
barrel=paint(R([(0,BI),(BR-.14,BI),(BR,BI+.14),(BR,FH['abs_ring_x'][1]),(BR+.2,FH['abs_ring_x'][1]),(BR+.2,x0-.1),(BR+.1,x0),(BR+.0,x0+.1),(BR,70.1),(BR-.05,70.2),(0,70.2)]),'fhub_mach')
pilot=paint(R([(0,HF-.4),(PR,HF-.4),(PR,PE-.62),(PR-.09,PE-.55),(PR-.09,PE-.1),(PR-.18,PE),(0,PE)]),'fhub_mach')
hub=union([body,barrel,pilot])
gro=paint(R([(PR,HF-.07),(PR+.16,HF-.07),(PR+.22,HF+.1),(PR,HF+.1)]),'fhub_mach')                                          # turned relief at the foot of the pilot
spot=[paint(S(BOSS-2,BOSS,SC,a,.98,28),'fhub_mach') for a in FH['stud_angles']];holes=[paint(S(BOSS-1,HF+1,SC,a,SH+.02,20),'fhub_mach') for a in FH['stud_angles']]
well=paint(R([(0,SEAT-.35),(CAPB,SEAT-.35),(CAPB,PE-.07),(CAPB+.07,PE),(CAPB+.07,PE+.1),(0,PE+.1)]),'fhub_mach')
inn=paint(R([(0,BI-1),(3.02,BI-1),(3.02,BI+.06),(2.95,BI+.12),(2.95,BI+.4),(0,BI+.4)]),'fhub_mach')
hub=cut(hub,[gro,well,inn,*spot,*holes])
race=paint(R([(0,SS),(2.12,SS),(2.2,SS+.08),(2.2,SEAT-.5),(2.02,SEAT-.45),(2.02,SEAT-.07),(1.95,SEAT),(0,SEAT)],72),'steel')
seal_in=union([paint(R([(2.55,BI+.1),(3.0,BI+.1),(3.0,BI+.5),(2.55,BI+.5)],72),'clamp'),paint(R([(2.1,BI+.2),(2.24,BI+.02),(2.32,BI+.02),(2.4,BI+.16),(2.6,BI+.05),(2.68,BI+.05),(2.7,BI+.5),(2.1,BI+.5)],72),'rubber')])
seal_out=paint(R([(1.95,SEAT-.4),(1.95,SEAT-.14),(2.05,SEAT-.1),(2.12,SEAT-.2),(2.3,SEAT-.2),(2.3,SEAT-.4)],72),'rubber')
hub=union([hub,seal_in,seal_out,race])
hub=cut(hub,[paint(R([(0,SS-1),(SR+.08,SS-1),(SR+.08,SS),(SR,SS+.08),(SR,SEAT-.05),(SR+.05,SEAT),(SR+.05,SEAT+1),(0,SEAT+1)],48),'fhub_mach')])
put('front_hub',hub.simplify(.002),'castiron')
# ---- studs: round head, knurl pressed into the flange, thread, plain lead at the tip
def saw(a,b,r,p,n):
    k=round((b[0]-a[0])/p);h=(b[0]-a[0])/k;o=[(0,0)]
    for i in range(k):o+=[(r*.88,h*i),(r,h*(i+.38)),(r,h*(i+.62))]
    return paint(rev(o+[(r*.88,h*k),(0,h*k)],a,D,n),'fhub_stud')
def stud(a):
    c=np.array(at(SC,a,0));q=lambda x:c+(x,0,0);k=[]
    head=paint(rev([(0,BOSS-.46),(.7,BOSS-.46),(.8,BOSS-.38),(.84,BOSS-.06),(.8,BOSS),(0,BOSS)],c,D,24),'fhub_stud')
    for i in range(36):r=SH+(.03 if i%2 else -.02);t=i*math.pi/18;k.append((r*math.cos(t),r*math.sin(t)))
    te=FH['stud_end']-.3
    return union([head,paint(prism(k,HF-.1-BOSS+.02,q(BOSS-.02),D,(0,0,1)),'fhub_stud'),paint(rod(q(HF-.2),q(HF+.45),SH-.02,16),'fhub_stud'),saw(q(HF+.4),q(te),SH,.2,16),paint(rev([(0,te-.05),(SH-.1,te-.05),(SH-.1,te+.2),(SH-.2,te+.3),(0,te+.3)],c,D,16),'fhub_stud')])
put('front_wheel_studs',union([stud(a) for a in FH['stud_angles']]),'fhub_stud')
# ---- ABS sensor rotor
a0,a1=FH['abs_ring_x'];N=44;ro=FH['abs_ring_r'];o=[]
for i in range(N):
    for f,r in((-.29,ro-.36),(-.23,ro),(.23,ro),(.29,ro-.36)):t=(i+f)*2*math.pi/N;o.append((r*math.cos(t),r*math.sin(t)))
ring=prism(o,a1-a0,(a0,*P[1:]),D,(0,1,0))^R([(BR,a0+.06),(BR+.06,a0),(ro-.06,a0),(ro+.01,a0+.07),(ro+.01,a1-.07),(ro-.06,a1),(BR+.0,a1)],132)
ring=cut(ring,[R([(BR+.12,a0-.1),(ro-.42,a0-.1),(ro-.46,a0+.07),(BR+.16,a0+.07)],88)])                                      # turned step in the inboard face
put('front_abs_ring',paint(ring,'fhub_ring'),'fhub_ring')
# ---- locknut: flange, 29 mm hexagon, thin collar with the staked dent
CE=FH['spindle_end']-.12;HE=SEAT+1.35;hx=2.9/2/math.cos(math.pi/6)
hexa=prism([(hx*math.cos(i*math.pi/3),hx*math.sin(i*math.pi/3)) for i in range(6)],HE-SEAT-.1,(SEAT+.1,*P[1:]),D,(0,0,1))^R([(0,SEAT),(hx+.05,SEAT),(hx+.05,HE-.16),(1.42,HE),(0,HE)],60)
nt=union([hexa,R([(0,SEAT),(1.84,SEAT),(1.9,SEAT+.06),(1.9,SEAT+.24),(1.78,SEAT+.34),(1.4,SEAT+.5),(0,SEAT+.5)],48)])
def shell(r,x_,dent):
    g=[]
    for x,k in x_:
        w=[]
        for i in range(60):t=i*2*math.pi/60;d=(math.degrees(t)-STAKE+180)%360-180;q=r-dent*k*math.exp(-(d/8)**2);w.append((x,P[1]+q*math.cos(t),P[2]+q*math.sin(t)))
        g.append(w)
    return loft(g)
xs=[(HE-.1,0),(HE+.12,0),(HE+.24,.55),(HE+.36,1),(CE,1)]
nt=cut(union([nt,shell(TH+.15,xs,.28)]),[thread((SEAT-.1,*P[1:]),(HE,*P[1:]),TH,.19,'fhub_mach',20),shell(TH,[(HE-.02,0)]+xs[1:-1]+[(CE+.1,1)],.26),R([(0,SEAT-.1),(TH+.12,SEAT-.1),(TH-.08,SEAT+.12),(0,SEAT+.12)],24)])
put('front_hub_locknut',paint(nt,'fhub_stud'),'fhub_stud',30)
# ---- grease cap: one pressed cup, skirt inside the pilot, bead on its rim, domed end with a shallow dish
w=.11;b=PE;CO=77.35
arc=lambda r,cx,cr,n,a,e:[(cr+r*math.cos(math.radians(a+(e-a)*i/n)),cx+r*math.sin(math.radians(a+(e-a)*i/n))) for i in range(n+1)]
out=[(CAPB-.05,b-.8),(CAPB,b-.72),(CAPB,b),(CAPB+.24,b),(CAPB+.29,b+.05),(CAPB+.29,b+.12),(CAPB+.24,b+.17),(CAPB+.03,b+.18),(CAPB-.05,b+.24)]+arc(.32,CO-.32,CAPB-.39,4,0,90)+[(1.55,CO),(1.42,CO-.05),(0,CO-.06)]
ins=[(0,CO-.06-w),(1.45,CO-.05-w),(1.6,CO-w)]+arc(.32-w,CO-.32,CAPB-.39,3,90,0)+[(CAPB-.16,b+.24),(CAPB-w,b+.1),(CAPB-w,b-.8)]
put('front_hub_cap',paint(R(out+ins,48),'fhub_cap'),'fhub_cap',42)
# ---- disc
ro=FD['od']/2;ri=FD['ring_in_d']/2;xi,xo=FD['ring_x'];ho=FD['hat_od']/2;hi=ho-FD['hat_t'];pt=.7;L=.02;hx0=FD['hat_x'][1];G=104
def half(face,s,inner):                                                       # friction side of one plate, from the inside outwards: (radius, x)
    f=lambda h:face+s*h
    return [(ri+inner,f(0)),(ri+.3,f(0)),(ri+(ro-ri)*.52,f(0)),(ro-.22,f(0)),(ro-.2,f(L)),(ro-.07,f(L)),(ro,f(-.05))]
A=[(hi,xo-pt),(ro-.03,xo-pt),(ro,xo-pt+.03),*half(xo,1,.0)[::-1],(ri-.06,xo-.1),(ri-.12,xo-.16),(ho+.2,xo-.16),(ho+.06,xo-.1),(ho,xo+.04),(ho,hx0-.28)]
A+=[(ho-.02,hx0-.18),(ho-.08,hx0-.08),(ho-.18,hx0-.02),(ho-.28,hx0),(PR+.12,hx0),(PR+.02,hx0-.1),(PR+.02,HF+.12),(PR+.14,HF),(hi-.1,HF),(hi-.02,HF-.02),(hi,HF-.12),(hi,HF-.12-.6)]
B=[(ri,xi+pt),(ri,xi+.06),(ri+.06,xi),*half(xi,-1,.1)[1:],(ro,xi+pt-.03),(ro-.03,xi+pt)]
pl=union([paint(R(A,G),'disccast'),paint(R(B,G),'disccast')])
def vane(t):
    g=[]
    for x,k in((xi+pt-.05,.33),(xi+pt+.03,.27),(xi+pt+.16,.21),(xo-pt-.16,.21),(xo-pt-.03,.27),(xo-pt+.05,.33)):
        o=[]
        for c,s in((ro-.16-.33,-90),(ri+.12+.33,90)):o+=[(c+k*1.0*math.cos(math.radians(s+180*i/4)),k*math.sin(math.radians(s+180*i/4))) for i in range(5)]
        g.append([(x,P[1]+u*math.cos(t)-v*math.sin(t),P[2]+u*math.sin(t)+v*math.cos(t)) for u,v in o])
    return paint(loft(g),'disccast')
NV=32;disc=union([pl]+[vane((i+.5)*2*math.pi/NV) for i in range(NV)])
cuts=[]
for a in FH['stud_angles']:cuts+=[S(HF-1,hx0+1,SC,a,SH+.07,24),S(hx0-.07,hx0+.01,SC,a,SH+.07,24,SH+.15)]
for a in(90,270):cuts+=[thread(at(3.62,a,HF-.05),at(3.62,a,hx0+.05),.4,.17,'disccast',14),S(hx0-.08,hx0+.01,3.62,a,.34,14,.43)]    # M8 jacking threads
for a,wd in((0,1.9),(90,1.45),(180,1.45),(270,1.45)):                                                                              # shallow cast windows between the stud holes
    c=at(5.45,a,hx0-.1);o=rrect(1.4,wd,.28,3);cuts.append(prism(o,.3,c,D,(0,math.cos(math.radians(a)),math.sin(math.radians(a)))))
disc=cut(disc,[paint(c,'disccast') for c in cuts])
do=put('front_brake_disc',disc.simplify(.0008),'disccast',32)
me=do.data;me.materials.append(MATS['fhub_grain']);gi=len(me.materials)-1;uv=me.uv_layers[0].data     # turned friction faces: the grain runs round the axle
for f in me.polygons:
    c=f.center;r=math.hypot(c.y-P[1],c.z-P[2]);rs=[math.hypot(me.vertices[v].co.y-P[1],me.vertices[v].co.z-P[2]) for v in f.vertices]
    if abs(f.normal.x)>.6 and min(rs)>ri-.01 and (c.x>xo-.06 or c.x<xi+.06) or min(rs)>ro-.06 and abs(f.normal.x)<.8 and (c.x>xo-pt+.032 or c.x<xi+pt-.032):
        f.material_index=gi;t0=math.atan2(c.z-P[2],c.y-P[1])
        for l in f.loop_indices:
            v=me.vertices[me.loops[l].vertex_index].co;t=math.atan2(v.z-P[2],v.y-P[1]);t=t0+(t-t0+math.pi)%(2*math.pi)-math.pi;uv[l].uv=(t/math.pi,(math.hypot(v.y-P[1],v.z-P[2])+v.x)*.8)
save('fhub')
