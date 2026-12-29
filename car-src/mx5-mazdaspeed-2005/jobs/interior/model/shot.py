"""Pictures of cabin parts. python3 shot.py OUT.jpg "ex,ey,ez,tx,ty,tz,fov" [OUT2 VIEW2 ...] --files seat_cover,belts [--job dash,speakers] [--only prefix,..] [--hide prefix,..] [--scan] [--res 1000]
--files: out/NAME.blend. --job: finished parts of other jobs from model-src/jobs. --scan adds the owner's cabin scan (textured, for comparison)."""
import sys,os,argparse,math,bpy
from mathutils import Vector as V
C=os.path.dirname(os.path.abspath(__file__))
p=argparse.ArgumentParser();p.add_argument('jobs',nargs='+');p.add_argument('--files',default='');p.add_argument('--job',default='');p.add_argument('--only',default='');p.add_argument('--hide',default='');p.add_argument('--scan',action='store_true');p.add_argument('--res',type=int,default=1000);p.add_argument('--blend',default='');p.add_argument('--mirror',action='store_true')
a=p.parse_args();bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def bring(f):
    with bpy.data.libraries.load(f) as(x,y):y.objects=x.objects
    for o in y.objects:
        if o and o.type=='MESH':s.collection.objects.link(o)
for n in filter(None,a.files.split(',')):bring(f'{C}/out/{n}.blend')
for n in filter(None,a.job.split(',')):bring(f'{C}/../model-src/jobs/{n}/x_{n}.blend')
for n in filter(None,a.blend.split(',')):bring(n)
if a.scan:bpy.ops.import_scene.gltf(filepath=C+'/../car-scans/cabin.glb')
for i in bpy.data.images:
    f=C+'/../model-src/model/tex/'+os.path.basename(i.filepath)
    if not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath)) and os.path.exists(f):i.filepath=f
for o in list(s.objects):
    if a.only and not any(o.name.startswith(q) for q in a.only.split(',')) or any(o.name.startswith(q) for q in a.hide.split(',') if q):o.hide_render=True
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.device='CPU';s.view_settings.view_transform='AgX';s.view_settings.exposure=1.2
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.87,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,e in (((-60,60,160),250000),((110,260,150),180000),((60,20,60),60000)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=90;o=bpy.data.objects.new('l',l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V((0,160,-20))-V(loc)).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=a.res;s.render.resolution_y=int(a.res*.75);s.render.image_settings.file_format='JPEG'
for out,vw in zip(a.jobs[::2],a.jobs[1::2]):
    x=[float(q) for q in vw.split(',')];c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=x[:3];o.rotation_euler=(V(x[3:6])-V(x[:3])).to_track_quat('-Z','Y').to_euler();c.angle=math.radians(x[6]);c.clip_end=2000;s.camera=o;s.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
