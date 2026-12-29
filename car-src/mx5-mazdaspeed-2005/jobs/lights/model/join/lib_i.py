import bpy,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
def arr(o):
    me=o.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3]
    e=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',e);return v,e.reshape(-1,2)
def pieces(o,tol=.02,groups=False):
    """groups of shells; shells whose surfaces come within tol of each other or cross count as joined"""
    from mathutils.bvhtree import BVHTree
    v,e=arr(o);n=len(v);k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)
    if k==1:return [] if groups else (1,[])
    P=[p.vertices[:] for p in o.data.polygons];by=[[] for _ in range(k)]
    for p in P:by[l[p[0]]].append(p)
    L=v.tolist();T=[BVHTree.FromPolygons(L,q) if q else None for q in by];lo=np.array([v[l==i].min(0) for i in range(k)]);hi=np.array([v[l==i].max(0) for i in range(k)])
    par=list(range(k))
    def f(a):
        while par[a]!=a:a=par[a]
        return a
    for a in range(k):
        for b in range(a+1,k):
            if f(a)==f(b) or not T[a] or not T[b] or (lo[a]-tol>hi[b]).any() or (lo[b]-tol>hi[a]).any():continue
            if T[a].overlap(T[b]) or min(min(nd(T[b],q,tol) for q in v[l==a]),min(nd(T[a],q,tol) for q in v[l==b]))<=tol:par[f(a)]=f(b);continue
            # one shell inside the other
            for x,y in((a,b),(b,a)):
                if (lo[x]>=lo[y]).all() and (hi[x]<=hi[y]).all():
                    from mathutils import Vector
                    q=Vector(v[l==x][0]);h=0;r=q.copy()
                    for _ in range(20):
                        c=T[y].ray_cast(r,Vector((.31,.52,.79)));
                        if c[0] is None:break
                        h+=1;r=c[0]+Vector((.31,.52,.79))*1e-4
                    if h%2:par[f(a)]=f(b);break
    g={}
    for i in range(k):g.setdefault(f(i),[]).append(i)
    out=[]
    for G in g.values():
        m=np.isin(l,G);out.append((int(m.sum()),v[m].mean(0).round(2).tolist()))
    if groups:return [np.isin(l,G) for G in g.values()]
    return len(g),sorted(out,reverse=True)
def nd(t,q,tol):d=t.find_nearest(q,tol*2)[3];return 9 if d is None else d
