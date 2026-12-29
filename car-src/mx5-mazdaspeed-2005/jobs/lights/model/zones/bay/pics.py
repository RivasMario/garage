import bpy,pickle,numpy as np,sys
from pic import *
N=pickle.load(open('w/nb0.pkl','rb'));bpy.ops.wm.open_mainfile(filepath='/root/pl/z4/f1/zone_bay.blend');M=[]
for o in bpy.data.objects:
    me=o.data;v=np.array([q.co[:] for q in me.vertices]);me.calc_loop_triangles();t=np.array([q.vertices[:] for q in me.loop_triangles]);mi=np.array([q.material_index for q in me.loop_triangles])
    for i,m in enumerate(me.materials):
        c=np.array(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3])**(1/2.2)*255
        if (mi==i).any():M.append((v,t[mi==i],np.maximum(c,45)))
H=('hood','front_fender','front_bumper','bumper','xenon_bracket','abs_harness','fan_harness','vtcs_switch_hose','boost_sensor_solenoid','pedal','dash','wire_x','wire_i','tire','wheel','front_lower')
def go(f,view,c,w,hide=(),lo=(-999,)*3,hi=(999,)*3,res=(1000,900)):
    P=[]
    for n,(v,t) in N.items():
        if n.startswith(H+tuple(hide)):continue
        a=v[t];k=((a.min(1)>=lo)&(a.max(1)<=hi)).all(1)
        if k.any():P.append((v,t[k],np.asarray(col(n),float)*.4+150))
    Q=[]
    for v,t,c_ in M:
        a=v[t];k=((a.min(1)>=np.array(lo)-1)&(a.max(1)<=np.array(hi)+1)).all(1);Q.append((v,t[k],c_))
    raster(P+Q,VIEW.get(view,view),c,w,res).save(f'pictures/{f}.png')
q=sys.argv[1:]
S={
'overview_top':('top',(0,8,0),150,('air_box','intake'),(-80,-50,-60),(80,62,-3)),
'overview_front_passenger':(((.75,-.66,0),(.35,.4,1)),(-35,12,-20),95,('coolant_res','intake','air_','strut_bracket','oil_sep'),(-72,-48,-62),(5,62,1)),
'overview_driver_front':(((.7,.71,0),(-.35,.35,1)),(52,10,-18),95,('coolant_res','inner_fender_left','air_','xenon_ball','xenon_ign'),(20,-48,-40),(80,62,0)),
'end_x08_relays':(((0,-1,0),(-.45,0,1)),(-56,31,-10),26,('inner_fender_right','front_','valve','boost','purge','egr','coolant'),(-80,14,-26),(-40,50,3)),
'end_relays_top_stud':(((1,0,0),(0,.8,1)),(-52,24,-9),20,('strut_br','valve','boost','purge','egr','coolant','oil_sep','vtcs'),(-70,10,-26),(-40,40,1)),
'end_starter_alternator':(((1,0,0),(0,.45,1)),(-21,20,-28),32,('intake','air_','throttle_body_hose_cl','vacuum','heater','engine_harness','accel','crankcase','vtcs','breather','evap','iat','fuel','brake_v'),(-42,2,-48),(-5,60,-14)),
'end_starter_from_side':(((0,-1,0),(0,0,1)),(-25,28,-28),40,('intake','ac_','canister','brake','inner_f','frame','strut','purge','front_','abs','coolant','clutch','pulsation','oil_sep','crankcase'),(-45,2,-50),(-8,62,-12)),
'end_lamps_passenger':(((1,0,0),(0,.8,1)),(-54,-24,-23),36,('coolant',),(-75,-45,-40),(-36,-4,-9)),
'end_lamps_driver':(((1,0,0),(0,.8,1)),(54,-24,-23),36,('coolant','air_pipe_3'),(36,-45,-40),(75,-4,-9)),
'end_ground_right_top':('top',(-48,-22,0),22,('fan',),(-62,-34,-34),(-36,-12,-13)),
'end_ground_left_top':('top',(48,-22,0),22,('air_pipe_3',),(36,-34,-34),(62,-12,-13)),
'end_fuse_box':(((1,0,0),(0,.5,1)),(-58,40,-12),26,('inner_fender_r','valve','boost','lamp','abs','strut','front_','oil','purge','vtcs','egr'),(-72,27,-26),(-42,56,3)),
}
for k,(v,c,w,h,lo,hi) in S.items():
    if not q or k in q:go(k,v,c,w,h,lo,hi)
