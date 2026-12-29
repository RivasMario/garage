import sys,pickle,bpy;sys.path.insert(0,'/root/w/b')
import nb as NB
nb=pickle.load(open('/root/w/b/nb.pkl','rb'))
with bpy.data.libraries.load('/root/w/dash/x_dash.blend') as(a,b):b.objects=list(a.objects)
ob=[o for o in b.objects if o and o.type=='MESH' and o.name!='dash_radio_loom']
from mathutils import Matrix
for o in ob:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in ob:o.matrix_world=Matrix.Translation((0,9,0))@o.matrix_world
bpy.context.view_layer.update()
for o in ob:nb[o.name]=NB.tris(o)
pickle.dump(nb,open('/root/w/b/nb.pkl','wb'));print(len(nb))
