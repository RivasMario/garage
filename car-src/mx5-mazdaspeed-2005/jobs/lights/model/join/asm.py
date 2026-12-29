"""joins the three zones (bay, cabin, back) into work/x_power.blend, x_lights.blend and x_grommet.blend; wires that go through two zones become one object.
Zones: folder ZONES with f1/, r4/, r3/ (zone_*.blend, anchors.json). Output: OUT."""
import bpy,json,sys,os,math,numpy as np
ZONES='/root/pl/z4/';OUT='/root/pl/z4/i/work/';sys.path.insert(0,'/root/g/model');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_i import pieces,arr
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
Z=(('bay','f1/zone_bay.blend'),('cabin','r4/zone_cabin.blend'),('back','r3/zone_back.blend'))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene.collection
G={}
for z,f in Z:
    with bpy.data.libraries.load(ZONES+f) as(a,b):names=list(a.objects);b.objects=list(a.objects)
    for n,o in zip(names,b.objects):
        if o.type!='MESH' or not len(o.data.polygons):print('skip',n);continue
        S.objects.link(o);G.setdefault(n,[]).append(o)
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
for m in list(bpy.data.materials):                                   # one material per name
    b=m.name.split('.')[0]
    if b!=m.name and b in bpy.data.materials:m.user_remap(bpy.data.materials[b])
for n,l in G.items():
    for o in l:
        if o.modifiers:o.data=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep);o.modifiers.clear()
    if len(l)>1:
        for o in l:o.data=o.data.copy();o.data.transform(o.matrix_world);o.matrix_world.identity()
        bpy.ops.object.select_all(action='DESELECT')
        for o in l:o.select_set(True)
        bpy.context.view_layer.objects.active=l[0];bpy.ops.object.join()
for n,l in G.items():l[0].name='T_'+n
for n,l in G.items():l[0].name=n;l[0].data.name=n
assert all(l[0].name==n for n,l in G.items())

# ---- after joining ----
def raw(n,vs,fs,m,smooth=40):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in vs],[],fs);me.materials.append(bpy.data.materials[m]);o=bpy.data.objects.new(n,me);S.objects.link(o);me.update()
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(smooth));return o
def add(o,parts):
    bpy.ops.object.select_all(action='DESELECT')
    for q in[o]+parts:q.select_set(True)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
def ring(c,x,y,r,k):return [c+x*(r*math.cos(2*math.pi*j/k))+y*(r*math.sin(2*math.pi*j/k)) for j in range(k)]
def turned(n,P,at,d,m,seg=28):
    """closed body from a profile (radius, along d); a radius of 0 closes it"""
    d=V(d).normalized();x=d.orthogonal().normalized();y=d.cross(x);vs=[];fs=[]
    for r,z in P:vs+=ring(V(at)+d*z,x,y,max(r,1e-4),seg)
    for a in range(len(P)-1):
        for j in range(seg):fs.append((a*seg+j,a*seg+(j+1)%seg,(a+1)*seg+(j+1)%seg,(a+1)*seg+j))
    fs+=[tuple(range(seg))[::-1],tuple(range((len(P)-1)*seg,len(P)*seg))];return raw(n,vs,fs,m)
# clips of the bay: the full shape (the lighter one of the zone falls apart)
with bpy.data.libraries.load(ZONES+'f1/x_bay_wires.blend') as(a,b):b.objects=['lamp_loom_clips','pwr_loom_clips']
for o in b.objects:
    old=G[o.name.split('.')[0]][0];o.data.transform(o.matrix_world);old.data=o.data
    for i,m in enumerate(old.data.materials):old.data.materials[i]=bpy.data.materials.get(m.name.split('.')[0],m)
# driver's firewall grommet: one hole for our wires and for the cable of the clutch switch
GROMMET=dict(at=(65.2,54,-7.6),hole=1.4,flange=.4,wall=2.,front=1.5,rear=2.4,bores=((65.6,.62,.2),(64.3,.36,.14)))
def driver_grommet(g):
    w=g['wall'];h=g['hole'];f=h+g['flange'];at=g['at'];c=lambda x,r,a,b:turned('t',[(r-.04,a),(r,a+.05),(r,b-.05),(r-.04,b)],(x,at[1],at[2]),(0,1,0),'wire_rubber',22)
    o=turned('lamp_firewall_grommet_',[(h-.12,-w-.45),(f-.06,-w-.32),(f,-w-.24),(f,-w-.02),(h,-w-.02),(h,.02),(f,.02),(f,.24),(f-.06,.32),(h-.12,.45)],at,(0,1,0),'wire_rubber',36)
    def cut(q,op):
        m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.solver='EXACT';m.object=q;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(q)
    for x,r,t in g['bores']:cut(c(x,r+t,-w-g['front'],g['rear']),'UNION')
    for x,r,t in g['bores']:cut(turned('t',[(r,-9),(r,9)],(x,at[1],at[2]),(0,1,0),'wire_rubber',22),'DIFFERENCE')
    o.data.set_sharp_from_angle(angle=math.radians(35));return o
o=G['lamp_firewall_grommet'][0];n=driver_grommet(GROMMET);o.data=n.data;o.matrix_world.identity();bpy.data.objects.remove(n)
# splices: the taped joint and its wire become one piece (a crimp inside the tape)
SPEC={**json.load(open(ZONES+'power.json')),**json.load(open(ZONES+'lights.json'))};WIRES=set(SPEC)
from scipy.spatial import cKDTree
for n in sorted(WIRES&set(G)):
    o=G[n][0]
    for _ in range(4):
        g=pieces(o,groups=True)
        if len(g)<2:break
        v,_e=arr(o);tape=[]
        for m in g:
            q=[o.data.materials[p.material_index].name.startswith('tapeblk') for p in o.data.polygons if m[p.vertices[0]]];tape.append(all(q))
        many=len(SPEC[n]['colors'])>1                       # strands of different colors stay apart
        best=min(((lambda d,i:(d.min(),a,b,v[g[b]][d.argmin()],v[g[a]][i[d.argmin()]]))(*cKDTree(v[g[a]]).query(v[g[b]])) for a in range(len(g)) for b in range(a+1,len(g)) if not many or tape[a]!=tape[b]),key=lambda q:q[0],default=(9,0,0,0,0))
        d,_a,_b,p,q=best
        if d>.25:break
        z=V(q-p).normalized();x=z.orthogonal().normalized();y=z.cross(x);p,q=V(p)-z*.03,V(q)+z*.03;r=.05
        cap=raw('c',ring(p,x,y,r,6)+ring(q,x,y,r,6),[(j,(j+1)%6,6+(j+1)%6,6+j) for j in range(6)]+[tuple(range(6))[::-1],tuple(range(6,12))],'tapeblk');add(o,[cap]);print('crimp',n,np.round(p,2),round(float(d),3))
# hand-over of the battery cable at the floor: one wrap of tape over both covers
HAND=((-23.6,60,-51.2),(0,-.62,.78));k=[]
for n in('pwr_loom_battery','pwr_loom_rear'):
    v,_=arr(G[n][0]);k.append(v[np.linalg.norm(v-HAND[0],axis=1)<3])
k=np.concatenate(k);d=np.array(HAND[1])/np.linalg.norm(HAND[1]);z=(k-HAND[0])@d;k=k[abs(z)<1.6];z=z[abs(z)<1.6];mid=k-HAND[0]-z[:,None]*d;x=np.array((1.,0,0));y=np.cross(d,x);a=np.c_[mid@x,mid@y];ce=(a.max(0)+a.min(0))/2;R=np.linalg.norm(a-ce,axis=1).max();print('wrap: middle',ce.round(3),'radius',R.round(3))
at=np.array(HAND[0])+x*ce[0]+y*ce[1]
add(G['pwr_loom_battery'][0],[turned('w',[(R-.12,-1.9),(R+.03,-1.88),(R+.045,-.9),(R+.06,-.88),(R+.045,.2),(R+.06,.22),(R+.045,1.3),(R+.03,1.88),(R-.12,1.9)],at,d,'tapeblk',20)])
for n in list(G):
    for i,l in enumerate(G[n][1:]):pass
sets={'power':[],'lights':[],'grommet':[]}
for n,l in G.items():sets['power' if n.startswith('pwr_') else 'lights' if n.startswith('lamp_') else 'grommet'].append(l[0])
for k,v in sets.items():
    bpy.data.libraries.write(OUT+f'x_{k}.blend',set(v),fake_user=True);print(k,len(v),'objects',sum(len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons) for o in v),'triangles')
# joints
J={'power':{},'lights':{},'grommet':{}}
for z,f in(('bay','f1'),('cabin','r4'),('back','r3')):
    for i,j in json.load(open(ZONES+f+'/anchors.json')).items():
        b=j.get('b','')
        k=next((s for p,s in(('pwr_','power'),('lamp_','lights')) if b.startswith(p)),None) or ('grommet' if 'grommet' in b else 'power' if j['a'].startswith('pwr_') else 'lights')
        i=i if i.startswith((z+'.','power.','wire.')) else f'{z}.{i}'          # power.* and wire.firewall_grommet: ids the body file already has, ours win
        if i.startswith(('cabin.wire_firewall_grommet.','cabin.lamp_firewall_grommet.')):continue      # the bay has the same joints
        assert i not in J[k],i
        J[k][i]=j
L=J['lights'];mir=lambda j:{**j,'a':j['a']+('' if j['a'] in('rear_end_panel',) else '_r'),'b':j['b']+'_r','at':[-j['at'][0]]+j['at'][1:],'dir':[-j['dir'][0]]+j['dir'][1:]}
L['back.lamp.plate_plug.r']=mir(L['back.lamp.plate_plug']);L['back.lamp.tail_plug.r']=mir(L['back.lamp.tail_plug'])
for i in('turn','reverse'):L[f'back.lamp.tail_socket.{i}.r']=mir(L[f'back.lamp.tail_socket.{i}'])
g=L['bay.lamp_firewall_grommet'];g['at']=[*map(float,GROMMET['at'])];g['size']=GROMMET['hole']*2
L['bay.lamp_firewall_grommet.clutch_cable']={'a':'lamp_firewall_grommet','b':'pedal_harness','type':'bore','at':[64.3,54.0,-7.6],'dir':[0,1,0],'size':.72,'src':'estimate','by':'itself'}
for n in('power','lights'):
    for i,j in J[n].items():
        if '.on.' in i and j['a'] in WIRES:                  # a cover's joint sits on the wire it holds
            o=G[j['a']][0];t=BVHTree.FromPolygons([o.matrix_world@q.co for q in o.data.vertices],[p.vertices for p in o.data.polygons]);p,_n,_i,d=t.find_nearest(V(j['at']))
            if d>.5:print('joint moved',i,round(d,2));j['at']=[round(x,3) for x in p]
json.dump(J,open(OUT+'joints.json','w'))
for k,v in J.items():json.dump(v,open(OUT+f'anchors_{k}.json','w'),indent=1);print(k,len(v),'joints')
own=set(G);oth=sorted({x for v in J.values() for j in v.values() for x in(j['a'],j.get('b')) if x and x not in own});print('neighbours',oth)
have={x for v in J.values() for j in v.values() for x in(j.get('b'),)};print('no joint',sorted(own-have))
