"""Place and shape of the roll bar, cm, car axes. The only place with these numbers: x_rollbar.py draws from them, mkanchors.py writes the joints from them.
Set by the bolts it shares with the car (seat belt tower and reel), the shelf behind the seats, and pictures of the bar in a car."""
import math,numpy as np
ar=lambda *v:np.array(v,float)
TUBE=1.905;PL=.476;BK=.3                               # 1.5 in tube, 3/16 in plates, back-up plates
HOOP_Y=198.0;TOP=38.1;LEAN=math.radians(14.24);LEG6=54.0;BEND=18.0;HOOP_END=-24.0;SLOPE=math.tan(LEAN)
HOOP_AT=(0,HOOP_Y,TOP)                                # top of the tube z 40.0: 19 in above the metal shelf behind the seats, which was measured on the car at z -7 to -9. The shelf in the model lies about 6 lower, so here the bar stands taller over it
hoop_x=lambda z:LEG6-(z-6)*SLOPE                       # x of the middle of the leg at height z, below the bend
def fillet(pts,R,n=14):
    """corner points -> line with round bends"""
    P=[ar(*p) for p in pts];o=[P[0]]
    for a,b,c,r in zip(P,P[1:],P[2:],R):
        u=(a-b)/np.linalg.norm(a-b);v=(c-b)/np.linalg.norm(c-b);w=math.acos(np.clip(u@v,-1,1));t=r/math.tan(w/2);m=(u+v)/np.linalg.norm(u+v);k=b+m*r/math.sin(w/2)
        e0=b+u*t-k;e1=b+v*t-k;f=math.acos(np.clip(e0@e1/r/r,-1,1));o+=[k+(e0*math.sin((1-s)*f)+e1*math.sin(s*f))/math.sin(f) for s in np.linspace(0,1,n)]
    o.append(P[-1]);return np.array(o)
def hoop():
    """driver's half, from the end of the leg to the middle of the top"""
    e=(hoop_x(HOOP_END),HOOP_Y,HOOP_END);x=hoop_x(TOP);return fillet([e,(x,HOOP_Y,TOP),(0,HOOP_Y,TOP)],[BEND],22)
SHELF_AT=ar(48.5,226,-18.38)                           # rear wheelhouse shelf: a point on it, and how it leans
SHELF_N=ar(-.075,-.045,1);SHELF_N/=np.linalg.norm(SHELF_N)
_x=np.cross(ar(0,1,0),SHELF_N);_x/=np.linalg.norm(_x);_y=np.cross(SHELF_N,_x)
def _shelf():
    R=np.c_[_x,_y,SHELF_N];o=SHELF_AT-R@ar(SHELF_AT[0],SHELF_AT[1],0);return np.c_[R,o]
SHELF=_shelf()                                         # flat drawing (x, y, height over the shelf) -> car
shelf=lambda x,y,h=0:SHELF[:,:3]@ar(x,y,h)+SHELF[:,3]
SH=.24                                                 # sheet of the shelf
KNEE=(43.5,217,7);FOOT=(47.9,222.6)
def rear_leg():
    a=ar(40.4,HOOP_Y,TOP-2.2);f=shelf(*FOOT,PL*.5);p=fillet([a,KNEE,f],[16],16);d=(p[1]-p[0])/np.linalg.norm(p[1]-p[0]);n=int(np.linalg.norm(p[1]-p[0])/2);return np.vstack([[p[0]+(p[1]-p[0])*i/n for i in range(n)],p[1:]])
def diagonal():
    leg=rear_leg();i=int(np.argmin(np.abs(leg[:,2]-2.6)));return np.linspace(ar(2.6,HOOP_Y,TOP),leg[i],20)
def grow(p,d):
    """outline pushed out by d"""
    import manifold3d as mf
    c=mf.CrossSection([[(float(a),float(b)) for a,b in p]])
    if c.is_empty():c=mf.CrossSection([[(float(a),float(b)) for a,b in p][::-1]])
    return [tuple(q) for q in c.offset(d,mf.JoinType.Round,2,16).to_polygons()[0]]
FY=200.0;FRONT_TOP=-14.0                               # front plate, standing against the riser behind the seats: y of its front face
FRONT_PLATE=[(57.4,-14.6),(58.0,-14.0),(61.4,-14.0),(62.2,-14.6),(64.9,-21.0),(65.4,-21.6),(65.4,-26.6),(64.9,-27.1),(64.9,-31.0),(64.3,-31.6),(57.2,-31.6),(56.6,-31.0),(56.6,-27.2),(58.4,-26.2),(58.4,-23.4)]      # inner edge set back where the wiring comes through the panel
FRONT_HOLES=[(58.6,-28.2),(63.0,-28.2),(60.8,-30.4)]
BY=200.78;FRONT_BACKUP=[(57.2,-31.4),(65.2,-31.4),(65.2,-26.9),(57.2,-26.9)]
REAR_PLATE=[(45.9,220.6),(46.2,220.3),(50.2,220.3),(51.9,222.0),(51.9,227.9),(51.6,228.2),(46.2,228.2),(45.9,227.9)]      # leg in its front inner corner
REAR_HOLES=[(50.8,222.4),(47.35,226.8),(50.5,226.8)]   # the first is drilled from above, beside the leg
REAR_BACKUP=[(45.9,221.2),(51.8,221.2),(51.8,228.0),(45.9,228.0)]
TOWER_TOP=6.0;TOWER_BOLT=(60.5,209.9);UZ=8.2           # upper plate over the belt tower, on a spacer
STOCK_GUIDE=(60.5,209.9,8.95)                          # stock belt guide: its bolt and the underside of its plate
GUIDE_BOLT=(46.8,205.3)                                # smaller hole at the inboard end
WASH=.17;GUIDE_Z=UZ+PL+WASH                            # the belt guide lies on a flat washer
UPPER_PLATE=[(53.3,198.3),(55.0,198.6),(57.2,201.2),(60.6,204.8),(62.7,207.4),(63.0,210.6),(61.6,212.2),(59.2,212.2),(56.6,209.6),(49.5,208.4),(45.9,207.6),(44.6,205.9),(45.3,203.8),(47.6,203.3),(52.4,203.3),(53.3,202.4)]
REEL_BOLT=(66.05,206.9,-20.6);TX=65.3                  # lower tab, inboard of the reel's ear, under the rear wiring: x of its inner face
REEL_TAB=[(200.36,-26.4),(206.6,-26.4),(208.2,-25.0),(208.2,-19.7),(207.6,-19.1),(206.2,-19.1),(205.7,-19.7),(205.7,-24.4),(205.3,-24.7),(202.9,-24.7),(202.4,-24.2),(200.36,-24.0)]
PAD=3.6;PAD_LOW=TOP-15;PAD_X=30.0                        # padding: outer radius, how far down the bends it goes
CUT_Y=200.3                                            # where the side trim is cut in two
NOTCH=(44.7,219.0)                                     # rear corners of the fuel tank cover
