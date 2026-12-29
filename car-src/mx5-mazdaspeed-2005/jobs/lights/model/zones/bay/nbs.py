"""Neighbours of the bay at their FINAL places -> w/nb.pkl {name:(verts,tris)}. fin/parts still holds most parts at their FIRST place, so they are moved by the difference of their joints (on_body.json -> second/anchors.json)."""
import pickle,numpy as np
A=pickle.load(open('w/n1.pkl','rb'));X=pickle.load(open('w/n3.pkl','rb'));N=pickle.load(open('/root/pl/r1/w/nb.pkl','rb'))
GO=('P_','+','dash_','vent_','cluster_','pedal_','front_harness_','wire_','front_shock','front_spring')
N={k:v for k,v in N.items() if not k.startswith(GO) and k not in('gearbox','subframe','engine_mount_left','engine_mount_right','engine_mounts','strut_bracket_left','strut_bracket_right','steering_gear','steering_gear_bolts','steering_gear_clamps','crossmember_nuts','crossmember_bolts','radiator_lower_support')}
MV={'abs_unit':(4.4,-9.5,6),'air_box':(-4.5,-3.2,4.3),'maf_sensor':(-2.5,-2.1,4.2),'brakes':(-6.4,-5.8,4.2),'brake_pipe_joint':(-7.4,-3.4,-3.3),'clutch_master_cylinder':(-5,-3.4,2.8),'coolant_reservoir':(5.1,-4.9,6.8),'cooling_fans':(.4,-.7,7.2),'radiator':(.7,-.2,6.3),'fresh_air_duct':(-2.5,-.2,6.45),'fuse_box':(7.3,-10.8,7.9),'oil_separator':(6,-2.5,2.6),'power_steering_reservoir':(-3.4,-.9,6.8),'purge_canister':(2.5,-1.6,6.8),'valve_bracket':(5,-5,5),'washer_tank':(-3.9,-9,6.8),'xenon':(-2.6,.1,-1.4),'small_brackets':(0,0,0)}
PART={'front_bracket':(1.9,1,-2.1),'front_bracket_bolts':(1.9,1,-2.1),'duct_bracket':(-4.9,-4,3.8),'duct_bracket_bolts':(-4.9,-4,3.8),'ac_joint_bracket':(6.7,-4.1,2.9),'ac_joint_bracket_bolts':(6.7,-4.1,2.9),'fuse_box_bracket':(7.3,-3.4,7.9),'fuse_box_bracket_bolts':(7.3,-3.4,7.9),'abs_unit_body_bracket':(4.4,-3.4,6),'abs_unit_body_bracket_bolts':(4.4,-3.4,6),'washer_tank_bolt':(-3.9,-3.4,6.8)}
for f,D in A.items():
    b=f.split('/')[-1][:-6]
    for n,(v,t) in D.items():
        if b=='xenon' and n=='xenon_bracket_bolts':v=v.copy();v[:,0]-=6;v[:,1]+=np.where(v[:,1]<24,4.6,-.2);v[:,2]-=.6;N[n]=(v,t);continue
        N[n]=(v.astype(float)+np.array(PART.get(n,MV.get(b,(0,0,0)))),t)
v,t=N['fuse_box'];v[:,1]=36.05+(v[:,1]-36.05)*.88
KEEP={'x_exterior':('side_marker','fog_lamp','front_bumper_cover','front_fender','bumper_beam','hood','bumper_side_screws','bumper_arch_clips','bumper_ear','bumper_under','bumper_lip','bumper_grille','front_lower'),'x_front_corner':('front_',),'x_gearbox':('',),'x_wheels':('',),'x_pedals':('',),'x_wiring_parts':('',),'x_dash':('dash_crossbar',)}
for f,D in X.items():
    b=f.split('/')[-1][:-6]
    for n,(v,t) in D.items():
        if n.startswith(KEEP[b]) and v[:,1].min()<100:N[n]=(v.astype(float),t)
v,t=N['air_pipe_3'];N['air_pipe_3']=(v+[-3.8,-.5,3.9],t)          # scan_places: its top; its lower end stays on air_hose_5
for n in [n for n in N if n.startswith('wire_')]:del N[n]
for n,q in pickle.load(open('/root/pl/z4/w3.pkl','rb')).items():
    if q[0][:,1].min()<100:N[n]=q                                      # the finished audio, window and lock harness (ref/w3)
pickle.dump(N,open('w/nb0.pkl','wb'));print(len(N))
for n in('front_wheel','front_tire'):print([k for k in N if n in k])
print([k for k in N if N[k][0][:,1].min()<54 and k.startswith(('wire_','pedal_','front_tyre','tire','wheel','rim'))])
