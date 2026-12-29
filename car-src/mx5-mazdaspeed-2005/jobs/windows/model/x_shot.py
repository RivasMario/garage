"""Pictures of the door. ./b.sh model/x_shot.py OUT.jpg "ex,ey,ez,tx,ty,tz,fov" [OUT2 VIEW2 ...] [--files shell,trim,mech] [--only pre,pre] [--hide pre,pre] [--mirror] [--res 1000] [--samples 12]
eye and target in cm, fov in degrees. Several pictures in one call share the loading time."""
import argparse
P=argparse.ArgumentParser();P.add_argument('v',nargs='+');P.add_argument('--files',default='shell,trim,mech');P.add_argument('--only',default='');P.add_argument('--hide',default='');P.add_argument('--res',type=int,default=1000);P.add_argument('--samples',type=int,default=12)
import sys,os;a=P.parse_intermixed_args();sys.argv=sys.argv[:1];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
s=bpy.context.scene;on=[x for x in a.only.split(',') if x];hid=[x for x in a.hide.split(',') if x]
for f in a.files.split(','):
    p=f if '/' in f else f'{WORK}/x_{f}.blend'
    if not os.path.exists(p):print('no',p);continue
    with bpy.data.libraries.load(p) as(q,b):b.objects=list(q.objects)
    for o in b.objects:
        if o.type=='MESH' and (not on or any(o.name.startswith(x) for x in on)) and not any(o.name.startswith(x) for x in hid):s.collection.objects.link(o)
s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.samples=a.samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=8
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.62,.70,.82,1);b.inputs[1].default_value=.55
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.5;cam.clip_end=1500;cam.lens_unit='FOV'
L=[]
for e in(1,.45,.35):l=bpy.data.lights.new('l','AREA');l.size=70;o=bpy.data.objects.new('l',l);s.collection.objects.link(o);L.append((o,l,e))
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.resolution_x=a.res;s.render.resolution_y=a.res*3//4
for out,v in zip(a.v[::2],a.v[1::2]):
    q=[float(x) for x in v.split(',')];E,T=V(q[:3]),V(q[3:6]);d=E-T;D=d.length;co.location=E;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.angle=math.radians(q[6] if len(q)>6 else 35)
    z=d.normalized();x=V((0,0,1)).cross(z).normalized();y=z.cross(x)
    for (o,l,e),k in zip(L,((-.7,.9,.8),(1.1,.2,.5),(0,-.8,.9))):o.location=T+(x*k[0]+y*k[1]+z*k[2])*D*1.0;o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler();l.size=D*.6;l.energy=e*D*D*14
    out=os.path.abspath(out);os.makedirs(os.path.dirname(out),exist_ok=True);s.render.filepath=out;bpy.ops.render.render(write_still=True);print('PICTURE',out)
