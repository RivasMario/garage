"""Puts the wheels, brakes and suspension together: work/c_*.blend + joints/*.json -> x_wheels.blend (all four wheels), x_front_corner.blend, x_rear_corner.blend, anchors.json
./b.sh model/x_chassis.py -- OUTFOLDER JOINTFOLDER"""
from ch import *
import json,glob
OUT,JN=sys.argv[sys.argv.index('--')+1:][:2];os.makedirs(OUT,exist_ok=True)
SETS=dict(wheels=['wheel'],front_corner=['fhub','fcal','fknu','farm','shock:front','bars:front'],rear_corner=['rhub','rcal','rknu','rarm','shock:rear','bars:rear'])
WHOLE=('front_stabilizer','rear_stabilizer')                      # one bar across the car
HOLD={'front_stabilizer_bracket':'frame_rail_left','front_stabilizer_bracket_bolts':'frame_rail_left','front_shock_mount':'strut_tower_left','front_brake_hose':'inner_fender_left','front_abs_sensor':'inner_fender_left'}
# what comes off first has the highest number (shading)
LATE=dict(wheel_cap=9,lug_nuts=8,valve=8,sidewall_text=8,wheel_letters=8,tire=7,wheel=7)
s=bpy.context.scene
 
for key,parts in SETS.items():
    ob=[]
    for p in parts:
        k,_,pre=p.partition(':')
        with bpy.data.libraries.load(f'{WORK}/c_{k}.blend') as(x,y):y.objects=[n for n in x.objects if n.startswith(pre)]
        ob+=[o for o in y.objects if o and o.type=='MESH' and not o.name.startswith('rear_parking_brake_cable')]      # the cables are in c_pbrake.py
    for o in list(ob):
        s.collection.objects.link(o);n=o.name;assert '.' not in n,n
        o.location+=V(hp.MOVE)              # to the final place
        if n in WHOLE:continue
        r=bpy.data.objects.new(n+'_r',o.data);s.collection.objects.link(r)
        S=Matrix.Diagonal((-1,1,1,1))      # lettering is turned, not mirrored
        bpy.context.view_layer.update();w=S@o.matrix_world
        if n.startswith('sidewall_text'):w=Matrix.Translation(w.translation)@Matrix.Rotation(math.pi,4,'Z')
        if n.startswith('wheel_letters'):w=Matrix.Translation(w.translation)@Matrix.Rotation(math.pi,4,V(o['turn_axis']))
        r.matrix_world=w;ob.append(r)
    bpy.context.view_layer.update();f=f'{OUT}/x_{key}.blend';bpy.data.libraries.write(f,set(ob),fake_user=True);print(f,len(ob),'objects',sum(len(q.vertices)-2 for m in {o.data.name:o.data for o in ob}.values() for q in m.polygons),'triangles')
# joints corrected after the parts were put together
FIX={'front_knuckle.lower':dict(a='front_lower_ball_joint'),'wheel_front.hub':dict(a='front_brake_disc'),'wheel_rear.hub':dict(a='rear_brake_disc'),
 'front_brake_caliper.pin':dict(b='front_caliper_guide_pin',by='itself'),'front_brake_caliper.lock':dict(b='front_caliper_lock_bolt',by='itself')}
PL=dict(type='plug')
for k in('tire_front.wheel','tire_rear.wheel'):FIX[k]=dict(type='plug',size=2,at=(77.6 if 'front' in k else 78.85,17.0+(0 if 'front' in k else hp.WB),hp.AZ+21.8))
for k in('front_brake_pad_inner.caliper','front_brake_pad_outer.caliper','rear_brake_pad_inner.caliper','rear_brake_pad_outer.caliper','front_lower_ball_joint.arm','front_pad_guide_plates.support','rear_parking_brake_spring.lever','rear_parking_brake_cable.lever','rear_brake_shims.inner','rear_brake_shims.outer','front_spring.seat','rear_spring.seat'):FIX.setdefault(k,{}).update(PL)
FIX['rear_knuckle.lower_arm']=dict(type='face',size=3,at=(hp.R_LOW['out'][0],hp.R_LOW['out'][1]-5.1,hp.R_LOW['out'][2]),dir=(0,1,0))
FIX['rear_knuckle.upper_arm']=dict(type='face',size=3,at=(hp.R_UP['out'][0],hp.R_UP['out'][1]-2.8,hp.R_UP['out'][2]),dir=(0,1,0))
FIX['bars.front_bar']=dict(b='front_stabilizer_bushing',type='plug',at=(hp.F_BAR['bush'][0],hp.F_BAR['bush'][1],hp.F_BAR['bush'][2]-1.4),dir=(0,0,1))
FIX['bars.rear_bar']=dict(b='rear_stabilizer_bushing',type='plug',at=(33.0,274.8-DY,-50.0),dir=(0,-1,0))
ALONG={'front_shock.lower_arm':-hp.F_SHOCK['eye_sleeve']/2,'rear_shock.lower_arm':-hp.R_SHOCK['eye_sleeve']/2}      # contact at the end of the sleeve, not in its middle
J={}
for f in sorted(glob.glob(JN+'/*.json')):
    for k,v in json.load(open(f)).items():
        v.update(FIX.pop(k,{}));v['at']=[round(v['at'][0],3),round(v['at'][1]+DY,3),round(v['at'][2],3)];v['dir']=[round(q,4) for q in v['dir']]
        v['at'][1]=round(v['at'][1]+ALONG.get(k,0),3)
        if v['a']=='steering_rack':v['a']='steering_gear'
        if v['a']=='body':v['a']=HOLD.get(v['b'],'rear_body')
        assert k not in J;J[k]=v
# joints on the new front body (incoming/body), measured on its parts: the ears lie on the ends of the arms' sleeves, the bolts sit in the ears
for k,t in(('front_lower_arm',hp.F_LOW),('front_upper_arm',hp.F_UP)):
    for e in('front','rear'):v=J[f'{k}.{e}'];v.update(type='face',size=3);v['at'][1]=round(v['at'][1]+(-1 if (k,e)!=('front_upper_arm','front') else 1)*t['sleeve']/2,3)
for k in('front_lower_arm_bolts.subframe','front_upper_arm_bolt.subframe','front_brake_hose.body'):J[k]['type']='plug'
r=dict(J['front_brake_hose.body'],a='inner_fender_right',b='front_brake_hose_r');r['at']=[-r['at'][0],*r['at'][1:]];J['front_brake_hose_r.body']=r
assert not FIX,('no such joint',FIX.keys())
for v in J.values():
    v['at']=[round(q+e,3) for q,e in zip(v['at'],hp.MOVE)]
J={k:v for k,v in J.items() if not v['b'].startswith('rear_parking_brake_cable')}
json.dump(J,open(OUT+'/anchors.json','w'),indent=1);print(len(J),'joints')
