"""lower side of the outside's soft top as a height map -> work/skin.npz (z of the lowest surface over x, y)"""
import bpy,os,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));bpy.ops.wm.open_mainfile(filepath=R+'/work/x_exterior.blend')
o=bpy.data.objects['soft_top'];mw=o.matrix_basis;b=BVHTree.FromPolygons([mw@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
xs=np.arange(0,62.01,1.);ys=np.arange(130,152.01,.2);Z=np.full((len(xs),len(ys)),99.)
for i,x in enumerate(xs):
    for j,y in enumerate(ys):
        h=b.ray_cast(V((x+.013,y+.007,20)),V((0,0,1)),40)
        if h[0]:Z[i,j]=h[0].z
np.savez(R+'/work/skin.npz',xs=xs,ys=ys,Z=Z)
for x in (0,20,40,45,50,55,58,61):print(x,[(round(float(ys[j]),1),round(float(Z[x,j]),1)) for j in range(20,111,8)])
# rear side of the windshield frame: the y of its rearmost surface over x, z
o=bpy.data.objects['windshield_frame'];mw=o.matrix_basis;b=BVHTree.FromPolygons([mw@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
zs=np.arange(32,47.01,.2);Yr=np.full((len(xs),len(zs)),0.)
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        h=b.ray_cast(V((x+.013,142,z+.007)),V((0,-1,0)),12)
        if h[0]:Yr[i,j]=h[0].y
np.savez(R+'/work/skin.npz',xs=xs,ys=ys,Z=Z,zs=zs,Yr=Yr)
for x in (0,20,40,45,50):print(x,[(round(float(zs[j]),1),round(float(Yr[x,j]),1)) for j in range(0,len(zs),4)])
