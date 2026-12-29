"""Contact places of joints whose rim has none (holes in the middle, threads with their heads apart): measured on the finished parts, place, direction and size stay.
./b.sh body/pads_keep.py -- TREE ID[,ID...]      TREE: a built copy (work/solids.blend, work/sys_*.blend); writes spec/anchors.json here"""
import bpy,json,sys,glob,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T,I=sys.argv[sys.argv.index('--')+1:][:2];F=R+'/spec/anchors.json';J=json.load(open(F));C0={i[1:] for i in I.split(',') if i[0]=='+'};I=[i.lstrip('+') for i in I.split(',') if i.lstrip('+') in J]      # +ID: the joint also moves to the middle of its contact
need={J[i][k] for i in I for k in 'ab'};M={};bpy.ops.wm.read_factory_settings(use_empty=True)
for f in[T+'/work/solids.blend']+sorted(glob.glob(T+'/work/sys_*.blend')):
    with bpy.data.libraries.load(f) as(a,b):n=[x for x in a.objects if x in need and x not in M];b.objects=list(n)
    for k,o in zip(n,b.objects):bpy.context.scene.collection.objects.link(o);M[k]=o
bpy.context.view_layer.update()
def part(n):
    o=M[n];o.data.calc_loop_triangles();v=[o.matrix_world@q.co for q in o.data.vertices];f=[t.vertices[:] for t in o.data.loop_triangles];return np.array(v),np.array(f),BVHTree.FromPolygons(v,f)
def at(i):
    j=J[i];p=np.array(j['at'],float);return p+at(j['on']) if j.get('on') else p
rng=np.random.default_rng(1);C={}
for i in I:
    j=J[i];miss=[j[k] for k in 'ab' if j[k] not in M]
    if miss:print('not built',i,miss);continue
    A,B=[C.setdefault(j[k],None) or C.update({j[k]:part(j[k])}) or C[j[k]] for k in 'ab'];p=at(i);s=j['size'];w=max(s) if isinstance(s,list) else s;reach=w/2*1.3+.8;H=[]
    for (v,f,_),(_,_,Q) in((A,B),(B,A)):
        t=v[f];t=t[(t.min(1)<p+reach).all(1)&(t.max(1)>p-reach).all(1)]
        if not len(t):continue
        a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);k=rng.choice(len(t),20000,p=a/a.sum());u=rng.random((20000,2));o=u.sum(1)>1;u[o]=1-u[o];q=t[k,0]+u[:,:1]*(t[k,1]-t[k,0])+u[:,1:]*(t[k,2]-t[k,0])
        q=q[np.linalg.norm(q-p,axis=1)<reach][:6000];H+=[x for x in q if Q.find_nearest(Vector(x),.1)[0] is not None]
    if len(H)<8:
        d=min(min((Q.find_nearest(Vector(x))[3] for x in v[np.linalg.norm(v-p,axis=1)<reach+1][:3000]),default=99) for (v,_,_),(_,_,Q) in((A,B),(B,A)));print('NO CONTACT',i,len(H),'nearest',round(d,3));continue
    H=np.array(H);P=[H[np.linalg.norm(H-H.mean(0),axis=1).argmax()]]
    while len(P)<8:P.append(H[np.min([np.linalg.norm(H-q,axis=1) for q in P],0).argmax()])
    if i in C0 and not j.get('on'):p=(H.min(0)+H.max(0))/2;j['at']=[round(float(x),3) for x in p]
    j['pads']=[[round(float(x),2) for x in q-p] for q in P];j.pop('open',None);print('ok',i,len(H),(H.min(0)-p).round(1),(H.max(0)-p).round(1))
json.dump(J,open(F,'w'),indent=0)
