"""Cuts the fuel tank cover out of the shelf behind the seats: a loose panel on a welded lip, with its bolts. Run once on the finished file:
  ./b.sh jobs/rear-body/scripts/tank_cover.py [FILE.blend]        reads and saves jobs/rear-body/x_rear_floor.blend
Outline and bolt places are estimates (the manual only shows that the panel comes off)."""
import os,sys,math;SRC=os.path.abspath(__file__).rsplit('/jobs/',1)[0];sys.path.insert(0,SRC+'/model')
import bpy,numpy as np,csg
from csg import M,union,cut,rod,rev
import manifold3d as mf
from tex_here import tex_here
FILE=f'{SRC}/jobs/rear-body/x_rear_floor.blend';bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(sys.argv[-1] if sys.argv[-1].endswith('.blend') else FILE) as(a,b):b.objects=a.objects
S=bpy.data.objects;col=bpy.context.scene.collection;body=S['rear_bulkhead'];ALL=list(b.objects)
for o in ALL:col.objects.link(o)
if 'fuel_tank_cover' in S:raise SystemExit('already cut')
ZT,TH=-14.35,.25                                       # top of the shelf, sheet
X1,Y0,Y1=52.5,201.3,224.2;GAP=.15                      # half width, front and rear edge of the cover, gap round it
BOLTS=[(x,202.35) for x in(-46,-24,24,46)]+[(x,223.1) for x in(-42,-21,21,42)]+[(x,209.5) for x in(-51.3,51.3)]
def plate(d,z0,z1,r=1.5):
    c=mf.CrossSection.square((2*(X1-r+d),Y1-Y0-2*r+2*d)).translate((-X1+r-d,Y0+r-d)).offset(r,mf.JoinType.Round,2,32);return c.extrude(z1-z0).translate((0,0,z0))
box=lambda a,b:M.cube(tuple(float(q-p) for p,q in zip(a,b))).translate(tuple(float(v) for v in a))
MATS={m.name.split('.')[0]:m for m in bpy.data.materials}
def tool(g,mat):o=csg.make('tool',g,'x',col,{'x':mat});return o
def boolean(o,g,op):
    t=tool(g,o.data.materials[0]);m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.solver='EXACT';m.object=t;dep=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep);o.modifiers.clear();o.data=me;me.set_sharp_from_angle(angle=.6);bpy.data.objects.remove(t)
cover=body.copy();cover.data=body.data.copy();cover.name='fuel_tank_cover';col.objects.link(cover)
holes=union([rod((x,y,-20),(x,y,-10),.36,16) for x,y in BOLTS])
boolean(cover,plate(0,ZT-1.4,ZT+.6)-holes,'INTERSECT')
boolean(body,plate(GAP,ZT-1.5,ZT+.7),'DIFFERENCE')
zl=ZT-TH-.004;lip=plate(1.1,zl-.2,zl+.02)-plate(-2.1,zl-1,zl+1)          # welded under the edge of the shelf, the cover lies on it
lip=lip-union([box((s*49-6,217,-20),(s*49+6,240,-10)) for s in(-1,1)])          # open at the rear corners
lip=lip-box((-60,Y0-3,-20),(60,Y0-.62,-10))
lip=lip-union([rod((x,y,-20),(x,y,-10),.3,14) for x,y in BOLTS]);boolean(body,lip,'UNION')
g=[]
for x,y in BOLTS:
    p=(x,y,ZT);g.append(union([rev([(0,-.01),(.72,-.01),(.72,.13),(.6,.16),(0,.16)],p,(0,0,1),24),rod((x,y,ZT+.1),(x,y,ZT+.55),.577,6),rod((x,y,ZT+.05),(x,y,ZT-1.4),.29,12,.27)]))
b=csg.make('fuel_tank_cover_bolts',union(g),'zinc',col,MATS);b['sys']='solids'
from bmesh import new
for o in(body,cover,b):
    o.data.name=o.name;q=new();q.from_mesh(o.data);v=np.array([x.co[:] for x in q.verts]);print(o.name,len(o.data.polygons),v.min(0).round(2),v.max(0).round(2),'open edges',sum(not e.is_manifold for e in q.edges));q.free()
tex_here();bpy.data.libraries.write(FILE,{*ALL,cover,b},compress=True)
