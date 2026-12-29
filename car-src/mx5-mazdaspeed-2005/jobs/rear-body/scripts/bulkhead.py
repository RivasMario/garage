"""Rear bulkhead: riser behind the seats, package shelf, back wall and ledge of the soft top well with the upright stud flange, wall between tank and trunk, trunk hinge brackets; cover of the service hole with its screws; side walls of the well (top_well_side).
The well is one surface: stations() gives it as cross-sections along the stud flange, from y 214 round the corner to x 0. rear_bulkhead takes it from the middle to the seam XS, top_well_side from there to y 214."""
from start import *
from mathutils.geometry import delaunay_2d_cdt
CS=m3.CrossSection;JR=m3.JoinType.Round
def rect(x0,x1,z0,z1,r=0):
    c=CS.square((x1-x0-2*r,z1-z0-2*r)).translate((x0+r,z0+r));return c.offset(r,JR,2,16 if r<2 else 24) if r else c
def disc(x,z,r,n=28):return CS.circle(r,n).translate((float(x),float(z)))
def soft(c,r):return c.offset(-r,JR,2,24).offset(2*r,JR,2,24).offset(-r,JR,2,24)
def add(*c):return CS.batch_boolean(list(c),m3.OpType.Add)
def keep(v,f):
    """solid whose triangles all count as faces of their own: joining and cutting then leaves the even mesh as it is"""
    g=M(m3.Mesh64(np.array(v,float),np.array(f).astype('uint64'),face_id=np.arange(len(f)).astype('uint64')));assert not g.is_empty(),g.status();return g
def fine(g):
    """added pieces get short edges before they are joined, so that no long slivers come out"""
    r=g.refine_to_length(2.9).to_mesh64();return keep(np.array(r.vert_properties)[:,:3],np.array(r.tri_verts))
# ---------------- pressed panel: outline with beads and embossed pads, each a shape with its height and the width of its shoulder
FR=np.array([0,.3,.7,1.]);HT=np.array([0,.14,.86,1.]);HID=(0,1);LM=2.95      # LM: longest edge of the mesh
def inside(c,p):
    """distance inside shape c (0 outside)"""
    k=np.zeros(len(p),bool);d=np.full(len(p),1e9)
    for q in c.to_polygons():
        a=np.array(q);b=np.roll(a,-1,0)
        for u,w in zip(a,b):
            e=w-u;L=e@e
            if L<1e-14:continue
            g=p-u;t=np.clip(g@e/L,0,1);d=np.minimum(d,np.hypot(*(g-t[:,None]*e).T))
            s=(u[1]>p[:,1])!=(w[1]>p[:,1])
            if s.any():k[s]^=p[s,0]<u[0]+(p[s,1]-u[1])*e[0]/e[1]
    return np.where(k,d,0)
def split(q,close=True):
    q=[np.array(a,float) for a in q];o=[]
    for a,b in zip(q,q[1:]+q[:1]):
        k=int(np.hypot(*(b-a))//LM)+1;o+=[a+(b-a)*i/k for i in range(k)]
    if not close:return o[:len(o)-(int(np.hypot(*(q[0]-q[-1]))//LM)+1)]+[q[-1]]
    return o
def mesh2(P,E,o):
    """even triangles inside outline o through the given points and edges"""
    p=np.array([tuple(v) for v in P]);x0,y0,x1,y1=o.bounds();g=2.62;G=np.array([(x0+(i+.5*(j%2))*g,y0+j*g*.87) for i in range(int((x1-x0)/g)+2) for j in range(int((y1-y0)/g/.87)+2)])
    e=np.array(E);a=p[e[:,0]];d=p[e[:,1]]-a;L=np.maximum((d*d).sum(1),1e-12);k=inside(o,G)>.8
    for i in np.nonzero(k)[0]:
        t=np.clip(((G[i]-a)*d).sum(1)/L,0,1);k[i]=np.hypot(*(G[i]-a-t[:,None]*d).T).min()>1.15
    P=list(P)+[V((float(x),float(y))) for x,y in G[k]]
    r=delaunay_2d_cdt(P,E,[],0,1e-5);p=np.array([tuple(v) for v in r[0]]);t=np.array(r[2]);return p,t[inside(o,p[t].mean(1))>1e-6]
class Panel:
    def __init__(s,outline,lv=FR):s.lv=lv;s.o=outline;s.f=[];s.lvs=[];s.br=[];s.bu=[]
    def press(s,c,h,w=.9,lv=None):
        if not c.is_empty():s.f.append((c,h,w));s.lvs.append(lv)
        return s
    def height(s,p):
        z=np.zeros(len(p))
        for c,h,w in s.f:z+=h*np.interp(inside(c,p)/w,FR,HT)
        return z
    def tin(s):
        P=[];E=[]
        def ring(q,close=True):
            q=split(q,close);n=len(P);P.extend(V((float(x),float(y))) for x,y in q);k=len(q);E.extend((n+i,n+(i+1)%k) for i in range(k if close else k-1))
        for q in s.o.to_polygons():ring(q)
        for (c,h,w),lv in zip(s.f,s.lvs):
            for f in lv or s.lv:
                for q in c.offset(-w*float(f),JR,2,8 if lv else 10 if w<.66 and h>-.6 else 14).simplify(.05 if lv else .045 if w<.66 and h>-.6 and h<=0 else .02).to_polygons():
                    if len(q)>2:ring(q)
        x0,y0,x1,y1=s.o.bounds()
        for v in s.br:
            if y0+1e-3<v<y1-1e-3:ring([(x0-1,v),(x1+1,v)],False)
        for u in s.bu:ring([(u[0],u[1]),(u[0],u[2])],False)
        return mesh2(P,E,s.o)
    def solid(s,m,back,flat=False):
        """m(u,v,h) -> points; back: function height -> height of the other face; flat: the other face gets a plain mesh"""
        p,t=s.tin();h=s.height(p);a=m(p[:,0],p[:,1],h);E={(x[i],x[(i+1)%3]) for x in t for i in range(3)};rim=[(i,j) for i,j in E if (j,i) not in E];n=len(p)
        if flat:
            u=sorted({i for e in rim for i in e});nr={i:k for k,i in enumerate(u)};P=[V(p[i].tolist()) for i in u];R=[(nr[i],nr[j]) for i,j in rim]
            x0,_,x1,_=s.o.bounds()
            pb=p[u]
            for v in s.br:
                q=sorted([k for k in range(len(u)) if abs(p[u[k]][1]-v)<1e-6],key=lambda k:p[u[k]][0])
                if len(q)>1:
                    l=split([p[u[q[0]]],p[u[q[-1]]]],False)[1:-1];k=len(P);P+=[V(z.tolist()) for z in l];c=[q[0]]+list(range(k,k+len(l)))+[q[-1]];R+=list(zip(c,c[1:]))
            pb,tb=mesh2(P,R,s.o);mp=[int(np.hypot(*(pb-p[i]).T).argmin()) for i in u];nb={i:n+mp[k] for k,i in enumerate(u)}
        else:pb,tb,nb=p,t,{i:i+n for i in range(n)}
        hb=back(s.height(pb));f=[tuple(x) for x in t]+[(x[0]+n,x[2]+n,x[1]+n) for x in tb]
        for i,j in rim:f+=[(j,i,nb[i]),(j,nb[i],nb[j])]
        v=np.vstack([a,m(pb[:,0],pb[:,1],hb)]);f=np.array(f);u=np.unique(f);k=np.zeros(len(v),int);k[u]=np.arange(len(u));v=v[u];f=k[f]
        if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
        return keep(v,f)
def along(pts):
    """map for a panel bent along a line in the y,z plane: v = way along the line, h = height off it to its left"""
    q=np.array(pts,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];d=np.diff(q,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0]]
    N=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]);N/=np.hypot(*N.T)[:,None];N/=np.r_[1,(N[1:-1]*n[1:]).sum(1),1][:,None]
    def m(u,v,h):
        u=np.asarray(u,float);y,z,ny,nz=[np.interp(v,s,c) for c in(q[:,0],q[:,1],N[:,0],N[:,1])];return np.stack([u,y+ny*h,z+nz*h],-1)
    return m,s
def bend(pts,k=5):
    """corners (y,z,radius) -> line with round bends"""
    o=[]
    for i,p in enumerate(pts):
        c=np.array(p[:2],float);r=p[2] if len(p)>2 else 0
        if not r:o.append(c);continue
        a=np.array(pts[i-1][:2])-c;b=np.array(pts[i+1][:2])-c;a/=np.linalg.norm(a);b/=np.linalg.norm(b)
        w=math.acos(np.clip(a@b,-1,1));L=r/math.tan(w/2);m=(a+b)/np.linalg.norm(a+b);C=c+m*r/math.sin(w/2);A=c+a*L-C;D=c+b*L-C;W=math.acos(np.clip(A@D/r/r,-1,1))
        for t in np.linspace(0,1,k):o.append(C+(A*math.sin((1-t)*W)+D*math.sin(t*W))/math.sin(W))
    return o
# ---------------- helpers for edges, welds, small parts
def ring_out(c,t=T):return c.offset(t,JR,2,32)-c
def zext(c,z0,z1):return c.extrude(z1-z0).translate((0,0,z0))
def yext(c,y0,y1):return c.extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))         # outline (x,z)
def xext(p,x0,x1):return csg.cs(p).extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))    # outline (y,z)
def tab(*a):return fine(box(*a))
def box(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def spot(p,d,m='body'):p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);return paint(rod(p-d*.08,p+d*.04,.3,6,.22),m)
def plug(p,d,r):return paint(rev([(0,-.45),(r*.86,-.45),(r*.86,0),(r*1.14,0),(r*1.14,.06),(r*1.02,.13),(r*.62,.14),(r*.52,.07),(0,.07)],p,d,14),'rubber')
def grommet(p,d,r,ri,up=.05,down=.45):
    """rubber ring in a hole of radius r, free opening ri, collar up over the face it is seen from"""
    return paint(rev([(ri,-down),(r+.12,-down),(r+.12,-T),(r-.03,-T),(r-.03,-.01),(r+.3,-.01),(r+.3,up*.5),(r+.2,up),(ri+.05,up),(ri,up*.5)],p,d,20),'rubber')
def weldnut(p,d,r,h=1.0,af=1.0):
    """hexagon nut welded to the back: p on the back face, d away from it"""
    p=np.array(p,float);d=np.array(d,float);return paint(union([rod(p-d*.08,p+d*.2,af*1.25,20),rod(p+d*.1,p+d*h,af,6)]),'zinc')
def threaded(p,d,r,L,ch=.07):
    """cutter for a thread that opens at p, looking along d"""
    p=np.array(p,float);d=np.array(d,float);k=int(L/.27);c=[(0,-.3),(r+ch,-.3),(r+ch,0),(r,ch)]
    for i in range(k):c+=[(r*.87,ch+.27*(i+.45)),(r,ch+.27*(i+.95))]
    return paint(rev(c+[(r*.87,L+.3),(0,L+.3)],p,-d,12),'steel')
def one(g,n):
    k=g.decompose()
    if len(k)>1:print('  !',n,'pieces',[(round(q.volume(),4),np.round(q.bounding_box(),1).tolist()) for q in k])
    return g

# ================================================================ the well as one surface
XS=47.4                                                              # seam rear_bulkhead / top_well_side: |x| of base and rim there
RIM_IN=7.4;DROP=.9                                                   # rim of the ledge in front of the flange, and below its foot
LIP_=np.array([[0,251.23],[10.31,251.1],[17.23,250.9],[24.18,250.49],[31.12,249.87],[34.58,249.4],[37.98,248.76],[41.37,247.98],[44.86,246.92],[48.12,245.52],[51.15,243.85],[54.07,241.66],[56.59,239.26],[59.01,236.75],[61.32,234.19],[63.61,231.36],[65.78,228.38],[67.76,225.42],[69.53,222.38],[71.05,219.35],[72.52,216.48],[73.99,211.48]]),np.array([[0,251.07],[10.31,250.96],[17.22,250.78],[24.17,250.39],[31.11,249.8],[34.57,249.34],[37.97,248.72],[41.37,247.95],[44.85,246.9],[48.12,245.52],[51.17,243.87],[54.12,241.72],[56.68,239.34],[59.12,236.86],[61.47,234.32],[63.8,231.51],[66.03,228.55],[68.06,225.6],[69.9,222.55],[71.48,219.5],[73,216.63],[74.47,211.61]])   # measured, x and y: rear face of the lip of rear_deck / rear_fender, 2.6 and 3.4 above the stud line
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def bez(a,b,c,n=30):t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def walk(p,f):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];return np.stack([np.interp(f*s[-1],s,p[:,k]) for k in range(2)],-1)
def off(F,n,P):
    """distance along n from each point F to the line P"""
    f=np.linspace(0,len(P)-1,40*len(P));Q=np.stack([np.interp(f,range(len(P)),P[:,k]) for k in(0,1)],1);d=Q[None]-F[:,None,:2];t=np.cross(n[:,None],d) if 0 else n[:,None,0]*d[...,1]-n[:,None,1]*d[...,0]
    i=np.abs(t).argmin(1);return (d[np.arange(len(F)),i]*n).sum(1)
def stations():
    """flange points F, outward normal n, rim R, base B in plan; from |x| 0 (first) to y 211 (last)"""
    F=FLANGE(2400)[::-1];F=F[F[:,1]>211.0];d=unit(np.gradient(F[:,:2],axis=0));n=np.c_[-d[:,1],d[:,0]];n*=np.sign((n@[1.,1.]))[:,None]
    k=101;q=np.pad(n,((k//2,k//2),(0,0)),mode='reflect');q[:k//2,0]*=-1;n=unit(np.stack([np.convolve(q[:,i],np.ones(k)/k,'valid') for i in(0,1)],1))      # soft change of direction between the studs
    for y,h,w in((218.5,.02,1.9),(239.2,.095,3.0),(242.45,.035,1.6)):F[:,:2]+=n*(h*np.cos(np.clip((F[:,1]-y)/w,-1,1)*math.pi/2)**2)[:,None]     # facet corners of soft_top, up to .11 outside of FLANGE
    R=F[:,:2]-RIM_IN*n;R[0,0]=0;i0=int(np.argmax(R[:,0]>=XS));i1=int(np.argmax(F[:,1]<=225.0));R[i1:]=np.c_[[WELL_X(y) for y in F[i1:,1]],F[i1:,1]]
    B=R.copy();B[:i0+1,1]=TANK_WALL_Y;f=np.linspace(0,1,i1-i0+1);w=lambda y:np.array((WELL_X(y),y))
    c=R[i0]+(R[i0]-R[i0-20])/(R[i0,0]-R[i0-20,0])*(WELL_X(234)-XS)
    R[i0:i1+1]=walk(np.vstack([bez(R[i0].copy(),c,w(c[1]-3.2)),w(225.)[None]]),f**.8);B[i0:i1+1]=walk(np.vstack([bez(np.array((XS,TANK_WALL_Y)),np.array((WELL_X(TANK_WALL_Y),TANK_WALL_Y)),w(TANK_WALL_Y-3.1)),w(225.)[None]]),f**.9)
    return F,n,R,B,i0
F_,N_,R_,B_,I0=stations();LO=[off(F_,N_,q) for q in LIP_];ARC=np.r_[0,np.cumsum(np.hypot(*np.diff(F_[:,:2],axis=0).T))]
I14=int(np.argmin(np.abs(F_[:,1]-214.0)))
def round3(pts,k=6):
    """corners (x,y,z,radius) -> points with round bends, always the same number"""
    o=[]
    for i,p in enumerate(pts):
        c=np.array(p[:3],float);r=p[3] if len(p)>3 else 0
        if not r:o.append(c);continue
        a=unit(np.array(pts[i-1][:3])-c);b=unit(np.array(pts[i+1][:3])-c);w=math.acos(np.clip(a@b,-1,1))
        if w>math.pi-2e-3:o+=[c+(b-a)/2*(t-.5)*.2 for t in np.linspace(0,1,k)];continue
        L=r/math.tan(w/2);C=c+unit(a+b)*r/math.sin(w/2);A=c+a*L-C;D=c+b*L-C;W=math.acos(np.clip(A@D/r/r,-1,1))
        o+=[C+(A*math.sin((1-t)*W)+D*math.sin(t*W))/math.sin(W) for t in np.linspace(0,1,k)]
    return np.array(o)
def upper(i):
    """corners from the wall's knee to the top edge"""
    F,n,R,B=F_[i],N_[i],R_[i],B_[i];L=F[2]-LEDGE_DROP;y=F[1];M=R+(B-R)*.12;p=lambda d,z,*r:(F[0]+n[0]*d,F[1]+n[1]*d,F[2]+z,*r)
    a,b=[float(q[i]) for q in LO];sl=(b-a)/.8;g=np.clip((y-216.0)/5,0,1);g=g*g*(3-2*g);top=2.4+1.05*np.clip((y-220.0)/3,0,1)
    r=lambda z:(a+sl*(z-2.6)+.03)*g
    return [(*M,0.,2.5),(*R,L-DROP,1.0),(F[0],F[1],L,.6),p(0,.95,.35),p(r(2.05),2.05,.35),p(r(top),top)]
def keepline(i,small,flat):
    """which points of the bends get a row of mesh points: all six on the visible ones, three on small ones, two on the slight knee"""
    c,e=(i-1)//6+1,(i-1)%6;return e in(0,2,5) if c in small else e in(1,4) if c in flat else True
class Skin:
    """surface through sections of equal point count; at(u,v,h): u = station, v = way up the reference section"""
    def __init__(s,us,G,ref):
        s.us=np.array(us);s.G=np.array(G);d=np.linalg.norm(np.diff(s.G[ref],axis=0),axis=1);s.v=np.r_[0,np.cumsum(np.maximum(d,.04))]
        a=np.gradient(s.G,axis=0);b=unit(np.gradient(s.G,axis=1));s.N=unit(np.cross(a,b));s.ref=ref
    def at(s,u,v,h):
        u,v,h=np.broadcast_arrays(*[np.asarray(k,float) for k in(u,v,h)]);i=np.clip(np.searchsorted(s.us,u)-1,0,len(s.us)-2);j=np.clip(np.searchsorted(s.v,v)-1,0,len(s.v)-2)
        a=((u-s.us[i])/(s.us[i+1]-s.us[i]))[...,None];b=((v-s.v[j])/(s.v[j+1]-s.v[j]))[...,None]
        f=lambda G:(G[i,j]*(1-a)+G[i+1,j]*a)*(1-b)+(G[i,j+1]*(1-a)+G[i+1,j+1]*a)*b
        return f(s.G)+unit(f(s.N))*h[...,None]
    def slab(s,u0,u1,v0,v1,h0,h1,L=2.4):
        """strip of sheet between two heights over a patch of the surface"""
        us=np.linspace(u0,u1,max(2,int(abs(u1-u0)/L)+2));vs=np.unique(np.r_[v0,s.v[(s.v>v0)&(s.v<v1)],np.linspace(v0,v1,max(2,int((v1-v0)/2.6)+1)),v1]);vs=vs[np.r_[True,np.diff(vs)>1e-6]]
        U,W=np.meshgrid(us,vs,indexing='ij');a=s.at(U,W,h0);b=s.at(U,W,h1);n,k=U.shape;f=[]
        q=lambda i,j,t:t*n*k+i*k+j
        for i in range(n-1):
            for j in range(k-1):
                for t in(0,1):f+=[(q(i,j,t),q(i+1,j,t),q(i+1,j+1,t))[::1-2*t],(q(i,j,t),q(i+1,j+1,t),q(i,j+1,t))[::1-2*t]]
        rim=[(i,0) for i in range(n)]+[(n-1,j) for j in range(1,k)]+[(i,k-1) for i in range(n-2,-1,-1)]+[(0,j) for j in range(k-2,0,-1)]
        for (i,j),(x,y) in zip(rim,rim[1:]+rim[:1]):f+=[(q(x,y,0),q(i,j,0),q(i,j,1)),(q(x,y,0),q(i,j,1),q(x,y,1))]
        v=np.vstack([a.reshape(-1,3),b.reshape(-1,3)]);f=np.array(f)
        if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
        return keep(v,f)
# ---------------- rear_bulkhead: u = x, sections from the foot on the floor to the lip of the deck
FOOT=-32.7+T;OUT=1.15                                               # OUT: how far shelf and foot of top_well_side lie on each other
def _low(x):return [(x,RISER_Y-1.45,FOOT),(x,RISER_Y,FOOT,.5),(x,RISER_Y,SHELF,.8),(x,TANK_WALL_Y,SHELF,.6)]
_i=[0]+[int(np.argmin(np.abs(R_[:I0+1,0]-x))) for x in np.arange(1.2,XS-.6,1.2)]+[I0]
_G=[round3(_low(R_[i,0])+upper(i)) for i in _i];_G[0][:,0]=0;_x=[float(R_[i,0]) for i in _i];_x[0]=0.
_m=np.array([-1,1,1]);_far=[_G[-1]+np.array((d,0,0)) for d in(4.,12.)];_G=_G+_far;_x=_x+[_x[-1]+4,_x[-1]+12]
BK=Skin([-x for x in _x[:0:-1]]+_x,[g*_m for g in _G[:0:-1]]+_G,len(_x)-1);SV=BK.v
XSB=float(R_[I0,0]);on=lambda x,v,h=0:BK.at(x,v,h);nrm=lambda x,v:unit(on(x,v,1.)-on(x,v,0.))
_r=BK.G[BK.ref];J=lambda c,e:1+6*(c-1)+e                             # J(corner,e): index of point e (0..5) of a bend; corners 1 foot 2 shelf front 3 base 4 knee 5 rim 6 flange foot 7,8 joggle
_f=_r[:J(2,3)];vz=lambda z:float(np.interp(z,_f[6:,2],SV[6:J(2,3)]))
def vy(y):a,b=J(2,5),J(3,0);return float(SV[a]+(y-_r[a,1]))
def vw(z):a,b=J(3,3),J(5,2);return float(np.interp(z,_r[a:b,2],SV[a:b]))      # on the back wall
VB=float(SV[J(3,0)]);VE=float(SV[-1]);VF=float(SV[J(6,5)])               # start of the bend at the base; top edge; foot of the upright flange
R2=lambda x0,x1,y0,y1,r:rect(x0,x1,vy(y0),vy(y1),r)
SH0,SH1=SERVICE_HOLE[0:2],SERVICE_HOLE[2:4];HOLE_R=3.0
def service(off,uv=True):
    q=(lambda y:vy(y)) if uv else (lambda y:y);c=rect(SH0[0],SH0[1],q(SH1[0]),q(SH1[1]),HOLE_R);return c.offset(off,JR,2,32) if off else c
RECESS=.7;LEDGE=SHELF-RECESS                                         # the cover lies on this ledge
HARN=SHELF_HOLE[:2];HARN_R=SHELF_HOLE[2]                                                    # speaker harness and the trim's grommet, measured
CLIPS=[(46.09,209.04+DY),(23.11,209.03+DY)];CLIP3=(2.9,208.95+DY);CLIP_Z=-15.12+DZ       # loom clips, pushed in from above: the loom as drawn in w/wiring.blend, moved with the shelf
_c=HOLE_R-(HOLE_R+1.6)*math.sqrt(.5);SCREWS=[(x,y) for y in(SH1[0]+_c,SH1[1]-_c) for x in(SH0[0]+_c,SH0[1]-_c)]
RPLUG=[(-31,-20.2),(20,-20.2)]
RAILY=199.1                                                          # front face of the rear rail behind the riser's lower corners, |x| 49.3..61.6
PADX=(41.3,47.3);WEBX=(41.3,45.95);PADY=253.0;PADZ=HINGE_PAD[0][2]
def stud(p,n):
    """weld head of a stud behind the flange; the stud itself is part of rain_rail_nuts / trunk_hinge_nuts"""
    p=np.array(p,float);n=np.array(n,float);return paint(rev([(0,-.16),(.62,-.16),(.6,.08),(.4,.17),(0,.19)],p+n*T,n,12),'zinc')
def onflange(p):
    """stud place, set back to the flange face (the joints lie up to .16 outside of it)"""
    p=np.array(p,float);n=flange_n(p);i=int(np.argmin(np.hypot(*(F_[:,:2]-p[:2]).T)));return p-n*((p-F_[i])@n)
def flange_n(p):i=int(np.argmin(np.hypot(*(F_[:,:2]-np.abs(p[:2])).T)));return np.array((*N_[i],0))
def region(x0,x1,h):
    """all that lies in front of the back wall's face (less h)"""
    a,b=J(3,1),J(5,3);R=[]
    for x in np.linspace(x0,x1,9):
        q=on(x,SV[a:b],-h);q[:,0]=x;R.append(np.vstack([q,[(x,215,q[-1,2]),(x,215,q[0,2])]]))
    return loft(R)
def hinge():
    """bracket behind the well wall: flat plate for the hinge, two webs, tabs on the wall"""
    a,b=WEBX;w=[(233,PADZ-.02),(PADY,PADZ-.02),(PADY,PADZ-1.5),(PADY-.6,PADZ-1.8),(236.5,-6.6),(230,-8.5)]
    plate=box(a,b,233,PADY,PADZ-T,PADZ)+box(b-.05,PADX[1],241.5,PADY,PADZ-T,PADZ);plate=plate-(box(45.3,48,241,242.2,-1,3)-rod((46.35,242.45,-1),(46.35,242.45,3),.95,24))
    g=union([plate,xext(w,a,a+T),xext(w,b-T,b),box(a,PADX[1],PADY-T,PADY,PADZ-1.1,PADZ)])
    g=cut(g,[rod((a-1,y,z),(b+1,y,z),1.35,24) for y,z in((240.6,-2.2),(244.6,-1.5))]+[region(39,49,T-.04)])
    v0,v1=vw(-5.2),vw(PADZ-.1);A=[g]+[fine(BK.slab(p,q,v0,v1,-T+.03,-2*T,1.3)) for p,q in((a-1.25,a+T),(b-1.25,b))]
    A.append(fine(BK.slab(a,b,vw(PADZ-T-.02),vw(PADZ+1.2),-T+.03,-2*T)))
    for x in(a-.65,b-.65):
        for z in(-4.4,-.6):q=vw(z);A.append(spot(on(x,q,-2*T),-nrm(x,q)))
    for x in(42.6,44.7):q=vw(PADZ+.7);A.append(spot(on(x,q,-2*T),-nrm(x,q)))
    for p in HINGE_PAD:A.append(stud(p,(0,0,-1)))
    return union(A)
WALL_X=51.4;STEP_X=34.0;TB=TANK_Z+T;TT=TRUNK[0][1]+.02               # wall between tank and trunk: stands on trunk_floor's front part, outboard on its raised part over the rail
HOUSE=[(45.62,TT),(45.68,-19.3),(46.0,-18.45),(46.8,-17.92),(51.3,-17.5)]                  # measured: top of the wheelhouse, on which the wall ends outboard
def tank_wall():
    zt=SHELF-.06;o=rect(-WALL_X,WALL_X,TT,zt)+rect(-STEP_X,STEP_X,TB,zt)
    o=o.offset(-.8,JR,2,20).offset(.8,JR,2,20)+rect(-WALL_X,WALL_X,-17,zt)+rect(-STEP_X+1,STEP_X-1,TB,-23)
    for s in(1,-1):o=o-csg.cs([(s*x,z) for x,z in HOUSE+[(60,-17.4),(60,-30),(45.62,-30)]])-disc(s*42.3,-17.4,1.1,20)
    P=Panel(o)
    for a,b in((-32,-12.5),(-9.5,9.5),(12.5,32)):P.press(rect(a,b,-19.4,-15.5,1.5),-.45,.7,HID)
    g=P.solid(lambda u,v,h:np.stack([u,TANK_WALL_Y-h,v],-1),lambda h:h-T);A=[g,fine(box(-WALL_X+.02,WALL_X-.02,TANK_WALL_Y-1.4,TANK_WALL_Y+.2,SHELF-2*T,SHELF-T+.05))]
    for s in(1,-1):
        A.append(fine(box(*sorted((s*(WALL_X-T),s*WALL_X)),TANK_WALL_Y+.1,TANK_WALL_Y+1.4,-17.45,SHELF-T-.02)));A.append(fine(M.hull_points(np.array([(s*x,y,z+h) for x,z in((47.0,-17.88),(WALL_X-.02,-17.47)) for h in(0,T) for y in(TANK_WALL_Y+.1,TANK_WALL_Y+1.4)]))));A.append(plug((s*42.3,TANK_WALL_Y,-17.4),(0,-1,0),1.1))
    for x in np.arange(-50,51,5.0):
        z=TB+.75 if abs(x)<STEP_X-1 else TT+.75;abs(x)>45 or A.append(spot((x,TANK_WALL_Y,z),(0,-1,0)))
    return union(A)
def ground(x,y):
    """place on the back wall at x and y: v, point, normal into the cabin"""
    a,b=vw(-13),vw(-3)
    for _ in range(40):
        v=(a+b)/2
        if on(x,v)[1]<y:a=v
        else:b=v
    return v,on(x,v),nrm(x,v)
GV=max(ground(*q)[0] for q in WELL_GROUND)
def bulkhead():
    circ=lambda x,y,r,n=24:disc(x,vy(y),r,n)
    ys=np.r_[214.35,np.arange(216,229,2),228.9];side=[(WELL_X(y)+OUT,vy(y)) for y in ys]
    half=[(0,0),(BULK_X,0),(BULK_X,vy(214.0)),(WELL_X(214)-.35,vy(214.0)),(WELL_X(214)-.35,vy(214.35))]+side
    e=VB-.1;half=half[:-1]+[(WELL_X(228.9)+OUT,e),(XSB,e),(XSB,VE),(0,VE)]
    h=CS([half]);o=add(h,h.mirror((1,0)));o=o-service(0)-circ(*HARN,HARN_R,32)
    for c in CLIPS:o=o-circ(*c,.42,14)
    for x,y in SCREWS:o=o-circ(x,y,.24,12)
    for x,z in RPLUG:o=o-disc(x,vz(z),1.2,20)
    P=Panel(o);P.br=[float(SV[i]) for i in range(1,len(SV)-1) if keepline(i,(3,7,8),(1,2,4))]
    ub=[float(np.interp(k,F_[:I0,0],R_[:I0,0])) for k in(41,44,47,TOP_STUDS[3][0])];P.bu=[(q*k,VB+.01,VE) for q in(1,-1) for k in ub]
    # riser: long beads low, fields above, pressed rearward. Flat: z -28.2..-23.7 (flange of trunk_floor) and the foot
    for a,b in((-46,-26),(-22,-2),(2,22),(26,46)):P.press(rect(a,b,vz(-31.4),vz(-28.8),1.25),-.42,.7,HID)
    for a,b in((-50,-27.5),(-23.5,-3),(3,23.5),(27.5,50)):P.press(rect(a,b,vz(-23.0),vz(-16.6),1.6),-.5,.8,HID)
    # lower corners: a field pressed back until it lies on the front face of the rear rail
    for s in(1,-1):P.press(rect(*sorted((s*49.8,s*54.2)),vz(-31.6),vz(-26.6),1.0),-(RAILY-RISER_Y-T),.34,HID)
    # shelf: beads front to rear, pressed down; recess with ledge round the service hole
    for a in(-47.5,-37,-26.5,-10.5,24,34.5,45):P.press(R2(a-1.6,a+1.6,208.4,226.8,1.5),-.32,.48,HID)
    P.press(R2(-20.4,-16.2,216.4,226.8,1.5),-.32,.48,HID)
    P.press(service(2.9),-RECESS,.45);P.press(circ(*HARN,HARN_R+.75,32),-.12,.25)
    for c in CLIPS:P.press(circ(*c,1.05,24),-(SHELF-CLIP_Z),.2)
    # back wall of the well: fields pressed into the trunk
    for a,b in((-38.5,-14.5),(-11.5,11.5),(14.5,38.5)):P.press(soft(rect(a,b,vw(-11.0),vw(-1.6),2.4)-rect(-45,-35.6,vw(-13),GV+1.5),.7) if a<-30 else rect(a,b,vw(-11.0),vw(-1.6),2.4),-.55,1.0)      # corner kept flat for the ground screws
    A=[P.solid(BK.at,lambda h:h-T)]
    # edges: lip round the service hole, returns against the tower's inner wall, shelf under the foot of top_well_side in the corner
    A.append(zext(ring_out(service(0,False)),LEDGE-T+.02,LEDGE+.25));sy=RISER_Y
    for s in(1,-1):
        A.append(fine(xext([(sy+.1,-25.3),(204.6,-25.3),(205.0,-24.9),(205.0,-15.6),(205.5,-15.1),(213.9,-15.1),(213.9,SHELF-.08),(sy+.85,SHELF-.08),(sy+.3,SHELF-.3),(sy+.1,SHELF-.8)],*sorted((s*(BULK_X-T),s*(BULK_X-.01))))))
        A.append(fine(box(*sorted((s*(XSB+.12),s*(WELL_X(229)+OUT))),228.4,230.4,SHELF-T,SHELF)))
        for y in(206.5,209.5,212.5):A.append(spot((s*(BULK_X-T),y,-14.55),(-s,0,0)))
    for s in(1,-1):
        A.append(fine(box(*sorted((s*54.4,s*56.6)),RISER_Y+T-.03,RAILY,-32.4,-25.75)))        # strip behind the seam with the pocket's drop panel
        for z in(-31.2,-29.2,-27.2):A.append(spot((s*55.05,RISER_Y,z),(0,-1,0)))
        for z in(-30.6,-27.6):A.append(spot((s*52,RAILY-T,z),(0,-1,0)))
    for x,y in SCREWS:A.append(paint(union([rod((x,y,LEDGE-T+.05),(x,y,LEDGE-T-.1),.55,16),rod((x,y,LEDGE-T-.05),(x,y,LEDGE-T-.34),.42,6)])-rod((x,y,-17),(x,y,-13),.2,12),'zinc'))
    A.append(grommet((*HARN,SHELF-.12),(0,0,1),HARN_R,HARN_R-.17,.02))
    for x,z in RPLUG:A.append(plug((x,RISER_Y+.5,z),(0,-1,0),1.2))
    for x in np.arange(-46.7,47,5.8375):A.append(spot((x,RISER_Y,-25.0),(0,-1,0)))
    for x in(51,54):
        for s in(1,-1):A.append(spot((s*x,RISER_Y,-25.0),(0,-1,0)))
    for x in np.arange(-48,49,6.0):A.append(spot((x,228.4,SHELF),(0,0,1)))
    for p in TOP_STUDS:
        if p[0]<50:
            n=flange_n(p)
            for s in((1,-1) if p[0]>1 else(1,)):A.append(stud(onflange(p)*(s,1,1),n*np.array((s,1,1))))
    h=hinge();A+=[h,h.mirror((1,0,0)),tank_wall()]
    L=[]
    for q in WELL_GROUND:                                              # ground screws: bare flat, thread, weld nut behind
        _,p,n=ground(*q);A+=[paint(rod(p-n*.12,p+n*.07,.8,20),'steel'),weldnut(p-n*T,-n,.3,.6,.56)];L.append(threaded(p+n*.07,-n,.3,T+.6))
        print('ground',p.round(2),'normal',n.round(3))
    p=np.array(CHAMBER_PIN);L.append(paint(rod(p-(0,1.5,0),p+(0,1.5,0),.3,20),'body'))     # pin of the evap chamber
    q=HARNESS_SIDE;L.append(paint(rod((q[0]-.6,*q[1:]),(q[0]+.6,*q[1:]),1.2,28),'body'))
    return one(cut(union(A),L),'bulkhead')
# ---------------- top_well_side: u = way along the flange from the middle, sections from the foot on the shelf to the lip of the fender
def side():
    idx=list(range(I0-500,I0,25))+[int(k) for k in np.linspace(I0,len(F_)-1,90)];G=[];nb=unit(np.stack([np.gradient(B_[:,1]),-np.gradient(B_[:,0])],1));nb*=np.sign(nb@[1.,.4])[:,None]
    for i in idx:b=B_[i];G.append(round3([(*(b+nb[i]*OUT),SHELF),(*b,SHELF,.5)]+upper(i)))
    us=[float(ARC[i]) for i in idx];ref=int(np.argmin(np.abs(np.array(us)-(ARC[I0]+ARC[I14])/2)));S=Skin(us,G,ref);v=S.v;K=lambda c,e:1+6*(c-1)+e          # corners 1 base 2 knee 3 rim 4 flange foot 5,6 joggle
    U0,U1=float(ARC[I0]),float(ARC[I14]);r=S.G[ref];vz=lambda z:float(np.interp(z,r[K(1,3):K(3,2),2],v[K(1,3):K(3,2)]))
    uy=lambda y:float(np.interp(-y,-F_[:,1],ARC));P=Panel(CS([[(U0,0),(U1,0),(U1,v[-1]),(U0,v[-1])]])-disc(uy(221.0),vz(-8.6),1.1,20))
    P.br=[float(v[i]) for i in range(1,len(v)-1) if keepline(i,(1,5,6),(2,))];uc=uy(226.0);P.bu=[(float(u),0.,float(v[-1])) for u in np.unique(np.r_[np.linspace(U0,uc,12)[1:],uy(219.85),uy(238.0)])]
    g=P.solid(S.at,lambda h:h-T);A=[g];w=1.45
    # welding strip behind the edge of rear_bulkhead
    A.append(fine(S.slab(U0-w,U0+.9,v[K(1,5)]+.35,v[K(5,0)]-.1,-T+.03,-2*T,1.2)))
    # flange turned against the back wall of the belt tower at y 214, strip behind the flange of rear_quarter_inner
    q=S.G[np.searchsorted(us,U1)-1:np.searchsorted(us,U1)+1];t=(U1-us[np.searchsorted(us,U1)-1])/(us[np.searchsorted(us,U1)]-us[np.searchsorted(us,U1)-1]);q=(q[0]*(1-t)+q[1]*t)[K(1,2):K(4,3)][:,[0,2]]
    big=csg.cs(np.vstack([q,[(90,q[-1,1]),(90,q[0,1])]]));band=(big-big.offset(-1.35,JR,2,24))^rect(50,66.1,SHELF+.5,q[-1,1]);band=band.simplify(.01)
    lip=yext(band,214.0,214.0+T);lip=max(lip.decompose(),key=lambda k:k.volume());A.append(fine(lip))
    A.append(fine(S.slab(U1-.9,uy(212.75),v[K(4,5)]+.15,v[K(5,0)]-.05,-T+.03,-2*T,1.2)))
    A.append(plug(S.at(uy(221.0),vz(-8.6),0.),unit(S.at(uy(221.0),vz(-8.6),1.)-S.at(uy(221.0),vz(-8.6),0.)),1.1))
    for i in(TOP_STUDS.index(p) for p in TOP_STUDS if 50<p[0]<72):p=TOP_STUDS[i];A.append(stud(onflange(p),flange_n(p)))
    vs=[vz(z) for z in(-11.5,-8,-4.5,-1.)]
    for q in vs:A.append(spot(S.at(U0-.7,q,-2*T),-unit(S.at(U0-.7,q,1.)-S.at(U0-.7,q,0.))))
    for y in(217,221,225):p=np.array((WELL_X(y)+.75,y,SHELF+T));A.append(spot(p,(0,0,1)))
    for z in(-11,-6.5,-2):A.append(spot((55.7+.75,214.0+T,z),(0,1,0)))
    a=union(A);return one(a,'side'),S
# ================================================================ cover of the service hole
def cover():
    P=Panel(service(2.35,False)-disc(*CLIP3,.42,14)-add(*[disc(x,y,.3,14) for x,y in SCREWS]));mid=service(.8,False);y=SH1[0]
    P.press(mid,CLIP_Z-LEDGE-T,.45);P.press(rect(5.6,14.6,y+1.7,y+3.3,.75),-.22,.4,HID)
    for q in(6.5,9.5,12.5):P.press(rect(1.8,14.2,y+q-.8,y+q+.8,.75),-.22,.4,HID)
    g=P.solid(lambda u,v,h:np.stack([u,v,LEDGE+T+h],-1),lambda h:h-T);return one(g,'cover')
def screw(x,y):
    z=LEDGE+T;g=union([rev([(0,-.02),(.5,-.02),(.5,.05),(.42,.09),(.42,.2),(.36,.3),(.2,.34),(0,.34)],(x,y,z),(0,0,1),10),rod((x,y,z+.05),(x,y,z-.9),.2,8,.16)])
    return paint(cut(g,[box(x-a,x+a,y-b,y+b,z+.16,z+1) for a,b in((.22,.05),(.05,.22))]),'zinc')
def clean(g):
    """without empty slivers"""
    k=[q for q in g.decompose() if q.volume()>1e-5];return k[0] if len(k)==1 else union(k)
if __name__=='__main__':
    import time;t0=time.time()
    b=bulkhead();print('bulkhead',b.num_tri(),round(time.time()-t0,1));l,_=side();r=l.mirror((1,0,0));print('side',l.num_tri(),round(time.time()-t0,1))
    c=cover();s=union([screw(x,y) for x,y in SCREWS]);b,l,r,c=[clean(k.simplify(t)) for k,t in((b,.016),(l,.01),(r,.01),(c,.016))]
    print('pieces',[len(k.decompose()) for k in(b,l,r,c)],'screws',len(s.decompose()))
    objs=[make('rear_bulkhead',b,'body',30),make('rear_bulkhead_cover',c,'body',30),make('rear_bulkhead_cover_screws',s,'zinc'),make('top_well_side_left',l,'body',30),make('top_well_side_right',r,'body',30)]
    print([len(o.data.polygons) for o in objs],sum(len(o.data.polygons) for o in objs));save('bulkhead',objs)
