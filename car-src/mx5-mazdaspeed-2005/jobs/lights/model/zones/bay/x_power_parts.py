"""Starter, alternator terminals and battery: parts of the starting and charging system.
Run:  python3 /root/pl/z4/f1/x_power_parts.py [json]    writes x_power_parts.blend, cavities.json, anchors.json ('json': only the two json files)
cm, car axes (x driver's side, y rearward, z up), final places. Move a part: change one line of PLACES."""
import sys,os,json,math,numpy as np
OUT=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,OUT)
# ================================================================ PLACES: one point and direction per part
PLACES={
 'starter':   ((-14.3,39.0,-36.2),(0,1,0)),      # shaft axis in the mounting face; dir = where the pinion points
 'alt_ring':  ((-20.38,8.8,-31.45),(0,1,0)),     # AD below turns it clear of throttle_body_hose_out; on top of the nut that `alternator` already has on its B stud
 'alt_plug':  ((-20.89,9.22,-35.34),(0,1,0)),    # mouth of the socket in `alternator`
 'battery':   ((-55.35,284.5,-32.45),(0,0,1)),    # middle of the tray on the trunk floor
 'bat_ground':((-57.5,304.0,-32.45),(0,0,1)),    # bolt in the trunk floor
 'vent_hole': ((-50.3,298.2,-32.45),(0,0,-1)),   # hole in the trunk floor
}
P={k:np.array(v[0],float) for k,v in PLACES.items()}
S=P['starter'];T=np.array([-11.16,-38.76]);TR=2.36        # T: blind tube on `gearbox`, where its model has the starter; the starter's nose passes beside it
def s(dx,y,dz):
    """starter: dx to the driver's side, y as built at 39.0, dz up"""
    return np.array([S[0]+dx,S[1]+y-39,S[2]+dz])
EAR=dict(A=(2.4,4.1),B=(-4.3,2.65),C=(-3.8,-3.8))         # read from drawing 566409745: holes of the plate from the middle of the opening, scale from the motor's diameter
SO=(-.6,5.85);BT=(SO[0],SO[1]+.95);MT=(SO[0],SO[1]-1.0);ST=(SO[0]+1.3,SO[1]-.75)      # solenoid axis, studs B and M, blade S
BD=np.array([-.7,0,.7141]);BU=np.array([.7141,0,.7]);BL=3.5;BY=27.0                     # starter boot: way of the cables, across, length, y of the barrel
AD=np.array([-.94,0,.3412]);AL=2.7                                                     # alternator ring: way of the wire, length
B=P['battery'];TH=.9;ZC=B[2]+TH;ZT=ZC+20.4;LX,LY=12.8,19.7                             # tray height, battery bottom, lid, size
PX,PY=B[0]-4.1,(B[1]-6.4,B[1]+6.4)                                                     # posts on the outer side, + in front
CX=B[0]+1.7;RZ=ZT+.12+.3                                                               # covers; axis of the hold-down rod
SX=-42.2;HX=-64.9;RAIL=-23.05                                                          # stand on the frame rail, outer strap, sheet on the rail
G=P['bat_ground'];GD=np.array([-.5,-.866,0]);H=P['vent_hole']
r4=lambda p:[round(float(q),4) for q in p]
def cavities():
    bz=s(BT[0],BY,BT[1])
    D={'_about':'Middle of every round cavity ON the wire face (cm, car axes). Push the wire end 0.3 cm further in, against out. KEY@wire_name where one color sits twice.',
     '_notes':['pwr_starter_boot: two cables side by side, 1.3 (battery) and 0.9 (fuse box) thick.','pwr_battery_plus / _minus / pwr_ground_battery_bolt / pwr_alt_ring: the wire face is the open end of the boot or barrel.',
               'stud entries (key stud): middle of the seat of the ring, out = way of the stud.'],
     'pwr_starter_boot':{'out':r4(BD),'cavities':{'B@pwr_cable_battery':r4(bz+BD*BL-BU*.47),'B@pwr_cable_fuse':r4(bz+BD*BL+BU*.67)}},
     'pwr_starter_plug':{'out':[0,-1,0],'cavities':{'B/R':r4(s(ST[0],25.9,ST[1]))}},
     'pwr_alt_ring':{'out':r4(AD),'cavities':{'W':r4(P['alt_ring']+(0,.3,0)+AD*AL)}},
     'pwr_alt_plug':{'out':[0,1,0],'cavities':{'GY/R':r4(P['alt_plug']+(.615,1.05,0)),'GY':r4(P['alt_plug']+(-.615,1.05,0))}},
     'pwr_battery_plus':{'out':[0,-1,0],'cavities':{'B':r4((PX,PY[0]-4.2,ZT+.9))}},
     'pwr_battery_minus':{'out':[-1,0,0],'cavities':{'B':r4((PX-3.9,PY[1],ZT+.9))}},
     'pwr_ground_battery_bolt':{'out':r4(GD),'cavities':{'B':r4(G+GD*3.0+(0,0,.68))}},
     'pwr_starter':{'out':[0,-1,0],'cavities':{'stud':r4(s(BT[0],27.6,BT[1])),'blade_s':r4(s(ST[0],27.2,ST[1]))}},
     'pwr_battery':{'out':[0,0,1],'cavities':{'stud_plus':r4((PX,PY[0],ZT+.9)),'stud_minus':r4((PX,PY[1],ZT+.9))}}}
    D={k:v for k,v in D.items() if 'battery' not in k}          # battery side: back router
    json.dump(D,open(OUT+'/w/cav_a.json','w'),indent=1);return D
JO={}
def J(i,a,b,t,at,d,size,by,src='estimate',**k):JO['pwr.'+i]={'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at],'dir':[round(float(q),3) for q in d],'size':size,'src':src,'by':by,**k}
def anchors():
    m1='manual 566409745';m2='manual 560093114';m3='manual 563424498'
    c=S+(0,0,0)
    J('starter_housing.gearbox','gearbox','pwr_starter_housing','weld',(T[0]-2.36*.77,41.5,T[1]+2.36*.64),(-.77,0,.64),4.0,'weld','estimate')
    J('starter.mount','pwr_starter_housing','pwr_starter','face',s(-3.2,39,-1.8),(0,-1,0),2.0,['pwr_starter_bolts'],m1)
    for k,(x,z) in EAR.items():
        J(f'starter.bolt_{k}.head','pwr_starter_housing' if k!='C' else 'pwr_starter','pwr_starter_bolts','rest',s(x,40.4 if k!='C' else 37.6,z),(0,1 if k!='C' else -1,0),2.0,'rests',m1)
        if k!='C':J(f'starter.bolt_{k}','pwr_starter','pwr_starter_bolts','thread',s(x,38,z),(0,-1,0),1.0,'itself',m1)
    J('starter.bolt_C','pwr_starter_bolt_nut','pwr_starter_bolts','thread',s(*[EAR['C'][0],41.0,EAR['C'][1]]),(0,1,0),1.0,'itself',m1)
    J('starter.bolt_nut','pwr_starter_housing','pwr_starter_bolt_nut','face',s(EAR['C'][0],40.4,EAR['C'][1]),(0,1,0),2.0,['pwr_starter_bolts'],m1)
    J('starter.b_ring','pwr_starter','pwr_starter_boot','face',s(BT[0],27.6,BT[1]),(0,-1,0),1.5,['pwr_starter_nut'],m1)
    J('starter.b_nut','pwr_starter','pwr_starter_nut','thread',s(BT[0],27.0,BT[1]),(0,-1,0),.8,'itself',m1);J('starter.b_nut_seat','pwr_starter_boot','pwr_starter_nut','rest',s(BT[0],27.4,BT[1]),(0,-1,0),1.7,'rests',m1)
    J('starter.s_plug','pwr_starter','pwr_starter_plug','plug',s(ST[0],27.6,ST[1]),(0,-1,0),.7,'itself',m1)
    a=P['alt_ring'];J('alt.ring','alternator','pwr_alt_ring','face',a,(0,1,0),1.2,['pwr_alt_nut'],m3);J('alt.nut','alternator','pwr_alt_nut','thread',a+(0,.35,0),(0,1,0),.8,'itself',m3);J('alt.nut_seat','pwr_alt_ring','pwr_alt_nut','rest',a+(0,.2,0),(0,1,0),1.6,'rests',m3)
    J('alt.plug','alternator','pwr_alt_plug','plug',P['alt_plug'],(0,1,0),2.4,'itself',m3)
    J('battery.tray','trunk_floor','pwr_battery_tray','face',B,(0,0,1),[13.5,20.3],['pwr_battery_clamp'],m2);J('battery.seat','pwr_battery_tray','pwr_battery','face',(B[0],B[1],ZC),(0,0,1),[12.5,19.4],['pwr_battery_clamp'],m2)
    J('battery.stand','trunk_floor','pwr_battery_mounts','weld',(SX,B[1],RAIL),(0,0,1),[2.4,3.4],'weld','estimate');J('battery.strap','trunk_floor','pwr_battery_mounts','weld',(HX-1.0,B[1],B[2]),(0,0,1),[1.8,4.0],'weld','estimate')
    J('battery.clamp','pwr_battery_mounts','pwr_battery_clamp','face',(SX,B[1],RZ-.3),(0,0,1),2.0,['pwr_battery_clamp_bolt'],m2);J('battery.clamp_hook','pwr_battery_mounts','pwr_battery_clamp','bore',(HX,B[1],RZ),(-1,0,0),.7,'itself',m2)
    J('battery.clamp_bolt','pwr_battery_mounts','pwr_battery_clamp_bolt','thread',(SX,B[1],RZ-.5),(0,0,1),.8,'itself',m2+', 8.9-13.7 N·m');J('battery.clamp_bolt_seat','pwr_battery_clamp','pwr_battery_clamp_bolt','rest',(SX,B[1],RZ+.3),(0,0,1),1.7,'rests',m2)
    J('battery.clamp_pads','pwr_battery','pwr_battery_clamp','rest',(B[0]+LX/2-.8,B[1],ZT),(0,0,1),[1.5,5.0],'rests',m2)
    J('battery.plus','pwr_battery','pwr_battery_plus','bore',(PX,PY[0],ZT+.9),(0,0,1),1.5,'itself',m2);J('battery.minus','pwr_battery','pwr_battery_minus','bore',(PX,PY[1],ZT+.9),(0,0,1),1.4,'itself',m2)
    J('battery.vent_front','pwr_battery','pwr_battery_vent','nipple',(CX,B[1]-7.3,ZT+.6),(0,-1,0),.55,'itself',m2);J('battery.vent_rear','pwr_battery','pwr_battery_vent','nipple',(CX,B[1]+7.3,ZT+.6),(0,1,0),.55,'itself',m2)
    J('battery.vent_hole','trunk_floor','pwr_battery_vent','plug',H,(0,0,-1),1.3,'itself',m2)
    J('battery.ground','trunk_floor','pwr_ground_battery_bolt','thread',G,(0,0,1),.8,'itself','estimate')
    for k in[k for k in JO if k.startswith('pwr.battery')]:del JO[k]
    json.dump(JO,open(OUT+'/w/anc_a.json','w'),indent=1,ensure_ascii=False)
CAV=cavities();anchors()
if 'json' in sys.argv:sys.exit()
from h import *
yl=lambda x,z,pr,y0,mt,n=40:turn([(r,y0-y) for r,y in pr],s(x,y0,z),(0,-1,0),mt,n)          # lathe on a line parallel to the starter axis, profile (r, y)
def cyl(x,z,ya,yb,r,mt,n=24,r2=-1):return paint(rod(s(x,ya,z),s(x,yb,z),r,n,r2),mt)
# ================================================================ starter
def lobes(ya,yb,rm,rs,mt,b=.12,web=True):
    F=YF(S[0],S[1]+ya-39,S[2]);q=[sl(disc_outline([(0,0,rm),(x,z,rs)],28),0,ya-yb,F,mt,b) for x,z in EAR.values()]
    return q+([sl(disc_outline([(EAR[a][0],EAR[a][1],rs*.8),(EAR[c][0],EAR[c][1],rs*.8)],20),.0,ya-yb,F,mt,b) for a,c in(('A','B'),('B','C'))] if web else [])
def starter():
    c='pwr_cast';g=lobes(39.0,37.6,3.3,1.2,c)
    g+=[cyl(x,z,39.0,36.6 if k!='C' else 37.6,1.12,c,28) for k,(x,z) in EAR.items()]
    g+=[yl(0,0,[(0,39),(3.55,39),(3.72,38.8),(3.72,34.0),(3.6,33.6),(0,33.6)],39,c,64)]                                       # gear housing
    g+=[sl(disc_outline([(0,0,2.6),(SO[0],SO[1],2.2)],32),1.0,2.9,YF(S[0],S[1],S[2]),c,.15)]
    g+=[yl(*SO,[(0,38.0),(2.45,38.0),(2.68,37.8),(2.68,35.3),(2.6,35.2),(0,35.2)],38,c,48)]
    a=math.atan2(SO[1],SO[0])
    for dx in(-1.6,1.6):g+=[bx(-.16,.16,0,2.6,1.4,5.2,c,.08,YF(S[0]+dx*.95+SO[0]*.5,S[1],S[2]+3.0))]                                # webs between motor and solenoid
    for t in range(8):                                                                                                      # casting ribs round the gear housing
        w=math.radians(195+t*22);g+=[bx(3.4,3.86,-.13,.13,1.3,5.0,c,.07,YF(*S)@np.array([[math.cos(w),-math.sin(w),0,0],[math.sin(w),math.cos(w),0,0],[0,0,1,0],[0,0,0,1]]))]
    nose=yl(0,0,[(0,38.8),(2.85,38.8),(2.85,39.4),(2.7,39.7),(1.75,44.2),(1.62,45.0),(1.5,45.15),(0,45.15)],39,c,48)
    ribs=[bx(1.0,3.0,-.1,.1,.0,5.6,c,.05,FR(s(0,39.3,0),(math.cos(w),0,math.sin(w)),(math.sin(w),0,-math.cos(w)),(0,1,0))) for w in np.radians([60,95,130,165,200,235])]
    ribs=[r^yl(0,0,[(0,39.2),(3.0,39.2),(2.95,39.7),(1.95,44.2),(0,45.0)],39,c,40) for r in ribs]
    n=union([nose]+ribs);w=math.atan2(-44.5-S[2],.72-S[0]);d=np.array([math.cos(w),0,math.sin(w)])                               # window: towards the ring gear on the flywheel
    n=cut(n,[paint(rod((T[0],38,T[1]),(T[0],47,T[1]),TR+.14,48),c),yl(0,0,[(0,41.0),(1.42,41.0),(1.42,44.5),(0,44.5)],39,'w_hole',36),
             bx(-1.42,1.42,0,4,41.0-39,44.5-39,c,0,FR(s(0,39,0),np.cross(d,(0,1,0)),d,-np.cross(np.cross(d,(0,1,0)),d)*-1) if 0 else FR(s(0,39,0),np.cross(d,(0,1,0)),d,np.cross(np.cross(d,(0,1,0)),d)))])
    N=12;gear=[(1.28*math.cos(t)*k,1.28*math.sin(t)*k) for i in range(N) for t,k in((2*math.pi*(i+f)/N,q) for f,q in((-.29,.76),(-.12,1),(.12,1),(.29,.76)))]
    pin=[sl(gear,41.9-39,43.7-39,FR(s(0,39,0),(-1,0,0),(0,0,1),(0,1,0)),'w_tin',.08),cyl(0,0,40.6,45.0,.55,'w_tin'),yl(0,0,[(0,42.0),(1.2,42.0),(1.2,41.5),(1.05,41.4),(1.05,40.9),(0,40.9)],39,'w_tin',28)]
    y='pwr_yoke';mot=[yl(0,0,[(0,33.8),(3.5,33.8),(3.5,33.55),(3.66,33.45),(3.66,26.0),(0,26.0)],34,y,64),
      yl(0,0,[(0,26.4),(3.4,26.4),(3.4,26.05),(3.46,25.95),(3.46,23.2),(3.36,22.85),(3.15,22.7),(1.45,22.7),(1.35,22.6),(1.35,22.35),(1.2,22.25),(0,22.25)],27,c,64)]
    dent=[yl(0,0,[(0,22.1),(.95,22.1),(.95,22.4),(0,22.4)],23,c,28),yl(2.0*.25,3.0,[(0,22),(.22,22),(.22,23.1),(0,23.1)],23,'w_hole',14)]
    TS=((2.0,1.9),(-2.0,-1.9))
    q=[fbolt(s(x,22.72,z),(0,-1,0),.8,.25,1.0) for x,z in TS]+[cyl(x*1.33,z*1.33,33.7,25.0,.0+.27,c,14) for x,z in TS if 0]
    q+=[turn([(0,-.1),(.42,-.1),(.42,.12),(.3,.24),(0,.24)],s(x,22.7,z),(0,-1,0),'w_zinc',18)-bx(-.3,.3,-.05,.05,.14,.4,'w_zinc',0,YF(*s(x,22.7,z))) for x,z in((-1.75,1.7),(1.7,-1.75))]
    # solenoid
    sol=[yl(*SO,[(0,35.6),(2.42,35.6),(2.55,35.45),(2.55,30.4),(2.62,30.3),(2.62,29.75),(2.45,29.6),(0,29.6)],36,'w_zinc',56),
         yl(*SO,[(0,30),(2.28,30),(2.28,29.0),(2.1,28.6),(1.95,28.5),(0,28.5)],36,'pwr_cap',48),
         yl(*BT,[(0,29),(.85,29),(.85,28.2),(.75,28.1),(0,28.1)],36,'pwr_cap',28),yl(*MT,[(0,29),(.7,29),(.7,28.3),(0,28.3)],36,'pwr_cap',28),
         sl(rr(1.0,1.2,.15),0,.6,YF(*s(ST[0],28.7,ST[1])),'pwr_cap',.05),
         sl(hexa(1.25),0,.6,YF(*s(BT[0],28.2,BT[1])),'w_tin',.05),paint(thread(s(BT[0],27.7,BT[1]),s(BT[0],26.1,BT[1]),.4,.26,'w_tin',12),'w_tin'),cyl(*BT,28.2,27.4,.33,'w_tin'),
         paint(thread(s(MT[0],28.4,MT[1]),s(MT[0],26.6,MT[1]),.36,.26,'w_tin',12),'w_tin'),
         sl(rr(.63,.08,.02),0,1.0,YF(*s(ST[0],28.2,ST[1])),'w_tin',.015)]
    sol+=[fnut(s(MT[0],27.95,MT[1]),(0,-1,0),1.1,.33,.62)]
    # lead from stud M down into the motor
    k='pwr_copper';z1=3.5;sol+=[turn([(0,0),(.68,0),(.68,.22),(0,.22)],s(MT[0],28.2,MT[1]),(0,-1,0),k,24)]
    pth=[s(MT[0],28.09,MT[1]-.4),s(MT[0]+.02,28.09,MT[1]-.75),s(MT[0]+.1,28.05,3.9),s(MT[0]+.15,28.0,3.3)];sol+=[paint(pipe([tuple(p) for p in pth],.22,12,6),k)]
    sol+=[sl(rr(1.7,1.1,.35,4),0,.55,FR(s(MT[0]+.12,28.05,3.42),(1,0,0),(0,1,0),(0,0,1)),'w_rub',.12)]
    sol+=[turn([(0,-.1),(.45,-.1),(.45,.18),(.32,.32),(0,.32)],s(SO[0]+dx,38.0,SO[1]+dz),(0,1,0),'w_zinc',18)-bx(-.25,.25,-.05,.05,.2,.5,'w_zinc',0,YR(*s(SO[0]+dx,38,SO[1]+dz))) for dx,dz in((-1.75,.35),(.9,1.5))]
    body=cut(union(g),[paint(rod(s(x,45,z),s(x,30,z),.52,24),'w_hole') for x,z in EAR.values()])
    body=cut(union([body]+mot+sol+q),dent)
    return union([body,cut(n,[])]+pin)
done('pwr_starter',starter(),'pwr_cast',tol=.012)
def housing():
    c='pwr_cast';F=YR(*S);O=[(-x,z) for x,z in EAR.values()]                                                              # YR looks from the rear: x mirrored
    g=[sl(disc_outline([(0,0,3.6),(x,z,1.25)],32),0,1.4,F,c,.12,0) for x,z in O]
    g+=[sl(disc_outline([(0,0,3.3),(-6.2,-3.2,1.6)],32),0,1.4,F,c,.12,0)]                                                    # foot over to the bell housing
    g+=[yl(0,0,[(0,39),(3.6,39),(3.6,40.6),(3.42,44.6),(3.0,45.9),(2.3,46.3),(0,46.3)],39,c,56)]
    with bpy.data.libraries.load('/root/pl/ref/solids.blend') as(a,d):d.objects=['gearbox']                                 # the housing is cut to lie on it
    o=d.objects[0];W=np.array(o.matrix_basis);me=o.data;me.calc_loop_triangles();v=np.array([q.co for q in me.vertices])@W[:3,:3].T+W[:3,3];t=np.array([q.vertices for q in me.loop_triangles]);bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    q=m.Mesh64(v.astype('d'),t.astype('uint64'));q.merge();gb=paint(M(q),c)
    b=cut(union(g),[paint(rod(s(0,38,0),s(0,45.7,0),2.97,56),c)]+[paint(rod(s(x,38,z),s(x,42,z),.62 if k!='C' else .54,24),'w_hole') for k,(x,z) in EAR.items()])
    b=cut(b,[gb,paint(rod((T[0],30,T[1]),(T[0],50,T[1]),1.75,48),c),paint(rod((.72,38,-44.5),(.72,50,-44.5),9.9,72),c)])
    # spot faces for the bolt heads and the nut
    return cut(b,[paint(rod(s(x,40.4,z),s(x,43,z),1.02,28),c) for x,z in EAR.values()])
done('pwr_starter_housing',housing(),'pwr_cast')
bl=[fbolt(s(*[EAR[k][0],40.4,EAR[k][1]]),(0,1,0),1.2,.5,3.9,(.6,1.35)) for k in'AB']+[fbolt(s(EAR['C'][0],37.6,EAR['C'][1]),(0,-1,0),1.2,.5,4.4)]
done('pwr_starter_bolts',union(bl),'w_zinc',pieces=3)
done('pwr_starter_bolt_nut',fnut(s(EAR['C'][0],40.4,EAR['C'][1]),(0,1,0),1.4,.5,.95,flange=0),'w_zinc')
done('pwr_starter_nut',fnut(s(BT[0],27.4,BT[1]),(0,-1,0),1.2,.41,.72),'w_zinc')
def lug(p,ax,d,R,r,t,end,w,h,mt='w_tin',lift=0):
    """ring at p on a stud along ax, tongue and barrel along d; outline of the barrel w x h, from .. to end"""
    u=np.cross(ax,d);F=FR(p,d,u,ax);g=[sl(disc_outline([(0,0,R),(end[0]*.8,0,min(R,w/2)*.9)],28),0,t,F,mt,.03),
        sl(rr(w,h,h*.45,4),end[0],end[1],FR(np.array(p)+np.array(ax)*(h/2+lift),u,ax,d),mt,.05)]
    return cut(union(g),[paint(rod(np.array(p)-np.array(ax)*.2,np.array(p)+np.array(ax)*(t+.1),r,24),mt)])
def boot_starter():
    b=s(BT[0],27.6,BT[1]);r='w_rub';ax=(0,-1,0);c=s(BT[0],BY,BT[1])
    g=[lug(b,ax,BD,.85,.42,.2,(1.05,2.3),2.0,1.0,lift=.05)]
    cap=[turn([(0,-.42),(1.1,-.42),(1.16,-.36),(1.16,-.1),(1.06,0),(1.06,1.35),(.9,1.65),(.55,1.8),(0,1.8)],b,ax,r,40),
         loft(rr(2.72,1.7,.72,6),[(-.2,.2),(0,.6),(0,2.5),(-.06,2.62),(-.06,2.8),(0,2.92),(0,BL-.1),(-.03,BL-.03),(-.1,BL)],FR(c,BU,(0,1,0) if np.cross(BU,(0,1,0))@BD>0 else (0,-1,0),BD),r)]
    inner=turn([(0,-1),(.94,-1),(.94,1.3),(.8,1.5),(.5,1.62),(0,1.62)],b,ax,r,36)
    neck=paint(union(cap),r)-inner
    ho=[paint(rod(c+BD*(BL-.8)+BU*k,c+BD*(BL+.3)+BU*k,q,24),'w_hole') for k,q in((-.47,.655),(.67,.455))]
    lug_=g[0]
    return cut(union([neck,lug_]),ho+[paint(rod(b+np.array(ax)*.2,b+np.array(ax)*1.55,.8,28),r)])
done('pwr_starter_boot',boot_starter(),'w_rub')
def plug_s():
    F=YF(*s(ST[0],27.75,ST[1]));k='w_black';L=1.85                                                                          # local z: 0 mouth, L wire face (y 25.9)
    g=[sl(rr(1.0,.72,.12),0,L-.35,F,k,.05),sl(rr(.84,.62,.2),L-.5,L,F,k,.06)]
    g+=[sl([(-.22,.3),(.22,.3),(.22,.5),(-.22,.5)],.35,1.15,F,k,.05),bx(-.3,.3,.34,.56,1.0,1.18,k,.04,F)]+[bx(q-.03,q+.03,-.24,.24,.95+.16*i,1.03+.16*i,k,.015,F) for q in(-.5,.5) for i in range(3)]
    g+=[turn([(0,L-.4),(.27,L-.4),(.27,L+.02),(.24,L+.05),(.0,L+.05)],s(ST[0],27.75,ST[1]),(0,-1,0),'w_seal',18)]
    return cut(union(g),[sl(rr(.66,.11,.02),-.1,.62,F,'w_hole',0),turn([(0,L-.45),(.17,L-.45),(.17,L+.2),(0,L+.2)],s(ST[0],27.75,ST[1]),(0,-1,0),'w_hole',14)])
done('pwr_starter_plug',plug_s(),'w_black')
# ================================================================ alternator
A=P['alt_ring'];ay=np.array((0,1.,0))
def alt_ring():
    c=A+ay*.3;g=lug(A,ay,AD,.72,.42,.2,(.95,1.7),.95,.62);u=np.cross(ay,AD)
    cap=union([turn([(0,-.5),(1.02,-.5),(1.06,-.44),(1.06,-.2),(.98,-.1),(.98,.75),(.8,.98),(.5,1.06),(0,1.06)],A,ay,'w_rub',36),
         turn([(0,.3),(.66,.4),(.66,1.75),(.6,1.82),(.6,1.95),(.66,2.02),(.66,AL-.08),(.6,AL),(0,AL)],c+ay*.05,AD,'w_rub',28)])
    cap=cut(cap,[turn([(0,-1),(.87,-1),(.87,.7),(.72,.86),(.4,.93),(0,.93)],A,ay,'w_rub',32)])
    return cut(union([cap,g]),[paint(rod(c+AD*(AL-.8),c+AD*(AL+.2),.405,20),'w_hole'),paint(rod(A+ay*.2,A+ay*.85,.7,24),'w_rub')])
done('pwr_alt_ring',alt_ring(),'w_rub')
done('pwr_alt_nut',fnut(A+ay*.2,ay,1.1,.41,.6,flange=.72),'w_zinc')
def alt_plug():
    p=P['alt_plug'];F=YR(*p);k='pwr_grey';E=1.05                                                                            # local x to the passenger's side (as drawn from the wire side), z 0 = mouth of the socket
    g=[sl(rr(2.36,1.22,.58,6),-1.75,.1,F,k,.06),sl(rr(2.86,1.62,.79,7),.03,.7,F,k,.07),sl(rr(2.6,1.4,.68,7),.5,E,F,k,.08)]
    g+=[sl(rr(2.42,1.28,.6,6),-.95,-.8,F,'w_sealb',.05)]
    g+=[sl([(-.24,.6),(.24,.6),(.24,1.02),(-.24,1.02)],.05,.95,F,k,.06)]+[bx(-.2,.2,.98,1.07,.45+.16*i,.53+.16*i,k,.015,F) for i in range(3)]          # lock tab on top
    x=(-.615,.615);g+=[turn([(0,E-.4),(.27,E-.4),(.27,E+.02),(.24,E+.05),(0,E+.05)],p+(-q,0,0),(0,1,0),'w_seal',18) for q in x]
    return cut(union(g),[turn([(0,E-.45),(.135,E-.45),(.135,E+.2),(0,E+.2)],p+(-q,0,0),(0,1,0),'w_hole',14) for q in x]+[bx(q-.17,q+.17,-.17,.17,-2,-.2,'w_hole',0,F) for q in x])
done('pwr_alt_plug',alt_plug(),'pwr_grey')
if __name__=='__main__':
    for n,k in(('pwr_starter',.58),('pwr_starter_bolts',.5),('pwr_starter_boot',.6),('pwr_starter_housing',.7),('pwr_alt_plug',.65),('pwr_alt_ring',.65)):         # lighter: the bay may have 130 000 triangles in all
        o=bpy.data.objects[n];bpy.context.view_layer.objects.active=o;w=o.modifiers.new('d','DECIMATE');w.ratio=k;w.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    bpy.context.preferences.filepaths.save_version=0
    for d in(bpy.data.materials,bpy.data.meshes,bpy.data.curves):
        for q in list(d):
            if not q.users:d.remove(q)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/w/a.blend',compress=True);print('total',sum(q.num_tri() for q in SOL.values()))
    import pickle;pickle.dump({n:(np.array(g.to_mesh64().vert_properties)[:,:3],np.array(g.to_mesh64().tri_verts)) for n,g in SOL.items()},open(OUT+'/w/mine_a.pkl','wb'))
