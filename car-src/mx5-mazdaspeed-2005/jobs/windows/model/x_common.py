"""Start and end of every door script. One script = one file in work/. Only objects made with add()/keep() are saved."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg
from door_shape import *
C=csg;SC=bpy.context.scene.collection
# door materials (rgb 0-255). Reuse these and the ones in base.py: rubber, plastic, steel, zinc, alu, cast, clamp, dark, metalblk, connector, bore, loom, yellow
mat('d_paint',(88,87,97),.30,.6,'cast',.03,uvs=.1,coat=.8);mat('d_inner',(98,102,108),.42,.45,'cast',.06,uvs=.1,coat=.3)
mat('d_glass',(120,140,134),.05,0,alpha=.30);mat('d_trim',(34,35,37),.62,0,'rubber',.55,uvs=.12);mat('d_vinyl',(42,43,46),.55,0,'crinkle',.35,uvs=.5);mat('d_hard',(26,27,29),.5,0,'rubber',.2,uvs=.2)
mat('d_screen',(196,204,206),.35,0,alpha=.38);mat('d_butyl',(16,16,17),.8);mat('d_felt',(24,24,25),.95,0,'rubber',.4,uvs=.6);mat('d_nylon',(222,220,208),.45,0,'rubber',.05,uvs=.4);mat('d_silver',(168,170,172),.35,.7)
mat('d_grease',(196,170,96),.25,0,alpha=.8);mat('d_motor',(74,76,78),.45,.6,'cast',.2,uvs=.3)
KEEP={}
def add(name,g,mt,ang=36,origin=None):
    "exact solid (csg) -> object. origin: the point it turns about or is joined at"
    o=C.make(name,g,mt,SC,MATS,ang);return keep(o,origin)
def keep(o,origin=None):
    if origin is not None:
        q=V(origin);o.data.transform(Matrix.Translation(-q));o.location=q
    KEEP[o.name]=o;return o
def save(key):
    n=0
    for o in KEEP.values():
        if not o.data.uv_layers:cubeuv(o)
        n+=len(o.data.polygons)
        if any(len(p.vertices)>3 for p in o.data.polygons):
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    t=sum(len(o.data.polygons) for o in KEEP.values())
    bpy.data.libraries.write(f'{WORK}/x_{key}.blend',set(KEEP.values()),fake_user=True)
    for o in sorted(KEEP.values(),key=lambda o:-len(o.data.polygons)):print(f'  {o.name:34} {len(o.data.polygons):6} tris')
    print('SAVED',key,len(KEEP),'objects',t,'tris')
