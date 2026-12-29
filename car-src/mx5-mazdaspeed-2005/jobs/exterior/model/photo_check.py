"""Renders a model through the cameras of the reference photos: photo | render | render's edges on the photo.
python3 photo_check.py OUT.jpg PHOTO[,PHOTO] FILE.blend [FILE.blend ...]     PHOTO: p3 front, main front passenger's side, p17 nose passenger's side, p4 front driver's side, p12 from above, p13 driver's side, p10 passenger's side
add  crop=x0,y0,x1,y1 (photo pixels, 1211 x 802)   samples=16"""
import sys,json,bpy,numpy as np
from mathutils import Matrix
from PIL import Image,ImageFilter,ImageChops
a=[x for x in sys.argv[1:] if '=' not in x];kw=dict(x.split('=') for x in sys.argv[1:] if '=' in x)
C=json.load(open('/tmp/w/cal/cams.json'));bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in a[2:]:
    with bpy.data.libraries.load(f) as (src,dst):dst.objects=src.objects
    for o in dst.objects:
        if o:s.collection.objects.link(o)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(kw.get('samples',16));s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=1211,802
w=s.world=bpy.data.worlds.new('w');w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];g=nt.nodes.new('ShaderNodeTexGradient');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,1.5708,0);mp.inputs['Location'].default_value=(.3,0,0)
r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.25,.25,.27,1);r.color_ramp.elements[1].color=(1.1,1.1,1.15,1);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],g.inputs[0]);nt.links.new(g.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bg.inputs[0])
L=bpy.data.lights.new('l','AREA');L.size=200;L.energy=900000;lo=bpy.data.objects.new('l',L);lo.location=(-60,-120,260);lo.rotation_euler=(-.45,-.2,0);s.collection.objects.link(lo)
s.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=5000;cam.data.sensor_width=36;R=[]
for n in a[1].split(','):
    c=C[n];M=np.array(c['M']);cam.data.lens=c['f']/1211*36;m=np.eye(4);m[:3,:3]=np.stack([M[0],-M[1],-M[2]],1);m[:3,3]=c['C'];cam.matrix_world=Matrix(m.tolist())
    s.render.film_transparent=True;s.render.filepath='/tmp/pc_%d.png'%__import__('os').getpid();bpy.ops.render.render(write_still=True);im=Image.open(s.render.filepath).convert('RGBA')
    ph=Image.open('/tmp/w/ref/%s.jpg'%n).convert('RGB').crop((0,0,1211,802));rn=Image.new('RGB',ph.size,(205,206,212));rn.paste(im,(0,0),im)
    e=im.convert('RGB').convert('L').filter(ImageFilter.FIND_EDGES);al=im.split()[3].filter(ImageFilter.FIND_EDGES);e=ImageChops.lighter(e,al).point(lambda v:255 if v>38 else 0);ov=ph.copy();ov.paste((255,40,40),(0,0),e)
    b=tuple(map(int,kw['crop'].split(','))) if 'crop' in kw else (0,0,1211,802);k=1000/(b[2]-b[0]);row=Image.new('RGB',(3000,int((b[3]-b[1])*k)))
    for i,x in enumerate((ph,rn,ov)):row.paste(x.crop(b).resize((1000,row.height),3),(1000*i,0))
    R.append(row)
S=Image.new('RGB',(3000,sum(x.height for x in R)));y=0
for x in R:S.paste(x,(0,y));y+=x.height
S.resize((2000,S.height*2//3),3).save(a[0],quality=90)
