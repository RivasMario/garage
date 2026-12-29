"""The car's 3D files from the built Blender file of https://github.com/wkumik/xc70-garage.
    blender -b --factory-startup -Y model/xc70_work.blend -P export.py -- OUT_FOLDER
Writes base.glb, body.glb, bay.glb and under.glb: the visible objects of the collection "XC70 car", names kept.
Blender's axes (x left, y rear, z up, 1 unit = 10 cm) become the app's with "+Y up". Nothing in the Blender file is saved."""
import bpy, os, sys

out = sys.argv[sys.argv.index('--') + 1]
scene = bpy.data.scenes['XC70']
layer = scene.view_layers[0]
cars = [o for o in bpy.data.collections['XC70 car'].all_objects if o.type == 'MESH' and o.visible_get(view_layer=layer)]

def group(o):
    area, name = o.users_collection[0].name, o.name
    if area == 'wheels' or name.startswith('wheel_') and '_tyre' in name:
        return 'base'       # wheels and brakes
    if area == 'haldex' or name.startswith(('tow_bar_', 'socket_', 'exhaust_')):
        return 'under'
    if area.startswith('engine') or area == 'cooling':
        return 'bay'
    return 'body'

# the bonnet hangs on an empty object: take its parts off it, where they are, so every node in a file is a part
for o in cars:
    if o.parent:
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
cars = [o for o in cars if len(o.data.polygons)]
for key in ('base', 'body', 'bay', 'under'):
    for o in layer.objects:
        o.select_set(False, view_layer=layer)
    own = [o for o in cars if group(o) == key]
    for o in own:
        o.select_set(True, view_layer=layer)
    with bpy.context.temp_override(scene=scene, view_layer=layer):
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, key + '.glb'), export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=True, export_texcoords=False, export_normals=True, export_materials='EXPORT', export_cameras=False,
                                  export_lights=False, export_extras=False, export_animations=False)
    print('EXPORTED', key, len(own), 'objects', sum(len(p.vertices) - 2 for o in own for p in o.data.polygons), 'triangles')
