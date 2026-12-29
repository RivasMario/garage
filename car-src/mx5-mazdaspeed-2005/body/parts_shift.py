"""TEST ONLY: moves the present bay parts rigidly by the table of measured places, so that the new sheets are modeled beside neighbours in roughly the right place.  ./b.sh body/parts_shift.py"""
import bpy,json,os,re
R='/root/s';T=json.load(open('/mnt/project-files/garage-app/incoming/parts/scan_places.json'))
G={'maf_sensor':['maf_sensor'],'air_box':['air_box'],'brakes':['brake_booster','brake_master_cylinder','brake_vacuum'],'clutch_master_cylinder':['clutch_master'],'abs_unit':['abs_unit'],'fuse_box':['fuse_box'],'coolant_reservoir':['coolant_reservoir'],'power_steering_reservoir':['power_steering_reservoir'],'xenon':['xenon'],'valve_bracket':['valve_bracket','boost_sensor','vacuum_solenoid'],'radiator':['radiator'],'cooling_fans':['cooling_fan','fan_'],'duct_bracket':['duct_bracket'],'fresh_air_duct':['fresh_air_duct'],'air_pipe_3':['air_pipe_3'],'washer_tank':['washer'],'purge_canister':['purge_canister'],'front_bracket':['front_bracket'],'oil_separator':['oil_separator']}
new=json.load(open(R+'/spec/anchors.json'));old=json.load(open(R+'/work/anchors_first.json'))
bpy.ops.wm.open_mainfile(filepath=R+'/work/solids_first.blend');out={}
GONE={'body','subframe','steering_gear','headlamps','headlamp_bolts','strut_bar','radiator_mounts','radiator_mounts_nuts','front_crossbar'}|{o.name for o in bpy.data.objects if o.name.startswith(('frame_rail','inner_fender','strut_','radiator_support','radiator_lower','crossmember','steering_gear','engine_mount','radiator_mounts','air_pipe_4','air_hose_5','xenon_bracket'))}
for o in list(bpy.data.objects):
    n=o.name.split('.')[0]
    if n in GONE:bpy.data.objects.remove(o);continue
    for g,ps in G.items():
        if any(n.startswith(p) for p in ps) and T[g]['dx'] is not None and n!='radiator_cap_':
            d=(T[g]['dx'],T[g]['dy'],T[g]['dz']);o.location=[a+b for a,b in zip(o.location,d)];out[n]=d;break
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=R+'/work/solids.blend',check_existing=False);print(len(bpy.data.objects),'objects;',out)
