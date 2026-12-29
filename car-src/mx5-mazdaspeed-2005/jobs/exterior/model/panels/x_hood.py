"""hood with hinges, striker, rubber stops, washer nozzles. Writes /tmp/w/s2/hood.blend and hood.json.   Run: python3 /tmp/w/s2/x_hood.py
cm; x driver's side, y rearward, z up. The hood is one closed sheet built as a half and mirrored: outer skin (shell.body_z trimmed on the seams), hemmed edge 0.6 thick,
inner frame whose lower face lies depth(x,y) under the skin, openings through which the underside of the outer sheet shows. Normals come from the surfaces."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_hood/model']
from base import *
import csg,shell_build as shell,nose
from flank import w as cary,inv as bldy      # build frame <-> car, along y
import numpy as np
from csg import M,rod,union,paint,cs,rev
from manifold3d import CrossSection as CS,JoinType
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import RectBivariateSpline,RBFInterpolator,CubicSpline
mat('paint',(88,87,97),.30,.6,coat=1)
OUT='/tmp/w/s2/hood';R_=.3;GAP=.2;HEM=2*R_;SK=.25                     # edge radius, gap to the seam, hem, wall
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
unit=lambda v:v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def arc(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def res(p,step):p=np.asarray(p,float);s=arc(p);n=max(2,int(round(s[-1]/step))+1);return CubicSpline(s,p)(np.linspace(0,s[-1],n))
def resa(p,step,ang=.11,lo=.3):
    """evenly spaced, closer where the line bends"""
    p=np.asarray(p,float);s=arc(p);n=int(s[-1]/.05);q=np.stack([np.interp(np.linspace(0,s[-1],n),s,p[:,i]) for i in range(p.shape[1])],1);t=unit(np.gradient(q,axis=0));t=np.stack([np.convolve(np.pad(t[:,i],6,'edge'),np.ones(13)/13,'valid') for i in range(t.shape[1])],1)
    k=np.linalg.norm(np.gradient(t,axis=0),axis=1)/(s[-1]/(n-1));w=np.clip(k/ang,1/step,1/lo)
    for _ in range(16):w=np.convolve(np.pad(w,3,'edge'),np.ones(7)/7,'valid')
    c=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)];m=int(round(c[-1]*s[-1]/(n-1)))+1;x=np.interp(np.linspace(0,c[-1],max(3,m)),c,np.arange(n));i=np.arange(n);o=np.stack([np.interp(x,i,q[:,j]) for j in range(p.shape[1])],1);o[0],o[-1]=p[0],p[-1];return o
def segd(q,l,closed=True):
    q=np.atleast_2d(np.asarray(q,float));l=np.asarray(l,float);b=np.roll(l,-1,0) if closed else l[1:];a=l if closed else l[:-1];e=b-a;L=np.maximum((e*e).sum(1),1e-18);D=[]
    for i in range(0,len(q),2000):w=q[i:i+2000,None]-a;t=np.clip((w*e).sum(-1)/L,0,1);D.append(np.linalg.norm(w-t[...,None]*e,axis=-1).min(1))
    return np.concatenate(D)
def isin(q,l):
    q=np.atleast_2d(np.asarray(q,float));a=np.asarray(l,float);b=np.roll(a,-1,0);o=[]
    for i in range(0,len(q),2000):
        x,y=q[i:i+2000,:1],q[i:i+2000,1:];k=(a[:,1]>y)!=(b[:,1]>y);dy=np.where(b[:,1]==a[:,1],1,b[:,1]-a[:,1]);o.append(((k&(x<(b[:,0]-a[:,0])*(y-a[:,1])/dy+a[:,0])).sum(1)%2)==1)
    return np.concatenate(o)
def ccw(l):b=np.roll(l,-1,0);return (l[:,0]*b[:,1]-l[:,1]*b[:,0]).sum()>0
def cs2(l):l=np.asarray(l,float);l=l if ccw(l) else l[::-1];return CS([l.tolist()])
def big(c):return max((np.array(q) for q in c.to_polygons()),key=lambda q:abs((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum()))
def offs(l,d,n=96):return big(cs2(l).offset(d,JoinType.Round,2,n))
def soften(l,r,n=96):return big(cs2(l).offset(-r,JoinType.Round,2,n).offset(r,JoinType.Round,2,n))
def soften2(l,r,n=96):return big(cs2(l).offset(r,JoinType.Round,2,n).offset(-r,JoinType.Round,2,n))
def half(l):
    """driver's half of a loop that is symmetric: from the middle line round to the middle line, first and last point on x 0"""
    l=np.asarray(l,float);l=l if ccw(l) else l[::-1];i=[k for k in range(len(l)) if l[k-1,0]<=0<l[k,0]][0];l=np.roll(l,-i,0);j=np.where(l[:,0]<=0)[0][0];a=l[-1]+(l[0]-l[-1])*(-l[-1,0]/(l[0,0]-l[-1,0]));b=l[j-1]+(l[j]-l[j-1])*(l[j-1,0]/(l[j-1,0]-l[j,0]));q=np.vstack([a,l[:j],b]);q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-4]];q[[0,-1],0]=0;return q
# ------------------------------------------------------------------ skin: z(x, y)
hs=nose.car(nose.curve('hoodseam'));hs=hs[np.argsort(hs[:,0])];la=nose.car(nose.curve('lamp'))
gx,gy=np.arange(0,69,.75),np.arange(-56,87,.75);G=shell.body_z(*np.meshgrid(gx,gy,indexing='ij'))
# the front edge is flush with the bumper cover: a soft correction that dies out 25 cm behind it (0.7 at the most, at the lamp's tip)
e=hs[::4];v=e[:,2]-shell.body_z(e[:,0],e[:,1]);far=np.array([(x,y) for x in range(0,72,6) for y in range(-24,90,8)]+[(x,y) for x,y in la[(la[:,0]>45)&(la[:,1]>-46)&(la[:,2]>-14)][::3,:2]],float)
q=np.vstack([e[:,:2],far]);w_=np.r_[v,0*far[:,0]];m_=q[:,0]>.1;rb=RBFInterpolator(np.vstack([q,q[m_]*[-1,1]]),np.r_[w_,w_[m_]],kernel='cubic',smoothing=.02)
G=G+rb(np.stack(np.meshgrid(gx,gy,indexing='ij'),-1).reshape(-1,2)).reshape(G.shape)
_Z=RectBivariateSpline(np.r_[-gx[:0:-1],gx],gy,np.vstack([G[:0:-1],G]),kx=3,ky=3,s=0)
def zs(x,y):return _Z.ev(x,y)
def grad(f,x,y,h=.03):return (f(x+h,y)-f(x-h,y))/2/h,(f(x,y+h)-f(x,y-h))/2/h
def nrm(f,q):a,b=grad(f,q[:,0],q[:,1]);n=np.c_[-a,-b,0*a+1];n[np.abs(q[:,0])<1e-9,0]=0;return unit(n)
def on(q):return np.c_[q[:,:2],zs(q[:,0],q[:,1])]
cosn=lambda x,y:(lambda g:1/np.sqrt(1+g[0]**2+g[1]**2))(grad(zs,x,y))
# ------------------------------------------------------------------ outline
T=np.array([37.2,-48.85])                                             # corner beside the lamp's inner tip
fr_=hs[hs[:,0]<34][:,:2];k=T-hs[-1,:2];fr_=np.vstack([fr_,hs[(hs[:,0]>=34)&(hs[:,0]<36)][:,:2],T])
lm=la[(la[:,2]>-15.5)&(la[:,1]<-25)&(la[:,0]>39)][:,:2];lm=lm[np.argsort(lm[:,0])];lm=lm[(lm[:,0]>43)&(lm[:,0]<62.4)]
lm=lm[lm[:,0]>44.3];d_=lm[1]-lm[0];h_=lm[0,0]-T[0];u_=np.linspace(0,1,12)[:-1]          # from the corner in one even bend onto the lamp's edge
lm=np.vstack([np.c_[T[0]+h_*u_,T[1]*(2*u_**3-3*u_**2+1)+.27*h_*(u_**3-2*u_**2+u_)+lm[0,1]*(3*u_**2-2*u_**3)+d_[1]/d_[0]*h_*(u_**3-u_**2)],lm,shell.C['hoodfender'][0,:2]])
sd=shell.C['hoodfender'][:,:2];rr=shell.C['hoodrear'][:,:2]
def pull(l,mid=None):
    """seam -> line where the skin ends and the rounding starts; on the skin, measured across the gap"""
    q=res(l,.8);p=on(q);n=nrm(zs,q);t=np.gradient(p,axis=0)
    if mid is not None:t[mid]=[np.sign(t[mid][0]),0,0]
    c=unit(np.cross(unit(t),n));c_=p-c*(GAP+R_);x=lambda a,b:b+unit((b-a)[None])[0]*3
    c_=c_[:,:2];o=[c_] if mid==0 else [x(c_[1],c_[0])[None],c_];return np.vstack(o+([] if mid==-1 else [x(c_[-2],c_[-1])[None]]))
def meet(a,b):
    best=None
    for i in range(len(a)-1):
        u=a[i+1]-a[i]
        for j in range(len(b)-1):
            w=b[j+1]-b[j];de=u[0]*w[1]-u[1]*w[0]
            if abs(de)<1e-12:continue
            d=b[j]-a[i];t=(d[0]*w[1]-d[1]*w[0])/de;s=(d[0]*u[1]-d[1]*u[0])/de
            if 0<=t<=1 and 0<=s<=1:best=best or (np.vstack([a[:i+1],a[i]+u*t]),np.vstack([a[i]+u*t,b[j+1:]]))
    assert best,'chains do not meet';return best
fr_,lm,sd,rr=pull(fr_,0),pull(lm),pull(sd),pull(rr,-1);fr_,lm=meet(fr_,lm);lm,sd=meet(lm,sd);sd,rr=meet(sd,rr)
E=np.vstack([fr_[:-1],lm[:-1],sd[:-1],rr]);E[[0,-1],0]=0;full=np.vstack([E,E[-2:0:-1]*[-1,1]]);E=resa(half(soften(full,.55)),2.7,.085,.24)
FULL=np.vstack([E,E[-2:0:-1]*[-1,1]])
# ------------------------------------------------------------------ the shell has cross waves of up to 1 cm in the middle of the hood (its curvature changes sign six times from front to rear):
# the same edges, but the evenest sheet between them (least change of curvature), so the highlights run clean
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
def fair(lin,ledge,ly=1.,lx=1.,s=1.5):
    ax=np.arange(-69,69+.1,s);ay=np.arange(-57,87+.1,s);nx,ny=len(ax),len(ay);I=lambda i,j:i*ny+j
    def bil(q):
        u=(q[:,0]-ax[0])/s;v=(q[:,1]-ay[0])/s;i=np.floor(u).astype(int);j=np.floor(v).astype(int);a,b=u-i,v-j;r=np.arange(len(q))
        # cubic (Catmull) weights so a curved sheet is met
        c=lambda t:np.stack([-.5*t**3+t*t-.5*t,1.5*t**3-2.5*t*t+1,-1.5*t**3+2*t*t+.5*t,.5*t**3-.5*t*t],1);ca,cb=c(a),c(b);R=[];Cc=[];Vv=[]
        for m in range(4):
            for n in range(4):R.append(r);Cc.append(I(i+m-1,j+n-1));Vv.append(ca[:,m]*cb[:,n])
        return coo_matrix((np.concatenate(Vv),(np.concatenate(R),np.concatenate(Cc))),(len(q),nx*ny)).tocsr()
    x,y=np.meshgrid(ax,ay,indexing='ij');q=np.c_[x.ravel(),y.ravel()];q=q[isin(q,FULL)]
    ed=np.vstack([resa(E,1.,.3,.5)]);ed=np.vstack([ed,ed*[-1,1]])
    A1,A2=bil(q),bil(ed);ii,jj=np.meshgrid(np.arange(nx),np.arange(ny),indexing='ij');idx=I(ii,jj)
    def diff(st,m):   # st list of (di,dj,c)
        i0,i1=max(0,-min(a for a,_,_ in st)),nx-max(0,max(a for a,_,_ in st));j0,j1=max(0,-min(b for _,b,_ in st)),ny-max(0,max(b for _,b,_ in st));base=idx[i0:i1,j0:j1].ravel();r=np.arange(len(base))
        return coo_matrix((np.concatenate([np.full(len(r),c) for _,_,c in st]),(np.tile(r,len(st)),np.concatenate([base+a*ny+b for a,b,_ in st]))),(len(r),nx*ny)).tocsr()*m
    D=[diff([(0,0,-1),(1,0,3),(2,0,-3),(3,0,1)],lx),diff([(0,0,-1),(0,1,3),(0,2,-3),(0,3,1)],ly),diff([(0,0,1),(1,0,-2),(2,0,1),(0,1,-1),(1,1,2),(2,1,-1)],1.7),diff([(0,0,1),(0,1,-2),(0,2,1),(1,0,-1),(1,1,2),(1,2,-1)],1.7)]
    W=diags(np.where((np.abs(ed[:,0])>34.5)&(np.abs(ed[:,0])<54)&(ed[:,1]<0),.002,1.)*ledge);H=A1.T@A1*lin+A2.T@W@A2+sum(d.T@d for d in D);b=A1.T@zs(q[:,0],q[:,1])*lin+A2.T@W@zs(ed[:,0],ed[:,1])
    g=spsolve(H.tocsc(),b).reshape(nx,ny);f=RectBivariateSpline(ax,ay,(g+g[::-1])/2,kx=3,ky=3,s=0).ev;d=f(q[:,0],q[:,1])-zs(q[:,0],q[:,1]);e=f(ed[:,0],ed[:,1])-zs(ed[:,0],ed[:,1]);k=np.abs(e).argmax();k2=np.abs(d).argmax()
    print('fair skin, off the shell:',lin,ledge,'in rms %.3f max %.3f'%(d.std(),np.abs(d).max()),q[k2],'edge rms %.3f max %.3f'%(e.std(),np.abs(e).max()),ed[k].round(1));return f
_f=fair(.00003,.12,3.,.6);print('at (36,33) shell',zs(36.,33.).round(2),'fair',_f(36.,33.).round(2))
# the raised middle of the photos (p12, main, p3): |x| < 28, fading out in front of the cowl and towards the nose
def zs(x,y):return _f(x,y)+.9*np.exp(-(np.asarray(x)/17.)**2)*sst((np.asarray(y)+50)/52)*(1-sst((np.asarray(y)-14)/38))
# ------------------------------------------------------------------ inner frame: openings (corner points, driver's side or whole)
def sym(l):l=np.array(l,float);return np.vstack([l,l[::-1]*[-1,1]])
OPN=[(sym([(0,-37.5),(10.6,-37),(11.4,12.2),(0,12.2)]),3.4),(sym([(0,20.8),(11.6,20.8),(13.6,46.5),(0,48.6)]),3.4),
     ([(19.4,-36.2),(37.5,-34.4),(49.4,-24.6),(50.6,-20.6),(19.6,-24.4)],2.6),([(19.7,-15.9),(54,-10.4),(55.6,12.2),(19.9,12.2)],3.4),([(20.1,20.8),(56,20.8),(56.8,46.6),(38,50.3),(22,49.4)],3.4)]
OP=[]
for l,r in OPN:
    l=np.array(l,float);l=np.vstack([a+(b-a)*np.linspace(0,1,9)[:-1,None] for a,b in zip(l,np.roll(l,-1,0))]);l=l+np.c_[.0011*(l[:,1]-6)**2*np.clip(l[:,0]/12,-1,1),.0011*l[:,0]**2*np.clip(l[:,1]/40,-.25,1)];l=soften(l,r);w=abs(l[:,0].min()+l[:,0].max())<.1
    if w:l=resa(half(l),3.2,.33,.5)
    else:i=int(l[:,1].argmin());l=np.roll(l,-i,0);l=resa(np.vstack([l,l[:1]]),3.2,.33,.5)[:-1]
    OP.append((l,w))
opf=lambda a:np.vstack([a[0],a[0][-2:0:-1]*[-1,1]]) if a[1] else a[0]
DM=lambda x,y:2.4-1.15*sst((np.abs(x)-20)/14)*sst((-20-y)/16)-.5*sst((y-12)/12)
DM0=DM;RL=lambda x,y:sst((np.abs(x)-21)/7)*sst((50-np.abs(x))/8)*sst((-35.5-y)/6.5)      # one flat relief over the headlamp's tab and its inner ribs
DM=lambda x,y:DM0(x,y)*(1-RL(x,y))+.68*RL(x,y)
STR=np.array([0,-44.6]);STOP=np.array([54.5,float(bldy(-20.8))]);BOSS=-6.3;ZPAD=-4.75;HB=np.array([[58.,55.5],[58.,65.0]]);NZ=np.array([14.,56.9])
def boxd(q,c,hx,hy,r):d=np.maximum(np.abs(np.c_[np.abs(q[:,0])-c[0],q[:,1]-c[1]])-[hx-r,hy-r],0);return np.hypot(d[:,0],d[:,1])-r
PADS=[(STR,5.0,2.5,1.2,2.1),(STOP,1.35,1.35,1.3,None),(HB.mean(0),3.1,7.9,1.2,1.7)]       # middle, half sizes, corner radius, depth: flat for the parts that bolt on
PL=[]
for c,hx,hy,r,d in PADS:
    if d is None:PL.append(np.array([0,0,ZPAD]));print('level pad',c,'under the skin',(zs(*(c+np.array([[0,0],[1,1],[1,-1],[-1,1],[-1,-1]])).T)-ZPAD).round(2));continue
    g=np.array([(c[0]+a*hx*.8,c[1]+b*hy*.9) for a in np.linspace(-1,1,5) for b in np.linspace(-1,1,5)]);z=zs(g[:,0],g[:,1])-d/cosn(g[:,0],g[:,1]);A=np.c_[g-c,np.ones(len(g))]
    if c[0]==0:A[:,0]=0
    s=np.linalg.lstsq(A,z,rcond=None)[0];print('pad',c,'plane',s.round(3),'off by',np.abs(A@s-z).max().round(3));PL.append(s)
LIPX,LIPZ=np.array([(0,6.7),(30,5.6),(55,4.5),(66,3.4)]).T              # lip of the cowl, the higher of its two sides; it stands at y 50.8 .. 54 (car)
def zl(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);sh=np.broadcast(x,y).shape;x,y=np.broadcast_to(x,sh).ravel(),np.broadcast_to(y,sh).ravel();q=np.c_[np.abs(x),y]
    d1=segd(q,FULL);d2=np.min([segd(q,opf(a)) for a in OP],axis=0);D=DM(x,y);k=sst((np.abs(x)-52)/6)*sst((y+25)/5)*sst((56-y)/6);A=HEM+(D-HEM)*sst((d1-1.3-1.9*k)/2.3)      # k: along the fender's flange and its bolts the hem stays thin further in
    B=.95+(D-.95)*sst((d2-1.0)/2.0);z=zs(x,y)-np.minimum(A,B)/cosn(x,y)
    for (c,hx,hy,r,_),s in zip(PADS,PL):
        w=1-sst(boxd(q,c,hx,hy,r)/1.1);z=z+((q[:,0]-c[0])*s[0]+(y-c[1])*s[1]+s[2]-z)*w
    yc=cary(y);a=np.interp(np.abs(x),LIPX,LIPZ)+.68-z;b=.12;z=z+sst((yc-46.5)/3.2)*sst((55.2-yc)/.9)*b*np.log1p(np.exp(np.clip(a/b,-30,30)))
    return z.reshape(sh)
def padn(i,sx=1):s=PL[i];return -unit(np.array([-s[0]*sx,-s[1],1.]))          # direction down out of the pad
# ------------------------------------------------------------------ sheet collector
P=[];N_=[];F=[];B=[];K=0
def add_(p,n,f):
    global K
    P.append(np.asarray(p,float));N_.append(unit(np.asarray(n,float)));F.extend(tuple(a+K for a in t) for t in f);B.extend([len(P)]*len(f));K+=len(p)
def grid(Pg,Ng,closed=False):
    a,b,_=Pg.shape;f=[]
    for i in range(a-1):
        for j in range(b if closed else b-1):
            k=(j+1)%b;q=(i*b+j,i*b+k,(i+1)*b+k,(i+1)*b+j);d1=np.linalg.norm(Pg.reshape(-1,3)[q[0]]-Pg.reshape(-1,3)[q[2]]);d2=np.linalg.norm(Pg.reshape(-1,3)[q[1]]-Pg.reshape(-1,3)[q[3]])
            f+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if d1<=d2 else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]
    add_(Pg.reshape(-1,3),Ng.reshape(-1,3),f)
def cdt(loops,pts,lines=(),near=.4):
    P_=[];E_=[]
    for l in loops:b=len(P_);P_+=[tuple(q) for q in l];E_+=[(b+i,b+(i+1)%len(l)) for i in range(len(l))]
    ing=lambda q:isin(q,loops[0])&~np.any([isin(q,l) for l in loops[1:]]+[np.zeros(len(q),bool)],axis=0);safe=lambda q:ing(q)&np.all([segd(q,l)>near for l in loops],axis=0)
    for l in lines:
        l=np.asarray(l);l=l[(l[:,0]==0)|(l[:,0]>.5)];ok=safe(l)
        for e_ in(0,-1):ok[e_]|=l[e_,0]==0 and np.abs(np.asarray(loops[0])-l[e_]).sum(1).min()<1e-7
        b=len(P_);ix=np.cumsum(ok)-1;P_+=[tuple(q) for q in l[ok]];E_+=[(b+ix[i],b+ix[i+1]) for i in range(len(l)-1) if ok[i] and ok[i+1] and not (len(loops)>1 and np.any([isin(l[i]+(l[i+1]-l[i])*np.linspace(.05,.95,12)[:,None],h) for h in loops[1:]]))]
    pts=np.asarray(pts,float);pts=pts[safe(pts)]
    if len(lines) and len(pts):pts=pts[np.min([segd(pts,l,False) for l in lines],axis=0)>near]
    P_+=[tuple(q) for q in pts];v,_,f,_,_,_=delaunay_2d_cdt([V(q) for q in P_],E_,[],0,1e-6);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f]);f=f[ing(v[f].mean(1))];a=v[f];b,c=a[:,1]-a[:,0],a[:,2]-a[:,0];return v,f[np.abs(b[:,0]*c[:,1]-b[:,1]*c[:,0])>1e-10]
def circ(c,r,n=14):a=np.arange(n)*2*math.pi/n+.1;return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
def tri(s,x1,y0,y1):return np.array([(x+(s/2 if j%2 else 0),y) for j,y in enumerate(np.arange(y0,y1,s*.88)) for x in np.arange(s,x1,s)])
def midline(y0,y1,s,ln=()):
    k=sorted({float(l[e_,1]) for l in ln for e_ in(0,-1) if l[e_,0]==0 and min(y0,y1)+.05<l[e_,1]<max(y0,y1)-.05});k=[min(y0,y1)]+k+[max(y0,y1)];o=[]
    for a,b in zip(k,k[1:]):n=max(1,int(round((b-a)/s)));o+=[a+(b-a)*i/n for i in range(n)]
    o=o[1:] if y1>y0 else o[:0:-1];return np.c_[np.zeros(len(o)),o]
def ring(l,h,s):
    """closed or half line h inside the outline (or outside a hole), with points s apart"""
    return res(l,s) if 0 else l
nz=circ(NZ,.55,14)
def cutx0(l):return l
# outer skin
ln=[]
for d in(1.0,):
    l=resa(half(offs(FULL,-d)),2.7,.15,.5);ln.append(l)
v,f=cdt([np.vstack([E,midline(E[-1,1],E[0,1],3.5,ln)]),nz],tri(3.8,70,-56,90),ln,near=1.);add_(on(v),nrm(zs,v),f)
# hem: half round, then the flange that runs into the inner frame
p=on(E);n=nrm(zs,E);t=np.gradient(p,axis=0);t[0]=[1,0,0];t[-1]=[-1,0,0];c=unit(np.cross(unit(t),n));A=np.linspace(0,math.pi,7);cen=p-R_*n
Pg=np.array([cen+R_*(math.cos(a)*n+math.sin(a)*c) for a in A]);grid(Pg,np.array([math.cos(a)*n+math.sin(a)*c for a in A]));bot=Pg[-1]
# inner frame, lower face
hol=[(NZ,.55),(HB[0],.42),(HB[1],.42),(np.array([3.4,STR[1]]),.42),(STOP,.42)]
OV=[((48.,-33.5),1.1,.45,.72),((20.,-41.6),1.3,.5,0),((15.4,16.5),.9,.9,0),((41,58.),1.5,.55,.28),((23.,56.8),1.5,.55,.17),((15.3,-20.2),.9,.9,0)]   # blind openings: middle, half sizes, turn
def oval(o):(x,y),a,b,g=o;r=min(a,b);k=circ((0,0),r,12);k=k+np.sign(k)*[a-r,b-r];cg,sg=math.cos(g),math.sin(g);return k@np.array([[cg,sg],[-sg,cg]])+[x,y]
HL=[nz]+[circ(c,r,10) for c,r in hol[1:]];BL=[oval(o) for o in OV]
bl=np.c_[bot[:,:2]];bl[[0,-1],0]=0
cent=sorted([(a[0][0,1],a[0][-1,1],a[0]) for a in OP if a[1]],key=lambda q:q[0])
def outer_loop(chain,ops,s):
    """half outline: the chain from front middle to rear middle, then down the middle line round the openings that cross it"""
    o=[chain];y=chain[-1,1]
    for y0,y1,l in ops[::-1]:o+=[midline(y,y1,s,ln),l[::-1]];y=y0
    return np.vstack(o+[midline(y,chain[0,1],s,ln)])
ln=[]
for d in(1.3,2.1,3.1,4.3,5.6):ln.append(resa(half(offs(FULL,-d)),3.8,.2,.6))
for a in OP:
    for d in(1.0,1.65,2.35,3.0):l=offs(opf(a),d);ln.append(resa(half(l),3.8,.36,.6) if a[1] else resa(np.vstack([l,l[:1]]),3.8,.36,.6))
for (c,hx,hy,r,_) in PADS:
    for d in(0,.55,1.1):
        l=offs(np.array([(c[0]-hx+r,c[1]-hy+r),(c[0]+hx-r,c[1]-hy+r),(c[0]+hx-r,c[1]+hy-r),(c[0]-hx+r,c[1]+hy-r)]),r+d);ln.append(resa(half(l),3.4,.5,.6) if c[0]==0 else resa(np.vstack([l,l[:1]]),3.4,.5,.6))

def denser(l):                                                       # short steps where a line passes the nozzle's hole
    o=[l[:1]]
    for a,b in zip(l,l[1:]):n=6 if segd(NZ[None],np.array([a,b]),False)[0]<2.5 else 1;o.append(a+(b-a)*np.arange(1,n+1)[:,None]/n)
    return np.vstack(o)
ln=[denser(l) for l in ln];g_=circ(NZ,.9,14);ln.append(np.vstack([g_,g_[:1]]));LO=outer_loop(bl,cent,3.);v,f=cdt([LO]+[a[0] for a in OP if not a[1]]+HL+BL,tri(4.7,70,-56,90),ln,near=.3)
z=zl(v[:,0],v[:,1]);n=-nrm(zl,v);from_=np.linalg.norm(v[:,None]-bl[None],axis=-1);j=from_.argmin(1);m_=from_.min(1)<1e-4;z[m_]=bot[j[m_],2];n[m_]=-nrm(zs,E)[j[m_]];n[np.abs(v[:,0])<1e-9,0]=0;add_(np.c_[v,z],n,f)
# openings: sheet edge, then in under the frame and up to the outer sheet; the outer sheet's underside
und=lambda q,d:np.c_[q,zs(q[:,0],q[:,1])-d/cosn(q[:,0],q[:,1])]
backs=[]
for l,w in OP:
    fl_=opf((l,w));t=np.gradient(l,axis=0) if w else np.roll(l,-1,0)-np.roll(l,1,0)
    if w:t[0]=[1,0];t[-1]=[-1,0]
    if not ccw(fl_):t=-t
    c=unit(np.c_[t[:,1],-t[:,0]]);o=l+c*.9                            # c points into the frame
    nd=-nrm(zs,l);c3=np.c_[c,0*c[:,0]];rows=[np.c_[l,zl(l[:,0],l[:,1])],und(l-c*.09,.81),und(l,.68)];grid(np.array(rows),np.array([nd,-c3,-nd]),not w)
    grid(np.array([rows[-1],und(o,.68)]),np.array([-nd,-nd]),not w);grid(np.array([und(o,.68),und(o,SK)]),np.array([-c3,-c3]),not w)
    a=o if w else None;lp=np.vstack([o,midline(o[-1,1],o[0,1],3.4)]) if w else o;v,f=cdt([lp],tri(4.6,70,-56,90),near=1.0);add_(und(v,SK),-nrm(zs,v),f)
# holes: nozzle right through, the others end inside the frame
def tube(l,z0,z1,cap):
    c=l.mean(0);n=np.c_[c-l,0*l[:,0]];grid(np.array([np.c_[l,z0],np.c_[l,z1]]),np.array([n,n]),True)
    if cap:add_(np.c_[l,z1],np.tile([0,0,-1.],(len(l),1)),[(0,i,i+1) for i in range(1,len(l)-1)])
tube(nz,zs(*nz.T),zl(*nz.T),False)
for l in HL[1:]+BL:z0=zl(*l.T);tube(l,z0,z0+min(.9,(zs(*l.T)-z0).min()-.33),True)
# ------------------------------------------------------------------ mirror, weld, mesh
p=np.vstack(P);n=np.vstack(N_);F=np.array(F);k=len(p);mir=np.array([-1,1,1]);p[np.abs(p[:,0])<1e-3,0]=0;p=np.vstack([p,p*mir]);n=np.vstack([n,n*mir]);F=np.vstack([F,F+k]);B=np.r_[B,np.array(B)+1000]
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
q=cKDTree(p).query_pairs(2e-3,output_type='ndarray');kn,w=connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),)*2),False);X=np.zeros((kn,3));np.add.at(X,w,p);X/=np.bincount(w)[:,None]
g=w[F];ok=(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2]);F,g,B=F[ok],g[ok],B[ok];fn=np.cross(X[g[:,1]]-X[g[:,0]],X[g[:,2]]-X[g[:,0]]);_,bi=np.unique(B,return_inverse=True);fl_=(np.bincount(bi,(fn*n[F].sum(1)).sum(1))<0)[bi];F[fl_]=F[fl_][:,::-1];g[fl_]=g[fl_][:,::-1];ns=n[F]
ed={}
for i,t in enumerate(g):
    for a in range(3):ed.setdefault((min(t[a],t[(a+1)%3]),max(t[a],t[(a+1)%3])),[]).append((i,a,t[a]<t[(a+1)%3]))
bad=[k_ for k_,v_ in ed.items() if len(v_)!=2 or v_[0][2]==v_[1][2]];print('open, multiple or twisted edges',len(bad),[X[a].round(1).tolist() for a,b in bad[:8]])
me=bpy.data.meshes.new('hood');me.from_pydata(X.tolist(),[],g.tolist());me.materials.append(MATS['paint']);me.polygons.foreach_set('use_smooth',[True]*len(g))
sharp=[]
for e_ in me.edges:
    v_=ed[tuple(sorted(e_.vertices))];s=len(v_)!=2
    if not s:
        (i,_,_),(j,_,_)=v_
        for vv in e_.vertices:s|=ns[i][list(g[i]).index(vv)]@ns[j][list(g[j]).index(vv)]<.9994
    sharp.append(bool(s))
me.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',sharp)
gn=np.array([q.normal for q in me.polygons]);print('faces far from their normals',int(((gn*unit(ns.mean(1))).sum(1)<.6).sum()))
uv=me.uv_layers.new(name='UVMap')
for q in me.polygons:
    for l_ in q.loop_indices:c_=me.vertices[me.loops[l_].vertex_index].co;uv.data[l_].uv=(c_[0]*.1,c_[1]*.1)
me.normals_split_custom_set([tuple(x) for x in ns.reshape(-1,3)]);assert not me.validate(verbose=True)
ob=bpy.data.objects.new('hood',me);lib.col.objects.link(ob);O=[ob]
print('hood triangles',len(g),'pieces',connected_components(coo_matrix((np.ones(3*len(g)),(g.ravel(),np.roll(g,1,1).ravel())),(kn,)*2),False)[0],'box',X.min(0).round(2),X.max(0).round(2))
# ------------------------------------------------------------------ parts on the hood
def weighted(ob,ang=38):
    me=ob.data;n=len(me.polygons);N=np.empty(n*3);me.polygons.foreach_get('normal',N);N=N.reshape(-1,3);A=np.empty(n);me.polygons.foreach_get('area',A);vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);fi=np.repeat(np.arange(n),3);at=[[] for _ in me.vertices]
    for l,v in enumerate(vi):at[v].append(l)
    out=np.empty((len(vi),3));c=math.cos(math.radians(ang))
    for ls in at:
        if ls:f=fi[ls];nn=N[f];q=((nn@nn.T>c)*A[f][None])@nn;out[ls]=unit(q)
    me.polygons.foreach_set('use_smooth',[True]*n);me.normals_split_custom_set(out.tolist())
def add(name,g,m,ang=38):
    ob=csg.make(name,g.simplify(1e-3),m,lib.col,MATS,ang);weighted(ob,ang);O.append(ob);print(name,len(ob.data.polygons),'box',np.array(ob.bound_box).min(0).round(2),np.array(ob.bound_box).max(0).round(2));return ob
mirr=lambda g:g.mirror((1,0,0));pair=lambda g:union([g,mirr(g)])
def pad3(i,x,y):s=PL[i];c=PADS[i][0];return np.array([x,y,(x-c[0])*s[0]+(y-c[1])*s[1]+s[2]])
def slab(poly,h,p,d,up,bev=.07):return csg.prism(poly,h,p,d,up,bev)
def bolt(p,d,r=.62,L=1.):p=np.array(p,float);d=np.array(d,float);q=lambda h:p+d*h;return paint(union([rod(q(0),q(.12),r*1.36,18),rod(q(.12),q(.24),r*1.36,18,r*1.0),rod(q(.05),q(.72),r,6),rod(q(.72),q(.8),r,6,r*.84),rod(q(-L),q(.05),.36,10)])-rod(q(.7),q(1),r*.5,12),'zinc')
J={}
def joint(k,a,b,ty,at,dr,size,by,src):
    for s,x in((1,'d'),(-1,'p')):
        if s<0 and abs(at[0])<1e-6:continue
        J[k.replace('*',x) if abs(at[0])>1e-6 else k]=dict(a=a,b=b,type=ty,at=[round(float(at[0])*s,3),round(float(at[1]),3),round(float(at[2]),3)],dir=[round(float(dr[0])*s,3),round(float(dr[1]),3),round(float(dr[2]),3)],size=size,src=src,by=by)
rnd=lambda c,r:c.offset(-r,JoinType.Round,2,12).offset(r,JoinType.Round,2,12)
box2=lambda x0,y0,x1,y1:CS.square((x1-x0,y1-y0)).translate((x0,y0))
def flat(c,h,p,d,up,b=.07):return slab(max(c.to_polygons(),key=len),h,p,d,up,b)
# --- hinges: arm under the hood, pin, foot on the body
dn=padn(2);TH=.35;PIV=np.array([61.0,73.2,2.9]);ZF=0.0;up_=unit(np.array([0,1,PL[2][1]])[None])[0];ac=unit(np.cross(dn,up_)[None])[0]     # ac: across, on the pad
o=pad3(2,58,61);s=np.sign(ac[0]);u=lambda y:(y-61)/up_[1]
L0,L1=u(53.2),u(69.5)
arm=flat(rnd(box2(L0,-2.5,L1,3.0),.9) if s>0 else rnd(box2(L0,-3.0,L1,2.5),.9),TH,o,dn,up_)
wx=60.65;ztop=lambda y:pad3(2,wx,y)[2]                                # upright web of the arm, x 60.65 .. 61.0
w=[(54.4,ztop(54.4)-.10),(69.3,ztop(69.3)-.10),(72.3,ztop(69.3)-.35)]+[(PIV[1]+1.25*math.cos(a),PIV[2]+1.25*math.sin(a)) for a in np.linspace(.75,-2.2,8)]+[(68.4,ztop(68)-1.75),(56.0,ztop(56)-1.45)]
web=flat(rnd(cs(w),.35),TH,(wx,0,0),(1,0,0),(0,1,0))
bead=csg.hull(*[csg.ball((wx+.02,y,ztop(y)-TH-.02),.16,10) for y in(54.6,69.0)])
arm=union([arm,web,bead])
foot=flat(rnd(box2(67.6,-62.0,78.4,-55.4),.9),TH,(0,0,ZF),(0,0,1),(0,1,0))
ear=flat(rnd(cs([(69.6,ZF+.05),(77.0,ZF+.05),(76.2,1.6)]+[(PIV[1]+1.25*math.cos(a),PIV[2]+1.25*math.sin(a)) for a in np.linspace(.2,math.pi-.2,8)]+[(70.2,1.6)]),.3),TH,(61.04,0,0),(1,0,0),(0,1,0))
gus=csg.hull(*[csg.ball((61.06,y,ZF+TH),.16,10) for y in(70.2,76.6)])
pin=rev([(0,-.16),(.62,-.16),(.72,-.06),(.72,.05),(.42,.05),(.42,.76),(.62,.76),(.62,.95),(.5,1.06),(0,1.06)],(wx-.05,PIV[1],PIV[2]),(1,0,0),16)
FB=[(58.0,69.8),(58.0,75.8)]
hinge=csg.cut(union([arm,web,foot,ear,gus,paint(pin,'zinc')]),[rod((x,y,-1),(x,y,1),.42,12) for x,y in FB]+[rod(pad3(2,*b)-dn,pad3(2,*b)+dn,.42,12) for b in HB])
add('hood_hinges',pair(hinge),'paint')
hb=[bolt(pad3(2,*b)+dn*TH,dn,.62,1.0) for b in HB]+[bolt((x,y,ZF+TH),(0,0,1),.62,1.4) for x,y in FB];add('hood_hinge_bolts',pair(union(hb)),'zinc')
joint('hood_hinges.*','body','hood_hinges','face',(58,72.8,ZF),(0,0,1),6.6,['hood_hinge_bolts'],'estimate');joint('hood.hinge.*','hood_hinges','hood','face',o,-dn,5.5,['hood_hinge_bolts'],'manual 681201975')
for i,b in enumerate(HB):q=pad3(2,*b);joint('hood_hinge_bolts.arm%d.*'%(i+1),'hood','hood_hinge_bolts','thread',q,dn,.84,'itself','manual 681201975');joint('hood_hinge_bolts.arm%d.*.seat'%(i+1),'hood_hinges','hood_hinge_bolts','rest',q+dn*TH,dn,1.6,'rests','manual 681201975')
for i,(x,y) in enumerate(FB):joint('hood_hinge_bolts.foot%d.*'%(i+1),'body','hood_hinge_bolts','thread',(x,y,ZF),(0,0,1),.84,'itself','manual 681126041');joint('hood_hinge_bolts.foot%d.*.seat'%(i+1),'hood_hinges','hood_hinge_bolts','rest',(x,y,ZF+TH),(0,0,1),1.6,'rests','manual 681126041')
# --- striker
ds=padn(0);sp=pad3(0,0,STR[1]);us=np.array([1.,0,0]);pl=CS.batch_hull([CS.circle(1.25,16).translate((x,0)) for x in(-3.4,3.4)]+[CS.circle(2.1,20)])
plate=flat(pl,.3,sp,ds,us);sl=2.0;yy=np.array([0,1.,0]);tl=lambda y,z:np.array([0,y,z]);pz=lambda y:pad3(0,0,y)[2]
a,b=STR[1]-1.55,STR[1]+1.55;zb=-19.55;loop=[tl(a,pz(a)-.1),tl(a,-16.5),tl(a,zb+.8),tl(a+.25,zb+.23),tl(a+.8,zb),tl(b-.8,zb),tl(b-.25,zb+.23),tl(b,zb+.8),tl(b,-16.5),tl(b,pz(b)-.1)]
wire=csg.pipe(loop,.45,12,3);col_=[rev([(0,0),(.85,0),(.62,.16),(.5,.36),(0,.36)],tl(y,pz(y))+ds*.28,(0,0,-1),14) for y in(a,b)]
SB=[pad3(0,x,STR[1]) for x in(-3.4,3.4)];add('hood_striker',csg.cut(union([plate,wire]+col_),[rod(q-ds,q+ds,.42,12) for q in SB]),'zinc');add('hood_striker_bolts',union([bolt(q+ds*.3,ds,.6,1.) for q in SB]),'zinc')
joint('hood_striker','hood','hood_striker','face',sp,ds,3.6,['hood_striker_bolts'],'manual 680966875')
joint('hood_striker_bolts.*','hood','hood_striker_bolts','thread',SB[1],ds,.84,'itself','manual 681201975');joint('hood_striker_bolts.*.seat','hood_striker','hood_striker_bolts','rest',SB[1]+ds*.3,ds,1.5,'rests','manual 681201975')
# --- rubber stops: stem pressed into the hood, foot on the boss of the radiator support's side arm
zd=BOSS;q=pad3(1,*STOP);dq=padn(1);h=(q[2]-zd);stop=union([rev([(0,0),(1.05,0),(1.12,.1),(1.05,.28),(.86,.36),(.86,.46),(.98,.56),(.92,h-.2),(.78,h),(0,h)],q,dq,18),rev([(0,0),(.36,0),(.36,.3),(.41,.42),(.3,.8),(0,.8)],q+dq*.02,-dq,10)])
add('hood_bumpers',pair(stop),'rubber');joint('hood_bumpers.*','hood','hood_bumpers','plug',q,dq,.8,'itself','manual 681201975');joint('hood_bumpers.rest.*','radiator_support','hood_bumpers','rest',q+dq*h,(0,0,1),1.7,'rests','estimate')
# --- washer nozzles
q=np.r_[NZ,zs(*NZ)];d=nrm(zs,NZ[None])[0];up=unit(np.cross(np.cross(d,[0,1,0]),d)[None])[0];ax=np.cross(d,up);at_=lambda a,b,h:q+up*a+ax*b+d*h
def el(p,ra,rb,rh):g=M.sphere(1,16).scale((ra,rb,rh));return csg.place(g,p,d,up)
cap=(union([csg.place(CS.circle(1,20).scale((1.06,.86)).extrude(.2),at_(0,0,-.05),d,up),el(at_(-.05,0,.14),1.04,.75,.46)])-csg.place(M.cube((.5,.95,.5),True),at_(1.0,0,.52),d,up))
jets=[paint(csg.ball(at_(.66,s,.33),.15,8),'zinc') for s in(-.24,.24)]
zz=(q[2]-zl(*NZ))*1.0;stem=rev([(0,-.05),(.46,-.05),(.46,zz+.06),(.64,zz+.1),(.66,zz+.2),(.5,zz+.42),(.3,zz+.55),(.3,zz+.95),(.37,zz+1.05),(.24,zz+1.5),(0,zz+1.5)],q,-d,12)
add('hood_washer_nozzles',pair(union([paint(cap,'plastic'),paint(stem,'plastic')]+jets)),'plastic');joint('hood_washer_nozzles.*','hood','hood_washer_nozzles','plug',q,d,1.6,'itself','photo p12')
# ------------------------------------------------------------------ save
json.dump(J,open(OUT+'.json','w'),indent=1);bpy.data.libraries.write(OUT+'.blend',set(O),fake_user=True)
d_=np.load('/tmp/h/bay.npz') if os.path.exists('/tmp/h/bay.npz') else None
if d_ is not None:
    R=[]
    for i,nm in enumerate(d_['names']):
        v=d_[str(i)];m=(v[:,1]>E[0,1]+.5)&(np.abs(v[:,0])<62)&(v[:,1]<59)&(v[:,2]>-22);v=v[m];v=v[isin(v[:,:2],FULL)] if len(v) else v
        if len(v):c=np.where(np.any([isin(np.c_[np.abs(v[:,0]),v[:,1]],opf(a)) for a in OP],axis=0),zs(v[:,0],v[:,1])-SK-.05,zl(v[:,0],v[:,1]))-v[:,2];k=int(c.argmin());R.append((round(float(c[k]),2),str(nm),v[k].round(1).tolist()))
    print('clearance under the frame',sorted(R)[:6])
print('front bar z at y -43:',zl(np.array([0,10,20,30,40.]),np.full(5,-43.)).round(2),'triangles',sum(len(o.data.polygons) for o in O),'joints',len(J))
