"""All systems together -> out/bay.blend, out/paths.json and work/bay_raw.glb (shading baked into vertex colour).
./b.sh model/export.py -- [samples, 0 = no baking]"""
import os,sys,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
AO=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 24;OUT=ROOT+'/out'
os_=load();s=bpy.context.scene
from tex_here import tex_here;tex_here()
from late import split
rest,*groups=split(os_)
P={i:l['path'] for i,l in REG.items()}|{i:l['path'] for f in SYSTEMS if os.path.exists(f'{WORK}/sys_{f}.json') for l in json.load(open(f'{WORK}/sys_{f}.json')) for i in [l['id']]}
json.dump({n:[[round(q.x*.1,4),round(q.z*.1,4),round(-q.y*.1,4)] for q in spline([V(p) for p in P[i]],.5)] for n,i in(('bypass_hose','bypass_hose'),('throttle_body_hose','throttle_body_hose_in'))},open(OUT+'/paths.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/bay.blend',copy=True,compress=True)
if AO:
    s.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;gpu=sys.platform=='darwin'
    if gpu:
        pr.compute_device_type='METAL';pr.get_devices()
        for d in pr.devices:d.use=d.type=='METAL'
    s.cycles.device='GPU' if gpu else 'CPU';s.cycles.samples=AO;s.world=s.world or bpy.data.worlds.new('w');s.world.light_settings.distance=14
    for o in os_:
        o.data.color_attributes.active_color=o.data.color_attributes.new('Col','BYTE_COLOR','CORNER')
    def bake(sel,hidden):
        if not sel:return
        bpy.ops.object.select_all(action='DESELECT')
        for o in os_:o.hide_render=o in hidden
        for o in sel:o.select_set(True)
        bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    t=time.time();[bake(g,sum(groups[k:],[])) for k,g in enumerate((rest,*groups))]
    for o in os_:o.hide_render=False
    print('BAKED',round(time.time()-t),'s')
    for o in os_:
        me=o.data;c=me.color_attributes['Col'].data;a=np.empty(len(c)*4,'f');c.foreach_get('color',a);a=a.reshape(-1,4)[:,0]
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);n=len(me.vertices);v=np.bincount(vi,a,n)/np.maximum(np.bincount(vi,minlength=n),1)
        ed=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);dg=np.maximum(np.bincount(ed.ravel(),minlength=n),1)
        for _ in range(2):v=.5*v+.5*(np.bincount(ed[:,0],v[ed[:,1]],n)+np.bincount(ed[:,1],v[ed[:,0]],n))/dg
        w=(np.clip(v*1.15,.05,1)**.85)[vi];c.foreach_set('color',np.stack([w,w,w,np.ones_like(w)],1).astype('f').ravel())
    for m in bpy.data.materials:
        if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes:continue
        nt=m.node_tree;i=nt.nodes['Principled BSDF'].inputs['Base Color'];mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
        if i.links:nt.links.new(i.links[0].from_socket,mx.inputs[6])
        else:mx.inputs[6].default_value=i.default_value
        nt.links.new(v.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],i)
for o in os_:
    o.scale=(.1,)*3;o.location*=.1
    for k in list(o.keys()):del o[k]
bpy.ops.export_scene.gltf(filepath=WORK+'/bay_raw.glb',export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_yup=True,export_apply=True,export_vertex_color='MATERIAL' if AO else 'NONE',export_attributes=False,export_cameras=False,export_lights=False,export_extras=False)
print('EXPORTED',len(os_),'objects',os.path.getsize(WORK+'/bay_raw.glb')//1000,'kB')
