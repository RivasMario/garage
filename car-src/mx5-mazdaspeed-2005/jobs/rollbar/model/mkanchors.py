"""Joints of the roll bar and of the parts cut or moved for it, from the numbers in place.py. python3 jobs/rollbar/model/mkanchors.py writes jobs/rollbar/anchors.json
Joints between two parts with a passenger twin are mirrored by the checks; those with the bar itself, which is one part, are written for both sides."""
import json,os,sys;HERE=os.path.dirname(os.path.abspath(__file__));SRC=HERE.rsplit('/jobs/',1)[0];sys.path.insert(0,HERE)
from place import *
A={};MAKER="manual, maker's install sheet";EST='estimate';CUT='estimate, cut to fit'
r=lambda v:[round(float(q),3)+0. for q in v]
ONE={'rollbar','rollbar_padding','rollbar_rear_mat','rollbar_tank_cover','rear_bulkhead','fuel_tank_cover'}
def J(i,a,b,t,at,d,size,src,by='itself',**k):
    A[i]=dict(a=a,b=b,type=t,at=r(at),dir=r(np.array(d,float)/np.linalg.norm(d)),size=size,src=src,by=by,**k)
    if a in ONE or b in ONE:                              # the bar and the rear panels have no twin: the other side is written out
        if abs(at[0])<1:return
        o=lambda n:n if n in ONE else n[:-5]+'_right' if n.endswith('_left') else n+'_r'
        q=dict(A[i],a=o(a),b=o(b),at=[-A[i]['at'][0],*A[i]['at'][1:]],dir=[-A[i]['dir'][0]+0.,*A[i]['dir'][1:]]);q['by']=[o(x) for x in by] if isinstance(by,list) else by
        if 'pads' in q:q['pads']=[[-x,y,z] for x,y,z in q['pads']]
        A[i+'_r']=q
QI='rear_quarter_inner_left';WH='rear_wheelhouse_left';N=SHELF[:3,2];UP=(0,0,1);FWD=(0,-1,0);IN=(-1,0,0)
f0=FRONT_HOLES[0];gz=UZ+PL
flat=dict(open=False)
J('rollbar.front_plate',QI,'rollbar','face',(60.8,FY+PL,-28.4),FWD,3,MAKER,['rollbar_front_bolts'],**flat)
J('rollbar.rear_plate',WH,'rollbar','face',shelf(48.8,226.8),N,2.5,MAKER,['rollbar_rear_bolts'],**flat)
J('rollbar.upper_plate','rollbar_tower_spacer','rollbar','face',(*TOWER_BOLT,UZ),UP,2.2,MAKER,['rollbar_tower_bolt'],**flat)
J('rollbar.reel_plate','belt_retractor','rollbar','face',(TX+PL,REEL_BOLT[1],REEL_BOLT[2]),IN,2,MAKER,['rollbar_reel_bolt'],**flat)
J('rollbar_tower_spacer.tower',QI,'rollbar_tower_spacer','face',(*TOWER_BOLT,TOWER_TOP),UP,2.2,MAKER,['rollbar_tower_bolt'],**flat)
J('rollbar_tower_bolt.tower',QI,'rollbar_tower_bolt','thread',(*TOWER_BOLT,TOWER_TOP),UP,1.1,MAKER)
J('rollbar_tower_bolt.plate','rollbar','rollbar_tower_bolt','face',(*TOWER_BOLT,gz),UP,2.9,MAKER,**flat)
J('rollbar_tower_bolt.spacer','rollbar_tower_spacer','rollbar_tower_bolt','bore',(*TOWER_BOLT,UZ-.5),UP,1.2,MAKER)
J('rollbar_tower_cap.bolt','rollbar_tower_bolt','rollbar_tower_cap','face',(*TOWER_BOLT,gz+.14),UP,2.9,MAKER,**flat)
J('rollbar_reel_bolt.pillar',QI,'rollbar_reel_bolt','thread',REEL_BOLT,IN,1.1,MAKER)
J('rollbar_reel_bolt.plate','rollbar','rollbar_reel_bolt','face',(TX,*REEL_BOLT[1:]),IN,2.4,MAKER,**flat)
J('rollbar_reel_bolt.reel','belt_retractor','rollbar_reel_bolt','bore',(TX+PL+.05,*REEL_BOLT[1:]),IN,1.2,MAKER)
J('rollbar_front_bolts.plate','rollbar','rollbar_front_bolts','face',(f0[0],FY,f0[1]),FWD,2,MAKER,**flat)
J('rollbar_front_bolts.panel',QI,'rollbar_front_bolts','thread',(f0[0],FY+PL,f0[1]),FWD,.95,MAKER)
J('rollbar_front_backup.panel',QI,'rollbar_front_backup','face',(60.8,BY,-28.4),(0,1,0),3,MAKER,['rollbar_front_bolts','rollbar_front_nuts'],**flat)
J('rollbar_front_bolts.backup','rollbar_front_backup','rollbar_front_bolts','bore',(f0[0],BY+BK/2,f0[1]),FWD,1,MAKER)
J('rollbar_front_nuts.backup','rollbar_front_backup','rollbar_front_nuts','face',(f0[0],BY+BK,f0[1]),(0,1,0),1.9,MAKER,**flat)
J('rollbar_front_nuts.bolts','rollbar_front_bolts','rollbar_front_nuts','thread',(f0[0],BY+BK+.3,f0[1]),(0,1,0),.95,MAKER)
q=REAR_HOLES[0]
J('rollbar_rear_bolts.plate','rollbar','rollbar_rear_bolts','face',shelf(*q,PL),N,2,MAKER,**flat)
J('rollbar_rear_bolts.panel',WH,'rollbar_rear_bolts','thread',shelf(*q),N,.95,MAKER)
J('rollbar_rear_backup.panel',WH,'rollbar_rear_backup','face',shelf(48.8,226.8,-SH),-N,2.5,MAKER,['rollbar_rear_bolts','rollbar_rear_nuts'],**flat)
J('rollbar_rear_bolts.backup','rollbar_rear_backup','rollbar_rear_bolts','bore',shelf(*q,-SH-BK/2),N,1,MAKER)
J('rollbar_rear_nuts.backup','rollbar_rear_backup','rollbar_rear_nuts','face',shelf(*q,-SH-BK),-N,1.9,MAKER,**flat)
J('rollbar_rear_nuts.bolts','rollbar_rear_bolts','rollbar_rear_nuts','thread',shelf(*q,-SH-BK-.3),-N,.95,MAKER)
J('rollbar_padding.tube','rollbar','rollbar_padding','face',(0,HOOP_Y,TOP+TUBE),UP,3,EST,note='a split foam sleeve: it grips the tube by itself',**flat)
# belt
g=(*GUIDE_BOLT,gz);LOOP=(GUIDE_BOLT[0],GUIDE_BOLT[1]-5.485,GUIDE_Z+2.22)
J('rollbar_guide_bolt.plate','rollbar','rollbar_guide_bolt','thread',(*GUIDE_BOLT,UZ+PL/2),UP,1.4,MAKER)
J('rollbar_belt_guide.plate','rollbar','rollbar_belt_guide','face',g,UP,2.6,MAKER,['rollbar_guide_bolt'],**flat)
J('rollbar_guide_bolt.guide','rollbar_belt_guide','rollbar_guide_bolt','face',(*GUIDE_BOLT,GUIDE_Z+.22),UP,2.2,MAKER,**flat)
J('rollbar_guide_cap.bolt','rollbar_guide_bolt','rollbar_guide_cap','face',(*GUIDE_BOLT,GUIDE_Z+.53),UP,2.9,MAKER,**flat)
S=json.load(open(SRC+'/jobs/interior/anchors.json'))
def like(i,new,a=None,b=None,**k):A[new]=dict(S[i],**({'a':a} if a else {}),**({'b':b} if b else {}),**k)
like('belt.lower','rollbar_belt_webbing.lower',b='rollbar_belt_webbing')
like('belt.webbing.reel','rollbar_belt_webbing.reel',b='rollbar_belt_webbing')
like('belt.webbing.guide','rollbar_belt_webbing.guide',a='rollbar_belt_guide',b='rollbar_belt_webbing',at=r(LOOP),src=EST)
T=json.load(open(HERE+'/tongue.json'))                    # where the belt hangs now, written by x_rollbar.py
A['rollbar_belt_tongue.belt']=dict(a='rollbar_belt_tongue',b='rollbar_belt_webbing',type='rest',at=T['at'],dir=T['dir'],size=4.8,src=EST,by='itself',pads=[[round(q-p,3) for q,p in zip(P,T['at'])] for P in T['pads']])
# side trim, slot frame, rear mat, tank cover
like('trim.quarter.clip_a1','rollbar_trim_front.clip_a1',b='rollbar_trim_front');like('trim.quarter.clip_a2','rollbar_trim_front.clip_a2',b='rollbar_trim_front');like('trim.quarter.pin_b1','rollbar_trim_front.pin_b1',b='rollbar_trim_front')
like('trim.quarter','rollbar_trim_front.wall',b='rollbar_trim_front');like('trim.quarter.pin_b2','rollbar_trim_rear.pin_b2',b='rollbar_trim_rear')
A['rollbar_trim_rear.screws']=dict(a=QI,b='rollbar_trim_rear',type='face',at=[55.55,210.5,.74],dir=[-1,0,0],size=2,src='manual 4683',by=['trim_quarter_bolt','trim_quarter_fastener'],open=False)
like('trim.quarter_cover','rollbar_trim_rear.cover',a='rollbar_trim_rear');like('belt.bezel','rollbar_belt_bezel.trim',a='rollbar_trim_rear',b='rollbar_belt_bezel')
like('trim.rear_mat','rollbar_rear_mat.riser',b='rollbar_rear_mat',by=['trim_rear_mat_fasteners'])
R=json.load(open(SRC+'/jobs/rear-body/anchors.json'))
for i in('fuel_tank_cover.lip','fuel_tank_cover_bolts.lip','rear_bulkhead_cover.seat'):
    if i in R:A[i.replace('fuel_tank_cover.','rollbar_tank_cover.') if i.startswith('fuel_tank_cover.') else 'rollbar_tank_cover.'+i.split('.')[0]]=dict(R[i],**{'b' if i=='fuel_tank_cover.lip' else 'a':'rollbar_tank_cover'}) if i!='fuel_tank_cover_bolts.lip' else dict(R['fuel_tank_cover_bolts.cover'],a='rollbar_tank_cover')
json.dump(A,open(SRC+'/jobs/rollbar/anchors.json','w'),indent=1);print(len(A),'joints')
