"""Aluminum pedal covers with rubber inserts, as on the car: sheet metal shell with a rounded edge, a rubber mat inside whose bars stand a little proud of the slots.
Drawn flat: x = car x (outboard), y = down along the pad, z = out of the pad, 0 = top of the rubber (the finished surface). Shapes and slot places from the scan of the car."""
import math,numpy as np
from csg import M,m,paint,cut,union
import pd_clutch as P
A=np.array;RUB,TA,SHEET=.10,.42,.16
def outline(c,hw,v0,v1,r=.75,d=0,n=26,level=False):
    """c(v) = middle line, hw(v) = half width; v0 top end, v1 lower end (y down). d: moved in"""
    vs=np.linspace(v0,v1,n) if abs(c(v0)-c(v1))+abs(hw(v0)-hw(v1))>1e-6 else A([v0,v1])
    g=lambda v:(c(v+.01)-c(v-.01))/.02
    def p(v,s):
        if level:return (c(v)+s*hw(v),v)
        a=math.atan(g(v));return (c(v)+s*hw(v)*math.cos(a),v-s*hw(v)*math.sin(a)*(1 if v0+1.5<v<v1-1.5 else 1))
    L=[p(v,-1) for v in vs];R=[p(v,1) for v in vs[::-1]];q=[(*L[0],r),*[(*x,0) for x in L[1:-1]],(*L[-1],r),(*R[0],r),*[(*x,0) for x in R[1:-1]],(*R[-1],r)]
    # corners need straight ends long enough for the radius: drop close neighbours
    k=[q[0]]+[x for x in q[1:] if x[2] or min(math.dist(x[:2],y[:2]) for y in q if y[2])>r*1.25]
    o=P.fil(k,r,5);return P.inset(o,d) if d else o
def at(c,v,off):
    a=math.atan((c(v+.01)-c(v-.01))/.02);return c(v)+off*math.cos(a),v-off*math.sin(a),a
def pos(c,v,off,level=False):return (c(v)+off,v) if level else at(c,v,off)[:2]
def screw(x,y,shank):
    """low flat head with a socket, thread behind it (only a flat disc with a dark middle is seen in the scan: drive is an estimate)"""
    import csg as c
    h=union([c.rev([(0,-.28),(.27,-.28),(.27,-.10),(.48,-.097),(.50,-.075),(.50,-.03),(.44,.03),(0,.03)],(x,y,0),(0,0,1),28),M.cylinder(shank,.2,.2,14).translate((x,y,-.25-shank))])
    return paint(cut(h,[M.cylinder(.3,.19,.19,6).translate((x,y,-.17))]),'steel')
def cover(wrap,c,hw,v0,v1,slots,r=.75,sh=.50,holes=(),fine=.62,level=False):
    """slots: (v, sideways off the middle line, length). holes: (v, off, radius) for screws. wrap: lays a flat solid on the pad's curve -> aluminum, rubber"""
    zt,zb=-RUB,-RUB-TA;ed=.17;prof=[(zb,0),(zt-ed,0),(zt-ed*.62,ed*.076),(zt-ed*.29,ed*.29),(zt-ed*.076,ed*.62),(zt,ed)]
    def bar(v,off,L,d,z0,z1,b):
        x,y,a=(c(v)+off,v,0) if level else at(c,v,off);w,l=sh/2-d,L/2-d;k=6;pts=[(s*(l-w)+w*math.cos(t+(0 if s>0 else math.pi)),w*math.sin(t+(0 if s>0 else math.pi))) for s in(1,-1) for t in np.linspace(-math.pi/2,math.pi/2,k+1)]
        ca,sa=math.cos(-a),math.sin(-a);q=[(x+u*ca-t*sa,y+u*sa+t*ca) for u,t in pts];return P.slab(q,z1-z0,prof=[(0,0),(z1-z0-b,0),(z1-z0,b)] if b else [(0,0),(z1-z0,0)]).translate((0,0,z0))
    # everything is curved before it is cut: vertices then sit on the edge strips in regular rows and the rounded edge shades evenly
    den=lambda P_:A([p+(q-p)*i/k for p,q in zip(P_,np.roll(P_,-1,0)) for k in [max(1,math.ceil(np.linalg.norm(q-p)/fine))] for i in range(k)])
    w=lambda g:wrap(g.refine_to_length(fine*1.25))
    sh_=w(P.slab(den(outline(c,hw,v0,v1,r,level=level)),1,prof=prof));inn=w(P.slab(den(outline(c,hw,v0,v1,r,SHEET,level=level)),1,prof=[(zb-.1,0),(zt-SHEET,0)]))
    cu=[inn]+[w(bar(v,f,L,0,zt-.5,zt+.2,0)) for v,f,L in slots]+[w(M.cylinder(1,q,q,20).translate((*pos(c,v,f,level),zt-.6))) for v,f,q in holes]
    al=cut(sh_,cu);mat=w(P.slab(den(outline(c,hw,v0,v1,r,SHEET+.012,level=level)),1,prof=[(zb+.012,0),(zt-SHEET-.006,0)]))
    ru=union([mat]+[w(bar(v,f,L,.012,zt-SHEET-.05,-.005,.05)) for v,f,L in slots])
    if holes:ru=cut(ru,[w(M.cylinder(1,q+.03,q+.03,20).translate((*pos(c,v,f,level),zt-.8))) for v,f,q in holes])
    return paint(al,'alu'),paint(ru,'tapeblk')
