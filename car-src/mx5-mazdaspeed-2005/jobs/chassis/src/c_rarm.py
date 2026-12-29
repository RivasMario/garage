"""Rear lower and upper arm of the driver's side with their bushings and bolts (manual 580736093, 580820987)."""
from ch import *
import json,manifold3d as m
c=csg;L,U,SH,BR=hp.R_LOW,hp.R_UP,hp.R_SHOCK,hp.R_BAR
O=np.array(hp.R(0,0,0));rel=lambda p:np.array(p,float)-O
EAR=.4                                          # thickness of the subframe's ears, between sleeve end and cam plate / washer
def sstep(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
# ------------------------------------------------ pressed sheet boxes: outline in plan, one edge profile all the way round
def outline(pts,ends,dmax,seg=2.6,de=1.45):
    """plan outline, corners drawn as easy curves (short ones at the ends inside the tubes), evenly divided"""
    A=np.array(pts,float);K=len(A);o=[]
    for i in range(K):
        p,u,v=A[i],A[i-1]-A[i],A[(i+1)%K]-A[i];lu,lv=np.linalg.norm(u),np.linalg.norm(v);d=de if min(abs(p[0]-e) for e in ends)<.01 else dmax
        a,b=p+u/lu*min(d,.47*lu),p+v/lv*min(d,.47*lv);k=max(3,int(np.degrees(math.pi-math.acos(np.clip(u@v/lu/lv,-1,1)))/11));t=np.linspace(0,1,k+1)[:,None];o+=list((1-t)**2*a+2*t*(1-t)*p+t*t*b)
    P=[]
    for a,b in zip(o,o[1:]+o[:1]):
        k=max(1,int(np.ceil(np.linalg.norm(b-a)/seg)));P+=[a+(b-a)*i/k for i in range(k) if np.linalg.norm(b-a)>1e-3]
    P=np.array(P);e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];n=np.c_[e[:,1],-e[:,0]]
    q=n+np.roll(n,1,0);return P,q/(1+(n*np.roll(n,1,0)).sum(1))[:,None]
def shell(pn,prof):
    """closed solid: rings of the outline moved out by off at height z, prof from the bottom to the top"""
    P,N=pn;K=len(P);v=np.vstack([np.c_[P+N*o,np.full(K,z)] for o,z in prof]);f=[]
    for i in range(len(prof)-1):
        for j in range(K):a,b=i*K+j,i*K+(j+1)%K;f+=[(a,b,b+K),(a,b+K,a+K)]
    t=lambda k:np.array(m.triangulate([v[k*K:(k+1)*K,:2]])).astype(int)
    f=np.vstack([np.array(f),t(0)[:,::-1],t(len(prof)-1)+(len(prof)-1)*K]);g=c.M(m.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status()
    for o,z in prof:
        Q=P+N*o;e=np.roll(P,-1,0)-P;k=((np.roll(Q,-1,0)-Q)*e).sum(1)<=0
        if k.any():print('OUTLINE FOLDS at offset',round(o,2),np.round(P[k][:6],1).tolist())
    return g
def edge(top,bot,seam,fl=.45):
    """edge of two pressed halves: shallow pan below, flange with the welded seam, deep half above with a rounded edge"""
    r=.62;return [(-.75,bot),(-.42,bot+.1),(-.25,bot+.35),(-.18,seam-.25),(fl-.05,seam-.22),(fl,seam-.17),(fl,seam-.03),(fl-.1,seam),(fl,seam+.03),(fl,seam+.17),(fl-.05,seam+.22),(.08,seam+.26)]+[(-.16-r+r*math.cos(a),top-r+r*math.sin(a)) for a in np.linspace(0,math.pi/2,5)]+[(-.16-r-.09,top)]
def holes(g,void,H,t):
    """round holes (x, y, radius, top) in the upper half, each with a dished edge and a lip turned down into the box"""
    lip=[c.rev([(r,T-.6),(r+.2,T-.6),(r+.2,T-.05),(r,T-.05)],(x,y,0),(0,0,1),24) for x,y,r,T in H]
    dish=[c.rev([(0,T-.13),(r+.16,T-.13),(r+.5,T+.02),(0,T+.02)],(x,y,0),(0,0,1),24) for x,y,r,T in H]
    return c.cut(c.union([c.cut(g,[void]+dish)]+lip),[c.Z(T-1,T+1,x,y,r,24) for x,y,r,T in H])
def bead(ps,r=.15,n=5,step=.42):
    """a weld bead laid along points, with its scales"""
    p=c.spline(ps,6);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=max(4,int(s[-1]/step*2));q=np.linspace(0,s[-1],k+1);p=np.c_[[np.interp(q,s,p[:,i]) for i in range(3)]].T
    return c.pipe(p,lambda t:r*(.5 if t in(0,1) else 1.12 if round(t*k)%2 else .92),n,raw=True)
def root(xc,yc,w,r,side,prof):
    """weld bead where a leg (half width w) runs into a tube of radius r; side +1: the leg leaves towards +x"""
    f=[p for p in prof if abs(p[1])<r and p[0]<.13][4:];q=[(o,z) for o,z in f if z>f[0][1]-1e-6];a=[(xc+side*math.sqrt(r*r-z*z),yc-w-o,z) for o,z in q];return bead(a+[(x,2*yc-y,z) for x,y,z in a[::-1]],.17)
def under(xc,yc,w,r,side,z):x=xc+side*math.sqrt(r*r-z*z);return bead([(x,yc-w+.3,z),(x,yc,z),(x,yc+w-.3,z)],.15)
# ------------------------------------------------ bushed tube along y
def tubed(p,S,T,r,hole=.62,n=30):
    """arm tube T long, pressed-in bushing: outer can, rubber with turned-out lips, steel sleeve S long. Returns (solid tube, bore, pieces)"""
    p=np.array(p,float);d=(0,1,0);h=T/2;s=S/2;w=.3;e=min(.24,s-h-.14);ri=r-w
    ring=lambda pr:c.rev(pr+[(a,-b) for a,b in pr[::-1]],p,d,n)
    tube=ring([(0,h),(r-.07,h),(r,h-.07)])
    can=ring([(ri-.12,h+.05),(ri+.02,h+.05),(ri+.02,h-.4)])
    rub=ring([(.9,s-.3),(1.12,s-.3),(1.3,h-.3),(ri-.4,h-.3),(ri-.24,h+e),(ri+.1,h+e),(ri+.16,h+e-.06),(ri+.16,h-.01),(ri-.05,h-.01)])
    slv=ring([(hole+.05,s),(.97,s),(1.03,s-.06)])
    q=c.Y(p[1]-9,p[1]+9,p[0],p[2],hole,20)
    return tube,c.Y(p[1]-h-1,p[1]+h+1,p[0],p[2],ri,n),[c.paint(can,'zinc'),c.paint(rub-c.Y(p[1]-9,p[1]+9,p[0],p[2],.95,20),'bushrub'),c.paint(slv-q,'steel')]
def saddle(p,r,w,a0,a1,t=.2):
    """end of the upper half lapped round the tube: angles from +x towards +z"""
    p=np.array(p,float);A=np.radians(np.linspace(a0,a1,12));pts=[(p[0]+(r+t)*math.cos(a),p[2]+(r+t)*math.sin(a)) for a in A]+[(p[0]+(r-.1)*math.cos(a),p[2]+(r-.1)*math.sin(a)) for a in A[::-1]]
    g=c.place(c.cs([(x,-z) for x,z in pts]).extrude(2*w),(0,p[1]-w,0),(0,1,0),(1,0,0))
    a=A[-1];x,z=p[0]+(r+.04)*math.cos(a),p[2]+(r+.04)*math.sin(a)
    side=[bead([(p[0]+(r+.03)*math.cos(b),p[1]+s*(w+.03),p[2]+(r+.03)*math.sin(b)) for b in A[2:]],.11) for s in(-1,1)]
    return c.union([g,bead([(x,p[1]-w,z),(x,p[1],z),(x,p[1]+w,z)],.13)]+side)
# ================================================ rear lower arm
f,r_,o=rel(L['front']),rel(L['rear']),rel(L['out']);of=o+(0,L['out_front_y'],0);or_=o+(0,L['out_rear_y'],0);xi,xo=f[0],o[0]
eye=rel(SH['eye']);lug=rel(BR['lug']);es=SH['eye_sleeve']/2;WF,WO=1.75,1.5;TOP,BOT,SEAM=1.95,-1.75,-.95
zl=lambda x:f[2]+(o[2]-f[2])*(x-xi)/(xo-xi)
A=[(xi-.9,f[1]-WF),(xi+4,f[1]-WF),(xi+9.5,f[1]-.3),(xo-8,of[1]-2.75),(xo-4,of[1]-WO),(xo+.9,of[1]-WO),(xo+.9,of[1]+WO),(xo-3.6,of[1]+WO),(xo-5.4,-4.0),(xo-5.7,0),(xo-5.4,4.0),(xo-3.6,or_[1]-WO),(xo+.9,or_[1]-WO),(xo+.9,or_[1]+WO),(xo-3.2,or_[1]+WO),
   (eye[0]+4.0,eye[1]+2.75),(eye[0]+1.5,eye[1]+3.5),(eye[0]-3.5,eye[1]+4.1),(xi+9.5,r_[1]+.1),(xi+4,r_[1]+WF),(xi-.9,r_[1]+WF),(xi-.9,r_[1]-WF),(xi+4,r_[1]-WF),(xi+8.5,r_[1]-3.7),(46.3,8.2),(47.9,4),(48.2,0),(47.4,-4.2),(45,-7.9),(xi+8.5,f[1]+3.1),(xi+4,f[1]+WF),(xi-.9,f[1]+WF)]
pn=outline(A,(xi-.9,xo+.9),4);prof=edge(TOP,BOT,SEAM);body=shell(pn,prof)
void=shell(pn,[(-.8,BOT+.28),(-.5,BOT+.5),(-.42,TOP-.75),(-.62,TOP-.4),(-.95,TOP-.27)])
# raised field over the wide part: the cross step seen in the manual
fld=c.cs(np.c_[pn[0]]).offset(-1.15,m.JoinType.Round,2,40)^c.cs([(48.6,-20),(xo-3.4,-20),(xo-3.4,20),(48.6,20)]);fld=max(fld.offset(-.7,m.JoinType.Round,2,40).offset(.7,m.JoinType.Round,2,40).simplify(.02).decompose(),key=lambda q:q.area())
P=np.array(fld.to_polygons()[0]);e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];nn=np.c_[e[:,1],-e[:,0]];q=nn+np.roll(nn,1,0);fpn=(P,q/(1+(nn*np.roll(nn,1,0)).sum(1))[:,None])
STEP=.16;field_=shell(fpn,[(0,TOP-.2),(0,TOP),(-.2,TOP+STEP-.03),(-.28,TOP+STEP)])
leg=lambda a,b,t:a+(b-a)*t
HL=[(37.6,-14.55,.5),(41.6,-13.3,.85)];HF=[(45.7,-11.6,1.05),(51.2,-8.6,1.3),(57.4,-5.7,1.4),(51.3,4.2,.95)];HR=[(37.6,16.9,.6),(41.4,15.3,.9)];HF2=[(45.6,12.7,1.1)]
body=c.union([body,field_])
low=[(x,y) for x,y in((36.2,-14.6),(48.6,-9.8),(55.2,-2.6),(36.2,17.6),(49.0,9.2),(61.9,-7.5))]
zt=lambda x,y:TOP+STEP if fld.offset(-.1).__xor__(m.CrossSection.circle(.1).translate((x,y))).area()>.01 else TOP
g=holes(body,void,[(x,y,r,zt(x,y)) for x,y,r in HL+HF+HR+HF2],.27)
g=c.cut(g,[c.Z(BOT-1,BOT+.6,x,y,.45,18) for x,y in low])
g=c.union([g]+[root(xi,q[1],WF,L['tube_r'],1,prof) for q in(f,r_)]+[root(xo,q[1],WO,L['out_r'],-1,prof) for q in(of,or_)]+[under(xi,q[1],WF,L['tube_r'],1,BOT) for q in(f,r_)]+[under(xo,q[1],WO,L['out_r'],-1,BOT) for q in(of,or_)])
g=g.warp_batch(lambda v:np.c_[v[:,:2],v[:,2]+zl(v[:,0])])
# window for the shock: a collar through the box, its long sides drawn up into the two ears for the bolt
hx,tw=3.15,.4;zc=zl(eye[0]);sq=lambda a,b,r:c.cs([(-a,-b),(a,-b),(a,b),(-a,b)]).offset(-r).offset(r,m.JoinType.Round,2,40)
slab=lambda cs_,a,b:cs_.extrude(b-a).translate((eye[0],eye[1],a))
zb,zr=zc+BOT-.12,zc+TOP+STEP+.55
side=c.union([c.cs([(eye[0]-5,-(zb-1)),(eye[0]+5,-(zb-1)),(eye[0]+5,-zr),(eye[0]-5,-zr)]).extrude(12),m.CrossSection.batch_hull([m.CrossSection.circle(1.4,40).translate((eye[0],-eye[2])),c.cs([(eye[0]-2.7,-zr+.3),(eye[0]+2.7,-zr+.3),(eye[0]+2.5,-zr),(eye[0]-2.5,-zr)])]).extrude(12)])
side=c.place(side,(0,eye[1]-6,0),(0,1,0),(1,0,0))
inn=slab(sq(hx,es,1.55),zb-2,eye[2]+5);collar=(slab(sq(hx+tw,es+tw,1.85),zb,eye[2]+3)^side)-inn
rim=lambda z,rr,out:bead([(eye[0]+a*1.0,eye[1]+b*1.0,z+(a*(o[2]-f[2])/(xo-xi))) for a,b in np.vstack([sq(hx+out,es+out,1.9).to_polygons()[0]]*1)[list(range(0,len(sq(hx+out,es+out,1.9).to_polygons()[0])))+[0]]],rr,5,.5)
g=c.cut(g,[slab(sq(hx+.1,es+.1,1.6),zb-1,eye[2]+3)]);g=c.union([g,collar,rim(zc+TOP+STEP,.14,tw),rim(zc+BOT,.11,tw)])
yf=eye[1]-es-tw                                 # weld nut on the front ear: the shock bolt comes from behind and has no nut of its own
wn=c.union([c.Y(yf+.05,yf-.22,eye[0],eye[2],1.12,28),c.Y(yf-.2,yf-1.0,eye[0],eye[2],.98,6),c.Y(yf-.99,yf-1.12,eye[0],eye[2],.98,6,.8)]+[bead([(eye[0]+1.12*math.cos(a+t),yf-.02,eye[2]+1.12*math.sin(a+t)) for t in(-.3,0,.3)],.11,5,.22) for a in(math.pi/2,math.pi*7/6,-math.pi/6)])
# lug for the stabilizer link: bent plate on the rear wall
rw=np.array(sorted(p for p in pn[0].tolist() if p[1]>10.5 and p[0]>42 and p[1]>25.5-.27*p[0]));xw=lambda x:float(np.interp(x,rw[:,0],rw[:,1]))
lx,ly,lz=lug;t=.2;wy=float(xw(lx));base=zl(lx)
pl=[m.CrossSection.circle(1.2,36).translate((ly,lz)),c.cs([(wy-.5,base+TOP-.35),(wy-.5,base-.75),(wy+.25,base-.75),(wy+.25,base+TOP-.35)])]
plate=c.place(m.CrossSection.batch_hull(pl).extrude(2*t),(lx-t,0,0),(1,0,0),(0,1,0))
foot=c.hull(*[c.ball((x,float(xw(x))+.06,zl(x)+z),.2,10) for x in(lx+.05,lx+2.1) for z in(-.35,1.05)])
lugw=[bead([(lx+s*(t+.02),wy+.02-s*.0,base-.5),(lx+s*(t+.02),wy-.05,base+.4),(lx+s*(t+.02),wy-.15,base+1.3)],.14) for s in(-1,)]+[bead([(x,float(xw(x))+.05,zl(x)+1.25) for x in(lx+.1,lx+1.1,lx+2.15)],.13),bead([(lx+2.3,float(xw(lx+2.3))+.03,zl(lx)+z) for z in(-.4,.3,1.1)],.13)]
g=c.union([g,wn,plate,foot]+lugw)
g=c.cut(g,[c.Y(yf-2,eye[1],eye[0],eye[2],hp.R_SHOCK['bolt']/2,24),c.Y(eye[1],eye[1]+es+2,eye[0],eye[2],hp.R_SHOCK['bolt']/2+.03,24),c.X(lx-1,lx+1,ly,lz,.51,24)])
def tidy(ob):
    """flat areas as few well shaped triangles: slivers from the exact cuts would show as streaks"""
    me=ob.data;bm=bmesh.new();bm.from_mesh(me);n=lambda:sum(1 for e in bm.edges if len(e.link_faces)!=2);t=[n()]
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=4e-4);t.append(n())
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.12),verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'});t.append(n())
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY');t.append(n())
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=4e-4);bmesh.ops.triangulate(bm,faces=bm.faces[:]);t.append(n());print(ob.name,'open edges on the way',t)
    for _ in range(3):                          # two walls that meet in one point: a hair apart, so that nothing welds them later
        bm.normal_update();T=bmesh.ops.find_doubles(bm,verts=bm.verts[:],dist=4e-4)['targetmap'];near=set(T)|set(T.values())
        for v in near:v.co-=v.normal*.0012
    bm.to_mesh(me);bm.free();me.set_sharp_from_angle(angle=math.radians(32));return ob
def arm(name,g,tubes,sad):
    ts=[tubed(*t) for t in tubes];g=c.union([g]+[t[0] for t in ts]+sad);g=c.cut(g,[t[1] for t in ts]);g=c.union([c.paint(g.simplify(.004),'armblk')]+[p for t in ts for p in t[2]]).simplify(.0015);return tidy(c.make(name,g.translate(tuple(O)),'armblk',col,MATS,32))
os_=2*(L['out_rear_y']-5.1);OL=L['out_len']      # outer sleeves: the inner ends leave 2 x 5.1 for the knuckle's tube
arm('rear_lower_arm',g,[(f,L['sleeve'],L['tube_len'],L['tube_r']),(r_,L['sleeve'],L['tube_len'],L['tube_r']),(of,os_,OL,L['out_r']),(or_,os_,OL,L['out_r'])],
    [saddle(q,L['tube_r'],1.35,38,112) for q in(f,r_)]+[saddle(q,L['out_r'],1.15,140,72) for q in(of,or_)])
# ================================================ rear upper arm
f2,r2,o2=rel(U['front']),rel(U['rear']),rel(U['out']);xu,xv=f2[0],o2[0];IN=2.9;tk=.4;W2=1.6;ya,yb=o2[1]-IN-tk,o2[1]+IN+tk;xe=xv-3.0
B=[(xu-.9,f2[1]-W2),(xu+3.4,f2[1]-W2),(xu+7.5,f2[1]-.6),(xu+13,f2[1]+2.4),(xv-6.4,ya-.05),(xe,ya),(xe-.4,o2[1]),(xe,yb),(xv-6.4,yb+.05),(xv-9.6,yb+.8),(xu+10.5,yb+2.0),(xu+7.2,r2[1]-.9),(xu+3.2,r2[1]+W2),(xu-.9,r2[1]+W2),(xu-.9,r2[1]-W2),(xu+3,r2[1]-W2),(xu+5.2,r2[1]-4.4),(xu+6,(f2[1]+r2[1])/2),(xu+5.2,f2[1]+4.4),(xu+3,f2[1]+W2),(xu-.9,f2[1]+W2)]
T2,B2,S2=1.6,-1.45,-.75;pn2=outline(B,(xu-.9,xe),3,2.2);prof2=edge(T2,B2,S2,.42)
Z2=c.spline([(xu-2,f2[2],0),(xu,f2[2],0),(xu+3.5,f2[2]-.05,0),(xu+8,f2[2]+.45,0),(xu+13,f2[2]+2.1,0),(xu+18,o2[2]-1.5,0),(xe,o2[2]-.02,0),(xv,o2[2],0)],8);zu=lambda x:np.interp(x,Z2[:,0],Z2[:,1]);su=lambda x:1+.68*sstep(xu+12,xe-.5,x)
wrp=lambda v:np.c_[v[:,:2],zu(v[:,0])+v[:,2]*su(v[:,0])]
b2=shell(pn2,prof2);v2=shell(pn2,[(-.75,B2+.27),(-.48,B2+.5),(-.42,T2-.7),(-.6,T2-.38),(-.84,T2-.25)])
# stiffening swage down the middle, as the crease lines in the manual
H2=[(xu+6.6,f2[1]+1.15,.5),(xu+6.3,r2[1]-1.35,.5),(xu+11.0,-3.7,.85),(xu+15.2,-3.0,.6)]
g2=holes(b2,v2,[h+(T2,) for h in H2],.25);g2=c.cut(g2,[c.Z(B2-1,B2+.6,x,y,.4,16) for x,y in((xu+5.6,f2[1]+.3),(xu+5.0,r2[1]-.3),(xu+12.8,-3.4))])
g2=c.union([g2]+[root(xu,q[1],W2,U['tube_r'],1,prof2) for q in(f2,r2)]+[under(xu,q[1],W2,U['tube_r'],1,B2) for q in(f2,r2)]);g2=g2.refine_to_length(1.5).warp_batch(wrp).simplify(.006)
# fork: the side walls run on as two ears with turned-out edges, the upper half laps over them
X0=xv-6.6;zt_=lambda x:float(zu(x)+T2*su(x));zb_=lambda x:float(zu(x)+S2*su(x));dip=lambda x:float(zb_(x)-.12-(zb_(x)-.12-zbot)*sstep(X0+.6,xe+.6,x))
zbot,xend=o2[2]-2.35,xv+2.05;xs=np.linspace(X0,xe+.8,9);cap_=.3
poly_=[(xe-1.5,zb_(xe-1.5)+.05),(xe-1.5,zt_(xe-1.5)-1.2),(xe+.1,zt_(xe)-.8),(xend,zt_(xe)-.8)]+[(xend-.55+.55*math.cos(t),zbot+.55-.55*math.sin(t)) for t in np.linspace(0,math.pi/2,6)]+[(x,dip(x)) for x in xs[::-1]]+[(X0,zb_(X0)+.05)]
def ear(s):
    y0=o2[1]+s*IN;y1=y0+s*tk;pl=lambda q,a,b:c.place(q.extrude(b-a),(0,a,0),(0,1,0),(1,0,0));full=c.cs([(x,-z) for x,z in poly_]);R_=.62*float(su(xe))
    # edge turned outwards along the lower and the outboard side
    band=(full-full.offset(-.28,m.JoinType.Round,2,30))^c.cs([(X0+.05,-dip(X0)-1),(xe+.3,-o2[2]),(xend-.3,-o2[2]-1.9),(xend+1,-o2[2]-1.9),(xend+1,-zbot+1),(X0+.05,-zbot+1)])
    band=max(band.decompose(),key=lambda q:q.area())
    # the upper half runs on over the ear in the same rounded edge and is turned in over the knuckle's bushing
    X_=np.linspace(xe-1.6,xend,8);sec=lambda x:[(x,y1,o2[2]+.5)]+[(x,y1-s*(.16*float(su(x))*0+R_*(1-math.cos(t))),zt_(min(x,xe))-R_*(1-math.sin(t))) for t in np.linspace(0,math.pi/2,7)]+[(x,y0-s*.8,zt_(min(x,xe))),(x,y0-s*.8,o2[2]+.5)]
    top=c.loft([sec(x) for x in X_]);a,b=sorted((y0,y0-s*3));under_=c.hull(*[c.ball((x,y,z),.06,6) for x in(xe-1.7,xend+1) for y in(y0-s*.06,y0-s*2) for z in(o2[2]-1,zt_(xe)-cap_-.45)],*[c.ball((x,y0-s*y,zt_(xe)-cap_-.06),.06,6) for x in(xe-1.7,xend+1) for y in(.45,2)])
    top=top-under_;cr=c.cs([(xe-2,y0-s*1.2),(xend,y0-s*1.2),(xend,y1+s*.4),(xe-2,y1+s*.4)]).offset(-.35).offset(.35,m.JoinType.Round,2,30);top=top^cr.extrude(80).translate((0,0,-40))
    return c.union([pl(full,*sorted((y0,y1))),pl(band,*sorted((y0,y1+s*.42))),top])
g2=c.union([g2,ear(-1),ear(1)])
seam=[bead([(xe-1.52,o2[1]+s*(IN+tk+.02),z) for z in np.linspace(zb_(xe-1.5)+.25,zt_(xe-1.5)-1.0,4)],.12) for s in(-1,1)]
inner=[bead([(xe-.03,o2[1]+s*(IN-.02),z) for z in(o2[2]-1.5,o2[2],o2[2]+1.6)],.14) for s in(-1,1)]
g2=c.union([g2]+seam+inner);g2=c.cut(g2,[c.Y(o2[1]-6,o2[1]+6,xv,o2[2],U['out_bolt']/2+.03,24)])
arm('rear_upper_arm',g2,[(q,U['sleeve'],U['tube_len'],U['tube_r']) for q in(f2,r2)],[saddle(q,U['tube_r'],1.2,36,112) for q in(f2,r2)])
# ================================================ bolts, all along y
YV=np.array([0,1.,0])
def shank(a,s,ln,r,tl):
    """from the seat a (rel) along s*y, ln long, with tl cm of thread at the end"""
    b=a+YV*s*ln;k=b-YV*s*tl;return c.union([c.paint(c.rod(a-YV*s*.1,k+YV*s*.02,r,20),'zinc'),c.paint(c.rod(k-YV*s*.1,k+YV*s*.05,r,20,r*.8),'zinc'),c.thread(k,b-YV*s*.08,r,.17,'zinc',10),c.paint(c.rod(b-YV*s*.12,b,r*.86,12,r*.62),'zinc')])
def cam(p,s,mark=True):
    """eccentric plate .3 thick from p along s*y, notch at the rim, scale ticks"""
    q=p+YV*s*.3;e=np.array([0,0,-.45]);R=1.9;g=c.rod(p+e,q-YV*s*.05+e,R,40)+c.rod(q-YV*s*.051+e,q+e,R,40,R-.05);cu=[c.rod(p-YV*s*1+e+(0,0,R+.05),q+YV*s*1+e+(0,0,R+.05),.3,14)]
    for a in(-50,-25,25,50):
        a=math.radians(a);d=np.array([math.sin(a),0,math.cos(a)]);cu.append(c.hull(c.ball(q+e+d*(R-.42),.05,6),c.ball(q+e+d*(R+.02),.05,6)))
    return c.paint(c.cut(g,cu),'zinc')
def nut_(p,s,r=.98):
    d=YV*s;q=lambda h:p+d*h;return c.paint(c.union([c.rod(q(0),q(.2),1.3,28),c.rod(q(.19),q(.32),1.24,28,1.0),c.rod(q(.2),q(1.12),r,6)^c.rod(q(0),q(1.3),1.3,28,.86),c.rod(q(1.1),q(1.2),.78,20,.72)]),'zinc')
def lockw(p,s):
    """split spring washer .28 thick"""
    q=p+YV*s*.28;g=c.rod(p,q,1.08,30)-c.rod(p-YV,q+YV,.6,20);return c.paint(g-c.hull(*[c.ball(p+(x,s*y,z),.045,6) for x,y,z in((-.06,-.05,.5),(-.06,-.05,1.2),(.1,.33,.5),(.1,.33,2.2))]),'steel')
def head(p,s):return c.paint(c.bolt(p,YV*s,.98,washer=1.33),'zinc')
def one(gs):return c.union(gs)
def done(name,gs):c.make(name,c.union(gs).translate(tuple(O)),'zinc',col,MATS,32)
def fast(mid,sleeve,s,cams):
    """head towards s*y, nut on the other side; the manual puts both heads between the two bushings"""
    a=mid+YV*s*(sleeve/2+EAR);b=mid-YV*s*(sleeve/2+EAR)
    if cams:h=a+YV*s*.3;n=b-YV*s*.3;return [cam(a,s),cam(b,-s),head(h,s),shank(h,-s,abs(h-n)[1]+1.55,.6,2.6),nut_(n,-s)]
    n=b-YV*s*.28;return [head(a,s),shank(a,-s,abs(a-n)[1]+1.55,.6,2.6),lockw(b,-s),nut_(n,-s)]
done('rear_lower_arm_bolts',fast(f,L['sleeve'],1,1)+fast(r_,L['sleeve'],-1,1))
done('rear_upper_arm_bolts',fast(f2,U['sleeve'],1,0)+fast(r2,U['sleeve'],-1,0))
a=of-YV*os_/2;b=or_+YV*os_/2;done('rear_lower_arm_outer_bolt',[head(a,-1),shank(a,1,abs(b-a)[1]+1.55,.6,2.8),nut_(b,1)])
a2=o2+YV*(IN+tk);b2_=o2-YV*(IN+tk);n2=b2_-YV*.28;done('rear_upper_arm_outer_bolt',[head(a2,1),shank(a2,-1,abs(a2-n2)[1]+1.55,.6,2.6),lockw(b2_,-1),nut_(n2,-1)])
# ================================================ joints, straight from the hardpoints
J={};w=lambda p:[round(float(v),3) for v in np.array(p)+O]
def jo(k,a,b,t,at,d,size,src,by):J[k]=dict(a=a,b=b,type=t,at=w(at),dir=d,size=size,src=src,by=by)
for k,q in(('front',f),('rear',r_)):jo('rear_lower_arm.'+k,'rear_subframe','rear_lower_arm','bore',q,[0,1,0],L['bolt'],'manual 580736093',['rear_lower_arm_bolts'])
for k,q in(('front',f2),('rear',r2)):jo('rear_upper_arm.'+k,'rear_subframe','rear_upper_arm','bore',q,[0,1,0],U['bolt'],'manual 580820987',['rear_upper_arm_bolts'])
jo('rear_lower_arm_bolts.subframe','rear_subframe','rear_lower_arm_bolts','clamp',f+YV*(L['sleeve']/2+EAR),[0,1,0],L['bolt'],'manual 580736093','itself')
jo('rear_upper_arm_bolts.subframe','rear_subframe','rear_upper_arm_bolts','clamp',f2+YV*(U['sleeve']/2+EAR),[0,1,0],U['bolt'],'manual 580820987','itself')
jo('rear_lower_arm_outer_bolt.arm','rear_lower_arm','rear_lower_arm_outer_bolt','clamp',a,[0,-1,0],L['out_bolt'],'manual 580736093','itself')
jo('rear_upper_arm_outer_bolt.arm','rear_upper_arm','rear_upper_arm_outer_bolt','clamp',a2,[0,1,0],U['out_bolt'],'manual 580820987','itself')
json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../joints/rarm.json'),'w'),indent=1)
# ---- clearances: spring and shock body, drive shaft
E,T=rel(SH['eye']),rel(SH['top']);ob=bpy.data.objects['rear_upper_arm'];v=np.array([x.co[:] for x in ob.data.vertices])-O;d=(T-E)/np.linalg.norm(T-E);w_=v-E;print('upper arm to spring axis',round(float(np.linalg.norm(w_-(w_@d)[:,None]*d,axis=1).min()),2),'(spring 5.8)')
for n in('rear_upper_arm','rear_lower_arm'):v=np.array([x.co[:] for x in bpy.data.objects[n].data.vertices])-O;k=v[:,0]<66;print(n,'to axle line',round(float(np.hypot(v[k,1],v[k,2]).min()),2),'(keep',hp.R_SHAFT_R,')')
save('rarm')
