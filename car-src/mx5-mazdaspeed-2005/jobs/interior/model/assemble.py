"""Collects out/*.blend into x_interior.blend, adds the passenger's side as mirrored objects (name + _r), writes anchors.json entries that exist."""
import bpy,json,os,sys
C=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
G='seat_cover seat_frame belts carpet side_trim windshield_trim parking_brake'.split()
ONE={'trim_carpet','trim_carpet_fasteners','trim_floor_mat','trim_floor_mat_r','trim_rear_mat','trim_rear_mat_fasteners','trim_header','trim_mirror','trim_map_light','trim_hbrake','trim_hbrake_bolts','trim_hbrake_boot'}
n=0
for g in G:
    with bpy.data.libraries.load(f'{C}/out/{g}.blend') as(a,b):b.objects=a.objects
    for o in b.objects:
        if g=='parking_brake':o.location.y-=4         # lever 4 further forward than modeled
        if g=='windshield_trim':o.location.y+=1.9      # the outer body moved back 1.9 after these were modeled
        s.collection.objects.link(o)
        if o.name in('trim_front_side_r','trim_quarter_r'):o.location.x*=-1;o.scale=(-1,1,1);continue      # own mesh: no fuse box opening, way of the battery cable
        if o.name in ONE or o.name in('trim_front_side','trim_quarter'):continue
        r=bpy.data.objects.new(o.name+'_r',o.data);s.collection.objects.link(r);l=o.location;r.location=(-l.x,l.y,l.z);r.scale=(-1,1,1);r.rotation_euler=(0,0,0)
        assert max(map(abs,o.rotation_euler))<1e-6 and tuple(o.scale)==(1,1,1),o.name
import re
for col in(bpy.data.images,bpy.data.materials):
    for m in list(col):
        k=re.sub(r'\.\d{3}$','',m.name)
        if k!=m.name and k in col:m.user_remap(col[k]);col.remove(m)
for o in s.objects:o.data.calc_loop_triangles();n+=len(o.data.loop_triangles)
print(len(s.objects),'objects',n,'triangles on show;',sum(len(m.loop_triangles) for m in bpy.data.meshes),'in the file',[i.name+str(tuple(i.size)) for i in bpy.data.images])
import numpy as np
r=bpy.data.objects['trim_visor_label_r'];r.data=r.data.copy();u=r.data.uv_layers[0].data;q=np.empty(len(u)*2);u.foreach_get('uv',q);q[::2]=q[::2].min()+q[::2].max()-q[::2];u.foreach_set('uv',q)          # print on the passenger's side must not be mirrored
r=bpy.data.objects['belt_buckle_r'];r.data=me=r.data.copy();mk=[i for i,m in enumerate(me.materials) if m.name=='markw'];F=[p for p in me.polygons if p.material_index in mk];I=sorted({i for p in F for i in p.vertices})
assert F and not any(set(p.vertices)&set(I) for p in me.polygons if p.material_index not in mk)
X=np.array([me.vertices[i].co for i in I]);c=(X.max(0)+X.min(0))/2;w=np.linalg.svd(X-X.mean(0),full_matrices=False)[2][0];m=(X-c)@w;m-=(m.max()+m.min())/2;X=X-2*np.outer(m,w)
for i,x in zip(I,X):me.vertices[i].co=x
import bmesh;b=bmesh.new();b.from_mesh(me);b.faces.ensure_lookup_table();bmesh.ops.reverse_faces(b,faces=[b.faces[p.index] for p in F]);b.to_mesh(me);b.free()
for o in s.objects:                      # shading order: seats off first, then trim and mats, then carpet
    q=o.name;k=3 if q.startswith(('seat_','belt_buckle')) else 2 if q.startswith(('trim_scuff','trim_quarter','trim_front_side','trim_floor_mat','trim_rear_mat','trim_hbrake_boot')) else 1 if q.startswith('trim_carpet') else 0
    if k:o['late']=k
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=C+'/x_interior.blend',compress=True)
