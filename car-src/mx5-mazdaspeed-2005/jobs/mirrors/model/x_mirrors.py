"""Both power mirrors and the mirror switch: joins the three part files into work/x_mirrors.blend. cm, axes of the bay.
python3 model/mirror_a.py && python3 model/mirror_b.py && python3 model/mirror_c.py && python3 model/x_mirrors.py
then  python3 model/export_area.py -- mirrors - 24
The passenger's mirror is the driver's as mirrored objects (_r) that share the meshes."""
from mx import *
import math
from mathutils import Matrix,Vector
FOLD=('mirror_housing','mirror_arm','mirror_actuator','mirror_actuator_screws','mirror_pin_outer','mirror_pin_lower','mirror_pivot_plate','mirror_pivot_screw','mirror_glass_holder','mirror_glass','mirror_head_wires')
SINGLE=('mirror_switch','mirror_switch_knob','mirror_switch_connector')
SWITCH=(1.9,-4.6,-2.15)   # modeled at 16.6, 80, -10.9; the opening in the dash is at 18.5, 75.4, -13.05 (center-trim)
fresh();obs=[o for l in 'abc' for o in bring(l) if o and o.type=='MESH'];F=Matrix.Diagonal((-1,1,1,1))
bpy.context.view_layer.update()   # appended parts carry their own placement, read it only now
for o in obs:
    # one material per name, whatever file it came from
    for s in o.material_slots:
        n=s.material.name.split('.')[0]
        if n in MATS:s.material=MATS[n]
    if o.name in SINGLE:o.matrix_world=Matrix.Translation(SWITCH)@o.matrix_world;continue
    o.matrix_world=Matrix.Translation(ORIGIN)@o.matrix_world
    o['late']=3 if o.name.startswith('mirror_glass') else 2 if o.name in('mirror_pivot_plate','mirror_pivot_screw') else 1 if o.name in FOLD or o.name.startswith('mirror_screw') else 0
    r=bpy.data.objects.new(o.name+'_r',o.data);bpy.context.scene.collection.objects.link(r);r.matrix_world=F@o.matrix_world;r['late']=o['late']
# the glass and its holder once more, taken off and turned over, so that the clips can be looked at (spare parts in the app)
GCW=Vector((89.8,123.9,7.98));GN=Vector((-.1,.994,.05)).normalized();UP=Vector((.005,-.05,.999)).normalized()
TURN=Matrix.Translation(GCW+GN*14+UP*2)@Matrix.Rotation(math.pi,4,UP)@Matrix.Translation(-GCW);bpy.context.view_layer.update()
for n in('mirror_glass','mirror_glass_holder'):
    o=bpy.data.objects[n]
    for e,m in(('',TURN@o.matrix_world),('_r',F@TURN@o.matrix_world)):
        c=bpy.data.objects.new(n+'_off'+e,o.data);bpy.context.scene.collection.objects.link(c);c.matrix_world=m;c['late']=4
bpy.context.view_layer.update();names=sorted(o.name for o in bpy.data.objects);assert not any('.' in n for n in names),names
for o in list(bpy.data.materials):
    if not o.users:bpy.data.materials.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=WORK+'/x_mirrors.blend',copy=True,compress=True);print('SAVED',len(names),'objects',[n for n in names if not n.endswith('_r')])
