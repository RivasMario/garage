"""Puts the remodeled parts of incoming/parts into this work copy: joints into spec/anchors.json (what sat on `body` goes to the panel that is there), objects into work/solids.blend.
./b.sh body/with_parts.py            writes also body/parts_add/{anchors.json,removed_joints.json,x_parts.blend}, a folder for ./check_all.sh --add"""
import json,os,glob,shutil,bpy
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));IN='/mnt/project-files/garage-app/incoming/parts';F=R+'/spec/anchors.json';J=json.load(open(F))
def panel(j,k):
    if j['a']!='body':return j['a']
    if j.get('on'):return None
    x,y,z=j['at'];S='left' if x>0 else 'right'
    if y>54:return 'body'
    if y<-22 and z>-27:return 'radiator_support'
    if z<=-27.4 and 36<abs(x)<46.5:return 'frame_rail_'+S
    return 'inner_fender_'+S
# lamps: the version that fits today's body, until the second pass
src=lambda p:[f for f in glob.glob(IN+'/*/'+p) if '/headlamps/' not in f]+glob.glob(IN+'/headlamps/first_version/'+p)
OLD=dict(J);D={};gone=[]
for f in sorted(src('anchors.json')):
    for k,j in json.load(open(f)).items():
        if j is None:gone.append(k);J.pop(k,None);continue
        j=dict(j)
        if j['a']=='body':
            p=panel(j,k)
            if p is None:p=J[k]['a'] if k in J else 'body';print('measured from another joint',k,j['on'],'->',p)
            j['a']=p
        o=OLD.get(k)
        if o and o.get('pads') and not j.get('pads') and max(abs(a-b) for a,b in zip(o['at'],j['at']))<1:j['pads']=[[round(q+a-b,2) for q,a,b in zip(p,o['at'],j['at'])] for p in o['pads']];j.pop('open',None)   # measured on the new body before
        D[k]=j;J[k]=j
json.dump(J,open(F,'w'),indent=0)
O=R+'/body/parts_add';os.makedirs(O,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=R+'/work/solids.blend');new=[]
for f in sorted(src('*.blend')):
    before=set(bpy.data.objects)
    with bpy.data.libraries.load(f) as(a,b):names=list(a.objects);b.objects=list(names)
    for n,o in zip(names,b.objects):
        n=n.split('.')[0];old=bpy.data.objects.get(n)
        if old and old is not o:bpy.data.objects.remove(old)
        o.name=n;new.append(o);o['sys']=o.get('sys','solids');print(' ',os.path.basename(f),n,len(o.data.polygons),dict(o.items()))
        c=bpy.context.scene.collection.children
        (c[0] if len(c) else bpy.context.scene.collection).objects.link(o)
        for s in o.material_slots:
            m=s.material.name.split('.')[0];q=bpy.data.materials.get(m)
            if q:s.material=q
bpy.data.libraries.write(O+'/x_parts.blend',set(new),fake_user=True,compress=True)
bpy.ops.wm.save_as_mainfile(filepath=R+'/work/solids.blend')
names={o.name for o in new}
for f in glob.glob(R+'/work/sys_*.blend'):
    bpy.ops.wm.open_mainfile(filepath=f);k=[o for o in bpy.data.objects if o.name in names]
    if k:print(os.path.basename(f),'replaced',[o.name for o in k]);[bpy.data.objects.remove(o) for o in k];bpy.ops.wm.save_as_mainfile(filepath=f)
json.dump(D,open(O+'/anchors.json','w'),indent=1);json.dump(gone,open(O+'/removed_joints.json','w'))
print(len(D),'joints',len(gone),'gone',len(new),'objects',sum(len(o.data.polygons) for o in []))
