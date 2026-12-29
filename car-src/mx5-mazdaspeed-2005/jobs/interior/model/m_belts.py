"""Seat belt, driver's side: retractor, guide, cover, bezel, one continuous webbing, tongue, buckle, bolts. python3 m_belts.py -> out/belts.blend"""
import os,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cab import *
import csg,manifold3d as mf
from csg import M,paint,union,cut,rod,rev,prism,place,hull,loft,pipe,basis
from PIL import Image
ar=lambda *v:np.array(v,float)
un=lambda v:np.array(v,float)/np.linalg.norm(v)
IN=ar(-1,0,0)
# ------------------------------------------------ materials
def textures():
    """webbing: once across (u 0..1 = 4.8, tiles too: the back continues round the edge), 2.4 long (v tile). One even weave over the
    whole width; every wave has whole periods in both directions, so nothing jumps between tiles or strips"""
    n=1024;y,x=np.mgrid[0:n,0:n]/n;c=lambda f:.5+.5*np.cos(2*np.pi*f)
    e=np.clip(np.minimum(x,1-x)/.035,0,1);e=e*e*(3-2*e)
    rib=c(36*x);tw=c(18*y+36*x)                       # fine ribs along the belt, a twill running over them
    pick=c(36*y+18*x)
    h=(rib*.55+tw*.5+pick*.18)*(.25+.75*e)+(1-e)*.3*c(24*y)
    s=n/512*1.9;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;q=np.stack([-dx,dy,np.ones_like(h)],-1);q/=np.linalg.norm(q,axis=-1,keepdims=True)
    os.makedirs(C+'/tex',exist_ok=True);Image.fromarray(((q*.5+.5)*255).round().astype('uint8')).save(C+'/tex/webbing_n.png')
    c_=(26+9*(tw*.6+rib*.4))[...,None]*ar(1,1,1.03);Image.fromarray(np.clip(c_,0,255).round().astype('uint8')).save(C+'/tex/webbing_c.png')
textures()
mat('beltweb',(36,36,38),.7,0,'../../../cabin/tex/webbing_n',.8,tex=C+'/tex/webbing_c.png',uvs=.2083)
mat('beltpl',(30,30,32),.42,0,'cast',.12,uvs=.6);mat('beltmetal',(138,135,126),.42,.85,'cast',.08,uvs=.6);mat('beltzinc',(150,140,116),.4,.85,'cast',.05,uvs=.6);mat('beltyel',(222,170,28),.45);mat('beltlab',(206,205,198),.6);mat('beltthread',(52,52,55),.7);mat('beltchrome',(205,206,208),.16,1)
col0=lib.col
def mk(n,g,m,ang=36,tol=.004):return csg.make(n,g.simplify(tol),m,col0,MATS,ang)
# ------------------------------------------------ solid helpers
def rbox(lo,hi,r,n=8):
    lo=ar(*lo);hi=ar(*hi);r=min(r,(hi-lo).min()/2-1e-3);n=8 if r>.1 else 4
    return hull(*[csg.ball([lo[k]+r if (i>>k)&1==0 else hi[k]-r for k in range(3)],r,n) for i in range(8)])
def rr(w,h,r,n=5):return rrect(w,h,r,n)
def ov(pts,cx=0,cy=0):return [(a+cx,b+cy) for a,b in pts]
def slab(pts,h,p,d,up,b=.05,n=2):
    """flat outline (along up, across) h thick from p along d with rounded edges (also for outlines that are not convex)"""
    c=csg.cs(pts);ls=[]
    J=mf.JoinType.Round
    for k in range(n):
        a=(k+1)/n*math.pi/2;o=b*(1-math.sin(a));z=b*(1-math.cos(a));z0=0 if k==0 else b*(1-math.cos(k/n*math.pi/2))
        ci=c.offset(-b*(1-math.sin(k/n*math.pi/2)),J,2,24) if k or b else c;co=c.offset(-o,J,2,24) if o>1e-6 else c
        # every step a thin tapered layer: a chamfer made of a hull per convex piece would fill hollows, so steps stay prisms
        ls.append(co.extrude(h-2*z0-2*(z-z0)*.5).translate((0,0,z0+(z-z0)*.5)))
    return place(union(ls),p,d,up)
def tomani(o):
    g=csg.solid(o);bpy.data.objects.remove(o);return g
def plate(pts,h,p,d,up,b=.05,holes=(),seg=2):
    """like slab but with truly rounded edges (bevel modifier); holes: (along up, across, radius) with small countersinks"""
    if sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))<0:pts=pts[::-1]
    g=tomani(poly('t',pts,h,'dark',b,seg=seg))
    cs=[]
    for u,v,r in holes:
        c=.04;cs.append(rev([(0,-1),(r+c+1+0,-1),(r+c,0),(r,c),(r,h-c),(r+c,h),(r+c+1,h+1),(0,h+1)],(u,v,0),(0,0,1),28))
    return place(cut(g,cs) if cs else g,p,d,up)
def sec(c,ax,ay,w,h,r,n=5):
    return [np.array(c)+np.array(ax)*a+np.array(ay)*b for a,b in rr(w,h,min(r,w/2-1e-3,h/2-1e-3),n)]
def ring(a,b,ri,ro,n=32,c=.03):
    n=min(n,24)
    """washer or sleeve from a to b"""
    a=ar(*a);b=ar(*b);h=np.linalg.norm(b-a);return rev([(ri,c),(ri+c,0),(ro-c,0),(ro,c),(ro,h-c),(ro-c,h),(ri+c,h),(ri,h-c)],a,b-a,n)
def thr(a,b,r,pitch=.27,n=12):
    L=float(np.linalg.norm(b-a));k=max(2,int(L/pitch));pr=[(0,0),(r*.84,0)]
    for i in range(k):y=L*i/k;pr+=[(r,y+.5*L/k),(r*.84,y+L/k)]
    return paint(rev(pr+[(0,L)],a,b-a,n),'beltzinc')
def fbolt(p,d,r,af,L,head=None,plain=0):
    """flange bolt: head seated at p facing d, shank with thread L long the other way"""
    p=ar(*p);d=un(d);rc=af/math.sqrt(3);h=head or af*.62;q=lambda s:p+d*s
    # hexagon with chamfered corners, washer face, dished top
    hx=rod(q(.1),q(h),rc,6)^rev([(0,-.1),(rc*1.01,-.1),(rc*1.01,h-.13*af),(rc*.84,h),(0,h)],p,d,24)
    g=union([hx,rev([(0,0),(rc*1.24,0),(rc*1.28,.05),(rc*1.24,.1),(rc*1.02,.17),(0,.17)],p,d,24)])-rev([(0,h-.07),(rc*.5,h-.07),(rc*.62,h+.01),(0,h+.01)],p,d,16)
    g=union([g]+([rod(q(.05),q(-plain),r,20)] if plain else [])).as_original();csg.COL[g.original_id()]='beltzinc'
    return union([g,thr(q(-plain+.02),q(-L+r*.5),r),paint(rod(q(-L+r*.55),q(-L),r*.84,18,r*.55),'beltzinc')])
def setorigin(o,p):
    p=V(p);o.data.transform(Matrix.Translation(-p));o.location=p;return o
OBJ=[]
MOVE={}                                      # filled below: entries for out/belts.r2.json
def done(n,o,j,p=None):
    o.name=n;o.data.name=n;setorigin(o,p or at(j));OBJ.append(o);return o
# ------------------------------------------------ the way of the webbing (everything on the belt is hung on this)
TH=.12;BW=4.8
E0=ar(*at('belt.webbing.reel'));TG=ar(*at('belt.tongue'));LO=ar(*at('belt.lower'));BZ=ar(*at('belt.bezel'));G=ar(*at('belt.upper'))
UP=ar(0,0,1);tp=.2;ZP=at('belt.anchor_cover').z-tp   # guide plate from ZP up
RB=.42;R=RB+TH/2+.005                       # bar of the guide, along x
ZB=ZP+1.8;B0=ar(E0[0],E0[1]-R,ZB)            # the belt comes straight up from the reel and meets the rear of the bar
# the belt line ledge (x 57..69, up to z 4.1, trim over it to 4.9, inner side x 56.6) stands in front of the tower, so the belt cannot drop
# straight: it goes over the inner front corner of the trim, turns a quarter and hangs with its flat side against the inner side of the ledge
WAY=[(58.3,199.7,8.2,42),(56.35,197.75,5.0,80),(55.95,197.1,1.6,90)]      # points of the middle line and how far the belt has turned there
TG=ar(59.3,196.9,-8);MOVE['belt.tongue']=dict(at=[59.3,196.9,-8],dir=[-.33,0,.944],pads=[[x,y,z] for x,z in((.28,-.42),(-.26,.39)) for y in(-2.0,0,2.0)],note='the belt runs aslant through the slot and lies on its two long edges (pads); the belt hangs past the inner side of the belt line ledge (trim x 56.6); at x 61, y 199.9 it would run through the ledge')
yv=ar(0,1,0);PSI=math.radians(130)
nq=lambda q:yv*math.cos(q)+UP*math.sin(q)
RS=1.72;SP=ar(E0[0],E0[1]+RS,E0[2]-5.65)     # spool: axis along x, belt leaves its front side straight up
MOVE['belt.webbing.guide']=dict(type='rest',at=[round(float(q),3) for q in B0+UP*RB],size=[4.4,.4],note='the flat belt lies on the top of the bar, straight above the reel')
MOVE['belt.webbing.reel']=dict(size=[4.8,.12],note='mouth of the belt guide on the reel: slot 5.1 x .3 round the belt 4.8 x .12; the belt goes straight up')
MOVE['belt.bezel']=dict(size=[8,4],note='8 along x, 4 along y (the belt lies across the car here); hole in the trim x +-3.35, y +-1.4')
JO={}
for k_,m_ in MOVE.items():JO[k_]=dict(json.load(open(C+'/anchors.json'))[k_]);JO[k_].update(m_)
def stations():
    P=[];N=[]
    k=22;turns=2.6;tot=int(k*turns)              # wound on the spool, then off its front
    for i in range(tot):
        a=math.pi+2*math.pi*(tot-i)/k;r=RS-(TH+.006)*(tot-i)/k;n=nq(a);P.append(SP+n*r);N.append(-n)
    L=ZB-SP[2];m=round(L/1.6)
    for i in range(m):P.append(ar(E0[0],E0[1],SP[2]+L*i/m));N.append(yv)
    for t in np.linspace(0,1,17):P.append(B0+nq(PSI*t)*R);N.append(nq(PSI*t))
    iG=len(P);bd=un(ar(0,TG[1]-LO[1],TG[2]-LO[2]));end=LO+bd*PLB+ar(XBAR-LO[0]-.125-TH/2-.012,0,0)
    a=P[-1];d0=un(np.cross(nq(PSI),ar(1,0,0)));d0*=-np.sign(d0[2])      # leaves the bar square to it
    W3=[ar(*w[:3]) for w in WAY];K=W3[-1];dt=un(TG-K)
    low=[TG+(end-TG)*t+ar(x,0,0) for t,x in((.36,-.25),(.60,-.1),(.82,-.12))]
    ctl=[a,a+d0*1.3]+W3+[K+(TG-K)*.45+ar(-.12,0,0),TG-dt*2.4,TG,TG+dt*2.4]+low+[end+bd*1.5,end]
    kn=[0]+list(np.cumsum([np.linalg.norm(q-p)**.5 for p,q in zip(ctl,ctl[1:])]))
    from scipy.interpolate import CubicSpline,PchipInterpolator
    cs_=CubicSpline(kn,np.array(ctl),bc_type=((1,d0*1.2),(2,np.zeros(3))));tt=np.linspace(0,kn[-1],1500);cv=cs_(tt)
    an=PchipInterpolator([kn[0]-1,kn[0],kn[2],kn[3],kn[4],kn[-1]],[0,0]+[w[3] for w in WAY]+[90])(tt)
    Lc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cv,axis=0),axis=1))];s0=Lc[np.argmin(np.linalg.norm(cv-TG,axis=1))]
    ss=np.unique(np.r_[np.arange(.35,14,.5),np.arange(14,s0-2.4,.8),np.arange(s0-2.4,s0+2.4,.24),np.arange(s0+2.4,Lc[-1]-.3,.6),Lc[-1]]);cv=np.stack([np.interp(ss,Lc,cv[:,i]) for i in range(3)],1);an=np.radians(np.interp(ss,Lc,an))
    for i,(s,p) in enumerate(zip(ss,cv)):
        T=un(cv[min(len(cv)-1,i+1)]-(cv[i-1] if i else a));w=ar(-math.cos(an[i]),math.sin(an[i]),0);n=un(np.cross(w,T))
        q=(s-s0)/.62;P.append(p-n*.19*q*math.exp(.5*(1-q*q)));N.append(n)
    iE=len(P)
    # round the bar of the lower plate and back up behind itself
    cx=ar(XBAR,end[1],end[2]);r=.125+TH/2+.012;dn=-bd
    for t in np.linspace(0,1,11)[1:]:
        q=math.pi*t;n=IN*math.cos(q)+dn*math.sin(q);P.append(cx+n*r);N.append(n)
    main=np.array(P[iG:iE]);mn=np.array(N[iG:iE])
    for s in np.arange(.5,4.6,.45):
        d=np.abs((main-end)@bd-s);i=int(np.argmin(np.where(np.linalg.norm(main-end,axis=1)<9,d,9)));k=min(1,s/1.4);k=k*k*(3-2*k)
        base=main[i]+bd*(s-(main[i]-end)@bd);g=(2*r)*(1-k)+(TH+.004)*k;P.append(base-mn[i]*g);N.append(-mn[i])
    P=np.array(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.array(N);N-=T*(N*T).sum(1)[:,None];N/=np.linalg.norm(N,axis=1)[:,None]
    return P,T,N,iG,iE,0
PLB=3.55;XBAR=LO[0]-.125-.32                  # the belt bar of the lower plate: distance from the bolt, x of its middle
P,T,N,iG,iE,_=stations()
iT=iG+int(np.argmin(np.linalg.norm(P[iG:iE]-TG,axis=1)))
# ------------------------------------------------ webbing
def webbing():
    n=len(P);W=np.cross(T,N)
    pr=[(-1,-.25),(-1,.25),(-.965,.5),(-.34,.5),(.34,.5),(.965,.5),(1,.25),(1,-.25),(.965,-.5),(.34,-.5),(-.34,-.5),(-.965,-.5)]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];vs=[];K=len(pr);U=np.r_[0,np.cumsum([math.hypot((a[0]-b[0])*BW/2,(a[1]-b[1])*TH) for a,b in zip(pr,pr[1:]+pr[:1])])];U=U/U[-1]*2      # u runs round the belt, two tiles, no jump
    for i in range(n):
        for a,b in pr:vs.append(P[i]+W[i]*a*BW/2+N[i]*b*TH)
    fs=[]
    for i in range(n-1):
        for j in range(K):fs.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
    uv=[(U[j+f],L[i+g]/2.4) for i in range(n-1) for j in range(K) for f,g in((0,0),(1,0),(1,1),(0,1))]
    for i in(0,n-1):
        e=[(j,((pr[j][0]+1)/2,(L[i]+pr[j][1]*TH)/2.4)) for j in range(K)];e=e[::-1] if i==0 else e;fs.append(tuple(i*K+j for j,_ in e));uv+=[u for _,u in e]
    o=obj('belt_webbing',vs,fs,'beltweb',uv=uv);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,60)
    parts=[o]
    # stitching of the sewn loop: a box with zigzag rows, laid into the outer face
    j=[i for i in range(iG,iE) if 1.15<(P[i]-P[iE-1])@(-T[iE-1])<4.35];sp=[P[i] for i in j];sn=[N[i] for i in j];sw=[W[i] for i in j];SL=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(sp,sp[1:])])]
    def on(l,w,h=0):
        g=lambda q:np.array([np.interp(l,SL,[v[k] for v in q]) for k in range(3)])
        return g(sp)+g(sw)*w+g(sn)*(TH/2+h)
    def stitch(pts,step=.46):
        out=[]
        for (l0,w0),(l1,w1) in zip(pts,pts[1:]):
            m=max(1,round(math.hypot(l1-l0,w1-w0)/step))
            for i in range(m):
                f=lambda t:(l0+(l1-l0)*t,w0+(w1-w0)*t);a,b=on(*f((i+.12)/m),.0),on(*f((i+.88)/m),.0);c=on(*f((i+.5)/m),.022)
                q=[a-(c-(a+b)/2)*1.2,c,b-(c-(a+b)/2)*1.2];g=[]
                d=un(b-a);nn=un(c-(a+b)/2);ww=np.cross(d,nn)
                V8=[x+ww*sx*.032+nn*sz*.02 for x in q for sx,sz in((-1,-1),(1,-1),(.55,1),(-.55,1))]
                F=[(0,1,2,3)]+[(4*k+e,4*k+4+e,4*k+4+(e+1)%4,4*k+(e+1)%4) for k in(0,1) for e in(1,2,3)]+[(11,10,9,8)]
                out.append((V8,F))
        return out
    X=SL[-1];a,b=.12,X-.12;z=[]
    z+=stitch([(a,-2.05),(a,2.05),(b,2.05),(b,-2.05),(a,-2.05)]);z+=stitch([(a,-2.05),(b,-.7),(a,.7),(b,2.05)]);z+=stitch([(b,-2.05),(a,-.7),(b,.7),(a,2.05)])
    vv=[];ff=[]
    for q,F in z:b0=len(vv);vv+=q;ff+=[tuple(b0+k for k in f) for f in F]
    o2=obj('st',vv,ff,'beltthread');bm=bmesh.new();bm.from_mesh(o2.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o2.data);bm.free();cubeuv(o2);parts.append(o2)
    # stop button under the tongue
    i=int(np.argmin([abs((P[k]-P[iT])@T[iT]-4.6) if iG<k<iE else 9 for k in range(n)]));p=P[i];nn=N[i]
    b=union([rev([(0,0),(.57,0),(.6,.05),(.55,.13),(.35,.2),(.2,.21),(0,.16)],p+nn*s*(TH/2-.012),nn*s,28) for s in(1,-1)]);parts.append(mk('bt',b,'beltpl'))
    # lower end plate: eye flat on the sill, stepped inboard where the belt goes round it
    bd=un(ar(0,TG[1]-LO[1],TG[2]-LO[2]));ac=np.cross(IN,bd);t=.25
    x1=LO[0]-XBAR-t/2
    half=[(-1.36,0),(-1.18,.72),(-.68,1.18),(0,1.36),(.62,1.27),(1.15,1.33),(1.65,1.75),(2.05,2.35),(2.5,2.8),(3.0,2.94),(3.42,2.9),(3.66,2.66),(3.7,2.2),(3.7,0)]
    cr=csg.spline([ar(*q) for q in half+[(a_,-b_) for a_,b_ in half[1:-1][::-1]]+half[:1]],3)[:-1]
    pl=tomani(poly('t',[(x,y) for x,y in cr],t,'dark',.055));hol=tomani(poly('t',ov(rr(.72,5.06,.2,4),PLB-.14-.36,0),2,'dark',0)).translate((0,0,-1))
    pl=pl-hol
    pl=pl.refine_to_length(.8)
    def wp(v):
        k=np.clip((v[:,0]-.95)/.95,0,1);k=k*k*(3-2*k);v=v.copy();v[:,2]+=x1*k;return v
    g=pl.warp_batch(wp).simplify(.004).transform(np.c_[bd,np.cross(IN,bd),IN,LO])
    g=cut(g,[rev([(0,-1),(.86,-1),(.86,0),(.82,.04),(.82,t-.04),(.86,t),(.86,2),(0,2)],LO,IN,36)]);parts.append(mk('pl',g,'beltmetal'))
    o=join('belt_webbing',parts);return o
done('belt_webbing',webbing(),'belt.lower')
# ------------------------------------------------ lower bolt: bush through the eye, washer, bolt
q=lambda x:LO+IN*x
g=union([paint(rev([(.575,0),(.8,0),(.8,.26),(1.12,.26),(1.15,.29),(1.15,.38),(1.12,.41),(.575,.41)],LO,IN,36),'beltpl'),paint(ring(q(.41),q(.55),.57,1.3,36),'beltzinc'),fbolt(q(.55),IN,.55,1.7,3.0,1.0,1.0)])
done('belt_lower_bolt',mk('b',g,'beltzinc'),'belt.lower_bolt')
# ------------------------------------------------ guide on the pillar
c0=B0[1]-G[1];YC=E0[0]-G[0];DZ=ZP-6.95        # guide and cover are drawn about the bolt with the belt on the -x side, then turned to the front
TURN=np.array([[0,-1,0,G[0]],[1,0,0,G[1]],[0,0,1,0]],float)
def guide():
    o_=ar(0,0,G[2]);cr=[(c0+.93,-1.7),(c0+.93,1.7),(c0+2.0,2.45),(c0+3.0,2.4),(-.9,1.75),(-.9,-1.75),(c0+3.0,-2.4),(c0+2.0,-2.45)]
    c=(csg.cs([(x,y) for x,y in cr][::-1])+mf.CrossSection.circle(1.75,48)).offset(-.3,mf.JoinType.Round,2,14).offset(.6,mf.JoinType.Round,2,32).offset(-.3,mf.JoinType.Round,2,14).simplify(.004).to_polygons()[0]
    pl=paint(plate([(x,y) for x,y in c],tp,(0,0,ZP),UP,(1,0,0),.05,[(0,0,.74)]),'seatsteel')
    b=lambda s_,x,z:ar(c0+x,s_,ZB+z);L=lambda x,y,z:ar(c0+x,y,z+DZ)
    h=[b(0,0,0),b(1.2,0,0),b(2.5,0,0),b(3.05,.1,-.1),b(3.42,.55,-.5),L(1.25,3.42,7.45),L(2.0,3.1,7.08),L(2.45,2.35,7.05),L(2.55,1.6,7.05)]
    sp=csg.spline([q*ar(1,-1,1) for q in h[1:]][::-1]+h,4);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sp,axis=0),axis=1))]
    rr_=lambda t:RB if abs(t-.5)<.3 else RB-.07*min(1,(abs(t-.5)-.3)/.12)
    lo=paint(pipe(sp,rr_,16,raw=True),'beltpl')
    sl=union([paint(rev([(.555,0),(.72,0),(.72,ZP-G[2]+tp),(.555,ZP-G[2]+tp)],o_,UP,32),'beltpl'),paint(ring(ar(0,0,ZP),ar(0,0,ZP+tp),.6,.8,32,.01),'beltpl')])
    return mk('g',union([pl,lo-place(M.cylinder(3,1.32,1.32,36),(0,0,ZP-1),UP),sl]).transform(TURN),'beltpl')
done('belt_guide',guide(),'belt.upper')
z=lambda h:G+UP*h
D=ZP-G[2]                                         # height of the four spacers
hd=D+tp
g=union([paint(rev([(.735,0),(1.23,0),(1.28,.05),(1.28,.2),(1.23,.25),(1.12,.3),(1.08,1.1),(1.05,1.13),(.735,1.13)],G,UP,30),'beltzinc'),paint(ring(z(1.13),z(2.05),.735,1.0,40,.05),'beltpl'),paint(ring(z(2.05),z(2.6),.735,.98,40,.06),'beltzinc'),paint(ring(z(2.6),z(D),.735,.95,36,.04),'beltpl'),
    paint(ring(z(hd),z(hd+.14),.57,.98,36),'beltzinc'),fbolt(z(hd+.14),UP,.55,1.4,hd+.14+2.35,1.0,3.6)])
done('belt_upper_bolt',mk('b',g,'beltzinc'),'belt.upper_bolt')
# ------------------------------------------------ cover over the bolt (1)
CX=c0+RB+TH+.27;CB=6.3+DZ                        # its flat inner wall stands right behind the belt; bottom edge
def cover():
    W0,H0,LX=5.8,3.5,2.05-CX
    def shape(o,flat=0):
        """half of a soft pillow behind a flat wall, the edge between them rounded"""
        w=W0/2-o;l=LX-o;h=H0-o;c=2.9;pts=[]
        def arch(x,i):                           # outline of the section at x, drawn in by i
            k=max(0,1-(x/l)**2.7);return [ar(CX+x,YC+math.copysign(max(0,(w*k**(1/4.2))*abs(math.cos(t))**(2/4.2)-i),math.cos(t)),CB+max(0,(h*k**(1/c))*math.sin(t)**(2/3.6)-i)) for t in np.linspace(0,math.pi,29)]
        for d,i in((o,.15-.6*o),(o+.045,.05),(o+.15,0)):pts+=arch(d,max(0,i))
        for t in np.linspace(.12,1,14):pts+=arch(l*math.sin(t*math.pi/2)**(2/2.7) if t<1 else l*.9995,0)
        return M.hull_points([tuple(p) for p in pts])
    inn=shape(.17);sh=shape(0)-inn-inn.translate((0,0,-.3))
    # mouths for the two legs of the guide
    m3=lambda x,zs:[rod((c0+x,YC+s_*(1.9 if x>1 else 2.45),z_+DZ),(c0+x,YC+s_*3.9,z_+DZ),.47,20) for z_ in zs]
    leg=[]
    for s_ in(1,-1):leg.append(hull(*m3(2.06,(7.1,5.5)),*m3(2.6,(7.1,5.5)),*m3(-.1,(7.55,5.5))))
    sh=cut(sh,leg);zr=ZP+tp-.002
    ribs=[M.cube((3.0,.14,3.6)).translate((-2.3,YC+y0-.07,zr)) for y0 in(-1.52,1.52)]+[M.cube((.14,3.04,3.6)).translate((-2.0,YC-1.52,zr))]
    ribs=union(ribs)^inn.translate((0,0,.06))
    return mk('c',union([sh,ribs]).transform(TURN),'beltpl',40,.002)
done('belt_anchor_cover',cover(),'belt.anchor_cover',(G[0],G[1],ZP+tp))
# ------------------------------------------------ slot frame in the quarter trim (4)
def bezel():
    c=ar(*at('belt.bezel'));o=[];w,l=8.0,4.0;ZN=-.8
    def ringloft(prof,n=6):
        """closed frame: section points (inset from the outer edge, height), swept round the rounded rectangle"""
        base=lambda i:rr(w-2*i,l-2*i,max(.25,1.15-i),n);K=len(base(0));k=len(prof);vs=[];f=[]
        for i,h in prof:vs+=[(c[0]+x,c[1]+y,c[2]+h) for x,y in base(i)]
        for a in range(k):
            for j in range(K):
                p,q_=a*K+j,a*K+(j+1)%K;r,s=((a+1)%k)*K+j,((a+1)%k)*K+(j+1)%K;f+=[(p,q_,s),(p,s,r)]
        f=np.array(f);v=np.array(vs)
        if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
        g=M(mf.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
    pr=[(0,0),(0,.07)]+[(.1-.1*math.cos(a),.1+.14*math.sin(a)) for a in np.linspace(.3,math.pi/2,3)]+[(.5,.25)]+[(.62+.21*math.sin(a),.04+.21*math.cos(a)) for a in np.linspace(.1,math.pi/2,4)]+[(.83,ZN+.05),(.81,ZN),(.71,ZN),(.69,ZN+.05),(.69,0)]
    g=ringloft(pr);legs=[]                      # neck stays above the top plate of the tower; four snap noses under the skin of the trim
    for sy in(-1,1):
        for x in(-2.1,2.1):
            y=c[1]+sy*(l/2-.76)
            legs.append(hull(*[csg.ball((c[0]+x+xx,y+sy*yy,c[2]+zz),.04,8) for xx in(-.32,.32) for yy,zz in((-.0,-.36),(.2,-.44),(-.0,-.74))]))
    return mk('z',union([g]+legs),'beltpl',40)
done('belt_bezel',bezel(),'belt.bezel')
# ------------------------------------------------ tongue
SLW=.76                                      # slot of the tongue: the belt runs through it aslant and lies on both long edges
def tongue():
    p=TG;t=un(P[iT+11]-P[iT-11]);n=N[iT];n=un(n-t*(n@t));a=math.radians(24);tt=t*math.cos(a)+n*math.sin(a);nn=n*math.cos(a)-t*math.sin(a);w=np.cross(nn,tt)
    f=lambda s,v,h=0:p+tt*s+w*v+nn*h
    # outline (along the tip, across): wings with the belt slot, waist, tip
    pts=[(-1.12,0),(-1.12,1.6),(-1.05,2.6),(-.8,3.15),(-.25,3.42),(.35,3.35),(.85,2.95),(1.2,2.4),(1.65,1.93),(2.1,1.74),(2.42,1.45),(2.6,.95),(2.64,0)]
    half=[(x,y) for x,y in pts];full=half+[(x,-y) for x,y in half[1:-1][::-1]]
    cr=csg.spline([ar(*q) for q in full]+[ar(*full[0])],5)[:-1];cr=[(x,y) for x,y in cr]
    def lay(o):                                  # rings of a pillow: thick in the middle, soft edge
        return np.array([list(q) for q in csg.cs(cr).offset(-o,mf.JoinType.Round,2,40).to_polygons()[0]])
    c=np.array(cr);nx=np.roll(c,-1,0)-np.roll(c,1,0);nx/=np.linalg.norm(nx,axis=1)[:,None];nor=np.stack([nx[:,1],-nx[:,0]],1)
    if (nor*(c-c.mean(0))).sum()<0:nor=-nor
    hh=lambda s:np.interp(s,[-1.2,-.5,.5,1.2,2.0,2.7],[.21,.24,.27,.36,.36,.26])
    rs=[]
    for k in np.linspace(-1,1,9):
        o=.2*(1-math.sqrt(max(0,1-k*k)));q=c-nor*o;z_=np.sign(k)*(1-(1-abs(k))**1.0)
        rs.append([f(s,v,hh(s)*math.sin(k*math.pi/2)) for s,v in q])
    m_=np.array([.55,0]);inn=lambda e,sg:[f(s,v,sg*hh(s)) for s,v in m_+(c-m_)*e]      # the faces curve too: rings to the middle
    grip=loft([inn(e,-1) for e in(.25,.5,.75)]+rs+[inn(e,1) for e in(.75,.5,.25)])
    sl=place(tomani(poly('t',[(x,y) for x,y in rr(SLW,5.25,.3,5)],2,'dark',0)),p-nn,nn,tt)
    # rounded mouth of the slot
    mo=[]
    for s in(1,-1):
        rs=[[f(x,y,s*h) for x,y in rr(SLW+2*e,5.25+2*e,.3+e,5)] for h,e in((.02,0),(.17,.0),(.21,.03),(.25,.09),(.27,.16),(.5,.4))];mo.append(loft(rs))
    grip=paint(cut(grip,[sl]+mo),'beltpl')
    tip=[(x+3.45,y) for x,y in rr(4.9,2.52,.72,7)]
    g=plate(tip,.26,p-nn*.13,nn,tt,.06);win=place(tomani(poly('t',ov(rr(1.15,1.3,.18,4),4.35,0),2,'dark',0)),p-nn,nn,tt)
    return mk('t',union([grip,paint(cut(g,[win]),'beltchrome')]),'beltpl',40)
done('belt_tongue',tongue(),'belt.tongue')
# ------------------------------------------------ retractor (2)
F=ar(*at('belt.retractor'));SC=ar(*at('belt.retractor_screw'))
def retractor():
    # drawn with the back plate on x 66 and the spool along y; TR turns it so that the spool lies along x and the back plate faces the rear
    F=ar(66,205,-36);SP=ar(63.78,205,-29.65);EX=SP[0]-RS;E0=ar(EX,205,SP[2]+5.65)
    W_=globals();TR=np.array([[0,-1,0,W_['E0'][0]+205],[1,0,0,W_['E0'][1]-EX],[0,0,1,W_['E0'][2]-E0[2]]],float)
    y0=F[1];x0=F[0];zS=SP[2];g=[];t=.2;ST='beltmetal';PL='beltpl'
    # back plate behind the spool, bent round to the plate on the side wall; ribs pressed in
    FW=W_['F'];YR=TR[1,3]+x0;ro=.42;yw=205-(FW[0]-ro-W_['E0'][0])-.03     # wall joint, rear face of the back plate, bend
    h0=FW[2]+1.7-TR[2,3]-F[2];bp=[(1.6,2.7),(12.2,2.7),(12.2,-2.7),(h0+8.9,yw-y0),(h0,yw-y0),(1.6,-2.7)]
    c=csg.cs(bp).offset(-.25,mf.JoinType.Round,2,14).offset(.25,mf.JoinType.Round,2,14).to_polygons()[0]
    g.append(paint(cut(plate([tuple(q) for q in c],t,F,IN,UP,.04),[hull(*[rod((x0+.1,y0+s_,F[2]+h),(x0-.5,y0+s_,F[2]+h),.22,14) for s_ in(-1.1,1.1)]) for h in(8.2,9.2,10.2)]),ST))
    # side plates with holes
    for s in(-1,1):
        ys=y0+s*2.7;pp=ov(rr(7.9,4.45,.55,5),zS-F[2]+.35,2.3);d=ar(0,-s,0)
        pl=tomani(poly('t',pp,.2,'dark',.04));B=np.c_[UP,IN,d];B4=np.c_[B,ar(x0,ys,F[2])]
        if np.linalg.det(B)<0:pl=pl.mirror((0,0,1)).translate((0,0,.2));B4=np.c_[UP,IN,-d,ar(x0,ys-s*.2,F[2])]
        pl=pl.transform(B4)
        ho=[rod((x0-xx,ys-1,F[2]+zz),(x0-xx,ys+1,F[2]+zz),r,18) for xx,zz,r in((1.0,2.95,.3),(3.4,3.0,.28),(1.0,9.9,.28))]
        g.append(paint(cut(pl,ho),ST))
        for xx,zz in((3.55,10.1),(1.0,2.95)):g.append(paint(union([rod((x0-xx,y0+s*2.6,F[2]+zz),(x0-xx,y0+s*2.9,F[2]+zz),.3,16)]),'beltzinc'))
    for xx,zz,r in((1.0,2.95,.2),(3.4,3.0,.18)):g.append(paint(rod((x0-xx,y0-2.75,F[2]+zz),(x0-xx,y0+2.75,F[2]+zz),r,16),'beltzinc'))      # tie rods
    # front bridge with three louvres
    br=plate(rr(3.05,5.4,.25,4),.2,(61.86,y0,-26.4),IN,UP,.04)
    lv=[hull(*[rod((61.3,y0+s,-26.4+h),(62.1,y0+s,-26.4+h),.16,14) for s in(-1.55,1.55)]) for h in(-.95,-.15,.65)]
    li=[hull(*[csg.ball((61.8,y0+s,-26.4+h+.2),.11,10) for s in(-1.55,1.55)]) for h in(-.95,-.15,.65)]
    g+= [paint(cut(br,lv),ST),paint(union(li),ST)]
    g+= [paint(M.cube((.5,.2,2.2)).translate((61.72,y0+s*2.6-.1,-27.6)),ST) for s in(-1,1)]
    # spool: core and flanges behind the wound belt
    rc=RS-(TH+.006)*2.6-TH/2+.02
    g.append(paint(rod((SP[0],y0-2.55,zS),(SP[0],y0+2.55,zS),rc,36),PL))
    for s in(-1,1):g.append(paint(ring((SP[0],y0+s*2.42,zS),(SP[0],y0+s*2.53,zS),.4,2.0,32,.02),PL))
    # belt guide on top of the frame
    a=rbox((60.95,y0-3.0,-25.4),(65.95,y0+3.0,-24.62),.14);b=rbox((61.1,y0-2.95,-24.9),(63.0,y0+2.95,-23.72),.3)
    zc=E0[2];sl=hull(*[csg.ball((E0[0]+x,y0+y,zc+z_),.03,6) for x,z_ in((-.12,.0),(.12,.0),(-.42,.95),(.42,.95)) for y in(-2.52,2.52)]),hull(*[csg.ball((E0[0]+x,y0+y,zc+z_),.03,6) for x,z_ in((-.12,.0),(.12,.0),(-.24,-1.6),(.24,-1.6)) for y in(-2.52,2.52)])
    g.append(paint(cut(union([a,b]),sl),PL))
    # rear side: round spring cover
    c=ar(SP[0],y0+2.72,zS);g.append(paint(rev([(0,0),(2.02,0),(2.05,.05),(2.05,.32),(1.98,.38),(1.86,.4),(1.82,.86),(1.74,.99),(1.55,1.05),(1.1,1.05),(1.02,.98),(.5,.98),(.42,1.09),(.3,1.13),(0,1.13)],c,(0,1,0),32),PL))
    sq=[]
    for an in(40,140,220,320):
        q_=c+ar(math.cos(math.radians(an))*2.12*.92,0,math.sin(math.radians(an))*2.6);sq.append(rod(q_-ar(0,.05,0),q_+ar(0,.35,0),.36,18));sq.append(hull(rod(q_-ar(0,.05,0),q_+ar(0,.2,0),.34,14),rod(c-ar(0,.05,0),c+ar(0,.2,0),.9,14)))
    g.append(paint(union(sq),PL));
    for an in(40,140,220,320):
        q_=c+ar(math.cos(math.radians(an))*2.12*.92,.35,math.sin(math.radians(an))*2.6);h=rev([(0,-.05),(.27,-.05),(.27,.03),(.2,.1),(0,.12)],q_,(0,1,0),20)
        g.append(paint(cut(h,[M.cube((.32,.2,.06),True).translate(tuple(q_+ar(0,.13,0))),M.cube((.06,.2,.32),True).translate(tuple(q_+ar(0,.13,0)))]),'beltzinc'))
    # front side: locking mechanism cover, ribbed, with the ball sensor below
    y1=y0-2.72;m_=hull(rod((SP[0],y1,zS+.3),(SP[0],y1-.95,zS+.3),2.02,26),rod((SP[0],y1,zS-1.4),(SP[0],y1-.95,zS-1.4),2.02,26));m2=hull(rod((SP[0],y1-.9,zS+.3),(SP[0],y1-1.2,zS+.3),1.95,26,1.72),rod((SP[0],y1-.9,zS-1.4),(SP[0],y1-1.2,zS-1.4),1.95,26,1.72))
    gr=[hull(rod((61.6,y1-1.24,zS+h),(65.2,y1-1.24,zS+h),.07,6)) for h in(-2.3,-1.9,-1.5,-1.1)]
    g.append(paint(cut(union([m_,m2]),gr),PL));g.append(paint(rbox((61.95,y1-1.05,zS-4.15),(65.0,y1+.02,zS-2.6),.25),PL))
    # pre-tensioner: gas generator, tube over the top into the cover, connector socket
    yt=200.6;xx=EX-.93      # beside the lock cover, in the front corner of the pocket
    tb=[(xx,yt,-32.6),(xx,yt,-29.5),(xx,yt,-26.2),(xx+.1,yt,-25.1),(xx+.6,yt+.15,-24.3),(xx+1.4,yt+.55,-24.2),(xx+2.0,yt+.95,-24.9),(xx+2.12,yt+1.08,-26.2),(xx+2.12,yt+1.08,-28.0)]
    g.append(paint(pipe(tb,.6,14,3),ST));g.append(paint(rev([(0,0),(.55,0),(.74,.12),(.74,2.3),(.7,2.42),(.6,2.5),(0,2.5)],(xx,yt,-34.7),UP,18),'beltzinc'))
    g.append(paint(ring((xx,yt,-32.0),(xx,yt,-31.55),.5,.72,32,.05),PL))
    for h in(-31.2,-28.3):                      # straps that hold the tube on the cover
        g.append(paint(union([ring((xx,yt,h-.3),(xx,yt,h+.3),.55,.7,32,.03),rbox((xx+.45,y1-1.4,h-.3),(xx+2.1,y1-1.12,h+.3),.06,8)]),ST))
    # socket: open box with two pins, yellow plug lock
    s0=ar(xx,yt,-34.7);so=rbox((xx-.75,yt-.55,-36.0),(xx+.75,yt+.55,-34.5),.12,10)-rbox((xx-.6,yt-.4,-36.6),(xx+.6,yt+.4,-35.2),.06,8)
    g.append(paint(union([so,rbox((xx-.3,yt-.68,-35.8),(xx+.3,yt-.45,-34.9),.05,8)]),'beltyel'));g+=[paint(rbox((xx+q_-.05,yt-.05,-35.8),(xx+q_+.05,yt+.05,-35.1),.02,6),'brass') for q_ in(-.25,.25)]
    g.append(paint(rbox((61.632,y0-1.4,-27.86),(61.72,y0+1.4,-27.6),.02,6),'beltlab'))
    # plate on the side wall with the bolt hole below and the screw hole above, and the bend between the two
    u1=YR-ro-FW[1]+.03;h1=SC[2]-FW[2];ol=[(-1.25,.5),(-1.25,-.5),(-.75,-1.1),(1.0,-1.35),(9.6,-1.35),(11.4,-1.0),(h1+.75,-.9),(h1+1.0,-.5),(h1+1.0,.5),(h1+.75,.9),(11.6,1.0),(10.6,u1),(1.7,u1),(.8,1.15),(-.75,1.1)]
    c=csg.cs(ol).offset(-.2,mf.JoinType.Round,2,14).offset(.2,mf.JoinType.Round,2,14).to_polygons()[0]
    wl=paint(plate([tuple(q) for q in c],t,FW,IN,UP,.04,[(0,0,.6),(h1,0,.36)]),ST)
    z0=FW[2]+1.74;z1=FW[2]+10.56;cc=ar(FW[0]-ro,YR-ro,0);be=(rod(cc+UP*z0,cc+UP*z1,ro,40)-rod(cc+UP*(z0-1),cc+UP*(z1+1),ro-t,40))^M.cube((2,2,40)).translate((cc[0],cc[1],-40))
    return mk('r',union([union(g).transform(TR),wl,paint(be,ST)]),PL,38,.011)
done('belt_retractor',retractor(),'belt.retractor')
g=union([paint(ring(F+IN*.2,F+IN*.34,.57,1.3,36),'beltzinc'),fbolt(F+IN*.34,IN,.55,1.7,2.6,1.0,.6)]);done('belt_retractor_bolt',mk('b',g,'beltzinc'),'belt.retractor_bolt')
g=fbolt(SC+IN*.2,IN,.3,1.0,1.9,.6);done('belt_retractor_screw',mk('b',g,'beltzinc'),'belt.retractor_screw')
# ------------------------------------------------ buckle
K0=ar(*at('belt.buckle'));KB=ar(*at('belt.buckle_bolt'))
XC=14.25;ANG=34                            # middle of the housing, its angle over level: it lies along the inner edge of the cushion as in photo 059
KS,KV,KX=.80,.87,.92;S0_=2.75               # size of the housing against its drawing (s 4.35..14.4); where it starts on the strap
def buckle():
    an=math.radians(ANG);ax=ax0=ar(0,-math.cos(an),math.sin(an));vv=ar(0,ax0[2],-ax0[1]);SH=.4;      # upright, no lean
    Ln=14.42;xw=un(np.cross(vv,ax)) if np.cross(vv,ax)[0]>0 else -un(np.cross(vv,ax))
    f=lambda s,v,x:ar(XC,K0[1],K0[2])+ax*((s-4.35)*KS+S0_)+vv*v*KV+xw*x*KX
    f0=lambda s,x:ar(XC+x,K0[1],K0[2])+ax0*s;x0_=ar(1,0,0)
    # housing: broad at the button, drawn in to the strap, soft edges
    from scipy.interpolate import PchipInterpolator as PI_
    ss=[4.35,4.39,4.47,4.6,4.9,5.4,6.0,6.7,7.5,8.3,9.1,9.9,10.7,11.5,12.4,12.7,13.4,14.0,14.18,14.32,14.4]
    vh=PI_([4.3,6.2,9.2,11.8,14.4],[2.35,2.9,4.05,4.5,4.3])(ss);xh=PI_([4.3,7.0,10.8,14.4],[1.35,2.1,3.05,3.15])(ss);vo=PI_([4.3,9.2,12,14.4],[-.35,-.06,.03,0])(ss)
    sh=[.3,.18,.07,0]+[0]*13+[.04,.12,.26];sh=(sh+[0]*21)[:21] if len(sh)<21 else sh[:21];sh=[.3,.18,.07]+[0]*15+[.05,.13,.27]
    rs=[[f(s,b+o,a+.14*(1-min(1,(s-4.35)/8)))for a,b in rr(x-2*e,v-2*e,.62*x/3+.12,7)] for s,v,x,o,e in zip(ss,vh,xh,vo,sh)]
    h=loft(rs);E1=Ln-.02
    # mouth: button on the tunnel side, tongue slot on the seat side
    def slot(s0,s1,x,w,v,r):return place(tomani(poly('t',rr(w*KX,v*KV,r*KX,5),(s1-s0)*KS,'dark',0)),f(s0,0,x),ax,xw)
    BX,SX=-.42,.98
    h=cut(h,[slot(13.2,15,BX,1.86,3.5,.3),slot(11.2,15,SX,.62,2.95,.14)])
    # parting line round the housing, grooves on the flat sides
    gr=[[f(s,0,a) for a in(0,)] for s in(0,)]
    def band(s,e,w):
        i=np.interp(s,ss,range(len(ss)));v,x,o=np.interp(s,ss,vh),np.interp(s,ss,xh),np.interp(s,ss,vo);r=.62*x/3+.12;c=.14*(1-min(1,(s-4.35)/8))
        return loft([[f(q,b+o,a+c) for a,b in rr(x+.4,v+.4,r+.2,5)] for q in(s-w/2,s+w/2)])-loft([[f(q,b+o,a+c) for a,b in rr(x-2*e,v-2*e,r-e,5)] for q in(s-w,s+w)])
    h=cut(h,[band(12.55,.045,.07)])
    h=paint(h,'beltpl')
    rim=paint(cut(slot(12.4,Ln-.0,SX,.62,2.95,.14),[slot(12,15,SX,.44,2.75,.08)]),'beltchrome');bot=paint(slot(11.2,11.5,SX,.62,2.95,.14),'dark')
    # button: slightly hollow, round edges
    bs=[(13.0,.0),(14.3,.0),(14.46,.03),(14.55,.1),(14.59,.2)];bt=[[f(s,b,BX+a) for a,b in rr(1.76-2*e,3.4-2*e,.27,4)] for s,e in bs]
    btn=paint(loft(bt)-rev([(0,-1),(3.2,-1),(3.2,0),(0,0)],f(14.55+3.12,-2,BX),vv,96).translate((0,0,0)),'buckred')
    # strap: steel, flat on the seat frame, stepped over to the middle of the housing
    t=.3;w=1.15;x1=K0[0]-t/2-XC;pth=[(0,x1),(1.5,x1),(1.85,x1*.9),(2.4,x1*.45),(2.8,x1*.14),(3.2,0),(4.3,0)]
    sp=[(s,x) for s,x in [(p[0],p[1]) for p in np.array([list(q) for q in spline([(a,b,0) for a,b in pth],.25)])[:,:2]]]
    # straight up to the bend so that the face on the frame stays flat
    sp=[(s,x1 if s<=1.5 else max(x,x1)) for s,x in sp]
    rs=[]
    for i,(s,x) in enumerate(sp):
        a,b=sp[max(0,i-1)],sp[min(len(sp)-1,i+1)];d=un(ax0*(b[0]-a[0])+x0_*(b[1]-a[1]));n=np.cross(d,vv);n=n*np.sign(n@xw);wd=w*(1 if s<1.3 else 1-.12*min(1,(s-1.3)/1.2))
        rs.append([f0(s,x)+vv*p+n*q_ for p,q_ in rr(2*wd,t,.07,2)])
    st=union([loft(rs),rev([(0,0),(1.28,0),(1.33,.05),(1.33,t-.05),(1.28,t),(0,t)],K0,IN,40)])
    st=paint(cut(st,[rev([(0,-1),(.7,-1),(.64,0),(.6,.04),(.6,t-.04),(.64,t),(.7,2),(0,2)],K0,IN,32)]),'beltmetal')
    # switch cable out of the housing, clipped to the strap, with the 2-way connector
    xg=K0[0]+1.25                            # down the gap between the side of the frame and the cushion
    cb=[f(5.2,-.95,-.05),f(4.2,-.98,-.08),ar(xg-.1,K0[1]-2.75,K0[2]+.05),ar(xg,K0[1]-2.4,K0[2]-.5),ar(xg,K0[1]-1.9,K0[2]-.9)]
    ca=paint(pipe(cb,.2,12,7),'loom');cd=un(cb[-1]-cb[-2]);cp=cb[-1]
    up=xw-cd*(xw@cd);up=un(up);wv=np.cross(cd,up)
    def bx(a0,a1,w_,h_,r=.08):return hull(*[csg.ball(cp+cd*a+up*u*(h_/2-r)+wv*v*(w_/2-r),r,8) for a in(a0+r,a1-r) for u in(-1,1) for v in(-1,1)])
    con=union([bx(-.05,1.9,1.25,.75),bx(-.25,.2,1.4,.9),bx(.55,1.75,.5,1.12,.05)])-bx(1.35,2.5,1.0,.5,.05)
    con=paint(con,'white' if 0 else 'connector')
    boot=paint(union([pipe([f(5.0,-.95,-.05),f(4.4,-.98,-.07),f(3.95,-1.02,-.08)],lambda t_:.34-.1*t_,14,5)]),'beltpl')
    o=mk('k',union([h,rim,bot,btn,st,ca,con,boot]),'beltpl',40)
    # lettering, sunk into the button
    R3=Matrix((V(vv)*-1,V(xw)*1,V(ax))).transposed()
    if R3.determinant()<0:R3=Matrix((V(vv),V(xw),V(ax))).transposed()
    tx=text('tx','PRESS',f(14.575,0,BX),.42,R3,'markw',FO,.03);cubeuv(tx)
    return join('belt_buckle',[o,tx])
done('belt_buckle',buckle(),'belt.buckle')
g=union([paint(ring(K0+IN*.3,KB+IN*.0,.57,1.25,36,.02),'beltzinc'),fbolt(KB,IN,.55,1.7,1.25,.95,.4),paint(rev([(.57,0),(.585,0),(.585,.31),(.57,.31)],K0,IN,28),'beltpl')])
done('belt_buckle_bolt',mk('b',g,'beltzinc'),'belt.buckle_bolt')
json.dump(JO,open(C+'/out/belts.r2.json','w'),indent=1)
save(OBJ,'belts');print('TOTAL',sum(len(o.data.loop_triangles) for o in OBJ))
