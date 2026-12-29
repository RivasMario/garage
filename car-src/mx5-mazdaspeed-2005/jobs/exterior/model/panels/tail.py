import sys;sys.path.insert(0,'/tmp/w/b')
import numpy as np,json
import skin as K
from skin import proj,cams,P,C
YA=225.
TH=np.linspace(0,np.radians(76),17);ZZ=np.linspace(-58,10,24);kt,kz=K.k(TH),K.k(ZZ)
def rows(t,z,a=0,b=0):return np.einsum('ij,ik->ijk',K.B(kt,np.abs(t),a),K.B(kz,z,b)).reshape(len(t),-1)
def base(t):return (np.abs(np.sin(t)/80)**3.2+np.abs(np.cos(t)/104)**3.2)**(-1/3.2)
def pol(q):q=np.asarray(q,float);return np.arctan2(q[...,0],q[...,1]-YA),q[...,2],np.hypot(q[...,0],q[...,1]-YA)
def surf(c,t,z):
    t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float));r=(rows(t.ravel(),z.ravel())@c).reshape(t.shape)+base(t);return np.stack([r*np.sin(t),YA+r*np.cos(t),z],-1)
u=(1,0)
SIL=[('p7',[(223,420),(224,440),(226,465),(230,490),(236,510),(238,520)],(-1,0))]
def data():
    Q=[];W=[]
    def a(q,w):q=np.asarray(q,float).reshape(-1,3);Q.append(q);W.append(np.full(len(q),w))
    c=np.load('skin0.npy')
    y,p=[g.ravel() for g in np.meshgrid(np.arange(258,297,4.),np.radians(np.arange(-8,30,4.)))];q=K.surf(c,y,p);a(q[(q[:,1]>262)],1.5)
    a(C['rs'],1.);a([P[k] for k in('RM','RLt','RS')],1.);D3=np.array([0,3.,0]);a([P[k]+D3 for k in('LC','TS','EM')],1.)
    from scipy.interpolate import make_interp_spline
    f=make_interp_spline([-58,-50,-42,-34,-27,-22,-18.5,-15,-11,-6,0,10],[328,330.6,333,334.6,335,334.6,333,330.6,328.4,326.8,325.8,324.6],3)
    x,zz=[g.ravel() for g in np.meshgrid([0,9,18,27,36,45,51,56],np.arange(-56,9,1.5))];a(np.stack([x,f(zz)-6.5*(x/50)**2.8,zz],-1),1.);a(C['ar'][44:],.4)
    a([(x,y,z) for x,y in((60,323),(65,317),(70,308.3)) for z in(-20,-25,-30,-35,-40)],1.5);a([(x,y,z) for x,y in((60,315.5),(66,307.5)) for z in(-1,-5,-9)],1.5)
    return np.vstack(Q),np.concatenate(W)
G=[g.ravel() for g in np.meshgrid(np.linspace(0,TH[-1],50),np.linspace(ZZ[0],ZZ[-1],70),indexing='ij')]
RG=None
def solve(Q,W,lam):
    global RG
    if RG is None:
        RG=0
        for a,b,s in((3,0,6),(2,0,.5),(0,3,60),(0,2,8),(1,1,8),(2,1,20),(1,2,30)):m=rows(*G,a,b)*s;RG=RG+m.T@m
    t,z,r=pol(Q);A=rows(t,z)*W[:,None];e=np.linspace(ZZ[0],ZZ[-1],70);E=rows(0*e+1e-7,e,1,0)
    return np.linalg.solve(A.T@A+E.T@E+lam**2*RG+1e-9*np.eye(A.shape[1]),A.T@((r-base(t))*W))
def fit(lam=.01,it=30):
    Q,W=data();c=solve(Q,W,lam);g,h=np.meshgrid(np.linspace(0,TH[-1],160),np.linspace(-56,8,200),indexing='ij')
    off={n:0. for n,*_ in SIL}
    for i in range(it):
        S=surf(c,g,h).reshape(-1,3);S=np.vstack([S,S*[-1,1,1]]);SQ=[];er={}
        for n,l,d in SIL:
            pp=proj(n,S,1);d=np.array(d,float);t=np.array([-d[1],d[0]]);M,Cc,f,_=cams[n]
            for u in l:
                u=np.array(u);m=np.abs((pp-u)@t)<1.5
                if n=='p7':m&=S[:,0]>0
                if n=='p18':m&=S[:,0]<0
                if not m.any():continue
                j=np.where(m)[0][np.argmax((pp[m]-u)@d)];q=S[j];e=(u-pp[j])@d-off[n];er.setdefault(n,[]).append(round(float(e),1))
                rad=np.array([q[0],q[1]-YA,0]);rad/=np.linalg.norm(rad);den=(d[0]*M[0]+d[1]*M[1])@rad
                if den>.25:SQ.append(q+rad*np.clip(e/f*np.linalg.norm(q-Cc)/den,-8,8))
        for n in er:off[n]+=.6*np.mean(er[n])*(n!='p7')
        c=solve(np.vstack([Q,SQ]),np.r_[W,np.full(len(SQ),4.)],lam)
    print('offsets px',{k:round(float(v),1) for k,v in off.items()});return c,er,Q,W
if __name__=='__main__':
    c,er,Q,W=fit(float(sys.argv[1]) if len(sys.argv)>1 else .01);np.save('tail.npy',c);print(er);t,z,r=pol(Q);e=rows(t,z)@c+base(t)-r;print('mean',abs(e).mean().round(2))
    for i in np.argsort(-abs(e))[:12]:print(Q[i].round(0),W[i],e[i].round(1),end=' | ')
    print();
    for z in(6,2,-2,-6,-10,-14,-18,-22,-26,-30,-35,-40,-45,-50):print(z,surf(c,np.radians([0,15,30,40,50,60]),float(z))[:,:2].round(1).tolist())
