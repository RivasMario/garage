"""Checks x_wiring_door.blend. Run: /root/v/bin/python /root/w/d/check_door.py
1 ends, 2 gaps to every door_, lock_, mirror_ part, 3 the same with everything that rides on the glass at 8 heights, 4 wires against each other and the speaker wires, 5 bends, 6 tape cut by wires, 7 joints and faces of the meshes, both sides"""
import sys;sys.dont_write_bytecode=True;sys.path[:0]=['/root/w/d','/root/w/b']
import bpy,json,pickle,math,numpy as np
import x_wiring_door as W
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from scipy.spatial import cKDTree
S=pickle.load(open('/root/w/d/solve_door.pkl','rb'));NB=W.neighbours();ALL=pickle.load(open(W.NBF,'rb'));R=W.R;TAIL=W.TAIL
B={k:BVHTree.FromPolygons(v.tolist(),t.tolist()) for k,(v,t) in NB.items() if len(t)};BOX={k:(v.min(0),v.max(0)) for k,(v,t) in NB.items()}
def gaps(P,r,B,BOX,lim=.12):
    o=[]
    for k,b in B.items():
        lo,hi=BOX[k];m=((P>lo-1)&(P<hi+1)).all(1)
        if not m.any():continue
        best=(9,None)
        for p,q in zip(P[m],np.broadcast_to(r,len(P))[m]):
            h=b.find_nearest(V(p),1.2)
            if h[0] is not None and h[3]-q<best[0]:best=(h[3]-q,p)
        if best[0]<lim:o.append((round(float(best[0]),3),k,np.round(best[1],1).tolist()))
    return sorted(o)
def lines(sf):
    d=S[sf]
    for (g,k),q in d['Q'].items():yield f'{g}{k}{sf}',q,np.full(len(q),R[g])
    for n,(c,X,Y,T,RR,L) in d['L'].items():yield f'tape {n}{sf}',c,RR.max(1)
bend=lambda q,h=2:min((lambda a,b,c:(np.linalg.norm(a-b)*np.linalg.norm(b-c)*np.linalg.norm(a-c)/max(1e-9,2*np.linalg.norm(np.cross(b-a,c-a))),b))(q[i-h],q[i],q[i+h]) for i in range(h,len(q)-h))if 0 else min(((np.linalg.norm(q[i-h]-q[i])*np.linalg.norm(q[i]-q[i+h])*np.linalg.norm(q[i-h]-q[i+h])/max(1e-9,2*np.linalg.norm(np.cross(q[i]-q[i-h],q[i+h]-q[i-h]))),i) for i in range(h,len(q)-h)))
def pan(ds,k):                                                                            # ride along the curved glass path (power-windows/door_shape.py)
    v,t=NB[k];a=77.2-170;x=v[:,0]-a;z=v[:,2]+30;q=-ds/170.;c,s=math.cos(q),math.sin(q);return np.c_[a+x*c-z*s,v[:,1]-.2*ds,-30+x*s+z*c],t
MOVE=[k for k in NB if k.startswith(('door_glass','door_regulator_carrier','door_regulator_cable_end','door_grease_carrier')) and 'stopper' not in k and k in B]
for sf in('','_r'):
    print('=== side',sf or 'driver')
    for (g,k),q in S[sf]['Q'].items():
        e,d,r=TAIL[g];print(f'1 {g}{k}: start {np.round(q[0],2).tolist()}, from the tube middle {np.hypot(q[0][0]-77.4,q[0][2]+20.6):.2f}; end {np.linalg.norm(q[-1]-e):.2f} from the tail middle (tape radius {r}); length {W.seglen(q)[-1]:.0f}')
    for n,q,r in lines(sf):
        g=gaps(q,r,B,BOX);b=bend(q);print(f'2 {n:14s} bend {b[0]:.2f} at {np.round(q[b[1]],1).tolist()} | gaps under .12:',g)
    m={}
    for ds in(0,5,10,15,20,25,30,35):
        b={};bx={}
        for k in MOVE:v,t=pan(ds,k);b[k]=BVHTree.FromPolygons(v.tolist(),t.tolist());bx[k]=(v.min(0),v.max(0))
        for n,q,r in lines(sf):
            for g in gaps(q,r,b,bx,1.2):m[n]=min(m.get(n,(9,)),(*g,ds))
    print('3 smallest gaps to the moving glass parts (cm, part, place, glass down by):',min(m.values()) if m else 'more than 1.2 everywhere')
    st=[(f'{g}{k}',q,R[g]) for (g,k),q in S[sf]['Q'].items()]+[(f'speaker{i}',W.resample(q),.1) for i,q in enumerate(W.SPK)];o=[]
    for i,(a,p,r) in enumerate(st):
        for b,q,r2 in st[i+1:]:
            f=np.concatenate([q[:-1]+(q[1:]-q[:-1])*w for w in np.linspace(0,1,6)]);d,_=cKDTree(f).query(p);o.append((round(float(d.min()-r-r2),3),a,b,np.round(p[d.argmin()],1).tolist()))
    print('4 tightest between wires',sorted(o)[:5])
    F=np.r_[np.linspace(0,2*np.pi,36,endpoint=False),2*np.pi]
    for n,(c,X,Y,T,RR,L) in S[sf]['L'].items():
        out={}
        for (g,k),q in S[sf]['Q'].items():
            if n not in('trunk',g):continue
            for i in range(2,len(c)-2):
                d=q-c[i];j=np.abs(d@T[i]).argmin() if 0 else (np.linalg.norm(d,axis=1)).argmin();z=d[j]-T[i]*(d[j]@T[i])
                if abs(d[j]@T[i])>.2:continue
                rr=np.linalg.norm(z);R_=np.interp(np.arctan2(z@Y[i],z@X[i])%(2*np.pi),F,np.r_[RR[i],RR[i][0]])
                if rr+R[g]>R_-.02:out.setdefault(f'{g}{k}',[]).append(round(float(L[i]),1))
        print('6 tape',n,'length',round(float(L[-1])),'radius',round(float(RR.min()),2),round(float(RR.max()),2),'wire at or through the tape:',{k:(min(v),max(v)) for k,v in out.items()})
print('=== meshes');bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load('/root/w/d/x_wiring_door.blend') as(s,d):d.objects=list(s.objects)
for o in d.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update();N={}
for o in d.objects:
    me=o.data;me.calc_loop_triangles();M=np.array(o.matrix_world);N[o.name]=(np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3],np.array([t.vertices[:] for t in me.loop_triangles]))
OTH={k:v for k,v in ALL.items() if k.startswith(('door_','lock_')) and len(v[1])}
for k,(v,t) in NB.items():
    if k.startswith('mirror'):OTH[k]=(v,t);OTH[k+'_r']=(v*np.array((-1,1,1)),t)
tot=0
for n,(v,t) in sorted(N.items()):
    tot+=len(t);b=BVHTree.FromPolygons(v.tolist(),t.tolist());o=[]
    for k,(a,u) in OTH.items():
        if (a.min(0)>v.max(0)).any() or (a.max(0)<v.min(0)).any():continue
        x=b.overlap(BVHTree.FromPolygons(a.tolist(),u.tolist()))
        if x:c=v[t[[i for i,_ in x]]].mean(1);o.append((k,len(x),np.round(c.min(0),1).tolist(),np.round(c.max(0),1).tolist()))
    print('7',n,len(t),'faces crossing:',o)
J=json.load(open('/root/w/d/anchors_door.json'));print('triangles',tot,'joints',len(J),'names nobody has:',sorted({j[s] for j in J.values() for s in 'ab'}-set(N)-set(ALL)))
