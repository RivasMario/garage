"""Intermediate shaft of the steering, coupling at the steering gear and their three bolts -> work/cl_shaft.blend + work/cl_shaft_joints.json
Manual 2787, 2788 and 5099: the shaft has a universal joint with a clamp at the column and splines at the other end; the coupling is a second universal joint in a rubber boot, clamped to both sides.
Everything hangs on the column's axis and on the input shaft of the steering gear (spec/place.json: column, gear, shaft). Sizes are estimates."""
from base import *
import csg
from csg import union,cut,rod,rev,hull,prism,loft,M,paint
from place import P,co
C=lib.col;A=lambda v:np.array([float(c) for c in v]);un=lambda v:A(v)/np.linalg.norm(A(v))
mat('clcast',(118,119,121),.5,.55,'cast',.12,uvs=.5)
S=P['shaft'];GP,GD=A(P['gear']['at']),un(P['gear']['dir'])
UA=A(co(0,0,S['joint_a']));AX=un(co(0,0,1)-co(0,0,0))        # upper joint; axis of the column, towards the driver
UB=GP+GD*S['coupling'];SD=un(UA-UB);LEN=np.linalg.norm(UA-UB)   # lower joint; axis of the shaft, upwards
R0=S['tube_dia']/2;JT={}
def side(d,ref):return un(A(ref)-d*(A(ref)@d))
def frame(p,z,x):
    """local (x, y, z) -> car"""
    y=np.cross(z,x);return lambda g:g.transform(np.c_[x,y,z,p])
EAR,PIN=.92,.5
def ears(k,h):
    """two arms of a yoke along x round the joint in the origin, their root at height h"""
    g=[hull(rod((s*1.2*k,0,0),(s*1.62*k,0,0),EAR*k,28),M.cube((.42*k,1.7*k,.3),True).translate((s*1.41*k,0,h))) for s in(-1,1)]
    return union(g+[rod((0,0,h-.15),(0,0,h+.45),1.62*k,36,1.4)])
def clamp(k,h,top,rs,bz,by=1.02):
    """yoke with a slit hub for a splined shaft of radius rs: hub from h to top, bolt along x at height bz"""
    g=union([ears(k,h),rod((0,0,h+.1),(0,0,top),1.32,40),hull(rod((-1.12,by+.1,bz),(1.12,by+.1,bz),.72,28),rod((0,0,bz-.8),(0,0,bz+.8),1.1,28))])
    return cut(g,[rod((0,0,h+.05),(0,0,top+1),rs,40),M.cube((.24,3,9),True).translate((0,1.6+.55,h+4.6)),rod((-3,by,bz),(3,by,bz),.41,20),rod((-2.4,0,0),(2.4,0,0),PIN*k,24)]+[rod((s*1.12,by+.1,bz),(s*2,by+.1,bz),.9,24) for s in(-1,)])
def cross(k):
    return union([M.cube((1.3*k,1.3*k,1.0*k),True)]+[rod(-q*1.58*k,q*1.58*k,PIN*k+.03,24) for q in(A((1,0,0)),A((0,1,0)))]+[rod(s*q*1.5*k,s*q*1.6*k,.36*k,20) for q in(A((1,0,0)),A((0,1,0))) for s in(-1,1)])
def pinch(T,p,bz,by=1.02):
    """bolt of a clamp, head on the +x side"""
    return T(union([csg.bolt((1.12,by,bz),(1,0,0),.62,mat='zinc'),paint(rod((1.2,by,bz),(-.2,by,bz),.38,18),'zinc'),csg.thread((-.1,by,bz),(-1.35,by,bz),.4,.125,'zinc',16)]))
def spline_(a,b,r):
    d=un(b-a);x=csg.basis(d)[:,0];n=36;o=[((r if i%4 in(1,2) else r-.08)*math.cos(2*math.pi*i/(4*n)),(r if i%4 in(1,2) else r-.08)*math.sin(2*math.pi*i/(4*n))) for i in range(4*n)];return prism(o,float(np.linalg.norm(b-a)),a,d,x)
def make(n,g,mt,p):
    g=max(g.decompose(),key=lambda q:q.volume()) if n!='steering_shaft_bolts' else g
    o=csg.make(n,g.simplify(.004),mt,C,MATS,38);o.data.transform(Matrix.Translation(-V(p)));o.location=V(p);return o
def joint(n,a,b,t,p,d,size,src,**k):JT[n]=dict(a=a,b=b,type=t,on='',at=[round(float(c),3) for c in p],dir=[round(float(c),4) for c in d],size=size,src=src,**k)
MAN='manual 2787, 2788, 5099, place estimate'
# ================================================================== intermediate shaft
XA=side(AX,(1,0,0));TA=frame(UA,AX,XA)                       # clamp on the column: ears across the car, bolt eye on top
YA=np.cross(AX,XA);XB=side(-SD,YA);TB=frame(UA,-SD,XB)       # lower yoke of the same joint, a quarter turn on
HA,BZ=2.05,-S['joint_a']-59.8                                # root of the arms; height of the bolt = the column's groove
c1=paint(TA(clamp(1,HA,4.6,.8,BZ)),'clcast');c2=paint(TB(union([ears(1,HA),rod((0,0,HA+.1),(0,0,HA+1.1),1.42,40,R0+.12)])-rod((-2.4,0,0),(2.4,0,0),PIN,24)),'clcast')
q=lambda t:UA-SD*t                                           # t cm down from the upper joint
KB=.78;H2=1.95;END=LEN-H2-.12;TUBE=LEN*.52
body=[paint(rev([(0,HA+.3),(R0,HA+.3),(R0,TUBE),(R0-.22,TUBE+.9),(R0-.22,TUBE+6.4),(R0-.1,TUBE+6.5),(R0-.1,TUBE+7.0),(.8,TUBE+7.2),(.8,END-3.4),(0,END-3.4)],q(0),-SD,40),'steel')]
gz=LEN-3.2                                                   # groove for the coupling's bolt
sp=cut(union([spline_(q(END-3.6),q(END),.8)]),[rev([(.61,-.36),(1.3,-.36),(1.3,.36),(.61,.36)],q(gz),SD,32)])
weld=paint(rev([(0,HA+.95),(R0+.2,HA+.95),(R0+.24,HA+1.1),(R0+.14,HA+1.3),(0,HA+1.35)],q(0),-SD,36),'weld')
shaft=make('steering_intermediate_shaft',union([c1,c2,paint(TA(cross(1)),'steel'),weld,paint(sp,'steel')]+body),'steel',UA)
# ================================================================== coupling
IN=(-1,0,0)                                                  # bolt eyes towards the engine: the upper arm is close on the other side
def eye(z):y=side(z,IN);return frame(UB,z,np.cross(y,z))
TU,TL=eye(SD),eye(-GD)
BU=3.2;k1=paint(TU(clamp(KB,H2,4.55,.8,BU)),'clcast');zl=S['coupling']
q90=lambda g:g.transform(np.c_[(0,1,0),(-1,0,0),(0,0,1),(0,0,0)])                  # its arms sit a quarter turn on, the bolt does not
k2=paint(TL(union([cut(clamp(KB,H2,4.55,.765,zl),[M.cube((9,9,4),True).translate((0,0,H2-.15-2))]),cut(q90(ears(KB,H2)),[rod((0,-2.4,0),(0,2.4,0),PIN*KB,24),rod((0,0,H2-.05),(0,0,9),.765,40)])])),'clcast')
def bellows():
    """rubber boot round the joint, bent with it: a sleeve on each hub, four folds between"""
    n=40;a=np.arange(n)*2*math.pi/n;p0,p3=UB+SD*2.75,UB-GD*2.75;p1,p2=UB+SD*.4,UB-GD*.4;T0=-SD;x=side(T0,IN);N=36;out=[];inn=[]
    for i in range(N+1):
        t=i/N;p=p0*(1-t)**3+3*p1*t*(1-t)**2+3*p2*t*t*(1-t)+p3*t**3;d=un(3*(p1-p0)*(1-t)**2+6*(p2-p1)*t*(1-t)+3*(p3-p2)*t*t);x=side(d,x);y=np.cross(d,x)
        r=1.42 if t<.09 or t>.91 else 1.95+.11*math.cos((t-.09)/.82*2*math.pi*4+math.pi)
        ring=lambda r:[p+r*(math.cos(s)*x+math.sin(s)*y) for s in a];out.append(ring(r));inn.append(ring(1.3 if t<.09 or t>.91 else r-.13))
    return paint(cut(loft(out),[loft(inn)]),'rubber')
coup=make('steering_shaft_coupling',union([k1,k2,paint(TU(cross(KB)),'steel'),bellows()]),'clcast',UB)
# ================================================================== bolts
b1,b2,b3=pinch(TA,UA,BZ),pinch(TU,UB,BU),pinch(TL,UB,zl)
bolts=make('steering_shaft_bolts',union([b1,b2,b3]),'zinc',UA)
TQ='manual 2787, 2788, 5099'
joint('cluster.shaft.column','cluster_column','steering_intermediate_shaft','bore',UA+AX*BZ,AX,1.6,MAN,by=['steering_shaft_bolts'])
joint('cluster.shaft.coupling','steering_intermediate_shaft','steering_shaft_coupling','bore',UB+SD*BU,SD,1.6,MAN,by=['steering_shaft_bolts'])
joint('cluster.coupling.gear','steering_gear','steering_shaft_coupling','bore',GP,GD,1.52,MAN,by=['steering_shaft_bolts'])
for i,(T,z,b) in enumerate(((TA,BZ,'steering_intermediate_shaft'),(TU,BU,'steering_shaft_coupling'),(TL,zl,'steering_shaft_coupling'))):
    pt=lambda v:A((T(rod(v,A(v)+(1e-3,0,0),1e-3,4)).bounding_box()[:3]));o=pt((0,1.02,z));d=un(pt((9,1.02,z))-o);joint(f'cluster.shaft_bolt.{i+1}',b,'steering_shaft_bolts','thread',o-d*.6,d,.8,MAN,by='itself')
print('upper joint',UA.round(3),'lower',UB.round(3),'shaft axis',SD.round(4),'length',round(LEN,2),'bends',[round(math.degrees(math.acos(a@SD)),1) for a in(AX,GD)])
for o in(shaft,coup,bolts):o.data.calc_loop_triangles();print(o.name,len(o.data.loop_triangles),'triangles')
bpy.data.libraries.write(WORK+'/cl_shaft.blend',{shaft,coup,bolts},fake_user=True);json.dump(JT,open(WORK+'/cl_shaft_joints.json','w'),indent=1)
