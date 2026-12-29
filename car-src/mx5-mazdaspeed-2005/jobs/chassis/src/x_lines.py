"""Puts the lines under the car, the parking brake and the gearbox set together, all drawn at their final place:
work/c_{ubrake,ufuel,evap}.blend -> x_underbody_lines.blend, c_pbrake -> x_parking_brake.blend, c_gbx -> x_gearbox.blend (gearbox, its switches and bolts, for the bay). Adds joints3/*.json to anchors.json; run x_chassis.py and x_underside.py first
./b.sh model/x_lines.py -- OUTFOLDER JOINTFOLDER"""
from ch import *
import json,glob
OUT,JN=sys.argv[sys.argv.index('--')+1:][:2];s=bpy.context.scene
for key,parts in dict(underbody_lines=['ubrake','ufuel','evap'],parking_brake=['pbrake'],gearbox=['gbx']).items():
    ob=[]
    for k in parts:
        with bpy.data.libraries.load(f'{WORK}/c_{k}.blend') as(x,y):y.objects=list(x.objects)
        ob+=[o for o in y.objects if o and o.type=='MESH']
    for o in ob:s.collection.objects.link(o);assert '.' not in o.name,o.name
    bpy.context.view_layer.update();bpy.data.libraries.write(f'{OUT}/x_{key}.blend',set(ob),fake_user=True);print(key,len(ob),'objects',sum(len(p.vertices)-2 for o in ob for p in o.data.polygons),'triangles')
f=OUT+'/anchors.json';J=json.load(open(f));n=len(J)
HOLD={'underbody_brake_pipe_clip.rail':'floor_rail_right'}
for g in sorted(glob.glob(JN+'/*.json')):
    for k,v in json.load(open(g)).items():
        v['a']=HOLD.get(k,v['a']);assert v['a']!='rear_body',k;assert k not in J,k;J[k]=v
# single objects that reach across the car: the passenger's side written out
for k in('rear_subframe_nuts','rear_crossbar_bolts','rear_crossmember_bracket_bolts'):
    for q,v in list(J.items()):
        if v['b']==k and v['a'].endswith('_left') and q+'_r' not in J:J[q+'_r']=dict(v,a=v['a'][:-4]+'right',at=[-v['at'][0],*v['at'][1:]],dir=[-v['dir'][0],*v['dir'][1:]])
json.dump(J,open(f,'w'),indent=1);print(n,'+',len(J)-n,'joints')
