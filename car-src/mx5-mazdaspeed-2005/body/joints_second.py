"""Moves every joint of the car structure to its second place and adds the joints of the new mounts.  python3 body/joints_second.py   (from work/anchors_first.json, so it can run any number of times)
Places: the table of measured places (parts/scan_places.json), the shared outline (model/body_if.py), the joints of the outer panels, doors and suspension."""
import json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/model')
from body_if import *
import numpy as np
IN='/mnt/project-files/garage-app/incoming/';J=json.load(open(R+'/work/anchors_first.json'));F=json.loads(json.dumps(J));DONE=set()
def ab(i,K=None):
    K=K or J;p=np.array(K[i]['at'],float);return p+ab(K[i]['on'],K) if K[i].get('on') else p
rd=lambda v:[round(float(x),4) for x in v]
def put(i,p=None,**k):
    """joint i to the place p in car axes; everything measured from it follows"""
    if p is not None:
        o=J[i].get('on');J[i]['at']=rd(np.array(p,float)-(ab(o) if o else 0))
    J[i].update(k);DONE.add(i)
def by(i,d,**k):put(i,ab(i)+np.array(d,float),**k)
def new(i,a,b,t,at,d,size,by_,**k):J[i]=dict(a=a,b=b,type=t,on='',at=rd(at),dir=rd(np.array(d,float)/np.linalg.norm(d)),size=size,src=k.pop('src','estimate'),by=by_,**({'open':False} if t in('face','weld') else {}),**k);DONE.add(i)
W=(0,-1,0);SL=(0,-.8562,-.5168);Z=SHELF
# ---- under the car: one shift
for i,j in F.items():
    if j.get('on'):continue
    s=(j['a'],j['b'])
    if ('subframe' in s or 'front_crossbar' in s or 'steering_gear' in s or i.startswith(('frame_rail_left.crossmember','frame_rail_right.crossmember'))) and 'engine_mount_left' not in s and 'engine_mount_right' not in s:by(i,(0,-3.8,0))
# ---- firewall. Joints on the wall: y 52.0; what sat on the old top shelf is on the wall now, facing forward; below z -34.7 on the slope of the toe board
def wall(i,dx=0,dz=0,z=None,off=0,**k):
    p=ab(i,F);x=p[0]+dx;z=p[2]+dz if z is None else z
    if z<WALL_LOW+.5:put(i,np.array([x,FIRE_F+(WALL_LOW-z)/1.6557,z])+np.array(SL)*off,**(k|{'dir':rd(SL)}))
    else:put(i,(x,FIRE_F-off,z),**({'dir':list(W)}|k))
for i in F:
    if F[i]['a']=='body' and not F[i].get('on') and i!='block' and F[i]['type']!='weld' and F[i]['dir'][1]<-.5 and 50<ab(i,F)[1]<58:wall(i,off=round(55.4-ab(i,F)[1],3) if abs(55.4-ab(i,F)[1])<1 else 0,dir=F[i]['dir'] if ab(i,F)[2]>WALL_LOW+.5 else rd(SL))
for i,z in(('body.brake_pipe_front_left_fittings.2',-1.5),('body.brake_pipe_primary_fittings.2',-4.2),('body.brake_pipe_primary_fittings.1',.8),('body.brake_vacuum_pipe_fittings.2',-1.5),('body.brake_vacuum_pipe_fittings.3',-5.0)):wall(i,z=z)
for i in F:
    if i.startswith('body.abs_unit_body_bracket') and not F[i].get('on'):wall(i,4.4,6.0)
    if i.startswith('body.fuse_box_bracket') and not F[i].get('on'):wall(i,7.3,7.9)
    if i.startswith('body.brake_pipe_joint') and not F[i].get('on'):put(i,(ab(i,F)[0]-7.4,FIRE_F,ab(i,F)[2]-3.3))
    if i.startswith('body.washer_tank') and not F[i].get('on'):wall(i,-3.9,6.8)
wall('body.washer_hose',-11.3,5.1,off=.1);wall('body.washer_hose_fittings',-11.3,5.1);wall('body.clutch_pipe_fittings',-.9,1.1)
b=BOOSTER;
put('body.brake_booster',(b['x'],b['y'],b['z']))
# studs of the booster and the pedal bracket come through the wall: same places as the neighbour's brackets
FIRE_CLUTCH_Z=-12.2
STUDS={f'body.brake_booster_studs.{q}':f'footwell.brake_bracket.{q}' for q in(1,2,3,4)}|{f'body.pedal_bracket_studs.{q}':f'pedal.bracket_stud.{q}' for q in(1,2)}
for i in F:
    if i.startswith('body.clutch_master_cylinder'):p=ab(i,F);c=ab('body.clutch_master_cylinder',F);put(i,(57.4+p[0]-c[0],FIRE_F-(c[1]-p[1]),-12.2+p[2]-c[2]))
# ---- inner fender, driver's side
def L(s,y):return ledge(s,y)[1]
put('body.air_box',(STEP+.05,8.8,-22.1));put('body.air_box_bolt',(STEP+.05,8.8,-22.1));put('body.air_box.front',(45.6,-7.7,STEP_TOP));put('body.air_box_nut',(45.6,-7.7,STEP_TOP))
put('body.power_steering_reservoir',(STEP+.05,-10.9,-22.3));put('body.power_steering_reservoir_bolts.1',(STEP+.05,-15.7,-22.3));put('body.power_steering_reservoir_bolts.2',(STEP+.05,-6.1,-22.3))
put('body.duct_bracket',(STEP_OUT,-6.6,-21.6));put('duct_bracket.bolts.1',(STEP_OUT,-7.8,-21.6));put('duct_bracket.bolts.2',(STEP_OUT,-5.4,-21.6))
put('body.air_pipe_3.3',(58.4,-6.3,Z));put('body.air_pipe_4',(51.4,-20.6,-27.6))
for i in('body.fresh_air_duct','body.fresh_air_duct_bolt'):put(i,(62.5,5.0,L(1,5)))

put('body.hood_release_cable.1',(64.2,33.4,L(1,33.4)));put('body.hood_release_cable_fittings.1',(64.2,33.7,L(1,33.4)-.2))
put('body.hood_release_cable.2',(66.0,58.7,.6),a='cowl');put('body.hood_release_cable_fittings.2',(66.0,58.8,.6),a='cowl')
put('body.brake_pipe_front_left_fittings.1',(55.3,37.6,-17.7))
put('body.xenon_bracket.1',(62.5,24.5,-7.0),dir=[-1,0,0],size=[13.0,3.0]);put('body.xenon_bracket.2',(59.4,18.8,-7.6))
put('body.xenon_bracket_bolts.1',(62.5,19.8,-7.0),dir=[-1,0,0]);put('body.xenon_bracket_bolts.2',(62.5,29.2,-7.0),dir=[-1,0,0]);put('body.xenon_bracket_bolts.3',(59.4,18.8,-7.6))
# ---- inner fender, passenger's side
put('body.coolant_reservoir.1',(-57.6,2.8,Z));put('body.coolant_reservoir.2',(-54.0,7.2,Z))
for i in('body.coolant_reservoir.3','body.coolant_reservoir_bolts.1'):put(i,(-64.0,12.7,-4.2),dir=[1,0,0])
put('body.valve_bracket',(-56.8,11.0,Z));put('body.valve_bracket_bolts.1',(-58.2,11.0,Z));put('body.valve_bracket_bolts.2',(-55.4,11.0,Z))
put('body.brake_pipe_front_right',(-56.0,31.4,-25.2));put('body.brake_pipe_front_right_fittings',(-56.0,31.3,-25.6))
# ---- rail tops
put('body.coolant_reservoir_bracket',(-45.0,-2.4,Z));put('body.front_bracket',(-39.3,-7.5,Z));put('front_bracket.bolts.1',(-40.1,-7.5,Z));put('body.pulsation_damper',(-39.4,15.5,Z))
put('body.purge_canister',(-41.4,5.8,Z));put('body.purge_canister_rear',(-41.8,11.0,Z));put('body.purge_canister_bolts.1',(-42.9,11.1,Z));put('body.purge_canister_bolts.2',(-40.7,11.1,Z));put('body.air_pipe_5',(-41.0,-22.0,-37.0))
# ---- strut towers and brackets
for s in(1,-1):
    S=SIDE[s];B=BAR[s];put(f'body.strut_bar.{1 if s<0 else 2}',B,size=[3.4,8.6],bolts=[[round(x-B[0],3),round(y-B[1],3),0] for x,y in BAR_NUTS[s]],bolt=1.0)
    put(f'strut_tower_{S}.strut_bracket_{S}',(s*TOWER['x'],TOWER['y'],TOWER['top']))
    put(f'inner_fender_{S}.strut_tower_{S}',(s*(TOWER['x']+1),TOWER['y']-10.3,TOWER['foot']),size=[4,1.2])
    put(f'body.frame_rail_{S}',(s*37.9,59.4,-46.9),dir=rd(SL));put(f'body.inner_fender_{S}',(s*62.0,FIRE_F,-26.0));put(f'frame_rail_{S}.inner_fender_{S}',(s*46.4,-2,-27.0))
    put(f'radiator_support.frame_rail_{S}',(s*42.5,-30.0,Z));put(f'radiator_support.inner_fender_{S}',(s*61.5,-14.0,-5.5),size=[4,1.6])
# ---- upper radiator support
put('body.radiator_mounts.1',(29.2,-35.9,rad_top(-35.9)));put('body.radiator_mounts_nuts.1',(29.2,-35.9,rad_top(-35.9)));put('body.radiator_mounts.2',(-31.2,-36.1,rad_top(-36.1)));put('body.radiator_mounts_nuts.2',(-31.2,-36.1,rad_top(-36.1)))
put('body.air_pipe_3.1',(40.2,-32.1,-12.4));put('body.air_pipe_3.2',(41.5,-31.5,-12.4))
put('body.headlamp_relay_harness_fittings.1',(9.1,-39.0,rad_top(-39)));put('body.headlamp_relay_harness_fittings.2',(-10.5,-38.5,rad_top(-38.5)))
put('radiator_support.bolts.1',RAD_BOSS[2]);put('radiator_support.bolts.2',RAD_BOSS[0]);J.pop('radiator_support.bolts.3')     # the outer bosses carry the hood's rubber stops (photo 0223)
for i in[k for k in J if k in('body.headlamps.1','body.headlamps.2') or k.startswith('headlamps.bolts.') and k[-1] in'12' or k.startswith('headlamps.bolt_seat.') and k[-1] in'12']:J.pop(i)
for q,p in((3,(-30.6,-42.0,-15.2)),(4,(30.6,-42.0,-15.2)),(5,(-58.9,-18.4,-7.3)),(6,(58.9,-18.4,-7.3))):
    for i in(f'body.headlamps.{q}',f'headlamps.bolts.{q}'):put(i,p,dir=[0,0,1])
    J[f'body.headlamps.{q}']['size']=[3.0,2.4]
# ---- new mounts: outer panels (their joints, unchanged unless said here), doors, suspension, undertray, other systems
E=json.load(open(R+'/body/exterior_joints.json'))     # the outer panels' joints on the body, kept here since the exterior's own file leaves them out
BOLT={12.23:(63.55,12.3),39.93:(64.03,40.0)}      # fender bolts 2 and 3, second fender
E=E;OUT={}
def take(i,a=None,mirror=False,**k):
    j=json.loads(json.dumps(E[i]));j.setdefault('on','')
    if a:j['a']=a
    j.update(k);J[i]=j;DONE.add(i);OUT[i]=1
    if mirror:
        q=json.loads(json.dumps(j));q['at'][0]*=-1;q['dir'][0]*=-1;q['a']=q['a'].replace('_left','_right');q['b']+='_r';J[i+'.passenger']=q;DONE.add(i+'.passenger')
for i,j in E.items():
    if i.startswith(('beam','bumper.ear','bumper_ear')):take(i)
    elif i.startswith(('hood_hinges.','hood_hinge_bolts.foot','cowl_grille','wiper_arms','windshield_spacers')) and j['a']=='body':take(i,'cowl')
    elif i.startswith('windshield_frame.foot'):take(i,'cowl')
    elif i.startswith('hood_bumpers.rest'):take(i,at=list(RAD_BOSS[3 if j['at'][0]>0 else 1]))
    elif i.startswith('front_fender') and j['a'] in('body','radiator_support','inner_fender_left'):
        y,p=j['at'][1],list(j['at'])
        if j['a']=='inner_fender_left':
            q=min(BOLT.values(),key=lambda v:abs(v[1]-y));y,p=q[1],list(q)
            for s in(1,-1):
                x=s*abs(p[0]);k=i+('' if s>0 else '.passenger');J[k]=dict(json.loads(json.dumps(j)),a='inner_fender_'+SIDE[s],b=j['b']+('' if s>0 else '_r'),at=rd((x,y,ledge(s,y)[1])),dir=[0,0,1],on='');DONE.add(k)
        else:take(i,'cowl' if i in('front_fender.top.4','front_fender_bolts.4') else 'front_pillar_left' if j['a']=='body' else None,True)
    elif i in('side_step_clips.low1','side_step_fasteners.front'):take(i,'front_pillar_left',True)
D=json.load(open(IN+'power-windows/anchors.json'));D=D.get('joints',D)
for i,j in D.items():
    if 'door_pillar' in(j['a'],j['b']) and i.startswith('shell_'):
        for s in(1,-1):
            k=i+('' if s>0 else '_r');p=[s*j['at'][0],PILLAR_Y,j['at'][2]];q=[s*j['dir'][0],*j['dir'][1:]];a=j['a'];b=j['b']
            if a!='door_pillar':a,b=b,a
            J[k]=dict(a='front_pillar_'+SIDE[s],b=b+('' if s>0 else '_r'),type={'bolt':'thread','press':'plug'}.get(j['type'],j['type']),on='',at=rd(p),dir=rd(q),size=j['size'],src=j.get('src','estimate'),by=j.get('by') or(['door_hinge_bolts'+('' if s>0 else '_r')] if 'hinge' in b else ['door_check_bolts'+('' if s>0 else '_r')] if b=='door_check' else 'itself'),open=False);DONE.add(k)
U=json.load(open(IN+'undertray/anchors.json'));U=U.get('joints',U)
for i,j in U.items():
    if j['a'].startswith(('frame_rail','subframe')) and not i.startswith('frame_rail_left.subframe'):J[i]=dict(json.loads(json.dumps(j)),on='',at=rd(np.array(j['at'])-(0,3.8,0)));DONE.add(i)
c=CM
for s in(1,-1):
    S=SIDE[s];q='' if s>0 else '_r';rl='frame_rail_'+S;fe='inner_fender_'+S
    for n,(x,ys,z),w in(('lower',c['low'],3),('upper',c['up'],3)):
        for t,y in zip(('front','rear'),ys):new(f'front_{n}_arm.{t}{q}','subframe',f'front_{n}_arm{q}','pivot',(s*x,y,z),(0,1,0),w,[f'front_{n}_arm_bolt'+('s' if n=='lower' else '')+q],src='chassis')
    x,y,z,h=STAB_PAD;new(f'bars.front_bracket{q}',rl,f'front_stabilizer_bracket{q}','face',(s*x,y,z),(0,0,-1),[4,h+3],['front_stabilizer_bracket_bolts'+q],bolts=[[0,-h/2,0],[0,h/2,0]],bolt=.8,src='chassis')
    new(f'front_shock_mount.tower{q}',f'strut_tower_{S}',f'front_shock_mount{q}','face',(s*TOWER['x'],TOWER['y'],TOWER['top']-.3),(0,0,-1),11.0,['front_shock_top_nuts'+q],bolts=[rd((s*a,b,0)) for a,b in STRUT_STUDS],bolt=1.0,src='manual 5079')
    new(f'front_brake_hose{q}.body',fe,f'front_brake_hose{q}','plug',(s*55.6,35.6,-30.5),(0,0,-1),1.26,'itself',src='chassis');new(f'front_abs_sensor{q}.body',fe,f'front_abs_sensor{q}','plug',(s*52.7,32.4,-28.5),(s,0,0),.68,'itself',src='chassis')
    # seams with the new parts
    fp='front_pillar_'+S
    new(f'cowl.{fp}','cowl',fp,'weld',(s*70.0,66,-3.0),(0,0,-1),[6,8],'weld');new(f'body.{fp}','body',fp,'weld',(s*FLOOR_X,76,-52.0),(s,0,0),[8,4],'weld')
    new(f'inner_fender_{S}.cowl','cowl',fe,'weld',(s*(62.8 if s>0 else 63.8),FIRE_F,2.5),(0,-1,0),[4,1.5],'weld');new(f'{fp}.sill_{S}',fp,f'sill_{S}','weld',(s*70,SILL_Y,-47.6),(0,1,0),[12,10],'weld')
for s in(1,-1):new(f'frame_rail_{SIDE[s]}.strut_tower_{SIDE[s]}',f'frame_rail_{SIDE[s]}',f'strut_tower_{SIDE[s]}','weld',(s*44.4,TOWER['y']-8.2,SHELF),(0,0,1),[3,2],'weld')
C=json.load(open(IN+'chassis/anchors.json'));C=C.get('joints',C)
new('body.hood_release_cable.wall','body','hood_release_cable','bore',(66.0,FIRE_F,.6),(0,-1,0),1.7,'itself')
y=59.5;new('under_lines.clip.toe','body','under_line_clips','thread',(-23.5,y,toe(y)),SL,.6,'itself');new('under_lines.clip.floor','body','under_line_clips','thread',(-21.5,72.0,-55.0),(0,0,-1),.6,'itself')
put('body.abs_unit_body_bracket_bolts.1',(-49.4,FIRE_F,-14.0))
for k,j in json.load(open(IN+'clutch-pedal/second/wall_joints.json')).items():
    J[k]=json.loads(json.dumps(j));DONE.add(k)
for k,m in STUDS.items():
    p=J[m]['at'];put(k,(p[0],p[1]-2,p[2]))     # on the bay side of the sheet
for k in[f'footwell.harness.clip.{q}' for q in range(1,7)]+['footwell.harness.grommet_kick']:J.pop(k,None);DONE.discard(k)     # the harness became shorter
put('footwell.steering_boot',(34.4,54.0,-26.95));put('footwell.lock_module_boss',(49.9,58.9,-12.4));J.pop('footwell.steering_shaft_boot',None)
for q,(x,z) in enumerate(((66.5,-22.4),(66.5,-25.4),(53.0,-24.0)),1):new(f'body.pcm.{q}','body','pcm_bolts','thread',(x,54.0,z),(0,1,0),.6,'itself')
new('wire.ground_console.thread','body','wire_ground_console_bolt','thread',(-6.887,78.0,-38.792),(-.643,0,.766),.6,'itself')
for s in(1,-1):new(f'wire.door_plug_hole.{SIDE[s]}',f'front_pillar_{SIDE[s]}','wire_front_loom' if s>0 else 'wire_front_loom_r','bore',(s*KICK_X,66.3,-16.6),(-s,0,0),3.0,'itself')
for i,z in(('upper',-22.6),('lower',-29.8)):new(f'wire.fuse_block.clip.{i}','front_pillar_left','wire_fuse_block','plug',(KICK_X,72.7,z),(-1,0,0),.8,'itself')
for s in(1,-1):
    for q,z in((1,-11.6),(2,-8.0)):new(f'dash.crossbar_thread_{SIDE[s][0]}.{q}',f'front_pillar_{SIDE[s]}','dash_crossbar','thread',(s*KICK_X,73.7,z),(-s,0,0),.8,'itself',src='manual p. 3116, two bolts at each end; place estimated')
for s in(1,-1):                                              # clips of the front splash shields
    for q,a,p,d in((1,'radiator_support',(s*69.6,-14.0,-18.0),(0,1,0)),(2,'frame_rail_'+SIDE[s],(s*46.4,-22.4,-34.5),(s,0,0)),(3,'frame_rail_'+SIDE[s],(s*46.4,-18.9,-34.5),(s,0,0)),(4,'radiator_support',(s*69.6,-14.0,-13.0),(0,1,0)),(5,'frame_rail_'+SIDE[s],(s*46.4,-15.4,-34.5),(s,0,0))):
        e='' if s>0 else '_r';k='' if s>0 else '.passenger';new(f'front_splash_shield.inner.{q}{k}',a,'front_splash_shield'+e,'face',p,d,1.8,['front_splash_shield_fasteners'+e]);new(f'front_splash_shield_fasteners.inner.{q}{k}',a,'front_splash_shield_fasteners'+e,'plug',p,d,.8,'itself')
new('wire.x06_f.clip','front_pillar_right','wire_x06_f','plug',(-KICK_X,70.7,-18.0),(1,0,0),.8,'itself')
new('power.strut_tower_stud','strut_tower_right','lamp_ground_nut','thread',(-54.65,21.29,TOWER['top']),(0,0,1),.6,'itself',note='stud, 1.0 long above the sheet, no hole through it')
new('power.shelf_thread','inner_fender_right','lamp_relay_bolt','thread',(-56.0,30.2,SHELF),(0,0,1),.6,'itself');new('power.wall_clip','inner_fender_right','lamp_loom_clips','plug',(-64.0,33.1,-13.5),(1,0,0),.74,'itself')
for s in(1,-1):S=SIDE[s];new(f'power.ground.{S}',f'frame_rail_{S}','lamp_ground_bolts','thread',(s*42.5,-20.5,SHELF),(0,0,1),.6,'itself');new(f'power.rail_clip.{S}',f'frame_rail_{S}','lamp_loom_clips','plug',(s*46.4,-33.0,-29.4),(s,0,0),.74,'itself')
x=-round(ledge(-1,36.0)[0],3);new('body.fuse_box_bracket.2','inner_fender_right','fuse_box_bracket','face',(x,36.0,-3.3),(1,0,0),1.6,['fuse_box_bracket_bolts']);new('body.fuse_box_bracket_bolts.3','inner_fender_right','fuse_box_bracket_bolts','thread',(x,36.0,-3.3),(1,0,0),.6,'itself')
new('body.washer_tank_bracket','frame_rail_left','washer_tank','weld',(38.9,25.4,SHELF),(0,0,1),[2.0,1.4],'weld')
new('body.cowl','body','cowl','weld',(0,53.0,COWL_SEAM),(0,0,1),[120,2.0],'weld');new('radiator_support.hood_latch','radiator_support','hood_latch','face',(0,-42.0,-18.4),(0,-1,0),[12,4],['radiator_support_bolts'])
new('body.floor_rear','body','floor_rear','weld',(45,Y_END,FLOOR-.12),(0,1,0),[30,.25],'weld')
for i,p,z in(('wire.firewall_grommet',(-62.0,54.0,-18.0),4.2),('footwell.harness.grommet_left',(65.6,54.0,-7.6),1.7),('footwell.steering_shaft_boot',(34.4,54.0,-26.95),5.0)):new(i,'body','wire_firewall_grommet' if 'fire' in i else 'steering_shaft_boot' if 'shaft' in i else 'pedal_harness','bore',(p[0],*p[1:]),(0,1,0),z,'itself')
left=[i for i,j in F.items() if i in J and i not in DONE and not j.get('on') and {j['a'],j['b']}&{'body','radiator_support','radiator_lower_support','inner_fender_left','inner_fender_right','frame_rail_left','frame_rail_right','strut_bracket_left','strut_bracket_right'}]
print('not moved:',left)
# middle of the area where the finished sheets lie on each other
for i,at,size in(('inner_fender_left.strut_tower_left',(48.6,31.3,-24.6),None),('inner_fender_right.strut_tower_right',(-51.6,30.75,-24.6),None),('body.frame_rail_left',(38.0,60.2,-48.27),[16.6,1.5]),('body.frame_rail_right',(-38.0,60.2,-48.27),[16.6,1.5]),('body.front_pillar_left',(62.35,69.5,-52.2),[10,2.5]),('body.front_pillar_right',(-62.35,69.5,-52.2),[10,2.5])):
    J[i]['at']=list(at);J[i]['on']='';DONE.add(i)
    if size:J[i]['size']=size
if os.path.exists(R+'/body/pads_second.json'):
    for i,q in json.load(open(R+'/body/pads_second.json')).items():J[i]['pads']=q
for i in('front_pillar_left.sill_left','front_pillar_right.sill_right','body.floor_rear'):J.pop(i,None);DONE.discard(i)     # the rear body's anchors.json has these welds
for i in[i for i in J if i.startswith(('front_lower_arm.front','front_lower_arm.rear','front_upper_arm.front','front_upper_arm.rear')) and J[i]['type']=='pivot']:J.pop(i);DONE.discard(i)     # chassis/anchors.json has them as faces on the ears
json.dump(J,open(R+'/spec/anchors.json','w'),indent=1)
N={i:{**j,'at':rd(ab(i)),'on':''} for i,j in J.items() if i in DONE};json.dump(N,open(R+'/body/anchors_second.json','w'),indent=1);print(len(J),'joints,',len(N),'new or moved')
