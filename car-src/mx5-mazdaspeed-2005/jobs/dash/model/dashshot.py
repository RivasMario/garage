"""./b.sh model/dashshot.py OUT.jpg "ex,ey,ez,tx,ty,tz,fov" [--parts shell,panel,console] [--only a,b] [--hide a,b] [--res 1100] [--photo 1|2] [--samples 24]
--photo 1/2 looks through the solved camera of the owner's photo (give any text as view) and puts the photo beside it."""
import argparse,os,sys,math
P=argparse.ArgumentParser();P.add_argument('out');P.add_argument('view');P.add_argument('--parts',default='shell,panel,console');P.add_argument('--only',default='');P.add_argument('--hide',default='');P.add_argument('--res',type=int,default=1100);P.add_argument('--photo',type=int,default=0);P.add_argument('--samples',type=int,default=24);a=P.parse_args()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dashlib import *
begin()
for p in a.parts.split(','):
    f=p if p.endswith('.blend') else f'{WORK}/dash_{p}.blend'
    if not os.path.exists(f):print('missing',f);continue
    with bpy.data.libraries.load(f) as(s,d):d.objects=list(s.objects)
    for o in d.objects:lib.col.objects.link(o)
on=[x for x in a.only.split(',') if x];hd=[x for x in a.hide.split(',') if x]
for o in bpy.data.objects:o.hide_render=bool(on and not any(o.name.startswith(x) for x in on)) or any(o.name.startswith(x) for x in hd)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=a.samples;s.cycles.use_denoising=True;s.cycles.max_bounces=4
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.87,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,e,z in(((60,150,90),160000,60),((-70,140,70),110000,60),((0,90,110),70000,70)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=z;ob=bpy.data.objects.new('l',l);ob.location=loc;s.collection.objects.link(ob);ob.rotation_euler=(V((0,80,-12))-V(loc)).to_track_quat('-Z','Y').to_euler()
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.clip_start=.5;c.clip_end=600;s.render.resolution_x=a.res;s.render.resolution_y=a.res*3//4
if a.photo:
    K=json.load(open(ROOT+'/spec/photo_cams.json'))[str(a.photo)];c.sensor_width=36;c.lens=36*K['f']/2560
    M=K['M'];co.matrix_world=Matrix.LocRotScale(V(K['C']),Matrix((M[0],[-x for x in M[1]],[-x for x in M[2]])).transposed().to_quaternion(),None)
else:
    q=[float(x) for x in a.view.split(',')];co.matrix_world=Matrix.LocRotScale(V(q[:3]),(V(q[3:6])-V(q[:3])).to_track_quat('-Z','Y'),None);c.lens_unit='FOV';c.angle=math.radians(q[6] if len(q)>6 else 40)
s.render.filepath=os.path.abspath(a.out);bpy.ops.render.render(write_still=True)
if a.photo:
    from PIL import Image
    A=Image.open(a.out).convert('RGB');B=Image.open(f'{ROOT}/ref/cabin_{a.photo}.jpg').convert('RGB').resize(A.size);S=Image.new('RGB',(A.width*2,A.height));S.paste(B,(0,0));S.paste(A,(A.width,0));S.save(a.out,quality=90)
print('PICTURE',a.out)
