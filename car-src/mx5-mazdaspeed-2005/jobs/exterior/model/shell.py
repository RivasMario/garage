"""Outer skin of the whole car in car coordinates, wheel centers front y 17.7, rear y 244.2, z -45.3. Neighbors take their surface and gaps from here.
Same functions as shell_build.py (the frame the panel scripts are written in), with the flank moved by flank.py: w(y) build frame -> car, inv(y) back.
  body(y,ph) body_z(x,y) body_x(y,z) rear(th,z) rear_y(x,z) n_body(y,ph) n_rear(th,z)  C[name] gaps  P[name] single points"""
import numpy as np
import shell_build as _B
from flank import w,inv
def _m(p):p=np.array(p,float);p[...,1]=w(p[...,1]);return p
C={k:_m(v) for k,v in _B.C.items()};P={k:_m(v) for k,v in _B.P.items()}
def body(y,ph):return _m(_B.body(inv(y),ph))
def body_z(x,y):return _B.body_z(x,inv(y))
def body_x(y,z):return _B.body_x(inv(y),z)
def rear(th,z):return _m(_B.rear(th,z))
def rear_y(x,z):return w(_B.rear_y(x,z))
def n_body(y,ph):return _B._n(body,np.asarray(y,float),np.asarray(ph,float),.3,.004,-1)
def n_rear(th,z):return _B._n(rear,np.asarray(th,float),np.asarray(z,float),.004,.3,-1)
