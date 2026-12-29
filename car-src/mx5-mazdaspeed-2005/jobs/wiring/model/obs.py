import sys,pickle,bpy,numpy as np,math;sys.path.insert(0,'/root/w/b')
import nb as NB
from scipy.spatial import cKDTree
R=np.random.default_rng(1)
def samp(v,t,s=.12):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]];A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;n=np.ceil(A/s**2/2).astype(int).clip(1,4000);i=np.repeat(np.arange(len(t)),n);r=R.random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m];return a[i]+(b-a)[i]*r[:,:1]+(c-a)[i]*r[:,1:]
nb=NB.stage2(pickle.load(open('/root/w/b/nb.pkl','rb')));nb={k:v for k,v in nb.items() if not k.startswith(('cluster_old','door_'))}
def load(f):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();return {o.name:NB.tris(o) for o in b.objects if o.type=='MESH' and len(o.data.polygons)}
P=load('/mnt/project-files/garage-app/incoming/clutch-pedal/x_pedals.blend');pickle.dump(P,open('/root/w/ped.pkl','wb'));nb.update(P)
A=load('/root/w/a/x_wiring_parts.blend')
lo=np.array([-66,55,-52.]);hi=np.array([72,135,-2.])
pts=[];nm=[];names=[]
def add(n,p):
    p=p[((p>lo-2)&(p<hi+2)).all(1)]
    if len(p):names.append(n);pts.append(p);nm.append(np.full(len(p),len(names)-1))
for n,(v,t) in nb.items():add(n,samp(v,t))
for n,(v,t) in A.items():
    if n.startswith(('wire_x05','wire_relay','wire_ground','wire_fuse')):add('own:'+n,samp(v,t))
def rot(p,piv,d):
    t=math.radians(d);a,b=p[:,1]-piv[0],p[:,2]-piv[1];return np.c_[p[:,0],piv[0]+a*math.cos(t)+b*math.sin(t),piv[1]-a*math.sin(t)+b*math.cos(t)]
for n,piv in(('pedal_clutch',(67.45,-10.51)),('pedal_pad',(67.45,-10.51)),('pedal_clevis',(67.45,-10.51)),('pedal_brake',None),('pedal_brake_pad',None)):
    v,t=P[n];piv=piv or (float(P['pedal_brake'][0][P['pedal_brake'][0][:,2]>-13][:,1].mean()),-12.4)
    for d in range(3,25,3):add('swing:'+n,rot(samp(v,t,.2),piv,d))
v,t=nb['lock_module']
for i in range(1,21):
    q=i/10;d=np.array([0,2.4*min(q,1),-8*max(0,q-1)]);add('way:lock_module',samp(v,t,.2)+d)
pickle.dump((np.concatenate(pts),np.concatenate(nm),names),open('/root/w/obs.pkl','wb'));print(len(np.concatenate(pts)),names)
