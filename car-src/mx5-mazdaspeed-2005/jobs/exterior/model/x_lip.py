"""front_lower_lip: front lip of the Mazdaspeed bumper with its two upright arms. Writes lip.blend.
One half is built and mirrored. The outer face is a field r(theta, z): nose.lip, eased onto the cover's skin at the arm's outer and top edge.
Round it runs a loop of edge points C (creases). Every edge folds there with a small radius to its target line W: mouth rim, recess beside the fog pocket, ledge on top, return at the wheel, flange below."""
import sys;sys.path[:0]=['/tmp/w/ext','/tmp/w/ms_lip/model']
from base import *
import csg,nose,json,warnings;warnings.simplefilter('ignore',RuntimeWarning)
from scipy.interpolate import RBFInterpolator,PchipInterpolator,CubicSpline
from scipy.ndimage import gaussian_filter1d
from mathutils.geometry import delaunay_2d_cdt
mat('paint',(88,87,97),.30,.6,coat=1)
T=.3;K=82.;U=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def resample(c,step=None,n=None):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];n=n or max(2,int(round(s[-1]/step))+1);return np.stack([np.interp(np.linspace(0,s[-1],n),s,c[:,k]) for k in range(c.shape[1])],1)
def smax(a,b,k=.25):return .5*(a+b+np.sqrt((a-b)**2+k*k))
def sm(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def ang(c):th,z=nose.where(c);return np.c_[K*th,z]                       # drawing plane of the skin: (82 theta, z)
# ---- edges in the drawing plane. The mouth crease is traced on p3, main and p4: it lies 1.3 to 2.5 outside grbot, which is the rim's inner end
arm,top_,bot,gr=(ang(nose.curve(k)) for k in('arm','liptop','lipbot','grbot'))
Exz=np.array([(41.05,-42.12),(40.15,-44.1),(39.3,-46.1),(38.2,-48.3),(36.6,-50.55),(34.5,-52.45),(31.8,-53.95),(28.3,-54.75),(24,-55.05),(18,-55.18),(12,-55.25),(6,-55.32),(0,-55.35)])
def lipx(x,z):
    th=np.arctan2(x,75.)
    for _ in range(40):th=np.arcsin(np.clip(x/nose.radius('lip',th,z),-1,1))
    return th
q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Exz,axis=0),axis=1))];E3=CubicSpline(q,Exz,bc_type=((2,(0,0)),(1,(-1,0))))(np.linspace(0,q[-1],240));E2=np.c_[K*lipx(E3[:,0],E3[:,1]),E3[:,1]]
arm[:,1]-=.15*np.linspace(1,0,len(arm))**3;G=arm[0];H=E2[0]
R0=lambda p:nose.radius('lip',p[:,0]/K,p[:,1]);RC=lambda p:nose.radius('cover',p[:,0]/K,p[:,1])
a3=nose.curve('arm');ra=np.hypot(a3[:,0],20-a3[:,1]);s=np.linspace(0,1,len(arm));ra=gaussian_filter1d(smax(ra,RC(arm)+.04+.42*sm(s,0,.22)*(1-sm(s,.6,.95)),.3),2,mode='nearest');ra[-1]=R0(arm[-1:])[0]
gh=np.linspace(G,H,24);rt=RC(gh)+.03
lt=smax(R0(top_),RC(top_)+.06,.5)
# ---- the field, added to nose.lip: Da pulls the arm's face back to its outer edge, Dt its top onto the cover's skin, Dl the rear end of the band
ad=resample(arm,n=1200);al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ad,axis=0),axis=1))];Da=np.interp(al,np.r_[0,np.cumsum(np.linalg.norm(np.diff(arm,axis=0),axis=1))],ra-R0(arm));Da=gaussian_filter1d(Da,45,mode='nearest');Da-=Da[-1]*sm(al,al[-1]-3,al[-1]);at_=np.gradient(ad,axis=0);at_/=np.linalg.norm(at_,axis=1)[:,None]
from scipy.spatial import cKDTree
at=cKDTree(ad)
ih=np.argsort(gh[:,0]);il_=np.argsort(top_[:,0]);dl=(lt-R0(top_))*sm(top_[:,0]/K,.8,.97)
def Fa(x,z):
    """falls off with the distance from the arm's outer edge; nothing below the ledge"""
    p=np.c_[x,z];_,i=at.query(p);d=p-ad[i];a=(d*at_[i]).sum(1);q=np.interp(al[i]+a,al,Da);o=d[:,1]*at_[i][:,0]-d[:,0]*at_[i][:,1]
    q=np.where(al[i]+a>al[-1],0,q);w=np.interp(al[i],[0,al[-1]],[9.,6.5]);t=1+o/w;e=np.where(t<1,np.clip(t,0,1)**2.,1+2.*(np.clip(t,1,1.2)-1))
    zl=np.where(x>arm[-1,0],np.interp(x,top_[il_,0],top_[il_,1]),arm[-1,1]-1.2*(arm[-1,0]-x));return q*e*sm(z-zl,.03,.5)
from scipy.interpolate import RectBivariateSpline as RB
from scipy.ndimage import gaussian_filter
gx,gz=np.arange(28,60,.1),np.arange(-58,-39,.1);GX,GZ=np.meshgrid(gx,gz,indexing='ij');f0=Fa(GX.ravel(),GZ.ravel()).reshape(GX.shape);dA=at.query(np.c_[GX.ravel(),GZ.ravel()])[0].reshape(GX.shape)
f1=gaussian_filter(f0,5);f2=gaussian_filter(f0,14);m1=sm(dA,.6,2.2);m2=sm(dA,1.8,4.5);f1=f0*(1-m1)+f1*m1;fs=gaussian_filter(f1*(1-m2)+f2*m2,1.5)*sm(GZ,-56.6,-55.6)
fs*=sm(GZ-np.where(GX>arm[-1,0],np.interp(GX,top_[il_,0],top_[il_,1]),arm[-1,1]-1.5*(arm[-1,0]-GX)),.0,.6);RS=RB(gx,gz,fs)
Fa=lambda x,z:np.where((x>28.2)&(x<59.8)&(z>-57.8),RS.ev(np.clip(x,28,59.9),np.clip(z,-58,-39.1)),0)
def F(p):
    x,z=p.T;zt=np.interp(x,gh[ih,0],gh[ih,1]);dt=np.interp(x,gh[ih,0],(rt-R0(gh))[ih])-Fa(x,zt);g=np.clip(1-(zt-z)/6.,0,1.05)**3*sm(x,33,38)*(1-sm(x,58,62))
    zl=np.interp(x,top_[il_,0],top_[il_,1]);h=np.clip((z+58.6)/(zl+58.6),0,1.1);return Fa(x,z)*(x<K*.72)*(z>-56)+dt*g*(z>-49)+np.interp(x,top_[il_,0],dl[il_])*h**1.5
def rad(p):
    p=np.atleast_2d(p);return R0(p)+F(p)
def S(p):p=np.atleast_2d(p);r=rad(p);t=p[:,0]/K;return np.c_[r*np.sin(t),20-r*np.cos(t),p[:,1]]
def Nrm(p,h=.04):
    p=np.atleast_2d(p);return U(np.cross(S(p+[h,0])-S(p-[h,0]),S(p+[0,h])-S(p-[0,h])))
# ---- the loop of creases, corners rounded
LT=np.array([K*1.1405,-50.2]);LB=np.array([K*1.1275,-58.5])
def rnd(a,b,r,n):
    """end of a and start of b, both cut back by r, joined by a round corner"""
    def back(c,r):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];p=np.array([np.interp(r,s,c[:,k]) for k in(0,1)]);return np.vstack([p,c[s>r+1e-6]])
    a=back(a[::-1],r)[::-1];b=back(b,r);c=a[-1]+0
    x,y=a[-1],b[0];da=U(a[-1]-a[-2]);db=U(b[0]-b[1]);t=np.linalg.solve(np.c_[da,-db],y-x)[0];m=x+da*t
    w=np.linspace(0,1,n+1)[1:-1,None];return a,(1-w)**2*x+2*w*(1-w)*m+w*w*y,b
kinds=['mouth','top','arm','ledge','rear','bottom']
tp=top_[(top_[:,0]<LT[0]-1.2)][::-1];tp=np.vstack([arm[-1],tp[tp[:,0]>arm[-1,0]+.4],LT]);bt=np.vstack([LB,bot[bot[:,0]<LB[0]-1.2]]);bt[-1,0]=0
edges=[E2[::-1],np.linspace(H,G,30),arm,tp,np.linspace(LT,LB,30),bt];rr=[.8,.95,.7,1.0,1.0];cor=[]
for k in range(5):
    a,c,b=rnd(edges[k],edges[k+1],rr[k],[5,6,10,6,6][k]);edges[k],edges[k+1]=a,b;cor.append(c)
step=[1.25,1.3,.9,1.3,1.4,1.3];C2=[];kind=[]
for k,e in enumerate(edges):
    e=resample(e,step[k]);C2.append(e);kind+=[(k,0)]*len(e)
    if k<5:C2.append(cor[k]);kind+=[(k,(j+1)/(len(cor[k])+1)) for j in range(len(cor[k]))]
C2=np.vstack(C2);kind=np.array(kind);N=len(C2);C=S(C2)
# ---- targets W of every fold
cam=np.array(json.load(open('/tmp/w/cal/cams.json'))['p3']['C']);cam[0]=0
g3=nose.curve('grbot')[::-1];g3[0,0]=0
def w_mouth(p):
    """inner end of the rim: seen from the front it lies on grbot, 3 cm behind the crease"""
    c=S(p);k=np.array([np.interp(q0[1],E2[::-1,1],np.arange(len(E2))) if q0[0]>30.5 else 0 for q0 in p])
    sE=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E3[::-1],axis=0),axis=1))];sE/=sE[-1];sg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g3,axis=0),axis=1))];sg/=sg[-1]
    d=((E2[::-1][None]-p[:,None])**2).sum(2).argmin(1);f=sE[d];g=np.stack([np.interp(f,sg,g3[:,j]) for j in range(3)],1);y=c[:,1]+3.0;v=g-cam
    return cam+v*((y-cam[1])/v[:,1])[:,None]
seam2=np.array([(.6460,-41.95),(.6375,-42.55),(.6262,-43.5),(.6175,-44.5),(.6095,-45.6),(.6045,-46.8),(.6015,-48.0),(.6005,-49.2),(.6025,-50.4),(.6065,-51.5),(.6135,-52.5),(.6270,-53.25),(.6500,-53.62),(.6900,-53.75),(.7300,-53.72),(.7900,-53.42),(.8500,-52.98),(.9200,-52.35),(1.0,-51.52),(1.07,-51.0),(1.1405,-50.32)])*[K,1]
u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seam2,axis=0),axis=1))];seam=gaussian_filter1d(CubicSpline(u,seam2)(np.linspace(0,u[-1],400)),7,axis=0,mode='nearest')
cq=11                                                                        # the seam's bend belongs to the tip R
def w_seam(p,k,c):
    """arm: point of the seam at the same share of the way down; ledge: the same theta. Both meet in the bend opposite the tip"""
    us=np.linspace(0,u[-1],400);uq=u[cq];o=np.zeros((len(p),2))
    ia=np.flatnonzero((k==2)&(c==0));ic=np.flatnonzero((k==2)&(c>0));il=np.flatnonzero(k==3)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];sa=s[ia[0]];sb=s[ia[-1]];sc=s[il[0]]
    v=np.zeros(len(p));f=(s-sa)/(sb-sa);v[ia]=(1.0+f*(uq-2.6))[ia];v[ic]=np.interp(s[ic],[sb,sc],[uq-1.6,uq+1.4])
    j=us>uq+1.;vt=np.interp(p[:,0],seam[j,0],us[j]);L=22.;x=np.clip((s-sc)/L,0,1);v0=uq+1.4;v1=np.interp(sc+L,s[il],vt[il])   # catches up with the ledge's theta over 22 cm
    v[il]=np.where(s<sc+L,v0*(2*x**3-3*x*x+1)+.35*L*(x**3-2*x*x+x)+v1*(3*x*x-2*x**3)+L*(x**3-x*x),vt)[il]
    v=np.maximum.accumulate(np.where(np.isin(k,(2,3)),v,0));vs=gaussian_filter1d(v,2.2);v=np.where((k>1)&(k<4)&(s>sa+3)&(s<sc+30),vs,v);o=np.stack([np.interp(v,us,seam[:,j]) for j in(0,1)],1);r=RC(o)+.15;m=np.interp(o[:,0],top_[il_,0],lt[il_])-.32+6*(1-sm(o[:,0]/K,.9,1.));r=.5*(r+m-np.sqrt((r-m)**2+.04))
    return np.c_[r*np.sin(o[:,0]/K),20-r*np.cos(o[:,0]/K),o[:,1]]
nC=Nrm(C2);k,c=kind[:,0].astype(int),kind[:,1]
tg=U(np.gradient(C,axis=0));inward=np.cross(tg,[0,0,1.]);inward=U(inward*[1,1,0]);inward*=np.sign((inward*-nC).sum(1))[:,None]   # level, away from the outside
Wk={0:w_mouth(C2),1:C-nC*.6+[0,0,-.12],2:w_seam(C2,k,c),4:C-U(nC*[1,1,.3])*1.5,5:C+inward*.95+[0,0,.06]};sA=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];h=((k==2)&(c==0));h=1-sm(sA-sA[h].min(),0,1.4);h[k!=2]=0;Wk[2]=Wk[2]*(1-h[:,None])+(C-nC*.36)*h[:,None];Wk[1]=C-nC*.42+[0,0,-.08];Wk[3]=Wk[2]
W=np.zeros((N,3))
for i in range(N):
    a=Wk[k[i]][i]
    if c[i]>0 and k[i]!=2:
        f=c[i]*c[i]*(3-2*c[i]);b=Wk[k[i]+1][i];a=a*(1-f)+b*f
    W[i]=a
W[0,0]=W[-1,0]=0
# ---- folds: panel edge B, round corner, leg to W
rad_f=np.array([.6,.3,.28,.3,.35,.5]);rf=rad_f[k]*1.;j=c>0;rf[j]=(rad_f[k]*(1-c)+rad_f[np.minimum(k+1,5)]*c)[j]*np.array([.8,.28,1,.55,.6,1])[k[j]]
t2=np.gradient(C2,axis=0);sgn=1.
Su=(S(C2+[.03,0])-S(C2-[.03,0]))/.06;Sv=(S(C2+[0,.03])-S(C2-[0,.03]))/.06
tan=U(Su*t2[:,:1]+Sv*t2[:,1:]);out=U(np.cross(tan,nC))                       # in the skin, square to the edge
mid=np.array([K*.3,-56.3]);i=np.argmin(np.abs(C2[:N//4,0]-mid[0]));out*=np.sign((out[i]*(S(mid)[0]-C[i])).sum())*-1
g11,g12,g22=(Su*Su).sum(1),(Su*Sv).sum(1),(Sv*Sv).sum(1);d1,d2=(Su*out).sum(1),(Sv*out).sum(1);det=g11*g22-g12**2;o2=np.c_[(g22*d1-g12*d2)/det,(g11*d2-g12*d1)/det]
o2[0,0]=o2[-1,0]=0
B2=C2-o2*rf[:,None];B2[0,0]=B2[-1,0]=0;B=S(B2);nB=Nrm(B2);nB[[0,-1],0]=0;nB=U(nB)
t0=C-B;t0-=nB*(t0*nB).sum(1)[:,None];A=B+t0;uW=W-A;LW=np.linalg.norm(uW,axis=1);uW/=LW[:,None];rl=np.minimum(rf,LW*.6);A1=A+uW*rl[:,None]
nf=4;w=np.linspace(0,1,nf+1);rows=[(1-x)**2*B+2*x*(1-x)*A+x*x*A1 for x in w];dirs=[U(2*(1-x)*(A-B)+2*x*(A1-A)) for x in w]
rows+=[A1+(W-A1)*.5,W.copy()];dirs+=[uW,uW];Q=np.stack(rows,1);Dr=np.stack(dirs,1)
def strip_n(Q,Dr):
    d=lambda c:np.linalg.norm(np.diff(c,axis=0),axis=1);s=np.r_[0,np.cumsum(.5*(d(C)+d(W))+1e-6)];a=np.gradient(Q,s,axis=0);n=U(np.cross(a,Dr));return n
if '--dbg' in sys.argv:
    j=np.flatnonzero(np.linalg.norm(np.diff(W,axis=0),axis=1)<.15);print('W stands still',[(k[i],c[i].round(2),C[i].round(1).tolist(),W[i].round(1).tolist()) for i in j])
nQ=strip_n(Q,Dr);nQ*=np.sign((nQ[:,0]*nB).sum(1))[:,None,None];nQ[:,0]=nB
i=np.flatnonzero((k==2)&(c>0));h=np.exp(-(np.maximum(np.maximum(i[0]-np.arange(N),np.arange(N)-i[-1]),0)/2.)**2)[:,None,None]
nQ[:,1:]=(nQ*(1-h)+gaussian_filter1d(nQ,1.6,axis=0,mode='nearest')*h)[:,1:];nQ[[0,-1],:,0]=0;nQ=U(nQ)   # calm highlights in the recess
def wt(p):
    """wall: .3, thinner in the sharp corners where both sides fold"""
    q=np.full(len(p),T)
    for c_,k_ in((G,.2),(LT,.14),(LB,.1)):q-=k_*np.exp(-(((p-c_)**2).sum(1)/1.6**2))
    if not hasattr(wt,'e'):wt.e=B2[(k>=1)&(k<=4)&~((k==4)&(c>.5))]
    d=np.linalg.norm(p[:,None]-wt.e[None],axis=2).min(1);return np.minimum(q,T-.1*(1-sm(d,.3,1.5)))
Tn=wt(C2)[:,None,None]
# ---- mesh collector. Corner normals come with the faces, points are welded at the end
VV=[];FF=[];NN=[];MM=[]
def add(tris,p,n,m,flipref=True):
    p=np.asarray(p,float);n=np.asarray(n,float)
    for t in tris:
        t=list(t);x=np.cross(p[t[1]]-p[t[0]],p[t[2]]-p[t[0]])
        if np.linalg.norm(x)<1e-7:continue
        if x@n[t].sum(0)<0:t=t[::-1]
        FF.append(p[t]);NN.append(n[t]);MM.append(m)
def grid(p,n,m,skip=None):
    a,b,_=p.shape;ix=lambda i,j:i*b+j;t=[]
    for i in range(a-1):
        for j in range(b-1):
            if skip is not None and skip(i,j):continue
            v=[ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1)];q=p.reshape(-1,3)[v]
            t+=[(v[0],v[1],v[2]),(v[0],v[2],v[3])] if np.linalg.norm(q[0]-q[2])<=np.linalg.norm(q[1]-q[3]) else [(v[0],v[1],v[3]),(v[1],v[2],v[3])]
    add(t,p.reshape(-1,3),n.reshape(-1,3),m)
def inside(poly,p):
    a=np.asarray(poly);b=np.roll(a,-1,0);x,y=np.asarray(p,float).T;o=np.zeros(len(x),bool)
    for (ax,ay),(bx,by) in zip(a,b):
        if ay!=by:o^=((ay>y)!=(by>y))&(x<(bx-ax)*(y-ay)/(by-ay)+ax)
    return o
def edge_dist(poly,p):
    a=np.asarray(poly);b=np.roll(a,-1,0);d=np.full(len(p),1e9)
    for u_,v_ in zip(a,b):
        e=v_-u_;t=np.clip((p-u_)@e/max(e@e,1e-12),0,1);d=np.minimum(d,np.linalg.norm(p-u_-t[:,None]*e,axis=1))
    return d
def cdt(loop,pts,holes=()):
    v=[V(p) for p in loop];n=len(v);e=[(i,(i+1)%n) for i in range(n)]
    for h in holes:b=len(v);v+=[V(p) for p in h];e+=[(b+i,b+(i+1)%len(h)) for i in range(len(h))]
    v+=[V(p) for p in pts];vo,_,f,ov,_,_=delaunay_2d_cdt(v,e,[],0,1e-7);o=np.array([list(x) for x in vo]);src=[x[0] if x else -1 for x in ov]
    c=np.array([o[list(t)].mean(0) for t in f]);ok=inside(loop,c)
    for h in holes:ok&=~inside(h,c)
    return o,np.array([list(t) for t,k in zip(f,ok) if k]),src
def panel(step,near):
    """points inside the panel: hexagonal net, tighter where the arm turns to the side"""
    lo,hi=B2.min(0),B2.max(0);o=[]
    for j,z in enumerate(np.arange(lo[1],hi[1],step*.866)):
        for x in np.arange(lo[0]+step*.5*(j%2),hi[0],step):o.append((x,z))
    o=np.array(o);o=o[inside(B2,o)];d=edge_dist(B2,o);o=o[(d>near)&(o[:,0]>near)];return o
nm=3;ml=np.c_[np.zeros(nm),np.linspace(B2[-1,1],B2[0,1],nm+2)[1:-1]]
for thick,st,mt in((0,1.15,'paint'),(T,1.9,'plastic')):
    pts=np.vstack([panel(st,.55*st)]);loop=np.vstack([B2,ml]);o,f,src=cdt(loop,pts);p=S(o);n=Nrm(o)
    for i,s_ in enumerate(src):
        if 0<=s_<N:p[i]=B[s_];n[i]=nB[s_]
    tk=wt(o)
    for i,s_ in enumerate(src):
        if 0<=s_<N:tk[i]=Tn[s_,0,0]
    z0=np.abs(o[:,0])<1e-6;p[z0,0]=0;n[z0,0]=0;n=U(n);add(f,p-n*(tk[:,None] if thick else 0),n if not thick else -n,mt)
# ---- strips
bt_=np.flatnonzero((k==5)|((k==4)&(c>0)));grid(Q,nQ,'paint');jn=[0,2,4,6];Qi=(Q-nQ*Tn);grid(Qi[:,jn],-nQ[:,jn],'plastic')
b0=np.flatnonzero(k==5)[0]                                                     # from here to the middle the flange goes on
e=np.stack([Q[:b0+1,-1],Qi[:b0+1,-1]],1);grid(e,np.repeat(Dr[:b0+1,-1:],2,1),'paint')
# ---- under flange: small step up, then flat, upper face .9 above lipbot, with round tabs and holes at the screws
J=json.load(open('/tmp/w/ext/anchors.json'));scr=np.array([v['at'] for q,v in J.items() if q.startswith(('lip.screw','lip.under')) and v['at'][0]>-.01]);scr=scr[np.argsort(scr[:,0])]
bs=C[b0:];ib=inward[b0:].copy();ib[-1]=[0,1,0];ib=U(gaussian_filter1d(ib,2,axis=0,mode='nearest'));W5=W[b0:]
zb=bs[:,2];sx=np.r_[scr[:,0]];dz=np.array([a[2]-np.interp(-np.arctan2(a[0],20-a[1]),-np.arctan2(bs[:,0],20-bs[:,1]),zb) for a in scr]);print('upper face above lipbot at the screws',dz.round(2))
zu=zb+np.interp(bs[:,0],sx,dz);tb=np.arctan2(bs[:,0],20-bs[:,1])
def zfl(q):
    """height of the flange's upper face, with a level seat round every screw"""
    z=np.interp(np.arctan2(q[:,0],20-q[:,1]),tb[::-1],zu[::-1])
    for a in scr:h=1-sm(np.linalg.norm(q[:,:2]-a[:2],axis=1),1.0,2.4);z=z*(1-h)+a[2]*h
    return z
def fl(w,z):q=bs+ib*w;q=q*[1,1,0];q[:,2]=z;q[-1,0]=0;return q
zu2=zfl(fl(1.65,zu));F1=[W5,fl(1.08,W5[:,2]+.06),fl(1.5,zu2-T-.06),fl(1.65,zu2-T)];Fo=np.stack(F1,1)
dd=np.gradient(Fo,axis=1);dd[:,0]=Dr[b0:,-1];dd[:,-1]=ib;Ft=np.gradient(Fo,axis=0);nF=U(np.cross(Ft,dd));nF*=np.where(nF[:,:,2:]>0,-1,1);nF[:,-1]=[0,0,-1];nF[:,0]=nQ[b0:,-1];grid(Fo,nF,'paint')
Fi=Fo+[0,0,T];Fi[:,1:3]+=ib[:,None]*-.12;Fi[:,0]=Qi[b0:,-1];Fi[-1,:,0]=0;grid(Fi,-nF,'plastic')
tab=np.zeros(len(bs));w1=3.5;sb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bs[:,:2],axis=0),axis=1))]
inn=resample(bs[:,:2]+ib[:,:2]*w1,.3);tn=U(np.gradient(inn,axis=0));nn=np.c_[tn[:,1],-tn[:,0]];nn*=np.sign((nn@[0,1])[-1])
b=np.zeros(len(inn))
for a in scr:d=np.linalg.norm(inn-a[:2],axis=1);x=np.abs((inn-inn[d.argmin()])@tn[d.argmin()]);b=np.maximum(b,(.7 if a[0]>1 else 0)*sm(2.2-x,0,1.8))   # none in the middle: the cover's undertray tab steps down there
keep=(np.abs(np.gradient(b))>1e-3)|(np.arange(len(b))%3==0);keep[[0,-1]]=True;inn=(inn+nn*b[:,None])[keep];inn[-1,0]=0
fb=Fo[:,-1,:2];loop=np.vstack([fb,inn[::-1]]);ho=[a[:2]+.3*np.c_[np.cos(x),np.sin(x)] for a in scr[1:] for x in[np.arange(16)*np.pi/8]]
x=np.linspace(-np.pi/2,np.pi/2,9);half=scr[0,:2]+.3*np.c_[np.cos(x),np.sin(x)];half[[0,-1],0]=0
loop=np.vstack([fb,half,inn[::-1]]);o,f,src=cdt(loop,[],ho)
zz=zfl(o)
up=np.c_[o,zz];lo=up-[0,0,T];m=np.tile([0,0,1.],(len(o),1));add(f,up,m,'plastic');add(f,lo,-m,'paint')
def wall(ids,nrm):
    a=up[ids];b=lo[ids];grid(np.stack([a,b],1),np.repeat(nrm[:,None],2,1),'paint')
find=lambda q:np.array([np.linalg.norm(o-x,axis=1).argmin() for x in q])
ti=U(np.gradient(inn,axis=0));ni=np.c_[ti[:,1],-ti[:,0],0*ti[:,0]];ni*=np.sign(ni[-1,1]);wall(find(inn),ni);wall(find(half),np.c_[scr[0,:2]-half,0*half[:,0]]/.3)
for h,a in zip(ho,scr[1:]):q=np.vstack([h,h[:1]]);wall(find(q),np.c_[a[:2]-q,0*q[:,0]]/.3)
# closed end of the flange at the wheel
a=np.vstack([Fo[0],lo[find(inn[:1])],up[find(inn[:1])],Fi[0][::-1]]);ax=U(a[4]-a[0]);n=np.cross(ax,[0,0,1]);n*=np.sign(n[1]);h=np.c_[a@ax,a[:,2]];vo,f,_=cdt(h,[]);add(f,a[find.__call__(vo) if False else [np.linalg.norm(h-x,axis=1).argmin() for x in vo]],np.tile(n,(len(vo),1)),'paint')
# ---- both halves, welded
X=np.array(FF);Nn=np.array(NN);Mi=np.array([m=='plastic' for m in MM]).astype(int);Xm=X[:,::-1]*[-1,1,1];Nm=Nn[:,::-1]*[-1,1,1];X=np.vstack([X,Xm]);Nn=np.vstack([Nn,Nm]);Mi=np.r_[Mi,Mi]
XX=X.reshape(-1,3);co,inv=np.unique(XX.round(6),axis=0,return_inverse=True);inv=inv.ravel()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pr=cKDTree(co).query_pairs(8e-4,output_type='ndarray');_,lb=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(len(co),)*2),False);first=np.unique(lb,return_index=True)[1];co=co[first];f=lb[inv].reshape(-1,3)
ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f=f[ok];Nn=Nn[ok];Mi=Mi[ok]
# same side out everywhere: walk over shared edges; a normal that then points far off its face becomes the face's
from collections import defaultdict,deque
E_=defaultdict(list)
for i,t in enumerate(f):
    for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):E_[min(a,b),max(a,b)].append((i,a<b))
sg=np.zeros(len(f),int);parts=0
for r in range(len(f)):
    if sg[r]:continue
    sg[r]=1;dq=deque([r]);parts+=1
    while dq:
        i=dq.popleft();t=f[i]
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            for j,o_ in E_[min(a,b),max(a,b)]:
                if not sg[j]:sg[j]=sg[i]*(-1 if o_==(a<b) else 1);dq.append(j)
f=np.where(sg[:,None]<0,f[:,::-1],f);Nn=np.where(sg[:,None,None]<0,Nn[:,::-1],Nn);vol=np.einsum('ij,ij->i',np.cross(co[f[:,0]],co[f[:,1]]),co[f[:,2]]).sum()/6
if vol<0:f=f[:,::-1];Nn=Nn[:,::-1];vol=-vol
fnn=U(np.cross(co[f[:,1]]-co[f[:,0]],co[f[:,2]]-co[f[:,0]]));dt_=np.einsum('ijk,ik->ij',Nn,fnn);turned=int((dt_<0).any(1).sum());Nn=np.where((dt_<.05)[:,:,None],fnn[:,None],Nn);print('pieces',parts,'volume',round(vol),'faces whose normals disagreed',turned,'weak',int((dt_<.05).any(1).sum()))
if '--dbg' in sys.argv:print('disagree at',co[f[(dt_<-.2).any(1)]].mean(1).round(1)[::9].tolist())
me=bpy.data.meshes.new('front_lower_lip');me.from_pydata(co.tolist(),[],f.tolist());me.update();ob=bpy.data.objects.new('front_lower_lip',me);lib.col.objects.link(ob)
for m in('paint','plastic'):me.materials.append(MATS[m])
me.polygons.foreach_set('material_index',Mi);me.polygons.foreach_set('use_smooth',[True]*len(f));uv=me.uv_layers.new(name='UVMap')
fn=np.abs(np.cross(co[f[:,1]]-co[f[:,0]],co[f[:,2]]-co[f[:,0]])).argmax(1);uv.data.foreach_set('uv',np.stack([np.stack([co[f[:,j]][np.arange(len(f)),(fn+a)%3]*.15 for a in(1,2)],1) for j in range(3)],1).astype('f').ravel())
me.normals_split_custom_set(Nn.reshape(-1,3).tolist())
ed=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);_,cn=np.unique(ed,axis=0,return_counts=True);de=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);dd,dc=np.unique(de,axis=0,return_counts=True)
fnn=U(np.cross(co[f[:,1]]-co[f[:,0]],co[f[:,2]]-co[f[:,0]]));dev=(fnn[:,None]*Nn).sum(2).min(1)
print('triangles',len(f),'paint',int((Mi==0).sum()),'edges not shared by two:',int((cn!=2).sum()),'wrong way:',int((dc>1).sum()),'normals off >60 deg:',int((dev<.5).sum()),'box',co.min(0).round(2),co.max(0).round(2))
me.validate()
bpy.data.libraries.write('/tmp/w/ext/lip.blend',{ob},fake_user=True)
if '--dbg' in sys.argv:
    wr={tuple(x) for x in dd[dc>1]};print('wrong way at',np.array([co[list(x)].mean(0) for x in wr]).round(1)[::12].tolist())
    e,cc=np.unique(ed,axis=0,return_counts=True);print(co[e[cc!=2]].mean(1).round(2)[:40]);print('bad normals',Mi[dev<.5].mean(),co[f[dev<.5]].mean(1).round(1)[:60:2].tolist())
if '--dbg' in sys.argv:
    i=np.flatnonzero((k==1)&(c>0));i=np.arange(i[0]-3,i[-1]+4);print(np.c_[k[i],c[i],C2[i],B2[i],rf[i],o2[i]].round(3))
np.savez('/tmp/w/ext/lip_dbg.npz',C=C,B=B,W=W,Q=Q,k=k,c=c)
