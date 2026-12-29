"""Puts the rear underside together: work/c_{rsub,diff,ppf,shafts,exh,tank}.blend + joints2/*.json -> x_rear_underside.blend, anchors.json (added to the one x_chassis.py wrote; run that first)
./b.sh model/x_underside.py -- OUTFOLDER JOINTFOLDER"""
from ch import *
import json,glob
OUT,JN=sys.argv[sys.argv.index('--')+1:][:2];s=bpy.context.scene;ob=[]
TWIN=('rear_drive_shaft','rear_drive_shaft_boots','rear_drive_shaft_clamps','rear_drive_shaft_abs_ring')      # built for the driver's side
for k in('rsub','diff','ppf','shafts','exh','tank'):
    with bpy.data.libraries.load(f'{WORK}/c_{k}.blend') as(x,y):y.objects=list(x.objects)
    ob+=[o for o in y.objects if o and o.type=='MESH']
FINAL=('ppf','gearbox','propeller_shaft','presilencer','muffler','exhaust_')      # drawn at their final place; the rest is moved with the rear axle
for o in list(ob):
    s.collection.objects.link(o);assert '.' not in o.name,o.name
    if not o.name.startswith(FINAL):o.location+=V(REAR)
    if o.name in TWIN:
        bpy.context.view_layer.update();r=bpy.data.objects.new(o.name+'_r',o.data);s.collection.objects.link(r);r.matrix_world=Matrix.Diagonal((-1,1,1,1))@o.matrix_world;ob.append(r)
bpy.context.view_layer.update();bpy.data.libraries.write(f'{OUT}/x_rear_underside.blend',set(ob),fake_user=True)
print(len(ob),'objects',sum(len(q.vertices)-2 for m in {o.data.name:o.data for o in ob}.values() for q in m.polygons),'triangles')
f=OUT+'/anchors.json';J=json.load(open(f));J.pop('rear_brake_hose.body',None);n=len(J)      # the hose hangs on a tab of the subframe
# joints corrected after the parts were put together
BACK={'fuel_filler_hose.tank':2.0,'fuel_filler_hose.pipe':2.3,'fuel_breather_hose.tank':1.2,'fuel_breather_hose.pipe':1.2,'fuel_tank_hoses.vapor':1.2}      # written at the pipe's end; a hose joint sits at the hose's mouth
FIX={'rear_brake_pipe.subframe':dict(type='plug'),'rear_brake_hose.subframe':dict(type='plug')}
for g in sorted(glob.glob(JN+'/*.json')):
    for k,v in json.load(open(g)).items():
        v.update(FIX.pop(k,{}));v['at']=[round(q,3) for q in v['at']];v['dir']=[round(q,4) for q in v['dir']]
        if not v['b'].startswith(FINAL):v['at']=[q+e for q,e in zip(v['at'],REAR)]
        b=BACK.pop(k,0);v['at']=[round(q-b*e,3) for q,e in zip(v['at'],v['dir'])]
        if k in J:print('already there:',k,J[k]['a'],v['a'])
        J[k]=v
assert not FIX,('no such joint',FIX.keys())
J['fuel_filler_hose_clamps.breather_hose']=dict(a='fuel_breather_hose',b='fuel_filler_hose_clamps',type='clamp',at=J['fuel_breather_hose.tank']['at'],dir=[1,0,0],size=1.5,src='manual 205415772',by='itself')
J['rear_abs_sensor_bolt.body']=dict(a='rear_body',b='rear_abs_sensor_bolt',type='thread',at=[47.0,228.8,-41.7],dir=[-1,0,0],size=.6,src='manual 216021319',by='itself')
J['fuel_filler_hose_clamps.pipe_end']=dict(a='fuel_filler_hose',b='fuel_filler_hose_clamps',type='clamp',at=J['fuel_filler_hose.pipe']['at'],dir=J['fuel_filler_hose.pipe']['dir'],size=4.6,src='manual 205415772',by='itself')
h=J['rear_wheel_studs.hub']                       # all four studs
for n,(a,b) in enumerate(((0,-1),(-1,0),(-1,-1)),2):J[f'rear_wheel_studs.hub_{n}']=dict(h,at=[h['at'][0],round(h['at'][1]+7.072*a,3),round(h['at'][2]+7.072*b,3)])
for k,w in{'fuel_filler_hose.tank':4.57,'fuel_filler_hose.pipe':4.57,'fuel_breather_hose.tank':1.48,'fuel_breather_hose.pipe':1.48,'fuel_tank_hoses.vapor':1.29}.items():J[k]['size']=w
for k,t in(('rear_lower_arm',hp.R_LOW),('rear_upper_arm',hp.R_UP)):
    for e in('front','rear'):v=J[f'{k}.{e}'];v.update(type='face',size=3);v['at'][1]=round(v['at'][1]-t['sleeve']/2,3)      # the ears lie on the ends of the sleeve
# names of the rear body's parts (incoming/rear-body)
RAIL='rear_frame_rail_left';BODY={'rear_subframe':RAIL,'rear_subframe_nuts':RAIL,'rear_crossbar':'floor_rail_left','rear_crossbar_bolts':'floor_rail_left','rear_crossmember_bracket':'floor_rail_left','rear_crossmember_bracket_bolts':'floor_rail_left',
 'rear_shock_mount':'rear_wheelhouse_left','fuel_tank':'trunk_floor','fuel_tank_bolts':'trunk_floor','fuel_filler_pipe':'trunk_floor','fuel_filter_bracket':'trunk_floor','rear_abs_sensor':RAIL,'rear_abs_sensor_bolt':RAIL,'rear_parking_brake_cable':RAIL}
HANG={'pre_body':'rear_floor','inlet_body':'trunk_floor','tail_front_body':'rear_frame_rail_right','tail_rear_body':'rear_frame_rail_right'}
for k,v in J.items():
    if v['a']=='rear_body':v['a']=HANG[k.split('.')[1]] if v['b']=='exhaust_hanger_brackets' else BODY[v['b']]
    if v['a'].endswith('_left') and v['at'][0]<0:v['a']=v['a'][:-4]+'right'
json.dump(J,open(f,'w'),indent=1);print(n,'+',len(J)-n,'joints')
