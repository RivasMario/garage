import bpy,bmesh,sys;from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);G={}
for k in('unit','column'):
    with bpy.data.libraries.load(f'/tmp/g/work/cl_{k}.blend') as(a,b):b.objects=a.objects
    G[k]=[]
    for o in b.objects:
        bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in b.objects:
        if o.type!='MESH':continue
        M=o.matrix_world;v=[M@q.co for q in o.data.vertices];G[k].append((o.name,v,BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons]),o))
for n,v,t,o in G['column']:
    for n2,v2,t2,o2 in G['unit']:
        x=t.overlap(t2)
        if x:
            c=[o.matrix_world@o.data.polygons[i].center for i,_ in x];print('MEETS',n,n2,len(x),[(round(min(q[k] for q in c),1),round(max(q[k] for q in c),1)) for k in range(3)])
        else:
            d=min((t.find_nearest(q)[3] for q in v2[::3]),default=9)
            if d<.4:print('gap',n,n2,round(d,2))
