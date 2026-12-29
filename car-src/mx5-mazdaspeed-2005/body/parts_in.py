"""The remodeled parts of incoming/parts into a copy that has the body: ./b.sh body/parts_in.py -- COPY   (after body/integrate.py, before the build)
joints, register, the two hoses of the power steering reservoir, and parts/remodel.blend, whose objects take the place of the ones of the same name at the end of model/solids.py"""
import bpy,json,sys,os
W=sys.argv[sys.argv.index('--')+1];H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=H+'/body/parts_add';IN='/mnt/project-files/garage-app/incoming/parts'
L=lambda p:json.load(open(p))
J=L(W+'/spec/anchors.json')
for k in L(A+'/removed_joints.json'):J.pop(k,None)
J.update(L(A+'/anchors.json'));json.dump(J,open(W+'/spec/anchors.json','w'),indent=0)
N={x['id']:x for x in L(IN+'/power_steering_reservoir/lines.json')};D=L(W+'/spec/lines.json')
for d in D:
    if d['id'] in N:d['path']=N[d['id']]['path']
json.dump(D,open(W+'/spec/lines.json','w'),indent=1,ensure_ascii=False)
LINE=lambda n:n.startswith(('ps_reservoir_return_hose','ps_suction_hose'))                # built from their paths by model/sys_oil_ps_ac.py
with bpy.data.libraries.load(A+'/x_parts.blend') as(a,b):names=[n for n in a.objects if not LINE(n)];b.objects=list(names)
for n,o in zip(names,b.objects):o.name=n;o['sys']='solids';o['finished']=True
bpy.data.libraries.write(W+'/parts/remodel.blend',set(b.objects),fake_user=True,compress=True)
R=L(W+'/spec/solids.json')
for n in names:
    if n not in R:R[n]=dict(name=n.replace('_',' ').capitalize(),page=None,confidence='estimate')
json.dump(R,open(W+'/spec/solids.json','w'),indent=1,ensure_ascii=False)
f=W+'/model/solids.py';s=open(f).read();m='# ================= save'
if 'remodel.blend' not in s:
    s=s.replace(m,'''# ================= remodeled parts: each takes the place of the one of the same name
with bpy.data.libraries.load(drive.A.ROOT+'/parts/remodel.blend') as(a,b):names=list(a.objects);b.objects=list(names)
for n,o in zip(names,b.objects):
    old=bpy.data.objects.get(n)
    if old and old is not o:bpy.data.objects.remove(old)
    o.name=n;lib.col.objects.link(o)
    for q in o.material_slots:
        k=q.material.name.split('.')[0]
        if k in MATS:q.material=MATS[k]
'''+m);open(f,'w').write(s)
print(len(names),'parts',len(J),'joints')
