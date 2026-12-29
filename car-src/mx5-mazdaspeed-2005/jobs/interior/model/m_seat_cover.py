"""Seat cover and foam, 2004-2005 Mazdaspeed leather seat: seat_cushion, seat_back.
Both are one closed "pillow": a front sheet and a rear sheet given as height functions over a plan outline, joined by a band
that runs round the outline (welt with its two stitch rows, side leather, rear seam). Seams are grooves of the functions and
the mesh has rows of points along them. Local frame (x, s, d): back = along the seat back / out of its front face, cushion = y / z."""
from cab import *
from PIL import Image
from scipy.interpolate import PchipInterpolator as PC,CubicSpline,RegularGridInterpolator as RGI
from scipy.ndimage import gaussian_filter1d,gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree,Delaunay
from mathutils.bvhtree import BVHTree
TX=C+'/tex/';XM=P['seat']['x_mid'];rng=np.random.default_rng(5)
# ---------------------------------------------------------------- textures (8 cm tiles)
def textures():
    N=1024;U=8.
    def nrm(h,k,f):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*k
        n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);Image.fromarray(((n*.5+.5)*255).round().astype('uint8')).save(TX+f)
    def cells(n,sx=1.):          # grain: periodic Voronoi, height from the difference of the two nearest distances
        m=int(n**.5);g=(np.stack(np.meshgrid(range(m),range(m)),-1).reshape(-1,2)+rng.uniform(.05,.95,(m*m,2)))/m
        t=cKDTree(g,boxsize=1);q=(np.stack(np.meshgrid(range(N),range(N)),-1).reshape(-1,2)+.5)/N
        w=np.stack([gaussian_filter(rng.normal(size=(N,N)),22,mode='wrap') for _ in(0,1)],-1).reshape(-1,2);w/=w.std();q=(q+w*.0035)%1
        d,_=t.query(q,k=2);return np.clip((d[:,1]-d[:,0])*m*2.2,0,1).reshape(N,N)
    g=cells(62**2)**.6*.7+cells(120**2)**.6*.3;g=gaussian_filter(g,1.1,mode='wrap')
    low=gaussian_filter(rng.normal(size=(N,N)),30,mode='wrap');low/=low.std();G=g+low*.12
    nrm(G,2.2,'seat_leather_n.png')
    yy,xx=np.mgrid[:N,:N]/N*U;p=.5;a=np.full((N,N),9.)     # perforation: 1.1 mm holes, staggered rows 5 x 5 mm
    for ox,oy in((0,0),(p/2,p/2)):
        dx=(xx-ox+p/2)%p-p/2;dy=(yy-oy+p/2)%p-p/2;a=np.minimum(a,np.hypot(dx,dy))
    hole=np.clip((.052-a)/.02,0,1);dish=np.exp(-(a/.08)**2);nrm(gaussian_filter(G-.9*dish-2.5*hole,.8,mode='wrap'),2.2,'seat_perf_n.png')
    ao=1-.93*gaussian_filter(hole,.7,mode='wrap');c=np.array([31,31,32.])[None,None]*ao[...,None];Image.fromarray(c.round().astype('uint8')).save(TX+'seat_perf_c.png')
    f=sum(gaussian_filter(rng.normal(size=(N,N)),s,mode='wrap') for s in((1.2,3.5),(3.5,1.2),(2,2)));f/=f.std();nrm(f,.35,'seat_suede_n.png')
    m=gaussian_filter(rng.normal(size=(N,N)),(16,8),mode='wrap');m/=m.std();v=1+.03*m+.03*f;Image.fromarray(np.clip(np.array([74,68,80.])[None,None]*v[...,None],0,255).astype('uint8')).save(TX+'seat_suede_c.png')
textures()
R_='../../../cabin/tex/'
mat('seatleather',(31,31,32),.4,0,R_+'seat_leather_n',.55,uvs=.125);mat('seatperf',(31,31,32),.44,0,R_+'seat_perf_n',.7,tex=TX+'seat_perf_c.png',uvs=.125)
mat('seatsuede',(74,68,80),.95,0,R_+'seat_suede_n',.5,tex=TX+'seat_suede_c.png',uvs=.125);mat('stitchred',(150,66,50),.65);mat('stitchdark',(74,62,60),.7)
MN=['seatleather','seatperf','seatsuede','bore','stitchred','stitchdark']
# ---------------------------------------------------------------- helpers
ss=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def dense(p,h=.05):
    p=np.asarray(p,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(2,int(L[-1]/h));t=np.linspace(0,L[-1],n);return np.c_[np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])]
def curve(p,h=.05):
    p=np.asarray(p,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T)**.7)];c=CubicSpline(L,p) if len(p)>2 else None
    return dense(c(np.linspace(0,L[-1],400)) if c else p,h)
def normals2(p,closed=False):
    t=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12;return np.c_[t[:,1],-t[:,0]]   # right of the way
def inside(p,poly):
    x,y=p.T;r=np.zeros(len(p),bool);a=poly;b=np.roll(poly,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0==y1:continue
        r^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
class Seams:
    """each: (points, narrow depth, narrow width, wide depth, wide width)"""
    def __init__(s,L):s.L=[(cKDTree(c),c,k) for c,k in L]
    def h(s,q):
        o=np.zeros(len(q));w=np.zeros(len(q))
        for t,c,(a,b,A,B) in s.L:
            r=t.query(q)[0];o=np.maximum(o,a*np.exp(-np.abs(r/b)**1.6));w=np.maximum(w,A*np.exp(-(r/B)**2))
        return -o-w
def creases(L,q):
    o=np.zeros(len(q))
    for a,b,h,w in L:
        a,b=np.array(a,float),np.array(b,float);u=b-a;l=np.hypot(*u);u/=l;m=(q-a)@u/l;n=(q-a)@np.array([-u[1],u[0]])+.35*np.sin(m*3.1)*w
        h=h*1.35;o+=-h*np.exp(-(n/w)**2)*np.where((m>0)&(m<1),np.sin(np.pi*np.clip(m,0,1))**2,0)+.45*h*np.exp(-((n-1.7*w)/w)**2)*np.where((m>0)&(m<1),np.sin(np.pi*np.clip(m,0,1))**2,0)
    return o
def sheet(poly,F,seams,step,off,sd,edge=()):
    """points of a height sheet: outline (given), rows inside it, rows along the seams, lattice between. Returns extra points and triangles over [outline+extra]"""
    n=len(poly);N=normals2(poly,True);pts=[poly];tr=cKDTree(dense(np.r_[poly,poly[:1]],.05))
    keep=[poly]
    def add(q,dmin,edgemin):
        q=q[inside(q,poly)];q=q[tr.query(q)[0]>edgemin]
        for e in np.array_split(q,max(1,len(q)//200)) if False else [q]:
            T=cKDTree(np.concatenate(keep));e=e[T.query(e)[0]>dmin];out=[]
            if len(e):
                T=cKDTree(e);dead=np.zeros(len(e),bool)
                for i in range(len(e)):
                    if dead[i]:continue
                    out.append(i)
                    for j in T.query_ball_point(e[i],dmin):
                        if j>i:dead[j]=True
                keep.append(e[out])
    cen=cKDTree(np.concatenate([c for _,c,_ in seams.L])) if seams else None
    for r in edge[:1]:
        q=poly-N*r
        if cen:q=q[cen.query(q)[0]>1.]
        add(q,min(.12,r*.6),r*.7)
    cs=[c[np.linspace(0,len(c)-1,max(2,int(len(c)*.05/sd))).round().astype(int)] for _,c,_ in seams.L] if seams else []
    OT=[cKDTree(np.concatenate([d for j,(_,d,_) in enumerate(seams.L) if j!=i]+[[[1e3,1e3]]])) for i in range(len(cs))]
    for i,c in enumerate(cs):
        if i:c=c[cKDTree(np.concatenate([d for _,d,_ in seams.L[:i]])).query(c)[0]>.3]
        add(c,.13,.12)
    for r in off:
        for c,ot in zip(cs,OT):
            nn=normals2(c)
            for g in(1,-1):o=c+nn*r*g;add(o[ot.query(o)[0]>.19],.75*min(r,.4),.12)
    for r in edge[1:]:
        q=poly-N*r
        if cen:q=q[cen.query(q)[0]>1.15]
        add(q,.45,r*.7)
    a,b=poly.min(0),poly.max(0);h=step*.866;L=[]
    for j in range(int((b[1]-a[1])/h)+2):L+=[(x,a[1]+j*h) for x in np.arange(a[0]+(j%2)*step/2,b[0]+step,step)]
    add(np.array(L),step*.62,step*.5)
    q=np.concatenate(keep);T=Delaunay(q).simplices;c=q[T].mean(1);T=T[inside(c,poly)]
    A=np.cross(np.c_[q[T[:,1]]-q[T[:,0]],np.zeros(len(T))],np.c_[q[T[:,2]]-q[T[:,0]],np.zeros(len(T))])[:,2];T=T[np.abs(A)>1e-6];A=A[np.abs(A)>1e-6];T[A<0]=T[A<0][:,::-1]
    E=set();[E.update(((min(i,j),max(i,j)),)) for t in T for i,j in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))]
    miss=[i for i in range(n) if (min(i,(i+1)%n),max(i,(i+1)%n)) not in E]
    if miss:raise SystemExit(f'outline edges missing {len(miss)} {poly[miss[:4]]}')
    return q[n:],T
def hermite(P,D,k=60):
    """smooth 2D curves through nodes P[j] (n,2) with directions D[j]; returns (m,n,2)"""
    out=[]
    for a,b,u,v in zip(P,P[1:],D,D[1:]):
        l=np.linalg.norm(b-a,axis=1)[:,None]*1.05;t=np.linspace(0,1,k)[:,None,None]
        out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*l*u+(-2*t**3+3*t**2)*b+(t**3-t**2)*l*v)
    return np.concatenate([out[0]]+[o[1:] for o in out[1:]])
def uvgrid(F,poly,x0,warp=None):
    """arc length across x, so the leather is not stretched where the sheet slopes"""
    a,b=poly.min(0)-.5,poly.max(0)+.5;x=np.linspace(a[0],b[0],int((b[0]-a[0])/.25));s=np.linspace(a[1],b[1],int((b[1]-a[1])/.5));X,S=np.meshgrid(x,s,indexing='ij')
    d=gaussian_filter(F(np.c_[X.ravel(),S.ravel()]).reshape(X.shape),1.2);i=np.argmin(abs(x-x0))
    Xw=warp(X.ravel(),S.ravel()).reshape(X.shape) if warp else X;u=np.cumsum(np.r_[np.zeros((1,len(s))),np.hypot(np.diff(Xw,axis=0),np.diff(d,axis=0))],0);u-=u[i];v=np.cumsum(np.c_[np.zeros((len(x),1)),np.hypot(np.diff(s)[None],np.diff(d,axis=1))],1);v=np.repeat(v[i:i+1],len(x),0)
    f=RGI((x,s),np.dstack([u,v]),bounds_error=False,fill_value=None);return f
WELT=2.05   # width of the welt strip on the band
def relief(a,m):
    g=lambda c,w:np.exp(-((a-c)/w)**2)
    return m*(-.075*(g(.4,.13)+g(1.6,.13))+.075*(g(.74,.17)+g(1.26,.17))-.10*g(1.,.09))
ROWS=np.array([0,.2,.4,.55,.74,.9,1.,1.1,1.26,1.45,1.6,1.8,2.05])
class Band:
    def __init__(b,base,N,prof,m,cross,end):
        """prof (k,n,2): (outward, d) curves from the front sheet to the rear sheet"""
        b.base,b.N,b.m,b.cross=base,N,m,cross;L=np.concatenate([np.zeros((1,len(base))),np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=2),0)]);b.L=L;b.len=L[-1];b.prof=prof;b.end=end
        t=np.gradient(prof,axis=0);t/=np.linalg.norm(t,axis=2,keepdims=True)+1e-9;b.nr=np.dstack([-t[...,1],t[...,0]])
    def at(b,a,i):
        """local point at arc length a on perimeter sample i (arrays), with relief"""
        a=np.asarray(a,float);out=np.empty((len(a),3))
        q=np.empty((len(a),4))
        for k,(aa,ii) in enumerate(zip(a,i)):
            for c in(0,1):q[k,c]=np.interp(aa,b.L[:,ii],b.prof[:,ii,c]);q[k,2+c]=np.interp(aa,b.L[:,ii],b.nr[:,ii,c])
        h=relief(a,b.m[i])
        e=b.len[i]-a;h=h+b.end[i]*(.09*np.exp(-((e-.42)/.22)**2)-.10*np.exp(-(e/.13)**2))
        h=h-b.cross[i]*.16*np.clip(np.minimum(a/.3,e/.3),0,1)
        o=q[:,0]+q[:,2]*h;return np.c_[b.base[i]+b.N[i]*o[:,None],q[:,1]+q[:,3]*h]
def pillow(name,base,N,F,seamsF,G,seamsG,band,rear,nr,world,matF,matB,matG,step,x0,uvband=None,warp=None):
    n=len(base);V_=[];uvl=[];fs=[];mi=[];
    qf,Tf=sheet(base,F,seamsF,step[0],(.2,.45,.9),.55,(.35,.85,1.5,2.2,3.,3.9));pf=np.r_[base,qf]
    qg,Tg=sheet(rear,G,seamsG,step[1],(.2,.5),1.0,(.35,.9,1.8,3.,4.2,5.5));pg=np.r_[rear,qg]
    # band rows
    rows=[np.full(n,r) for r in ROWS]+[WELT+(band.len-WELT-.75)*t for t in np.linspace(0,1,nr+1)[1:]]+[band.len-e for e in(.55,.42,.28,.14,0)]
    P3=[band.at(r,np.arange(n)) for r in rows]
    vF=np.c_[pf,F(pf)];vF[:n]=P3[0];vG=np.c_[pg,G(pg)];vG[:n]=P3[-1]
    mid=P3[1:-1];V3=np.concatenate([vF]+mid+[vG]);o=[0]+[len(vF)+k*n for k in range(len(mid))]+[len(vF)+len(mid)*n]
    ug=uvgrid(F,base,x0,warp);uG=uvgrid(G,rear,x0,warp);UF=ug(pf)*.125;UG=uG(pg)*.125*[1,1]
    for t,m in zip(Tf,matF(pf[Tf].mean(1))):fs.append(tuple(t));uvl+=[UF[i] for i in t];mi.append(m)
    for t,m in zip(Tg,matG(pg[Tg].mean(1))):fs.append(tuple(o[-1]+t[::-1]));uvl+=[UG[i] for i in t[::-1]];mi.append(m)
    LP=np.r_[0,np.cumsum(np.linalg.norm(np.roll(base+N*2,-1,0)-(base+N*2),axis=1))]
    MB=matB(np.arange(n))
    for k in range(len(o)-1):
        for i in range(n):
            j=(i+1)%n;q=((k+1,i),(k+1,j),(k,j),(k,i));fs.append(tuple(o[r]+c for r,c in q));mi.append(MB[i])
            if uvband and MB[i]==1:uvl+=[(UF[c][0],UF[c][1]-rows[r][c]*.125) for r,c in q]
            else:uvl+=[(LP[i+(1 if c!=i else 0)]*.125,-rows[r][c]*.125) for r,c in q]
    W_=world(V3);o_=obj(name,W_,fs,None,uv=np.array(uvl))
    for q in MN:o_.data.materials.append(MATS[q])
    o_.data.polygons.foreach_set('material_index',mi);o_.data.update();return o_
def stitches(name,band,world,rows,ok,m,pitch=.47,ln=.41,w=.09,slant=.16):
    """short threads lying in the leather, both ends sunk. rows: arc length position (value or -value from the end)"""
    vs=[];fs=[]
    for a0 in rows:
        n=len(band.base);a=np.full(n,a0) if a0>0 else band.len+a0
        c=band.at(a,np.arange(n));e=.05;ca=world(band.at(a+e,np.arange(n)));cb=world(band.at(a-e,np.arange(n)));c=world(c)
        g=[np.where(ok)[0]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[c,c[:1]],axis=0),axis=1))];f=lambda A,t:np.array([np.interp(t%L[-1],L,np.r_[A[:,k],A[:1,k]]) for k in range(3)])
        for t in np.arange(0,L[-1],pitch):
            i=min(n-1,np.searchsorted(L,t,'right')-1)
            if not(ok[i] and ok[(i+1)%n]):continue
            p=f(c,t);T=f(c,t+.2)-f(c,t-.2);T/=np.linalg.norm(T);S=f(ca,t)-f(cb,t);S-=T*(S@T);S/=np.linalg.norm(S);nn=np.cross(S,T)
            if nn@(p-CEN)<0:nn=-nn
            b=len(vs)
            for u,h,k in((-.5,-.05,.5),(-.27,.055,1),(.27,.055,1),(.5,-.05,.5)):
                q=p+T*u*ln+S*u*ln*slant+nn*h
                vs+=[q-S*w*k-nn*(.05 if k==1 else .02),q,q+S*w*k-nn*(.05 if k==1 else .02)]
            for r in range(3):
                for s_ in range(2):
                    j=b+r*3+s_;fc=(j,j+1,j+4,j+3);x=np.cross(vs[fc[1]]-vs[fc[0]],vs[fc[3]]-vs[fc[0]]);fs.append(fc if x@nn>0 else fc[::-1])
    print(name,'stitches',len(vs)//12)
    o=obj(name,[V(v) for v in vs],fs,m);return o
# ---------------------------------------------------------------- seat back
HX,HY,HZ=at('seat.hinge.inner');AX,AY=P['seat']['turn_axis'][0],P['seat']['turn_axis'][1];ang=math.radians(P['seat']['back_angle_deg']);sn,cs_=math.sin(ang),math.cos(ang)
SB=-4.95   # bottom of the back along its axis (z about -40.5, just over the pan)
def wback(q):
    q=np.asarray(q,float);x,s,d=q.T;x=taper(x,s);s=s-math.tan(ang)*d*(1-ss((s-SB)/13));return np.c_[XM+x,AX+s*sn-d*cs_,AY+s*cs_+d*sn]     # bottom sheared level
E_=2.2;EB=1.1
def half(wt,bot,s0,top,p=2.5):
    s,w=np.array(wt).T;f=PC(s,w-E_);h=np.r_[np.linspace(0,.9,300),np.linspace(.9,1,500)[1:]];t=bot+(top-bot)*h
    c=np.clip(1-np.clip((t-s0)/(top-s0),0,1)**p,0,1)**(1/p);return np.r_[np.c_[np.linspace(0,f(bot),60)[:-1],np.full(59,bot)],np.c_[f(t)*c,t]]
UP=[(34,23.5),(44,21.2),(52,18.7),(60,16.4),(66,15.1),(72,14.3),(78,13.8)]
WO=[(-6,22.55),(6,22.55),(16,22.6),(22,23.0),(28,23.6)]+UP
WI=[(-6,23.05),(8,23.05),(16,23.15),(22,23.4),(28,23.7)]+UP
# taper above the recliner arm: the pattern (seams, panels, bolsters) is drawn on the wide outline and drawn in evenly to WT.
# Half width of the finished back, the same on both sides; it has to pass the belt line ledge (x 57) from z -2 up.
WT=[(14,22.45),(18,21.9),(22,21.1),(26,20.2),(30,19.25),(34,18.4),(38,17.75),(44,17.0),(52,16.1),(60,15.2),(66,14.5),(72,14.0),(78,13.7)]
def _tp(W):
    t=np.arange(-12,90,.1);w0=PC(*np.array(W).T);lo,hi=W[0][0],W[-1][0];cur=w0(np.clip(t,lo,hi));new=PC(*np.array([q for q in W if q[0]<=8]+WT).T)(np.clip(t,lo,78))
    return t,gaussian_filter1d(cur-new,15,mode='nearest'),cur-E_
def taper(x,s):
    o=np.empty(len(x));t0,t1=.7,1.1;a=2/(t0+t1)
    for W,g in((WO,1),(WI,-1)):
        T,D,H=_tp(W);m=(x*g>=0);u=x[m]*g/np.interp(s[m],T,H);v=np.clip((u-t0)/(t1-t0),0,1)
        o[m]=x[m]-g*np.interp(s[m],T,D)*a*(np.minimum(u,t0)+(t1-t0)*(v-v*v/2))      # even inside, plain shift at the welt so the band keeps its width
    return o
def closedline(r,l,sig,h):
    p=dense(np.r_[r,(l*[-1,1])[::-1][1:-1],r[:1]],.1)[:-1];p=np.c_[gaussian_filter1d(p[:,0],sig/.1,mode='wrap'),gaussian_filter1d(p[:,1],sig/.1,mode='wrap')]
    return p
def resample(p,h,near=None):
    """even spacing h, closer at the places in near (index into p, cm)"""
    q=np.r_[p,p[:1]];L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=list(np.linspace(0,L[-1],int(L[-1]/h)+1)[:-1])
    for i in near or []:
        c=L[i];t=[x for x in t if abs(x-c)>.75]+[c+e for e in(-.55,-.28,-.12,0,.12,.28,.55)]
    t=np.array(sorted(t));return np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]
fine=closedline(half(WO,SB+EB,59,77.3-E_),half(WI,SB+EB,59,77.3-E_),.7,.1)
SX=36.   # height of the cross seam at the edge
near=[int(np.argmin(abs(fine[:,1]-SX)+(fine[:,0]*sg<0)*99)) for sg in(1,-1)]
near2=[int(np.argmin(abs(fine[:,1]-60.3)+(fine[:,0]*sg<0)*99)) for sg in(1,-1)];print('shoulder seam meets the edge at',fine[near2]);near3=[int(np.argmin(abs(fine[:,1]-51.2)+(fine[:,0]*sg<0)*99)) for sg in(1,-1)];base=resample(fine,1.25,near+near2+near3);NB=normals2(base,True)
lat=lambda p,bot:cKDTree(dense(np.r_[p,p[:1]],.05)[lambda q:(q[:,1]>bot+.9)]) if False else cKDTree((lambda q:q[(q[:,1]>bot+.6)])(dense(np.r_[p,p[:1]],.05)))
Tl=lat(fine,SB+EB);Ta=cKDTree(dense(np.r_[fine,fine[:1]],.05))
Cs=PC([-8,-1,8,18,28,40,52,62,74,80],[.2,.5,.35,.6,1.1,1.2,1.0,1.3,1.1,.6])          # middle of the front face (place.json back_front_surface)
Dw=PC([-8,0,10,20,30,36,44,54,62,70,80],[5.6,6.4,6.3,5.7,4.9,4.1,2.9,1.6,.9,.5,.2])        # crest of the side bolsters
Lp=PC([-8,20,28,40,47,54,66,80],[8.6,8.6,9.4,8.6,8.6,8.5,9.5,10])
def roll(r,R=4.,f=50):
    c=R*math.sin(math.radians(f));return R-np.sqrt(R*R-np.clip(c-r,0,c)**2)
mir=lambda p:[(-x,y) for x,y in p]
arch=[(12.9,25),(12.5,32),(11.8,39.5),(10.6,46),(8.2,49.9),(4.4,51.4),(0,51.7)];arch=arch+mir(arch)[::-1][1:]
SIDE=[(12.9,25),(13,15),(13.1,5),(13.1,-4)];AC=(lambda c:tuple(c[np.argmin(np.hypot(c[:,0]-9.9,c[:,1]-47.6))]))(curve(arch))
K1=(.26,.2,.38,1.5);K2=(.2,.17,.2,1.1)
sF=Seams([(curve(arch),K1),(curve([(12.9,25),(6.5,24.4),(0,24.2),(-6.5,24.4),(-12.9,25)]),(.3,.2,.6,1.9))]+
 [(curve([(x*g,y) for x,y in q]),k) for g in(1,-1) for q,k in((SIDE,K1),([AC,(10.35,51.8),(11.6,56.2),(14.5,60.6)],K2),([(12.9,25),(15.6,26.2),(18.8,30),(21.6,36.2)],K2))])
crB=[((-12,21),(2,18.5),.10,.8),((13,12),(-3,9),.09,.9),((14,20),(20,13),.12,.7),((-14,17),(-20,9),.13,.7),((-21,30),(-15,29),.07,.5),((-9,55),(4,57.5),.07,1.1),((15,40),(19,45),.07,.6),((-13,3),(0,5),.1,.9)]
polyC=curve(arch,.3)
EDG=np.r_[curve(SIDE)[::-1],(lambda c:c[(c[:,0]>0)&(c[:,1]<47)])(curve(arch))];EDG=EDG[np.argsort(EDG[:,1])]
def F(q):
    x,s=q.T;r=Tl.query(q)[0];rb=Ta.query(q)[0];C0=Cs(s);L=Lp(s);t=np.clip((L-r)/(L-2.6),0,1);g=t**1.7*(1+.0*t);g=np.where(t<1,1-(1-t**1.6)**1.5,1)
    pil=.55*np.clip(1-(x/12.5)**2,0,1)**.8*ss((s+4)/8)*ss((58-s)/14)
    return C0+(Dw(s)-C0)*g+pil-.35*ss((58-s)/14)-roll(r)-roll(np.clip(q[:,1]-(SB+EB),0,9),1.3)+sF.h(q)*ss(rb/.5+.25)*(.25+.75*ss((s+3)/7))+creases(crB,q)*ss(r/3)
def centerpanel(q):
    x,s=q.T;half_=np.interp(s,EDG[:,1],EDG[:,0]);return ((s<46)&(abs(x)<half_))|((s>=46)&inside(q,polyC))
# rear sheet: starts at the rear seam of the side leather
o2=1.35;S2=PC([-8,4,14,22,30,38,50,62,80],[-3.4,-3.4,-3.4,-3.3,-3.5,-3.9,-4.5,-4.6,-4.6]);Rr=PC([-8,5,20,40,55,68,80],[-9.2,-9.8,-10.4,-10.4,-9.9,-9.2,-8.6]);Lr=PC([-8,20,40,55,80],[7.5,7.8,7.5,7,7])
ns2=ss((base[:,1]-(SB+EB))/3)
rear=base+NB*(o2*ns2+EB*(1-ns2))[:,None];Trl=lat(rear,rear[:,1].min());TrA=cKDTree(dense(np.r_[rear,rear[:1]],.05))
kk=PC([-9,10,22,33,39,44,47,49,50.3,51.8],[6.3,6.9,7.4,7.4,7.1,6.2,5.1,3.7,2.2,-.6])
rf=dense(np.r_[rear,rear[:1]],.2);nf=normals2(rf);sel=[(rf[:,1]<51.8)&(rf[:,0]*g>9)&(rf[:,1]>rear[:,1].min()+.7) for g in(1,-1)]
lens=[dense(gaussian_filter1d(rf[m]-nf[m]*kk(rf[m][:,1])[:,None],4,axis=0,mode='nearest')) for m in sel]
sG=Seams([(c,(.17,.17,.04,.9)) for c in lens])
def G(q):
    x,s=q.T;r=Trl.query(q)[0];t=np.clip(r/Lr(s),0,1);a=S2(s);return a+(Rr(s)-a)*(1-(1-t)**2.3)-.5*np.clip(1-(x/14)**2,0,1)**2*ss((s-2)/20)-sG.h(q)*ss(r/.8)
def matG(q):
    m=np.zeros(len(q),int)
    for c,k in zip(lens,sel):
        e=rf[k]+nf[k]*2.;m[inside(q,np.r_[c,e if np.hypot(*(e[0]-c[-1]))<np.hypot(*(e[-1]-c[-1])) else e[::-1]])]=2
    return m
fd=F(base);gd=G(rear);n=len(base);f0=math.radians(50);on=np.ones(n)[:,None]
Pn=[np.c_[np.zeros(n),fd],np.c_[np.sum((rear-base)*NB,1),gd]];f2=math.radians(108)
ev=E_*ns2+(EB)*(1-ns2);md=fd+(gd-fd)*(.52-.02*ns2);md=np.where(base[:,1]<20,md*(1-ns2)+ns2*np.minimum(md,.6),md)
prof=hermite([Pn[0],np.c_[ev,md],Pn[1]],[on*[math.cos(f0),-math.sin(f0)],on*[0,-1],on*[math.cos(f2),-math.sin(f2)]],60)
up=ss((base[:,1]-(SB+EB)-.6)/3);cross=sum(np.exp(-(((base-fine[i])**2).sum(1)**.5/.2)**2) for i in near)
bandB=Band(base,NB,prof,up,cross,up)
CEN=np.array([XM,182,-5.])
back=pillow('seat_back',base,NB,F,sF,G,sG,bandB,rear,8,wback,lambda q:centerpanel(q).astype(int),lambda i:np.zeros(n,int),matG,(1.25,1.4),0.,warp=taper)
def pads(co):
    """flat faces on the joint planes: recliner arm outside, hinge ear inside"""
    y,z=co[:,1],co[:,2]
    a,b=[np.array(at(f'seat.recliner_bolts.{k}'))[1:] for k in('u1','u2')];u=b-a;t=np.clip(((co[:,1:]-a)@u)/(u@u),0,1);r=np.linalg.norm(co[:,1:]-(a+t[:,None]*u),axis=1);X=at('seat.recliner.back').x
    m=(1-ss((r-1.7)/2.2))*(co[:,0]>XM+17)*(1-ss((abs(co[:,0]-X)-.35)/1.1));co[:,0]=co[:,0]*(1-m)+X*m
    s=(y-AX)*sn+(z-AY)*cs_;w=1-ss((s-17)/11);co[:,0]=np.where(co[:,0]>X,X+(co[:,0]-X)*(1-w),co[:,0])
    r=np.hypot(y-HY,z-HZ);m=(1-ss((r-1.6)/2.))*(co[:,0]<XM-17)*(1-ss((abs(co[:,0]-HX)-.35)/1.1));co[:,0]=co[:,0]*(1-m)+HX*m;w=1-ss((s-5)/9);co[:,0]=np.where(co[:,0]<HX,HX+(co[:,0]-HX)*(1-w),co[:,0]);return co
def edit(o,f):
    a=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);o.data.vertices.foreach_set('co',f(a.reshape(-1,3)).ravel());o.data.update()
edit(back,pads)
def drill(o,j,r,h):
    p=at(j);d=axis(j);c=lathe('c',[(0,-h),(r,-h),(r,1),(0,1)],p,d,'bore',20);closed(c);m=o.modifiers.new('b','BOOLEAN');m.object=c;m.solver='EXACT';m.operation='DIFFERENCE';m.material_mode='TRANSFER'
    n0=len(o.data.polygons);app(o);bpy.data.objects.remove(c);print('drill',j,n0,'->',len(o.data.polygons))
bv=BVHTree.FromObject(back,bpy.context.evaluated_depsgraph_get())
for j in('seat.recliner_bolts.u1','seat.recliner_bolts.u2','seat.hinge_bolt'):drill(back,j,A[j]['size']/2,3.)
wp=lambda q:pads(wback(q))
stB=[stitches('sb1',bandB,wp,(.4,1.6),up>.6,'stitchred'),stitches('sb2',bandB,wp,(-.42,),up>.6,'stitchdark',.5,.45)]
# ---------------------------------------------------------------- cushion (heights of the tables are drawn over a seat base of -50)
DZ=P['seat_z']+50.
PZ=at('seat.cushion.frame').z;Y0=P['seat']['cushion_front_y']
WC=[(114,14),(115,17.5),(117,20.2),(120,22),(125,23.4),(132,24),(140,23.8),(147,22.6),(152,21.9),(175,21.6)]
def halfc():
    y=np.array([w[0]+(E_ if w[0]<118 else 1 if w[0]<121 else 0) for w in WC]);w=np.array([w[1] for w in WC])-E_;f=PC(y,w);t=np.linspace(114+E_,172-E_,500)
    xs=np.linspace(0,f(t[0]),80)[:-1];return np.r_[np.c_[xs,np.full(79,114+E_)],np.c_[f(t),t]]
fc=closedline(halfc(),halfc(),1.2,.1)
XF=14.3;nearc=[int(np.argmin(abs(fc[:,0]-g*XF)+(fc[:,1]>125)*99)) for g in(1,-1)]
bc=resample(fc,1.2,nearc);NC=normals2(bc,True);bc0=bc
Zc=PC([112,116,121,128,136,144,151,157,164,176],[-32.2,-31.2,-30.5,-31.2,-32.9,-34.9,-36.7,-37.9,-38.5,-38.7]);Zc=(lambda f:lambda y:f(y)+DZ)(Zc)
Zw=PC([112,118,125,133,141,149,156,163,176],[-31.2,-29.6,-28.2,-27.7,-28.6,-31.2,-34.2,-36.6,-37.4]);Zw=(lambda f:lambda y:f(y)+DZ)(Zw)          # crest of the bolsters
Wy=PC(*(np.array(WC).T+[[0],[0]]));xc=lambda y:np.interp(y,[112,151,176],[14.3,13.2,12.8])
TC=cKDTree(dense(np.r_[fc,fc[:1]],.05))
sC=Seams([(curve([(g*xc(y),y) for y in(113.5,125,138,151,170)]),(.3,.2,.75,1.7)) for g in(1,-1)]+[(curve([(-13.2,151),(-6,150.6),(0,150.5),(6,150.6),(13.2,151)]),(.32,.2,.95,2.1))])
crC=[((13.6,119),(18.5,121.5),.2,.55),((-13.6,119),(-18.5,121.5),.2,.55),((13.8,123),(17.5,126),.12,.6),((-19,136),(-14,139),.12,.8),((19,143),(14,146),.13,.8),((-20,145),(-15,148),.1,.7),((-12,146.5),(-3,148),.13,.8),((12,147),(4,145),.1,.9),((-9,128),(3,131),.07,1.3),((-8,156),(6,155),.1,.9),((-13,151),(-19,153),.14,.7),((13,151),(19,153),.14,.7)]
def FC(q):
    x,y=q.T;r=TC.query(q)[0];c=Zc(y);X=xc(y);t=np.clip((abs(x)-X)/np.maximum(Wy(np.clip(y,114,175))-E_-2.6-X,3.),0,1);g=1-(1-t**1.35)**1.6
    pil=.7*np.clip(1-(x/13.5)**2,0,1)**.8
    return c+(Zw(y)-c)*g+pil-.35-roll(r)+sC.h(q)*np.where(y<120,1,ss(r/1.))*(1-.75*ss((y-156)/8))+creases(crC,q)*ss(r/2.5)
def GC(q):return np.full(len(q),PZ)
rc=bc+NC*.9;fz=FC(bc);nc=len(bc);on=np.ones(nc)[:,None]
low=(fz-PZ);mid=np.c_[np.full(nc,E_),PZ+np.minimum(low*.42,3.6)]
profc=hermite([np.c_[np.zeros(nc),fz],mid,np.c_[np.full(nc,.9),np.full(nc,PZ)]],[on*[math.cos(f0),-math.sin(f0)],on*[-.10,-.995],on*[-1,0]],50)
out_=ss((abs(bc[:,0])-XF-.1)/.7)*(bc[:,1]<169);crossc=sum(np.exp(-(((bc-fc[i])**2).sum(1)**.5/.22)**2) for i in nearc)*1.6
bandC=Band(bc,NC,profc,out_,crossc,np.zeros(nc))
def hit(co):
    """where the back's front face stands behind a point of the cushion"""
    r=np.empty(len(co))
    for i,p in enumerate(co):
        h=bv.ray_cast(V((min(max(p[0],XM-21),XM+21),140,max(p[2],PZ+1.3))),V((0,1,0)));r[i]=h[0].y if h[0] else 1e3
    return r
def wcush(q,clamp=True):
    q=np.asarray(q,float);co=np.c_[XM+q[:,0],q[:,1],np.maximum(q[:,2],PZ)]
    if clamp:
        m=co[:,1]>154;h=np.minimum(hit(co[m]),AX-1.2)+.0;y=co[m][:,1];k=.25;y2=h-k*np.log1p(np.exp(np.clip((h-y)/k,-50,50)))   # soft limit
        y2=h-np.where(h-y>6*k,h-y,k*np.log1p(np.exp(np.clip((h-y)/k,-50,50))));co[m,1]=y2
    return co
CEN=np.array([XM,142,-37.])
def matC(q):return ((abs(q[:,0])<xc(q[:,1]))).astype(int)
cush=pillow('seat_cushion',bc,NC,FC,sC,GC,None,bandC,rc,7,wcush,matC,lambda i:((abs(bc[i,0]+np.roll(bc,-1,0)[i,0])/2<XF)&(bc[i,1]<125)).astype(int),lambda q:np.zeros(len(q),int),(1.15,3.),0.,True)
def settle(o):
    """the two parts only touch: leather of the cushion gives way (forward) where straight mesh edges still cut into the back"""
    cb=[v.co.copy() for v in back.data.vertices if v.co.y<172 and v.co.z<-28+DZ];M=o.data;tot={}
    for k in range(12):
        t=BVHTree.FromPolygons([v.co for v in M.vertices],[p.vertices for p in M.polygons]);mv={}
        for p in cb:
            c,nn,i,d=t.find_nearest(p,1.)
            if c is not None and (p-c).dot(nn)<-.09 and nn.y>-.3 and nn.z>-.7:
                for j in M.polygons[i].vertices:mv[j]=max(mv.get(j,(0,)),(d-.05,-nn.x if nn.y<.3 else 0,-1 if nn.y>=.3 else -nn.y))
        for v in M.vertices:
            if v.co.y>154 and v.co.z>PZ+.05:
                c,nn,i,d=bv.find_nearest(v.co,1.)
                if c is not None and (v.co-c).dot(nn)<-.1:mv[v.index]=max(mv.get(v.index,(0,)),(d-.05,0,-1))
        for j,(d,dx,dy) in mv.items():
            if tot.get(j,0)<.6:M.vertices[j].co+=V((dx*d,dy*d,0));tot[j]=tot.get(j,0)+d
        M.update()
        if not mv:break
    print('settled after',k,len(mv),len(tot))
settle(cush)
hy=hit(wcush(np.c_[bandC.base+bandC.N,fz],False));okc=(out_>.6)&(bc[:,1]<np.minimum(hy,166)-1.2)
stC=[stitches('sc1',bandC,wcush,(.4,1.6),okc,'stitchred')]
# ---------------------------------------------------------------- finish
def soft(o,W):
    """leather is smooth everywhere, also across the seam grooves; only the rims of the drilled holes and the stitched-in bottom of the seams are creased"""
    me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));bm=bmesh.new();bm.from_mesh(me);k=[i for i,m in enumerate(me.materials) if m.name=='bore'];T=cKDTree(W);bm.verts.ensure_lookup_table();on=T.query(np.array([v.co for v in bm.verts]))[0]<.05
    for e in bm.edges:e.smooth=not((on[e.verts[0].index] and on[e.verts[1].index] and e.calc_face_angle(0)>.3) or any(f.material_index in k for f in e.link_faces) and e.calc_face_angle(0)>.6)
    bm.to_mesh(me);bm.free()
def finish(o,st,org,W):
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();b=[e for e in bm.edges if not e.is_manifold];print(o.name,'open edges',len(b));bm.free()
    o=join(o.name,[o]+st);soft(o,W);M=Matrix.Translation(-org);o.data.transform(M);o.location=org;return o
back=finish(back,stB,at('seat.hinge.inner'),np.concatenate([wback(np.c_[c,f(c)]) for f,S in((F,sF),(G,sG)) for _,c,_ in S.L]))
cush=finish(cush,stC,at('seat.cushion.frame'),np.concatenate([wcush(np.c_[c,FC(c)],False) for _,c,_ in sC.L]))
save([cush,back],'seat_cover')
