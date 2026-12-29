"""Driver's mirror, painted outside: housing, base, base gasket, two mounting screws. M frame of mx.py, cm.
The housing is a smooth function F(p) (bulb blended into a neck); meshes are pulled exactly onto F=0 and take their normals from it.
Needs pymeshlab (pip) for the even triangles."""
from mx import *
import manifold3d as m3,time
from scipy.ndimage import map_coordinates
T0=time.time();newmat('diecast',(158,160,163),.4,.85)                 # clean grey die casting: the shared alu grain looks like foil this close
A3=lambda v:np.array(v,float)
n_,pv,gc,gn,gu,gv=map(A3,(N,PV,GC,GN,GU,GV));xh=np.cross([0,1.,0],n_);xh/=np.linalg.norm(xh)   # xh: outboard, along the door
if xh[0]<0:xh=-xh
yh=A3((0,1,0));HS=float(n_@pv)                       # height of the seam above the pad plane
ss=lambda t,a,b:(lambda x:x*x*x*(x*(6*x-15)+10))(np.clip((t-a)/(b-a),0,1))
def smin(a,b,k):                                                        # blend without a step in curvature, so reflections run through
    k=1.5*k;h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k):return -smin(-a,-b,k)
def curve(tab):
    from scipy.interpolate import PchipInterpolator,CubicSpline
    t=A3(tab);f=CubicSpline(t[:,0],t[:,1],bc_type='natural');lo,hi=t[0,0],t[-1,0];return lambda x:f(np.clip(x,lo,hi))
# ---- 2D distance to the glass outline, as a smooth table
_st=.12;_gu=np.arange(-14,14,_st);_gv=np.arange(-11,11,_st);_q=np.stack(np.meshgrid(_gu,_gv,indexing='ij'),-1).reshape(-1,2)
_sd=csg.poly2(_q,A3(GLASS)).reshape(len(_gu),len(_gv))
def sdg(u,v):return map_coordinates(_sd,[(np.clip(u,-13.5,13.5)+14)/_st,(np.clip(v,-10.5,10.5)+11)/_st],order=3,mode='nearest')
# ---- bulb: outline radius by angle
C0=(-.6,-.1);RIM=1.08
_o=A3(grow(GLASS,RIM))-A3(C0);_a=np.unwrap(np.arctan2(_o[:,1],_o[:,0]));_r=np.hypot(*_o.T);_i=np.argsort(_a%(2*np.pi));_ta=np.linspace(0,2*np.pi,720,endpoint=False)
_rr=np.interp(_ta,(_a%(2*np.pi))[_i],_r[_i],period=2*np.pi);_f=np.fft.rfft(_rr)[:40]*np.exp(-(np.arange(40)/17.)**2)
def Rad(t):
    o=np.full(t.shape,_f[0].real/720)
    for k in range(1,40):o+=2/720*(_f[k].real*np.cos(k*t)-_f[k].imag*np.sin(k*t))
    return o
DEP=9.7;D0=1.5
def bulb(u,v,d):
    e=np.maximum(d,0);e=e*e/(e+.8);cu=.02*e;cv=.085*e;x=u-C0[0]-cu;y=v-C0[1]-cv
    r=np.hypot(x,y);R=Rad(np.arctan2(y,x))
    R=R*(1-(.017+.028*ss(-x,0,7))*e*ss(-y/(r+1e-6),0,.9))+.30*ss(d,-.2,2.2)                                              # belly: widest a little ahead of the rim
    z=np.maximum(d-D0,0)/(DEP-D0)
    G=((r/R)**2.35+z**2.25+3e-5)**(1/2.25)
    return np.sqrt(r*r+np.maximum(d-D0,0)**2+.0036)*(1-1/G)
# ---- neck: oval sections square to the pivot axis; h above the seam: inboard edge, outboard edge, front edge, rear edge
FA,FB=4.40,2.05                                                         # half sizes of the oval at the seam
XI=curve([(-1,-2.04),(0,-2.05),(2,-2.06),(4,-1.95),(6,-1.44),(8,-.62),(10,.38),(12,1.4)])
XO=curve([(-1,2.05),(0,2.05),(1.2,2.04),(2.4,2.16),(3.6,2.7),(5,3.8),(7,4.9),(10,5.1),(12,5.0)])
YF=curve([(-1,-4.40),(0,-4.40),(2,-4.62),(4,-4.85),(6,-4.6),(8,-3.7),(10,-2.2),(12,-.8)])
YR=curve([(-1,5.08),(0,4.40),(1,3.74),(2,3.13),(3,2.62),(4.5,2.10),(6,1.80),(8,1.65),(12,1.5)])
EXPO=2.25
def neck(x,y,h):
    a,b,c,e=XI(h),XO(h),YF(h),YR(h);cx=(a+b)/2;cy=(c+e)/2
    X=x-cx;Y_=y-cy;q=EXPO+.8*ss(h,1,6);G=((np.abs(X)/((b-a)/2))**q+(np.abs(Y_)/((e-c)/2))**q+1e-6)**(1/q)
    f=np.sqrt(X*X+Y_*Y_+3e-4)*(1-1/G)
    return smax(f,h-10.4,2.5)
def coords(p):
    q=p-gc;s=p-pv;return q@gu,q@gv,.9-q@gn,s@xh,s[:,1],s@n_
def arch(x,d):
    "underside of the head beside the neck: one wide arch from the foot to the belly, high enough to lift the front screw with the head turned forward; closes towards the rim"
    t=np.sqrt((x-3.1)**2+2.5)-1.581
    return -2.2+(4.90-.64*t)*ss(d,.2,4.5)+1.3*ss(d,3.9,8.8)
def body(p,off=0,rim=0,kr=.95,q=0):
    """the skin moved in by off; the bulb ends at rim behind the front of the rim"""
    u,v,d,x,y,h=coords(p);B=bulb(u,v,d)
    # character line over the top front: the front panel sits a hair lower than the hood round the glass
    s,amp=line_at(p);B=B+amp*.14*ss(s,-.3,.3)*np.exp(-np.maximum(s,0)/2.4)
    B=smax(B,arch(x,d)-h,2.6)
    k=.3+2.3*ss(h,-.5,1.9+.6*ss(d,.3,3.3))
    a=np.maximum(sdg(u,v)-1.1,0);w=1-ss(h,-.3,3.6);lim=rim-d-a*a*(.22+.5*w)                 # flat front of the rim; sweeps rearward to the foot
    return smax(smin(smax(B,-.25-d,kr),neck(x,y,h),k)+off,lim,kr*(1-.75*(1-ss(h,0,2.2))*ss(a,0,1.2)))
def Outer(p):                                                          # solid body with the rolled rim and the recess for the glass
    return smax(body(p),-.6-coords(p)[5],.1)
def line_at(p):
    "distance from the character line, and how strong it is there"
    u,v,d=coords(p)[:3];t=np.degrees(np.arctan2(v-C0[1],u-C0[0]))
    return d-(3.1+2.6*(1-ss(t,12,50))+3.4*ss(t,100,138)),ss(t,14,50)*(1-ss(t,126,150))*ss(np.hypot(u-C0[0],v-C0[1]),.2,3.4)
def Cav(p):                                                            # what is hollow behind the paint
    u,v,d,x,y,h=coords(p);return smin(body(p,.2,.85,.3),smax(smax(sdg(u,v)-.55,.55-d,.05),d-1.5,.2),.2)
def LinO(p):
    u,v,d,x,y,h=coords(p);return smin(body(p,.12,.75,.2),smax(smax(sdg(u,v)-.68,.2-d,.05),d-1.4,.2),.2)
def LinI(p):
    u,v,d,x,y,h=coords(p);t=.3-.09*np.exp(-((x-4.3)/2)**2-((y+1.3)/1.5)**2-((h-3)/1)**2)      # lining a little thinner under the arm
    return smin(body(p,t,1.0,.4),smax(smax(sdg(u,v)-.35,.8-d,.1),d-1.6,.2),.45)
LO=A3((-3.2,-8.4,.6));HI=A3((22.8,5.6,15.2))
def grad(f,p,e=2e-3):
    g=np.empty_like(p)
    for i in range(3):
        o=np.zeros(3);o[i]=e;g[:,i]=(f(p+o)-f(p-o))/(2*e)
    return g
def pull(f,p,n=5,lim=.08):
    for _ in range(n):
        g=grad(f,p);w=f(p)[:,None]*g/np.maximum((g*g).sum(1),.05)[:,None];l=np.linalg.norm(w,axis=1)[:,None];p=p-w*np.minimum(1,lim/np.maximum(l,1e-9))
    return p
def surface(f,step,tris,first=.16,box=None,keep=None):
    """closed solid f<0 with even triangles lying exactly on f=0"""
    import pymeshlab as pm
    from skimage.measure import marching_cubes
    lo,hi=box or (LO,HI);n=np.ceil((hi-lo)/step).astype(int)+1
    q=np.stack(np.meshgrid(*[np.arange(k)*step for k in n],indexing='ij'),-1).reshape(-1,3)+lo;d=f(q).reshape(n)
    for a in range(3):
        for e in(0,-1):i=[slice(None)]*3;i[a]=e;d[tuple(i)]=np.maximum(d[tuple(i)],.02)
    v,t,_,_=marching_cubes(d,0,spacing=(step,)*3);v=pull(f,v+lo)
    s=pm.MeshSet();s.add_mesh(pm.Mesh(v,t[:,::-1]))
    s.meshing_isotropic_explicit_remeshing(iterations=6,targetlen=pm.PureValue(first),featuredeg=35)
    v=pull(f,s.current_mesh().vertex_matrix(),3);t=s.current_mesh().face_matrix()
    s=pm.MeshSet();s.add_mesh(pm.Mesh(v,t))
    if keep is not None:                                                # leave the fine triangles along the character line
        c=v[t].mean(1);l,a=keep(c);b=(np.abs(l)>.5)|(a<.03)|(coords(c)[1]<0);s=pm.MeshSet();s.add_mesh(pm.Mesh(v,t,f_scalar_array=b.astype('d')))
        s.compute_selection_by_condition_per_face(condselect='fq > 0.5');tris=tris-int((~b).sum())+0;print('fine triangles on the line',int((~b).sum()))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=tris,selected=keep is not None,qualitythr=.5,preservenormal=True,preservetopology=True,optimalplacement=True)
    v=pull(f,s.current_mesh().vertex_matrix(),4,.03);t=s.current_mesh().face_matrix()
    if (np.cross(v[t[:,1]],v[t[:,2]])*v[t[:,0]]).sum()<0:t=t[:,::-1]
    me=m3.Mesh64(v,t.astype('uint64'));me.merge();g=Man(me);assert not g.is_empty(),g.status()
    g=max(g.decompose(),key=lambda a:a.volume());print(f.__name__,g.num_tri(),'tris genus',g.genus(),'%.0fs'%(time.time()-T0));return g
def half(h0,up=True):                                                   # half space above / below the plane h0 over the seam
    c=pv+n_*(h0 if up else h0-60);return csg.rod(c,c+n_*60,60,8)
def true_normals(o,fs,eps=2e-3):
    "corner normals of the smooth skin straight from the function"
    me=o.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)+A3(o.location)
    cn=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3).astype('d')
    li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);fn=np.empty(len(me.polygons)*3,'f');me.polygons.foreach_get('normal',fn);fn=np.repeat(fn.reshape(-1,3),3,0)
    for f in fs:
        sg=1
        if isinstance(f,tuple):f,sg=f
        on=np.abs(f(v))<eps;g=grad(f,v)*sg;g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None];G=g[li];ok=on[li]&((G*fn).sum(1)>.8);cn[ok]=G[ok]
    me.normals_split_custom_set(cn.tolist());return o
def housing():
    out=surface(Outer,.15,15000,.13,keep=line_at);cav=surface(Cav,.2,5000,.25);lo=surface(LinO,.2,5000,.25);li=surface(LinI,.2,5200,.25)
    ab=half(.05);ring=lambda q,w:[tuple(g(a,b,w)) for a,b in q]
    G=A3(GLASS);T_=np.roll(G,-1,0)-np.roll(G,1,0);nn=np.c_[T_[:,1],-T_[:,0]];nn/=np.linalg.norm(nn,axis=1)[:,None];nn*=np.sign((nn*G).sum(1).mean())
    mouth=csg.loft([ring(G+nn*o,w) for o,w in((.55,-.45),(.55,.62),(.57,.70),(.62,.77),(.70,.83),(1.0,.97),(1.6,1.2))])   # opening with its small rolled edge
    lip=csg.loft([ring(G+nn*o,w) for o,w in((.45,-.5),(.45,.24),(.50,.30),(1.5,1.3))]);front=csg.rod(gc+gn*.30,gc+gn*30,40,8)      # black inner lip
    skin=csg.paint(csg.cut(out,[cav,mouth])^ab,'paint');lin=csg.paint(csg.cut(lo,[li,lip,front])^ab,'plastic')
    return csg.union([skin,lin])
# ---------------------------------------------------------------- base
def P(x,y,z):return pv*0+xh*x+yh*y+n_*z                                  # pad coordinates: along the door outboard, rearward, height
AX=float(xh@pv)                                                          # the pivot axis in pad coordinates
def oval(a,b,k=72,e=EXPO):
    t=np.arange(k)*2*math.pi/k;c,s=np.cos(t),np.sin(t);return np.c_[b*np.sign(c)*np.abs(c)**(2/e),a*np.sign(s)*np.abs(s)**(2/e)]
def ov(z,g=0,k=72):
    "outline of the collar at height z, moved in by g"
    t=z/HS;a=4.5+(FA-4.5)*t;b=2.1+(FB-2.1)*t;q=oval(a-g,b-g,k)
    return np.array([P(x+AX*t,y,z) for x,y in q])
def tube(prof,k=72):return csg.loft([ov(z,g,k) for z,g in prof])
def slot(y0,y1,r,z0,z1,x=0,n=28):
    return csg.hull(csg.rod(P(x,y0,z0),P(x,y0,z1),r,n),csg.rod(P(x,y1,z0),P(x,y1,z1),r,n))
GT=.15;SEAT=.62                                                         # gasket thickness, height of the screw seat
def base():
    W=.26;paintring=tube([(GT,.05),(GT+.05,0),(1.2,0),(HS-.07,0),(HS-.02,.02),(HS,.07)])-tube([(-.2,W),(HS+.2,W)])
    deck=HS-.32
    core=tube([(GT+.02,W-.04),(deck-.06,W-.04),(deck,W+.02)])-tube([(-.2,W+.09),(deck-.30,W+.09)])     # black cup, hollow from below
    fit=tube([(0,W+.02),(deck,W+.02)]);well=lambda s,r,a,b:slot(s*3.06,s*3.30,r,a,b)
    posts=[well(s,.88,GT+.10,deck-.1) for s in(-1,1)]+[csg.rod(P(AX*.5,0,GT+.1),P(AX,0,deck-.1),1.34,40)]
    ribs=[csg.hull(*[csg.rod(P(x*.8,s*y,GT+.12),P(x*.8,s*y,deck-.2),.055,8) for x,y in((0,1.2),(k,2.6))]) for s in(-1,1) for k in(-1.9,1.9)]+[csg.hull(csg.rod(P(-3,s*3.0,GT+.12),P(-3,s*3.0,deck-.2),.055,8),csg.rod(P(3,s*3.0,GT+.12),P(3,s*3.0,deck-.2),.055,8)) for s in(-1,1)]
    core=csg.union([core,csg.union(posts+ribs)^fit])
    core=csg.cut(core,[well(s,.74,SEAT-.10,HS+1) for s in(-1,1)]+[slot(-.12,.12,1.2,-.5,deck-.44,AX*.5),csg.rod(P(AX,0,0),P(AX,0,HS+1),.7,40)])
    core=csg.paint(core,'plastic')
    # metal: tie plate with the two raised screw seats, pivot plate with detents and the hollow spigot
    tie=(slot(-3.3,3.3,.92,GT+.02,SEAT-.10)^fit)-slot(-.12,.12,1.25,-.5,SEAT,AX*.5)
    ears=[tie]+[csg.rod(P(0,s*3.3,SEAT-.12),P(0,s*3.3,SEAT),.60,32) for s in(-1,1)]
    plate=csg.rev([(0,deck-.36),(1.62,deck-.36),(1.62,HS-.12),(1.56,HS-.06),(1.24,HS-.06),(1.15,HS+.03),(1.15,HS+3.88),(1.03,HS+4.0),(0,HS+4.0)],P(AX,0,0),n_,48)
    det=[]
    for i in range(3):
        a=math.radians(30+120*i);c=P(AX+1.40*math.cos(a),1.40*math.sin(a),0);det.append(csg.ball(c+n_*(HS-.12),.13,12))
    metal=csg.cut(csg.union(ears+[plate]+det),[csg.rod(P(AX,0,-1),P(AX,0,HS+5),.7,40)]+[csg.rod(P(0,s*3.3,-1),P(0,s*3.3,SEAT+1),.30,24) for s in(-1,1)])
    metal=csg.paint(metal,'diecast')
    core=csg.cut(core,[csg.rod(P(0,s*3.3,-1),P(0,s*3.3,SEAT+.5),.30,24) for s in(-1,1)])
    return csg.union([csg.paint(paintring,'paint'),core,metal])
def gasket():
    g=csg.loft([ov(0,-.05,64),ov(GT-.05,-.05,64),ov(GT,0,64)])
    return csg.cut(g,[csg.rod(P(0,s*3.3,-1),P(0,s*3.3,1),.36,24) for s in(-1,1)]+[csg.rod(P(0,0,-1),P(0,0,1),CABLE_D/2,40)])
def screw(s):
    q=lambda z:P(0,s*3.3,z)
    pr=[(0,SEAT),(.62,SEAT),(.65,SEAT+.03),(.65,SEAT+.07),(.61,SEAT+.10),(.46,SEAT+.10),(.46,SEAT+.20),(.42,SEAT+.30),(.33,SEAT+.375),(.18,SEAT+.415),(0,SEAT+.42)]
    head=csg.rev(pr,P(0,s*3.3,0),n_,24)
    c=[]
    for k in(0,1):
        up=xh if k else yh;R=lambda hw,z:[q(z)+up*a*hw+np.cross(n_,up)*b*.055 for a in(-1,1) for b in(-1,1)]
        c.append(Man.hull_points(np.array(R(.27,SEAT+.5)+R(.10,SEAT+.14))))
    L=SEAT+1.2;top=.12;k=8;pt=(L-top-.18)/k;pr=[(0,SEAT+.02),(.23,SEAT+.02),(.21,SEAT-top)]
    for i in range(k):z=SEAT-top-i*pt;pr+=[(.255,z-.42*pt),(.255,z-.55*pt),(.195,z-.97*pt)]
    pr+=[(.12,-1.2),(0,-1.2)]
    return csg.paint(csg.union([csg.cut(head,c),csg.rev(pr[::-1],P(0,s*3.3,0),n_,12)]),'steel')
def turned(g_,deg):                                                      # head turned forward about the pivot axis
    a=Matrix.Translation(PV)@Matrix.Rotation(-math.radians(deg),4,PA)@Matrix.Translation(-PV);return g_.transform(np.array(a)[:3])
def lifted(g_,l):return g_.translate(tuple(n_*l))
if __name__=='__main__':
    fresh();H_=housing();B_=base();G_=gasket();S_=[screw(-1),screw(1)]
    o=make('mirror_housing',H_,'paint',PV,40);true_normals(o,[Outer,(LinI,-1)],4e-3)
    make('mirror_base',B_,'paint',V((0,0,0)));make('mirror_base_gasket',G_,'rubber',V((0,0,0)))
    for nm,s,g_ in zip(('front','rear'),(-1,1),S_):make('mirror_screw_'+nm,g_,'steel',V(P(0,s*3.3,SEAT)))
    check();save('a')
    for s in OBS:print(s.name,'box',[tuple(round(c,2) for c in V(s.bound_box[i])+s.location) for i in(0,6)])
    p=turned(H_,75);print('turn test, outer end goes to y=%.1f'%p.bounding_box()[1])
    nosp=B_-csg.rod(pv+n_*.031,pv+n_*9,1.3,40)
    for a in(0,40,80):print('TURN',a,'housing x base %.5f cm3, x spigot %.5f'%((turned(H_,a)^nosp).volume(),(turned(H_,a)^B_).volume()))
    for a in(0,75):
        t=turned(H_,a);
        for nm,g_ in zip(('front','rear'),S_):
            need=HS+1.2+.1;hit=None
            for l in np.arange(.1,20,.1):
                if (lifted(g_,l)^t).volume()>1e-6 or (l>0 and (lifted(g_,l)^B_).volume()>1e-3):hit=l;break
            print(f'LIFT head {a} deg, {nm} screw: free for',('%.1f cm'%hit if hit else 'the whole 20 cm'),'- screw tip is above the base after %.1f'%need)
    print('screw x base %.5f %.5f, screw x gasket %.5f'%(*[(s^B_).volume() for s in S_],(S_[0]^G_).volume()),'gasket x base %.5f'%(G_^B_).volume(),'%.0fs'%(time.time()-T0))
    if 'fit' in sys.argv:
        for o in bring('b'):
            if o.type!='MESH':continue
            bpy.context.view_layer.update();me=o.data.copy();me.transform(o.matrix_world);tmp=bpy.data.objects.new('_t',me)
            try:q=csg.solid(tmp)
            except Exception as e:print('FIT',o.name,'not solid',e);continue
            bx=q.bounding_box();print('FIT %-26s box %s housing %.4f base %.4f gasket %.4f screws %.4f'%(o.name,[round(x,1) for x in bx],(q^H_).volume(),(q^B_).volume(),(q^G_).volume(),(q^(S_[0]+S_[1])).volume()))
    if 'pics' in sys.argv:
        O=WORK+'/a/';c=(9,0,7);nn=tuple(n_*30+A3((-3,0,1)))
        V1=dict(back=((24,62,16),c,24),front=((22,-60,24),c,24),top=((8,-22,62),(9,0,6),24),inboard=((-52,14,14),(6,0,7),24),outboard=((62,-30,16),c,24),under=((20,-50,-24),c,24),
            hero=((-14,-44,34),c,26),crease=((10,-34,40),(11,-1,12),16),rimt=((22,40,26),(14,3,12),13),rimc=((-2,34,20),(4,3,10),14),seam=((-22,-26,12),(1,0,4),16),seamr=((-14,34,10),(1,1,4),16),armpit=((16,-30,-6),(4,-1,3),18),
            basen=(nn,(0,0,1),22),fitb=((13,70,9),(9,0,7),21),inside=((8,40,16),(5,0,5),20),foldc=((-20,18,26),(0,0,2),16),fold=((-34,34,34),(0,-6,6),26),basec=((-12,-16,22),(0,0,2.4),18),baseu=((-10,14,-22),(0,0,1),18),basew=((3,24,16),(0,2,1.5),13))
        if 'gloss' in sys.argv:                                             # paint without the shared grain, to judge the shape alone
            m_=newmat('paintcheck',(120,24,30),.12,.2)
            for o in OBS:
                for i,x in enumerate(o.data.materials):
                    if x is MATS['paint']:o.data.materials[i]=MATS['paintcheck']
        ho=bpy.data.objects['mirror_housing'];keep=ho.matrix_world.copy()
        for k in [a for a in sys.argv if a in V1]:
            ho.matrix_world=Matrix.Translation(PV)@Matrix.Rotation(-math.radians(75),4,PA) if k.startswith('fold') else keep
            shot(O+k+'.jpg',*V1[k],w=800,h=640,samples=12,hide=(('mirror_housing',)+(('mirror_base_gasket',) if k=='baseu' else ())) if k.startswith('base') else ())
