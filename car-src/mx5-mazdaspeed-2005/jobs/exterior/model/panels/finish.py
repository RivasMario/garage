"""Adds the parts modeled in car coordinates (splash shields, pillar seal) and hangs the joints on the finished body.   python3 finish.py IN OUT BODY_ANCHORS
IN = result of flank.py. Joints that the body's own file already lists under the same id are left out here."""
import sys,os,json,copy,bpy
D=os.path.dirname(os.path.abspath(__file__));I,O,BA=sys.argv[1:4];os.makedirs(O,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);A=[];keep={}
for f in(I+'/x_exterior.blend',D+'/shield.blend',D+'/seal.blend',D+'/aftermarket_headlamps.blend'):
    with bpy.data.libraries.load(f) as (s,d):d.objects=s.objects
    for o in d.objects:
        if not o or o.type!='MESH':continue
        A.append(o)
        for sl in o.material_slots:n=sl.material.name.split('.')[0];keep.setdefault(n,sl.material);sl.material=keep[n]
for n,m in keep.items():
    x=bpy.data.materials.get(n)
    if x and x is not m:x.name='old_'+n
    m.name=n
names={o.name for o in A};assert not[n for n in names if '.' in n],names
J=json.load(open(I+'/anchors.json'))
for g in('shield','seal'):J.update(json.load(open(f'{D}/{g}.json')))
TO=[(('side_step_clips.low','side_step_fasteners.rear'),'sill_left'),(('trunk_hinge.body','trunk_hinge_nuts.body'),'rear_bulkhead'),(('soft_top.body.60','rain_rail_nuts.60','soft_top.body.83','rain_rail_nuts.83'),'top_well_side_left'),(('soft_top.body.106','rain_rail_nuts.106','beltline_cover'),'rear_quarter_inner_left'),(('soft_top.body.','rain_rail_nuts.'),'rear_bulkhead'),(('rbeam','tail_lamp','rbumper.plate','rbumper_plate'),'rear_end_panel'),(('rbumper','rear_bumper'),'rear_corner_left')]
for k in('rear_fender.sill','rear_fender.arch'):J.pop(k,None)      # the rear body lists its welds
for k in('side_marker_rear_screw.1','side_marker_rear_screw.2'):J[k]['a']='side_marker_rear';J[k]['at']=[round(p-1.3*d,2) for p,d in zip(J[k]['at'],J[k]['dir'])]      # threads into the marker's plate behind the cover
B=json.load(open(BA));N={}
for k,v in J.items():
    if k in B:continue
    if v['a']=='body':
        for p,t in TO:
            if k.startswith(p) and v['at'][1]>80:v['a']=t;break
    N[k]=v
    # parts that exist once for both sides: the passenger's joint is written out
    if v['a'].endswith('_left') and v['b']+'_r' not in names and v['at'][0]>1 and k[-2:] not in('.d','.p'):
        w=copy.deepcopy(v);w['a']=v['a'][:-5]+'_right';w['at'][0]*=-1;w['dir'][0]*=-1;N[k+'.passenger']=w
    elif v['a'] in('rear_end_panel','rear_bulkhead') and v['b']+'_r' not in names and v['at'][0]>1 and not any(q['b']==v['b'] and abs(q['at'][0]+v['at'][0])<.1 and abs(q['at'][1]-v['at'][1])<.1 for q in J.values()):
        w=copy.deepcopy(v);w['at'][0]*=-1;w['dir'][0]*=-1;N[k+'.passenger']=w
for k,v in list(N.items()):      # neither part has a passenger's twin: the check doesn't mirror these
    if v['a'] in names and v['a']+'_r' not in names and v['b']+'_r' not in names and v['at'][0]>1 and k[-2:]!='.d' and k+'.passenger' not in N and not any(q['a']==v['a'] and q['b']==v['b'] and abs(q['at'][0]+v['at'][0])<.2 and abs(q['at'][1]-v['at'][1])<.2 for q in N.values()):
        w=copy.deepcopy(v);w['at'][0]*=-1;w['dir'][0]*=-1;N[k+'.passenger']=w
# the aftermarket lamps sit on every point of the factory ones, also the plugs and sockets of other jobs
import glob
S=os.environ.get('SRC',D+'/../../../..');NEW={'headlamps':'aftermarket_headlamps','tail_lamp':'tail_lamp_aftermarket','tail_lamp_r':'tail_lamp_aftermarket_r'}
for f in[S+'/spec/anchors.json',*sorted(glob.glob(S+'/jobs/*/anchors.json'))]:
    if f.endswith('/jobs/exterior/anchors.json'):continue
    for k,v in json.load(open(f)).items():
        if k.startswith('headlamps.low_beam_socket'):continue      # the xenon harness holds these plugs
        if v and {v['a'],v['b']}&set(NEW):
            w=copy.deepcopy(v);w.pop('pads',None)
            for s_ in'ab':w[s_]=NEW.get(w[s_],w[s_])
            N[k+'.aftermarket']=w
# the dark sheet inside the tail lamp stands on small pegs on the housing
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from mathutils import Vector
o=next(q for q in A if q.name=='tail_lamp');twin=next(q for q in A if q.name=='tail_lamp_r')
for q in A:
    if not q.users_collection:bpy.context.scene.collection.objects.link(q)
v=np.array([x.co for x in o.data.vertices]);e=np.array([x.vertices[:] for x in o.data.edges]);_,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),)*2),False)
c=np.bincount(l);sh=[i for i in range(len(c)) if c[i]==113];assert len(sh)==2,c
P0,P1=v[l==sh[0]],v[l==sh[1]];main=v[(l!=sh[0])&(l!=sh[1])];T=cKDTree(main);d,ix=T.query(P0);pegs=[]
for f in(0,1,2,3):
    lo,hi=P0[:,0].min(),P0[:,0].max();m=np.where((P0[:,0]>=lo+(hi-lo)*f/4)&(P0[:,0]<=lo+(hi-lo)*(f+1)/4))[0];i=m[d[m].argmin()];q=main[ix[i]];j=np.linalg.norm(P1-P0[i],axis=1).argmin();u=(P0[i]-q)/np.linalg.norm(P0[i]-q);a_=q-u*.06;b_=P0[i]+u*.06
    for s_,t_ in((a_,b_),(q-u*.06,P1[j]+(P1[j]-q)/np.linalg.norm(P1[j]-q)*.06)):
        L_=t_-s_;bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.12,depth=float(np.linalg.norm(L_)),location=tuple((s_+t_)/2));k_=bpy.context.object;k_.rotation_mode='QUATERNION';k_.rotation_quaternion=Vector(L_).to_track_quat('Z','Y');k_.data.materials.append(keep['plastic']);pegs.append(k_)
print('pegs',d.min().round(2));bpy.ops.object.select_all(action='DESELECT')
for q in pegs:q.select_set(True)
twin.data=o.data.copy() if False else twin.data
old=o.data;me=o.data.copy();o.data=me;o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();twin.data=o.data;old.name='old_lamp'
for p in(D+'/../../../../model',os.environ.get('SRC','')+'/model'):sys.path.append(p)
from tex_here import tex_here;tex_here()
for q in A:      # one or the other: neither shades the other
    if q.name.startswith('tail_lamp_aftermarket'):q['swap']='new'
    elif q.name in('tail_lamp','tail_lamp_r'):q['swap']='old'
bpy.data.libraries.write(O+'/x_exterior.blend',set(A));json.dump(N,open(O+'/anchors.json','w'),indent=0)
print(len(A),'objects',len(N),'joints',{v['a'] for v in N.values()}-names,[k for k,v in N.items() if v['a']=='body'])
