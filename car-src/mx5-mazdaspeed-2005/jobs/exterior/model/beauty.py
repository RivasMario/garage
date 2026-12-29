"""python3 beauty.py out.png view W H files...  quick studio picture of the whole car"""
import sys,bpy
from mathutils import Vector as V
a=sys.argv;W,H=int(a[3]),int(a[4]);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in a[5:]:
    with bpy.data.libraries.load(f) as (x,b):b.objects=x.objects
    for o in b.objects:
        if o and o.name not in('sky',):s.collection.objects.link(o)
for m in bpy.data.materials:
    if m.node_tree:
        for n in [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']:m.node_tree.nodes.remove(n)
for o in s.objects:
    if o.name.startswith(('door_pillar','mirror_glass')):o.hide_render=True
for m in bpy.data.materials:
    if m.name.split('.')[0]=='d_paint' or (m.name.startswith('paint')):
        i=m.node_tree.nodes['Principled BSDF'].inputs;i['Base Color'].default_value=(.098,.095,.12,1);i['Metallic'].default_value=.6;i['Roughness'].default_value=.3
VW={'lamp':((190,-250,20),(55,-30,-22),75),'front34':((-430,-460,90),(0,75,-25),50),'rear34':((-430,640,100),(0,190,-22),52),'frontd':((430,-460,90),(0,75,-25),50),'side':((-1000,135,20),(0,135,-20),82),'rear':((0,900,50),(0,300,-20),70),'top':((-1,136,1000),(0,136,0),85),'tail':((-190,560,60),(-30,290,-10),50),'shoulder':((-330,330,90),(-50,240,-5),50),'cowl':((-240,-90,120),(-25,75,5),45),'front':((0,-700,40),(0,0,-20),70)}
p,t,l=VW[a[2]];s.render.resolution_x,s.render.resolution_y=W,H;s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.view_settings.view_transform='AgX';s.cycles.use_adaptive_sampling=True
w=s.world=bpy.data.worlds.new('w');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.46,.49,1)
def area(loc,to,sx,sy,e):
    L=bpy.data.lights.new('l','AREA');L.shape='RECTANGLE';L.size,L.size_y=sx,sy;L.energy=e;o=bpy.data.objects.new('l',L);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
area((0,135,330),(0,136,0),200,560,3200000);sx=-1 if p[0]<=0 else 1;area((sx*450,135,120),(0,135,-30),80,560,1500000);area((0,-480,90),(0,0,-20),300,60,600000);area((0,760,90),(0,300,-20),300,60,600000)
bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,-74));g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.45,.45,.47,1);b.inputs['Roughness'].default_value=.6;g.data.materials.append(m)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.sensor_width=36;c.data.lens=l;c.data.clip_end=9000;c.location=p;c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();s.render.filepath=a[1];bpy.ops.render.render(write_still=True)
