"""Last step for the joints of the body, after joints_make, ps_hoses and reroute: fasteners of the radiator support, seats, contact places measured on the finished parts.
./b.sh body/joints_touch.py [-- pads]"""
import json,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/spec/anchors.json';J=json.load(open(F))
r=lambda p,n=3:[round(float(x),n) for x in p]
def new(k,a,b,t,at,d,size,by,src='estimate',**x):J[k]={'a':a,'b':b,'type':t,'on':'','at':r(at),'dir':r(d),'size':size,'src':src,'by':by,**x}
RS,RL,RB='radiator_support','radiator_lower_support','radiator_support_bolts'
for i in(1,2):J[f'subframe.steering_gear.{i}']['by']=['steering_gear_bolts']
B=json.load(open(R+'/body/out/rs_bolts.json')) if os.path.exists(R+'/body/out/rs_bolts.json') else []
for n,(p,d) in enumerate(B,1):new(f'radiator_support.bolts.{n}',RL if p[2]<-40 else RS,RB,'thread',p,d,.8,'itself')
# the whole foot of the strut tower is welded, not one spot
for S,s in(('left',1),('right',-1)):
    k=f'inner_fender_{S}.strut_tower_{S}';J[k].update(at=[s*54.0,24.4,-27.5],size=[21,21])
for S,s in(('left',1),('right',-1)):
    T='strut_tower_'+S
    for k in(f'{T}.strut_top_{S}',f'{T}.strut_nuts.{S}.1',f'{T}.strut_nuts.{S}.2'):J.pop(k,None)         # shock absorber mount and nuts come with the front suspension
    J[f'{T}.strut_bracket_{S}']['by']=['front_shock_top_nuts']
    J[f'radiator_lower_support.frame_rail_{S}'].update(at=[s*38.6,-22.5,-32.6],dir=[s*1.,0,0],size=[1.5,7])
for k in[k for k,j in J.items() if j['b']==RB and k not in{f'radiator_support.bolts.{n}' for n in range(1,len(B)+1)}]:del J[k]
J_=dict(J)
if 'pads' in sys.argv:
    import bpy;from mathutils import Vector;from mathutils.bvhtree import BVHTree
    C={}
    def part(n):
        if n not in C:
            v=[];f=[]
            for o in bpy.data.objects:
                if o.get('n')!=n:continue
                o.data.calc_loop_triangles();k=len(v);v+=[o.matrix_world@q.co for q in o.data.vertices];f+=[[k+i for i in t.vertices] for t in o.data.loop_triangles]
            assert v,n;C[n]=(np.array(v),np.array(f),BVHTree.FromPolygons(v,f))
        return C[n]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    have=set()
    for f in['body/out/'+q for q in sorted(os.listdir(R+'/body/out')) if q.endswith('.blend')]+['work/solids.blend']+['work/'+q for q in os.listdir(R+'/work') if q.startswith('sys_') and q.endswith('.blend')]:
        with bpy.data.libraries.load(R+'/'+f) as(a,b):b.objects=[x for x in a.objects]
        for o in b.objects:
            if o and o.name.split('.')[0] not in have:bpy.context.scene.collection.objects.link(o);o['n']=o.name.split('.')[0]
        have|={o['n'] for o in bpy.context.scene.collection.objects}
    bpy.context.view_layer.update()
    rng=np.random.default_rng(1)
    for k,reach in[l.split(':') for l in PADS] if (PADS:=[f'body.frame_rail_{S}:9' for S in('left','right')]+[f'inner_fender_{S}.strut_tower_{S}:13' for S in('left','right')]+[f'radiator_lower_support.frame_rail_{S}:7' for S in('left','right')]+['body.air_pipe_3.1:4']+[x for x in os.environ.get('PADS','').split(',') if x]) else []:
        j=J[k];reach=float(reach);p=np.array(j['at'],float);on=j.get('on')
        if on:print('skip, measured from',on,k);continue
        A,Bp=part(j['a']),part(j['b']);H=[]
        for (v,f,_),(_,_,T) in((A,Bp),(Bp,A)):
            t=v[f];m=t.mean(1);t=t[np.linalg.norm(m-p,axis=1)<reach+2]
            if not len(t):continue
            w=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);i=rng.choice(len(t),6000,p=w/w.sum());u=rng.random((6000,2));o=u.sum(1)>1;u[o]=1-u[o];q=t[i,0]+u[:,:1]*(t[i,1]-t[i,0])+u[:,1:]*(t[i,2]-t[i,0])
            H+=[x for x in q if np.linalg.norm(x-p)<reach and T.find_nearest(Vector(x),.04)[0] is not None]
        H=np.array(H)
        if len(H)<8:print('NO CONTACT',k,len(H));continue
        P=[H[np.linalg.norm(H-H.mean(0),axis=1).argmax()]]
        while len(P)<8:P.append(H[np.min([np.linalg.norm(H-q,axis=1) for q in P],0).argmax()])
        lo,hi=H.min(0),H.max(0);print(k,'contact',len(H),r(lo,2),r(hi,2))
        d=np.array(j['dir']);c=(lo+hi)/2;ax=[i for i in range(3) if i!=int(np.abs(d).argmax())]
        j['at']=r(c);j['size']=r((hi-lo)[ax],1);j.pop('open',None);j['pads']=[r(q-c,2) for q in P]
json.dump(J,open(F,'w'),indent=0);print(len(J),'joints')
