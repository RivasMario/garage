"""Floor covering, floor mats and rear end mat with their fasteners. The metal under them is described by one distance function metal(p);
every cloth part is a sheet lying on it, cut out by outline fields, so all of them follow the same floor."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cab import *
import contourpy
from matplotlib.path import Path
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.interpolate import PchipInterpolator as PI
from mathutils.geometry import delaunay_2d_cdt
import carpet_tex
carpet_tex.make(C+'/tex/')
Z0=FLOOR
# ---------- materials
def tmat(n,tex,nrm,uvs,rough=1.0,ns=1.0):
    m=mat(n,(40,40,42),rough,0,uvs=uvs,tex=C+'/tex/'+tex+'.png');nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=.12
    t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(C+'/tex/'+nrm+'.png',check_existing=True);t.image.colorspace_settings.name='Non-Color'
    q=nt.nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=ns;nt.links.new(t.outputs[0],q.inputs['Color']);nt.links.new(q.outputs[0],b.inputs['Normal'])
tmat('carpetpile','carpet_pile_c','carpet_pile_n',1/9);tmat('matpile','carpet_mat_c','carpet_mat_n',1/7);tmat('binding','carpet_bind_c','carpet_bind_n',1/1.2,.8)
tmat('msred','carpet_red_c','carpet_red_n',1/2.4,.7);mat('carpetback',(52,51,49),1,0);mat('matback',(20,20,21),.75,0);mat('clipblk',(26,26,27),.42,0)
# ---------- the metal: distance field over the real sheets (rear_floor, sills, bulkhead, quarters, front body, front pillars)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rmin(a,b,r):return np.maximum(r,np.minimum(a,b))-np.hypot(np.maximum(r-a,0),np.maximum(r-b,0))      # union of solids, round inner corner
def rmax(a,b,r):return np.minimum(-r,np.maximum(a,b))+np.hypot(np.maximum(r+a,0),np.maximum(r+b,0))     # intersection, round outer corner
f3=V(A['trim.carpet']['at']);hb=at('trim.hbrake');RM=at('trim.rear_mat');SF=at('seat.slide.floor.fi')
W_=os.path.dirname(C);SRC=[(W_+'/rf.blend',('rear_floor','sill_left','sill_right','rear_bulkhead','rear_quarter_inner_left','rear_quarter_inner_right')),(MS+'/work/solids.blend',('body','front_pillar_left','front_pillar_right'))]
SH_Z=hb.z;SILL=P['sill_top_z'];XT=25.2;XSI=62.4;TOE=(54.0,-34.5);BEAMS=[(116.6,121.6),(160.4,165.6)];ZB=SF.z
RB=1.2;HG=.35;O_=np.array([-71.4,49.,-57.4]);NG=(409,441,150)      # radius the cloth bends round in inner corners; grid
def tris(f,names):
    with bpy.data.libraries.load(f) as(a_,b_):b_.objects=[n for n in a_.objects if n in names]
    r=[]
    for o in b_.objects:
        me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_basis);v=v@M[:3,:3].T+M[:3,3]
        t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);r.append((o.name,v,t.reshape(-1,3)));bpy.data.objects.remove(o)
    return r
def points(v,t,h):
    """points all over the triangles, h apart"""
    a_=v[t];lo,hi=O_-1,O_+HG*np.array(NG)+1;a_=a_[((a_.max(1)>lo)&(a_.min(1)<hi)).all(1)];L=np.max([np.linalg.norm(a_[:,i]-a_[:,i-1],axis=1) for i in range(3)],0);n=np.maximum(1,np.ceil(L/h)).astype(int);out=[v]
    for k in np.unique(n):
        i,j=np.meshgrid(np.arange(k+1),np.arange(k+1),indexing='ij');m=i+j<=k;w=np.stack([i[m],j[m],k-i[m]-j[m]],1)/k;q=np.einsum('wk,tkc->twc',w,a_[n==k]).reshape(-1,3);out.append(q)
    q=np.vstack(out);q=q[((q>lo)&(q<hi)).all(1)];_,i=np.unique(np.round(q/(h*.6)).astype(int),axis=0,return_index=True);return q[i]
def field():
    from scipy.spatial import cKDTree
    from scipy.ndimage import distance_transform_edt,label
    pts=np.vstack([points(v,t,.2) for f,n in SRC for _,v,t in tris(f,n)])
    def plate(x0,x1,y0,y1,z0,z1):
        g=[np.arange(a_,b_+.1,.2) if b_>a_ else np.array([a_]) for a_,b_ in((x0,x1),(y0,y1),(z0,z1))];return np.stack(np.meshgrid(*g),-1).reshape(-1,3)
    pts=np.vstack([pts,plate(-71,71,RM.y,RM.y,-34,-5),plate(-71,71,TOE[0]-.05,TOE[0]-.05,-34,-5),plate(69.3,69.3,54,78,-46,-20),plate(-69.3,-69.3,54,78,-46,-20),plate(-5,5,118,130,-38.2,-38.2),plate(15,21,162,166.5,hb.z-.03,hb.z-.03)])      # flat rear wall, holes in the toe board, shifter and cable holes closed
    for x0,x1 in((25.6,62.2),(-62.2,-12.5)):                                    # the welded lip stands up 1.2 at y 80: the felt under the pile makes a low ridge of it
        t_=np.arange(-2.6,2.61,.15);h_=1.3*(1-st(.35,2.6,abs(t_)));g=np.arange(x0,x1,.2);pts=np.vstack([pts]+[np.stack([g,np.full(len(g),80.13+a_),np.full(len(g),-54.78+b_)],1) for a_,b_ in zip(t_,h_)])
    k=np.round((pts-O_)/HG).astype(int);k=k[((k>=0)&(k<np.array(NG))).all(1)];m=np.ones(NG,bool);m[tuple(k.T)]=False;D=distance_transform_edt(m).astype(np.float32)*HG
    t=cKDTree(pts);i=np.argwhere((D<RB+1.)&(D>RB-.8));q=O_+i*HG;D[tuple(i.T)]=t.query(q,workers=4)[0]
    lb,_=label(D>=RB);c=lb[tuple(np.round((np.array([0,140,-20])-O_)/HG).astype(int))];on=lb==c
    # points of the surface at the distance RB; the metal closed by a ball of that radius lies RB under it
    sp=[]
    for ax_ in range(3):
        A_=np.moveaxis(D,ax_,0);B_=np.moveaxis(on,ax_,0);e=np.argwhere(B_[1:]!=B_[:-1]);d0=A_[tuple(e.T)];e1=e+[1,0,0];d1=A_[tuple(e1.T)];w=np.clip((RB-d0)/np.where(abs(d1-d0)<1e-6,1,d1-d0),0,1);g=e.astype(float);g[:,0]+=w;sp.append(O_+np.moveaxis(g,0,0)[:,[[0,1,2],[1,0,2],[1,2,0]][ax_]]*HG)
    sp=np.vstack(sp);g=sp-t.data[t.query(sp,workers=4)[1]];sp+=g*(RB/np.linalg.norm(g,axis=1,keepdims=True)-1)
    E=np.where(on,RB,0).astype(np.float32);far=distance_transform_edt(~on).astype(np.float32)*HG;ot=cKDTree(sp);i=np.argwhere(~on&(far<RB+2.5));E=np.where(on,D,RB-far);E[tuple(i.T)]=RB-ot.query(O_+i*HG,workers=4)[0]
    return gaussian_filter(E.astype(np.float32),.6),pts
fkey=str([(f,os.path.getmtime(f)) for f,_ in SRC])+s_ if (s_:=open(__file__).read().split('RB=1.2')[1].split('fkey=')[0]) else ''
try:
    q=np.load('/tmp/carpet_field.npz');assert str(q['key'])==fkey;FD,MP=q['E'],q['pts']
except Exception:
    FD,MP=field();np.savez('/tmp/carpet_field.npz',E=FD,pts=MP,key=fkey)
from scipy.ndimage import spline_filter
def soft(f):return [g.astype(np.float32) for g in np.gradient(f,HG)]
FC=spline_filter(FD,3,output=np.float32);GF=soft(gaussian_filter(FD,.5));GS=soft(gaussian_filter(FD,3.))
ix_=lambda p:((p-O_)/HG).T
def metal(p):return map_coordinates(FC,ix_(p),order=3,mode='nearest',prefilter=False)
def metal1(p):return map_coordinates(FD,ix_(p),order=1,mode='nearest')
def g_(G_,p):return np.stack([map_coordinates(g,ix_(p),order=1,mode='nearest') for g in G_],1)
def unit(g):return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def grad(p):return unit(g_(GF,p))           # square to the sheet
def grads(p):return unit(g_(GS,p))          # the same, softened over about 1 cm: for the upper side of the cloth
def bank(p):
    """beside the door opening the net turns up outside the cloth, so that it ends in good order"""
    ax=np.abs(p[:,0]);y,z=p[:,1],p[:,2];return np.maximum(((z-SILL)*5-(ax-66.8)*3)/5.83,65.8-ax)+9*(1-st(78,86,y))+9*st(180,186,y)
def dwall(p):return RM.y-p[:,1]
def beam(y):return sum(st(a-1.5,a,y)*(1-st(b,b+1.5,y)) for a,b in BEAMS)
def proj(p,it=1,m=metal):
    for _ in range(it):
        d=np.minimum(m(p),b_) if (b_:=bank(p)) is not None else 0;g=g_(GF,p);k=b_<m(p)-1e-9;g[k]=np.stack([-np.sign(p[k,0])*.515,0*p[k,0],0*p[k,0]+.857],1)
        p=p-g*np.clip(d/np.maximum((g*g).sum(1),.25),-1.5,1.5)[:,None]
    return p
# ---------- one regular net over the whole floor, about 1 cm per step
def arc(q,step):
    q=np.array(q,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=int(L[-1]/step);s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,q[:,k]) for k in range(q.shape[1])],1)
def net():
    h=[(0,-38),(9.6,-38.5),(14.2,SH_Z),(XT,SH_Z),(XT,Z0),(XSI,Z0),(XSI,SILL),(69.3,SILL),(69.3,-24)]
    U_=arc([(-a,b) for a,b in h[:0:-1]]+h,1.0)
    v=[(TOE[0],-18),TOE,(66,Z0)]
    for a,b in BEAMS:v+=[(a-1.6,Z0),(a,ZB),(b,ZB),(b+(1.4 if a>150 else 1.6),Z0)]
    V_=arc(v+[(184,-36.6),(190,f3.z),(RM.y,f3.z),(RM.y,-8)],1.0)
    nu,nv=len(U_),len(V_);X=np.repeat(U_[:,None,0],nv,1);Yy=np.repeat(V_[None,:,0],nu,0);Z=np.maximum(np.repeat(U_[:,None,1],nv,1),np.repeat(V_[None,:,1],nu,0))
    G=np.stack([X,Yy,Z],2);r=lambda G,k=1:proj(G.reshape(-1,3),k,metal1).reshape(G.shape)
    G=r(G,12)
    for i in range(1300):
        H_=G.copy()
        H_[1:-1,1:-1]=(G[:-2,1:-1]+G[2:,1:-1]+G[1:-1,:-2]+G[1:-1,2:])/4
        for a in(0,-1):
            H_[a,1:-1]=(G[a,:-2]+G[a,2:])/2;H_[1:-1,a]=(G[:-2,a]+G[2:,a])/2
        for a,x in((0,-69.3),(-1,69.3)):
            H_[a,:,2]=G[a,:,2] if i<0 else H_[a,:,2]
        H_[:,0,2]=-18;H_[:,-1,2]=-8
        G=G+.9*(H_-G);G=r(G,1 if i<1270 else 3)
    return G
cf='/tmp/carpet_net.npz';key=fkey+open(__file__).read().split('# ---------- one regular net')[1].split('cf=')[0]+str((TOE,BEAMS))
try:
    q=np.load(cf);assert str(q['key'])==key;G=q['G']
except Exception:
    G=net();np.savez(cf,G=G,key=key)
G=G.astype(float);NU,NV=G.shape[:2];print('net',NU,NV)
def P_(uv):
    c=np.asarray(uv).T;return proj(np.stack([map_coordinates(G[:,:,k],c,order=3,mode='nearest') for k in range(3)],1),2)
S=4;gu,gv=np.meshgrid(np.arange((NU-1)*S+1)/S,np.arange((NV-1)*S+1)/S,indexing='ij');FP=P_(np.stack([gu.ravel(),gv.ravel()],1))
FN=grad(FP).reshape(gu.shape+(3,));CV=np.zeros(gu.shape)
for a in(0,1):
    dn=np.linalg.norm(np.roll(FN,-S,a)-np.roll(FN,S,a),axis=2);CV=np.maximum(CV,dn)
CV=gaussian_filter(CV,2)
# ---------- noise
_r=np.random.RandomState(4);_w=[(_r.normal(size=3)/_r.uniform(4,11),_r.uniform(0,6.3)) for _ in range(16)]
def wav(p):return sum(np.sin(p@k+f) for k,f in _w)/8
# ---------- cutting and building a sheet
def rbox(a,b,hx,hy,r):q=np.stack([np.abs(a)-hx+r,np.abs(b)-hy+r],-1);return np.hypot(*np.maximum(q,0).T)+np.minimum(q.max(-1),0)-r
def smin(fs,k=.0):
    f=fs[0]
    for g in fs[1:]:f=np.minimum(f,g) if not k else -rmax(-f,-g,k)
    return f
def loops(F):
    F=F.reshape(gu.shape).copy();F[0]=F[-1]=np.minimum(F[0],-.01);F[:,0]=np.minimum(F[:,0],-.01);F[:,-1]=np.minimum(F[:,-1],-.01)
    F=gaussian_filter(F,.6);out=[]
    for l in contourpy.contour_generator(gv[0],gu[:,0],F).lines(0):
        l=l[:,::-1]
        if np.linalg.norm(l[0]-l[-1])>1e-6 or len(l)<8:continue
        s=.5*np.sum(l[:-1,0]*l[1:,1]-l[1:,0]*l[:-1,1])
        if abs(s)>.15:out.append(l)
    return out
def thin(l,lo,hi,turn):
    """closed line -> points, closer together in the bends"""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];n=max(16,int(d[-1]/.12));s=np.arange(n)*d[-1]/n;q=np.stack([np.interp(s,d,l[:,k]) for k in(0,1)],1)
    for _ in range(3 if d[-1]>8 else 1):q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
    t=np.roll(q,-1,0)-np.roll(q,1,0);a=np.arctan2(t[:,1],t[:,0]);da=np.abs((np.roll(a,-1)-a+np.pi)%(2*np.pi)-np.pi);h=d[-1]/n
    w=h/hi+da/turn;w=np.maximum(w,h/hi);w=np.minimum(w,h/lo);c=np.r_[0,np.cumsum(w)];m=max(6,int(round(c[-1])));k=np.interp(np.arange(m)*c[-1]/m,c,np.arange(n+1))
    q2=np.vstack([q,q[:1]]);return np.stack([np.interp(k,np.arange(n+1),q2[:,j]) for j in(0,1)],1)
def cdt(rings,pts,test):
    vs=[];es=[]
    for r in rings:
        b=len(vs);vs+=list(map(tuple,r));es+=[(b+i,b+(i+1)%len(r)) for i in range(len(r))]
    vs+=list(map(tuple,pts));V2=__import__('mathutils').Vector
    ov,_,of,oi,_,_=delaunay_2d_cdt([V2(v) for v in vs],es,[],0,1e-6)
    ov=np.array([tuple(v) for v in ov]);cr2=lambda a,b:a[0]*b[1]-a[1]*b[0];of=[f for f in of];c=np.array([ov[list(f)].mean(0) for f in of]);k=inside(c,test);return ov,[tuple(f) if cr2(ov[f[1]]-ov[f[0]],ov[f[2]]-ov[f[0]])>0 else tuple(f)[::-1] for f,q in zip(of,k) if q],oi
def inside(c,ls):
    k=np.zeros(len(c),bool)
    for l in ls:k^=Path(np.vstack([l,l[:1]])).contains_points(c)
    return k
def inset(l,h,ls):
    t=np.roll(l,-1,0)-np.roll(l,1,0);n=np.stack([-t[:,1],t[:,0]],1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    a=inside(l+n*.05,ls);n=n if a.mean()>.5 else -n;return l+n*h
def near(p,l):
    from scipy.spatial import cKDTree
    q=np.vstack([np.vstack([a+(np.roll(a,-1,0)-a)*t for t in np.arange(0,1,.25)]) for a in l]);return cKDTree(q).query(p)[0]
def through(pts_,X,f,n,pull=0,rounds=14,name=''):
    """X, triangles f, outward normals n: vertices pushed out until no point of pts_ comes through"""
    from mathutils.bvhtree import BVHTree
    X=X.copy();tot=np.zeros(len(X));q=pts_
    for k in range(rounds):
        T=BVHTree.FromPolygons(X.tolist(),f.tolist());push=np.zeros(len(X));hit=[]
        for p in q:
            r=T.find_nearest(p,.9)
            if r[0] is None:continue
            t_=f[r[2]];m=n[t_].sum(0);m/=np.linalg.norm(m);a_=r[1]*(1 if r[1].dot(m)>0 else -1);d=(V(p)-r[0]).dot(a_)
            if d>.015 and d>.7*r[3]:                                # shared out by how near each corner is
                hit.append(p);A3=X[t_];w=np.linalg.lstsq(np.vstack([A3.T,[1,1,1]]),np.r_[np.array(r[0]),1],rcond=None)[0];w=np.clip(w,0,1);np.maximum.at(push,t_,(d+.01)*w/max((w*w).sum(),.3))
        print('  press',name,k,'points',len(q),'through',len(hit),'deepest',round(float(push.max()),3))
        if not hit or k==rounds-1:break
        X+=n*push[:,None];tot+=push;q=pts_ if k in(0,rounds-2) or len(hit)<60 and k<rounds-4 and k%4==3 else np.array(hit)
    return X,tot
def press(bot,bf):
    """last fit of an underside: wherever the metal still comes through its triangles, the cloth is pushed off by that much"""
    from scipy.spatial import cKDTree
    q=MP[cKDTree(bot).query(MP,distance_upper_bound=3.)[0]<3];q=q[np.abs(metal(q))<.35];return through(q,bot,np.array(bf),grad(bot),name='metal')[0]
def sheet(n,F,lift,thick,m,mb,hid=None,bf_=1.7,fine=1.15,coarse=2.6,cvt=.12,rim=((0,.52),(.13,.82),(.42,1)),lo=.35,hi=1.7,turn=.45,k=1/9,back=3.4,ub=None,fit=False,plane=None,ease=0,dense=None):
    """F: field over the net, > 0 inside. lift(p,e): height of the underside over the metal, thick(p,e): thickness; e = distance from the cut edge"""
    L=[thin(l,lo,hi,turn) for l in loops(F)];rings=[]
    for a,_ in rim:rings.append([inset(l,a,L) if a else l for l in L])
    def grid(st_,off=0):
        h=st_*.866;a=np.arange(0,NU,h);p=[(x,y+(i%2)*st_/2) for i,x in enumerate(a) for y in np.arange(0,NV,st_)];return np.array(p)
    def dens(p,un):                 # places with small shapes: [(where(X), step above, step below)]
        for wh,h0,h1 in dense or []:
            h=h1 if un else h0
            if h:g=grid(h);g=g[wh(P_(g))];p=np.vstack([p[~wh(P_(p))],g])
        return p
    cv=lambda p:map_coordinates(CV,p.T*S,order=1,mode='nearest')
    a=grid(fine);b=grid(coarse);ha=lambda q:np.array([hid(X_) for X_ in [P_(q)]])[0] if hid else np.zeros(len(q),bool);a=a[(cv(a)>cvt)&~ha(a)];b=b[(cv(b)<=cvt)|ha(b)];from scipy.spatial import cKDTree
    b=b[cKDTree(a).query(b)[0]>fine*.8] if len(a) else b;p=np.vstack([a,b]);p=dens(p,0);p=p[inside(p,L)];p=p[near(p,L)>rim[-1][0]+fine*.45]
    allr=[r for rs in rings for r in rs];ov,tf,oi=cdt(allr,p,L)
    # height factor of every vertex of the top
    lab=np.concatenate([np.full(len(r),h) for (_,h),rs in zip(rim,rings) for r in rs]+[np.ones(len(p))]);hf=np.array([lab[i[0]] if len(i) else 1 for i in oi])
    X=P_(ov);N=grads(X)
    if plane is not None:X[:,1]=plane;N=np.tile([0,-1.,0],(len(X),1))
    e=near(ov,L);T=thick(X,e);B=lift(X,e);top=X+N*(B+T*hf)[:,None]
    # underside: coarser net, same outline
    q=grid(back);a=grid(ub or fine*bf_);cb=.2 if ub else cvt*1.5;a=a[cv(a)>cb];q=dens(np.vstack([a,q[cv(q)<=cb]]),1);q=q[inside(q,L)];q=q[near(q,L)>back*.4];bv,bf,_=cdt(L,q,L);Xb=P_(bv);Nb=grad(Xb)
    if plane is not None:Xb[:,1]=plane;Nb=np.tile([0,-1.,0],(len(Xb),1))
    bot=Xb+Nb*lift(Xb,near(bv,L))[:,None]
    if fit and not os.environ.get('NOFIT'):
        bot=press(bot,bf)
    if ease:                      # the pile evens out: free points move toward the middle of their neighbours
        f_=np.array(tf);E_=np.unique(np.sort(np.vstack([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]),axis=1),axis=0);dg=np.bincount(E_.ravel(),minlength=len(top)).astype(float);t0=top.copy();free=(st(.5,2.2,e)*(1-dimple(X,CJ,2.8) if n=='trim_carpet' else 1))[:,None]
        for _ in range(ease):
            m_=np.zeros_like(top);np.add.at(m_,E_[:,0],top[E_[:,1]]);np.add.at(m_,E_[:,1],top[E_[:,0]]);mv=top+.5*free*(m_/np.maximum(dg,1)[:,None]-top)-t0;h_=(mv*N).sum(1,keepdims=True);top=t0+mv+N*(np.clip(h_,-.2,.3)-h_)
    if fit:                       # and the pile keeps its body over whatever the underside does
        nb=grads(Xb);b_=np.array(bf);c_=np.vstack([bv]+[(bv[b_[:,i]]+bv[b_[:,i-1]])/2 for i in range(3)]);q=np.vstack([bot]+[(bot[b_[:,i]]+bot[b_[:,i-1]])/2 for i in range(3)]);m_=np.vstack([nb]+[unit(nb[b_[:,i]]+nb[b_[:,i-1]]) for i in range(3)])
        ok=near(c_,L)>.6;top=through((q+m_*.27)[ok],top,np.array(tf),N,name='pile')[0]
    vs=[tuple(v) for v in top];uv=[tuple(c) for c in ov*k];fs=list(tf);fm=[0]*len(fs)
    b0=len(vs);vs+=[tuple(v) for v in bot];uv+=[tuple(c) for c in bv*k];fs+=[tuple(b0+i for i in f[::-1]) for f in bf];fm+=[1]*len(bf)
    # wall: top outline -> underside outline (both nets hold the outline points)
    from collections import Counter
    def rimedges(f_):
        c=Counter((f[i],f[(i+1)%3]) for f in f_ for i in range(3));return [x for x in c if (x[1],x[0]) not in c]
    kt=cKDTree(bv)
    for i,j in rimedges(tf):
        di,ii=kt.query(ov[i]);dj,jj=kt.query(ov[j])
        if max(di,dj)>1e-3:print('   open rim',ov[i],ov[j],di,dj,P_(ov[i][None])[0].round(2));continue
        fs.append((j,i,b0+ii,b0+jj));fm.append(0)
    flip=np.dot(np.cross(top[tf[0][1]]-top[tf[0][0]],top[tf[0][2]]-top[tf[0][0]]),N[tf[0][0]])<0
    if flip:fs=[f[::-1] for f in fs]
    o=obj(n,vs,fs,m,uv=uv);o.data.materials.append(MATS[mb]);o.data.polygons.foreach_set('material_index',fm)
    me=o.data;me.validate();me.update()
    # sharp only at the lower rim
    nt_=len(tf)+len(bf);from mathutils import Vector
    ed={tuple(sorted(e_.vertices)):e_.index for e_ in me.edges};sh=[False]*len(me.edges)
    for i,j in rimedges(bf):sh[ed[tuple(sorted((b0+i,b0+j)))]]=True
    at_=me.attributes.new('sharp_edge','BOOLEAN','EDGE') if 'sharp_edge' not in me.attributes else me.attributes['sharp_edge'];at_.data.foreach_set('value',sh)
    o['loops']=len(L);print(n,'top',len(tf),'under',len(bf),'rim',sum(map(len,L)));return o,L
def cord(n,pts,r,m,seg=8,step=.28,tw=2.2,closed_=False,k=.4,tw_=.16):
    """twisted serging thread laid round a cut edge"""
    p=[V(q) for q in pts];p=spline(p+[p[0]] if closed_ else p,step);N_=len(p);vs=[];uv=[];fs=[];x=None;Lx=0
    for i,c in enumerate(p):
        a,b=(p[i-1] if i or not closed_ else p[-2]),(p[i+1] if i<N_-1 else (p[1] if closed_ else p[i]));t=((b-a) if i or closed_ else p[1]-p[0]).normalized()
        g=V(grad(np.array([c]))[0]);y=(g-t*g.dot(t)).normalized();x=t.cross(y);Lx+=(c-p[i-1]).length if i else 0
        end=1 if closed_ else min(1,.35+.65*min(i,N_-1-i)/2)
        for j in range(seg):
            q=2*math.pi*j/seg;R=r*end*(1+tw_*math.cos(3*q-Lx*tw*3));vs.append(c+(x*math.cos(q)*1.15+y*math.sin(q)*.85)*R);uv.append((j/seg*r*6.3*k,Lx*k))
    for i in range(N_-1):fs+=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for j in range(seg)]
    if not closed_:fs+=[tuple(range(seg))[::-1],tuple(range((N_-1)*seg,N_*seg))]
    o=obj(n,vs,fs,m,uv=uv);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
x,y,z=FP.T;ax=np.abs(x);DW=dwall(FP)
ptn=lambda n:np.array(at(n))
def dimple(p,js,r=2.4):
    d=np.min([np.linalg.norm(p-ptn(j),axis=1) for j in js],0);return 1-st(1.35,r+.3,d)
def ball(js,r):return np.min([np.linalg.norm(FP-ptn(j),axis=1) for j in js],0)-r
exec(open(C+'/m_carpet_parts.py').read())
