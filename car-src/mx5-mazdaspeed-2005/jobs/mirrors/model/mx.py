"""Shared start for the power mirror: frame, constants, materials, build / save / picture helpers. cm.
M frame = axes parallel to the car, origin in the middle of the oval pad on the door. place() puts it on the driver's door."""
import os,sys,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from base import *
import csg
from csg import M as Man
ORIGIN=V((78.2,121.0,.58))                          # pad middle in car axes: incoming/power-windows/interface.json
N=V((.24,0,.971)).normalized();PV=V((.35,0,2.2));PA=N
PAD=(9.0,4.2);SCREWS=[V((0,-3.3,0)),V((0,3.3,0))];CABLE_D=2.4
GC=V((11.6,2.9,7.4));GN=V((-.10,.99,.05)).normalized()
GV=(V((0,0,1))-GN*GN.z).normalized();GU=GN.cross(GV);GU=GU if GU.x>0 else -GU      # u outboard, v up in the glass plane
def g(u,v,w=0):
    "point in M: u outboard, v up, w towards the driver (out of the glass), from the middle of the glass face"
    return GC+GU*u+GV*v+GN*w
BC=GC-GN*1.7;AC=GC-GN*3.0;PINS={'outer':(2.6,0),'lower':(0,-2.6)}
_K=[(-8.05,4.2),(-7.3,4.95),(-5.5,5.05),(-2.5,4.85),(.8,4.3),(3.8,3.3),(6.3,1.9),(7.9,.35),(8.4,-1.2),(7.9,-2.7),(6.4,-3.75),(4,-4.4),(0,-4.85),(-4,-5.05),(-6.6,-5.0),(-7.7,-4.3),(-8.25,-2.2),(-8.4,1.0)]
def ring(P,n=8):
    P=[np.array(p,float) for p in P];o=[];k=len(P)
    for i in range(k):
        a,b,c,d=P[i-1],P[i],P[(i+1)%k],P[(i+2)%k]
        for j in range(n):t=j/n;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o
GLASS=ring(_K,6)                                     # closed outline (u,v), 16.8 x 10.1
mat('paint',(134,132,138),.34,.6,coat=.5);mat('mirror',(214,220,226),.03,1);mat('nylon',(204,209,204),.42,0,'rubber',.1,uvs=.3);mat('cream',(214,204,168),.5,0,'rubber',.12,uvs=.3);mat('wirebrown',(122,82,54),.45);mat('wireblue',(48,104,180),.45);mat('wiregreen',(96,170,120),.45);mat('foam',(30,30,32),.95,0,'cast',.8,uvs=.4);mat('sheath',(22,22,24),.42)
newmat=mat;OBS=[]
def fresh():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def make(name,geo,m='plastic',origin=None,ang=36):
    "manifold solid -> object with finished normals and uv; csg.paint marks pieces with another material"
    o=csg.make(name,geo,m,bpy.context.scene.collection,MATS,ang)
    if origin is not None:
        d=V(origin);o.data.transform(Matrix.Translation(-d));o.location=d
    OBS.append(o);return o
def check():
    bad=0;tot=0
    for o in OBS:
        b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);op=sum(len(e.link_faces)!=2 for e in b.edges);t=sum(len(f.verts)-2 for f in b.faces);b.free();tot+=t;bad+=op>0
        print(f'{o.name:28s} {t:6d} tris {"closed" if not op else "OPEN EDGES %d"%op} origin {tuple(round(c,2) for c in o.location)}')
    print('TOTAL',tot,'tris,',bad,'open')
def save(letter):
    f=WORK+f'/mirror_{letter}.blend';os.makedirs(WORK,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=f,copy=True,compress=True);print('SAVED',f)
def bring(letter):
    "append another modeler's finished objects, for pictures and fit checks"
    f=WORK+f'/mirror_{letter}.blend'
    if not os.path.exists(f):return []
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    return b.objects
def shot(out,eye,target,fov=30,w=800,h=600,samples=14,only=None,hide=()):
    "studio picture in the M frame. only / hide = object name prefixes"
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5
    if not s.world:
        W_=bpy.data.worlds.new('w');s.world=W_;W_.use_nodes=True;W_.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.92,1);W_.node_tree.nodes['Background'].inputs[1].default_value=.6
        for loc,e,sz in(((40,30,45),42000,26),((-35,45,25),26000,22),((10,-50,30),30000,30),((0,20,-35),9000,24)):
            l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;o=bpy.data.objects.new('_l',l);o.location=loc;o.rotation_euler=(V((8,0,6))-V(loc)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
        s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';c=bpy.data.cameras.new('c');co=bpy.data.objects.new('_c',c);s.collection.objects.link(co);s.camera=co;c.clip_start=.1;c.clip_end=500
    for o in bpy.data.objects:
        if o.type=='MESH':o.hide_render=any(o.name.startswith(x) for x in hide) or bool(only and not any(o.name.startswith(x) for x in only))
    co=s.camera;eye=V(eye);co.matrix_world=Matrix.LocRotScale(eye,(V(target)-eye).to_track_quat('-Z','Y'),None);co.data.lens_unit='FOV';co.data.angle=math.radians(fov)
    os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True);s.render.resolution_x=w;s.render.resolution_y=h;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True);print('PICTURE',out)
def gprism(outline,w0,w1,bev=0):
    "solid between two planes parallel to the glass: outline [(u,v)], from w0 to w1 (w = towards the driver, 0 = glass face)"
    return csg.prism([(v,u) for u,v in outline],w1-w0,g(0,0,w0),GN,GV,bev)
def grow(outline,d):
    "outline moved outward by d"
    import manifold3d as m3
    c=csg.cs(outline).offset(d,m3.JoinType.Round,2,48);P=c.to_polygons();return [tuple(q) for q in max(P,key=len)]
