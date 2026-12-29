"""x_shell + x_trim + x_mech -> work/x_door.blend (both doors, moved to the measured door gap with door_fit.py, shading baked) and work/door_raw.glb.   python3 model/x_door.py [samples]
The passenger's door is the same meshes in mirrored objects, names ending in _r. Parts are shaded in layers, so nothing under a part that comes off is black."""
import os,sys,time;AO=int(sys.argv[1]) if len(sys.argv)>1 else 24;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
C=bpy.context.scene.collection;os_=[]
for f in('shell','trim','mech'):
    with bpy.data.libraries.load(f'{WORK}/x_{f}.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o.type!='MESH':continue
        C.objects.link(o);o['from']=f;o.hide_render=False;os_.append(o)
        for s in o.material_slots:                      # one copy of every shared material
            n=s.material.name.split('.')[0]
            if n in bpy.data.materials and s.material.name!=n:s.material=bpy.data.materials[n]
for o in os_:assert o.name.startswith('door_') and '.' not in o.name,o.name;assert o.rotation_euler.to_matrix()==Matrix.Identity(3) or o.rotation_euler.to_quaternion().angle<1e-6,o.name
import door_fit as F
def islands(me):
    n=len(me.vertices);par=list(range(n))
    def f(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for e in me.edges:
        a,b=f(e.vertices[0]),f(e.vertices[1])
        if a!=b:par[a]=b
    return np.array([f(i) for i in range(n)])
for o in os_:                                           # the parts are built on the first door, then moved to the measured one
    k,c=F.group(o.name)
    if k=='stay':continue
    me=o.data;L=np.array(o.location);p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3).astype(float)+L
    if k=='solid':d=np.repeat(F.base(c),len(p),0);l=F.base(c)[0]
    elif k=='own' and L.any():l=F.move(L);d=np.repeat([l],len(p),0)
    elif k=='own':
        isl=islands(me);d=np.zeros_like(p);l=np.zeros(3)
        for i in set(isl):w=isl==i;d[w]=F.move((p[w].min(0)+p[w].max(0))/2)
    else:d=F.field(p,F.CABLES if k=='cable' else F.DISCS);l=F.field(L,F.CABLES if k=='cable' else F.DISCS)[0] if L.any() else np.zeros(3)
    me.vertices.foreach_set('co',(p+d-L-l).astype('f').ravel());o.location=L+l;me.update()
ONCE={o.name for o in os_ if o.name.startswith('door_window_switch')}
COVER=('door_trim','door_speaker_grille');SHEET=('door_screen','door_pad','door_speaker','door_inner')
def layer(o):
    n=o.name
    if n.startswith(COVER) or n in('door_inner_handle_cover',):return 0
    if n.startswith(SHEET):return 1
    if o['from']=='shell' or n.startswith(('door_outer','door_harness')):return 2
    return 3
clear=lambda o:any('glass' in m.name and 'weather' not in m.name or 'screen' in m.name or 'grease' in m.name for m in o.data.materials)
main=[o for o in os_ if not o.name.endswith('_r')]
for o in os_:
    if not o.data.color_attributes:o.data.color_attributes.new('Col','BYTE_COLOR','CORNER')
    o.data.color_attributes.active_color=o.data.color_attributes[0];o.data.color_attributes.render_color_index=0
    n=len(o.data.color_attributes[0].data);o.data.color_attributes[0].data.foreach_set('color',np.ones(n*4,'f'))
if AO:
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=AO;s.world=bpy.data.worlds.new('w');s.world.light_settings.distance=9
    t=time.time()
    for k in range(4):
        sel=[o for o in main if layer(o)==k and not clear(o)]+([o for o in os_ if o.name.endswith('_r')] if k==0 else [])
        see=set(sel)|{o for o in main if layer(o)>=k and not clear(o) and k<3 and not(k==2 and layer(o)==3)}
        for o in os_:o.hide_render=o not in see
        bpy.ops.object.select_all(action='DESELECT')
        for o in sel:o.select_set(True)
        bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    print('BAKED',round(time.time()-t),'s')
    for o in os_:
        o.hide_render=False
        if clear(o):continue
        me=o.data;c=me.color_attributes[0].data;a=np.empty(len(c)*4,'f');c.foreach_get('color',a);a=a.reshape(-1,4)[:,0]
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);n=len(me.vertices);v=np.bincount(vi,a,n)/np.maximum(np.bincount(vi,minlength=n),1)
        ed=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);dg=np.maximum(np.bincount(ed.ravel(),minlength=n),1)
        for _ in range(2):v=.5*v+.5*(np.bincount(ed[:,0],v[ed[:,1]],n)+np.bincount(ed[:,1],v[ed[:,0]],n))/dg
        w=(np.clip(v*1.15,.3,1)**.85)[vi];c.foreach_set('color',np.stack([w,w,w,np.ones_like(w)],1).astype('f').ravel())
have={o.name for o in os_}
for o in list(os_):
    if o.name in ONCE or o.name.endswith('_r') or o.name+'_r' in have:continue
    q=o.copy();q.name=o.name+'_r';q.location.x=-o.location.x;q.scale=(-1,1,1);C.objects.link(q);os_.append(q)
bpy.data.libraries.write(WORK+'/x_door.blend',set(os_),fake_user=True)
if AO:
    for m in {s.material for o in os_ for s in o.material_slots}:
        nt=m.node_tree;i=nt.nodes['Principled BSDF'].inputs['Base Color'];mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
        if i.links:nt.links.new(i.links[0].from_socket,mx.inputs[6])
        else:mx.inputs[6].default_value=i.default_value
        nt.links.new(v.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],i)
for o in os_:
    o.location*=.1;o.scale=[x*.1 for x in o.scale]
    for k in list(o.keys()):del o[k]
bpy.ops.export_scene.gltf(filepath=WORK+'/door_raw.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_yup=True,export_apply=False,export_vertex_color='MATERIAL' if AO else 'NONE',export_attributes=False,export_cameras=False,export_lights=False,export_extras=False)
print('EXPORTED',len(os_),'objects',sum(len(o.data.polygons) for o in main),'tris one door',os.path.getsize(WORK+'/door_raw.glb')//1000,'kB')
