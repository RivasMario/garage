"""tail_lamp_aftermarket (+ _r): the smoked aftermarket rear lamps on the owner's car. Writes tlamp_am.blend and tlamp_am.json, nothing else.
Same outline, gasket, housing back, sockets, clip rail, studs and tab as x_tlamp.py (code copied from there), so it hangs on the same joints. New is the lens and all one sees through it.
Drawing plane p = (u, z), u = 92 theta on shell.rear. S(p, h) = point h outside the skin. Layers from outside in: one smooth smoked lens (h .3, crowned by CROWN),
stepped upright marks (h .06), light bar (-.05), insert (-.1), light loop (-.2), dark tray (-.8, two bowls down to -1.8), back sheet, housing.
The inner lines (loop, bar, insert, marks) were read from four photos with cameras fitted to the lamp's outline; they agree within about .5 cm."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_tlamp/model']
from base import *
import csg,shell,json,flank
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import CubicSpline
mat('reflector',(205,207,210),.12,1)
mat('smokelens',(13,13,15),.06,0,alpha=.7,coat=1)          # one layer, faces outward only
mat('halo_smoked',(142,134,124),.55,0)                              # light tube, off: milky, warm
CROWN=.5
K=92.;U=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True);A=lambda *a:np.array(a,float)
def S(p,h=0.):
    p=np.asarray(p,float);q=shell.rear(p[...,0]/K,p[...,1]);h=np.asarray(h,float)
    return q+N(p)*h[...,None] if h.ndim else (q+N(p)*h if h else q)
def N(p):p=np.asarray(p,float);return shell.n_rear(p[...,0]/K,p[...,1])
def J(p,e=.05):p=np.asarray(p,float);return (S(p+[e,0])-S(p-[e,0]))/(2*e),(S(p+[0,e])-S(p-[0,e]))/(2*e)
def resamp(P,n,closed=True,f=None):
    Q=np.vstack([P,P[:1]]) if closed else P;M=f(Q) if f else Q;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(M,axis=0),axis=1))]
    t=np.linspace(0,s[-1],n+1)[:-1] if closed else np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,Q[:,k]) for k in range(Q.shape[1])],1)
def smooth(P,sig):
    from scipy.ndimage import gaussian_filter1d as g
    return g(P,sig,axis=0,mode='wrap')
def ccw(P):x,y=P.T;return P if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else P[::-1]
def inside(poly,p):
    a=np.asarray(poly);b=np.roll(a,-1,0);x,y=np.asarray(p,float).T;o=np.zeros(len(x),bool)
    for (ax,ay),(bx,by) in zip(a,b):
        if ay!=by:o^=((ay>y)!=(by>y))&(x<(bx-ax)*(y-ay)/(by-ay)+ax)
    return o
def edist(poly,p):
    a=np.asarray(poly);b=np.roll(a,-1,0);d=np.full(len(p),1e9)
    for u,v in zip(a,b):
        e=v-u;t=np.clip((p-u)@e/max(e@e,1e-12),0,1);d=np.minimum(d,np.linalg.norm(p-u-t[:,None]*e,axis=1))
    return d
# ---- collector: corner normals come with the faces
FF=[];NN=[];MM=[]
def add(t,p,n,m):
    p=np.asarray(p,float).reshape(-1,3);n=np.asarray(n,float).reshape(-1,3);t=np.asarray(t,int);x=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);k=np.linalg.norm(x,axis=1)>1e-7;t=t[k];x=x[k]
    fl=(x*n[t].sum(1)).sum(1)<0;t[fl]=t[fl][:,::-1];FF.append(p[t]);NN.append(n[t]);MM.extend([m]*len(t))
def grid(P,n,m,closed=False):
    """P rows x columns x 3. closed: the columns run round"""
    if closed:P=np.concatenate([P,P[:,:1]],1);n=np.concatenate([n,n[:,:1]],1)
    a,b,_=P.shape;i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij');v=(i*b+j).ravel();add(np.vstack([np.c_[v,v+b,v+b+1],np.c_[v,v+b+1,v+1]]),P,n,m)
def loft(P,m,ref,closed=True,D=None):
    """grid with normals from its own shape. ref: vectors the normals look along. D: direction down the rows, where the shape has a corner"""
    if closed:e=np.roll(P,-1,1)-np.roll(P,1,1)
    else:e=np.gradient(P,axis=1)
    d=np.gradient(P,axis=0) if D is None else D;n=U(np.cross(e,d));n*=np.where((n*ref).sum(-1,keepdims=True)<0,-1,1);grid(P,n,m,closed)
def back(p,n=None):
    "car -> build frame; normals too"
    p=np.array(p,float);y=flank.inv(p[...,1]);k=(flank.w(y+.05)-flank.w(y-.05))/.1;p[...,1]=y
    if n is None:return p
    n=np.array(n,float)*1;n[...,1]=n[...,1]*k;return p,U(n)
def addobj(o,car=False):
    me=o.data;me.calc_loop_triangles();v=np.array([q.co[:] for q in me.vertices]);cn=np.array([q.vector[:] for q in me.corner_normals])
    if car:cn=back(v[[l.vertex_index for l in me.loops]],cn)[1];v=back(v)
    for t in me.loop_triangles:FF.append(v[list(t.vertices)][None]);NN.append(cn[list(t.loops)][None]);MM.append(me.materials[t.material_index].name)
    bpy.data.objects.remove(o)
def addsolid(g,m,ang=35,car=False):
    q=g.to_mesh();o=obj('s',np.array(q.vert_properties)[:,:3].tolist(),np.array(q.tri_verts).tolist(),m);sm(o,ang);addobj(o,car)
def flush(name):
    global FF,NN,MM
    X=np.concatenate(FF).reshape(-1,3);n=np.concatenate(NN).reshape(-1,3);co,inv=np.unique(X.round(4),axis=0,return_inverse=True);f=inv.reshape(-1,3);ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f=f[ok];n=n.reshape(-1,3,3)[ok];mm=np.array(MM)[ok]
    order=['halo_smoked','reflector'];ms=sorted(set(mm),key=lambda k:order.index(k)-9 if k in order else (9 if k=='smokelens' else 0));mi=np.array([ms.index(k) for k in mm]);s=np.argsort(mi,kind='stable');f=f[s];n=n[s];mi=mi[s]
    me=bpy.data.meshes.new(name);me.from_pydata(co.tolist(),[],f.tolist());me.update()
    for m in ms:me.materials.append(MATS[m])
    assert len(me.polygons)==len(f);me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[True]*len(f));uv=me.uv_layers.new(name='UVMap')
    c=co[f];a=np.abs(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0])).argmax(1);r=np.arange(len(f));uv.data.foreach_set('uv',np.stack([np.stack([c[r,j,(a+k)%3]*.15 for k in(1,2)],1) for j in range(3)],1).astype('f').ravel())
    me.normals_split_custom_set(n.reshape(-1,3).tolist());fn=U(np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]));dev=(fn[:,None]*U(n)).sum(2).min(1)
    bad=dev<.5;print([(ms[mi[i]],c[i].mean(0).round(1).tolist()) for i in np.flatnonzero(bad)[::max(1,bad.sum()//12)]]);print(name,'triangles',len(f),dict(zip(ms,np.bincount(mi).tolist())),'normals off >60 deg',int((dev<.5).sum()),'box',co.min(0).round(1),co.max(0).round(1));FF=[];NN=[];MM=[]
    o=bpy.data.objects.new(name,me);lib.col.objects.link(o);t=bpy.data.objects.new(name+'_r',me);t.scale.x=-1;lib.col.objects.link(t);OUT.update({o,t})
OUT=set()
# ---- outline, evenly spaced, and its insets in the skin
l=shell.C['lamp_xz'];y=shell.rear_y(l[:,0],l[:,2]);L=ccw(np.c_[np.arctan2(l[:,0],y-225)*K,l[:,2]]);NE=112
L=smooth(resamp(L,NE*6,f=S),5);L=resamp(L,NE,f=S)
def inset(P,e):
    """moves a closed curve e cm inward in the skin"""
    a,b=J(P);t=np.roll(P,-1,0)-np.roll(P,1,0);t3=U(a*t[:,:1]+b*t[:,1:]);w=np.cross(N(P),t3)
    if (w*(S(P.mean(0))-S(P))).sum()<0:w=-w
    g=np.stack([(a*a).sum(1),(a*b).sum(1),(b*b).sum(1)]);r1,r2=(a*w).sum(1),(b*w).sum(1);dt=g[0]*g[2]-g[1]**2;return P+np.c_[(g[2]*r1-g[1]*r2)/dt,(g[0]*r2-g[1]*r1)/dt]*e
H=.3                                                     # height of the lens' edge over the skin
# ---- outer edge of the lens, gasket
Le=inset(L,.60);nE=N(Le);r=.3;w=np.linspace(0,np.pi/2,4)
e=[(.60+r*(1-np.sin(t)),H-r*(1-np.cos(t))) for t in w]    # from the face over the round edge
rows=[S(inset(L,i),h) for i,h in e]+[S(inset(L,.74),-1.6)];out=U(S(L)-S(Le));out=U(out-nE*(out*nE).sum(1)[:,None])
nn=[U(nE*np.cos(t)+out*np.sin(t)) for t in w]+[out];grid(np.stack(rows),np.stack(nn),'smokelens',True)
Lin=inset(L,.60+r)
def GT(p):
    "gasket thinner where the trunk lid's lower corner hangs over it (x 39.7, z .2), 0..1"
    q=S(p);t=np.hypot(q[:,0]-39.75,q[:,2]-.35);return .9*np.clip(1.75-t/1.05,0,1)
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));_q=S(L);KF=sst((_q[:,2]+2.6)/1.6)*sst((_q[:,0]-49.2)/1.6)      # 1 along the rear fender, whose flange comes close: gasket leans in there and the floor runs below the flange's end
g=[(.20+.26*KF,-1.25),(.20+.2*KF,-.8),(.20+.07*KF,-.4),(.20,-.12),(.24,-.03),(.33,.02),(.44,-.01),(.52,-.1),(.585,-.25)];TH=GT(L);P=np.stack([S(inset(L,(i+(.585-i)*TH)[:,None]),h) for i,h in g]);D=U(np.gradient(P,axis=0));D[0]=D[1]=-nE*-1
nr=np.stack([out*1,out*1,out*1,out*.95+nE*.3,out*.6+nE*.8,nE,nE*.85-out*.5,nE*.6-out*.8,nE*.5-out*.87]);grid(P,U(nr),'rubber',True)
wo=np.clip((L[:,0]-49)/6,0,1);CO=np.exp(-((_q[:,0]-50.4)/.5)**2)*(_q[:,2]>1);FD=1.62+.43*KF;FR=.4+.6*wo-.7*CO;FE=S(inset(L,-FR[:,None]),-FD-(.33-.13*KF)*wo)      # reaches further out under the fender's flange at the outer end, where one looks in from the side
fl=np.stack([FE,S(inset(L,(.1+.54*KF)[:,None]),-FD),S(inset(L,(.16+.48*KF)[:,None]),-1.42-.18*KF),S(inset(L,(.2+.26*KF+(.385-.26*KF)*TH)[:,None]),-1.25)]);grid(fl[:2],np.stack([nE,nE]),'rubber',True);grid(fl[1:],np.stack([out,out,out]),'rubber',True)        # floor of the gap: no light through
# ---- tools for what lies behind the lens
def cdt(loops,q=None):
    "triangles between closed curves (first one outside, the others holes); q: extra points"
    pts=np.vstack(loops+([q] if q is not None and len(q) else []));ed=[];k=0
    for c in loops:ed+=[(k+i,k+(i+1)%len(c)) for i in range(len(c))];k+=len(c)
    v,_,f,*_=delaunay_2d_cdt([V(p) for p in pts],ed,[],0,1e-6);v=np.array([x[:] for x in v]);f=np.array([list(t) for t in f]);m=v[f].mean(1);ok=inside(loops[0],m)
    for c in loops[1:]:ok&=~inside(c,m)
    return v,f[ok]
def dots(poly,st,gap):
    gu,gz=np.meshgrid(np.arange(34,74,st*.9),np.arange(-16,4,st));gu[1::2]+=st*.45;q=np.c_[gu.ravel(),gz.ravel()];return q[inside(poly,q)&(edist(poly,q)>gap)]
def relief(v,f,hf,m,s=1):
    "height field hf(p) over the skin, normals from its own slope"
    e=.03;h=lambda d:S(v+d,hf(v+d));n=U(np.cross(h([e,0])-h([-e,0]),h([0,e])-h([0,-e])));n*=np.sign((n*N(v)).sum(1))[:,None];add(f,S(v,hf(v)),n*s,m)
def curve(P,n,sig=0,closed=True):
    P=np.array(P,float);Q=np.vstack([P,P[:1]]) if closed else P;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1)**.5)];c=CubicSpline(s,Q,bc_type='periodic' if closed else 'natural')(np.linspace(0,s[-1],2400))
    if closed:c=smooth(resamp(c[:-1],2400,f=S),sig*20) if sig else c[:-1]
    return resamp(c,n,closed,f=S)
def across(P,Q):
    "unit vectors in the skin from P to Q, as rows of points"
    d=S(Q)-S(P);n=N(P);return U(d-n*(d*n).sum(-1,keepdims=True))
def tube(Pi,Po,top,foot,m,r=.13,arch=.05,ends=True):
    """light tube between two lines Pi, Po (same number of points): walls from h foot, rounded edges, face slightly arched"""
    w=np.linalg.norm(S(Po)-S(Pi),axis=1);k=len(Pi)
    if ends:                                                 # rounded ends: a few narrow, lowered sections
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S((Pi+Po)/2),axis=0),axis=1))];t=np.r_[0,.04,.13,s[(s>.3)&(s<s[-1]-.3)],s[-1]-.13,s[-1]-.04,s[-1]]
        f=lambda X:np.stack([np.interp(t,s,X[:,j]) for j in(0,1)],1);Pi,Po=f(Pi),f(Po);w=np.interp(t,s,w);dr=np.zeros(len(t));dr[[0,1,-2,-1]]=.13,.04,.04,.13;sl=np.zeros(len(t));sl[[0,1]]=-.9,-.6;sl[[-1,-2]]=.9,.6
    else:dr=sl=np.zeros(k)
    prof=[(0,0,foot-top,-1,0),(0,0,-r,-1,0),(0,r*.3,-r*.3,-.7,.7),(0,r,0,-.15,1),(.5,0,arch,0,1),(1,-r,0,.15,1),(1,-r*.3,-r*.3,.7,.7),(1,0,-r,1,0),(1,0,foot-top,1,0)]      # (share of the width, cm, height, normal across, normal up)
    X=across(Pi,Po);nn=N((Pi+Po)/2);al=U(np.gradient(S((Pi+Po)/2),axis=0));P=[];n=[]
    for i,(a_,c,h,x,z) in enumerate(prof):
        p=Pi+(Po-Pi)*(a_+c/w)[:,None];P.append(S(p,np.full(len(p),top+h)-dr*(1 if 0<i<8 else 0)));n.append(U(X*x+nn*z+al*(sl*abs(z))[:,None]))
    P=np.stack(P);grid(P,np.stack(n),m)
    if ends:
        for j,sg in((0,-1),(-1,1)):
            c=P[:,j];add([(0,i,i+1) for i in range(1,8)],c,np.tile(al[j]*sg,(9,1)),m)
def band(rows,m,ref=None):
    "closed strip through rows of points [(line, h, normal)]"
    grid(np.stack([S(p,h) for p,h,_ in rows]),np.stack([n for *_,n in rows]),m,True)
def ins(P,e):return inset(P,e)
# ---- lens: one smooth face over all, crowned
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
v,f=cdt([Lin],np.vstack([ins(Lin,.6)[::2],dots(Lin,1.4,1.2)]));hl=lambda p:H+CROWN*sst(edist(Lin,p)/5.5)*inside(Lin,p);relief(v,f,hl,'smokelens')
# ---- lines read from the photos
LO=curve([(66.95,-4.7),(66.5,-2.7),(65.5,-1.3),(64.2,-.5),(62.4,.1),(60.2,.55),(56,1.0),(52,1.25),(48,1.4),(43.5,1.48),(40.6,1.32),(38.7,.65),(37.3,-.6),(36.5,-2.1),(36.15,-3.7),(36.12,-5.0),(36.4,-6.3),(37.0,-7.6),(38,-8.75),(39.4,-9.6),(41.2,-10.2),(45,-10.85),(50,-11.3),(54.5,-11.55),(58.2,-11.5),(61,-11.1),(63,-10.4),(64.7,-9.35),(65.9,-8.1),(66.65,-6.6)],400,1.2)
LI=curve([(63.85,-4.9),(63.6,-3.5),(62.9,-2.35),(61.8,-1.5),(60.2,-.9),(57.5,-.4),(54,-.08),(50,.12),(46,.24),(42.8,.2),(41,-.2),(39.7,-1.15),(38.8,-2.3),(38.35,-3.6),(38.3,-5.0),(38.6,-6.4),(39.3,-7.6),(40.4,-8.6),(42,-9.25),(45,-9.75),(50,-10.25),(54,-10.5),(57.2,-10.45),(60,-10.05),(61.8,-9.35),(63,-8.35),(63.6,-7.2),(63.85,-6.1)],400,1.2)
bu=CubicSpline([36,40,45,50,55,60,67.5],[-3.72,-3.86,-4.27,-4.7,-5.03,-5.3,-5.58]);bl=CubicSpline([36,40,45,50,55,60,67.5],[-4.82,-4.97,-5.42,-5.95,-6.43,-6.83,-7.2])
SLOT=.2                                                     # dark gap between bar and loop
def half(C,up,n):
    "part of a closed curve above (below) the bar, from the inner to the outer end"
    g=(C[:,1]-bu(C[:,0])-SLOT) if up else (bl(C[:,0])-SLOT-C[:,1]);o=g>0;i=np.flatnonzero(o&~np.roll(o,1))[0];C=np.roll(C,-i,0);g=np.roll(g,-i);k=int((g>0).sum())
    a=C[0]+(C[-1]-C[0])*g[0]/(g[0]-g[-1]);b=C[k-1]+(C[k%len(C)]-C[k-1])*g[k-1]/(g[k-1]-g[k%len(C)]);Q=np.vstack([a,C[:k],b]);return Q if Q[0,0]<Q[-1,0] else Q[::-1]
def pairs(up,n):
    "loop's inner and outer line with matching points, closer together where the loop bends"
    a,b=[resamp(half(C,up,n),600,False,f=S) for C in(LI,LO)];c=(S(a)+S(b))/2;t=U(np.gradient(c,axis=0));k=np.linalg.norm(np.gradient(t,axis=0),axis=1);from scipy.ndimage import gaussian_filter1d as gf
    k=gf(k,12,mode='nearest');w=np.cumsum(k/k.sum()*1.3+1/600);w=(w-w[0])/(w[-1]-w[0]);i=np.interp(np.linspace(0,1,n),w,np.arange(600));return [np.stack([np.interp(i,np.arange(600),q[:,j]) for j in(0,1)],1) for q in(a,b)]
SH=-.8;BD=1.0                                               # shelf the light tubes stand on; depth of the bowls in it
for up,n in((1,52),(0,48)):tube(*pairs(up,n),-.25,SH-.03,'halo_smoked')
ub=np.linspace(36.02,67.1,26);tube(np.c_[ub,bl(ub)],np.c_[ub,bu(ub)],-.08,SH-.03,'halo_smoked')
# ---- dark tray: stands with its skirt on the housing's shoulder, reaches up behind the edge of the lens
o_=lambda e:U(U(S(L)-S(ins(L,e)))-N(ins(L,e))*0);T0=ins(L,.74);T1=ins(L,.80);T2=ins(L,.92);T3=ins(L,1.0);T4=ins(L,1.12);sh=S(ins(L,1.05),-1.75);nT=N(T0);ow=o_(.8);ow=U(ow-nT*(ow*nT).sum(1)[:,None])
grid(np.stack([sh,S(T0,-1.6),S(T1,.08)]),np.stack([ow*.5-nT*.9,ow,U(ow+nT*.6)]),'metalblk',True);band([(T1,.08,U(nT+ow*.4)),(T2,.08,U(nT-ow*.4))],'metalblk');band([(T2,.08,U(nT*.5-ow)),(ins(L,1.26),SH,U(nT*.5-ow))],'metalblk')
def window(up,n):
    C=LI if not up else LI;u=np.linspace(38.,64.2,300);q=(np.c_[u,bu(u)+.12] if up else np.c_[u,bl(u)-.12]);I=ins(resamp(LI,240,f=S),.12);q=q[inside(I,q)];a=resamp(half(I,up,240),240,False,f=S);z=a[:,1]-(bu(a[:,0])+.12) if up else (bl(a[:,0])-.12)-a[:,1];a=a[z>0]
    return resamp(ccw(smooth(resamp(np.vstack([a,q[::-1]]),1200,f=S),14)),n,f=S)
WN=[window(1,84),window(0,84)];TB=ins(L,1.26);v,f=cdt([TB]+WN,np.vstack([q for q in [dots(TB,2.2,.8)] for q in [q[~inside(WN[0],q)&~inside(WN[1],q)&(edist(WN[0],q)>.4)&(edist(WN[1],q)>.4)]]]));add(f,S(v,SH),N(v),'metalblk')
for w_ in WN:
    c_=ins(w_,.12);t_=lambda d:1-(1-np.clip(d/1.7,0,1))**2;hf=lambda p,w_=w_:SH-BD*t_(edist(w_,p))*inside(w_,p)
    v,f=cdt([w_],np.vstack([ins(w_,.22),ins(w_,.5),ins(w_,.85)[::2],ins(w_,1.3)[::2],dots(w_,1.3,1.75)]));relief(v,f,hf,'metalblk')
# ---- sheet that closes the tray to the back: no light through the socket holes
TX_=ins(L,.752);v,f=cdt([TX_],dots(TX_,2.6,1.2));add(f,S(v,-1.3-1.1*sst(edist(TX_,v)/2.2)),-N(v),'reflector')
# ---- the clear insert: arched top, flat bottom, pointed ends. Two bright rims (front and back edge of the slab), fluted mirror between
arc=curve([(60.9,-3.3),(60.2,-2.45),(59.1,-1.85),(57.4,-1.4),(55,-1.0),(52,-.7),(49,-.48),(46.4,-.38),(44.5,-.45),(43.1,-.75),(42.0,-1.15),(41.1,-1.6)],52,closed=False);bot=curve([(41.1,-1.6),(45,-2.08),(50,-2.65),(55,-3.06),(58.5,-3.25),(60.9,-3.3)],34,closed=False);IZ=ccw(np.vstack([arc[:-1],bot[:-1]]))
def rin(P,e):
    "inset that keeps the pointed ends in the middle"
    c=P.mean(0);Q=inset(P,e);k=np.r_[0,len(arc)-1];
    j=[int(np.argmax(P[:,0])),int(np.argmin(P[:,0]))]
    for i,s in zip(j,(-1,1)):Q[i]=P[i]+A(s*e*2.6,(.35 if s<0 else -.2)*e)
    return Q
def rim(e0,h,w,b,m,k=range(5)):
    P=[rin(IZ,e0+x) for x in(0,.15*w,.5*w,.85*w,w)];n=N(IZ);x=across(P[4],P[0]);R_=[(P[0],h-b,x),(P[1],h-.3*b,U(x*.8+n*.7)),(P[2],h,n),(P[3],h-.3*b,U(n*.7-x*.8)),(P[4],h-b,-x)];band([R_[i] for i in k],m)
x=across(rin(IZ,.1),IZ);rim(0,-.1,.23,.08,'markw');rim(-.02,-.5,.12,.05,'markw',(0,2,4))
band([(rin(IZ,.03),-.15,x),(rin(IZ,.03),-1.85,x)],'metalblk');band([(rin(IZ,.19),-.16,-x),(rin(IZ,.21),-.36,-x)],'metalblk')
cu,cz=51.,-2.;a,b=J(A(cu,cz));n_=N(A(cu,cz));e1=U(np.cross(n_,A(0,0,1)));e1*=np.sign(e1[0]);e2=np.cross(n_,e1);e2*=np.sign(e2[2])
Q=np.linalg.inv(np.array([[1.17,0],[0,1.]]));QI=np.linalg.inv(Q);pq=lambda s:A(cu,cz)+np.asarray(s,float)@Q.T;qp=lambda p:(np.asarray(p,float)-A(cu,cz))@QI.T
def cross(poly,u):
    a=poly;b=np.roll(a,-1,0);k=(a[:,0]>u)!=(b[:,0]>u);a,b=a[k],b[k];return np.sort(a[:,1]+(u-a[:,0])/(b[:,0]-a[:,0])*(b[:,1]-a[:,1]))
def ribs(poly,pitch,amp,m,rows,sub=4,h0=0,bowl=.5,bc=(0,0),valley=None):
    """upright flutes. bowl: the normals follow a hollow mirror of this depth round bc, so the lower half catches the sky as in the photos. valley: material of the grooves, a tenth of the rib on each side"""
    poly=qp(poly);u0,u1=poly[:,0].min()+1e-4,poly[:,0].max()-1e-4;c=np.arange(-60,61)*pitch;x=np.r_[u0,c[(c>u0+.05)&(c<u1-.05)],u1]
    brk=np.linspace(u0+.01,u1-.01,3000);cn=np.array([len(cross(poly,u)) for u in brk]);bk=[.5*(brk[i]+brk[i+1]) for i in np.flatnonzero(np.diff(cn)!=0)]
    for a,b in zip(x,x[1:]):
        lo=c[c<=a+1e-3].max();us=np.unique(np.r_[a,[t for t in lo+pitch*(A(.1,.37,.63,.9) if valley else np.linspace(0,1,sub+1)[1:-1]) if a+.02<t<b-.02],b,[t for k in bk for t in(k-2e-3,k+2e-3) if a<t<b],[t for t in poly[:,0] if a+.03<t<b-.03 and len(bk)>0 and abs(t-bk[0])<2.5]])
        cs_=[cross(poly,u) for u in us];i=0
        while i<len(us)-1:
            if len(cs_[i])!=len(cs_[i+1]):i+=1;continue
            j=i+1
            while j+1<len(us) and len(cs_[j+1])==len(cs_[i]):j+=1
            for z in range(0,len(cs_[i]),2):
                mid=.5*(cs_[i][z+1]-cs_[i][z]+cs_[j][z+1]-cs_[j][z]);ro=max(1,int(np.ceil(rows*mid/9)));uu=us[i:j+1];Z=np.stack([np.linspace(cs_[k][z],cs_[k][z+1],ro+1) for k in range(i,j+1)],1);G=np.stack([np.broadcast_to(uu,Z.shape),Z],-1);t=(uu-lo)/pitch*2-1
                P=S(pq(G),np.broadcast_to(h0+amp*(1-t*t),Z.shape));sl=(-2*t*2/pitch*amp)[None,:,None];n=U(N(pq(G))-e1*sl-bowl*(e2*((Z-bc[1])/4.5)[...,None]+e1*((uu-bc[0])/9)[None,:,None]))
                
                for k in range(len(uu)-1):f_=((uu[k]+uu[k+1])/2-lo)/pitch;grid(P[:,k:k+2],n[:,k:k+2],valley if valley and not .1<f_<.9 else m)
            i=j
ribs(rin(IZ,.17),.27,.045,'letter',3,2,-.36,.45,(0,0))
# ---- stepped upright marks at both ends of the insert: small mirrored steps on a dark bar that stands on the floor of the bowl
def steps(u,z0,z1,n,w=.14):
    z=np.linspace(z0,z1,n+1);d=(z1-z0)/n
    for i in range(n):
        a=z[i];b=a+d*(.6,.38,.5)[i%3];c=z[i+1];k=lambda zz,h,s=(-1,1):S(A(*[(u+q*w,zz) for q in s]),h);nn=N(A(u,a));up=U(k(b,0)[0]-k(a,0)[0])*1.
        P=np.stack([k(a,.0),k(a,.045),k(b,.07),k(b,.0)]);grid(P[:2],np.stack([[-up]*2]*2),'markw');grid(P[1:3],np.stack([[U(nn-up*.12*(1 if i%2 else -1))]*2]*2),'markw');grid(P[2:],np.stack([[up]*2]*2),'markw')
        for q,s in((0,-1),(1,1)):add([(0,1,2),(0,2,3)],P[:,q],np.tile(e1*s,(4,1)),'markw')
        if i<n-1:grid(np.stack([k(b,.0),k(c,.0)]),np.stack([[nn]*2]*2),'metalblk')
    t=np.linspace(z0,z[-2]+d*(.6,.38,.5)[(n-1)%3],5)
    for s in(-1,1):p=np.c_[np.full(5,u+s*w*.7),t];X=J(p)[0]*s;grid(np.stack([S(p,.0),S(p,-1.85)]),np.stack([U(X)]*2),'metalblk')
    for zz,s in((t[0],-1),(t[-1],1)):p=A((u-w*.7,zz),(u+w*.7,zz));grid(np.stack([S(p,.0),S(p,-1.85)]),np.stack([U(J(p)[1])*s]*2),'metalblk')
steps(60.05,-3.95,-.2,9);steps(41.6,-3.6,-.8,7)
# ---- depth axis of the lamp, sockets
al=np.radians(34);d=A(np.sin(al),np.cos(al),0);ex=A(np.cos(al),-np.sin(al),0);ez=A(0,0,1);WB=276.5
at=lambda a,z,w:ex*a+ez*z+d*w
SOCK=[(A(54.799,295.994)@ex[:2],-6.9),(A(44.736,302.78)@ex[:2],-5.0),(A(37.885,307.399)@ex[:2],-6.2)]      # stop, turn, reverse: axes (a, z) in car coordinates
WS,WC,WI=276.05,276.50,276.80                            # car, along d: where the sockets seat; outside and inside of the back
# ---- housing
foot=S(Le,-1.2);sh=S(inset(L,1.05),-1.75);grid(np.stack([FE,S(inset(L,(.3+.5*KF)[:,None]),-FD-.12),sh+0]),np.stack([-nE]*3),'plastic',True)
shc=sh.copy();shc[:,1]=flank.w(sh[:,1]);ha,hz=shc@ex,sh[:,2];cen=A((ha.max()+ha.min())/2,(hz.max()+hz.min())/2);base=back(at(0,0,WC)+np.outer(ha,ex)+np.outer(hz,ez));cc=back(at(cen[0],cen[1],WC))
prof=[(0,0),(.18,.03),(.42,.06),(.68,.09),(.86,.12),(.95,.155),(.99,.2),(1,.25)];P=np.stack([sh+(base-sh)*a_+(cc-base)*s for a_,s in prof]);ra=U(base-cc);dg=U(np.gradient(P,axis=0));dg[-1]=dg[-2]=U(cc-base);e_=np.roll(P,-1,1)-np.roll(P,1,1);nh=U(np.cross(e_,dg));nh*=np.where((nh*(ra*.8-d)).sum(-1,keepdims=True)<0,-1,1);nh[-1]=-d;grid(P,nh,'plastic',True)
def flat(rim,wc,n_,m):
    "flat back inside the rim (build frame) with the three holes"
    c=rim.copy();c[:,1]=flank.w(c[:,1]);lo=[np.c_[c@ex,c[:,2]]]+[A(a,z)+1.98*np.c_[np.cos(HT),np.sin(HT)] for a,z in SOCK];pts=[];ed=[]
    for l in lo:k=len(pts);ed+=[(k+i,k+(i+1)%len(l)) for i in range(len(l))];pts+=[V(q) for q in l]
    v,_,f,*_=delaunay_2d_cdt(pts,ed,[],0,1e-6);v=np.array([x[:] for x in v]);f=np.array([list(t) for t in f]);mm=v[f].mean(1);f=f[inside(lo[0],mm)&~np.any([inside(l,mm) for l in lo[1:]],0)];p=at(0,0,wc)+np.outer(v[:,0],ex)+np.outer(v[:,1],ez);k=len(lo[0]);p,n=back(p,np.tile(n_,(len(p),1)));p[:k]=rim;add(f,p,n,m)
HT=np.arange(28)*2*np.pi/28
print('holes to the rim of the flat',[round(float(edist(np.c_[np.c_[P[-1][:,0],flank.w(P[-1][:,1])]@ex[:2],P[-1][:,2]],np.array([[a,z]]))[0]),2) for a,z in SOCK]);rim=back(at(0,0,WC)+np.outer(P[-1]@ex*0+(np.c_[P[-1][:,0],flank.w(P[-1][:,1])]@ex[:2]),ex)+np.outer(P[-1][:,2],ez));flat(rim,WC,-d,'plastic')
# inside of the wall, seen through the holes
c_in=cc+d*(WI-WC);PI=np.stack([sh+(base-sh)*a_+(cc-base)*s_ for a_,s_ in((.08,.06),(.42,.09),(.8,.13),(.965,.21))])[:,::2];nI=-nh[[1,2,4,6]][:,::2];PI[-1]=back(at(0,0,WI)+np.outer(np.c_[PI[-1][:,0],flank.w(PI[-1][:,1])]@ex[:2],ex)+np.outer(PI[-1][:,2],ez));nI[-1]=d;grid(PI,nI,'plastic',True);flat(PI[-1],WI,d,'plastic')
for a_,z in SOCK:                                        # raised ring, hole 2.8 with three notches for the socket's lugs
    o=at(a_,z,WI);t=np.arange(40)*2*np.pi/40;pc=lambda l:csg.prism(l,3,o+d*1,-d,ex);g=csg.rev([(0,0),(2.05,0),(2.05,WI-WS-.08),(1.97,WI-WS),(0,WI-WS)],o,-d,40)-pc(1.4*np.c_[np.cos(t),np.sin(t)])
    for i in range(3):k=2*np.pi*(i/3+.08);u,v=A(np.cos(k),np.sin(k)),A(-np.sin(k),np.cos(k));g=g-pc([u*1.0-v*.37,u*1.76-v*.37,u*1.76+v*.37,u*1.0+v*.37])
    addsolid(g,'plastic',35,True)
# clip rail for the foot of the lead connector (1.5 long, 1.2 high, .18 thick, its back at 276.46): slides in from the outer end up to the stop
RA,RZ_=-126.70,-6.6;bx=lambda a0,a1,z0,z1,w0,w1:csg.prism([(a0,z0),(a1,z0),(a1,z1),(a0,z1)],w1-w0,at(0,0,w1),-d,ex)
g=[bx(RA-.95,RA+.78,RZ_+s*.80-.17,RZ_+s*.80+.17,276.13,276.6) for s in(-1,1)]+[bx(RA-.95,RA+.70,min(s*.42,s*.80)+RZ_,max(s*.42,s*.80)+RZ_,276.17,276.265) for s in(-1,1)]+[bx(RA-.95,RA-.77,RZ_-.8,RZ_+.8,276.13,276.6)]
addsolid(csg.union(g),'plastic',35,True)
STUD=[(S(A(46.4,-2.2))@ex,-2.0),(S(A(60.8,-3.0))@ex,-3.4)];PAD=1.0;TP=.25
for a_,z in STUD:
    o=at(a_,z,WB+.02);addobj(lathe('s',[(1.05,.15),(1.0,PAD+.02-.1),(.92,PAD+.02),(.33,PAD+.02)],o,-d,'plastic',24));pr=[(.3,PAD-.05)]
    for k in range(7):pr+=[(.31,PAD+.3+k*.2),(.26,PAD+.4+k*.2)]
    addobj(lathe('s',pr+[(.2,PAD+1.8),(0,PAD+1.8)],o,-d,'zinc',12))
# ---- tab under the trunk lid
TX=45.6;i=np.argmin(np.abs(sh[:,0]-TX)+1e3*(sh[:,2]<-6));by,bz=sh[i,1],sh[i,2];up_=sh[sh[:,2]>hz.mean()+3];up_=up_[np.argsort(up_[:,0])];ys=lambda x:float(np.interp(x,up_[:,0],up_[:,1]))+.08;YS=by-6.0;ZT=bz+1.7;T_=.3
side=[(by+3,bz-1.5),(by+3,bz-.1),(by-1.6,bz+.1),(by-3.3,ZT),(by-7.4,ZT),(by-7.4,ZT-T_),(by-3.2,ZT-T_),(by-1.9,bz-.2),(by-1.4,bz-1.3)]
g=csg.M.extrude(csg.cs(side),14).transform(np.array([[0,0,1,TX-7],[1,0,0,0],[0,1,0,0]],float))
top=[(x,ys(x)) for x in np.linspace(TX+3.3,TX-3.6,9)]+[(TX-3.6,by-1.6),(TX-3.1,by-3.4),(TX-1.6,by-6.9),(TX-1.2,by-7.25),(TX-.34,by-7.3),(TX-.34,YS)]+[(TX+.34*np.cos(t),YS+.34*np.sin(t)) for t in np.linspace(np.pi,0,9)[1:-1]]+[(TX+.34,YS),(TX+.34,by-7.3),(TX+1.3,by-7.3),(TX+1.65,by-7.05),(TX+1.8,by-6.6),(TX+1.9,by-5.2),(TX+3.0,by-3.6),(TX+3.3,by-2.2)]
g=g^csg.M.extrude(csg.cs(top),40).translate((0,0,bz-20));addsolid(g,'plastic',30)
for s in(-2.4,2.1):                                        # stiffening ribs of the tab
    addsolid(csg.M.extrude(csg.cs([(ys(TX+s),bz-.3),(by-1.9,bz-.12),(by-3.2,ZT-.12),(by-3.8,ZT-.12),(by-3.2,ZT+.35),(by-1.6,bz+.6),(ys(TX+s),bz+.1)]),.25).transform(np.array([[0,0,1,TX+s],[1,0,0,0],[0,1,0,0]],float)),'plastic')
flush('tail_lamp_aftermarket')
J0=json.load(open('/tmp/w/s2/tlamp.json'));JN={(k.replace('tail_lamp.','tail_lamp_aftermarket.') if k.startswith('tail_lamp.') else k+'.aftermarket'):{**v,**{e:('tail_lamp_aftermarket' if v[e]=='tail_lamp' else v[e]) for e in 'ab'}} for k,v in J0.items() if 'tail_lamp' in(v['a'],v['b'])}      # the factory lamp's joints
json.dump(JN,open('/tmp/w/s2/tlamp_am.json','w'),indent=1);bpy.data.libraries.write('/tmp/w/s2/tlamp_am.blend',OUT,fake_user=True)
