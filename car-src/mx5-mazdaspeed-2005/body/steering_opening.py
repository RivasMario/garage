"""Moves the steering shaft's opening in the wall to its joint footwell.steering_shaft_boot, in the finished body.   ./b.sh body/steering_opening.py -- OLD_X,OLD_Z OUT.blend
The wall is flat there (y 52 to 54): the old opening is closed flush and the new one is cut. Writes only the object `body`; put it into parts/body.blend with next-tools/replace_in_blend.py."""
import os,sys,json,math;H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
import bpy,bmesh
from mathutils import Matrix,Vector as V
(ox,oz),out=[float(c) for c in sys.argv[-2].split(',')],sys.argv[-1]
J=json.load(open(ROOT+'/jobs/body/anchors.json'))['footwell.steering_shaft_boot'];(x,_,z),r=J['at'],J['size']/2;Y0,Y1=52.0,54.0
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(ROOT+'/parts/body.blend') as(a,b):b.objects=['body']
o=b.objects[0];bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
def disc(n,px,pz,r,y0,y1):
    m=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r,radius2=r,depth=y1-y0,matrix=Matrix.Translation((px,(y0+y1)/2,pz))@Matrix.Rotation(math.pi/2,4,'X'))
    u=bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        f.smooth=len(f.verts)==4
        for l in f.loops:l[u].uv=(l.vert.co.x*.1,l.vert.co.z*.1)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();m.materials.append(o.data.materials[0]);d=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(d);return d
bm=bmesh.new();bm.from_mesh(o.data)                          # the old opening: its wall goes, both rims are filled flush
in_=lambda v:math.hypot(v.co.x-ox,v.co.z-oz)<r+.02 and Y0-.02<v.co.y<Y1+.02
gone=[f for f in bm.faces if all(in_(v) for v in f.verts)];rim=[e for e in {e for f in gone for e in f.edges} if any(f not in gone for f in e.link_faces)] if (gone:=set(gone)) else []
print('wall faces',len(gone),'rim edges',len(rim),sorted({round(v.co.y,2) for e in rim for v in e.verts}));bmesh.ops.delete(bm,geom=list(gone),context='FACES')
new=bmesh.ops.holes_fill(bm,edges=rim,sides=0)['faces'];print('filled',len(new));u=bm.loops.layers.uv.active
for f in new:
    f.material_index=0
    for l in f.loops:l[u].uv=(l.vert.co.x*.1,l.vert.co.z*.1)
bmesh.ops.triangulate(bm,faces=new);bm.to_mesh(o.data);bm.free()
for op,d in(('DIFFERENCE',disc('hole',x,z,r,Y0-3,Y1+3)),):
    m=o.modifiers.new('m','BOOLEAN');m.operation=op;m.solver='EXACT';m.object=d;m.use_hole_tolerant=False;bpy.ops.object.modifier_apply(modifier='m');print(op,len(o.data.polygons),'faces')
bm=bmesh.new();bm.from_mesh(o.data)
near=lambda v:abs(v.co.x-(x+ox)/2)<7 and abs(v.co.z-(z+oz)/2)<7 and Y0-2<v.co.y<Y1+1
for d in(1e-4,):
    bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if near(v)],dist=d);bmesh.ops.dissolve_degenerate(bm,edges=[e for e in bm.edges if near(e.verts[0])],dist=1e-4);print('open edges',sum(len(e.link_faces)!=2 for e in bm.edges))
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(o.data);bm.free()
print([m.name for m in o.data.materials]);bpy.data.libraries.write(out,{o},fake_user=True)
