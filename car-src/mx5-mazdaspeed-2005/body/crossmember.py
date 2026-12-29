"""Front crossmember: two-shell pressed beam with towers and rearward arms, its brackets and ears, the front crossbar and the fasteners.
One half is built and mirrored; the brackets, the hose clip and the eyelets are not symmetric. cm, car axes."""
from start import *
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
from skimage.measure import marching_cubes
import math
T=.28                                                     # sheet
# All y here are measured from the part's own datum, not from the car: the front edge of the towers is y 14.4 (DATUM). The outline (body_if.py) says where that edge is in the car; own() turns its numbers into
# datum numbers, car() puts the finished part in its place. So the whole part follows the outline, and what stays with the engine (mount seat) wanders within it.
DATUM=14.4;DY=CM['tower_y'][0]-DATUM
def own(v,k):
    if k in('tower_y','beam_y','studs_y'):return tuple(round(a-DY,4) for a in v)
    if k=='rack_y':return round(v-DY,4)
    if k in('mount','arm','tongue','low','up','tray'):return (v[0],round(v[1]-DY,4) if np.isscalar(v[1]) else tuple(round(a-DY,4) for a in v[1]),v[2])
    return v
CM={k:own(v,k) for k,v in CM.items()}
car=lambda g:g.translate((0,DY,0))
(TX0,TX1),(TY0,TY1),TZ=CM['tower_x'],CM['tower_y'],CM['tower_z'];(BY0,BY1),(BZ0,BZ1)=CM['beam_y'],CM['beam_z'];SX,(SY0,SY1)=CM['studs_x'],CM['studs_y']
MX,MY,MZ=CM['mount'];AX,AY,AZ=CM['arm'];GX,(GY0,GY1),GZ=CM['tongue'];RY,RZ=CM['rack_y'],CM['rack_z'];UX,UY,UZ=CM['tray']
LX,LYS,LZ=CM['low'];UPX,UPY,UPZ=CM['up'];LH=CM['low_sleeve']/2+.05            # arm pivots
TF,TR=TY0+.15,TY1-.15                                     # tower front and rear sheet: the through tube stands .15 proud
# ---------------- outline of the box seen from above (the flange stands .9 outside it)
F0=BY0+.1;R0=BY1-.85
OUT=[(-3,F0),(18,F0),(22,F0+.05),(25.5,F0+.55),(28.6,F0+1.6),(31.6,F0+3.1),(34.6,F0+4.75),(37.2,F0+6.1),(39.4,TF-.4),(41.4,TF),(TX1-1.6,TF),(TX1-.4,TF+.4),(TX1,TF+1.5),(TX1,TR-1.6),(TX1-.4,TR-.4),(TX1-1.6,TR),(41,TR+.1),(38.6,TR+.8),(36.2,TR+2.4),(34.2,TR+5),(33,39.4),(32.5,43),(32.4,47),(32.4,53),(32.4,56.6),(31.7,58.4),(28.6,58.6),(26,57.2),(23,54.8),(21,52),(20.4,48),(19.6,42),(18.2,35),(16.2,27),(14.2,21.3),(11.7,16.7),(9.4,14.2),(7,R0+.1),(5,R0),(-3,R0)]
def smooth_loop(p,n=4):
    o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=[np.array(q,float) for q in p[i-1:i+3]]
        for k in range(n):t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array([p[0]]+o+[p[-2],p[-1]],float)
PL=smooth_loop(OUT)
# ---------------- height maps of the upper and the lower shell
H=.12;X0,Y0=-1.5,0.;NX,NY=int(50/H),int(63/H);gx,gy=np.meshgrid(X0+np.arange(NX)*H,Y0+np.arange(NY)*H,indexing='ij')
def mp(a):return lambda q:map_coordinates(a,[(q[:,0]-X0)/H,(q[:,1]-Y0)/H],order=1,mode='nearest')
pts=np.stack([gx.ravel(),gy.ravel()],1);DP=csg.poly2(pts,PL).reshape(gx.shape)
INN=PL[int(np.argmin(np.hypot(PL[:,0]-26,PL[:,1]-57.2))):]
dl=csg.f_chain(np.c_[INN,np.zeros(len(INN))],0);DI=dl(np.c_[pts,np.zeros(len(pts))]).reshape(gx.shape)   # distance from the inner edge
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def bump(ps,w,e):return ss((w+e-csg.f_chain(np.c_[np.array(ps,float),np.zeros(len(ps))],0)(np.c_[pts,np.zeros(len(pts))]).reshape(gx.shape))/e)
def heights():
    top=np.interp(gy,[0,13,17,33,44,53.6,57,59.2],[BZ1,BZ1,MZ-.06,MZ-.06,AZ-.55,AZ-.55,GZ+.3,GZ-.2])
    inner=np.interp(gy,[0,13,17,40,47,51,60],[BZ1,BZ1,-53.3,-54.6,-55.6,-57.6,-58.8])
    a=np.minimum(top,inner+np.maximum(0,(gx-np.interp(gy,[13,17,40,46,52,60],[17,22.3,24.4,24.8,25.2,25.6]))*2.4))
    a=np.where(gy<15,BZ1,a)
    rise=6.0*ss((gx-22)/11.5)*(1-ss((gy-12.8)/6));a=a+rise                             # the beam climbs towards the tower
    a=np.minimum(a,-58.3+DI*np.interp(gy,[12,15,30,48,56],[3.4,2.6,1.6,1.4,1.1]))           # leaning inner wall
    a-=1.8*bump([(18.8,21),(21.1,27),(23.0,35),(24.2,41),(24.6,45)],.5,1.8)*ss((np.hypot(gx-MX,gy-MY)-4.3)/2.2)   # deep channel along the arm, runs out before the mount seat
    a-=.45*bump([(28.8,30.5),(28.6,40)],.7,.8)
    ridge=np.interp(gy,[14,20,30,36,42.5],[-47.4,-47.6,-48,-50.4,-55.2]);a=np.maximum(a,ridge-np.maximum(0,32.0-gx)*2.6)       # shoulder that runs from the tower down along the arm
    a=np.where(gx>33,np.minimum(a,-47.8-(gx-33)*.2),a)
    w=(1-ss((np.hypot(gx-MX,gy-MY)-4.4)/2.4))*(1-ss((gx-MX+1)/3));b=a+(MZ-.06-a)*w                             # flat round the mount seat, wherever the mount stands
    u=gx-np.interp(gy,[29,36],[0,1.6]);low=np.interp(u,[29.4,30.8,31.9,32.6,33.3,34.4,46.5],[BZ0,-60.15,-59.3,-57.7,-56.2,-55.15,-49.6])       # room for the lower arm and its swing
    low=np.where(gy>50,low+.2*ss((gy-50)/2),low)
    low+=.4*bump([(2.2,10),(9,10),(14,13.6),(18,20)],.55,.6)+.35*bump([(27.6,33),(27.3,44)],1.3,.7)                  # beads of the lower plate
    return gaussian_filter(b,.72/H),gaussian_filter(low,.38/H)
ZT,ZB=heights();zt,zb,dp=mp(ZT),mp(ZB),mp(DP)
grad=lambda a:np.sqrt(1+sum(g*g for g in np.gradient(a,H)));gt,gb=mp(gaussian_filter(grad(ZT),2)),mp(gaussian_filter(grad(ZB),2))
smax=lambda a,b,k:-csg.smin(-a,-b,k)
def recess(poly,soft):
    P=np.array(poly,float);return lambda u:ss(-csg.poly2(u,P)/soft)
front=recess([(24.8,-57.9),(25.2,-55.4),(28.6,-52.6),(31.2,-51.3),(32.4,-52),(32.2,-54.6),(30.6,-57.9)],.8)          # panel in the swept front wall, x z
panel=recess([(38.6,-39.4),(43.6,-39.4),(44.0,-40.2),(44.0,-47.2),(43.2,-48.2),(40.4,-49.4),(39.4,-48.8),(39.2,-45.6),(39.2,-40.2)],.9)      # front and rear face of the tower, x z
side=recess([(17.4,-39.6),(27.8,-39.6),(28.8,-41),(28.8,-46.4),(27.4,-47.6),(17.8,-47.6),(16.4,-46.4),(16.4,-41)],.8)                           # outer face of the tower, y z
inner=recess([(18.6,-43.8),(26.6,-43.8),(28.2,-49.2),(27.2,-50.8),(17.8,-50.8),(16.9,-49.2)],.9)                                                # inner face, y z
outer=recess([(36.6,-56.2),(45.4,-56.2),(46.2,-57),(45.4,-58.1),(36.6,-58.1),(35.8,-57)],.7)     # bead in the arm's outer wall, y z
beamf=recess([(-9,-55.1),(9.6,-55.1),(10.4,-55.9),(9.6,-56.9),(-9,-56.9)],.8)                          # long bead in the front wall of the beam
XI=np.array([(TZ+2,TX0+.9),(TZ,TX0-.35),(-39.4,34.9),(-42.5,33.2),(-46,32.2),(-50,31.6),(-54,31.2),(-62,31.0)],float)[::-1]          # inner wall of the tower: z, x
yfront=lambda x:np.interp(x,PL[:60,0],PL[:60,1])
def tower(q):
    x,y,z=q[:,0],q[:,1],q[:,2];xi=np.interp(z,XI[:,0],XI[:,1]);sl=np.interp(z,[-46,-42,-38],[.12,.42,.62])
    a=(xi-x)/np.sqrt(1+sl*sl)+.4*inner(q[:,1:]);b=x-TX1+.3*side(q[:,1:]);k=np.maximum(.35*panel(q[:,[0,2]]),.45*(1-ss((np.hypot(x-UPX,z-UPZ)-2.35)/.8)))
    d=smax(a,smax(TF-y,y-TR,.4)+k,2.0);return smax(smax(d,b,1.7),z-(TZ-.09),1.0)
def f(q):
    x,y,z=q[:,0],q[:,1],q[:,2];d=dp(q)
    d=np.where(y<yfront(x)+3,d+.45*front(q[:,[0,2]])+.3*beamf(q[:,[0,2]]),np.where((x>29)&(y>34),d+.4*outer(q[:,[1,2]]),d))
    d=smax(d,(z-zt(q))/gt(q),1.5);far=(x<27)|(y<9)|(y>40)
    t=np.full(len(q),9.);t[~far]=tower(q[~far]);d=csg.smin(d,t,3.2)
    d=smax(d,(zb(q)-z)/gb(q),1.0)
    return smax(d,-smax(np.hypot(x-MX,y-MY)-4.0,MZ-.06-z,.5),.5)
def fewer(g,n):
    """the same closed skin with about n triangles, most of them left in the bends"""
    r=g.to_mesh64();me=bpy.data.meshes.new('t');me.from_pydata(r.vert_properties[:,:3].tolist(),[],r.tri_verts.tolist());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(me.polygons);d.use_collapse_triangulate=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=bpy.data.meshes.new_from_object(e);bpy.data.objects.remove(o)
    v=np.array([w.co for w in q.vertices],'d');t=np.array([w.vertices for w in q.polygons]);k=m3.Mesh64(v,t.astype('uint64'));k.merge();k=M(k);assert not k.is_empty(),k.status();return k
def mesh(step,inset,tol):
    lo=np.array([-.8,1.5,-61.2]);n=np.ceil((np.array([46.6,60.6,-36.2])-lo)/step).astype(int)+1
    a=[np.arange(k)*step for k in n];d=np.empty(n,'d')
    yz=np.stack(np.meshgrid(a[1],a[2],indexing='ij'),-1).reshape(-1,2)
    for i,x in enumerate(a[0]):d[i]=f(np.c_[np.full(len(yz),x),yz]+lo).reshape(n[1:])
    d+=inset;d[np.abs(d)<1e-5]=1e-5
    d[0]=np.maximum(d[0],.01)
    v,t,_,_=marching_cubes(d,0,spacing=(step,)*3);v=(v+lo).astype('d')
    for _ in range(2):                                    # vertices back on the exact surface
        e=.05;g=np.stack([(f(v+e*np.eye(3)[i])-f(v-e*np.eye(3)[i]))/(2*e) for i in range(3)],1);n2=np.maximum((g*g).sum(1),.3);mv=(-(f(v)+inset)/n2)[:,None]*g;mv[v[:,0]<lo[0]+.6*step]=0;v+=np.clip(mv,-.25*step,.25*step)
    if (np.cross(v[t[:,1]],v[t[:,2]])*v[t[:,0]]).sum()<0:t=t[:,::-1]
    me=m3.Mesh64(v,t.astype('uint64'));me.merge();g=M(me);assert not g.is_empty(),g.status()
    return max(g.decompose(),key=lambda s:s.volume()).simplify(tol)
def on(p,n=12):
    """nearest place on the skin of the box"""
    v=np.array(p,float).reshape(-1,3).copy();e=.04
    for _ in range(n):
        g=np.stack([(f(v+e*np.eye(3)[i])-f(v-e*np.eye(3)[i]))/(2*e) for i in range(3)],1);v-=.8*(f(v)/np.maximum((g*g).sum(1),.3))[:,None]*g
    return v
def resamp(p,s):
    p=np.array(p,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(2,int(round(L[-1]/s)));return np.stack([np.interp(np.linspace(0,L[-1],n+1),L,p[:,i]) for i in range(3)],1)
def weld(p,r=.24,skin=True,s=.85):
    """weld bead with ripples along p"""
    p=resamp(p,s);p=on(p) if skin else p;n=len(p);rr=[r*(.45 if i in(0,n-1) else 1.12 if i%2 else .9) for i in range(n)]
    return paint(pipe(p,lambda t:rr[int(round(t*(n-1)))],6,raw=True),'metalblk')
# ---------------- flange seam: profile swept round the outline
TRAY_UP=.5                                                # in the middle the front seam runs higher: the undertray's rear edge (top z -59.33) lies under it
def flange():
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(PL,axis=0).T))];n=int(L[-1]/1.4);u=np.linspace(0,L[-1],n+1);p=np.stack([np.interp(u,L,PL[:,i]) for i in(0,1)],1)
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];o=np.c_[t[:,1],-t[:,0]]
    if csg.poly2((p+o*.3)[:6],PL).mean()<0:o=-o
    up=np.interp(p[:,1],[0,51,57],[1.15,1.15,.42]);k=ss((p[:,0]-32.6)/4);up=up*(1-k)+.42*k;up+=TRAY_UP*(1-ss((p[:,0]-12)/6))*(p[:,1]<F0+1.5);w=np.interp(p[:,1],[0,54,58],[.9,.9,.6])*(1-.38*k);R=[];mid=[];zz=gaussian_filter1d(zb(p-o*.3)+up,1.3,mode='nearest')
    PR=[(-.16,.24),(.86,.25),(1.0,.1),(1.0,-.14),(.86,-.28),(-.16,-.26)]
    for i in range(len(p)):
        z=float(zz[i]);R.append([(p[i,0]+o[i,0]*a*w[i],p[i,1]+o[i,1]*a*w[i],z+b) for a,b in PR]);mid.append((*(p[i]+o[i]*.56*w[i]),z))
    return loft(R),np.array(mid),o
def spots(mid,step=4):
    g=[]
    for i in range(3,len(mid)-3,step):
        x,y,z=mid[i]
        if x<1 or abs(mid[i+1][2]-mid[i-1][2])>1.1:continue
        t=mid[i+1]-mid[i-1];nn=np.cross(t,[t[1],-t[0],0]);nn/=np.linalg.norm(nn);nn*=np.sign(nn[2])
        g+=[rod(mid[i],mid[i]+nn*.29,.3,8)]
    return g
def lip(x,y,z,r,h=.32,out=1,w=.2):
    """pressed collar round a hole; returns (collar, cutter)"""
    return Z(z-.25,z+h,x,y,r+w,14,r+w*.6) if out>0 else Z(z-h,z+.25,x,y,r+w*.6,14,r+w),Z(z-1,z+1,x,y,r,14)
from csg import Z,Y,X,hull
sz=lambda fn,x,y:float(fn(np.array([[x,y]]))[0])
def slot(e=0):
    """room for both legs of the upper arm, which cross the tower outboard of x 39.8: one opening from the front face round the outer face to the rear face, with round inner corners. e: grown by e"""
    z0,z1,r,x=ARM_SLOT;y0,y1=TY0-6,TY1+6
    return hull(Y(y0,y1,x+r,z0+r,r+e,16),Y(y0,y1,x+r,z1-r,r+e,16),*[Y(y0,y1,TX1+4,z,.1+e,8) for z in(z0+.1,z1-.1)])
ARM_SLOT=(UPZ-1.5,UPZ+3.2,1.1,39.8)                       # z from, to, corner radius, inner end
def slot_rim(box):
    """edge of that opening, turned into the tower all round"""
    c=box.slice(UPZ+.6);b=c-c.offset(-1.15,m3.JoinType.Round,2,16)
    return (slot(.27)-slot())^b.extrude(9).translate((0,0,UPZ-4))^M.cube((20,40,20)).translate((ARM_SLOT[3]-.3,0,UPZ-10))
def ear(y,x,z,root,side,r=2.35):
    """round-ended lug, thick plate across y; side = where its bolt plate sits (-1 front, 1 rear face). Returns (metal, cutter)"""
    t=.4;y=y+side*t/2;o=csg.disc_outline([(x,z,r),*root],28);k=lambda pp,a,b:M.hull_points([(p[0],yy,p[1]) for p in pp for yy in(a,b)])
    g=[k(o,y-t/2,y+t/2)];s=side;fy=y+s*t/2
    g+=[Y(min(fy-s*.1,fy+s*.01),max(fy-s*.1,fy+s*.01),x,z,1.75,24)]                                 # washer plate
    for e in(-1,1):g.append(M.cube((.28,.62,2.9)).translate((x+e*2.45-.14,min(fy-s*.1,fy+s*.42),z-1.45)))   # guides of the eccentric washer
    return union(g),hull(Y(y-1.5,y+1.5,x-.35,z,.66,18),Y(y-1.5,y+1.5,x+.35,z,.66,18))
def half():
    box=fewer(mesh(.3,0,.01),7000);void=fewer(mesh(.5,.45,.02),420);fl,mid,o=flange();add=[box];keep=[];cuts=[]
    # flat contact plates, the box is .06 to .09 lower round them
    rr=lambda x0,x1,y0,y1,r,z0,z1:hull(*[Z(z0,z1,x,y,r,24) for x in(x0+r,x1-r) for y in(y0+r,y1-r)])
    add.append(hull(rr(AX-3.6,AX+2.9,AY-3.7,AY+3.7,1.2,AZ-.32,AZ-.3),rr(AX-4.3,AX+2.75,AY-4.4,AY+4.4,1.5,AZ-1.0,AZ-.9)))
    add.append(hull(Z(MZ-.35,MZ-.12,MX,MY,3.85,40),Z(MZ-.6,MZ-.55,MX,MY,4.6,40)))
    add.append(rr(TX0+.9,TX1-.5,TY0+.7,TY1-.7,1.1,TZ-.344,TZ));add.append(rr(AX-3.5,AX+2.9,AY-3.6,AY+3.6,1.2,AZ-.394,AZ));add.append(Z(MZ-.344,MZ,MX,MY,3.75,40))
    room=[Z(TZ-2.6,TZ-.344,SX,y,1.7,20) for y in(SY0,SY1)]+[Z(AZ-2.4,AZ-.394,AX,AY,2,20),Z(MZ-2.6,MZ-.344,MX,MY,2.1,20)]
    cuts+=[Z(TZ-.6,TZ+.5,SX,y,.7,20) for y in(SY0,SY1)]+[Z(AZ-.8,AZ+.5,AX,AY,.72,20)]
    cuts.append(hull(Z(MZ-.8,MZ+.5,MX-1.0,MY,.68,18),Z(MZ-.8,MZ+.5,MX+1.0,MY,.68,18)))
    for x,y,r in((37.9,22.6,.5),(43.4,22.6,.5),(38.6,29.2,.35),(43.4,16.6,.4)):cuts.append(Z(TZ-.8,TZ+.5,x,y,r,12))
    # tools' way to the fasteners through the lower plate
    for x,y,r in((SX,SY0,1.75),(SX,SY1,1.75),(AX,AY,1.9)):
        z=sz(zb,x,y);cuts.append(Z(z-1.6,z+2,x,y,r,20))
        k=(sz(zb,x+1,y)-sz(zb,x-1,y))/2 if x>36 else 0;add.append(Z(-.14,.6,x,y,r+.45,20,r+.22).transform(np.array([[1,0,0,0],[0,1,0,0],[k,0,1,z-k*x]],float)))   # sheared along the slope
    ov=lambda z0,z1,r,r2=-1:hull(Z(z0,z1,MX-.5,MY-2.2,r,24,r2),Z(z0,z1,MX-.5,MY+2.4,r,24,r2));z=sz(zb,MX,MY);add+=[ov(z-.14,z+.55,2.95,2.7)];cuts.append(ov(z-1,z+1.6,2.4))
    # small pressed holes: beam top, arm, lower plate
    for x,y,r in((8.4,9.9,.5),(24.3,31.5,.5),(29.2,43.6,.55),(20.2,14.4,.35)):z=sz(zt,x,y);a,c=lip(x,y,z,r,.05,-1,.26);add.append(a);cuts.append(c)
    for x,y,r in((6,12,.45),(13,10.2,.7),(16.3,17.6,.45),(19.8,24,.9),(21.3,31,.45),(22.6,37.5,.45),(23.6,45.6,.7),(24.5,10.4,.8),(29.5,36.5,.6)):
        z=sz(zb,x,y);n=12 if r<.6 else 16;add.append(Z(z-.12,z+.27,x,y,r+.3,n,r+.16));cuts.append(Z(z-1,z+1,x,y,r,n))
    # tongue: 4 mm strip under the end of the arm
    pl=csg.disc_outline([(GX,GY1,2.45),(GX,GY0-.4,2.95),(28.2,57.5,2.3),(31.4,57.5,2.0),(28.6,54.4,1.6),(31.2,54.4,1.6)],36)
    tg=m3.CrossSection([[(float(a),float(b)) for a,b in pl]]).extrude(.4).translate((0,0,GZ-.4));add.append(tg)
    cuts+=[Z(GZ-1,GZ+1,GX,y,.68,20) for y in(GY0,GY1)]
    z=GZ-.05;add.append(weld([(26.6,57.9,-59.95),(28,58.75,-59.95),(30,58.8,-59.95),(32,58.75,-59.95),(33.2,58.1,-59.95)],.22,False))
    # openings of the tower: windows in the front and rear face, the big one and two small ones in the inner face, the slot for the arm round the outer face
    for y,s in((TF,-1),(TR,1)):
        e=y-s*.35;ov=lambda r,a,b:hull(Y(min(a,b),max(a,b),41.0,-46.5,r,20),Y(min(a,b),max(a,b),42.2,-46.4,r,20))
        add.append(hull(ov(1.32,e-s*.2,e),ov(1.12,e,e+s*.2)));cuts.append(ov(.92,e-s*1.2,e+s*1.5))
    iw=lambda y,z:float(on([(np.interp(z,XI[:,0],XI[:,1]),y,z)])[0,0])
    xw=iw(22.6,-47.2);kz=(iw(22.6,-45.4)-iw(22.6,-49.0))/3.6;lean=lambda g:g.transform(np.array([[1,0,kz,kz*47.2],[0,1,0,0],[0,0,1,0]],float));tr=lambda r,a,b:hull(X(a,b,20.9,-46.4,r,20),X(a,b,24.3,-46.4,r,20),X(a,b,20.3,-48.1,r,20),X(a,b,24.9,-48.1,r,20))
    add.append(lean(hull(tr(1.42,xw+.02,xw+.35),tr(1.22,xw-.2,xw))));cuts.append(lean(tr(1.0,xw-2,xw+2.2)))
    for y,z,r in((17.6,-40.6,.5),(27.9,-40.6,.5)):xw=iw(y,z);add.append(X(xw-.1,xw+.3,y,z,r+.25,14));cuts.append(X(xw-2,xw+1.2,y,z,r,14))
    cuts.append(slot());keep.append(slot_rim(box))
    # upper arm: tube through the tower for the long bolt
    keep.append(cut(Y(TY0,TY1,UPX,UPZ,1.7,28),[Y(TY0-.01,TY0+.14,UPX,UPZ,.94,20,.78),Y(TY1-.14,TY1+.01,UPX,UPZ,.78,20,.94)]));bored=[Y(TY0-1,TY1+1,UPX,UPZ,.78,20)]
    for w,e in((TF,1),(TR,-1)):
        ring=[(UPX+1.8*math.cos(a),w+e*.5,UPZ+1.84*math.sin(a)) for a in np.linspace(0,2*math.pi,21)];add.append(weld(ring,.14,False,.6))
    # lower arm: pairs of lugs for the eccentric bolts
    swings=[]
    for n,ym in enumerate(LYS):
        root=[(33.9,-54.7,1.2),(37.3,-53.4,.8)] if n==0 else [(31.5,-56.3,1.0),(31.5,-59.0,1.0)]
        for s in(-1,1):
            y=ym+s*LH;a,c=ear(y,LX,LZ,root,s);keep.append(cut(a,[c]))
            for q in(-.06,.62):
                line=[(u,y+s*q,sz(zb,u,max(y,14.6))) for u in np.linspace(33.4,38.0,7)] if n==0 else [(32.45,y+s*q,v) for v in np.linspace(-56.0,-59.4,6)]
                if q>0:add.append(weld(line,.2,False))
        if n:add.append(hull(*[Y(ym-LH-.5,ym+LH+.5,32.55,v,.22,10) for v in(-56.0,-59.7)]))       # back of the lug bracket
        swing=[Y(ym-LH,ym+LH,LX,LZ,3.1,40)]
        cuts+=swing;swings+=swing
    # undertray tab on the lower front edge of the beam, two gussets above it; the flange is cut away under it
    tab=[(UX-1.5,UY-1.5),(UX+1.5,UY-1.5),(UX+1.5,7.6),(UX-1.5,7.6)];c=csg.cs(tab).offset(-.45,m3.JoinType.Round,2,16).offset(.45,m3.JoinType.Round,2,16)
    notch=[M.cube((3.5,3.6,2.5)).translate((UX-1.75,UY-1.9-.4,UZ-2.5))^M.cube((9,3.6,9)).translate((UX-4,F0-3.62,UZ-5))]
    keep.append(cut(c.extrude(.3).translate((0,0,UZ)),[Z(UZ-1,UZ+1,UX,UY,.5,20)]))
    for e in(-1,1):xg=UX+e*1.34;keep.append(hull(X(xg-.13,xg+.13,4.4,UZ+.2,.12,8),X(xg-.13,xg+.13,7.3,UZ+.2,.12,8),X(xg-.13,xg+.13,7.3,UZ+1.9,.12,8)))
    keep.append(weld([(UX-1.1,F0-.02,UZ+.36),(UX,F0-.02,UZ+.36),(UX+1.1,F0-.02,UZ+.36)],.16,False))
    # lap edge of the tower pressing on the beam
    add.append(weld([(21.4,y,sz(zt,21.4,y)) for y in(7.6,8.6,9.6,10.6,11.6,12.6)],.2))
    solid=cut(union(add),[void]+room+cuts)
    solid=solid.as_original().simplify(.01);print('half',solid.num_tri(),[(t,solid.simplify(t).num_tri()) for t in (.01,.02,.03,.04,.05)]);solid=union([fewer(solid.simplify(.012),8800),cut(fl,notch+swings)]+keep+spots(mid)).trim_by_plane((1,0,0),0.)
    return cut(solid,bored+swings)
def bracket(x,s):
    """steering gear carrier: channel open downwards, top formed as saddle and two flats, running up over the edge of the beam"""
    w=2.2;t=.3;r=RZ+2.6;fl=RZ-2.0;a0=math.acos(2.0/2.6)
    top=[(-5.45,fl)]+[(-2.6*math.sin(a0)*1.0-.35,fl)]+[(2.6*math.sin(a),RZ-2.6*math.cos(a)) for a in np.linspace(-a0*.93,a0*.93,13)]+[(2.6*math.sin(a0)+.35,fl),(5.3,fl)]
    top+=[(5.3+1.15*math.sin(a),fl+1.15-1.15*math.cos(a)) for a in np.linspace(.3,math.pi/2,6)]
    zc=BZ1+.27;yf=6.45;top+=[(yf,zc-1.3)]+[(yf+1.3-1.3*math.cos(a),zc-1.3+1.3*math.sin(a)) for a in np.linspace(.3,math.pi/2,6)]+[(9.6,zc)]
    P=np.array(top);P[:,0]+=RY;n=np.gradient(P,axis=0);n/=np.linalg.norm(n,axis=1)[:,None];nn=np.c_[n[:,1],-n[:,0]]     # points down / back
    LO=P+nn*t;X_=lambda poly,x0,x1:csg.cs([(a,b) for a,b in poly]).extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
    g=[X_(np.r_[P,LO[::-1]],x-w,x+w)]
    side=np.r_[P[:-6]+nn[:-6]*.02,[(7.2,-55),(7.2,-59.9),(5.6,-59.9),(1.5,-59.6),(-3.6,-58.85),(-5.45,-58.55)]]
    for e in(-1,1):
        xa=x+e*w-(t if e>0 else 0);g.append(X_(side,xa,xa+t))
        b=[(7.0,-59.9),(5.6,-59.9),(1.8,-59.62),(-.4,-59.3)];k=[];wd=[1.0,.98,.8,.1]               # wing at the lower edge
        g.append(union([M.hull_points([(x+e*(w-.1),b[i+j][0],b[i+j][1]+h) for j in(0,1) for h in(0,.28)]+[(x+e*(w+wd[i+j]),b[i+j][0],b[i+j][1]+h) for j in(0,1) for h in(0,.28)]) for i in range(3)]))
        # rounded long edges
        g.append(weld([(x+e*(w+.05),6.75,-56.6),(x+e*(w+.05),6.75,-55.2)],.2,False))
        g.append(weld([(x+e*(w+.05),8.0,BZ1+.05),(x+e*(w+.05),9.5,BZ1+.03)],.18,False))
    g.append(weld([(x-w,9.65,BZ1+.05),(x+w,9.65,BZ1+.05)],.2,False))
    c=[]
    for y in(-4.1,4.1):
        g.append(rod((x,y,fl-t+.05),(x,y,fl-t-.85),.95,6));c.append(Z(fl-3,fl+1,x,y,.57,18))
    c.append(Z(BZ1-.9,BZ1+1,x,8.35,.45,16))
    b=union(g)
    # round the long upper edges: the corners of the channel between y -5.5 and 6
    k=.38
    for e in(-1,1):
        for (y0,z0),(y1,z1) in zip(P[:-1],P[1:]):
            q=x+e*w;c.append(M.hull_points([(q+e*.01,y0,z0-k),(q-e*k,y0,z0+.01),(q+e*.01,y0,z0+.01),(q+e*.01,y1,z1-k),(q-e*k,y1,z1+.01),(q+e*.01,y1,z1+.01)]))
    return b,c
def eyelet(x,y=5.3,w=.85,z=BZ0+1.15+TRAY_UP):
    return hull(Z(z-.15,z+.15,x,y,w,20),Z(z-.15,z+.15,x-w*.9,F0,.1,8),Z(z-.15,z+.15,x+w*.9,F0,.1,8)),Z(z-1,z+1,x,y,.42,16)
def subframe():
    h=half().trim_by_plane((1,0,0),0.);g=[h,h.mirror((1,0,0))];c=[]
    for x,s in zip(CM['rack_x'],(-1,1)):a,b=bracket(x,s);g.append(cut(a,b));c.append(Z(BZ1-1.3,BZ1+.1,x,8.35,.45,16))
    for x in(.4,):a,b=eyelet(x);g.append(a);c.append(b)
    # hose clip beside the passenger's side bracket
    bx=CM['rack_x'][0]-2.2;z=-59.2
    g.append(union([hull(Z(z,z+.22,bx+.1,4.6,.5,12),Z(z,z+.22,bx-1.5,2.9,.5,12)),hull(Z(z,z+.22,bx-1.5,2.9,.5,12),Z(z,z+.22,bx-1.9,1.0,.65,16)),paint(union([Z(z+.1,z+.75,bx-1.9,1.0,.3,14),Z(z+.62,z+.75,bx-1.9,1.0,.45,14)]),'zinc')]))
    # centre: locating hole and drain slots of the beam
    zc=sz(zt,0,10.2);g.append(Z(zc-.3,zc+.05,0,10.2,.95,24));c.append(Z(zc-1,zc+1,0,10.2,.6,20));zl=sz(zb,0,8.6);c.append(hull(Z(zl-1,zl+1,-3,8.2,.3,12),Z(zl-1,zl+1,-1.8,8.2,.3,12)))
    r=cut(union(g),c);p=r.decompose();print('PIECES',[(round(a.volume(),3),[round(v,1) for v in a.bounding_box()]) for a in p][:8]);return max(p,key=lambda a:abs(a.volume()))
def crossbar():
    """strap with a pressed channel: flat ends on the tongues, edges turned down between them"""
    z0=GZ-.4;c=(GY0+GY1)/2;xs=np.r_[np.linspace(-33,-26.6,4),np.linspace(-25.4,-19.7,7),np.linspace(-17.2,17.2,13),np.linspace(19.7,25.4,7),np.linspace(26.6,33,4)];v=np.array([0,.4,.5,.6,.72,.8,.88,.95,1.]);v=np.r_[-v[:0:-1],v]
    rows=[]
    for x in xs:
        e=float(ss((26.4-abs(x))/6.4));wd=np.interp(abs(x),[0,17,22,26,29,33],[2.75,2.85,3.2,4.4,5.4,5.4]);r=[]
        for u in v:
            a=abs(u);ch=ss(np.array((.72-a)/.3))*.62;dn=1.55*ss(np.array((a-.74)/.26))**.8
            r.append((x,c+u*wd,z0+e*(float(ch)-float(dn))))
        rows.append(r)
    g=sheet(rows,-.3)
    if g.bounding_box()[5]>z0+.75:g=sheet(rows,.3)
    pl=m3.CrossSection.batch_hull([m3.CrossSection.circle(r,28).translate((x,y)) for s in(-1,1) for x,y,r in((s*30.1,GY0,2.55),(s*30.1,GY1,2.55),(s*23.5,c,3.4))]+[]);s1=pl.extrude(8).translate((0,0,z0-5))
    g=g^s1
    return cut(g,[Z(z0-2,z0+1,s*GX,y,.68,20) for s in(-1,1) for y in(GY0,GY1)]+[Z(z0-2,z0+2,s*9,c,.5,18) for s in(-1,1)])
def nuts():
    o=[]
    for s in('left','right'):
        for i in(1,2):
            p=np.array(at(f'frame_rail_{s}.crossmember_nuts.{i}'));o.append(union([Z(p[2]-.22,p[2]-.01,p[0],p[1],1.35,18),rod(p-(0,0,.2),p-(0,0,.42),1.28,18),rod(p-(0,0,.35),p-(0,0,1.4),.98,6),rod(p-(0,0,1.39),p-(0,0,1.52),.98,6,.8)])-union([Z(p[2]-2,p[2]+1,p[0],p[1],.66,16),Z(p[2]-1.6,p[2]-1.34,p[0],p[1],.85,16,.62)]))
    return union(o)
def bolts_():
    o=[]
    for s in('left','right'):
        for i in(1,2,3):
            p=np.array(at(f'frame_rail_{s}.crossmember_bolts.{i}'));o.append(union([Z(p[2]-.22,p[2]-.01,p[0],p[1],1.35,18),rod(p-(0,0,.2),p-(0,0,.42),1.28,18),rod(p-(0,0,.35),p-(0,0,1.25),.98,6),rod(p-(0,0,1.24),p-(0,0,1.38),.98,6,.8),rod(p-(0,0,.1),p+(0,0,1.25),.58,10),rod(p+(0,0,1.24),p+(0,0,1.45),.58,10,.42)]))
    return union(o)
def short(o,L=2.98):
    """halve the longest edges first until none is over 3 cm, turning edges inside flat places so that no slivers grow: save() has nothing left to split"""
    import bmesh,heapq
    b=bmesh.new();b.from_mesh(o.data);h=[];cnt=[0]
    def push(e):
        l=e.calc_length()
        if l>L:cnt[0]+=1;heapq.heappush(h,(-l,cnt[0],e))
    def turn(e):
        if not e.is_valid or len(e.link_faces)!=2 or not e.smooth:return None
        f,g=e.link_faces
        if f.material_index!=g.material_index:return None
        p,q=e.verts;r=[v for v in f.verts if v not in(p,q)][0];t=[v for v in g.verts if v not in(p,q)][0]
        nf=(p.co-r.co).cross(q.co-r.co);ng=(q.co-t.co).cross(p.co-t.co)
        if nf.length<1e-9 or ng.length<1e-9:
            nf=ng=nf+ng
        if nf.length<1e-9 or nf.normalized().dot(ng.normalized())<.99985:return None
        n=(nf+ng).normalized();ang=lambda a,c,d:(a.co-c.co).angle(d.co-c.co,0)
        if ang(p,r,q)+ang(p,t,q)<math.pi+1e-3 or r in[x.other_vert(t) for x in t.link_edges]:return None        # Delaunay already
        for a,c in((p,1),(q,-1)):
            if ((r.co-a.co).cross(t.co-a.co)).dot(n)*c*(1 if ((q.co-p.co).cross(r.co-p.co)).dot(n)<0 else -1)<1e-5:return None
        return bmesh.utils.edge_rotate(e)
    def relax(st):
        k=0
        while st and k<4000:
            e=st.pop();k+=1;m=turn(e)
            if m:
                push(m);st+=[d for f in m.link_faces for d in f.edges if d is not m]
    b.normal_update();st=list(b.edges)
    while st:q=st[:300];st=st[300:];relax(q)
    h=[];[push(e) for e in b.edges]
    while h:
        l,_,e=heapq.heappop(h)
        if not e.is_valid or abs(e.calc_length()+l)>1e-6:continue
        v=bmesh.utils.edge_split(e,e.verts[0],.5)[1]
        for f in list(v.link_faces):
            if len(f.verts)==4:
                q=[w for w in f.verts if w is not v and not any(v in d.verts for d in w.link_edges if d in f.edges)][0];bmesh.utils.face_split(f,v,q)
        for d in v.link_edges:push(d)
        relax([d for f in v.link_faces for d in f.edges])
    b.normal_update();b.to_mesh(o.data);b.free();print(o.name,'triangles',sum(len(f.vertices)-2 for f in o.data.polygons));return o
if __name__=='__main__':
    import time;t0=time.time();a=subframe();print('one piece',len(a.decompose()));print('t',time.time()-t0,a.num_tri());print([(t,a.simplify(t).num_tri()) for t in (.02,.03,.04,.05,.07)]);a=a.simplify(.03)
    save('crossmember',[short(o) for o in(make('subframe',car(a),'metalblk',34),make('front_crossbar',car(crossbar().simplify(.012)),'metalblk',34),make('crossmember_nuts',nuts(),'zinc'),make('crossmember_bolts',bolts_(),'zinc'))])
