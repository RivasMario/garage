"""Bay (f1, final neighbours): places and ways of every starting, charging and light wire in front of the firewall -> lines.json. Run: python3 nbs.py; python3 x_bay_routes.py; python3 mesh.py lines.json x_bay_wires.blend anchors.json
Move something = change one line of NODE. cm, car axes."""
import sys,json,pickle,bpy,numpy as np
sys.path.insert(0,'/root/pl/z4/f1');import solve as S
P_='/root/pl/z4/';W={**json.load(open(P_+'power.json')),**json.load(open(P_+'lights.json'))};X=json.load(open(P_+'cross.json'));CAV={}
for d in'ab':CAV.update({k:v for k,v in json.load(open(P_+f'f1/w/cav_{d}.json')).items() if isinstance(v,dict)})
# ================================================================ PLACES
NODE=dict(
 # passenger's trunk of the front harness, from the grommet to the lamps
 PG=(-62,50,-18),P1=(-61.9,45,-17.9),P2=(-60.6,38,-18.2),P3=(-60.1,31.5,-15.35),P4=(-61.4,25,-13.1),P5=(-62.4,17.5,-12.9),P6=(-62.7,9,-13.8),P6b=(-62.75,2,-16.7),P7=(-62.1,-3.5,-18.9),P8=(-60,-8,-20),P9=(-56.4,-13,-21.5),   # over the wheel house (its top z -14.1 at y 17.6)
 R2=(-53.6,-16.8,-22.4),R3=(-52.4,-21,-23.4),R4=(-49.3,-27.4,-25),RG=(-50.9,-22.2,-23.2),LG=(50.9,-22.2,-23.2),R4b=(-47.2,-30.7,-23.2),R5=(-44.9,-32,-22.5),
 # connector X-08 and the relays
 XF1=(-63,27.6,-12.4),XF2=(-61.6,24.3,-11.4),XF3=(-59.9,27,-11.8),XF4=(-59.9,31.6,-13.2),RL1=(-52,31,-11.7),RL2=(-56.4,31.3,-14),
 # plugs, passenger's side
 lr1=(-49.1,-21.1,-10.9),lr2=(-50,-18.8,-13.8),lr3=(-51,-18.6,-18.6),tr=(-41.9,-32.3,-19.6),mr1=(-58.5,-27.8,-31.2),mr2=(-55,-22.8,-26.6),
 # driver's trunk
 DG=(65.6,50,-7.6),D1=(65.4,44,-9),D2=(64.8,36,-8.8),D3=(64.9,27,-5.2),D4=(64.8,18.5,-5.6),D5=(65,12.2,-9.6),DV=(63.2,9.2,-12.2),DW=(60.3,8.8,-12.7),D6=(59.9,5,-13.8),D7=(59.4,1,-16.6),D8=(59.4,-6,-16.3),D9=(58.9,-13.7,-15.6),
 L2=(58.3,-19,-18.8),L3=(54.4,-22.5,-23.2),L4=(49.2,-27.7,-24.9),L4b=(47.3,-30.8,-23.4),L5=(44.9,-32,-22.6),
 ll1=(49.8,-22.3,-10.9),ll2=(52.7,-21.3,-13.6),ll3=(54.8,-20.2,-17.8),tl=(41.9,-32.3,-19.6),ml1=(58.7,-27.8,-31.2),ml2=(55.6,-24.2,-27.5),
 # engine harness: fuse box, X-08, across below the ABS unit, starter, alternator
 FC0=(-57.5,35.8,-11.6),FC1=(-56.6,39.5,-14.6),FC2=(-55.9,43.4,-16.4),FL0=(-59.9,37.6,-10),FL2=(-61.4,44.6,-13.2),FL1=(-60.1,41.4,-11.9),EX1=(-60.9,45.6,-13.9),EX2=(-57.9,47.4,-15.9),   # the three supply wires of the finished harness go down between FC (two thick cables) and FL (three feeds); EX goes over them
 E0=(-62.2,43.4,-13.4),E1=(-55.5,47,-17.6),E2=(-47,49.7,-19.8),E2b=(-39,49.6,-20.4),E3=(-33,46.6,-21.2),E4=(-27.8,42.2,-22.2),S2=(-23.6,37.6,-24.2),S1=(-23,29.5,-26.3),C1=(-23,21,-26.6),C2=(-27,15.2,-28.2),C3=(-22.2,14.6,-31.6),
 K1=(-19.6,31,-24),K1b=(-20.6,31.2,-24.9),K2b=(-22.1,36,-26.1),K2=(-21.4,35.2,-23.7),B1=(-22,40.4,-25.6),B2=(-23.8,46.2,-30.6),B3=(-25.8,52,-38),B4=(-25,56,-44.8),st1=(-18.6,23.4,-27),st2=(-14.6,22.8,-29.4),
)
HAND={'pwr_cable_battery':((-23.6,60,-51.2),(0,-.62,.78)),'lamp_reverse_feed_e':((-23.,60,-50.25),(0,-.62,.78))}          # the back router goes on from here; direction = back into the bay
FBX=(-58.25,35.75,-7.1)                        # middle of the round wire outlet under the fuse box (4.5 x 3.9)
FBC={'pwr_cable_fuse:B':(.85,-.95),'pwr_charge:W':(-.45,-1.1),'lamp_head_feed_e:R/B':(-1.55,.3),'lamp_tns_feed_e:LG/R':(-1.65,-.2),'lamp_stop_feed_e:W/G':(-1.35,-.65)}         # the three supply wires of the finished harness sit in a row at x -58.55, -58, -57.45, y 36
CAV['fuse_box']={'out':[0,0,-1],'cavities':{k.split(':')[1]+'@'+k.split(':')[0]:[FBX[0]+x,FBX[1]+y,FBX[2]] for k,(x,y) in FBC.items()}}
# ================================================================ strands
G=lambda g,n:('at','grommet:'+g,(X[g]['at'][n][0],54.,X[g]['at'][n][1]),(0,-1,0))
STR=[]
def s(w,c,a,b,way,**k):STR.append(dict(w=w,c=c,od=W[w]['od'],a=a,b=b,way=way,**k))
sp=lambda w,i,near,d:('splice',(w,i),NODE[near] if isinstance(near,str) else near,d)
gp=dict(exa=4.2);TP='PG P1 P2 P3 ';TF=TP+'P4 P5 P6 P6b P7 P8 P9 R2 R3 ';XF='PG P1 P2 XF4 XF3 XF2 XF1';RL='PG P1 P2 P3 RL2 RL1'
# --- power
s('pwr_cable_battery','B',('at','handover:sill',*HAND['pwr_cable_battery']),'pwr_starter_boot:B@pwr_cable_battery','B4 B3 B2 B1 K2b K1b',exa=2,exb=1.8,kb=.25,sig=5)
s('pwr_cable_fuse','B','fuse_box:B@pwr_cable_fuse','pwr_starter_boot:B@pwr_cable_fuse','FC0 FC1 FC2 E1 E2 E2b E3 E4 S2 K2 K1',exa=2.2,ka=.35,exb=1.8,kb=.25,sig=5)
s('pwr_charge','W','fuse_box:W@pwr_charge','pwr_alt_ring:W','FC0 FC1 FC2 E1 E2 E2b E3 E4 S2 S1 C1 C2',exa=2.2,ka=.35,exb=1.4,kb=.25,sig=5.5)
for c in('GY','GY/R'):s('pwr_alt_control_e',c,'pwr_x08_e:'+c,'pwr_alt_plug:'+c,'E0 EX1 EX2 E1 E2 E2b E3 E4 S2 S1 C1 C3',exb=.6,sig=1.6)
for c in('GY','GY/R'):s('pwr_alt_control_f',c,G('passenger','pwr_alt_control_f@'+c),'pwr_x08_f:'+c,XF,exb=1.1,sig=2.1,**gp)
s('pwr_start_f','B/R',G('passenger','pwr_start_f'),'pwr_x08_f:B/R',XF,exb=1.1,sig=2.1,**gp)
s('pwr_start_e','B/R','pwr_x08_e:B/R','pwr_starter_plug:B/R','E0 EX1 EX2 E1 E2 E2b E3 E4 S2 S1 st1 st2',exb=1.)
# --- lights, engine harness
s('lamp_head_feed_e','R/B','fuse_box:R/B@lamp_head_feed_e','pwr_x08_e:R/B','FL0 FL1 FL2',exb=3.6,kb=1.,sig=2.2)
s('lamp_tns_feed_e','LG/R','fuse_box:LG/R@lamp_tns_feed_e','pwr_x08_e:LG/R','FL0 FL1 FL2',exb=3.6,kb=1.,sig=2.2)
s('lamp_stop_feed_e','W/G','fuse_box:W/G@lamp_stop_feed_e','pwr_x08_e:W/G','FL0 FL1 FL2',exb=3.6,kb=1.,sig=2.2)
s('lamp_reverse_feed_e','B/Y','pwr_x08_e:B/Y',('at','handover:sill',*HAND['lamp_reverse_feed_e']),'E0 EX1 EX2 E1 E2 E2b E3 E4 B1 B2 B3 B4',exb=2)
# --- lights, front harness: X-08 and relays
s('lamp_stop_feed','W/G',G('passenger','lamp_stop_feed'),'pwr_x08_f:W/G',XF,exb=1.1,sig=2.1,**gp)
s('lamp_reverse_feed_f','B/Y',G('passenger','lamp_reverse_feed_f'),'pwr_x08_f:B/Y',XF,exb=1.1,sig=2.1,**gp)
s('lamp_head_feed','R/B','pwr_x08_f:R/B','lamp_head_relay_plug:R/B@A','XF1 RL2 RL1',exa=1.1,exb=2.,sig=2.2)
s('lamp_head_feed','R/B',sp('lamp_head_feed',0,(-51,30.8,-11.5),1),'lamp_head_relay_plug:R/B@C','',exb=.7,sig=1.3)
s('lamp_tns_feed','LG/R','pwr_x08_f:LG/R','lamp_tns_relay_plug:LG/R@A','XF1 RL2 RL1',exa=1.1,exb=2.,sig=2.2)
s('lamp_tns_feed','LG/R',sp('lamp_tns_feed',0,(-53.6,30.9,-11.8),1),'lamp_tns_relay_plug:LG/R@C','',exb=.7,sig=1.3)
s('lamp_fog_feed','LG/R',sp('lamp_tns_feed',0,(-60,30.2,-13.6),-1),G('passenger','lamp_fog_feed'),'XF1 XF2 XF3 XF4 P2 P1 PG',exb=4.2)
for w,c,r in(('lamp_head_switch','R/Y','head'),('lamp_head_power','B/L','head'),('lamp_tns_switch','LG','tns'),('lamp_tail_power','Y/G','tns')):s(w,c,G('passenger',w),f'lamp_{r}_relay_plug:{c}',RL,exb=2.4,**gp)
# --- lamps
s('lamp_head_right','G',G('passenger','lamp_head_right'),'lamp_high_plug_r:G',TF,**gp)
s('lamp_head_right','G',sp('lamp_head_right',0,(-54.6,-15,-22),1),'lamp_low_plug_r:G','lr3 lr2 lr1')
s('lamp_high_return','W',G('passenger','lamp_high_return'),'lamp_high_plug_r:W',TF,**gp)
s('lamp_low_ground_right','B','lamp_low_plug_r:B','lamp_ground_right:B@lamp_low_ground_right','lr1 lr2 lr3 RG',exb=1.4)
s('lamp_park_right','R/B',G('passenger','lamp_park_right'),'lamp_turn_plug_r:R/B',TF+'R4 R4b R5 tr',**gp)
s('lamp_park_right','R/B',sp('lamp_park_right',0,(-53,-18.8,-22.8),1),'lamp_marker_plug_r:R/B','mr2 mr1')
s('lamp_turn_right','G/W',G('passenger','lamp_turn_right'),'lamp_turn_plug_r:G/W',TF+'R4 R4b R5 tr',**gp)
s('lamp_front_ground_right','B','lamp_turn_plug_r:B','lamp_ground_right:B@lamp_front_ground_right','tr R5 R4b R4 RG',exb=1.4)
s('lamp_front_ground_right','B',sp('lamp_front_ground_right',0,(-50,-25.8,-24.6),1),'lamp_marker_plug_r:B','R3 mr2 mr1')
s('lamp_fog_right','G/Y',G('passenger','lamp_fog_right'),'lamp_fog_plug_r:G/Y',TF+'R4',exb=1.2,**gp)
s('lamp_fog_ground_right','B','lamp_fog_plug_r:B','lamp_ground_right:B@lamp_fog_ground_right','R4 RG',exa=1.5,exb=1.4)
s('lamp_ground_link','B',sp('lamp_fog_ground_right',0,(-49.8,-26.4,-24.7),1),G('passenger','lamp_ground_link'),'R3 R2 P9 P8 P7 P6b P6 P5 P4 P3 P2 P1 PG',exb=4.2)
TD='DG D1 D2 D3 D4 D5 DV DW D6 D7 D8 D9 L2 '
s('lamp_head_left','R/Y',G('driver','lamp_head_left'),'lamp_high_plug:R/Y',TD,exb=1.2,**gp)
s('lamp_head_left','R/Y',sp('lamp_head_left',0,(58.8,-15.5,-16.6),1),'lamp_low_plug:R/Y','ll3 ll2 ll1')
s('lamp_high_return','W',G('driver','lamp_high_return'),'lamp_high_plug:W',TD,exb=1.2,**gp)
s('lamp_low_ground','B','lamp_low_plug:B','lamp_ground_left:B@lamp_low_ground','ll1 ll2 ll3 L3 LG',exb=1.4)
s('lamp_park_left','R/B',G('driver','lamp_park_left'),'lamp_turn_plug:R/B',TD+'L3 L4 L4b L5 tl',**gp)
s('lamp_park_left','R/B',sp('lamp_park_left',0,(57,-19.8,-20),1),'lamp_marker_plug:R/B','ml2 ml1')
s('lamp_turn_left','G/B',G('driver','lamp_turn_left'),'lamp_turn_plug:G/B',TD+'L3 L4 L4b L5 tl',**gp)
s('lamp_front_ground_left','B','lamp_turn_plug:B','lamp_ground_left:B@lamp_front_ground_left','tl L5 L4b L4 LG',exb=1.4)
s('lamp_front_ground_left','B',sp('lamp_front_ground_left',0,(50,-26,-24.6),1),'lamp_marker_plug:B','L3 ml2 ml1')
s('lamp_fog_left','G/Y',G('driver','lamp_fog_left'),'lamp_fog_plug:G/Y',TD+'L3 L4',exb=1.2,**gp)
s('lamp_fog_ground_left','B','lamp_fog_plug:B','lamp_ground_left:B@lamp_fog_ground_left','L4 LG',exa=1.5,exb=1.4)
s('lamp_ground_link','B','lamp_ground_left:B@lamp_ground_link',G('driver','lamp_ground_link'),'LG L3 L2 D9 D8 D7 D6 DW DV D5 D4 D3 D2 D1 DG',exa=1.4,exb=4.2)
IDX={}
def ids():
    c={};o=[]
    for q in STR:i=c.get(q['w'],0);c[q['w']]=i+1;o.append((q['w'],i))
    return o
FIX={}
for g,e in(('passenger',('P1','PG')),('driver',('D1','DG'))):
    m=X[g]['middle'];FIX[e]={}
    for q,i in zip(STR,ids()):
        for E in(q['a'],q['b']):
            if E[0]=='at' and E[1]=='grommet:'+g:FIX[e][i]=(E[2][0]-m[0],0,E[2][2]-m[2])
GHOST=[]
NB={k:v for k,v in pickle.load(open(P_+'f1/w/nb.pkl','rb')).items() if not k.startswith(('abs_harness','xenon_igniter_lead','xenon_bracket','xenon_ballast_lead','wire_firewall','fan_harness','pedal_harness','fuse_box_bracket','P_x','vtcs_switch_hose','boost_sensor_solenoid_hose'))}
def cfg():return dict(STR=STR,NODE=NODE,CAV=CAV,NB=NB,ROOT=[('PG','P1'),('DG','D1'),('E1','E2')],FIX=FIX,GHOST=GHOST,SIG=1.5,HOLES=[((-62,52,-18),2.4),((65.6,52,-7.6),2.4),((61.3,9,-12.5),1.9),((-15,27.5,-31),4.6),((-20.4,8.8,-31.4),1.6)])
# ================================================================ covers and clips
q=lambda w,i,a,b,st='tape',**k:dict(guide=[w,i],**{'from':list(NODE[a]) if isinstance(a,str) else a,'to':list(NODE[b]) if isinstance(b,str) else b},style=st,**k)
FR,FL='lamp_fog_right','lamp_fog_left'
LOOMS={
 'lamp_loom_front_right':[q(FR,0,4.6,7.9,pad=.03),q(FR,0,7.0,(-60.6,37,-18),'tube'),q(FR,0,(-60.6,37.6,-18.1),(-61.8,21.6,-13)),q(FR,0,(-61.7,22.2,-13.1),'P9','tube'),q(FR,0,(-56.8,-12.4,-21.4),-3.4),
  q('pwr_start_f',0,(-60.4,35.8,-16.8),(-62.9,28.6,-12.4),tuck=[1,0],pad=.13),q('lamp_head_power',0,(-60.4,31.4,-15.7),(-51,31,-10.8),tuck=[1,0]),q('lamp_head_feed',0,(-61.4,29.9,-13.6),(-56.6,31.2,-14),tuck=[0,1],pad=.06),
  q('lamp_turn_right',0,(-49,-26.6,-24.8),(-41.8,-32.6,-19),tuck=[1,0]),q('lamp_head_right',1,(-52.4,-17,-20.8),(-48.8,-22,-11.4),tuck=[1,0]),q('lamp_park_right',1,(-53.2,-21,-24),-2.8,tuck=[1,0])],
 'lamp_loom_front_left':[q(FL,0,3.0,7.6),q(FL,0,7.0,'D9','tube'),q(FL,0,(60.1,-12.7,-16.6),-3.4),
  q('lamp_turn_left',0,(49.6,-27.2,-24.8),(41.8,-32.6,-19),tuck=[1,0]),q('lamp_head_left',1,(58,-18.4,-18.4),(49,-22.9,-11.4),tuck=[1,0]),q('lamp_park_left',1,(56.7,-21.6,-23.2),-2.8,tuck=[1,0])],
 'pwr_loom_engine':[q('pwr_cable_fuse',0,3.6,'E1',link=.5),q('lamp_stop_feed_e',0,4.4,(-62.2,43.2,-13.2),tuck=[1,0]),q('pwr_start_e',0,(-62.2,43.4,-13.6),(-54.6,47.2,-17.8),tuck=[0,1]),q('pwr_charge',0,(-56,46.4,-17.2),(-24.6,39.6,-23.8),'tube',link=.45),
  q('pwr_charge',0,(-28.2,42.6,-22.2),-3.4,only=['pwr_charge','pwr_alt_control_e','pwr_start_e'],link=1.1),q('pwr_start_e',0,(-22.4,28.8,-26.3),-2.6,tuck=[1,0]),q('pwr_alt_control_e',0,(-23.1,21,-26.8),-1.6,tuck=[1,0]),q('lamp_reverse_feed_e',0,(-29.5,43.6,-22),(-23.2,44.4,-28.6),tuck=[1,1],link=.1)],
 'pwr_loom_battery':[q('pwr_cable_battery',0,0.,'B1','tube',link=.35)]}
FEET=json.load(open(P_+'f1/feet.json'))
def c(l,i,at,foot,n,b):
    for a,m,q in FEET:                                    # a hole already asked for stays where it is
        if q==b and S.np.linalg.norm(S.np.array(a)-foot)<.7:foot,n=a,m
    return dict(loom=[l,i],at=list(at),foot=[round(float(q),3) for q in foot],normal=list(n),body=b,hole=.62)
def ray(p,d,part,off=0):
    """first metal of the real part from p along d"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as V_
    if part not in TREE:v,t=NB_[part];TREE[part]=BVHTree.FromPolygons(S.np.asarray(v).tolist(),S.np.asarray(t).tolist())
    h=TREE[part].ray_cast(V_(p),V_(d),12);assert h[0] is not None,(part,p,d);return S.np.array(h[0])
def hit(q):
    try:return ray(q,(0,0,1),'intake_manifold')[2]-q[2]
    except AssertionError:return 0
TREE={};NB_=pickle.load(open(P_+'f1/w/nb.pkl','rb'))
def wall(l,i,y,s,out=0):
    """clip into the inner fender beside the loom at y; out: on the wheel side of it"""
    return ('wall',l,i,y,s,out)
FRL,FLL='lamp_loom_front_right','lamp_loom_front_left'
TN=(0,-.8562,-.5168)
CLIPS={'lamp_loom_clips':[wall(FRL,1,41,-1),wall(FRL,3,19,-1),wall(FRL,3,8,-1),wall(FRL,3,-5,-1),('rail',FRL,4,-28,-1),wall(FLL,1,39,1,1),wall(FLL,1,31,1,1),wall(FLL,1,19,1,1),wall(FLL,1,2,1),wall(FLL,1,-9,1),('rail',FLL,2,-28,1)],
 'pwr_loom_clips':[('fire','pwr_loom_engine',3,-49.5),('fire','pwr_loom_engine',3,-39.5),('mani','pwr_loom_engine',4,20.5),('toe','pwr_loom_battery',0,53.4),('toe','pwr_loom_battery',0,58.2)]}
def clips(P):
    """P: line points of the guide of every loom -> feet square to the metal"""
    out={}
    for n,L in CLIPS.items():
        out[n]=[]
        for t,l,i,v,*r in L:
            g=LOOMS[l][i]['guide'];p=P[(g[0],g[1])]
            if t in('wall','rail','toe','mani'):m=p[S.np.abs(p[:,1]-v).argmin()]
            else:m=p[S.np.abs(p[:,0]-v).argmin()]
            if t=='wall':s_,o=r;d=(s_*(-1 if o else 1),0,0);n_='inner_fender_'+('left' if s_>0 else 'right');out[n].append(c(l,i,m,ray(m,d,n_),[-q for q in d],n_))
            elif t=='rail':s_=r[0];n_='frame_rail_'+('left' if s_>0 else 'right');m2=S.np.array((m[0],m[1],m[2]-1.5));out[n].append(c(l,i,m,ray(m2,(-s_,0,0),n_),(s_,0,0),n_))
            elif t=='fire':out[n].append(c(l,i,m,ray(m,(0,1,0),'body'),(0,-1,0),'body'))
            elif t=='toe':out[n].append(c(l,i,m,ray(m,[-q for q in TN],'body'),TN,'body'))
            elif t=='mani':m=min((q for q in p if abs(q[1]-v)<9 and hit(q)),key=lambda q:hit(q));out[n].append(c(l,i,m,ray(m,(0,0,1),'intake_manifold'),(0,0,-1),'intake_manifold'))
    return out
def name_end(e,u,U):
    E=u[e]
    if E[0]=='splice':return 'splice:'+E[1][0]
    return E[1] if E[0]=='at' else E
if __name__=='__main__':
    U,O=S.solve(cfg(),IT=60 if 'fast' in sys.argv else 300);pickle.dump((U,O),open(P_+'f1/w/solved.pkl','wb'));wires={};free={};R3=lambda p:[[round(float(x),3) for x in q_] for q_ in p]
    for n,u in U.items():
        if n[0][0]=='~':free[n[0][1:]]={'od':2*u['r'],'pts':R3(u['Q'])};continue
        wires.setdefault(n[0],[]).append(dict(color=u['c'],od=u['od'],pts=R3(u['Q']),a=name_end('a',u,U),b=name_end('b',u,U)))
    json.dump(dict(wires=wires,looms=LOOMS,clips=clips({n:u['Q'] for n,u in U.items()}),kept_free=free),open(P_+'f1/lines.json','w'));print(len(wires),'wires',sum(map(len,wires.values())),'strands')
