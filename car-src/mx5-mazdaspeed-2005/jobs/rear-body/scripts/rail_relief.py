"""Shortens the hidden front end of the rear frame rails (their shape there is an estimate) so that the panel behind the seats can be reached from the wheel arch:
nuts and back-up plates of a roll bar go there. ./b.sh jobs/rear-body/scripts/rail_relief.py   reads and saves jobs/rear-body/x_rear_trunk.blend"""
import os,sys;SRC=os.path.abspath(__file__).rsplit('/jobs/',1)[0];sys.path.insert(0,SRC+'/model')
import bpy,csg
from tex_here import tex_here
FILE=f'{SRC}/jobs/rear-body/x_rear_trunk.blend';bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(FILE) as(a,b):b.objects=a.objects
col=bpy.context.scene.collection;ALL=list(b.objects)
for o in ALL:col.objects.link(o)
for s,n in((1,'rear_frame_rail_left'),(-1,'rear_frame_rail_right')):
    o=bpy.data.objects[n];x0,x1=sorted((s*56.2,s*67));g=csg.M.cube((x1-x0,4.2,6.0)).translate((x0,200.4,-32.0))
    t=csg.make('tool',g,'x',col,{'x':o.data.materials[0]});m=o.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=t;dep=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep);o.modifiers.clear();k=len(o.data.polygons);o.data=me;me.name=n;me.set_sharp_from_angle(angle=.6);bpy.data.objects.remove(t);print(n,k,'->',len(me.polygons),'faces')
tex_here();bpy.data.libraries.write(FILE,set(ALL),compress=True)
