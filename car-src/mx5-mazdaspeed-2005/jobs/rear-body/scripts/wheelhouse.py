"""Rear wheelhouses with the shock towers: inner half and outer half (out to the fender's wheel opening), welded, one piece per side.
The room inside (tire, spring, arms) is written as one smooth distance field F, negative inside: arch + shelf over the rail + tower + pressings. Its skin, thickened outwards by the sheet, is the part; edges are exact cuts.
Worked out for the driver's side (positive x); the passenger's side is mirrored and has no recess for the fuel filler pipe."""
from start import *
import shell
from csg import f_chain,poly2
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.sparse import coo_matrix
from mathutils.bvhtree import BVHTree
R=ARCH_R;XW=HOUSE_X+T;TX,TY,TOP=TOWER['x'],TOWER['y'],TOWER['top'];POCKET=SIDE_POCKET['z']
STEP=.4;LO=np.array([43.6,202.6,-56.5]);HI=np.array([86.6,281.8,-8.6])
FLG=45.8                                                  # outer face of the trunk floor's upright flange
fl=trunk(250.0)                                           # trunk floor, top
# outer half: r(angle round the axle, x). The wheel opening's curve and how far outside it our wheel side lies: on the fender's flange (measured), behind it .3 clear of the bumper cover's flange
_a=shell.C['archrear'];_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_a,axis=0),axis=1))];_th=np.arctan2(_a[:,1]-RY,_a[:,2]-RZ);_o=np.argsort(_th)
OA,OX=_th[_o],_a[_o,0];OS=_s[_o]
OR=np.hypot(_a[:,1]-RY,_a[:,2]-RZ)[_o]+np.interp(OS,[0,4,8,15,27,35,46,54,58,73,81,89],[.34,.33,.32,.31,.31,.29,.29,.27,.26,.26,.27,.65])
OE=np.minimum(OX-np.interp(OS,[80.0,81.2,86.8,88.0],[.5,2.15,2.15,1.0]),np.interp(OA,np.radians([-102,-97]),[74.1,99]))     # edge; the notch lets the fender's corner flange and the bumper cover's end cross
OI=np.minimum(HOUSE_OUT,OX-np.interp(OS,[75,95],[3.8,5.4]))                           # end of the inner half; the outer half's edge lies LAPO inboard of it on the wheel side
LAPO=1.35;FOOT_Z=-50.5;CORNER_X=SIDE_POCKET['x'][1]+.1    # front foot on the sill's closed end; step beside the trunk floor's side pocket
OF=OX-np.interp(OS,[78,86],[2.0,2.7])                    # from here on parallel to the flange
def house_r(th,x):
    i=np.interp(th,OA,OI);e=np.interp(th,OA,OF);return R+(np.interp(th,OA,OR)-R)*sm((x-i)/(e-i))
def polar(th,x,r):return (x,RY+r*math.sin(th),RZ+r*math.cos(th))
A0,A1=(np.array(p,float) for p in TOWER['axis'])
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def smin(a,b,k):k=np.maximum(k,1e-3);h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def rmax(a,b,r):return np.minimum(np.maximum(a+r,b+r),0)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))-r     # intersection with a true radius
def ya(z,s):return RY+s*math.sqrt(R*R-(z-RZ)**2)
def dy(v):return v+DY
YW0,YW1=dy(272.85),dy(273.5);DENT=.75;YF=ya(POCKET,1)-DENT   # rear wall inboard of the arch: at the roof (flat to y 268 for the clip and the ground), at fl-1.5, and at the pocket, where it stands forward so that the foot has a flange in front of y 274.2
FOOT_END=SIDE_POCKET['y'][0]                              # end of the rear foot: the battery tray begins there
# side view (y,z) of the room inboard of the arch: circle below, in front parallel to the rail's step, behind down to the side pocket
PROFILE=np.array([(ya(z,-1),z) for z in np.linspace(RZ-22,fl-4.75,26)]+[(dy(222.7),fl+2.2),(dy(222.7),20),(YW0,20),(YW0,fl+1.6),(YW1,fl-1.5),(YF,POCKET),(YF,RZ-22)],float)
# plan (x,y) of the sheet's inboard side: on the rail's outer face, and above it on the trunk floor's flange
rail_line=[(b,y) for y,a,b,c,d in RRAIL if y<dy(300)];up_line=[(b,y) for y,a,b,c,d in RRAIL if y<dy(222)]+[(FLG,dy(223.6)),(FLG,dy(321.8))]
def plan(L):return [(200,L[0][1]-30),(L[0][0],L[0][1]-30)]+L+[(200,L[-1][1])]
RAIL_P,UP_P=np.array(plan(rail_line),float),np.array(plan(up_line),float)
LAP=fl-2.75                                               # lower edge of the sheet on the rail; in front and behind a strip LAPW wide follows the bend
LAPW=1.45
def shelf(x,y):return fl+2.65+.1*(x-46)
def tower_axis(z):t=((TOP-z)/(A1[2]-A0[2]))[:,None];return A1[:2]+(A0-A1)[:2]*t
RIBS=[(-112,1.0),(-62,1.0),(112,.95),(64,.95)]           # ribs on the tower: direction round its axis (0 outboard, 90 rear)
def tower_wall(a,z):
    c=tower_axis(np.array([z]))[0];d=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);r=6.3+.05*(TOP-z)
    s=np.linspace(0,14,561);p=s[:,None]*d;q=np.hypot(p[:,0],np.maximum(np.abs(p[:,1])-1.3,0))-r;return c+d*s[int(np.argmin(np.abs(q)))],d
def pressings(s):
    """(chain of points, radius, blend): centre lines sunk below the surface, so that .3 to .4 stands out"""
    o=[]
    for a,r in RIBS:
        w,d=tower_wall(a,TOP-2.0);v,_=tower_wall(a,TOP-6.0);p=w-d*.75;q=v+d*2.6
        o.append(([(p[0],p[1],TOP-1.9),(v[0]+d[0]*.1,v[1]+d[1]*.1,TOP-4.6),(q[0],q[1],shelf(q[0],q[1])-.55)],r*.95,.9))
    bead=lambda y,x0,x1:o.append(([(x,y,shelf(x,y)-.35) for x in(x0,x1)],.72,.5))
    bead(dy(240.6),48.6,57.0)
    if s<0:bead(dy(228.2),48.8,57.4);bead(dy(232.4),48.8,57.4);bead(dy(236.6),48.8,57.4)
    for x in(49.4,57.2):                                  # rear wall
        P=[(x,float(np.interp(z,[POCKET,fl-1.5],[YF,YW1]))-.35,z) for z in(POCKET+2.6,fl-2.4)];o.append((P,.72,.5))
    a0,a1=math.asin((dy(233)-RY)/R),math.asin((dy(272.5)-RY)/R)     # long bead round the arch, outboard of the cabin side wall
    o.append(([(71.0,RY+(R-.35)*math.sin(a),RZ+(R-.35)*math.cos(a)) for a in np.linspace(a0,a1,24)],.72,.5));return o
def pipe_field():
    """distance to the filler pipe and its hoses, on a coarse grid"""
    f=os.path.expanduser('~/rb/w/under.blend');N=['fuel_filler_pipe']
    with bpy.data.libraries.load(f) as(a,b):b.objects=[n for n in a.objects if n in N]
    lo=np.array([43.,210.,-30.]);h=.4;n=np.array([52,90,60]);q=np.stack(np.meshgrid(*[np.arange(k)*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;D=np.full(len(q),50.)
    for o in b.objects:
        t=BVHTree.FromPolygons([o.matrix_basis@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
        for i,p in enumerate(q):
            c,m,_,d=t.find_nearest(p,6.0)
            if c is not None:
                e=V(p)-c;D[i]=min(D[i],-d if e.dot(m)<0 else d)
        bpy.data.objects.remove(o)
    D=gaussian_filter(np.minimum(D,6).reshape(n),1.5);return lambda p:map_coordinates(D,((p-lo)/h).T,order=1,mode='constant',cval=6.)
class House:
    def __init__(s,sg,pf):s.sg=sg;s.pf=pf if sg>0 else None;s.ch=[(f_chain(P,r),k,np.min(P,0)-r-k-.5,np.max(P,0)+r+k+.5) for P,r,k in pressings(sg)]
    def F(s,q):
        x,y,z=q.T;rr=np.hypot(y-RY,z-RZ)-house_r(np.arctan2(y-RY,z-RZ),x)+DENT*sm((-27.5-z)/4)*(y>RY)*sm((68.7-x)/2.7)
        # sideways: the arch from HOUSE_X on, inboard of it the shelf over the rail
        w=sm((z-(fl-1.35))/1.2);low=poly2(q[:,:2],RAIL_P)+T;hi=poly2(q[:,:2],UP_P)+T;wall=low*(1-w)+hi*w
        g=sm((z-(RZ+3.5))/4);wall=wall*g+np.maximum(XW-x,wall)*(1-g)          # below the rail the edge of the arch stands at HOUSE_X
        zs=z-shelf(x,y);side=smin(XW-x,rmax(wall,zs,1.05-.6*sm((y-261.5)/2)*sm((270.5-y)/1.5)),.04+2.8*sm((z-(fl-4.5))/5))
        # front and rear: the bowl's own profile runs out into the circle between |x| 60 and 64.4
        pr=poly2(q[:,1:],PROFILE);pr=smax(pr,smin(rr,zs,1.0),.8);m=sm((x-59.9)/4.5);f=rmax(side,pr*(1-m)+rr*m,.9)
        # tower
        c=tower_axis(z);d=q[:,:2]-c;d=np.hypot(d[:,0],np.maximum(np.abs(d[:,1])-1.3,0))-6.3-.05*(TOP-z)
        f=smin(f,rmax(d,z-TOP,.7),.04+2.6*sm((z-(fl+1.7))/1.7)*sm((TOP-1.2-z)/2.5))
        for c,k,lo,hi in s.ch:
            i=((q>lo)&(q<hi)).all(1)
            if i.any():f[i]=smin(f[i],c(q[i]),k)
        if s.pf:                                          # recess round the filler pipe
            i=(y<dy(243))&(z>-30)&(x<62)
            f[i]=smax(f[i],1.05-s.pf(q[i]),.9)
        f=smin(f,np.maximum(np.maximum(z-FOOT_Z,SILL_END+T-y),y-RY),1.3)        # foot on the sill's end
        return smin(f,rmax(np.maximum(z-POCKET,RY+22-y),x-CORNER_X,.6),.8)     # foot on the trunk's side pocket
    def grad(s,q,e=.02):
        g=np.stack([s.F(q+e*u)-s.F(q-e*u) for u in np.eye(3)],1)/(2*e);l=np.linalg.norm(g,axis=1);return g/np.maximum(l,1e-6)[:,None],l
    def skin(s):
        n=np.ceil((HI-LO)/STEP).astype(int)+1;q=np.stack(np.meshgrid(*[np.arange(k)*STEP for k in n],indexing='ij'),-1).reshape(-1,3)+LO
        d=np.concatenate([s.F(b) for b in np.array_split(q,12)]).reshape(n);d[np.abs(d)<1e-5]=1e-5
        for a in range(3):
            for e in(0,-1):i=[slice(None)]*3;i[a]=e;d[tuple(i)]=.2
        v,t,_,_=marching_cubes(d,0,spacing=(STEP,)*3);v=v.astype(float)+LO;t=t.astype(int)
        if (np.cross(v[t[:,1]],v[t[:,2]])*v[t[:,0]]).sum()<0:t=t[:,::-1]
        free=((v>LO+STEP*1.6)&(v<HI-STEP*2.6)).all(1)
        E=np.r_[t[:,:2],t[:,1:],t[:,[2,0]]];W=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(v),)*2).tocsr();deg=np.asarray(W.sum(1)).ravel()
        for k in range(5):                                # even triangles, always back on the true surface
            m=(W@v)/deg[:,None]-v
            g,l=s.grad(v);m-=g*(m*g).sum(1)[:,None];v[free]+=.6*m[free]
            for _ in range(2):g,l=s.grad(v);st=np.clip(s.F(v)/np.maximum(l,.3),-.15,.15);v[free]-=(g*st[:,None])[free]
        g,l=s.grad(v);g[~free]=0;print('skin',len(t),'off the field by max',np.abs(s.F(v))[free].max().round(3));s.v,s.t,s.n=v,t,g;return s
    def sheet(s):
        seat=(np.hypot(s.v[:,0]-TX,s.v[:,1]-TY)<8)&(s.v[:,2]>TOP-.05);h=np.where(seat,TOWER['t']-.1,T)
        so=lambda v:M(m3.Mesh64(v,s.t.astype('uint64')));a,b=so(s.v+s.n*h[:,None]),so(s.v);assert not a.is_empty() and not b.is_empty(),(a.status(),b.status());return a-b
    def at(s,p,d):
        """point of the wheel-side face reached from p along d"""
        p=np.array(p,float);d=np.array(d,float);u=np.linspace(0,30,3001);f=s.F(p+u[:,None]*d);i=np.nonzero(f[1:]*f[:-1]<=0)[0]
        if not len(i):return None,None
        i=i[0];c=p+d*(u[i]+.01*f[i]/(f[i]-f[i+1]));return c,s.grad(c[None])[0][0]
def extr(c,x0,x1):return c.extrude(x1-x0).transform(np.array([[0,0,1.,x0],[1,0,0,0],[0,1,0,0]]))
def box(a,b):a,b=np.array(a,float),np.array(b,float);return M.cube(tuple(b-a)).translate(tuple(a))
TRI=10000
def thin(g,n):
    """fewer triangles, the even ones kept where the sheet bends"""
    r=g.to_mesh64();me=bpy.data.meshes.new('t');me.from_pydata(r.vert_properties[:,:3].tolist(),[],r.tri_verts.tolist());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    d=o.modifiers.new('d','DECIMATE');d.ratio=n/len(me.polygons);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles()
    v=np.array([p.co for p in q.vertices],float);t=np.array([p.vertices[:] for p in q.loop_triangles]).astype('uint64');e.to_mesh_clear();bpy.data.objects.remove(o)
    for a,L in((0,(FLG,FLG+T,rrail(dy(240))[1],rrail(dy(240))[1]+T)),(1,(SILL_END,SILL_END+T)),(2,(TOP,TOP+TOWER['t']-.1,POCKET,POCKET+T))):          # what is flat is exactly flat
        for u in L:v[np.abs(v[:,a]-u)<.012,a]=u
    k=M(m3.Mesh64(v,t));print('triangles',len(r.tri_verts),'->',len(t),k.status(),'volume',round(g.volume(),2),round(k.volume(),2));assert not k.is_empty();return k
RNG=np.random.default_rng(5)
def dot(p,n,h=.045):
    """spot weld; each a hair out of line and turned, for corners in one line would give triangles without width"""
    p,n=np.array(p),np.array(n,float);u=csg.basis(n);p=p+u[:,:2]@RNG.uniform(-.05,.05,2);return M.cylinder(.1+h,.3,.2,7).rotate((0,0,float(RNG.uniform(0,36)))).transform(np.c_[u,p-n*.1])
def plug(p,n,r):                                          # n: out of the wheel house
    pr=[(0,-.42),(r*.8,-.42),(r*.95,-.3),(r*.95,-.02),(r,.0),(r,T),(r*1.22,T),(r*1.25,T+.09),(r*1.12,T+.18),(r*.8,T+.2),(r*.68,T+.08),(0,T+.08)];return paint(rev(pr,p,n,24),'rubber')
def house(sg,pf):
    h=House(sg,pf).skin();g=h.sheet()
    c=csg.cs(PROFILE).offset(-LAPW,m3.JoinType.Round,2,48)
    under=(c^csg.cs([(dy(205),LAP),(dy(285),LAP),(dy(285),-90),(dy(205),-90)])).offset(-1.6,m3.JoinType.Round,2,48).offset(1.6,m3.JoinType.Round,2,48)
    ring=lambda r,x0,x1:extr(m3.CrossSection.circle(r,220).translate((RY,RZ)),x0,x1)
    rear=dy(278+1.3)
    quad=lambda t,x0,x1,r0,r1:[polar(t,x0,r0),polar(t,x1,r0),polar(t,x1,r1),polar(t,x0,r1)]
    TH=np.r_[math.radians(-125),np.linspace(OA[0],OA[-1],130),math.radians(125)];edge,rough=[csg.loft([quad(t,float(np.interp(t,OA,OE))+m,99,31.5,39) for t in TH]) for m in(0,.5)]
    xz=lambda P,y0,y1:csg.cs([(x,-z) for x,z in P]).offset(-1,m3.JoinType.Round,2,40).offset(1,m3.JoinType.Round,2,40).extrude(y1-y0).transform(np.array([[1.,0,0,0],[0,0,1,y0],[0,-1,0,0]]))
    low=(xz([(73.9,-40.2),(99,-40.2),(99,-70),(73.9,-70)],262,300)+box((40,262,-90),(99,300,-46.4)))      # free for the tab of rear_corner with the bumper's arch bolt
    g=cut(g,[extr(under,40,XW+.9),box((40,150,-90),(99,RY,FOOT_Z-1.85)),box((40,RY,-90),(99,RY+20,RZ-6)),box((40,rear,-90),(CORNER_X+T+.1,300,0)),box((40,FOOT_END,-90),(66.2,300,0)),rough,box((40,200,-90),(62.5,RY,FOOT_Z+T+.25)),box((74.15,200,-90),(99,208.0,FOOT_Z+.9)),
             box((40,RY+15,-90),(66.8,300,POCKET-.05)),box((40,dy(276.3),-90),(46.25,300,POCKET+1.2)),box((40,RY+15,-90),(45.95,300,POCKET+.95))])
    g=max(g.decompose(),key=lambda q:q.volume());g=cut(thin(g.simplify(.002),TRI),[edge,low])
    # seat: reinforcing plate, holes
    cx=lambda x,y,r,a,b,n=40:rod((x,y,a),(x,y,b),r,n);Z=TOP+TOWER['t'];pl=lambda q:csg.hull(cx(TX,TY-1.0,5.75-q,Z-.14,Z-.02+q*.2),cx(TX,TY+1.0,5.75-q,Z-.14,Z-.02+q*.2))
    add=[csg.hull(pl(0),pl(.1))];cuts=[cx(TX,TY,TOWER['hole'],TOP-1,TOP+1,64)]+[cx(TX+x,TY+y,TOWER['stud_r']+.12,TOP-1,TOP+1,20) for x,y in TOWER['studs']]
    for a in(20,-20,160,200):p=np.array([TX+5.15*math.cos(math.radians(a)),TY+5.15*math.sin(math.radians(a)),Z]);add.append(dot(p,(0,0,1)))
    # the outer half's edge, lapped on the inner half on the wheel side
    def lap(t):                                           # then a joggle down into the outer half
        i=float(np.interp(t,OA,OI));X=np.r_[i-LAPO,i-.1,i+.25,i+.75];h=house_r(t,X);d=np.array([T,T,T*.62,-.1])
        return [polar(t,x,a-b) for x,a,b in zip(X,h,d)]+[polar(t,x,a+.03) for x,a in zip(X[::-1],h[::-1])]
    add.append(csg.loft([lap(t) for t in np.linspace(math.radians(-95.5),math.radians(82),64)]))
    for a in np.arange(-93,81,5.8):t=math.radians(a);add.append(dot(polar(t,float(np.interp(t,OA,OI))-LAPO*.55,R-T),(0,-math.sin(t),-math.cos(t))))
    # spot welds
    def weld(p,d,side):
        """side 1: on the outside of the sheet, -1: on the wheel side"""
        q,n=h.at(p,d)
        if q is None:print('no weld at',p);return
        add.append(dot(q+n*T,n) if side>0 else dot(q,-n))
    for y in np.arange(dy(225.5),dy(270.8),3.2):weld((48.5,y,fl+.95),(-1,0,0),-1);weld((48.5,y+1.6,fl-2.1),(-1,0,0),-1) if y<dy(269) else 0
    for z in(fl-6.2,fl-8.7,fl-11.2,fl-13.7):weld((60.5,RY-math.sqrt((R-.72)**2-(z-RZ)**2),z),(-1,0,0),-1)
    for z in(fl-5.2,fl-7.7):weld((60.5,float(np.interp(z,[POCKET,fl-1.5],[YF,YW1]))-.75,z),(-1,0,0),-1)
    for x in np.arange(48.9,65.5,3.2):add.append(dot((x,FOOT_END-.5,POCKET+T),(0,0,1)))
    for a in np.arange(-92,24,5.4):t=math.radians(a);add.append(dot(polar(t,float(np.interp(t,OA,OX))-1.15,float(np.interp(t,OA,OR))+T),(0,math.sin(t),math.cos(t))))     # fender's flange
    for x in np.arange(63.6,74,3.0):add.append(dot((x,SILL_END+T,FOOT_Z-1.2),(0,1,0)))
    # holes with rubber plugs: access on the rear wall, drain at the lowest edge of the shelf
    for p,d,r in(((53.3,dy(268),fl-5.6),(0,1,0),1.25),((48.3,dy(244.3),fl-1),(0,0,1),.7),((54.6,dy(244.6),fl-1),(0,0,1),1.05)):
        q,n=h.at(p,d);add.append(plug(q,n,r));print('plug',q.round(2))
    # wiring: ground of the trunk harness (left, weld nut on the wheel side), clip hole (right)
    n=np.array((-.0995,0,.995));n/=np.linalg.norm(n)
    if sg>0:p=np.array(HOUSE_GROUND);q=p-n*T;add.append(paint(union([rod(q+n*.06,q-n*.14,.68,16),rod(q-n*.1,q-n*.6,.57,6)]),'zinc'));cuts.append(paint(rod(p+n*.4,q-n*1.0,.32,14),'steel'))
    else:p=np.array(HOUSE_CLIP)*(-1,1,1);cuts.append(rod(p-n,p+n,.4,24))
    g=union([g]+add);g=cut(g,cuts).simplify(.001);print('solid',g.num_tri());p=g.decompose();print('pieces',len(p),[round(q.volume(),3) for q in p[:6]]);h.g=g;return h
if __name__=='__main__':
    pf=pipe_field();O=[]
    for s in(1,-1):
        h=house(s,pf);g=h.g if s>0 else h.g.mirror((1,0,0));O.append(make('rear_wheelhouse_'+('left' if s>0 else 'right'),g,'body'))
    save('wheelhouse',O)
