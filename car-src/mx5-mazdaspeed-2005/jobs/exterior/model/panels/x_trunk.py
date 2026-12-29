"""Trunk lid with the Mazdaspeed spoiler, high brake lamp, emblem, badges, hinges, striker, nuts.
python3 x_trunk.py   writes trunk.blend, trunk.json
Lid skin: S(x,s). s = y-300 on the deck, then arc length over the rounded rear edge and down the rear face. Outside = shell.body_z / shell.rear_y, corner rounded."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_trunk/model']
from base import *
import csg,shell,nose,flank
import numpy as np
from manifold3d import CrossSection as CS,JoinType
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import RectBivariateSpline,PchipInterpolator,CubicSpline
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
mat('paint',(88,87,97),.30,.6,coat=1);mat('lens',(150,155,160),.08,.1,alpha=.5,coat=1);mat('reflector',(205,207,210),.12,1);mat('emblem',(196,198,202),.14,1);mat('redlens',(168,16,20),.12,0,alpha=.86,coat=1)
JO={}
def joint(k,a,b,t,at,d,size,src,by):JO[k]=dict(a=a,b=b,type=t,at=[round(float(v),2) for v in at],dir=[round(float(v),3) for v in unit(np.array(d,float))],size=size,src=src,by=by)
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
unit=lambda v:v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def res(p,step,n=None):
    p=np.asarray(p,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=n or max(2,int(round(s[-1]/step))+1);return np.stack([np.interp(np.linspace(0,s[-1],n),s,p[:,i]) for i in range(p.shape[1])],1)
def segd(q,l,closed=True):
    q=np.atleast_2d(np.asarray(q,float));l=np.asarray(l,float);b=np.roll(l,-1,0) if closed else l[1:];a=l if closed else l[:-1];e=b-a;L=(e*e).sum(1);D=[]
    for i in range(0,len(q),2000):w=q[i:i+2000,None]-a;t=np.clip((w*e).sum(-1)/np.maximum(1e-18,L),0,1);D.append(np.linalg.norm(w-t[...,None]*e,axis=-1).min(1))
    return np.concatenate(D)
def isin(q,l):
    q=np.atleast_2d(np.asarray(q,float));a=np.asarray(l,float);b=np.roll(a,-1,0);o=[]
    for i in range(0,len(q),2000):
        x,y=q[i:i+2000,:1],q[i:i+2000,1:];k=(a[:,1]>y)!=(b[:,1]>y);dy=np.where(b[:,1]==a[:,1],1,b[:,1]-a[:,1]);o.append(((k&(x<(b[:,0]-a[:,0])*(y-a[:,1])/dy+a[:,0])).sum(1)%2)==1)
    return np.concatenate(o)
area=lambda l:(l[:,0]*np.roll(l[:,1],-1)-l[:,1]*np.roll(l[:,0],-1)).sum()/2
def cs2(l):l=np.asarray(l,float);l=l if area(l)>0 else l[::-1];return CS([l.tolist()])
def rnd(l,ro,ri=None,n=40):
    "round convex corners with ro, concave with ri"
    c=cs2(l).offset(-ro,JoinType.Round,2,n).offset(ro,JoinType.Round,2,n)
    if ri:c=c.offset(ri,JoinType.Round,2,n).offset(-ri,JoinType.Round,2,n)
    return max((np.array(q) for q in c.to_polygons()),key=lambda q:abs(area(q)))
# ------------------------------------------------------------------ skins
def bez(a,b,ta,tb,n=60,k=.62):
    d=np.linalg.norm(b-a)*k*.75;t=np.linspace(0,1,n)[:,None];return a*(1-t)**3+(a+ta*d)*3*t*(1-t)**2+(b-tb*d)*3*t*t*(1-t)+b*t**3
XG=np.r_[0:65:1.];SG=np.r_[np.arange(-56,4,1.),np.arange(4,34,.16)]
def section(x):
    y=np.linspace(243,324.8,900);T=np.c_[y,shell.body_z(x,y)];z=np.linspace(14,-7,420);R=np.c_[shell.rear_y(x,np.minimum(z,8.6))-np.maximum(0,z-8.6)*.35,z]
    f=np.interp(R[:,0],T[:,0],T[:,1])-R[:,1];i=int(np.where(f>0)[0][0]);c=R[i]
    def blend(a):
        s=lambda P,j:unit(P[min(j+2,len(P)-1)]-P[max(0,j-2)]);D=np.linalg.norm(T-c,axis=1);j=int(np.where((D<a)&(T[:,0]<c[0]))[0][0]);E=np.linalg.norm(R-c,axis=1);k=int(np.where((E>a)&(R[:,1]<c[1]))[0][0])
        return T[:j],bez(T[j],R[k],s(T,j),s(R,k)),R[k+1:]
    A=blend(1.05);B=blend(5.2);L=lambda p:np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    p=np.vstack(A);s=L(p);s-=np.interp(300,p[:len(A[0]),0],s[:len(A[0])]);top=p[:,0]<300;s=np.where(top,p[:,0]-300,s)
    q=np.vstack(B);b0,b1=B[1][0],B[1][-1];ip=lambda v:s[np.linalg.norm(p-v,axis=1).argmin()]
    s0,s1=ip(b0),ip(b1);u=L(B[1]);sq=np.r_[np.interp(B[0][:,0],p[:int(top.sum())+200,0],s[:int(top.sum())+200]),s0+(s1-s0)*u/u[-1],[ip(v) for v in B[2]]];sq=np.maximum.accumulate(sq+np.arange(len(sq))*1e-7)
    f=lambda P,S_:np.stack([np.interp(SG,S_,P[:,i]) for i in(0,1)],1)
    def g(P,S_):
        o=f(P,S_);e=SG>S_[-1];o[e]=P[-1]+(SG[e]-S_[-1])[:,None]*unit(P[-1]-P[-30]);return o
    return g(p,s),g(q,sq),c
_s=[section(float(x)) for x in XG];CORN=np.array([a[2] for a in _s]);_mx=np.r_[-XG[4:0:-1],XG]
def _sp(k):
    G=np.array([a[k] for a in _s]);G=np.vstack([G[4:0:-1],G]);return [RectBivariateSpline(_mx,SG,G[...,i],s=.0004*G[...,i].size) for i in(0,1)]
SP=_sp(0),_sp(1)
def S(q,k=0):q=np.asarray(q,float);x=np.abs(q[...,0]);return np.stack([q[...,0],SP[k][0].ev(x,q[...,1]),SP[k][1].ev(x,q[...,1])],-1)
def dS(q,k=0):
    q=np.asarray(q,float);x=np.abs(q[...,0]);g=np.sign(q[...,0]);o=0*x;return np.stack([o+1,SP[k][0].ev(x,q[...,1],1,0)*g,SP[k][1].ev(x,q[...,1],1,0)*g],-1),np.stack([o,SP[k][0].ev(x,q[...,1],0,1),SP[k][1].ev(x,q[...,1],0,1)],-1)
def N(q,k=0):return unit(np.cross(*dS(q,k)))
_sf=np.linspace(-56,33.5,2400)
def s_y(x,y):x=abs(float(x));Y=SP[0][0].ev(np.full(len(_sf),x),_sf);j=int(np.argmax(Y>=y)) if (Y>=y).any() else len(Y)-1;return float(np.interp(y,Y[max(0,j-1):j+1],_sf[max(0,j-1):j+1]))
def s_z(x,z):x=abs(float(x));Z=SP[0][1].ev(np.full(len(_sf),x),_sf);j=len(Z)-1-int(np.argmax(Z[::-1]>=z));return float(np.interp(-z,-Z[j:j+2],_sf[j:j+2]))
def step3(q,v):
    "domain step that moves the skin point by the vector v (tangential part)"
    a,b=dS(q);aa,bb,ab=(a*a).sum(-1),(b*b).sum(-1),(a*b).sum(-1);p,r=(v*a).sum(-1),(v*b).sum(-1);D=aa*bb-ab*ab;return np.stack([(p*bb-r*ab)/D,(r*aa-p*ab)/D],-1)
# ------------------------------------------------------------------ sheet collector -> object
class Sheet:
    def __init__(s):s.p=[];s.n=[];s.f=[];s.m=[];s.b=[];s.k=0
    def add(s,p,n,f,m='paint'):
        p=np.asarray(p,float);s.p.append(p);s.n.append(unit(np.asarray(n,float)));s.f+=[tuple(x+s.k for x in q) for q in f];s.m+=[m]*len(f);s.b+=[len(s.p)]*len(f);s.k+=len(p)
    def grid(s,P,Q,m='paint',closed=False):
        P=np.asarray(P);a,b=P.shape[:2];f=[(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j) for i in range(a-1) for j in range(b if closed else b-1)];s.add(P.reshape(-1,3),np.asarray(Q).reshape(-1,3),f,m)
    def make(s,name,sharp=.985,tol=1.5e-3):
        p=np.vstack(s.p);n=np.vstack(s.n);F=[];M_=[];B=[]
        for q,m_,b_ in zip(s.f,s.m,s.b):
            for t in([q] if len(q)==3 else [(q[0],q[1],q[2]),(q[0],q[2],q[3])]):F.append(t);M_.append(m_);B.append(b_)
        F=np.array(F);q=cKDTree(p).query_pairs(tol,output_type='ndarray');k,w=connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False)
        W=np.zeros((k,3));np.add.at(W,w,p);W/=np.bincount(w)[:,None];G=w[F];ok=(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2]);F,G,B,M_=F[ok],G[ok],np.array(B)[ok],np.array(M_)[ok]
        fn=np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]);_,bi=np.unique(B,return_inverse=True);fl=(np.bincount(bi,(fn*n[F].sum(1)).sum(1))<0)[bi];F[fl]=F[fl][:,::-1];G[fl]=G[fl][:,::-1]
        us=np.unique(G);mp=np.full(k,-1);mp[us]=np.arange(len(us));W=W[us];G=mp[G];names=list(dict.fromkeys(M_));me=bpy.data.meshes.new(name);me.from_pydata(W.tolist(),[],G.tolist())
        for m_ in names:me.materials.append(MATS[m_])
        me.polygons.foreach_set('material_index',[names.index(m_) for m_ in M_]);me.polygons.foreach_set('use_smooth',[True]*len(G));ns=n[F];gn=np.array([q.normal for q in me.polygons]);bad=(gn*unit(ns.mean(1))).sum(1)<.2;ns[bad]=gn[bad][:,None]
        ed={}
        for i,t in enumerate(G):
            for a in range(3):ed.setdefault((min(t[a],t[(a+1)%3]),max(t[a],t[(a+1)%3])),[]).append((i,a))
        G_=G.tolist();sh=[]
        for e_ in me.edges:
            v_=ed[tuple(sorted(e_.vertices))];r=len(v_)!=2
            if not r:
                (i,_),(j,_)=v_
                for vv in e_.vertices:r|=ns[i][G_[i].index(vv)]@ns[j][G_[j].index(vv)]<sharp
            sh.append(bool(r))
        me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',sh);uv=me.uv_layers.new(name='UVMap')
        for q_ in me.polygons:
            ax=max(range(3),key=lambda i:abs(q_.normal[i]))
            for l_ in q_.loop_indices:c_=me.vertices[me.loops[l_].vertex_index].co;uv.data[l_].uv=(c_[(ax+1)%3]*.15,c_[(ax+2)%3]*.15)
        me.normals_split_custom_set([tuple(v) for v in ns.reshape(-1,3)]);assert not me.validate(verbose=True)
        mu=[k_ for k_,v_ in ed.items() if len(v_)!=2];pc=connected_components(coo_matrix((np.ones(3*len(G)),(G.ravel(),np.roll(G,1,1).ravel())),(len(W),)*2),False)[0];vol=np.einsum('ij,ij->i',np.cross(W[G[:,0]],W[G[:,1]]),W[G[:,2]]).sum()/6
        print(name,'tris',len(G),'open edges',len(mu),[W[a].round(1).tolist() for a,b in mu[:4]],'pieces',pc,'against normals',int(((gn*ns.mean(1)).sum(1)<0).sum()),'reset',int(bad.sum()),W[G[bad]].mean(1).round(1).tolist()[:9],'vol %.0f'%vol)
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);OUT.append(o);return o
OUT=[]
def cdt(loops,pts,lines=(),near=.4):
    P=[];E=[]
    for l in loops:b=len(P);P+=[tuple(q) for q in l];E+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    ing=lambda q:isin(q,loops[0])&~np.any([isin(q,l) for l in loops[1:]]+[np.zeros(len(q),bool)],axis=0);safe=lambda q:ing(q)&np.all([segd(q,l)>near for l in loops],axis=0)
    for l in lines:
        l=np.asarray(l);ok=safe(l);ix={};
        for i in np.where(ok)[0]:ix[i]=len(P);P.append(tuple(l[i]))
        E+=[(ix[i],ix[i+1]) for i in range(len(l)-1) if ok[i] and ok[i+1]]
    if len(pts):P+=[tuple(q) for q in np.asarray(pts)[safe(np.asarray(pts))]]
    v,_,f,_,_,_=delaunay_2d_cdt([V(q) for q in P],E,[],0,1e-6);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);f=f[ing(v[f].mean(1))];a=v[f];ar=(a[:,1]-a[:,0])[:,0]*(a[:,2]-a[:,0])[:,1]-(a[:,1]-a[:,0])[:,1]*(a[:,2]-a[:,0])[:,0];return v,f[np.abs(ar)>1e-7]
def circ(c,r,n=20):a=np.arange(n)*2*math.pi/n;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
# ------------------------------------------------------------------ lid outline on the skin, clockwise from the front middle
def lid():
    C=shell.C;tf=C['trunkfront'];ts=C['trunkside'];lx=C['lamp_xz'];a=[(x,s_y(x,y)) for x,y,_ in tf[tf[:,0]<49.95]];b=[(np.interp(y,ts[:,1],ts[:,0]),s_y(np.interp(y,ts[:,1],ts[:,0]),y)) for y in np.r_[250.5:308:3.]]
    b+=[(50.3,s) for s in np.arange(b[-1][1]+1,s_z(50.3,2.4),1.)]
    top=lx[(lx[:,2]>-.9)&(lx[:,0]<50.6)&(lx[:,0]>40)];top=top[np.argsort(-top[:,0])];zl=lambda x:.6-1.0*(x/41)**2;l=[(x,s_z(x,z)) for x,_,z in top if z>zl(x)];xe=l[-1][0]
    c=[(x,s_z(x,zl(x))) for x in np.linspace(xe-.15,0,40)];h=np.array(a+b+l+c);h=np.vstack([h,(h*[-1,1])[::-1]]);h=h[np.r_[True,np.linalg.norm(np.diff(h,axis=0),axis=1)>1e-3]];L=rnd(h,.95,.6)
    L=L if area(L)>0 else L[::-1];d=res(np.vstack([L,L[:1]]),.25)[:-1]                              # even, then pulled in by gap + edge radius
    a_,b_=dS(d);t=np.roll(d,-1,0)-np.roll(d,1,0);t3=unit(a_*t[:,:1]+b_*t[:,1:]);n=N(d);c_=unit(np.cross(t3,n));q=d+step3(d,-c_*(GAP+RH));q=q if area(q)>0 else q
    # spacing: fine in the corners
    t=unit(np.roll(q,-1,0)-np.roll(q,1,0));k=np.linalg.norm(np.roll(t,-1,0)-np.roll(t,1,0),axis=1)/.5;w=np.clip(k/.16,1/2.5,1/.3)
    for _ in range(8):w=np.convolve(np.r_[w[-2:],w,w[:2]],np.ones(5)/5,'valid')
    u=np.r_[0,np.cumsum(w*np.linalg.norm(np.roll(q,-1,0)-q,axis=1))];m_=int(round(u[-1]));q=np.vstack([q,q[:1]]);return np.stack([np.interp(np.linspace(0,u[-1],m_+1)[:-1],u,q[:,i]) for i in(0,1)],1)
GAP,RH,TW=.2,.3,.25
LAMPZ=8.0
STUD=[(15.,313.5),(-15.,313.5),(41.,310.),(-41.,310.)]
EL=lid();O=Sheet()
def slot(x0,s0,x1,s1,r):return rnd([(x0,s0),(x1,s0),(x1,s1),(x0,s1)],r,n=28)
sl0,sl1=s_y(0,318.6),s_z(0,6.7)
LH=slot(-7.9,sl0,7.9,sl1,1.3)
sh=[circ((x,s_y(x,y)),.33,14) for x,y in STUD]
hin=43.;HB=[(hin,s_y(hin,y)) for y in(260.5,267.5)]
def mir(l):return np.asarray(l)*[-1,1]
P1=rnd([(6.5,-29),(6.5,1),(32,1)],2.2);P2=rnd([(10.5,-40),(39.2,-40),(39.2,-1),(38.2,-1)],2.2)
ACC=[circ((x,s_y(x,y)),1.7,20) for x,y in STUD]
WIR=circ((0.,6.5),1.3,16)
OP=[P1,mir(P1),P2,mir(P2)]+ACC+[WIR]
# plate lights at x +-13, car y 323.35: flat pressed seat in the lower flange, underside z 3.2, with an opening 4.0 x 1.7
PLX,PLY,PLZ=13.,float(flank.inv(323.35)),3.2
def lp(l,step,close=False):
    "loop with long edges divided"
    o=[]
    for a,b in zip(l,np.roll(l,-1,0)):k=max(1,int(math.ceil(np.linalg.norm(b-a)/step)));o+=[a+(b-a)*i/k for i in range(k)]
    return np.array(o+o[:1] if close else o)
OPb=[lp(np.array(cs2(l).simplify(.02).to_polygons()[0]),3.5) for l in OP[:4]]+OP[4:]
# depth of the inner panel under the skin
def depth(q):
    e=segd(q,EL);o=np.min([segd(q,l)*np.where(isin(q,l),0,1) for l in OPb],axis=0);return .6+1.8*sst((e-1.5)/2.2)-.55*(1-sst((o-.15)/1.1))*sst((e-3.2)/1.5),e
def seat(p):
    "0..1 inside the plate light's seat (4.7 x 2.4), by x and y"
    dx=np.maximum(np.abs(np.abs(p[...,0])-PLX)-2.35,0);dy=np.maximum(np.abs(p[...,1]-PLY)-1.2,0)*np.where(p[...,1]<PLY,1,2.25);return 1-sst(np.hypot(dx,dy)/1.4)
def inner(q,up=0.):
    p=inner0(q,up);w=seat(p)*(p[...,2]<7);p[...,2]+=w*(PLZ+up-p[...,2]);return p
def inner0(q,up=0.):
    d,e=depth(q);w=sst((e-.9)/4.)[:,None];return (S(q)-N(q)*(d-up)[:,None])*(1-w)+(S(q,1)-N(q,1)*(d-up)[:,None])*w
def Ninner(q,up=0.,h=.02):
    a=inner(q+[h,0],up)-inner(q-[h,0],up);b=inner(q+[0,h],up)-inner(q-[0,h],up);return -unit(np.cross(a,b))
def pl_loop(hx,hy,r,step,n=20,hr=None):
    "rounded rectangle round the plate light on the inner panel, given in car x, y"
    l=lp(rnd([(-hx,-hy),(hx,-hy),(hx,hr or hy),(-hx,hr or hy)],r,n=n),step);sg=np.linspace(s_z(PLX,10.5),s_z(PLX,-.2),400);o=[]
    for x,y in l:Y=inner0(np.c_[0*sg+PLX+x,sg])[:,1];k=len(Y)-int(np.argmax(Y[::-1]<PLY+y));o.append((PLX+x,np.interp(PLY+y,Y[k-1:k+1],sg[k-1:k+1])))
    return np.array(o)
def iso(e,step,holes=()):
    c=cs2(EL).offset(-e,JoinType.Round,2,40);l=max((np.array(q) for q in c.to_polygons()),key=lambda q:abs(area(q)));l=l if area(l)>0 else l[::-1];return res(np.vstack([l,l[:1]]),step)[:-1]
def build_lid():
    n=N(EL);a_,b_=dS(EL);t=np.roll(EL,-1,0)-np.roll(EL,1,0);c=unit(np.cross(unit(a_*t[:,:1]+b_*t[:,1:]),n));cen=S(EL)-RH*n;P=[];Q=[]
    for a in np.linspace(0,math.pi,7):v=np.cos(a)*n+np.sin(a)*c;P.append(cen+RH*v);Q.append(v)
    O.grid(P,Q,closed=True)
    xg=np.linspace(-52,52,27);ap=np.array([[x,_sf[np.linalg.norm(np.stack([SP[0][0].ev(0*_sf+abs(x),_sf),SP[0][1].ev(0*_sf+abs(x),_sf)],1)-[np.interp(abs(x),XG,CORN[:,0]),np.interp(abs(x),XG,CORN[:,1])],axis=1).argmin()]] for x in xg])
    ap=np.c_[xg,np.interp(np.abs(xg),xg[13:],np.convolve(np.pad(ap[13:,1],1,'edge'),[.25,.5,.25],'valid'))]          # the bend, a line across
    rows=[-49,-45,-41,-36,-31,-26,-21,-16,-11,-6,-1,4,8]+[12.];cr=[-3.2,-1.6,-1.1,-.75,-.4,-.05,.3,.65,1.0,1.5,2.6,4.0,5.4,6.8,8.2]
    LN=[np.c_[xg,ap[:,1]+d] for d in cr];top=[np.c_[xg,-49+(ap[:,1]-5.2+49)*(r+49)/61.] for r in rows]
    fine=[np.stack([np.interp(np.linspace(0,26,53),np.arange(27),l[:,i]) for i in(0,1)],1) for l in LN[9:]]+LN[:9];g=np.vstack(top);g2=np.vstack([l[::2] for l in top])
    v,f=cdt([EL,LH]+sh,g,fine,near=.45);O.add(S(v),N(v),f)
    B0=iso(1.0,1.5);v,f=cdt([B0,LH]+sh,g2,LN,near=.45);O.add(S(v)-TW*N(v),-N(v),f)
    for l in[LH]+sh:nn=N(l);t=np.roll(l,-1,0)-np.roll(l,1,0);a_,b_=dS(l);m_=np.cross(unit(a_*t[:,:1]+b_*t[:,1:]),nn)*-np.sign(area(l));O.grid([S(l),S(l)-TW*nn],[m_,m_],closed=True)
    # inner panel: lower face, hole edges, upper face, joined to the skin along B0
    ln=[iso(e,4.4) for e in(1.5,2.05,2.6,3.15,3.7)];ln=[np.vstack([l,l[:1]]) for l in ln]
    for l in OPb[:4]:
        for e in(.45,1.25):ln.append(lp(max((np.array(k) for k in cs2(l).offset(e,JoinType.Round,2,40).simplify(.025).to_polygons()),key=lambda k:abs(area(k))),3.5,True))
    for l in ACC+[WIR]:
        for r_ in(1.18,1.65):ln.append(np.vstack([(l-l.mean(0))*r_+l.mean(0)]*1+[((l-l.mean(0))*r_+l.mean(0))[:1]]))
    PL=[pl_loop(2.,.85,.3,.6)];PL+=[mir(PL[0])]
    # contours of the pressed seat carry the mesh there, the general lines stop outside
    out_=pl_loop(4.05,2.9,1.6,.5,24,1.88);nan=lambda q:np.where((isin(q,out_)|isin(q,mir(out_)))[:,None],np.nan,q);ln=[nan(q) for q in ln]
    for t in(-.12,.02,.3,.58,.84,1.12,1.4):q_=pl_loop(2.35+t,1.2+t,.35+max(t,0),.65,16,1.2+t/2.25);q_=np.vstack([q_,q_[:1]]);ln+=[q_,mir(q_)]
    OPc=OPb+PL
    lo_=np.array([[x_+.6*(k%2),s_] for k,s_ in enumerate(np.arange(22.7,28.,1.25)) for x_ in np.arange(7.,20.,1.3)]);g=np.vstack([g2]+LN[::2]);g=g[~((np.abs(np.abs(g[:,0])-13.3)<7)&(g[:,1]>22.4)&(g[:,1]<28.5))];g=nan(np.vstack([g,lo_,mir(lo_)]));g=g[np.isfinite(g[:,0])];v,f=cdt([EL]+OPc,g,ln,near=.3);O.add(inner(v),Ninner(v),f)
    v,f=cdt([B0]+OPc,g,ln,near=.3);O.add(inner(v,.2),-Ninner(v),f)
    for l in OPc:nn=-Ninner(l);t=inner(np.roll(l,-1,0))-inner(np.roll(l,1,0));m_=np.cross(unit(t),nn)*-np.sign(area(l));O.grid([inner(l),inner(l,.2)],[m_,m_],closed=True)
    bb=S(B0)-TW*N(B0);t=np.roll(bb,-1,0)-np.roll(bb,1,0);m_=-np.cross(unit(t),N(B0));O.grid([bb,inner(B0,.2)],[m_,m_],closed=True)
    return O.make('trunk_lid')
# ------------------------------------------------------------------ spoiler
pc=lambda *k:PchipInterpolator([a for a,_ in k],[b for _,b in k]);cu=lambda *k:CubicSpline([a for a,_ in k],[b for _,b in k],bc_type=((1,0.),(2,0.)))
yC=cu((0,326.0),(12,325.9),(24,325.4),(36,323.7),(46,320.3),(54,315.9),(60,311.6),(64,308.6))      # crest: plan and height
zC=cu((0,13.5),(16,13.15),(32,12.25),(46,10.75),(54,9.75),(64,8.4))
yF=cu((0,310.8),(30,310.2),(50,307.8),(60,304.8),(64,303.3));zLb=cu((0,6.75),(20,6.45),(36,5.75),(50,4.95),(56,5.3),(64,5.9))
XT,X0=63.0,56.0;TIP=np.array([305.0,8.1]);NT=9.95                                                     # tip, start of its rounding, roof of the lamp notch
def arc(c,r,a0,a1,n):a=np.radians(np.linspace(a0,a1,n));return [(c[0]+r*math.cos(v),c[1]+r*math.sin(v)) for v in a]
_np=[(0,NT),(1.6,NT),(3.2,NT),(4.7,NT),(6.,NT)]+arc((6.75,NT-1.4),1.4,90,0,8)+[(8.2,7.95)]+arc((9.1,7.6),.85,180,262,7)
_np+=[(x,float(zLb(x))) for x in(9.5,10.4,12,14,16.5)]+[(x,float(zLb(x))) for x in np.r_[19.2:46:3.,47.5:55.5:1.7]]
_np+=[(X0+(XT-X0)*math.sin(v),float(zLb(X0+(XT-X0)*math.sin(v)))) for v in np.linspace(0,math.pi/2,14)]
_np=np.array(_np);_up=np.r_[0,np.cumsum(np.maximum(.05,np.linalg.norm(np.diff(_np,axis=0),axis=1)))];_px=PchipInterpolator(_up,_np[:,0]);_pz=PchipInterpolator(_up,_np[:,1]);UE=_up[-1]
def round_c(P,Q,R,a,n):
    "bezier over the corner Q between P and R"
    a1=min(a,.45*np.linalg.norm(P-Q));a2=min(a,.45*np.linalg.norm(R-Q));A=Q+unit(P-Q)*a1;B=Q+unit(R-Q)*a2;t=np.linspace(0,1,n)[:,None];k=.6;return A*(1-t)**3+(A+(Q-A)*k)*3*t*(1-t)**2+(B+(Q-B)*k)*3*t*t*(1-t)+B*t**3
def arcs(p,n):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,s[-1],n),s,p[:,i]) for i in(0,1)],1)
def arcw(p,n):
    "like arcs, points gather in the bends"
    d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1);u=unit(d);k=np.r_[0,np.linalg.norm(np.diff(u,axis=0),axis=1)];s=np.r_[0,np.cumsum(l+k*7.)];v=np.linspace(0,s[-1],n);return np.stack([np.interp(v,s,p[:,i]) for i in(0,1)],1)
def base(x,zl):
    S2=lambda s:S(np.stack([0*s+x,s],-1))[:,1:];g0=sst((x-49.4)/1.5);sF=s_y(x,float(yF(x)));zb=float(zLb(x));sL=s_z(x,zb);sk=np.linspace(sF,sL,160);n=N(np.stack([0*sk+x,sk],-1))[:,1:]
    un=S2(sk)+n*(.09+g0*(.08+.55*np.linspace(0,1,160)**.7))[:,None];Fb=un[0];tn=unit(np.diff(S2(sk[[0,3]]),axis=0)[0]);Ft=S2(sk[:1])[0]+unit(n[0])*(.45+.25*sst((x-34)/22));C=np.array([float(yC(x)),float(zC(x))]);L=S2(sk[-1:])[0]+n[-1]*(.05+.62*sst((x-40)/16))+np.array([.06,0])
    d=np.linalg.norm(C-Ft);up=unit(np.array([1.,.09+.03*math.cos(x/30)]) if x<30 else np.array([1.,.09+.03*math.cos(x/30)]));t=np.linspace(0,1,40)[:,None];T=Ft*(1-t)**3+(Ft+tn*d*.36)*3*t*(1-t)**2+(C-up*d*.40)*3*t*t*(1-t)+C*t**3
    ft=np.linspace(0,1,40)[:,None];Fc=C+(L-C)*ft-np.array([.28,0])*np.sin(math.pi*ft)                 # face, slightly hollow
    if zl>zb+.03 and x<9.2:
        i=int(np.argmax(Fc[:,1]<zl));u=(Fc[i-1,1]-zl)/(Fc[i-1,1]-Fc[i,1]);Lp=Fc[i-1]+(Fc[i]-Fc[i-1])*u;Fc=np.vstack([Fc[:i],Lp]);j=np.where(un[:,1]<zl)[0];j=int(j[0]) if len(j) else len(un)-1
        q=un[j-1]+(un[j]-un[j-1])*(un[j-1,1]-zl)/(un[j-1,1]-un[j,1]);un=np.vstack([un[:j],q,q+(Lp-q)*np.linspace(0,1,12)[1:,None]])
    else:Lp=L;un=np.vstack([un[:-6],L])
    def off(p,a):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];a=min(a,.6*s[-1]);return a,s
    def trim(p,a,b):
        a,s=off(p,a);b=min(b,.6*s[-1]);q=lambda v:np.array([np.interp(v,s,p[:,i]) for i in(0,1)]);k=(s>a+1e-6)&(s<s[-1]-b-1e-6);return np.vstack([q(a),p[k],q(s[-1]-b)])
    aC,aL,aF=2.1,.4,.3;T=trim(T,aF,aC);Fc=trim(Fc,aC,aL);U_=trim(un[::-1],aL,.12)
    bl=lambda A,B,c,n,k=.6:(lambda t:A*(1-t)**3+(A+(c-A)*k)*3*t*(1-t)**2+(B+(c-B)*k)*3*t*t*(1-t)+B*t**3)(np.linspace(0,1,n)[:,None])
    return np.vstack([arcs(T,10)[:-1],bl(T[-1],Fc[0],C,8)[:-1],arcs(Fc,6)[:-1],bl(Fc[-1],U_[0],Lp,5)[:-1],arcw(U_,10)[:-1],bl(U_[-1],T[0],Fb+(Ft-Fb)*.62,6)[:-1]]),.5*(Fb+Ft)*.45+C*.3+L*.25
_c0=base(X0,0)[1];_c1=(base(X0+.1,0)[1]-base(X0-.1,0)[1])/.2*(XT-X0)
def sec(u):
    x=float(_px(abs(u)));r=(x-X0)/(XT-X0)
    if r<=0:P=base(x,float(_pz(abs(u))))[0]
    else:                                                                                         # round nose: the section shrinks to a point along a curved middle line
        r=min(r,1.);P,c=base(X0+(XT-X0)*(r-.5*r**3),0);w=max(1e-4,(1-r**3.)**.5);h=(2*r**3-3*r*r+1)*_c0+(r**3-2*r*r+r)*_c1+(3*r*r-2*r**3)*TIP+(r**3-r*r)*np.array([-4.,.6]);P=h+(P-c)*w
    return np.c_[np.full(len(P),math.copysign(x,u) if u else 0.),P]
def build_spoiler():
    O=Sheet();us=[]
    for a,b in zip(_up,_up[1:]):us+=[a]
    us=np.array(us+[UE-1e-3 if 0 else UE]);us=np.r_[-us[:0:-1],us];P=np.array([sec(u) for u in us]);h=.08;Q=[]
    for u,p in zip(us,P):
        a=sec(max(-UE,u-h));b=sec(min(UE,u+h));t=np.roll(p,-1,0)-np.roll(p,1,0);n=np.cross(t,b-a)
        if abs(u)>UE-1e-6:n=np.tile([np.sign(u),0,0],(len(p),1))
        Q.append(n)
    Q=np.array(Q);Q=unit(Q);k=len(us)//2;s=np.sign((Q[k][:,2]*(P[k][:,2]-P[k][:,2].mean())).sum());Q[1:-1]*=s;P[0]=P[0].mean(0);P[-1]=P[-1].mean(0);O.grid(P,Q,closed=True);return O.make('rear_spoiler',sharp=.9)
# ------------------------------------------------------------------ lamp, emblem, badges
def build_lamp():
    O=Sheet();yl=lambda x,z:324.92+float(0)+(yC(np.abs(x))-326.)-.02*(z-6.6);o=slot(-7.6,6.62,7.6,9.55,1.3);o=lp(np.array(cs2(o).simplify(.012).to_polygons()[0]),2.4);t=unit(np.roll(o,-1,0)-np.roll(o,1,0));c=np.c_[t[:,1],-t[:,0]]*np.sign(area(o))
    P=[];Q=[];ny=lambda q:unit(np.c_[-np.gradient(yC(np.abs(q[:,0])),q[:,0]+1e-9*np.arange(len(q)))*0,0*q[:,0]+1,0*q[:,0]+.02]);r=.35
    for a in np.linspace(0,math.pi/2,4):q=o-c*r*(1-math.sin(a));P.append(np.c_[q[:,0],yl(q[:,0],q[:,1])-r*(1-math.cos(a)),q[:,1]]);Q.append(np.c_[c[:,0]*math.sin(a),0*t[:,0]+math.cos(a),c[:,1]*math.sin(a)])
    O.grid(P[:],Q,'redlens',True);i=o-c*r;g=np.array([(x,z) for x in np.arange(-6,7,2.) for z in(8.1,)]);v,f=cdt([i],g,near=.2);O.add(np.c_[v[:,0],yl(v[:,0],v[:,1]),v[:,1]],np.c_[0*v[:,0],0*v[:,0]+1,0*v[:,0]],f,'redlens')
    c3=np.c_[c[:,0],0*c[:,0],c[:,1]];e=P[-1];b=e-[0,.65,0];O.grid([e,b],[c3,c3],'redlens',True);b2=b-c3*.12;nb=np.tile([0,-1.,0],(len(b),1));O.grid([b,b2],[nb,nb],'plastic',True)
    v,f=cdt([b2[:,[0,2]]],[]);O.add(b2[cKDTree(b2[:,[0,2]]).query(v)[1]],np.tile([0,-1.,0],(len(v),1)),f,'plastic')      # back of the lens: dark, as before
    # hollow housing with the seat for the bulb socket: hole 1.7 with two slots, wall .11 (the socket's lugs lie .13 behind its flange)
    D_=unit(np.array([0,-.956,.292]));C_=np.array([0,float(flank.inv(321.2)),7.75]);ol=b2[:,[0,2]];ol=ol if area(ol)>0 else ol[::-1];y1=float(b2[:,1].max())+.05;pr=lambda l,ya,yb:csg.place(csg.cs([(a_,-z_) for a_,z_ in l]).extrude(yb-ya),(0,ya,0),(0,1,0),(1,0,0))
    inn=max((np.array(q) for q in cs2(ol).offset(-.2,JoinType.Round,2,24).simplify(.01).to_polygons()),key=lambda q:abs(area(q)));h=pr(ol,321.6,y1)
    ho=csg.rod(C_,C_-D_*1.1,1.25,36);cav=csg.rod(C_-D_*.11,C_-D_*.68,1.06,32)+csg.rod(C_-D_*.5,C_-D_*.95,.5,20)
    g=(h+ho)-pr(inn,321.8,float(b2[:,1].min())-.1)-cav-csg.rod(C_+D_,C_-D_,.85,32)-csg.prism([(-1.03,-.26),(1.03,-.26),(1.03,.26),(-1.03,.26)],1.0,C_+D_*.5,-D_,(0,D_[2],-D_[1]))
    m_=g.to_mesh();P_=np.array(m_.vert_properties)[:,:3];T=P_[np.array(m_.tri_verts)];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(fn,axis=1,keepdims=True);un=fn/np.maximum(ar,1e-12);t_=cKDTree(T.reshape(-1,3).round(4));nn=np.zeros((len(T)*3,3))
    for i,js in enumerate(t_.query_ball_point(T.reshape(-1,3).round(4),1e-3)):
        js=np.unique(np.array(js)//3);k=un[js]@un[i//3]>.8;nn[i]=(fn[js[k]]).sum(0)
    O.add(T.reshape(-1,3),nn,np.arange(len(T)*3).reshape(-1,3),'plastic');return O.make('high_brake_lamp',tol=2e-4)
_zx=np.linspace(0,50,51);_zz=np.linspace(-1,6.5,40);_sz=RectBivariateSpline(_zx,_zz,np.array([[s_z(x,z) for z in _zz] for x in _zx]))
def onface(u,v,h,x0,z0):q=np.stack([x0-u,_sz.ev(np.abs(x0-u),z0+v)],-1);return S(q)+N(q)*np.asarray(h)[...,None]
def raised(O,c,h0,h1,bev,m_,at_,back=False):
    """solid with the outline c (CrossSection, right/up) on the lid's face, from h0 to h1 above it, top edges bevelled"""
    L0=[np.array(l) for l in c.to_polygons()];I_=[np.array(l) for l in c.offset(-bev,JoinType.Miter,2,8).simplify(.02).to_polygons()] if bev else [];Pt=[];E=[];hh=[]
    for ls,h in((L0,h1-bev),(I_,h1)):
        for l in ls:b=len(Pt);Pt+=[tuple(q) for q in l];hh+=[h]*len(l);E+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    v,_,f,ov,_,_=delaunay_2d_cdt([V(q) for q in Pt],E,[],0,1e-7);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);ce=v[f].mean(1);f=f[np.sum([isin(ce,l) for l in L0],axis=0)%2==1];h=np.array([hh[o[0]] for o in ov])
    p=onface(v[:,0],v[:,1],h,*at_);T=[p[f]]
    if back:T.append(onface(v[:,0],v[:,1],0*h+h0,*at_)[f[:,::-1]])
    for l in L0:a=onface(l[:,0],l[:,1],0*l[:,0]+h0,*at_);b=onface(l[:,0],l[:,1],0*l[:,0]+h1-bev,*at_);a2=np.roll(a,-1,0);b2=np.roll(b,-1,0);T+=[np.stack([a,a2,b2],1),np.stack([a,b2,b],1)]
    T=np.vstack(T);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);O.add(T.reshape(-1,3),np.repeat(n,3,0),np.arange(len(T)*3).reshape(-1,3),m_)
def strokes(ls,w,box,rd=.05):
    g=[]
    for l in ls:
        l=np.array(l,float)
        for a,b in zip(l,l[1:]):d=unit(b-a);n=np.array([-d[1],d[0]])*w/2;e=d*w*.30;g.append(cs2([a-e+n,a-e-n,b+e-n,b+e+n]))
    c=CS.batch_boolean(g,__import__('manifold3d').OpType.Add)^CS.square(box);return c.offset(-rd,JoinType.Round,2,16).offset(2*rd,JoinType.Round,2,16).offset(-rd,JoinType.Round,2,12).simplify(.018)
GL=dict(M=[[(.1,0),(.1,.9),(.3,.9),(.5,.28),(.7,.9),(.9,.9),(.9,0)]],A=[[(.09,0),(.36,.9),(.64,.9),(.91,0)],[(.2,.3),(.8,.3)]],Z=[[(.05,.9),(.88,.9),(.12,.1),(.95,.1)]],D=[[(.1,.1),(.1,.9),(.62,.9),(.82,.82),(.9,.62),(.9,.38),(.82,.18),(.62,.1),(.1,.1)]],
 S=[[(.95,.9),(.27,.9),(.13,.83),(.1,.7),(.15,.57),(.28,.5),(.72,.5),(.85,.43),(.9,.3),(.87,.17),(.73,.1),(.05,.1)]],P=[[(.1,0),(.1,.9),(.7,.9),(.86,.82),(.9,.65),(.86,.48),(.7,.4),(.1,.4)]],E=[[(.95,.9),(.1,.9),(.1,.1),(.95,.1)],[(.1,.5),(.85,.5)]],X=[[(.06,0),(.94,1)],[(.06,1),(.94,0)]],
 **{'-':[[(.0,.45),(1,.45)]],'5':[[(.95,.9),(.16,.9),(.12,.53),(.70,.53),(.85,.47),(.9,.33),(.86,.18),(.72,.1),(.04,.1)]]})
def badge(name,txt,wd,H,w,slant,gap,at_,h=.24,link=None):
    O=Sheet();x=0;cc=[]
    for ch,q in zip(txt,wd):cc.append(strokes([[(a*q,b*H) for a,b in l] for l in GL[ch]],w,(q,H)));b_=cc[-1].bounds();cc[-1]=cc[-1].translate((x-b_[0],0));x+=b_[2]-b_[0]+gap
    x-=gap;sh_=np.array([[1,slant,-x/2-slant*H/2],[0,1,-H/2]]);u=CS.batch_boolean(cc,__import__('manifold3d').OpType.Add).transform(sh_);bs=u.offset(max(gap*.62,.15 if link else 0)+.05,JoinType.Round,2,12).offset(-max(gap*.62,.15 if link else 0)-.02,JoinType.Round,2,12);bs=(bs+link).simplify(.01) if link else bs.simplify(.01)
    # base with the letters standing on it: one solid, the ring of the base left open where a letter stands
    base_=bs+u;L_=base_-u;lb=.07
    print(name,'base',[(len(l),round(float(area(np.array(l))),3)) for l in base_.to_polygons()]);raised(O,u,lb,h,.045,'emblem',at_);A=[np.array(l) for l in u.to_polygons()];B=[np.array(l) for l in base_.to_polygons()]
    for hh,ls,dn in((lb,A+B,False),(0.,B,True)):
        Pt=[];E=[]
        for l in ls:b=len(Pt);Pt+=[tuple(q) for q in l];E+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
        v,_,f,_,_,_=delaunay_2d_cdt([V(q) for q in Pt],E,[],0,1e-7);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);ce=v[f].mean(1);k=np.sum([isin(ce,l) for l in B],axis=0)%2==1
        if not dn:k&=np.sum([isin(ce,l) for l in A],axis=0)%2==0
        f=f[k];p=onface(v[:,0],v[:,1],0*v[:,0]+hh,*at_);q=N(np.stack([at_[0]-v[:,0],_sz.ev(np.abs(at_[0]-v[:,0]),at_[1]+v[:,1])],-1))*(-1 if dn else 1);O.add(p,q,f,'emblem')
    T=[]
    for l in B:a=onface(l[:,0],l[:,1],0*l[:,0],*at_);b=onface(l[:,0],l[:,1],0*l[:,0]+lb,*at_);a2=np.roll(a,-1,0);b2=np.roll(b,-1,0);T+=[np.stack([a,a2,b2],1),np.stack([a,b2,b],1)]
    T=np.vstack(T);O.add(T.reshape(-1,3),np.repeat(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),3,0),np.arange(len(T)*3).reshape(-1,3),'emblem');return O.make(name,sharp=.9,tol=4e-4)
def build_emblem():
    a=np.linspace(0,2*math.pi,57)[:-1];se=lambda A,B,n:np.c_[A*np.sign(np.cos(a))*np.abs(np.cos(a))**(2/n),B*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/n)]
    ring=cs2(se(2.75,2.12,2.3))-cs2(se(2.38,1.78,2.35));up=CubicSpline([0,.35,.9,1.6,2.6],[-.35,.02,.62,.92,1.02])(np.linspace(0,2.6,16));lo=CubicSpline([0,.45,1.0,1.6,2.6],[-1.35,-.78,-.02,.30,.38])(np.linspace(0,2.6,16));x=np.linspace(0,2.6,16)
    w_=cs2(np.vstack([np.c_[x,up],np.c_[x,lo][::-1]]));w_=(w_+w_.mirror((1,0)))^cs2(se(2.6,2.0,2.3));u=(ring+w_).offset(.03,JoinType.Round,2,12).offset(-.03,JoinType.Round,2,12).simplify(.004);O=Sheet();at_=(0.,3.15)
    return u,O,at_,cs2(se(2.6,1.98,2.3))
def emblem():
    "ring and wings on a thin plate in body color"
    u,O,at_,pl=build_emblem();raised(O,u,.1,.36,.09,'emblem',at_);B=[np.array(l) for l in pl.to_polygons()];A=[np.array(l) for l in u.to_polygons()];out=max(A,key=lambda l:abs(area(l)));lb=.1
    for hh,ls,dn in((lb,A,False),(0.,[out],True)):
        Pt=[];E=[]
        for l in ls:b=len(Pt);Pt+=[tuple(q) for q in l];E+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
        v,_,f,_,_,_=delaunay_2d_cdt([V(q) for q in Pt],E,[],0,1e-7);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);ce=v[f].mean(1);k=isin(ce,out)
        if not dn:k&=np.sum([isin(ce,l) for l in A],axis=0)%2==0
        f=f[k];p=onface(v[:,0],v[:,1],0*v[:,0]+hh,*at_);q=N(np.stack([-v[:,0],_sz.ev(np.abs(v[:,0]),at_[1]+v[:,1])],-1))*(-1 if dn else 1);O.add(p,q,f,'emblem' if dn else 'paint')
    a=onface(out[:,0],out[:,1],0*out[:,0],*at_);b=onface(out[:,0],out[:,1],0*out[:,0]+lb,*at_);a2=np.roll(a,-1,0);b2=np.roll(b,-1,0);T=np.vstack([np.stack([a,a2,b2],1),np.stack([a,b2,b],1)]);O.add(T.reshape(-1,3),np.repeat(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),3,0),np.arange(len(T)*3).reshape(-1,3),'emblem');return O.make('trunk_emblem',sharp=.9,tol=4e-4)
# ------------------------------------------------------------------ hinges, striker, nuts
def cg(name,g,m_='zinc'):o=csg.make(name,g,m_,bpy.context.scene.collection,MATS);OUT.append(o);print(name,'tris',len(o.data.polygons));return o
def hnut(p,d,r=.62,sr=.3,sk=.6):
    p=np.array(p,float);d=unit(np.array(d,float));q=lambda h:p+d*h;return csg.union([csg.rod(q(-.03),q(.13),r*1.36,14),csg.rod(q(.1),q(.72),r,6),csg.rod(q(.7),q(.78),r,6,r*.84),csg.rod(q(-sk),q(1.2),sr,8),csg.rod(q(1.19),q(1.28),sr,8,sr*.7)])
def twin(o):t=bpy.data.objects.new(o.name+'_r',o.data);t.scale=(-1,1,1);bpy.context.scene.collection.objects.link(t);OUT.append(t)
def hardware():
    q=np.array(HB);p=inner(q);nd=-unit(Ninner(q[:1]*.5+q[1:]*.5)[0]);nd=nd if nd[2]<0 else -nd;al=unit((p[1]-p[0])-nd*((p[1]-p[0])@nd));mid=p.mean(0);gx=np.array([(hin+a,b) for a in(-1.5,-.8,0,.8,1.5) for b in np.linspace(q[0][1]-1.8,q[1][1]+1.8,9)]);off=((inner(gx)-mid)@nd).max();mid=mid+nd*(off-.03);p=p+nd*((mid-p)@nd)[:,None];print('hinge plate pushed out',off.round(2));ty=.35
    pl=csg.prism(rnd([(-5.4,-1.7),(5.4,-1.7),(5.4,1.7),(-5.4,1.7)],.9,n=16),ty,mid+nd*.04,nd,al);zt=mid[2]
    # the lid is slightly curved: the plate's upper face follows it, so it lies on the lid all over
    sd=np.cross(nd,al);G=inner(gx)-mid;quad=lambda u,v:np.stack([u*0+1,u,v,u*u,u*v,v*v],-1);co=np.linalg.lstsq(quad(G@al,G@sd),G@nd,rcond=None)[0]
    def follow(P):P=np.asarray(P,float);d=P-mid;g=quad(d@al,d@sd)@co-.01-.04;return P+nd*(g*np.clip(1-(d@nd-.04)/ty,0,1))[:,None]
    pl=pl.refine_to_length(1.).warp_batch(follow)
    path=[(270.0,p[1][2]-.35),(263.5,zt-1.0),(258.5,zt-2.3),(254.5,zt-4.6),(251,3.9),(247.6,3.1)];sp=csg.spline([(0,)+a for a in path],4)[:,1:];w=np.interp(np.linspace(0,1,len(sp)),[0,.3,.7,1],[.55,1.0,1.15,1.15]);tt=unit(np.gradient(sp,axis=0));nn=np.c_[-tt[:,1],tt[:,0]];o_=np.vstack([sp+nn*w[:,None],[sp[-1]+1.15*np.array([-math.sin(v),-math.cos(v)]) for v in np.linspace(.1,math.pi-.1,7)] if 0 else np.empty((0,2)),(sp-nn*w[:,None])[::-1]])
    ax=41.45;pr=lambda out,x0,h:csg.place(csg.cs(out).extrude(h),(x0,0,0),(1,0,0),(0,1,0))
    arm=pr(rnd(o_,.5,.3,n=16),ax,.45)-csg.union([csg.X(ax-1,ax+1,248.8+0,60,.1)]);zp=1.1
    arm=csg.cut(arm,[csg.place(csg.cs([(-20,-20),(20,-20),(20,20),(-20,20)]).extrude(8),mid+nd*.04,-nd,al)])    # nothing above the plate
    base_=csg.place(csg.cs(rnd([(243.2,-46.2),(252.6,-46.2),(252.6,-42.1),(243.2,-42.1)],.8,n=16)).extrude(.35),(0,0,zp),(0,0,1),(0,1,0))
    ear=pr(rnd([(245.2,zp),(250.0,zp),(249.0,4.3),(246.2,4.3)],.7,n=16)+0 if 0 else rnd([(244.6,zp+.02),(250.6,zp+.02),(249.0,4.4),(246.2,4.4)],.6,n=16),ax+.45,.4)
    ear=ear+csg.X(ax+.45,ax+.85,247.6,1.3,.01) if 0 else ear;heel=csg.prism([(0,0),(0,0),(0,0)],1,(0,0,0),(0,0,1),(1,0,0)) if 0 else csg.place(csg.cs([(245.3,-42.4),(250.0,-42.4),(250.0,-41.9),(245.3,-41.9)]).extrude(.8),(0,0,zp),(0,0,1),(0,1,0))
    pin=csg.union([csg.X(ax-.3,ax+1.15,247.6,3.1,.42,20),csg.X(ax-.42,ax,247.6,3.1,.72,20),csg.X(ax+.84,ax+1.2,247.6,3.1,.66,20)])
    h=csg.cut(csg.union([pl,arm,base_,ear,heel,pin]),[csg.rod(a-nd,a+nd,.38,14) for a in p]+[csg.rod((44.3,y,zp-1),(44.3,y,zp+1),.38,14) for y in(245.2,250.7)]);o=cg('trunk_hinges',h,'paint');twin(o)
    seats=[a+nd*(ty+.04) for a in p];N_=[]
    for a in seats:N_+=[hnut(a,nd)]
    bn=[np.array([44.3,y,zp+.35]) for y in(245.2,250.7)]
    for a in bn:N_+=[hnut(a,(0,0,1))]
    o=cg('trunk_hinge_nuts',csg.union(N_));twin(o)
    joint('trunk_hinge.lid.d','trunk_hinges','trunk_lid','face',mid+nd*co[0],-nd,3.4,'manual 683481575 (principle)',['trunk_hinge_nuts']);joint('trunk_hinge.body.d','body','trunk_hinges','face',(44.3,248,zp),(0,0,1),4,'estimate',['trunk_hinge_nuts'])
    for i,a in enumerate(seats):joint('trunk_hinge_nuts.lid%d.d'%(i+1),'trunk_lid','trunk_hinge_nuts','thread',a-nd*(ty+.04),nd,.6,'manual 683481575 (principle)','itself');joint('trunk_hinge_nuts.lid%d.seat.d'%(i+1),'trunk_hinges','trunk_hinge_nuts','rest',a,nd,1.6,'manual 683481575 (principle)','rests')
    for i,a in enumerate(bn):joint('trunk_hinge_nuts.body%d.d'%(i+1),'body','trunk_hinge_nuts','thread',a-[0,0,.35],(0,0,1),.6,'estimate','itself');joint('trunk_hinge_nuts.body%d.seat.d'%(i+1),'trunk_hinges','trunk_hinge_nuts','rest',a,(0,0,1),1.6,'estimate','rests')
    # striker: plate on the inner panel, wire loop reaching down to the latch
    q=np.array([[0.,s_z(0,4.4)]]);c=inner(q)[0];n=-Ninner(q)[0] if 0 else Ninner(q)[0];print('striker seat',c.round(2),n.round(2));up=unit(np.array([0,0,1.])-n*n[2]);X_=np.array([1.,0,0])
    pl=csg.prism(rnd([(-1.35,-3.4),(1.35,-3.4),(1.35,3.4),(-1.35,3.4)],.7,n=16),.3,c+n*.02,n,up);y0=(c+n*.6-up*.6);yl=y0[1]
    loop=csg.pipe([y0+X_*1.35+up*.3,y0+X_*1.35-up*.5,(1.35,yl-3.0,1.7),(1.35,yl-3.8,.2),(1.35,yl-3.8,-1.4),(1.0,yl-3.8,-2.2),(0,yl-3.8,-2.45),(-1.0,yl-3.8,-2.2),(-1.35,yl-3.8,-1.4),(-1.35,yl-3.8,.2),(-1.35,yl-3.0,1.7),y0-X_*1.35-up*.5,y0-X_*1.35+up*.3],.36,9,2)
    B_=[c+X_*s*2.6+n*.32 for s in(1,-1)];cg('trunk_striker',csg.cut(csg.union([pl,loop]),[csg.rod(b-n*.5,b+n*.5,.36,14) for b in B_]),'zinc')
    cg('trunk_striker_bolts',csg.union([g for b in B_ for g in(csg.rod(b-n*.03,b+n*.12,.75,16),csg.rod(b+n*.1,b+n*.55,.55,6),csg.rod(b-n*.75,b+n*.05,.3,10))]))
    joint('trunk_striker.lid','trunk_lid','trunk_striker','face',c,n,3,'estimate',['trunk_striker_bolts'])
    for i,b in enumerate(B_):joint('trunk_striker_bolts.%d'%(i+1),'trunk_lid','trunk_striker_bolts','thread',b-n*.32,n,.6,'estimate','itself');joint('trunk_striker_bolts.%d.seat'%(i+1),'trunk_striker','trunk_striker_bolts','rest',b,n,1.45,'estimate','rests')
    sn=[]
    for i,(x,y) in enumerate(STUD):
        q=np.array([x,s_y(x,y)]);a,n=S(q),N(q);b=a-n*(TW+.02);sn+=[hnut(b,-n,.6,.28,.55)];joint('spoiler_nuts.%d'%(i+1),'rear_spoiler','spoiler_nuts','thread',a+n*.05,-n,.56,'estimate','itself');joint('spoiler_nuts.%d.seat'%(i+1),'trunk_lid','spoiler_nuts','rest',b,-n,1.6,'estimate','rests')
        joint('rear_spoiler.lid%d'%(i+1),'trunk_lid','rear_spoiler','face',a,n,4,'estimate',['spoiler_nuts'])
    cg('spoiler_nuts',csg.union(sn))
    f=lambda x,z:onface(np.array([0.]),np.array([0.]),np.array([0.]),x,z)[0];nf=lambda x,z:N(np.array([x,s_z(x,z)]))
    joint('high_brake_lamp.lid','trunk_lid','high_brake_lamp','plug',f(0.,6.7),nf(0,6.7),15,'photo p7','itself')
    for k,x,z,w in(('trunk_emblem',0.,3.15,5.4),('badge_mx5',33.8,2.45,13),('badge_mazdaspeed',-32.4,2.4,16)):joint(k+'.lid','trunk_lid',k,'face',f(x,z),nf(x,z),w,'photo p7','itself')
def main():
    build_lid();build_spoiler();build_lamp();emblem();badge('badge_mx5','MX-5',(4.3,4.0,1.25,3.3),1.65,.42,.28,.12,(33.8,2.45),link=cs2([(.2,-.2),(3.7,-.2),(3.7,.06),(.2,.06)]));badge('badge_mazdaspeed','MAZDASPEED',(1.85,1.6,1.5,1.5,1.6,1.5,1.45,1.35,1.35,1.5),1.8,.36,.16,.14,(-32.4,2.4));hardware()
    bpy.context.view_layer.update();tot=0
    for o in OUT:v=np.array([o.matrix_world@x.co for x in o.data.vertices]);k=len(o.data.loop_triangles) or sum(len(q.vertices)-2 for q in o.data.polygons);tot+=k;print('%-20s %6d'%(o.name,k),v.min(0).round(1).tolist(),v.max(0).round(1).tolist())
    print('TOTAL',tot);bpy.data.libraries.write('/tmp/w/s2/trunk.blend',set(OUT),fake_user=True);json.dump(JO,open('/tmp/w/s2/trunk.json','w'),indent=1)
if __name__=='__main__':main()
