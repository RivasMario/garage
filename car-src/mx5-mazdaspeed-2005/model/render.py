"""Picture of the model.  ./b.sh model/render.py -- OUT.jpg VIEW [--sys air,coolant|all|none] [--hide obj,obj] [--only obj,obj] [--color] [--res 1400] [--crop u0,v0,u1,v1]
VIEW: 0223 0224 0216 0218 (photo cameras; adds the photo beside it) or "px,py,pz,tx,ty,tz,fov" in cm (eye, target, degrees).
--hide/--only take name prefixes (--only keeps those objects solid and drops the rest). --color paints every system in its own flat colour. Several pictures: repeat OUT VIEW with -- between, all options shared."""
import os,sys,math,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import argparse
from base import *
from cams import K
a=sys.argv[sys.argv.index('--')+1:];jobs=[]
P=argparse.ArgumentParser();P.add_argument('--sys',default='all');P.add_argument('--hide',default='');P.add_argument('--only',default='');P.add_argument('--color',action='store_true');P.add_argument('--res',type=int,default=1400);P.add_argument('--crop');P.add_argument('--samples',type=int,default=24);P.add_argument('--swap',help='blend whose objects replace the ones with the same name')
opt,rest=P.parse_known_args(a);rest=[x for x in rest if x!='--'];jobs=list(zip(rest[::2],rest[1::2]))
os_=load(SYSTEMS if opt.sys=='all' else [] if opt.sys=='none' else opt.sys.split(','))
if opt.swap:
    with bpy.data.libraries.load(opt.swap) as(a_,b_):b_.objects=list(a_.objects)
    for o in b_.objects:
        if not o or o.type!='MESH':continue
        n=o.name.split('.')[0];old=lib.col.objects.get(n)
        if old and old is not o:os_.remove(old);bpy.data.objects.remove(old)
        o.name=n;o['sys']='solids';lib.col.objects.link(o);os_.append(o)
        for sl in o.material_slots:
            m_=sl.material and sl.material.name.split('.')[0]
            if m_ in MATS:sl.material=MATS[m_]
hid=[h for h in opt.hide.split(',') if h];only=[h for h in opt.only.split(',') if h]
for o in os_:
    o.hide_render=any(o.name.startswith(h) for h in hid) or bool(only and not any(o.name.startswith(h) for h in only))
s=bpy.context.scene
if opt.color:
    CC=dict(solids=(.35,.35,.36),air=(.1,.45,.9),coolant=(.1,.75,.3),vacuum_fuel=(.95,.55,.05),oil_ps_ac=(.75,.15,.75),brake_clutch=(.9,.1,.1),wiring=(.95,.9,.1))
    for k,c in CC.items():
        m=bpy.data.materials.new('C_'+k);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
        for o in os_:
            if o.get('sys')==k:
                o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(m)
P_E=os.environ.get('ENGINE','CYCLES');s.render.engine=P_E;s.cycles.samples=opt.samples;s.cycles.use_denoising=True;s.cycles.max_bounces=4
pr=bpy.context.preferences.addons['cycles'].preferences;pr.get_devices()
for d in pr.devices:d.use=d.type=='METAL'
s.cycles.device='CPU'
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.87,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
nt=w.node_tree;lp=nt.nodes.new('ShaderNodeLightPath');bg=nt.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(.012,.013,.015,1);mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs[0],mx.inputs[0]);nt.links.new(nt.nodes['Background'].outputs[0],mx.inputs[1]);nt.links.new(bg.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
for loc,e,sz in(((-35,-45,120),260000,70),((70,30,110),90000,60),((0,-140,60),60000,80)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;ob=bpy.data.objects.new('l',l);ob.location=loc;s.collection.objects.link(ob);ob.rotation_euler=(V((0,0,-15))-V(loc)).to_track_quat('-Z','Y').to_euler()
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.clip_start=.5;cam.clip_end=1000
for out,v in jobs:
    out=os.path.abspath(out);os.makedirs(os.path.dirname(out),exist_ok=True);s.render.resolution_x=opt.res;s.render.resolution_y=opt.res*3//4
    if v in K:
        M,C,f=K[v];cam.sensor_width=36;cam.lens=36*f/1500;cam.shift_x=0;cam.shift_y=0
        co.matrix_world=Matrix.LocRotScale(V(C),Matrix((M[0],-M[1],-M[2])).transposed().to_quaternion(),None)
    else:
        q=[float(x) for x in v.split(',')];co.matrix_world=Matrix.LocRotScale(V(q[:3]),(V(q[3:6])-V(q[:3])).to_track_quat('-Z','Y'),None);cam.lens_unit='FOV';cam.angle=math.radians(q[6] if len(q)>6 else 40)
    s.render.use_border=s.render.use_crop_to_border=False
    if opt.crop:
        u0,v0,u1,v1=[float(x) for x in opt.crop.split(',')];s.render.use_border=s.render.use_crop_to_border=True;s.render.border_min_x=u0/1500;s.render.border_max_x=u1/1500;s.render.border_max_y=1-v0/1125;s.render.border_min_y=1-v1/1125
        s.render.resolution_x=int(opt.res*1500/max(u1-u0,1));s.render.resolution_y=s.render.resolution_x*3//4
    s.render.filepath=out;bpy.ops.render.render(write_still=True)
    if v in K:subprocess.run(['python3',H+'/beside.py',out,v]+([opt.crop] if opt.crop else []),check=True)
    print('PICTURE',out)
