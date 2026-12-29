"""neighbours of the new cabin -> n/nb.pkl (meshes by name) and obs points"""
import sys,os,pickle,bpy,numpy as np;sys.path.insert(0,'/root/w/b')
import nb as NB
I='/mnt/project-files/garage-app/incoming/'
def load(f,only=None):
    with bpy.data.libraries.load(f) as(a,b):b.objects=[n for n in a.objects if only is None or only(n)]
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();r={o.name.split('.0')[0]:NB.tris(o) for o in b.objects if o.type=='MESH' and len(o.data.polygons)}
    for o in b.objects:bpy.data.objects.remove(o)
    return r
def grid(P):
    """sheet from rows of points"""
    P=np.array(P,float);a,b=P.shape[:2];t=[]
    for i in range(a-1):
        for j in range(b-1):q=i*b+j;t+=[(q,q+1,q+b+1),(q,q+b+1,q+b)]
    return P.reshape(-1,3),np.array(t)
def ped2():
    f=I+'clutch-pedal/second/x_pedals.blend'
    if os.path.exists(f):return load(f),True
    P=load(I+'clutch-pedal/x_pedals.blend');o={}
    for n,(v,t) in P.items():
        if n in('pedal_firewall','pedal_carpet','pedal_harness'):continue
        o[n]=(v+np.array([0,-3.4,2.2]),t)
    return o,False
def sheets():
    sys.path.insert(0,I+'body/second');import outline as O;xs=[-69.3,-30,0,30,69.3];d={}
    d['s_wall']=grid([[(x,54,z) for x in xs] for z in(4,-34.7)]);d['s_toe']=grid([[(x,54,-34.7) for x in xs],[(x,65.4,-53.6) for x in xs]])
    sg=lambda s,T:grid([[(s*x,y,z) for x,z in T] for y in(63,168.5)])
    d['s_floor']=grid([[(x,y,-54.75) for x in(-62.35,-25.2)] for y in(64,168.5)]);d['s_floor_l']=grid([[(x,y,-54.75) for x in(25.2,62.35)] for y in(64,168.5)])
    TUN=[(0,-38.1),(7.5,-38.2),(9.6,-38.5),(11.6,-39.3),(13.0,-41.2),(14.2,-42.6),(24.4,-42.6),(25.2,-43.4),(25.2,-54.75)]
    for s in(1,-1):d['s_tun%d'%s]=grid([[(s*x,y,z) for x,z in TUN] for y in(87,172)])
    a=np.radians(np.linspace(18,162,30));d['s_tunf']=grid([[(.7+12.4*np.cos(q),y,-47.8+12.4*np.sin(q)) for q in a] for y in(54,82)])
    for s in(1,-1):
        d['s_sill%d'%s]=grid([[(s*x,y,z) for x,z in((62.6,-58),(62.6,-47.5),(75.9,-47.5))] for y in(54,205.5)]);d['s_kick%d'%s]=grid([[(s*69.3,y,z) for z in(4,-47.5)] for y in(54,80)])
        for y0,y1 in((115,123),(159,167)):d['s_beam%d%d'%(s,y0)]=grid([[(s*x,y,z) for y,z in((y0-1.2,-54.75),(y0,-46.75),(y1,-46.75),(y1+1.2,-54.75))] for x in(26,62.3)])
        d['s_pillar%d'%s]=grid([[(s*x,76.0,z) for x in(69.3,80)] for z in(-3,-47)])
    d['s_ramp']=grid([[(x,y,z) for x in(-66,66)] for y,z in((168.5,-54.75),(184,-36.6),(190,-33.3),(200.5,-33.3),(200.5,-14.35),(229,-14.35))])
    return d
def cabin():
    c=load(I+'cabin/x_interior.blend',lambda n:n.startswith(('trim_','belt_','seat_')) and n!='trim_front_side');c.update(load(I+'exterior/x_exterior.blend',lambda n:n in('rear_fender',)));return c
def dashfile():
    f=I+'center-trim/final-place/x_dash.blend';return f if os.path.exists(f) else I+'center-trim/final-place/version-1/x_dash.blend'
def build():
    nb=load(dashfile());[nb.update(load(I+'center-trim/final-place/'+f)) for f in('n_mirror.blend','n_wsw.blend','n_conlock.blend')];nb.pop('dash_radio_loom',None);nb.pop('dash_center_panel_cut',None)
    if 'version-1' in dashfile():                                             # stand-in until the corrected dash is there
        for k,(v,t) in nb.items():
            if k!='dash_crossbar':nb[k]=(v+np.array([0,-7,2.4] if k.startswith(('dash_console','dash_tunnel','dash_shift')) else [0,-4.6,2.4]),t)
    c=load(I+'gauge-cluster/x_cluster.blend',lambda n:not n.startswith('cluster_old'));nb.update(c)
    p,new=ped2();nb.update(p);print('pedals second version' if new else 'pedals: old ones moved')
    nb.update(load(I+'clutch-pedal/second/lock_module_moved.blend'))
    for k in('pedal_harness','pedal_column_support'):nb.pop(k,None)                       # still change; the support stays out of the harness's space
    old=pickle.load(open('/root/w/b/nb.pkl','rb'));nb.update({k:v for k,v in old.items() if k.startswith('speaker') and k!='speaker_deck'});R=I+'rear-body/';[nb.update(load(f)) for f in(R+'next/x_rear_floor.blend',R+'x_rear_trunk.blend',I+'body/second/body.blend')]
    for k in list(nb):
        if k.startswith(('speaker','deck')):nb[k]=(nb[k][0]+np.array([0,-1.9,.7]),nb[k][1])
    nb.update({k:q for k,q in pickle.load(open('/root/w/v1054/nb.pkl','rb')).items() if k.startswith(('pwr_pcm','pwr_interlock','lamp_brake_switch'))});nb.update(cabin());nb.update(load(I+'body/with-cabin/front_pillars.blend'));nb.update(load(I+'chassis/x_rear_underside.blend',lambda n:n.startswith('fuel_tank')));return nb
if __name__=='__main__':
    nb=build();pickle.dump(nb,open('/root/w/n/nb.pkl','wb'));print(sorted(nb))
    R=np.random.default_rng(1);pts=[];nm=[];names=[]
    for n,(v,t) in nb.items():
        a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]];A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2;k=np.ceil(A/.045).astype(int).clip(1,200000)
        i=np.repeat(np.arange(len(t)),k);r=R.random((len(i),2));m=r.sum(1)>1;r[m]=1-r[m];p=a[i]+(b-a)[i]*r[:,:1]+(c-a)[i]*r[:,1:]
        q=p[((p>[-73,50,-56])&(p<[78,240,12])).all(1)].astype(np.float32)
        if len(q):names.append(n);pts.append(q);nm.append(np.full(len(q),len(names)-1))
    pickle.dump((np.concatenate(pts),np.concatenate(nm),names),open('/root/w/n/obs.pkl','wb'));print(sum(map(len,pts)))
