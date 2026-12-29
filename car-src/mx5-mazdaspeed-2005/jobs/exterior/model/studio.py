"""python3 studio.py out.png view files...   soft studio pictures"""
import sys,bpy
from mathutils import Vector as V
a=sys.argv;bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in a[3:]:
    with bpy.data.libraries.load(f) as (x,b):b.objects=x.objects
    for o in b.objects:
        if o:s.collection.objects.link(o)
VW={'front':((-150,-330,30),(0,-32,-41),62,(1600,900)),'back':((120,200,90),(0,-35,-40),55,(1600,900)),'side':((-210,-190,0),(-42,-36,-41),88,(1600,1000)),'under':((-60,-230,-170),(0,-35,-45),50,(1600,900))}
p,t,l,res=VW[a[2]];s.render.resolution_x,s.render.resolution_y=res;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.view_settings.view_transform='AgX'
w=s.world=bpy.data.worlds.new('w');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.43,.46,1)
def area(loc,to,sx,sy,e):
    L=bpy.data.lights.new('l','AREA');L.shape='RECTANGLE';L.size,L.size_y=sx,sy;L.energy=e;o=bpy.data.objects.new('l',L);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
area((0,-120,190),(0,-40,-40),330,90,1500000);area((-330,-150,40),(-40,-30,-40),60,220,500000);area((300,-200,60),(40,-30,-40),60,220,500000)
if a[2] in('back',):area((100,250,150),(0,-30,-40),200,100,900000)
if a[2]=='under':area((0,-200,-300),(0,-30,-50),300,100,600000)
bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-75.2));g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.5,.5,.52,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55;g.data.materials.append(m);g.hide_render=a[2]=='under'
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.sensor_width=36;c.data.lens=l;c.data.clip_end=9000;c.location=p;c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
s.render.filepath=a[1];bpy.ops.render.render(write_still=True)
