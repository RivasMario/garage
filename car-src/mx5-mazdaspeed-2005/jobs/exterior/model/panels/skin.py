import sys;sys.path[:0]=['/tmp/w/b','/tmp/w/ext','/mnt/project-files/garage-app/incoming/power-windows']
import numpy as np,json
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from fit import cams,proj,P
from obs import X as XX
import nose,door_shape as D
C={k:np.array(v) for k,v in json.load(open('curves.json')).items()}
ZA=-40.
Y=np.linspace(-56,322,43);PH=np.linspace(np.radians(-24),np.pi/2,25)
k=lambda t:np.r_[[t[0]]*3,t,[t[-1]]*3]
ky,kp=k(Y),k(PH);ny,npn=len(ky)-4,len(kp)-4
def B(kn,x,d=0):
    n=len(kn)-4;e=np.eye(n);return np.nan_to_num(BSpline(kn,e,3)(np.clip(x,kn[0]+1e-9,kn[-1]-1e-9),nu=d))
from scipy.interpolate import make_interp_spline
PW=make_interp_spline([-60,-20,60,130,200,260,330],[64,79,82.5,83,83,82,64],3);PT=make_interp_spline([-60,-40,-10,30,70,130,200,260,330],[22,33,44.5,48.5,50,51.5,54,56.5,55.5],3)
def base(y,p):
    w=PW(y);t=PT(y);n=3.6;return (np.abs(np.cos(p)/w)**n+np.abs(np.sin(p)/t)**n)**(-1/n)
def rows(y,p,dy=0,dp=0):return np.einsum('ij,ik->ijk',B(ky,y,dy),B(kp,p,dp)).reshape(len(y),-1)
def pol(q):q=np.asarray(q,float);return q[...,1],np.arctan2(q[...,2]-ZA,np.abs(q[...,0])),np.hypot(q[...,0],q[...,2]-ZA)
def surf(c,y,p):
    y,p=np.broadcast_arrays(np.asarray(y,float),np.asarray(p,float));r=(rows(y.ravel(),p.ravel())@c).reshape(y.shape)+base(y,p);return np.stack([r*np.cos(p),y,ZA+r*np.sin(p)],-1)
def door():
    "the door skin of the power window model, moved to where the photos put the door"
    q=[]
    for y in np.arange(87,194,3.):
        for z in np.r_[np.arange(-50,-3,3.)]:q.append((D.skin_x(y,z),75.6+1.072*(y-86),z+3.4+.014*(y-86)))
    return np.array(q)
SIL=[XX('G',-1,[(745,388),(900,390),(1075,400),(1254,412),(1400,450),(1520,495),(1613,535),(1700,565)])+((0,-1),),
 XX('E',-1,[(1400,200),(1550,218),(1700,235),(1800,245)])+((0,-1),),
 XX('F',-1,[(50,520),(60,420),(90,340),(130,285),(190,240)])+((-1,-1),),XX('F',1,[(1898,420),(1870,350),(1820,290),(1730,235)])+((1,-1),),
 XX('N',-1,[(1740,525),(1800,570),(1845,640),(1870,740)])+((1,-1),),XX('N',1,[(110,525),(60,570),(30,640),(10,740)])+((-1,-1),),
 XX('B',1,[(1280,278),(1400,285),(1560,297)])+((0,-1),)]
def _env():
    import json;c=json.load(open('/tmp/w/cal/cams4.json'))['p7'];M=np.array(c['M']);C0=np.array(c['C']);o=[]
    l=np.array([(276,276.3),(259.5,289.5),(246,306),(236.4,326),(229,352),(226,379)]);ins=lambda y:np.interp(y,[208,225,240,252,265,278],[1.3,.7,.4,.9,2.2,3.9])
    for y in range(208,279,6):
        q=[]
        for u,v in l:
            d=np.array([(u-605.5-c['pp'][0])/c['f'],(v-401-c['pp'][1])/c['f'],1.])@M;p=C0+(y-C0[1])/d[1]*d;q.append((abs(p[0]),p[2]))
        q=np.array(q);t=np.gradient(q,axis=0);n=np.c_[t[:,1],-t[:,0]];n/=np.linalg.norm(n,axis=1)[:,None];n*=np.sign(n[:,:1]);p=q-n*ins(y);o+=[(a,y,b) for a,b in p]
    return np.array(o)
ENV=_env()
def data():
    Q=[];W=[]
    def a(q,w):q=np.asarray(q,float).reshape(-1,3);Q.append(q);W.append(np.full(len(q),w))
    a(C['hf'][3:55],3);a(C['hr'][24:],.25);
    from scipy.interpolate import PchipInterpolator as I
    yy=np.arange(-4,77,4.);g=I([-6,4,16,30,45,60,77],[78.6,80.9,82.3,82.9,83.1,83.3,83.5]);h=I([-53,-48,-40,-30,-20,-14],[-8.2,-6.3,-3.,-.9,0,-.3])
    for z in(-20,-15):a([(g(y)+h(z),y,z) for y in yy],2.)
    for z in(-30,-40,-48,-53):a([(g(y)+h(z),y,z) for y in yy if y>50],1.)
    yy=np.arange(191,266,4.);g=I([190,205,220,235,250,265],[83.7,84.2,84.1,83.3,81.4,79.4])
    for z in(-20,-15):a([(g(y)+h(z),y,z) for y in yy],2.)
    for z in(-30,-40,-48,-53):a([(83.9+h(z),y,z) for y in(192,197,202,207)],1.)
    a([(77.8,277.8,-41.2),(77.9,272,-41),(75.9,278.3,-50.3),(76.2,272,-50.3),(77.6,284,-36)],1.5)
    a(ENV,1.6);a([(65,y,z) for y,z in((230,12.4),(245,11.8),(260,10.8),(275,8.4),(288,5.),(300,.6))],1.);a([(50,y,z) for y,z in((240,13.4),(250,13.2),(262,13.3),(275,13.),(288,12.))],2.);a([(x,y,z-1.6*(x/40)**2) for x in(0,14,28,40) for y,z in((225,14.5),(238,14.9),(250,15.3),(260,15.8),(270,16.),(280,15.7),(292,14.8))],1.)
    a(C['rs'],1);a([(50,y,z) for y,z in((262,13.2),(275,13.2),(288,12.2),(300,9.8))],1.);a([P['TS'],P['SD'],P['SD']],.7)
    s=C['sb'];a(s[(s[:,1]>195)],.5)
    
    a(door(),.6);d=C['dr'];a(d[(d[:,2]>-46)&((d[:,1]<84)|(d[:,1]>184))],1.);a([(0,64,8.5),(0,74,9.5),(25,64,8.3),(25,74,9)],.7);a([(0,272,17),(20,268,16)],.4)
    h=nose.car(nose.curve('hoodseam'));a(h,2.);l=nose.car(nose.curve('lamp'));a(l[(l[:,2]>-15.5)|((l[:,2]>-19)&(l[:,1]>-33))],1.2);a(nose.car(nose.curve('side')),2.5)
    return np.vstack(Q),np.concatenate(W)
G=[g.ravel() for g in np.meshgrid(np.linspace(Y[0],Y[-1],90),np.linspace(PH[0],PH[-1],50),indexing='ij')]
import os
def solve(Q,W,lam=float(os.environ.get('LAM',.03))):
    global RG
    if RG is None:
        RG=0
        for dy,dp,s in((3,0,9000),(2,0,6),(0,3,.6),(0,2,.1),(1,1,1.5),(2,1,90),(1,2,2)):m=rows(*G,dy,dp)*s;RG=RG+m.T@m
    y,p,r=pol(Q);A=rows(y,p)*W[:,None];e=np.linspace(Y[0],Y[-1],90);E=rows(e,0*e+np.pi/2-1e-7,0,1)*2
    M=[];v=[]
    for y0,y1,t in((-50,62,.8),(255,322,.8)):
        yy=np.arange(y0,y1,5.);f=lambda a:np.radians(a)+0*yy
        for a1,a2,h in((90,72,.25),(90,55,t),(72,50,.6)):
            M.append((rows(yy,f(a1))*np.sin(f(a1))[:,None]-rows(yy,f(a2))*np.sin(f(a2))[:,None])*1.5);v.append((h-base(yy,f(a1))*np.sin(f(a1))+base(yy,f(a2))*np.sin(f(a2)))*1.5)
    M=np.vstack(M);v=np.concatenate(v)
    return np.linalg.solve(M.T@M+A.T@A+E.T@E+lam**2*RG+1e-9*np.eye(A.shape[1]),A.T@((r-base(y,p))*W)+M.T@v)
RG=None
def fit(extra=None,it=12):
    Q,W=data()
    if extra is not None:Q=np.vstack([Q,extra[0]]);W=np.r_[W,extra[1]]
    c=solve(Q,W);g,h=np.meshgrid(np.linspace(-52,318,260),np.linspace(np.radians(-15),np.pi/2,110),indexing='ij')
    for i in range(it):
        S=surf(c,g,h).reshape(-1,3);S=np.vstack([S,S*[-1,1,1]]);sg=np.r_[np.ones(len(S)//2),-np.ones(len(S)//2)];SQ=[];SW=[];er={}
        for n,s,l,d in SIL:
            pp=proj(n,S,1);d=np.array(d,float);d/=np.linalg.norm(d);t=np.array([-d[1],d[0]]);M,Cc,f,_=cams[n]
            for u in l:
                u=np.array(u)
                m=np.abs((pp-u)@t)<3
                if n in('p7',):m&=S[:,1]>195
                if n in('p3','main','p10'):m&=S[:,1]<64
                if n=='p13':m&=S[:,1]>200
                if not m.any():continue
                j=np.where(m)[0][np.argmax((pp[m]-u)@d)];q=S[j];e=(u-pp[j])@d;er.setdefault(n,[]).append(round(e,1) if n!='main' or i<it-1 else (round(e,1),*q.round(0)));dist=np.linalg.norm(q-Cc)
                w3=(d[0]*M[0]+d[1]*M[1]);rad=np.array([q[0],0,q[2]-ZA]);rad/=np.linalg.norm(rad);den=w3@rad
                if den>.25:SW.append(2.2 if n=='p3' else .8 if n=='main' else 3.);SQ.append(q*[1,1,1]+rad*np.clip(e/f*dist/den,-8,8))
        c=solve(np.vstack([Q,SQ]),np.r_[W,SW])
    return c,er,(Q,W)
if __name__=='__main__':
    c,er,(Q,W)=fit();print({k:np.array(v).astype(float).round(1).tolist() for k,v in er.items()});y,p,r=pol(Q);e=rows(y,p)@c+base(y,p)-r;i=0;print('mean',abs(e).mean(),'max',abs(e).max(),Q[np.argmax(abs(e))]);np.save('skin0.npy',c)
    # align the scan
    d=np.load('/tmp/w/scan/dense.npy');rng=np.random.default_rng(1);d=d[rng.permutation(len(d))]
    a=np.abs(d[:,0]);m=(a>55)&(a<84)&(d[:,1]>-45)&(d[:,1]<66)&(d[:,2]>-20);d=d[m]
    def tr(x,q):
        r=np.radians(x[3]);R_=np.array([[np.cos(r),0,np.sin(r)],[0,1,0],[-np.sin(r),0,np.cos(r)]]);t=np.radians(x[4]);T=np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]);return (q@R_.T)@T.T+x[:3]
    def dist(x,q):y,p,r=pol(tr(x,q));return r-(rows(y,p)@c)-base(y,p)
    x=np.array([.8,0,0,1.,0]);
    for k_ in range(4):
        e=dist(x,d);m=np.abs(e)<(6,4,3,2.5)[k_];s=d[m][:4000];x=least_squares(lambda x:np.r_[dist(x,s),x[1]*20,x[4]*20],x,loss='soft_l1',f_scale=.5).x;e=dist(x,d)
        print(k_,x.round(2),m.sum(),'median abs',np.median(np.abs(e[m])).round(2))
    q=tr(x,d);m=np.abs(e)<2.5;np.save('scanpts.npy',q[m]);print('by region')
    for sgn in(1,-1):
        for y0 in range(-40,60,20):
            mm=m&(np.sign(q[:,0])==sgn)&(q[:,1]>y0)&(q[:,1]<y0+20);print(sgn,y0,mm.sum(),np.median(e[mm]).round(2) if mm.any() else None)
