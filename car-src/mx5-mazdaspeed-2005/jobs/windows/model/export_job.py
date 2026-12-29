import bpy,sys
f,o=sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene.collection
with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects[:]
O=[x for x in b.objects if x and x.type=='MESH']
for x in O:
    C.objects.link(x);x.location*=.1;x.scale=[s*.1 for s in x.scale];x.hide_viewport=x.hide_render=False
    for k in list(x.keys()):del x[k]
for m in {s.material for x in O for s in x.material_slots if s.material}:
    nt=m.node_tree;P=nt.nodes.get('Principled BSDF')
    if not P or any(n.type=='VERTEX_COLOR' for n in nt.nodes):continue
    i=P.inputs['Base Color'];mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;v=nt.nodes.new('ShaderNodeVertexColor')
    if i.links:nt.links.new(i.links[0].from_socket,mx.inputs[6])
    else:mx.inputs[6].default_value=i.default_value
    nt.links.new(v.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],i)
bpy.ops.export_scene.gltf(filepath=o,export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print(len(O))
