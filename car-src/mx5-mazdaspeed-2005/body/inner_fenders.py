"""The two inner fenders: pressed panels from the outer top edge of the frame rail to the ledge under the wing, bay floor and top of the wheel arch above, wheel house below.
Worked out for positive x and mirrored at the end: s=+1 left, -1 right. `Side.G` = grid of the face seen from the bay.
The panel stays out of the tyre: beside it the shelf ends at |x| Side.foot and climbs over the tyre as a dome, on top of the dome stands the wall under the wing."""
from start import *
import bmesh,json
from scipy.spatial import cKDTree
from anchors import JOINTS
T_=.25;TOL=.004;TRI=15500;JIT=2e-4;YF,YR=FENDER_Y;TX,TY,RO,RR=TOWER['x'],TOWER['y'],TOWER['r_foot']-.8,TOWER['r_foot']+1.9
RF=46.4                                                   # outer face of the frame rail (checked below)
OPEN_X=RF+.6                                              # |x| of the straight inboard side of the opening for the strut
RNG=np.random.default_rng(3)                              # a hair of unevenness keeps the mesh regular through the exact cuts
WY,WZ,WR=WHEEL['y'],WHEEL['z'],WHEEL['r']+1.5               # wheel centre in side view, radius of the arch (upper face)
CLR=WHEEL['r']+1.2;XT=WHEEL['x'][0]-1.03                  # nothing of the wheel house inside this radius, outboard of this |x|
WRF={1:WR+1.2,-1:WR}                                               # the panel in front of the wheel stands further off on the driver's side: there the turned tyre swings out
assert all(abs(rail(y)[1]-RF)<1e-6 for y in np.linspace(YF,YR,9))
def J(i,sg=1):
    """place and direction of a joint, turned over to positive x"""
    m=np.array((sg,1,1),float);return np.array(at(i),float)*m,np.array(axis(i),float)*m
# charge air pipe: comes up through the tongue in front of the panel and is bolted under it
PIPE,_=J('body.air_pipe_4');_p,_d=J('air_pipe_4.air_hose_5');TONGUE=PIPE[2]+T_;HOLE=_p+_d*((TONGUE-_p[2])/_d[2]);HOLE_R=size('air_pipe_4.air_hose_5')/2+.51
LF=PIPE[1]-1.7                                            # front edge of the tongue
BOXF={1:HOLE[1]+HOLE_R+.55,-1:YF}                         # front end of the closed box in front of the wheel
A=lambda *p:np.array(p,float)
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def pill(u,v,a,b,w,h,e=.45):
    """pressed bar from a to b, half width w, height h, slope e wide"""
    d=A(*b)-A(*a);t=np.clip(((u-a[0])*d[0]+(v-a[1])*d[1])/max(d@d,1e-9),0,1);r=np.hypot(u-a[0]-t*d[0],v-a[1]-t*d[1]);return h*sm((w+e/2-r)/e)
def pad(u,v,u0,u1,v0,v1,r,h,e=.5):
    """pressed rounded rectangle"""
    qx=np.abs(u-(u0+u1)/2)-(u1-u0)/2+r;qy=np.abs(v-(v0+v1)/2)-(v1-v0)/2+r;d=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r;return h*sm((e/2-d)/e)
def bez(a,b,c,n):
    t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def arch(y):return WZ+np.sqrt(np.maximum(WR**2-(y-WY)**2,0))
def smax(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.maximum(a,b)+h*h*k*.25
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def bump(y,a,b,e,f=None):return float(sm((y-a+e)/e)*sm((b+(f or e)-y)/(f or e)))
def corner(a,p,b,r,n):
    """rounded corner at p between the points a and b, r = distance of its ends from p"""
    u=a-p;v=b-p;lu,lv=np.linalg.norm(u),np.linalg.norm(v);r=min(r,.46*lu,.46*lv);return bez(p+u/max(lu,1e-9)*r,p,p+v/max(lv,1e-9)*r,n)
_y=np.arange(-40,70,.1);WALL={}
for _s in(1,-1):
    _x=np.array([ledge(_s,v)[0] for v in _y])
    if _s>0:                                              # straight behind the lamp ballast's bracket
        p,_=J('body.xenon_bracket.1');w=size('body.xenon_bracket.1')[0]/2+.5;k=(_y>p[1]-w)&(_y<p[1]+w);_x[k]=p[0]
    _k=np.exp(-(np.arange(-15,16)/5.)**2);WALL[_s]=np.convolve(np.pad(_x,15,mode='edge'),_k/_k.sum(),'valid')
STEER=np.radians(np.linspace(-27,27,55));KING=62.0          # the tyre turns about this |x|; at 27 degrees it comes within a centimetre of the frame rail, so more is not possible
def swept(x,y,g=1.0):
    """height that the turning tyre reaches at (x, y), with g of air round it"""
    x=np.asarray(x,float);h=np.full(x.shape,-99.)
    for t in STEER:
        X=(x-KING)*math.cos(t)-(y-WY)*math.sin(t)+KING;Y=(x-KING)*math.sin(t)+(y-WY)*math.cos(t);k=(X>WHEEL['x'][0]-g)&(X<WHEEL['x'][1]+g)&(np.abs(Y)<WHEEL['r']+g);h=np.where(k,np.maximum(h,WZ+np.sqrt(np.maximum((WHEEL['r']+g)**2-Y*Y,0))),h)
    return h
def eased():
    """driver's side, in front of the strut tower, where no joint is in the way: |x| of foot and top of the dome's side that let the turned tyre pass"""
    X=np.arange(47,62,.05);yy=np.arange(-8,20,.1);F=[];K=[];m=XT-T_
    for y in yy:
        h=swept(X,y);z0=SHELF-T_;f=np.nonzero(h>z0)[0];zt=float(arch(y))
        d=RR+.1;w=TX+math.sqrt(max(d*d-(y-TY)**2,0)) if y<TY else m                    # stays off the tower's foot
        a=X[f[0]]-T_ if len(f) else m;a=min(max(a,w if y>TY-d else 0,50.7),m);b=a+.5
        if len(f) and zt>SHELF+.5:
            k=(h>z0+.4)&(X>a);q=(X[k]-T_-a)/(np.minimum(h[k],zt-T_)-z0) if k.any() else np.array([9.]);b=a+max(float(q.min())*(zt-SHELF),.3)
        F.append(a);K.append(min(b,a+5.5,m))
    k=np.exp(-(np.arange(-30,31)/12.)**2);k/=k.sum();c=lambda v:np.convolve(np.pad(v,30,mode='edge'),k,'valid');return yy,c(F),c(K)
EASED=eased()
class Side:
    def __init__(s,sg):
        s.sg=sg;s.L=sg>0;s.seats=[] if s.L else [(*J(i,sg)[0][:2],*(np.ones(2)*size(i)/2)) for i in('body.coolant_reservoir.1','body.coolant_reservoir.2','body.valve_bracket')];y0=LF if s.L else YF;s.y=np.linspace(y0,YR,int((YR-y0)/.42)+1)
        s.flat=[(*J(i,sg)[0],max(np.atleast_1d(size(i)))/2) for i in(('body.fresh_air_duct','front_fender.top.2','front_fender.top.3') if s.L else('front_fender.top.2.passenger','front_fender.top.3.passenger'))]
        g=[s.section(y) for y in s.y];s.G=np.array(g);i=s.seg['ledge'].start+30;s.G=s.G+s.normals()[...,None]*0 if 0 else s.G
        s.N=s.normals();s.G=s.G+s.N*s.press(s.G)[...,None]
        q=s.G[:,s.seg['ledge']]                           # flat seats in the sloping ledge
        for x,y,z,r in s.flat:d=np.hypot(q[...,0]-x,q[...,1]-y);w=1-sm((d-r-.25)/1.1);q[...,2]=q[...,2]*(1-w)+z*w
        if not s.L:                                       # field for the fuse box: flat under its bracket, a raised seat for the loom's clip in it
            q=s.G[:,s.seg['wall']];b,_=J('body.fuse_box_bracket.2',sg);c,_=J('power.wall_clip',sg);y,z=q[...,1],q[...,2]
            w=pad(y,z,b[1]-4.6,b[1]+2.6,c[2]-2.9,b[2]+1.75,1.3,1.,1.0);q[...,0]+=(b[0]-q[...,0])*w
            w=sm((1.95-np.hypot(y-c[1],z-c[2]))/.8);q[...,0]+=(c[0]-q[...,0])*w
        s.N=s.normals();s.tree=cKDTree(s.G.reshape(-1,3))
    def normals(s):
        n=np.cross(np.gradient(s.G,axis=0),np.gradient(s.G,axis=1));n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9)
        return -n if n[len(n)//2,s.seg['shelf'].start+20,2]<0 else n
    # ---- shape
    def wall(s,y):return float(np.interp(y,_y,WALL[s.sg]))
    def edge(s,y):return s.wall(y),float(np.mean([ledge(s.sg,y+d)[1] for d in(-.6,-.3,0,.3,.6)]))
    def foot(s,y):
        """|x| of the inboard side of the dome over the tyre"""
        if s.L and y<TY:return float(np.interp(y,EASED[0],EASED[2]))
        if y<TY:return XT-T_                              # passenger's side: seats up to |x| 58.8
        a,_=J('body.brake_pipe_front_left_fittings.1') if s.L else J('body.brake_pipe_front_right_fittings',-1);b=(a[0]+2.05) if s.L else a[0]+size('body.brake_pipe_front_right_fittings')[0]/2+.8      # behind the tower: up to the holders of the brake pipes
        return XT-T_-(XT-T_-b)*float(sm((y-28.4)/3.4))
    def lean(s,y):
        """how far the dome's side slopes inboard: more towards front and rear, where the tyre comes in when it steers"""
        if s.L and y<TY:return s.foot(y)-float(np.interp(y,EASED[0],EASED[1]))
        return .03+(0 if s.L else 3.0*float(sm((-2.7-y)/2.6)))+2.6*float(sm((y-38.0)/3.2))
    def Z(s,x,y):
        """height of the shelf"""
        x=np.asarray(x,float);z=np.full(x.shape,float(SHELF))
        if s.L:z=z-(SHELF-TONGUE)*(1-sm((y-BOXF[1]-.8)/2.7))*sm((x-RF-.9)/.95)
        else:
            z=z-2.3*sm((-3.7-y)/7.5)*sm((s.wall(y)+.5-x)/6)*sm((x-47)/3)
            f=sm((x-51.5)/6)*sm((-5.2-y)/2.4);ph=y+.22*(x-56);z=z+f*(1.15*np.cos((ph+5.6)*2*math.pi/7.6)-.35)
        return z
    def press(s,G):
        """beads and pressings, along the normal, + towards the bay"""
        o=np.zeros(G.shape[:2]);x,y,z=G[...,0],G[...,1],G[...,2];i=s.seg['shelf'];X,Y=x[:,i],y[:,i];f=o[:,i];d=np.hypot(X-TX,Y-TY);free=sm((d-RR-.2)/.8)
        lo=1-sm((X-np.array([s.foot(v)-s.lean(v) for v in s.y])[:,None]+1.5)/.9)                                # 1 on the flat shelf, 0 at the dome
        if s.L:
            f+=pad(X,Y,51.0,56.4,-11.0,-6.6,1.3,-.34)*lo+pill(X,Y,(48.7,-9.6),(48.7,-4.6),.36,.3,.4)
            f+=(pad(X,Y,49.2,57.0,40.4,45.4,1.4,.36)-pad(X,Y,51.0,55.2,41.8,44.0,.9,.3))*lo+pill(X,Y,(48.0,35),(48.0,50.4),.45,.4)
            for u in(50.6,53.8,57.0):f+=pill(X,Y,(u,47.6),(u,50.6),.5,.42)
            f+=pill(X,Y,(59.6,46.4),(59.6,50.6),.5,.42)
        else:
            f+=pill(X,Y,(48.0,-12),(48.0,8.5),.45,.3)+pill(X,Y,(48.0,34.5),(48.0,50.4),.45,.4)
            f+=(pad(X,Y,50.2,55.0,-12.6,-5.6,1.3,-.34)+pad(X,Y,49.8,54.2,1.0,4.6,1.1,-.32)+pill(X,Y,(50.6,9.0),(53.0,9.2),.5,-.3,.6))*lo
            f+=(pill(X,Y,(61.5,45.4),(61.5,50.4),.55,.42)+pill(X,Y,(58.0,42.4),(58.0,50.4),.55,.42)+pill(X,Y,(50.4,44.4),(55.0,44.4),.5,.4)+pill(X,Y,(50.4,48.4),(55.0,48.4),.5,.4))*lo
        for a,b,u,v in s.seats:                           # joints of other parts: flat
            q=np.hypot(np.maximum(np.abs(X-a)-u,0),np.maximum(np.abs(Y-b)-v,0));f=f*sm((q-.12)/.6)
        o[:,i]=f*free
        i=s.seg['apron'];o[:,i]+=pill(y[:,i],z[:,i],(39.5,-30.6),(50.2,-30.6),.7,.4,1.0)+pill(y[:,i],z[:,i],(43.2,-37.6),(50.2,-37.6),.7,.4,1.0)   # long swages of the apron
        i=s.seg['wall'];Y,Q=y[:,i],z[:,i];f=o[:,i];zl=np.array([s.edge(v)[1] for v in s.y])[:,None]
        for yy,w in(((-10.4,1.5),(-5.2,1.3),(.4,1.4),(5.0,1.3),(35.6,1.5),(40.8,1.5),(47.6,1.9)) if s.L else ((-10.2,1.5),(-5.0,1.4),(.6,1.5),(6.0,1.6),(20.2,1.7),(26.0,1.7),(47.6,2.0))):
            k=np.abs(s.y-yy)<w+.4;z0=Q[k,0].max()+.9;z1=zl[k].min()-2.7
            if z1-z0>2*w+.6:f+=pill(Y,Q,(yy,z0+w),(yy,z1-w),w,-.36 if not s.L and -8<yy<8 else .42,.7)      # pressed outward beside the coolant reservoir
        if s.L:f+=pill(Y,Q,(22.5,-10.9),(31.4,-10.9),.7,.4,.7)
        else:f+=pill(Y,Q,(10.6,-9.6),(15.4,-9.6),.8,.42,.7)+pill(Y,Q,(40.2,-10.6),(42.9,-10.6),.8,.4,.7)
        i=s.seg['ledge'];X,Y=x[:,i]-np.array([s.wall(v) for v in s.y])[:,None],y[:,i];f=o[:,i]
        for b in s.slot_y():f+=pad(X,Y,1.5,3.9,b-2.0,b+2.0,1.0,-.24,.8)
        return o
    def slot_y(s):return(-9.6,-2.2,17.4,24.4,45.0) if s.L else(-9.6,-2.2,3.6,18.0,25.0,31.4,45.2)
    def dart_y(s):return(-11.8,-5.8,1.4,14.0,21.0,28.0,41.8,48.6) if s.L else(-11.8,-5.8,.8,7.0,14.4,21.6,28.2,34.6,41.6,48.6)      # small three-cornered pressings that stiffen the bend of wall and ledge
    def section(s,y):
        """points of the bay face at y, from the lower edge on the rail to the rolled edge of the ledge"""
        zr=rail(y)[2];xw,zl=s.edge(y);r=.5;xa=RF+r;H=max(float(arch(y))-SHELF,0);h0=.6;H=math.sqrt(H*H+h0*h0)-h0*math.exp(-H)
        ap=[A(RF,v) for v in np.linspace(zr-6.3,SHELF-r,34)];cr=list(bez(ap[-1],A(RF,SHELF),A(xa,SHELF),7)[1:])       # flange on the outer face of the rail, bend at its top edge
        xt=s.foot(y);xf=xt-s.lean(y);k=float(sm(H/1.5));xf=xf*k+(xw-3.6)*(1-k);xt=xt*k+(xw-2.4)*(1-k)
        z0=float(s.Z(A(xf),y)[0]);zt=max(SHELF+H,z0) if H>.02 else z0;zt=max(zt,float(arch(y)) if arch(y)>SHELF else zt)
        tw1=bump(y,-2.7,12.9,1.6,4) if not s.L else 0;P1,P2,P3,P4=A(xf,z0),A(xt,zt),A(xw,zt),A(xw,zl);tw=bump(y,TY-9,TY+9,5) if s.L else bump(y,-2.7,TY+9,1.8,6)
        c1=corner(A(xa,z0),P1,P2,min(2.4*(1-tw)+(.4-.2*tw1)*tw,xf-xa-1.4),9);sp=min(49.4,c1[0][0]-.5);c2=corner(P1,P2,P3,1.5,9);c3=corner(P2,P3,P4,1.1 if H>1 else 1.8,8)
        xs=np.r_[np.linspace(xa,sp,14)[1:],np.linspace(sp,c1[0][0],58)[1:]];sh=np.c_[xs,s.Z(xs,y)];sh[-6:,1]+=(c1[0][1]-sh[-1,1])*np.linspace(0,1,6)
        L=lambda a,b,n:np.array([a+(b-a)*t for t in np.linspace(0,1,n)[1:]]);do=np.vstack([c1[1:],L(c1[-1],c2[0],10),c2[1:],L(c2[-1],c3[0],5),c3[1:]])
        pl=np.vstack([c1[:1],do]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pl,axis=0),axis=1))];u=.85*l+.15*np.linspace(0,l[-1],len(l));do=np.c_[np.interp(u,l,pl[:,0]),np.interp(u,l,pl[:,1])][1:]      # no two points in one place
        xe=min(xw+LEDGE_W,LEDGE_END);e=1 if s.L else -1
        xl=xw-max(float(sm((3.4-abs(y-J(i,e)[0][1]))/1.7))*max(xw-abs(J(i,e)[0][0])+c,0) for i,c in((('body.fresh_air_duct_bolt',1.55),) if s.L else(('front_fender.top.2.passenger',1.45),('front_fender.top.3.passenger',1.45))))      # the ledge comes in under these bolts
        q=min(.55+1.25*max(math.exp(-((y-b)/.62)**4) for b in s.dart_y()),xe-xl-.9);wa=np.c_[np.full(46,xw),np.linspace(c3[-1][1],zl-2.6,46)][1:];zz=np.linspace(zl-2.6,zl-q,7)[1:];wa=np.vstack([wa,np.c_[xw+(xl-xw)*sm(np.linspace(0,1,7)[1:]),zz]])
        m=(A(xl,zl)*(.55/q)+A(xl+q/2,zl-q/2)*(1-.55/q));tp=bez(wa[-1],m,A(xl+q,zl),7)[1:]
        le=np.c_[np.linspace(xl+q,xe-.5,20),np.full(20,zl)][1:];ro=bez(le[-1],A(xe,zl),A(xe,zl-.5),5)[1:];ro=np.vstack([ro,[xe,zl-.9],[xe,zl-1.25]])
        parts=[('apron',ap),('corner',cr),('shelf',sh),('dome',do),('wall',wa),('top',tp),('ledge',le),('roll',ro)]
        if not hasattr(s,'seg'):
            s.seg={};n=0
            for k,v in parts:s.seg[k]=slice(n,n+len(v));n+=len(v)
        P=np.vstack([np.array(v) for _,v in parts]);return np.c_[P[:,0],np.full(len(P),y),P[:,1]]
    def near(s,*p):
        """nearest point of the bay face and its normal"""
        i=s.tree.query(p)[1];return s.G.reshape(-1,3)[i],s.N.reshape(-1,3)[i]
    def top(s,x,y):
        """height of the shelf straight below (x, y)"""
        g=s.G[int(np.abs(s.y-y).argmin()),s.seg['shelf']];return float(np.interp(x,g[:,0],g[:,2]))
    def on(s,x,y):return A(x,y,s.top(x,y))
    # ---- solids
    def shell(s):
        g=s.G;return [paint(slab(*fewer(g,g-s.N*T_*.5,TOL)),'body'),paint(slab(*fewer(g-s.N*T_*.3,g-s.N*T_,TOL*2.5)),'bodydk')]
def slab(a,b):
    """closed solid between two equal grids"""
    n,k,_=a.shape;v=np.vstack([a.reshape(-1,3),b.reshape(-1,3)]);o=n*k;v=v+RNG.uniform(-JIT,JIT,v.shape);I=np.arange(o).reshape(n,k);p,q,r,t=(I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel())
    f=[np.c_[p,r,q],np.c_[p,t,r],np.c_[o+p,o+q,o+r],np.c_[o+p,o+r,o+t]];rim=np.r_[I[0],I[1:,-1],I[-1,-2::-1],I[-2:0:-1,0]];x=np.roll(rim,-1);f+=[np.c_[rim,x,o+x],np.c_[rim,o+x,o+rim]];f=np.vstack(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
def grid(P,t):
    """sheet from a grid of points, t along the normal, all one material"""
    P=np.array(P,float);n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9);return slab(P,P+n*t)
def spot(p,n,r=.3):p=A(*p);n=A(*n);return rod(p-n*.08,p+n*.045,r,7,r*.72)
def lip(p,n,r,h=.45,w=.2,k=20):
    """turned edge of a pressed hole, on the far side of the sheet"""
    p=A(*p);n=A(*n);return rod(p-n*(h+T_),p-n*.12,r+w,k)
def oval(p,n,up,a,b,h=1.2,k=16):
    """cutter for a long hole: half length a along up, half width b"""
    return prism(csg.disc_outline([(a-b,0,b),(b-a,0,b)],k),2*h,A(*p)-A(*n)*h,n,up)
def step():
    """the raised step on the frame rail: hollow pressing, seats of the oil reservoir and the air box inboard, of the air box on top, of the duct bracket outboard. One loft of rounded rings"""
    pr,nr=J('body.power_steering_reservoir');pa,na=J('body.air_box');pd,nd=J('body.duct_bracket');pt,_=J('body.air_box.front');zt=pt[2];y0,y1=STEP_Y
    m=4;ang=np.linspace(0,math.pi/2,m)
    def ring(z,g,gy,go):
        """outline at height z, grown by g inboard, gy at the ends, go outboard"""
        w=lambda y:float(np.clip((y+5.2)/11.4,0,1));xi=lambda y:(pr[0]-(z-pr[2])*nr[2]/nr[0])*(1-w(y))+(pa[0]-(z-pa[2])*na[2]/na[0])*w(y)-g
        xo=pd[0]-(z-pd[2])*nd[2]/nd[0]+go;a,b=y0-gy,y1+gy;r=max(.7+min(g,gy),.12);Q=[]
        for c,d,k in((-1,1,1),(1,1,0),(1,-1,3),(-1,-1,2)):
            yc=(b if d>0 else a)-d*r;xc=(xo-r) if c>0 else xi(yc)+r
            for t in ang:
                f=t if k in(0,2) else math.pi/2-t
                Q.append((xc+c*r*math.sin(f) if 1 else 0,yc+d*r*math.cos(f),z))
        Q=[Q[i] for i in(*range(m-1,-1,-1),*range(m-1,-1,-1),*())] if 0 else Q
        # stations along the two long sides
        q=np.array(Q);c=[q[k*m:(k+1)*m] for k in range(4)]
        def order(p,first):return p if np.linalg.norm(p[0]-first)<np.linalg.norm(p[-1]-first) else p[::-1]
        out=[c[0]];last=c[0][0] if c[0][0][1]>c[0][-1][1] else c[0][-1]
        ys=[c[1][:,1].min()-.0] ;c0=c[0][c[0][:,1].argsort()];c1=c[1][c[1][:,1].argsort()[::-1]];c2=c[2][c[2][:,1].argsort()[::-1]];c3=c[3][c[3][:,1].argsort()]
        so=np.linspace(c1[-1][1],c2[0][1],9)[1:-1];si=np.linspace(c3[-1][1],c0[0][1],17)[1:-1]
        return np.vstack([c0,c1,[(xo,v,z) for v in so],c2,c3,[(xi(v),v,z) for v in si]])
    e=.45;zb=SHELF;R=[ring(zb,1.3,1.1,.0),ring(zb+.16,1.3,1.1,.0),ring(zb+.22,1.24,1.04,.0),ring(zb+.22,.62,.62,.0)]
    for t in np.linspace(.18,1,5)*math.pi/2:k=.62*(1-math.sin(t));R.append(ring(zb+.22+.62*(1-math.cos(t)),k,k,0))
    R+=[ring(z,0,0,0) for z in np.linspace(zb+1.0,zt-e,5)[0:]]
    for t in np.linspace(0,1,5)[1:]*math.pi/2:k=-e*(1-math.cos(t));R.append(ring(zt-e+e*math.sin(t),k,k,k))
    g=loft(R);low=[]
    # outboard its side runs on down to the lower floor in front, and into the shelf behind
    xo=lambda z:pd[0]-(z-pd[2])*nd[2]/nd[0];b=BOXF[1]
    low.append(prism([(RF+.55,SHELF-.12),(xo(SHELF)-.02,SHELF-.12),(xo(SHELF)-.02,SHELF+1),(RF+.55,SHELF+1)],STEP_Y[1]-b-4.3,(0,b+3.5,0),(0,1,0),(1,0,0)).transform(np.eye(3,4)) if 0 else M.cube((xo(SHELF)-.03-RF-.55,STEP_Y[1]-.8-(b-1),1.1)).translate((RF+.55,b-1,SHELF-.12)))
    low.append(M.batch_hull([M.cube((.01,b+(3.2 if z>SHELF-1 else .9)-y0-.75,.01)).translate((x,y0+.75,z)) for x,z in((RF+.55,SHELF+.8),(xo(SHELF+.8)-.03,SHELF+.8),(RF+.55,SHELF-.12),(RF+1.2,TONGUE-.1),(xo(TONGUE)-.03,TONGUE-.1))]))
    return union([g,*low])
def build(sg):
    s=Side(sg);print([len(lines(s.G,t,a)) for t in(TOL,TOL*2.5) for a in(0,1)]);B=[];C=[];D=[];E=[];CORE=[];PL=[];KEEP=[];SURF=[];SC=[];ed=lambda g:E.append(g)
    shell=s.shell();dk=lambda g:D.append(g);bd=lambda g:B.append(g);S=SIDE[sg]
    xw=s.wall;zl=lambda y:s.edge(y)[1];bf=BOXF[sg]
    box=lambda y:y<-3 or y>40                             # over the closed box in front of and behind the wheel
    def hole(x,y,r,turned=True,z=None,k=16):
        p,n=s.near(x,y,s.top(x,y) if z is None else z);C.append(rod(p-n*1.2,p+n*.6,r,k))
        if turned and not box(y):dk(lip(p,n,r,.3,.16,k))
    def slot(x,y,up,a,b):q,n=s.near(x,y,s.top(x,y));C.append(oval(q,n,up,a,b))
    def thread(j,deep,weld=True,to=None):
        """threaded hole of a joint, square to its face, with a weld nut behind the sheet"""
        p,n=J(j,sg);r=max(np.atleast_1d(size(j)))/2;(C if to is None else to).append(rod(p-n*deep,p+n*.6,r+.02,20));KEEP.append((p*A(sg,1,1),n*A(sg,1,1),r+.05,deep+.1))
        if weld:dk(rod(p-n*(T_+.2+r*1.7),p-n*(T_-.06),r+.42,6))
        return p,n
    def fits(j):
        """a seat on the shelf can only be offered inboard of the tyre"""
        p,_=J(j,sg);lim=s.foot(p[1])+.05 if arch(p[1])>SHELF else xw(p[1])-1;ok=p[0]+(np.atleast_1d(size(j))[0]/2)*.5<lim
        if not ok:print('NOT OFFERED',j,p.round(2),'tyre: |x| at most',round(lim,2))
        return ok
    # ---- wheel house: arch panel in front of and behind the opening of the strut
    zs=SHELF-T_-.1
    def prof(front):
        j=(-9.2 if s.L else -7.8) if front else 43.2;R=WRF[sg] if front else WR;arch=lambda y:WZ+np.sqrt(np.maximum(R*R-(y-WY)**2,0));sl=-(j-WY)/math.sqrt(R*R-(j-WY)**2);c=A(j-(arch(j)-zs)/sl,zs);q=bez(A(c[0]+((.9 if s.L else 1.5) if front else -.9),zs),c,A(j,arch(j)),12)
        if front:                                         # left: along the circle and up to the charge air pipe; right: straight on to the corner panel
            t=np.linspace(j,bf-.12 if s.L else -8.6,8)[1:];q=np.vstack([q,np.c_[t,arch(t)]])
            if not s.L:y=-8.6;sl=-(y-WY)/math.sqrt(R*R-(y-WY)**2);t=np.linspace(y,YF,6)[1:];q=np.vstack([q,np.c_[t,arch(y)+(t-y)*sl]])
            return q
        y=46.0;t=np.linspace(j,y,7)[1:];e=A(y,arch(y));sl=-(y-WY)/math.sqrt(WR**2-(y-WY)**2);z1=WALL_LOW+.75;c=A(y+(z1-e[1])/sl,z1)
        return np.vstack([q,np.c_[t,arch(t)],bez(e,c,c+A(1.9,-.03),9)[1:],[[50.4,z1-.06],[YR,z1-.1]]])
    zar={}
    for front in(1,0):
        q=prof(front);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.unique(np.r_[np.linspace(0,L[-1],40),L]);q=np.c_[np.interp(u,L,q[:,0]),np.interp(u,L,q[:,1])];zar[front]=q
        P=[]
        for y,z in q:a=RF+.07;b=xw(y)+1.5;t=np.linspace(a,b,34);P.append(np.c_[t,np.full(34,y),np.full(34,z)])
        P=np.array(P);n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));n/=np.linalg.norm(n,axis=2,keepdims=True)
        if n[8,8,2]<0:n=-n
        Lg=np.repeat(u[:,None],34,1);X=P[...,0];h=np.zeros(X.shape);m=xw(YF if front else 45)
        for l in((7.4,11.2) if front else(7.6,)):
            if l<L[-1]-1.6:h+=pill(X,Lg,(49.8,l),(m-3.0,l),.8,.45,.7)
        P=P+n*h[...,None];fn=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));fn/=np.linalg.norm(fn,axis=2,keepdims=True);fn=fn if fn[8,8,2]>0 else -fn;SURF.append((P-n*T_,-fn));dk(slab(*fewer(P,P-n*T_,.015)))
        # rolled outer edge, and front edge
        e=P[:,-1]-n[:,-1]*.12;dk(pipe(np.vstack([e[1:-1:2],e[-1:]]),.24,6,raw=True))
        if front:e=P[-1]-n[-1]*.12;dk(pipe(e[1::4],.24,6,raw=True))
        # side of the box between the wall under the wing and the arch panel
        k=q[:,0].argsort();yy=np.linspace(YF+.1,q[:,0].max()-.1,24) if front else np.linspace(q[:,0].min()+.1,YR-.05,26);R=[]
        for y in yy:
            z1=float(np.interp(y,q[k,0],q[k,1]));z0=float(s.G[int(np.abs(s.y-y).argmin()),s.seg['wall'].start][2])+.9;t=np.linspace(z0,z1-.12,14);R.append(np.c_[np.full(14,xw(y)+.03),np.full(14,y),t])
        R=np.array(R);h=pad(R[...,1],R[...,2],*((-12.6,-9.2,-29.6,-26.6) if front else(46.4,50.4,-31.6,-26.4)),1.1,.4,.7);R[...,0]+=h
        dk(slab(*fewer(R,R+A(T_,0,0),.05)))
    # panel that closes the box in front (left: behind the charge air pipe)
    y=bf if s.L else YF+.06;za=float(np.interp(-y,-zar[1][:,0],zar[1][:,1]));P=[]
    for t in np.linspace(0,1,24):
        r=[]
        for v in np.linspace(0,1,18):
            x=RF+.07+(xw(y)+.05-RF)*t;g=s.G[int(np.abs(s.y-y).argmin()),s.seg['corner'].stop-1:s.seg['dome'].stop];zt=min(float(np.interp(x+e,np.maximum.accumulate(g[:,0]),g[:,2])) for e in(-.3,-.15,0,.15,.3))-.07;r.append((x,y,za-.12+(zt-za+.12)*v))
        P.append(r)
    P=np.array(P)
    for a,b in((48.6,53.0),(55.0,59.6)):P[...,1]+=pad(P[...,0],P[...,2],a,b,za+1.2,(-29.0 if s.L else -29.4),1.0,.4,.6)
    dk(slab(*fewer(P,P+A(0,T_,0),.05)))
    # the lower flange is deeper where the box of the wheel house lies against the rail
    q=zar[1];k=q[:,0].argsort();yy=np.linspace(YF,-4.,18);lo=[max(float(np.interp(y,q[k,0],q[k,1])),rail(y)[3]+.5) for y in yy];hi=[rail(y)[2]-6.1 for y in yy]
    bot=[(y,min(a-.12,b-.1)) for y,a,b in zip(yy,lo,hi)];side=lambda pts:csg.cs(pts).extrude(T_).transform(np.array([[0,0,1,RF+.02],[1,0,0,0],[0,1,0,0]],float))
    dk(side(bot+[(y,b) for y,b in zip(yy[::-1],hi[::-1])]))
    # behind: tongue between frame rail and toe board
    ty=lambda z:FIRE_F+(WALL_LOW-z)/1.6557-.05;ye=RAIL_ON_BOARD-.03;dk(side([(YR-.3,WALL_LOW-.05),(ty(WALL_LOW-.05),WALL_LOW-.05),(ye,toe(ye+.05)),(ye,rail(ye)[2]-2.6),(ye-.8,rail(ye)[2]-3.4),(YR-.3,rail(YR)[2]-6.2)]))
    for v in(.2,.5,.8):z=WALL_LOW-1.5+v*-12;dk(spot((RF+.02+T_,ty(z)-1.0,z),(1,0,0)))
    # the closed box itself: filled, so that no face lies where nobody can see it
    i=slice(s.seg['corner'].stop+1,s.seg['wall'].start+1)
    for q,y0,y1 in((zar[1],bf+.12,zar[1][:,0].max()-.6),(zar[0],zar[0][:,0].min()+.6,YR-.1)):
        k=q[:,0].argsort();yy=np.linspace(y0,y1,int((y1-y0)/.5));U=[];W=[]
        for y in yy:
            j=min(max(int(np.searchsorted(s.y,y)),1),len(s.y)-1);t=(y-s.y[j-1])/(s.y[j]-s.y[j-1]);g=lambda m:m[j-1,i]*(1-t)+m[j,i]*t;top=g(s.G)-g(s.N)*.15
            zb=float(np.interp(y,q[k,0],q[k,1]))-.1;a=RF+.95;v=np.clip((top[:,0]-top[0,0])/(top[-1,0]-top[0,0]),0,1);W.append(np.c_[a+(xw(y)+.12-a)*v,np.full(len(v),y),np.full(len(v),zb)]);top[:,1]=y;U.append(top)
        U=np.array(U);W=np.array(W);W[...,2]=np.minimum(W[...,2],U[...,2]-.02);CORE.append(slab(*fewer(U,W,.05)))
    # edge of the arch outside the wall: carries on between the two panels
    t=np.radians(np.linspace(35.0,145.0,64));Ra=lambda a:WR+(WRF[sg]-WR)*float(sm((math.radians(58)-a)/math.radians(19)));P=np.array([[(xw(WY-Ra(a)*math.cos(a))+b,WY-Ra(a)*math.cos(a),WZ+Ra(a)*math.sin(a)) for b in(-1.0,-.5,.1,.6,1.05,1.5)] for a in t]);R=np.array([[(0,-math.cos(a),math.sin(a))]*6 for a in t])
    D.append(slab(P-R*.02,P-R*T_));D.append(pipe(P[:,-1]-R[:,-1]*.12,.24,6,raw=True))
    # room for the tyre
    room=rod((XT,WY,WZ),(90,WY,WZ),CLR,128);bay=slab(s.G-s.N*.03,s.G+s.N*.8);D[:]=[g-room-bay for g in D];CORE[:]=[g-room-bay for g in CORE]      # nothing of it shows through the pressed sheet
    # ---- front flange for the corner panel of the radiator support, rear flange on the firewall
    p,_=J('radiator_support.inner_fender_'+S,sg);w,h=size('radiator_support.inner_fender_'+S);x,z=xw(YF),zl(YF);a,b=p[0]-w/2-.25,max(p[0]+w/2+.2,x+.2);zb=s.top(x-1.5,YF)
    o=csg.cs([(b,z-.15),(x-.4,z-.15),(a+1.0,z-1.0),(a,z-1.8),(a,p[2]-h/2-.5),(x-1.2,p[2]-h/2-.7),(x-1.15,p[2]-h/2-2.2),(x-1.1,zb-.1),(x+.2,zb-.1),(x+.2,p[2]-h/2-1.6),(b,p[2]-h/2-.9)]).offset(-.4,m3.JoinType.Round,2,16).offset(.4,m3.JoinType.Round,2,16)
    bd(plate(o.to_polygons()[0],YF,YF+T_))
    for k in(-1,0,1):bd(spot((p[0]+1.35*k,YF+T_,p[2]+(.3 if k else -.3)),(0,1,0)))
    x,z=xw(YR),zl(YR);q=s.G[-1,s.seg['corner'].start:s.seg['dome'].stop];q=q[(q[:,0]>RF+.35)&(q[:,0]<x-.8)][::2];zb=WALL_LOW+.5
    o=csg.cs([(x-1.35,z-.6),(x+.15,z-.2),(x+.15,SHELF-.1),(x-1.35,SHELF-.1)])
    if s.L:                                               # scalloped round the flange corner of the clutch master cylinder
        j=at('body.pedal_bracket_studs.1');o=o-csg.cs(csg.disc_outline([(j.x-.2,j.z,1.45),(j.x-.6,j.z-1.2,1.45)],48));o=o.offset(-.25,m3.JoinType.Round,2,20).offset(.25,m3.JoinType.Round,2,20)
    for e in o.to_polygons():bd(plate(e,YR-T_,YR))
    dk(plate([(a[0],a[2]-.14) for a in q]+[(x+.1,SHELF-.1),(x+.1,zb),(RF+.02,zb),(RF+.02,SHELF-1.6)],YR-T_,YR))
    for v in np.linspace(z-3.2,SHELF+2.4,6):bd(spot((x-.7,YR-T_,v),(0,-1,0)))
    # sealer along the firewall
    e=[(a[0],YR-T_-.03,a[2]+.03) for a in s.G[-1,s.seg['shelf'].start:s.seg['wall'].stop-3]];e=[q for q,l in zip(e[:-1],e[1:]) if math.dist(q,l)>.12][::3];bd(pipe(e,.17,8,raw=True))
    # ---- opening for the strut and room for its spring, holes
    o=m3.CrossSection.circle(RO,64).translate((TX,TY))-m3.CrossSection.square((10,40)).translate((OPEN_X-10,TY-20))
    a,b=A(*SPRING['low']),A(*SPRING['top']);q=a+(b-a)*(SHELF-a[2])/(b[2]-a[2]);w=math.sqrt(max(SPRING['r']**2-(q[0]-RF)**2,0))+.35
    o=o+m3.CrossSection.circle(SPRING['r']+.1,48).translate((q[0],q[1]))+m3.CrossSection.square((3,2*w)).translate((RF-1,q[1]-w))       # the spring reaches through the panel's edge into the rail
    C.append(o.offset(1.0,m3.JoinType.Round,2,40).offset(-1.8,m3.JoinType.Round,2,40).offset(.8,m3.JoinType.Round,2,40).extrude(9.5).translate((0,0,SPRING['above']-1.5)))
    if s.L:
        hx,hy=HOLE[0],HOLE[1];C.append(rod((hx,hy,TONGUE-2),(hx,hy,TONGUE+2),HOLE_R,40));dk(lip((hx,hy,TONGUE),(0,0,1),HOLE_R,.4,.22,40))
        # front edge: tongue round the charge air hole
        xo=hx+HOLE_R+1.9;far=M.cube((60,20,80)).translate((30,YF-20,-60));o=csg.cs([(RF-.6,YF+1),(RF-.6,LF+.02),(xo-1.8,LF+.02),(xo,LF+1.9),(xo,YF+1)]);o=(o+csg.cs([(RF-.6,YF),(80,YF),(80,YF+3),(RF-.6,YF+3)])).offset(.8,m3.JoinType.Round,2,40).offset(-1.6,m3.JoinType.Round,2,40).offset(.8,m3.JoinType.Round,2,40)
        C.append(far-o.extrude(16).translate((0,0,-36)))
        pts=[(48.2,LF+.12),(50,LF+.12),(xo-2.3,LF+.12),(xo-1.6,LF+.35),(xo-.5,LF+1.55),(xo-.12,LF+2.3),(xo-.12,-17.5),(xo-.12,YF-1.2),(xo+.15,YF-.4),(xo+.8,YF+.05),(xo+2,YF+.12),(xw(YF)-.6,YF+.12)];bd(pipe([(a,b,s.top(a,max(b,LF+.4))-.13) for a,b in pts],.2,8,raw=True))
        bd(M.batch_hull([rod((a,YF+.1,b),(a,YF+.35,b),.05,6) for a,b in((48.0,TONGUE-.12),(48.0,SHELF-.5),(47.2,SHELF-.2))])) if 0 else None
        # the step on the rail with the seats of oil reservoir, air box and duct bracket
        st=step()
        for k in(1,2):thread(f'body.power_steering_reservoir_bolts.{k}',1.3,False,SC)
        thread('body.air_box_bolt',1.9,False,SC);thread('body.air_box_nut',1.9,False,SC)
        for k in(1,2):thread(f'duct_bracket.bolts.{k}',1.15,False,SC)
        W=[]
        for yy in np.arange(STEP_Y[0]+1.6,STEP_Y[1]-.5,4.3):W.append(spot((STEP-1.35,yy,SHELF+.22),(0,0,1),.24))
        ed(paint(cut(union([st,*W]),SC),'body'))
        # seat and threads of the xenon bracket in the wall, small bracket for its inner bolt
        for k in(1,2):thread(f'body.xenon_bracket_bolts.{k}',1.3)
        p,_=J('body.xenon_bracket_bolts.3');sz=size('body.xenon_bracket.1')[1]/2;w=xw(p[1])+.05;zlo=J('body.xenon_bracket.1')[0][2]-sz-.35;hw=1.75
        l=csg.cs([(p[0]-1.2,p[2]-T_),(p[0]+1.1,p[2]-T_),(w-T_,zlo-.5),(w-T_,zlo-3.0),(w,zlo-3.0),(w,zlo-.35),(p[0]+1.15,p[2]),(p[0]-1.2,p[2])]).offset(.2,m3.JoinType.Round,2,20).offset(-.2,m3.JoinType.Round,2,20)
        o=m3.CrossSection.batch_hull([m3.CrossSection.circle(1.15,32).translate((p[0],p[1])),m3.CrossSection.square((.4,2*hw)).translate((w-.4,p[1]-hw-.6))]);bd(plate(l.to_polygons()[0],p[1]-3,p[1]+3)^o.extrude(20).translate((0,0,-20)))
        for q in(p[1]-hw-.35,p[1]+hw-1.1):bd(M.batch_hull([rod((a,q,b),(a,q+.24,b),.05,6) for a,b in((p[0]+1.3,p[2]-.35),(w-.1,zlo-.6),(w-.1,zlo-2.7))]));
        thread('body.xenon_bracket_bolts.3',1.3)
        for v in(-1.5,.3):bd(spot((w-T_,p[1]+v,zlo-2.2),(-1,0,0),.26))
        for x,y in((57.6,48.6),(50.8,38.6)):hole(x,y,.42)
        hole(53.1,42.9,.9,k=24);hole(49.6,-9.2,.35);hole(59.6,-9.4,.4)
        slot(53.7,-8.8,(1,0,0),1.0,.42)
        # grommet of the front harness in the outer wall, above the tyre
        p=A(61.3,8.6,-12.59);assert p[2]>arch(p[1])+2.6;p=A(xw(p[1]),p[1],p[2]);C.append(oval(p,(1,0,0),(0,0,1),1.76,1.0,2,28));PL.append(prism(csg.disc_outline([(.76,0,1.12),(-.76,0,1.12)],28),.3,p+A(.12,0,0),(1,0,0),(0,0,1)))
        thread('body.fresh_air_duct_bolt',1.5)
        # sleeve of the hood release cable in the ledge
        p,_=J('body.hood_release_cable_fittings.1');z=s.near(p[0],p[1],p[2])[0][2];r=size('body.hood_release_cable_fittings.1')/2;C.append(rod((p[0],p[1],z-1),(p[0],p[1],z+.6),r,24));PL.append(rod((p[0],p[1],z-.6),(p[0],p[1],z-T_+.05),r+.2,24)-rod((p[0],p[1],z-1),(p[0],p[1],z),r-.09,24))
        # bracket of the brake pipe joint, standing on the shelf
        p,n=J('body.brake_pipe_front_left_fittings.1');n[2]=0;n/=np.linalg.norm(n);u=np.cross(n,A(0,0,1));zf=s.on(p[0],p[1]-1)[2];h=p[2]+1.45-zf
        o=csg.cs([(-.05,-1.75),(-.05,1.75),(2.2,1.45),(h,1.3),(h,-1.3),(2.2,-1.45)]).offset(-.45,m3.JoinType.Round,2,20).offset(.45,m3.JoinType.Round,2,20).to_polygons()[0]
        q=p-n*T_;q[2]=zf;bd(prism([(a,b) for a,b in o],T_,q,n,(0,0,1)));bd(prism([(-1.75,-.25),(1.75,-.25),(1.75,1.9),(1.2,2.4),(-1.2,2.4),(-1.75,1.9)],T_,A(p[0],p[1],zf-.03),(0,0,1),-u if np.cross(A(0,0,1),-u)@n<0 else u))
        for w,k in((-1.42,1),(1.42,-1)):bd(M.batch_hull([rod(p-n*(a+T_)+u*w+A(0,0,b-p[2]),p-n*(a+T_)+u*(w+.22*k)+A(0,0,b-p[2]),.05,6) for a,b in((0,zf),(1.5,zf),(0,zf+5.2))]))
        q=p-n*(T_+1.4)
        for w in(-.8,.8):bd(spot(A(q[0],q[1],zf+T_-.03)+u*w,(0,0,1)))
    else:
        for x,y,r in((52.4,-3.6,.42),(52.0,2.8,.42),(48.9,46.4,.42),(56.4,46.4,.5)):hole(x,y,r)
        for q,up in(((55.0,-3.5),(1,0,0)),((48.9,-6.5),(0,1,0)),((60.6,-9.),(1,0,0))):slot(*q,up,.85,.42)
        hole(62.2,43.2,1.0,k=24);hole(52.6,-9.2,.9,k=20)
        # plate of the brake pipe joint, hanging from the shelf; behind it the pipe comes up through a slot
        p,n=J('body.brake_pipe_front_right_fittings',sg);w,h=size('body.brake_pipe_front_right_fittings');up=A(0,0,1)-n*n[2];up/=np.linalg.norm(up);t=(SHELF-T_*.45-p[2])/up[2]
        ed(cut(prism(csg.cs([(-h/2-.35,-w/2-.4),(-h/2-.35,w/2+.4),(t,w/2+.75),(t,-w/2-.75)]).offset(-.3,m3.JoinType.Round,2,16).offset(.3,m3.JoinType.Round,2,16).to_polygons()[0],T_,p-n*T_,n,up),[]))
        q,v=J('body.brake_pipe_front_right',sg);ed(rod(q-v*.5,q-v*.05,.3,14));y0=p[1]+.45;y1=q[1]+(SHELF+.8-q[2])*v[1]/v[2]+.4;C.append(prism(csg.disc_outline([(y0+.6,0,.6),(y1-.6,0,.6)],20),2,(q[0],0,SHELF-1),(0,0,1),(0,1,0)))
        for k in(1,2):
            if fits(f'body.valve_bracket_bolts.{k}'):thread(f'body.valve_bracket_bolts.{k}',1.5)
        for k in(1,2):                                    # the reservoir's feet: seat with a hole for the peg
            j=f'body.coolant_reservoir.{k}'
            if fits(j):p,n=J(j,sg);C.append(rod(p-n*1.2,p+n*.6,.4,20))
        thread('body.coolant_reservoir_bolts.1',1.5)
        thread('power.shelf_thread',1.5);thread('body.fuse_box_bracket_bolts.3',1.4);thread('power.wall_clip',1.2,False)      # headlamp relay, third bolt of the fuse box, loom clip
    # ---- brake hose plate and tab for the cable of the ABS sensor, under the shelf
    e='' if s.L else '_r';zu=SHELF-T_+.1
    p,_=J(f'front_brake_hose{e}.body',sg);r=size(f'front_brake_hose{e}.body')/2;w=1.45;x1=p[0]+1.8
    hp=prism(csg.cs([(p[0]-w,p[1]-w),(x1,p[1]-w),(x1,p[1]+w),(p[0]-w,p[1]+w)]).offset(-.6,m3.JoinType.Round,2,20).offset(.6,m3.JoinType.Round,2,20).to_polygons()[0],.22,(0,0,p[2]),(0,0,1),(1,0,0))
    web=prism([(0,-1.2),(0,1.2),(zu-p[2]-.02,1.75),(zu-p[2]-.02,-1.75)],.22,(x1-.24,p[1],p[2]),(1,0,0),(0,0,1));fl=rrect(x1-1.7,x1-.05,p[1]-1.75,p[1]+1.75,zu-.24,zu,.3)
    gs=[M.batch_hull([rod((a,q,b),(a,q+.2,b),.05,6) for a,b in((x1-.3,p[2]+.1),(x1-.3,p[2]+2.6),(x1-2.0,p[2]+.1))]) for q in(p[1]-1.15,p[1]+.95)]
    dk(cut(union([hp,web,fl,*gs]),[rod(p-A(0,0,1),p+A(0,0,.6),r,20)]))
    p,_=J(f'front_abs_sensor{e}.body',sg);r=size(f'front_abs_sensor{e}.body')/2
    dk(cut(union([prism(csg.cs([(-1.1,-1.0),(-1.1,1.0),(zu-p[2]-.02,1.4),(zu-p[2]-.02,-1.4)]).offset(-.35,m3.JoinType.Round,2,16).offset(.35,m3.JoinType.Round,2,16).to_polygons()[0],.2,p-A(.2,0,0),(1,0,0),(0,0,1)),rrect(p[0]-1.4,p[0]-.02,p[1]-1.4,p[1]+1.4,zu-.24,zu,.3)]),[rod(p-A(1,0,0),p+A(1,0,0),r,16)]))
    # ---- wing bolts and holes in the ledge
    for k in(2,3):thread(f'front_fender_bolts.{k}'+('' if s.L else '.passenger'),1.5)
    for k,yy in enumerate(s.slot_y()):
        p,n=s.near(xw(yy)+2.7,yy,zl(yy));C.append(oval(p,(0,0,1),(0,1,0) if k%2 else(1,0,0),.75,.45) if k%3 else rod(p-A(0,0,1),p+A(0,0,1),.5,16))
    # ---- spot welds: lower flange (seen from the wheel house), overlap of the arch panels, ledge
    for yy in np.arange(LF+1.2 if s.L else -12.4,51,3.9):
        if abs(yy-TY)>6:dk(spot((RF+T_,yy,rail(yy)[2]-3.1),(1,0,0)))
    for x in np.arange(49.8,58,2.9):
        for q in(zar[1][0],zar[0][0]):dk(spot((x,q[0]+(-.8 if q[0]<9 else .8),zs-T_),(0,0,-1)))
    for yy in np.arange(-11.8,51.4,4.3):
        if all(math.hypot(xw(yy)+4.1-f[0],yy-f[1])>f[3]+.9 for f in s.flat):bd(spot((xw(yy)+4.1,yy,s.near(xw(yy)+4.1,yy,zl(yy))[0][2]),(0,0,1),.27))
    body=union([shell[0],*[paint(g,'body') for g in B]]);low=union([shell[1],*[paint(g,'bodydk') for g in CORE],*[paint(g,'bodydk') for g in D]])
    g=cut(union([body,low]),C).simplify(.002);g=union([g,*E,*[paint(q,'bore') for q in PL]])
    pc=g.decompose();print('loose',[(np.round(q.bounding_box(),2).tolist()) for q in pc if q.volume()<50][:12]);print(S,'pieces',[round(q.volume(),2) for q in pc][:8]);g=max(pc,key=lambda q:q.volume()) if len(pc)>1 else g
    print(S,g.num_tri())
    if sg<0:g=g.mirror((1,0,0))
    o=thin(make('inner_fender_'+S,g,'body'),TRI,KEEP);SURF.append((s.G,s.N));SURF.append((s.G-s.N*T_,-s.N));smooth(o,SURF,sg);return o
def smooth(o,surf,sg):
    """shading from the true shape of the pressing instead of from the thinned triangles"""
    m=A(sg,1,1);P=np.vstack([p.reshape(-1,3) for p,_ in surf])*m;N=np.vstack([n.reshape(-1,3) for _,n in surf])*m;t=cKDTree(P);me=o.data;k=len(me.loops)
    nl=np.zeros(k*3);me.corner_normals.foreach_get('vector',nl);nl=nl.reshape(-1,3);vi=np.zeros(k,int);me.loops.foreach_get('vertex_index',vi);co=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[vi]
    fn=np.zeros((k,3))
    for p in me.polygons:fn[p.loop_start:p.loop_start+p.loop_total]=p.normal
    d,i=t.query(co,k=12);ok=(np.einsum('ijk,ik->ij',N[i],fn)>.75);w=ok/(d+.03)**2;n=np.einsum('ij,ijk->ik',w,N[i]);l=np.linalg.norm(n,axis=1);q=np.where(ok,d,9).min(1)
    off=np.abs(np.einsum('ij,ij->i',co-P[i[np.arange(k),np.where(ok,d,9).argmin(1)]],n/np.maximum(l,1e-9)[:,None]));use=(q<.45)&(off<.035)&(l>0)
    nl[use]=n[use]/l[use][:,None];me.normals_split_custom_set(nl.tolist());print('true shading on',int(use.sum()),'of',k)
def thin(o,n,keep=(),laps=2):
    """fewer triangles where the sheet is flat, none lost at beads and edges; even triangles in the flat areas, no edge over 2.95"""
    def turn():                                           # better diagonals where the sheet is flat
        e=[e for e in bm.edges if len(e.link_faces)==2 and e.link_faces[0].material_index==e.link_faces[1].material_index and e.calc_face_angle(9)<.03]
        bmesh.ops.beautify_fill(bm,faces=list({f for k in e for f in k.link_faces}),edges=e,method='ANGLE')
    vg=o.vertex_groups.new(name='thin') if keep else None
    for lap in range(laps):
        if vg:                                            # threaded holes stay round
            c=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);w=np.ones(len(c),bool)
            for p,a,r,l in keep:h=(c-p)@a;w&=~((np.linalg.norm(c-p-h[:,None]*a,axis=1)<r)&(h<.1)&(h>-l))
            vg.remove(range(len(c)));vg.add(np.nonzero(w)[0].tolist(),1.,'REPLACE')
        me=o.data;k=len(me.polygons);d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,n/k);d.vertex_group=vg.name if vg else ''
        dg=bpy.context.evaluated_depsgraph_get();new=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=new
        bm=bmesh.new();bm.from_mesh(new);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        for q in range(30):
            if q<6:turn()
            big=sorted((e for e in bm.edges if e.calc_length()>2.95),key=lambda e:-e.calc_length());used=set()
            if not big:break
            for e in big:
                if any(f in used for f in e.link_faces):continue
                fs=list(e.link_faces);op=[next(v for v in f.verts if v not in e.verts) for f in fs]
                if any(max(k.calc_length() for k in f.edges)>e.calc_length()+1e-6 for f in fs):continue
                _,v=bmesh.utils.edge_split(e,e.verts[0],.5)
                for f,w in zip(fs,op):m,_=bmesh.utils.face_split(f,v,w);used|={f,m}
        bm.to_mesh(new);bm.free();print('lap',lap,k,len(new.polygons))
    o.vertex_groups.clear()
    new.polygons.foreach_set('use_smooth',[True]*len(new.polygons));new.set_sharp_from_angle(angle=math.radians(36));return o
def lines(P,tol,ax,mx=2.7):
    """which rows (or columns) of a grid are needed: the rest lies within tol of the straight way between them"""
    P=np.moveaxis(P,ax,0);o=[0];i=0
    while i<len(P)-1:
        j=i+1
        while j+1<len(P):
            a,b=P[i],P[j+1];d=b-a;l=np.linalg.norm(d,axis=1);w=P[i+1:j+1]-a;t=np.clip((w*d).sum(2)/np.maximum(l*l,1e-12),0,1);e=np.linalg.norm(w-t[...,None]*d,axis=2).max()
            if e>tol or l.max()>mx:break
            j+=1
        o.append(j);i=j
    return np.array(o)
def fewer(a,b,tol):
    """two equal grids without the lines nobody needs"""
    r=lines(a,tol,0);c=lines(a,tol,1);return a[r][:,c],b[r][:,c]
def plate(o,y0,y1):
    """flat plate with outline o (x, z) between y0 and y1"""
    return csg.cs([(a,-b) for a,b in o]).extrude(y1-y0).rotate((-90,0,0)).translate((0,y0,0))
def rrect(x0,x1,y0,y1,z0,z1,r):
    o=csg.cs([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]).offset(-r,m3.JoinType.Round,2,20).offset(r,m3.JoinType.Round,2,20);i=o.offset(-.1,m3.JoinType.Round,2,20);return M.batch_hull([o.extrude(z1-z0-.1).translate((0,0,z0)),i.extrude(z1-z0).translate((0,0,z0))])
if __name__=='__main__':save('inner_fenders',[build(1),build(-1)])
