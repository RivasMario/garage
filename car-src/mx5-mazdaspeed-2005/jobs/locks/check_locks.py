"""Checks a file of parts with its anchors.  python3 model/check_locks.py [work/x_locks_door.blend] [spec/anchors_locks_door.json]
1 closed: every edge has two faces, no loose or flat faces, normals out   2 joints: each side that is in the file is within 0.13 cm of the joint (on a ring as wide as the bore, or as "ring" where the middle is a hole; at every place in "pads")
3 no part without a joint   4 pairs without a joint are at least 0.05 cm apart   5 (information) how much volume parts with a joint share"""
import sys,os,json,math,bpy,bmesh,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));a=sys.argv[1:];F=a[0] if a else R+'/work/x_locks_door.blend';J=json.load(open(a[1] if len(a)>1 else R+'/spec/anchors_locks_door.json'));NEAR,APART=.13,.05
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(F) as(s,d):d.objects=list(s.objects)
O={}
bad=[]
for o in d.objects:
    if o.type!='MESH':continue
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
class Part:pass
for o in d.objects:
    if o.type!='MESH':continue
    p=Part();me=o.data;me.calc_loop_triangles();p.v=np.array([o.matrix_world@v.co for v in me.vertices]);p.t=np.array([t.vertices for t in me.loop_triangles]);p.tree=BVHTree.FromPolygons(p.v.tolist(),p.t.tolist(),epsilon=0);O[o.name]=p
    bm=bmesh.new();bm.from_mesh(me);ne=sum(len(e.link_faces)!=2 for e in bm.edges);lv=sum(not v.link_faces for v in bm.verts);nm=sum(not v.is_manifold for v in bm.verts);z=sum(f.calc_area()<1e-10 for f in bm.faces);vol=bm.calc_volume(signed=True);bm.free()
    if ne or lv or nm or vol<=0:bad.append(f'{o.name}: {ne} open or crowded edges, {lv} loose points, {nm} bad points, volume {vol:.2f}')
    if z:print(f'  note {o.name}: {z} faces without area')
    e=np.sort(np.vstack([p.t[:,[0,1]],p.t[:,[1,2]],p.t[:,[2,0]]]),1);e=np.unique(e,axis=0);A,B=p.v[e[:,0]],p.v[e[:,1]];n=np.maximum(1,np.ceil(np.linalg.norm(B-A,axis=1)/.1).astype(int));k=np.repeat(np.arange(len(e)),n);i=np.arange(len(k))-np.repeat(np.cumsum(n)-n,n);t=(i/n[k])[:,None]
    p.s=np.vstack([A[k]*(1-t)+B[k]*t,p.v[p.t].mean(1)]);p.lo,p.hi=p.v.min(0),p.v.max(0)
print('1 CLOSED',len(O)-len(bad),'of',len(O),'OK');[print('  FAIL',b) for b in bad]
def at(i):j=J[i];return V(j['at'])+(at(j['on']) if j['on'] else V((0,0,0)))
def places(i):
    j=J[i];c=at(i);c=[c+V(q) for q in j.get('pads',[(0,0,0)])]
    if j['type'] in('bore','thread') or 'ring' in j:
        r=j.get('ring') or j['size'];r=(r if isinstance(r,(int,float)) else max(r))/2;q=V(j['dir']).to_track_quat('Z','Y').to_matrix();return [[x+q@V((r*math.cos(k*math.pi/6),r*math.sin(k*math.pi/6),0)) for k in range(12)] for x in c]
    if j['type']=='plug':
        w,h=j['size'];n=V(j['dir']);ax=[V(q) for q in((1,0,0),(0,1,0),(0,0,1)) if abs(n.dot(V(q)))<.5];return [[x+ax[0]*w/2*u+ax[1]*h/2*v for u,v in((1,0),(-1,0),(0,1),(0,-1),(.5,1),(-.5,1),(.5,-1),(-.5,-1))] for x in c]
    return [[x] for x in c]
f=[];n=0;ext=set()
for i,j in J.items():
    for side in(j['a'],j['b']):
        if side not in O:ext.add(side);continue
        n+=1;w=max(min(O[side].tree.find_nearest(q)[3] for q in ring) for ring in places(i))
        if w>NEAR:f.append(f'{i} {side}: {w:.3f} cm off')
print('2 JOINTS',n-len(f),'of',n,'sides OK (',len(J),'joints )');[print('  FAIL',x) for x in f];print('  parts of others, not tested here:',', '.join(sorted(ext)))
h={x for j in J.values() for x in(j['a'],j['b'])};no=[x for x in O if x not in h];print('3 PARTS WITH A JOINT',len(O)-len(no),'of',len(O),'OK',*['\n  FAIL '+x for x in no])
def gap(a,b,m):
    if (a.lo-m>b.hi).any() or (b.lo-m>a.hi).any():return m
    if a.tree.overlap(b.tree):return 0
    r=m
    for p,q in((a,b),(b,a)):
        s=p.s[((p.s>q.lo-r)&(p.s<q.hi+r)).all(1)]
        for x in s:
            h=q.tree.find_nearest(x,r)
            if h[3] is not None and h[3]<r:r=h[3]
    return r
if __name__=='__main__':
    held={frozenset((j['a'],j['b'])) for j in J.values()};N=sorted(O);f=[];c=0;close=[]
    for i,x in enumerate(N):
        for y in N[i+1:]:
            if frozenset((x,y)) in held:continue
            c+=1;g=gap(O[x],O[y],1.0)
            if g<APART:f.append(f'{x} / {y}: '+('they cut each other' if g==0 else f'{g:.3f} cm'))
            elif g<.3:close.append(f'{x} / {y} {g:.2f}')
    print('4 PAIRS WITHOUT A JOINT',c-len(f),'of',c,'OK');[print('  FAIL',x) for x in f];print('  closest that pass:','; '.join(close) or 'none under 0.3 cm')
    import manifold3d as m
    S={k:m.Manifold(m.Mesh64(p.v.astype('d'),p.t.astype('uint64'))) for k,p in O.items()};r=[]
    for x,y in sorted(map(sorted,held)):
        if x in S and y in S and x!=y:
            v=(S[x]^S[y]).volume()
            if v>1e-5:r.append(f'{x} / {y} {v:.4f}')
    print('5 SHARED VOLUME cm3 of parts with a joint:','; '.join(r) or 'none')
    sys.exit(bool(bad or f or no))
