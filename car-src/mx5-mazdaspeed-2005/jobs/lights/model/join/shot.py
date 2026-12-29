"""python3 shot.py OUT.jpg WIDTHcm 'x,y,z' 'dir' [hide names,] : small render of the joined sets"""
import bpy,sys,math;from mathutils import Vector as V
out,w,c,d=sys.argv[1:5];hide=sys.argv[5].split(',') if len(sys.argv)>5 else [];more=sys.argv[6:]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for f in['/root/pl/z4/i/work/x_power.blend','/root/pl/z4/i/work/x_lights.blend','/root/pl/z4/i/work/x_grommet.blend']+more:
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o.type=='MESH' and not o.name.startswith(tuple(h for h in hide if h)) :s.collection.objects.link(o)
c=V(map(float,c.split(',')));d=V(map(float,d.split(','))).normalized()
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1.1
l=bpy.data.lights.new('l','SUN');l.energy=3;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(d+V((.3,.2,.6))).to_track_quat('Z','Y').to_euler();s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=float(w);co=bpy.data.objects.new('c',cam);co.location=c+d*60;co.rotation_euler=d.to_track_quat('Z','Y').to_euler();cam.clip_end=400;s.collection.objects.link(co);s.camera=co
s.render.resolution_x=900;s.render.resolution_y=600;s.render.image_settings.file_format='JPEG';s.render.filepath=out;bpy.ops.render.render(write_still=True)
