"""One model file outside the engine bay: work/x_<key>.blend -> out/<key>.glb, ready for the app as base64 text in out/<key>.glb.txt
./b.sh model/export_area.py -- KEY [neighbour keys that cast shade, comma separated or -] [samples, 0 = no baking] [simplify error, 0.0003; 0 = keep every face]
Shadow order: an object that comes off before others can carry o['late'] = 1, 2, 3 ... (highest comes off first). It is hidden while the ones below it are baked.
Two parts that take the same place, one or the other: o['swap'] = 'old' / 'new'. Each is baked without the other.
A part that is looked at in the hand: o['alone'] = True. It is shaded only by itself. A name instead of True: shaded only by the objects with the same name.
Large bright sheets with slots and screw holes: o['plain'] = material name. The shade becomes an even gradient over that material, or every edge of a hole leaves streaks."""
import os,sys,time,subprocess,base64
import bpy,numpy as np
from mathutils import Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WORK=ROOT+'/work';OUT=ROOT+'/out'
a=sys.argv[sys.argv.index('--')+1:];KEY=a[0];NEAR=[k for k in a[1].split(',') if k and k!='-'] if len(a)>1 else [];AO=int(a[2]) if len(a)>2 else 24;SIMP=a[3] if len(a)>3 else '0.0003'
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def bring(key):
    with bpy.data.libraries.load(f'{WORK}/x_{key}.blend') as (src,dst):dst.objects=src.objects
    got=[o for o in dst.objects if o and o.type=='MESH' and len(o.data.polygons)]
    for o in got:s.collection.objects.link(o)
    return got
mine=bring(KEY);names=[o.name for o in mine];near=[o for k in NEAR for o in bring(k)]
bad=[n for n in names if '.' in n]
if bad:raise SystemExit('NAMES WITH A DOT (doubled?): '+', '.join(bad))
bpy.context.view_layer.update()
for o in mine:
    m=o.matrix_world.copy();o.parent=None;o.matrix_world=m
# a mirrored twin (name + _r) shares its mesh with the driver's side: baked once. Modifiers would undo the sharing, so they are applied first
dep=bpy.context.evaluated_depsgraph_get();done={}
for o in mine:
    if o.modifiers:
        k=(o.data.name,tuple(tuple(repr(getattr(m,p.identifier)) for p in m.bl_rna.properties if not p.is_readonly) for m in o.modifiers))
        if k not in done:done[k]=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep)
for o in mine:
    if o.modifiers:
        k=(o.data.name,tuple(tuple(repr(getattr(m,p.identifier)) for p in m.bl_rna.properties if not p.is_readonly) for m in o.modifiers));o.modifiers.clear();o.data=done[k]
first={}
for o in sorted(mine,key=lambda o:o.name.endswith('_r')):first.setdefault(o.data.name,o)
solo=list(first.values())
if AO:
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=AO;s.world=bpy.data.worlds.new('w');s.world.light_settings.distance=14
    for o in solo:o.data.color_attributes.active_color=o.data.color_attributes.new('Col','BYTE_COLOR','CORNER')
    t=time.time()
    # what is shaded together: the same o['late'], the same version of a part ('swap'), or one object alone
    SWAP=min((o['swap'] for o in solo if o.get('swap')),default='');lots={}
    own=lambda o:('' if not o.get('alone') else o['alone'] if isinstance(o['alone'],str) else 'object '+o.name)
    for o in solo:lots.setdefault((o.get('late',0),o.get('swap',''),own(o)),[]).append(o)
    for (g,w,al),sel in sorted(lots.items()):
        bpy.ops.object.select_all(action='DESELECT')
        for o in mine:o.hide_render=own(o)!=al if al else o.get('late',0)>g or bool(o.get('swap')) and o['swap']!=(w or SWAP)
        for o in near:o.hide_render=bool(al)
        for o in sel:o.select_set(True)
        bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    print('BAKED',round(time.time()-t),'s')
    for o in mine+near:o.hide_render=False
    for o in solo:
        me=o.data;c=me.color_attributes['Col'].data;v=np.empty(len(c)*4,'f');c.foreach_get('color',v);v=v.reshape(-1,4)[:,0]
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);n=len(me.vertices);v=np.bincount(vi,v,n)/np.maximum(np.bincount(vi,minlength=n),1)
        ed=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);dg=np.maximum(np.bincount(ed.ravel(),minlength=n),1)
        for _ in range(2):v=.5*v+.5*(np.bincount(ed[:,0],v[ed[:,1]],n)+np.bincount(ed[:,1],v[ed[:,0]],n))/dg
        w=(np.clip(v*1.15,.05,1)**.85)[vi]
        if o.get('plain'):
            mt=[bool(m) and m.name.split('.')[0]==o['plain'] for m in me.materials];co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);on=np.zeros(len(vi),bool)
            for p in me.polygons:
                if mt[p.material_index]:on[p.loop_start:p.loop_start+p.loop_total]=True
            X=np.c_[co[vi[on]],np.ones(on.sum())];hi=w[on]>=np.quantile(w[on],.4);w[on]=np.clip(X@np.linalg.lstsq(X[hi],w[on][hi],rcond=None)[0],.05,1)
        c.foreach_set('color',np.stack([w,w,w,np.ones_like(w)],1).astype('f').ravel())
    for m in bpy.data.materials:
        if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes:continue
        nt=m.node_tree;i=nt.nodes['Principled BSDF'].inputs['Base Color'];mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
        if i.links:nt.links.new(i.links[0].from_socket,mx.inputs[6])
        else:mx.inputs[6].default_value=i.default_value
        nt.links.new(v.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],i)
for o in near:bpy.data.objects.remove(o)
for o in mine:
    o.matrix_world=Matrix.Scale(.1,4)@o.matrix_world
    for k in list(o.keys()):del o[k]
os.makedirs(OUT,exist_ok=True);raw=f'{WORK}/{KEY}_raw.glb';uv=f'{WORK}/{KEY}_uv.glb';out=f'{OUT}/{KEY}.glb'
bpy.ops.export_scene.gltf(filepath=raw,export_format='GLB',export_image_format='WEBP',export_image_quality=82,export_yup=True,export_apply=True,export_vertex_color='MATERIAL' if AO else 'NONE',export_attributes=False,export_cameras=False,export_lights=False,export_extras=False)
def run(*c):
    if subprocess.run(c,cwd=ROOT,stdout=subprocess.DEVNULL).returncode:raise SystemExit('FAILED: '+' '.join(c[:3]))
run(sys.executable,'model/round_uv.py',raw,uv)
run('node_modules/.bin/gltf-transform','optimize',uv,out,'--compress','meshopt','--texture-compress','webp','--texture-size','1024','--simplify','false' if SIMP=='0' else 'true','--simplify-ratio','0.4' if SIMP=='0.0003' else '0','--simplify-error',SIMP,'--join','false','--flatten','false','--palette','false','--instance','false')
b=open(out,'rb').read();open(out+'.txt','wb').write(base64.b64encode(b))
print('PACKED',len(mine),'objects',round(len(b)/1048576,2),'MB of 2 (3 at most)','' if len(b)<3*1048576 else 'TOO BIG')
