"""Cowl: lip at the rear of the bay, water channel, beam under the windshield with its flange, sides with the hinge shelves. Pressed sheet metal, one connected solid named cowl"""
from start import *
from scipy.interpolate import CubicSpline,PchipInterpolator
CS=m3.CrossSection;JR=m3.JoinType.Round;T=.25
ip=lambda x,t,k=1:float(np.interp(x,[q[0] for q in t],[q[k] for q in t]))
from mathutils.geometry import delaunay_2d_cdt
LM=4.9                                                        # longest edge of the mesh
def inside(c,p):
    """distance inside shape c (0 outside)"""
    k=np.zeros(len(p),bool);d=np.full(len(p),1e9)
    for q in c.to_polygons():
        a=np.array(q);b=np.roll(a,-1,0)
        for u,w in zip(a,b):
            e=w-u;L=e@e
            if L<1e-14:continue
            g=p-u;t=np.clip(g@e/L,0,1);d=np.minimum(d,np.hypot(*(g-t[:,None]*e).T))
            s=(u[1]>p[:,1])!=(w[1]>p[:,1])
            if s.any():k[s]^=p[s,0]<u[0]+(p[s,1]-u[1])*e[0]/e[1]
    return np.where(k,d,0)
def mesh2(P,E,o):
    """even triangles inside outline o through the given points and edges"""
    p=np.array([tuple(v) for v in P]);x0,y0,x1,y1=o.bounds();g=4.5;G=np.array([(x0+(i+.5*(j%2))*g,y0+j*g*.87) for i in range(int((x1-x0)/g)+2) for j in range(int((y1-y0)/g/.87)+2)])
    e=np.array(E);a=p[e[:,0]];d=p[e[:,1]]-a;L=np.maximum((d*d).sum(1),1e-12);k=inside(o,G)>1.1
    for i in np.nonzero(k)[0]:
        t=np.clip(((G[i]-a)*d).sum(1)/L,0,1);k[i]=np.hypot(*(G[i]-a-t[:,None]*d).T).min()>1.6
    P=list(P)+[V((float(x),float(y))) for x,y in G[k]]
    r=delaunay_2d_cdt(P,E,[],0,1e-5);p=np.array([tuple(v) for v in r[0]]);t=np.array(r[2]);return p,t[inside(o,p[t].mean(1))>1e-6]
def even(o,ang=36):
    """flat areas meshed anew with even triangles, no edge over LM: the baked shading needs that and slivers cost triangles"""
    me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=.002,edges=bm.edges[:])
    bmesh.ops.dissolve_limit(bm,angle_limit=.004,use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'})
    for e in[e for e in bm.edges if e.calc_length()>LM]:
        a,b=e.verts;k=int(e.calc_length()//LM)+1;x=a;n_=e
        for j in range(k-1):n_,x2=bmesh.utils.edge_split(n_,x,1/(k-j));n_=next(q for q in x2.link_edges if q.other_vert(x2) is not x);x=x2
    V_=[v.co.copy() for v in bm.verts];bm.verts.index_update();F_=[];Mt=[]
    for f in bm.faces:
        ix=[v.index for v in f.verts];mt=f.material_index
        if len(ix)==3:F_.append(ix);Mt.append(mt);continue
        n=f.normal;ax=max(range(3),key=lambda i:abs(n[i]));R=csg.basis(n);p=np.array([V_[i] for i in ix]);c0=p.mean(0);q=(p-c0)@R
        ok=False
        if f.calc_area()>12 and len(set(ix))==len(ix):
            k=len(ix);c=CS([[(float(a),float(b)) for a,b in q[:,:2]]]);G=[]
            if not c.is_empty():
                pt,t=mesh2([V((float(a),float(b))) for a,b in q[:,:2]],[(i,(i+1)%k) for i in range(k)],c)
                d=np.hypot(*(pt[:,None]-q[None,:,:2]).transpose(2,0,1));near=d.argmin(1);mp=[]
                used=np.unique(t);cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0];ar=.5*abs(cr(pt[t[:,1]]-pt[t[:,0]],pt[t[:,2]]-pt[t[:,0]])).sum();h={}
                for x in t:
                    for i in range(3):h[(x[i],x[(i+1)%3])]=1
                rim=[e_ for e_ in h if (e_[1],e_[0]) not in h]
                if abs(ar-f.calc_area())<.01*ar and len(rim)==k and len(set(near[[e_[0] for e_ in rim]]))==k:
                    ok=True;m_={}
                    for i in used:
                        if d[i,near[i]]<1e-4:m_[i]=ix[near[i]]
                        else:m_[i]=len(V_);V_.append(V(c0+R@np.array([pt[i][0],pt[i][1],0.])))
                    s_=cr(pt[t[0][1]]-pt[t[0][0]],pt[t[0][2]]-pt[t[0][0]])
                    for x in t:F_.append([m_[i] for i in(x if s_>0 else x[::-1])]);Mt.append(mt)
        if not ok:
            for x in f_tris(f):F_.append(x);Mt.append(mt)
    bm.free();ms=list(me.materials);nw=bpy.data.meshes.new(me.name);nw.from_pydata(V_,[],F_);nw.update()
    for m_ in ms:nw.materials.append(m_)
    nw.polygons.foreach_set('material_index',Mt);nw.polygons.foreach_set('use_smooth',[True]*len(F_));nw.set_sharp_from_angle(angle=math.radians(ang));o.data=nw;print('EVEN',len(F_));return o
def f_tris(f):
    from mathutils.geometry import tessellate_polygon
    vs=[v.index for v in f.verts];n=len(vs)
    if n==4:
        a,b,c,d=[v.co for v in f.verts];k=(a-c).length<(b-d).length;x=((0,1,2),(0,2,3)) if k else((0,1,3),(1,2,3))
        if all((f.verts[j].co-f.verts[i].co).cross(f.verts[l].co-f.verts[i].co).dot(f.normal)>0 for i,j,l in x):return[[vs[i] for i in q] for q in x]
    t=bmesh.new();w=[t.verts.new(v.co) for v in f.verts];t.verts.index_update();t.faces.new(w).normal_update();bmesh.ops.triangulate(t,faces=t.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY');o=[[vs[v.index] for v in q.verts] for q in t.faces];t.free();return o
DY=at('windshield_spacers.d').y-77.34                          # glass and outer panels stand this much behind the place where the tables below were measured
# ---------------- lower edge of the glass, both sides alike: |x|, front y of its rubber foot, z under that foot, a point (y,z) of the underside, slope
GLASS=[(0,66.0,6.53,67.75,7.54,.63),(8,66.34,6.48,68.09,7.5,.62),(12,66.74,6.42,68.5,7.44,.63),(16,67.29,6.33,69.07,7.36,.64),(20,68.01,6.23,69.81,7.26,.64),(24,68.9,6.12,70.71,7.15,.64),(28,69.94,5.99,71.77,7.04,.65),(32,71.13,5.87,72.99,6.92,.65),
 (36,72.49,5.74,74.38,6.81,.66),(40,74.02,5.63,75.94,6.71,.67),(44,75.7,5.52,77.64,6.62,.67),(48,77.53,5.42,79.52,6.56,.67),(52,79.54,5.36,81.56,6.52,.675),(56,81.7,5.32,83.78,6.5,.68),(60,83.98,5.28,86.01,6.44,.69),(64,86.24,5.17,88.25,6.38,.69)]
HOOD=[(0,7.2),(6,7.02),(12,6.85),(18,6.68),(22,6.6),(23,6.72),(24,7.04),(30,7.56),(36,7.65),(42,7.65),(48,7.2),(50,7.01),(52,6.79),(54,6.53)]      # underside of the hood over the lip (work/extra.blend, y 51.7..53.2; the recess at 42 is left out)
GLASS=[(q[0],q[1]+DY,q[2],q[3]+DY,*q[4:]) for q in GLASS]
_g=[None]+[CubicSpline([q[0] for q in GLASS],[q[k] for q in GLASS],bc_type=((1,0.),'not-a-knot')) for k in range(1,6)]
_u=[None]+[np.polyfit([q[0]**2/4096 for q in GLASS],[q[k] for q in GLASS],4) for k in range(1,6)]
gl=lambda x,k:float(np.polyval(_u[k],x*x/4096))
print('glass table, largest step from the measured points',[round(max(abs(gl(q[0],k)-q[k]) for q in GLASS),3) for k in range(1,6)])
under=lambda x,y:gl(x,4)+(y-gl(x,3))*gl(x,5)
_s=at('windshield_spacers.d');DROP=under(_s.x,_s.y)-_s.z       # the flange lies this much under the glass
flange=lambda x,y:under(x,y)-DROP
y0=lambda x:gl(x,1)-.55                                        # bend from the rear wall of the channel into the flange
_f=PchipInterpolator([-66,-50,0,20,25,29.5,51,56,66],[-2.7,-1.3,-.65,-.7,-.8,-.95,-.95,-1.7,-2.7]);floor=lambda x:float(_f(x))      # channel falls to both ends, on the driver's side it stays above the dish of the brake booster in the wall
_l=PchipInterpolator([q[0] for q in COWL_LIP['z']],[q[1] for q in COWL_LIP['z']])
SX=62.9                                                        # inner face of the sides
HX0=52.4;HX1=53.6;HZ=-.003;HY=at('hood_hinges.d').y-6.4                                      # shelf of the hood hinge begins here
NOTCH=2.75                                                     # lip under the hinge arms
def lip(x):
    z=float(_l(x));a=abs(x);k=np.clip((a-53.4)/1.7,0,1);k=k*k*(3-2*k);return z+(NOTCH-z)*k
PAN=[(-41,-15.5),(-11.5,11.5),(15.5,41)]           # pressed fields of the front face and of the cabin side
def pulse(x):
    o=0
    for a,b in PAN:o=max(o,float(np.clip(min(x-a,b-x)/.8,0,1)))
    return o*o*(3-2*o)
RAISE=.485                                                     # driver's side: beam ends at z -3.43, above the bracket of the brake pedal
def lift(x):
    k=float(np.clip((x-30.2)/4.2,0,1));return k*k*(3-2*k)
def ring(x):
    """section at x: outline of the metal in y,z"""
    L=lip(x);k=min(1,(L-2.05)/1.75);nk=float(np.interp(abs(x),[61.9,62.4],[1,.0]));p=pulse(x);zf=floor(x);a=abs(x);q=y0(x);r=[]
    nose=[(52,1.7),(51.9,1.36),(51.55,1.16),(50.95,.92),(COWL_LIP['y'][0],.55),(50.98,.14),(51.45,0)]
    zt=L-1.7*k;h=max(zt-COWL_SEAM,.02)
    r+=[(FIRE_F,COWL_SEAM),(FIRE_F,COWL_SEAM+.18*h)]+[(FIRE_F+.3*p,COWL_SEAM+.34*h),(FIRE_F+.3*p,COWL_SEAM+.8*h)]
    r+=[(52+(y-52)*nk-.02*i*(1-nk)*0,L-d*k) for i,(y,d) in enumerate(nose)]+[(53.45,L),(53.86,L-.15*k),(54.02,L-.6*k),(54.28,zf+1.0),(54.6,zf+.3),(55.3,zf)]
    # channel, step up to the hinge shelf
    st=np.clip((a-HX0)/(HX1-HX0),0,1);st=st*st*(3-2*st);zs=zf+(HZ-zf)*st;ys=min(HY+1.1*float(np.clip((HX1+1.0-a)/(HX1+1.0-HX0),0,1))**2,q-2.6)
    r+=[(55.4+(ys-55.4)*t,zf) for t in(.25,.5,.75,1)]+[(ys+.2,zf+(zs-zf)*.25),(ys+.5,zf+(zs-zf)*.88),(ys+.8,zs)]
    e=q-1.0;m=ys+.8;r+=[(m+(e-m)*t,zs) for t in(.25,.5,.75,1)]
    ff=lambda y:flange(x,y);z1=ff(q+.3)
    r+=[(q-.4,zs+.26),(q-.16,zs+.8),(q-.05,z1-.35),(q+.3,ff(q+.3))]
    ye=q+3.6;r+=[(q+1.5,ff(q+1.5)),(q+2.6,ff(q+2.6)),(ye-.1,ff(ye-.1)),(ye+.1,ff(ye)-.2),(ye-.05,ff(ye)-.55)]
    # cabin side: upper part follows the glass, lower part ends in front of y 80
    yu=q+3.0;yl=min(yu,79.6);zu=ff(yu)-.75;b=.6*p
    r+=[(yu,zu),(yu,max(zu-.5,.35))]
    r+=[(yu,-.15),(yu-.05,-.3),(yl+.02,-.32)] if yu>79.62 else [(yu,.2),(yu,.05),(yu,-.1)]
    fl=max(.35,min(1.8,80-yl))
    zl=lambda z:-.7+(z+.7)*(1-RAISE*lift(x))
    r+=[(yl,-.7)]+[(y,zl(z)) for y,z in((yl-b,-1.3),(yl-b,-2.75),(yl-b,-4.2),(yl,-4.8),(yl,-5.5),(yl+.25,-5.75),(yl+fl,-5.75),(yl+fl,-6),(yl-.2,-6))]
    yb=min(q-.9,77.2);zz=zf-T;r+=[(yb+.25,zl(-6)),(yb,zl(-5.7)),(yb,max(zz-.55,zl(-5.7)+.04)),(yb-.4,max(zz,zl(-5.7)+.08))]
    r+=[(55.2+(yb-.4-55.2)*t,zz) for t in(.86,.71,.57,.43,.29,.14,0)]+[(54.3,zz+.28),(FIRE_R,zz+1.0),(FIRE_R,COWL_SEAM)]
    return r
def press():
    X=[]
    for a,b in PAN:X+=[a,a+.8,b-.8,b]
    for s in(1,-1):X+=[s*v for v in(HX0,HX0+.3,HX1-.3,HX1,54.4,55.1,61.9,62.4,64.0)]
    X+=[30.2,31.3,32.3,33.3,34.4];X=sorted(X);o=[X[0]]
    for a,b in zip(X,X[1:]):
        k=int((b-a)//4.85)+1;o+=[a+(b-a)*i/k for i in range(1,k+1)]
    return loft([[(x,y,z) for y,z in ring(x)] for x in o])
# ================ sides: ledge beside the hood, box over the door pillar, foot of the windshield frame
F_=at('windshield_frame.foot.d');FD=axis('windshield_frame.foot.d');PT=at('front_fender.top.4').z;FY=at('front_fender.top.4').y
FL=75.6                                                        # edge of its flange on the pillar
OUT=73.2                                                       # outside of the box over the pillar
def ztop(s,y):return ip(y,[(52,ledge(s,52)[1]),(FY-2.56,PT-.12),(FY+2.44,PT-.12),(82.3+DY,3.1),(95,3.1)])
def side(s):
    def rg(y,m):
        t=ztop(s,y)
        if m==0:o=[(68.2,t-.03),(68.8,t-.16),(69.15,t-.4),(KICK_X,t-.7),(KICK_X,2.0)];b=COWL_SEAM
        elif m==1:o=[(67.6,t-.05),(68.1,t-.22),(68.6,t-.7),(70.4,min(.7,t-1.2)),(72.2,-.5),(72.9,-1.1),(OUT,-1.8)];b=PILLAR_TOP
        elif m==2:o=[(67.6,t-.05),(68.2,t-.22),(68.9,t-.7),(69.3,t-1.05),(69.55,t-1.5),(69.55,-.6),(69.55,-1.8)];b=PILLAR_TOP
        else:o=[(67.3,t-.03),(67.9,t-.12),(68.35,t-.34),(68.6,t-.7),(68.65,t-1.2),(68.65,-.2),(68.65,-.8)];b=ip(y,[(79.4+DY,-3),(84+DY,-1.4),(97,-1.4)])
        if m==0:o=o[:4]+[(KICK_X,(t-.7)*.6+.8),(KICK_X,(t-.7)*.25+1.5),(KICK_X,2.0+.02)]
        p=[(SX,b),(SX,b+(t-b)*.5),(SX,t-.5),(SX+.06,t-.22),(SX+.22,t-.06),(SX+.5,t),(65.2,t)]+o+[(o[-1][0],b),(66,b)]
        return [(s*x,y,z) for x,z in p]
    R=[rg(y,0) for y in(52,54)]+[rg(y,1) for y in(PILLAR_FRONT,56.6,61.2,65.6,70,FY-2.56,PILLAR_Y)]+[rg(y,2) for y in(PILLAR_Y,FY+2.44,79.4+DY)]+[rg(y,3) for y in(79.4+DY,82+DY,84.2+DY,87+DY,90.5+DY)]
    g=loft(R)
    # welding flange of the box on the pillar's top, corners rounded
    o=lambda e:[(s*x,y) for x,y in[(OUT-1,PILLAR_FRONT+.1),(FL-.8,PILLAR_FRONT+.1)]+[(FL-e-.8+.8*math.sin(t),PILLAR_FRONT+.1+e+.8-.8*math.cos(t)) for t in np.radians((15,45,75))]+[(FL-e,PILLAR_FRONT+1),(FL-e,PILLAR_Y-1)]+[(FL-e-.8+.8*math.cos(t),PILLAR_Y-.1-e-.8+.8*math.sin(t)) for t in np.radians((15,45,75))]+[(FL-.8,PILLAR_Y-.1),(OUT-1,PILLAR_Y-.1)]]
    g=union([g,loft([[(x,y,PILLAR_TOP+z) for x,y in o(e)] for z,e in((0,0),(.2,0),(.26,.06))]),csg.hull(*[rod((s*(OUT-.3),y,PILLAR_TOP+.2),(s*(OUT-.3),y+.01,PILLAR_TOP+.2),.55,12) for y in(PILLAR_FRONT+.1,PILLAR_Y-.11)])^M.cube((9,30,3)).translate((s*OUT-4.5,PILLAR_FRONT-2,PILLAR_TOP))])
    # rear end cut along the front face of the windshield frame's foot
    f=np.array((s*F_.x,F_.y,F_.z));d=np.array((s*FD.x,FD.y,FD.z));return cut(g,[csg.place(M.cube((60,60,60)).translate((-30,-30,0)),f,-d)])
# ================ small things
def spot(p,d,m='body'):
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);return paint(rod(p-d*.1,p+d*.04,.3,6,.22),m)
def bead(a,b,r,h,n,sh=.45):
    """raised bead from a to b on a face with normal n"""
    a,b,n=[np.array(v,float) for v in(a,b,n)];n/=np.linalg.norm(n)
    return csg.hull(*[rod(p-n*.15,p+n*.05,r,10) for p in(a,b)],*[rod(p,p+n*h,r-sh,10) for p in(a,b)])
def through(p,d,r,a=.6,b=.8,n=18):p,d=np.array(p,float),np.array(d,float);return rod(p-d*b,p+d*a,r,n)
def wall_y(x):return y0(x)-.08
def bracket(i):
    """tab of a grille screw: pad on the joint, channel section back to the rear wall and down on it. Returns solids, cutters"""
    P=np.array(at('cowl_grille.'+i));a=np.array(axis('cowl_grille.'+i));e=.4;m=np.array([-(y0(P[0]+e)-y0(P[0]-e))/2/e,1,0]);m/=np.linalg.norm(m)
    lo,hi=0,20                                                 # way back to the wall
    for _ in range(40):
        t=(lo+hi)/2;q=P+m*t
        if q[1]>wall_y(q[0]):hi=t
        else:lo=t
    t=lo-.2;w=1.35;W=P+m*t;zw=min(flange(W[0],y0(W[0])+.3)-.1,P[2]-1.3);dn=zw-1.5;df=max(dn-1.5,(floor(W[0]) if abs(P[0])<HX0 else 0)+.75)
    b=P-a*((m*t)@a)/a[2]*0;up=np.array([0,0,1.]);u=np.array(P)+m*t;u[2]=P[2]-(a[0]*(u[0]-P[0])+a[1]*(u[1]-P[1]))/a[2];u[2]=min(u[2],P[2]+.02)
    bk=u-P;L=np.linalg.norm(bk);bk/=L;rr=min(.75,L*.35);path=[(P+bk*.0,a),(P+bk*(L-rr),a)]
    c=P+bk*(L-rr)-a*rr
    for f in(.33,.67):th=f*math.pi/2;path.append((c+a*rr*math.cos(th)+m*rr*math.sin(th),a*math.cos(th)+m*math.sin(th)))
    path+=[(np.array([W[0],W[1],c[2]]),m),(np.array([W[0],W[1],dn-.3]),m)]
    lat=np.cross(m,up);sec=[(-w,-.55),(-w,-.14),(-w+.14,0),(w-.14,0),(w,-.14),(w,-.55),(w-.22,-.55),(w-.22,-.24),(-w+.22,-.24),(-w+.22,-.55)]
    R=[]
    for q,n in path:n=n/np.linalg.norm(n);l=lat-n*(lat@n);l/=np.linalg.norm(l);R.append([q+l*x-n*0+n*z for x,z in sec])
    # the leg shows its back to the bay: outside of the bend is the side away from the wall, so the leg lies in front of the wall
    g=[loft(R)-M.cube((6,6,1)).translate((W[0]-3,W[1]-3,dn-1)),rev([(0,-.24),(w-.22,-.24),(w-.22,-.55),(w,-.55),(w,-.14),(w-.14,0),(0,0)],P,a,20)]
    wp=lambda l_,z,o:np.array([W[0]+l_*lat[0],W[1]+l_*lat[1],z])+m*o;g.append(csg.hull(*[rod(wp(l_,z,-.06),wp(l_,z,.75),.45,8) for l_,z in((-.85,df),(.85,df),(-.85,dn+.4),(.85,dn+.4))]))
    S=np.array(at('cowl_grille_screws.'+i));g.append(rod(S-a*.95,S+a*.12,.5,6));sp=[spot(wp(l_,df+.05,-.06),-m) for l_ in(-.7,.7)]
    return g+sp,[rod(S-a*1.6,S+a*1.2,size('cowl_grille_screws.'+i)/2+.02,16)]
def tower(i):
    """stand of a wiper pivot: drawn cone with a collar, foot on the floor of the channel, web back to the wall"""
    P=np.array(at(i));a=np.array(axis(i));zf=floor(P[0]);h=(P[2]-zf)/a[2];r=size(i)/2+.02
    g=rev([(0,-h-.1),(3.0,-h-.1),(3.0,-h+.2),(2.5,-h+.34),(2.15,-h+.8),(1.62,-1.6),(1.9,-1.4),(1.9,-1.12),(1.45,-1.0),(1.45,-.14),(1.33,0),(0,0)],P,a,22)
    Q=P-a*2.4;yw=wall_y(P[0]);web=csg.hull(rod(Q-V((.14,0,0)),Q+V((.14,0,0)),.5,8),rod((P[0]-.14,yw+.2,Q[2]-.6),(P[0]+.14,yw+.2,Q[2]-.6),.6,8),rod((P[0]-.14,yw+.2,zf+.5),(P[0]+.14,yw+.2,zf+.5),.6,8),rod((P[0]-.14,P[1]+1,zf+.3),(P[0]+.14,P[1]+1,zf+.3),.5,8))
    sp=[]
    for t in(20,140,230,310):
        x=P[0]-a[0]*h+2.66*math.cos(math.radians(t));y=P[1]-a[1]*h+2.66*math.sin(math.radians(t));sp.append(spot((x,y,zf+.3),(0,0,1)))
    q,l=csg.bore(P,a,r,3.0);return [g,web]+sp+[l],[q]
G=[press()]+[side(s) for s in(1,-1)];A=[];K=[]
for i in'1234567':g,k=bracket(i);A+=g;K+=k
for i in('wiper_arms.p','wiper_arms.d'):g,k=tower(i);A+=g;K+=k
for q in'dp':                                                  # spacers of the glass, hinge threads, fender bolt
    P,d=at('windshield_spacers.'+q),axis('windshield_spacers.'+q);A.append(paint(rev([(0,-.2),(1.1,-.2),(1.1,-.06),(1.0,0),(0,0)],P,d,20),'body'));c,l=csg.bore(P,d,size('windshield_spacers.'+q)/2+.02,1.5);K.append(c);A.append(l)
    for f in'12':P=at(f'hood_hinge_bolts.foot{f}.{q}');c,l=csg.bore(P,(0,0,1),size(f'hood_hinge_bolts.foot{f}.{q}')/2+.02,1.5);K.append(c);A.append(l)
for q in('','.passenger'):
    P=at('front_fender.top.4'+q);A.append(rev([(0,-.3),(1.75,-.3),(1.75,-.12),(1.35,0),(0,0)],P,(0,0,1),20));c,l=csg.bore(P,(0,0,1),size('front_fender_bolts.4'+q)/2+.02,1.7);K.append(c);A.append(l)
# cable of the hood lock: well in the ledge, the sleeve sits in its rear wall
P=at('body.hood_release_cable.2');rc=.7
K.append(prism([(P.x+u,v) for u,v in((-1.7,FIRE_R-.5),(1.6,FIRE_R-.5),(1.6,P.y-rc),(1.6-.2,P.y-.2),(1.6-rc,P.y),(-1.7+rc,P.y),(-1.5,P.y-.2),(-1.7,P.y-rc))],2.6,(0,0,-.75),(0,0,1),(1,0,0))-M.cube((9,2,3)).translate((P.x-4.5,FIRE_F,COWL_SEAM)))
K.append(prism([(P.x+u,v) for u,v in((-1.7,FIRE_R+.35),(1.6,FIRE_R+.35),(1.6,P.y-rc),(1.4,P.y-.2),(1.6-rc,P.y),(-1.7+rc,P.y),(-1.5,P.y-.2),(-1.7,P.y-rc))],3,(0,0,1.5),(0,0,1),(1,0,0)))
c,l=csg.bore(P,(0,-1,0),size('body.hood_release_cable_fittings.2')/2+.02,2.2);K.append(c);A.append(l)
# air intake of the heater, passenger's side: collar round the opening, neck below
hx,hy,hw,hh=-37.6,60.9,5.6,3.3
def rr(w,h,r):return CS.square((2*(w-r),2*(h-r)),True).offset(r,JR,2,20).translate((hx,hy))
def slab(c,z0,z1):return c.extrude(z1-z0).translate((0,0,z0))
zf=floor(hx);zt=zf+2.1
for c,z0,z1 in((rr(hw+.95,hh+.95,1.9),zf-.15,zf+.12),(rr(hw+.55,hh+.55,1.6),zf-.1,zf+.32),(rr(hw+.28,hh+.28,1.4),zf-1.35,zt-.12),(rr(hw+.44,hh+.44,1.5),zt-.42,zt-.12),(rr(hw+.36,hh+.36,1.45),zt-.5,zt),(rr(hw+.44,hh+.44,1.5),zf-1.35,zf-1.1)):A.append(slab(c,z0,z1))
K.append(slab(rr(hw,hh,1.2),zf-3,zt+3))
# drains at both ends: dished hole with a short pipe
for s in(1,-1):
    x,y=s*59.3,59.6;z=floor(x);A.append(rev([(0,-2.6),(1.2,-2.6),(1.2,-2.2),(1.1,-2.1),(1.1,-.05),(0,-.05)],(x,y,z),(0,0,1),16));K.append(rev([(0,-5),(.9,-5),(.9,-.5),(1.1,-.2),(1.9,.16),(1.9,1),(0,1)],(x,y,z),(0,0,1),16))
# beads: floor, shelf, sides, lower rear wall
fb=lambda x,a,b,r=.85,h=.35:A.append(bead((x,a,floor(x)),(x,b,floor(x)),r,h,(0,0,1)))
for x in(-51.5,-25.5,-18.5,-1,6,13,20,27,34,41):fb(x,57.2,min(y0(x)-2.6,64.8+DY if x>-50 else 63.2+DY))
for x in(41,-48.0):fb(x,66.8+DY,y0(x)-2.6) if y0(x)-2.6>68 else None
for s in(1,-1):
    A.append(bead((s*66.0,60.6 if s>0 else 55.6,ztop(s,60.6 if s>0 else 55.6)),(s*66.0,FY-3.8,ztop(s,FY-3.8)),.8,.22,(0,.06,1)))
    A.append(bead((s*66.0,79.2+DY,ztop(s,79.2+DY)-.02),(s*66.0,82.4+DY,ztop(s,82.4+DY)-.02),.8,.22,(0,-.19,1)))
    for y in(57.5,62.6,67.7,72.8):                             # outside over the pillar
        A.append(bead((s*70.6,y,.58),(s*72.0,y,-.36),.7,.25,(s*.55,0,.83)))
# welds
for x in np.arange(-60,60.1,6.0):
    if abs(x)<62:A.append(spot((x,FIRE_F,COWL_SEAM+.27),(0,-1,0)) if lip(x)>3.6 else spot((x,FIRE_F,2.3),(0,-1,0)))
for s in(1,-1):
    for y in(HY+2.2,HY+8.2,HY+14.2):A.append(spot((s*(HX1+.75),y,HZ),(0,0,1)))
    for y in np.arange(56,83,6):A.append(spot((s*SX,y,ztop(s,y)-.95),(-s,0,0)))
    for y in(56,60.5,65,69.5,74):A.append(spot((s*(OUT+FL+.3)/2,y,PILLAR_TOP+.26),(0,0,1)))
# dash flange under the beam: holes
for x in(-45,-30,-15,0,15,30,45):
    yl=min(y0(x)+3,79.6);f=min(1.8,80-yl)
    if f>1.5:zf=-.7-5.05*(1-RAISE*lift(x));K.append(rod((x,yl+1.05,zf-1.25),(x,yl+1.05,zf+.75),.36,18));A.append(rev([(0,-.03),(.75,-.03),(.62,.06),(0,.06)],(x,yl+1.05,zf),(0,0,1),20))
for x in(-13.5,13.5,-43.4,44.6):                             # wiring holes in the cabin side, with a pressed rim
    yl=min(y0(x)+3,79.6);A.append(rev([(0,-.1),(1.35,-.1),(1.1,.16),(0,.16)],(x,yl,-1.9),(0,1,0),18));c,l=csg.bore((x,yl,-1.9),(0,1,0),.85,1.2);K.append(c);A.append(l)
# seal on the lip, pressed by the hood; adhesive on the flange under the glass
def seal():
    rg=[];X=[-53.6,-53.3,-52.8]+list(np.linspace(-50,50,23))+[52.8,53.3,53.6]
    for x in X:
        f=ip(abs(x),[(52.6,1),(53.3,.7),(53.6,.35)]);L=lip(x);h=min(2.4,ip(abs(x),HOOD)-.1-L)*f;w=.78*(.6+.4*f);h=max(h,.12)
        rg.append([(x,52.45+u*w,L+v) for u,v in[(-1,-.08),(1,-.08),(1,min(.12,h*.5))]+[(.72*math.cos(t),h*.62+h*.38*math.sin(t)) for t in np.linspace(.0,math.pi,6)]+[(-1,min(.12,h*.5))]])
    return paint(loft(rg),'rubber')
A.append(seal())
for a,b in((-62.4,-47.3),(-42.7,42.7),(47.3,62.4)):
    rg=[]
    for x in np.linspace(a,b,int((b-a)/4.8)+2):
        y=gl(x,1);z=gl(x,2)-.13;rg.append([(x,y+.05,flange(x,y+.05)-.1),(x,y+.95,flange(x,y+.95)-.1),(x,y+.75,z),(x,y+.25,z)])
    A.append(paint(loft(rg),'rubber'))
# weld seam at the feet of the windshield frame
for s in(1,-1):
    d=np.array((s*FD.x,FD.y,FD.z));f=np.array((s*F_.x,F_.y,F_.z));z=lambda x,y:f[2]-(d[0]*(x-f[0])+d[1]*(y-f[1]))/d[2]
    def yy(x):                                                 # where the top of the side meets the plane of the foot
        lo,hi=80+DY,92+DY
        for _ in range(40):
            m=(lo+hi)/2
            if z(s*x,m)>3.1:lo=m
            else:hi=m
        return lo
    A.append(paint(csg.pipe([(s*x,yy(x)-.05,3.08+.02*math.sin(x*9)) for x in np.arange(65.0,67.6,.4)],.17,6,raw=True),'weld'))
g=union([paint(q,'body') for q in G]+[q for q in A]);g=cut(g,K)
P_=[q for q in g.decompose()];print('SOLIDS',[(round(q.volume(),2),[round(v,1) for v in q.bounding_box()]) for q in P_][:12])
g=g.simplify(.02);print('TRIS',g.num_tri(),'area',round(g.surface_area()),'press',G[0].num_tri(),'sides',G[1].num_tri(),'rest',sum(q.num_tri() for q in A));o=even(make('cowl',g,'body'))
save('cowl',[o])

