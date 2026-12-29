"""Driver's side trim: scuff plate, kick panel, quarter trim with cover and fixings, welts at the door opening.
A panel is a flat outline in its own (u, v) sheet, meshed with rounded rolled edges and holes, then bent into place by a map (u, v) -> car cm."""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
C0=os.path.dirname(os.path.abspath(__file__))
from shapely.geometry import Polygon,Point,LineString,box as sbox
from shapely import points as spoints,distance as sdist,contains_xy
from shapely.ops import unary_union
import bpy
from mathutils.geometry import delaunay_2d_cdt as cdt
from scipy.interpolate import PchipInterpolator as Pch
import cab
JF=C0+'/out/side_trim.r2.json'
# joints of this group changed in round 2, against the new metal (all others: anchors.json)
def J(i,**k):d=dict(cab.A[i]);d.update(k);return i,d
NEW=dict([
 J('trim.scuff',at=[66,126.15,-47.5],size=[9,94.3],note='ends at y 173.3: from there the floor climbs over the sill top; the foot of the quarter trim lies over the end'),
 J('trim.scuff.clip_a4',at=[67.6,168,-47.5],note='3.5 in front of the edge of the floor sheet on the sill (y 172)'),
 # x 64.3..66.1 over the sill is the lane of the cabin harness: all clips stand outboard of it
 *[J('trim.scuff.'+n,at=[67.6,y,-47.5]) for n,y in(('clip_a1',92),('clip_a2',119),('clip_a3',146),('pin_b',98))],
 J('trim.scuff.clip_c',at=[67.6,82,-47.5],note='hook clip under the raised front end'),
 J('trim.quarter',at=[66.05,196,-22.8],size=[4,3],note='flat back of the trim on the side wall. Moved down: at z -10 the trim already swings inboard to pass round the belt line ledge (x 57)'),
 J('trim.quarter.clip_a2',at=[66.05,194.4,-30.4],note='moulded clip. z -40 is under the floor shelf (z -33.3)'),
 J('trim.quarter.pin_b1',at=[66.7,170.2,-47.5],note='moulded pin, goes through a hole in the end of the scuff plate. At y 181 the floor lies over the sill top'),
 J('trim.quarter_cover',size=[2.0,3.4],note='small cap over the bolt, 3.4 along y'),
 # round 3: the real front pillar (inner face x 69.3, .36 deeper in the beads; holes .72 at y 73.4, z -29.8 and -22.6; rear face y 77.5)
 J('trim.front_side',at=[69.3,74.6,-37.8],size=[.3,8.4],note='standing rib of the panel on the flat rim of the pillar behind the pressed bead'),
 J('trim.front_side.clip_a',at=[69.3,75.0,-36],note='moulded clip, on the flat rim'),
 J('trim.front_side.pin_b1',at=[69.66,65.5,-33],note='moulded pin; in front of the interior fuse box'),
 J('trim.front_side.pin_b2',at=[69.3,73.4,-41.5],note='moulded pin, on the flat rim'),
 J('trim.seaming_welt',at=[69.75,190.91,-15],size=1,note='nose and lip on the edge of the quarter trim; its web runs back to the front face of the jamb (y 190.9). The metal has no flange along the edge of the trim'),
 J('trim.seaming_welt_front',at=[69.75,77.5,-26],size=.8,note='foot of the rubber on the rear face of the pillar; wraps round the corner, lip on the side trim')])
NEW['trim.seaming_welt.front']=dict(NEW['trim.seaming_welt_front'])      # mkanchors.py turns this old id into trim.seaming_welt_front
json.dump(NEW,open(JF,'w'),indent=1);cab.A.update(NEW)
from cab import *
import lib
mat('scufftrim',(30,30,32),.5,0,'rubber',.42,uvs=.5);mat('scuffalu',(196,199,203),.27,.95,'cast',.05,uvs=.4);mat('weltrub',(20,20,21),.68,0,'rubber',.3,uvs=.5)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ------------------------------------------------------------------ panel builder
def ringpts(poly,step,tol=.012):
    """outline points: close together in the corners, at most one step apart on the straights"""
    p=np.array(poly.simplify(tol).segmentize(step).exterior.coords)[:-1];return p if Polygon(p).exterior.is_ccw else p[::-1]
def inward(p,hole=False):
    a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None];t=a+b;t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[-t[:,1],t[:,0]];return -n if hole else n
def panel(name,out,holes,fmap,us,vs,m,t=.2,r=.35,skirt=.12,step=.6,sc=(1,1),hb=.07,uvk=None,ius=(2,2),fin_=None,along=None,inn=None,spots=(),dep_=None,e=2e-3,cube=False):
    """out, holes: shapely polygons with rounded corners. us, vs: lines of the inner grid. sc: stretch used only for triangulating"""
    k=uvk or MATS[m]['uvs'];U=[];D=[];F=[]
    def add(uv,d):b=sum(len(a) for a in U);U.append(uv);D.append(np.broadcast_to(d,len(uv)).astype(float));return b
    def strip(a,b,n):F.extend([(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)])
    arc=[(r*(1-math.cos(q)),-r*(1-math.sin(q))) for q in np.radians((0,18,36,54,72,90))]    # d from edge, depth: q 90 = full in
    p=ringpts(out,step);n=len(p);N=inward(p);O=[add(p,-r-skirt)]+[add(p+N*d,z) for d,z in arc];ri=r-t
    for a,b in zip(O,O[1:]):strip(a,b,n)
    ia=[(t+ri*(1-math.cos(q)),-t-ri*(1-math.sin(q))) for q in np.radians((0,45,90))]
    I=[add(p+N*t,-r-skirt)]+[add(p+N*d,z) for d,z in ia];strip(I[0],O[0],n)
    for a,b in zip(I,I[1:]):strip(b,a,n)
    fo=[(p+N*arc[-1][0],O[-1])];fi=[(p+N*ia[-1][0],I[-1])]
    for h in holes:
        p=ringpts(h,step,.006);n=len(p);N=inward(p,True)
        R=[add(p,-t)]+[add(p+N*hb*(1-math.cos(q)),-hb*(1-math.sin(q))) for q in np.radians((0,45,90))]
        for a,b in zip(R,R[1:]):strip(b,a,n)
        fo.append((p+N*hb,R[-1]));fi.append((p,R[0]))
    def fill(loops,us,vs,dep,flip,clear):
        reg=Polygon(loops[0][0],[l[0] for l in loops[1:]]);g=np.stack(np.meshgrid(us,vs,indexing='ij'),-1).reshape(-1,2);g=g[contains_xy(reg,g[:,0],g[:,1])]
        if along is not None:                                      # rows that follow a curved edge instead of the straight grid
          for q,ds,w in along:
            Lq=LineString(q);g=g[(sdist(spoints(g),Lq)>w+.35)|(g[:,1]>1.0)];k_=1 if not flip else 2
            for d in ds[::k_]:
                c=np.array(Lq.segmentize(.9*k_).coords);c=np.array([Lq.interpolate(x).coords[0] for x in np.arange(0,Lq.length,1.2*k_)]);T_=np.gradient(c,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];c=c+np.c_[T_[:,1],-T_[:,0]]*d
                c=c[c[:,1]<.4];g=np.vstack([g,c[contains_xy(reg,c[:,0],c[:,1])]])
        for (cx,cy),rs in spots:                                   # round rows about a pad or hole
            g=g[np.hypot(g[:,0]-cx,g[:,1]-cy)>rs[-1]+.3]
            for i,q in enumerate(rs):w=np.linspace(0,2*np.pi,max(24,int(q*2*np.pi/.62)),False)+i*.13;c=np.c_[cx+q*np.cos(w),cy+q*np.sin(w)];g=np.vstack([g,c[contains_xy(reg,c[:,0],c[:,1])]])
        S_=np.array(sc);sg=Polygon(loops[0][0]*S_,[l[0]*S_ for l in loops[1:]]).boundary;g=g[sdist(spoints(g*S_),sg)>clear]
        b=add(g,dep);P=np.vstack([l[0] for l in loops]+[g]);ix=np.concatenate([np.arange(len(l[0]))+l[1] for l in loops]+[np.arange(len(g))+b])
        ce=[];o_=0
        for l in loops:nl=len(l[0]);ce+=[(o_+e,o_+(e+1)%nl) for e in range(nl)];o_+=nl
        rv=cdt([V(q) for q in P*S_],ce,[],0,1e-9);om=[q[0] for q in rv[3]];assert len(om)==len(P),(name,len(om),len(P))
        T=np.array([[om[v] for v in q] for q in rv[2]]);c=P[T].mean(1);T=T[contains_xy(reg,c[:,0],c[:,1])]
        F.extend([tuple(int(v) for v in (q[::-1] if flip else q)) for q in ix[T]])
    cl=.3*step*min(sc)
    fill(fo,us,vs,0,False,cl);fill(fi,*(inn or (us[::ius[0]],vs[::ius[1]])),-t,True,cl)
    U=np.vstack(U);D=np.concatenate(D);Dk=D.copy()
    if dep_:D=D*dep_(U[:,0],U[:,1])
    f=lambda a,b:np.stack(fmap(a,b),-1)
    P=f(U[:,0],U[:,1])
    if fin_:P=np.where((Dk<-t+1e-6)[:,None],np.stack(fin_(U[:,0],U[:,1]),-1),P)
    du=f(U[:,0]+e,U[:,1])-f(U[:,0]-e,U[:,1]);dv=f(U[:,0],U[:,1]+e)-f(U[:,0],U[:,1]-e);nn=np.cross(du,dv);nn/=np.linalg.norm(nn,axis=1)[:,None]
    if panel.side(nn)<0:nn=-nn
    o=obj(name,P+nn*D[:,None],F,m,uv=[(a*k,b*k) for a,b in U]);bm=bmesh.new();bm.from_mesh(o.data)
    bad=[x for x in bm.edges if not x.is_manifold];
    if bad:print('OPEN EDGES',name,len(bad))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>3]);bm.to_mesh(o.data);bm.free();sm(o,50);return o
rnd=lambda p,r:p.buffer(-r,quad_segs=8).buffer(2*r,quad_segs=8).buffer(-r,quad_segs=8)
dense=lambda *seg:np.unique(np.round(np.concatenate([np.arange(a,b+1e-6,s) for a,b,s in seg]),4))
def clip(j,deep=1.1,back=.1,m='plastic'):
    """moulded arrow clip: pad flat on the joint plane, split arrow head on the far side"""
    d=-axis(j);p=at(j);r=A[j]['size']/2
    return lathe('c',[(0,-back),(r*2.1,-back),(r*2.1,0),(r*.72,0),(r*.72,.28),(r*1.12,.42),(r*1.12,.5),(r*.35,deep),(0,deep)],p,d,m,14)
def pin(j,deep=1.4,back=.1,m='plastic'):
    d=-axis(j);p=at(j);r=A[j]['size']/2
    return lathe('p',[(0,-back),(r*2.2,-back),(r*2.2,0),(r,0),(r,deep-.12),(r*.7,deep),(0,deep)],p,d,m,14)
def post(j,L,m='plastic'):
    """post between the back of the panel and the pad of a clip"""
    r=A[j]['size']/2;return lathe('q',[(0,0),(r*1.5,0),(r*1.5,L),(0,L)],at(j),axis(j),m,14)
def origin(o,j):
    p=at(j);o.data.transform(Matrix.Translation(-p));o.location=p;return o
def pushpin(name,j,seat):
    """two-part plastic push fastener: head on the trim, cross recess in the middle pin, split stem through the hole"""
    d=axis(j);p=at(j)+d*seat;r=A[j]['size']/2
    a=lathe(name,[(0,-1.5),(r*.45,-1.5),(r*.8,-1.1),(r*.95,-.7),(r*.8,-.45),(r*.8,0),(.82,0),(.86,.05),(.84,.12),(.7,.2),(.5,.23),(.47,.17),(.44,.17),(.42,.24),(.34,.28),(0,.29)],p,d,'plastic',22)
    x,y,z=frame(d);R=Matrix((x,y,z)).transposed()
    return join(name,[a]+[poly('k',rrect(w,h,.03,2),.012,'dark',0,R,p+z*.284) for w,h in((.46,.09),(.09,.46))])
# ------------------------------------------------------------------ scuff plate
sz=at('trim.scuff').z;SEC=np.array([tuple(q) for q in spline([(70.4,0,sz+.25),(69.3,0,sz+.42),(68.0,0,sz+.92),(66.4,0,sz+1.42),(64.4,0,sz+1.68),(62.6,0,sz+1.8),(61.55,0,sz+1.5),(61.05,0,sz+.8),(60.88,0,sz-.3),(60.8,0,sz-1.75),(60.75,0,sz-3.2),(60.7,0,sz-4.6)],.1)])
SL_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(SEC,axis=0),axis=1))];VM=SL_[-1];vofx=lambda x:float(np.interp(-x,-SEC[:200,0],SL_[:200])) if 0 else float(SL_[np.argmin(abs(SEC[:,0]-x)+(SEC[:,2]<sz)*9)])
BEAM1,BEAM2=119,163;YC=at('trim.scuff').y;YH=A['trim.scuff']['size'][1]/2;Y0,Y1=YC-YH,YC+YH
def rr(u,v,cu,cv,hu,hv,r):
    a=np.abs(u-cu)-hu+r;b=np.abs(v-cv)-hv+r;return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
fv0,fv1=vofx(69.15),vofx(63.75);FV=(fv0+fv1)/2;FH=(fv1-fv0)/2;BV=vofx(66.3);BY=134.0;RIBS=[vofx(66.3-s*.62) for s in(-1,1)]
FY0,FY1=Y0+11.5,Y1-11.0
def relief(u,v):
    d=rr(u,v,(FY0+FY1)/2,FV,(FY1-FY0)/2,FH,1.0);h=-.07*(1-ss(-.22,-.08,d))+.05*np.exp(-(d/.075)**2)
    for rv in RIBS:
        for a,b in((FY0+3.2,BY-9.6),(BY+9.6,FY1-3.2)):
            q=np.hypot(np.maximum(np.maximum(a-u,u-b),0),v-rv)/.29;h=h+.15*np.where(q<1,(1-np.minimum(q,1)**2)**.75,0)
    d=rr(u,v,BY,BV,7.62,1.27,.85);return h-.05*(1-ss(-.1,.0,d))
def lift(x,y):
    """the rear end of the plate, and the foot of the quarter trim on it, rise over the harness on its way up to the belt pillar"""
    return (.72*np.clip((y-167.4)/5.4,0,1.1)+.4*ss(171.2,172.5,y))*(1-ss(66.9,68.0,x))
def smap(u,v,rel=True):
    x=np.interp(v,SL_,SEC[:,0]);z=np.interp(v,SL_,SEC[:,2]);e=.03
    tx=np.interp(v+e,SL_,SEC[:,0])-np.interp(v-e,SL_,SEC[:,0]);tz=np.interp(v+e,SL_,SEC[:,2])-np.interp(v-e,SL_,SEC[:,2]);l=np.hypot(tx,tz)+1e-12
    h=relief(u,v) if rel else 0;x=x+h*tz/l;z=z-h*tx/l
    q=np.clip((Y0+8-u)/8,0,1.2);x=x-ss(-.8,.55,(Y0+8-u)/8)*np.clip((x-64)/6.4,0,1)*1.9;return x,u,z+3.1*q**2+lift(x,u)
panel.side=lambda n:n[:,2].sum()
def vend(u):   # lower edge of the inner side: down over the edge of the carpet; higher where the carpet climbs over the two seat beams
    z=-48.4+1.0*float(ss(84.5,88.2,u))-3.1*float(np.clip((Y0+8-u)/8,0,1))**2;b=max(float(ss(c-9.2,c-6.0,u)*(1-ss(c+6.0,c+9.2,u) if c==BEAM1 else 1)) for c in(BEAM1,BEAM2));z+=(-45.95-z)*b
    k=int(np.argmax(SEC[:,2]));return float(np.interp(-z,-SEC[k:,2],SL_[k:]))
so=rnd(Polygon([(Y0,0),(Y1,0)]+[(u,vend(u)) for u in np.linspace(Y1,Y0,140)]),.6);VX=max(q[1] for q in so.exterior.coords)
us=dense((Y0+.3,Y0+10.5,1.1),(FY0-.3,FY0+1.3,.18),(FY0+1.5,FY0+2.7,.5),(FY0+2.85,FY0+3.5,.11),(FY0+4,BY-10,2.7),(BY-9.75,BY-9.2,.11),(BY-9,BY-7.9,.4),(BY-7.7,BY-6.7,.2),(BY-6,BY+6,2.4),(BY+6.7,BY+7.7,.2),(BY+7.9,BY+9,.4),(BY+9.2,BY+9.75,.11),(BY+10,FY1-4,2.7),(FY1-3.5,FY1-2.85,.11),(FY1-2.7,FY1-1.5,.5),(FY1-1.3,FY1+.3,.18),(FY1+.9,Y1-.4,2.4))
vs=dense((.4,fv0-.3,.3),(fv0-.24,fv0+.3,.09),(fv0+.45,RIBS[0]-.45,.3),(RIBS[0]-.33,RIBS[0]+.33,.11),(RIBS[0]+.45,RIBS[1]-.4,.17),(RIBS[1]-.33,RIBS[1]+.33,.11),(RIBS[1]+.45,fv1-.4,.45),(fv1-.3,fv1+.24,.09),(fv1+.35,VX-.3,.42))
pb=at('trim.quarter.pin_b1');sp=panel('trim_scuff_plate',so,[Point(pb.y,vofx(pb.x)).buffer(A['trim.quarter.pin_b1']['size']/2+.06,quad_segs=5)],smap,us,vs,'scufftrim',r=.25,skirt=0,step=1.5,sc=(.12,1),inn=(dense((Y0+.4,Y0+11,1.1),(Y0+13,Y1-.5,2.8)),dense((.4,fv1-.3,1.1),(fv1,VX-.3,.42))),fin_=lambda a,b:smap(a,b,False))
# the bright insert: thin pressed plate in its recess, plain (its lettering cannot be read in the scan)
bo=rnd(sbox(BY-7.5,BV-1.15,BY+7.5,BV+1.15),.74)
def bmap(u,v):
    d=rr(u,v,BY,BV,7.5,1.15,.74);h=.03-.035*(1-ss(-.42,-.3,d));x,y,z=smap(u,v,False);return x+0*h,y,z+h
badge=panel('b',bo,[],bmap,dense((BY-7.4,BY-6.2,.2),(BY-6,BY+6,2),(BY+6.2,BY+7.4,.2)),np.linspace(BV-1.1,BV+1.1,17),'scuffalu',t=.05,r=.06,skirt=.12,step=.35,sc=(.3,1),ius=(3,3))
def under(j):   # lowest height of the plate's back over the joint plane, within the post
    p=at(j);r=A[j]['size']*.75;h=[]
    for a,b in((0,0),(r,0),(-r,0),(0,r),(0,-r)):x,y,z=smap(np.full(len(SL_),p.y+b),SL_,False);i=np.argmin(abs(x-p.x-a)+(z<p.z-.3)*9);h.append(z[i])
    return max(.05,min(h)-.12-p.z)
bits=[]
for n in('clip_a1','clip_a2','clip_a3','clip_a4','clip_c'):j='trim.scuff.'+n;bits+=[clip(j),post(j,under(j))]
j='trim.scuff.pin_b';bits+=[pin(j),post(j,under(j))]
scuff=origin(join('trim_scuff_plate',[sp,badge]+bits),'trim.scuff')
# ------------------------------------------------------------------ kick panel
KX=at('trim.front_side').x;fp=at('trim.front_side_fastener')
fr=[(78.9,-43.9),(78.2,-42.4),(77.4,-40.2),(77.0,-37.5),(76.95,-34),(76.95,-28),(76.95,-23.6)]
kr=[tuple(q)[:2] for q in spline([(a,b,0) for a,b in fr],.5)]
ko=rnd(Polygon(kr+[(73.2,-23.3),(72.8,-19.7)]+[tuple(q)[:2] for q in spline([(67,-19.9,0),(65.6,-19.6,0),(64.6,-19.3,0),(63.3,-19.3,0),(62.2,-20.2,0),(61.8,-22,0),(61.7,-27,0),(62.1,-33,0),(63.7,-37.6,0),(66.7,-41.4,0),(70.5,-43.9,0),(75,-45.2,0),(77.8,-45.4,0)],.4)]),.6)
RECESS=.35;KE=LineString(kr);HK=[Point(fp.y,fp.z).buffer(A['trim.front_side_fastener']['size']/2+.03,quad_segs=8)]
def kx(y,z):
    y=np.asarray(y,float);z=np.asarray(z,float);d=sdist(spoints(np.c_[y.ravel(),z.ravel()]),KE).reshape(y.shape)
    x=67.75+.85*(1-ss(0,2.2,d))**1.5
    x=x+RECESS*ss(0,1,(1-ss(-1.1,0,rr(y,z,67.6,-29.6,3.9,4.6,1.6))))          # shallow recess
    f=np.hypot(y-fp.y,z-fp.z);w=1-ss(1.25,2.5,f);return x*(1-w)+(KX-.2)*w
panel.side=lambda n:-n[:,0].sum()
def mkick(name,out):
    kick=panel(name,out,HK,lambda a,b:(kx(a,b),a,b),dense((61.5,81,.7)),dense((-45.5,-19,.7)),'trimblk',r=.36,skirt=.3,step=1.2,ius=(2,2),spots=(((fp.y,fp.z),(.75,1.2,1.6,2.0,2.45)),))
    bits=[]
    for n in('clip_a','pin_b1','pin_b2'):j='trim.front_side.'+n;p=at(j);bits+=[(clip if n[0]=='c' else pin)(j),post(j,max(.1,p.x-max(float(kx(p.y+a,p.z+b)) for a,b in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)))-.13))]
    xr=float(kx(74.6,-38))+.12
    bits+=[poly('r',rrect(KX-xr,A['trim.front_side']['size'][1],.12,2),.26,'plastic',.04,Matrix(((1,0,0),(0,0,-1),(0,1,0))),V(((xr+KX)/2,74.73,at('trim.front_side').z)))]      # standing rib
    return origin(join(name,[kick]+bits),'trim.front_side')
kn=rnd(ko.difference(sbox(67.3,-33.2,75.42,0)),.7);kn=max(kn.geoms,key=lambda g:g.area) if hasattr(kn,'geoms') else kn      # opening for the interior fuse box
RECESS=0;kick=mkick('trim_front_side',kn);RECESS=.35;kick_r=mkick('trim_front_side_r',ko)      # passenger's side: own mesh, still drawn on the driver's side
kfast=origin(pushpin('trim_front_side_fastener','trim.front_side_fastener',.2),'trim.front_side_fastener')
# ------------------------------------------------------------------ quarter trim
# Sheet (u,v): v is the height, then the way over the top. u runs along the plan: rear door pillar (u = y), hollow corner, front of the belt tower, round corner, inner side of the tower
from scipy.interpolate import LinearNDInterpolator
QX=at('trim.quarter').x;LO=at('belt.lower');TG=at('belt.tongue');qb=at('trim.quarter_bolt');qf=at('trim.quarter_fastener');bz=at('belt.bezel');gd=at('belt.upper');cv=at('trim.quarter_cover');b2=at('trim.quarter.pin_b2')
YF=201.2;XI=cv.x;R1,R2=.7,.85;UA=YF-R1;UB=UA+R1*math.pi/2;UC=UB+9.4;UD=UC+R2*math.pi/2;Y2=YF+R2;ui=lambda y:UD+y-Y2          # front of the tower, inner side; ends of the corners in u
RT=.9;ZL=4.85;ZTB=2.3;YL=193.75                                    # rounding of the top edge; top over the belt line ledge (metal 4.1); edge under the ledge; from YL on the trim goes over the ledge
LEAN=lambda y:(1.98-.28*ss(175.5,178,y)-.45*ss(177,182,y)-.45*ss(196,199,y))*ss(170.0,174,y)            # the foot leans inboard over the edge of the carpet
zsc=lambda x:np.interp(-np.asarray(x,float),-SEC[:60,0],SEC[:60,2])-.09;ZB=float(zsc(QX-.2))        # top of the scuff plate where the foot stands
EP=[(162.6,ZB+.3),(167.4,-44.4),(173.2,-40.6),(177.4,-35),(180.4,-28),(183.1,-19.3),(185.1,-12),(186.5,-4.6),(187.45,-1.3),(188.9,1.3)]
ED=[tuple(q)[:2] for q in spline([(a,b,0) for a,b in EP],.15)];EL=LineString(ED+[(191.5,5)]);FL=69.05
# the face swings inboard under the belt line ledge (x 57..69, y 188..203), the belt hangs in front of it
XS=Pch([180,187.4,189.4,191.5,192.5,193.6,196,230],[66.0,65.6,63.6,59.2,57.0,56.3,56.6,56.6])
CT=Pch([160,172,173,174,175,176,178,180,182,184,186,188,190,192,196,198,199.5,210],[-47.5,-46.83,-46.62,-46.3,-45.56,-44.53,-42.3,-40.04,-37.83,-35.95,-34.45,-33.2,-32.4,-32.2,-32.16,-32.05,-32.12,-32.2])       # surface of the carpet at its outer edge (highest at x 64.2..65.2), out/carpet.blend
smx=lambda a,b,k=.8:.5*(a+b+np.sqrt((a-b)**2+k*k))
BZ=lambda y:float(smx(zsc(QX-.2-LEAN(y)),CT(min(y,201))+.03,.3)*(1-ss(173.4,174.1,y))+(CT(min(y,201))+.03)*ss(173.4,174.1,y))            # lower edge: on the scuff plate, then on the carpet
top=lambda y:ZL+ZC*(1-ss(194.9,198.2,y))+(bz.z-ZL)*ss(199.0,201.9,y);ZC=.68        # over the ledge as high as the belt line cover: its two ribs (top z 5.3) go under the trim
Bd=np.array([TG.y-LO.y,TG.z-LO.z]);Bd=Bd/np.linalg.norm(Bd);Bc=np.array([Bd[1],-Bd[0]]);lp=lambda s_,w:(LO.y+Bd[0]*s_+Bc[0]*w,LO.z+Bd[1]*s_+Bc[1]*w)     # frame of the belt's lower plate
# opening round the lower end plate of the belt: follows the plate with .15 to spare up to where it lifts off the trim; a raised rim round it
anc=unary_union([Point(LO.y,LO.z).buffer(1.5,quad_segs=10),LineString([lp(1.3,-1.45),lp(1.3,1.45)]).buffer(.4,quad_segs=6)]).convex_hull
def rim(u,z):
    f=np.ravel(np.broadcast_to(u,np.shape(z)) if np.ndim(z) else u);g=np.ravel(np.broadcast_to(z,np.shape(u)));d=sdist(spoints(np.c_[f,g]),anc);s_=(f-LO.y)*Bd[0]+(g-LO.z)*Bd[1]
    return ((1-ss(.42,.72,d))*(1-ss(.1,1.0,s_))).reshape(np.shape(u))
def xpil(y,z):
    d=sdist(spoints(np.c_[np.ravel(np.minimum(y,199.)),np.ravel(np.minimum(z,3))]),EL).reshape(np.shape(y))
    low=QX-.2-.4*ss(-20.4,-18.9,z);low=low-LEAN(y)*(1-ss(.1,4.6,(z-BZv(y))*np.interp(y,[173,176,182,190],[1,.68,.72,1])))            # step at half height; foot leans over the edge of the carpet
    x=low+(XS(y)-low)*ss(-15,3.2,z);return x+(FL-x)*(1-ss(0,3.0,d))**1.6
_by=np.linspace(160,205,400);_bz=np.array([BZ(q) for q in _by]);BZv=lambda y:np.interp(y,_by,_bz)
# upper part: from the opening edge under the hollow belt line cover (box x 64.4..71, y 188.7..195.3, lower edge z 1.4), then round the front and the end of the ledge plate (x 57..63.9, y 188.7, z 2.7..4.1)
U0=EP[-1][0];BX=64.22                                              # u of the edge at the top; the sheet over the ledge ends beside the box
def _round(P,r,n=10):
    o=[np.array(P[0],float)]
    for a,b,c in zip(P,P[1:],P[2:]):
        a,b,c=(np.array(q,float) for q in(a,b,c));p=(a-b)/np.linalg.norm(a-b);q=(c-b)/np.linalg.norm(c-b);h=math.acos(np.clip(p@q,-1,1))/2;k=min(r/math.tan(h),.45*min(np.linalg.norm(a-b),np.linalg.norm(c-b)));o+=[(1-t)**2*(b+p*k)+2*t*(1-t)*b+t*t*(b+q*k) for t in np.linspace(0,1,n)]
    return np.array(o+[np.array(P[-1],float)])
_bp=_round([(FL,U0),(66.4,U0+.1),(64.45,188.42),(56.6,188.42),(56.36,194.5)],1.25);_bs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_bp,axis=0),axis=1))];_bu=U0+(194.5-U0)*_bs/_bs[-1];STR=_bs[-1]/(194.5-U0)
UX=float(np.interp(-BX,-_bp[:,0][_bp[:,1]<189.1],_bu[_bp[:,1]<189.1]))                  # u where the sheet meets the side of the box
_ey=np.array([q[0] for q in ED]);_ez=np.array([q[1] for q in ED]);UE=lambda z:np.interp(z,_ez,_ey)
def bulge(u,z,X,Y):
    ue=UE(z);q=np.where(u<194.5,194.5-(194.5-u)*(194.5-U0)/(194.5-ue),u);w=ss(-9,1.3,z)*(1-ss(194.5,197,u))
    BXx=np.interp(q,_bu,_bp[:,0]);BY_=np.where(q<194.5,np.interp(q,_bu,_bp[:,1]),u)+(ue-U0)*(1-ss(U0,U0+1.6,q));return X+w*(BXx-X),Y+w*(BY_-Y)
def wall(u,z):
    """the upright sheet"""
    u=np.asarray(u,float);z=np.asarray(z,float);y=np.minimum(u,UA);x0=xpil(y,z);X,Y=bulge(u,z,x0,y)
    a=np.clip((u-UA)/R1,0,math.pi/2);X=X-R1*(1-np.cos(a));Y=Y+R1*np.sin(a)
    q=np.clip((u-UB)/(UC-UB),0,1);X=X-q*(x0-R1-XI-R2);a=np.clip((u-UC)/R2,0,math.pi/2);X=X-R2*np.sin(a);Y=Y+R2*(1-np.cos(a))+np.maximum(u-UD,0)
    sw=1-ss(-14.3,-10.8,z);zz=z+1.5*(1-ss(0,.25,q));fw=(1-ss(-26.0,-23.6,zz))*ss(UA-2.7,UA,u)*(.8+.2*ss(0,.25,q));sh=1-(1-fw)*(1-sw*ss(.66,.93,q));X=X-.3*sw*ss(.7,1,q)*(1-ss(UD,UD+3,u));Y=Y-1.55*sh*(1-ss(UD+.5,UD+5,u))                       # below the package shelf the inner end laps over the riser (y 200.5), the lower edge over the mat (top z -26.8)
    X=X-.12*rim(u,z)
    for j,d,r0,r1 in((qb,A['trim.quarter_bolt'],.58,.86),(qf,None,.88,1.32)):X=X+(j.x-.2-XI)*(1-ss(r0,r1,np.hypot(u-ui(j.y),np.maximum(z-j.z,0) if j is qf else z-j.z)))          # the seat of the push fastener is open to the lower edge
    return X,Y
_ug=np.r_[np.linspace(U0,194.5,130),np.linspace(194.5,UA,60)[1:],np.linspace(UA,UD,60)[1:],np.linspace(UD,ui(219),40)[1:]]
_zt=top(wall(_ug,np.full(len(_ug),3.9))[1])-RT;_P0=np.stack(wall(_ug,_zt),1)
_sy=np.interp(_ug,[185,199,UA,UB,UC,UD,ui(207),ui(219)],[185,199,200.3,200.9,202.5,203.4,207.2,219]);_SP=np.stack([68.6-2.2*ss(198.5,206,_sy),_sy],1)
_k=ss(195.0,196.0,_ug)[:,None];_SQ=np.stack([np.full(len(_ug),BX+.05),np.interp(_ug,[UX,UX+(194.5-UX)*.5,194.5,195.2],[190.2,193.6,195.0,195.35])],1);_SP=np.where(_ug[:,None]<195,_SQ,_SQ*(1-_k)+np.maximum(_SP,[0,195.75])*_k)          # beside the box the sheet ends at its side wall, behind it it goes further out
_D=_SP-_P0;_L=np.linalg.norm(_D,axis=1);_D/=_L[:,None];Z1=lambda u:np.interp(u,_ug,_zt);VL=lambda u:Z1(u)+RT*math.pi/2;VT=lambda u:float(VL(u)+np.interp(u,_ug,_L)-RT)
def qmap(u,v):
    u=np.asarray(u,float);v=np.asarray(v,float);z1=Z1(u);X,Y=wall(u,np.minimum(v,z1));a=np.clip((v-z1)/RT,0,math.pi/2);s_=RT*(1-np.cos(a))+np.maximum(v-VL(u),0)
    X=X+np.interp(u,_ug,_D[:,0])*s_;Y=Y+np.interp(u,_ug,_D[:,1])*s_;return X,Y,np.where(v<=z1,v,top(Y)-RT*(1-np.sin(a)))
_g=np.array([(u,VL(u)+t) for u in np.r_[np.linspace(UX,195,90),np.linspace(195,ui(217),260)[1:]] for t in np.linspace(0,13,60)]);_m=qmap(_g[:,0],_g[:,1]);_inv=LinearNDInterpolator(np.c_[_m[0],_m[1]],_g)
def ontop(p):return Polygon(_inv(np.array(p.segmentize(.25).exterior.coords)[:-1]))
E1=UC+.98                                                          # end of the front below the package shelf
UE_=UA+.8                                      # the foot ends at the rounded end of the rear mat
FT=[(y,BZ(y)) for y in np.arange(197.6,173.5,-.5)]                    # foot on the carpet
bot=[(169.5,ZB)]+[(y,BZ(y)) for y in np.arange(172,UA,.5)]+[(UE_,BZ(200)),(UE_,-26.85),(E1,-26.85),(E1,-13.95),(ui(204.4),-13.95),(ui(205.0),-12.9),(ui(205.55),-11.6),(ui(205.55),-.43),(ui(215.65),-.43)]          # clear of the speaker bracket (y 205.7.., z ..-.6)
over=[(u,VT(u)) for u in np.arange(ui(215.65),197.5,-.15)]+[(197.5,VT(197.5))]
qo=Polygon(ED[::-1]+bot+over+[(197.5,1.28),(U0+.3,1.28)]);qo=qo if qo.is_valid else qo.buffer(0);qo=rnd(qo,.7)
up=Polygon([q for q in ED if q[1]>-3]+[(UX,1.3)]+[(u,VT(u)) for u in np.linspace(UX,199.3,110)]+[(199.3,-3)])
# flat sheet in true width: between U0 and 194.5 the plan is STR times as long as u
_gu=np.array([150,U0-.5,U0+.1,194.5,194.9,260.]);_gu=np.sort(np.r_[_gu,np.linspace(U0-.5,U0+.1,9)[1:-1],np.linspace(194.4,194.9,7)[1:-1]]);_gs=np.interp(_gu,[U0-.5,U0+.1,194.4,194.9],[1,STR,STR,1]);_gg=150+np.r_[0,np.cumsum((_gs[1:]+_gs[:-1])/2*np.diff(_gu))]
gm=lambda u:np.interp(u,_gu,_gg);gi=lambda g:np.interp(g,_gg,_gu)
def GP(p):q=np.array(p.segmentize(.12).exterior.coords)[:-1];return Polygon(np.c_[gm(q[:,0]),q[:,1]])
up=rnd(GP(up),.42)
qo=GP(qo).union(up.intersection(sbox(150,-2.4,float(gm(198.5)),40)).buffer(.004)).buffer(.02).buffer(-.02).buffer(-.6).buffer(1.2,quad_segs=8).buffer(-.6,quad_segs=8);qo=max(qo.geoms,key=lambda g:g.area) if hasattr(qo,'geoms') else qo
qo=Polygon(qo.exterior)
hd=lambda u,z,r:Point(u,z).buffer(r,quad_segs=8)
slot=ontop(sbox(bz.x-3.4,bz.y-1.4,bz.x+3.4,bz.y+1.4).buffer(-.45).buffer(.45,quad_segs=6));foot=ontop(Point(gd.x,gd.y).buffer(1.5,quad_segs=10))        # slot frame; foot of the belt guide on the top plate
HQ=[GP(h) for h in(slot,foot,anc,hd(ui(qb.y),qb.z,.36),hd(ui(qf.y),qf.z,.38))]
panel.side=lambda n:-n[:,0].sum()
us=dense((163,186.8,1.25),(187.3,188.7,.45),(U0+.12,194.4,.15),(194.7,195.9,.3),(196.4,199.6,.8),(200.1,200.1,1),(UA,UB,R1*math.pi/10),(UB+.4,UB+1.6,.3),(UB+2.3,UB+5.9,.95),(UB+6.3,UC-.2,.36),(UC,UD,R2*math.pi/12),(UD+.5,UD+13.8,.95))
vs=dense((-46.6,-21,1.0),(-20.6,-18.6,.33),(-17.9,-14.6,.7),(-14.2,-10.6,.45),(-10,2.6,.85),(3.2,3.7,.5),(3.95,6.0+RT*math.pi/2+.1,.2),(8.0,19,.95))
def mkquarter(name,out):
    qt=panel(name,out,HQ,lambda a,b:qmap(gi(a),b),gm(us),vs,'trimblk',r=.38,skirt=.25,step=.95,ius=(2,2),e=.004,dep_=lambda u,v:1-.68*ss(1.0,1.8,v)*(1-ss(195.2,196.6,gi(u)))-.7*(1-ss(1.35,1.9,np.abs(gi(u)-ui(qf.y))))*(1-ss(-.2,.12,v))*(v>-3),spots=(((gm(ui(qf.y)),qf.z),(.6,.86,.97,1.08,1.2,1.34,1.6)),((gm(LO.y),LO.z),(1.7,1.85,2.0,2.15,2.3,2.6)),((gm(ui(qb.y)),qb.z),(.52,.62,.72,.86,1.1))),along=(([(gm(a),b) for a,b in FT],(.7,1.1,1.6,2.2,2.9,3.7,4.5),4.5),([(gm(a),b) for a,b in ED],(.75,1.15,1.6,2.1,2.7,3.3),3.3)))
    qt.data.uv_layers.remove(qt.data.uv_layers[0]);cubeuv(qt)
    return qt
qt=mkquarter('trim_quarter',qo)
# passenger's side: own mesh, still drawn on the driver's side, notched at the lower edge for the battery cable on its way into the belt tower
CABLE=LineString(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cable.json'))));CV=np.array(CABLE.segmentize(.1).coords)       # middle of its harness, x turned to the driver's side
_g,_v=[q.ravel() for q in np.meshgrid(np.arange(gm(UA-3),gm(UD+14),.12),np.arange(-27,-12,.12))]
_p=np.stack(qmap(gi(_g),_v),-1);_n=np.min(np.linalg.norm(_p[:,None]-CV[None],axis=2),1)<1.45
way=unary_union([sbox(a-.07,c-.07,a+.07,c+.07) for a,c in zip(_g[_n],_v[_n])]).buffer(.1);way=[q.convex_hull for q in(way.geoms if hasattr(way,'geoms') else [way])]
print('way of the battery cable',[np.round(q.bounds,2).tolist() for q in way],'corners at',np.round(gm(np.array([UA,UB,UC,UD])),2))
qr=qo
for q in way:
    a,c,d,_=q.bounds;qr=qr.difference(sbox(a,-30,d+1.5,_) if c<-25 else q)      # the strip left beside the inner end would be too thin: the notch takes the whole lower corner
qr=rnd(qr,.6);qr=Polygon(max(qr.geoms,key=lambda g:g.area).exterior if hasattr(qr,'geoms') else qr.exterior)
qtr=mkquarter('trim_quarter_r',qr)
bits=[]
for n in('clip_a1','clip_a2'):j='trim.quarter.'+n;p=at(j);bits+=[clip(j),post(j,max(.12,p.x-max(float(wall(p.y+a,p.z+b)[0]) for a,b in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)))-.13))]
j='trim.quarter.pin_b2';bits+=[pin(j),post(j,bz.z-.13-b2.z)]
j='trim.quarter.pin_b1';px=at(j);zz=np.arange(px.z+1.3,px.z+6,.02);pt=float(zz[np.argmax(np.min([wall(np.full(len(zz),px.y+d),zz)[0] for d in(-.45,0,.45)],0)>px.x-.1)])-px.z-.8         # its post reaches up to the back of the flare
bits+=[lathe('q',[(0,-1.4),(.21,-1.4),(.3,-1.28),(.3,1.15),(.45,1.15),(.45,pt),(0,pt)],px,axis(j),'plastic',14)]
def copy_(o):q=o.copy();q.data=o.data.copy();bpy.context.scene.collection.objects.link(q);return q
bits_r=[copy_(q) for q in bits]
quarter=origin(join('trim_quarter',[qt]+bits),'trim.quarter');quarter_r=origin(join('trim_quarter_r',[qtr]+bits_r),'trim.quarter')
qbolt=origin(join('trim_quarter_bolt',[bolt(qb+axis('trim.quarter_bolt')*.2,axis('trim.quarter_bolt'),.8,'zinc',.36,1.7),lathe('s',[(0,-1.4),(.22,-1.4),(.3,-1.25)]+[(.3-(i%2)*.05,-1.25+i*.08) for i in range(1,17)]+[(.3,.2),(0,.2)],qb,axis('trim.quarter_bolt'),'zinc',12)]),'trim.quarter_bolt')
qfast=origin(pushpin('trim_quarter_fastener','trim.quarter_fastener',.2),'trim.quarter_fastener')
# cover: low pillowed cap over the bolt, its collar snaps into the recess
cw,cl=A['trim.quarter_cover']['size'];co=sbox(cv.y-cl/2,cv.z-cw/2,cv.y+cl/2,cv.z+cw/2).buffer(-.6).buffer(.6,quad_segs=8)
cp=panel('trim_quarter_cover',co,[],lambda a,b:(cv.x-.3-.13*np.maximum(0,1-((a-cv.y)/cl*2)**2)*np.maximum(0,1-((b-cv.z)/cw*2)**2),a,b),np.linspace(cv.y-1.5,cv.y+1.5,9),np.linspace(cv.z-.8,cv.z+.8,6),'trimblk',t=.1,r=.2,skirt=.2,step=.7)
col=lathe('l',[(.62,.36),(.62,-.18),(.7,-.18),(.74,-.1),(.7,0),(.7,.36),(.62,.36)],cv,axis('trim.quarter_cover'),'trimblk',22)
cover=origin(join('trim_quarter_cover',[cp,col]),'trim.quarter_cover')
# ------------------------------------------------------------------ welts
def welt(path,ins,sec,name='w'):
    """rubber edge drawn section by section. path: points (y,z) of the trim's edge; ins(t): direction from the edge into the trim; sec(y,z,a): closed outline [(s,x)], s measured along ins"""
    L=LineString(path);k=int(L.length/.8);p=[np.array(L.interpolate(i/k,normalized=True).coords[0]) for i in range(k+1)];vs=[];uv=[];n=len(p)
    for i in range(n):
        t=p[min(i+1,n-1)]-p[max(i-1,0)];t/=np.linalg.norm(t);a=ins(t);q=np.array(sec(*p[i],a));s_=len(q);c=q.mean(0)
        if i in(0,n-1):q=c+(q-c)*.86
        g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for (e,x),w in zip(q,g):vs.append((x,p[i][0]+a[0]*e,p[i][1]+a[1]*e));uv.append((w*.5,L.length*i/k*.5))
    fs=[(i*s_+g,i*s_+(g+1)%s_,(i+1)*s_+(g+1)%s_,(i+1)*s_+g) for i in range(n-1) for g in range(s_)]
    for b,rv in((0,0),((n-1)*s_,1)):
        from mathutils.geometry import tessellate_polygon
        fs+=[tuple(b+v for v in q) for q in tessellate_polygon([[V((vs[b+m][0],vs[b+m][1],vs[b+m][2])) for m in range(s_)]])]
    o=obj(name,vs,fs,'weltrub',uv=uv);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,50);return o
def lip(f):
    """outside of lip and nose, tip first: f(s) = cabin face of the trim"""
    g=[tuple(q)[:2] for q in spline([(1.02,f(1.02)-.06,0),(.96,f(.96)-.17,0),(.72,f(.72)-.27,0),(.4,f(.4)-.32,0),(.08,f(.08)-.3,0),(-.24,f(0)-.17,0),(-.46,f(0)+.08,0),(-.54,f(0)+.4,0)],.14)]
    h=np.array(g);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))];w=np.linspace(0,l[-1],18);return list(zip(np.interp(w,l,h[:,0]),np.interp(w,l,h[:,1])))
back=lambda f:[(.05,f(0)+.1),(.12,f(.12)+.04),(.25,f(.25)-.015),(.45,f(.45)-.02),(.75,f(.75)-.02),(.98,f(.98)-.02)]
# rear: nose and lip on the rolled edge of the quarter trim, a web behind it closes the way back to the jamb
WX=FL+.67
_ut=np.linspace(160,196,1500)
def rsec(y,z,a):
    kl=1-.55*float(ss(-9,-1,z))
    def f(s_):                                                    # real cabin face of the trim beside the edge
        s_=s_*kl if s_>0 else s_;z_=z+a[1]*s_;X,Y=wall(_ut,np.full(len(_ut),z_));return max(float(np.interp(y+a[0]*s_,np.maximum.accumulate(Y),X)),FL-1.5*max(s_,0)) if s_>0 else FL
    q=lambda g:[(s_*kl if s_>0 else s_,x) for s_,x in g]
    return q(lip(f))+[(-.47,FL+.72),(-.25,FL+.86),(.1,WX+.2),(.6,WX+.2),(.6,WX),(.05,WX),(-.05,WX-.06),(-.05,FL+.3)]+q(back(f))
nin=lambda t:np.array([t[1],-t[0]]) if t[1]>0 else np.array([-t[1],t[0]])
wr=welt([q for q in ED if q[1]<1.05],nin,rsec)
JY=at('trim.seaming_welt').y;eo=np.array([q for q in ED if q[1]<.75][::3]);tt=np.gradient(eo,axis=0);tt/=np.linalg.norm(tt,axis=1)[:,None];eo=eo+np.c_[tt[:,1],-tt[:,0]]*.12
zu=float(eo[-1][1]);sct=at('trim.scuff').z+.4;eo=eo[eo[:,1]>sct+.1]
wp=Polygon([tuple(q) for q in eo]+[(JY-.02,zu),(JY-.02,sct-.3),(173.55,sct-.3),(173.55,sct)]);wp=wp.buffer(0)
panel.side=lambda n:n[:,0].sum()
web=panel('v',wp,[],lambda a,b:(np.full(np.shape(a),WX+.15),a,b),dense((164,190.5,1.6)),dense((-46.6,.5,1.6)),'weltrub',t=.09,r=.1,skirt=.09,step=1.6)
ft=poly('t',rrect(.9,44.0,.12,3),.2,'weltrub',.05,Matrix(((1,0,0),(0,0,1),(0,1,0))),V((WX+.1,JY-.2,-24.9)))      # foot flat on the jamb
weltO=origin(join('trim_seaming_welt',[wr,web,ft]),'trim.seaming_welt')
# front: foot on the rear face of the pillar (y 77.5), round its corner, lip on the side trim
PY=at('trim.seaming_welt_front').y;PX=KX
def fsec(y,z,a):
    zc=min(z,-26);f=lambda s_:float(kx(y+a[0]*s_,zc+a[1]*s_ if z>-26 else z+a[1]*s_));e=(PY-76.95)/1.0
    return lip(f)[:-2]+[(-.85,f(0)+.1),(-1.0,f(0)+.4),(-1.03,f(0)+.9),(-.98,PX+.65),(-.85,PX+.82),(-e-.02,PX+.86),(-e,PX+.8),(-e,PX+.3),(-e,PX+.02),(-e+.05,PX-.03),(-.07,PX-.03),(-.05,f(0)+.3)]+back(f)
pf=[tuple(q)[:2] for q in spline([(a,b,0) for a,b in fr],.3)]+[(76.95,-16),(76.95,-9)]
weltF=origin(welt(pf,lambda t:np.array([-abs(t[1]),t[0]*(1 if t[1]>0 else -1)]),fsec,'trim_seaming_welt_front'),'trim.seaming_welt_front')
for w_ in [*quarter.data.vertices,*quarter_r.data.vertices]:
    c_=quarter.location+w_.co;w_.co.z+=float(lift(c_.x,c_.y)*ss(-47.3,-46.4,c_.z)*(1-ss(-45.8,-43.6,c_.z))*(1-.6*ss(66.6,67.4,c_.x)))
save([scuff,kick,kick_r,kfast,quarter,quarter_r,qbolt,qfast,cover,weltO,weltF],'side_trim')
