"""Build side of the kit. In your build.py:
  put this folder on sys.path
  from kit import *              # everything of csg.py (exact solids), at/axis/size/bolts of anchors.py, start/add/finish
  start('GROUP')
  add('object_name', solid, 'plastic')   # default material; paint(solid,'zinc') gives a piece its own material
  finish()                       # saves groups/GROUP/GROUP.blend, prints triangles, pieces, bounds"""
import sys,os,json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../model'))
import base,lib
from base import MATS
import bpy,numpy as np,math
from csg import *
import csg,anchors
G=sys.modules[__name__];_g=None
def _delta(d):
    f=os.environ['LAMPS']+f'/groups/{d}/anchors.json'
    if os.path.exists(f):
        for k,v in json.load(open(f)).items():
            if v is None:anchors.JOINTS.pop(k,None)
            else:anchors.JOINTS[k]=v
def at(i,along=0):return np.array(anchors.at(i,along))
def axis(i):return np.array(anchors.axis(i))
def size(i):return anchors.size(i)
def bolts(i):return [np.array(b) for b in anchors.bolts(i)]
def start(g):
    global _g
    _g=g
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    lib.col=bpy.context.scene.collection;_delta(g)
def add(name,solid,mat,ang=36,tol=.004):
    """solid: one manifold or a list (joined). Everything of one object must end up as ONE connected piece"""
    if isinstance(solid,(list,tuple)):solid=union(solid)
    solid=solid.simplify(tol);o=csg.make(name,solid,mat,lib.col,MATS,ang);lo_hi=[round(x,2) for x in solid.bounding_box()]
    print(f'{name}: {len(o.data.polygons)} triangles, {len(solid.decompose())} piece(s), bounds {lo_hi}');return o
def text(s,p,n,up,h,mat,depth=.05,font=None):
    """raised lettering as a solid: text s centred at p on a face with normal n, `up` = reading direction up, h = letter height"""
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=1;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.5;c.resolution_u=2
    if font:c.font=bpy.data.fonts.load(font)
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.calc_loop_triangles();v=np.array([q.co[:] for q in me.vertices]);t=np.array([q.vertices[:] for q in me.loop_triangles]);bpy.data.objects.remove(o)
    v,iv=np.unique(np.round(v,5),axis=0,return_inverse=True);t=iv.reshape(-1)[t];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];v[:,:2]*=h/.7;v[:,2]*=depth*2;g=M(csg.m.Mesh64(v.astype('d'),t.astype('uint64')));assert not g.is_empty(),g.status()
    n=np.array(n,float);n/=np.linalg.norm(n);u=np.array(up,float);u-=n*(u@n);u/=np.linalg.norm(u);x=np.cross(u,n)
    return paint(g.transform(np.c_[np.c_[x,u,n],np.array(p,float)]),mat)
def finish():
    f=os.environ['LAMPS']+f'/groups/{_g}/{_g}.blend';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=f,compress=True);print('SAVED',f)
