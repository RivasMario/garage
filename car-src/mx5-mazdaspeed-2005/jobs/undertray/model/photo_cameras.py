"""Cameras of two public photos of the factory undertray, solved together with the tray's bolt holes. Look only, the photos are not included.
Pixels are those of the photo centred in a 1211 x 908 view: (A) loose tray from above (part photo of NA01-56-111F), (B) fitted on an NB from below, motoiq.com, My Girlfriend's Miata part 7, page 2, IMG_0868 (946 px wide, left edge at x 132, top at y 139).
Car axes, cm: x driver's side, y rearward, z up; tied to the tray in x_undertray.py (front tray bolts y -39.2, floor z -65.9). Errors about 1 to 2 cm on the car."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
T=dict(Fp=(329,744),Fc=(679,648),Fd=(920,586),Cp=(181,693),Cd=(1170,442),Sp=(67,499),Sd=(1132,270),Bp=(64,322),Bd=(1045,137),Rp=(286,332),Rd=(735,240),O=(636,554),TB=(804,338),H=(540,350),D1=(825,490),D2=(950,447))
C=dict(Fd=(427,412),Fc=(356,498),Fp=(293,574),O=(432,550),TB=(677,589),D1=(503,497),D2=(564,443),Cd=(628,246),Sd=(687,260),Rd=(738,618))
W={'D1':.3,'D2':.3,'O':.6}
cc=np.array([605.,454.])
def pts(q):
    P={}
    P['Fp'],P['Fc'],P['Fd']=[(x,0,2.7) for x in q[0:3]]
    for i,k in enumerate(('O','TB','H','D1','D2')):P[k]=(q[3+2*i],q[4+2*i],0 if k!='H' else 0)
    for i,k in enumerate('CSBR'):
        x,y,z=q[13+3*i:16+3*i];P[k+'d']=(x,y,z);P[k+'p']=(-x,y,z)
    return P
def proj(c,X):
    R=Ro.from_rotvec(c[:3]).as_matrix();Y=np.atleast_2d(X)@R.T+[c[3],c[4],np.exp(c[5])];f=np.exp(c[6]);return cc+f*Y[:,:2]/Y[:,2:]
def res(q):
    P=pts(q[:25]);r=[]
    for obs,c in((T,q[25:32]),(C,q[32:39])):
        for k,uv in obs.items():r+=list((proj(c,P[k])[0]-uv)*W.get(k,1))
    r+=[(q[22]-24.2)*100,(q[31]-7.3)*3,(q[38]-7.2)*3]     # scale, weak focal priors
    r+=[(P['Rd'][2]-4)*.5]
    return np.array(r)
# image y down: camera axes x right,y down,z forward
def look(eye,tgt,up):
    eye,tgt,up=map(np.array,(eye,tgt,up));z=(tgt-eye)/np.linalg.norm(tgt-eye);x=np.cross(z,up);x/=np.linalg.norm(x);y=np.cross(z,x);R=np.array([x,y,z]);t=-R@eye;return list(Ro.from_matrix(R).as_rotvec())+[t[0],t[1],np.log(t[2]) if t[2]>0 else 4]
p0=[-30,0,22,0,14,28,43,0,55,20,20,35,20, 42.6,7,15, 42.8,15,18, 44,48,18, 26,60,4]
import sys;sys.argv[1:]=["D1,D2,Cd"]
for k in sys.argv[1].split(','):C.pop(k,None)
if 'swap' in sys.argv:C['Sd']=(628,246);C['Bd']=(687,260)
if 'c2' in sys.argv:C['Sd']=(628,246)
best=None;rng=np.random.default_rng(0)
for n in range(1):
    e1=np.array([-40,-120,200])*rng.uniform(.6,1.5,3)/1.;e2=np.array([rng.uniform(20,90),rng.uniform(-40,40),-rng.uniform(60,160)])
    # world here: x driver, y rearward, z up
    q=np.array(p0+look(e1,(0,30,0),(0,.3,1))+[rng.uniform(6.8,7.8)]+look(e2,(0,30,0),(rng.uniform(.3,1),rng.uniform(-.5,.5),.3))+[rng.uniform(6.7,7.6)],float)
    try:s=least_squares(res,q,loss='soft_l1',f_scale=3,max_nfev=400)
    except Exception:continue
    if best is None or s.cost<best.cost:best=s;print(n,s.cost)
q=best.x;P=pts(q)
for k,v in P.items():print(k,np.round(v,1),[np.round(proj(c,v)[0]-o[k],1).tolist() for o,c in((T,q[25:32]),(C,q[32:39])) if k in o])
for c in(q[25:32],q[32:39]):
    R=Ro.from_rotvec(c[:3]).as_matrix();print('eye',-R.T@np.array([c[3],c[4],np.exp(c[5])]),'f',np.exp(c[6]))

c=q[32:39];R=Ro.from_rotvec(c[:3]).as_matrix();eye=-R.T@np.array([c[3],c[4],np.exp(c[5])]);f=np.exp(c[6])
print('relative to rear bolts: y minus',q[23])
def ray(uv):
    d=R.T@np.append((np.array(uv)-cc)/f,1);return d
for n,uv,xs in(('boot outer end',(800,530),(38,44,50)),('boot inner',(770,555),(30,36,42)),('tie rod at wheel',(885,507),(55,60,65)),('bumper tab d',(358,333),(None,)),('tab 2',(283,430),(None,)),('tab3',(235,505),(None,)),('tire front low edge left',(835,240),(60,65,70)),('tire inner bottom',(1000,640),(55,60,65)),('sway bar at tray',(700,365),(35,40,45)),('rail bolt a',(740,292),(43,46)),('lip outer',(180,500),(None,))):
    d=ray(uv)
    for x in xs:
        if x is None:
            for z in(0,3,6):t=(z-eye[2])/d[2];p=eye+t*d;print(n,'z',z,np.round([p[0],p[1]-q[23],p[2]],1))
        else:t=(x-eye[0])/d[0];p=eye+t*d;print(n,'x',x,np.round([p[0],p[1]-q[23],p[2]],1))
def car(uv,x=None,z=None):
    """point on the car seen at pixel uv of photo B, at a given car x or height z"""
    d=ray(uv);t=(x-eye[0])/d[0] if x is not None else (z+65.9-eye[2])/d[2];p=eye+t*d;return p[0],p[1]-39.2,p[2]-65.9
for uv in((358,333),(283,430),(235,505)):print('bumper lip tab',uv,np.round(car(uv,z=-61.4),1))
