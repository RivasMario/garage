"""Bumper beam and the small parts of the front bumper: beam, bolts, clips, screws, side markers, emblem, fog lamps. Writes /tmp/w/ext/beam.blend
Run: python3 /tmp/w/ext/x_beam.py      cm; x driver's side, y rearward, z up. Outer shape from nose.py, places from anchors.json."""
import sys;sys.path[:0]=['/tmp/w/ext','/tmp/w/ms_beam/model']
from base import *
import csg,nose
from csg import M,rod,union,paint,cs,place,rev
from mathutils.geometry import delaunay_2d_cdt
mat('paint',(88,87,97),.30,.6,coat=1);mat('amber',(214,98,10),.18,0,alpha=.95,coat=1);mat('lens',(150,155,160),.08,.1,alpha=.5,coat=1);mat('reflector',(205,207,210),.12,1);mat('emblem',(196,198,202),.14,1)
J=json.load(open('/tmp/w/ext/anchors.json'));PH=True;OUT='/tmp/w/ext/beam%s.blend'%('');O=[]
# length and height of the side marker's lens and of the emblem. Normal run: the brief's sizes. With the word photo: as measured through the cameras of the photos (cover's slot would have to be .4 larger than the lens)
MARK=(15.,3.8) if PH else (11.,3.2);EMB=(8.4,6.8) if PH else (8.6,5.6)
def places(pre):return [(np.array(J[k]['at']),np.array(J[k]['dir'])) for k in J if k.startswith(pre+'.')]
sst=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
CS=csg.m.CrossSection;RND=csg.m.JoinType.Round
def grow(c,d,seg=24):return c.offset(d,RND,2,seg)
def disc(x,y,r,seg=24):return CS.circle(r,seg).translate((x,y))
def rect(x0,y0,x1,y1):return cs([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def soft(c,r,seg=16):return grow(grow(c,-r,seg),r,seg)
def edge_dist(W,loops):
    """distance of points W from closed loops, and whether they are inside (even-odd)"""
    D=np.full(len(W),9e9);I=np.zeros(len(W),bool)
    for c in loops:
        a=np.array(c,float);b=np.roll(a,-1,0);e=b-a;w=W[:,None]-a[None];t=np.clip((w*e).sum(-1)/np.maximum((e*e).sum(-1),1e-18),0,1);D=np.minimum(D,np.linalg.norm(w-t[...,None]*e,axis=-1).min(1))
        y=W[:,1:2];x=((a[:,1]>y)!=(b[:,1]>y))&(W[:,:1]<a[:,0]+(y-a[:,1])*e[:,0]/np.where(e[:,1]==0,1e-18,e[:,1]));I^=x.sum(1)%2==1
    return D,I
def weighted(ob,ang=38):
    """corner normals: average of the faces round a vertex that lie within ang, weighted by area. Flats stay flat next to their rounded edges"""
    me=ob.data;n=len(me.polygons);N=np.empty(n*3);me.polygons.foreach_get('normal',N);N=N.reshape(-1,3);A=np.empty(n);me.polygons.foreach_get('area',A)
    st=np.empty(n,int);me.polygons.foreach_get('loop_start',st);tt=np.empty(n,int);me.polygons.foreach_get('loop_total',tt);vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi)
    fi=np.empty(len(vi),int)
    for a,b,i in zip(st,tt,range(n)):fi[a:a+b]=i
    at=[[] for _ in me.vertices]
    for l,v in enumerate(vi):at[v].append(l)
    out=np.empty((len(vi),3));c=math.cos(math.radians(ang))
    for ls in at:
        if not ls:continue
        f=fi[ls];nn=N[f];w=(nn@nn.T>c)*A[f][None];q=w@nn;out[ls]=q/np.maximum(np.linalg.norm(q,axis=1),1e-12)[:,None]
    me.polygons.foreach_set('use_smooth',[True]*n);me.normals_split_custom_set(out.tolist())
def add(name,g,m,ang=38,tol=1e-3):
    ob=csg.make(name,g.simplify(tol),m,lib.col,MATS,ang);weighted(ob,ang);O.append(ob);return ob
def dome(ob,p,d,pr,m,n):
    """see-through lens: one sheet, so one looks through a single layer. Its first ring is welded to the same points of the rim"""
    R=csg.basis(d);bm=bmesh.new();bm.from_mesh(ob.data);k=[x.name for x in ob.data.materials]
    if m not in k:ob.data.materials.append(MATS[m]);k.append(m)
    uv=bm.loops.layers.uv[0];rg=[[bm.verts.new((p+R@np.array((r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),h))).tolist()) for j in range(n)] for r,h in pr[:-1]];c=bm.verts.new((p+R@np.array((0,0,pr[-1][1]))).tolist());f=[]
    for a,b in zip(rg,rg[1:]):f+=[bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j])) for j in range(n)]
    f+=[bm.faces.new((rg[-1][j],rg[-1][(j+1)%n],c)) for j in range(n)]
    for x in f:
        x.material_index=k.index(m);x.smooth=True
        for l in x.loops:l[uv].uv=(l.vert.co.x*.2,l.vert.co.z*.2)
    bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v in rg[0] or (V(p+d*pr[0][1])-v.co).length<pr[0][0]+.05],dist=.01);bmesh.ops.triangulate(bm,faces=[x for x in bm.faces if len(x.verts)>3]);bm.to_mesh(ob.data);bm.free();weighted(ob,40)
def twin(ob):
    t=bpy.data.objects.new(ob.name+'_r',ob.data);t.scale=(-1,1,1);lib.col.objects.link(t);O.append(t)
# ------------------------------------------------------------------ beam
def front(x,z,d):
    """y of the face that lies d inside the bumper's skin, at x and z"""
    x,z,d=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(d,float));s=x.shape;x,z,d=x.ravel(),z.ravel(),d.ravel();X=x.copy();Z=z.copy();th=np.arcsin(np.clip(x/75,-1,1))
    for _ in range(25):
        for _ in range(3):q=nose.cover(th,Z);e=nose.cover(th+1e-4,Z);th=th-(q[:,0]-X)/((e[:,0]-q[:,0])/1e-4)
        n=nose.normal('cover',th,Z);p=nose.cover(th,Z)-d[:,None]*n;X=X+(x-p[:,0])*.8;Z=np.clip(Z+(z-p[:,2])*.8,-61,-15)
    return p[:,1].reshape(s)
WALL=.4;END=52.
top=lambda x:-27.-1.6*sst((abs(x)-31.5)/5.)                 # upper face: middle -27.0, over the brackets -28.6
bot=lambda x:-38.95+2.55*sst((abs(x)-34.)/4.)               # lower face: on the cover's flange -38.95, under the brackets -36.4
inside=lambda x:1.6-.65*sst((abs(x)-34.)/4.)                # distance to the skin; less at the ends, or the bolt at y -46.0 would stand in front of the beam
def rear(x):x=abs(x);return -46.+2.4*sst((x-33.)/5.)+5.2*np.clip((x-45.)/7,0,1)**1.6
def shell(xs,w,back):
    """solid through sections across the car, w inside the outer face; open side runs back"""
    xs=np.array(xs);a=abs(xs);e=np.clip((a-abs(xs).max()+.6)/.6,0,1) if a.max()>50 else 0*a;w=w+.55*(1-np.sqrt(1-e*e*.99));zt=top(xs)-w;zb=bot(xs)+w;r=np.where(a>38,.75,1.1)-(.3 if back else 0);nz=9;nc=5
    t=np.linspace(0,1,nz);z=zt[:,None]-r[:,None]-t[None]*(zt-zb-2*r)[:,None];Yf=front(xs[:,None],z,(inside(xs)+w)[:,None]);yt=front(xs,zt,inside(xs)+w);yb=front(xs,zb,inside(xs)+w);R=[]
    for i,x in enumerate(xs):
        yr=rear(x)+back
        def corner(a0,c,b0):return [(1-s)**2*np.array(a0)+2*s*(1-s)*np.array(c)+s*s*np.array(b0) for s in np.linspace(0,1,nc)]
        ct=corner((min(yt[i]+r[i],yr-.05),zt[i]),(yt[i],zt[i]),(Yf[i,0],z[i,0]));cb=corner((Yf[i,-1],z[i,-1]),(yb[i],zb[i]),(min(yb[i]+r[i],yr-.05),zb[i]))
        p=[(yr,zt[i])]+ct+[(y,q) for y,q in zip(Yf[i,1:-1],z[i,1:-1])]+cb+[(yr,zb[i])];R.append([(x,*q) for q in p])
    return csg.loft(R)
def slab(x0,x1,y0,y1,z0,z1,r=.4):return prism_z(rect(x0,y0,x1,y1),z0,z1,r)
def prism_z(pg,z0,z1,r=0):
    return (soft(pg,r) if r else pg).extrude(z1-z0).translate((0,0,z0))
def beam():
    h=np.r_[0:32:2.,32:39:.7,39:45:1.5,45:51.:1.,51.4,51.6,51.78,51.9,51.97,END];xs=np.r_[-h[:0:-1],h];hi=np.r_[0:32:2.,32:39:.7,39:45:1.5,45:51.:1.,51.,51.2,51.38,51.5,51.57,END-WALL];xi=np.r_[-hi[:0:-1],hi]
    g=shell(xs,0,0);cav=shell(xi,WALL,2.)
    for x in(-19,0,19):                                     # the three grooves of the top: open to the front, round at the rear, same wall below them
        o=lambda q:disc(x,-49,1.0+q)+rect(x-1.0-q,-62,x+1.0+q,-49)
        g=g-prism_z(o(0),-27.75,-20);cav=cav-prism_z(o(WALL),-27.75-WALL,-20)
    for s in(-1,1):                                         # a low step on each side of the middle, beside the slope to the ends
        o=lambda q:rect(min(s*(27.2-q),s*(30.4+q)),-62,max(s*(27.2-q),s*(30.4+q)),-40)
        g=g-prism_z(o(0),-27.4,-20);cav=cav-prism_z(o(WALL),-27.4-WALL,-20)
    g=g-cav;ribs=[]
    for x in(-31.6,-23,-9.5,9.5,23,31.6,-47.6,47.6):        # stiffening webs, set back from the open side
        b=M.cube((.3,30,30),True).translate((x,rear(x)-1.0-15,-33));ribs.append(b^shell([x-.4,x-.2,x+.2,x+.4],.1,0))
    for p,d in places('bumper_grille_bolts'):ribs.append(rod(p+(0,0,.2),p+(0,0,1.5),.75,16))                     # bosses the bolts go into
    g=union([g]+ribs);c=[]
    for p,d in places('bumper_grille_bolts'):c.append(rod(p-(0,0,1),p+(0,0,3),.27,12))
    for p,d in places('bumper_grille_clips'):c.append(rod(p-(0,0,1),p+(0,0,1),.42,14))
    for p,d in places('beam_bolts.top')+places('beam_bolts.bottom'):c.append(rod(p-d,p+d,.47,16))
    for s in(-1,1):
        q=soft(rect(-2.4,-1.5,2.4,1.5),.5)                # window in the front face
        c.append(place(q.extrude(12),(s*35.4,-60,-32.6),(0,1,0),(1,0,0)))
        for x,z in((31.4,-36.8),(39.4,-34.6)):c.append(rod((s*x,-62,z),(s*x,-49.,z),.32,10))                          # small locating holes beside the window
        c.append(rod((s*35.2,-46.,-31),(s*35.2,-46.,-24),.35,12))
    g=csg.cut(g,c);g=max(g.decompose(),key=lambda q:q.volume());add('bumper_beam',g,'plastic',30,4e-3)
# ------------------------------------------------------------------ fasteners
def screw(p,d,h0,rs,L,rh,af,hh,seg=12,turns=4,tip=False,flange=.13,m='zinc'):
    """flange screw: head seated h0 out from p along d, shank to L behind the seat. rs shank, rh flange, af hexagon corner radius, hh its height"""
    s=p+d*h0;R=rs;pr=[(0,-L)]+([(rs*.25,-L)] if tip else [(rs*.72,-L)]);a=-L+(.45 if tip else .12);b=-.35*L;k=turns
    for i in range(k):q=(b-a)/k;pr+=[(R*.84,a+q*i),(R,a+q*(i+.5))]
    pr+=[(R*.84,b),(R*.95,b+.05),(R*.95,.02),(rh,.0),(rh,flange*.55),(rh*.9,flange),(af*.8,flange*1.15),(0,flange*1.15)]
    if tip:pr=[(0,-L),(R*.25,-L),(R,-.72*L),(R*.8,-.58*L),(R,-.46*L),(R*.86,-.32*L),(R*.86,.02),(rh,0),(rh,flange*.6),(rh*.88,flange),(0,flange*1.1)]
    x=rev(pr,s,d,seg);t=flange*.8
    hx=[(af,t),(af,hh-.09*af),(af*.84,hh),(af*.5,hh),(af*.42,hh-.12*af),(0,hh-.12*af)] if not tip else [(af,t),(af,hh-.09*af),(af*.84,hh),(0,hh)]
    return paint(union([x,rev([(0,t)]+hx,s,d,6)]),m)
def fasteners():
    B=places('beam_bolts.top')+places('beam_bolts.bottom')
    add('bumper_beam_bolts',union([screw(p,d,.4,.4,2.3,.86,.66,.72,10,3) for p,d in B]),'zinc')
    add('bumper_ear_bolts',union([screw(p,d,.3,.3,2.0,.78,.55,.62,10,2) for p,d in places('bumper_ear_bolts')]),'zinc')
    add('bumper_grille_bolts',union([screw(p,d,.3,.3,1.7,.78,.55,.62,10,2) for p,d in places('bumper_grille_bolts')]),'zinc')
    G=[]
    for p,d in places('bumper_grille_clips'):              # square plate with a folded tab, split pin with a barb
        s=p+d*.3;pl=soft(rect(-1.1,-.8,1.1,.8),.25,12)
        a=pl.extrude(.2).translate((s[0],s[1],s[2]-.2));t=M.cube((1.5,.18,.75),True).translate((s[0],s[1]+.68,s[2]-.5))
        pin=rev([(0,-1.75),(.18,-1.75),(.44,-.95),(.44,-.8),(.33,-.68),(.36,.05),(0,.05)],s,d,12)-M.cube((.12,2,1.05),True).translate((s[0],s[1],s[2]+1.35));G.append(paint(union([a,t,pin]),'dark'))
    add('bumper_grille_clips',union(G),'dark')
    add('bumper_lip_screws',union([screw(p,d,.3,.24,1.5,.62,.42,.46,8,2,True,.1) for p,d in places('bumper_lip_screws')]),'zinc')
    add('bumper_under_screws',union([screw(p,d,.3,.24,1.5,.62,.42,.46,8,2,True,.1) for p,d in places('bumper_under_screws')]),'zinc')
    add('bumper_side_screws',union([screw(p,d,.0,.24,1.4,.6,.42,.42,8,2,True,.1) for p,d in places('bumper_side_screws')]),'zinc')
    A=[]
    ar=nose.curve('arch');tg=np.gradient(ar,axis=0)
    for p,d in places('bumper_arch_clips'):
        t=tg[abs(ar[:,2]-p[2]).argmin()].copy();d=np.cross((1,0,0),t);d*=np.sign(d[1])/np.linalg.norm(d)       # the flange runs along the arch and inward, so it leans with the arch
        # push rivet: domed head, centre pin, barbed foot
        A.append(paint(rev([(0,-1.5),(.16,-1.5),(.38,-.85),(.33,.0),(.85,.0),(.83,.1),(.45,.25),(.38,.18),(0,.27)],p,d,10),'dark'))
    add('bumper_arch_clips',union(A),'dark')
# ------------------------------------------------------------------ side marker
def on_skin(name,o,n,u,v):
    """(a, b, h) -> the skin point under o+a*u+b*v, h out along the skin's own normal"""
    def f(q):
        q=np.asarray(q,float);p=o+q[:,:1]*u+q[:,1:2]*v;th,z=nose.where(p);return nose.skin(name,th,z)+q[:,2:]*nose.normal(name,th,z)
    return f
def rrect(a,b,r,seg=9):return np.array([(sx*(a-r)+r*math.cos(t),sy*(b-r)+r*math.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in np.linspace(t0*math.pi/2,(t0+1)*math.pi/2,seg)])
def bun(a,b,r,lv):return csg.loft([np.c_[rrect(a-i,b-i,max(r-i,.05)),np.full(36,h)] for i,h in lv])
def marker():
    A,B=MARK[0]/2,MARK[1]/2;kx,ky=A/5.5,B/1.6
    p=nose.P['M'];th,z=nose.where(p);n=nose.normal('cover',th,z);u=np.cross((0,0,1),n);u/=np.linalg.norm(u);v=np.cross(n,u);sg=1 if u[1]<0 else -1       # a runs sg*forward
    g=bun(A,B,B-.15,[(0,-.3),(0,.12),(.04,.22),(.12,.305),(.24,.35)])
    fr=lambda a:a*sg
    def box(a0,a1,b0,b1,h0,h1):return M.cube((abs(a1-a0)*kx,(b1-b0)*ky,h1-h0)).translate((min(fr(a0),fr(a1))*kx,b0*ky,h0))
    # seen on the photo: the front half carries the reflex reflector, the rear half is the clear part over the bulb, a small block between
    g=g-(box(-3.7,.1,-1.02,1.02,.30,1)-box(-1.35,.3,-.42,.42,.2,1))
    g=g-union([box(a,a+.05,-1.05,1.05,.32,1) for a in np.arange(.5,3.75,.27)])
    for s in(-1,1):g=g-rod((s*(A-.95),0,.12),(s*(A-.95),0,1),.36,14)
    g=paint(g.refine_to_length(2.8),'amber')
    sc=[paint(union([rod((s*(A-.95),0,.05),(s*(A-.95),0,.2),.29,12)])-M.cube((.5,.09,.2),True).translate((s*(A-.95),0,.22)),'dark') for s in(-1,1)]
    hs=paint(bun(A-.4,B-.3,B-.4,[(0,-2.),(0,-.25)]).refine_to_length(3),'plastic')
    lug=[paint(bun(A+.6,B+.45,B+.3,[(0,-.88),(0,-.7)]).refine_to_length(3),'plastic')]                 # base plate, lies on the rear edge of the slot's flange and closes the gap round the lens
    soc=paint(rod((fr(-1.8)*kx,0,-2.9),(fr(-1.8)*kx,0,-1.9),.8,14),'plastic')
    g=union([g,hs,soc]+lug+sc).simplify(1e-3).warp_batch(on_skin('cover',p,n,u,v));ob=add('side_marker',g,'amber',34,1e-3);twin(ob)
# ------------------------------------------------------------------ emblem
def emblem():
    kx,ky=EMB[0]/8.6,EMB[1]/5.6;sc=lambda q:[(x*kx,y*ky) for x,y in q];o=nose.P['J'];n=nose.normal('cover',0.,o[2]);u=np.array((1.,0,0));v=np.cross(n,u);v*=np.sign(v[2])
    t=np.linspace(0,2*math.pi,72,endpoint=False)
    def oval(a,bt,bb,e):c,s=np.cos(t),np.sin(t);return cs(np.c_[a*kx*np.sign(c)*abs(c)**(2/e),np.where(s>0,bt,bb)*ky*np.sign(s)*abs(s)**(2/e)])
    full=oval(4.3,2.8,2.8,2.25);ring=full-oval(3.24,2.28,2.16,2.3)
    up=[(0,-.12),(.3,.32),(.75,.78),(1.63,1.24),(2.3,1.48),(2.85,1.62),(3.4,1.95)];lo=[(3.6,.6),(3.23,.52),(2.5,.42),(1.63,.22),(.75,-.18),(.31,-.56),(0,-1.1)]
    sm=lambda q:[tuple(x)[:2] for x in csg.spline([(*a,0) for a in q],4)]
    half=sm(sc(up))+sm(sc(lo));wing=grow(cs(half)+cs([(-x,y) for x,y in half]),.01)
    S=grow(grow(ring+(wing^grow(full,-.1)),.05),-.05).simplify(.006);LP=S.to_polygons()
    prof=[(0,.16),(.05,.25),(.13,.33),(.26,.39)]                                        # rounded shoulder: distance from the edge, height
    P=[];E=[];own=[]
    for d,h in prof:
        for c in(grow(S,-d,12).simplify(.008) if d else S).to_polygons():
            c=np.array(c);b=len(P);pt=[]
            for a,e in zip(c,np.roll(c,-1,0)):k=max(1,int(np.ceil(np.linalg.norm(e-a)/.75)));pt+=[tuple(a+(e-a)*i/k) for i in range(k)]
            P+=pt;E+=[(b+i,b+(i+1)%len(pt)) for i in range(len(pt))]
    r=delaunay_2d_cdt([V(p) for p in P],E,[],0,1e-5);W=np.array([tuple(p) for p in r[0]]);F=[tuple(f) for f in r[2]]
    ok=edge_dist(np.array([W[list(f)].mean(0) for f in F]),LP)[1];F=[f for f,k in zip(F,ok) if k]
    x2=lambda a,b:a[0]*b[1]-a[1]*b[0];F=[f if x2(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])>0 else f[::-1] for f in F]
    D=edge_dist(W,LP)[0];H=np.interp(D,*zip(*prof))
    e={};[e.__setitem__((f[i],f[(i+1)%3]),1) for f in F for i in range(3)];B=[k for k in e if (k[1],k[0]) not in e]
    k=len(W);vs=np.r_[np.c_[W,H],np.c_[W,np.full(k,-.03)]];fs=F+[tuple(k+i for i in f[::-1]) for f in F]+[(a+k,b+k,b) for a,b in B]+[(a+k,b,a) for a,b in B]
    g=M(csg.m.Mesh64(vs.astype(float),np.array(fs).astype('uint64')));assert not g.is_empty(),g.status()
    if g.volume()<0:raise SystemExit('emblem inside out')
    g=g.warp_batch(on_skin('cover',o,n,u,v));add('front_emblem',g,'emblem',50,2e-3)
# ------------------------------------------------------------------ fog lamp, axis pointing forward
def fog():
    p=np.array((54.5,-36.2,-47.));d=np.array((0.,-1,0));N=36;r=lambda q,n=N:rev(q,p,d,n)
    hs=r([(0,-5.7),(1.9,-5.7),(2.6,-5.5),(3.3,-5.0),(4.2,-3.9),(4.6,-1.6),(4.65,-.3),(5.2,-.3),(5.2,0),(4.6,0),(4.6,.32),(4.54,.38),(4.3,.38),(4.2,-.6),(3.6,-3.0),(2.3,-4.7),(0,-5.0)])
    bowl=[(0,-4.9),(1.5,-4.65),(3.05,-3.3),(3.7,-1.9),(4.08,-.5),(4.2,.05)]
    rf=r([(a+.12,b-.12) if a else (a,b-.15) for a,b in bowl[:-1]][::-1][::-1]+[(4.27,.05)]+bowl[::-1])
    k=[(4.3*math.sin(t),.38+1.0*math.cos(t)) for t in np.linspace(math.pi/2,0,8)]
    sh=r([(0,-1.35),(1.0,-1.35),(1.15,-1.5),(1.2,-2.7),(0,-2.7)],20)       # cap in front of the bulb
    legs=[rod(p+d*-2.2+np.array((s*1.1,0,0)),p+d*-3.4+np.array((s*3.3,0,0)),.09,6) for s in(-1,1)]
    bulb=r([(0,-5),(.45,-5),(.45,-2.6),(.25,-2.2),(0,-2.1)],12)
    con=[M.cube((2.0,1.4,2.0),True).translate((54.5,-32.4,-50.7)),M.cube((.7,.3,1.2),True).translate((54.5,-31.6,-51.2))]
    fins=[M.cube((.22,3.6,1.),True).translate((0,0,4.0)).rotate((0,a,0)).translate((54.5,-33.2,-47)) for a in range(45,360,90)];fins=[union(fins)^r([(0,-5.6),(2.9,-5.6),(3.6,-5.1),(4.5,-4.0),(4.9,-1.6),(4.9,-.2),(0,-.2)])]
    lug=[place(cs([(4.4,-.7),(5.0,-.7),(5.0,.7),(4.4,.7)]).extrude(1.6),p-d*1.8,d,(math.cos(a),0,math.sin(a))) for a in(math.pi/2,-math.pi/2)]
    body=paint(union([hs]+con+fins+lug)-r([(0,-4.9),(1.55,-4.7),(3.1,-3.35),(3.75,-1.9),(4.13,-.5),(4.21,.05),(4.21,2),(0,2)]),'plastic')
    g=union([body,paint(rf,'reflector'),paint(bulb,'glass'),paint(union([sh]+legs),'reflector')]);ob=add('fog_lamp',g,'plastic',36,3e-3);dome(ob,p,d,k,'lens',N);twin(ob)
if __name__=='__main__':
    for f in(beam,fasteners,marker,emblem,fog):f()
    tot=0
    for o in O:
        q=np.array([o.matrix_world@v.co if o.name[-2:]!='_r' else V((-v.co.x,v.co.y,v.co.z)) for v in o.data.vertices]);t=sum(len(p.vertices)-2 for p in o.data.polygons);tot+=t*(o.name!='bumper_beam')
        print(f'{o.name:22s}{t:6d}',q.min(0).round(2),q.max(0).round(2),[m.name for m in o.data.materials])
    print('small parts together',tot);bpy.data.libraries.write(OUT,set(O),fake_user=True,compress=True)
