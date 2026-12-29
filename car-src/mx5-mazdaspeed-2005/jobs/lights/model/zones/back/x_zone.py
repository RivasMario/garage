"""Merge: battery + rear parts + wires -> zone_back.blend, anchors.json, cavities.json"""
import bpy,json
P='/root/pl/z4/r3/';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;mats={}
for f in('battery','rear','wires'):
    with bpy.data.libraries.load(P+f'w/{f}.blend') as (a,b):b.objects=a.objects
    for o in b.objects:
        if o.type!='MESH':continue
        assert '.' not in o.name,o.name
        sc.collection.objects.link(o);o.data.name=o.name;o.parent=None
        for s in o.material_slots:
            n=s.material.name.split('.')[0];s.material=mats.setdefault(n,s.material)
for n,m in mats.items():
    if m.name!=n:
        q=bpy.data.materials.get(n)
        if q and q is not m:q.name='old_'+n
        m.name=n
for _ in range(3):bpy.ops.outliner.orphans_purge(do_recursive=True)
O=[o for o in sc.objects];T=0;bad=[]
for o in O:
    o.data.calc_loop_triangles();T+=len(o.data.loop_triangles)
    if tuple(o.scale)!=(1,1,1) or o.location.length>1e-6:bad.append(o.name)
A={}
for k in 'acw':
    d=json.load(open(P+f'w/anch_{k}.json'));d=d.get('joints',d) if k=='w' else d;assert not set(A)&set(d),set(A)&set(d);A.update(d)
import pickle;KN=set(pickle.load(open(P+'w/all.pkl','rb')))|{o.name for o in O}
for k,j in list(A.items()):                                        # passenger's side: mirror of the driver's side
    if j['b'] in('lamp_plate_light','lamp_plate_socket','lamp_tail_sockets'):
        f=lambda n:n+'_r' if n+'_r' in KN else n
        if any(q['b']==f(j['b']) and q['a']==f(j['a']) for q in A.values()):continue
        m=json.loads(json.dumps(j));m.update(a=f(j['a']),b=f(j['b']),at=[-j['at'][0]]+j['at'][1:],dir=[-j['dir'][0]]+j['dir'][1:]);m['by']=[f(x) for x in j['by']] if isinstance(j['by'],list) else f(j['by']);A[k+'.r']=m
C={'_about':'Middle of every round cavity on the wire face (cm, car axes).'}
for k in 'ac':C.update({n:v for n,v in json.load(open(P+f'w/cav_{k}.json')).items() if n[0]!='_'})
json.dump(A,open(P+'anchors.json','w'),indent=1);json.dump(C,open(P+'cavities.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=P+'zone_back.blend',compress=True)
import pickle;N=set(pickle.load(open(P+'w/all.pkl','rb')));M={o.name for o in O}
print('objects',len(O),'tris',T,'materials',len(bpy.data.materials),sorted(m.name for m in bpy.data.materials),'moved',bad,'joints',len(A))
print('no joint:',M-{x for j in A.values() for x in(j['a'],j['b'])});print('unknown ends:',{x for j in A.values() for x in(j['a'],j['b'])}-M-N)
print('unknown by:',{x for j in A.values() for x in(j['by'] if isinstance(j['by'],list) else [j['by']])}-M-N)
print(sorted(M))
