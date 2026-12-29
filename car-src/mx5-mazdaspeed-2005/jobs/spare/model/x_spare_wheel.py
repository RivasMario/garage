"""Temporary spare wheel T105/70D15 on a black 15 x 4 steel wheel, its tire and valve, and the bolt that holds it down in the trunk.
Run: python3 jobs/spare/model/x_spare_wheel.py    opens work/solids.blend (materials only), writes work/x_spare_wheel.blend
World cm, x driver's side, y rearward, z up. The same meshes lie in the trunk and stand on the four hubs (spare_mounted_front, _rear, their _tire and _valve, _r = passenger's side).
Local frame of all meshes: origin = where the axis meets the mounting face of the steel disc, x = axis, + out of the car, valve towards +z.
The other side of the car gets the mesh turned by 180 degrees about z, not mirrored, so that the lettering stays readable; the valve stays up on both sides."""
import os,sys;ROOT_=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))));sys.path.insert(0,ROOT_+'/model')
# ================================================================== PLACES: change them here, everything follows
AXIS=(0.009,0.129,0.992)                  # trunk: axis of the wheel, outer face up (scan)
AXIS_AT=(2.6,288.6,-29.9)                 # trunk: point on the axis where h = 0. h = height along the axis, all sections below are written in (radius, h)
INWARD=46.9                               # trunk: direction from the label to the middle, degrees round the axis (scan: corner of the yellow label)
HUB=dict(front=(74.75,17.7,-45.3),rear=(76.0,244.2,-45.3))    # face the stock wheel sits on (brake disc hat), wheel center line; the same numbers as jobs/chassis/src/hardpoints.py
STUDS=(45,135,225,315);PC=5.0             # stud angles and radius of the bolt circle
# ------------------------------------------------------------------ sizes
FACE=-1.0                                 # h of the mounting face. Not higher: the rim well then runs into the front caliper support, which reaches .34 past the hub face at r 17.14
MID=-1.85                                 # h of the middle plane of rim and tire
SEAT=1.56                                 # outer edge of the cone seats above the mounting face (stock wheel: 1.96)
BORE=2.75;TD=.35;TR_=.28                   # center bore radius, sheet of disc and rim
TIP=-6.6                                  # h of the lower end of the hold-down bolt
NT,NW=96,72                              # segments of tire and wheel
# ==================================================================
from base import *
import csg
from csg import M,rod,union,cut,paint,spline as sp
from scipy.interpolate import PchipInterpolator
BLK,YEL,INK,TIRE,ZN='spare_black','spare_yellow','spare_ink','tirerub','spare_zinc'
def mats():
    mat(BLK,(25,25,27),.40,.15,'cast',.10,uvs=.3,coat=.35);mat(YEL,(238,196,26),.42);mat(INK,(20,20,20),.55)
    mat(TIRE,(27,28,29),.72,0,'rubber',.35,uvs=.2);mat(ZN,(176,170,148),.38,.85,'cast',.12,uvs=.6)
XA=(1,0,0);CS=csg.m.CrossSection;OP=csg.m.OpType
def pol(x,r,deg):a=math.radians(deg);return np.array((x,r*math.cos(a),r*math.sin(a)))      # 0 = +y, 90 = +z
def turn(c,n):return csg.place(c.revolve(n),(-FACE,0,0),XA)                                # section in (r, h) spun round the axis
def off(p,t):
    """line p moved by t to its left"""
    p=np.array(p,float);a=np.diff(p,axis=0);a/=np.linalg.norm(a,axis=1)[:,None];n=np.c_[-a[:,1],a[:,0]];n=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]);n/=np.linalg.norm(n,axis=1)[:,None]
    return p+n*t/np.r_[1,np.clip((n[1:-1]*np.c_[-a[1:,1],a[1:,0]]).sum(1),.7,1),1][:,None]
def sheet(p,t,hid=None):
    """section of a sheet: seen side p, t thick to its left, edges broken. hid: numbers of the points kept on the hidden side"""
    p=np.array(p,float);q=off(p,t);q=q if hid is None else q[hid];m0,m1=off(p,t/2)[[0,-1]];e=.25*t;d0=(p[0]-p[1])/np.linalg.norm(p[0]-p[1])*e;d1=(p[-1]-p[-2])/np.linalg.norm(p[-1]-p[-2])*e
    return csg.cs(np.vstack([[m0+d0+(p[0]-m0)*.6],p,[m1+d1+(p[-1]-m1)*.6],[m1+d1+(q[-1]-m1)*.6],q[::-1],[m0+d0+(q[0]-m0)*.6]]))
mir=lambda p:[(r,2*MID-h) for r,h in p[::-1]]
def flat(s,size,font,sx=1):
    """lettering as a flat outline, middle at the origin"""
    t=text('t',s,(0,0,0),size,Matrix.Identity(3),INK,font,.5,sx);t.data.materials.clear();me=t.data;me.calc_loop_triangles();z=max(v.co.z for v in me.vertices)
    c=CS.batch_boolean([csg.cs([me.vertices[i].co[:2] for i in l.vertices]) for l in me.loop_triangles if l.area>1e-7 and min(me.vertices[i].co.z for i in l.vertices)>z-1e-4],OP.Add).simplify(.024*size);bpy.data.objects.remove(t)
    b=c.bounds();return c.translate((-(b[0]+b[2])/2,-(b[1]+b[3])/2))
def width(c,w):b=c.bounds();k=w/(b[2]-b[0]);return c.scale((min(k,1.0),1))
SANS='/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
# ---------------------------------------------------------------- steel wheel. (r, h) of the side people see
RID=1.15+FACE                              # top of the raised ring that carries the nut seats
DISC=[(BORE,FACE+TD),(3.25,FACE+TD),(3.6,FACE+TD+.12),(3.95,RID-.13),(4.3,RID),(5.7,RID),(6.05,RID-.13),(6.4,FACE+TD+.12),(6.75,FACE+TD),(7.1,FACE+TD+.04),(7.42,FACE+TD+.3),(7.66,FACE+TD+.85),(7.95,1.6),(8.24,3.55),(8.48,4.65),(8.8,5.28),(9.3,5.58),(9.9,5.6),(10.6,5.45),(12.2,5.1),(13.7,4.68),(14.8,4.36),(15.3,4.1),(15.65,3.55),(15.95,2.55),(16.3,1.35),(16.65,.42),(16.95,.02),(17.32,-.12),(17.47,-.22),(17.5,-.42)]
FACEH=PchipInterpolator(*np.array(DISC[16:26]).T)
RIMH=[(17.4,MID),(17.4,-.6),(17.55,-.24),(17.95,.06),(18.38,.45),(18.64,.92),(18.72,1.45),(18.74,2.0),(18.86,2.42),(19.18,2.76),(19.7,3.02),(20.25,3.22),(20.72,3.4)]
RIMV=mir([RIMH[i] for i in(1,2,4,5,7,8,9,12)])+RIMH[1:]                   # inner side of the rim from the inboard flange to the outboard one
RHID=[0,1,2,3,5,7,8,10,11,13,15,16,17,19]
LIP=(20.86,3.42,.19)                       # rolled edge of the flange: r, h, radius
LAB=dict(z=(-15.03,-10.5),y=(-.9,3.1))     # yellow label on the disc
VR,VH,VD=18.2,.26,np.array((-.38,.925))    # valve: foot on the rim (r, h) and its direction
vp=lambda s:np.array((VH+VD[1]*s-FACE,0,VR+VD[0]*s))
def wheel_():
    lips=[CS.circle(LIP[2],8).translate((LIP[0],h)) for h in(LIP[1],2*MID-LIP[1])]
    rim=turn(CS.batch_boolean([sheet(RIMV,-TR_,RHID)]+lips,OP.Add),NW)
    prof=np.array(DISC);disc=turn(sheet(prof,-TD,[0,2,4,5,7,8,10,12,14,16,18,21,23,25,27,-1]),NW)
    g=[rim];b=[];c=[]
    for q in STUDS:                        # nut seats: pressed up out of the ring, hollow from behind
        L=lambda x,q=q:pol(x,PC,q);b.append(csg.rev([(0,.9),(2.0,.95),(1.85,1.14),(1.6,1.36),(1.46,1.5),(1.36,SEAT),(0,SEAT)],L(0),XA,28))
        c+=[rod(L(SEAT-.78),L(SEAT+.0005),.70,24,1.16),rod(L(-1),L(SEAT),.70,24),rod(L(SEAT),L(SEAT+1),1.16,24)]
    for k in range(8):                     # vent holes in the shoulder of the dish, slots along the circle
        a=22.5+45*k;c.append(csg.hull(*[rod(pol(3,9.35,a+s*3.6),pol(9,9.35,a+s*3.6),.72,18) for s in(-1,1)]))
    welds=[csg.pipe([pol(-.05-FACE,17.12,a+s) for s in np.linspace(-13,13,8)],.17,7,raw=True) for a in(45,135,225,315)]
    c.append(rod(vp(-1.5),vp(1.5),.575,20))
    w=cut(union(g+[disc]+b+welds),c)
    z,y=LAB['z'],LAB['y'];cz,cy=sum(z)/2,sum(y)/2
    def lay(lift,deep):
        def f(p):
            s,t,k=p;Z,Y_=cz+s,cy-t;return (float(FACEH(math.hypot(Y_,Z)))-FACE+(lift if k>.5 else -deep),Y_,Z)
        return f
    lab=CS.square((z[1]-z[0]-.3,y[1]-y[0]-.3),True).offset(.15,csg.m.JoinType.Round,2,12).extrude(1).refine_to_length(.75).warp(lay(.03,.12))
    W=z[1]-z[0]-.5;tx=[]
    for s,size,at in(('TEMPORARY USE ONLY',.50,1.5),('MAX 50 mph',.82,.68),('(80 km/h)',.56,-.13),('60 psi  (420 kPa)',.56,-.88),('T105/70D15',.44,-1.55)):tx.append(width(flat(s,size,SANS),W).translate((0,at)))
    tx=CS.batch_boolean(tx+[CS.square((W,.045),True).translate((0,1.13)),CS.square((W,.045),True).translate((0,-1.24))],OP.Add).extrude(1).refine_to_length(.9).warp(lay(.05,.01))
    return union([paint(w,BLK),paint(lab,YEL),paint(tx,INK)])
def valve_():
    V_=lambda p,n=18:csg.rev(p,vp(0),vp(1)-vp(0),n);w=TR_
    return union([paint(V_([(0,-w-.5),(.5,-w-.5),(.86,-w-.32),(.88,-w-.12),(.575,-w+.02),(.575,.05),(.76,.07),(.77,.2),(.6,.42),(.46,.72),(.4,1.0),(0,1.0)]),'rubbersh'),paint(V_([(0,.9),(.3,.9),(.3,1.35),(0,1.35)],14),'brass'),
        paint(V_([(0,1.06),(.42,1.06),(.45,1.12),(.45,1.75),(.36,1.88),(0,1.88)],16),'plastic')])
# ---------------------------------------------------------------- tire
CROWN=26.4;TW=3.25;tr=lambda w:CROWN-.137*w*w      # rounded tread as scanned
SIDE=[(20.98,3.16),(21.14,3.36),(21.3,3.46),(21.45,3.42),(21.6,3.42),(22.1,3.36),(22.6,3.24),(23.05,3.05),(23.17,3.09),(23.3,3.04),(23.38,2.88),(23.85,2.55),(24.35,2.02),(24.72,1.6)]
sideh=PchipInterpolator(*np.array([(21.45,3.42),(21.6,3.42),(22.1,3.36),(22.6,3.24),(23.05,3.05),(23.38,2.88)]).T)
GR=((1.15,.17),);DEP=.42                   # grooves round the tire: distance from the middle, half width
def tire_():
    bead=[tuple(p) for p in off(RIMV,-TR_-.02)[[-8,-6,-5,-4,-3,-1]]]                  # lies on seat and flange of the rim
    w=[TW,2.75,2.1]+[q for c,b in GR for q in(c+b+.0,c+b-.04,c-b+.04,c-b)]+[.55]
    top=[(tr(a)-(DEP if 4<=i<=5 else 0),MID+a) for i,a in enumerate(w)]
    half=bead+SIDE+top;o=csg.cs(half+[(tr(0),MID)]+mir(bead+[SIDE[i] for i in(1,3,5,7,10,12,13)]+top))
    lin=[(18.2,.9),(19.9,1.6),(21.6,2.45),(23.2,2.1),(24.5,.75),(25.3,-.6)];g=turn(o,NT)-turn(csg.cs(lin+[(25.45,MID)]+mir(lin)),40)
    N=36;st=360/N;s=[]
    for e in(1,-1):                        # cuts across the shoulders
        R=[]
        for a,d in((1.62,0),(2.4,.9),(3.6,1.9)):
            t=.115/25*57.3;fl=tr(a)-.36-.25*max(0,a-2.6);R.append([pol(MID+e*a-FACE,r,d+q) for q,r in((-t*1.0,fl),(t*1.0,fl),(t*1.5,27),(-t*1.5,27))])
        one=csg.loft(R);s+=[one.rotate(((k+(.5 if e<0 else 0))*st,0,0)) for k in range(N)]
    g=cut(g,s);let=[]
    for txt,a0,size in(('T105/70D15',90,1.05),('TEMPORARY USE ONLY',270,.8)):
        def bend(p,a0=a0):
            u,v,k=p;r=22.32+v;a=math.radians(a0)-u/22.32;return (float(sideh(r))-FACE+(.055 if k>.5 else -.08),r*math.cos(a),r*math.sin(a))
        c=flat(txt,size,SANS,1.15);let.append(c.extrude(1).warp(bend))
    return union([g]+let)
# ---------------------------------------------------------------- hold-down bolt, drawn along +x like the wheel: cone washer in the center bore, 21 mm head
def bolt_():
    x=lambda h:h-FACE;H=FACE+TD;B=lambda p,n=40:csg.rev([(r,x(h)) for r,h in p],(0,0,0),XA,n)
    p=[(.42,H-.62),(1.8,H-.62),(1.98,H-.54),(2.78,H+.03),(3.12,H+.27),(3.3,H+.33),(3.42,H+.27)];wash=turn(csg.cs(p+[(3.47,H+.36),(3.42,H+.47),(3.28,H+.55),(3.02,H+.5),(2.66,H+.25),(1.9,H-.29),(1.74,H-.35),(.42,H-.35)]),40)
    h0=H-.35;rc=1.05/math.cos(math.pi/6);q=lambda h:(x(h),0,0)
    head=union([rod(q(h0-.01),q(h0+.2),1.5,36,1.42),(rod(q(h0+.1),q(h0+1.55),rc,6)^B([(0,h0),(rc+.02,h0),(rc+.02,h0+1.38),(1.06,h0+1.55),(0,h0+1.55)],36))-rod(q(h0+1.42),q(h0+2),.72,24,.84)])
    shank=B([(0,h0+.05),(.4,h0+.05),(.4,-2.8),(.4,-4.0),(.34,-4.08),(0,-4.08)],14);pr=[(0,-4.0)];n=9;a,b=-4.05,TIP+.28;k=(a-b)/n
    for i in range(n):y=a-k*i;pr+=[(.335,y),(.4,y-.42*k),(.4,y-.58*k)]
    thr=B([(0,TIP),(.24,TIP),(.3,TIP+.06),(.335,b)]+pr[1:][::-1]+[(0,-4.0)],14)
    return union([wash,head,shank,thr])
# ---------------------------------------------------------------- objects
def done(n,g,mt,tol=1e-3):
    k=[s for s in g.decompose() if s.volume()>0];print(f'{n:16s}{g.num_tri():7d} tri, {len(k)} piece(s), {g.status()}')
    o=csg.make(n,g.simplify(tol),mt,lib.col,MATS,34);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=70;old=o.data;app(o);bpy.data.meshes.remove(old);o.data.name=n;return o
def twin(o,n):
    q=bpy.data.objects.new(n,o.data);lib.col.objects.link(q);return q
def stowed():
    A=V(AXIS).normalized();x=V((0,1,0)).cross(A).normalized();y=A.cross(x);a=math.radians(INWARD);z=x*math.cos(a)+y*math.sin(a)
    return Matrix.Translation(V(AXIS_AT)+A*FACE)@Matrix((A,z.cross(A),z)).transposed().to_4x4()
def put(o,m):l,q,_=m.decompose();o.location=l;o.rotation_mode='XYZ';o.rotation_euler=q.to_euler()
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection;had=set(bpy.data.objects)
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials});materials();mats()
    P=dict(wheel=done('spare_wheel',wheel_(),BLK,.0015),tire=done('spare_tire',tire_(),TIRE,.004),valve=done('spare_valve',valve_(),'rubbersh'));hold=done('spare_hold_down',bolt_(),ZN)
    for o in [*P.values(),hold]:put(o,stowed())
    for e,(x,y,z) in HUB.items():
        for sx,s in((1,''),(-1,'_r')):
            for k,o in P.items():
                q=twin(o,f'spare_mounted_{e}'+('' if k=='wheel' else '_'+k)+s);q.location=(sx*x,y,z);q.rotation_euler=(0,0,0 if sx>0 else math.pi)
    mine=[o for o in bpy.data.objects if o not in had]
    for o in mine:o['sys']='spare';o['alone']=o.data.name
    for im in {n.image for o in mine for t in o.data.materials for n in t.node_tree.nodes if n.type=='TEX_IMAGE'}:
        q=H+'/tex/'+os.path.basename(im.filepath)
        if not im.packed_file and os.path.exists(q):im.filepath=q;im.pack()
    bpy.context.view_layer.update();bpy.data.libraries.write(WORK+'/x_spare_wheel.blend',set(mine),fake_user=True,compress=True)
    d={o.data.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in mine};print('unique triangles',sum(d.values()),d);print('stock lug nuts move by x',round(SEAT-1.96,2),'cm (driver\'s side), front and rear')
