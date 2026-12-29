"""Checks x_wiring_wires.blend. Run: /root/v/bin/python check_wires.py
1 wire ends against cavities.json, 2 gaps between wires, 3 meshes (wires, looms, clips) against the neighbour models and x_wiring_parts, 4 loose pieces, joints"""
import sys;sys.path.insert(0,'/root/w/b')
import pickle,json,subprocess,numpy as np,bpy,re
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
import nb
S=pickle.load(open('/root/w/b/solve.pkl','rb'));U,CAV,ENDS=S['U'],S['CAV'],S['ENDS']
print('1. WIRE ENDS');w=0;ns=0
bpy.ops.wm.read_factory_settings(use_empty=True)
def app(f):
    with bpy.data.libraries.load(f) as (s,d):d.objects=list(s.objects)
    for o in d.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();return {o.name:nb.tris(o) for o in d.objects if o.type=='MESH'}
M=app('/root/w/b/x_wiring_wires.blend')
for n,u in U.items():
    for e,cn in enumerate(ENDS[n]):
        if not cn:continue
        for k,c in enumerate(u['cs']):
            q=CAV[cn]['cavities'];p=q.get(f'{c}@{n}',q.get(c))
            if p is None or (u['act'][k][0]!=0 if e==0 else u['act'][k][1]!=len(u['Q'][k])-1):print('   shield ends in the tape / on another shield:',n,c,'at',cn);continue
            d=np.linalg.norm(M[n][0]-np.array(p),axis=1).min();x=np.linalg.norm(u['Q'][k][0 if e==0 else -1]-np.array(p));ns+=1;w=max(w,x)
            if x>.301:print('   TOO FAR',n,c,cn,round(x,2))
print(f'   {ns} ends, farthest {w:.2f} cm from its cavity')
print('2. WIRE TO WIRE, tightest gaps (cm)');print(subprocess.run([sys.executable,'/root/w/b/gap.py','.03'],capture_output=True,text=True).stdout)
print('3. AGAINST NEIGHBOURS (crossing faces)')
NB=nb.stage2(pickle.load(open('/root/w/b/nb.pkl','rb')));P=app('/root/w/a/x_wiring_parts.blend');NB={k:v for k,v in NB.items() if not k.startswith('cluster_old')};NB.update(P)
T={k:BVHTree.FromPolygons(v.tolist(),t.tolist()) for k,(v,t) in M.items()}
for k,(v,t) in NB.items():
    lo,hi=v.min(0),v.max(0);b=None
    for n,(a,_) in M.items():
        if (a.min(0)>hi).any() or (a.max(0)<lo).any():continue
        b=b or BVHTree.FromPolygons(v.tolist(),t.tolist());x=T[n].overlap(b)
        if x:
            f=M[n][1][[i for i,_ in x]];c=M[n][0][f].mean(1);print('  ',n,'x',k,len(x),'at',np.round(c.min(0),1),np.round(c.max(0),1))
print('   own parts against each other')
own=['wire_loom_clips','wire_firewall_grommet','wire_x03']
for a in own:
    for n in M:
        if n!=a:
            x=T[a].overlap(T[n])
            if x:print('  ',a,'x',n,len(x))
x=T['wire_loom_front'].overlap(T['wire_loom_dash']);print('   loom front x dash',len(x))
J=json.load(open('/root/w/b/anchors_wires.json'));print('4. joints',len(J));allp=set(M)|set(NB)
miss=sorted({j[s] for j in J.values() for s in 'ab'}-allp);print('   names without a model yet:',miss)
hold={j['b'] for j in J.values() if j['by']!='rests'};print('   parts without a holding joint:',[n for n in M if n not in hold and not n.endswith('_r')])
