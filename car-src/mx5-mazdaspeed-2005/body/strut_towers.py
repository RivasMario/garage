"""Strut towers and the black brackets on them that carry the strut bar.
Everything is built in the driver's-side frame (inboard = smaller x) and mirrored for the passenger's side; the two sides differ where the neighbours and the bar do.
Places come from the outline (body_if.py) and the joints: strut_tower_*.strut_bracket_*, front_shock_mount.tower*, body.strut_bar.*"""
from start import *
from csg import hull
AX,AY,TOP,FOOT=TOWER['x'],TOWER['y'],TOWER['top'],TOWER['foot'];T=TOP-at('front_shock_mount.tower').z        # sheet: the shock's mount lies on its underside
HAIR=.004                                # flat faces of the brackets stay this much under the bar's foot, so that the faces do not coincide
BARJ={1:'body.strut_bar.2',-1:'body.strut_bar.1'}
ab=lambda p:(abs(p[0]),p[1],p[2])
STUDS=[ab(p)[:2] for p in bolts('strut_tower_left.strut_bracket_left')]                                       # front inboard, rear outboard
def mir(g,s):return g if s>0 else g.mirror((1,0,0))
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def smin(a,b,k=.9):h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k/4      # minimum with a rounded bend
# ---------------------------------------------------------------- tower
def neighbours(s):
    """what stands on rail and shelf beside the foot, plan boxes x0,x1,y0,y1 and the height they reach"""
    if s>0:
        a=at('body.air_box');return [(a.x-9,a.x+.35,0,a.y+3.55,-19.4),(STEP,STEP_OUT+.3,0,STEP_Y[1]+.35,STEP_TOP+.3)]
    a,b=ab(at('body.purge_canister_bolts.1')),ab(at('body.valve_bracket'));w=size('body.valve_bracket');c=ab(at('power.shelf_thread'));return [(c[0]-1.25,c[0]+1.25,c[1]-1.25,c[1]+1.25,-23.2),(a[0]-9,a[0]+.9,0,a[1]+.9,-23.2),(b[0]-w[0]/2,b[0]+w[0]/2,0,b[1]+w[1]/2,-23.2)]
def free(s,A,z):
    """free distance from the axis at height z for all angles A: rays against the boxes, then smoothed"""
    n=len(A);L=np.full(n,99.)
    for x0,x1,y0,y1,h in neighbours(s):
        if z>h:continue
        for i,a in enumerate(A):
            c,d=math.cos(a),math.sin(a);t0,t1=0,99
            for u,lo,hi in((c,x0-AX,x1-AX),(d,y0-AY,y1-AY)):
                if abs(u)<1e-9:
                    if not lo<=0<=hi:t0=100
                    continue
                p,q=sorted((lo/u,hi/u));t0,t1=max(t0,p),min(t1,q)
            if t0<t1:L[i]=min(L[i],t0)
    L=np.minimum(L,12.5);m=np.min([np.roll(L,k) for k in(-2,-1,0,1,2)],0);w=np.exp(-(np.arange(-3,4)/1.5)**2);w/=w.sum();return sum(w[k+3]*np.roll(m,k) for k in range(-3,4))
RIB={1:(-62,-96,118,150),-1:(-92,-112,75,20)};PLUG={1:((-72,TOP-2.0),(65,TOP-8.1)),-1:((40,TOP-2.7),(-12,TOP-7.9))}
RF=11.3;FOOT_X=58.87                      # |x| where the foot ends outboard: inside the dome over the tyre
GND=5.68                                 # ground stud: radius of its place, the middle of the flat top ring
def ground_stud(s):
    """M6 stud for the lamps' ground, on the flat ring of the top: the joint's place if there is room for a flat of r 1.1 beside the bracket and the shock's nuts, else the nearest free place on the ring"""
    p=np.array(ab(at('power.strut_tower_stud')));b=bracket(s);Q=[(p[0],p[1])]+[(AX+GND*math.cos(a),AY+GND*math.sin(a)) for a in np.radians(np.arange(0,360,1.))]
    for x,y in sorted(Q,key=lambda q:math.dist(q,p[:2])):
        on=4.55<=math.hypot(x-AX,y-AY)-1.1 and math.hypot(x-AX,y-AY)+1.1<=6.82
        if on and min(math.dist((x,y),q) for q in STUDS)>2.4 and rod((x,y,TOP+.02),(x,y,TOP+1.4),1.1,32).min_gap(b,1.)>.1:print('ground stud',round(s*x,2),round(y,2),TOP,'moved by',round(math.dist((x,y),p[:2]),2));return x,y
def tower(s):
    gs=ground_stud(s) if s<0 else None;ga=math.degrees(math.atan2(gs[1]-AY,gs[0]-AX)) if gs else 0
    n=72;A=np.arange(n)*2*math.pi/n
    # outer face: radius, height under the top
    out=[(4.4,T),(4.4,.15),(4.45,.04),(4.6,0),(5.4,0),(6.65,0),(6.95,.05),(7.2,.2),(7.4,.45),(7.5,.8),(7.56,1.5),(7.62,2.3),(7.7,3.2),(7.8,4.1),(7.95,4.7),(8.3,5.15),(8.75,5.4),(9.0,5.75),(9.12,6.5),(9.2,7.6),(9.3,8.9),(9.42,9.8),(9.62,10.33),(9.95,10.62),(10.4,10.7),(RF,10.7)]
    out=[(r,TOP-h) for r,h in out];assert abs(out[-1][1]-T-FOOT)<1e-6
    F=np.array([free(s,A,z) for _,z in out]).T;c=np.cos(A);F=np.minimum(F,np.where(c>.3,(FOOT_X-AX)/np.maximum(c,.3),99.)[:,None]);base=np.zeros((n,len(out),3));grid=base.copy()
    # passenger's side: the edge of the top stands up as a rim, the middle is a cup; open towards the engine, where the bracket leaves
    lift=[0]*len(out)
    for j,v in((6,(.03,.75)),(7,(.05,1.45)),(8,(.32,1.72)),(9,(.52,1.5)),(10,(.55,1.0)),(11,(.35,.5)),(12,(.15,.1))):lift[j]=v
    for i,a in enumerate(A):
        d=math.degrees((a+math.pi)%(2*math.pi)-math.pi)      # 0 outboard, 90 rear, -90 front
        wide=math.exp(-((d+38)/52)**2)*(1 if s>0 else .4)    # the foot runs out forward and outboard
        up=smooth((d+128)/40)*smooth((142-d)/42) if s<0 else 0
        wg=smooth((24-abs(d-ga))/10) if gs else 0            # the flat is a little wider at the ground stud
        for j,(r,z) in enumerate(out):
            if 5<=j<=12:r+=.18*wg*min(1,(13-j)/4)
            if 10<=j<=18:
                r+=wide*(.0 if j<12 else .25 if j==12 else .55 if j==13 else .75 if j<18 else .5);z+=wide*(1.9*math.exp(-((j-15.5)/2.6)**2))      # the step climbs there
                rib=sum(math.exp(-((d-c+180)%360-180)**2/(2*3.4**2)) for c in RIB[s]);r+=.32*rib*smooth(min(j-9.5,18-j)/1.5)
            r=smin(r,F[i,j],.5) if 9<j<23 else min(r,F[i,j]+(j-23)*.012 if j>=23 else 99)
            xm=TOWER_FLAT if j>=23 else TOWER_FLAT-.65+.6*smooth((TOP-4.6-z)/4.5)       # flat side towards the engine, stands on the rail's top
            if math.cos(a)<-.2 and j<23:r=smin(r,(xm-AX)/math.cos(a),.9 if j>9 else .3)
            elif math.cos(a)<-.2:r=smin(r,(xm-AX)/math.cos(a),2.0)                       # corners of the flange rounded
            for g,(dr,dz) in((base,(0,0)),(grid,lift[j] or (0,0))):
                q=r+dr*up;x=AX+q*math.cos(a);g[i,j]=(x if x>xm else xm-(xm-x)*.02,AY+q*math.sin(a),z+dz*up)
    def normals(g):
        u=np.roll(g,-1,0)-np.roll(g,1,0);w=np.gradient(g,axis=1);m=np.cross(u,w);m/=np.maximum(np.linalg.norm(m,axis=2,keepdims=True),1e-9);return -m if m[0,5,2]>0 else m
    nm=normals(base);keep=[0,2,5,7,10,14,16,18,21,22,23,25];off=base+nm*T
    for i,a in enumerate(A):                                 # no flange where a neighbour stands close and on the flat side: the wall itself stands on the sheet below
        if F[i,24]<10.35 or base[i,24,0]<TOWER_FLAT+.05:off[i,20:]=base[i,20:]-T*np.array([math.cos(a),math.sin(a),0])
    inn=off[:,keep];inn[:,-1:,2]=FOOT;inn[F[:,24]>=10.35,-2,2]=FOOT;inn[:,0]=base[:,0]+np.stack([T*np.cos(A),T*np.sin(A),0*A],1);inn[:,2,2]=TOP-T;inn[:,1,2]=np.minimum(inn[:,1,2],TOP-T)
    ring=np.concatenate([grid,inn[:,::-1]],1);k=ring.shape[1];v=ring.reshape(-1,3);f=[]
    for i in range(n):
        for j in range(k):
            a,b,c,d=i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k;f+=[(a,b,c),(a,c,d)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();g=g.simplify(.012)
    adds=[];cuts=[rod((x,y,TOP-1),(x,y,TOP+1),.58,20) for x,y in STUDS];zf=FOOT+T
    for q in range(22):                                      # spot welds round the flange
        a=(q+.5)*2*math.pi/22;x,y=AX+10.75*math.cos(a),AY+10.75*math.sin(a);i=int(round(a/(2*math.pi)*n))%n
        if x>TOWER_FLAT+.6 and F[i,24]>11.25:adds.append(rod((x,y,zf-.1),(x,y,zf+.04),.32,12,.24))
    # weld along the straight foot on the rail's top
    yy=[p[1] for p in grid[:,22] if p[0]<TOWER_FLAT+.12];q=np.arange(min(yy)-.4,max(yy)+.41,.22)
    seam=pipe([(TOWER_FLAT-.02,y,FOOT+.06) for y in q],lambda t:.26+.03*math.sin(t*len(q)*2.2),8,raw=True)
    adds.append(paint(seam^M.cube((3,40,3)).translate((TOWER_FLAT-1.5,AY-20,FOOT)),'weld'))
    for c,z in PLUG[s]:                                      # pressed holes with a rubber plug
        a=math.radians(c);i=int(round(a/(2*math.pi)*n))%n;j=int(np.argmin(abs(base[i,:,2]-z)+(np.arange(len(out))<9)*9));p=grid[i,j]
        adds.append(paint(rev([(0,-.35),(.78,-.35),(.78,.0),(1.0,.0),(1.02,.1),(.9,.2),(.62,.22),(.5,.12),(0,.12)],p,-nm[i,j],20),'rubber'))
    g=cut(union([g]+adds),cuts)
    if gs:                                                   # paint off round the stud, stud pressed in from above
        x,y=gs;L=1.0;P=[(0,-.12),(.24,-.12)];k=6
        for i in range(k):P+=[(.255,L*(i+.05)/k*.92+.02),(.3,L*(i+.5)/k*.92+.02)]
        g=cut(g,[paint(rod((x,y,TOP-.012),(x,y,TOP+.6),.85,28),'steel')]);g=union([g,paint(rev(P+[(.25,L*.94),(.2,L),(0,L)],(x,y,TOP),(0,0,1),16),'zinc')])
    return g
# ---------------------------------------------------------------- brackets
def box(L,r):
    """rounded box through levels of corner points"""
    b=[[ball((x,y,z),r,16) for x,y in P] for z,P in L]
    return union([hull(*a,*c) for a,c in zip(b,b[1:])]) if len(b)>2 else hull(*b[0],*b[1])
class Shell:
    """folded sheet box of thickness t with bends of radius R; beads are pressed outwards"""
    def __init__(s,L,R=.7,t=.3):s.L,s.R,s.t=L,R,t;s.out=box(L,R);s.inn=box(L,R-t);s.add=[];s.cut=[]
    def bead(s,reg,h=.28):
        s.add.append(box(s.L,s.R+h)^reg(0));s.cut.append(box(s.L,s.R-s.t+h)^reg(.24))
    def solid(s,adds=(),cuts=()):
        return cut(union([cut(union([s.out]+s.add),[s.inn]+s.cut)]+list(adds)),cuts)
def upright(pts,d,p0,L):
    """prism along the horizontal direction d from p0; pts (across, z)"""
    d=np.array([d[0],d[1],0.]);d/=np.linalg.norm(d);return prism([(z,a) for a,z in pts],L,(p0[0],p0[1],0),d,(0,0,1))
def pill(x0,x1,z0,z1,q=0):
    r=(x1-x0)/2-q;c=(x0+x1)/2;h=(x1-x0)/2;return [(c+r*math.cos(a),z1-h+r*math.sin(a)) for a in np.linspace(0,math.pi,11)]+[(c-r*math.cos(a),z0+h-r*math.sin(a)) for a in np.linspace(0,math.pi,11)]
def slot(x0,x1,z0,z1,q=0):
    """standing round-ended outline, shrunk by q"""
    r=(x1-x0)/2-q;c=(x0+x1)/2;return [(c+r*math.cos(a),z1-(x1-x0)/2+r*math.sin(a)) for a in np.linspace(0,math.pi,13)]+[(c-r,z0+q),(c+r,z0+q)]
def hit(g,o,d):
    """first point of the solid g on the ray from o along d"""
    m=g.to_mesh();v=np.array(m.vert_properties)[:,:3].astype(float);a,b,c=(v[np.array(m.tri_verts)[:,k]] for k in range(3));e,f=b-a,c-a;h=np.cross(d,f);D=(e*h).sum(1);D[abs(D)<1e-12]=1e-12
    u=((o-a)*h).sum(1)/D;q=np.cross(o-a,e);w=(q@d)/D;t=(f*q).sum(1)/D;k=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)&(t>0);return o+d*t[k].min()
def front_lap(s_out,L,R,A,B,z0,zt):
    """the top plate laps over the front wall and is welded along its edge"""
    d=np.array([B[0]-A[0],B[1]-A[1],0]);ln=np.linalg.norm(d);d/=ln;nf=np.array([d[1],-d[0],0])
    reg=prism([(-.55,-.35),(2,-.35),(2,ln+.35),(-.55,ln+.35)],zt-z0,(A[0],A[1],z0),(0,0,1),nf)
    lap=box(L,R+.2)^reg;k=int(ln/.14);P=[]
    for i in range(k+1):
        q=i/k*(ln+.5)-.25;P.append(hit(s_out,np.array([A[0],A[1],0])+d*q+nf*3+np.array([0,0,z0-.03]),-nf)+nf*.04)
    rr=lambda u:.19+.045*abs(math.sin(u*k*.62));m=[int(.16*k),int(.84*k)];w=[]      # weld in scales, bright in the middle where the paint is gone
    for a,b,c in((0,m[0],'metalblk'),(m[0],m[1],'castdk'),(m[1],k,'metalblk')):w.append(paint(pipe(P[a:b+1],lambda u,a=a,b=b:rr((a+u*(b-a))/k)*(1 if c=='castdk' else .9),10,raw=True),c))
    return lap,w
def room():
    """air for the shock's rubber mount and rod end in the tower's hole, and for nuts and a socket on its studs"""
    c=lambda x,y:rod((x,y,TOP+T),(x,y,TOP+T+2.6),1.38,24)
    return [rev([(0,TOP-3),(4.25,TOP-3),(4.25,TOP+.6),(3.9,TOP+1.1),(3.3,TOP+1.5),(2.9,TOP+2.4),(2.0,TOP+3.4),(1.65,TOP+4.2),(1.65,TOP+5.3),(0,TOP+5.3)],(AX,AY,0),(0,0,1),36)]+[c(*p) for p in STUDS]+[rod((x,y,TOP-.5),(x,y,TOP+.8),.58,20) for x,y in STUDS]
def weldnuts(s,z,t=.3):
    """nuts welded under the top plate at the bar's bolts; the holes go through"""
    a=[];c=[];r=size_bolt(s)/2+.02
    for p in bolts(BARJ[s]):
        x,y,_=ab(p);b=z-t;a+=[rod((x,y,b+.05),(x,y,b-.2),1.0,20),rod((x,y,b-.1),(x,y,b-.75),.86,6),rod((x,y,b-.7),(x,y,b-.82),.86,6,.72)];c.append(rod((x,y,z+.3),(x,y,b-1),r,18))
    return a,c
def size_bolt(s):
    from anchors import JOINTS
    return JOINTS[BARJ[s]]['bolt']
def slab(*p,y0,y1):
    """upright plate square to y: outline points (x, z), rounded"""
    return hull(*[rod((x,y0,z),(x,y1,z),r,16) for x,z,r in p])
def strip(P,y0,y1,t):return union([hull(*[rod((x,y0,z),(x,y1,z),t/2,10) for x,z in e]) for e in zip(P,P[1:])])
def bracket(s):
    R=.7;t=.3;B=ab(at(BARJ[s]));z=B[2]-HAIR;w,l=(4.6,12.0) if s>0 else (4.8,12.1);x0,x1,y0,y1=B[0]-w/2+R,B[0]+w/2+R*-1,B[1]-l/2+R,B[1]+l/2-R
    r=lambda *q:[(AX+a,AY+b) for a,b in q];g=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    if s>0:                              # one wide foot over both studs
        low=r((-5.1,-4.3),(-4.2,-5.1),(2.0,-5.2),(4.9,-2.4),(5.5,2.4),(4.9,5.0),(-4.2,5.6),(-5.7,4.1))
        mid=[(x0+.45,y0),(x1,y0),(x1,y1),(x0+.45,y1)];zm=z-5.3
    else:                                # narrower: foot over the front stud, a tongue reaches back to the rear one
        low=r((-5.1,-4.3),(-4.2,-5.1),(1.2,-5.1),(2.2,-3.7),(1.6,1.8),(-.5,4.6),(-4.4,4.9),(-5.7,3.5))
        mid=[(x0+.3,y0+.1),(x1+.2,y0),(x1+.2,y1-3),(x1-.9,y1-.4),(x0+.3,y1-.4)];zm=z-4.9
    low=[tuple(np.array(p)+(np.array(q)-p)*u) for p,q in zip(low,low[1:]+low[:1]) for u in(.13,.87)]                 # corners broken twice
    L=[(TOP+R,low),(zm,mid),(z-R,g)];b=Shell(L,R,t)
    ribs=((19.0,23.2) if s>0 else (18.6,22.6))
    for y in ribs:b.bead(lambda q:upright(pill(-1.0,1.0,TOP+1.6,z-2.0,q),(-1,0),(AX-4.4,y),12),.25)                # beads in the wall towards the engine
    cuts=[]                                                                                                       # in the folded box, before gusset and tongue
    # open outboard: a turned edge stays all round
    zb,zu=TOP+.95,z-1.5;ya,yb=y0+.75,(y1+R-.02-t if s>0 else y1-1.2);xi=x1-.4
    cuts.append(hull(*[rod((x,ya,h),(x,yb,h),.35,12) for x,h in((xi+.2,zu-.35),(AX+12,zu-.35),(AX+12,zb+.35),(AX-1.2,zb+.35),(xi+.2,zm-1))]))
    if s<0:cuts.append(hull(*[rod((x,y1-1.6,h),(x,y1+4,h),.5,12) for x,h in((AX-1.8,zb+.5),(AX+8,zb+.5),(x1-.45,zu-.6),(AX+8,zu-.6))]))        # open to the rear above the tongue
    cuts.append(upright(slot(-1.35,1.35,TOP+.6,TOP+2.9),(0,-1),(STUDS[0][0]+1.7,y0+1.3),4))                              # arch in front of the nut
    cuts.append(rod((x1-1.85-(s<0)*.4,y1-1,zm+.6),(x1-1.85-(s<0)*.4,y1+3,zm+.6),.9 if s>0 else .75,24))                                                        # drain and paint hole in the rear wall
    lap,seam=front_lap(b.out,L,R,(x0+.05,y0),(x1,y0),z-3.0,z);adds=[];late=room()
    if s>0:                              # triangular gusset behind, folded forward along its edge
        ye=y1+R-.02;P=[(x1+.6,z-.75),(x1+5.6,z-4.4),(x1+6.0,z-5.4),(AX+3.6,TOP+.45)];Q=np.array(P);e=np.diff(Q,axis=0);e/=np.linalg.norm(e,axis=1)[:,None];no=np.c_[-e[:,1],e[:,0]]
        E=[Q[0]+no[0]*.15]+[Q[i]+(no[i-1]+no[i])*.15/(1+no[i-1]@no[i]) for i in(1,2)]+[Q[3]+no[2]*.15];E[3]=E[2]+(E[3]-E[2])*((E[2][1]-TOP-3.1)/(E[2][1]-E[3][1]));turn=lambda a,b,d:strip(E,a,b,d)       # ends above the room for the nut
        adds+=[slab(*[(x,h,.3) for x,h in P+[(AX-3.6,TOP+.45),(x1-.6,z-.75)]],y0=ye-t,y1=ye),turn(ye-1.05,ye-.01,t)]
        late.append(rod((x1+2.9,ye-3,z-6.0),(x1+2.9,ye+1,z-6.0),.85,24))
    else:                                # tongue under the rear nut with an upturned edge
        cuts.append(M.cube((8,12.8,1.3)).translate((AX-1,AY-4.7,TOP-.2)))
        c=lambda q,a,e,k:rod((q[0],q[1],a),(q[0],q[1],e),k,24);x,y=STUDS[1];lo,hi=TOP,TOP+t
        adds+=[hull(c((x-4.2,y-1.6),lo,hi,1.2),c((x-4.4,y+.3),lo,hi,1.3),c((x,y),lo,hi,1.28),c((x-.2,y-2.2),lo,hi,1.0))]
        adds+=[strip_up([(x-5.0,y+1.47),(x-.5,y+1.26),(x+.62,y+1.0),(x+1.12,y+.4)],TOP+.02,TOP+1.15,.15)]
    na,nc=weldnuts(s,z)
    return cut(union([cut(b.solid([lap]+seam),cuts)]+adds+na),late+nc).simplify(.008)
def strip_up(P,a,e,r):return union([hull(*[rod((x,y,a),(x,y,e),r,10) for x,y in q]) for q in zip(P,P[1:])])
if __name__=='__main__':
    O=[]
    for s in(1,-1):
        S=SIDE[s];O+=[make('strut_tower_'+S,mir(tower(s),s),'body'),make('strut_bracket_'+S,mir(bracket(s),s),'metalblk')]
    save('strut_towers',O);print('TOTAL',sum(len(o.data.polygons) for o in O))
