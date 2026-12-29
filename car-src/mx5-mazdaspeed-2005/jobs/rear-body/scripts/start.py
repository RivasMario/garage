"""Start of every part file in rear/:  from start import *  ...  save('crossmember',[objects])"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/model')
from base import *
import csg,manifold3d as m3
from csg import M,rod,prism,rev,pipe,loft,cut,union,ball,paint
from rear_if import *
from anchors import at,axis,size,bolts
def make(name,g,mat,ang=36):
    """exact solid -> object in the model's materials"""
    return csg.make(name,g,mat,lib.col,MATS,ang)
def sheet(rows,t):
    """pressed sheet metal: a grid of points rows[i][j] (the outer face) thickened by t cm along its left-hand normal; t may be negative. Returns a closed exact solid"""
    a=np.array(rows,float);n,k,_=a.shape;u=np.gradient(a,axis=0);w=np.gradient(a,axis=1);nm=np.cross(u,w);nm/=np.maximum(np.linalg.norm(nm,axis=2,keepdims=True),1e-9);b=a+nm*t
    v=np.vstack([a.reshape(-1,3),b.reshape(-1,3)]);o=n*k;f=[]
    for i in range(n-1):
        for j in range(k-1):
            p,q,r,s=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j;f+=[(p,r,q),(p,s,r),(o+p,o+q,o+r),(o+p,o+r,o+s)]
    rim=[(0,j) for j in range(k)]+[(i,k-1) for i in range(1,n)]+[(n-1,j) for j in range(k-2,-1,-1)]+[(i,0) for i in range(n-2,0,-1)]
    for (i,j),(x,y) in zip(rim,rim[1:]+rim[:1]):p,q=i*k+j,x*k+y;f+=[(p,q,o+q),(p,o+q,o+p)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
def save(name,objs):
    """rear/out/NAME.blend with these objects, prepared like the rest of the model"""
    for o in objs:o['sys']='solids';finalize(o)
    f=f'{ROOT}/rear/out/{name}.blend';bpy.data.libraries.write(f,set(objs),fake_user=True);print('SAVED',f,', '.join(f'{o.name} {len(o.data.polygons)}' for o in objs))
