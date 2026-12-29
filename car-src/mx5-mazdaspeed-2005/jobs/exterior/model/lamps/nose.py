"""Shape of the nose: two outer skins and the seams on them, read from nose.json. Every part of the front bumper takes its outline from here.
cm; x driver's side, y rearward, z up. A skin is r(theta, z) round the upright axis x 0, y 20: theta 0 = straight ahead, + to the driver's side.
  cover(th,z) lip(th,z)      points on the outer skin, arrays allowed. Good for |th| < 1.75, z -61.5 to -14.5
  normal(name,th,z)          outward unit normal
  where(P)                   (theta, z) of points
  snap(name,P)               moves points along the radius onto the skin
  curve(name)                n x 3 points on the driver's side, or whole closed loop: hoodseam grtop grbot lipbot (middle line at the end) side arch liptop arm fog lamp
  P[...]                     T S A LT LB G H R M J, see BRIEF.md"""
import json,os
import numpy as np
from scipy.interpolate import BSpline
_J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nose.json')))
_C={k:np.array(_J[k]) for k in('cover','lip')};P={k:np.array(v) for k,v in _J['points'].items()}
_TH=np.linspace(0,np.radians(112),19);_ZZ=np.linspace(-62,-14,17)
_kt=np.r_[[_TH[0]]*3,_TH,[_TH[-1]]*3];_kz=np.r_[[_ZZ[0]]*3,_ZZ,[_ZZ[-1]]*3];_nt,_nz=len(_kt)-4,len(_kz)-4
# build frame -> car: the nose came out 3 to 4% too small; size and place are set by the scan of the car, the front wheels (y 15.8, z -44.7) and the car's length
SC=np.array([1.0361,1.0302,1.0315]);SH=np.array([0,-4.34,2.98])
def car(p):return np.asarray(p,float)*SC+SH
def radius(name,th,z):
    th,z=np.broadcast_arrays(np.abs(np.asarray(th,float)),np.asarray(z,float));s=th.shape;c=_C[name].reshape(_nt,_nz)
    a=BSpline.design_matrix(np.clip(th.ravel(),0,_TH[-1]-1e-9),_kt,3).toarray();b=BSpline.design_matrix(np.clip(z.ravel(),_ZZ[0]+1e-9,_ZZ[-1]-1e-9),_kz,3).toarray()
    return np.einsum('ij,jk,ik->i',a,c,b).reshape(s)
def skin(name,th,z):
    r=radius(name,th,z);th,z=np.broadcast_arrays(np.asarray(th,float),np.asarray(z,float));return np.stack([r*np.sin(th),20-r*np.cos(th),z],-1)
def cover(th,z):return skin('cover',th,z)
def lip(th,z):return skin('lip',th,z)
def normal(name,th,z,h=1e-3):
    a=skin(name,np.asarray(th)+h,z)-skin(name,np.asarray(th)-h,z);b=skin(name,th,np.asarray(z)+h*50)-skin(name,th,np.asarray(z)-h*50);n=np.cross(a,b);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def where(p):p=np.asarray(p,float);return np.arctan2(p[...,0],20-p[...,1]),p[...,2]
def snap(name,p):return skin(name,*where(p))
def curve(name):return np.array(_J['curves'][name])
if __name__=='__main__':
    assert normal('cover',0.,-35.)[1]<0
    for k in _J['curves']:print(k,curve(k)[::20].round(1).tolist())
