"""Edit a finished mesh as an exact solid: Part(object) keeps the material of every face through cuts and unions, write() puts the result back."""
import math,numpy as np,manifold3d as m
from mathutils.kdtree import KDTree
from csg import M
RAD=math.radians
class Part:
    """mesh <-> exact solid, one material index per face carried through the cuts"""
    def __init__(s,ob):
        s.ob=ob;me=ob.data;me.calc_loop_triangles();s.names=[x.material.name.split('.')[0] for x in ob.material_slots];s.id={}
        co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);s.co=co.reshape(-1,3).astype('d')
        t=np.array([x.vertices for x in me.loop_triangles]);s.t=t;s.mi=np.array([me.polygons[x.polygon_index].material_index for x in me.loop_triangles])
        s.old={tuple(sorted((tuple(me.vertices[e.vertices[0]].co),tuple(me.vertices[e.vertices[1]].co)))):e.use_edge_sharp for e in me.edges}
        s.g=s.solid(s.mi)
    def solid(s,mi):
        o=np.argsort(mi,kind='stable');u,c=np.unique(mi,return_counts=True);k=M.reserve_ids(len(u))
        for i,x in enumerate(u):s.id[k+i]=int(x)
        g=M(m.Mesh64(s.co,s.t[o].astype('uint64'),run_index=np.r_[0,np.cumsum(c)*3].astype('uint64'),run_original_id=np.array([k+i for i in range(len(u))],'uint32')))
        assert g.status()==m.Error.NoError and not g.is_empty(),(s.ob.name,g.status());return g
    def paint(s,g,mat):
        g=g.as_original();s.id[g.original_id()]=s.names.index(mat);return g
    def repaint(s,mask,mat):s.mi=np.where(mask,s.names.index(mat),s.mi);s.g=s.solid(s.mi)
    def arrays(s):
        r=s.g.to_mesh64();v=np.array(r.vert_properties)[:,:3];t=np.array(r.tri_verts).astype(int);mi=np.zeros(len(t),int)
        for i,o in enumerate(r.run_original_id):mi[r.run_index[i]//3:r.run_index[i+1]//3]=s.id[o]
        return v,t,mi
    def weld(s):
        """pieces of one material become one surface, so simplify can take the seams between them out"""
        v,t,mi=s.arrays();kd=KDTree(len(v));[kd.insert(q,i) for i,q in enumerate(v)];kd.balance()
        t=np.array([min(i for _,i,_ in kd.find_range(q,2e-5)) for q in v])[t];k=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])
        u,t=np.unique(t[k],return_inverse=True);s.co,s.t=v[u],t.reshape(-1,3);s.g=s.solid(mi[k])
    def write(s,flat=False):
        s.g=s.g.simplify(5e-4);v,t,mi=s.arrays()
        if flat:unsliver(v,t)
        me=s.ob.data;me.clear_geometry();me.from_pydata(v.tolist(),[],t.tolist());me.update()
        me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(t));me.set_sharp_from_angle(angle=RAD(36))
        for e in me.edges:                                                  # untouched edges keep their old shading
            q=s.old.get(tuple(sorted((tuple(me.vertices[e.vertices[0]].co),tuple(me.vertices[e.vertices[1]].co)))))
            if q is not None and q!=e.use_edge_sharp:e.use_edge_sharp=q
        uv=(me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
        for f in me.polygons:
            k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
            for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
        me.update()
def unsliver(v,t,tiny=2e-7):
    """a triangle flat as a line (one corner on the opposite edge): turn that edge, so the triangle behind it is split at the corner instead"""
    area=lambda f:np.linalg.norm(np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]]))/2
    for i in [i for i in range(len(t)) if area(t[i])<tiny]:
        e=[np.linalg.norm(v[t[i][k]]-v[t[i][k-2]]) for k in range(3)];k=int(np.argmax(e));a,b,c=t[i][k],t[i][k-2],t[i][k-1]       # long edge a>b, corner c
        for j in np.where((t==a).any(1)&(t==b).any(1))[0]:
            if j!=i:
                d=[q for q in t[j] if q not in(a,b)][0];n1,n2=(a,d,c),(d,b,c)
                if min(area(n1),area(n2))>tiny and not ((t==c).any(1)&(t==d).any(1)).any():t[i],t[j]=n1,n2
                break
