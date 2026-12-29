"""Rear hub, studs, bearing, retaining ring, locknut and solid brake disc, driver's side. Manual 288772242 (order: knuckle, dust cover, bearing, ring, hub), 556310084 (disc hat with four windows)."""
from ch import *
import json
_,cy,cz=hp.REAR_WHEEL;H,D=hp.RH,hp.RD;C=(0,cy,cz);AX=(1,0,0);N=72
b0,b1=H['bearing_x'];BR=H['bearing_r'];fc=H['hub_face'];wf=H['wheel_face'];pr_,pe=H['pilot_r'],H['pilot_end'];fr=H['flange_r'];sr=H['shaft_r'];PC=hp.WHEEL['pcd']/2;ST=hp.WHEEL['stud']/2
SH=2.0;BACK=fc-1.05;SEAT=fc-.3;RING_T=.18;RING_R=BR+.18          # shank radius, back of the flange, seat of the nut, retaining ring
def P(r,deg,x):a=math.radians(deg);return(x,cy+r*math.cos(a),cz+r*math.sin(a))
def J(a,b,t,at,d,size,src,by):return dict(a=a,b=b,type=t,at=[round(float(v),3) for v in at],dir=d,size=size,src=src,by=by)
s0=H['stud_angles'][0];mm='manual 288772242'
json.dump({'rear_wheel_bearing.knuckle':J('rear_knuckle','rear_wheel_bearing','plug',P(0,0,b0),[1,0,0],BR*2,mm,['rear_bearing_ring']),
 'rear_bearing_ring.knuckle':J('rear_knuckle','rear_bearing_ring','plug',P(BR,270,b1+RING_T/2),[0,0,1],RING_R*2,mm,'itself'),
 'rear_hub.bearing':J('rear_wheel_bearing','rear_hub','plug',P(0,0,b1),[1,0,0],SH*2,mm,'itself'),
 'rear_wheel_studs.hub':J('rear_hub','rear_wheel_studs','plug',P(PC,s0,fc),[1,0,0],ST*2,mm,'itself'),
 'rear_hub_locknut.shaft':J('rear_drive_shaft','rear_hub_locknut','thread',P(0,0,SEAT),[1,0,0],sr*2,mm,'itself'),
 'rear_brake_disc.hub':J('rear_hub','rear_brake_disc','face',P(PC,0,fc),[1,0,0],fr*2,'manual 556310084',['lug_nuts_rear'])},open(os.path.join(ROOT,'..','joints','rhub.json'),'w'),indent=1)
mat('rhub_forge',(92,89,85),.5,.6,'cast',.4,uvs=.35);mat('rhub_mach',(172,171,167),.32,.92,'cast',.04,uvs=.5);mat('rhub_grain',(176,176,174),.3,.95,'cast',.13,uvs=.5);mat('rhub_ring',(58,57,56),.4,.75,'cast',.1,uvs=.4);mat('rhub_stud',(150,148,141),.38,.9)
R=lambda pts,n=N:csg.rev(pts,C,AX,n)
def flat(pts,x0,h,bev=0):return csg.prism(pts,h,(x0,cy,cz),AX,(0,1,0),bev)         # outline in (y,z) from the axle, extruded along x
def build(name,g,m,rule=None):
    """rule(x, radius, normal x) names the finish of a face; turned faces get their grain running round the axle"""
    ob=csg.make(name,g,m,col,MATS);me=ob.data;names=[q.name for q in me.materials];uv=me.uv_layers[0].data
    for f in me.polygons:
        c=f.center;r=math.hypot(c.y-cy,c.z-cz);k=rule(c.x,r,f.normal.x) if rule else None
        if k:
            if k not in names:names.append(k);me.materials.append(MATS[k])
            f.material_index=names.index(k)
        if me.materials[f.material_index].name=='rhub_grain':
            a0=math.atan2(c.z-cz,c.y-cy)
            for j in f.loop_indices:
                p=me.vertices[me.loops[j].vertex_index].co;a=math.atan2(p.z-cz,p.y-cy);a=a0+(a-a0+math.pi)%(2*math.pi)-math.pi;q=math.hypot(p.y-cy,p.z-cz)
                uv[j].uv=(a/math.pi/2,(q if abs(f.normal.x)>.5 else p.x)*1.7)
    return ob
def threads(p,x0,x1,r,n=14,pitch=.2,d=.09):
    """thread seen as rings, along x at (y,z) p"""
    k=max(2,round((x1-x0)/pitch));s=(x1-x0)/k;q=[(0,x0),(r-d,x0)]
    for i in range(k):q+=[(r,x0+(i+.36)*s),(r,x0+(i+.64)*s),(r-d,x0+(i+1)*s)]
    return csg.rev(q+[(0,x1)],(0,*p),AX,n)
# ---------------- hub
g=R([(0,b0+.05),(SH-.14,b0+.05),(SH,b0+.2),(SH,b1),(2.55,b1),(2.62,b1+.07),(2.64,71.65),(2.85,72.35),(3.15,72.75),(3.5,73.1),(3.8,73.5),(3.95,73.9),(4.08,BACK-.12),(4.3,BACK),
     (fr-.12,BACK),(fr,BACK+.12),(fr,fc-.1),(fr-.1,fc),(2.96,fc),(2.93,fc-.08),(pr_,fc-.08),(pr_,pe-.28),(pr_-.07,pe-.1),(pr_-.22,pe),(2.38,pe),(2.22,pe-.16),(2.2,SEAT+.12),(2.1,SEAT),(0,SEAT)])
g=csg.union([g]+[csg.rod(P(PC,a,BACK+.02),P(PC,a,BACK-.16),1.15,28,1.0) for a in H['stud_angles']])     # stud bosses behind the flange
T=22;sp=[]
for i in range(T):
    for u,r in((-.27,sr+.14),(.27,sr+.14),(.40,sr),(.60,sr)):a=2*math.pi*(i+u)/T;sp.append((r*math.cos(a),r*math.sin(a)))
cuts=[flat(sp,b0-1,12),R([(0,b0),(sr+.24,b0),(sr+.24,b0+.05),(sr,b0+.29),(0,b0+.29)],52),R([(0,SEAT-.2),(sr,SEAT-.2),(sr+.22,SEAT),(sr+.22,SEAT+.1),(0,SEAT+.1)],52)]
cuts+=[csg.rod(P(PC,a,BACK-1),P(PC,a,fc+1),ST,16) for a in H['stud_angles']]+[csg.rod(P(PC,a,fc-.05),P(PC,a,fc+.05),ST,16,ST+.1) for a in H['stud_angles']]
for a in(90,270):cuts+=[csg.rod(P(PC,a,BACK-1),P(PC,a,fc+1),.36,20),csg.rod(P(PC,a,fc-.06),P(PC,a,fc+.04),.36,20,.46)]              # two plain holes between the studs, as drawn
build('rear_hub',csg.cut(g,cuts),'rhub_forge',lambda x,r,n:None if b1+.03<x<fc-.9 and r<fr-.01 or abs(x-fc+.5)<.42 and abs(r-PC)<.5 else('rhub_grain' if abs(n)>.9 and x>fc-.1 and r<fr else 'rhub_mach'))
# ---------------- studs: pressed in from behind
st=[]
for a in H['stud_angles']:
    q=P(PC,a,0);p=q[1:];h=BACK-.16;e=H['stud_end'];kn=[]
    for i in range(14):
        for u,r in((0,ST+.035),(.5,ST-.01)):w=2*math.pi*(i+u)/14;kn.append((r*math.cos(w),r*math.sin(w)))
    st.append(csg.union([csg.rev([(0,h-.36),(.62,h-.36),(.78,h-.29),(.84,h-.18),(.84,h),(0,h)],(0,*p),AX,20),csg.prism(kn,.62,(h-.01,*p),AX,(0,1,0)),
        csg.rev([(0,h),(ST-.01,h),(ST-.01,wf-.12),(ST-.08,wf),(ST-.08,wf+.05),(0,wf+.05)],(0,*p),AX,18),threads(p,wf+.02,e-.3,ST),csg.rev([(0,e-.31),(ST-.085,e-.31),(ST-.13,e-.05),(ST-.18,e),(0,e)],(0,*p),AX,14)]))
build('rear_wheel_studs',csg.union(st),'rhub_stud')
# ---------------- bearing: outer race, inner race, a pressed seal with steel insert at each end
B=[(SH,b0+.1),(SH+.09,b0),(2.6,b0),(2.65,b0+.05),(2.65,b0+.35),(3.15,b0+.35),(3.15,b0+.04),(3.19,b0),(BR-.13,b0),(BR,b0+.13)]
mid=(b0+b1)/2;fl=lambda pts:[(r,b0+b1-x) for r,x in pts][::-1]
g=R(B+fl(B));parts=[g]
for w in(0,1):
    s=[(2.63,b0+.36),(2.63,b0+.12),(2.71,b0+.05),(2.80,b0+.14),(3.02,b0+.14),(3.08,b0+.05),(3.17,b0+.12),(3.17,b0+.36)]
    t=[(2.84,b0+.3),(2.84,b0+.105),(2.98,b0+.105),(2.98,b0+.3)]
    parts+=[csg.paint(R(fl(s) if w else s),'bushrub'),csg.paint(R(fl(t) if w else t),'rhub_mach')]
build('rear_wheel_bearing',csg.union(parts),'rhub_mach')
# ---------------- retaining ring outboard of the bearing: gap and two eyes at the top
o=[];gap=8;ri=lambda t:3.30-.10*math.sin(math.radians(t)/2)**2                 # t 0..360 from the gap; broadest opposite the gap
A=[gap+(360-2*gap)*i/46 for i in range(47)]
out=[(RING_R*math.cos(math.radians(90+t)),RING_R*math.sin(math.radians(90+t))) for t in A];inn=[(ri(t)*math.cos(math.radians(90+t)),ri(t)*math.sin(math.radians(90+t))) for t in A]
E_=[(3.30*math.cos(math.radians(90+s*(gap+6.2))),3.30*math.sin(math.radians(90+s*(gap+6.2)))) for s in(1,-1)]
import manifold3d as m3
sec=m3.CrossSection.batch_boolean([csg.cs(out+inn[::-1])]+[m3.CrossSection.circle(.36,24).translate(e) for e in E_],m3.OpType.Add)-m3.CrossSection.batch_boolean([m3.CrossSection.circle(.14,14).translate(e) for e in E_],m3.OpType.Add)
ins=sec.offset(-.025,m3.JoinType.Miter,2,0);z=lambda s,h,x:csg.place(s.extrude(h),(x,cy,cz),AX,(0,1,0))
build('rear_bearing_ring',csg.union([z(sec,RING_T-.03,b1),z(ins,.05,b1+RING_T-.05)]),'rhub_ring')
# ---------------- locknut: flange, hexagon, thin collar staked into the shaft's groove
x=SEAT;c=1.6/math.cos(math.pi/6);top=x+1.35;end=H['shaft_end']-.18
hexa=csg.rod(P(0,0,x+.1),P(0,0,top),c,6)^R([(0,x),(2.0,x),(2.0,top-.2),(1.6,top),(0,top)],48)
g=csg.union([R([(0,x),(1.93,x),(2.0,x+.07),(2.0,x+.2),(1.88,x+.3),(0,x+.3)],48),hexa,R([(0,top-.1),(1.66,top-.1),(1.60,top+.05),(1.58,end-.06),(1.52,end),(0,end)],48)])
sq=P(0,0,(top+end)/2+.08);A=70
k=6;inn=[(0,x-.1),(sr+.2,x-.1),(sr+.2,x),(sr+.07,x+.14)]
for i in range(k):
    s=(end-.1-x-.14)/k;inn+=[(sr+.005,x+.14+s*(i+.5)),(sr+.07,x+.14+s*(i+1))]
g=g-R(inn+[(sr+.13,end+.1),(0,end+.1)],28)
q=P(1.66,A,sq[0]);g=csg.union([g,csg.ball(q,.40,20)^R([(sr-.06,top),(1.57,top),(1.57,end-.02),(sr-.06,end-.02)],48)])-csg.ball(P(1.72,A,sq[0]),.33,20)
build('rear_hub_locknut',g,'zinc')
# ---------------- brake disc
r0,r1=D['ring_x'];hx=D['hat_x'][1];ro=D['od']/2;ri_=D['ring_in_d']/2;ho=D['hat_od']/2;hi=ho-D['hat_t'];xi=hx-D['hat_t'];bo=pr_+.02;lip=ro-.17
def face(x,s):                                                                  # friction face from inside out: faint wear rings, lip the pads never reach
    return[(ri_,x-.03*s),(ri_+.05,x),(10.1,x),(11.3,x-.005*s),(12.5,x),(lip,x-.004*s),(lip+.03,x+.028*s),(ro-.05,x+.028*s),(ro,x-.03*s)]
pr=[(bo,xi+.07),(bo+.07,xi),(hi-.25,xi),(hi-.07,xi-.07),(hi,xi-.25),(hi+.02,73.6),(hi+.05,r0+.55),(hi+.2,r0+.3),(hi+.4,r0+.2),(ri_-.12,r0+.18)]+face(r0,-1)+face(r1,1)[::-1]
pr+=[(ri_-.1,r1-.16),(ri_-.35,r1-.24),(ho+.25,r1-.24),(ho+.08,r1-.14),(ho,r1+.08),(ho-.01,74.2),(ho-.04,hx-.42),(ho-.1,hx-.24),(ho-.32,hx-.03),(ho-.42,hx),(bo+.1,hx),(bo,hx-.1)]
g=R(pr,84)
def win(r,deg,lr,lt):
    """cast window with drafted walls: lr radial, lt along the circle"""
    def o(e):return[(cos_*(r+u)-sin_*v,sin_*(r+u)+cos_*v) for u,v in rrect(lr+e,lt+e,.24+e/2,4)]
    a=math.radians(deg);cos_,sin_=math.cos(a),math.sin(a);rg=lambda e,x:[(x,cy+p,cz+q) for p,q in o(e)]
    return csg.loft([rg(0,xi-.1),rg(0,xi),rg(.05,hx-.12),rg(.05,hx-.1),rg(.27,hx+.01),rg(.27,hx+.1)])
cuts=[win(5.3,90,2.6,1.5),win(5.3,270,2.6,1.5),win(5.2,0,1.6,2.4),win(5.2,180,1.6,2.4)]
hs=[(PC,a,.66) for a in H['stud_angles']]+[(3.62,180,.3)]
for r,a,q in hs:cuts+=[csg.rod(P(r,a,xi-1),P(r,a,hx+1),q,24),csg.rod(P(r,a,hx-.07),P(r,a,hx+.03),q,24,q+.1),csg.rod(P(r,a,xi-.03),P(r,a,xi+.07),q+.1,24,q)]
def fin_(x,r,n):
    if r>ri_-.02 and(abs(n)>.9 or r>ro-.1):return'rhub_grain'
    if abs(n)>.95 and r<ho-.3 and(x>hx-.01 or abs(x-xi)<.01):return'rhub_grain'
    if r<bo+.12:return'rhub_mach'
build('rear_brake_disc',csg.cut(g,cuts),'disccast',fin_)
save('rhub')
