"""Writes body/anchors.json (joints of the car structure) and merges it into spec/anchors.json.  python3 body/joints_make.py"""
import json,os,sys,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/model')
from body_if import *
B=R+'/body/anchors_before.json'
if not os.path.exists(B):shutil.copy(R+'/spec/anchors.json',B)
J=json.load(open(B));old=json.loads(json.dumps(J));N={};drop=[]
def absat(i):
    j=J[i];p=np.array(j['at'],float);return p+absat(j['on']) if j.get('on') else p
def move(i,**k):
    j=dict(J[i]);j.update(k);N[i if 'id' not in k else k['id']]=j;j.pop('id',None)
    if k.get('id',i)!=i:drop.append(i)
r=lambda v:[round(float(x),4) for x in v]
def new(i,a,b,t,at,d,size,by,**k):N[i]=dict(a=a,b=b,type=t,on='',at=r(at),dir=r(d),size=size,src=k.pop('src','estimate'),by=by,**({'open':False} if t in('face','weld') else {}),**k)
# which new part each old joint on "body" sits on now
OWNER={'air_box':'inner_fender_left','air_pipe_3.3':'inner_fender_left','air_pipe_4':'inner_fender_left','duct_bracket':'inner_fender_left','power_steering_reservoir':'inner_fender_left','front_harness_left':'inner_fender_left','front_harness_left_fittings':'inner_fender_left','fresh_air_duct':'inner_fender_left','xenon_ballast':'inner_fender_left','hood_release_cable.1':'inner_fender_left','hood_release_cable_fittings.1':'inner_fender_left','brake_pipe_front_left_fittings.1':'inner_fender_left',
 'coolant_reservoir.1':'inner_fender_right','coolant_reservoir.2':'inner_fender_right','valve_bracket':'inner_fender_right','brake_pipe_front_right':'inner_fender_right','brake_pipe_front_right_fittings':'inner_fender_right',
 'air_pipe_5':'frame_rail_right','front_bracket':'frame_rail_right','pulsation_damper':'frame_rail_right','purge_canister':'frame_rail_right',
 'strut_bar.1':'strut_bracket_right','oil_separator':'strut_bracket_right','strut_bar.2':'strut_bracket_left',
 **{k:'radiator_support' for k in('ac_condenser.1','ac_condenser.2','air_pipe_3.1','air_pipe_3.2','charge_air_cooler.1','charge_air_cooler.2','headlamp_relay_harness_fittings.1','headlamp_relay_harness_fittings.2','headlamps.1','headlamps.2','radiator_mounts.1','radiator_mounts.2')}}
for k,a in OWNER.items():move('body.'+k,a=a)            # the id stays, so nobody else's work breaks
for k,z in(('front_bracket',RAIL[0][3]),('pulsation_damper',RAIL[0][3]),('purge_canister',RAIL[0][3])):          # they stand on the rail, whose top is at the height of the bay floor. The parts themselves stay where they are, only their feet get shorter
    k='body.'+k;d=z-N[k]['at'][2];N[k]['at'][2]=z
    for c,j in J.items():
        if j.get('on')==k:j=dict(j);j['at']=r(np.array(j['at'])-(0,0,d));N[c]=j
for k in range(1,7):drop.append(f'body.subframe.{k}')
for s,i in((-1,1),(1,2)):
    S=SIDE[s];c=CM;m='engine_mount_'+S;rl='frame_rail_'+S;fe='inner_fender_'+S;tw='strut_tower_'+S;br='strut_bracket_'+S
    move(f'engine_block.engine_mounts.{i}',b=m,by=['engine_mount_bolts'])
    new(f'subframe.engine_mounts.{i}','subframe',m,'rest',(s*c['mount'][0],*c['mount'][1:]),(0,0,1),6.7,['engine_mount_nuts'],src='manual 4536')
    new(f'engine_mount_nuts.{S}',m,'engine_mount_nuts','thread',(s*c['mount'][0],c['mount'][1],c['mount'][2]-.35),(0,0,-1),1.2,'itself',src='manual 4536')
    ym=sum(c['studs_y'])/2
    new(f'{rl}.subframe.tower',rl,'subframe','face',(s*c['studs_x'],ym,c['tower_z']),(0,0,-1),[6.4,15.0],['crossmember_nuts'],bolts=[r((0,y-ym,0)) for y in c['studs_y']],bolt=1.2,src='manual 4536')
    for q,y in enumerate(c['studs_y'],1):new(f'{rl}.crossmember_nuts.{q}',rl,'crossmember_nuts','thread',(s*c['studs_x'],y,c['tower_z']-.35),(0,0,-1),1.2,'itself',src='manual 4536')
    new(f'{rl}.subframe.arm',rl,'subframe','face',(s*c['arm'][0],*c['arm'][1:]),(0,0,-1),[7.0,7.0],['crossmember_bolts'],bolts=[[0,0,0]],bolt=1.2,src='manual 4536')
    x,ys,z=c['tongue'];yt=sum(ys)/2
    new(f'{rl}.subframe.tongue',rl,'subframe','face',(s*x,yt,z),(0,0,-1),[4.6,10.5],['crossmember_bolts'],bolts=[r((0,y-yt,0)) for y in ys],bolt=1.2,src='manual 4536')
    new(f'subframe.front_crossbar.{S}','subframe','front_crossbar','face',(s*x,yt,z-.4),(0,0,-1),[4.6,10.5],['crossmember_bolts'],bolts=[r((0,y-yt,0)) for y in ys],bolt=1.2,src='manual 4536')
    new(f'{rl}.crossmember_bolts.1',rl,'crossmember_bolts','thread',(s*c['arm'][0],c['arm'][1],c['arm'][2]-.4),(0,0,-1),1.2,'itself',src='manual 4536')
    for q,y in enumerate(ys,2):new(f'{rl}.crossmember_bolts.{q}',rl,'crossmember_bolts','thread',(s*x,y,z-.7),(0,0,-1),1.2,'itself',src='manual 4536')
    # welded seams of the shell: one representative place each, on the shared outline
    new(f'body.{rl}','body',rl,'weld',(s*38,55.4,-50.5),(0,-1,0),[14,5],'weld')
    new(f'{rl}.{fe}',rl,fe,'weld',(s*46.4,5,-30),(s,0,0),[30,3],'weld')
    new(f'body.{fe}','body',fe,'weld',(s*(ledge(s,55.4)[0]-3),55.4,-30),(0,-1,0),[2,6],'weld')
    new(f'{fe}.{tw}',fe,tw,'weld',(s*TOWER['x'],TOWER['y']-TOWER['r_foot']-1,SHELF),(0,0,1),[4,1.2],'weld')
    new(f'radiator_support.{rl}','radiator_support',rl,'weld',(s*42.5,-30,-27.5),(0,0,-1),[6,8],'weld')
    new(f'radiator_lower_support.{rl}','radiator_lower_support',rl,'weld',(s*43.0,-22.5,RAIL[0][4]),(0,0,1),[5,2.5],'weld')
    new(f'radiator_support.{fe}','radiator_support',fe,'weld',(s*63.0,-14,-13.4),(0,1,0),[4,1.6],'weld')
    new(f'{tw}.{br}',tw,br,'face',(s*TOWER['x'],TOWER['y'],TOWER['top']),(0,0,1),[11,11],['strut_nuts'],bolts=[r((s*a,b,0)) for a,b in STRUT_STUDS],bolt=1.0,src='manual 5079')
    for q,(a,b) in enumerate(STRUT_STUDS,1):new(f'{tw}.strut_nuts.{S}.{q}',br,'strut_nuts','thread',(s*(TOWER['x']+a),TOWER['y']+b,TOWER['top']+.35),(0,0,1),1.0,'itself',src='manual 5079')
    new(f'{tw}.strut_top_{S}',tw,'strut_top_'+S,'bore',(s*TOWER['x'],TOWER['y'],TOWER['top']),(0,0,1),5.2,['strut_nuts'])
    gx=c['rack_x'][0 if s<0 else 1]
# steering gear: on the brackets at the front of the beam
for q,(x,y,z,d) in enumerate([(12.722,21.1,-44.25,1),(12.722,24.0,-44.25,1),(12.722,23.95,-41.45,1),(-10.702,21.1,-44.25,-1),(-10.702,24.0,-44.25,-1)],1):new(f'engine_block.engine_mount_bolts.{q}','engine_block','engine_mount_bolts','thread',(x,y,z),(d,0,0),1.0,'itself')
c=CM;g={1:c['rack_x'][1],2:c['rack_x'][0]};shift=np.array([0,c['rack_y']-13.6,c['rack_z']+58.6]);oldg=absat('subframe.steering_gear.2')
for i,x in g.items():new(f'subframe.steering_gear.{i}','subframe','steering_gear','rest',(x,c['rack_y'],c['rack_z']-2.6),(0,0,1),[4.2,4.2],['steering_gear_clamps','steering_gear_bolts'],src='manual 5101')
g2=np.array(N['subframe.steering_gear.2']['at'])
for k in('ps_pressure_hose','ps_pressure_hose_fittings','ps_return_hose_fittings'):move('steering_gear.'+k,at=r(np.array(J['steering_gear.'+k]['at'])+oldg+shift-g2))
for i in(1,2,3):
    k=f'subframe.ps_cooler_pipe_fittings.{i}';p=absat(k);move(k,a='radiator_lower_support',at=r(p),on='')
new('steering_gear.steering_gear_clamps.1','steering_gear','steering_gear_clamps','rest',(g[1],c['rack_y'],c['rack_z']+2.6),(0,0,1),[4.0,4.0],['steering_gear_bolts'],src='manual 5101')
new('steering_gear.steering_gear_clamps.2','steering_gear','steering_gear_clamps','rest',(g[2],c['rack_y'],c['rack_z']+2.6),(0,0,1),[4.0,4.0],['steering_gear_bolts'],src='manual 5101')
q=0
for x in g.values():
    for y in(-4.1,4.1):q+=1;new(f'subframe.steering_gear_bolts.{q}','subframe','steering_gear_bolts','thread',(x,c['rack_y']+y,c['rack_z']-2.0+.35),(0,0,1),1.0,'itself')
K={k:j for k,j in J.items() if k not in drop};K.update(N)
for k,j in K.items():
    if j.get('on') and j['on'] in drop:raise SystemExit(f'{k} is measured from {j["on"]}, which is gone')
    if j.get('on') and j['on'] in N and k not in N:print('follows its base:',k,'<-',j['on'])
json.dump(K,open(R+'/spec/anchors.json','w'),indent=0);json.dump(N,open(R+'/body/anchors.json','w'),indent=1);json.dump(sorted(set(drop)),open(R+'/body/removed_joints.json','w'),indent=1)
print(len(J),'->',len(K),'joints;',len(N),'new or changed,',len(set(drop)),'removed or renamed')
