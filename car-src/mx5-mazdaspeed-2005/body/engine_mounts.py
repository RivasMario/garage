"""Engine mounts: a cast bracket on each side of the block, the rubber mount under it, bolts to the block, nuts under the crossmember seat.
Everything is drawn in u = |x| and mirrored for the right side. Estimates: shape of the castings, 3 bolts a side."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from start import *
from csg import f_prism,f_rev,f_chain,field,hull,thread
import math
YA=22.5                                                                   # middle plane of the arm
PLATE=.35                                                                 # thickness of the crossmember seat under the mount, as in the nut joints
# bolts: (y, z, u of the surface behind the bracket). The third one on the right uses the block's own threaded boss
BOLTS={1:[(21.1,-44.25,None),(24.0,-44.25,None),(23.95,-41.45,None)],-1:[(21.1,-44.25,None),(24.0,-44.25,None),(21.0,-38.0,9.2)]}
T=1.25                                                                    # thickness of the flange on the block
def side(pts,y,w,rd=.12):
    """plate standing across the car: outline (u,z), w wide about y"""
    return f_prism([(a,-b) for a,b in pts],w,(0,y-w/2,0),(0,1,0),(1,0,0),rd)
def slab(a,b,wa,wb,t,ya=YA,yb=YA,rd=.32):
    """flange of the arm from a to b (u,z), width wa to wb, t thick, centred on the line"""
    a=np.array([a[0],0,a[1]],float);b=np.array([b[0],0,b[1]],float);L=np.linalg.norm(b-a);e=(b-a)/L;n=np.cross(e,(0,1,0))
    return f_prism([(0,ya-wa/2),(L,yb-wb/2),(L,yb+wb/2),(0,ya+wa/2)],t,a-n*t/2,n,e,rd)
def face(pts,u,t,rd=.3):
    """plate against the block: outline (y,z) from u outwards"""
    return f_prism([(a,b) for a,b in pts],t,(u,0,0),(1,0,0),(0,1,0),rd)
def tri(pts,r):
    """window: outline (u,z) drawn in by r, so the rounding brings it back"""
    return side(pts,YA,9,r)
def bracket(s,F,C):
    """F: u of the block face, C: centre of the mount seat (u,y,z)"""
    e0,e1=C[2]+4.8,C[2]+6.55                                              # eye over the mount, under and upper face
    uo=F+T;eye=(C[0],C[1])
    if s>0:
        out=[(20.05,-45.65),(25.15,-45.65),(25.15,-40.7),(24.6,-40.3),(23.1,-40.3),(20.05,-42.9)]
        top=[(F+.4,-41.0),(C[0]-1.2,e1-.45)];low=[(F+.4,-45.35),(C[0]-1.2,e0+.42)]
    else:
        out=[(20.05,-45.65),(25.15,-45.65),(25.15,-42.6),(23.3,-39.2),(22.0,-38.4),(20.05,-39.6)]
        top=[(F+.3,-38.9),(C[0]-1.2,e1-.45)];low=[(F+.4,-45.35),(C[0]-1.2,e0+.42)]
    L=lambda q,u:q[0][1]+(q[1][1]-q[0][1])*(u-q[0][0])/(q[1][0]-q[0][0])   # height of a flange line at u
    it=[(face(out,F-.6,T+.6),0),
        (side([top[0],top[1],low[1],low[0]],YA,.75,.1),.7),                                             # web
        (slab(*top,1.7,3.4,.84,YA,C[1]),.55),(slab(*low,3.0,3.5,.84,YA,C[1]),.55),                         # its two flanges
        (f_rev([(0,e0-.2),(2.2,e0-.3),(2.2,e0+.7),(1.85,e1-.2),(0,e1-.2)],(C[0],C[1],0),(0,0,1),.2),.7)]   # eye
    for y,z,b in BOLTS[s]:
        f=F if b is None else b
        it.append((f_rev([(0,f-.2),(1.16,f-.2),(1.16,uo+.1),(1.02,uo+.42),(0,uo+.42)],(0,y,z),(1,0,0),.08),.45))
    # two windows leave a slanting rib in the web
    a,b,c=(F+2.45,F+6.6,C[0]-4.3) if s>0 else (F+2.5,F+7.6,C[0]-4.2);g=.8
    it+=[(tri([(a,L(low,a)+g),(b-1.1,L(low,b-.9)+g),(a,L(top,a)-g)],.42),-.4),
         (tri([(a+1.7,L(top,a+1.7)-g-.1),(b+.45,L(low,b+.45)+g),(c,L(low,c)+g),(c,L(top,c)-g)],.42),-.4)]
    if s<0:                                                               # threaded boss for an earth strap on the rear edge of the upper flange
        it.append((f_rev([(0,L(top,19.4)-.55),(.72,L(top,19.4)-.55),(.72,L(top,19.4)+.5),(0,L(top,19.4)+.5)],(19.4,23.75,0),(0,0,1),.12),.5))
    else:                                                                 # eyelet for a harness clip
        it+=[(f_chain([(21.2,23.6,L(low,21.2)),(21.2,24.9,L(low,21.2)+.05)],.55),.5)]
    g=field(it,(min(F,9.2)-.6,19.2,-49.4),(C[0]+3.1,26.0,-36.2),.15,.045)
    # machined faces and holes
    big=lambda lo,hi:M.cube([h-l for l,h in zip(lo,hi)]).translate(lo)
    cu=[big((0,10,-60),(F,30,-39.4 if s<0 else -30)),rod((C[0],C[1],e0-3),(C[0],C[1],e0),3.4,40),rod((C[0],C[1],e1),(C[0],C[1],e1+3),1.72,32),rod((C[0],C[1],e0-1),(C[0],C[1],e1+1),.66,20)]
    if s<0:cu.append(big((0,10,-41),(9.215,30,-30)))
    for y,z,b in BOLTS[s]:cu+=[rod((uo+.35,y,z),(uo+4,y,z),1.06,28),rod((5,y,z),(uo+1,y,z),.58,18)]
    cu.append(rod((21.2,25.0,-50),(21.2,25.0,-40),.24,14) if s>0 else rod((19.4,23.75,-44.2),(19.4,23.75,-38),.32,14))
    # locating pin of the mount in the eye
    cu.append(rod((C[0]-1.55,C[1],e0-1),(C[0]-1.55,C[1],e0+.6),.26,14))
    g=cut(g,cu);return max(g.decompose(),key=lambda q:q.volume()),e0,e1,uo+.35
def mount(C,e0,e1):
    """rubber between two pressed shells, stud through both"""
    p=(C[0],C[1],C[2]);up=(0,0,1);h=e0-C[2]
    cup=rev([(.3,0),(3.25,0),(3.35,.08),(3.35,.24),(3.27,.32),(2.98,.36),(2.86,.5),(2.84,1.62),(2.92,1.76),(3.06,1.8),(3.12,1.9),(3.06,2.02),(2.88,2.03),(2.68,1.9),(2.6,1.7),(2.6,.35),(.3,.35)],p,up,36)
    rub=rev([(.4,.3),(2.62,.3),(2.62,1.86),(2.78,2.12),(2.86,2.36),(2.78,2.6),(2.5,2.8),(2.34,3.02),(2.36,3.22),(2.56,3.4),(2.74,3.62),(2.78,3.9),(2.68,h-.52),(2.6,h-.26),(.4,h-.26)],p,up,36)
    cap=rev([(.4,h),(2.55,h),(2.82,h-.06),(2.98,h-.2),(3.04,h-.62),(2.98,h-.7),(2.86,h-.68),(2.78,h-.34),(2.6,h-.28),(.4,h-.28)],p,up,36)
    q=lambda z,x=0:(C[0]+x,C[1],z)
    st=[thread(q(C[2]-2.35),q(C[2]+.1),.58,.2),paint(rod(q(C[2]+.05),q(e1+1.3),.5,16),'steel'),thread(q(e1+1.2),q(e1+1.75),.58,.18)]
    pin=paint(rod(q(e0-.05,-1.55),q(e0+.5,-1.55),.24,14),'zinc')
    top=paint(union([rod(q(e1-.03),q(e1+.22),1.55,28),rod(q(e1+.2),q(e1+.4),1.3,28,1.22),rod(q(e1+.36),q(e1+1.25),1.0,6),rod(q(e1+1.25),q(e1+1.38),1.0,6,.84)]),'zinc')
    return [paint(cup,'metalblk'),paint(rub,'rubber'),paint(cap,'metalblk'),*st,pin,top]
def big_nut(C):
    """washer and hexagon nut on the threads of the lower stud, below the seat"""
    z=C[2]-PLATE-.01;q=lambda h:(C[0],C[1],z-h)
    g=union([rod(q(0),q(.27),2.0,32),rod(q(.25),q(.45),1.32,28,1.2),rod(q(.4),q(1.28),1.0,6),rod(q(1.28),q(1.42),1.0,6,.82)])-rod(q(-.2),q(2),.52,20)
    return g
objs=[];BL=[];NU=[]
for s in(1,-1):
    k='2' if s>0 else '1';F=abs(at('engine_block.engine_mounts.'+k).x);c=at('subframe.engine_mounts.'+k);C=(abs(c.x),c.y,c.z)
    flip=(lambda g:g) if s>0 else (lambda g:g.mirror((1,0,0)))
    b,e0,e1,seat=bracket(s,F,C)
    g=union([paint(b,'castdk'),*mount(C,e0,e1)])
    print(SIDE[s],'casting',b.num_tri(),'all',g.num_tri(),'pieces',len(g.decompose()))
    objs.append(make('engine_mount_'+SIDE[s],flip(g),'castdk'))
    for y,z,bk in BOLTS[s]:
        f=F if bk is None else bk;p=(seat+.036,y,z)
        BL.append(flip(union([csg.bolt(p,(1,0,0),.68,washer=1.36),rod((f-1.7,y,z),(seat+.1,y,z),.5 if bk is None else .45,14)])))
    NU.append(flip(big_nut(C)))
objs+=[make('engine_mount_bolts',union(BL),'zinc'),make('engine_mount_nuts',union(NU),'zinc')]
save('engine_mounts',objs)
