"""Trim round the windshield: A-pillar trim, header trim, sun visor, mirror, map light. Joints first (ray cast on windshield_frame / windshield_glass), then the parts on them."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cab import *
import collections,cab
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon,Point,box as sbox
from shapely.prepared import prep
import shapely
NAME='windshield_trim'
# ---------------------------------------------------------------- materials
def label_png(f,w=512,h=640):
    """clean warning label: orange heading strip, black field, thin rule, white frame. No lettering (it can not be read in the photos)."""
    from PIL import Image,ImageDraw
    k=3;im=Image.new('RGB',(w*k,h*k),(26,27,28));d=ImageDraw.Draw(im);p=lambda *q:[v*k for v in q]
    d.rounded_rectangle(p(10,10,w-10,h-10),30*k,outline=(222,222,216),width=8*k)
    d.rounded_rectangle(p(10,10,w-10,96),30*k,fill=(206,92,28));d.rectangle(p(10,60,w-10,96),fill=(206,92,28))
    d.rectangle(p(10,h*.52,w-10,h*.52+7),fill=(222,222,216));im.resize((w,h),Image.LANCZOS).save(f)
label_png(C+'/tex/visor_label.png')
mat('visorgrey',(60,64,68),.88,0,'cast',.22,uvs=1.1);mat('visorseam',(58,61,64),.8);mat('chrome',(205,206,208),.16,1);mat('nylon',(196,192,180),.5)
mat('mirrblk',(24,24,26),.42,0,'cast',.08,uvs=.8);mat('lens',(214,216,214),.18,0,alpha=.62);mat('lampin',(150,152,152),.35,.6);mat('trimsoft',(31,31,33),.62,0,'rubber',.3,uvs=.5);mat('vlabel',(255,255,255),.5,tex=C+'/tex/visor_label.png')
# ---------------------------------------------------------------- the carrier
def bring(f,ns):
    with bpy.data.libraries.load(f) as(x,y):y.objects=[n for n in x.objects if n in ns]
    r={}
    for o in y.objects:
        me=o.data;me.calc_loop_triangles();r[o.name]=(np.array([o.matrix_basis@v.co for v in me.vertices]),[tuple(t.vertices) for t in me.loop_triangles],[tuple(q.vertices) for q in me.polygons])
    return r
G=bring(C+'/ref/exterior.blend',('windshield_frame','windshield_glass','windshield_molding'))
BVH={k:BVHTree.FromPolygons([V(q) for q in v],t) for k,(v,t,_) in G.items()}
def rails():
    """windshield_frame is one swept profile: returns its lengthwise lines on the cabin side, driver's half, [ring, line, xyz]"""
    v,_,F=G['windshield_frame'];vf=collections.defaultdict(set);ad=collections.defaultdict(set)
    for i,p in enumerate(F):
        for a,b in zip(p,p[1:]+p[:1]):vf[a].add(i);ad[a].add(b);ad[b].add(a)
    mid=[i for i in range(len(v)) if abs(v[i,0])<.01];R=[]
    for s in mid:
        c=max((w for w in ad[s] if w not in mid and v[w,0]>.01),key=lambda w:v[w,0]);r=[s,c]
        while len(r)<47:
            a,b=r[-2:];f=vf[a]&vf[b];n=[w for w in ad[b] if w!=a and not(vf[w]&vf[b]&f)]
            if len(n)!=1:break
            r.append(n[0])
        if len(r)==47:R.append(v[r])
    R=np.array(R);want=[(124.01,40.08),(124.88,39.51),(128.48,41.13),(132.08,42.74),(132.79,43.39),(132.55,44.43)]   # section at x = 0: glass bed, front corner, flat, flat end, rear tip, rear face
    return np.stack([R[np.argmin(np.hypot(R[:,0,1]-y,R[:,0,2]-z))] for y,z in want],1)
RL=rails();full=np.concatenate([RL[:0:-1]*(-1,1,1),RL]);ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(full[:,2],axis=0),axis=1))];ln-=ln[len(RL)-1];SP=CubicSpline(ln,full,axis=0);AEND=ln[-1]
W8=8.;c0,c1,c2=.55,.45,.4
def base(a,b):
    """point on the cabin side of the frame. a: way along the header (0 = middle) and down the pillar, b: across, 0 front corner, 8 rear end of the flat, corners slightly rounded"""
    a=np.atleast_1d(np.asarray(a,float));b=np.broadcast_to(np.asarray(b,float),a.shape);P=SP(a);f0,p1,_,p3,p4,p5=[P[:,i] for i in range(6)]
    n=lambda q:q/np.linalg.norm(q,axis=1)[:,None]
    L=np.linalg.norm(p3-p1,axis=1);k=L/W8;df,dm,dr,dt=n(f0-p1),n(p3-p1),n(p4-p3),n(p5-p4);Lr=np.linalg.norm(p4-p3,axis=1);B=b[:,None]
    def bez(p,u,w,t,c):t=((t+c)/(2*c))[:,None];return (1-t)**2*(p+u*c)+2*t*(1-t)*p+t*t*(p+w*c)
    r=np.where(b<0,(b),b*k);out=np.where((r<0)[:,None],p1+df*(-r)[:,None],p1+dm*r[:,None])
    m=np.abs(r)<c0;out=np.where(m[:,None],bez(p1,df,dm,np.clip(r,-c0,c0),c0),out)
    e=np.where(b>W8,b-W8,(b-W8)*k);out=np.where((e>0)[:,None],p3+dr*e[:,None],out)
    m=np.abs(e)<c1;out=np.where(m[:,None],bez(p3,-dm,dr,np.clip(e,-c1,c1),c1),out)
    g=e-Lr;out=np.where((g>0)[:,None],p4+dt*g[:,None],out);m=(np.abs(g)<c2)&(e>c1*.9);out=np.where(m[:,None],bez(p4,-dr,dt,np.clip(g,-c2,c2),c2),out);return out
def norm(a,b,e=.04):
    a=np.atleast_1d(np.asarray(a,float));b=np.broadcast_to(np.asarray(b,float),a.shape);n=np.cross(base(a+e,b)-base(a-e,b),base(a,b+e)-base(a,b-e));n/=np.linalg.norm(n,axis=1)[:,None]
    return n
SG=1 if norm(0,4)[0][2]<0 else -1
def onframe(p,h):
    """domain (a,b) and height above the frame -> car"""
    p=np.atleast_2d(p);return base(p[:,0],p[:,1])+SG*norm(p[:,0],p[:,1])*np.broadcast_to(np.asarray(h,float),(len(p),))[:,None]
_a=np.linspace(-AEND,AEND,2400);_m=SP(_a)[:,2]
def a_at_x(x):i=np.abs(_a)<ln[len(RL)-1+22];return float(np.interp(x,_m[i][:,0],_a[i]))
def a_at_z(z):i=_a>40;return float(np.interp(-z,-_m[i][:,2],_a[i]))
# ---------------------------------------------------------------- joints first
J={}
def joint(i,a,b,p,d,ty,size,src,by='itself',note=None):
    J[i]=dict(a=a,b=b,type=ty,at=[round(float(q),3) for q in p],dir=[round(float(q),4) for q in V(d).normalized()],size=size,src=src,by=by);J[i].update({'note':note} if note else {})
def cast_on(ab):
    """exact place on the mesh of the frame, and its normal toward the cabin"""
    p=V(onframe(ab,0)[0]);n=V(SG*norm(*ab)[0]);h,m,_,_=BVH['windshield_frame'].ray_cast(p+n*2,-n)
    m=m if m.dot(n)>0 else -m
    if ab[0]==0:m.x=0;m.normalize()
    return h,m
AS=a_at_x(45);APV=a_at_x(38.4);ACL=a_at_x(18.6);SEAM=a_at_x(50.2);FOOT=a_at_z(5.4)
def fj(i,ab,b,ty,size,src,**k):p,n=cast_on(ab);joint(i,'windshield_frame',b,p,n,ty,size,src,**k);return ab
AP=dict(clip_a1=(a_at_z(28.5),4.2),pin_b1=(a_at_z(23.5),4),clip_a2=(a_at_z(16.5),4),pin_b2=(a_at_z(9.5),4))
fj('trim.a_pillar',(a_at_z(18.5),4),'trim_a_pillar','face',[6,36],'manual 4517 (clips A x2, pins B x2, tab C)',note='trim stands 0.1 off the frame on its rolled edge')
for k,ab in AP.items():fj('trim.a_pillar.'+k,ab,'trim_a_pillar','plug',.8 if 'clip' in k else .6,'manual 4517, places read from the drawing')
fj('trim.a_pillar.foot',(FOOT+1.5,4),'trim_a_pillar','rest',[1.8,2.4],'manual 4517 (tab C)',note='tongue at the foot, goes down behind the dash')
HD={}
for s,n in((1,'l'),(-1,'r')):HD.update({f'clip_a1_{n}':(s*a_at_x(14.6),2.2),f'clip_a2_{n}':(s*a_at_x(30.5),2.2),f'clip_b_{n}':(s*a_at_x(48.3),1.9)})
HD['pin_c']=(0,6.6)
fj('trim.header',(0,4),'trim_header','face',[100,8],'manual 4515 (4 clips A, 2 clips B, pin C)')
for k,ab in HD.items():fj('trim.header.'+k,ab,'trim_header','plug',.8 if 'clip_a' in k else .6,'manual 4515, places read from the drawing')
fj('trim.header.striker_opening',(AS,6.3),'trim_header','rest',[5.0,3.4],'photo 035 107, roof_striker is 5.0 wide',note='open notch in the rear edge of trim_header: roof_striker lands here on windshield_frame when the latches move to the new header. Mirrored at x -45')
PV=fj('trim.visor',(APV,3.1),'trim_visor','face',[3.0,2.2],'photo 035 043 097 (rod enters the header at x 38 to 39, not 52)',by=['trim_visor_screws'])
CLP=fj('trim.visor.clip',(ACL,2.6),'trim_visor','face',[1.6,2.2],'estimate (inner end of the hinge rod)',by=['trim_visor_screws'])
SCRW=[(APV-.95,3.1),(APV+.95,3.1),(ACL,2.0)]
for k,ab in zip(('1','2','clip'),SCRW):fj('trim.visor_screws'+('' if k=='1' else '.'+k),ab,'trim_visor_screws','thread',.4,'estimate (2 in the bracket, 1 in the clip)')
LT=fj('trim.map_light',(0,2.7),'trim_map_light','face',[10.4,3.4],'photo 107 043 097, size estimate')
g,gn,_,_=BVH['windshield_glass'].ray_cast(V((0,119.6,20)),V((0,0,1)));gn=gn if gn.z<0 else -gn;joint('trim.mirror','windshield_glass','trim_mirror',g,gn,'face',[2.4,3.0],'photo 107 (glued shoe on the glass)')
json.dump(J,open(f'{C}/out/{NAME}.joints.json','w'),indent=1);A.update(J)
# ---------------------------------------------------------------- mesh from a flat outline
def samp(l,ds,turn=15):
    """closed outline with a point every ds, closer together round the corners"""
    c=np.array(Polygon(l).exterior.coords)[:-1];n=len(c);e=np.roll(c,-1,0)-c;L=np.linalg.norm(e,axis=1);an=np.degrees(np.arctan2(e[:,1],e[:,0]));tr=np.abs((an-np.roll(an,1)+180)%360-180);out=[c[0]];acc=0;way=0
    for i in range(1,n+1):
        p=c[i%n];way=np.linalg.norm(p-out[-1]);acc+=tr[i%n] if i<n else 0;nx=L[i%n]
        if i==n or acc+tr[(i+1)%n]*.5>turn or way>ds*.75 or nx>ds or L[(i-1)%n]>ds:
            k=max(1,int(round(way/ds)));out+=[out[-1]+(p-out[-1])*j/k for j in range(1,k+1)];acc=0
    out=np.array(out[:-1]);k=np.linalg.norm(np.roll(out,-1,0)-out,axis=1)>.012;return out[k]
def edgen(c):
    e=np.roll(c,-1,0)-c;e/=np.linalg.norm(e,axis=1)[:,None];t=e+np.roll(e,1,0);k=np.linalg.norm(t,axis=1)[:,None];t/=k;f=np.minimum(2/k,1.4);return np.c_[-t[:,1],t[:,0]]*f
class Dom:
    """flat outline with holes -> loops set in by the distances D (same number of points each) and an even net inside. d = distance of every point from the edge"""
    def __init__(s,loops,D,step,ds=.6,rows=None):
        DD=D if isinstance(D[0],list) else [D]*len(loops);s.rings=[];P=[];s.poly=Polygon(loops[0],loops[1:])
        sx,sy=step
        for li,l in enumerate(loops):
            c=samp(l,ds);n=len(c);m=edgen(c)
            if (Polygon(c).exterior.is_ccw)==(li>0):m=-m
            rr=[]
            for d in DD[li]:rr.append(np.arange(n)+sum(map(len,P)));P.append(c+m*d)
            s.rings.append(rr)
        k=sum(map(len,P));en=np.cumsum([len(q) for q in DD])-1;inner=Polygon(P[en[0]],[P[e] for e in en[1:]]);s.inner=inner
        x0,y0,x1,y1=inner.bounds;net=inner.buffer(-.12 if rows else -.45*min(sx,sy));X=[];nx=max(1,int((x1-x0)/sx));ny=max(1,int((y1-y0)/sy));pn=prep(net)
        for i in range(nx+1):
            for j in range(len(rows) if rows else ny+1):
                q=((x0+(x1-x0)*i/nx),rows[j] if rows else y0+(y1-y0)*(j+(.5 if i%2 else 0))/ny)
                if pn.contains(Point(q)):X.append(q)
        s.p=np.concatenate(P+[np.array(X).reshape(-1,2)]);use=np.r_[np.concatenate([r[-1] for r in s.rings]),np.arange(k,len(s.p))].astype(int);loc={int(g):i for i,g in enumerate(use)}
        E=[(loc[int(r[-1][i])],loc[int(r[-1][(i+1)%len(r[-1])])]) for r in s.rings for i in range(len(r[-1]))]
        vv,_,ff,_,_,_=delaunay_2d_cdt([V((s.p[g][0]*(.25 if rows else 1),s.p[g][1])) for g in use],E,[],0,1e-6);assert len(vv)==len(use),(len(vv),len(use),[tuple(map(float,q)) for q in vv[len(use):]])
        pi=prep(inner.buffer(1e-5));s.tri=[]
        for f in ff:
            c=sum((s.p[use[i]] for i in f))/len(f)
            if pi.contains(Point(c)):
                q=[int(use[i]) for i in f];a,b,c=[s.p[i] for i in q[:3]]
                if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])<0:q=q[::-1]
                s.tri.append(tuple(q))
        s.d=shapely.distance(shapely.boundary(s.poly),shapely.points(s.p));s.n=len(s.p)
    def band(s,r0,r1,hole):
        n=len(r0);f=[(int(r0[i]),int(r0[(i+1)%n]),int(r1[(i+1)%n]),int(r1[i])) for i in range(n)];return f if s.ccw(r0)!=hole else [q[::-1] for q in f]
    def ccw(s,r):return Polygon(s.p[r]).exterior.is_ccw
    def faces(s):
        f=list(s.tri)
        for li,rr in enumerate(s.rings):
            for a,b in zip(rr,rr[1:]):f+=s.band(a,b,li>0)
        return f
def outward(o,p,d):
    """turn all faces so that the one nearest to p looks along d (the shells here are closed and evenly wound)"""
    me=o.data;q=min(me.polygons,key=lambda f:(f.center-V(p)).length)
    if q.normal.dot(V(d))<0:me.flip_normals()
    return o
def rnd(g,r):return g.buffer(-r,quad_segs=8).buffer(2*r,quad_segs=8).buffer(-r,quad_segs=8)
ROWS=[-.22,0,.22,.5,.9,1.5,2.4,3.4,4.3,4.65,4.9,5.15,5.4,5.7,6.3,7.0,7.5,7.8]     # closer where the section bends
def shell(n,loops,H,m,R=.29,t=.2,foot=.1,step=(1.1,.55),ds=.55,cuts=None):
    """thin moulded shell over the frame: outer face at height H(a,b), rolled edge, rim down to `foot` above the frame, inner face t below"""
    D=[0]+[R*(1-math.cos(math.radians(x))) for x in(30,55,75,90)];D[1:]=[R*q for q in(.13,.36,.68,1.05)];g=Dom(loops,D,step,ds,ROWS);p=g.p;h=H(p)
    dd=np.full(g.n,9.)
    for rr in g.rings:
        for r,d in zip(rr,D):dd[r]=d
    q=np.clip(dd/R,0,1);ho=h-R*(1-np.sqrt(np.clip(1-(1-q)**2,0,1)));vs=[onframe(p,ho)];fs=g.faces();N=g.n
    gb=Dom(loops,D,(2.6,.8),ds,[-.2,.1,.5,1.3,3,4.6,5.2,5.8,7,7.7]);hb=np.maximum(H(gb.p)-t,foot);hi=np.maximum(h-t,foot);vs.append(onframe(gb.p,hb));fs+=[tuple(i+N for i in f[::-1]) for f in gb.tri]
    b=N+gb.n
    for li,rr in enumerate(g.rings):
        k=len(rr[0]);hole=li>0;i0=rr[0]
        import numpy as _n
        P0=p[i0];tn=np.roll(P0,-1,0)-np.roll(P0,1,0);tn/=np.linalg.norm(tn,axis=1)[:,None];nm=np.c_[-tn[:,1],tn[:,0]];nm=nm if Polygon(P0).exterior.is_ccw!=hole else -nm
        fo=np.minimum(foot,ho[i0]);a=onframe(P0,fo+.05);c=onframe(P0+nm*.05,fo);e=onframe(P0+nm*(t-.05),fo);f=onframe(P0+nm*t,fo+.05);u=onframe(P0+nm*t,np.maximum(hi[i0]-.08,fo+.06));vs+=[a,c,e,f,u]
        ids=[i0]+[np.arange(k)+b+j*k for j in range(5)]+[rr[-1]+N];b+=5*k
        for x,y in zip(ids[1:],ids):fs+=[(int(x[i]),int(x[(i+1)%k]),int(y[(i+1)%k]),int(y[i])) for i in range(k)] if g.ccw(i0)!=hole else [(int(x[i]),int(y[i]),int(y[(i+1)%k]),int(x[(i+1)%k])) for i in range(k)]
    vs=np.concatenate(vs);o=obj(n,vs,fs,m);clean(o);me=o.data
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    c=p[g.tri[len(g.tri)//2][0]];outward(o,onframe(c,H(c[None]))[0],SG*norm(*c)[0]);uvab(o,p,vs,N,b,m);sm(o,50);return o
def clean(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
def uvab(o,p,vs,N,b,m):
    """even texture: way along the frame and across it, taken from the nearest outline point"""
    from scipy.spatial import cKDTree
    t=cKDTree(vs[:N]);k=MATS[m]['uvs'];l=o.data.uv_layers.new(name='UVMap');co=np.array([v.co for v in o.data.vertices]);_,i=t.query(co);q=p[i]*k
    for lp in o.data.loops:l.data[lp.index].uv=q[lp.vertex_index]
def S(x):x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
# ---------------------------------------------------------------- header and pillar trim
A13,A17=a_at_x(9.5),a_at_x(17.5)
def H(p):
    a=np.abs(p[:,0]);b=p[:,1];niche=S((a-A13)/(A17-A13));rear=.92
    front=.92+(.46-.92)*niche;f=front+(rear-front)*S((b-4.55)/1.0)                    # the front half steps back where the visor lies
    f=f-(f-.46)*(1-S((b+.4)/1.7));f-=.16*S((b-6.6)/1.8)                                  # thinner toward the glass and the rear edge
    pil=.5+.26*np.sin(np.pi*np.clip((b+.8)/9.4,0,1));return f+(pil-f)*S((a-SEAM+9)/8.4)
def side(a0,a1,bf,br,n=2):return [(a0,bf),(a1,bf),(a1,br),(a0,br)]
BF,BR=-.72,W8+.42
def ell(p):return [tuple(q) for q in np.array(p.exterior.coords)[:-1]]
striker=lambda s:sbox(s*AS-3.05,4.35,s*AS+3.05,12)
hp=sbox(-SEAM+.06,BF,SEAM-.06,BR).difference(striker(1)).difference(striker(-1));hp=rnd(hp,.5)
OPV=lambda s:rnd(sbox(s*APV-1.75,3.1-1.0,s*APV+1.75,3.1+1.0),.4);OPC=lambda s:rnd(sbox(s*ACL-.85,2.6-1.15,s*ACL+.85,2.6+1.15),.4);OPL=rnd(sbox(-5.0,1.2,5.0,4.2),.5)
hdr=shell('trim_header',[ell(hp)]+[ell(g) for g in(OPV(1),OPV(-1),OPC(1),OPC(-1),OPL)],H,'trimsoft',step=(2.0,.62),ds=.95)
def clip(ab,j,m='nylon',r=.42,L=1.15,th=.2):
    """push clip: seat on the inner face of the trim, collar flat on the frame, split barbed prong in the frame"""
    p,n=at(j),axis(j);h=float(H(np.array([ab]))[0])-th;o=lathe('c',[(0,-L),(.1,-L),(.2,-L+.12),(.31,-L*.45),(.31,-L*.36),(.2,-.16),(.2,-.02),(r*1.5,0),(r*1.55,.05),(r*1.5,.1),(.28,.12),(.28,h-.06),(.6,h-.02),(.6,h+.03),(0,h+.03)],p,n,m,18)
    return o
def pin(ab,j,m='trimsoft',L=1.0,th=.2):
    p,n=at(j),axis(j);h=float(H(np.array([ab]))[0])-th;q=[lathe('p',[(0,-L),(.17,-L),(.25,-L+.12),(.27,-.02),(.27,h+.03),(0,h+.03)],p,n,m,14)]
    x,y,z=frame(n)
    for s in(x,y):q.append(box('r',p+n*(h/2+.03),(.09,1.1,h-.02),m,0,Matrix((n.cross(s),s,n)).transposed()))
    return join('p',q)
hdr=join('trim_header',[hdr]+[pin(ab,'trim.header.'+k) if 'pin' in k else clip(ab,'trim.header.'+k,r=.34 if '_b_' in k else .42,L=.95 if '_b_' in k else 1.15) for k,ab in HD.items()])
pp=rnd(sbox(SEAM+.06,BF,FOOT,BR),.5);pil=shell('trim_a_pillar',[ell(pp)],H,'trimsoft',step=(1.1,.6),ds=.7)
def tongue():
    a0,a1=FOOT-1.6,FOOT+2.7;vs=[];n=14;pr=[]
    top=float(H(np.array([(a0,4.)]))[0])-.2
    for i in range(n+1):
        t=i/n;a=a0+(a1-a0)*t;h0=(top-.2)*(1-S((a-FOOT+1.3)/1.3))+.0*t;w=2.5*(1-.25*S((t-.72)/.28));pr.append([(a,4-w,h0),(a,4+w,h0),(a,4+w,h0+.22),(a,4-w,h0+.22)])
    q=np.array(pr).reshape(-1,3);v=onframe(q[:,:2],q[:,2]);fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
    o=obj('t',v,fs,'trimsoft');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return fin(o,.05,2,0,50)
pil=join('trim_a_pillar',[pil,tongue()]+[clip(ab,'trim.a_pillar.'+k) if 'clip' in k else pin(ab,'trim.a_pillar.'+k) for k,ab in AP.items()])
# ---------------------------------------------------------------- visor, folded up under the glass
HR=1.75                                                     # hinge line below the frame
q0=at('trim.visor')+axis('trim.visor')*(HR+.35);q1=at('trim.visor.clip')+axis('trim.visor.clip')*HR
EU=(q0-q1).normalized();O=q1-EU*q1.x/EU.x                   # u grows toward the door; u = 0 is over the middle of the car
UP,UC=(q0-O).dot(EU),(q1-O).dot(EU)
_f=V((0,-1,0));_f=(_f-EU*_f.dot(EU)).normalized();TILT=math.radians(float(os.environ.get('TILT',-31)))
EW=(Matrix.Rotation(TILT,3,EU)@_f).normalized();EW=EW if EW.z<0 else (Matrix.Rotation(-TILT,3,EU)@_f).normalized();EN=EU.cross(EW).normalized();EN=EN if EN.z<0 else -EN      # EN looks down into the cabin
BEND=float(os.environ.get('BEND',.0042))
def vis(p,h):
    """visor: along the hinge, away from the hinge (forward), height below its middle face. Bent a little like the glass above it"""
    p=np.atleast_2d(p);h=np.broadcast_to(np.asarray(h,float),(len(p),));w=np.clip(p[:,1]/9,0,1);k=BEND*(p[:,0]-27)**2*w*w*(3-2*w)
    return np.array(O)+p[:,:1]*np.array(EU)+p[:,1:2]*np.array(EW)+(h+k)[:,None]*np.array(EN)
sp=lambda q,n=.6:[tuple(v)[:2] for v in spline([(x,y,0) for x,y in q],n)]
out=[(23.6,-1.0),(UP-2.3,-1.0)]+[(UP-1.75,-.6),(UP-1.55,1.15),(UP+1.5,1.15)]+sp([(UP+2.6,1.25),(UP+4.6,2.2),(UP+6.6,4.2),(UP+7.8,7),(UP+8.0,10),(UP+7.0,13.2),(UP+4.6,15.2),(UP+1.4,15.5),(UP-2,14.3),(UP-6,12.7),(UP-11,11.7),(UP-17,11.3)])+[(13.0,11.05),(12.7,1.3),(19.6,1.3),(21.8,.0)]
VO=rnd(Polygon(out),1.45);FL=rnd(sbox(21.6,1.5,32.4,8.4),.2);cr=sbox(21.6,-3,32.4,8.4);cr=rnd(cr,1.5).intersection(sbox(0,1.5,60,20));FL=rnd(cr,.3)
def thick(p,d,s):
    """half thickness: welt at the seam, then the soft body, fuller along the hinge"""
    fat=1.02-.42*S((p[:,1]+1)/11);bod=.12+fat*(1-np.exp(-np.maximum(d-.34,0)/.95))*.98
    bead=np.sqrt(np.clip(.17**2-(np.clip(d,0,.34)-.17)**2,0,None));k=S((d-.24)/.14);soft=.025*np.sin(p[:,0]*.42+s)*np.sin(p[:,1]*.55+1)*S((d-1)/2);return bead*(1-k)+bod*k+soft
VD=[0,.04,.1,.17,.25,.33,.42,.54]
def visor():
    parts=[]
    lo=Dom([ell(VO)],VD,(.85,.75),.62);up_=thick(lo.p,lo.d,0);ring=lo.rings[0][0]
    # underside with the opening for the mirror lid: the lid has its own outline inside
    gap=.13;og=ell(FL.buffer(gap,quad_segs=8));VD2=VD
    class Two(Dom):pass
    # the seam rings belong to the outline, the short roll to the opening
    lo2=Dom([ell(VO)],VD,(.85,.75),.62)
    a=vis(lo.p,-up_*.92);o1=obj('v',a,[f[::-1] for f in lo.faces()],'visorgrey')
    holeR=[0,.03,.09];h2=ring2(VO,og,VD,holeR,(.85,.75));p,d,tri,bands,hr=h2
    t=thick(p,d,1.3);dh=np.full(len(p),9.)
    for r,q in zip(hr,holeR):dh[r]=q
    t=t-.09*(1-np.sqrt(np.clip(1-(1-np.clip(dh/.09,0,1))**2,0,1)));DEEP=.38
    k=len(hr[0]);vv=np.concatenate([vis(p,t),vis(p[hr[0]],t[hr[0]]-DEEP)]);n0=len(p);wall=[(int(hr[0][(i+1)%k]),int(hr[0][i]),n0+i,n0+(i+1)%k) for i in range(k)]
    # lid
    ld=Dom([ell(FL)],holeR,(.85,.75),.62);tl=thick(ld.p,lid_d(ld.p),1.3)+.035;dl=np.full(ld.n,9.)
    for r,q in zip(ld.rings[0],holeR):dl[r]=q
    tl=tl-.09*(1-np.sqrt(np.clip(1-(1-np.clip(dl/.09,0,1))**2,0,1)));r0=ld.rings[0][0];kl=len(r0);b=len(vv);lv=np.concatenate([vis(ld.p,tl),vis(ld.p[r0],tl[r0]-DEEP-.035)])
    lw=[(b+int(r0[i]),b+int(r0[(i+1)%kl]),b+ld.n+(i+1)%kl,b+ld.n+i) for i in range(kl)]
    # floor of the groove, joins lid and body
    O1=[(n0+i) for i in range(k)];O2=[b+ld.n+i for i in range(kl)];pa=p[hr[0]];pb=ld.p[r0];fl=zipper(pa,O1,pb,O2)
    fs=tri+bands+wall+[tuple(b+i for i in f) for f in ld.faces()]+lw+fl
    o2=obj('v2',np.concatenate([vv,lv]),fs,'visorgrey');q=join('v',[o1,o2]);bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-3);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(q.data);bm.free();clean(q)
    outward(q,vis((17,6),2)[0],EN);sm(q,55);return q,lo
def lid_d(p):return shapely.distance(shapely.boundary(VO),shapely.points(p))
def ring2(vo,og,D1,D2,step):
    """like Dom, with other ring distances at the hole than at the outline"""
    a=Dom([ell(vo)],D1,(50,50),.55);hD=Dom([og],[0],(50,50),.55);c=hD.p[hD.rings[0][0]];m=-edgen(c)
    if not Polygon(c).exterior.is_ccw:m=-m
    keep=np.concatenate(a.rings[0]);P=[a.p[keep]];n=len(keep);hr=[]
    for d in D2:hr.append(np.arange(len(c))+n);n+=len(c);P.append(c+m*d)
    outer=a.p[a.rings[0][-1]];inner=Polygon(outer,[c+m*D2[-1]]);net=prep(inner.buffer(-.32));x0,y0,x1,y1=inner.bounds;X=[];nx=int((x1-x0)/step[0]);ny=int((y1-y0)/step[1])
    for i in range(nx+1):
        for j in range(ny+1):
            q=(x0+(x1-x0)*i/nx,y0+(y1-y0)*(j+(.5 if i%2 else 0))/ny)
            if net.contains(Point(q)):X.append(q)
    p=np.concatenate(P+[np.array(X)]);use=[int(i) for i in np.r_[a.rings[0][-1],hr[-1],np.arange(n,len(p))]];loc={g:i for i,g in enumerate(use)}
    E=[(loc[int(r[i])],loc[int(r[(i+1)%len(r)])]) for r in(a.rings[0][-1],hr[-1]) for i in range(len(r))];vv,_,ff,_,_,_=delaunay_2d_cdt([V(p[g]) for g in use],E,[],0,1e-6);assert len(vv)==len(use)
    pi=prep(inner.buffer(1e-5));tri=[tuple(use[i] for i in f) for f in ff if pi.contains(Point(sum((vv[i] for i in f),V((0,0)))/len(f)))]
    bands=[]
    for x,y in zip(a.rings[0],a.rings[0][1:]):bands+=a.band(x,y,False)
    for x,y in zip(hr,hr[1:]):bands+=[(int(x[i]),int(y[i]),int(y[(i+1)%len(x)]),int(x[(i+1)%len(x)])) for i in range(len(x))]
    return p,shapely.distance(shapely.boundary(vo),shapely.points(p)),tri,bands,hr
def zipper(pa,ia,pb,ib):
    """faces between two loops that run side by side"""
    if Polygon(pa).exterior.is_ccw!=Polygon(pb).exterior.is_ccw:pb=pb[::-1];ib=ib[::-1]
    s=int(np.argmin(np.hypot(*(pb-pa[0]).T)));pb=np.roll(pb,-s,0);ib=ib[s:]+ib[:s];n,m=len(pa),len(pb);i=j=0;f=[]
    while i<n or j<m:
        da=np.hypot(*(pa[(i+1)%n]-pb[j%m])) if i<n else 9e9;db=np.hypot(*(pb[(j+1)%m]-pa[i%n])) if j<m else 9e9
        if da<=db:f.append((ia[i%n],ia[(i+1)%n],ib[j%m]));i+=1
        else:f.append((ia[i%n],ib[(j+1)%m],ib[j%m]));j+=1
    return f
def uvvis(o,m):
    k=MATS[m]['uvs'];l=o.data.uv_layers.new(name='UVMap') if not o.data.uv_layers else o.data.uv_layers[0]
    for lp in o.data.loops:q=o.data.vertices[lp.vertex_index].co-O;l.data[lp.index].uv=(q.dot(EU)*k,q.dot(EW)*k)
vb,VDm=visor();uvvis(vb,'visorgrey')
def stitches():
    """thread along the seam, sunk half into the cover"""
    l=Polygon(ell(VO)).buffer(-.47,quad_segs=8).exterior;n=int(l.length/.68);vs=[];fs=[]
    for i in range(n):
        a=np.array(l.interpolate((i+.18)/n,normalized=True).coords[0]);b=np.array(l.interpolate((i+.82)/n,normalized=True).coords[0]);t=(b-a)/np.linalg.norm(b-a);m=np.array((-t[1],t[0]));c=(a+b)/2;q=np.array([a,c+m*.055,b,c-m*.055,c]);d=np.array([.47]*5)
        h=thick(q,d,1.3);P=np.concatenate([vis(q[:4],h[:4]-.02),vis(np.array([a*.7+b*.3,a*.3+b*.7]),h[4]+.045)]);k=len(vs);vs+=list(P);fs+=[(k,k+1,k+5,k+4),(k+1,k+2,k+5),(k+2,k+3,k+5),(k+3,k,k+4,k+5),(k,k+3,k+2,k+1)]
    o=obj('s',vs,fs,'visorseam');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def solidd(n,g,m,z0,z1,bev,org,X_,Y_,Z_,hole=None):
    """rounded flat block: outline g (shapely) in the axes X_,Y_, from z0 to z1 along Z_, edge of z1 rolled by bev; hole: outline that goes through"""
    pr=[(0,z0)]+[(bev*(1-math.cos(x)),z1-bev+bev*math.sin(x)) for x in(0,math.pi/8,math.pi/4,3*math.pi/8,math.pi/2)];l=np.array(ell(g));l=l if Polygon(l).exterior.is_ccw else l[::-1]
    c=samp(l,1.2,24);k=len(c);nm=edgen(c);vs=[];fs=[]
    W=lambda p,z:[org+X_*float(a)+Y_*float(b)+Z_*z for a,b in p]
    for d,z in pr:vs+=W(c+nm*d,z)
    for r in range(len(pr)-1):fs+=[(r*k+i,r*k+(i+1)%k,(r+1)*k+(i+1)%k,(r+1)*k+i) for i in range(k)]
    fs+=[tuple(range(k))[::-1],tuple(range((len(pr)-1)*k,len(pr)*k))];o=obj(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,35);return o
def seat(j,ax):
    """axes on a joint: x along ax, z out of the frame"""
    z=axis(j);x=(V(ax)-z*V(ax).dot(z)).normalized();return at(j),x,z.cross(x),z
def bracket():
    p,x,y,z=seat('trim.visor',EU);g=lambda w,h,r:rnd(sbox(-w/2,-h/2,w/2,h/2),r);q=[solidd('b',g(3.1,1.7,.4),'mirrblk',0,.6,.03,p,x,y,z),solidd('b',g(3.9,2.5,.6),'mirrblk',.47,.72,.12,p,x,y,z)]
    q.append(lathe('b',[(.78,.6),(.76,.8),(.66,1.05),(.56,1.12),(.5,1.12),(.5,1.0),(0,1.0)],p,z,'mirrblk',26))
    c=q0;e=-EU;bend=[p+z*.9,p+z*1.3];r=.75;top=p+z*(HR+.35)
    a=[p+z*.85,p+z*(HR+.35-r)]+[top-z*r*(1-math.sin(t))+e*r*(1-math.cos(t)) for t in(math.pi/8,math.pi/4,3*math.pi/8)]+[top+e*r,top+e*1.4,top+e*3.4]
    q.append(tube('r',spline(a,.16),.27,'chrome',14,raw=True));q.append(lathe('r',[(.27,0),(.36,.04),(.36,.2),(.27,.24)],top+e*1.35,e,'mirrblk',18));return join('b',q)
def clipend():
    p,x,y,z=seat('trim.visor.clip',EU);g=lambda w,h,r:rnd(sbox(-w/2,-h/2,w/2,h/2),r);q=[solidd('b',g(1.4,2.0,.3),'mirrblk',0,.6,.03,p,x,y,z),solidd('b',g(2.1,2.8,.5),'mirrblk',.47,.7,.1,p,x,y,z)]
    # open C jaw round the pin, one neck to the base
    c=q1;n=20;R0,R1=.3,.5;vs=[];w=.42;fw=(EW-EU*EW.dot(EU)).normalized();dn=EU.cross(fw).normalized();dn=dn if dn.dot(z)>0 else -dn;A0,A1=math.radians(50),math.radians(360-5)
    for i in range(n+1):
        t=A0+(A1-A0)*i/n;d=fw*math.cos(t)+dn*math.sin(t)
        for R_,s in((R0,-w),(R1,-w),(R1,w),(R0,w)):vs.append(c+d*R_+EU*s)
    fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)];o=obj('c',vs,fs,'mirrblk');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();q.append(fin(o,.05,2,0,40))
    q.append(box('n',p+z*((.6+HR-.42)/2),(.84,.7,HR-.42-.6+.1),'mirrblk',.06,Matrix((x,y,z)).transposed()))
    q.append(lathe('p',[(0,-.75),(.2,-.75),(.29,-.66),(.29,3.6),(0,3.6)],q1,EU,'chrome',16));return join('c',q)
vis_o=join('trim_visor',[vb,stitches(),bracket(),clipend()])
def screw(j,h,r=.33,L=1.3):
    """countersunk pan head with a cross recess, head seated on the bracket h above the frame, thread in the frame"""
    import csg
    p,n=at(j),axis(j);P_=np.array(p);N_=np.array(n);X_,Y_,_=frame(n);hd=csg.rev([(0,-.02),(r*.96,0),(r,.03),(r,.07),(r*.88,.13),(r*.62,.18),(0,.2)],P_+N_*h,N_,22)
    cu=[csg.place(csg.cs([(-r*.62,-.055),(r*.62,-.055),(r*.62,.055),(-r*.62,.055)]).extrude(.4),P_+N_*(h+.09),N_,np.array(q)) for q in(X_,Y_)]
    hd=csg.cut(hd,cu);sh=csg.rev([(0,-L),(.05,-L),(.15,-L+.22)]+[z for i in range(9) for z in((.15,-L+.24+i*.11),(.2,-L+.295+i*.11))]+[(.17,-L+1.26),(.17,h),(0,h)],P_,N_,8);return csg.make('s',csg.union([csg.paint(hd,'phosz'),csg.paint(sh,'phosz')]),'phosz',col,MATS)
mat('phosz',(66,64,60),.4,.85)
scr=join('trim_visor_screws',[screw('trim.visor_screws',.72),screw('trim.visor_screws.2',.72),screw('trim.visor_screws.clip',.7)])
def label():
    u0,u1,w0,w1=14.1,20.0,2.5,9.7;g=ell(rnd(sbox(u0,w0,u1,w1),.34));d=Dom([g],[0,.05],(.6,.6),.45);h=thick(d.p,lid_d(d.p),1.3)+.04;h[d.rings[0][0]]-=.03;o=obj('trim_visor_label',vis(d.p,h),d.faces(),'vlabel')
    l=o.data.uv_layers.new(name='UVMap')
    for lp in o.data.loops:q=d.p[lp.vertex_index];l.data[lp.index].uv=((q[0]-u0)/(u1-u0),1-(q[1]-w0)/(w1-w0))
    outward(o,o.data.vertices[-1].co,EN);sm(o);return o
lab=label()
# ---------------------------------------------------------------- mirror
def mirror():
    MC=V((0,125.6,31.2));yaw=math.radians(11);tl=math.radians(-6);N_=(Matrix.Rotation(-yaw,3,'Z')@(Matrix.Rotation(-tl,3,'X')@V((0,1,0)))).normalized();X_=V((0,0,1)).cross(N_).normalized();X_=X_ if X_.x>0 else -X_;Z_=N_.cross(X_);Z_=Z_ if Z_.z>0 else -Z_
    hf=sp([(0,3.35),(4,3.3),(8,3.08),(10.4,2.62),(11.75,1.5),(12.1,0),(11.8,-1.35),(10.7,-2.65),(9,-3.12),(5,-3.32),(0,-3.4)],.4);g=rnd(Polygon(hf+[(-x,z) for x,z in hf[::-1][1:-1]]),1.0)
    W=lambda p,y:np.array(MC)+p[:,:1]*np.array(X_)+p[:,1:2]*np.array(Z_)+np.broadcast_to(np.asarray(y,float),(len(p),))[:,None]*np.array(N_)
    D=[0,.05,.16,.32,.42,.46,.47];y=[0,.12,.19,.19,.12,.0,-.03];d=Dom([ell(g)],D,(2.4,2.4),.5);v=[];f=[];ys=np.full(d.n,-.03)
    for r,q in zip(d.rings[0],y):ys[r]=q
    fr=[];
    for a,b in zip(d.rings[0],d.rings[0][1:]):fr+=d.band(a,b,False)
    bz=obj('m',W(d.p,ys),fr,'mirrblk');clean(bz);gl=obj('g',W(d.p,np.where(np.arange(d.n)>=0,-.02,0)),d.tri+d.band(d.rings[0][-2],d.rings[0][-1],False),'mirrorface');clean(gl)
    # soft back: deep in the middle, thin at the ends
    E=[0,.06,.2,.45,.8,1.3];c=Dom([ell(g)],E,(1.3,.9),.5);dd=c.d;dp=(1.9+1.35*np.exp(-(c.p[:,0]/6.5)**2))*(1-np.clip(1-dd/2.9,0,1)**2.1)**.62+.05;dp[c.rings[0][0]]=0;bk=obj('b',W(c.p,-dp),[q[::-1] for q in c.faces()],'mirrblk')
    out=[bz,gl,bk]
    # shoe on the glass, neck, ball, arm
    p,n=at('trim.mirror'),axis('trim.mirror');x=V((1,0,0));yy=n.cross(x).normalized();yy=yy if yy.y>0 else -yy
    sh=rnd(Polygon([(-1.0,-1.7),(1.0,-1.7),(1.25,.6),(.9,1.5),(-.9,1.5),(-1.25,.6)]),.35);out.append(solidd('s',sh,'mirrblk',.07,.6,.16,p,x,yy,n))
    tgt=MC-N_*1.6+Z_*1.3;c0_=p+n*.5;ax=(n*.75+yy*.65).normalized();k=c0_+ax*1.75
    out.append(lathe('n',[(.4,-.2),(.82,.1),(.72,.35),(.62,.5),(.62,.62)],c0_,ax,'mirrblk',26));out.append(lathe('n',[(.6,.5),(.6,.95),(.52,1.0),(.42,1.02),(.42,1.3)],c0_,ax,'chrome',26))
    out.append(lathe('k',[(.8*math.sin(t),-.8*math.cos(t)) for t in np.linspace(0,math.pi,15)],k,ax,'mirrblk',26))
    dr=(tgt-k);LL=dr.length;dr.normalize();out.append(lathe('a',[(.62,.3),(.72,.62),(.7,1.0),(.56,1.3),(.5,LL*.55),(.55,LL-1.5),(.7,LL-.9),(.95,LL-.5),(1.0,LL)],k,dr,'mirrblk',26))
    # night tab: lever in a slot of the lower rim
    b=MC-Z_*3.2-N_*.55;tb=rnd(Polygon([(-1.0,.35),(1.0,.35),(.95,-.7),(.7,-1.25),(-.7,-1.25),(-.95,-.7)]),.18);T=(Z_*.95+N_*(-.25)).normalized();Q=X_.cross(T).normalized();Q=Q if Q.dot(N_)>0 else -Q
    out.append(solidd('t',tb,'mirrblk',-.17,.17,.07,b,X_,T,Q));
    for i in range(3):out.append(box('t',b-T*(.62+i*.2)+Q*.17,(1.1,.07,.07),'mirrblk',.02,Matrix((X_,T,Q)).transposed()))
    out.append(solidd('t',rnd(sbox(-1.45,-.5,1.45,.5),.3),'mirrblk',0,.32,.1,MC-Z_*3.02-N_*.62,X_,N_,-Z_))
    for o in out[:3]:sm(o,40)
    return join('trim_mirror',out)
mir=mirror()
# ---------------------------------------------------------------- map light in the middle of the header
def light():
    p,x,y,z=seat('trim.map_light',(1,0,0));y=y if y.y>0 else -y;q=[];W=lambda P,h:np.array(p)+P[:,:1]*np.array(x)+P[:,1:2]*np.array(y)+np.broadcast_to(np.asarray(h,float),(len(P),))[:,None]*np.array(z)
    q.append(solidd('b',rnd(sbox(-4.85,-1.38,4.85,1.38),.4),'mirrblk',0,1.0,.02,p,x,y,z))
    ou=rnd(Polygon([(-6.1,1.9),(6.1,1.9),(6.0,.4),(4.7,-2.15),(-4.7,-2.15),(-6.0,.4)]),.8);le=rnd(sbox(-3.9,-1.35,1.9,1.2),.3);sw=rnd(sbox(2.45,-.85,4.05,.75),.22)
    TOP=lambda P:1.95-.018*P[:,0]**2+.03*P[:,1]
    D=[0,.05,.16,.34,.5];Dh=[0,.02,.06,.12];g=Dom([ell(ou),ell(le),ell(sw)],[D,Dh,Dh],(1.2,.8),.4);hh=TOP(g.p);dd=np.full(g.n,9.);R=np.full(g.n,.5)
    for i,rr in enumerate(g.rings):
        for r,e in zip(rr,D if i==0 else Dh):dd[r]=e;R[r]=.5 if i==0 else .12
    t=np.clip(dd/R,0,1);h=hh-R*(1-np.sqrt(1-(1-t)**2));N=g.n;fs=g.faces();vs=[W(g.p,h)];b=N
    for i,(rr,low) in enumerate(zip(g.rings,(.97,1.25,1.25))):
        k=len(rr[0]);vs.append(W(g.p[rr[0]],low));fs+=[(int(rr[0][(j+1)%k]),int(rr[0][j]),b+j,b+(j+1)%k) for j in range(k)];b+=k
    o=obj('h',np.concatenate(vs),fs,'mirrblk');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();outward(o,W(np.array([(2.2,1.5)]),2)[0],z);sm(o,40);q.append(o)
    # flat back of the housing, resting on the trim
    q.append(solidd('k',ou.buffer(-.02),'mirrblk',.93,1.0,.01,p,x,y,z))
    # lens with fine ribs inside, reflector pan and bulb
    q.append(solidd('p',le.buffer(.02),'lampin',1.0,1.3,.02,p,x,y,z));gd=Dom([ell(le.buffer(-.05))],[0,.06,.14],(.4,.8),.35);t=np.full(gd.n,1.)
    for r,e in zip(gd.rings[0],(0,.75,1)):t[r]=e
    q.append(obj('l',np.concatenate([W(gd.p,TOP(gd.p)-.16+.1*t),W(gd.p[gd.rings[0][0]],1.29)]),gd.faces()+[(int(gd.rings[0][0][(j+1)%len(gd.rings[0][0])]),int(gd.rings[0][0][j]),gd.n+j,gd.n+(j+1)%len(gd.rings[0][0])) for j in range(len(gd.rings[0][0]))],'lens'));sm(q[-1],40)
    q.append(tube('f',[p+x*-2.4+z*1.45,p+x*.4+z*1.45],.14,'nylon',10));q+=[box('f',p+x*s+z*1.4,(.12,.5,.35),'brass',.02,Matrix((x,y,z)).transposed()) for s in(-2.45,.45)]
    q.append(solidd('w',sw.buffer(.02),'dark',1.0,1.28,.01,p,x,y,z));n=Matrix.Rotation(math.radians(7),3,y);q.append(solidd('w',rnd(sbox(-.74,-.73,.74,.73),.2),'mirrblk',-.6,.12,.07,p+x*3.25-y*.05+z*1.82,n@x,y,n@z))
    q.append(lathe('w',[(0,.115),(.11,.115),(.13,.13),(.11,.145),(0,.145)],p+x*2.85-y*.05+z*1.87,n@z,'markw',12));return join('trim_map_light',q)
lamp=light()
# ---------------------------------------------------------------- origins on the joints, save
ALL=[(hdr,'trim.header'),(pil,'trim.a_pillar'),(vis_o,'trim.visor'),(scr,'trim.visor_screws'),(lab,None),(mir,'trim.mirror'),(lamp,'trim.map_light')]
for o,j in ALL:
    p=at(j) if j else O+EU*17.2+EW*6.4;o.data.transform(Matrix.Translation(-p));o.location=p
save([o for o,_ in ALL],NAME)
