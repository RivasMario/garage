"""Cabin zone for the merge: wires + taped looms + clips (r1/mesh.py) + the parts of x_cabin_parts.py -> zone_cabin.blend, anchors.json"""
import sys;sys.path.insert(0,'/root/pl/r1')
import mesh as M;from mesh import *
O='/root/pl/z4/r4/'
# ---- fewer triangles: a wire keeps few rings where tape hides it, thin wires have six sides
_thin=M.thin;LMO=None
def thin2(p,tol,far):
    if LMO is None or tol!=.012:return _thin(p,tol,far)
    hid=np.zeros(len(p),bool)
    for K,R,L in LMO:
        d,j=K.query(p);hid|=(d<R[j])&(L[j]>1.)&(L[-1]-L[j]>1.)
    if not hid.any():return _thin(p,.045,far)
    cut=np.flatnonzero(np.diff(hid.astype(int)))+1;b=[0,*cut,len(p)-1];keep=set()
    for a,c in zip(b,b[1:]):
        if c>a:keep|={a+i for i in _thin(p[a:c+1],.09 if hid[(a+c)//2] else .045,far)}
    return sorted(keep)
M.thin=thin2;_np=M.wire
import inspect;src=inspect.getsource(M.wire).replace("8 if r>=.13 else 6","8 if r>=.15 else 6");exec(src,M.__dict__);M.PITCH=2.9
_lathe=M.lathe;M.lathe=lambda n,P,a,d,m,seg=12:_lathe(n,P,a,d,m,8 if m=='wire_clip' else seg)
def extra(LM):
    with bpy.data.libraries.load(O+'w/parts.blend') as (s,d):d.objects=s.objects
    o={}
    for q in d.objects:
        o[q.name.split('.')[0]]=q
        for s in q.material_slots:
            b=s.material.name.split('.')[0]
            if b!=s.material.name and b in bpy.data.materials:s.material=bpy.data.materials[b]
    J=json.load(open(O+'anchors_parts.json'));n=json.load(open('/root/pl/cross.json'))
    for g,b in(('passenger','wire_firewall_grommet'),('driver','lamp_firewall_grommet')):
        for w,L in D['wires'].items():
            for i,s in enumerate(L):
                for e,k in(('a',0),('b',-1)):
                    if s[e]=='grommet:'+g:J[f'cabin.{b}.{w}.{i}']={'a':b,'b':w,'type':'bore','at':s['pts'][k],'dir':[0,1,0],'size':s['od'],'src':'estimate','by':'itself'}
    return o,J
D=json.load(open(O+'lines.json'))
PRE=len(sys.argv)>1
if len(sys.argv)<2:                                      # first pass: where the tape is
    _c=M.clip_mesh;import subprocess;subprocess.run([sys.executable,__file__,'pre'],check=True)
    LMO=[(cKDTree(c),R.min(1),L) for q in pickle.load(open(O+'w/looms.pkl','rb')).values() for c,R,L in q]
objs,LM,MM=M.run(D,O+('w/pre.blend' if PRE else 'zone_cabin.blend'),O+('w/pre.json' if PRE else 'anchors.json'),extra,prefix='cabin')
pickle.dump({n:(v,t,[tuple(objs[n].data.materials[p.material_index].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) for p in objs[n].data.loop_triangles]) for n,(v,t) in MM.items()},open(O+'w/mine.pkl','wb'))
print('clip legs',{n:[c['leg'] for c in L] for n,L in D['clips'].items()});print('loom radius',{n:[round(float(l.R.max()),2) for l in L] for n,L in LM.items()})
pickle.dump({n:[(l.c,l.R,l.L) for l in L] for n,L in LM.items()},open(O+'w/looms.pkl','wb'))
