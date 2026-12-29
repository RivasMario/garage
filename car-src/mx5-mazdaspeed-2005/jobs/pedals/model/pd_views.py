"""Check pictures of the clutch pedal assembly. ./b.sh model/pd_views.py OUT.png VIEW [res] [samples] [only=a,b] [hide=a,b]
VIEW: side | inboard | explode | "ex,ey,ez,tx,ty,tz,fov" """
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,numpy as np
from mathutils import Vector as V,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a=[x for x in sys.argv[1:] if '=' not in x];k=dict(x.split('=') for x in sys.argv[1:] if '=' in x)
out,view=a[0],a[1];res=int(a[2]) if len(a)>2 else 900;smp=int(a[3]) if len(a)>3 else 12
bpy.ops.wm.open_mainfile(filepath=ROOT+'/work/pd_clutch.blend');s=bpy.context.scene
for o in list(s.objects):
    if o.type!='MESH':continue
    if 'only' in k:o.hide_render=o.name not in ['pedal_'+n for n in k['only'].split(',')]
    if 'hide' in k and o.name in ['pedal_'+n for n in k['hide'].split(',')]:o.hide_render=True
if 'deg' in k:
    from pd_pose import pose;pose(float(k['deg']))
if view=='explode':
    MV={'pedal_pivot_bolt':(-9,0,0),'pedal_pivot_nut':(6,0,0),'pedal_pivot_spacer':(4,0,-14),'pedal_bushings':(0,0,-14),'pedal_clutch':(-4,6,-14),'pedal_pad':(-4,11,-14),'pedal_pad_screws':(-4,14,-14),'pedal_pad_nuts':(-4,4,-14),'pedal_stopper':(-4,9,-14),'pedal_return_spring':(-9,0,-8),
        'pedal_push_rod':(6,-6,-14),'pedal_push_rod_locknut':(6,-4.5,-14),'pedal_clevis':(6,-2,-14),'pedal_clevis_pin':(2,-2,-14),'pedal_clevis_spacer':(4,-2,-14),'pedal_clevis_washer':(8,-2,-14),'pedal_clevis_clip':(9.5,-2,-14),'pedal_clutch_switch':(-2,8,-3),'pedal_clutch_switch_nut':(-2,5,-1),'pedal_clutch_switch_plug':(-2,12,-3),
        'pedal_interlock_switch':(9,0,0),'pedal_interlock_spacers':(5,0,0),'pedal_interlock_nuts':(12,0,0),'pedal_master_nose':(0,-8,0),'pedal_master_piston':(0,-6,0),'pedal_bracket_nuts':(0,-3,0)}
    for n,d in MV.items():
        if n in bpy.data.objects:bpy.data.objects[n].location+=V(d)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.clip_end=2000
s.render.resolution_x=res;s.render.resolution_y=res
def look(e,t):
    d=V(t)-V(e);co.location=e;co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
if view in('side','inboard'):
    W,Hh=1571,2000;c.type='ORTHO';c.ortho_scale=Hh/54.5;s.render.resolution_x=int(res*W/Hh)
    y=57.4-3.55+(W/2-372)/54.5;z=-14.4+2.2-(Hh/2-557)/54.5;sg=1 if view=='side' else -1;look((61+sg*200,y,z),(61,y,z))
elif view=='explode':
    c.type='ORTHO';c.ortho_scale=46;t=V((61,69,-24));look(t+V((.72,.62,.5))*150,t)
elif view=='iso':
    c.type='ORTHO';c.ortho_scale=float(k.get('scale',36));t=V([float(v) for v in k.get('at','61,69,-22').split('/')] if 'at' in k else (61,69,-22));look(t+V((.72,.62,.5))*150,t)
else:
    v=[float(x) for x in view.split(',')];c.angle=math.radians(v[6]);look(v[:3],v[3:6])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=smp;s.cycles.use_denoising=True;s.cycles.max_bounces=4
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.88,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
f=co.matrix_world if False else Matrix.Translation(co.location)@co.rotation_euler.to_matrix().to_4x4()
def sun(d,e,an=15):
    l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=math.radians(an);o=bpy.data.objects.new('l',l);s.collection.objects.link(o);o.rotation_euler=(f.to_3x3()@V(d)).to_track_quat('-Z','Y').to_euler()
sun((.5,-.6,-1),3.2);sun((-.8,.1,-.5),1.6)
s.view_settings.view_transform='AgX';s.view_settings.exposure=.6
s.render.film_transparent=k.get('t','0')=='1';s.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
if view=='side' and k.get('over','1')=='1':
    from PIL import Image
    im=Image.open(out).convert('RGB');b=Image.open(os.path.expanduser('~/man/big.png')).convert('L').resize(im.size);r=np.array(im).astype(float);d=np.array(b)<128
    r[d]=r[d]*.25+np.array((255,40,40))*.75;Image.fromarray(r.astype('uint8')).save(out.replace('.png','_over.png'))
