"""rear_fender (+_r), rear_deck, fuel_lid, fuel_cap, antenna, side step molding with clips and fasteners, all bolts.
Run: OPENBLAS_NUM_THREADS=1 python3 x_rfender.py   -> rfender.blend, rfender.json
Skin chart (u,v): a ray from the axis x 0, z -40 at station y = u up to y 270, behind that from the point (0,270,-40) turning round the tail; so the shoulder, the
rounding under the spoiler and the tail face are one smooth surface: rounded intersection of shell.body and shell.rear. cm."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_rfender/model']
from base import *
import csg,shell_build as shell,nose,itertools
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import CubicSpline,RectBivariateSpline
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
mat('paint',(88,87,97),.30,.6,coat=1);mat('trim',(24,25,27),.55,0)
T_=.25;RO=.25;GAP=.2;K=75.;UC=270.;OUT='/tmp/w/s2/rfender'
unit=lambda v:v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True));sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));C=shell.C;J={}
# ------------------------------------------------------------------ the skin
def fb(p):return np.hypot(p[...,0],p[...,2]+40)-shell._rb(p[...,1],np.arctan2(p[...,2]+40,np.abs(p[...,0])))
def fr(p):
    z=p[...,2];zc=np.minimum(z,8.6);th=np.arctan2(np.abs(p[...,0]),p[...,1]-225);r=shell._RS.ev(th,zc)+shell._RS.ev(th,zc,dy=1)*(z-zc);return np.hypot(p[...,0],p[...,1]-225)-r
def grad(f,p,h=.05):
    e=np.eye(3)*h;return np.stack([(f(p+e[i])-f(p-e[i]))/2/h for i in range(3)],-1)
LS=4.6
def _table():
    U=np.arange(UC,UC+72.1,.8);v=np.radians(np.arange(8,76.1,.8));u,V_=np.meshgrid(U,v,indexing='ij');ps=(u-UC)/70;d=np.stack([np.cos(V_)*np.cos(ps),np.cos(V_)*np.sin(ps),np.sin(V_)],-1);o=np.array([0,UC,-40.])
    def solve(k):
        lo=np.full(u.shape,25.);hi=np.full(u.shape,115.)
        for _ in range(26):
            m=(lo+hi)/2;p=o+d*m[...,None];a,b=fb(p),fr(p);h=np.clip(1-np.abs(a-b)/np.maximum(k,1e-6),0,1);g=np.maximum(a,b)+h*h*h*k/6>0;hi=np.where(g,m,hi);lo=np.where(g,lo,m)
        return (lo+hi)/2
    r=solve(0*u);p=o+d*r[...,None];k=LS*np.linalg.norm(np.cross(unit(grad(fb,p)),unit(grad(fr,p))),axis=-1)*sst((p[...,1]-276)/14)*1.5;return RectBivariateSpline(U,v,solve(k))
RT=_table()
def S(uv):
    uv=np.asarray(uv,float);u,v=uv[...,0],uv[...,1]/K;w=np.where(v>np.pi/2,np.pi-v,v);back=u>UC;r=np.where(back,RT.ev(np.maximum(u,UC),np.clip(w,.14,1.32)),shell._rb(np.minimum(u,UC),w));ps=np.maximum(0,u-UC)/70
    return np.stack([r*np.cos(v)*np.cos(ps),np.minimum(u,UC)+r*np.cos(v)*np.sin(ps),-40+r*np.sin(v)],-1)
def N(uv,h=.12):
    uv=np.asarray(uv,float);e=np.array([h,0]);g=np.array([0,h]);return unit(np.cross(S(uv+e)-S(uv-e),S(uv+g)-S(uv-g)))
def prm(p):
    p=np.asarray(p,float);back=p[...,1]>UC;dy=np.maximum(0,p[...,1]-UC);ps=np.arctan2(dy,p[...,0]);h=np.where(back,np.hypot(p[...,0],dy),p[...,0]);return np.stack([np.where(back,UC+70*ps,p[...,1]),np.arctan2(p[...,2]+40,h)*K],-1)
# ------------------------------------------------------------------ lines
def res(p,step=None,n=None):
    p=np.asarray(p,float);p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-4]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=n or max(2,int(round(s[-1]/step))+1);x=np.linspace(0,s[-1],n)
    return CubicSpline(s,p)(x) if len(p)>3 else np.stack([np.interp(x,s,p[:,i]) for i in range(p.shape[1])],1)
def resa(p,step,ang=.13,lo=.35):
    """closer together where the line bends (3d bend of the line on the skin)"""
    q=res(p,.1);P=S(q);t=unit(np.gradient(P,axis=0));k=np.linalg.norm(np.gradient(t,axis=0),axis=1)/.1;w=np.clip(k/ang,1/step,1/lo)
    for _ in range(30):w=np.convolve(np.pad(w,2,'edge'),np.ones(5)/5,'valid')
    c=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)];n=int(round(c[-1]*.1))+1;x=np.interp(np.linspace(0,c[-1],max(3,n)),c,np.arange(len(q)));i=np.arange(len(q));return np.stack([np.interp(x,i,q[:,j]) for j in range(2)],1)
def segd(q,l,closed=False):
    q=np.atleast_2d(np.asarray(q,float));l=np.asarray(l,float);a=l if closed else l[:-1];e=(np.roll(l,-1,0) if closed else l[1:])-a;L=np.linalg.norm(e,axis=1);D=[]
    for i in range(0,len(q),2000):w=q[i:i+2000,None]-a;t=np.clip((w*e).sum(-1)/np.maximum(1e-18,L*L),0,1);D.append(np.linalg.norm(w-t[...,None]*e,axis=-1).min(1))
    return np.concatenate(D)
def isin(q,l):
    q=np.atleast_2d(np.asarray(q,float));a=np.asarray(l,float);b=np.roll(a,-1,0);x,y=q[:,:1],q[:,1:];k=(a[:,1]>y)!=(b[:,1]>y);dy=np.where(b[:,1]==a[:,1],1,b[:,1]-a[:,1]);return ((k&(x<(b[:,0]-a[:,0])*(y-a[:,1])/dy+a[:,0])).sum(1)%2)==1
def meet(a,b,ext=3.):
    """two chains cut at their crossing: end of a = start of b"""
    A=np.vstack([a,a[-1]+unit(a[-1]-a[-2])*ext]);B=np.vstack([b[0]+unit(b[0]-b[1])*ext,b]);best=None
    for i in range(len(A)-1):
        u=A[i+1]-A[i];w=B[1:]-B[:-1];de=u[0]*w[:,1]-u[1]*w[:,0];d=B[:-1]-A[i]
        with np.errstate(all='ignore'):t=(d[:,0]*w[:,1]-d[:,1]*w[:,0])/de;v=(d[:,0]*u[1]-d[:,1]*u[0])/de
        for j in np.where((t>=0)&(t<=1)&(v>=0)&(v<=1))[0]:
            g=A[i]+u*t[j];e=np.linalg.norm(g-a[-1])
            if best is None or e<best[0]:best=(e,g,i,j)
    assert best,'chains do not meet';_,g,i,j=best;f=lambda q:q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-3]];return f(np.vstack([A[:i+1],g])),f(np.vstack([g,B[j+1:]]))
# ------------------------------------------------------------------ sheet collector: outer faces, their normals, matching inner points
class Sheet:
    def __init__(s):s.p=[];s.n=[];s.i=[];s.f=[];s.b=[];s.k=0
    def add(s,p,n,f,inn=None):
        p=np.asarray(p,float);s.p.append(p);s.n.append(unit(np.asarray(n,float)));s.i.append(np.full(p.shape,np.nan) if inn is None else inn);s.f+=[tuple(x+s.k for x in q) for q in f];s.b+=[len(s.p)]*len(f);s.k+=len(p)
    def grid(s,P,Q,I=None,closed=False):
        a,b=P.shape[:2];f=[(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j) for i in range(a-1) for j in range(b if closed else b-1)];s.add(P.reshape(-1,3),Q.reshape(-1,3),f,None if I is None else I.reshape(-1,3))
def cdt(loops,pts,near=.4):
    P=[];E_=[]
    for l in loops:b=len(P);P+=[tuple(q) for q in l];E_+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    ing=lambda q:isin(q,loops[0])&~np.any([isin(q,l) for l in loops[1:]]+[np.zeros(len(q),bool)],axis=0)
    if len(pts):pts=np.asarray(pts);nr=near if np.isscalar(near) else near;ok=ing(pts)&np.all([segd(pts,l,True)>nr for l in loops],axis=0);P+=[tuple(q) for q in pts[ok]]
    v,_,f,_,_,_=delaunay_2d_cdt([V(q) for q in P],E_,[],0,1e-6);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);f=f[ing(v[f].mean(1))];a=v[f];ar=np.cross(np.c_[a[:,1]-a[:,0],0*a[:,0,0]],np.c_[a[:,2]-a[:,0],0*a[:,0,0]])[:,2];return v,f[np.abs(ar)>1e-7]
# ------------------------------------------------------------------ edges
def frame_(uv,closed=False):
    """points on the skin, normal n, direction c out over the edge (the panel lies on the left of the chain)"""
    p=S(uv);n=N(uv);t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0);return p,n,unit(np.cross(unit(t),n))
def pull(E,F,gap=GAP,r=RO,closed=False):
    p,n,c=frame_(E,closed);f=F(p,n,c);b=np.arctan2(-(f*n).sum(1),(f*c).sum(1));return prm(p-c*(gap+r*np.minimum(1,np.tan(np.clip(b,.1,1.6)/2)))[:,None])
def turtle(*st):
    """section in the (c,n) plane, from the skin's edge outwards: 'R'/'L' radius = quarter turn, number = straight. -> [(point, normal, inner point)]"""
    x=np.zeros(2);h=0.;o=[];left=lambda h:np.array([-math.sin(h),math.cos(h)]);put=lambda:o.append((x.copy(),left(h),x-left(h)*T_));put();it=iter(st)
    for s in it:
        if s in('R','L'):
            r=next(it);g=-1 if s=='R' else 1;cen=x+left(h)*r*g;h0=h
            for i in range(1,4):h=h0+g*i*math.pi/6;x=cen-left(h)*r*g;put()
        else:x=x+np.array([math.cos(h),math.sin(h)])*s;put()
    return o
def strip2(O,uv,st,end=None,cut=slice(None)):
    """edge with the section st. end={column:(p,n,c)}: mitre column, c stretched"""
    p,n,c=frame_(uv)
    for i,(a,b,d) in (end or {}).items():p[i],n[i],c[i]=a,b,d
    p,n,c=p[cut],n[cut],c[cut];o=turtle(*st);f=lambda v:v[0]*c+v[1]*n;P=np.array([p+f(a) for a,_,_ in o]);Q=np.array([unit(b[0]*unit(c)+b[1]*n) for _,b,_ in o]);I=np.array([p+f(i) for _,_,i in o]);O.grid(P,Q,I);return P,Q,I
def strip(O,uv,F,L=1.2,closed=False,r=RO,seg=3):
    """rounding over the edge, then L along F"""
    p,n,c=frame_(uv,closed);f=unit(F(p,n,c));b=np.arctan2(-(f*n).sum(1),(f*c).sum(1));cen=p-r*n;n2=np.cos(b)[:,None]*n+np.sin(b)[:,None]*c;P=[];Q=[];I=[]
    for i in range(seg+1):a=(b*i/seg)[:,None];q=np.cos(a)*n+np.sin(a)*c;P.append(cen+r*q);Q.append(q);I.append(cen-(T_-r)*(n+n2)/(1+(n*n2).sum(1))[:,None])
    if L is not None:P.append(P[-1]+f*np.broadcast_to(np.asarray(L,float),(len(p),))[:,None]);Q.append(n2);I.append(P[-1]-n2*T_)
    P,Q,I=map(np.array,(P,Q,I));O.grid(P,Q,I,closed);return P,Q,I,f
def corner(O,A,B,k=4):
    a,b=[x[:k,-1] for x in A[:3]],[x[:k,0] for x in B[:3]];d=np.linalg.norm(a[0]-b[0],axis=1)[:,None];q=unit(a[1]+b[1]);P=np.stack([a[0],(a[0]+b[0])/2+q*d*.17,b[0]],1);O.grid(P,np.stack([a[1],q,b[1]],1),np.stack([a[2],(a[2]+b[2])/2,b[2]],1))
# ------------------------------------------------------------------ closing: weld, inner wall, rims
def weld(p,tol):
    q=cKDTree(p).query_pairs(tol,output_type='ndarray');return connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
def uvbox(me,k=.15):
    uv=me.uv_layers.new(name='UVMap')
    for q in me.polygons:
        ax=max(range(3),key=lambda i:abs(q.normal[i]))
        for l in q.loop_indices:c=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(c[(ax+1)%3]*k,c[(ax+2)%3]*k)
def close(O,name,m='paint',wall=True):
    p=np.vstack(O.p);n=np.vstack(O.n);I=np.vstack(O.i);F=[];Bk=[]
    for q,b in zip(O.f,O.b):
        for t in([q] if len(q)==3 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]):F.append(t);Bk.append(b)
    F=np.array(F);Bk=np.array(Bk);kn,w=weld(p,2e-3);cn=np.bincount(w)[:,None];av=lambda x,ok,c:np.stack([np.bincount(w[ok],x[ok][:,i],kn) for i in range(3)],1)/np.maximum(1,c);al=np.ones(len(p),bool);W=av(p,al,cn);have=~np.isnan(I[:,0]);jc=np.bincount(w[have],minlength=kn)[:,None]
    nw=unit(av(n,al,cn));inn=np.where(jc>0,av(I,have,jc),W-nw*T_);G=w[F];ok=(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2]);F,G,Bk=F[ok],G[ok],Bk[ok]
    fn=np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]);_,bi=np.unique(Bk,return_inverse=True);fl=(np.bincount(bi,(fn*n[F].sum(1)).sum(1))<0)[bi];F[fl]=F[fl][:,::-1];G[fl]=G[fl][:,::-1]
    ed={}
    for i,t in enumerate(G):
        for a,b in((0,1),(1,2),(2,0)):ed.setdefault((t[a],t[b]),[]).append(i)
    bad=[k for k,v in ed.items() if len(v)>1]
    if bad:print(name,'edges used twice the same way',len(bad),[W[a].round(1).tolist() for a,b in bad[:9]])
    if not wall:return mesh(name,W,G,n[F],m)
    vs=np.vstack([W,inn]);fs=[tuple(t) for t in G]+[(t[2]+kn,t[1]+kn,t[0]+kn) for t in G];ns=[n[f] for f in F]+[-n[f][::-1] for f in F]
    for a,b in [k for k in ed if (k[1],k[0]) not in ed]:
        q=np.cross(vs[a]-vs[b],vs[b+kn]-vs[b]);q=q/max(1e-9,np.linalg.norm(q))
        for t in((b,a,a+kn),(b,a+kn,b+kn)):fs.append(t);ns.append(np.tile(q,(3,1)))
    return mesh(name,vs,np.array(fs),np.array(ns),m)
def mesh(name,vs,fs,ns,m):
    k2,w=weld(vs,1.5e-3);X=np.stack([np.bincount(w,vs[:,i],k2) for i in range(3)],1)/np.bincount(w)[:,None];fs=w[fs];ok=(fs[:,0]!=fs[:,1])&(fs[:,1]!=fs[:,2])&(fs[:,0]!=fs[:,2]);fs,ns=fs[ok],ns[ok]
    key=np.sort(fs,1);_,iv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True);ok=ct[iv.ravel()]==1;fs,ns=fs[ok],ns[ok]     # two faces on each other are a fold without room
    us=np.zeros(k2,bool);us[fs]=True;X=X[us];fs=(np.cumsum(us)-1)[fs];me=bpy.data.meshes.new(name);me.from_pydata(X.tolist(),[],fs.tolist());me.materials.append(MATS[m]);me.polygons.foreach_set('use_smooth',[True]*len(fs));ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    gn=np.array([q.normal for q in me.polygons]);bad=(gn*ns.mean(1)).sum(1)<.15;ns=ns.copy();ns[bad]=gn[bad][:,None];at={}
    for i,t in enumerate(fs):
        for a in range(3):at.setdefault((min(t[a],t[(a+1)%3]),max(t[a],t[(a+1)%3])),[]).append(i)
    sh=[]
    for e in me.edges:
        v=at[tuple(sorted(e.vertices))];s=len(v)!=2
        if not s:
            for x in e.vertices:s|=ns[v[0]][list(fs[v[0]]).index(x)]@ns[v[1]][list(fs[v[1]]).index(x)]<.999
        sh.append(bool(s))
    me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',sh);uvbox(me);me.normals_split_custom_set([tuple(x) for x in ns.reshape(-1,3)]);v0=me.validate()
    mu=[k for k,v in at.items() if len(v)!=2];np_=connected_components(coo_matrix((np.ones(3*len(fs)),(fs.ravel(),np.roll(fs,1,1).ravel())),(len(X),)*2),False)[0]
    print('%-14s triangles %d pieces %d open/multiple edges %d %s against normals %d box %s %s%s'%(name,len(fs),np_,len(mu),[X[a].round(1).tolist() for a,b in mu[:6]],bad.sum(),X.min(0).round(1).tolist(),X.max(0).round(1).tolist(),' REPAIRED' if v0 else ''));return ob
# ================================================================== chains, dense, the panel on their left
fIn=lambda p,n,c:-n
D=.5;c_=lambda k,rev=False:res(prm(C[k])[::-1] if rev else prm(C[k]),D)
sill=c_('sillbottom');sill=sill[S(sill)[:,1]>84];arch=res(prm(C['archrear'][:1+int(np.argmin(np.linalg.norm(C['archrear']-C['bumperfender'][0],axis=1)))]),D);seam=c_('bumperfender')
la=C['lamp_xz'];i0=int(np.argmin(np.hypot(la[:,0]-70.2,la[:,1]*0+la[:,2]+12.)));la=np.roll(la[:-1] if np.allclose(la[0],la[-1]) else la,-i0,0);la=la if la[8,2]>la[0,2] else np.roll(la[::-1],1,0);j=int(np.where(la[:,0]<49)[0][0]);la=la[:j+1]
lamp=res(prm(np.c_[la[:,0],shell.rear_y(la[:,0],la[:,2]),la[:,2]]),D);q=S(lamp);print('lamp edge off its outline by %.3f, off the tail skin by %.3f'%(segd(q[:,[0,2]],la[:,[0,2]]).max(),np.abs(fr(q)).max()))
sb=C['bumperfender'];sb=shell.rear(np.arctan2(sb[:,0],sb[:,1]-225),sb[:,2]);sb[0]=C['bumperfender'][0];seam=res(prm(sb),D);q=S(prm(sb));print('bumper seam off its curve on the tail skin by %.3f'%np.linalg.norm(q-sb,axis=1).max(),q[-1].round(2))
ts=prm(C['trunkside'])[::-1]                                                                        # y 308 -> 250.5
def x_line(x0,v0,v1,n):
    v=np.linspace(v0,v1,n);lo=np.full(n,UC);hi=np.full(n,UC+70.)
    for _ in range(40):m=(lo+hi)/2;g=S(np.c_[m,v*1.])[:,0]<x0;hi=np.where(g,m,hi);lo=np.where(g,lo,m)
    return np.c_[(lo+hi)/2,v]
vl=prm(np.array([50.3,shell.rear_y(50.3,0.),0.]))[1];down=x_line(50.3,vl,ts[0,1],60);trunk=res(np.vstack([down[:-1],ts]),D)
top=c_('topbase',True);dr=prm(C['door']);j=int(np.argmin(np.abs(C['door'][:,1]-84.)+99*(C['door'][:,2]>-40)));door=res(dr[j:][::-1],D);sj=res(prm(C['silljoint'])[::1],D)
# mitre at the front corner of the trunk opening
KP=C['trunkfront'][-1];KN=N(prm(KP));tf=prm(C['trunkfront'])[::-1];tf=res(np.vstack([tf[:-1],np.c_[tf[::-1][:,0],np.pi*K-tf[::-1][:,1]]]),D)       # +x -> -x
c1=unit(np.cross(unit(S(trunk[-1])-S(trunk[-8])),KN));c2=unit(np.cross(unit(S(tf[8])-S(tf[0])),KN));w=c1+c2;w=w/(w@c1);KM=S(prm(KP-w*(GAP+RO)));print('mitre',w.round(2),KM.round(2))
KUV=prm(KM)
# pulled edges; arch and bumper seam are one line
bot=np.vstack([arch,seam[1:]]);gb=lambda p:sst((p[:,1:2]-260.2)/4)*(p[:,2:]>-16)
fBot=lambda p,n,c:unit(np.array([-1.,0,0])*(1-gb(p))-n*gb(p));fLamp=lambda p,n,c:unit(-n*.6+np.array([0,-1.,0]));fSill=lambda p,n,c:np.tile([-1.,0,0],(len(p),1))
p_,n_,c0=frame_(bot);bot=prm(p_-c0*(RO+GAP*gb(p_)))
sill=pull(sill,fSill,0);lamp=pull(lamp,fLamp);trunk=pull(trunk,fIn);top=pull(top,fIn);door=pull(door,fIn);sj=pull(sj,fIn)
sill,bot=meet(sill,bot);bot,lamp=meet(bot,lamp);lamp,trunk=meet(lamp,trunk);top,door=meet(top,door);door,sj=meet(door,sj);sj,sill=meet(sj,sill)
sill=resa(sill,2.6);bot=resa(bot,1.7);lamp=resa(lamp,1.5);door=resa(door,1.9);sj=resa(sj,1.4)
trunk=resa(trunk[segd(trunk,prm(KM)[None].repeat(2,0)+[[0,0],[1e-3,0]])>2.9],1.7);trunk=np.vstack([trunk,KUV])
top=resa(top,1.4);TP=S(top);jt=int(np.argmin(np.abs(TP[:,0]-51)+99*(TP[:,1]<200)));j0=top[jt]                    # joint fender / deck: top[jt] -> KM
jn=prm(TP[jt]+(KM-TP[jt])*np.linspace(0,1,7)[:,None])
def flange(O,st,L,pts,rh):
    """flat end of a strip with round holes at pts (x,y)"""
    e,n,f=st[0][-1],st[1][-1],st[3];s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))];ip=lambda a,x:np.stack([np.interp(x,s_,a[:,i]) for i in range(3)],-1);hs=[]
    for x,y,z in pts:
        u=np.interp(y,e[:,1],s_);l=ip(e,u)[0]-x
        if z is not None:t=np.linspace(0,s_[-1],4000);d=np.array([x,y,z])-ip(e,t);l=(d*ip(f,t)).sum(1);k=np.linalg.norm(d-ip(f,t)*l[:,None],axis=1).argmin();u,l=t[k],l[k]
        a=-np.arange(12)*np.pi/6;hs.append(np.c_[u+rh*np.cos(a),l+rh*np.sin(a)])
    v,fc=cdt([np.vstack([np.c_[s_,0*s_],np.c_[s_,0*s_+L][::-1]])]+hs,[]);p=ip(e,v[:,0])+ip(f,v[:,0])*v[:,1:];nn=unit(ip(n,v[:,0]));O.add(p,nn,fc,p-nn*T_)
_sb=C['sillbottom'];CX=lambda y:np.interp(y,_sb[:,1],_sb[:,0]);CZ=lambda y:np.interp(y,_sb[:,1],_sb[:,2]);BUMP=(77.922,267.011,-13.52);CI=1.75                # clip row: this far inside the sill's lower edge
CLIPY=[57,90,112,124,138,160,172,183,192,202];CLIPB=[70,107,140,171,196];Y0,Y1=54.5,205.5
# ------------------------------------------------------------------ rear_fender
G_DOOR=('R',RO,2.1,'L',.15,1.1);G_TRUNK=('R',RO,2.2,'L',.15,1.8,'L',.15,.8);G_TOP=('R',RO,1.3)
H1=2.15
def skin_pts(loop,holes,h):
    lo,hi=loop.min(0),loop.max(0);g=[(u+(h/2 if j%2 else 0),v) for j,v in enumerate(np.arange(lo[1],hi[1],h*.9)) for u in np.arange(lo[0],hi[0],h)];g=np.array(g)
    a=N(g);bend=np.maximum(np.linalg.norm(a-N(g+[h,0]),axis=1),np.linalg.norm(a-N(g+[0,h]),axis=1));f=g[(bend>.13)&(g[:,0]>UC)&isin(g,loop)]
    if len(f):f=np.vstack([f+[h/2,0],f+[h/4,h*.45],f-[h/4,h*.45]])
    return np.vstack([g,f]) if len(f) else g
ANT0=np.array([66.5,293.0,float(shell.body_z(66.5,293.0))]);ANT=S(prm(ANT0));AN_=N(prm(ANT0))
def ring_uv(p0,n,r,k):
    x=unit(np.cross([0,1.,0],n));y=np.cross(n,x);a=-np.arange(k)*2*np.pi/k;return prm(p0+r*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
RL=7.0;FO=S(prm([62.9,266.3,float(shell.body_z(62.9,266.3))]));FA=N(prm(FO))                                 # fuel lid and antenna: places measured from photos of the car
for _ in range(3):FA=unit(N(ring_uv(FO,FA,RL*.7,24)).mean(0))
fuel=ring_uv(FO,FA,RL,72);FX=unit(np.cross([0,1.,0],FA));FY=np.cross(FA,FX);LF=lambda x,y,h:FO+FX*x+FY*y+FA*h
print('fuel lid middle',FO.round(1),'axis',FA.round(2),'clear of the opening by',(np.linalg.norm(C['topbase']-FO,axis=1).min()-RL).round(2))
def fender(name,left):
    O=Sheet();loop=np.vstack([sill[:-1],bot[:-1],lamp[:-1],trunk[:-1],jn[::-1][:-1],top[jt:-1],door[:-1],sj[:-1]]);holes=[]
    if left:
        fl=fuel if not isccw(fuel) else fuel[::-1];fl=resa(np.vstack([fl,fl[:1]]),1.15)[:-1];fl=pull(fl,lambda p,n,c:np.tile(-FA,(len(p),1)),closed=True);holes=[fl,ring_uv(ANT,AN_,.62,14)]
    v,f=cdt([loop]+holes,skin_pts(loop,holes,H1),near=.62);O.add(S(v),N(v),f)
    sB=strip(O,sill,fSill,None);flange(O,sB,3.0,[(CX(y)-CI,y,None) for y in CLIPY if y>87],.36);sA=strip(O,bot,fBot,None);flange(O,sA,1.5,[BUMP],.36);sL=strip(O,lamp,fLamp,1.2);sT=strip2(O,trunk,G_TRUNK,end={-1:(KM,KN,w)});sP=strip2(O,top,G_TOP,cut=slice(jt,None));sD=strip2(O,door,G_DOOR);sJ=strip2(O,sj,('R',RO,1.0))
    for a,b in((sB,sA),(sA,sL),(sL,sT),(sP,sD),(sD,sJ),(sJ,sB)):corner(O,a,b)
    if left:pocket(O,fl)
    return close(O,name)
def isccw(l):b=np.roll(l,-1,0);return (l[:,0]*b[:,1]-l[:,1]*b[:,0]).sum()>0
FD=6.9                                                                                              # floor of the pocket below the lid's middle
def pocket(O,fl):
    P,Q,I,_=strip(O,fl,lambda p,n,c:np.tile(-FA,(len(p),1)),1.05,True);e=P[-1];x=unit(np.cross([0,1.,0],FA));y=np.cross(FA,x);d=e-FO;h=d@FA;a=np.arctan2(d@y,d@x);r=np.hypot(d@x,d@y);rad=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;hb=-FD
    pt=lambda R,H:FO+rad*np.broadcast_to(R,r.shape)[:,None]+FA*np.broadcast_to(H,r.shape)[:,None];nr=lambda s,c:-rad*s+FA*c;rows=[e];ns=[Q[-1]]
    for i in range(1,4):t=i*np.pi/6;rows.append(pt(r-.15*(1-np.cos(t)),h-.15*np.sin(t)));ns.append(nr(np.cos(t),np.sin(t)))
    r1=RL-.75;h1=h-.15;rows.append(pt(r1+.3,h1));ns.append(nr(0,1))
    for i in range(1,4):t=i*np.pi/6;rows.append(pt(r1+.3*(1-np.sin(t)),h1-.3*(1-np.cos(t))));ns.append(nr(np.sin(t),np.cos(t)))
    r2=RL-.85;R=.8
    for s in(.33,.66,1):rows.append(pt(r1+(r2-r1)*s,(h1-.3)*(1-s)+(hb+R)*s));ns.append(nr(1,.09))
    for i in range(1,5):t=i*np.pi/8;rows.append(pt(r2-R*(1-np.cos(t)),hb+R*(1-np.sin(t))));ns.append(nr(np.cos(t),np.sin(t)))
    for q in(4.3,2.95):rows.append(pt(q,hb));ns.append(nr(0,1))                                                 # hole for the filler pipe of the chassis job, radius 2.7
    for i in range(1,4):t=i*np.pi/6;rows.append(pt(2.95-.25*np.sin(t),hb-.25*(1-np.cos(t))));ns.append(nr(np.sin(t),np.cos(t)))
    rows.append(pt(2.7,hb-.9));ns.append(nr(1,0))
    A,B=np.array(rows),np.array(ns);t=np.full(len(A),T_);t[-3:]=.2;I=A-B*t[:,None,None];I[0]=np.nan;O.grid(A,B,I,True)
def deck():
    O=Sheet();tfp=pull(tf,fIn);a=segd(tfp,np.vstack([KUV,KUV+[1e-3,0]]))>2.9;mir=lambda q:np.c_[q[...,0],np.pi*K-q[...,1]];KM2=KM*[-1,1,1];a&=segd(tfp,np.vstack([mir(KUV),mir(KUV)+[1e-3,0]]))>2.9
    tq=np.vstack([KUV,resa(tfp[a],1.8),mir(KUV)]);tp=pull(res(prm(C['topbase']),D),fIn);tp=None
    h=top[:jt+1];jj=jn;full=np.vstack([mir(top[:jt+4])[::-1],top[:jt+4][1:]]) if abs(top[0,1]-np.pi*K/2)<.02 else np.vstack([mir(top[:jt+4])[::-1],top[:jt+4]])
    cut=slice(3,len(full)-3);tb=full[cut];loop=np.vstack([tq[:-1],mir(jn)[::-1][:-1],tb[:-1],jn[:-1]])
    g=skin_pts(loop,[],1.45);v,f=cdt([loop],g,near=.5);O.add(S(v),N(v),f);strip2(O,tq,G_TRUNK,end={0:(KM,KN,w),-1:(KM2,KN*[-1,1,1],w*[-1,1,1])});strip2(O,full,G_TOP,cut=cut);return close(O,'rear_deck')
def put(g,name,m,ang=36):return csg.make(name,g,m,bpy.context.scene.collection,MATS,ang)
def fuse(ob,gs,m,ang=36):
    """solids added to a finished sheet part; its own shading normals stay"""
    me=ob.data;nm=ob.name;co=np.array([v.co for v in me.vertices]);lv=np.array([l.vertex_index for l in me.loops]);ln=np.array([c.vector for c in me.corner_normals]);T=cKDTree(co);by={}
    for v,x in zip(lv,ln):by.setdefault(v,[]).append(x)
    ob.name=me.name=nm+'_old';o=put(csg.union([csg.paint(csg.solid(ob),m)]+gs),nm,m,ang);bpy.data.objects.remove(ob);me=o.data;cn=np.array([c.vector for c in me.corner_normals]);P=np.array([v.co for v in me.vertices]);d,ix=T.query(P)
    for f in me.polygons:
        for l in f.loop_indices:
            v=me.loops[l].vertex_index
            if d[v]<3e-3:
                c=max(by[ix[v]],key=lambda x:x@np.array(f.normal))
                if c@np.array(f.normal)>.6:cn[l]=c
    me.normals_split_custom_set([tuple(x) for x in cn]);print('%-14s triangles %d box %s %s'%(nm,len(me.polygons),P.min(0).round(1).tolist(),P.max(0).round(1).tolist()));return o
def lid():
    O=Sheet();q=fuel[::-1];q=q if isccw(q) else q[::-1];q=resa(np.vstack([q,q[:1]]),1.2)[:-1];q=pull(q,lambda p,n,c:np.tile(-FA,(len(p),1)),closed=True);v,f=cdt([q],skin_pts(q,[],1.35),near=.5);O.add(S(v),N(v),f)
    P,Q,I,_=strip(O,q,lambda p,n,c:np.tile(-FA,(len(p),1)),.2,True);e=P[-1];d=e-FO;x,y,h=d@FX,d@FY,d@FA;a=np.arctan2(y,x);r=np.hypot(x,y);rows=[e];ns=[Q[-1]];rad=np.cos(a)[:,None]*FX+np.sin(a)[:,None]*FY
    def at(s,dz):q=rad*(r*s)[:,None]+FO;return S(prm(q))-FA*dz                                                       # inner panel: hem, raised frame, dished middle
    prof=[(.985,.62),(.93,.62),(.885,.62),(.865,.66),(.84,.85),(.815,1.05),(.79,1.12),(.66,1.12),(.63,1.08),(.60,.92),(.575,.72),(.55,.66),(.4,.66),(.2,.66)]
    G=[at(*z) for z in prof];G=[e]+G;R=np.array(G+[np.tile(G[-1].mean(0),(len(e),1))])
    du=np.roll(R,-1,1)-np.roll(R,1,1);dv=np.gradient(R,axis=0);nn=np.cross(du,dv);nn[-1]=-FA;nn=unit(nn);nn*=np.sign((nn@-FA).sum());nn[-1]=-FA;nn[0]=-FA;nn[1:3]=-FA;O.grid(R,nn,None,True);o=close(O,'fuel_lid',wall=False)
    # hinge at the front: gooseneck from the frame down to a pin, bracket on the wall of the pocket
    pr=lambda pts,wd,x0=0.:csg.prism([(a,b) for a,b in pts],wd,LF(x0-wd/2,0,0),FX,FY)                                 # outline in (FY, FA) carried along FX
    c=csg.spline([(-3.0,-1.18),(-4.2,-1.2),(-4.85,-1.6),(-5.02,-2.3),(-5.0,-2.9)],6);t=unit(np.gradient(c,axis=0));m_=np.c_[-t[:,1],t[:,0]]*.12;arm=np.vstack([c+m_,(c-m_)[::-1]])
    sg=csg.basis(FX,FY);pin=csg.paint(csg.rod(LF(-1.9,-5.05,-2.95),LF(1.9,-5.05,-2.95),.17,14),'zinc');bar=lambda a,b:csg.rod(LF(a,-5.05,-2.95),LF(b,-5.05,-2.95),.36,18)-csg.rod(LF(a-1,-5.05,-2.95),LF(b+1,-5.05,-2.95),.165,14)
    rw=PR(-3.75)-.03;A=np.radians(np.linspace(-107,-73,13));sec=[(rw*np.cos(x),rw*np.sin(x)) for x in A]+[((rw-.25)*np.cos(x),(rw-.25)*np.sin(x)) for x in A[::-1]];plate=csg.cs(sec).extrude(2.3).transform(np.c_[FX,FY,FA,LF(0,0,-4.9)])
    link=lambda x0:csg.prism([(-rw+.1,-3.35),(-5.05,-3.31),(-4.9,-3.05),(-5.2,-2.6),(-rw+.1,-2.75)],.55,LF(x0-.275,0,0),FX,FY)
    plate=csg.cut(plate,[csg.rod(p+d*.5,p-d*.6,.27,16) for _,d,p in BP]);k=[csg.paint(csg.union([pr(arm,2.4),bar(-.75,.75)]),'paint'),csg.paint(csg.union([plate,link(-1.35),link(1.35),bar(-1.62,-1.08),bar(1.08,1.62)]),'paint'),pin];return fuse(o,k,'paint')
BP=[]
PR=lambda h:np.interp(h,[-FD+.8,-1.6],[RL-.85,RL-.75])+.02
def cap():
    h=-FD+1.35;g=csg.rev([(0,h-1.3),(2.45,h-1.3),(2.6,h-1.1),(2.6,h),(3.5,h),(3.62,h+.12),(3.62,h+.5),(3.5,h+.66),(0,h+.72)],FO,FA,48)
    ribs=[csg.rod(LF(3.6*math.cos(a),3.6*math.sin(a),h+.08),LF(3.6*math.cos(a),3.6*math.sin(a),h+.52),.1,8) for a in np.arange(24)*math.pi/12]
    grip=csg.prism(rrect(5.4,1.0,.45,5),1.0,LF(0,0,h+.6),FA,FX*.8+FY*.6,.16);return put(csg.union([g,grip]+ribs),'fuel_cap','plastic')
def antenna():
    u=unit(np.array([.10,.12,1.]));b=ANT;n=AN_;q=b+n*.75
    g=[csg.paint(csg.rev([(0,.0),(1.15,0),(1.22,.06),(1.2,.2),(1.02,.34),(0,.36)],b,n,40),'rubber'),csg.paint(csg.union([csg.rev([(0,.3),(.95,.3),(1.0,.4),(.98,.62),(.9,.8),(0,.8)],b,n,40),csg.ball(q,.88,40)]),'steel')]
    g+=[csg.paint(csg.union([csg.rod(q,q+u*1.35,.52,24),csg.rod(q+u*1.35,q+u*1.5,.52,24,.42),csg.rod(q+u*.95,q+u*1.25,.6,6)]),'steel'),csg.thread(q+u*1.45,q+u*2.35,.28,.16,n=12),csg.paint(csg.rod(b-n*4.5,b+n*.1,.55,20),'zinc'),csg.paint(csg.rod(b-n*(T_+.5),b-n*(T_-.01),1.15,6),'zinc'),csg.paint(csg.rod(b-n*9.,b-n*4.4,.75,20),'dark')]
    return put(csg.union(g),'antenna','steel')
# ------------------------------------------------------------------ side step molding: straight in its own space (a inwards from the sill's edge, b down, along y), then laid along the sill
def lay(q):
    q=np.asarray(q,float);y=q[:,2];return np.c_[CX(y)-q[:,0],y,LOW(y)+q[:,1]]
try:FFB=[tuple(v['at'][:2]) for v in json.load(open('/tmp/w/s2/ffender.json')).values() if v['b']=='front_fender_bolts' and v['type']=='thread' and v['at'][2]<-50 and v['dir'][2]<-.7]   # heads of the front fender's lower bolts: the molding is open under them
except OSError:FFB=[(72.,60.),(72.5,78.5)]
def molding():
    from manifold3d import CrossSection as CS,JoinType as JT
    out=[(.35,0),(2.95,0),(2.95,-3.0),(.62,-3.0),(.42,-1.6)];full=csg.cs(out).offset(-.32,JT.Round,2,28).offset(.32,JT.Round,2,28);inn=full.offset(-.3,JT.Round,2,28)+csg.cs([(1.4,-.3),(4,-.3),(4,-2.7),(1.4,-2.7)]);sec=full-inn
    g=sec.extrude(Y1-Y0,76).translate((0,0,Y0));g=csg.union([g,full.extrude(.3).translate((0,0,Y0)),full.extrude(.3).translate((0,0,Y1-.3))])
    cuts=[csg.rod((CI,-.6,y),(CI,.4,y),.36,14) for y in CLIPY]+[csg.rod((CI,-3.4,y),(CI,-2.4,y),.36,14) for y in CLIPB]+[csg.rod((CI,-1.5,y-1),(CI,-1.5,y+1),.36,14) for y in(Y0,Y1)]+[csg.rod((CX(y)-x,-.6,y),(CX(y)-x,.4,y),.95,20) for x,y in FFB]
    g=csg.cut(g,cuts).refine_to_length(3.2).warp_batch(lay).simplify(.03);return put(g,'side_step_molding','trim',32)
def pushclip(p,d,h=2.0,head=.85):
    """push-in clip: head on p facing -d, stem along d"""
    p=np.array(p,float);d=unit(np.array(d,float));pr=[(0,-.2),(head*.8,-.2),(head,-.1),(head,0),(.33,.0),(.33,.62),(.48,.85),(.34,1.05),(.42,1.25),(.3,1.45),(.15,h),(0,h)];return csg.rev(pr,p,d,12)
_e=S(sill)-np.array([[RO*.7,0,RO]]);_p,_n,_c=frame_(sill);_f=fSill(_p,_n,_c);_b=np.arctan2(-(_f*_n).sum(1),(_f*_c).sum(1))[:,None];_z=(_p-RO*_n+RO*(np.cos(_b)*_n+np.sin(_b)*_c))[:,2]
LOW=lambda y:np.interp(y,_sb[:,1],_sb[:,2]-.16)*(1-sst((y-81)/5))+(np.interp(y,_p[:,1],_z)-.03)*sst((y-81)/5)
E0=lambda y,a,b:lay(np.array([[a,b,y]]))[0]
def clips():
    g=[pushclip(E0(y,CI,-.3),(0,0,1)) for y in CLIPY]+[pushclip(E0(y,CI,-3.),(0,0,1)) for y in CLIPB];return put(csg.union(g),'side_step_clips','dark')
def fasteners():return put(csg.union([pushclip(E0(Y0,CI,-1.5),(0,1,0),head=.95),pushclip(E0(Y1,CI,-1.5),(0,-1,0),head=.95)]),'side_step_fasteners','dark')
def lidbolts():
    g=[]
    for s in(-1,1):a=math.radians(-90+s*9.5);r=PR(-4.1)-.26;d=-(FX*math.cos(a)+FY*math.sin(a));p=LF(0,0,-4.15)-d*r;g+=[csg.bolt(p,d,.42),csg.thread(p-d*1.3,p,.25,.2,n=10)];BP.append((p-d*.25,d,p))
    return put(csg.union(g),'fuel_lid_bolts','zinc')
sc=bpy.context.scene.collection;L=fender('rear_fender',True);R=fender('rear_fender_r',False);R.scale=(-1,1,1);LB=lidbolts();objs=[L,R,deck(),lid(),cap(),antenna()]
for f in(molding,clips,fasteners):o=f();q=bpy.data.objects.new(o.name+'_r',o.data);q.scale=(-1,1,1);sc.objects.link(q);objs+=[o,q]
objs.append(LB)
for o in objs:
    if o.type=='MESH' and '_r' not in o.name[-2:]:print('   ',o.name,len(o.data.polygons),'faces',len(csg.solid(o).decompose()),'pieces')
JO={}
def joint(k,a,b,t,at,d,size,src,by):JO[k]={'a':a,'b':b,'type':t,'at':[round(float(x),2) for x in at],'dir':[round(float(x),4) for x in unit(np.array(d,float))],'size':size,'src':src,'by':by}
UPZ=(0,0,1);DN=(0,0,-1);m680='manual 680772769';m667='manual 667208711'
joint('rear_fender.sill','body','rear_fender','weld',(CX(140)-1.5,140,float(LOW(140))+.03+T_),UPZ,3,'estimate','weld')
q=S(arch[len(arch)//2]);joint('rear_fender.arch','body','rear_fender','weld',q-np.array([1.2,0,0]),UPZ,1.5,'estimate','weld')
q=S(jn[3]);joint('rear_deck.left','rear_fender','rear_deck','weld',q,unit(np.array([-1,.12,0])),5,'estimate','weld');joint('rear_deck.right','rear_fender_r','rear_deck','weld',q*[-1,1,1],unit(np.array([1,.12,0])),5,'estimate','weld')
q=np.mean([b[0] for b in BP],0);joint('fuel_lid.hinge','rear_fender','fuel_lid','face',LF(0,-PR(-4.15)+.0,-4.15),FY,2.8,m680,['fuel_lid_bolts'])
for i,(p,d,h) in enumerate(BP,1):joint(f'fuel_lid_bolts.{i}','rear_fender','fuel_lid_bolts','thread',p,d,.5,m680,'itself');joint(f'fuel_lid_bolts.{i}.seat','fuel_lid','fuel_lid_bolts','rest',h,d,1.1,m680,'rests')
joint('fuel_cap','rear_fender','fuel_cap','thread',LF(0,0,-FD+1.33),FA,5.2,m680,'itself');joint('antenna','rear_fender','antenna','bore',ANT,AN_,1.2,'photo p7','itself')
joint('side_step_molding','rear_fender','side_step_molding','face',E0(140,CI,0),DN,2.6,m667,['side_step_clips','side_step_fasteners'])
for i,y in enumerate(CLIPY,1):p=E0(y,CI,0);joint(f'side_step_clips.top{i}','rear_fender' if y>85 else 'front_fender','side_step_clips','plug',p,DN,.7,m667,'itself');joint(f'side_step_clips.top{i}.seat','side_step_molding','side_step_clips','rest',p-[0,0,.3],DN,1.7,m667,'rests')
for i,y in enumerate(CLIPB,1):p=E0(y,CI,-3.);joint(f'side_step_clips.low{i}','body','side_step_clips','plug',p+[0,0,1.2],DN,.7,m667,'itself');joint(f'side_step_clips.low{i}.seat','side_step_molding','side_step_clips','rest',p,DN,1.7,m667,'rests')
for n,y,d in(('front',Y0,-1),('rear',Y1,1)):p=E0(y,CI,-1.5);joint(f'side_step_fasteners.{n}','body','side_step_fasteners','plug',p-np.array([0,1.2*d,0]),(0,d,0),.7,m667,'itself');joint(f'side_step_fasteners.{n}.seat','side_step_molding','side_step_fasteners','rest',p,(0,d,0),1.9,m667,'rests')
json.dump(JO,open(OUT+'.json','w'),indent=1);print(len(JO),'joints',{f"trunk gutter floor {T_+2.2:.2f} below the skin, lip top 0.8 above it"})
print({o.name:len(o.data.polygons) for o in objs})
if __name__=='__main__':bpy.data.libraries.write(OUT+'.blend',set(objs),fake_user=True)
