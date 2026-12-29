"""Puts the front bumper and the eight panel groups into one x_exterior.blend with one anchors.json.   python3 join2.py FRONT_BUMPER_FOLDER OUT"""
import sys,os,json,bpy
D=os.path.dirname(os.path.abspath(__file__));FB,OUT=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
G='hood ffender rfender trunk rbumper tlamp tlamp_am wshield stop'.split()
DROP={'fuel_cap','trunk_striker','trunk_striker_bolts','trunk_lock_cylinder'}   # the central locking and chassis jobs have these parts
bpy.ops.wm.read_factory_settings(use_empty=True);A=[];keep={}
for f in[FB+'/x_exterior.blend']+[f'{D}/{g}.blend' for g in G]:
    with bpy.data.libraries.load(f) as (s,d):d.objects=s.objects
    for o in d.objects:
        if not o or o.type!='MESH' or o.name in DROP:continue
        bpy.context.scene.collection.objects.link(o);A.append(o)
        for sl in o.material_slots:
            n=sl.material.name.split('.')[0]
            if n=='glass' and 'x_exterior' not in f:n='clearglass'
            if n not in keep:keep[n]=sl.material
            sl.material=keep[n]
for n,m in keep.items():
    x=bpy.data.materials.get(n)
    if x and x is not m:x.name='old_'+n
    m.name=n
J=json.load(open(FB+'/anchors.json'))
for g in G:
    for k,v in json.load(open(f'{D}/{g}.json')).items():
        assert k not in J,k
        if {v['a'],v['b']}&DROP:continue
        J[k]=v
N={o.name for o in A};assert not[n for n in N if '.' in n],N
bpy.data.libraries.write(OUT+'/x_exterior.blend',set(A));json.dump(J,open(OUT+'/anchors.json','w'),indent=0)
print(len(A),'objects',len(J),'joints',sorted(keep));print('b not here:',sorted({v[s] for v in J.values() for s in'ab'}-N))
