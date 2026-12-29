import bpy,json,numpy as np
D='/mnt/project-files/garage-app/incoming/wiring/interface.json';J=json.load(open(D))
with bpy.data.libraries.load('/root/w/add3/x_wiring.blend') as(a,b):b.objects=list(a.objects)
for o in b.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update();n=0
for o in b.objects:
    if o.type!='MESH':continue
    A=np.array([o.matrix_world@v.co for v in o.data.vertices]);B=[[round(float(x),2) for x in A.min(0)],[round(float(x),2) for x in A.max(0)]]
    if o.name in J['boxes'] and J['boxes'][o.name]!=B:n+=1
    J['boxes'][o.name]=B
print('changed',n,'extra',set(J['boxes'])-{o.name for o in b.objects})
F=J['fixed_places'];print(F['lock_module_plug_tail'] if isinstance(F,dict) else F)
json.dump(J,open(D,'w'),indent=1)
