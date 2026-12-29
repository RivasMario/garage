"""Footwell around the clutch pedal, second version -> work/pd_floor.blend + work/pd_floor_joints.json
Carpet, foot rest, brake pedal, accelerator pedal, steering shaft boot, column support, cable of the clutch switch. The sheet itself belongs to the body thread. Shared numbers: model/place_pedals.json, joints to the sheet: wall_joints.json.
Drawings: brake pedal exploded and side view (38.35 px of the 3x side view = 1 cm, push rod pin = (677,400)), accelerator pedal and cable. Photos of the car win where they show more."""
from base import *
import csg as c
from csg import M,union,cut,rod,hull,paint,prism,rev,pipe,loft,ball,thread,X,Z
import manifold3d as m3
import pd_covers as PC
CY=c.Y;MY=WORK+'/pd_floor';os.makedirs(MY,exist_ok=True);PL=json.load(open(H+'/place_pedals.json'));A=np.array
CJ=json.load(open(WORK+'/pd_clutch_joints.json')) if os.path.exists(WORK+'/pd_clutch_joints.json') else {}
WJ=json.load(open('/mnt/project-files/garage-app/incoming/clutch-pedal/second/wall_joints.json'))
print('clutch joints',len(CJ))
def carpet_tex():
    from PIL import Image
    from scipy.ndimage import gaussian_filter as G
    r=np.random.default_rng(3);N=256;h=np.zeros((N,N))
    for s,k in((.9,1.),(1.8,1.3),(5,1.0)):
        q=G(r.standard_normal((N,N)),s,mode='wrap');h+=k*q/q.std()
    h/=h.std();dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.42;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.42;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1)[...,None]
    Image.fromarray(((n*.5+.5)*255+.5).astype('uint8')).save(MY+'/pd_carpet_n.png')
    f=r.standard_normal((N,N));b=np.clip(31+4.5*h+5*(f>1.9),8,70);Image.fromarray(np.stack([b,b*1.0,b*1.04],-1).astype('uint8')).save(MY+'/pd_carpet.png')
carpet_tex()
mat('pdcarpet',(32,32,34),.95,0,'../../work/pd_floor/pd_carpet_n',.9,tex=MY+'/pd_carpet.png',uvs=.13)
mat('pdpad',(188,190,193),.34,.92)
JT={}
def J(i,a,b,t,at,d,size,src='estimate',**k):
    JT['footwell.'+i]=dict(a=a,b=b,type=t,on='',at=[round(float(q),3) for q in at],dir=[round(float(q),4) for q in V([float(q) for q in d]).normalized()],size=size,src=src,**k)
def mk(n,g,mt,ori=None,ang=36,late=0,bev=0,L=0):
    o=c.make(n,g,mt,lib.col,MATS,ang)
    if L:finalize_len(o,L)
    if ori is not None:p=V([float(q) for q in ori]);o.data.transform(Matrix.Translation(-p));o.location=p
    if late:o['late']=late
    return o
def finalize_len(o,L):
    """split long edges so that the baked shading has somewhere to sit"""
    bm=bmesh.new();bm.from_mesh(o.data)
    for i in range(3):
        v=[q.co[i] for q in bm.verts];a,b=min(v),max(v);n=int((b-a)/L)
        for k in range(1,n):
            d=V([float(i==j) for j in range(3)]);x=a+(b-a)*k/n+.013
            fs=[f for f in bm.faces if min(q.co[i] for q in f.verts)<x-.02<max(q.co[i] for q in f.verts)-.04 and max(e.calc_length() for e in f.edges)>L*.8]
            bmesh.ops.bisect_plane(bm,geom=fs+list({e for f in fs for e in f.edges})+list({q for f in fs for q in f.verts}),dist=1e-3,plane_co=d*x,plane_no=d)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data);bm.free();me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(36))
def bslab(pts,h,p,d,up,bev=.06,seg=2):
    """flat outline (also concave) with rounded edges: pts along up, across; h along d"""
    o=poly('t',[(float(a),float(b)) for a,b in pts],h,'steel',bev,None,(0,0,0),seg);g=c.solid(o);bpy.data.objects.remove(o);return c.place(g,p,d,up)
yz=dict(d=(1,0,0),up=(0,1,0))                                        # prism(pts=(y,z), h along +x)
def side(pts,x0,x1,bev=0):return (bslab(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0),bev) if bev else prism(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0)))
def face(pts,y0,y1,bev=0):                                               # pts=(z,x), h along +y
    return (bslab if bev else prism)(pts,y1-y0,(0,y0,0),(0,1,0),(0,0,1),*([bev] if bev else []))
def rr(z0,z1,x0,x1,r,n=5):
    q=rrect(z1-z0,x1-x0,r,n);return [(a+(z0+z1)/2,b+(x0+x1)/2) for a,b in q]
def hexn(p,d,af,h,mt='zinc',r=0,wash=0):
    """hexagon nut with chamfers, bored for a thread of radius r"""
    p=A(p,float);d=A(d,float)/np.linalg.norm(d);R=af/2/math.cos(math.pi/6);q=lambda s:p+d*s
    g=rod(q(0),q(h),R,6)^rev([(0,0),(af*.485,0),(R*1.01,h*.16),(R*1.01,h*.84),(af*.485,h),(0,h)],p,d,30)
    if wash:g=union([g,rod(q(0),q(.12),wash,28)])
    if r:g=g-rod(q(-.1),q(h+.1),r,18)
    return paint(g,mt)
def hbolt(p,d,af,h,r,L,mt='zinc',wash=0):
    """bolt: head on p facing d, threaded shank of length L the other way"""
    p=A(p,float);d=A(d,float)/np.linalg.norm(d);return union([hexn(p,d,af,h,mt,0,wash),paint(rod(p+d*.05,p-d*L*.45,r,18),mt),thread(p-d*L*.4,p-d*L,r,.2,mt,10)])
def coil(ax0,d,r,w,turns,pitch,n=14,seg=8,a0=0,up=(0,0,1)):
    B=c.basis(d,up);k=int(turns*n);return [A(ax0,float)+B@A((r*math.cos(a0+2*math.pi*i/n),r*math.sin(a0+2*math.pi*i/n),pitch*i/n)) for i in range(k+1)]
def off(pl,d):
    """polyline (2D) moved d to its left"""
    P=[A(q,float) for q in pl];o=[]
    for i in range(len(P)):
        t0=P[i]-P[i-1] if i else P[1]-P[0];t1=P[i+1]-P[i] if i<len(P)-1 else t0;t0=t0/np.linalg.norm(t0);t1=t1/np.linalg.norm(t1)
        n0=A((-t0[1],t0[0]));n1=A((-t1[1],t1[0]));b=n0+n1;b/=np.linalg.norm(b);o.append(P[i]+b*d/(b@n0))
    return o
# ============================================================ places
YW=PL['wall_y'];CS=PL['carpet_y'];CT=CS-YW;YE=84.;ZF=PL['floor_z'];ZFR=PL['floor_rear_z'];ZB=PL['wall_low_z'];TD=A(PL['toe_dir'][1:]);TD=TD/np.linalg.norm(TD);TN=A((-TD[1],TD[0]))   # TN points into the cabin
XK=69.3;XSILL,ZSILL=62.05,-47.5                                             # kick panel; inner face of the floor's upturned edge and top of the sill
CX,CZ=PL['clutch']['x'],PL['clutch']['rod_z'];BX,BZ=PL['brake']['booster_axis'];AXC,AZC=PL['accelerator']['cable'];YF=PL['brake']['field_y'];YP=YF+PL['brake']['plate']
SDX,SDZ=PL['brake']['studs_dx_dz'];STUDS=[(BX+s*SDX,BZ+t) for s in(-1,1) for t in(SDZ,-SDZ)]
HARN_L=(65.6,-7.6)                                                           # grommet in the wall
ACCB=[tuple(q) for q in PL['accelerator']['bolts_xz']]
OPX,_,OPZ=PL['steering']['opening']                                          # opening for the steering shaft
_a=math.radians(PL['column']['angle']);HUB=A(PL['column']['hub'],float);CA=A((0,math.cos(_a),math.sin(_a)));CU=A((0,-math.sin(_a),math.cos(_a)))   # column: along it to the driver, square to it upwards
UJ,_l=(A(q,float) for q in PL['steering']['shaft']);SHD=(UJ-_l)/np.linalg.norm(UJ-_l);SHR=PL['steering']['shaft_dia']/2                                     # upper universal joint, direction and radius of the intermediate shaft
def shaft(y):return UJ+SHD*((y-UJ[1])/SHD[1])
def toe_pt(s,h=0):return A((YW,ZB))+TD*s+TN*h                                # s down the slope from the bend, h above the sheet
# ============================================================ carpet
def carpet():
    """from the foot of the tunnel (x 25) to the sill, wall to y 84, where the cabin carpet goes on. Underside on the bead tops of the floor"""
    from skimage.measure import marching_cubes
    st=.42;lo=A((22.6,53.4,-56.));hi=A((71.,88.,-23.));n=np.ceil((hi-lo)/st).astype(int)+1;ax=[lo[i]+st*np.arange(n[i]) for i in range(3)]
    x=ax[0][:,None,None];y=ax[1][None,:,None];z=ax[2][None,None,:]
    ss=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1));full=(n[0],n[1],n[2])
    def box(*d):                                                             # distance to a block given by its open faces: round outer corner
        m_=np.maximum.reduce([np.broadcast_to(q,full) for q in d]);h=np.sqrt(sum(np.maximum(np.broadcast_to(q,full),0)**2 for q in d));return np.where(m_>0,h,m_)
    def field(z0,z1):                                                        # z0 floor in front, z1 floor at the rear edge
        fl=z-(z0+(z1-z0)*ss((y-80.6)/3.4)+(.26 if z0<ZF else .13)*np.exp(-((y-80.05)/1.0)**2));dt=(y-YW)*TN[0]+(z-ZB)*TN[1]
        a=np.broadcast_to(c.smin(c.smin(np.broadcast_to(y-YW,(1,n[1],n[2])),np.broadcast_to(dt,(1,n[1],n[2])),1.0),np.broadcast_to(fl,(1,n[1],n[2])),1.6),full)
        a=c.smin(a,np.broadcast_to(XK-x,full),2.2)                           # kick panel
        return c.smin(a,box(XSILL+.3*ss((z+49.9)/1.0)*ss((y-64)/1.5)-x,z-ZSILL-.27*(1-ss((y-63.9)/1.5))),1.4).astype('d')                # sill
    def iso(a,t):                                                           # everything on the cabin side of the surface
        f=t-a
        for k in range(3):
            for e in(0,-1):i=[slice(None)]*3;i[k]=e;f[tuple(i)]=np.maximum(f[tuple(i)],.01)
        f[np.abs(f)<1e-5]=1e-5;v,t_,_,_=marching_cubes(f,0,spacing=(st,)*3);v=v+lo
        if (np.cross(v[t_[:,1]],v[t_[:,2]])*v[t_[:,0]]).sum()<0:t_=t_[:,::-1]
        me=m3.Mesh64(v.astype('d'),t_.astype('uint64'));me.merge();g=M(me);assert not g.is_empty(),g.status();return max(g.decompose(),key=lambda s:s.volume()).simplify(.045)
    g=iso(field(ZF-.15,-54.25),.03)-iso(field(ZF,-54.13),CT)
    edge=[(53,PL['carpet_top_z']),(55.4,PL['carpet_top_z']),(56.0,-27.5),(57.2,-32.5),(60,-37.6),(64,-42),(68.5,-45.2),(73,-46.3),(77,-45.2),(YE,-45.2,0),(YE,-56,0),(53,-56)]
    g=g^side([tuple(q) for q in PC.P.fil(edge,1.2,6)],25.0,71)
    cu=[side([(77.6,-60),(77.6,-40),(140,-40),(140,-60)],64.2,75),side([(75.4,-46.5),(75.4,-40),(78,-40),(78,-46.5)],64.2,75)]              # door opening: ends on the sill
    cu+=[M.cube((6,40,20)).translate((25.44-6,54.2,-62.75)),side([(54.2,-42.85),(61.3,-42.85),(67.6,-51.8),(67.6,-62),(54.2,-62)],20,26.25),side([tuple(toe_pt(q,h)) for q,h in((8.2,-.4),(21.6,-.4),(21.6,.27),(8.2,.27))],20,27.25),M.cube((6,1.3,20)).translate((25.85-6,79.45,-62.75))]                                                                         # side of the tunnel: the edge stands against it
    cu+=[rod(p-n_*1.2,p+n_*.6,.42,12) for p,n_ in FRB]+[CY(50,60,OPX,OPZ,3.85,48)]+foot_pads(.05)                                        # foot rest: bolts and the seats of its feet; steering shaft boot
    g=cut(g,cu);return paint(max(g.decompose(),key=lambda s:s.volume()),'pdcarpet')
# ============================================================ brake pedal
PV=A(PL['brake']['pivot'],float);PIN=A(PL['brake']['pin'],float);PM=A(PL['brake']['pad_mid_rest'],float)      # pivot, clevis pin, pad middle (y,z)
SHORT=19.70-(PIN[1]-PM[1])                                                 # the drawing has 19.70 from the rod down to the pad: what the arm is shorter than drawn, taken out below the shoulder
print('brake arm: shorter than the drawing by',round(SHORT,3))
def bp(px,py):                                                              # side view pixels -> (y,z)
    return (PIN[0]+(px-677)/38.35,PIN[1]-(py-400)/38.35+SHORT*(lambda t:t*t*(3-2*t))(min(1,max(0,(py-540)/600))))
PX=PL['brake']['pad_x'];PTL=A((.478,-.878));PNL=A((.878,.478));PR=13.
def curved(g,R=PR,mid=PM,t=PTL,n=PNL,x0=PX,L=.8):
    """flat piece (x across, y along the pad downwards, z out) laid round the pad's curve"""
    C_=mid-n*R
    def f(v):
        v=np.asarray(v);a=v[:,1]/R;r=R+v[:,2];u=C_+(np.outer(r*np.cos(a),n)+np.outer(r*np.sin(a),t));return np.c_[v[:,0]+x0,u]
    return g.refine_to_length(L).warp_batch(f)
def flat(w,h,r,t,z0,bev=.05,n=6,seg=2):
    o=poly('t',[(float(a),float(b)) for a,b in rrect(w,h,r,n)],t,'steel',bev,None,(0,0,z0),seg);g=c.solid(o);bpy.data.objects.remove(o);return g
BD=A((0,.991,.134));BD=BD/np.linalg.norm(BD);ST=A((BX+.1,PIN[0]+3.21,BZ-.26))    # brake switch axis, and where it meets the stopper tab
swp=lambda s:ST+BD*s
PSC=[(-1.62,-2.7),(1.62,2.7)]                                              # studs on the back of the pad cover (x, along)
def brake():
    fr=[(622,145),(622,320),(625,535),(630,552),(638,562),(634,600),(632,640),(640,700),(655,765),(682,835),(706,885),(735,935),(764,995),(795,1050),(840,1120),(880,1175),(925,1232),(960,1240),(1025,1240)]
    bk=[(775,145),(775,270),(783,400),(787,500),(787,535),(780,548),(762,556),(756,575),(752,640),(757,690),(765,740),(787,835),(820,935),(850,1000),(880,1050),(920,1100),(975,1150)]
    arm=bslab([bp(*q) for q in fr]+[bp(*q) for q in bk[::-1]]+[(PV[0]+1.99*math.cos(a),PV[1]+1.99*math.sin(a)) for a in np.linspace(.12,math.pi-.12,14)],.76,(BX-.38,0,0),(1,0,0),(0,1,0),.09)
    sm_=lambda t:t*t*(3-2*t)
    def f(v):v=np.array(v);v[:,0]+=(PX-BX)*sm_(np.clip((PM[1]+10.25-v[:,2])/7.2,0,1));return v
    arm=arm.refine_to_length(1.1).warp_batch(f)
    g=[arm]
    tube_=X(BX-2.3,BX+2.3,*PV,1.12,40);fil=[rev([(1.05,.3),(1.5,.38),(1.3,.5),(1.12,.7),(1.05,.7)],(BX,*PV),(s,0,0),36) for s in(-1,1)]
    st=curved(flat(4.9,7.4,.9,.26,-.78))                                     # pad plate behind the aluminum pad
    trim=curved(M.cube((14,9,8),True).translate((0,1.45,4-.64)).refine_to_length(.7))      # the arm stops in the plate
    g=[cut(union([arm]),[trim]),tube_,st]+fil
    w=[bp(858,1075),bp(930,1190)]                                                                 # weld between arm and plate
    # tab for the stopper: wraps the outboard face, bent round the rear edge
    B=c.basis(BD,(0,0,1));t0=[(-.95,-.95),(-.95,.75),(.95,.75),(.95,-.95)]
    g.append(bslab([(a,b) for a,b in rrect(1.9,2.0,.3,4)],.26,swp(-.26)+A((.05,0,0)),BD,(0,0,1),.05))
    g.append(hull(bslab(rrect(1.9,.26,.06,2),.2,swp(-.26)+A((.92,0,0)),-BD,(0,0,1),0.0),rod((BX+.5,ST[1]-1.36,ST[2]+.6),(BX+.76,ST[1]-1.36,ST[2]+.6),.35,12),rod((BX+.5,ST[1]-1.36,ST[2]-.6),(BX+.76,ST[1]-1.36,ST[2]-.6),.35,12)))
    g=cut(union(g),[X(BX-10,BX+10,*PV,.93,36),X(BX-1,BX+1,*PIN,.42,24),X(BX-1,BX+1,*bp(757,314),.24,16),rod(swp(-1.2),swp(.4),.2,14),rod(swp(-1.2),swp(-.27),.30,18)]+[curved(M.cylinder(2,.29,.29,16).translate((a,b,-1.8))) for a,b in PSC])
    return paint(g,'metalblk')
BSL=[(v,x,1.75) for v in(1.4,-1.4,-3.3) for x in(-1.3,1.3)]                  # slots of the brake cover: as in the scan; the lower part (emblem) and the band at 0 (lettering) stay plain
def brake_pad():
    """aluminum cover with rubber inserts as on the car, a little wider than the clutch's. Two studs on its back go through the pad plate"""
    al,ru=PC.cover(lambda g:curved(g,L=9),lambda v:0.,lambda v:2.7,-4.7,4.7,BSL,r=.85);z=-PC.RUB-PC.TA
    ru=cut(ru,[curved(M.cylinder(1,.45,.45,20).translate((u,v,z-.87)),L=9) for u,v in PSC])
    st=[curved(paint(union([M.cylinder(.1,.44,.44,20).translate((u,v,z+.155)),M.cylinder(.8,.25,.25,14).translate((u,v,z-.62)),M.cylinder(.5,.215,.25,14).translate((u,v,z-1.1))]),'zinc'),L=5) for u,v in PSC]
    return union([paint(al,'pdpad'),paint(ru,'tapeblk')]+st)
def round_normals(o,mid=None,n_=None,R=None,x=None,k0=.985):
    """exact normals on the curved faces of a cover: long thin faces would shade unevenly"""
    mid=PM if mid is None else mid;n_=PNL if n_ is None else n_;R=R or PR
    me=o.data;L=A(o.location);C_=A((0,*(mid-n_*R)))-L;n=[tuple(q.vector) for q in me.corner_normals]
    for f in me.polygons:
        q=[A(me.vertices[me.loops[l].vertex_index].co)-C_ for l in f.loop_indices];h=[math.hypot(v[1],v[2]) for v in q]
        if min(h)<R-.6 or max(h)>R+.05 or max(h)-min(h)>.03:continue
        top=max(h)-min(h)<.004 and any(abs(h[0]-R+e)<.004 for e in(PC.RUB,.005))
        for l,d in zip(f.loop_indices,q):
            d=A((0,d[1],d[2]));d/=np.linalg.norm(d);k=float(A(f.normal)@d)
            if top or abs(k)>k0:n[l]=tuple(d if top else d*np.sign(k))
    me.normals_split_custom_set(n);return o
BW=2.75;BT=.23
def b_top(y):return np.interp(y,[58.6,60.25,60.8,62.45,76.85],[5.35,7.3,7.95,8.12,8.45])+BZ
def b_bot(y):return np.interp(y,[58.6,59.4,60.35,62.35,68.35,74.85,76.85],[-1.5,-.3,.65,1.6,3.9,6.05,6.4])+BZ
def b_w(y):return np.interp(y,[58.6,59.4,61.45,76.85],[2.32,2.36,BW,BW])          # narrow at the plate: room for the booster nuts beside it
def brake_bracket():
    ys=[58.5,59,59.4,59.9,60.25,60.5,60.8,61.45,62.45,65.45,68.35,71.45,74.85,76.85]
    def ring(y,d,ext=0,dz=0):
        w=b_w(y)-d;t=b_top(y)-d;b=b_bot(y)-dz;r=max(.08,.5-d);a=np.linspace(0,math.pi/2,5);P=[(-w,b)]+[(-w+r-r*math.cos(q),t-r+r*math.sin(q)) for q in a]+[(w-r+r*math.sin(q),t-r+r*math.cos(q)) for q in a]+[(w,b)]
        return [(BX+u,y,v) for u,v in P]
    outer=loft([ring(y,0) for y in ys]);inner=loft([ring(y,BT,0,3) for y in [57.5]+ys+[78]])
    em=loft([ring(y,-.13) for y in ys])^hull(X(BX,BX+10,66.25,BZ+6.3,.3,14),X(BX,BX+10,74.05,BZ+7.1,.3,14))          # pressed bead in the outboard wall
    g=[cut(union([outer,em]),[inner])]
    for s in(-1,1):                                                              # bottom edges turned outwards
        r=[]
        for y in ys[4:]:
            w=b_w(y);b=b_bot(y);e=max(.02,.85*min(1,(y-60.25)/1.5))
            r.append([(BX+s*(w-BT),y,b),(BX+s*(w+e),y,b),(BX+s*(w+e),y,b+BT),(BX+s*(w-BT),y,b+BT)])
        g.append(loft(r))
    # base plate, flat on the raised field of the wall; the nuts of the booster hold it
    out=c.disc_outline([(sz*SDZ,sx*SDX,1.25) for sx in(-1,1) for sz in(-1,1)]+[(5.05,sx*1.75,.75) for sx in(-1,1)],32)
    g.append(bslab([(a+BZ,b+BX) for a,b in out],YP-YF,(0,YF,0),(0,1,0),(0,0,1),.05))
    f_=lambda a,b,r_=.13:hull(ball(a,r_,8),ball(b,r_,8))
    for s in(-1,1):g.append(f_((BX+s*2.33,YP+.02,BZ-1.3),(BX+s*2.33,YP+.02,BZ+4.6)))                      # weld seams
    g.append(f_((BX-1.6,YP+.02,BZ+5.36),(BX+1.6,YP+.02,BZ+5.36)))
    g.append(bslab([(b_top(76.6)-.1,-1.75),(b_top(76.6)-1.95,-1.6),(b_top(76.6)-1.95,1.6),(b_top(76.6)-.1,1.75)],BT,(BX,76.85-BT,0),(0,1,0),(0,0,1),.04))   # rear end turned down
    # tab for the brake switch, welded to the outboard wall
    s0=1.15;P=[(-1.45,-1.1),(1.05,-1.1),(1.45,-.7),(1.45,2.4),(2.38,3.1),(2.38,6.4),(-.7,6.4),(-.9,2.6),(-1.45,1.9)]
    tab=bslab([(z,x) for x,z in P][::-1],.24,swp(s0)+A((-.1,0,0)),BD,(0,0,1),.05)
    wing=hull(rod(swp(s0)+A((1.2,0,-.4)),swp(s0)+A((1.4,0,-.4)),.2,10),rod(swp(s0)+A((1.2,0,2.6)),swp(s0)+A((1.4,0,2.6)),.2,10),rod(swp(s0-1.0)+A((1.2,0,2.4)),swp(s0-1.0)+A((1.4,0,2.4)),.2,10))
    g+=[tab,wing];zt=b_top(66.6);sl=lambda x0,x1,y0,y1,r_:hull(*[Z(zt-1,zt+2,BX+a,b,r_,14) for a in(x0,x1) for b in(y0,y1)])
    cu=[CY(YF-1,59.5,BX,BZ,1.95,40),hull(CY(YF-1,59.2,BX,BZ-4.25,1.0,28),CY(YF-1,59.2,BX,BZ-6,1.3,28)),X(BX-10,BX+10,*PV,.53,24)]+[CY(YF-1,YP+1,x,z,.475,24) for x,z in STUDS]
    cu+=[Z(zt-1,zt+2,BX-1.0,61.5,.3,18),sl(-.75,.75,62.75,65.95,.35),sl(-.95,.95,68.25,72.05,.35),sl(.1,.95,71.45,73.85,.3),rod(swp(s0-1),swp(s0+1),.62,24),Z(zt-1,zt+2,SPX,SPE[1]-.35,.22,14)]
    return paint(cut(union(g),cu),'metalblk')
SPX=BX-1.5;SPE=A((SPX,74.75,b_top(74.6)-.12));SPA=A((SPX,*bp(757,314)))   # return spring, upper rear end and pedal end
def brake_hw():
    g=[];z='zinc'
    # rear nose of the booster through plate and wall, rubber boot on it: squat, ribbed, flat end with six breather holes, as in the photo
    g.append(paint(rev([(0,0),(1.84,0),(1.84,2.62),(1.80,2.68),(1.2,2.68),(1.2,2.5),(0,2.5)],(BX,YF-2,BZ),(0,1,0),48),'steel'))
    b_=rev([(0,-.3),(1.5,-.3),(1.5,.08),(1.78,.10),(1.81,.18),(1.81,.36),(1.70,.43),(1.70,.52),(1.80,.58),(1.80,.80),(1.68,.87),(1.68,.96),(1.77,1.02),(1.77,1.24),(1.70,1.42),(1.50,1.54),(.82,1.60),(.74,1.66),(.70,1.78),(.62,1.82),(0,1.82)],(BX,YF+.6,BZ),(0,1,0),48)
    g.append(paint(cut(b_,[CY(YF+2.0,YF+3,BX+1.18*math.cos(a),BZ+1.18*math.sin(a),.15,12) for a in np.arange(6)*math.pi/3+.3]),'rubber'))
    # push rod, locknut, clevis
    r=lambda a,b,q,n=20:CY(a,b,BX,BZ,q,n)
    g+=[paint(r(YF+2.2,60.83,.36),z),thread((BX,60.75,BZ),(BX,PIN[0]-1.63,BZ),.42,.16,z,12),hexn((BX,60.81,BZ),(0,1,0),1.4,.6,z)]
    fk=union([hull(r(61.43,61.65,.78,24),r(61.75,62.0,.82,24))]+[hull(X(BX+a,BX+b,*PIN,.84,30),X(BX+a,BX+b,62.05,BZ,.84,24)) for a,b in((-.8,-.47),(.47,.8))]+[hull(X(BX-.8,BX+.8,61.75,BZ+.5,.18,12),X(BX-.8,BX+.8,61.75,BZ-.5,.18,12))])
    g.append(paint(cut(fk,[r(60.4,61.44,.43,16),X(BX-2,BX+2,*PIN,.41,24)]),z))
    g+=[paint(union([X(BX-1.02,BX+1.45,*PIN,.4,24),rev([(0,0),(.68,0),(.75,.07),(.75,.2),(.66,.27),(0,.27)],(BX-.82,*PIN),(-1,0,0),28)])-X(BX+1.05,BX+1.25,PIN[0],PIN[1],.1,8),'steel')]
    # spring clip through the pin
    xc=BX+1.14;y,zz=PIN;g.append(paint(pipe([(xc,y-.02,zz+1.15),(xc,y,zz+.6),(xc,y,zz-.8)],.07,7,3),'steel'));g.append(paint(pipe([(xc,y-.02,zz+1.13),(xc,y+.24,zz+1.4),(xc,y+.52,zz+1.1),(xc,y+.42,zz+.62),(xc,y+.5,zz+.1),(xc,y+.4,zz-.35),(xc,y+.62,zz-.85)],.07,7,4),'steel'))
    # pivot: bolt, guide pipe, bushings, washer, nut
    a,b=BX-BW+BT,BX+BW-BT;p=lambda x:(x,*PV)
    g+=[paint(cut(X(a,b,*PV,.71,30),[X(a-1,b+1,*PV,.51,20)]),'steel'),hexn(p(BX+BW),(1,0,0),1.7,.75,z,0,1.05),paint(X(a-1.55,b+.3,*PV,.5,20),z),thread(p(a-1.0),p(a-1.75),.5,.15,z)]
    g+=[paint(rod(p(BX-BW),p(BX-BW-.24),.92,26),'steel'),hexn(p(BX-BW-.24),(-1,0,0),1.7,.95,z)]
    for s in(-1,1):g.append(paint(cut(rev([(.72,-1.9),(.92,-1.9),(.92,.0),(1.1,.0),(1.13,.04),(1.13,.13),(1.08,.19),(.72,.19)],(BX+s*2.3,*PV),(s,0,0),32),[]),'white'))
    # return spring
    d=SPE-SPA;L=np.linalg.norm(d);d/=L;w=.095;R=.42;n0,n1=1.5,L-1.4;tn=17;nc=18
    cl=coil(SPA+d*n0,d,R,w,tn,(n1-n0)/tn,nc);hk=[A((BX+.48,SPA[1],SPA[2]))+d*.14,A((BX+.1,SPA[1],SPA[2]))+d*.14,A((BX-.55,SPA[1]+.0,SPA[2]))+d*.14,SPA+d*.35+A((.35,0,0)),SPA+d*1.0]
    e=cl[-1];up=[e+d*.3,SPE-d*.55,A((SPX,SPE[1]-.55,SPE[2]+.05)),A((SPX,SPE[1]-.42,SPE[2]+.32)),A((SPX,SPE[1]-.15,SPE[2]+.36)),A((SPX,SPE[1]+.12,SPE[2]+.36))]
    g.append(paint(pipe(hk+[c_ for c_ in cl[::1]]+up,w,7,1),'steel'))
    # stopper pressed into the pedal tab
    g.append(paint(rev([(0,-.75),(.12,-.7),(.26,-.42),(.19,-.3),(.19,0),(.74,.0),(.8,.07),(.8,.36),(.72,.45),(0,.47)],swp(0),BD,28),'white'))
    # nuts of the pad cover
    for u,v in PSC:g.append(curved(paint(union([M.cylinder(.42,.46,.46,6),M.cylinder(.1,.58,.58,20).translate((0,0,.33))])-M.cylinder(3,.258,.258,14).translate((0,0,-1)),z).translate((u,v,-1.225)),L=5))
    return union(g)
def brake_switch():
    g=[paint(union([rod(swp(.47),swp(1.0),.3,16)]),'white'),thread(swp(.85),swp(3.1),.6,.15,'plastic',18),hexn(swp(1.15+.24),BD,1.7,.6,'zinc')]
    b=lambda s0,s1,w,h,bev,mt,dz=0:paint(bslab(rrect(h,w,.12,3),s1-s0,swp(s0)+A((0,0,dz)),BD,(0,0,1),bev),mt)
    g+=[b(2.95,5.3,1.9,2.7,.1,'plastic')]
    # short collar round the seat of the lights plug, notch for its latch on top, two blades standing in it
    col=bslab(rrect(2.44,2.24,.18,4),SWSEAT+.62-5.1,swp(5.1),BD,(0,0,1),.05)
    col=cut(col,[bslab(rrect(2.26,2.04,.12,4),3,swp(SWSEAT-.01),BD,(0,0,1),0),c.place(M.cube((.9,.90,3),True),swp(SWSEAT+1.49)+c.basis(BD,(0,0,1))[:,0]*1.2,BD,(0,0,1))])
    g.append(paint(col,'plastic'));up_=c.basis(BD,(0,0,1))[:,0]
    for s_ in(-1,1):g.append(paint(hull(c.place(M.cube((.08,.6,.94),True),swp(SWSEAT+.23)+up_*s_*.36,BD,(0,0,1)),c.place(M.cube((.03,.5,.1),True),swp(SWSEAT+.75)+up_*s_*.36,BD,(0,0,1))),'brass'))
    return union(g)
SWSEAT=5.55                                                                # the plug of the lights wiring stops here
# ============================================================ column support
C0=HUB-54.8*CA-.6*CU;C0[0]=0;CB=(HUB[0]-4.2,HUB[0]+4.2)                       # face of the column's lower bracket at its two bolts
XB=PL['column_support']['crossbar_threads'];YT=XB[0][1]
def cp(x,u,a=0):return A((x,0,0))+C0+CU*u+CA*a
XW_=5.6;FK=2.75                                                            # half width of the support; half width of the opening for the column tube
def col_support():
    """one pressed sheet: upright flange on the crossbar's tab, two legs beside the column tube with folded edges, bridge in front, front plate square to the column for its lower bolts. y 79.5..82, z -13..-7 stays free for the dash wiring"""
    CS_=m3.CrossSection;circ=lambda x,u,r,n=32:CS_.circle(r,n).translate((x,u));hl=lambda *q:CS_.batch_hull(list(q));xm=HUB[0];t=.28;UT=4.62;ZK=-14.75
    box=lambda x0,x1,u0,u1:CS_([[(x0,u0),(x1,u0),(x1,u1),(x0,u1)]])
    o=CS_()
    for s_ in(-1,1):o=o+hl(circ(xm+s_*4.2,0,1.12),circ(xm+s_*(XW_-.9),2.3,.9),circ(xm+s_*3.7,3.3,.9))
    o=o+hl(circ(xm-XW_+.9,2.9,.9),circ(xm+XW_-.9,2.9,.9),box(xm-XW_,xm+XW_,UT-.4,UT-.1))
    o=o-hl(circ(xm,.6,2.95,48),circ(xm,-4,2.95,48))
    def ex(cs_,a0,a1):                                                          # cross section (x,u) -> solid between a0 and a1 along the column
        g=cs_.extrude(a1-a0);R=np.c_[A((1,0,0)),CU,CA]
        if np.linalg.det(R)<0:R=np.c_[A((1,0,0)),CU,-CA];return g.transform(np.c_[R,C0+CA*(a1-.012)])
        return g.transform(np.c_[R,C0+CA*(a0-.012)])
    rim=(o-o.offset(-.26,m3.JoinType.Round,2,16))
    side_=rim^(box(10,xm-4.45,.75,3.7)+box(xm+4.45,60,.75,3.7));arch=rim^(circ(xm,.6,3.32,48)-box(10,60,-9,.2))
    g=[ex(o-circ(CB[0],0,.37,18)-circ(CB[1],0,.37,18),-t,0),ex(side_,-1.15,-.1),ex(arch,-.85,-.1)]
    # strip from the front plate over the bridge and the legs up to the flange, bent twice
    f0=cp(0,UT-.7,-t/2-.012)[1:];f1=cp(0,UT,-t/2-.012)[1:];k_=A((YT-t/2,ZK));top_=A((YT-t/2,-7.75));ln=[f0,f1,k_,top_]
    L_=off(ln,t/2);R_=off(ln,-t/2);pts=[(*L_[0],0),(*L_[1],.62),(*L_[2],.34),(*L_[3],0),(*R_[3],0),(*R_[2],.62),(*R_[1],.34),(*R_[0],0)]
    st_=side([tuple(q) for q in PC.P.fil(pts,.3,6)],xm-XW_,xm+XW_,.05)
    dn=k_-f1;L=np.linalg.norm(dn);dn/=L;nn=A((-dn[1],dn[0]));sh=lambda s_,h=0:f1+dn*s_+nn*h
    vert=lambda x,s_,r_,h0=-1,h1=1:rod((x,*sh(s_,h0)),(x,*sh(s_,h1)),r_,20)
    fc=cut(face([(z,x) for z,x in((-6,20),(-6,50),(-9.2,50),(-9.2,20))],YT-2,YT+1),[face(rr(-18,top_[1],xm-XW_,xm+XW_,.9,6),YT-3,YT+2)])
    ZA=-12.62;FY=77.7                                                          # top of the arch in the flange, front end of the opening between the legs
    slot=lambda d:union([hull(*[Z(-20,-13.55,xm+a,b,1.3-d,24) for a in(-FK+1.3,FK-1.3) for b in(FY+1.3,86)]),hull(*[CY(83.1-d,85,xm+a,ZA-1.3,1.3-d,24) for a in(-FK+1.3,FK-1.3)],*[CY(83.1-d,85,xm+a,-20,1.3-d,24) for a in(-FK+1.3,FK-1.3)])])
    bead=hull(*[ball((xm+a,*sh(2.05,.06)),.30,14) for a in(-3.6,3.6)])           # stiffening bead across the bridge
    g+=[cut(union([st_,bead]),[slot(0),fc])]
    # edges folded up: outside along the whole leg and up the flange, inside along the opening
    w_=[(*sh(.45),.05),(*sh(L-.05),.05),(YT-t/2,ZK),(YT-t/2,-11.35,.05),(YT-1.0,-12.1,.5),(82.45,-13.2,.8),(*sh(8.0,1.05),.6),(*sh(1.9,1.05),.7),(*sh(.75,.45),.3)]
    pw=[tuple(q) for q in PC.P.fil(w_,.05,5)]
    for s_ in(-1,1):
        x0=xm+s_*XW_-(.24 if s_>0 else 0);g.append(side(pw,x0,x0+.24,.04))
    q_=side([(*sh(1.0),),(*sh(L-.02),),(YT-t/2,-12.2),(YT-.75,-12.4),(YT-1.15,-13.75),tuple(sh(8.3,.62)),tuple(sh(1.0,.62))],xm-FK-.24,xm+FK+.24)
    lip=cut(q_,[union([hull(*[Z(-20,-10,xm+a,b,1.3,24) for a in(-FK+1.3,FK-1.3) for b in(FY+1.3,86)])])])^hull(*[Z(-20,-10,xm+a,b,1.54,24) for a in(-FK+1.3,FK-1.3) for b in(FY+1.3,86)]);g.append(lip)
    g=[cut(union(g),[CY(YT-1,YT+1,x,z,.44,20) for x,_,z in XB])]
    o=[paint(g[0],'metalblk')]
    for x in CB:o.append(paint(cut(union([rod(cp(x,0,-t),cp(x,0,-t-.7),.86,6)])^rev([(0,.0),(.76,0),(.87,.1),(.87,.6),(.74,.7),(0,.7)],cp(x,0,-t),-CA,30),[rod(cp(x,0,1),cp(x,0,-3),.365,18)]),'zinc'))
    for x,_,z in XB:o.append(hbolt((x,YT-t,z),(0,-1,0),1.3,.68,.4,1.75,'zinc',.92))
    return union(o)
# ============================================================ rubber boot of the steering shaft
def steering_boot():
    """flange on the wall, wide smooth funnel with an open rim, inside it a bellows down to a sleeve that runs on the shaft (photo: black funnel, open rim, shaft in the middle)"""
    n=56;a=np.arange(n)*2*math.pi/n;y1=62.6;w0=A((OPX,YW,OPZ))
    def ring(y,r,sk=1.0):                                                    # circle square to the way from the opening to the shaft; sk 0 = flat on the wall
        k=np.clip((y-YW)/(y1-YW),0,1);q=k*k*(3-2*k)*.35+k*.65;s_=shaft(y);m_=A((OPX*(1-q)+s_[0]*q,y,(OPZ)*(1-q)+s_[2]*q));d=A((0,0,1))*(1-0)-SHD*(SHD[2]*sk*q)/1.0;d=d/np.linalg.norm(d);u=A((0,d[1],d[2]))
        return [m_+r*(math.cos(t)*A((1.,0,0))+math.sin(t)*u) for t in a]
    out=[(54.42,3.16),(54.8,3.07),(56.0,2.98),(58.0,2.87),(60.0,2.78),(61.3,2.74),(61.5,2.78),(61.62,2.90),(61.8,2.96),(62.0,2.96),(62.15,2.90),(62.2,2.80)]
    inn=[(53.9,2.60),(54.8,2.86),(56.0,2.77),(58.0,2.66),(60.0,2.57),(62.3,2.52)]
    O_=loft([ring(YW+.02,3.2,0),ring(54.3,3.16,0)]+[ring(y,r) for y,r in out]);I_=loft([ring(YW-.3,2.45,0)]+[ring(y,r) for y,r in inn[1:]])
    fl=rev([(2.44,0),(3.42,0),(3.5,.08),(3.5,.22),(3.42,.32),(3.15,.36),(2.44,.36)],(OPX,YW,OPZ),(0,1,0),56)
    g=cut(union([O_,fl]),[I_])
    # inner sleeve: bellows from the funnel wall in to the shaft
    s_=lambda y,r:[shaft(y)+(r+SHR-.92)*(math.cos(t)*A((1.,0,0))+math.sin(t)*A((0,-SHD[2],SHD[1]))) for t in a]
    w=cut(loft([ring(58.55,2.68),ring(58.8,2.66)]+[s_(y,r) for y,r in((59.1,2.32),(59.5,2.12),(59.95,2.10),(60.1,1.80),(60.5,1.62),(60.9,1.58),(61.05,1.30),(61.6,1.20),(61.72,1.28),(61.95,1.28),(62.05,1.2))]),
        [loft([ring(58.0,2.55),ring(58.42,2.52)]+[s_(y,r) for y,r in((58.8,2.14),(59.25,1.92),(59.7,1.90),(59.85,1.60),(60.25,1.42),(60.65,1.38),(60.8,1.15))]),rod(shaft(58),shaft(64),SHR+.002,48)])
    g=union([g,w]);g=cut(g,[rod(shaft(52),shaft(64),SHR+.002,48)])
    lip=rev([(2.18,-.55),(2.40,-.55),(2.46,-.45),(2.46,.1),(2.18,.1)],(OPX,YW,OPZ),(0,1,0),56)      # lip in the opening
    g=union([g,lip]);return paint(max(g.decompose(),key=lambda q:q.volume()),'rubber')
# ============================================================ accelerator
YA=-3.55;AP=A(PL['accelerator']['spindle'],float);LX=AXC;AWX=PL['accelerator']['pad_x'];APM=A((71.25+YA,-35.75));at_=A((.42,-.9075));an_=A((.9075,.42));AR=34.
def acurved(g,L=.8):return curved(g,AR,APM,at_,an_,AWX,L)
ACV=lambda v:(lambda t:0 if t<=0 else .60*t*t/(t+2.2))(1.6-v)                    # middle line of the pad: straight below, bent outboard in its upper part
AHW=lambda v:float(np.interp(v,[-8.2,-3,1.2,7.6],[1.95,2.2,2.32,2.08]))
ASL=[(6.8,.55,2.1),(4.85,.6,2.1),(4.85,-1.3,.55),(3.1,.68,2.05),(3.1,-1.35,.85),(1.3,.8,1.85),(1.3,-1.3,1.15)]+[q for v in(-.6,-2.55,-4.5,-6.6) for q in((v,.98,1.5),(v,-1.0,1.4))]
ASCS=[(5.82,.95),(-5.55,1.0)]                                                   # both screws seen in the photos
EX0,EX1=29.5,31.74;STB=(28.88,-17.2);YTAB=60.9                                    # ears of the bracket (outer faces), stop bolt (x,z), front face of its tab
def accel():
    p=lambda v,off,h:A(tuple(acurved(M.cube((.02,.02,.02),True).translate((*PC.at(ACV,v,off)[:2],h)),L=9).bounding_box()[i] for i in range(3)))+.01
    lv=[(LX,59.07,AZC-1.0),(LX,59.07,-14.2),(LX,59.25,-16.6),(LX,59.45,-20),(LX+.05,60.35,-23.6),(28.2,61.35,-26.6),(28.9,62.35,-29.2),tuple(p(-3.2,0,-1.9)),tuple(p(-1.6,0,-1.28)),tuple(p(.2,0,-1.14)),tuple(p(2.6,0,-1.14))]
    g=[pipe(lv,lambda t:.42,14,5)]
    eye=cut(union([hull(CY(58.9,59.24,LX,AZC,.72,24),CY(58.85,59.29,LX,AZC-1.9,.34,16))]),[CY(56,65,LX,AZC,.17,16),CY(59.14,65,LX,AZC,.4,20)])
    g.append(eye)
    g.append(union([X(LX,EX1+.55,*AP,.4,20),X(LX-.55,LX,*AP,.36,20),X(LX,LX+1.5,59.31,-17.2,.27,16),X(LX-.5,LX,59.31,-17.2,.24,16)])-union([rev([(.3,EX1+.12),(.6,EX1+.12),(.6,EX1+.24),(.3,EX1+.24)],(0,*AP),(1,0,0),20)]))
    # pressed plate behind the cover, end of the lever welded to it; the cover hooks round its upper end and is screwed on near the lower end
    z=-PC.RUB-PC.TA;XY=[PC.at(ACV,*q)[:2] for q in ASCS];bp=PC.P.slab(PC.outline(ACV,lambda v:AHW(v)-.30,-7.5,7.0,.6),.24,b=.05).translate((0,0,z-.24))
    bp=cut(bp,[M.cylinder(3,.21,.21,16).translate((*q,z-2)) for q in XY])
    g+=[acurved(bp)]+[acurved(cut(M.cylinder(.34,.42,.42,6).translate((*q,z-.56)),[M.cylinder(3,.2,.2,16).translate((*q,z-2))])) for q in XY]
    for s_ in(-1,1):
        q=[p(v,s_*.44,z-.24-.01) for v in np.linspace(-1.2,2.6,8)];g.append(pipe(q,lambda t:.15*(1 if .06<t<.94 else .6),8,3,raw=True))
    o=[paint(union(g),'metalblk')]
    al,ru=PC.cover(lambda g:acurved(g,9),ACV,AHW,-8.2,7.6,ASL,r=.7,holes=[(*q,.27) for q in ASCS])
    tb=[]
    for v,s_ in((-5.55,1),(-5.55,-1)):                                             # folded tabs of the cover, round the edge of the plate
        x1,y1,a_=PC.at(ACV,v,s_*(AHW(v)-.085));x2,y2,_=PC.at(ACV,v,s_*(AHW(v)-.42))
        r_=lambda w,h,l,x,y,zc:M.cube((w,l,h),True).rotate((0,0,-math.degrees(a_))).translate((x,y,zc))
        tb+=[r_(.15,.75,1.5,x1,y1,z-.02),r_(.82,.15,1.5,x2,y2,z-.24-.085)]
    o+=[paint(union([al]+[acurved(q,.7) for q in tb]),'pdpad'),paint(ru,'tapeblk')]
    o+=[acurved(PC.screw(*q,1.05),9) for q in XY]
    return union(o)
def accel_bracket():
    """base plate beside the raised field and the steering boot, two ears for the spindle, tab for the stop bolt at the top (photo: yellow bolt with its nut, head towards the driver)"""
    W=.24;pl=PC.P.fil([(-14.62,28.75,.5),(-14.62,30.45,.5),(-16.9,31.0,.8),(-17.4,32.05,.35),(-21.3,32.05,.6),(-22.3,31.0,.6),(-23.12,30.6,.5),(-23.12,29.2,.6),(-20,28.75,1.5)],.4,6)
    g=[bslab([tuple(q) for q in pl],W,(0,YW,0),(0,1,0),(0,0,1),.05)]
    ear=lambda q:[tuple(v) for v in PC.P.fil(q,.3,5)]
    inn=ear([(54.1,-17.35,0),(58.3,-18.05,1),(60.2,-18.3,.5),(YTAB,-17.9,.3),(YTAB,-16.55,.05),(YTAB+W,-16.55,.05),(YTAB+W,-18.6,.9),(60.75,-20.4,.8),(59.9,-21.0,.7),(58.0,-21.05,1),(54.1,-21.5,0)])
    outr=ear([(54.1,-17.35,0),(58.3,-18.05,1),(59.9,-18.45,.7),(60.5,-19.6,.8),(60.3,-20.7,.8),(58.0,-21.05,1),(54.1,-21.5,0)])
    g+=[side(inn,EX0,EX0+W,.04),side(outr,EX1-W,EX1,.04),side([(54.1,-17.35),(58.0,-18.0),(58.0,-18.24),(54.1,-17.59)],EX0+.05,EX1-.05)]
    g.append(bslab([tuple(v) for v in PC.P.fil([(-16.55,STB[0]-.62,.45),(-16.55,EX0+W,.03),(-17.95,EX0+W,.03),(-17.95,STB[0]-.62,.45)],.1,6)],W,(0,YTAB,0),(0,1,0),(0,0,1),.045))
    f_=lambda a,b,r_=.1:hull(ball(a,r_,8),ball(b,r_,8))
    for x in(EX0,EX0+W,EX1-W,EX1):g.append(f_((x,YW+W,-17.7),(x,YW+W,-21.1)))
    cu=[X(EX0-.5,EX1+.5,*AP,.42,24),X(EX1-W-.2,EX1+.2,59.05,-19.35,.14,10),CY(YTAB-1,YTAB+1,STB[0],STB[1],.312,20),hull(*[X(EX1-1,EX1+1,y,-19.9,.55,18) for y in(56,57.2)])]+[CY(50,56,x,z,.33,18) for x,z in ACCB]
    cu+=[X(EX0-.5,EX1-1,56.3,-19.4,.6,20),CY(50,YW+.31,BX,BZ,11.85,120)]      # last: the plate ends where the booster's raised field begins
    return paint(cut(union(g),cu),'metalblk')
# ============================================================ foot rest
FR=PL['footrest'];FX=FR['mid'][0];FM=A(FR['mid'][1:]);FT=A(FR['down'][1:])/np.linalg.norm(FR['down'][1:]);FN=A((-FT[1],FT[0]));FRR=120.
def fcurved(g,L=.9):return curved(g,FRR,FM,FT,FN,FX,L)
FCV=lambda v:float(PCH(v));VS=[-9.6,-7.7,-5.8,-3.6,-.78,1.43,3.65,5.9,9.6];from scipy.interpolate import PchipInterpolator as _P
PCH=_P(VS,[2.15,1.85,1.3,.72,.3,-.06,-.42,-.86,-1.45]);PHW=_P(VS,[2.65,2.95,3.0,2.8,2.42,2.12,2.08,2.05,2.12]);FHW=lambda v:float(PHW(v));FL=9.4      # middle line and half width measured on the scan
FSL=[(8.75,0,3.55),(5.9,0,3.55),(3.65,.03,3.6),(1.43,-.45,2.5),(1.43,1.5,.62),(-.78,-.78,2.5),(-.78,1.6,.98),(-3.6,-1.1,2.5),(-3.6,1.5,1.7),(-5.8,-1.45,2.4),(-5.8,1.5,2.15),(-7.7,-1.42,2.3),(-7.7,1.42,2.15)]
FSC=[(7.3,0),(-2.2,.12),(-8.8,0)]                                               # screws: all three are seen in the scan
fpos=lambda q:PC.pos(FCV,*q,True)
FZ=-PC.RUB-PC.TA
def footrest():
    al,ru=PC.cover(lambda g:fcurved(g,9),FCV,FHW,-FL,FL,FSL,r=.75,sh=.56,holes=[(*q,.27) for q in FSC],fine=.8,level=True)
    return union([paint(al,'pdpad'),paint(ru,'tapeblk')])
def footrest_screws():
    return union([fcurved(PC.screw(*fpos(q),1.15),9) for q in FSC])
def carpet_pt(s):return toe_pt(s,CT)                                         # surface of the carpet on the toe board, s along the slope from the bend of the sheet
FLX=(58.2,60.03);FLS=(7.4,15.2)                                                 # legs of the support: x of both, where they stand on the toe board
FRB=[(A((x,*carpet_pt(s_))),A((0,*TN))) for x in(FLX[0]-1.05,FLX[1]+1.05) for s_ in(8.9,13.9)]
def foot_pads(gap,h=1.2):
    """room for the feet in the carpet: only what dips into the cloth"""
    o=[]
    for x,s_ in((FLX[0],-1),(FLX[1],1)):
        o.append(c.place(bslab([(u,v) for u,v in rrect(FLS[1]-FLS[0]+2*gap,2.0+2*gap,.5+gap,5)],h,(0,0,0),(0,0,1),(1,0,0),0),A((x+s_*.9,*(carpet_pt((FLS[0]+FLS[1])/2)+TN*-FDIP))),(0,*TN),(0,*TD)))
    return o
FDIP=.003                                                                    # the feet stand on the cloth: what rises beside them is cut away
def footrest_support():
    """pressed support (not visible in the scan: estimate): plate behind the cover, two legs with feet on the toe board; its bolts go through carpet and sheet into the weld nuts"""
    t=.22;pl=PC.P.slab(PC.outline(FCV,lambda v:FHW(v)-.28,-FL+.28,FL-.3,.6,level=True),t,b=.04).translate((0,0,FZ-t))
    pl=cut(pl,[M.cylinder(3,.205,.205,16).translate((*fpos(q),FZ-2)) for q in FSC])
    g=[fcurved(pl)]+[fcurved(cut(M.cylinder(.35,.42,.42,6),[M.cylinder(3,.2,.2,16).translate((0,0,-1))]).translate((*fpos(q),FZ-t-.33)),9) for q in FSC]
    back=lambda v,h:FM+FT*v+FN*(FZ-t+h);a_,b_=carpet_pt(FLS[0]),carpet_pt(FLS[1]);w=.2
    prof=[back(-4.6,.06),back(6.4,.06),b_+TN*.03,a_+TN*.03]
    mid=sum(prof)/4;ho=[mid+(q-mid)*.52 for q in prof]
    for x,s_ in((FLX[0],-1),(FLX[1],1)):
        g.append(cut(side([tuple(q) for q in prof],x-w/2,x+w/2,.04),[side([tuple(q) for q in PC.P.fil([(*q,.9) for q in ho],.9,5)],x-1,x+1)]))
        g.append(c.place(bslab([(u,v) for u,v in rrect(FLS[1]-FLS[0],2.0,.5,5)],w,(0,0,0),(0,0,1),(1,0,0),.04),A((x+s_*.9,*(carpet_pt((FLS[0]+FLS[1])/2)+TN*.0))),(0,*TN),(0,*TD)))
        r_=lambda u:hull(*[rod((x+s_*.1,*(q+TN*.12)),(x+s_*.1,*(q+TN*.13)),.12,8) for q in u])
        g.append(hull(ball((x+s_*.1,*(a_+TN*.14+TD*.5)),.14,8),ball((x+s_*.1,*(b_+TN*.14-TD*.5)),.14,8)))
        g.append(hull(ball((x-s_*.1,*back(-4.2,0)),.12,8),ball((x-s_*.1,*back(6.0,0)),.12,8)))
    o=[paint(cut(union(g),[rod(p-n,p+n,.34,14) for p,n in FRB]),'metalblk')]
    for p,n in FRB:o.append(hbolt(p+n*.15,n,1.0,.55,.3,3.25,'zinc',.68))
    return union(o)
def accel_hw():
    g=[hexn((x,YW+.24,z),(0,1,0),1.0,.55,'zinc',.302,.72) for x,z in ACCB]
    # full throttle stop behind the lever's peg: bolt with locknut, head towards the driver
    q=lambda y:(STB[0],y,STB[1]);g+=[thread(q(60.44),q(62.0),.3,.12,'zinc',14),hexn(q(YTAB+.24),(0,1,0),1.0,.45,'zinc',0),hexn(q(61.95),(0,1,0),1.0,.42,'zinc')]
    # push-on clip on the spindle
    g.append(paint(cut(rev([(.3,0),(.75,0),(.82,.06),(.75,.1),(.3,.1)],(EX1+.13,*AP),(1,0,0),26),[X(EX1-.5,EX1+1,AP[0]+.5*math.cos(a),AP[1]+.5*math.sin(a),.09,8) for a in np.arange(6)*math.pi/3]),'steel'))
    # torsion spring on the spindle: short leg in the outer ear, long leg in front of the lever
    w=.1;x0=EX0+.24+.17;cl=coil((x0,*AP),(1,0,0),.62,w,7,.198,16,a0=math.radians(195),up=(0,1,0))
    e=cl[-1];g.append(paint(pipe([A((27.2,60.17,-22.75)),A((27.38,59.65,-22.6)),A((28.1,59.5,-22.4)),A((29.1,59.45,-21.95)),A((x0-.1,59.2,-21.6)),A((x0,58.9,-20.9))]+cl+[e+A((.09,.02,.12)),A((EX1-.33,59.05,-19.37)),A((EX1+.13,59.05,-19.35))],w,7,1),'steel'))
    return union(g)
def accel_cable():
    p=lambda y:(AXC,y,AZC);TH=.15;Y0=YW-TH
    g=[paint(rev([(0,-.12),(.90,-.12),(.94,-.06),(.94,TH),(1.38,TH),(1.42,TH+.07),(1.42,.5),(1.3,.62),(.95,.66),(.95,1.25),(.85,1.4),(.55,1.45),(.5,2.2),(.4,2.35),(.16,2.35),(.16,1.9),(0,1.9)],p(Y0),(0,1,0),36),'plastic'),
       paint(CY(Y0+1.8,59.45,AXC,AZC,.09,8),'steel')]
    for y in(57.2,58.2):g.append(paint(rev([(0,0),(.2,0),(.34,.12),(.34,.42),(.2,.55),(0,.55)],p(y),(0,1,0),20),'rubber'))
    g.append(paint(rev([(0,0),(.36,0),(.38,.05),(.38,.42),(.28,.55),(0,.58)],p(59.15),(0,1,0),20),'steel'));return union(g)
# ============================================================ harness
def tape(ps,r,seg=10,step=1.05,mt='tapeblk',a=None,b=None):
    """taped loom along ps. a, b = (radius, length): thinner first and last piece, where it runs through a grommet"""
    p=np.array([tuple(q) for q in spline([V([float(x) for x in q]) for q in ps],step)]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=[0]
    def rr_(t):
        i=min(k[0],len(L)-1);k[0]+=1;q=r
        for e,l in((a,L[i]),(b,L[-1]-L[i])):
            if e:h=min(1,max(0,(l-e[1])/1.3));q=min(q,e[0]+(r-e[0])*h*h*(3-2*h))
        return q*(1.05 if k[0]%2 else 1.0)
    return paint(pipe(p,rr_,seg,raw=True),mt)
def cj(i,default,dd):
    for k,j in CJ.items():
        if i in k:return A(j['at'],float),A(j['dir'],float),True
    return A(default,float),A(dd,float),False
def clip(p,d,r,wall,w=1.0):
    """strap round the trunk on a foot with a barbed pin that is pushed into the hole behind it. wall: 'y' firewall or 'x' kick panel"""
    p=A(p,float);d=A(d,float)/np.linalg.norm(d);n=A((0,-1,0)) if wall=='y' else A((1,0,0));s=np.cross(d,n);h=(p[1]-YW) if wall=='y' else XK-p[0];f=p+n*h
    ring=rod(p-d*w/2,p+d*w/2,r+.13,28);foot=c.place(bslab(rrect(w*1.25,1.9,.35,4),.13,(0,0,0),(0,0,1),(1,0,0),.03),f-n*.13,n,d)
    neck=c.place(M.cube((w*.96,1.0,h-r*.7),True),f-n*(h+r*.7)/2,n,d);lock=c.place(bslab(rrect(w*.9,.75,.12,3),.42,(0,0,0),(0,0,1),(1,0,0),.05),p-n*(r*.0)+s*(r+.02),s,d)
    pin=rev([(0,-.05),(.22,-.05),(.22,.12),(.29,.2),(.22,.3),(.22,.42),(.29,.5),(.22,.6),(.22,.72),(.27,.8),(.12,1.15),(0,1.15)],f,n,16)
    return [paint(cut(union([ring,foot,neck,lock]),[rod(p-d*w,p+d*w,r*.985,28)])+pin,'plastic')]
def grommet(p,d,hole,r,deep=2.0,lip=.42):
    """rubber grommet: plug through the sheet, lip on the cabin side, neck round the loom. d = into the cabin"""
    R=hole/2-.01;return paint(rev([(r-.03,-deep),(R-.05,-deep),(R,-deep+.08),(R,0),(R+lip-.04,0),(R+lip,.07),(R+lip-.08,.2),(R+.02,.3),(r+.16,.62),(r+.08,.95),(r-.03,.98)],p,d,36),'rubber')
CLIPB=[(71.35,-7.1),(66.35,-7.45)]                                    # clips of the cable on the clutch bracket (y,z)
LR=.36                                                                # taped cable of two wires
def harness():
    """cable of the clutch switch: through the wall, behind and over the clutch bracket, down its inboard side to the holder of the plug's cable"""
    g=[grommet((HARN_L[0],YW,HARN_L[1]),(0,1,0),1.7,LR-.01),paint(rod((HARN_L[0],YW-2,HARN_L[1]),(HARN_L[0],YW-1.7,HARN_L[1]),LR+.06,24),'rubber')]      # closed on the engine side: the way on in the bay is not modeled
    p,d,ok=cj('harness.clutch_switch',(50.64,74.219,-8.999),(-.6,-.706,-.376))
    # splice of the clutch switch connector: the cable ends in a moulded ball that turns in this holder when the plug is pulled, so nothing opens at any angle.
    q_=lambda h:tuple(p-d*h);hold=rev([(0,-1.8),(.42,-1.8),(.46,-1.74),(.46,-.85),(.60,-.60),(.68,-.30),(.68,.08),(.64,.13),(0,.13)],p,-d,32)
    g.append(paint(cut(hold,[ball(p,.512,36),rod(q_(.0),q_(.3),.505,32)]),'rubber'))
    S2=A((53.45,CLIPB[1][0],-7.0));C_=p+d*3.1;u1=(S2-C_)/np.linalg.norm(S2-C_);t_=math.acos(u1@(-d))/2;R_=1.95;m_=u1-d;m_/=np.linalg.norm(m_);O_=C_+m_*R_/math.sin(t_);e1=C_+u1*R_/math.tan(t_)-O_;e2=C_-d*R_/math.tan(t_)-O_
    arc_=[tuple(O_+(e1*math.sin((1-k)*(math.pi-2*t_))+e2*math.sin(k*(math.pi-2*t_)))/math.sin(math.pi-2*t_)) for k in np.linspace(0,1,8)]      # drip loop: even bend back up to the holder
    B1=[(HARN_L[0],YW-1.85,HARN_L[1]),(HARN_L[0],YW-.8,HARN_L[1]),(HARN_L[0],YW+.75,HARN_L[1]),(65.5,YW+1.5,-7.45),(64.9,YW+2.0,-6.95),(63.6,YW+2.1,-6.3),(61.8,YW+1.95,-5.9),(59.6,YW+1.95,-5.65),(57.4,YW+2.15,-5.55),(55.4,57.1,-5.5),(54.0,58.7,-5.5),(53.45,61.2,-5.85),(53.4,63.9,-6.4),tuple(S2),*arc_,tuple(p+d*1.2),tuple(p+d*.56)]
    XW=PL['clutch']['x']-2.78                                                     # inboard wall of the clutch bracket
    def strap(q,t,f0,r_,w=.55):                                                     # ring round the cable at q, arm to a foot on the inboard wall of the clutch bracket
        q=A(q,float);t=A(t,float)/np.linalg.norm(t);ring=rod(q-t*.35,q+t*.35,r_+.13,22);f=A((XW,*f0))
        foot=c.place(bslab(rrect(1.1,1.2,.2,4),.16,(0,0,0),(0,0,1),(1,0,0),.03),f,(-1,0,0),(0,0,1));n=q-f+A((.1,0,0));n/=np.linalg.norm(n)
        arm=hull(c.place(M.cube((w,.75,.1),True),f+A((-.1,0,-.1)),(-1,0,0),(0,0,1)),rod(q-n*(r_*.8)-t*.3,q-n*(r_*.8)+t*.3,.12,10))
        return [paint(cut(union([ring,foot,arm]),[rod(q-t,q+t,r_-.02,22)]),'plastic'),paint(rev([(0,.15),(.36,.15),(.36,.22),(.26,.31),(0,.33)],f+A((0,0,.22)),(-1,0,0),18),'plastic')]
    g+=strap(p+d*1.05,d,CLIPB[0],.46);g+=strap(S2,(-.38,.84,-.38),CLIPB[1],.38)
    g.append(tape(B1,LR,10,.65));return union(g),(p,d,ok)
# ============================================================ build
if __name__=='__main__':
    only=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else None
    BUILD=[('pedal_carpet',lambda:mk('pedal_carpet',carpet(),'pdcarpet',late=1,L=8,ang=50)),
      ('pedal_brake',lambda:mk('pedal_brake',brake(),'metalblk',(BX,*PV),L=3)),('pedal_brake_pad',lambda:round_normals(mk('pedal_brake_pad',brake_pad(),'pdpad',(BX,*PV)))),
      ('pedal_brake_bracket',lambda:mk('pedal_brake_bracket',brake_bracket(),'metalblk',L=3)),('pedal_brake_hardware',lambda:mk('pedal_brake_hardware',brake_hw(),'zinc',(BX,*PV))),
      ('pedal_brake_switch',lambda:mk('pedal_brake_switch',brake_switch(),'plastic',swp(0))),('pedal_column_support',lambda:mk('pedal_column_support',col_support(),'metalblk',(HUB[0],YT,XB[0][2]),L=3)),('pedal_steering_boot',lambda:mk('pedal_steering_boot',steering_boot(),'rubber',(OPX,YW,OPZ),ang=42)),
      ('pedal_accelerator',lambda:round_normals(mk('pedal_accelerator',accel(),'metalblk',(LX,*AP)),APM,an_,AR)),('pedal_accelerator_bracket',lambda:mk('pedal_accelerator_bracket',accel_bracket(),'metalblk',L=3)),
      ('pedal_accelerator_hardware',lambda:mk('pedal_accelerator_hardware',accel_hw(),'steel',(LX,*AP))),('pedal_footrest',lambda:round_normals(mk('pedal_footrest',footrest(),'pdpad',(FX,*FM)),FM,FN,FRR)),('pedal_footrest_screws',lambda:mk('pedal_footrest_screws',footrest_screws(),'steel',(FX,*(FM+FT*FSC[0][0])))),('pedal_footrest_support',lambda:mk('pedal_footrest_support',footrest_support(),'metalblk',L=3)),
      ('pedal_accelerator_cable',lambda:mk('pedal_accelerator_cable',accel_cable(),'plastic',(AXC,YW,AZC)))]
    for n,f in BUILD:
        if only and n not in only:continue
        o=f();print(n,len(o.data.polygons),'tris',[round(min(v.co[i] for v in o.data.vertices)+o.location[i],2) for i in range(3)],[round(max(v.co[i] for v in o.data.vertices)+o.location[i],2) for i in range(3)])
    h,s1=harness();o=mk('pedal_harness',h,'tapeblk',ang=60);print('pedal_harness',len(o.data.polygons),'tris','clutch point from file:',s1[2])
    bb='pedal_brake_bracket';hw='pedal_brake_hardware';JT.update({k:v for k,v in WJ.items() if k.startswith('footwell.')})
    for i,(x,z) in enumerate(STUDS):J(f'booster_nut.{i+1}',bb,'brake_booster_nuts','face',(x,YP,z),(0,1,0),1.2,'manual exploded view; nut and stud = bay parts')
    J('brake_pivot',hw,'pedal_brake','bore',(BX+2.0,*PV),(1,0,0),2.0,'manual exploded view');J('brake_pivot_bolt',bb,hw,'bore',(BX+BW,*PV),(1,0,0),1.0,'manual exploded view')
    J('brake_clevis_pin','pedal_brake',hw,'bore',(BX,*PIN),(-1,0,0),.8,'manual exploded view');J('brake_pad','pedal_brake','pedal_brake_pad','face',(PX,*(PM-PNL*.52)),(0,*PNL),[4.6,6.8],'scan of the car, height manual',open=False)
    for i,(u,v) in enumerate(PSC):q=PM-PNL*(PR-(PR-1.0)*math.cos(v/PR))+PTL*(PR-1.0)*math.sin(v/PR);J(f'brake_pad_nut.{i+1}','pedal_brake_pad',hw,'thread',(PX+u,*q),(0,*(PNL*math.cos(v/PR)+PTL*math.sin(v/PR))),.5,'estimate: no fastener shows on the front in the scan')
    J('brake_stopper','pedal_brake',hw,'bore',swp(-.13),BD,.4,'manual exploded view');J('brake_switch',bb,'pedal_brake_switch','thread',swp(1.15+.12),BD,1.2,'manual exploded view');J('brake_switch_tip',hw,'pedal_brake_switch','rest',swp(.47),BD,.6,'manual side view')
    J('brake_spring.pedal','pedal_brake',hw,'bore',(BX,SPA[1],SPA[2]),(-1,0,0),.4,'manual side view');J('brake_spring.bracket',bb,hw,'bore',(SPX,SPE[1]-.35,SPE[2]+.12),(0,0,1),.4)
    for n,(x,y,z) in zip(('r','l'),XB):JT[f'pedal.column_support_{n}']=dict(a='dash_crossbar',b='pedal_column_support',type='thread',on='',at=[x,y,z],dir=[0.,-1.,0.],size=.8,src='estimate, center-trim/final-place',by='itself')
    for n,x in(('left',CB[1]),('right',CB[0])):J(f'column_support.column_{n}','pedal_column_support','cluster_column','thread',cp(x,0),CA,.7,'gauge cluster job, place.json version 2')
    J('steering_boot.shaft','steering_intermediate_shaft','pedal_steering_boot','bore',shaft(61.4),SHD,PL['steering']['shaft_dia'],'photo of the car, sizes estimate')
    for i,(x,z) in enumerate(ACCB):J(f'accelerator_nut_seat.{i+1}','pedal_accelerator_bracket','pedal_accelerator_hardware','face',(x,YW+.24,z),(0,1,0),1.2,'photo (lower nut); upper one estimate',open=False)
    J('accelerator_pivot','pedal_accelerator_bracket','pedal_accelerator','bore',(EX1-.12,*AP),(1,0,0),.8,'manual drawing, place estimate');J('accelerator_clip','pedal_accelerator','pedal_accelerator_hardware','bore',(EX1+.18,*AP),(1,0,0),.6,'manual drawing, place estimate')
    J('accelerator_stop','pedal_accelerator_bracket','pedal_accelerator_hardware','thread',(STB[0],YTAB+.12,STB[1]),(0,1,0),.6,'photo, place estimate')
    J('accelerator_spring','pedal_accelerator_bracket','pedal_accelerator_hardware','bore',(EX1-.12,59.05,-19.35),(1,0,0),.25,'manual drawing, place estimate');J('accelerator_spring_lever','pedal_accelerator','pedal_accelerator_hardware','rest',(27.75,59.7,-22.55),(0,-1,0),.4,'manual drawing, place estimate')
    J('accelerator_cable.lever','pedal_accelerator','pedal_accelerator_cable','bore',(LX,59.14,AZC),(0,1,0),.4,'manual drawing')
    for i,(p,n) in enumerate(FRB):J(f'footrest_foot.{i+1}','pedal_carpet','pedal_footrest_support','rest',p,n,1.6)
    for i,(v,f_) in enumerate(FSC):x,y=fpos((v,f_));q=(FX+x,*(FM+FT*y+FN*-.1));J(f'footrest_screw.{i+1}','pedal_footrest','pedal_footrest_screws','face',q,(0,*FN),.8,'scan of the car');J(f'footrest_thread.{i+1}','pedal_footrest_support','pedal_footrest_screws','thread',(FX+x,*(FM+FT*y+FN*(FZ-.35))),(0,*FN),.4)
    J('footrest',"pedal_footrest_support",'pedal_footrest','face',(FX+FCV(5),*(FM+FT*5+FN*FZ)),(0,*FN),3,'scan of the car',open=False)
    for i,(y,z) in enumerate(CLIPB):J(f'harness.clip.{i+7}','pedal_bracket','pedal_harness','rest',(PL['clutch']['x']-2.78,y,z),(-1,0,0),1.2)
    JT['pedal.brake_switch_plug']=dict(a='pedal_brake_switch',b='lamp_brake_switch_plug',type='plug',on='',at=[round(float(q),3) for q in swp(SWSEAT)],dir=[round(float(q),4) for q in BD],size=[1.5,1.7],src='seat of the plug in the switch; plug = lights wiring, manual F3-01',by='itself')
    if s1[2]:J('harness.clutch_switch','pedal_clutch_switch_plug','pedal_harness','plug',s1[0],s1[1],.7)
    json.dump(JT,open(WORK+'/pd_floor_joints.json','w'),indent=1)
    if not only:
        mine=[o for o in lib.col.objects if o.type=='MESH' and o.name.startswith('pedal_')];bpy.data.libraries.write(WORK+'/pd_floor.blend',set(mine),fake_user=True)
        print('SAVED',len(mine),'objects',sum(len(o.data.polygons) for o in mine),'triangles',len(JT),'joints')
