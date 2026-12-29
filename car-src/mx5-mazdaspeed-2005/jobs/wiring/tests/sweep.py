"""the lock module's way out: what it meets. sweep.py [y1 y2 z2], as in the step of the central locking job: y +4, then y +6 z -5"""
import sys;Y1,Y2,Z2=map(float,sys.argv[1:4]) if len(sys.argv)>3 else (4,6,-5)
import sys,bpy,numpy as np,pickle;sys.path.insert(0,'/root/w/b')
import nb as NB
from mathutils.bvhtree import BVHTree
v,t=NB.stage2(pickle.load(open('/root/w/b/nb.pkl','rb')))['lock_module'];M={}
for f in('a/x_wiring_parts','b/x_wiring_wires'):
    with bpy.data.libraries.load(f'/root/w/{f}.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();M[o.name]=NB.tris(o)
c=(v.min(0)+v.max(0))/2
for k,(a,b) in M.items():
    B=BVHTree.FromPolygons(a.tolist(),b.tolist());h=0;hm=0
    for i in range(41):
        q=i/20;d=np.array([0,Y1*q,0]) if q<1 else np.array([0,Y1+(Y2-Y1)*(q-1),Z2*(q-1)])
        x=B.overlap(BVHTree.FromPolygons((v+d).tolist(),t.tolist()));h+=bool(x)
        if x:p=a[b[[i for i,_ in x]]].reshape(-1,3);at=(round(q,2),p.min(0).round(1).tolist(),p.max(0).round(1).tolist())
        g=c+(v-c)*(1+1.0/(v.max(0)-v.min(0)));hm+=bool(B.overlap(BVHTree.FromPolygons((g+d).tolist(),t.tolist())))
    if h or hm:print(k,'hit in',h,'of 41 steps; with 0.5 cm of room round it',hm,at if h else '')
print('done')
