"""Check pictures of the second version. sh b.sh model/pd_shot.py OUT.jpg ex,ey,ez tx,ty,tz fov(<0: ortho width) [res w,h] key=value...
files=pedals,sheet,column,bar,lock,dash,wire  only= hide= (comma, prefix match)  clutch= brake= gas= (degrees)  unplug= (degrees)  smp=  up="""
import os,sys,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector as V,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S='/mnt/project-files/garage-app/incoming/'
a=[x for x in sys.argv[1:] if '=' not in x];k=dict(x.split('=',1) for x in sys.argv[1:] if '=' in x)
F={'pedals':(R+'/work/x_pedals.blend',None),'old':(S+'clutch-pedal/x_pedals.blend',None),'sheet':(R+'/work/sheet2.blend',None),'column':(S+'gauge-cluster/x_cluster.blend',('cluster_column',)),'bar':(S+'center-trim/final-place/x_dash.blend',('dash_crossbar',)),
 'dash':(S+'center-trim/final-place/x_dash.blend',('dash_lower','dash_upper','dash_crossbar','dash_tunnel')),'wheel':(S+'gauge-cluster/x_cluster.blend',('cluster_steering',)),'lock':(S+'clutch-pedal/second/lock_module_moved.blend',('lock_module',)),'wire':(S+'wiring/x_wiring.blend',None),
 'body':(S+'body/second/body.blend',('body','cowl','front_pillar_left')),'rear':(S+'rear-body/x_rear_floor.blend',('rear_floor','sill_left')),'plugs':(S+'wiring-lights/parts/c/x_cabin_rear.blend',('pwr_interlock_plug','lamp_brake_switch_plug')),
 'export':(R+'/work/r5/dec.blend',None), 'clutch':(R+'/work/pd_clutch.blend',None),'floor':(R+'/work/pd_floor.blend',None),'bay':(R+'/work/baynuts.blend',None)}
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;PL=json.load(open(R+'/model/place_pedals.json'))
for f in k.get('files','pedals,body,rear,bay,column,dash,lock,plugs').split(','):
    p,w=F[f]
    if not os.path.exists(p):print('missing',p);continue
    with bpy.data.libraries.load(p) as(x,y):y.objects=[n for n in x.objects if w is None or n.startswith(w)]
    for o in y.objects:
        if o.type!='MESH':continue
        s.collection.objects.link(o)
        if f=='plugs':
            o_,n_=(json.load(open(q))[i]['at'] for q,i in((S+'wiring-lights/parts/c/anchors.json',{'p':'pwr.interlock_plug','l':'lamp.brake_switch_plug'}[o.name[0]]),(R+'/out/anchors.json',{'p':'pedal.interlock_plug','l':'pedal.brake_switch_plug'}[o.name[0]])));o.location+=V(n_)-V(o_)
O=bpy.data.objects
for o in O:
    if 'only' in k:o.hide_render=not o.name.startswith(tuple(k['only'].split(',')))
    if 'hide' in k and o.name.startswith(tuple(k['hide'].split(','))):o.hide_render=True
def turn(names,piv,deg,ax=(1,0,0)):
    m=Matrix.Translation(V(piv))@Matrix.Rotation(-math.radians(deg),4,V(ax))@Matrix.Translation(-V(piv))
    for n in names:
        if n in O:O[n].matrix_world=m@O[n].matrix_world
bpy.context.view_layer.update()
if 'clutch' in k:
    import pd_pose as PP;d=float(k['clutch']);dy,dz=PP.slide(d);turn(['pedal_'+n for n in PP.SWING],(0,*PP.PIV),d)
    for n in PP.SLIDE:O['pedal_'+n].location+=V((0,dy,dz))
    O['pedal_master_piston'].location.y+=dy
if 'brake' in k:turn(['pedal_brake','pedal_brake_pad'],(0,*PL['brake']['pivot']),float(k['brake']))
if 'gas' in k:turn(['pedal_accelerator'],(0,*PL['accelerator']['spindle']),float(k['gas']))
if 'unplug' in k:
    j=json.load(open(R+'/work/pd_clutch_joints.json'))['harness.clutch_switch'];turn(['pedal_clutch_switch_plug'],j['at'],-float(k['unplug']),j['swing_axis'])
c=bpy.data.cameras.new('c');co=O.new('c',c);s.collection.objects.link(co);s.camera=co;c.clip_end=3000
n3=lambda q:V([float(v) for v in q.split(',')])
co.location=n3(a[1]);d=n3(a[2])-co.location;q=d.to_track_quat('-Z','Y')
if 'up' in k:
    z=-d.normalized();u=n3(k['up']);x=u.cross(z).normalized();y=z.cross(x);q=Matrix((x,y,z)).transposed().to_quaternion()
co.rotation_euler=q.to_euler()
fov=float(a[3]);w,h=[int(v) for v in (a[4] if len(a)>4 else '1100,850').split(',')]
if fov<0:c.type='ORTHO';c.ortho_scale=-fov
else:c.angle=math.radians(fov)
c.clip_start=float(k.get('near',.5))
s.render.resolution_x=w;s.render.resolution_y=h
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(k.get('smp',14));s.cycles.use_denoising=True;s.cycles.max_bounces=3
W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;b=W.node_tree.nodes['Background'];b.inputs[0].default_value=(.8,.84,.9,1);b.inputs[1].default_value=float(k.get('sky',1.0))
M3=q.to_matrix()
def sun(d,e,an):
    l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=math.radians(an);o=O.new('l',l);s.collection.objects.link(o);o.rotation_euler=(M3@V(d)).to_track_quat('-Z','Y').to_euler();l.use_shadow=True
g=float(k.get('sun',1));sun((.4,-.5,-1),3*g,15);sun((-.8,.1,-.6),1.6*g,20)
s.view_settings.view_transform='AgX';s.view_settings.exposure=float(k.get('exp',.8))
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=os.path.abspath(a[0]);bpy.ops.render.render(write_still=True)
