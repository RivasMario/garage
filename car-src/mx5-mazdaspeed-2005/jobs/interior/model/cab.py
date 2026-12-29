"""Shared start for every cabin part. Run scripts from anywhere:  python3 /home/user/w/cabin/m_NAME.py
from cab import *   gives lib/base helpers (obj, sm, tube, lathe, bolt, join, poly, spline ...), at('joint'), axis('joint'), P (place.json), save([...objects], 'NAME')
SHIFT moves the whole cabin; FLOOR moves everything that stands on the floor. Never type a mounting position: read it from anchors.json."""
import os,sys,json
C=os.path.dirname(os.path.abspath(__file__));MS=os.path.join(os.path.dirname(C),'model-src');sys.path.insert(0,MS+'/model')
from base import *
import bpy
P=json.load(open(C+'/place.json'));A=json.load(open(C+'/anchors.json'));FLOOR=P['floor_z'];SHIFT=V(P['shift'])
def at(j,along=0):
    a=A[j];return V(a['at'])+axis(j)*along
def axis(j):return V(A[j]['dir']).normalized()
def cabmats():
    T2=C+'/tex/'
    mat('leather',(30,30,31),.42,0,'rubber',.25,uvs=.35);mat('leatherperf',(27,27,28),.5,0,'rubber',.35,uvs=.35)
    mat('suede',(72,68,76),.95);mat('stitch',(150,62,48),.7);mat('carpet',(23,23,25),1.0,0,'cast',.9,uvs=.5);mat('matred',(170,28,34),.9)
    mat('trimblk',(33,33,35),.55,0,'cast',.18,uvs=.6);mat('webbing',(20,20,22),.75,0,'weave',.35,uvs=.5);mat('seatsteel',(28,28,30),.45,.5);mat('buckred',(196,34,40),.45)
    mat('mirrorface',(190,196,202),.04,1)
cabmats()
def save(objs,name):
    """finalize and write only these objects to out/NAME.blend"""
    for o in objs:
        finalize(o)
    f=f'{C}/out/{name}.blend';bpy.data.libraries.write(f,set(objs),fake_user=True)
    for o in objs:
        me=o.data;me.calc_loop_triangles();print('SAVED',o.name,len(me.loop_triangles),'tris')
