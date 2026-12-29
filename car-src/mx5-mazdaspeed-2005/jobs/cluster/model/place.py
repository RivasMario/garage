"""Frames of the gauge cluster job, from spec/place.json.   from place import CL,CO,cl,co
CL, CO: 4x4 matrices local -> car. cl(u,v,n), co(r,t,a): points. Build parts in local cm, then o.data.transform(CL) (or CO)."""
import json,os,math
from mathutils import Vector as V,Matrix
P=json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/spec/place.json'))
def _m(o,x,y,z):
    m=Matrix.Identity(4)
    for i,c in enumerate((x,y,z,V(o))):
        for k in range(3):m[k][i]=c[k]
    return m
n=V(P['cluster']['normal']).normalized();u=V((-1,0,0));CL=_m(P['cluster']['origin'],u,n.cross(u),n)
a=math.radians(P['column']['angle']);A=V((0,math.cos(a),math.sin(a)));CO=_m(P['column']['hub'],u,A.cross(u),A)
def cl(u,v,n=0):return CL@V((u,v,n))
def co(r,t,a=0):return CO@V((r,t,a))
