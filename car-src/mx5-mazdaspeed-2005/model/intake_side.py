"""Intake side: machined intake face of the cylinder head, intake manifold with its flange, gasket and nuts (manual 6294), seats of the injectors and
of the fuel rail in the head (manual 5729). All joint places come from spec/anchors.json. Flange outline drawn from the gasket on page 6294."""
import numpy as np,manifold3d as m
from csg import *
from anchors import at,axis,size,bolts
F='head.intake';PORTS=[f'{F}.{n}' for n in(1,2,3,4)];SEATS=[f'head.injector.{n}' for n in(1,2,3,4)];RAILB=[f'head.rail_bolt.{n}' for n in(1,2,3)]
TH='manifold.throttle';COVERB=['intake_manifold.intake_bolts.1','intake_manifold.intake_bolts.2'];TFL=1.3                 # throttle flange: thickness, cm
GASKET=.12;FLANGE=1.35;X0=at(F).x;NX=X0-GASKET-FLANGE                       # head face, seat of the nuts
def P(p):return np.array(tuple(p),float)
def oval(i,grow=0):
    """port opening, seen along the axis: (y, z)"""
    c=at(i);w,h=size(i);r=h/2+grow;return disc_outline([(c.y+s*(w-h)/2,c.z,r) for s in(-1,1)],28)
def outline(lug=1.0,wall=.85,fil=.7):
    """gasket outline in (y, z): a ring round every port, a lug at every stud, webs between them"""
    C=m.CrossSection;q=[C([oval(i,wall)]) for i in PORTS]+[C.circle(lug,24).translate((b.y,b.z)) for b in bolts(F)]
    for i in PORTS:
        c=at(i)
        for b in bolts(F):
            if abs(b.y-c.y)<5.2:q.append(C.batch_hull([C.circle(lug*.8,16).translate((b.y,b.z)),C.circle(.9,16).translate((c.y+(b.y-c.y)*.45,c.z+(b.z-c.z)*.45))]))
    a,b=at(PORTS[0]),at(PORTS[3]);q.append(C([[(a.y,a.z-1.1),(b.y,a.z-1.1),(b.y,a.z+1.1),(a.y,a.z+1.1)]]))
    return C.batch_boolean(q,m.OpType.Add).offset(fil,m.JoinType.Round,2,24).offset(-fil,m.JoinType.Round,2,24)
def slab(c,x0,x1):
    """flat shape c in (y, z) from x0 to x1"""
    lo,hi=min(x0,x1),max(x0,x1);return c.extrude(hi-lo).transform(np.array([[0,0,1,lo],[1,0,0,0],[0,1,0,0]],float))
def runner(n):
    """centre line from the port, out, down and round the outside up into the top of the plenum"""
    c=at(PORTS[n]);y=c.y;f=(13,19,25,31)[n]                                   # f: where it enters the plenum
    x,z=NX,c.z;return[(x+.6,y,z),(x-1.9,y,z-.05),(x-4.6,y+(f-y)*.12,z-2.3),(x-8.6,y+(f-y)*.45,z-6.4),(x-14,f-1.6,z-7),(-31,f-2.6,-15.2),(-29.8,f-2,-8.6),(-25.5,f-.8,-5.6),(-21,f,-7)]
def manifold():
    it=[]
    pl=[(-21.9,32.8,-7.05),(-22.6,26,-6.7),(-22.4,18,-6.8),(-22.2,10,-7.4),(-22.8,6.4,-7.8)];it.append((f_chain(spline(pl,3),4.05),1));it.append((f_prism([(4.05*math.cos(a),4.05*math.sin(a)) for a in np.arange(28)*math.pi/14],2.6,(-21.65,34.7,-7.1),(0,1,0),(0,0,1),.8),.4))
    for n in range(4):
        q=spline(runner(n),7);k=np.linspace(0,1,len(q));it.append((f_chain(q,np.interp(k,[0,.2,.45,1],[1.75,1.95,2.45,2.7])),1.1))
        it.append((f_prism([(a,b) for a,b in((-1.5,-2.3),(1.5,-2.3),(1.5,2.3),(-1.5,2.3))],1.7,(NX+.5,at(PORTS[n]).y,at(PORTS[n]).z),(-1,0,0),(0,0,1),.35),1.3))
    for i in COVERB:q=P(at(i));it.append((f_chain([q-(0,0,2.0),q-(0,0,1.0)],1.15),.5))
    g=field(it,(-34.6,4,-25.2),(NX+.9,42.6,-1.4),.21,.03)
    g=cut(g,[M.cube((5,60,40)).translate((NX+.02,0,-40))])                                                  # nothing reaches past the flange
    cu,thf=throttle_flange(1);g=cut(g,cu+[Z(at(i).z,at(i).z+3,at(i).x,at(i).y,1.12,32) for i in COVERB])                      # flat seats under the two bolts on top
    fl=outline();ports=[slab(m.CrossSection([oval(i)]),X0+1,NX-1.2) for i in PORTS];holes=[X(X0+1,NX-1,b.y,b.z,.45,18) for b in bolts(F)]
    body=cut(union([g,slab(fl,X0-GASKET,NX)]),ports+holes)
    gk=paint(cut(slab(fl,X0,X0-GASKET-.004),ports+holes),'steel')
    dark=[paint(slab(m.CrossSection([oval(i,.05)]),NX-1.1,NX-1.25),'bore') for i in PORTS]
    fast=[]
    for b in bolts(F):q=(NX,b.y,b.z);fast+=[nut(q,(-1,0,0),.62,.3),paint(X(X0+.9,NX-.5,b.y,b.z,.38,16),'steel')]
    return union([body,gk,thf]+dark+fast)
def throttle_flange(s):
    """one of the two flanges at the throttle body (manual 6294): s = 1 the manifold's with the gasket, -1 the throttle body's.
    Returns what has to be cut out of the casting first, and the flange: square, round opening, four bolts"""
    p=P(at(TH));r=size(TH)/2;B=[P(b) for b in bolts(TH)];y0=p[1];y1=y0+s*TFL;g_=.1 if s>0 else 0
    out=prism(disc_outline([(b[2]-p[2],b[0]-p[0],.98) for b in B],24),TFL,(p[0],min(y0,y1),p[2]),(0,1,0),(0,0,1),.06)
    way=Y(y0-s,y0+s*4.2,p[0],p[2],r,56);holes=[Y(y0-s,y0+s*(TFL+.1),b[0],b[2],.41,18) for b in B];cs_=M.cube((14,20,14)).translate((p[0]-7,y0-20 if s>0 else y0,p[2]-7))
    cuts=[way,cs_]+holes+([Y(y1,y1-1.4,b[0],b[2],.88,28) for b in B] if s<0 else [])                    # s=-1: room for the bolt heads
    k=[paint(Y(y0+s*4.0,y0+s*4.25,p[0],p[2],r+.03,40),'bore')]
    if s>0:out=cut(out,[M.cube((14,1+g_,14)).translate((p[0]-7,y0-1,p[2]-7))]);k.append(paint(cut(prism(disc_outline([(b[2]-p[2],b[0]-p[0],1.02) for b in B],24),g_+.004,(p[0],y0,p[2]),(0,1,0),(0,0,1)),[way]+holes),'steel'))
    return cuts,union([cut(out,[way]+holes)]+k)
