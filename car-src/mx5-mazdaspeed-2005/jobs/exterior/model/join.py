"""Puts the built parts together, moves them from the build frame to the car (nose.car), writes x_exterior.blend and anchors.json"""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,nose
D=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True);A=[]
for f in('cover','lip','beam','mesh'):
    with bpy.data.libraries.load(f'{D}/{f}.blend') as (s,d):d.objects=s.objects
    A+=[o for o in d.objects if o]
for o in A:
    bpy.context.scene.collection.objects.link(o)
    for sl in o.material_slots:
        n=sl.material.name.split('.')[0]
        if n in bpy.data.materials:sl.material=bpy.data.materials[n]
m=bpy.data.materials['amber'];m.name='markerlens';b=m.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(.15,.135,.11,1);b['Alpha'].default_value=.88   # clear, slightly smoked, as on this car
for me in {o.data for o in A}:
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);n=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',n)
    me.vertices.foreach_set('co',nose.car(v.reshape(-1,3)).astype('f').ravel());n=n.reshape(-1,3)/nose.SC;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;me.update();me.normals_split_custom_set(n.tolist());me.update()
bpy.context.view_layer.update();os.makedirs(OUT,exist_ok=True);bpy.data.libraries.write(OUT+'/x_exterior.blend',set(A))
J=json.load(open(D+'/anchors.json'))
for k,v in J.items():
    v['at']=nose.car(v['at']).round(2).tolist()
    d=np.array(v['dir'])/nose.SC;v['dir']=(d/np.linalg.norm(d)).round(3).tolist()
    if isinstance(v['size'],(int,float)):v['size']=round(v['size']*1.033,2)
p=nose.car(nose.snap('cover',(0,-59,-40.6)));J['grille_mesh']=dict(a='front_bumper_cover',b='grille_mesh',type='plug',at=[0,round(float(p[1])+2.6,2),round(float(p[2])+1.0,2)],dir=[0,-1,0],size=2,src='photo scan',by='itself')
json.dump(J,open(OUT+'/anchors.json','w'),indent=0)
print(sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in A))
for k in('beam.top.d','beam.bottom.d','bumper.ear.d','side_marker.d','bumper_arch_clips.d3'):print(k,J[k]['at'])
