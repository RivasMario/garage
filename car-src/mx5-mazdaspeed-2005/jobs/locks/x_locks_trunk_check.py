"""Checks of work/x_locks_trunk.blend: closed meshes, joints, gaps between parts without a joint, removal ways. Exit code 1 on a failure."""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,numpy as np,csg
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=[];TOL=.13;GAP=.05
J=json.load(open(R+'/spec/anchors_locks_trunk.json'));at=lambda i:V(J[i]['at'])+(at(J[i]['on']) if J[i]['on'] else V((0,0,0)))
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(R+'/work/x_locks_trunk.blend') as(a,b):b.objects=a.objects
O={o.name:o for o in b.objects};S={};T={}
for n,o in O.items():
    o.data.transform(__import__('mathutils').Matrix.Translation(o.location));bm=bmesh.new();bm.from_mesh(o.data)
    e=sum(not x.is_manifold for x in bm.edges);v=sum(not x.is_manifold for x in bm.verts);z=sum(f.calc_area()<1e-9 for f in bm.faces);vol=bm.calc_volume(signed=True)
    if e or vol<=0:F.append(f'NOT CLOSED {n}: {e} edges, {v} corners, volume {vol:.2f}')
    T[n]=BVHTree.FromBMesh(bm);bm.free();S[n]=csg.solid(o)
print('1 closed meshes:',len(O),'objects,',sum(f.startswith('NOT') for f in F),'open');k=len(F)
def gap(A,B,q,reach):
    best=9.
    for X,Y in((A,B),(B,A)):
        for h in X.find_nearest_range(q,reach):
            r=Y.find_nearest(h[0],3)
            if r[0] is not None:best=min(best,r[3])
    return best
seen=set();pairs=set();ext=[]
for i,j in J.items():
    a,b=j['a'],j['b'];seen|={a,b};pairs.add(frozenset((a,b)))
    if a not in O or b not in O:ext.append(i);continue
    for q in ([V(p) for p in j.get('pads',[[0,0,0]])]):
        g=gap(T[a],T[b],at(i)+q,.45)
        if g>TOL:F.append(f'APART {i}: {g:.2f} at {[round(x,2) for x in at(i)+q]}')
print('2 joints:',len(J)-len(ext),'measured,',len(F)-k,'failures; to parts outside this file:',', '.join(ext));k=len(F)
N=sorted(O);c=0;low=(9,'')
for x in range(len(N)):
    for y in range(x):
        a,b=N[x],N[y]
        if frozenset((a,b)) in pairs:
            v=(S[a]^S[b]).volume()
            if v>1e-3:F.append(f'CUTTING IN {a} / {b}: {v:.3f} cm3')
            continue
        c+=1;g=S[a].min_gap(S[b],1.) if not (S[a]^S[b]).volume()>1e-6 else 0
        low=min(low,(g,a+' / '+b))
        if g<GAP:F.append(f'TOO CLOSE {a} / {b}: {g:.3f}')
print('3 gaps:',c,'pairs without a joint, smallest',f'{low[0]:.3f}',low[1]+';',len(F)-k,'failures (with parts cutting into each other at joints)');k=len(F)
for n in O:
    if n not in seen:F.append('NO JOINT '+n)
for n in seen-set(O):print('  outside part:',n)
print('4 objects without a joint:',len(F)-k);k=len(F)
def way(what,steps,gone=()):
    """steps: moves one after another; nothing else may be cut on the way"""
    m=csg.union([S[w] for w in what]);p=np.zeros(3);rest=[n for n in O if n not in what and n not in gone];bad={};n=0
    for d in steps:
        d=np.array(d,float);L=np.linalg.norm(d);s=max(2,int(L/.1))
        for q in range(1,s+1):
            t=p+d*q/s;g=m.translate(tuple(t));n+=1
            for r in rest:
                v=(g^S[r]).volume()
                if v>1e-4:bad[r]=max(bad.get(r,0),v)
        p=p+d
    print('  ',', '.join(what),steps,'PASS' if not bad else 'FAIL',f'{n} places')
    for r,v in bad.items():F.append(f'WAY BLOCKED {what[0]} by {r}: {v:.4f} cm3')
t='lock_trunk_';lid=[t+'lid',t+'striker',t+'striker_bolts'];tr=lid+[t+'trim',t+'trim_fasteners'];pl=[t+'relay_plug',t+'actuator_plug'];print('5 ways out')
way([t+'trim_fasteners'],[(0,-9,0)],lid);way([t+'trim'],[(0,-14,0)],lid+[t+'trim_fasteners']);way(lid,[(0,0,8)],[t+'claw'])   # with the claw turned open
way([t+'relay'],[(0,0,-2.2),(0,-8,0)],tr+[t+'relay_plug'])
way([t+'bolts'],[(0,-9,0)],tr);way([t+'latch',t+'claw',t+'actuator'],[(0,-12,0)],tr+pl+[t+'relay',t+'bolts',t+'cable',t+'rod'])
way([t+'latch',t+'claw',t+'actuator',t+'relay'],[(0,-12,0)],tr+pl+[t+'bolts',t+'cable',t+'rod'])
way([t+'key_bolts'],[(0,-9,0)],tr);way([t+'striker_bolts'],[(0,0,-3)],tr[:1]*0+[x for x in O if 'lid' not in x and 'striker' not in x])
way(['lock_module'],[(0,2.4,0),(0,0,-8)],['lock_module_plug']);way(['lock_module','lock_module_plug'],[(0,.01,0)]) if 0 else None;way(['lock_module_bracket_bolt'],[(0,3.0,0)],['lock_module','lock_module_plug'])
# plug heads without their fixed loom end: checked on the connector's half only
def plug(n,keep,step,gone):
    global S
    o=S[n];S[n]=o^csg.hull(csg.M.cube(tuple(np.array(keep[1])-keep[0])).translate(tuple(map(float,keep[0]))));way([n],[step],gone);S[n]=o
plug(t+'relay_plug',((3.3,316,-10.3),(5.6,318.6,-7.4)),(1.4,0,0),tr);plug(t+'actuator_plug',((-14.2,319.8,-4.4),(-11.8,321.2,-2.2)),(-1.4,0,0),tr);plug('lock_module_plug',((44,64,-23),(50,68,-19)),(0,0,-2.5),())
r=S[t+'claw'];pv=O[t+'claw'].location;bad=[]
for d in range(5,66,5):
    g=r.translate(tuple(-pv)).rotate((0,d,0)).translate(tuple(pv))
    for n in O:
        if n not in(t+'claw',*lid):
            v=(g^S[n]).volume()
            if v>1e-4:bad.append((d,n,round(v,4)))
print('6 claw turned open 5 to 65 degrees (0,1,0): ','PASS' if not bad else bad)
if os.path.exists(R+'/work/solids.blend'):
    with bpy.data.libraries.load(R+'/work/solids.blend') as(a,b):b.objects=a.objects
    w=(9,'')
    for o in b.objects:
        if o.type!='MESH':continue
        q=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
        for n in O:
            if n.startswith('lock_module'):
                if q.overlap(T[n]):F.append(f'CUTS ENGINE BAY PART {n} / {o.name}')
                w=min(w,min((q.find_nearest(v.co)[3] or 9,n+' / '+o.name) for v in O[n].data.vertices))
    print('7 nearest engine bay part to the module:',f'{w[0]:.3f}',w[1])
print('smallest y of the module parts:',f"{min(v.co.y for n in O if 'module' in n for v in O[n].data.vertices):.3f}",'(firewall 57.4)')
print('triangles',sum(len(p.vertices)-2 for o in O.values() for p in o.data.polygons))
for f in F:print('FAIL',f)
print('RESULT',len(F),'failures');sys.exit(bool(F))
