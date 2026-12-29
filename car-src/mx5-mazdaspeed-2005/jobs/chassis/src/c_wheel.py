"""Factory 17 x 7 Racing Hart wheel of the Mazdaspeed Miata with tire, shaped after the owner's photos. Local frame: origin = wheel center plane on the axle, x outboard, y rearward, z up. Front and rear share the meshes.
The wheel mirrors onto itself about the line through the lug nut that stands on a spoke and the valve opposite; only the lettering breaks that. The lettering is an object of its own (wheel_letters_*): on the other side of the car it has to be
turned by 180 degrees about the middle line of its spoke, stored in the object as 'turn_axis' (origin = wheel center)."""
import json,time;from ch import *
import csg;from csg import rod,rev,cut,union,paint,M
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
O=(0,0,0);XA=(1,0,0);NS=144;NT=80;W=hp.WHEEL;PAD=W['offset'];LA=hp.FH['stud_angles'];SP0=LA[3];TXA=SP0-72;VA=SP0+180   # one spoke stands at a lug nut, the lettering is on the next one clockwise, the valve is opposite the first (photos)
mat('wheel_paint',(188,187,183),.3,.72,uvs=.3,coat=.5);mat('wheel_nut',(190,190,188),.2,.95,uvs=.6);mat('wheel_capsil',(182,182,180),.24,.85,uvs=.3,coat=.3);mat('wheel_recess',(66,65,62),.62,.35,uvs=.6)
RV=lambda p,n=NS:rev(p,O,XA,n)                       # p: (radius, x)
def pol(x,r,deg):a=math.radians(deg);return np.array((x,r*math.cos(a),r*math.sin(a)))
sst=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
# ---------------------------------------------------------------- rim section (r, x)
FL=[(21.69,6.9),(21.825,8.45),(21.93,8.73),(22.15,8.89),(22.75,8.89),(23.1,8.99),(23.4,9.25),(23.55,9.6)]     # bead seat and flange, shared with the tire
OUT=[(19.95,1.4),(19.95,3.6),(20.05,4.1),(21.4,5.72),(21.62,5.98),(21.74,6.35)]+FL
mir=lambda p:[(r,-x) for r,x in p[::-1]]
IN=mir([FL[0],FL[1],(22.0,8.82),(22.4,8.89),(23.1,8.99),FL[-1]])+[(21.74,-6.35),(21.02,-5.3),(20.92,-2.6),(19.95,-1.1)]
INB=[(19.4,-.5),(19.4,-1.3),(20.36,-2.8),(20.41,-4.1),(20.46,-5.5),(21.06,-6.6),(21.16,-8.8),(21.6,-9.65),(22.8,-10.02),(23.4,-10.0)]
XB=3.0                                                 # outboard of this plane the wheel is one smooth casting (field), inboard a turned barrel
barrel=RV(IN+[(19.95,.3),(19.93,XB),(19.42,XB),(19.4,.3)]+INB,96)
# ---------------------------------------------------------------- casting as a smooth field on half of one spoke sector: a along the spoke, b across, x outboard
A36=math.pi/5;mono=lambda P:__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(*zip(*P))
lip=csg.spline([(23.52,9.62),(23.42,9.95),(23.12,10.1),(22.8,9.98),(22.2,9.6),(21.65,9.18),(21.36,8.82),(21.2,8.3),(21.0,7.2),(20.8,6.35),(20.5,5.95),(20.1,5.3),(19.6,4.6),(19.42,4.0),(19.4,XB-.4)],4)      # rolled edge, bright band, dark wall
RIMP=np.vstack([lip,[(19.95,XB-.4)],OUT[1:]])
RING=np.array([(19.3,4.0),(19.28,6.0),(19.36,6.24),(19.55,6.36),(20.05,6.46),(20.24,6.4),(20.34,6.2),(20.42,5.6),(20.4,4.8),(19.9,4.0)])
wn=[(8.3*math.cos(A36),8.3*math.sin(A36)),(7.08,4.4),(7.75,3.88),(9.0,3.4),(10.6,3.03),(12.6,2.76),(14.8,2.63),(17.0,2.66),(19.0,2.83),(20.6,3.12),(21.7,3.5),(22.6,4.05),(23.6,4.9)]
_m=np.array((math.cos(2*A36),math.sin(2*A36)));ref=lambda p:np.c_[p[:,0]*_m[0]+p[:,1]*_m[1],p[:,0]*_m[1]-p[:,1]*_m[0]]      # mirror about the middle of the window
_f=np.array(wn);_f=csg.spline(np.vstack([ref(_f[1:4])[::-1],_f]),8);_k=int(np.argmin(np.hypot(*(_f-_f[24]).T)));_f=_f[24:]
WIN=np.vstack([_f,[(30,8),(30*math.cos(A36),30*math.sin(A36))]]);WIN=np.vstack([WIN,ref(WIN)[::-1][1:]])
face=mono([(0,8.96),(2.6,8.96),(3.3,8.94),(3.62,8.82),(4.5,8.67),(5.5,8.72),(6.7,8.88),(8.0,9.05),(9.2,9.14),(10.5,9.16),(13,9.12),(15.5,8.98),(17.5,8.74),(19.2,8.42),(20.6,8.1),(26,7.2)])        # collar round the cap, valley, shoulder, spoke floor
ribs=mono([(0,0),(12.0,0),(14.5,.07),(16.5,.32),(18.5,.76),(20.5,1.36),(22.2,1.86),(23.2,2.0),(26,2.0)])
FEND=20.0
def ptop(a,b,r):
    """height of the front: floor of the spoke with its end step, and the two ribs"""
    f=face(r);bi=np.interp(a,[12,14,16,18.5,20.5,22.9,26],[2.35,2.2,2.08,2.03,1.95,1.72,1.5]);w=np.interp(a,[8,12,15,18,21,23],[3.6,2.8,2.63,2.7,3.2,4.2])
    dish=.13*sst((a-7)/4)*(1-sst((a-15)/3))*np.clip(b/w,0,1.2)**2;h=ribs(a);top=f+dish+h;drop=3.2*np.clip((a-FEND)/1.0,0,1);drop=drop*sst((a-FEND)/.12)
    fl=f+dish*0-drop;H=top-fl;rw=.16+.3*np.minimum(H,1.6)+.55*np.exp(-(H/.12)**2)
    return fl+H*sst((b-bi+.1)/rw+.0),top
def smax(a,b,k):return -csg.smin(-a,-b,k)
def F(q):
    a,b,x=q[:,0],q[:,1],q[:,2];r=np.hypot(a,b);e=.02
    win=-csg.poly2(np.c_[a,b],WIN)                     # > 0 in the window
    t,tp=ptop(a,b,r);gb=(ptop(a,b+e,r)[0]-ptop(a,b-e,r)[0])/(2*e);ga=(ptop(a+e,b,np.hypot(a+e,b))[0]-ptop(a-e,b,np.hypot(a-e,b))[0])/(2*e);dp=tp-x
    back=np.where(dp<.4,.03*dp,.012-.85*(dp-.4));back=np.maximum(-.95,back)*(1-sst((r-19.8)/1.6))+.03*np.maximum(dp,0)*sst((r-19.8)/1.6)      # the edge is a blade, behind it the section narrows
    lo=5.35+.6*sst((r-7.6)/2)
    s=(x-t)/np.sqrt(1+gb*gb+ga*ga)
    s=smax(s,(win-back)*.92,.3);s=smax(s,lo-x,.3)
    s=smax(s,1.5-r,.1)
    i=np.maximum(np.maximum(np.maximum(b-(np.interp(a,[8,12,15,18,21],[3.5,2.72,2.6,2.68,3.1])-1.6),9.9-a),a-18.3),x-(face(r)-1.25));s=smax(s,-i,.3)      # hollow back
    rim=csg.poly2(np.c_[r,x],RIMP)
    s=smax(s,(r-np.interp(x,[3,4.0,4.6,5.7,6.4,8.3,9.0,9.5],[19.6,19.7,20.1,21.05,21.4,21.5,22.2,22.75]))*.8,.2)      # ends inside the rim's metal
    return csg.smin(s,rim,.4)
def casting(st=.095):
    t0=time.time();lo=np.array((1.2,-st*3,XB-.62));n=np.ceil((np.array((23.9,14.6,10.4))-lo)/st).astype(int)+1;ax=[np.arange(k)*st+l for k,l in zip(n,lo)]
    q=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);d=np.full(len(q),9.);r=np.hypot(q[:,0],q[:,1]);ok=(q[:,1]<math.tan(A36)*q[:,0]+4*st)&(r<23.9)
    for i in np.array_split(np.nonzero(ok)[0],12):d[i]=F(q[i])
    d=d.reshape(n)
    for a in range(3):
        for e in(0,-1):i=[slice(None)]*3;i[a]=e;d[tuple(i)]=np.maximum(d[tuple(i)],.01)
    v,t,_,_=marching_cubes(d,0,spacing=(st,)*3);v=v+lo
    for _ in range(3):                                 # onto the exact surface
        f0=F(v);e=1e-3;g=np.stack([(F(v+e*np.eye(3)[k])-F(v-e*np.eye(3)[k]))/(2*e) for k in range(3)],1);g2=(g*g).sum(1)
        m_=(np.abs(f0)<.06)&(g2>.2);m_&=(v[:,1]>-st*1.5);mv=np.where(m_[:,None],-f0[:,None]*g/np.maximum(g2,.2)[:,None],0);v=v+np.clip(mv,-.05,.05)
    if (np.cross(v[t[:,1]],v[t[:,2]])*v[t[:,0]]).sum()<0:t=t[:,::-1]
    me=csg.m.Mesh64(v.astype('d'),t.astype('uint64'));me.merge();g=M(me);assert not g.is_empty(),g.status()
    print('field',g.num_tri(),round(time.time()-t0,1),'s');return g
half=casting()                                         # local (a, b, x)
half=half.trim_by_plane((0,1,0),0).trim_by_plane((math.sin(A36),-math.cos(A36),0),0).trim_by_plane((0,0,1),XB-.02)
half=max(half.decompose(),key=lambda s:s.volume()).simplify(.0008);print('half',half.num_tri())
raw=half.to_mesh64();hv=np.array(raw.vert_properties)[:,:3];ht=np.array(raw.tri_verts).astype(int)
sn,cn=math.sin(A36),math.cos(A36);d2=hv[:,0]*sn-hv[:,1]*cn;on1=np.abs(hv[:,1])<2e-4;on2=np.abs(d2)<2e-4
hv[on1,1]=0;hv[on2,0]-=d2[on2]*sn;hv[on2,1]+=d2[on2]*cn
ht=ht[~(on1[ht].all(1)|on2[ht].all(1))]
def grad(v,e=2e-3):return np.stack([(F(v+e*np.eye(3)[k])-F(v-e*np.eye(3)[k]))/(2*e) for k in range(3)],1)
def seen(v,g):
    """1 where people look: the front; less on the back and under the tire"""
    r=np.hypot(v[:,0],v[:,1]);w=np.clip((g[:,2]+.35)/.3,0,1);w[(r>19.85)&(v[:,2]<5.6)&(r>21.2-.6*(5.6-v[:,2]))]=0;w[(r>21.65)&(v[:,2]<8.95)]=0;return w
def thin(v,f,want):
    """fewer triangles, chosen by place and surface direction; the corners that stay lie on the exact surface, cut edges in their planes"""
    import meshoptimizer as mo,ctypes;Z=ctypes.c_size_t      # pip install meshoptimizer
    N1=np.zeros((len(v),3));N1[on1]=(0,1,0);N1[on2]=(sn,-cn,0);fl=np.abs(v[:,2]-(XB-.02))<1e-3;ks=np.r_[0:len(v)]
    for _ in range(4):
        f0=F(v);g=grad(v);g=g-(g*N1).sum(1)[:,None]*N1;g[fl]=0;g2=(g*g).sum(1);ok=(np.abs(f0)<.05)&(g2>.3);v=v+np.where(ok[:,None],np.clip(-f0[:,None]*g/np.maximum(g2,.3)[:,None],-.03,.03),0)
    g=grad(v);g=g-(g*N1).sum(1)[:,None]*N1;w=seen(v,g);n=g/(np.linalg.norm(g,axis=1)[:,None]+1e-9);out=np.zeros(f.size,np.uint32);er=np.zeros(1,np.float32)
    k=mo.simplify_with_attributes(out,f.reshape(-1).astype(np.uint32),v.astype(np.float32),(n*(.12+.88*w)[:,None]).astype(np.float32),np.full(3,NW,np.float32),index_count=Z(f.size),vertex_count=Z(len(v)),vertex_positions_stride=Z(12),vertex_attributes_stride=Z(12),attribute_count=Z(3),target_index_count=Z(want*3),target_error=ctypes.c_float(.2),options=ctypes.c_uint(0),result_error=er)
    f=out[:k].reshape(-1,3).astype(int);print('left',len(f),'hidden',int((w[f].mean(1)<.4).sum()),'error',er);u,inv=np.unique(f,return_inverse=True);return v[u],inv.reshape(-1,3)
NW=float(os.environ.get('NW','.6'))
hv,ht=thin(hv,ht,HALF:=3520)
vs=[];fs=[];c=0
for s in range(5):
    t=math.radians(SP0+72*s)
    for m_ in(1,-1):
        a,b,x=hv[:,0],hv[:,1]*m_,hv[:,2];vs.append(np.c_[x,a*math.cos(t)-b*math.sin(t),a*math.sin(t)+b*math.cos(t)]);fs.append((ht if m_>0 else ht[:,::-1])+c);c+=len(hv)
vs=np.vstack(vs);fs=np.vstack(fs);first=np.arange(len(vs))
for i,j in sorted(cKDTree(vs).query_pairs(1e-5)):first[j]=min(first[j],first[i])
fs=first[fs];fs=fs[(fs[:,0]!=fs[:,1])&(fs[:,1]!=fs[:,2])&(fs[:,0]!=fs[:,2])]
if np.einsum('ij,ij->i',np.cross(vs[fs[:,0]],vs[fs[:,1]]),vs[fs[:,2]]).sum()<0:fs=fs[:,::-1]
used,inv=np.unique(fs,return_inverse=True);cast5=M(csg.m.Mesh64(vs[used],inv.reshape(-1,3).astype('uint64')));print('casting',cast5.status(),cast5.num_tri(),cast5.volume())
# ---------------------------------------------------------------- hub
BR=W['bore']/2;CF=8.74;SEAT=5.96;PC=W['pcd']/2;CAPR=2.66      # CF: face of the cap
hub=RV([(BR,PAD+.12),(BR+.12,PAD),(6.45,PAD),(6.6,PAD+.12),(6.95,5.6),(6.0,6.2),(BR,6.2)],64)
ring=cut(RV(RING),[csg.prism([(17,-3.72),(17,3.72),(22,3.72),(22,-3.72)],4,(3.5,0,0),XA,pol(0,1,SP0+72*k)) for k in range(5)])      # raised ring behind the lip, it stops short of every spoke
g=union([barrel,cast5,hub,ring])
c=[RV([(0,3),(BR,3),(BR,CF-.5),(CAPR+.05,CF-.5),(CAPR+.05,8.88),(CAPR+.15,9.0),(CAPR+.15,12),(0,12)],64)]          # bore and round seat of the cap
for q in LA:
    L=lambda x,r=PC,q=q:pol(x,r,q)
    c+=[rod(L(3),L(6),.66,24),rod(L(5.18),L(SEAT),.70,24,1.16),rev([(0,SEAT),(1.6,SEAT),(1.72,SEAT+.12),(2.0,8.6),(2.02,12),(0,12)],L(0),XA,40)]
    pk=csg.disc_outline([(3.75,-.55,.35),(3.75,.55,.35),(5.75,-1.05,.35),(5.75,1.05,.35)],12);c.append(csg.prism(pk,1.25,(PAD-.1,0,0),XA,pol(0,1,q+45)))     # pockets in the back of the mounting pad
# valve hole: through the outboard wall of the drop center, out through the ring; steeper than square to that wall, with a spot face for the rubber
vb=np.array((20.72,4.95));nw=np.array((-.5,.866));wall=.95;vp=lambda h:pol((vb+nw*h)[1],(vb+nw*h)[0],VA)
c+=[rod(vp(-1.5),vp(0),.96,24),rod(vp(-1),vp(wall+3),.575,24),rod(vp(wall),vp(wall+3),.78,28)]
wheel=cut(g,c).simplify(.002);print('wheel',wheel.num_tri(),len(wheel.decompose()))
# ---------------------------------------------------------------- valve: rubber snap-in body, brass stem, plastic cap
VH=lambda p,n=20:rev(p,vp(0),vp(1)-vp(0),n)
valve=union([paint(VH([(0,-.42),(.62,-.42),(.86,-.28),(.9,-.01),(.575,-.01),(.575,wall+.01),(.74,wall+.03),(.76,wall+.2),(.6,wall+.42),(.46,wall+.7),(.4,wall+1.0),(0,wall+1.0)]),'rubbersh'),paint(VH([(0,wall+.9),(.30,wall+.9),(.30,wall+1.4),(0,wall+1.4)],16),'brass'),
  paint(VH([(0,wall+1.06),(.42,wall+1.06),(.45,wall+1.12),(.45,wall+1.85),(.36,wall+1.98),(0,wall+1.98)],16)-union([rod(vp(wall+1.15)+q,vp(wall+1.8)+q,.045,4) for q in[(csg.basis(vp(1)-vp(0))@np.array((.45*math.cos(t),.45*math.sin(t),0))) for t in np.arange(8)*math.pi/4]]),'plastic')])
# ---------------------------------------------------------------- lug nuts: 21 mm, closed end with a stamped hexagon, conical seat
AF=W['nut_af'];nuts=[]
for q in LA:
    L=lambda x,q=q:pol(x,PC,q);rc=AF/2/math.cos(math.pi/6);up=pol(0,1,q)
    b=rod(L(SEAT-.02),L(8.2),rc,6)^rev([(0,SEAT-.3),(1.02,SEAT-.02),(rc+.02,SEAT+.12),(rc+.02,7.76),(1.08,7.92),(.98,8.04),(.86,8.09),(0,8.09)],L(0),XA,24)
    b=b-rod(L(7.99),L(9),.66,24,.98)-rod(L(7.86),L(9),.56,6)+rod(L(7.8),L(7.93),.40,20,.3)
    nuts.append(cut(union([b,rod(L(5.22),L(SEAT+.02),.7+.02,24,1.16)]),[rod(L(5),L(7.5),W['stud']/2,20),rod(L(7.48),L(7.68),W['stud']/2,20,.1),rod(L(5.2),L(5.32),.69,20,W['stud']/2)]))
nuts=union(nuts)
# ---------------------------------------------------------------- center cap: plugs into the bore, flat face with a groove at the edge, Mazda wing in an oval, standing proud
cap=RV([(0,CF-1.0),(2.3,CF-1.0),(2.3,6.35),(2.52,6.2),(BR-.02,6.45),(BR-.06,6.75),(BR,6.95),(BR,CF-.5),(CAPR,CF-.5),(CAPR,CF-.1),(CAPR-.09,CF),(2.12,CF),(2.04,CF-.06),(1.0,CF-.06),(0,CF-.06)],56)
cap=cut(cap,[csg.prism([(3.2,-.16),(3.2,.16),(1.9,.16),(1.9,-.16)],1.2,(6.0,0,0),XA,pol(0,1,a)) for a in range(0,360,45)])
def ribbon(p,w):                                 # strip in plan (y, z) with widths, raised off the face
    G=[]
    for (a,b),(ra,rb) in zip(zip(p[:-1],p[1:]),zip(w[:-1],w[1:])):G.append(csg.m.CrossSection.batch_hull([csg.m.CrossSection.circle(ra,8).translate(tuple(a)),csg.m.CrossSection.circle(rb,8).translate(tuple(b))]))
    return csg.m.CrossSection.batch_boolean(G,csg.m.OpType.Add)
el=lambda a,b,n=56:csg.cs([(a*math.cos(t),b*math.sin(t)) for t in np.arange(n)*2*math.pi/n])
wing=csg.spline([(-1.62,-.32),(-1.5,.12),(-1.22,.38),(-.8,.3),(-.3,-.06),(0,-.52)],4);wing=np.vstack([wing,(wing*(-1,1))[::-1][1:]]);ww=np.interp(np.abs(wing[:,0]),[0,.3,.8,1.2,1.62],[.09,.15,.15,.13,.08])
sec=(el(1.8,1.42)-el(1.58,1.2))+(ribbon(wing,ww)^el(1.7,1.3));sec=sec.simplify(.008)
logo=union([csg.place(sec.offset(-i*.018,csg.m.JoinType.Round,2,8).extrude(CF+.06+.02*i-(CF-.3)),(CF-.3,0,0),XA,(0,1,0)) for i in(0,1,2)])
cap=union([cap,paint(logo,'bilsil')])
# ---------------------------------------------------------------- tire 205/40R17
SW=[(23.1,8.99),(23.5,9.24),(23.66,9.6),(23.76,10.36),(24.0,10.56),(24.3,10.47),(24.55,10.33),(25.2,10.5),(26.1,10.58),(27.0,10.4),(28.1,9.88),(28.16,9.76),(28.75,9.46),(29.2,8.88)]
TR=lambda x:29.8-.0045*x*x-max(0,abs(x)-7)**2*.055
DEP=.7
tr=[(TR(x),x) for x in(7.6,6.4,5.2,3.9,2.6,1.3,.0)]
hs=FL[:6]+SW[1:]+tr;outer=mir(hs)+hs                       # from the inboard toe over the tread to the outboard toe, reversed below
hs2=[(21.72,6.92)]+FL[1:6]+SW[1:]+tr
LIN=[(22.5,7.1),(23.5,8.3),(25.2,9.35),(26.9,9.3),(28.1,8.1),(28.55,6.2),(28.6,4.1),(28.6,2.05)]
hs2[0]=FL[0];pts=hs2+[(r,-x) for r,x in hs2[::-1]]+[(r,-x) for r,x in LIN]+LIN[::-1]
tire=RV(hs2+[(r,-x) for r,x in hs2[:-1][::-1]],NT)-RV([(20,6.9),(22.4,6.9)]+LIN+[(28.6,0)]+mir(LIN)+[(22.4,-6.9),(20,-6.9)],84);print('tire base',tire.num_tri())
def tread(path,w,dep,k=1):
    """slot along a path (x, degrees) on the drum; w wide, dep deep"""
    P=csg.spline(path,k) if k>1 else np.array(path,float);D=np.gradient(P*(1,math.radians(1)*29.5),axis=0);D/=np.linalg.norm(D,axis=1)[:,None];R=[]
    for (x,a),(dx,ds) in zip(P,D):
        fl=TR(x)-dep-max(0,abs(x)-7.6)*.10;ring=[]
        for s,r in((-1,fl),(1,fl),(1,30.4),(-1,30.4)):ring.append(pol(x-s*ds*w/2,r,a+s*math.degrees(dx*w/2/29.5)))
        R.append(ring)
    return csg.loft(R)
N=40;st=360/N;one=[];two=[]                              # pattern after the photo: 40 shoulder blocks a side with one thin cut each, a groove that steps back at every block, long slanted strokes towards the middle
for s in(1,-1):
    k=0 if s>0 else st/2;z=lambda q:[(s*x,a+k) for x,a in q]
    one+=[tread(z([(4.72,-1.15),(5.5,.0),(7.3,.75),(9.9,1.25)]),.38,.62),tread(z([(5.5,.0),(5.1,4.0),(4.75,8.0)]),.34,DEP),tread(z([(6.15,4.4),(7.6,5.05),(9.1,5.5)]),.085,.5)]
    two+=[tread(z([(3.3,0),(2.75,5.6),(2.2,11.2),(1.6,16.6)]),.44,DEP),tread(z([(3.3,.3),(4.45,3.6)]),.08,.5),tread(z([(2.6,9.4),(3.7,10.6),(4.45,12.6)]),.08,.5),tread(z([(1.55,16.4),(.9,18.6)]),.16,.5)]
two+=[tread([(-.55,3.0),(.35,7.0)],.08,.45),tread([(.55,12.0),(-.35,16.0)],.08,.45)]
rotx=lambda g,a:g.rotate((float(a),0,0))
tire=cut(tire,[rotx(union(one),i*st) for i in range(N)]+[rotx(union(two),i*2*st) for i in range(N//2)])
tire=tire.simplify(.012);print('tire',tire.num_tri())
# lettering: a thin raised band round the sidewall that carries the size twice; own object, so that the mirrored side can leave it out
sx=lambda r:np.interp(r,[p[0] for p in SW],[p[1] for p in SW]);B0,B1=25.0,26.7;br=[B0,B0+.05,25.2,26.1,B1-.05,B1]
band=RV([(r,float(sx(r))+(.045 if 0<i<5 else .0)) for i,r in enumerate(br)]+[(r,float(sx(r))-.04) for r in(B1,26.1,25.2,B0)],NT)
let=[]
for a0 in(0,180):
    t=text('t','205/40R17',(0,0,0),1.42,Matrix.Identity(3),'tirerub',FA if os.path.exists(FA) else FO,.5,1.25);t.data.materials.clear()
    me=t.data;me.calc_loop_triangles();zt=max(v.co.z for v in me.vertices);g=csg.m.CrossSection.batch_boolean([csg.cs([me.vertices[i].co[:2] for i in l.vertices]) for l in me.loop_triangles if l.area>1e-7 and min(me.vertices[i].co.z for i in l.vertices)>zt-1e-4],csg.m.OpType.Add).simplify(.02).extrude(1).translate((0,0,-.5));bpy.data.objects.remove(t)
    def bend(p,a0=a0):
        u,v,w=p;r=25.85+v;f=u/25.85+math.radians(a0);x=float(sx(r));return (x+.13 if w>0 else x+.0,r*math.sin(f),r*math.cos(f))
    let.append(g.warp(bend))
label=union([band]+let).simplify(.004)
# ---------------------------------------------------------------- RacingHart on one spoke, read from the hub outwards; a thin dark inlay .01 above the paint that follows the spoke's face
t=text('t','RacingHart',(0,0,0),1.0,Matrix.Identity(3),'wheel_recess','/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf',.5,1.0);t.data.materials.clear()
me=t.data;me.calc_loop_triangles();zt=max(v.co.z for v in me.vertices);wt=csg.m.CrossSection.batch_boolean([csg.cs([me.vertices[i].co[:2] for i in l.vertices]) for l in me.loop_triangles if l.area>1e-7 and min(me.vertices[i].co.z for i in l.vertices)>zt-1e-4],csg.m.OpType.Add).simplify(.006);bpy.data.objects.remove(t)
bb=wt.bounds();T0,T1,TH=9.0,18.2,.98;kx=(T1-T0)/(bb[2]-bb[0]);kz=TH/(bb[3]-bb[1]);wt=wt.translate((-bb[0],-(bb[1]+bb[3])/2)).scale((kx,kz)).translate((T0,0)).extrude(1)
_t=math.radians(TXA)
def lay(p):
    a,b,w=p;h=float(ptop(np.array([a]),np.array([abs(b)]),np.array([math.hypot(a,b)]))[0][0])+(.01 if w>.5 else -.04);return (h,a*math.cos(_t)-b*math.sin(_t),a*math.sin(_t)+b*math.cos(_t))
wtext=wt.refine_to_length(.45).warp(lay).simplify(.0015);print('text',wtext.num_tri())
# ---------------------------------------------------------------- objects
import lib;col=lib.col
for nm,g,mt,ang in(('wheel',wheel,'wheel_paint',35),('tire',tire,'tirerub',32),('wheel_cap',cap,'wheel_capsil',30),('valve',valve,'rubbersh',40),('lug_nuts',nuts,'wheel_nut',30),('sidewall_text',label,'tirerub',30),('wheel_letters',wtext,'wheel_recess',30)):
    o=csg.make(nm+'_front',g,mt,col,MATS,ang);o.location=hp.FRONT_WHEEL;finalize(o);r=bpy.data.objects.new(nm+'_rear',o.data);r.location=hp.REAR_WHEEL;col.objects.link(r)
    if nm=='wheel_letters':
        for x in(o,r):x['turn_axis']=[0.0,math.cos(_t),math.sin(_t)]
# the casting gets the exact normals of its smooth surface, so that no triangle shows in the highlights
def true_normals(me):
    if hasattr(me,'corner_normals'):base=np.array([n.vector for n in me.corner_normals])
    vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);th=np.arctan2(co[:,2],co[:,1])-math.radians(SP0);k=np.round(th/(2*A36));al=th-k*2*A36;r=np.hypot(co[:,1],co[:,2])
    sg=np.where(al<0,-1.,1.);p=np.c_[r*np.cos(al),r*np.abs(np.sin(al)),co[:,0]];ok=(co[:,0]>XB+.1)&(r>2.7);d=np.full(len(p),9.);d[ok]=F(p[ok]);ok&=np.abs(d)<.012;q=p[ok];e=.012
    g=np.stack([F(q+e*np.eye(3)[j])-F(q-e*np.eye(3)[j]) for j in range(3)],1);g[q[:,1]<1e-3,1]=0;g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
    on=np.abs(q[:,0]*sn-q[:,1]*cn)<1e-3;pl=np.array((sn,-cn,0));g[on]-=(g[on]@pl)[:,None]*pl
    t=k[ok]*2*A36+math.radians(SP0);gb=g[:,1]*sg[ok];N=np.zeros((len(p),3));N[ok]=np.c_[g[:,2],g[:,0]*np.cos(t)-gb*np.sin(t),g[:,0]*np.sin(t)+gb*np.cos(t)]
    fn=np.repeat(np.array([f.normal for f in me.polygons]),[f.loop_total for f in me.polygons],axis=0);use=ok[vi]&((N[vi]*fn).sum(1)>.72);out=np.where(use[:,None],N[vi],base);print('exact normals',use.mean().round(3));me.normals_split_custom_set(out.tolist())
true_normals(bpy.data.objects['wheel_front'].data)
# ---------------------------------------------------------------- joints, from hardpoints
J={};rd=lambda p:[round(float(v),3) for v in p]
for e,C,H in(('front',hp.FRONT_WHEEL,hp.FH),('rear',hp.REAR_WHEEL,hp.RH)):
    at=lambda p:rd(np.array(C)+p);L=pol(0,PC,H['stud_angles'][0])
    J[f'wheel_{e}.hub']=dict(a=f'{e}_hub',b=f'wheel_{e}',type='face',at=rd((H['wheel_face'],C[1],C[2])),dir=[1,0,0],size=10.0,src='manual 2820',by=[f'lug_nuts_{e}'])
    J[f'lug_nuts_{e}.studs']=dict(a=f'{e}_wheel_studs',b=f'lug_nuts_{e}',type='thread',at=rd((H['wheel_face']+2.4,C[1]+L[1],C[2]+L[2])),dir=[1,0,0],size=W['stud'],src='manual 2820',by='itself')
    J[f'tire_{e}.wheel']=dict(a=f'wheel_{e}',b=f'tire_{e}',type='clamp',at=at((7.7,0,21.76)),dir=[0,0,1],size=43.5,src='manual 2820',by='itself')
    J[f'wheel_cap_{e}.wheel']=dict(a=f'wheel_{e}',b=f'wheel_cap_{e}',type='plug',at=at((CF-.5,0,0)),dir=[1,0,0],size=W['bore'],src='photo',by='itself')
    J[f'valve_{e}.wheel']=dict(a=f'wheel_{e}',b=f'valve_{e}',type='plug',at=at(vp(wall)),dir=rd(vp(1)-vp(0)),size=1.15,src='photo',by='itself')
    J[f'sidewall_text_{e}.tire']=dict(a=f'tire_{e}',b=f'sidewall_text_{e}',type='face',at=at((float(sx(25.85)),0,25.85)),dir=[1,0,0],size=1.7,src='estimate',by='itself')
    J[f'wheel_letters_{e}.wheel']=dict(a=f'wheel_{e}',b=f'wheel_letters_{e}',type='face',at=at(pol(float(face(13.6)),13.6,TXA)),dir=[1,0,0],size=1.0,src='photo',by='itself')
json.dump(J,open(ROOT+'/../joints/wheel.json','w'),indent=1)
if __name__=='__main__':save('wheel')
