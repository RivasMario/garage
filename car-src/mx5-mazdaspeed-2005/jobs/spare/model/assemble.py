"""Trunk mat, and everything of this folder in one file.
Run (from model-src): python3 jobs/spare/model/x_spare_wheel.py; python3 jobs/spare/model/x_spare_tools.py; python3 jobs/spare/model/assemble.py
Reads work/x_spare_wheel.blend, work/x_spare_tools.blend and jobs/rear-body/x_rear_trunk.blend, writes work/x_spare.blend. World cm.
The mat is an estimate: carpet that lies on the trunk floor and on what is stowed under it, between the battery and the pocket on the driver's side."""
import os,sys;SRC=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));sys.path.insert(0,SRC+'/model')
from base import *
import manifold3d as m3
from csg import M
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter,grey_dilation
from tex_here import tex_here
FRONT,REAR,SIDE=234.0,315.6,45.6                          # edges: y, y, |x|
R=4.0;T=.5;GAP=.12;STEP=.8                                # corner radius, thickness, air above the highest points, grid
UNDER=('spare_wheel','spare_tire','spare_valve','spare_hold_down','spare_jack','spare_jack_wing_bolt','spare_jack_handle')
CLAMP=((-49,-40.2,286.2,290.4),-25.2)                     # battery hold-down bolt and rod on the rail (jobs/power): x, x, y, y and their top
def load(f,names=None):
    with bpy.data.libraries.load(f) as(a,b):b.objects=[n for n in a.objects if names is None or n in names]
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    return list(b.objects)
def carpet(obs):
    x=np.arange(-SIDE,SIDE+.01,.4);y=np.arange(FRONT,REAR+.01,.4);H=np.full((len(y),len(x)),-60.)
    for o in obs:
        v=[o.matrix_world@q.co for q in o.data.vertices];B=BVHTree.FromPolygons(v,[p.vertices[:] for p in o.data.polygons])
        lo=[min(q[i] for q in v)-.5 for i in(0,1)];hi=[max(q[i] for q in v)+.5 for i in(0,1)]
        for i in np.nonzero((y>lo[1])&(y<hi[1]))[0]:
            for j in np.nonzero((x>lo[0])&(x<hi[0]))[0]:
                h=B.ray_cast(V((x[j],y[i],0)),V((0,0,-1)))[0]
                if h:H[i,j]=max(H[i,j],h.z)
    (x0,x1,y0,y1),h=CLAMP;H[np.ix_((y>y0)&(y<y1),(x>x0)&(x<x1))]=h
    need=grey_dilation(H,size=(3,3));Z=np.maximum(need,-31);Z=gaussian_filter(grey_dilation(Z,size=(21,21)),6,mode='nearest')          # stiff: bridges the gaps
    for _ in range(12):Z=gaussian_filter(np.maximum(Z,need),2,mode='nearest')
    Z+=max(0,float((need-Z).max()))+GAP;print('mat stands',round(float((Z-need).min()),2),'to',round(float(np.percentile(Z-need,50)),2),'above what is under it')
    k=round(STEP/.4);x,y,Z=x[::k],y[::k],Z[::k,::k];n,m=Z.shape;Y,X=np.meshgrid(y,x,indexing='ij');v=np.vstack([np.c_[X.ravel(),Y.ravel(),Z.ravel()+T],np.c_[X.ravel(),Y.ravel(),Z.ravel()]]);o=n*m
    I=np.arange((n-1)*m).reshape(n-1,m)[:,:-1].ravel();top=np.vstack([np.c_[I,I+1,I+m+1],np.c_[I,I+m+1,I+m]]);E=np.r_[np.arange(m),np.arange(1,n)*m+m-1,(n-1)*m+np.arange(m-2,-1,-1),np.arange(n-2,0,-1)*m];S=np.roll(E,-1)
    g=M(m3.Mesh64(v,np.vstack([top,top[:,::-1]+o,np.c_[E,E+o,S+o],np.c_[E,S+o,S]]).astype('uint64')));assert g.volume()>0
    a,b=x[-1]-R,y[-1]-R;plan=m3.CrossSection.batch_hull([m3.CrossSection.circle(R,32).translate((sx*a,q)) for sx in(1,-1) for q in(y[0]+R,b)]).extrude(80).translate((0,0,-70))
    return (g^plan).simplify(.035)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);mine=load(WORK+'/x_spare_wheel.blend')+load(WORK+'/x_spare_tools.blend');tr=load(SRC+'/jobs/rear-body/x_rear_trunk.blend',['trunk_floor']);bpy.context.view_layer.update()
    lib.col=bpy.context.scene.collection;mat('sp_carpet',(38,38,40),1.0,0,'cast',.9,uvs=.5)
    v,t=(lambda q:(np.array(q.vert_properties)[:,:3],np.array(q.tri_verts)))(carpet([o for o in mine if o.name in UNDER]+tr).to_mesh64())
    me=bpy.data.meshes.new('spare_trunk_mat');me.from_pydata(v.tolist(),[],t.tolist());me.materials.append(MATS['sp_carpet']);me.polygons.foreach_set('use_smooth',[True]*len(t));me.set_sharp_from_angle(angle=.8)
    uv=me.uv_layers.new(name='UVMap').data
    for l in me.loops:p=me.vertices[l.vertex_index].co;uv[l.index].uv=(p.x*.5,p.y*.5)
    # chocks for the wheel diagonally opposite: work on the driver's side blocks the passenger's side, so the names are the other way round
    ch=load(SRC+'/jobs/jacking/x_jacking.blend',['chocks_front','chocks_rear'])
    for q in ch:
        k=q.name;q.name='diagonal_'+k;q.location.x*=-1;q.scale.x*=-1;r=bpy.data.objects.new(q.name+'_r',q.data);lib.col.objects.link(r);r.location=q.location;r.location.x*=-1;r.rotation_euler=q.rotation_euler;r.scale=(-q.scale.x,q.scale.y,q.scale.z);mine+=[q,r]
        for i in(q,r):i['sys']='spare';i['alone']=q.data.name
    o=bpy.data.objects.new('spare_trunk_mat',me);lib.col.objects.link(o);o['sys']='spare';o['alone']=o.name;mine.append(o);print('mat',len(t),'triangles, z',v[:,2].min().round(1),v[:,2].max().round(1))
    bpy.data.objects.remove(tr[0]);tex_here();bpy.data.libraries.write(WORK+'/x_spare.blend',set(mine),fake_user=True,compress=True);print(len(mine),'objects')
