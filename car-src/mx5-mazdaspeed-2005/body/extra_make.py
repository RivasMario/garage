"""TEST ONLY: outer panels, door and undertray of the neighbours in one file, so that fit.py, look.py and occ.py see them"""
import glob,bpy,os,pickle,numpy as np,sys
R='/root/s';IN='/mnt/project-files/garage-app/incoming/';bpy.ops.wm.read_factory_settings(use_empty=True)
def take(f,keep,d=(0,0,0)):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    n=0
    for o in list(b.objects):
        if not o or o.type!='MESH':
            continue
        k=o.name.split('.')[0]
        if not k.startswith(keep):continue
        w=(o.parent.matrix_basis@o.matrix_basis if o.parent else o.matrix_basis).copy();c=o.data.copy();o.name='zz';q=bpy.data.objects.new(k,c);q.matrix_world=w;q.location=[x+y for x,y in zip(q.location,d)];bpy.context.scene.collection.objects.link(q);q.name=k;n+=1
    print(f.split('/')[-2],n)
take(IN+'exterior/x_exterior.blend',('hood','front_fender','cowl_grille','windshield','wiper','bumper_beam','front_bumper','side_step'))
take(IN+'power-windows/x_door.blend',('door_shell','door_hinge','door_check','door_grommet'))
take(IN+'undertray/x_undertray.blend',('tray',),(0,-3.8,0))
take(IN+'parts/headlamps/headlamps.blend',('headlamp',))
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:print(o.name,len(o.data.polygons),[float(round(x,1)) for x in np.array([o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]).min(0)],[float(round(x,1)) for x in np.array([o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]).max(0)])
bpy.data.libraries.write(R+'/work/extra.blend',set(bpy.context.scene.objects),fake_user=True)

# all neighbours as triangles for /tmp/occ2.py
D={}
def tri(o):
    m=o.data;m.calc_loop_triangles();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',t);w=np.array(o.matrix_world);return v.reshape(-1,3)@w[:3,:3].T+w[:3,3],t.reshape(-1,3)
for o in bpy.context.scene.objects:D[o.name]=tri(o)
for f in glob.glob(R+'/work/s*.blend'):
    if f.endswith(('first.blend','v1.blend')):continue
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o and o.type=='MESH':
            bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();D.setdefault(o.name.split('.')[0],tri(o))
pickle.dump(D,open(R+'/work/neigh.pkl','wb'));print(len(D))
