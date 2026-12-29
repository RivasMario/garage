"""Makes room under the deeper trunk floor (jobs/rear-body/scripts/deep_well.py): the rear crossmember of the subframe is lower between the frame rails,
the main muffler is flatter, its tail pipe runs beside the battery well. All of these sizes were estimates before and still are.
One edit of the finished meshes in jobs/chassis/x_rear_underside.blend; it refuses to run twice.
./b.sh jobs/chassis/src/low_exhaust.py [OUT.blend]      cm: x driver's side, y rearward, z up"""
import os,sys;SRC=os.path.abspath(__file__).rsplit('/jobs/',1)[0];sys.path.insert(0,SRC+'/model')
import bpy,numpy as np
from tex_here import tex_here
FILE=f'{SRC}/jobs/chassis/x_rear_underside.blend';OUT=sys.argv[-1] if sys.argv[-1].endswith('.blend') else FILE
S=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));mix=lambda a,b,w:a+(b-a)*w
BEAM=4.8                                                    # top of the crossmember, so much lower
BOTTOM,FLAT=-50.4,.782                                      # muffler: its underside stays, its height is scaled
DROP=(1-FLAT)*(-43.3-BOTTOM)                                # the pipes at its ends follow the middle
SIDE=5.2                                                    # tail pipe, so much further inboard
def beam(p):
    x,y,z=p.T;w=S((33-np.abs(x))/7)*S((y-256.5)/4);tab=np.maximum(z+31.25,0)*.9                                # an ear on top of it is bent down
    return np.c_[x,y,z-w*(BEAM*np.interp(z,(-48,-41,-31.2),(0,.55,1))+tab)]
def muffler(p):
    x,y,z=p.T;body=np.c_[x,y,BOTTOM+(z-BOTTOM)*FLAT]
    inlet=-DROP*S((z+54)/9)*S((y-277.5)/6)                   # from the flange, which stays, to the end of the muffler; the hanger's rod stays
    q=np.c_[x,y,z+inlet]
    back=1-S((y-305)/14);rod=(np.minimum(abs(y-276.4),abs(y-288.8))<1.8)&(z>-42.9)&(x>-44.2)      # the two rods in the rubber hangers stay, only their welded ends follow
    t=np.where(rod[:,None],np.c_[x,y,z-1.95*S((x+38.4)/2.2)],np.c_[x+SIDE*S((-37.5-x)/5.5)*back,y,z-DROP*back])
    a=S((x-20.6)/1.6)[:,None];b=S((-35.2-x)/1.2)[:,None];o=mix(body,q,a);o=mix(o,t,b)
    low=((z<-50.6)|((x>14)&(y<276.5)))[:,None];return np.where(low&(x>10)[:,None],q,o)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(FILE) as(a,b):b.objects=a.objects
    ALL=list(b.objects)
    for o in ALL:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for n,f in(('rear_subframe',beam),('muffler',muffler)):
        o=bpy.data.objects[n];M=np.array(o.matrix_world);me=o.data;assert me.users==1;co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        w=co@M[:3,:3].T+M[:3,3];assert n!='muffler' or w[np.abs(w[:,0])<15,2].max()>-37,'the muffler is flat already'
        new=f(w);me.vertices.foreach_set('co',((new-M[:3,3])@np.linalg.inv(M[:3,:3]).T).ravel());me.update();print(n,'moved up to',round(float(np.linalg.norm(new-w,axis=1).max()),2))
    tex_here();bpy.data.libraries.write(OUT,set(ALL),compress=True)
