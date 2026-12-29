"""python3 rear/place.py : moves the finished meshes of rear/out (build frame: rear axle y 242.3, z -44.7) to the settled places (y 244.2, z -45.3) and writes x_rear_floor.blend and x_rear_trunk.blend.
What bolts to the outer skin follows it (y only), what carries axle, tank and trim also goes .6 down, the cabin floor in front of y 168.5 stays."""
import os,sys,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def s(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def move(n,p):
    p=np.array(p,float);one=p.ndim==1;p=np.atleast_2d(p).copy();x,y,z=np.abs(p[:,0]),p[:,1].copy(),p[:,2].copy();n=n.replace('_left','').replace('_right','')
    skin=1.9*(1-s((y-262)/63))
    if n=='sill':dy=1.9*s((y-98.5)/8);dz=0*y
    elif n in('rear_floor','floor_rail'):dy=1.9*s((y-168.5)/15.5);dz=-.6*s((y-168.5)/15.5)
    elif n in('trunk_floor','rear_frame_rail'):k=1-s((y-305)/12.5);o=s((x-47.5)/4)*(n=='trunk_floor');dy=1.9*k*(1-o)+skin*o;dz=-.6*k      # the side pockets follow the corner panels
    elif n in('rear_quarter_inner','top_well_side'):dy=skin;dz=-.6*(1-s((z+2)/5.5))*s((z+47.5)/7.5)*s((y-191.5)/4)      # the door jamb with the striker keeps its height
    elif n.startswith('rear_bulkhead'):dy=skin;dz=-.6*(1-s((z+2)/5.5))*(1-s((y-238)/4.5))
    elif n=='rear_wheelhouse':dy=skin;dz=-.6*(1-s((x-68)/8))
    elif n in('rear_end_panel','rear_corner','trunk_opening_frame'):dy=skin;dz=0*y
    else:raise KeyError(n)
    p[:,1]+=dy;p[:,2]+=dz;return p[0] if one else p
FILES=dict(rear_floor=('floor','sides','bulkhead'),rear_trunk=('trunk','wheelhouse','endpanel'))
if __name__=='__main__':
    import bpy
    for k,fs in FILES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True);O=[]
        for f in fs:
            with bpy.data.libraries.load(f'{H}/out/{f}.blend') as(a,b):b.objects=a.objects
            O+=[o for o in b.objects if o.type=='MESH']
        for o in O:
            m=o.data;v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);M=np.array(o.matrix_basis);w=move(o.name,v.reshape(-1,3)@M[:3,:3].T+M[:3,3]);I=np.linalg.inv(M);m.vertices.foreach_set('co',(w@I[:3,:3].T+I[:3,3]).astype('f').ravel());m.update()
        out=f'{H}/fin/x_{k}.blend';os.makedirs(H+'/fin',exist_ok=True);bpy.data.libraries.write(out,set(O),fake_user=True);print(out,sum(len(o.data.polygons) for o in O),[o.name for o in O])
