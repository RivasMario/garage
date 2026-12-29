"""Outer skin of the whole car, hood to tail, and every panel gap on it. All body panels take their surface from here, so neighbors line up.
cm; x driver's side (+), y rearward, z up. Symmetric: use |x|, mirror for the passenger's side.
  body(y,ph)       points on the skin by station y and angle ph round the axis x 0, z -40 (0 = straight out to the side, pi/2 = middle of the car). Good for y -53..318, ph -0.4..pi/2
  body_z(x,y)      height of the skin seen from above (hood, deck, tops of the fenders)
  body_x(y,z)      |x| of the skin seen from the side (fenders, sill), z -56..about +3
  rear(th,z)       tail skin round the upright axis x 0, y 225 (th 0 = straight back, + driver's side), z -56..8, blends into body() on the sides
  rear_y(x,z)      y of the tail skin seen from behind, |x| < 66
  n_body(y,ph) n_rear(th,z)   outward unit normals
  C[name]          gaps, n x 3 points ON the skin, driver's side (list in BRIEF.md);  P[name] single points
Front bumper cover, its seams and the headlamp opening: nose.py, nose.car(nose.curve(name))."""
import os
import numpy as np
from scipy.interpolate import NdBSpline,make_interp_spline
_D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shell.npz'))
C={k[2:]:_D[k] for k in _D.files if k.startswith('c_')};P={k[2:]:_D[k] for k in _D.files if k.startswith('p_')}
_k=lambda t:np.r_[[t[0]]*3,t,[t[-1]]*3]
_ky,_kp=_k(np.linspace(-56,322,43)),_k(np.linspace(np.radians(-24),np.pi/2,25));_kt,_kz=_k(np.linspace(0,np.radians(76),17)),_k(np.linspace(-58,10,24))
_SB=NdBSpline((_ky,_kp),_D['body'].reshape(len(_ky)-4,len(_kp)-4),3);_ST=NdBSpline((_kt,_kz),_D['tail'].reshape(len(_kt)-4,len(_kz)-4),3)
_W=make_interp_spline([-60,-20,60,130,200,260,330],[64,79,82.5,83,83,82,64],3);_T=make_interp_spline([-60,-40,-10,30,70,130,200,260,330],[22,33,44.5,48.5,50,51.5,54,56.5,55.5],3)
def _rb(y,p):
    y,p=np.broadcast_arrays(np.asarray(y,float),np.asarray(p,float));a=np.clip((y-262)/45,0,1);b=np.clip((p-.5)/.2,0,1);y=y-3*a*a*(3-2*a)*b*b*(3-2*b)      # the deck reaches 3 cm further back
    y=np.clip(y,-55.9,321.9);p=np.clip(p,np.radians(-23.9),np.pi/2-1e-9);n=3.6
    return _SB(np.stack([y,p],-1))+(np.abs(np.cos(p)/_W(y))**n+np.abs(np.sin(p)/_T(y))**n)**(-1/n)
def _rt(t,z):
    t=np.clip(np.abs(t),0,np.radians(75.9));z=np.clip(z,-57.9,9.9);n=3.2
    return _ST(np.stack([t,z],-1))+(np.abs(np.sin(t)/80)**n+np.abs(np.cos(t)/104)**n)**(-1/n)
def body(y,ph):
    y,ph=np.broadcast_arrays(np.asarray(y,float),np.asarray(ph,float));r=_rb(y,ph);return np.stack([r*np.cos(ph),y,-40+r*np.sin(ph)],-1)
def _solve(f,lo,hi,it=44):
    "bisection for f increasing"
    lo=np.array(lo,float);hi=np.array(hi,float)
    for _ in range(it):m=(lo+hi)/2;g=f(m)>0;hi=np.where(g,m,hi);lo=np.where(g,lo,m)
    return (lo+hi)/2
def body_z(x,y):
    x,y=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(y,float));p=_solve(lambda p:x-_rb(y,p)*np.cos(p),np.full(x.shape,np.radians(10)),np.full(x.shape,np.pi/2));return -40+_rb(y,p)*np.sin(p)
for _c in('trunkside',):C[_c][:,2]=body_z(C[_c][:,0],C[_c][:,1])
def body_x(y,z):
    y,z=np.broadcast_arrays(np.asarray(y,float),np.asarray(z,float));p=_solve(lambda p:-40+_rb(y,p)*np.sin(p)-z,np.full(y.shape,np.radians(-23)),np.full(y.shape,np.radians(60)));return _rb(y,p)*np.cos(p)
def _rear(th,z):
    th,z=np.broadcast_arrays(np.asarray(th,float),np.asarray(z,float));t=np.abs(th);r=_rt(t,z);y=225+r*np.cos(t);w=np.clip((300-y)/22,0,1);w=w*w*(3-2*w);b=r.copy();m=w>0
    if m.any():
        rr=r[m];tt=t[m];zz=z[m]
        for _ in range(12):rr=.5*rr+.5*body_x(np.clip(225+rr*np.cos(tt),240,318),zz)/np.maximum(np.sin(tt),.3)
        b[m]=rr
    r=r*(1-w)+b*w;return np.stack([r*np.sin(th),225+r*np.cos(th),z],-1)
_G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rear.npz')
if not os.path.exists(_G):
    _g=np.linspace(0,np.radians(76),150),np.linspace(-56.5,9,130);_q=_rear(*np.meshgrid(*_g,indexing='ij'));np.savez(_G,t=_g[0],z=_g[1],r=np.hypot(_q[...,0],_q[...,1]-225))
from scipy.interpolate import RectBivariateSpline as _R
_g=np.load(_G);_RS=_R(_g['t'],_g['z'],_g['r'])
def rear(th,z):
    th,z=np.broadcast_arrays(np.asarray(th,float),np.asarray(z,float));r=_RS.ev(np.abs(th),z);return np.stack([r*np.sin(th),225+r*np.cos(th),z],-1)
def rear_y(x,z):
    x,z=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(z,float));t=_solve(lambda t:rear(t,z)[...,0]-x,np.zeros(x.shape),np.full(x.shape,np.radians(52)),30);return rear(t,z)[...,1]
def _n(f,a,b,ha,hb,s):
    u=f(a+ha,b)-f(a-ha,b);v=f(a,b+hb)-f(a,b-hb);n=np.cross(u,v)*s;return n/np.linalg.norm(n,axis=-1,keepdims=True)
def n_body(y,ph):return _n(body,np.asarray(y,float),np.asarray(ph,float),.3,.004,-1)
def n_rear(th,z):return _n(rear,np.asarray(th,float),np.asarray(z,float),.004,.3,-1)
if __name__=='__main__':
    print('hood middle',[(y,body_z(0.,float(y)).round(1)) for y in(-50,-20,20,60)],'deck',body_z(0.,280.).round(1));print('normals',n_body(20.,1.5).round(2),n_body(120.,0.).round(2),n_rear(0.,-24.).round(2))
    print('tail',rear_y(0.,np.array([3.,-8,-24,-40])).round(1),rear_y(np.array([30.,55,64]),-24.).round(1));print({k:v.shape for k,v in C.items()},list(P))
