JN={};a_=lambda j,**k:JN.setdefault(j,{**A[j],**k})
for j_,s_ in(('trim.carpet_fasteners.tunnel_f',1),('trim.carpet_fasteners.tunnel_r',-1)):A[j_]=a_(j_,at=[s_*12.3,130,-40.25],note='8 cm further back: at y 122 the console stands .9 away and left no cloth round the fastener')
# ---- floor covering
for j_ in('trim.carpet_fasteners.rear','trim.carpet'):A[j_]=a_(j_,at=[0,195.7,A[j_]['at'][2]],note='behind the end of the console (y 193.3), where it can be seen and reached')
f=at  # (joint reader)
zedge=PI([50,58.5,62,74,82,95],[-26.6,-26.7,-33.2,-42.2,-45.7,-46.2])(np.clip(y,50,95))
a=st(76.5,82.5,y);fs_front=np.minimum(np.where(ax>45,zedge-z,9),69.05-.5*st(73,77,y)-ax)
lim=63.2+.25*st(170.8,174.2,y)+1.9*np.where(x>0,st(175.9,178.4,y),st(170.8,174.2,y))+.25*st(194,197,y)+.3*st(197.5,199.5,y);side_f=fs_front*(1-a)+(lim-ax)*a                      # on the sill under the scuff plate; on ramp and shelf out to the quarter panel, under the foot of its trim
CF=[side_f,np.where(y>191,-32.3-z,9),np.minimum(np.where(y<80,-26.7-z,9),np.maximum(ax-10.4,y-70)),DW-.6+.2*st(62,64,ax)]
FEET=[ptn(f'seat.slide.floor.{n}') for n in('fi','fo','ri','ro')];FH=(2.1,1.95)
for f in FEET:
    for s in(1,-1):CF.append(np.where((z<-44)&(z>-48),rbox(x-s*f[0]-s*.03,y-f[1],*FH,.75),9))
# the center console stands on the tunnel; the cloth ends at its walls, and where these stand higher (on the shelf behind) it runs 1.5 cm in under them
def console():
    """outline of the console where its walls meet the cloth, both sides (they differ)"""
    (_,v,t),=tris(MS+'/jobs/dash/x_dash.blend',('dash_console',));a_=v[t]
    def cut(k,c):
        s=a_[:,:,k]-c;g=(s.min(1)<0)&(s.max(1)>0);s=s[g];q=a_[g];r=[]
        for i in range(3):
            j=(i+1)%3;m=s[:,i]*s[:,j]<0;r.append(q[m,i]+(q[m,j]-q[m,i])*(s[m,i]/(s[m,i]-s[m,j]))[:,None])
        return np.vstack(r)
    Y=np.arange(114.02,193.,.5);S_=[];CL=[]
    for s in(1,-1):
        W=[];Q=[]
        for yy in Y:
            q=cut(1,yy);q=q[q[:,0]*s>2];o=q[q[:,0]*s>(q[:,0]*s).max()-3];q=o[o[:,2]<o[:,2].min()+.9];W.append((q[:,0]*s).max());Q.append(o[o[:,2].argmin()])
        W=gaussian_filter(np.array(W),1.2,mode='nearest');CL.append(gaussian_filter(np.maximum(metal(np.array(Q)),0),1.));X=np.arange(0,W[-1]-.4,.5);E=[]
        for xx in X:
            q=cut(0,s*xx+.013);q=q[(q[:,1]>191)&(q[:,2]<-31.6)];E.append(q[:,1].max() if len(q) else np.nan)
        E=np.array(E);E=np.interp(X,X[~np.isnan(E)],E[~np.isnan(E)]);S_.append(np.vstack([np.stack([s*X,E],1),np.stack([s*W,np.r_[113.65,Y[1:]]],1)[::-1]]));print('console side',s,[(float(round(a)),float(round(b,2))) for a,b in zip(Y[::16],W[::16])],'end',E.max().round(2),E.min().round(2))
    print('wall over the metal',[(float(a),float(b.round(2)),float(c.round(2))) for a,b,c in zip(Y[::10].round(),CL[0][::10],CL[1][::10])]);return np.vstack([S_[0],S_[1][::-1]]),Y,CL
KP,KY,KC=console()
def k_clear(X,Y):return np.where(X>0,np.interp(Y,KY,KC[0]),np.interp(Y,KY,KC[1]))
def k_dist(X,Y):
    """distance from the console's outline, > 0 outside"""
    from scipy.spatial import cKDTree
    q=np.vstack([a+(b-a)*t for a,b in zip(KP,np.roll(KP,-1,0)) for t in np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.1)),endpoint=False)[:,None,None]]).reshape(-1,2);P2=np.stack([X.ravel(),Y.ravel()],1);d=cKDTree(q).query(P2)[0];return np.where(Path(KP).contains_points(P2),-d,d).reshape(X.shape)
KD=k_dist(x,y);CF.append(np.where(z>-46,KD+.08+1.3*st(.3,.62,k_clear(x,y)),9))
CF.append(np.where(x>0,np.maximum(24.9-x,y-84.06),9))                             # driver's footwell: pedal_carpet of the pedal job lies there, up to y 84
HO=dict(x=(13.6,20.4),y=(146.0,164.5),r=1.5)                                     # trim.hbrake_opening, driver's side only
hc=(sum(HO['x'])/2,sum(HO['y'])/2);OP=np.where(z>-46,rbox(x-hc[0],y-hc[1],np.ptp(HO['x'])/2,np.ptp(HO['y'])/2,HO['r']),9);CF.append(OP)
for hx in(57.2,61.0):
    for hz in(-44.5,-40.3):CF.append(np.where(y<68,np.hypot(x-hx,z-hz)-.5,9))
CJ=['trim.carpet_fasteners.'+n for n in('tunnel_f','tunnel_r','rear')];CF.append(ball(CJ,.42))
CF.append(np.where((x<0)&(z>-46),np.hypot(x+21.8,y-191.5)-2.0,9))             # floor grommet of the battery cable
CB=np.array([(-34.6,195.9),(-36.6,196.3),(-40,196.5),(-43.5,196.0),(-47.0,195.7),(-50,195.8),(-53,196.8)])      # battery cable: lies on the shelf, its two clips go through the cloth
for a_c in((-36.63,196.29),(-47.01,195.55)):CF.append(np.where((x<0)&(z>-46),np.hypot(x-a_c[0],y-a_c[1])-.72,9))
def cable(p):
    """1 under the battery cable, where the cloth is pressed flat"""
    from shapely import distance,points,LineString as LS
    return (1-st(1.3,2.7,distance(points(p[:,0],p[:,1]),LS(CB))))*(p[:,2]>-36)
F=smin(CF)
def zones(p):
    """how much a point lies on: sill top, tunnel, beams, front floor"""
    ax,y,z=np.abs(p[:,0]),p[:,1],p[:,2];return st(61.6,62.9,ax)*st(-49.5,-47.9,z)*(1-st(172,178,y))*st(74,80,y),(1-st(25.6,27.5,ax))*st(-50,-44,z)*(1-st(173,180,y)),beam(y)*st(-51,-47.5,z)*st(25.5,27,ax),1-st(76,86,y)
def bead(p):
    """height of the pressed beads over the flat floor: the pile gives way there, so its upper side stays level"""
    return np.clip(p[:,2]-Z0,0,1.0)*(1-st(1.5,2.2,p[:,2]-Z0))*(1-st(60.8,61.8,np.abs(p[:,0])))
def c_lift(p,e):
    sl,tu,be,_=zones(p);o=np.where((np.abs(p[:,0])>40)|(p[:,1]<90),1,.5);return .025+.05*np.exp(-(e/2.5)**2)*np.clip(wav(p*1.7)+.4,0,1.5)*o*(1-dimple(p,CJ,4))*(1-sl)*(1-be)*(1-tu)
def flat(p):sl,tu,be,f=zones(p);return np.maximum(1.10-.93*bead(p)+.02*wav(p*.8),.42)
def c_thick(p,e):
    sl,tu,be,f=zones(p);t=flat(p);t=t*(1-tu)+(.9+.03*wav(p*.8))*tu;t=t*(1-be)+.72*be
    t=t-(.20-.12*be)*np.exp(-(e/1.1)**2);t=t*(1-sl)+.5*sl;q=1-st(3,6,np.hypot(p[:,0]-59,(p[:,1]-71)*1.3));t=t*(1-q)+np.minimum(t,.62)*q
    o=np.where(p[:,2]>-46,rbox(p[:,0]-hc[0],p[:,1]-hc[1],np.ptp(HO['x'])/2,np.ptp(HO['y'])/2,HO['r']),9);h=1-st(.22,.75,o);h2=(p[:,0]<HO['x'][0]+.6)*st(147,148.6,p[:,1])*(1-st(164.2,165.6,p[:,1]))
    t=t*(1-h)+.42*h;t=np.minimum(t,np.where(h2>0,.36+.49*st(.1,1.1,o)+(1-h2)*.5,9))      # pressed flat round the lever: bracket and cable pass over it
    kc=k_clear(p[:,0],p[:,1]);u=(1-st(.1,.5,k_dist(p[:,0],p[:,1])))*st(.28,.4,kc)*(p[:,2]>-46);t=t*(1-u)+np.minimum(t,np.maximum(kc-.13-.16*st(189,191,p[:,1]),.3))*u      # pressed under the walls of the console
    w=cable(p);t=t*(1-w)+np.minimum(t,.42)*w
    d=dimple(p,CJ);return t*(1-d)+np.minimum(t,.56)*d
def c_top(p):return c_lift(p,np.full(len(p),30.))+flat(p)
car,LC=sheet('trim_carpet',F,c_lift,c_thick,'carpetpile','carpetback',fine=1.5,coarse=2.8,cvt=.27,hi=1.8,lo=.45,back=2.8,ub=1.55,fit=True,ease=9,dense=[
    (lambda X:(X[:,1]>64)&(X[:,1]<=77.8)&(X[:,2]<-53),0,1.05),(lambda X:(X[:,1]>77.8)&(X[:,1]<83)&(X[:,2]<-52.5),1.0,.9),
    (lambda X:(beam(X[:,1])>.01)&(X[:,2]>-49)&(np.abs(X[:,0])>25.5)&(np.abs(X[:,0])<62.5),1.15,.85),(lambda X:np.min([np.linalg.norm(X-ptn(j),axis=1) for j in CJ],0)<2.9,.6,.8),(lambda X:cable(X)>.02,.6,.8),(lambda X:np.hypot(X[:,0]+21.8,X[:,1]-191.5)<3.4,.6,.8)])
def onsurf(pts,h):
    q=proj(np.array(pts,float),6);return q+grads(q)*h
# serged edges: parking brake opening, cutouts round the eight seat feet; the two sewn slits beside the lever (photo 059)
def loop_at(c,tol=2):
    l=[l for l in LC if len(l)<200 and np.abs((P_(l).min(0)+P_(l).max(0))[:2]/2-np.array(c)[:2]).max()<tol and np.ptp(P_(l)[:,0])<9];assert len(l)==1,(c,len(l));return l[0]
def bound(c,r):
    l=loop_at(c);q=P_(l);e=np.zeros(len(q));t=c_thick(q,e)+c_lift(q,e);N=grad(q);t=np.minimum(t,np.where(np.abs(q[:,0]-HO['x'][0])<.5,.36,9));return cord('c',q+N*(t*.62)[:,None],r,'binding',closed_=True,seg=6,step=.55,tw_=.07)
ex=[bound(hc,.22)]+[bound((s*f[0],f[1]),.31) for f in FEET for s in(1,-1)]
for yy in(143.4,167.2):
    x0=10.95 if yy>160 else 10.2;pts=[(x0+(23.4-x0)*t,yy+.45*math.sin(2.2*t),-37.6-5*t) for t in np.linspace(0,1,14)];q=proj(np.array(pts,float),6);h_=c_lift(q,np.full(len(q),9.))+c_thick(q,np.full(len(q),9.))+.06;ex.append(cord('c',onsurf(pts,h_[:,None]),.3,'binding',seg=6,step=.4,tw_=.1))
# four tabs A: stiff tongues under the scuff plates (manual 4530); thin, the cabin harness lies on them
TA=[106,160]
def tab(s,yc):
    g=lambda X,Y,Z:V((s*X,yc+Y,Z));out=[];w=3.6;pr=[(62.75,SILL+.17),(63.0,SILL+.13),(63.3,SILL+.05),(63.7,SILL),(65.8,SILL)];sl=[-w,-2.5,-1.1,1.1,2.5,w];vs=[];fs=[]
    for X,Z in pr:
        for t in(0,.1):vs+=[g(X,Y_*(1-.0),Z+t) for Y_ in sl]
    m_=len(sl);ix=lambda i,t,j:(i*2+t)*m_+j;hole={(3,1),(3,3)}
    K=len(pr)
    for i in range(K-1):
        for j in range(m_-1):
            if (i,j) in hole:
                for (p1,p2) in(((i,j),(i,j+1)),((i,j+1),(i+1,j+1)),((i+1,j+1),(i+1,j)),((i+1,j),(i,j))):fs.append((ix(p1[0],0,p1[1]),ix(p2[0],0,p2[1]),ix(p2[0],1,p2[1]),ix(p1[0],1,p1[1])))
                continue
            fs+=[(ix(i,1,j),ix(i,1,j+1),ix(i+1,1,j+1),ix(i+1,1,j)),(ix(i,0,j),ix(i+1,0,j),ix(i+1,0,j+1),ix(i,0,j+1))]
        for j in(0,m_-1):fs.append((ix(i,0,j),ix(i,1,j),ix(i+1,1,j),ix(i+1,0,j)))
    for i in(0,K-1):
        for j in range(m_-1):fs.append((ix(i,0,j),ix(i,0,j+1),ix(i,1,j+1),ix(i,1,j)))
    o=obj('t',vs,fs,'clipblk',False);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return fin(o,.05,1)
ex+=[tab(s,yc) for s in(1,-1) for yc in TA]
print('extras',[len(q.data.polygons) for q in ex]);car=join('trim_carpet',[car]+ex)
def origin(o,p):o.data.transform(Matrix.Translation(-V(p)));o.location=V(p);return o
origin(car,at('trim.carpet'))
# ---- fasteners
def cross(p,d,r,h):
    """crosshead recess: a dark cross sunk between raised lips"""
    x_,y_,z_=frame(d);R=Matrix((x_,y_,z_)).transposed();w=r*.26;pt=[(w,w),(r,w),(r,-w),(w,-w),(w,-r),(-w,-r),(-w,-w),(-r,-w),(-r,w),(-w,w),(-w,r),(w,r)];return pt,R
def recessed(n,p,d,ro,rr,h,dep,m):
    """flat screw top of radius ro at height h with a real cross-shaped recess"""
    pt,R=cross(p,d,rr,h);k=len(pt);vs=[];S_=24;ring=[(ro*math.cos(2*math.pi*i/S_),ro*math.sin(2*math.pi*i/S_)) for i in range(S_)];V2=__import__('mathutils').Vector
    al=ring+pt;ov,_,of,_,_,_=delaunay_2d_cdt([V2(q) for q in al],[(i,(i+1)%S_) for i in range(S_)]+[(S_+i,S_+(i+1)%k) for i in range(k)],[],0,1e-6)
    pa=Path(np.array(pt+[pt[0]]));fs=[tuple(f) for f in of if not pa.contains_point(tuple(sum((V2(ov[i]) for i in f),V2((0,0)))/3))];vs=[V(p)+R@V((q[0],q[1],h)) for q in al]
    b=len(vs);vs+=[V(p)+R@V((q[0]*.8,q[1]*.8,h-dep)) for q in pt];fs+=[(S_+i,S_+(i+1)%k,b+(i+1)%k,b+i) for i in range(k)]+[tuple(range(b,b+k))]
    o=obj(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    if sum((f.normal.dot(V(d)) for f in bm.faces if abs(f.normal.dot(V(d)))>.9))<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data);bm.free();sm(o,30);return o
def rivet(j,seat,head=1.2):
    """push rivet with a screw pin: flanged head, pin with cross recess, split ribbed shank. seat: top of the pressed cloth over the metal"""
    p=at(j);d=axis(j);a=[]
    a.append(lathe('f',[(.52,seat+.36),(.60,seat+.36),(.66,seat+.31),(.70,seat+.23),(head*.86,seat+.17),(head*.97,seat+.09),(head,seat+.02),(head*.97,seat-.05),(.36,seat-.05)],p,d,'clipblk',24))
    a.append(lathe('f',[(.52,seat+.36),(.52,seat+.27),(.47,seat+.27),(.47,seat+.36)],p,d,'clipblk',24));a.append(recessed('f',p,d,.47,.27,seat+.36,.2,'clipblk'))
    pr=[(.36,seat-.04)]
    for i in range(4):h=-.12-.3*i;pr+=[(.34,h+.04),(.41-.025*i,h-.05),(.31-.02*i,h-.22)]
    k=.5 if j==CJ[2] else 1                      # rear one: short shank, the charcoal canister hangs right under the shelf
    a.append(lathe('f',[(q,h*k if h<0 else h) for q,h in pr+[(.16,-1.5),(0,-1.56)]],p,d,'clipblk',10));return a
cj=[];origin_f=at(CJ[2])
for j in CJ:
    u=grad(ptn(j)[None])[0];cj+=rivet(j,.84 if j==CJ[2] else .67)
fst=origin(join('trim_carpet_fasteners',cj),origin_f)
# ---- rear end mat (manual 4513): butts on the floor covering, cut out round the tunnel, notched lower corners, tabs along the top edge
ZS_=f3.z+.33                                                                   # stands in the pile of the floor covering
wing=rmin(ax-54.93,rmax(ax-64.7-.05*np.clip(z+32,0,4),z+27.0,.8),1.0)                                # below the floor of the belt tower it reaches out to the quarter trim
topz=-14.75-1.0*sum(np.exp(-(((x-c)/2.3)**4)) for c in(-36,-12,12,36))
MJ=[f'trim.rear_mat_fasteners.{n}' for n in('u1','u2','u3','u4','u5','l1','l2')]
MF=smin([1.1-DW,-wing,topz-z,ball(MJ,.42),z-ZS_,y-197])
def m_thick(p,e):
    t=.66+.03*wav(p);t=t-.1*np.exp(-(e/1.0)**2);d=dimple(p,MJ,2.1);return t*(1-d)+.42*d
rm,LR=sheet('trim_rear_mat',MF,lambda p,e:.02+.1*np.exp(-(e/2.6)**2)*np.clip(wav(p*1.4)+.3,0,2)*(1-dimple(p,MJ,4)),m_thick,'carpetpile','carpetback',fine=1.6,coarse=2.8,hi=2.4,back=2.9,plane=RM.y)
origin(rm,RM)
def button(j,seat):
    """round push button of the mat: domed head with a shallow ring, fir-tree shank"""
    p=at(j);d=V(grad(ptn(j)[None])[0]);a_(j,dir=[round(c,3) for c in d]);h=1.05
    a=[lathe('f',[(0,seat+.20),(.28,seat+.205),(.42,seat+.21),(.50,seat+.26),(.62,seat+.27),(.80,seat+.22),(.96,seat+.12),(h,seat+.01),(.98,seat-.05),(.36,seat-.05)],p,d,'clipblk',16)]
    pr=[(.36,seat-.04)]
    for i in range(4):q=-.1-.28*i;pr+=[(.2,q+.02),(.40-.03*i,q-.03),(.2,q-.19)]
    k=.65 if '.l' in j else 1                    # lower ones: fuel vapor chamber behind the wall
    a.append(lathe('f',[(q,h*k if h<0 else h) for q,h in pr+[(.12,-1.3),(0,-1.36)]],p,d,'clipblk',6));return a
rf=origin(join('trim_rear_mat_fasteners',[q for j in MJ for q in button(j,.44)]),at(MJ[2]))
# ---- loose floor mats
CT=1.2   # joint trim.floor_mat: this high over the metal
from scipy.spatial import cKDTree
CT_=np.array([car.matrix_basis@v.co for v in car.data.vertices]);(_,pc,pt),=tris(MS+'/jobs/pedals/x_pedals.blend',('pedal_carpet',));pc=points(pc,pt,.4);CT_=np.vstack([CT_,pc]);CT_=CT_[(CT_[:,2]<-51.5)&(CT_[:,1]<97)];CK=cKDTree(CT_[:,:2])
def mlift(p,e):
    y=p[:,1];q=st(65,69.5,y);zm=Z0+CT-.02+.2*(1-st(83,92,y));h=1.17*(1-q)+(zm-p[:,2])*q
    n=np.zeros(len(p));k=np.where((y>67)&(y<95)&(p[:,2]<-50))[0]              # rides on the highest pile within 2 cm: over the beads and the welded lip at y 80
    if len(k):
        o=[(0,0),(.8,0),(-.8,0),(0,.8),(0,-.8)];n[k]=sum(np.array([CT_[i,2].max() if len(i) else -99 for i in CK.query_ball_point(p[k,:2]+d,1.7)]) for d in o)/5+.1+.22*(p[k,0]>0)-p[k,2]
    return np.where(n>0,np.maximum(h,n),h)+.1*np.exp(-(e/3.5)**2)*np.clip(wav(p*1.3+3),0,1.5)
MT=.5
def hem(L,m,w=.42):
    """binding tape folded round the edge: rounded bead, laid over the edge of the cloth"""
    out=[]
    for l in L:
        l=thin(l,.4,2.2,.4);lin=inset(l,.75,[l]);X=P_(l);N=grads(X);e=np.zeros(len(l));T=np.roll(X,-1,0)-np.roll(X,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);I=P_(lin)-X;I-=T*(I*T).sum(1,keepdims=True);I/=np.linalg.norm(I,axis=1,keepdims=True)
        B=X+N*mlift(X,e)[:,None];pr=[(.62,MT-.10),(.56,MT+.05),(.36,MT+.10),(.12,MT+.05),(-.06,MT-.10),(-.10,MT*.45),(-.05,.06),(.08,-.0),(.5,-.0)];n=len(l);k=len(pr)
        R=[B+I*a+N*h for a,h in pr];vs=np.stack(R,1);s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(X,-1,0)-X,axis=1))];c=np.r_[0,np.cumsum([math.dist(pr[i],pr[i+1]) for i in range(k-1)])]
        vv=np.concatenate([vs,vs[:1]],0).reshape(-1,3);uv=[(c[j]/1.2,s[i]/1.2) for i in range(n+1) for j in range(k)];fs=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n) for j in range(k-1)]
        fs_=np.dot(np.cross(vv[fs[2][1]]-vv[fs[2][0]],vv[fs[2][3]]-vv[fs[2][0]]),N[0])
        if fs_<0:fs=[f[::-1] for f in fs]
        out.append(obj('h',vv,fs,m,uv=uv))
    return out
def mark(c,s,ln=10.6,hh=6.9):
    """brush stroke mark: one stroke drawn with a changing width, then cut out as raised embroidery. Reads upright from the tunnel side"""
    K=np.array([(0,.80,.30),(.055,.97,.62),(.125,.93,.8),(.135,.70,.72),(.105,.44,.62),(.14,.40,.5),(.24,.60,.55),(.335,.74,.8),(.355,.60,.8),(.30,.34,.74),(.275,.15,.6),(.33,.17,.5),(.48,.50,.6),(.68,.84,.9),(.86,1.0,.95),(.90,.93,.8),(.77,.72,.9),(.60,.42,.95),(.505,.14,.85),(.535,.02,.7),(.66,.06,.72),(.84,.27,.72),(1.0,.52,.34)])
    q=spline([V((a*ln,b*hh,w)) for a,b,w in K],.05);R=np.array([tuple(v) for v in q]);st_=.06;nx,ny=int((ln+2)/st_),int((hh+2)/st_);gx,gy=np.meshgrid(np.arange(nx)*st_-1,np.arange(ny)*st_-1,indexing='ij');F_=np.full(gx.shape,-9.)
    for a,b,w in R[::2]:F_=np.maximum(F_,w*.62-np.hypot(gx-a,(gy-b)*1.0))
    F_=gaussian_filter(F_,.8);L=[]
    for l in contourpy.contour_generator(gy[0],gx[:,0],F_).lines(0):
        l=l[:,::-1]
        if len(l)>10:L.append(thin(l,.12,.45,.35))
    L=[l for l in L if abs(np.sum(l[:-1,0]*l[1:,1]-l[1:,0]*l[:-1,1]))>.12];rs=L+[inset(l,.09,L) for l in L];g=np.array([(a,b) for a in np.arange(-.8,ln+1,.45) for b in np.arange(-.8,hh+1,.45)]);g=g[inside(g,L)];g=g[near(g,L)>.24]
    ov,tf,oi=cdt(rs,g,L);nr=sum(map(len,L));edge=np.array([bool(i) and i[0]<nr for i in oi])
    X=np.stack([c[0]+s*(ov[:,1]-hh/2),c[1]-s*(ov[:,0]-ln/2),np.full(len(ov),Z0+1.)],1);X=proj(X,6);N=grads(X)
    e=np.full(len(X),30.);top=X+N*(mlift(X,e)+MT+np.where(edge,.02,.09)+.0)[:,None];b=len(top);vs=np.vstack([top,X+N*(mlift(X,e)+MT-.08)[:,None]]);fs=list(tf);from collections import Counter
    cn=Counter((f[i],f[(i+1)%3]) for f in tf for i in range(3));fs+=[(j,i,b+i,b+j) for i,j in cn if (j,i) not in cn]
    used=sorted({i for f in fs for i in f});mp={v:i for i,v in enumerate(used)};uv=[tuple(ov[i%b]/2.4) for i in used];fs=[tuple(mp[i] for i in f) for f in fs];vs=vs[used]
    f=tf[0]
    if np.dot(np.cross(top[f[1]]-top[f[0]],top[f[2]]-top[f[0]]),(0,0,1))<0:fs=[f[::-1] for f in fs]
    return obj('m',vs,fs,'msred',uv=uv)
def fmat(n,F,c,s,org):
    o,L=sheet(n,F,mlift,lambda p,e:MT+.03*wav(p*1.2),'matpile','matback',fine=1.5,coarse=2.0,rim=((0,.9),(.3,1)),hi=1.4,k=1/7,back=2.9)
    return origin(join(n,[o]+hem(L,'binding')+[mark(c,s)]),org)
# driver: flat on the floor, beside the box over the frame rail and clear of foot rest and pedals; ends in front of the seat feet
inn=28.0;xo_=59.2;yb=111.3;D=smin([x-inn,xo_-x,y-72.5,yb-y],3.2);cut=(xo_-x)+(y-72.5)*.9-10.5;D=smin([D,cut*.74],2.5)
D=np.where((x>5)&(z<-51),D,-3)
JD='trim.floor_mat';od=at(JD);a_(JD,size=[31,39],note='loose mat, clear of tunnel shoulder, sill and front seat beam')
dm=fmat('trim_floor_mat',D,(42,98.5),1,od)
# passenger: runs up the toe board, outer front corner drawn in and rounded (photo 057)
xo=59.2-6.5*(1-st(60,84,y));Pm=smin([ax-28.0,xo-ax,yb-y,-38.6-z],3.4);Pm=np.where((x<-5)&(z<-36),Pm,-3)
JP='trim.floor_mat_r';op=at(JP);a_(JP,size=[31,51])
pm=fmat('trim_floor_mat_r',Pm,(-47,100.0),-1,op)
a_('trim.rear_mat',size=[130,18],note='carpet on the wall behind the seats; below z -27 it reaches out to |x| 65.3')
json.dump(JN,open(C+'/out/carpet.r2.json','w'),indent=1)
save([car,fst,rm,rf,dm,pm],'carpet')
