"""Diamond mesh behind the mouth, seen in the scan of the car (the photo car has none). Built in the frame of nose.py."""
import sys;sys.path[:0]=['/tmp/w/ext','/tmp/w/ms_beam/model']
from base import *
import nose
import numpy as np
mat('meshsilver',(150,152,156),.38,.85)
gt=nose.curve('grtop');gb=nose.curve('grbot');gt=gt[np.argsort(gt[:,0])];gb=gb[np.argsort(gb[:,0])]
W=1.15;Hh=.62;BACK=2.6      # half diamond, and how far behind the skin
top=lambda x:np.interp(abs(x),gt[:,0],gt[:,2])+1.1
bot=lambda x:np.interp(abs(x),gb[:,0],gb[:,2])-.9
def P(x,z):
    th=np.linspace(-1,1,1201);s=nose.cover(th,np.full(1201,-40.));y=np.interp(x,s[:,0],s[:,1]);return np.array([x,y+BACK,z])
xs=np.linspace(-41,41,400);sk=nose.cover(np.linspace(-1,1,1201),np.full(1201,-40.));Yx=lambda x:np.interp(x,sk[:,0],sk[:,1])+BACK
vs=[];fs=[]
def bar(a,b,w=.085,t=.07):
    a=np.array(a,float);b=np.array(b,float);d=b-a;d/=np.linalg.norm(d);n=np.array([0,1.,0]);u=np.cross(d,n);u/=np.linalg.norm(u);k=len(vs)
    for p in(a,b):
        for q in((-w,0),(0,-t),(w,0)):vs.append(p+u*q[0]+n*q[1])
    fs.extend([(k,k+1,k+4,k+3),(k+1,k+2,k+5,k+4)])
in_=lambda x,z:abs(x)<41 and bot(x)<z<top(x)
nx=int(42/W);z0=-47.
for i in range(-nx,nx+1):
    for j in range(-14,15):
        if (i+j)%2:continue
        x,z=i*W,z0+j*Hh
        for dx in(-1,1):
            x2,z2=x+dx*W,z+Hh
            if in_(x,z) and in_(x2,z2):bar((x,Yx(x),z),(x2,Yx(x2),z2))
# frame wire round the edge holds it together
e=[(x,top(x)) for x in np.linspace(-40.6,40.6,60)]+[(x,bot(x)) for x in np.linspace(40.6,-40.6,60)];e=[(x,Yx(x)-.02,z) for x,z in e]
vs=[tuple(v) for v in vs];o1=obj('m1',vs,fs,'meshsilver',False);o2=tube('m2',[V(q) for q in e+[e[0]]],.22,'meshsilver',seg=6,raw=True)
o=join('grille_mesh',[o1,o2]);print('tris',sum(len(p.vertices)-2 for p in o.data.polygons));bpy.data.libraries.write('/tmp/w/ext/mesh.blend',{o},fake_user=True)
