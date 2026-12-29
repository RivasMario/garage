"""tail_lamp, tail_lamp_screw, tail_lamp_nuts (+ _r). Writes tlamp.blend and tlamp.json.
Drawing plane p = (u, z), u = 92 theta on shell.rear. S(p, h) = point h outside the skin. Layers from outside in: red outer lens (h .3) with a turned ring round
the middle lens, ribbed lenses (h about .1), chrome behind the clear ones, amber in the grooves of the middle one, black gasket, housing with 3 socket holes, clip rail, 2 studs and the tab under the trunk lid.
The back is laid out in CAR coordinates (sockets and plugs of the wiring job sit there) and taken back with flank.inv; everything else is in the build frame."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_tlamp/model']
from base import *
import csg,shell_build as shell,json,flank
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import CubicSpline
mat('lens',(150,155,160),.08,.1,alpha=.5,coat=1);mat('reflector',(205,207,210),.12,1);mat('redlens',(168,16,20),.12,0,alpha=.86,coat=1)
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
    order=['reflector','orange','lens'];ms=sorted(set(mm),key=lambda k:order.index(k)-9 if k in order else (9 if k=='redlens' else 0));mi=np.array([ms.index(k) for k in mm]);s=np.argsort(mi,kind='stable');f=f[s];n=n[s];mi=mi[s]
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
# ---- the lenses, traced on p7 and p8
cu,cz=49.0,-5.0;a,b=J(A(cu,cz));n_=N(A(cu,cz));e1=U(np.cross(n_,A(0,0,1)));e1*=np.sign(e1[0]);e2=np.cross(n_,e1);e2*=np.sign(e2[2])
up0=U(b-a*(b[0]/a[0]));e2=U(e2*.7+up0*.3)      # round in the plane of the middle lens; its upright leans between the one square to the skin and the one that is upright seen from behind (p7)
Q=np.linalg.lstsq(np.stack([a,b],1),np.stack([e1,e2],1),rcond=None)[0];Q=.2*Q+.8*np.linalg.inv(np.array([[a[0],b[0]],[a[2],b[2]]]));QI=np.linalg.inv(Q);pq=lambda s:A(cu,cz)+np.asarray(s,float)@Q.T;qp=lambda p:(np.asarray(p,float)-A(cu,cz))@QI.T   # (s, t) cm <-> (u, z)
def ring(r,n=56,ph=0):t=np.arange(n)*2*np.pi/n+ph;return pq(np.c_[r*np.cos(t),r*np.sin(t)])
R_IN,R_OUT=4.5,6.55
def zone(c,ab,n,tilt,sig,cutr=7.1,m=60):
    """super-ellipse with the middle lens' circle bitten out"""
    t=np.linspace(0,2*np.pi,2400,endpoint=False);q=np.c_[ab[0]*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n),ab[1]*np.sign(np.sin(t))*np.abs(np.sin(t))**(2/n)];q[:,1]+=q[:,0]*tilt;q+=c
    d=np.hypot(*q.T);o=d>cutr;i=np.flatnonzero(o&~np.roll(o,1))[0];q=np.roll(q,-i,0);q=q[np.roll(o,-i)]
    f=lambda p:np.arctan2(p[1],p[0]);t0,t1=f(q[-1]),f(q[0]);dt=(t1-t0+np.pi)%(2*np.pi)-np.pi;w=t0+dt*np.linspace(0,1,300)[1:-1]
    q=np.vstack([q,np.c_[cutr*np.cos(w),cutr*np.sin(w)]]);q=resamp(pq(q),1200,f=S);return resamp(ccw(smooth(q,sig)),m,f=S)
Zc=zone((-8.4,-.15),(6.5,5.3),2.15,.03,9);Zr=zone((7.6,-.35),(11.2,5.6),2.1,-.05,9,m=72)
H=.3;HR=.12                                              # height of the outer lens over the skin, foot of the ribs
# ---- outer edge of the red lens, gasket
Le=inset(L,.60);nE=N(Le);r=.3;w=np.linspace(0,np.pi/2,5)
e=[(.60+r*(1-np.sin(t)),H-r*(1-np.cos(t))) for t in w]    # from the face over the round edge
rows=[S(inset(L,i),h) for i,h in e]+[S(Le,-1.2)];out=U(S(L)-S(Le));out=U(out-nE*(out*nE).sum(1)[:,None])
nn=[U(nE*np.cos(t)+out*np.sin(t)) for t in w]+[out];grid(np.stack(rows),np.stack(nn),'redlens',True)
Lin=inset(L,.60+r)
def GT(p):
    "gasket thinner where the trunk lid's lower corner hangs over it (x 39.7, z .2), 0..1"
    q=S(p);t=np.hypot(q[:,0]-39.75,q[:,2]-.35);return .9*np.clip(1.75-t/1.05,0,1)
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));_q=S(L);KF=sst((_q[:,2]+2.6)/1.6)*sst((_q[:,0]-49.2)/1.6)      # 1 along the rear fender, whose flange comes close: gasket leans in there and the floor runs below the flange's end
g=[(.20+.26*KF,-1.25),(.20+.2*KF,-.8),(.20+.07*KF,-.4),(.20,-.12),(.24,-.03),(.33,.02),(.44,-.01),(.52,-.1),(.585,-.25)];TH=GT(L);P=np.stack([S(inset(L,(i+(.585-i)*TH)[:,None]),h) for i,h in g]);D=U(np.gradient(P,axis=0));D[0]=D[1]=-nE*-1
nr=np.stack([out*1,out*1,out*1,out*.95+nE*.3,out*.6+nE*.8,nE,nE*.85-out*.5,nE*.6-out*.8,nE*.5-out*.87]);grid(P,U(nr),'rubber',True)
wo=np.clip((L[:,0]-49)/6,0,1);CO=np.exp(-((_q[:,0]-50.4)/.5)**2)*(_q[:,2]>1);FD=1.62+.43*KF;FR=.4+.6*wo-.7*CO;FE=S(inset(L,-FR[:,None]),-FD-(.33-.13*KF)*wo)      # reaches further out under the fender's flange at the outer end, where one looks in from the side
fl=np.stack([FE,S(inset(L,(.1+.54*KF)[:,None]),-FD),S(inset(L,(.16+.48*KF)[:,None]),-1.42-.18*KF),S(inset(L,(.2+.26*KF+(.385-.26*KF)*TH)[:,None]),-1.25)]);grid(fl[:2],np.stack([nE,nE]),'rubber',True);grid(fl[1:],np.stack([out,out,out]),'rubber',True)        # floor of the gap: no light through
# ---- face of the red lens: triangulated between its curves
ri=ring(R_OUT,64);loops=[Lin,ri,Zc,Zr];st=1.25;gu,gz=np.meshgrid(np.arange(34,74,st*.92),np.arange(-16,4,st));gu[1::2]+=st*.46;q=np.c_[gu.ravel(),gz.ravel()]
ok=inside(Lin,q)&(edist(Lin,q)>.55)
for c in loops[1:]:ok&=~inside(c,q)&(edist(c,q)>.5)
pts=np.vstack(loops+[q[ok]]);ed=[];k=0
for c in loops:ed+=[(k+i,k+(i+1)%len(c)) for i in range(len(c))];k+=len(c)
v,_,f,*_=delaunay_2d_cdt([V(p) for p in pts],ed,[],0,1e-6);v=np.array([x[:] for x in v]);f=np.array([list(t) for t in f]);m=v[f].mean(1);f=f[inside(Lin,m)&~inside(ri,m)&~inside(Zc,m)&~inside(Zr,m)];add(f,S(v,H),N(v),'redlens')
if '--dbg' in sys.argv:
    from collections import Counter
    e=Counter(tuple(sorted((a,b))) for t in f for a,b in zip(t,np.roll(t,-1)));e=[k for k,c in e.items() if c==1];m=v[np.array(e)].mean(1);print('open edges',len(e),sum(map(len,loops)),len(v),len(pts));dd=np.min([edist(c,m) for c in loops],0);print(m[dd>.02],[v[list(k)] for k,q in zip(e,dd) if q>.02])
# ---- reflector behind the lenses: dark towards the lens, so the socket holes don't shine through the red; bright towards the bulbs
rb=inset(L,1.0)[::2];gu,gz=np.meshgrid(np.arange(34,74,2.6),np.arange(-16,4,2.6));q=np.c_[gu.ravel(),gz.ravel()];q=q[inside(rb,q)&(edist(rb,q)>1.1)]
v,_,f,*_=delaunay_2d_cdt([V(p) for p in np.vstack([rb,q])],[(i,(i+1)%len(rb)) for i in range(len(rb))],[],0,1e-6);v=np.array([x[:] for x in v]);f=np.array([list(t) for t in f]);f=f[inside(rb,v[f].mean(1))]
add(f,S(v,-.75),N(v),'plastic');add(f,S(v,-.85),-N(v),'reflector')
# ---- turned ring: groove, rounded ring, step down to the middle lens
def turned(prof,m,n=56):
    """profile (radius, height over the skin) round the middle lens; corners by None"""
    seg=[[]]
    for q in prof:
        if q is None:seg.append([seg[-1][-1]])
        else:seg[-1].append(q)
    t=np.arange(n)*2*np.pi/n
    for s in seg:
        s=A(*s);P=np.stack([S(ring(r,n),h) for r,h in s]);n0=np.stack([N(ring(r,n)) for r,_ in s]);d=np.gradient(s,axis=0);rad=np.stack([U(S(ring(r+.05,n))-S(ring(r-.05,n))) for r,_ in s]);k=U(np.c_[-d[:,1],d[:,0]]);k*=-1   # the profile runs inward
        nn=U(n0*k[:,1][:,None,None]+rad*k[:,0][:,None,None]);grid(P,nn,m,True)
turned([(R_OUT,H),(R_OUT-.04,H-.42),None,(R_OUT-.2,H-.42),None,(R_OUT-.23,H-.1),(R_OUT-.32,H+.01),(R_OUT-.5,H+.05),(5.25,H-.03),(5.14,H-.07),None,(5.0,H-.16),(R_IN+.1,H-.17),(R_IN,H-.22),None,(R_IN,HR-.05)],'redlens',64)
# ---- ribbed lenses
def cross(poly,u):
    a=poly;b=np.roll(a,-1,0);k=(a[:,0]>u)!=(b[:,0]>u);a,b=a[k],b[k];return np.sort(a[:,1]+(u-a[:,0])/(b[:,0]-a[:,0])*(b[:,1]-a[:,1]))
def ribs(poly,pitch,amp,m,rows,sub=4,h0=HR,bowl=.5,bc=(0,0),valley=None):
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
def wall(poly,m,h1=HR-.03):
    P=np.stack([S(poly,H),S(poly,H-.04),S(poly,h1-.03)]);c=S(poly.mean(0));grid(P,np.stack([U(U(c-P[0])+N(poly)),U(c-P[1]),U(c-P[2])]),m,True)
ribs(ring(R_IN,96),.5,.17,'reflector',8,valley='orange');ribs(Zc,.5,.17,'reflector',5,bc=(-8.4,-.1));ribs(Zr,.56,.1,'redlens',4,3,HR+.03,.3,(8,-.4));wall(Zc,'redlens');wall(Zr,'redlens')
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
flush('tail_lamp')
# ---- screw and nuts
sp=A(TX,YS,ZT);addobj(bolt(sp,(0,0,1),.8,'zinc',.5));pr=[(.3,.1)]
for k in range(5):pr+=[(.2,-.32-k*.22),(.29,-.42-k*.22),(.2,-.5-k*.22)]
addobj(lathe('t',pr+[(.05,-1.95),(0,-2.0)],sp,(0,0,1),'zinc',10));flush('tail_lamp_screw')
nuts=[]
for a_,z in STUD:
    p=at(a_,z,WB-PAD-TP);nuts.append(p);h=.3/np.cos(np.pi/6)
    addobj(lathe('n',[(.3,0),(.95,0),(.95,.1),(.62,.24),(.5,.24)],p,-d,'zinc',24));fx,fy,fz=frame(-d);g=csg.prism([(.55/np.cos(np.pi/6)*np.cos(t),.55/np.cos(np.pi/6)*np.sin(t)) for t in np.arange(6)*np.pi/3],.62,p-d*.14,-d,ez,.05)-csg.rod(p,p-d*2,.3,16);addsolid(g,'zinc',25)
flush('tail_lamp_nuts')
R=lambda q:[round(float(c),3) for c in q];JN={}
def jn(k,a,b,t,at_,dr,size,src,by):JN[k]=dict(a=a,b=b,type=t,at=R(at_),dir=R(dr),size=size,src=src,by=by)
Mn='manual 770840218'
jn('tail_lamp.tab','body','tail_lamp','face',sp-[0,0,T_],(0,0,1),1.4,Mn,['tail_lamp_screw']);jn('tail_lamp_screw.thread','body','tail_lamp_screw','thread',sp-[0,0,T_],(0,0,1),.6,Mn,'itself');jn('tail_lamp_screw.seat','tail_lamp','tail_lamp_screw','rest',sp,(0,0,1),1.2,Mn,'rests')
for i,((a_,z),p) in enumerate(zip(STUD,nuts),1):
    jn(f'tail_lamp.stud.{i}','body','tail_lamp','face',at(a_,z,WB-PAD),-d,1.8,Mn,['tail_lamp_nuts']);jn(f'tail_lamp_nuts.{i}','tail_lamp','tail_lamp_nuts','thread',p-d*.3,-d,.6,Mn,'itself');jn(f'tail_lamp_nuts.{i}.seat','body','tail_lamp_nuts','rest',p,-d,1.8,Mn,'rests')
json.dump(JN,open('/tmp/w/s2/tlamp.json','w'),indent=1);print({k:v['at'] for k,v in JN.items()},'axis',R(d))
bpy.data.libraries.write('/tmp/w/s2/tlamp.blend',OUT,fake_user=True)
