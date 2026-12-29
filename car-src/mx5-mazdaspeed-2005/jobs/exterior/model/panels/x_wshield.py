"""Windshield: glass with ceramic band and glue bead, painted frame (header + posts, one swept closed section), molding, spacers, cowl grille with screws and caps, wipers -> wshield.blend, wshield.json
Everything hangs on shell.P HEADER, GLASSTOP and shell.C hoodrear: change those and run again."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_wshield/model']
from base import *
import csg,shell_build as shell,nose,json
from csg import union,cut,rod,paint
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree,Delaunay
MATS.pop('glass',None)
if 'glass' in bpy.data.materials:bpy.data.materials['glass'].name='glass_old'
mat('paint',(88,87,97),.30,.6,coat=1);mat('glass',(170,190,188),.04,0,alpha=.28,coat=1);mat('trim',(24,25,27),.55,0);mat('frit',(10,10,11),.35)
A_=np.array;nz=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
HD,GT=shell.P['HEADER'],shell.P['GLASSTOP'];OUT=[]
# ------------------------------------------------ glass surface
Y0=66.;Z0=7.;SL=(GT[2]-Z0)/(GT[1]-Y0);CR=.5
# side sweep of the glass: fitted to the post's edges in main, p4, p12, p10, p13
kx=lambda y:.0031+4.0e-7*(114-y)**2
def gz(x,y):v=(y-Y0)/(GT[1]-Y0);return Z0+SL*(y-Y0)+CR*4*v*(1-v)-kx(y)*x*x
def gn(x,y):h=.05;return nz(np.stack([(gz(x-h,y)-gz(x+h,y))/(2*h),(gz(x,y-h)-gz(x,y+h))/(2*h),np.ones_like(x+y)],-1))
def G3(p):p=np.asarray(p,float);return np.stack([p[...,0],p[...,1],gz(p[...,0],p[...,1])],-1)
def arcl(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def resamp(p,n):
    s=arcl(p);t=np.linspace(0,s[-1],n) if np.isscalar(n) else n;return np.stack([np.interp(t,s,p[:,k]) for k in range(p.shape[1])],1)
def smooth(p,sig,ds=.1):
    "even spacing, then smoothed along its length, ends held (point mirrored)"
    q=resamp(p,int(arcl(p)[-1]/ds)+1);n=len(q);k=min(n-1,int(6*sig/ds));q=np.r_[2*q[0]-q[k:0:-1],q,2*q[-1]-q[-2:-k-2:-1]];return gaussian_filter1d(q,sig/ds,axis=0)[k:k+n]
def corner(a,b,c,ra,rc,n=40):
    "quadratic bend: from a towards corner b, on to c"
    a,b,c=map(A_,(a,b,c));p=b+nz(a-b)*ra;q=b+nz(c-b)*rc;t=np.linspace(0,1,n)[:,None];return (1-t)**2*p+2*t*(1-t)*b+t*t*q
def half(x):return np.r_[x,(x*A_([-1]+[1]*(x.shape[1]-1)))[::-1][1:]]
# ---- outline of the glass seen from above, driver's half: middle top -> corner -> side -> lower corner -> middle bottom
yt=lambda x:GT[1]+.00092*x*x
yb=lambda x:Y0+.0050*x*x
CT=A_([51.3,yt(51.3)]);CB=A_([66.2,87.2])
x=np.linspace(0,46,60);top=np.c_[x,yt(x)]
ys=np.linspace(122.5,91.5,50);x=np.linspace(60,0,70);bo=np.c_[x,yb(x)]
from scipy.interpolate import CubicSpline
_s=CubicSpline([88,96,106,117,126.5],[65.65,63.0,59.6,55.7,51.45]);sd=np.c_[_s(ys),ys]
GO=smooth(np.r_[top,corner(top[-1],CT,sd[0],4.6,4.6),sd,corner(sd[-1],CB,bo[0],3.2,3.2),bo],.8);GO[0,0]=GO[-1,0]=0
ysf=np.linspace(122.5,85.0,60);FO=smooth(np.r_[top,corner(top[-1],CT,sd[0],4.6,4.6),np.c_[_s(ysf),ysf]],.8);FO[0,0]=0        # the frame's edge runs straight on into the foot
def offs(p,d):
    "in the plane, d outward; path runs clockwise seen from above (x to the right, y up)"
    t=np.gradient(p,axis=0);t=nz(t);n=np.stack([-t[:,1],t[:,0]],1);n[0]=[0,1];n[-1]=[0,-1] if p[-1,0]<1 else n[-2];return p+n*(np.asarray(d)[:,None] if np.ndim(d) else d)
# ------------------------------------------------ mesh helpers
def build(name,V_,N_,F,mi,mats,uvk=None):
    "faces with their own point normals; points at one place are welded, sharp edges live in the corner normals"
    V_=np.asarray(V_);N_=np.asarray(N_);_,ix,inv=np.unique(np.round(V_,4),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();FF=[];LN=[];MI=[]
    for f,m in zip(F,mi):
        g=[int(inv[i]) for i in f];k=[i for i in range(len(g)) if g[i]!=g[i-1]]
        if len(k)>2:FF.append([g[i] for i in k]);LN+=[N_[f[i]].tolist() for i in k];MI.append(int(m))
    me=bpy.data.meshes.new(name);me.from_pydata(V_[ix].tolist(),[],FF)
    for m in mats:me.materials.append(MATS[m])
    me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[True]*len(FF));me.update()
    assert len(me.polygons)==len(FF);me.normals_split_custom_set(LN);o=bpy.data.objects.new(name,me);col.objects.link(o);cubeuv(o);return o
class Mesh:
    def __init__(s):s.v=[];s.n=[];s.f=[];s.m=[];s.k=0
    def add(s,P,N,F,m):s.v.append(P);s.n.append(N);s.f+=[tuple(k+s.k for k in f) for f in F];s.m+=[m]*len(F) if np.isscalar(m) else list(m);s.k+=len(P)
    def grid(s,P,N,m,close=False,flip=False):
        a,b,_=P.shape;F=[];M=[]
        for i in range(a-1):
            for j in range(b if close else b-1):
                q=(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j);F.append(q[::-1] if flip else q);M.append(m[j] if not np.isscalar(m) else m)
        s.add(P.reshape(-1,3),N.reshape(-1,3),F,M)
    def cap(s,P,n,m,flip=False):
        e=csg.basis(n);q2=np.c_[(P-P[0])@e[:,0],(P-P[0])@e[:,1]];ar=np.sum(q2[:,0]*np.roll(q2[:,1],-1)-np.roll(q2[:,0],-1)*q2[:,1]);ix=np.arange(len(P))[::1 if ar>0 else -1];c=ix[np.array(csg.m.triangulate([q2[ix]]))];F=[tuple(t) for t in c];s.add(P,np.repeat(np.asarray(n)[None],len(P),0),F,m)
    def make(s,name,mats):return build(name,np.vstack(s.v),np.vstack(s.n),s.f,s.m,mats)
def section(cmds):
    """section line as (points, tangents) segments; a break in tangent becomes a doubled point. Returns pts, tangents, list of segment quads"""
    P=[];T=[];Q=[]
    for p,t,m in cmds:
        k=len(P);P+=list(p);T+=list(t);Q+=[(k+i,k+i+1,m) for i in range(len(p)-1)]
    return A_(P),A_(T),Q
def ln(a,b,m,n=1):a,b=A_(a,float),A_(b,float);t=nz(b-a);k=np.linspace(0,1,n+1)[:,None];return a+(b-a)*k,np.repeat(t[None],n+1,0),m
def arc(c,r,a0,a1,m,n=4):
    a=np.radians(np.linspace(a0,a1,n+1));s=np.sign(a1-a0);return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)],np.c_[-np.sin(a),np.cos(a)]*s,m
def sweep_sec(M,st,flip=False):
    "st: list of (origin, e1, n, T, (P,T2,Q)); same section layout in all. Normal = T x section tangent"
    P=np.stack([o+s[0][:,:1]*e+s[0][:,1:]*n for o,e,n,t,s in st]);D=np.gradient(P,axis=0);tt=np.stack([s[1][:,:1]*e+s[1][:,1:]*n for o,e,n,t,s in st]);N=nz(np.cross(tt,D))*(-1 if flip else 1)
    a,b,_=P.shape;F=[];mm=[]
    for i in range(a-1):
        for p,q,m in st[0][4][2]:f=(i*b+p,i*b+q,(i+1)*b+q,(i+1)*b+p);F.append(f if not flip else f[::-1]);mm.append(m)
    M.add(P.reshape(-1,3),N.reshape(-1,3),F,mm);return P,N
# ------------------------------------------------ glass
def glass():
    M=Mesh();TH=.47;s=arcl(GO);L=s[-1]
    # stations denser in the corners
    d=nz(np.gradient(GO,axis=0));cur=gaussian_filter1d(np.linalg.norm(np.gradient(d,axis=0),axis=1)/.1,8);w=np.cumsum(.42+np.minimum(cur*3.0,3));w=(w-w[0])/(w[-1]-w[0]);t=np.interp(np.linspace(0,1,54),w,s);R=[]
    def band(k):          # width of the ceramic band
        y=GO[:,1];b=np.interp(s,[0,40,60,90,s[-1]-60,s[-1]],[3.4,3.3,2.6,2.6,5.2,5.2]);return -gaussian_filter1d(b,40,mode='nearest')*k
    def ring(k):
        q=offs(GO,band(k))
        if k:q=gaussian_filter1d(np.r_[q[60:0:-1]*[-1,1],q,q[-2:-62:-1]*[-1,1]],14*k,axis=0)[60:-60]
        return half(np.stack([np.interp(t,s,q[:,c]) for c in(0,1)],1))[:-1]
    oring=lambda k:half(np.stack([np.interp(t,s,offs(GO,k)[:,c]) for c in(0,1)],1))[:-1]
    R=[ring(0),ring(.5),ring(1)];RI=[R[0],oring(-.45),oring(-1.5),R[1],R[2]]
    for lvl,flip in((0,False),(-TH,True)):
        s0=-1 if lvl else 1
        for a,b in(zip(RI[:-1],RI[1:]) if lvl else zip(R[:-1],R[1:])):
            if b is RI[2]:continue
            p=np.stack([a,b]);nn=gn(p[...,0],p[...,1]);M.grid(G3(p)+nn*lvl,nn*s0,1,True,flip=not flip)
        q=R[2];nx=np.arange(-66,66.1,4.2);ny=np.arange(66,128,3.8);g=np.stack(np.meshgrid(nx,ny),-1);g[1::2,:,0]+=2.1;g=g.reshape(-1,2);poly=q
        def inside(p):
            x1,y1=poly[:,0],poly[:,1];x2,y2=np.roll(x1,-1),np.roll(y1,-1);c=((y1>p[:,1:])!=(y2>p[:,1:]))&(p[:,:1]<(x2-x1)*(p[:,1:]-y1)/(y2-y1+1e-15)+x1);return c.sum(1)%2==1
        g=g[inside(g)];g=g[cKDTree(q).query(g)[0]>1.5];a=np.r_[q,g];T=Delaunay(a).simplices;T=T[inside(a[T].mean(1))]
        ar=np.cross(np.c_[a[T[:,1]]-a[T[:,0]],0*T[:,0]],np.c_[a[T[:,2]]-a[T[:,0]],0*T[:,0]])[:,2];T=T[abs(ar)>1e-6];ar=ar[abs(ar)>1e-6];T[ar<0]=T[ar<0][:,::-1]
        nn=gn(a[:,0],a[:,1]);M.add(G3(a)+nn*lvl,nn*s0,[tuple(k[::-1]) if flip else tuple(k) for k in T],0)
    p=R[0];nn=gn(p[:,0],p[:,1]);t2=nz(np.roll(p,-1,0)-np.roll(p,1,0));o=np.c_[-t2[:,1],t2[:,0],0*t2[:,0]];q=np.stack([G3(p),G3(p)-nn*TH]);M.grid(q,np.stack([o,o]),1,True)
    # urethane bead under the edge, all round
    c=ring(.0);b=[]
    for k,h in((-.45,-TH),(-.6,-TH-.53),(-1.35,-TH-.53),(-1.5,-TH)):
        u=oring(k);b.append(G3(u)+gn(u[:,0],u[:,1])*h)
    b=np.stack(b);oo=np.stack([o,o,-o,-o]);M.grid(b[:2],oo[:2],1,True);M.grid(b[1:3],-np.stack([nn,nn]),1,True);M.grid(b[2:],oo[2:],1,True)
    return M.make('windshield_glass',['glass','frit'])
# ------------------------------------------------ painted frame
FA=.75
DR=A_([HD[0],HD[1],HD[2]])
CX=57.2;hx=np.linspace(0,54.6,70);hdr=np.c_[hx,HD[1]+(135-HD[1])*(hx/CX)**2,HD[2]-(HD[2]-36.7)*(hx/CX)**2]
PO=A_([(57.9,132.4,35.3),(58.8,128,32.6),(60.3,121.8,28.1),(63.2,111.5,20.3),(66.8,100,11.4),(70.0,90,3.6),(70.8,87.3,1.4)])
_p=CubicSpline(-PO[:,1],PO[:,::1]);yy=np.linspace(132.4,87.3,80);pst=_p(-yy)
def EB():
    t=np.linspace(0,1,20)[1:-1,None];a=hdr[-1];c=pst[0];b=A_([CX+.6,135.2,36.7]);k=(1-t)**2*a+2*t*(1-t)*b+t*t*c;return smooth(np.r_[hdr,k,pst],1.5)
B=EB();B[0,0]=0
def frame_stations():
    a=offs(FO,FA);sA=arcl(a);A3=G3(a)
    sB=arcl(B);d,i=cKDTree(B).query(A3);sb=np.maximum.accumulate(sB[i]);k=60;q=np.r_[-sb[k:0:-1],sb,2*sb[-1]-sb[-2:-k-2:-1]];sb=gaussian_filter1d(q,14)[k:-k];sb[0]=0
    dd=nz(np.gradient(a,axis=0));cur=gaussian_filter1d(np.linalg.norm(np.gradient(dd,axis=0),axis=1)/.1,10);db=nz(np.gradient(B,axis=0));cb=gaussian_filter1d(np.linalg.norm(np.gradient(db,axis=0),axis=1)/.1,6);cb=np.interp(sb,sB,cb);w=np.cumsum(.26+np.minimum(cur*3,1.8)+np.minimum(cb*np.gradient(sb,sA)*7,6));w=(w-w[0])/(w[-1]-w[0]);t=np.interp(np.linspace(0,1,48),w,sA)
    a2=resamp(a,t);b3=resamp(B,np.interp(t,sA,sb));return t,a2,b3
def fsec(D,al,be,hf):
    """u from the frame edge at the glass to the outer edge, w outward"""
    ca,sa=math.cos(al),math.sin(al);n=A_([-sa,ca]);g=A_([ca,sa]);top=n*.10
    fl=lambda s,d:g*s-n*d
    d0=1.0;r=.25;C=[]
    C.append(ln(fl(-2.35,d0+.25),fl(-2.35,d0),0));C.append(ln(fl(-2.35,d0),fl(-.02,d0),0));w0=fl(-.02,d0);w1=top-n*r-g*.02
    C.append(ln(w0,w1,0));a0=180+math.degrees(al);c=w1+g*r;C.append(arc(c,r,a0,a0-90,0,3))
    p0=c+n*r;R=.5;bd=math.degrees(be);pe=A_([D,0.]);cb=pe-R*A_([math.cos(math.radians(8)),math.sin(math.radians(8))]);p1=cb+R*A_([math.sin(be),math.cos(be)]);t1=A_([math.cos(be),-math.sin(be)])
    L=np.linalg.norm(p1-p0);k=np.linspace(0,1,11)[:,None];h=lambda t:(2*t**3-3*t*t+1)*p0+(t**3-2*t*t+t)*g*L*1.05+(-2*t**3+3*t*t)*p1+(t**3-t*t)*t1*L*1.05
    e=1e-4;C.append((h(k),nz(h(k+e)-h(k-e)),0));C.append(arc(cb,R,90-bd,-8,0,5));f0=cb+R*A_([math.cos(math.radians(8)),-math.sin(math.radians(8))]);dn=A_([-math.sin(math.radians(8)),-math.cos(math.radians(8))])
    f1=f0+dn*.45;f2=f0+dn*hf;C.append(ln(f0,f1,0));C.append(ln(f1,f2,1));q1=f2+A_([-.9,-.35]);q2=fl(-2.35,d0+1.0)+A_([.5,-.1])
    C.append(ln(f2,q1,1));C.append(ln(q1,q2,1,2));C.append(ln(q2,fl(-2.35,d0+.25),1));return section(C)
FOOT=[]
def fr():
    t,a2,b3=frame_stations();A3=G3(a2);m=lambda q:np.r_[(q*A_([-1,1,1]))[:0:-1],q];A3=m(A3);B3=m(b3);mid=(A3+B3)/2;T=nz(np.gradient(mid,axis=0));E=B3-A3;D=np.linalg.norm(E,axis=1);E=nz(E);N=nz(np.cross(T,E));N*=np.sign(N[:,2:3]);gnn=gn(A3[:,0],A3[:,1])
    # angle of the glass at its edge against the chord of the section
    al=np.arctan2(-(gnn*E).sum(1),(gnn*N).sum(1));k=len(D);z=A3[:,2];post=np.clip((44-z)/16,0,1);post=post*post*(3-2*post)
    al=gaussian_filter1d(np.clip(al,math.radians(2),math.radians(30)),1.2,mode='nearest');be=np.radians(16+26*post);hf=1.5+.5*post;st=[(A3[i],E[i],N[i],T[i],fsec(D[i],al[i],be[i],hf[i])) for i in range(k)];M=Mesh();P,_=sweep_sec(M,st,True)
    for e,sg in((0,-1),(-1,1)):
        q=np.array([P[e][j] for j in range(len(P[e])) if j==0 or np.linalg.norm(P[e][j]-P[e][j-1])>1e-4]);n=T[e]*sg;M.cap(q,n,1);FOOT.append((q.mean(0),n))
    print('frame: widths',D.min().round(2),D.max().round(2),'al',np.degrees(al[[k//2,k//2+20,-1]]).round(1));return M.make('windshield_frame',['paint','trim'])
# ------------------------------------------------ molding: mushroom section in the gap
def molding():
    e=np.argmax((GO[:,1]<88.0)&(GO[:,0]>60));g=GO[:e];s=arcl(g);dd=nz(np.gradient(g,axis=0));cur=gaussian_filter1d(np.linalg.norm(np.gradient(dd,axis=0),axis=1)/.1,10);w=np.cumsum(.34+np.minimum(cur*4,3.2));w=(w-w[0])/(w[-1]-w[0]);t=np.interp(np.linspace(0,1,42),w,s);p=resamp(g,t);tt=nz(np.stack([np.interp(t,s,dd[:,c]) for c in(0,1)],1));o=np.c_[-tt[:,1],tt[:,0]];o[0]=[0,1]
    m=lambda q,k:np.r_[(q*A_([-1]+[1]*(q.shape[1]-1)))[:0:-1],q];p=m(p,0);o=m(o,0);P3=G3(p);n=gn(p[:,0],p[:,1]);T=nz(np.gradient(P3,axis=0));e1=nz(np.c_[o,0*o[:,0]]);e1=nz(e1-n*(e1*n).sum(1)[:,None])
    a=np.radians(np.linspace(168,12,6));cap=np.c_[.27+.82*np.cos(a),.02+.22*np.sin(a)**.8];ct=nz(np.gradient(cap,axis=0));lo=.02
    C=[ln((-.53,lo),cap[0],0),(cap,ct,0),ln(cap[-1],(1.07,.10),0),ln((1.07,.10),(.52,.0),0),ln((.52,.0),(.52,-.85),0),ln((.52,-.85),(.68,-.985),0),ln((.68,-.985),(.08,-.985),0),ln((.08,-.985),(.2,-.85),0),ln((.2,-.85),(.2,lo),0),ln((.2,lo),(-.53,lo),0)]
    sc=section(C);M=Mesh();P,_=sweep_sec(M,[(P3[i],e1[i],n[i],T[i],sc) for i in range(len(p))],True)
    for e,sg in((0,-1),(-1,1)):
        q=np.array([P[e][j] for j in range(len(P[e])) if j==0 or np.linalg.norm(P[e][j]-P[e][j-1])>1e-4])[:-1];M.cap(q,T[e]*sg,0)
    return M.make('windshield_molding',['trim'])
# ------------------------------------------------ cowl grille
HR=shell.C['hoodrear'];HR=HR[np.argsort(HR[:,0])]
def hood(x):x=abs(x);return np.interp(x,HR[:,0],HR[:,1]),np.interp(x,HR[:,0],HR[:,2])
XE=66.2
def cowl_c(x):
    "front line, rear line (y, z) at x"
    ax=abs(x);hy,hz=hood(ax);k=np.clip((ax-50)/7,0,1);k=k*k*(3-2*k);yf=hy-.6+3.4*k;zf=hz-1.9-.7*k;yr=yb(ax)+1.7
    c=np.clip((ax-60)/4.6,0,1);yr=min(yr,87.4);yf=yf+c*c*.6
    return yf,zf,yr,gz(ax,yr)+.34
def cowl_pt(x,v):
    "sheet from under the hood edge up onto the glass; stays clear above the glass where it lies over it"
    yf,zf,yr,zr=cowl_c(x);y=yf+(yr-yf)*v;L=yr-yf;z=(2*v**3-3*v*v+1)*zf+(v**3-2*v*v+v)*L*.10+(-2*v**3+3*v*v)*zr+(v**3-v*v)*L*.55
    g=gz(x,y)+.33;k=.12;h=max(k-abs(z-g),0)/k;return A_([x,y,max(z,g)+h*h*k*.25])
def cowl_n(x,v,h=.02):
    a=cowl_pt(x+.1,v)-cowl_pt(x-.1,v);b=cowl_pt(x,min(1,v+h))-cowl_pt(x,max(0,v-h));return nz(np.cross(a,b))
SX=(-60,-44,-27,-5,17,35,60);SVV=.40
PIV=(-10.,50.)
def cowl():
    xs=np.linspace(-XE,XE,63);vs=np.r_[0,.04,.2,.4,.6,.8,.92,1];T=np.array([[cowl_pt(x,v) for v in vs] for x in xs]);N=np.array([[cowl_n(x,v) for v in vs] for x in xs]);rg=[]
    for i in range(len(xs)):
        up=T[i];n=N[i];yv=A_([0,1.,0]);lo=up[::-1]-n[::-1]*.3
        rg.append(np.r_[[up[0]-n[0]*1.0-yv*.05],[up[0]-n[0]*.12],up[1:-1],[up[-1]-n[-1]*.0],lo[:-1]*1.,[up[0]-n[0]*1.0+yv*.28]])
    g=csg.loft(rg);g=paint(g,'trim');add=[];sub=[];SC=[];CP=[]
    for x in SX:
        p=cowl_pt(x,SVV);n=cowl_n(x,SVV);add.append(paint(rod(p-n*1.25,p-n*.1,1.12,18),'trim'));sub+=[rod(p-n*.93,p+n*1,.86,20),rod(p-n*2,p+n*1,.28,10)];q=p-n*.95
        SC.append(paint(rod(q-n*.02,q+n*.06,.62,12)+csg.rev([(0,.05),(.5,.05),(.5,.2),(.36,.38),(0,.43)],q,n,12)-csg.prism([(-.3,-.06),(-.06,-.06),(-.06,-.3),(.06,-.3),(.06,-.06),(.3,-.06),(.3,.06),(.06,.06),(.06,.3),(-.06,.3),(-.06,.06),(-.3,.06)],.5,q+n*.22,n,(1,0,0)),'zinc'));SC.append(paint(rod(q-n*1.5,q+n*.03,.22,8),'zinc'))
        CP.append(csg.rev([(0,-.22),(.7,-.22),(.7,-.05),(.84,-.05),(.84,.02),(.76,.09),(0,.15)],p,n,16))
    sl=[];
    for a,b in((-57,-47.5),(-40.5,-31),(-23.5,-14.5),(21,31),(38.4,45)):
        k=int((b-a)/1.5)
        for i in range(k+1):
            x=a+(b-a)*i/k;v0,v1=.2,.62;p,q=cowl_pt(x,v0),cowl_pt(x,v1);n=cowl_n(x,.4);up=nz(q-p);L=np.linalg.norm(q-p);sl.append(csg.prism([(0,-.3),(L,-.3),(L+.16,-.12),(L+.16,.12),(L,.3),(0,.3),(-.16,.12),(-.16,-.12)],1.4,p-n*.6,n,up))
        # black back plate that closes the slots from below
        r=[]
        for x in np.linspace(a-.7,b+.7,9):
            p,q=cowl_pt(x,.14),cowl_pt(x,.68);n=cowl_n(x,.4);mp=cowl_pt(x,.4);r.append([p-n*.27,mp-n*.27,q-n*.27,q-n*.62,mp-n*.62,p-n*.62])
        add.append(paint(csg.loft(r),'bore'))
    # openings for the wiper shafts
    for x in PIV:
        y=PIVY[x];p=A_([x,y,cowl_pt(x,(y-cowl_c(x)[0])/(cowl_c(x)[2]-cowl_c(x)[0]))[2]]);n=cowl_n(x,.4);add.append(paint(rod(p-n*.6,p+n*.35,1.55,30),'trim'));sub.append(rod(p-n*2,p+n*2,1.15,28))
    g=cut(g,sl);g=cut(union([g]+add),sub);g=max(g.decompose(),key=lambda s:s.volume()).simplify(.004)
    return [csg.make('cowl_grille',g,'trim',col,MATS,38),csg.make('cowl_grille_screws',union(SC),'zinc',col,MATS),csg.make('cowl_caps',union(CP),'trim',col,MATS)]
PIVY={-10.:63.4,50.:73.4}
# ------------------------------------------------ spacers
def spacers():
    r=[]
    for s in(1,-1):
        x=45.3;y=yb(x);t=nz(A_([1,2*.005*x,0]));o=A_([t[1],-t[0],0]);p=G3([x,y]);n=gn(A_(x),A_(y));o=nz(o-n*(o@n));R=lambda u,a,h:p+nz(np.cross(o,n))*u+o*a+n*h
        def bx(u,a0,a1,h0,h1):return csg.hull(*[csg.ball(R(uu,a,h),.06,6) for uu in(-u+.06,u-.06) for a in(a0+.06,a1-.06) for h in(h0+.06,h1-.06)])
        g=union([bx(1.1,.02,.42,-1.25,-.02),bx(1.1,-1.0,.42,-1.25,-.97),bx(.55,-.75,.3,-1.7,-1.0),rod(R(0,-.25,-1.6),R(0,-.25,-2.6),.3,14,.2)]);r.append(g if s==1 else g.mirror((1,0,0)))
    return csg.make('windshield_spacers',union(r),'rubber',col,MATS)
# ------------------------------------------------ wipers
def rbox(w,h,n=3,r=.35,base=0.):
    "rounded bar section, w wide, h high, standing on base"
    r=min(r,w*.49,h*.49);o=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        rr=r if sy>0 else r*.35
        for i in range(n+1):a=math.radians(a0+90*i/n);o.append((sx*(w/2-rr)+rr*math.cos(a),base+h/2+sy*(h/2-rr)+rr*math.sin(a)))
    return A_(o)
def bar(P,N,secs):
    "solid along P (N = up), secs: list of section outlines"
    P=A_(P);T=nz(np.gradient(P,axis=0));r=[]
    for p,t,n,s in zip(P,T,N,secs):x=nz(np.cross(t,n));u=np.cross(x,t);r.append(p+s[:,:1]*x+s[:,1:]*u)
    return csg.loft(r)
def wiper(px,tip,inner,lift=2.0):
    py=PIVY[px];v=(py-cowl_c(px)[0])/(cowl_c(px)[2]-cowl_c(px)[0]);pz=cowl_pt(px,v)[2];sn=cowl_n(px,.4);a,b=A_(tip,float),A_(inner,float);f=lambda s:G3(a+(b-a)*np.asarray(s,float)[...,None]);nn=lambda s:gn(*(a+(b-a)*np.asarray(s,float)[...,None]).T)
    L=np.linalg.norm(f(A_(1.))-f(A_(0.)));g=[];s=np.linspace(0,1,15);P=f(s);N=nn(s)
    J=lambda p,n,w,h,base,r=.12,k=1:[rbox(w,h,k,r,base)]*len(p)
    # rubber: thin lip on the glass, body, steel spine
    g+=[paint(bar(P,N,J(P,N,.13,.45,.03,.04)),'rubber'),paint(bar(P,N,J(P,N,.62,.34,.42,.1)),'rubber'),paint(bar(P,N,J(P,N,.72,.13,.72,.05)),'metalblk')]
    def yoke(s0,s1,top,wd,b0,drop=.0):
        q=np.linspace(s0,s1,9);k=1-(2*(q-s0)/(s1-s0)-1)**2;h=b0+(top-b0)*k**.8;p=f(q)+nn(q)*h[:,None];return paint(bar(p,nn(q),[rbox(wd*(.72+.28*kk),.24+.30*kk,1,.1) for kk in k]),'metalblk')
    def claw(s0,h0,h1):p=f(A_(s0));n=nn(A_([s0]))[0];t=nz(f(A_(s0+.01))-p);return paint(csg.prism([(-.35,-.46),(.35,-.46),(.35,.46),(-.35,.46)],h1-h0,p+n*h0,n,t,.06),'metalblk')
    g+=[yoke(.04,.42,1.35,.85,.86),yoke(.58,.96,1.35,.85,.86),yoke(.2,.8,2.25,1.0,1.42)];g+=[claw(q,.62,1.02) for q in(.05,.41,.59,.95)];g+=[claw(q,1.2,1.62) for q in(.225,.775)]
    # arm
    mid=f(A_(.5));mn=nn(A_([.5]))[0];C=mid+mn*2.75;S=A_([px,py,pz])+sn*1.15;d=C-S;n0=sn;u=nz(d-n0*(d@n0));K=[S-u*1.1,S,S+u*2.2,S+u*5+n0*.25]
    n2=nz(n0+mn);way=csg.spline([S+u*1.2,S+u*4.6+n0*.42,S+(C-S)*.40+n2*1.0,S+(C-S)*.72+n2*.85,C],5);k=np.linspace(0,1,len(way));up=nz(n0*(1-k)[:,None]+mn*k[:,None])
    wd=np.interp(k,[0,.12,.55,.62,.68,1],[2.5,2.35,1.55,1.3,.95,.85]);hh=np.interp(k,[0,.12,.55,.62,.68,1],[1.15,1.0,.75,.62,.3,.26]);bs=np.interp(k,[0,.6,.68,1],[-.55,-.4,-.05,-.05])
    g.append(paint(bar(way,up,[rbox(w,h,2,.38,b_) for w,h,b_ in zip(wd,hh,bs)]),'metalblk'))
    g.append(paint(csg.rev([(0,-1.2),(1.0,-1.2),(1.05,-.6),(1.38,-.5),(1.4,.3),(1.25,.5),(1.0,.55),(0,.55)],S,n0,28),'metalblk'))
    q=C+mn*0;x=nz(np.cross(b_:=nz(f(A_(.51))-f(A_(.49))),mn))
    g.append(paint(csg.hull(rod(q-x*.62-mn*.25,q+x*.62-mn*.25,.42,14),rod(q-x*.62-b_*.8-mn*.3,q+x*.62-b_*.8-mn*.3,.3,14),rod(q-x*.62+b_*.8-mn*.3,q+x*.62+b_*.8-mn*.3,.3,14)),'metalblk'))
    g.append(paint(rod(q-x*.72-mn*.25,q+x*.72-mn*.25,.17,12),'zinc'))
    g=[union(g)];g.append(csg.nut(S+n0*.55,n0,.62,.34,'zinc'));g.append(paint(rod(S-n0*2.3,S-n0*1.1,.55,18),'steel'))
    return union(g).simplify(.004)
def wipers():return csg.make('wiper_arms',union([wiper(-10.,(-62.3,88.0),(-20.5,71.6)),wiper(50.,(-4.5,69.9),(40.5,77.6))]),'metalblk',col,MATS,34)
OUT=[glass(),fr(),molding(),*cowl(),spacers(),wipers()]
# ------------------------------------------------ joints
J={}
def j(k,a,b,ty,at,d,size,src,by):J[k]=dict(a=a,b=b,type=ty,at=[round(float(c),2) for c in at],dir=[round(float(c),3) for c in nz(A_(d,float))],size=size,src=src,by=by)
_n=lambda x,y:gn(A_(float(x)),A_(float(y)))
j('windshield_frame.foot.d','body','windshield_frame','weld',FOOT[1][0],FOOT[1][1],6,'photo','weld');j('windshield_frame.foot.p','body','windshield_frame','weld',FOOT[0][0],FOOT[0][1],6,'photo','weld')
i=np.argmin(abs(GO[:,1]-104));q=offs(GO,-1.)[i]
for s,k in((1,'d'),(-1,'p')):p=G3([q[0]*s,q[1]])-_n(q[0]*s,q[1])*.97;j('windshield_glass.side.'+k,'windshield_frame','windshield_glass','face',p,_n(q[0]*s,q[1]),.8,'manual 776092721','itself')
q=offs(GO,-1.)[0];j('windshield_glass.top','windshield_frame','windshield_glass','face',G3(q)-_n(*q)*.97,_n(*q),.8,'manual 776092721','itself')
q=offs(GO,.4)[0];j('windshield_molding.top','windshield_frame','windshield_molding','plug',G3(q)-_n(*q)*.97,_n(*q),.7,'manual 776092721','itself');j('windshield_molding.lip','windshield_glass','windshield_molding','rest',G3(offs(GO,-.2)[0])+_n(*q)*.02,_n(*q),.5,'manual 776092721','rests')
for s,k in((1,'d'),(-1,'p')):
    y=yb(45.3);p=G3([45.3*s,y]);j('windshield_spacers.'+k,'body','windshield_spacers','plug',p-_n(45.3*s,y)*2.0,_n(45.3*s,y),.6,'manual 776090688','itself');j('windshield_spacers.glass.'+k,'windshield_spacers','windshield_glass','rest',p,(0,.85,.53),2.,'manual 776090688','rests')
for i,x in enumerate(SX):
    p=cowl_pt(x,SVV);n=cowl_n(x,SVV);j(f'cowl_grille.{i+1}','body','cowl_grille','face',p-n*1.25,n,2.2,'manual 671928588',['cowl_grille_screws']);j(f'cowl_grille_screws.{i+1}','body','cowl_grille_screws','thread',p-n*1.6,n,.44,'manual 671928588','itself')
    j(f'cowl_grille_screws.{i+1}.seat','cowl_grille','cowl_grille_screws','rest',p-n*.95,n,1.2,'manual 671928588','rests');j(f'cowl_caps.{i+1}','cowl_grille','cowl_caps','plug',p,n,1.6,'manual 671928588','itself')
for x,k in((-10.,'p'),(50.,'d')):
    n=cowl_n(x,.4);y=PIVY[x];c=cowl_c(x);p=A_([x,y,cowl_pt(x,(y-c[0])/(c[2]-c[0]))[2]]);j('wiper_arms.'+k,'body','wiper_arms','bore',p-n*1.0,n,1.1,'photo p3, p12','itself')
json.dump(J,open('/tmp/w/s2/wshield.json','w'),indent=1)
tot=0
for o in OUT:
    t=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=t;v=np.array([p.co for p in o.data.vertices]);print(o.name,t,v.min(0).round(1),v.max(0).round(1))
print('total',tot,'joints',len(J));bpy.data.libraries.write('/tmp/w/s2/wshield.blend',set(OUT),fake_user=True)
