"""Rear end panel with the tail lamp pockets and the lock's inner sheet, the two lower rear corners, and the frame round the trunk opening.
Places come from rear_if (anchors of exterior and locks). Every pressing is a smooth surface S(u,v) with beads on it, thickened along its normal; flanges are profiles with round bends led along a line."""
from start import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as PC
CS=m3.CrossSection;JR=m3.JoinType.Round
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def rect(x0,x1,z0,z1,r=0):
    x0,x1=min(x0,x1),max(x0,x1);c=CS.square((x1-x0-2*r,z1-z0-2*r)).translate((x0+r,z0+r));return c.offset(r,JR,2,6 if r<.5 else 12 if r==1.7 or r>=2 else 8) if r else c
def disc(x,z,r,n=24):return CS.circle(r,n).translate((float(x),float(z)))
def slot(x0,x1,z0,z1):return rect(x0,x1,z0,z1,min(abs(x1-x0),abs(z1-z0))/2-1e-3)
def poly(p):return csg.cs(p)
def add(*c):return CS.batch_boolean(list(c),m3.OpType.Add)
def keep(v,f):
    """solid whose curved faces stay as they are when pieces are joined; only what is truly flat may be merged"""
    v=np.array(v,float);f=np.array(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];k=np.c_[n*2000,(n*v[f[:,0]]).sum(1)*500].round().astype(int)
    u,i,c=np.unique(k,axis=0,return_inverse=True,return_counts=True);i=i.ravel();ids=i if NOID else np.where(c[i]>3,i,len(f)+np.arange(len(f)))
    g=M(m3.Mesh64(v,f.astype('uint64')) if NOID else m3.Mesh64(v,f.astype('uint64'),face_id=ids.astype('uint64')));assert not g.is_empty(),g.status();return g
# ---------------- pressing: outline in (u,v), beads (shape, height, shoulder), surface S(u,v)
FR=(0,1.);HT=(0,1.);LM=2.9
def inside(c,p):
    k=np.zeros(len(p),bool);d=np.full(len(p),1e9)
    for q in c.to_polygons():
        a=np.array(q)
        for u,w in zip(a,np.roll(a,-1,0)):
            e=w-u;L=e@e
            if L<1e-14:continue
            g=p-u;t=np.clip(g@e/L,0,1);d=np.minimum(d,np.hypot(*(g-t[:,None]*e).T));s=(u[1]>p[:,1])!=(w[1]>p[:,1])
            if s.any():k[s]^=p[s,0]<u[0]+(p[s,1]-u[1])*e[0]/e[1]
    return np.where(k,d,0)
class Panel:
    def __init__(s,o,S,lm=LM):s.o=o;s.S=S;s.f=[];s.r=[];s.lm=lm
    def press(s,c,h,w=.7):s.f.append((c,h,max(abs(h)*1.08,.2)));return s
    def lines(s,*c):s.r+=c;return s                                   # extra mesh lines where the surface bends
    def split(s,q,close=True):
        q=[np.array(a,float) for a in q];o=[]
        for a,b in (zip(q,q[1:]+q[:1]) if close else zip(q,q[1:])):k=int(np.hypot(*(b-a))//s.lm)+1;o+=[a+(b-a)*i/k for i in range(k)]
        return o if close else o+[q[-1]]
    def solid(s,t=T,flip=1):
        P=[];E=[]
        def ring(q,close=True):
            q=s.split(q,close);n=len(P);P.extend(V((float(x),float(y))) for x,y in q);k=len(q);E.extend((n+i,n+(i+1)%k) for i in range(k if close else k-1))
        for q in s.o.to_polygons():ring(q)
        for c,h,w in s.f:
            for f in FR:
                for q in ((c.offset(-w*f,JR,2,8) if f else c)^s.o).simplify(.012).to_polygons():
                    if len(q)>2:ring(q)
        for q in s.r:ring(q,False)
        p=np.array([tuple(v) for v in P]);x0,y0,x1,y1=s.o.bounds();g=s.lm*.9;G=np.array([(x0+(i+.5*(j%2))*g,y0+j*g*.87) for i in range(int((x1-x0)/g)+2) for j in range(int((y1-y0)/g/.87)+2)])
        e=np.array(E);a=p[e[:,0]];d=p[e[:,1]]-a;L=np.maximum((d*d).sum(1),1e-12);k=inside(s.o,G)>.5
        for i in np.nonzero(k)[0]:q=np.clip(((G[i]-a)*d).sum(1)/L,0,1);k[i]=np.hypot(*(G[i]-a-q[:,None]*d).T).min()>g*.42
        P+=[V((float(x),float(y))) for x,y in G[k]];r=delaunay_2d_cdt(P,E,[],0,1e-5);p=np.array([tuple(v) for v in r[0]]);tr=np.array(r[2]);tr=tr[inside(s.o,p[tr].mean(1))>1e-6]
        u=np.unique(tr);m=np.zeros(len(p),int);m[u]=np.arange(len(u));p=p[u];tr=m[tr]
        h=sum((h*np.interp(inside(c,p)/w,FR,HT) for c,h,w in s.f),np.zeros(len(p)));b=s.S(p[:,0],p[:,1]);e=1e-3
        n=np.cross(s.S(p[:,0]+e,p[:,1])-s.S(p[:,0]-e,p[:,1]),s.S(p[:,0],p[:,1]+e)-s.S(p[:,0],p[:,1]-e));n*=flip/np.linalg.norm(n,axis=1)[:,None]
        A=b+n*h[:,None];B=A-n*t;k=len(p);ed={(x[i],x[(i+1)%3]) for x in tr for i in range(3)};f=[tuple(x) for x in tr]+[(x[0]+k,x[2]+k,x[1]+k) for x in tr]
        for i,j in ed:
            if (j,i) not in ed:f+=[(j,i,i+k),(j,i+k,j+k)]
        v=np.vstack([A,B]);f=np.array(f)
        if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
        return keep(v,f)
def arcs(pts,k=4):
    """corners (a,b[,radius]) -> line with round bends"""
    o=[]
    for i,p in enumerate(pts):
        c=np.array(p[:2],float);r=p[2] if len(p)>2 else 0
        if not r:o.append(c);continue
        a=np.array(pts[i-1][:2])-c;b=np.array(pts[i+1][:2])-c;a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);w=math.acos(np.clip(a@b,-1,1))
        if w>math.pi-.02:o.append(c);continue
        L=r/math.tan(w/2);m=(a+b)/np.linalg.norm(a+b);C=c+m*r/math.sin(w/2);A=c+a*L-C;D=c+b*L-C;W=math.pi-w
        if k==2:                                                      # three equal turns
            M_=c+m*(r/math.sin(w/2)-r);g=W/3*(1 if a[1]*b[0]-a[0]*b[1]>0 else -1);u=np.array([[math.cos(g),-math.sin(g)],[math.sin(g),math.cos(g)]])@(-a);x=np.linalg.solve(np.c_[a,u],M_-c)[0];o+=[c+a*x,M_,c+b*x];continue
        for t in np.linspace(0,1,k+1):o.append(C+(A*math.sin((1-t)*W)+D*math.sin(t*W))/math.sin(W))
    return np.array(o)
def strip(pts,e,f,prof,t=T,k=2):
    """flange: prof(i) -> corners (a,b[,r]) of its outer face in the frame of point i: pts[i]+a*e[i]+b*f[i]; thickness t to the left of the line"""
    A=[];B=[]
    for i,(p,x,y) in enumerate(zip(pts,e,f)):
        q=arcs(prof(i),k);d=np.diff(q,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0]];N=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]);N/=np.hypot(*N.T)[:,None];N/=np.r_[1,(N[1:-1]*n[1:]).sum(1),1][:,None]
        w=q+N*t;A.append([np.array(p)+a*np.array(x)+b*np.array(y) for a,b in q]);B.append([np.array(p)+a*np.array(x)+b*np.array(y) for a,b in w])
    a=np.array(A);b=np.array(B);n,k,_=a.shape;v=np.vstack([a.reshape(-1,3),b.reshape(-1,3)]);o=n*k;F=[]
    for i in range(n-1):
        for j in range(k-1):p,q,r,s=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j;F+=[(p,r,q),(p,s,r),(o+p,o+q,o+r),(o+p,o+r,o+s)]
    rim=[(0,j) for j in range(k)]+[(i,k-1) for i in range(1,n)]+[(n-1,j) for j in range(k-2,-1,-1)]+[(i,0) for i in range(n-2,0,-1)]
    for (i,j),(x,y) in zip(rim,rim[1:]+rim[:1]):p,q=i*k+j,x*k+y;F+=[(p,q,o+q),(p,o+q,o+p)]
    F=np.array(F)
    if (np.cross(v[F[:,1]],v[F[:,2]])*v[F[:,0]]).sum()<0:F=F[:,::-1]
    return keep(v,F)
def box(x0,x1,y0,y1,z0,z1):x0,x1=min(x0,x1),max(x0,x1);return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def both(*g):return [k for q in g for k in(q,q.mirror((1,0,0)))]
def spot(p,d):p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);return rod(p-d*.08,p+d*.04,.3,6,.2)
def plug(p,d,r):return paint(rev([(0,-.45),(r*.86,-.45),(r*.86,0),(r*1.14,0),(r*1.14,.06),(r*1.02,.13),(r*.62,.14),(r*.52,.07),(0,.07)],p,d,10),'rubber')
def weldnut(p,d,r,h,af):
    """p on the hidden face, d away from it; open for a thread of radius r"""
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);return paint(union([rod(p-d*.06,p+d*.16,af*1.25,12),rod(p+d*.1,p+d*h,af,6)]),'zinc')
def threaded(p,d,r,L):
    """cutter for a thread that opens at p, seen from d"""
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);k=int(L/.5);c=[(0,-.3),(r+.06,-.3),(r+.06,0),(r,.06)]
    for i in range(k):c+=[(r*.87,.06+.5*(i+.45)),(r,.06+.5*(i+.95))]
    return paint(rev(c+[(r*.87,L+.3),(0,L+.3)],p,-d,8),'steel')
def one(g,n):
    k=g.decompose()
    if len(k)>1:print('  !',n,len(k),'pieces',[(round(q.volume(),4),np.round(q.bounding_box(),1).tolist()) for q in k[:8]])
    return g
Z3=np.array((0,0,1.))
NOID=os.environ.get('NOID');SIMP=float(os.environ.get('SIMP','.035'))
# ================================================================ lines in plan
_c=np.array(CORNER);_t=np.r_[0,np.cumsum(np.hypot(*np.diff(_c,axis=0).T))]
_q=np.array([(38,RAIL_PLATE_Y),(40,RAIL_PLATE_Y)]+CORNER+[(72.9,273.0),(72.95,262.0),(72.95,248.0)],float);_u=np.r_[0,np.cumsum(np.hypot(*np.diff(_q,axis=0).T))]
_X,_Y=PC(_u,_q[:,0]),PC(_u,_q[:,1]);_f=np.linspace(0,_u[-1],1500);_fx,_fy=_X(_f),_Y(_f);_s=np.r_[0,np.cumsum(np.hypot(np.diff(_fx),np.diff(_fy)))]
cx=lambda s:np.interp(s,_s,_fx);cy=lambda s:np.interp(s,_s,_fy)       # corner line by its length
s_x=lambda x:float(np.interp(x,_fx[:1200],_s[:1200]));s_y=lambda y:float(np.interp(-y,-_fy,_s))
_k=np.hanning(41);_k/=_k.sum()
def cn(s):
    "outward direction of the corner line"
    e=.5;d=np.stack([cx(s+e)-cx(s-e),cy(s+e)-cy(s-e)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);return np.stack([-d[...,1],d[...,0]],-1)
def yc(x):return np.interp(np.abs(x),_fx[:1200],_fy[:1200])           # the same by x, |x| <= 60
TOPZ=2.75;XC=34.15                                                    # outer panel goes up to here between the lamp pockets
PADLOW=.16                                                            # the cover's collars stand .17 in from its inner face: the pads lie on them
REC=.3                                                                # room between the recess and the bumper cover; the screw pads bridge it
# ================================================================ rear end panel
def Yout(x,z):
    a=np.abs(x);y=yc(a)-.28*np.clip((z+20)/4,0,1);r=RECESS(np.maximum(z,-16.0))-REC
    return y+(r-y)*rec_t(x,z)          # straight slopes between two bends, so they shade evenly
def rec_box(t):return 29.4-2.4*t,-22.2+6.0*t,-.7-1.05*t                # half width, lower and upper edge of the recess, foot (0) to top (1); corners stay round, radius RECR
RECR=2.6
def rec_t(x,z):
    "0 at the foot, 1 on top"
    x,z=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(z,float));lo=np.zeros(x.shape);hi=np.ones(x.shape)
    def out(t):w,b,c=rec_box(t);dx=x-w+RECR;dz=np.abs(z-(b+c)/2)-(c-b)/2+RECR;return np.hypot(np.maximum(dx,0),np.maximum(dz,0))+np.minimum(np.maximum(dx,dz),0)-RECR
    a,b=out(0.)>=0,out(1.)<=0
    for _ in range(24):m=(lo+hi)/2;o=out(m)>0;hi=np.where(o,m,hi);lo=np.where(o,lo,m)
    return np.where(a,0,np.where(b,1,lo))
def rec_ring(t):
    w,b,c=rec_box(t);q=rect(-w,w,b,c,RECR).to_polygons()[0].tolist();return q+[q[0]]
LN=np.array(LAMP['n'])/np.linalg.norm(LAMP['n']);LT=np.array((-LN[1],LN[0],0));L0=np.array(LAMP['studs'][0]);L0[2]=0
def on_wall(x):return L0+LT*((x-L0[0])/LT[0])
def wall_path():
    "side wall, back wall, outer end; rounded; rear (lamp side) face"
    a=on_wall(LAMP['x'][0]);b=on_wall(LAMP['x'][1]);q=arcs([(LAMP['x'][0],RAIL_PLATE_Y-.25),(a[0],a[1],1.3),(b[0],b[1],1.0),(LAMP['x'][1],293.3)],7);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];return q,s
WQ,WS=wall_path();ws=lambda x:float(np.interp(x,WQ[6:-7,0],WS[6:-7]))
FLOOR_L,ROOF=LAMP['z'][0],LAMP['tab'][2]
SOCKETS=[(-4.92,-6.2),(3.34,-5.0),(15.48,-6.9)]                        # measured on the lamp: way along the wall from stud 1, z; round, 4.1 across, holes 4.5
LEAD=(8.8,-6.6,1.2,1.3)                                               # opening for the lamp's connector: middle as above, half width, half height
def zfl(x):return 3.85-(3.85-ROOF)*sm((np.abs(x)-19)/9.5)              # gutter floor: higher in the middle, drains to the lamp roofs
def ztop(x,y=315.):a=np.abs(x);z=4.25+1.75*sm((a-25.7)/2.2)+2.0*sm((a-40)/7);return z-2.6*(1-sm((y-301.9)/5.))          # its front end runs out on the web of the opening's frame
def rim_path():
    "weatherstrip flange, front face, driver's half: from the middle to the gutter of the fender"
    q=[(0,LID_FLANGE_Y),(12,LID_FLANGE_Y),(24,LID_FLANGE_Y),(30,LID_FLANGE_Y-.05),(36,313.6),(41.6,310.3),(45.4,306.7),(47.2,303.6),(47.49,301.9)];q=np.array(q);u=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    x,y=PC(u,q[:,0]),PC(u,q[:,1]);n=np.r_[np.linspace(0,30,12),np.linspace(30,u[-1],15)[1:]];return np.stack([x(n),y(n)],1)
RIM=rim_path()
def edge_n(l):
    "outward direction of a line in plan that runs round the lamp from the wheel to the middle"
    d=np.gradient(np.asarray(l),axis=0);d/=np.hypot(*d.T)[:,None];return np.c_[d[:,1],-d[:,0]]
def even_line(q,k):
    q=np.array(q,float);u=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];v=np.linspace(0,u[-1],k);return np.stack([PC(u,q[:,0])(v),PC(u,q[:,1])(v)],1)
def roof_edge():
    """free edge of the lamp pocket's roof, driver's side: up-turned part beside the fender and the lamp's upper rim (.5 inside them), down-turned part from the lamp's tab to the middle"""
    from scipy.interpolate import splprep,splev
    q=np.array([(66.95,on_wall(66.95)[1]-.1),(66.5,290.3),(65.65,293.4),(64.55,296.4),(63.2,299.4),(61.7,302.2),(59.9,305.2),(57.8,308.1),(55.3,310.7),(52.8,312.85),(50.9,314.1),(49.0,314.85)])
    c=splprep(q.T,s=.06)[0];up=np.stack(splev(np.linspace(0,1,17),c),1);return up,even_line([(42.6,315.0),(41.2,315.45),(39.6,316.6),(38.0,317.85),(36.3,318.8),(XC,RAIL_PLATE_Y-.28)],9)
def roof_h(l):
    "height of the turned edge: .95, less where the fender comes down"
    with bpy.data.libraries.load(os.path.expanduser('~/rb/w/exterior.blend')) as(a,b):b.objects=['rear_fender','tail_lamp']
    U=[BVHTree.FromPolygons([o.matrix_basis@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in b.objects];h=[]
    for p,n in zip(l,edge_n(l)):
        z=.95
        while z>.06 and min(t.find_nearest(V((p[0],p[1],ROOF+z)))[3] for t in U)<.33:z-=.05
        h.append(z)
    from scipy.ndimage import gaussian_filter1d as gf,minimum_filter1d as mf
    print('roof edge height',np.round(h,2).tolist());return gf(mf(np.array(h),3),1.2)
HOLES=[('d',4.0,-13.4,.24),('d',9.0,-10.5,.24),('d',18.0,-13.0,.24),('d',-17.5,-4.6,.24),('d',-14.5,-16.0,.3),('d',14.5,-16.0,.3),('d',-12,2.85,.3),('d',12,2.85,.3),('d',-21.75,-12.1,.36),('d',-18.25,-13.9,.36),('d',-20,-13,.75),
       ('d',4.3,-1.6,.62),('d',-3.8,.3,.62),('s',-24.94,-18.56,-17.23,-16.37),('s',-27.2,-25.8,-15.7,-13.3),('s',-27.14,-25.86,-9.62,1.12),('s',-9.4,-4.6,-17.1,-15.3),('s',4.1,8.9,-17.1,-15.3),('s',13.86,15.14,-8.62,.12),
       ('s',19.4,24.6,-17.1,-15.9),('s',21.86,23.14,-8.12,1.12),('s',7.4,9.6,-7.6,-1.9)]      # read from lock_trunk_panel in w/locks.blend, rear face y 316.25
PIPE=(-50.0,-38.8,4.75)                                               # tail pipe of the muffler, room round it (passenger's side)
HOOKHOLE=(33.05,-28.0)                                                 # between the beam's plate (x 31.7) and the trunk floor's side (x 34.2)
KEY=(-20.75,-14.05,2.65)
def end_panel():
    A=[];C=[];xs=lambda a,b,n:np.linspace(a,b,n)
    # ---- outer sheet
    ZB=-36.1;o=add(rect(-57,57,ZB,FLOOR_L-.5),rect(-XC-.02,XC+.02,-15,TOPZ))
    o=o-disc(KEY[0],KEY[1],KEY[2],24)-disc(PIPE[0],PIPE[1],PIPE[2],32)
    for s in(1,-1):
        o=o-disc(s*PLATE_SCREW[0],PLATE_SCREW[2],.27,8)-disc(s*HOOKHOLE[0],HOOKHOLE[1],.62,12)-disc(s*33.0,-9.5,.45,16)
    P=Panel(o,lambda x,z:np.stack([x,Yout(x,z),z],-1));P.lines(*[rec_ring(t) for t in(0,1)],*[[(s*29.4,z),(s*57,z)] for s in(1,-1) for z in(-20,-16)])
    for s in(1,-1):
        P.press(disc(s*PLATE_SCREW[0],PLATE_SCREW[2],1.3,14),REC*.9654-PADLOW,.45)
        P.press(slot(s*14.6,s*16.4,-14.2 if s>0 else -9.8,-2.6),-.4,.6);P.press(slot(s*7.9,s*9.7,-14.2,-6.4),-.4,.6)
        P.press(rect(s*26.2,s*41.6,-35.3,-23.4,1.6)-rect(s*27.0,s*40.8,-34.5,-24.2,1.4),-.0,.3)
        P.press(disc(s*HOOKHOLE[0],HOOKHOLE[1],1.02,12),.2)
        for z in(-30.3,-26.3,-22.3):P.press(slot(s*48.2,s*54.8,z-.8,z+.8),-.4)      # inward: the ends of the bumper beam come close here
        P.press(rect(s*46.6,s*55.0,-19.4,-15.2,1.2),-.4,.6)
    P.f=[f for f in P.f if f[1]!=0]
    P.press(rect(-23.5,23.5,PRESS_Z+.1,-24.4,1.7),.45,.8);
    P.press(disc(KEY[0],KEY[1],3.35,24),-.3,.4)
    A.append(P.solid(flip=-1))
    # bottom flange, bent forward; gaps for the tie-down hooks and the tail pipe
    x=xs(-57,57,45);A.append(strip(np.stack([x,yc(x),0*x],1),[(0,1,0)]*45,[Z3]*45,lambda i:[(-1.55,-36.5),(0,-36.5,.4),(0,ZB+.02)]))
    # ---- inner sheet with the trunk lock's holes
    o=rect(-29.4,29.4,-21.8,3.72)
    for h in HOLES:o=o-(disc(h[1],h[2],h[3],8 if h[3]<.5 else 14) if h[0]=='d' else slot(*h[1:]) if h[1]!=-9.4 and h[1]!=4.1 else rect(*h[1:],.5))
    P=Panel(o,lambda x,z:np.stack([x,0*x+INNER_Y+T,z],-1))
    A.append(P.solid(flip=-1))
    yo=RAIL_PLATE_Y-T
    x=xs(-29.4,29.4,21);A.append(strip(np.stack([x,0*x,0*x],1),[(0,1,0)]*21,[Z3]*21,lambda i:[(yo,-23.7),(yo,-22.35,.35),(INNER_Y+T,-22.35,.4),(INNER_Y+T,-20.3)],t=-T))
    z=xs(-22.3,2.9,10);A+=both(strip(np.stack([0*z,0*z,z],1),[(1,0,0)]*10,[(0,1,0)]*10,lambda i:[(28.1,INNER_Y+T),(29.9,INNER_Y+T,.4),(29.9,float(Yout(31.,z[i]))-T,.35),(31.6,float(Yout(31.,z[i]))-T)][::-1],t=T))
    # ---- gutter floor, one sheet with the roofs of the lamp pockets
    b=lambda x:on_wall(x)[1]-.2
    fr=[(x,y+.55) for x,y in RIM[RIM[:,0]<33.6]];n0=len(fr)
    up,dn=roof_edge();inn=lambda l,a:[tuple(p-n*a) for p,n in zip(l,edge_n(l))]
    out=[(34.15,b(34.15)+.0),(36,b(36)),(float(up[0][0])-.45,b(up[0][0]-.45))]+inn(up,.45)[1:-2]+[tuple(up[-1]),(48.6,315.0)]+[tuple(dn[0])]+inn(dn,.42)[2:]
    R=fr+[(XC,fr[-1][1]-.3)]+out+[(XC-.1,RAIL_PLATE_Y-.28-.42)];o=poly(R+[(-x,y) for x,y in R[::-1] if x>1e-9])
    o=o.offset(-.4,JR,2,16).offset(.4,JR,2,16)
    tb=LAMP['tab'];P=Panel(o,lambda x,y:np.stack([x,y,zfl(x)],-1));P.lines(*[[(s*a,314),(s*a,320)] for s in(1,-1) for a in(19,23.75,28.5)])
    for s in(1,-1):
        P.press(slot(s*52.2,s*53.8,302.5,310.0),-.35,.5);pass
    A.append(P.solid())
    x=np.r_[-XC,xs(-30,30,23),XC];A.append(strip(np.stack([x,Yout(x,0*x+2.),0*x],1),[(0,1,0)]*len(x),[Z3]*len(x),lambda i:[(0,TOPZ-.02),(0,float(zfl(x[i])),.4),(-.47,float(zfl(x[i])))]))
    # turned edge of the lamp roof: up along the fender, plain under the lamp's tab, down toward the middle, where it runs into the panel's own top bend
    n=edge_n(up);l=np.r_[0,np.cumsum(np.hypot(*np.diff(up,axis=0).T))];h=.05+roof_h(up)*sm(l/3.2)*sm((l[-1]-l-.3)/4.2)
    A+=both(strip(np.c_[up,0*l],np.c_[n,0*l],[Z3]*len(l),lambda i:[(-.95,ROOF-T),(0,ROOF-T,min(.45,(h[i]+T)*.93)),(0,ROOF+float(h[i]))]))
    n=edge_n(dn);l=np.r_[0,np.cumsum(np.hypot(*np.diff(dn,axis=0).T))];g=.31+.5*sm(l/3.0)
    A+=both(strip(np.c_[dn,0*l],np.c_[n,0*l],[Z3]*len(l),lambda i:[(0,ROOF-float(g[i])),(0,ROOF,min(.4,float(g[i])*.92)),(-.9,ROOF)]))
    # ---- upright flange for the weatherstrip
    q=np.vstack([RIM[:0:-1]*(-1,1),RIM]);d=np.gradient(q,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0],0*d[:,0]]            # n: into the gutter
    A.append(strip(np.c_[q,0*q[:,0]],n,[Z3]*len(q),lambda i:[(0,float(ztop(*q[i]))),(0,float(zfl(q[i,0]))-T,.28),(.75,float(zfl(q[i,0]))-T)]))
    for i in(-3,-5,-7):p=(RIM[i]+RIM[i-1])/2;m=edge_n(RIM[::-1])[::-1][i];A+=both(spot((*p,4.4),(-m[0],-m[1],0)))       # welds to the web of the opening's frame
    C.append(box(-2.7,3.9,310,INNER_Y-.02,2,8))                       # room for the striker's loop
    # ---- lamp pockets, driver's side then mirrored
    B=[];S=lambda u,z:np.stack([np.interp(u,WS,WQ[:,0]),np.interp(u,WS,WQ[:,1]),z],-1);u0=ws(41.896);U1=ws(67.6);UE=WS[-1]
    o=poly([(0,FLOOR_L-.05),(UE,FLOOR_L-.05),(UE,-7.6),(UE-.8,-3.6),(UE-2.2,-1.6),(UE-4.4,-.4),(UE-6.4,.9),(UE-8.6,1.3),(U1,ROOF-.05),(0,ROOF-.05)])
    for a,z in SOCKETS:o=o-disc(u0+a,z,2.25,32)
    a,z,w,h=LEAD;o=o-rect(u0+a-w,u0+a+w,z-h,z+h,.4)
    o=o-disc(u0,L0[2]+LAMP['studs'][0][2],.35,18)-disc(ws(LAMP['studs'][1][0]),LAMP['studs'][1][2],.35,18)
    P=Panel(o,S,2.9);P.lines(*[[(u,-13),(u,3.2)] for u in np.r_[WS[1:9],WS[-9:-1]]])
    for a,z in SOCKETS:P.press(rect(u0+a-2.7,u0+a+2.7,z-2.8,z+2.8,2.6),-.35,.42)
    P.press(slot(u0+8.0,u0+9.6,-4.0,.8),-.35,.55);P.press(slot(u0+19.6,u0+21.2,-9.5,-1.0),-.35,.55)
    B.append(P.solid(flip=-1))
    f=[(x,b(x)) for x in(LAMP['x'][0],36,50,60,LAMP['x'][1])];f=[(LAMP['x'][0]-.2,f[0][1])]+f
    g=[(float(cx(s)),float(cy(s))) for s in np.linspace(s_y(b(70.4)+3.4),s_x(57.0),14)]+[(x,float(yc(x))-.42) for x in xs(57,34.2,12)]
    o=poly(f+g);o=o.offset(-.05,JR,2,12)
    P=Panel(o,lambda x,y:np.stack([x,y,0*x+FLOOR_L],-1));pass
    B.append(P.solid())
    x=xs(XC,57,14);B.append(strip(np.stack([x,yc(x)-.28*sm((-13.3+20)/4),0*x],1),[(0,1,0)]*14,[Z3]*14,lambda i:[(0,FLOOR_L-.52),(0,FLOOR_L,.4),(-.6,FLOOR_L)]))
    B.append(weldnut((tb[0],tb[1],ROOF-T),(0,0,-1),.3,.62,.5))
    for x in(38,46.5,55,62):p=on_wall(x);B.append(spot((p[0]+LN[0]*T,p[1]+LN[1]*T,-12.2),LN))
    A+=both(*B)
    # ---- studs, threads, welds
    for s in(1,-1):
        for x,y,z in BEAM_STUDS:A+=[csg.thread((s*x,y-T,z),(s*x,y+2.2,z),.36,.62,'steel',8),paint(rod((s*x,y-T-.12,z),(s*x,y-T+.03,z),.62,8),'zinc')]
        d=np.array(J['rbumper_plate_screw']['dir']);p=np.array((s*PLATE_SCREW[0],PLATE_SCREW[1],PLATE_SCREW[2]))-d*PADLOW;A.append(weldnut(p-d*T,-d,.27,.62,.5));C.append(threaded(p,d,.27,1.1))
        C.append(threaded((s*tb[0],tb[1],ROOF),(0,0,1),.3,1.1))
    for x in np.arange(-24,25,12):A.append(spot((x,yo,-23.1),(0,-1,0)))
    for z in np.arange(-19,2,6.5):A+=both(spot((31.0,float(Yout(31.,z))-T,z),(0,-1,0)))
    for x in np.arange(-54,55,18.0):A.append(spot((x,float(yc(x))-1.05,-36.5+T),(0,0,1)))
    A.append(plug((48.5,float(yc(48.5))-.38,-17.3),(-.27,.96,0),1.0));A.append(plug((-48.5,float(yc(48.5))-.38,-17.3),(.27,.96,0),1.0))
    for s in(1,-1):C.append(box(s*31.4,s*36.0,314,RAIL_PLATE_Y-.45,-37,-36));A.append(spot((s*(XC-.9),float(Yout(33.,-11.))-T,-14),(0,-1,0)))
    C.append(rod((PIPE[0],300,PIPE[1]),(PIPE[0],330,PIPE[1]),PIPE[2],32))
    p,d=map(np.array,ANTENNA);C+=[rod(p-d*11,p-d*1,1.0,24),rod(p-d*2.2,p+d*1.0,1.35,24)]      # way for the antenna's lead, room for its nut
    if '-v' in sys.argv:print([a.num_tri() for a in A],'cut',[c.num_tri() for c in C])
    return one(cut(union(A),C).simplify(SIMP),'end panel')
# ================================================================ lower rear corner, driver's side
def lip_z(y):return float(np.interp(y,[273,276,279,282,285,288,291],[-12.77,-12.72,-12.55,-12.38,-12.18,-11.88,-11.66]))       # upper face of the fender's lower return, measured
def lip_x(y):return float(np.interp(y,[273,276,279,282,285,288,291],[77.9,77.5,77.3,76.8,76.0,75.3,74.0]))                      # its inner edge
def corner():
    A=[];C=[];SA=s_x(55.7);S0=s_x(57.0);SF=s_y(278.6);RO=ARCH_R+T
    ay=lambda z:RY+math.sqrt(RO*RO-(z-RZ)**2);ab=np.array(J['rbumper_arch_bolt']['dir']);ap=np.array(ARCH_BOLT);sn=np.array(SNAP);N=-np.array(J['rbumper_snap.body']['dir'])
    fy=lambda z:ap[1]-(z-ap[2])*ab[2]/ab[1]                           # front face of the tab for the arch bolt
    i=int(np.argmin(np.hypot(_fx-sn[0],_fy-sn[1])));ss=float(_s[i])
    def Sf(s,z):
        c=np.stack([cx(s),cy(s)],-1);n=cn(s);h=-T*1.02*(1-sm((s-S0)/.7))
        num=(sn[0]-c[...,0])*N[0]+(sn[1]-c[...,1])*N[1]+(sn[2]-z)*N[2];r=np.hypot(s-ss,z-sn[2]);h=h+np.clip(num/(n[...,0]*N[0]+n[...,1]*N[1]),0,8)*(1-sm((r-1.75)/4.3))
        return np.concatenate([c+n*h[...,None],np.asarray(z,float)[...,None]],-1)
    zt=FLOOR_L-T;zl=SIDE_POCKET['z']
    # wall outline in (length, z)
    top=[(s_y(y),lip_z(y)-.45) for y in(288.1,285,282,279,277.0)]
    arc=[(s_y(ay(z)+.45),z) for z in np.linspace(-22.5,zl+T+.12,9)]
    o=poly([(SA,-46.1),(SA,zt-.4),(s_y(288.6),zt-.4)]+top+arc+[(s_y(ay(zl)+.45),zl-1.6),(s_y(fy(-35.0)+.02),zl-2.1),(s_y(fy(-46.0)+.02),-46.1)])
    o=o.offset(-.5,JR,2,16).offset(.5,JR,2,16)
    o=o-disc(ss,sn[2],.7,16);P=Panel(o,Sf,2.9);P.lines(*[disc(ss,sn[2],r,28).to_polygons()[0].tolist()+[disc(ss,sn[2],r,28).to_polygons()[0].tolist()[0]] for r in(1.75,2.7,3.8,5.0,6.05)],[(S0,-46),(S0,-13.6)],[(S0+.35,-46),(S0+.35,-13.6)],[(S0+.7,-46),(S0+.7,-13.6)])
    a=S0+1.6;P.press(slot(a,ss-7.0,-18.2,-16.4),.5,.65);P.press(slot(a,ss-7.0,-22.6,-20.8),.5,.65);P.press(slot(a,s_y(284.5),-29.3,-27.5),.5,.65)
    P.press(slot(a,s_y(282.5),-38.0,-36.2),.5,.65);P.press(slot(a,s_y(282.5),-42.4,-40.6),.5,.65)
    for y in(288.8,284.4):P.press(slot(s_y(y)-.85,s_y(y)+.85,-24.8,-15.0),.45,.6)
    A.append(P.solid(flip=-1))
    line=lambda s0,s1,n,off=0.:(lambda s:(np.c_[cx(s),cy(s),0*s]+np.c_[cn(s),0*s]*off,np.c_[cn(s),0*s],[Z3]*n))(np.linspace(s0,s1,n))
    # top flange under the lamp pocket, inward; lap to the end panel's inner side
    p,e,f=line(SA,s_y(288.7),15);sv=np.linspace(SA,s_y(288.7),15);hh=lambda i:-T*1.02*(1-float(sm((sv[i]-S0)/.7)))
    A.append(strip(p,e,f,lambda i:[(hh(i),zt-.42),(hh(i),zt,.38),(hh(i)-1.5,zt)]))
    # bottom flange, inward
    p,e,f=line(SA,s_y(280.2),22);sb=np.linspace(SA,s_y(280.2),22);hb=lambda i:-T*1.02*(1-float(sm((sb[i]-S0)/.7)))
    A.append(strip(p,e,f,lambda i:[(hb(i)-1.3,-46.5),(hb(i),-46.5,.4),(hb(i),-46.08)]))
    # shelf out to the fender's lower return, lies on it
    y=np.linspace(277.2,288.0,10);q=[(cx(s_y(v)),v,lip_z(v)) for v in y];A.append(strip(q,[(1,0,0)]*10,[Z3]*10,lambda i:[(0,-.47),(0,0,.32),(lip_x(y[i])+1.0-q[i][0],0)][::1],t=T))
    # angle for the edge of the trunk floor's side pocket
    zp=zl-T;p,e,f=line(S0+.9,s_y(276.6),19,-T+.02);A.append(strip(p,e,f,lambda i:[(0,zp-1.35),(0,zp,.3),(-1.5,zp)]))
    # flange on the wheelhouse, bent inward along the arch
    z=np.linspace(-22.6,zl+T+.02,10);c=[(72.95,RY,RZ)]*10;e=[(0,(ay(v)-RY)/RO,(v-RZ)/RO) for v in z];A.append(strip(c,e,[(1,0,0)]*10,lambda i:[(RO+.62,0),(RO,0,.32),(RO,-1.5)][::1],t=T))
    # tab for the arch bolt: turned outward
    z=np.array([-46.4,-44,-41.5,-39,-36.8,-35.4]);w=[76.85,76.95,76.9,76.2,74.6,73.6];A.append(strip([(0,fy(v),v) for v in z],[(1,0,0)]*6,[(0,1,0)]*6,lambda i:[(72.3,1.6),(72.3,0,.4),(w[i],0)][::1],t=T))
    A.append(weldnut(ap-ab*T,-ab,.27,.62,.55));C.append(threaded(ap,ab,.27,1.1))
    # tab for the lower bolt
    lb=np.array(LOW_BOLT);ld=np.array(J['rbumper_low_bolt']['dir']);sl=float(_s[int(np.argmin(np.hypot(_fx-lb[0],_fy-lb[1])))]);n=cn(np.array(sl));foot=np.array((cx(sl),cy(sl)));L=float((lb[:2]-foot)@n)
    e=np.array((n[0],n[1],0.));e-=ld*(e@ld);e/=np.linalg.norm(e);tt=np.cross(e,ld);ro=float(lb[2]+45.0);k=np.linspace(-1.35,1.35,5);R0=-T-.0
    def tab(i):return [(-L-T-.02,2.9),(-L-T-.02,0,.4),(-.2+1.35*math.sqrt(max(0,1-(k[i]/1.36)**2))-.42,0)]
    # upright leg against the wall's inner face, foot below the wall's edge and out to the bolt
    A.append(strip([lb+tt*v*1.0 for v in k],[e]*5,[-ld]*5,tab,t=T))
    A.append(weldnut(lb-ld*T,-ld,.27,.62,.55));C.append(threaded(lb,ld,.27,1.1))
    # welds
    for s in np.linspace(S0+3,s_y(290),4):
        c=np.array((cx(s),cy(s)))-cn(np.array(s))*.95;A.append(spot((*c,zt-T),(0,0,-1)))
        c=np.array((cx(s),cy(s)))-cn(np.array(s))*1.0;A.append(spot((*c,zp-T),(0,0,-1)))
    for v in(279,281.5,284,286.5):A.append(spot((lip_x(v)+.45,v,lip_z(v)+T),(0,0,1)))
    for v in(-17,-25,-34):s=SA+.6;p=np.array((cx(s),cy(s)))-cn(np.array(s))*2*T;A.append(spot((*p,v),(*-cn(np.array(s)),0)))
    s=s_y(293.6);p=np.array((cx(s),cy(s)));C.append(rod((*(p-cn(np.array(s))*2),-34.9+.0),(*(p+cn(np.array(s))*2),-34.9),.9,20)) if 0 else None
    if '-v' in sys.argv:print([a.num_tri() for a in A],'cut',[c.num_tri() for c in C if c is not None])
    return one(cut(union(A),[c for c in C if c is not None]).simplify(SIMP),'corner')
# ================================================================ frame round the trunk opening
ZSH=ROOF                                                              # the rail's foot lies on the lamp pocket's roof
HT_=.78                                                               # height of the closed toe
def frame():
    f=os.path.expanduser('~/rb/w/exterior.blend');N=['rear_fender','rear_deck'];U=[]
    with bpy.data.libraries.load(f) as(a,b):b.objects=N
    for o in b.objects:U.append(BVHTree.FromPolygons([o.matrix_basis@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]))
    def under(x,y,z0=4.0):
        "underside of the gutter at x,y"
        r=[h[0].z for h in(t.ray_cast(V((float(x),float(y),float(z0))),V((0,0,1))) for t in U) if h[0]];return min(r) if r else np.nan
    mid=[(0,256.75),(10,256.55),(20,255.95),(30,255.05),(38,254.0),(44,253.15)];x=np.linspace(0,46.6,17);q=np.stack([x,PC(*np.array(mid+[(47.5,252.35)]).T)(x)],1)
    k=arcs([tuple(q[-1]),(48.55,252.0,1.3),(48.65,256.0)],6)[1:];ye=RIM[-1,1]-.1;v=np.linspace(257.5,ye,17);sd=np.stack([np.interp(v,[256,300,312],[48.65,48.5,48.55]),v],1);q=np.vstack([q,k,sd]);ne=len(q)
    # behind y 301.8 the web turns inboard with the weatherstrip flange of the end panel and lies on its outer face, while the rail runs down to a closed toe on the lamp roof
    r=RIM[::-1];m=edge_n(r);r=r+m*1.01;u=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))];LT_=7.2;v=np.linspace(0,LT_,11)[1:];tail=np.stack([PC(u,r[:,0])(v),PC(u,r[:,1])(v)],1);q=np.vstack([q,tail])
    d=np.gradient(q,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[d[:,1],-d[:,0]]                                        # n: away from the opening
    FL=FLANGE(400)[:,:2];tn=np.gradient(FL,axis=0);tn/=np.hypot(*tn.T)[:,None];nn=np.c_[-tn[:,1],tn[:,0]];nn*=np.sign(nn[:,1:2]);FB=FL+nn*T      # back of the bulkhead's flange
    Zm=[];K=[];W=[];D=[]
    from scipy.ndimage import gaussian_filter1d as gf
    for (x,y),m in zip(q[:ne],n):
        g=[(a,under(x+m[0]*a,y+m[1]*a,2.2 if y>306 else 6.0)) for a in np.linspace(-.6,.6,7)];g=[(a,z) for a,z in g if z==z and z<13.2];a=np.array(g)
        k=np.polyfit(a[:,0],a[:,1],1) if len(a)>3 else (np.nan,np.nan);Zm.append(k[1]);K.append(k[0])
    Zm,K=np.array(Zm),np.array(K);ok=~np.isnan(Zm);i=np.arange(ne);print('stations without gutter',q[:ne][~ok].round(1).tolist());Zm=np.interp(i,i[ok],Zm[ok]);K=np.interp(i,i[ok],K[ok]);K=gf(K,1.0)
    e=1-sm(v/LT_);Zm=np.r_[Zm,ZSH+HT_+(Zm[-1]-ZSH-HT_)*e];K=np.r_[K,K[-1]*e]
    for j,((x,y),m) in enumerate(zip(q,n)):
        a=np.linspace(1,12,1101);p=q[j]+m*a[:,None];w=a[int(np.argmin([np.hypot(*(FB-r).T).min() for r in p[::10]]))*10] if x<41 and y<258 else 2.0;W.append(w)
        sh=float(np.interp(x,FLANGE(60)[::-1,0],FLANGE(60)[::-1,2]))-.8 if y<258 else np.nan;dd=max(2.0,Zm[j]-sh) if y<258 else 2.6;t=sm((y-291)/9.5);D.append(dd*(1-t)+(Zm[j]-ZSH)*t)
    D=np.array(D);s=q[:,1]<258;D[s]=np.where(q[s,0]>41,np.interp(q[s,1],[250,258],[2.6,2.6]),D[s]);W=np.array(W)
    W[ne:]=2.0-1.35*sm(v/LT_);P=np.c_[q,Zm-.015*(q[:,1]<ye)]
    lay=sm((q[:,1]-293.5)/7)*math.pi/2                                  # the edge of the foot turns from hanging down to lying flat on the lamp roof
    def prof(i):
        k=K[i];w=W[i];b=.75;lip=[(w-T,-D[i]-1.45)] if q[i,1]<258 and q[i,0]<41 else [(w,-D[i]-.9)]
        z0=k*.8;zi=-k*b;w-=T if len(lip)and q[i,1]<258 and q[i,0]<41 else 0;
        if q[i,1]>258:
            c=np.array((w,-D[i]));d=np.array((math.sin(lay[i]),-math.cos(lay[i])));p1=c-(.3,0);p3=c+d*.3;h=D[i]-k*b;return [tuple(a) for a in arcs([(.8,z0),(-b,zi,min(.35,h*.42)),(-b,-D[i],min(.4,h*.42)),tuple(p1)],2)]+[tuple(c*.5+(p1+p3)*.25),tuple(p3),tuple(c+d*(.9-.35*max(0,(i-ne+1)/10)))]
        return [(.8,z0),(-b,zi,.35),(-b,-D[i],.4),(w,-D[i],.3)]+lip
    g=strip(P,np.c_[n,0*n[:,0]],[Z3]*len(q),prof,t=T,k=2)              # thickness inward: below the gutter, inside the rail
    C=[box(39.6,46.75,244,259,2,12.02),box(40,60,294,320,-5,ROOF)]                                # the hinge arms pass here
    for v in(262,272,282):C.append(rod((49.4,v,2),(49.4,v,float(np.interp(v,q[30:,1],Zm[30:]))-1.2),.65,10))
    for v in(267,277,287):C.append(rod((40,v,float(np.interp(v,q[30:,1],Zm[30:]))-1.75),(48.6,v,float(np.interp(v,q[30:,1],Zm[30:]))-1.75),.55,10))
    g=cut(g,C);A=[g]
    for j in range(1,len(q),7):
        if q[j,0]<40 and q[j,1]<258:p=np.array((*(q[j]+n[j]*(W[j]-T)),Zm[j]-D[j]-.95));A.append(spot(p,(*-n[j],0)))
    # closed toe and the welded tab behind it
    e=len(q)-1;at=lambda i,a,z:(*(q[i]+n[i]*a),z);A.append(M.hull_points(np.array([at(i,a,z) for i in(e-1,e) for a,z in((-.55,ZSH+.02),(.8,ZSH+.02),(.8,Zm[i]-.03),(-.55,Zm[i]-.03))])))
    d=np.array((-n[e][1],n[e][0]));d*=np.sign((q[e]-q[e-1])@d);w=float(W[e])+.55;c=poly([tuple(q[e]+n[e]*a+d*l) for a,l in((-.74,-.6),(-.74,1.5),(w,1.5),(w,-.6))]).offset(-.4,JR,2,16).offset(.4,JR,2,16)
    A.append(M.extrude(c,T).translate((0,0,ZSH)))
    for i in(ne+1,ne+4,ne+7):A.append(spot(at(i,W[i]+.1,ZSH+T),(0,0,1)))
    A.append(spot((*(q[e]+n[e]*.2+d*.85),ZSH+T),(0,0,1)))
    g=union(A);g=union([g,g.mirror((1,0,0))]);return one(g.simplify(SIMP),'frame')
def even(o,L=2.99,flat=.003):
    """regular triangles on the flat fields instead of slivers: turn edges there until every field is a Delaunay net, halve what is too long, turn again"""
    import bmesh
    from bmesh.utils import edge_split,face_split,edge_rotate
    bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.faces)
    def bad(e):
        if len(e.link_faces)!=2:return False
        f,g=e.link_faces
        if f.material_index!=g.material_index:return False
        a,b=e.verts;c=next(v for v in f.verts if v not in e.verts);d=next(v for v in g.verts if v not in e.verts);A_,B,C,D=a.co,b.co,c.co,d.co
        n1=(B-A_).cross(C-A_);n2=(D-A_).cross(B-A_);n=n1 if n1.length>n2.length else n2;q=n.length
        if q<1e-9:return False
        n=n/q
        if abs((C-A_).dot(n))>flat or abs((D-A_).dot(n))>flat or n1.dot(n2)<-1e-12 and min(n1.length,n2.length)>1e-3:return False
        if (A_-C).angle(B-C,3.1415)+(A_-D).angle(B-D,3.1415)<math.pi+2e-3:return False
        s=1 if n1.dot(n)>0 or n2.dot(n)>0 else -1
        u=(D-C).cross(A_-C).dot(n);w=(D-C).cross(B-C).dot(n)
        return u*w<0 and min(abs(u),abs(w))>1e-5 and not any(d in x.verts for x in c.link_edges)          # the four points stand convex
    def turn(E):
        E=list(E);k=0;inq=set(E)
        while E and k<400000:
            e=E.pop();inq.discard(e);k+=1
            if e.is_valid and bad(e):
                e2=edge_rotate(e,True)
                if e2 is None:continue
                for f in e2.link_faces:
                    for x in f.edges:
                        if x is not e2 and x not in inq:inq.add(x);E.append(x)
    turn(bm.edges)
    # points of an even net inside the flat fields, L*.46 from their rims
    from mathutils.kdtree import KDTree
    def halve(e,q=.5):
        Q=[(f,next(v for v in f.verts if v not in e.verts)) for f in e.link_faces];e1,v=edge_split(e,e.verts[0],q)
        for f,w in Q:face_split(f,v,w)
        return v
    # the rims of the fields first, in equal steps
    new=[];isrim=lambda e:len(e.link_faces)!=2 or e.link_faces[0].material_index!=e.link_faces[1].material_index or e.link_faces[0].normal.dot(e.link_faces[1].normal)<1-1e-4
    bm.normal_update()
    for e in [e for e in bm.edges if e.calc_length()>L and isrim(e)]:
        a,b=e.verts;k=math.ceil(e.calc_length()/(L-.12));B0=b.co.copy();A0=a.co.copy()
        for i in range(1,k):
            e=next(x for x in a.link_edges if x.other_vert(a) is b);v=halve(e);v.co=A0.lerp(B0,i/k);new+=[x for f in v.link_faces for x in f.edges];a=v
    turn(dict.fromkeys(e for e in new if e.is_valid))
    bm.normal_update();rim=[]
    for e in bm.edges:
        if isrim(e):
            a,b=e.verts[0].co,e.verts[1].co;k=int((a-b).length/.5)+1;rim+=[a.lerp(b,i/k) for i in range(k+1)]
    kd=KDTree(len(rim))
    for i,p in enumerate(rim):kd.insert(p,i)
    kd.balance();H=L*.98;W=H*math.sqrt(.75);todo=[]
    for f in bm.faces:
        if f.calc_area()<.3:continue
        n=f.normal;i=max(range(3),key=lambda i:abs(n[i]));u,v=(i+1)%3,(i+2)%3;P=[w.co for w in f.verts];c=P[0];lo=[min(p[q] for p in P) for q in(u,v)];hi=[max(p[q] for p in P) for q in(u,v)];L_=[]
        for j in range(math.floor(lo[1]/W),math.ceil(hi[1]/W)+1):
            for h in range(math.floor(lo[0]/H)-1,math.ceil(hi[0]/H)+1):
                x=H*(h+.5*(j%2));y=W*j;q=V((0,0,0));q[u]=x;q[v]=y;q[i]=c[i]-((x-c[u])*n[u]+(y-c[v])*n[v])/n[i]
                if all((b-a).cross(q-a).dot(n)>1e-3 for a,b in zip(P,P[1:]+P[:1])) and kd.find(q)[2]>L*.5:L_.append(q)
        if L_:todo.append((f,L_))
    new=[]
    while todo:
        f,L_=todo.pop();n=f.normal.copy();q=L_.pop();r=bmesh.ops.poke(bm,faces=[f]);r['verts'][0].co=q
        for g in r['faces']:
            g.normal_update();new+=g.edges[:];P=[w.co for w in g.verts];m=[p for p in L_ if all((b-a).cross(p-a).dot(n)>=0 for a,b in zip(P,P[1:]+P[:1]))]
            if m:L_=[p for p in L_ if not any(p is k for k in m)];todo.append((g,m))
    turn(dict.fromkeys(e for e in new if e.is_valid))
    for _ in range(40):
        big={e for f in bm.faces for e in [max(f.edges,key=lambda e:e.calc_length())] if e.calc_length()>L};new=[]
        if not big:break
        for e in sorted(big,key=lambda e:-e.calc_length()):
            v=halve(e)
            new+=[x for f in v.link_faces for x in f.edges]
        turn(dict.fromkeys(new))
    bm.normal_update();print(o.name,'triangles',n0,'->',len(bm.faces),'open edges',sum(len(e.link_faces)!=2 for e in bm.edges),'still long',len(big))
    me=o.data;bm.to_mesh(me);bm.free();me.update();me.set_sharp_from_angle(angle=math.radians(35 if o.name=='rear_end_panel' else 40));uv=me.uv_layers[0]
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    # shading: the big flat faces lead, so a bead does not smear into the flat ground beside it
    m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=50;m.mode='FACE_AREA';w=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=w;w.name=o.name
    return o
import json
J=json.load(open(f'{ROOT}/rear/joints/exterior.json'));J=J.get('joints',J)
if __name__=='__main__':
    import time;t=time.time();O=[]
    e=end_panel();print('end panel',e.num_tri(),len(e.decompose()),round(time.time()-t,1));c=corner();print('corner',c.num_tri(),len(c.decompose()),round(time.time()-t,1));f=frame();print('frame',f.num_tri(),len(f.decompose()),round(time.time()-t,1))
    O=[make('rear_end_panel',e,'body',30),make('rear_corner_left',c,'body',30),make('rear_corner_right',c.mirror((1,0,0)),'body',30),make('trunk_opening_frame',f,'body',30)]
    print('triangles',[len(o.data.polygons) for o in O],sum(len(o.data.polygons) for o in O));
    O=[even(o) for o in O]
    for o in O:o['sys']='solids'
    f=f'{ROOT}/rear/out/endpanel.blend';bpy.data.libraries.write(f,set(O),fake_user=True);print('SAVED',f,', '.join(f'{o.name} {len(o.data.polygons)}' for o in O),sum(len(o.data.polygons) for o in O))
