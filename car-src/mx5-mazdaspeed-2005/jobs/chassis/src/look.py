"""Pictures of chassis parts.  ./b.sh model/look.py -- KEYS OUT.jpg "ex,ey,ez,tx,ty,tz,fov" [OUT2.jpg VIEW2 ...] [--only a,b] [--hide a,b] [--res 1000] [--samples 16]
KEYS: comma separated c_<key>.blend files in work/ (missing ones are skipped)."""
import sys,os,argparse;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ch import *
a=sys.argv[sys.argv.index('--')+1:];P=argparse.ArgumentParser();P.add_argument('--only',default='');P.add_argument('--hide',default='');P.add_argument('--res',type=int,default=1000);P.add_argument('--samples',type=int,default=16)
opt,rest=P.parse_known_args(a);keys=rest[0].split(',');jobs=list(zip(rest[1::2],rest[2::2]));s=bpy.context.scene
for k in keys:
    f=f'{WORK}/c_{k}.blend'
    if not os.path.exists(f):print('missing',k);continue
    with bpy.data.libraries.load(f) as(x,y):y.objects=list(x.objects)
    for o in y.objects:
        if o and o.type=='MESH':
            s.collection.objects.link(o);n=o.name.split('.')[0]
            o.hide_render=any(n.startswith(h) for h in opt.hide.split(',') if h) or bool(opt.only) and not any(n.startswith(h) for h in opt.only.split(','))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=opt.samples;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.66,.72,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.5;cam.clip_end=3000;cam.lens_unit='FOV';L=[]
for i in range(3):l=bpy.data.lights.new('l','AREA');ob=bpy.data.objects.new('l',l);s.collection.objects.link(ob);L.append(ob)
import fcntl,time
def slot():                                             # at most two renders at a time: four cores, many modelers
    while 1:
        for i in(0,1):
            f=open(f'{WORK}/render{i}.lock','w')
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);return f
            except OSError:f.close()
        time.sleep(.3)
for out,v in jobs:
    lock=slot()
    q=[float(x) for x in v.split(',')];e,t=V(q[:3]),V(q[3:6]);d=(e-t).length;f=(t-e).normalized();r=f.cross(V((0,0,1))).normalized();u=r.cross(f)
    co.matrix_world=Matrix.LocRotScale(e,f.to_track_quat('-Z','Y'),None);cam.angle=math.radians(q[6] if len(q)>6 else 35)
    for ob,p,k in zip(L,(e-r*d*.7+u*d*.8,e+r*d*.9+u*d*.1,t-f*d*.6+u*d*1.1),(1,.45,.9)):ob.location=p;ob.data.size=d*.6;ob.data.energy=k*d*d*9;ob.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
    out=os.path.abspath(out);os.makedirs(os.path.dirname(out),exist_ok=True);s.render.resolution_x=opt.res;s.render.resolution_y=opt.res*3//4;s.render.filepath=out;bpy.ops.render.render(write_still=True);print(out);lock.close()
