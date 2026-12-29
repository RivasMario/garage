"""Exact solids for detailed castings: manifold3d for machined faces, bolts and holes, a smooth-blended field for the cast bodies.
World cm, same axes as the rest of the model. Needs: pip install manifold3d scikit-image"""
import bpy,math,numpy as np,manifold3d as m
from mathutils import Vector as V
M=m.Manifold;COL={}
def paint(g,name):g=g.as_original();COL[g.original_id()]=name;return g
def union(gs):return M.batch_boolean(list(gs),m.OpType.Add)
def cut(g,gs):return M.batch_boolean([g]+list(gs),m.OpType.Subtract)
def basis(d,up=None):
    d=np.array(d,float);d/=np.linalg.norm(d)
    if up is None:R=np.array(V(d).to_track_quat('Z','Y').to_matrix())
    else:
        x=np.array(up,float);x-=d*(x@d);x/=np.linalg.norm(x);R=np.c_[x,np.cross(d,x),d]
    return R
def place(g,p,d,up=None):return g.transform(np.c_[basis(d,up),np.array(p,float)])
def rod(a,b,r,n=20,r2=-1):
    a=np.array(a,float);b=np.array(b,float);return place(M.cylinder(float(np.linalg.norm(b-a)),r,r2,n),a,b-a)
def X(x,t,y,z,r,n=20,r2=-1):return rod((x,y,z),(t,y,z),r,n,r2)
def Y(y,t,x,z,r,n=20,r2=-1):return rod((x,y,z),(x,t,z),r,n,r2)
def Z(z,t,x,y,r,n=20,r2=-1):return rod((x,y,z),(x,y,t),r,n,r2)
def hull(*gs):return M.batch_hull(list(gs))
def ball(p,r,n=12):return M.sphere(r,n).translate(tuple(float(v) for v in p))
def cs(pts):
    c=m.CrossSection([[(float(a),float(b)) for a,b in pts]]);return m.CrossSection([[(float(a),float(b)) for a,b in pts][::-1]]) if c.is_empty() else c
def rev(pts,p,d,n=64):
    """pts (radius, height along d) spun about the axis through p"""
    return place(cs(pts).revolve(n),p,d)
def prism(pts,h,p,d,up,bev=0):
    """flat outline pts (along up, across) extruded h along d from p, optional bevel both sides"""
    c=cs(pts)
    if not bev:g=c.extrude(h)
    else:
        i=c.offset(-bev,m.JoinType.Round,2,0);g=union([c.extrude(h-2*bev).translate((0,0,bev))]+[hull_pair(c,i,h,bev,s) for s in(0,1)])
    return place(g,p,d,up)
def hull_pair(c,i,h,b,s):
    e=1e-3
    lo,hi=(i,c) if s==0 else (c,i);z=0 if s==0 else h-b
    return M.batch_hull([lo.extrude(e).translate((0,0,z)),hi.extrude(e).translate((0,0,z+b-e))])
def disc_outline(cir,n=20):
    """outline of the hull of circles (x, y, r)"""
    return m.CrossSection.batch_hull([m.CrossSection.circle(r,n).translate((x,y)) for x,y,r in cir]).to_polygons()[0]
def spline(ps,n=8):
    ps=[np.array(p,float) for p in ps];q=[2*ps[0]-ps[1]]+ps+[2*ps[-1]-ps[-2]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[ps[-1]])
def loft(rings):
    """closed solid through equal rings of points"""
    r=np.array(rings,float);N,K,_=r.shape;v=np.vstack([r.reshape(-1,3),r[0].mean(0)[None],r[-1].mean(0)[None]]);f=[]
    for i in range(N-1):
        for j in range(K):
            a,b=i*K+j,i*K+(j+1)%K;f+=[(a,b,b+K),(a,b+K,a+K)]
    for j in range(K):f+=[(N*K,(j+1)%K,j),(N*K+1,(N-1)*K+j,(N-1)*K+(j+1)%K)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m.Mesh64(v,f.astype('uint64')))
    assert not g.is_empty(),g.status()
    return g
def pipe(ps,r,n=16,k=8,raw=False):
    p=np.array(ps,float) if raw else spline(ps,k);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    x=basis(T[0])[:,0];R=[];a=np.arange(n)*2*math.pi/n
    for i in range(len(p)):
        x=x-T[i]*(x@T[i]);x/=np.linalg.norm(x);y=np.cross(T[i],x);q=r(i/(len(p)-1)) if callable(r) else r
        R.append(p[i]+q*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
    return loft(R)
def bolt(p,d,r=.6,af=None,washer=1.32,mat='zinc'):
    """flange bolt head sitting on p, facing d. r = corner radius of the hexagon"""
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);q=lambda h:p+d*h
    return paint(union([rod(q(-.05*r),q(.16*r),r*washer,24),rod(q(.14*r),q(.3*r),r*washer*.93,24,r*.86),rod(q(.2*r),q(1.12*r),r,6),rod(q(1.12*r),q(1.24*r),r,6,r*.84)])-rod(q(1.12*r),q(1.4*r),r*.45,16,r*.6),mat)
def nut(p,d,r=.62,stud=.36,mat='zinc'):
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);q=lambda h:p+d*h
    return union([paint(union([rod(q(-.05*r),q(.18*r),r*1.36,24),rod(q(.15*r),q(1.2*r),r,6),rod(q(1.2*r),q(1.34*r),r,6,r*.82)]),mat),thread(q(1.2*r),q(1.2*r+stud*1.9),stud)])
def thread(a,b,r,pitch=.13,mat='steel',n=14):
    a=np.array(a,float);b=np.array(b,float);L=float(np.linalg.norm(b-a));k=max(2,int(L/pitch));pr=[(0,0),(r*.8,0)]
    for i in range(k):y=L*i/k;s=L/k;pr+=[(r*.86,y+.05*s),(r,y+.45*s),(r,y+.55*s),(r*.86,y+.95*s)]
    pr+=[(r*.8,L),(0,L)];return paint(rev(pr,a,b-a,n),mat)
def bore(p,d,r,h,mat='bore'):
    """a drilled hole seen from p into -d: returns (cutter, dark floor and wall liner)"""
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d)
    return rod(p-d*h,p+d*.5,r,18),paint(rod(p-d*(h+.02),p-d*(h-.06),r+.03,18),mat)
# ---------------- smooth field for cast bodies: each entry is a distance function on (N,3) points
def f_chain(ps,r):
    ps=np.array(ps,float);r=np.full(len(ps),r,float) if np.isscalar(r) else np.array(r,float)
    def f(q):
        o=np.full(len(q),1e9,'f')
        for a,b,ra,rb in zip(ps[:-1],ps[1:],r[:-1],r[1:]):
            d=b-a;t=np.clip((q-a)@d/(d@d),0,1);o=np.minimum(o,np.linalg.norm(q-a-t[:,None]*d,axis=1)-ra-(rb-ra)*t)
        return o
    return f
def f_scroll(ps,r,axis,flat=1.0):
    """chain with sections flattened along an axis"""
    ax=np.array(axis,float);S=np.eye(3)+np.outer(ax,ax)*(1/flat-1);g=f_chain(np.array(ps)@S,r);return lambda q:g(q@S)
def f_rev(pts,p,d,rd=0):
    P=np.array(pts,float);p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d)
    def f(q):
        w=q-p;h=w@d;u=np.stack([np.linalg.norm(w-h[:,None]*d,axis=1),h],1);return poly2(u,P)-rd
    return f
def poly2(u,P):
    D=np.full(len(u),1e18);s=np.ones(len(u))
    for i in range(len(P)):
        a,b=P[i],P[i-1];e=b-a;w=u-a;t=np.clip(w@e/(e@e),0,1);k=w-t[:,None]*e;D=np.minimum(D,(k*k).sum(1))
        c=np.stack([u[:,1]>=a[1],u[:,1]<b[1],e[0]*w[:,1]>e[1]*w[:,0]]);s=np.where(c.all(0)|(~c).all(0),-s,s)
    return s*np.sqrt(D)
def f_prism(pts,h,p,d,up,rd=0):
    P=np.array(pts,float);p=np.array(p,float);R=basis(d,up)
    def f(q):
        w=(q-p)@R;a=poly2(w[:,:2],P)+rd;b=np.abs(w[:,2]-h/2)-h/2+rd
        return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-rd
    return f
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def field(items,lo,hi,step=.13,tol=.022,inset=0):
    """items: [(distance function, blend radius or -blend to cut)]. Returns one smooth solid."""
    from skimage.measure import marching_cubes
    lo=np.array(lo,float);n=np.ceil((np.array(hi)-lo)/step).astype(int)+1
    q=np.stack(np.meshgrid(*[np.arange(k)*step for k in n],indexing='ij'),-1).reshape(-1,3)+lo
    d=None
    for f,k in items:
        v=f(q);d=v if d is None else (smin(d,v,k) if k>0 else -smin(-d,v,-k))
    d=(d+inset).reshape(n).astype('d');d[np.abs(d)<1e-5]=1e-5
    for a in range(3):                                                   # closed where a body runs out of the box
        for e in(0,-1):i=[slice(None)]*3;i[a]=e;d[tuple(i)]=np.maximum(d[tuple(i)],.01)
    v,t,_,_=marching_cubes(d,0,spacing=(step,)*3);v=v+lo
    if (np.cross(v[t[:,1]],v[t[:,2]])*v[t[:,0]]).sum()<0:t=t[:,::-1]
    me=m.Mesh64(v.astype('d'),t.astype('uint64'));me.merge();g=M(me);assert not g.is_empty(),g.status()
    g=max(g.decompose(),key=lambda s:s.volume());return g.simplify(tol)
def solid(ob):
    """a closed blender mesh as an exact solid"""
    me=ob.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t)
    q=m.Mesh64(v.reshape(-1,3),t.reshape(-1,3).astype('uint64'));q.merge();g=M(q);assert not g.is_empty(),(ob.name,g.status());return g
def carve(ob,cuts=(),adds=(),tol=5e-4):
    """exact cuts in (and additions to) a one-material casting made by lib.cast()"""
    me=ob.data;g=solid(ob)
    if adds:g=union([g,*adds])
    r=cut(g,cuts).simplify(tol).to_mesh64();mt=me.materials[0];new=bpy.data.meshes.new(me.name)
    new.from_pydata(np.array(r.vert_properties)[:,:3].tolist(),[],np.array(r.tri_verts).tolist());new.update();new.materials.append(mt);ob.data=new
    new.polygons.foreach_set('use_smooth',[True]*len(new.polygons));new.set_sharp_from_angle(angle=math.radians(40));return ob
class shells:
    """the mesh without closed voids inside the metal: nobody sees them and they look like loose parts to the checks"""
    def __init__(s,raw):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        v=raw.vert_properties[:,:3];t=np.array(raw.tri_verts).astype(int);n=len(v)
        k,lab=connected_components(coo_matrix((np.ones(3*len(t)),(np.r_[t[:,0],t[:,1],t[:,2]],np.r_[t[:,1],t[:,2],t[:,0]])),(n,n)),False)
        vol=np.bincount(lab[t[:,0]],np.einsum('ij,ij->i',np.cross(v[t[:,0]],v[t[:,1]]),v[t[:,2]]),k);keep=vol[lab[t[:,0]]]>0
        used=np.zeros(n,bool);used[t[keep]]=True;new=np.cumsum(used)-1;c=np.r_[0,np.cumsum(keep)]*3
        s.vert_properties=raw.vert_properties[used];s.tri_verts=new[t[keep]];s.run_original_id=raw.run_original_id;s.run_index=[int(c[int(i)//3]) for i in raw.run_index]
def make(name,g,mat,col,mats,ang=36):
    """blender object with one material slot per painted piece"""
    raw=g.to_mesh64();raw=shells(raw);me=bpy.data.meshes.new(name);me.from_pydata(raw.vert_properties[:,:3].tolist(),[],raw.tri_verts.tolist());me.update()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob);names=[mat];mi=np.zeros(len(me.polygons),int)
    for i,o in enumerate(raw.run_original_id):
        nm=COL.get(o,mat)
        if nm not in names:names.append(nm)
        mi[raw.run_index[i]//3:raw.run_index[i+1]//3]=names.index(nm)
    for nm in names:me.materials.append(mats[nm])
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang))
    uv=me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    return ob
