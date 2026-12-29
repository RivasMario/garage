"""Shared shape of the driver's door. cm, x driver's side, y rearward, z up (the bay's axes). The passenger's door is the mirror image (x -> -x).
Every door script takes its surfaces and places from here, so the parts meet."""
import numpy as _np
import math
from bisect import bisect_right
def _lerp(t,v):
    k=max(0,min(len(t)-2,bisect_right([a for a,_ in t],v)-1));(a,p),(b,q)=t[k],t[k+1];u=min(1,max(0,(v-a)/(b-a)));return p+(q-p)*u
def _smooth(t,v):   # Catmull-Rom through the table
    k=max(0,min(len(t)-2,bisect_right([a for a,_ in t],v)-1));a,p=t[k];b,q=t[k+1];h=b-a;u=min(1,max(0,(v-a)/h))
    m0=(q-t[k-1][1])/(b-t[k-1][0]) if k else (q-p)/h;m1=(t[k+2][1]-p)/(t[k+2][0]-a) if k+2<len(t) else (q-p)/h
    return (2*u**3-3*u**2+1)*p+(u**3-2*u**2+u)*h*m0+(-2*u**3+3*u**2)*q+(u**3-u**2)*h*m1
SKIN_Z=[(-52,77.6),(-47,79.6),(-41,81.3),(-32,82.8),(-20,83.2),(-10,82.8),(-4,82.0),(-1.2,80.8),(0,79.4),(.8,77.6),(1.2,75.8)]
SKIN_Y=[(86,-1.6),(100,-.7),(120,0),(150,.2),(175,0),(194,-.7)]
import os as _os
_S=_np.load(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'door_skin.npz'))        # the car's outer surface and panel gap, from door_skin_make.py
def skin_x(y,z):
    "outer face of the door skin: the car's outer surface, rolled in to the glass slot over the last 4 cm"
    Y,Z,X=_S['Y'],_S['Z'],_S['X']
    def f(y,z):
        i=min(max(int(_np.searchsorted(Y,y))-1,0),len(Y)-2);j=min(max(int(_np.searchsorted(Z,z))-1,0),len(Z)-2);u=(y-Y[i])/(Y[i+1]-Y[i]);v=min(1,max(0,(z-Z[j])/(Z[j+1]-Z[j])))
        return (X[i,j]*(1-u)+X[i+1,j]*u)*(1-v)+(X[i,j+1]*(1-u)+X[i+1,j+1]*u)*v
    x=f(y,z);t=min(1,max(0,(z+3.6)/4.8));x+=(74.0-f(y,1.2))*t*t*(1.6-.6*t);return float(max(x,74.0) if z>-6 else x)
def skin_z(x,y):
    "height of the shoulder at x, seen from above"
    a,b=-14.,1.2
    for _ in range(30):
        m=(a+b)/2
        if skin_x(y,m)>x:a=m
        else:b=m
    return a
# outer edge of the skin, seen from the side: (y,z), from the front top corner down, along the bottom and up to the rear top corner, driver's side seen from outside
_E=_S['E'];_l=_np.r_[0,_np.cumsum(_np.hypot(*_np.diff(_E,axis=0).T))]
OUTLINE=[(101.5,1.0)]+[tuple(float(round(_np.interp(q,_l,_E[:,i]),2)) for i in(0,1)) for q in _np.linspace(0,_l[-1],56)]+[(float(round(_E[-1,0]-.3,2)),1.2)]
NOUT=len(OUTLINE);OUTLINE+=[(150,1.2)]
INNER_X=69.0            # cabin face of the inner panel, flat; the trim's back rests on it
SHUT_REAR=190.4         # rear shut face (latch side): y of the face at latch height
SHUT_FRONT=89.5         # front face (hinge side)
# glass: an arc in x/z. It slides along SLIDE
G_R,G_X,G_Z=125.0,78.50,-37.1;G_T=.4
def glass_x(z):"middle of the glass thickness";return G_X-G_R+math.sqrt(G_R*G_R-(z-G_Z)**2)
FD=11.5                 # front guide, divider bar and quarter glass: this much further back than on the first door
SLX=-1.8                # glass slot: this much further in than on the first door
MY=130.5                # middle of the mirror's foot (y)
SLOPE=.2                # dy/dz of guides, rail and glass travel
TRAVEL=35.0             # along z, closed to fully open
def guide_y(y_at_belt,z):"y on a line parallel to the glass travel that passes y_at_belt at z=0";return y_at_belt+SLOPE*z
GLASS=[(142.2,28.6),(136.5,0),(135.7,-4),(138.6,-12),(176.4,-11.5),(186.5,1),(187.9,8),(189.4,15.5),(190.2,20.5),(189.8,25),(187.2,28.9),(182,31.2),(167,32.2),(150,31.6)]  # closed
def GE(z):"line of the front guide, parallel to the travel of the glass, which follows the arc";return 125.0+FD+SLOPE*(G_R*_np.arcsin((z-G_Z)/G_R)+G_Z)
def glass_outer(y,z):
    "outer face of the side glass in car coordinates, window closed (same x for every y)"
    return glass_x(z-3.4-.014*(155-86))+.2
FRONT_GUIDE=124.2+FD;REAR_GUIDE=181.4;RAIL=154.4   # y at z=0, use guide_y
