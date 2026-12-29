from x_common import *
import json
from scipy.spatial import Delaunay
IX=INNER_X
mat('d_film',(150,162,166),.3,0,alpha=.11);mat('d_pad',(72,72,69),.85,0,'rubber',.5,uvs=.3);mat('d_mesh',(24,25,27),.6,0,'weave',1.6,uvs=1.1);mat('d_cone',(38,38,40),.8,0,'rubber',.4,uvs=.4);mat('d_mold',(38,39,42),.6,0,'rubber',.5,uvs=.14)

J=json.load(open(H+'/door_holes.json'));at=lambda n:tuple(J[n]['at'])
HY,HZ=120.5,-7.5                       # middle of the inner handle
CREASE=-11.4;UP=4.4;SPY,SPZ=97.8,-33.0;DSP=2.8;CUPY=113.6;CUPX=63.35;NICHE=4.5;LOCKNUT=(180.5,-8.9)   # NICHE: hollow in the wall round the cup's mouth. LOCKNUT: stud nut of the locking job, stands to x 67.85
OUT=(-1,0,0)
za=lambda y:-30.2-(178-y)*.02           # top of the armrest ledge
TOL={}
_add=add
def add(name,g,mt,ang=36,origin=None,tol=.01):return _add(name,g.simplify(tol) if tol else g,mt,ang,origin)
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def pr(yz,x0,x1,bev=0):
    "outline in (y,z), from x0 (outboard) to x1 (inboard)"
    return C.prism([(y,-z) for y,z in yz],x0-x1,(x0,0,0),(-1,0,0),(0,1,0),bev)
def rr(w,h,r,y=0,z=0,n=6):return [(a+y,b+z) for a,b in rrect(w,h,r,n)]
def box3(x0,x1,y0,y1,z0,z1):return C.M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def screw(p,d,L=1.8,R=.48,r=.2,mt='steel',pitch=.55):
    "cross-head tapping screw, underside of the head at p, d points out of the head"
    p=np.array(p,float);d=np.array(d,float);q=lambda h:p+d*h;b=C.basis(d)
    hd=C.rev([(0,0),(R,0),(R,.07),(R*.8,.24),(0,.31)],p,d,14)
    for k in(0,1):hd=hd-C.place(C.M.cube((R*1.05,.1,.4),True).translate((0,0,.33)),q(0),d,b[:,k])
    n=int(L/pitch);pts=[(0,.02),(r*.75,.02)];
    for i in range(n):h=-L*i/n;s=L/n;w=1 if i<n-3 else (n-i)/3.6;pts+=[(r*.7*w,h-.05*s),(r*w,h-.5*s)]
    pts+=[(0,-L)];return C.paint(C.union([hd,C.rev([(a,b) for a,b in pts[::-1]],p,d,6)]),mt)
# ================================================================ main panel
SIDE=[(96.8,1.5),(94.6,-2.8),(91.4,-10),(89.2,-18),(88.1,-26),(88.0,-33),(88.7,-39.5),(91.0,-44.6),(95.5,-47.3),(104,-48.3),(120,-48.9),(136,-49.4),(150,-49.2),(160.5,-48.5),(169.5,-45.6),(176.4,-40),(181.0,-32),(184,-22),(185.7,-12),(186.7,-4),(187.0,1.5)]
sd=C.spline([(a,b,0) for a,b in SIDE],12)[:,:2]
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sd,axis=0),axis=1))]
def along(st):
    s=np.linspace(0,L[-1],int(L[-1]/st)+1);return np.c_[np.interp(s,L,sd[:,0]),np.interp(s,L,sd[:,1])]
def dist(q,pl):
    o=np.full(len(q),1e9)
    for a,b in zip(pl[:-1],pl[1:]):
        d=b-a;t=np.clip(((q-a)@d)/(d@d),0,1);o=np.minimum(o,np.linalg.norm(q-a-t[:,None]*d,axis=1))
    return o
cr2=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
def inside(q,pg):
    c=np.zeros(len(q),bool);a=pg;b=np.roll(pg,-1,0)
    for (y0,z0),(y1,z1) in zip(a,b):
        k=(z0>q[:,1])!=(z1>q[:,1]);
        if k.any():c^=k&(q[:,0]<(y1-y0)*(q[:,1]-z0)/((z1-z0) or 1e-9)+y0)
    return c
PATCH=C.spline([(98.8,1.6,0),(99.3,-5,0),(99.0,-11.4,0),(97.2,-17,0),(93.6,-21.4,0),(87.6,-24.2,0)],6)[:,:2]   # front corner piece
pcy=lambda z:np.interp(-np.asarray(z),-PATCH[:,1],PATCH[:,0])
coarse=along(1.6)
def D(q):
    "how far the face of the trim stands into the cabin from the inner panel"
    y,z=q[:,0],q[:,1]
    roll=(UP-1.5*ss(104.6,99.0,y))*np.sqrt(np.clip(1-(np.maximum(z+3.8,0)/5.32)**2,1e-4,1))
    f=ss(121,107,y);mid=2.2+(DSP-2.2)*f
    # hollow for the hand behind the grab handle
    a,b=np.array((116.5,-15.5)),np.array((122,-28.5));d=b-a;t=np.clip(((q-a)@d)/(d@d),0,1);w=np.linalg.norm(q-a-t[:,None]*d,axis=1)
    mid=mid-.32*np.exp(-(w/2.6)**2)*(1-f*.4)
    w=ss(3.4,2.3,np.hypot(y-at('trim_screw_1')[1],z-at('trim_screw_1')[2]));mid=mid*(1-w)+2.2*w
    k=za(y)-z;low=6.3-.55*np.clip(1-k/.55,0,1)**2-2.9*ss(2.5,15.5,k);g=ss(120,110.2,y);e=ss(182.3,178.2,y)
    lowm=2.6+(low-2.6)*e;low=lowm*(1-g)+mid*g
    v=np.where(z>CREASE,roll,np.where(k>0,low,mid))
    zt_c=za(CUPY);dn=IX-CUPX-np.sqrt(np.maximum(NICHE**2-(y-CUPY)**2,0));q_=(z>za(y))&(np.abs(y-CUPY)<NICHE)
    v=np.where(q_,v-np.maximum(v-dn,0)*ss(zt_c+9,zt_c+.7,z),v)
    # front corner piece: lower, flat, runs out into the speaker's face
    c=ss(-.12,.12,pcy(z)-y);v=np.where(z>-24.6,v*(1-c)+c*np.minimum(v-.12,DSP-.12),v)
    s=dist(q,coarse);R=2.3;u=np.clip(s/R,0,1);v=.35+(v-.35)*np.sqrt(np.clip(1-(1-u)**2,0,1))
    return np.where(z>1.49,.02,np.maximum(np.where(z>-3.8,np.minimum(v,roll),v),.02))
def er(q,t=.27):
    d=D(q)-t
    for k in range(12):
        a=k*math.pi/6;d=np.minimum(d,D(q+t*np.array((math.cos(a),math.sin(a)))))
    d=np.where((dist(q,coarse)<t)|~inside(q,np.r_[along(1.6)]),-.6,d);return np.maximum(d,-.6)
def sheet(back=False):
    o=along(2.4 if back else 1.9);n=np.gradient(o,axis=0);n/=np.linalg.norm(n,axis=1)[:,None];nn=np.c_[-n[:,1],n[:,0]];
    if not inside(o[40:41]+nn[40:41]*.5,o)[0]:nn=-nn
    pg=o;P=[o]
    for d in((.27,.6,1.4) if back else (.12,.45,1.2,2.3)):
        k=slice(None) if d<1 else slice(None,None,1);r=(o+nn*d)[k];r=r[r[:,1]<1.45];r=r[inside(r,pg)];r=r[dist(r,o)>d*.96];P.append(r)
    lim=1.9 if back else 3.0
    ys=np.r_[np.arange(90,107,2.2 if back else 1.7),np.arange(107,123.1,2.0 if back else 1.6),np.arange(126,176,6 if back else 5),np.arange(177,185,1.6 if back else 1.3)];yt_=ys if back else np.unique(np.r_[ys,np.arange(126,186,2.5),np.arange(98.5,107,1.7)])
    zt_=[1.5,1.38,1.1,.6,-.2]
    if back:up,lo=CREASE+.27,.27
    else:up,lo=CREASE,0
    zs=[-1.2,-2.4,-3.8,-7.5,-10.2,up+.02,up-.02,-13.5,-15.5,-18,-20.5,-23,-25.5,-28]
    G=[(y,z) for y in yt_ for z in zt_ if y>98]+[(y,z) for y in ys for z in zs]+[(y,za(y)-lo+k) for y in ys for k in(.9,.03,-.03,-.2,-.42,-.7,-1.8,-4,-6.6,-9.2,-11.8,-14.4,-16.8)]
    lo_=.27 if back else 0
    G=[q for q in G if not(abs(q[0]-CUPY)<4.3 and .5<q[1]-za(q[0])<9.5)]
    G+=[(y,za(y)-lo_+k) for y in CUPY+np.linspace(-4.1,4.1,8 if back else 12) for k in((.03,-.03,.9,3,6,9.3) if back else (.03,-.03,.7,2.2,4,6,8,9.6))]
    G=np.array(G);G=G[inside(G,pg)];G=G[(dist(G,o)>lim)|(G[:,1]>1.3)];G=G[dist(G,PATCH)>.55]
    pc=C.spline([(a,b,0) for a,b in PATCH],1)[:,:2];tn=np.gradient(pc,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];tn=np.c_[-tn[:,1],tn[:,0]]
    for k in(-.13,-.05,.05,.13):
        r=pc+tn*k;P.append(r[inside(r,pg)&(r[:,1]<1.4)])
    G=G[G[:,0]<186.3]
    # the roll's lower edge runs square out to the rear edge of the trim
    ye=sd[np.argmin(np.hypot(sd[:,0]-185.7,sd[:,1]-CREASE)),0]
    P=[p_[~((np.abs(p_[:,1]-CREASE)<.55)&(p_[:,0]>175.2))] if i else p_ for i,p_ in enumerate(P)]
    G=G[~((np.abs(G[:,1]-CREASE)<.55)&(G[:,0]>175.2))]
    P.append(np.array([(ye-d,up+k) for d in(.12,.3,.6,1.0,1.5,2.0,2.6,3.6,5.6,8,10.3) for k in(-.02,.02)]))
    q=np.unique(np.round(np.vstack(P+[G]),3),axis=0)
    t=Delaunay(q).simplices;c=q[t].mean(1);a=np.abs(cr2(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]));t=t[inside(c,pg)&(a>1e-5)]
    x=IX-(er(q) if back else D(q));xb=IX+(6 if back else 0)
    N=len(q);v=np.vstack([np.c_[x,q],np.c_[np.full(N,xb),q]])
    s=cr2(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]])<0;t[s]=t[s][:,::-1]
    E={}
    for a,b,c in t:
        for i,j in((a,b),(b,c),(c,a)):E[(i,j)]=1
    f=[(a,c,b) for a,b,c in t]+[(a+N,b+N,c+N) for a,b,c in t]
    for i,j in E:
        if (j,i) not in E:f+=[(i,j,j+N),(i,j+N,i+N)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    m_=C.m.Mesh64(v.astype('d'),f.astype('uint64'));g=C.M(m_);assert not g.is_empty(),g.status();return g
F=sheet().simplify(.02);B=sheet(True).simplify(.045);B=B^F.translate((.2,0,0)).__add__(C.M.cube((8,140,80)).translate((69.1,70,-60)));B=B.simplify(.03);print('F',F.num_tri(),'B',B.num_tri())
CL=[(f'clip_{i}',at(f'clip_{i}')) for i in range(1,99) if f'clip_{i}' in J]
S1,S2=at('trim_screw_1'),at('trim_screw_2')
FH=IX-UP                                   # x of the upper roll's flat face
ZL=lambda y:za(y)
# solid stuff added inside the hollow, cut to the panel's outer form
ins=[]
for n,(x,y,z) in CL:ins.append(C.X(68.76,63,y,z,1.15,12)-box3(67.9,68.56,y-.86,y+.86,z-2,z+.86))
ins+=[C.X(69,60,S1[1],S1[2],.8,18)]
for y in np.arange(126,176,8.):                 # ribs under the ledge
    ins.append(box3(62.5,66.2,y-.07,y+.07,za(y)-3.2,za(y)-.1))
ins+=[box3(65,68.2,y-.07,y+.07,-9.5,1.2) for y in(110.8,130.2,137,154.6,166,176.6)]
ins=[C.union(ins)^F]
body=C.cut(F,[B]);
lipy=(106.6,186.9)
lip=C.prism([(y_,x_) for x_,y_ in [(69,1.2),(70.7,1.2),(70.86,1.32),(70.7,1.45),(69,1.46),(68.6,1.33),(68.4,1.1),(68.6,.95)]],lipy[1]-lipy[0],(0,lipy[0],0),(0,1,0),(0,0,1))
body=C.union([body,lip]+ins)
# tabs B: through the slots of the inner panel, hooked down behind it
tb=[]
for i in(1,2,3):
    x,y,z=at(f'tab_{i}');w=.85
    tb+=[box3(66.3,69.75,y-w,y+w,z+.02,z+.22),C.hull(box3(69.22,69.75,y-w,y+w,z+.02,z+.2),box3(69.22,69.34,y-w,y+w,z-.55,z)),C.hull(box3(66.2,66.5,y-w,y+w,z-.6,z+.9),box3(65.2,65.3,y-w,y+w,z-1.4,z+1.6)) ,box3(66.4,68.7,y-.08,y+.08,z-.7,z+.1)]
tabs=C.union(tb)
# cup: outer bulge of the trim round the holder
ZT=ZL(CUPY);ZB=-41.6
bulge=C.union([C.Z(ZT,-40.7,CUPX,CUPY,4.45,32,4.04),C.Z(-40.7,-41.15,CUPX,CUPY,4.04,32,3.82)])
bulge=bulge^box3(50,69,90,130,-45,ZT)
hole=C.union([C.Z(ZT+.01,-41,CUPX,CUPY,4.17,32,3.73)^box3(50,80,90,130,-40.3,0),C.Z(-40.2,-41.35,CUPX,CUPY,3.70,32,3.655),C.Z(ZT-.005,ZT+.42,CUPX,CUPY,4.48,32)])
trim=C.union([body,bulge])
cuts=[hole,C.X(70,63.4,S2[1],S2[2],.95,18)]+[C.X(70,67.9,y,z,.39,10) for n,(x,y,z) in CL]
# openings
RING=8.35
cuts.append(C.X(69.4,60,SPY,SPZ,8.2,36))
cuts.append(pr(rr(13.2,6.3,2.95,HY,HZ),69.5,60))                      # inner handle
TWY,TWZ,TWR=102.7,-17.6,3.3
cuts.append(C.X(68,60,TWY,TWZ,TWR+.2,24))
pock=[(120.2,126.5),(129,134),(138.5,147),(150,158.5),(161,165.5),(168.5,175.5)]
for a,b in pock:cuts.append(C.M.cube((2.1,b-a,1.2)).translate((64.2,a,za((a+b)/2)-.7)))
for i in(0,):cuts+=[C.X(70,58,S1[1],S1[2],.27,14)]
AS=[(148.6,'a'),(167,'b')]                                            # screws from below into the armrest
FP=(65.05,121.6)
scr=[(65.0,y) for y,_ in AS]+[(65.0,127.6)]
for x,y in scr:cuts.append(C.Z(-34,-28,x,y,.23,12))
trim=C.cut(trim,cuts)
add_=[tabs]
add_.append(C.rev([(7.95,-.55),(8.5,-.3),(8.5,.05),(8.32,.24),(8.1,.24),(7.95,.1)],(IX-DSP,SPY,SPZ),OUT,36))      # bead round the speaker
xt=IX-2.72
add_.append(C.rev([(0,-.3),(TWR+.5,-.3),(TWR+.5,.03),(TWR+.33,.26),(TWR+.12,.26),(TWR,.06),(TWR-.05,-.15),(0,-.15)],(xt,TWY,TWZ),OUT,24))
tw=C.paint(C.rev([(0,-.2),(TWR+.02,-.2),(TWR+.02,-.13),(TWR*.6,.02),(0,.08)],(xt,TWY,TWZ),OUT,24),'d_mesh')
tabs=C.union([tabs^F,tabs^box3(68.99,72,80,200,-5,5)]);add_[0]=tabs;trim=C.union([trim]+add_)
for x,y in scr:trim=trim-C.Z(-34,-28,x,y,.23,12)
E0=1e-3
up=C.M.cube((40,140,30)).translate((40,70,CREASE));ptc=C.prism([(a,-b) for a,b in np.r_[PATCH,[(80,-24.2),(80,1.6)]]],40,(79,0,0),(-1,0,0),(0,1,0))
hard=trim^ptc;rest=trim-ptc
hard,rest=[q.simplify(.012) for q in(hard,rest)] if 0 else (hard,rest);trim=C.union([C.paint(hard,'d_hard'),C.paint(rest^up,'d_vinyl'),C.paint(rest-up,'d_trim'),tw])
print('trim',trim.num_tri(),[p.num_tri() for p in trim.decompose()])
INV='--inv' in sys.argv;TRN=6000
def thin(name,n,ang,fix=None):
    "collapse to n triangles, keep the solid closed, flat box mapping again"
    o=KEEP[name];vg=o.vertex_groups.new(name='k');vm={}
    for f in o.data.polygons:
        for v in f.vertices:vm.setdefault(v,set()).add(f.material_index)
    vg.add([v for v in vm if len(vm[v])==1],1.0,'REPLACE');vg.add([v for v in vm if len(vm[v])>1],0.0,'REPLACE');vg.add([v for v in vm if fix and fix(np.array(o.data.vertices[v].co)+np.array(o.location))],0.0,'REPLACE');nb=sum(len(q)>1 for q in vm.values());d=o.modifiers.new('d','DECIMATE');d.vertex_group='k';d.vertex_group_factor=1;d.invert_vertex_group=INV;d.ratio=n/len(o.data.polygons);d.use_collapse_triangulate=True;SC.objects.link(o) if o.name not in SC.objects else 0;bpy.context.view_layer.update();app(o);o.vertex_groups.clear();me=o.data;vm={}
    for f in me.polygons:
        for v in f.vertices:vm.setdefault(v,set()).add(f.material_index)
    print('borders',name,nb,'->',sum(len(q)>1 for q in vm.values()))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang));u=me.uv_layers[0]
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;u.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)

# ================================================================ trim's own parts
def arm(y0,y1,h,xf,bev,mt,name,extra=(),holes=(),nose=0):
    """pad on the ledge: section in x/z swept along the slightly sloping ledge"""
    R=[]
    sec=[(66.72,.0),(66.72,h*.75),(66.45,h*.97),(65.2,h),(xf+bev*1.3,h*.93),(xf+bev*.35,h*.72),(xf,h*.35),(xf+.08,-.12),(xf+.4,-.3),(62.76,-.3),(62.9,.02)]
    ys=[y0,y0+.12,y0+.45]+list(np.linspace(y0+1.2,y1-1.2,6))+[y1-.45,y1-.12,y1]
    for y in ys:
        k=min(y-y0,y1-y);u=min(1,k/.45);s_=.72+.28*math.sqrt(1-(1-u)**2);off=nose*max(0,1-(y-y0)/1.0) if nose else 0
        R.append([(66.72-(66.72-x)*(1-(1-s_)*.35) if x<63 else x,y,za(y)+(z*s_ if z>0 else z)) for x,z in sec])
    g=C.loft(R)
    return C.cut(C.union([g]+list(extra)),holes)
def legs(ys,x,z0=1.0):
    "tabs B: small hooks under the plate, through the ledge pockets"
    o=[]
    for y in ys:o+=[box3(x-.07,x+.07,y-.35,y+.35,za(y)-z0,za(y)+.1),C.hull(box3(x-.3,x+.07,y-.35,y+.35,za(y)-.62,za(y)-.55),box3(x-.07,x+.07,y-.35,y+.35,za(y)-z0,za(y)-z0+.05))]
    return o
bos=[C.Z(za(y)+.05,za(y)+.8,x,y,.45,14) for x,y in scr[:2]]
g=arm(136.2,178.4,2.0,62.2,.8,0,0,legs((141,153,163),66.05)+legs((170,),66.05),[C.Z(za(y)-1,za(y)+1.0,65.0,y,.17,10) for y,_ in AS])
add('door_trim_armrest',g,'d_vinyl',40)
FY=121.9
g=arm(119.2,136.1,1.2,62.7,.5,0,0,legs((124.5,131.5),66.05),[C.Z(za(127.6)-1,za(127.6)+.7,65,127.6,.17,10)])
y=130.6;z=za(y)+1.2                    # blank plate where other cars have the window switch
g=C.union([g-C.M.cube((2.35,7.7,.3)).translate((63.65,y-3.85,z-.12)),C.paint(C.M.cube((2.25,7.6,.2)).translate((63.7,y-3.8,z-.13)),'plastic')])
swp=g
for i,(x,y) in enumerate(scr):add(f'door_trim_screw_inner_{i+1}',screw((x,y,za(y)-.30),(0,0,-1),1.0,.42,.19),'steel',40,(x,y,za(y)-.30))
# ---- cup holder
h0=ZT+.02
g=C.rev([(0,-41.2-h0),(3.64,-41.2-h0),(3.68,-41.12-h0),(4.13,-.02),(4.40,-.02),(4.45,.08),(4.36,.34),(4.2,.4),(4.02,.34),(3.9,0),(3.5,-40.55-h0),(3.3,-40.95-h0),(0,-40.95-h0)],(CUPX,CUPY,h0),(0,0,1),32)
bx=67.0
wall=C.X(68.98,64.0,S2[1],S2[2],.88,18)^(C.Z(-41.1,-34,CUPX,CUPY,30,8)-C.Z(-41.0,-30,CUPX,CUPY,3.35,32))
g=C.union([g,wall])
hd=S2                                   # screw through the wall of the cup into the inner panel
g=C.cut(g,[C.X(70,60,S2[1],S2[2],.26,14),C.X(66.9,64,S2[1],S2[2],.68,16)^C.Z(-41,-30,CUPX,CUPY,9,8)])
add('door_trim_cup_holder',g,'d_hard',40)
add('door_trim_screw_holder',screw((66.9,S2[1],S2[2]),OUT,3.4,.48,.21),'steel',40,(66.9,S2[1],S2[2]))
bh=C.union([C.X(69.4,66.4,S2[1],S2[2],.78,18)])
# ---- grab handle
XM=IX-2.2;yt,zt=S1[1],S1[2]
P0_,P1_=np.array((62.0,yt+.15,zt-.6)),np.array((62.1,FY-.35,za(FY)+3.0))
path=[(63.3,yt,zt),(62.75,yt+.7,zt-2.0),(61.75,yt+2.1,zt-6),(61.55,yt+3.85,zt-11),(61.9,FY-1.35,za(FY)+4.2),(62.95,FY-.55,za(FY)+2.3),(64.3,FY,za(FY)+1.25),(64.75,FY,za(FY)+.35)]
ps=C.spline(path,4);T_=np.gradient(ps,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];Rg=[];FR=[]
for i,(q,t) in enumerate(zip(ps,T_)):
    u=i/(len(ps)-1);a=np.array((1,0,0))-t*t[0];a/=np.linalg.norm(a);b=np.cross(t,a);w=1.62-.2*math.sin(math.pi*u)-.42*max(0,u-.8)/.2;h=.82+.1*math.sin(math.pi*min(1,u*1.2))
    k_=float(1-ss(.2,.55,u));w+=(1.86-w)*k_;h+=(.9-h)*k_      # wide head: carries the lock switch
    FR.append((q,t,a,b,h));Rg.append([q+a*h*np.sign(math.cos(k))*abs(math.cos(k))**.72+b*w*np.sign(math.sin(k))*abs(math.sin(k))**.72 for k in np.arange(16)*math.pi/8])
bar=C.loft(Rg)
top=C.union([C.rev([(0,0),(1.7,0),(1.8,.15),(1.88,4.2),(1.8,4.76),(1.56,4.95),(0,4.95)],(XM,yt,zt),OUT,32)])
seat=66.0
g=C.cut(C.union([top,bar]),[C.X(seat,50,yt,zt,1.18,20),C.X(80,50,yt,zt,.27,14),C.M.cube((30,40,9)).translate((IX-UP-.02,95,CREASE-.03)),box3(63.6,70,95,130,-11.0,0),box3(XM,80,90,140,-40,0)])
# seam lines both sides of the bar's face, foot plate
g=C.union([g,C.M.cube((1.6,2.3,.9)).translate((64.27,FY-1.15,za(FY)-.45))-C.X(80,50,FY,za(FY)-.2,.2,12)])
add('door_trim_handle_pull_r',g.mirror((1,0,0)),'d_mold',40,(-XM,yt,zt))    # passenger's: no lock switch
# seat of the door lock switch, driver's door only
sd_=[math.hypot(q[1]-yt,q[2]-zt) for q,*_ in FR];SWD=4.05;i_=int(np.searchsorted(sd_[:len(sd_)//2],SWD));w_=(SWD-sd_[i_-1])/(sd_[i_]-sd_[i_-1])
fr=[np.array(FR[i_-1][k])*(1-w_)+np.array(FR[i_][k])*w_ for k in range(5)];SWL=-fr[1]/np.linalg.norm(fr[1]);SWN=-fr[2];SWN=SWN-SWL*(SWN@SWL);SWN/=np.linalg.norm(SWN);SWP=fr[0]+SWN*float(fr[4])
r_=C.place(C.M.cylinder(4,.002,.002,6),SWP+SWN*2,-SWN)^g;SWP=SWP+SWN*max((np.array(r_.to_mesh64().vert_properties)[:,:3]-SWP)@SWN)   # on the real surface
SWS=(1.9,2.8,1.4);SWA=np.cross(SWN,SWL)
seat_cut=C.hull(*[C.rod(SWP+SWL*k-SWN*SWS[2],SWP+SWL*k+SWN*1.0,SWS[0]/2,28) for k in(-.45,.45)])
fl_=SWP-SWN*SWS[2]+SWL*1.15;dr=np.array((0,FR[2][0][1]-yt,FR[2][0][2]-zt));dr/=np.linalg.norm(dr);HX=np.array((64.3,yt,zt))+dr*1.53   # behind the screw's bore, inside the head
HOLE=(float(HX[1]),float(HX[2]))
cab=C.union([C.rod(fl_+(fl_-HX)/np.linalg.norm(fl_-HX)*.12,HX,.175,12),C.ball(HX,.177,12),C.X(HX[0],XM+1,*HOLE,.175,12)])
print('SWITCH SEAT middle',SWP.round(3),'out',SWN.round(4),'long',SWL.round(4),'across',SWA.round(4),'size',SWS,'cable: floor',fl_.round(3),'bend',HX.round(3),'leaves the trim at',HOLE)
g=C.cut(g,[seat_cut,cab]);trimhole=C.X(70,65,*HOLE,.175,12)
add('door_trim_handle_pull',g,'d_mold',40,(XM,yt,zt))
add('door_trim_switch_panel',max((swp-g).decompose(),key=lambda q:q.volume()),'d_hard',40)
add('door_trim_screw_pull',screw((seat,yt,zt),OUT,4.1,.52,.21),'steel',40,(seat,yt,zt))
FOOT_=lambda v:np.c_[v[:,:2],v[:,2]-5.2*ss(106.5,101.5,v[:,1])*ss(-10.5,1.5,v[:,2])]      # the upper front corner stays below the foot of the windshield pillar
add('door_trim',(trim-trimhole).refine_to_length(3.0).warp_batch(lambda v:FOOT_(np.asarray(v))),'d_trim',32,None,.02);thin('door_trim',TRN,32)
cx=XM-4.95
cv=C.rev([(0,-.9),(1.02,-.9),(1.14,-.8),(1.14,-.02),(1.5,-.02),(1.5,.14),(1.1,.36),(0,.46)],(cx,yt,zt),OUT,22)-C.X(cx+2,cx+.12,yt,zt,.98,28)
lipc=C.hull(C.X(cx-.02,cx-.18,yt+.35,zt-1.55,.55,14),C.X(cx-.02,cx-.18,yt+.1,zt-.9,1.1,20))
add('door_trim_pull_cover',C.union([cv,lipc-C.X(cx+2,cx+.0,yt,zt,1.1,20)]),'d_hard',40,(cx,yt,zt))
# ---- grille
gx=IX-DSP
g=C.rev([(0,.62),(4.6,.44),(7.35,.02),(7.55,.0),(7.6,.16),(7.88,.16),(7.94,.05),(7.94,-.5),(7.7,-.5),(7.7,-.2),(5,.2),(0,.42)],(gx,SPY,SPZ),OUT,36)
f=C.X(80,50,SPY,SPZ,7.35,36);g=C.union([g-f,C.paint(g^f,'d_mesh')]);add('door_speaker_grille',g,'d_hard',40,(gx,SPY,SPZ))
# ---- clips A
for n,(x,y,z) in CL:
    q=C.rev([(0,-.60),(.8,-.60),(.8,-.46),(.38,-.44),(.38,-.24),(.98,-.24),(.98,-.0),(.38,.0),(.38,.2),(.55,.46),(.48,.85),(0,1.6)],(x,y,z),(1,0,0),12)
    q=q-box3(69.16,69.95,y-.07,y+.07,z-1,z+1)
    add('door_trim_'+n,q,'d_nylon',40,(x,y,z))
# ================================================================ inner handle
KNOB=[0,20]                              # lock knob, degrees about its upright axis, + = toward the cabin
PY,PX=122.6,68.0                         # turning axis of lever and knob, upright
hs=at('inner_handle_screw')
base=pr(rr(13.2,6.9,1.6,HY,HZ,4),69.0,68.8)
rim=pr(rr(13.2,6.9,1.6,HY,HZ,4),68.85,68.35)-pr(rr(12.8,6.5,1.4,HY,HZ,4),70,60)
WIN=(PY-2.0,PY+3.4,-9.75,-5.25)           # window for the cranks and the cables
ears=[C.hull(box3(68.7,68.85,PY-1.0,PY+1.3,a,a+.22),C.Z(a,a+.22,PX,PY,.5,16)) for a in(-10.55,-4.72)]
pin=C.paint(C.union([C.Z(-10.62,-4.4,PX,PY,.17,12),C.Z(-4.52,-4.4,PX,PY,.28,12)]),'steel')
SPX=PY+2.9                               # front face of the cable stop
st=box3(68.8,71.15,SPX,SPX+.2,-9.6,-5.4)
nt=[C.union([C.Y(SPX-.5,SPX+.5,70.6,z,.24,14),box3(70.6,72,SPX-.5,SPX+.5,z-.17,z+.17)]) for z in(-8.6,-6.4)]
sg=[C.hull(box3(68.8,68.95,SPX+.2,SPX+1,z,z+.16),box3(68.8,70.7,SPX+.1,SPX+.2,z,z+.16)) for z in(-9.6,-7.58,-5.56)]
bz=HZ+.95;by=HY-1.35
boss=C.X(68.9,67.1,by,bz,.72,20)
hb=C.X(68.9,68.55,hs[1],hs[2],.8,20)
ribs=[box3(68.4,68.85,HY-6.2,PY-1.4,z-.06,z+.06) for z in(-10.2,-8.6)]+[box3(68.35,68.85,HY-2.9,HY-2.78,-10.6,-4.4)]
g=C.cut(C.union([base,rim,hb]+ribs+[boss]),[box3(66,72,*WIN),C.X(72,60,hs[1],hs[2],.26,14),C.X(68.7,60,by,bz,.19,12)])
g=C.union([g,C.cut(C.union([st]+sg),nt),*[e-C.Z(-12,0,PX,PY,.17,12) for e in ears],pin])
add('door_inner_handle',g,'d_hard',40,(69,HY,HZ))
add('door_inner_handle_screw',screw((68.55,hs[1],hs[2]),OUT,1.7,.52,.22),'steel',40,(68.55,hs[1],hs[2]))
def zr(x,y,r,z0,z1,n=14):return C.Z(z0,z1,x,y,r,n)
def crank(z):
    a=C.union([C.hull(zr(PX,PY,.42,z-.18,z+.18),zr(70.6,PY,.36,z-.18,z+.18)),])
    return C.cut(a,[C.Z(z-1,z+1,70.6,PY,.2,12)])
lz0,lz1=-10.02,-8.45
pp=[(65.55,PY-.55),(65.25,PY-1.6),(65.12,PY-3.6),(65.0,PY-5.6),(65.02,PY-6.9),(65.2,PY-7.55)]
pad=[C.hull(zr(x0,y0,.17,lz0+(0,0,0,.18,.7)[i],lz1+.12*0),zr(x1,y1,.17,lz0+(0,0,.18,.7,1.1)[i],lz1)) for i,((x0,y0),(x1,y1)) in enumerate(zip(pp,pp[1:]))]
rl=[C.hull(C.ball((x0,y0,lz1),.24,12),C.ball((x1,y1,lz1),.24,12)) for (x0,y0),(x1,y1) in zip(pp,pp[1:])]
g=C.union([zr(PX,PY,.52,lz0+.05,-7.62,20),C.hull(zr(PX,PY,.45,lz0+.05,lz1),zr(65.55,PY-.55,.17,lz0,lz1)),crank(-8.6)]+pad+rl)-C.Z(-12,0,PX,PY,.175,12)
add('door_inner_handle_lever',g,'d_silver',50,(PX,PY,-8.6))
kb=C.prism([(-1.35,-.95),(1.35,-.95),(1.35,.95),(-1.35,.95)],1.35,(66.95,PY+1.45,-6.35),OUT,(0,1,0),.16)
gr=[box3(65.4,65.68,PY+.7+i*.55,PY+.92+i*.55,-6.95,-5.75) for i in range(4)]
g=C.cut(C.union([zr(PX,PY,.5,-7.58,-5.25,20),C.hull(zr(PX,PY,.4,-7.2,-5.5),box3(66.7,66.9,PY+.1,PY+1.6,-7.2,-5.5)),kb,crank(-6.4)]),gr+[C.Z(-12,0,PX,PY,.175,12)])
add('door_inner_lock_knob',g,'d_hard',40,(PX,PY,-6.4))
# ---- handle cover (bezel with its dish)
fx=IX-UP
o1,o2,o3=rr(14.3,6.86,3.2,HY,HZ,6),rr(12.4,5.36,2.55,HY,HZ,6),rr(12.9,5.9,2.8,HY,HZ,4)
g=C.union([pr(o1,fx-.0,fx-.34,.15),pr(o3,67.1,fx-.1)])-pr(o2,66.85,60)
FLR=PY-1.35                               # rear end of the dish floor
tabh=[(FLR-.55,HZ+1.7),(FLR-.55,HZ-.2),(HY-2.2,HZ-1.0),(HY-4.0,HZ-1.0),(HY-4.3,HZ+2.0)]
rects=[pr(rr(.5,.8,.08,y,z,1) if i<2 else rr(.9,.42,.08,y,z,1),70,60) for i,(y,z) in enumerate(tabh)]
g=C.cut(g,[pr(rr(5.1,5.2,.5,(FLR+PY+3.85)/2,HZ),70,60)^pr(o2,70,60),C.X(70,60,by,bz,.27,14)]+rects)
g=C.union([g,(C.X(66.9,66.72,by,bz,.95,28)-C.X(70,60,by,bz,.72,24))])
ta=lambda y,s:C.hull(box3(fx+.36,fx+.42,min(y,y+s*.42),max(y,y+s*.42),HZ-.9,HZ+.1),box3(fx+.36,fx+1.5,min(y,y-s*.1),max(y,y-s*.1),HZ-.9,HZ+.1))
g=C.union([g,ta(HY-6.42,-1),ta(HY+6.42,1)])
add('door_inner_handle_cover',g,'d_hard',40,(fx,HY,HZ))
add('door_trim_screw_handle',screw((66.85,by,bz),OUT,1.5,.5,.21),'steel',40,(66.85,by,bz))
cvp=(pr(o2,66.8,66.35,.0)^box3(60,70,100,FLR-.12,-20,0))
cvp=C.cut(pr([(a+(.06 if a<HY else 0),HZ+(b-HZ)*.975) for a,b in rr(12.4,5.36,2.5,HY,HZ,8)],66.52,66.33,.05)^box3(60,70,100,FLR-.1,-20,0),[])
leg=[pr(rr(.36,.66,.05,y,z,1) if i<2 else rr(.76,.3,.05,y,z,1),67.35,66.4) for i,(y,z) in enumerate(tabh)]
fr_=pr([(a+(.06 if a<HY else 0),HZ+(b-HZ)*.975) for a,b in rr(12.4,5.36,2.5,HY,HZ,8)],66.84,66.4)-pr(rr(11.9,4.8,2.3,HY,HZ,8),70,60);fr_=fr_^box3(60,70,100,FLR-.1,-20,0)
add('door_trim_handle_screw_cover',C.union([cvp,fr_]+leg),'d_mold',40,(66.4,by,bz))
# ================================================================ speaker
sc=[at(f'speaker_{i}') for i in(1,2,3,4)]
O=(69,SPY,SPZ)
fl=C.rev([(6.35,0),(8.05,0),(8.05,.34),(7.75,.42),(7.35,.42),(7.2,.3),(6.35,.3)],O,OUT,28)
ear=[C.hull(C.X(69,68.66,y,z,.75,14),C.X(69,68.66,SPY+(y-SPY)*.8,SPZ+(z-SPZ)*.8,1.15,14))-C.X(70,60,SPY,SPZ,6.6,40) for _,y,z in sc]
bk=C.rev([(7.2,.05),(7.05,-.6),(4.2,-3.3),(3.9,-3.6),(0,-3.6),(0,-3.45),(3.75,-3.45),(4.0,-3.2),(6.75,-.5),(6.75,.05)],O,OUT,28)
wn=[C.hull(C.place(C.M.cube((.5,1.6,.4),True),(70.0,SPY+math.cos(a)*6.6,SPZ+math.sin(a)*6.6),(0,math.cos(a),math.sin(a)),(1,0,0)),C.place(C.M.cube((.5,.9,3),True),(71.95,SPY+math.cos(a)*4.6,SPZ+math.sin(a)*4.6),(0,math.cos(a),math.sin(a)),(1,0,0))) for a in np.radians([0,60,120,180,225,315])]
frm=C.cut(C.union([fl,bk]+ear),[C.X(75,60,y,z,.25,12) for _,y,z in sc]+wn)
mg=[C.paint(C.rev([(0,-3.55),(3.55,-3.55),(3.55,-3.9),(0,-3.9)],O,OUT,24),'zinc'),C.paint(C.rev([(0,-3.88),(3.9,-3.88),(3.9,-5.12),(0,-5.12)],O,OUT,24),'castdk'),C.paint(C.rev([(0,-5.1),(3.3,-5.1),(3.2,-5.5),(.9,-5.5),(.9,-5.35),(0,-5.35)],O,OUT,24),'zinc')]
cone=C.paint(C.rev([(5.72,-.02),(5.72,.16),(1.55,-2.4),(1.55,-3.5),(1.75,-3.5),(1.75,-2.5)],O,OUT,28),'d_cone')
sur=C.paint(C.rev([(5.6,.14),(5.85,.48),(6.2,.72),(6.55,.48),(6.65,.34),(6.9,.34),(6.9,.26),(5.6,.02)],O,OUT,28),'rubber')
cap=C.paint(C.rev([(0,-1.35),(.8,-1.47),(1.5,-1.9),(1.85,-2.25),(1.7,-2.45),(0,-2.2)],O,OUT,20),'d_cone')
TY=SPY+0.0;tz=SPZ-5.05
term=[C.paint(C.union([box3(70.35,71.7,TY-1.0,TY+1.0,tz-.1,tz+1.3)]),'connector'),C.paint(C.union([box3(70.95,71.05,TY+d-.2,TY+d+.2,tz-.75,tz) for d in(-.45,.45)]),'brass')]
g=C.union([frm]+mg+[cone,sur,cap]+term);add('door_speaker',g,'metalblk',36,O,.02)
for i,(x,y,z) in enumerate(sc):add(f'door_speaker_screw_{i+1}',screw((68.66,y,z),OUT,1.7,.48,.22),'steel',40,(68.66,y,z))
bx0=box3(70.4,71.65,TY-.92,TY+.92,tz-1.75,tz-.12)
con=C.cut(bx0,[box3(70.6,71.45,TY-.75,TY+.75,tz-.95,tz)])
con=C.union([con,box3(70.22,70.42,TY-.3,TY+.3,tz-1.2,tz-.25)])
CLP=(69.12,100.4,-42.4)
w=[C.paint(C.pipe([(71.0,TY+d,tz-1.6),(71.0,TY+d*.8,tz-2.6),(70.9,TY+.7+d*.4,tz-3.9),(70.4,CLP[1]-1.2,CLP[2]-.35+d*.1),(69.75,CLP[1],CLP[2]+d*.34),(69.75,CLP[1]+1.2,CLP[2]+d*.34)],.12,5,3),c) for d,c in((-.45,'wirered'),(.45,'dark'))]
cl=C.cut(C.union([box3(69.17,69.35,CLP[1]-.5,CLP[1]+.5,CLP[2]-.75,CLP[2]+.75),box3(69.3,70.12,CLP[1]-.3,CLP[1]+.3,CLP[2]-.45,CLP[2]+.45)]),[C.Y(CLP[1]-1,CLP[1]+1,69.75,CLP[2]+k,.115,6) for k in(-.153,.153)])
add('door_speaker_connector',C.union([C.paint(con,'connector'),C.paint(cl,'plastic')]+w),'connector',36,(71,TY,tz-.4))
# ================================================================ pads and screen
def lug(y,z,ty,tz):
    a=C.hull(C.X(69,68.82,y,z,.85,16),C.X(69,68.82,ty,tz,1.0,16));return a
def pad(key,poly_,th,lugs):
    n=C.cs([(a,-b) for a,b in poly_]);n=n.offset(-1.1,C.m.JoinType.Miter).offset(1.1,C.m.JoinType.Round,2,16);big=n.to_polygons()[0]
    lay=[(0,0),(-.12,th*.75),(-.6,th)]
    g=C.union([C.M.batch_hull([(n.offset(a,C.m.JoinType.Round,2,16)).extrude(1e-3).translate((0,0,ha)),(n.offset(b,C.m.JoinType.Round,2,16)).extrude(1e-3).translate((0,0,hb-1e-3))]) for (a,ha),(b,hb) in zip(lay,lay[1:])])
    g=C.place(g,(69,0,0),OUT,(0,1,0))
    c=np.array(poly_).mean(0);gr=[]
    for k in(-.33,0,.33):                   # moulded grooves
        a=np.ptp([p[0] for p in poly_]);gr.append(C.X(69-th-.0,69-th-.4,0,0,.1,4) if 0 else box3(69-th-.3,69-th+.16,c[0]+a*k-.12,c[0]+a*k+.12,min(p[1] for p in poly_)+1.7,max(p[1] for p in poly_)-1.9))
    g=C.cut(C.union([C.paint(g,'d_pad')]+[lug(*l) for l in lugs]),[C.X(70,60,y,z,.33,14)-0*C.M() if 0 else C.X(70,60,y,z,.33,14) for y,z,_,_ in lugs]+gr)
    add('door_pad_'+key,g,'d_hard',36,(69,c[0],c[1]))
    for i,(y,z,_,_) in enumerate(lugs):
        o_=(68.82,y,z);b=C.union([C.rev([(0,0),(.7,0),(.7,.1),(.55,.17),(0,.17)],o_,OUT,16),C.X(68.7,68.24,y,z,.5,6),C.X(68.26,68.18,y,z,.5,6,.4),C.paint(C.rev([(0,-1.6),(.15,-1.6)]+[(r_,-1.5+k*.22) for k in range(7) for r_ in((.24 if k%2 else .19),)]+[(.27,.02),(0,.02)],o_,OUT,6),'zinc')]);add(f'door_pad_{key}_bolt_{i+1}',b,'zinc',36,(68.82,y,z))
PA=[(135.4,-34.6),(136.6,-33.2),(146.6,-32.7),(148.6,-34.2),(149.0,-40.2),(147.4,-41.6),(145.2,-41.4),(135.6,-36.4)]
PB=[(158.4,-32.9),(171.0,-32.7),(171.4,-34.0),(170.2,-41.4),(168,-43.7),(158.6,-43.7),(157.2,-42.5)]
LA=[(144.6,-30.9,144.6,-34),(138.4,-40.6,141.0,-38.0)];LB=[(155.6,-34.6,159,-35.0),(173.4,-34.6,169.5,-35.2)]
pad('a',PA,2.0,LA);pad('b',PB,2.0,LB)
# screen: a sheet that lies on the panel and rises over the pads
SO=[(105.2,-2.9),(118,-2.6),(140,-2.5),(148.8,-1.75),(160.4,-1.9),(168,-2.75),(172,-2.7),(176.5,-2.0),(181,-1.35),(182.9,-3.2),(183.1,-7),(182.9,-12),(181.0,-16),(179.0,-21),(176.9,-28),(176.6,-36),(172.6,-41.4),(167,-45.0),(160,-46.0),(151,-45.6),(142,-43.5),(134,-43.3),(124,-44.6),(114,-45.4),(109,-44.0),(107.6,-38),(107.4,-31),(106.2,-27),(104.2,-24),(103.7,-21),(104.2,-17),(104.9,-13),(104.4,-8)]
so=C.spline([(a,b,0) for a,b in SO+SO[:1]],2)[:-1,:2]
hole_=lambda g:g
def pd(q,pl):
    s=C.poly2(q,np.array(pl,float));return s
rng=np.random.default_rng(3);wv=[(rng.uniform(0,6.28),rng.uniform(.25,.9),rng.uniform(0,6.28),rng.uniform(.4,1)) for _ in range(9)]
NUTS=[(*at(k)[1:],a) for k,a in (('reg_upper_1',1.38),('reg_upper_2',1.38),('motor_1',1.34),('motor_2',1.34),('motor_3',1.24),('stopper_front',1.34),('stopper_rear',1.34),('front_guide_lower',1.34),('rear_guide_upper',1.38))]+[(*LOCKNUT,1.38)]
NRS=[(.5,1.75) if abs(a-1.24)<.001 else (1.27,2.5) for _,_,a in NUTS]                            # crown and foot of the bulge over a nut
def H_(q):
    e=dist(q,np.vstack([so,so[:1]]));w=sum(a*np.sin(k*(q[:,0]*math.cos(t)+q[:,1]*math.sin(t))+f) for t,k,f,a in wv)/3
    fold=sum(np.exp(-(((q[:,0]-y0)*1+(q[:,1]-z0)*s_)/.8)**2)*np.exp(-((q[:,1]-z0)/9)**2) for y0,z0,s_ in((121,-17,.15),(127,-19,-.1),(152,-21,.1),(164,-20,-.25)))
    h=.20+np.clip(w*.13+.38*fold+.10,0,.8)*ss(.5,3.5,e)
    for pl,th in((PA,2.0),(PB,2.0)):h=np.maximum(h,(th+.24)*ss(2.2,.05,np.maximum(pd(q,pl),0)))
    for (y,z,a),NR in zip(NUTS,NRS):h=np.maximum(h,.2+(a-.2)*np.clip((NR[1]-np.hypot(q[:,0]-y,q[:,1]-z))/(NR[1]-NR[0]),0,1))
    for y,z,a in [(a,b,1.32) for a,b,_,_ in LA+LB]:h=np.maximum(h,a*ss(2.8 if a<1.3 else 3.6,1.1,np.hypot(q[:,0]-y,q[:,1]-z)))
    return h
def pp_(pl):
    q=C.cs(pl).offset(.06,C.m.JoinType.Round,2,8).to_polygons()[0];q=np.vstack([q,q[:1]]);l_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,l_[-1],int(l_[-1]/2.6)+1)[:-1];return np.r_[q[:-1],np.c_[np.interp(t,l_,q[:,0]),np.interp(t,l_,q[:,1])]]
def scr_sheet():
    g=np.array([(y+(1.6 if k%2 else 0),z) for k,z in enumerate(np.arange(-45.5,-3.2,3.5)) for y in np.arange(105,183,3.9)]);n=np.roll(so,-1,0)-np.roll(so,1,0);n/=np.linalg.norm(n,axis=1)[:,None];nn=np.c_[-n[:,1],n[:,0]]
    if not inside(so[10:11]+nn[10:11]*.4,so)[0]:nn=-nn
    r=so+nn*.45;g=g[inside(g,so)];g=g[dist(g,np.vstack([so,so[:1]]))>1.0]
    q=np.vstack([so,r,g[[all(np.hypot(y-a,z-b)>NR[1]+.4 for (a,b,_),NR in zip(NUTS,NRS)) for y,z in g]]]+[[(a+u*math.cos(k*math.pi/4),b+u*math.sin(k*math.pi/4)) for k in range(8)] for (a,b,_),NR in zip(NUTS,NRS) for u in(NR[0]/math.cos(math.pi/8),NR[1])]+[pp_(PA),pp_(PB)]);q=q[inside(q,so)|(np.arange(len(q))<len(so))];t=Delaunay(q).simplices;t=t[inside(q[t].mean(1),so)];s=cr2(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]])<0;t[s]=t[s][:,::-1]
    h=H_(q);N=len(q);v=np.vstack([np.c_[IX-h-.045,q],np.c_[IX-h,q]]);E={}
    for a,b,c in t:
        for i,j in((a,b),(b,c),(c,a)):E[(i,j)]=1
    f=[(a,c,b) for a,b,c in t]+[(a+N,b+N,c+N) for a,b,c in t]
    for i,j in E:
        if (j,i) not in E:f+=[(i,j,j+N),(i,j+N,i+N)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=C.M(C.m.Mesh64(v.astype('d'),f.astype('uint64')));assert not g.is_empty(),g.status();return g,so+nn*.12
sh_,bl=scr_sheet()
ho=[pr(rr(13.8,7.4,1.7,HY,HZ,3),80,40)]+[C.X(80,40,y,z,1.25,10) for n,(x,y,z) in CL]+[C.X(80,40,S1[1],S1[2],.95,10),C.X(80,40,S2[1],S2[2],.95,10)]
sh_=C.cut(sh_.simplify(.012),ho)
bp=np.vstack([bl,bl[:1]]);bp=np.c_[np.full(len(bp),68.92),bp]
Rb=[];tt=np.roll(bp[:-1],-1,0)-np.roll(bp[:-1],1,0);tt/=np.linalg.norm(tt,axis=1)[:,None]
for p_,t_ in zip(bp[:-1],tt):
    b=np.cross((1,0,0),t_);Rb.append([p_+np.array((x,0,0))+b*w for x,w in((.08,-.45),(-.1,-.33),(-.1,.33),(.08,.45))])
Rb=np.array(Rb);n_,k_=Rb.shape[:2];f=[]
for i in range(n_):
    for j in range(k_):a,b,c,d=i*k_+j,i*k_+(j+1)%k_,((i+1)%n_)*k_+j,((i+1)%n_)*k_+(j+1)%k_;f+=[(a,b,d),(a,d,c)]
f=np.array(f);v=Rb.reshape(-1,3)
if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
bu=C.M(C.m.Mesh64(v,f.astype('uint64')));assert not bu.is_empty(),bu.status()
bu=C.cut(bu,ho)
add('door_screen',C.union([C.paint(sh_-bu,'d_film'),C.paint(bu,'d_butyl')]),'d_film',60,(69,142,-24))
# ================================================================ outer handle
h1,h2=at('handle_1'),at('handle_2');OY,OZ=174.0,-12.6;KY,KZ=181.2,-13.4
COUT=C.cs([(165.5,-14.2),(167.2,-15.7),(181,-15.7),(182.5,-14.2),(182.5,-11),(181,-9.5),(169,-9.5),(165.5,-11.6)])
COUT=COUT.offset(-1.3,C.m.JoinType.Miter).offset(1.24,C.m.JoinType.Round,2,20)
for (y,z),(a,b) in zip((h1[1:],h2[1:]),((165.4,-12.6),(182.4,-9.6))):COUT=COUT-C.m.CrossSection.batch_hull([C.m.CrossSection.circle(.8,20).translate((y,z)),C.m.CrossSection.circle(1.08,16).translate((a,b))])
COUT=max(COUT.decompose(),key=lambda c:c.area())
def thru(x0,x1):return C.place(COUT.extrude(x1-x0),(x0,0,0),(1,0,0),(0,1,0))
def bend(g,n=.9):
    "local x 0 = outer face of the skin"
    g=g.refine_to_length(n);return g.warp_batch(lambda v:np.c_[v[:,0]+np.array([skin_x(a,b) for a,b in v[:,1:]]),v[:,1:]])
def prx(yz,x0,x1,bev=0):return C.prism([(y,z) for y,z in yz],x1-x0,(x0,0,0),(1,0,0),(0,1,0),bev)
pl=C.union([prx(rr(18.5,7.6,3.6,OY,OZ,9),0,.3,.12)])
pocket=rr(10.1,5.2,.9,173.3,-12.7,3)
house=prx(rr(10.6,5.75,1.1,173.3,-12.7,3),-2.4,.1)
cylb=C.X(-2.6,.05,KY,KZ,1.62,32);cylb=C.union([cylb^thru(-3,.05),cylb^box3(-3,-.32,170,190,-20,0)]);house=house^thru(-3,.12);cylb=C.union([cylb,C.X(.0,.42,KY,KZ,1.72,32)])
barrel=C.Y(165.9,178.1,-1.0,-10.2,.5,14)
pv=(-.55,-10.55)                              # lever axis, local x and z
g=C.cut(C.union([pl,house,cylb]),[prx(pocket,-2.15,3),C.X(-5,5,KY,KZ,1.31,28),box3(-5,-1.0,176.75,178.15,-16.6,-11.0)])
g=C.union([g,(C.Y(168.1,168.5,pv[0],pv[1],.42,14)),(C.Y(178.1,178.5,pv[0],pv[1],.42,14))])
gb=bend(g,5)
XR=skin_x(172,-12.6)
gb=C.union([gb,*[C.paint(C.thread((skin_x(y,z)+.1,y,z),(x-1.5,y,z),.28,.24,'steel',10),'zinc') for x,y,z in(h1,h2)]])
add('door_outer_handle',gb,'d_paint',36,(XR,OY,OZ))
PV=(XR+pv[0],172.0,pv[1]);RL=(78.6,177.5,-15.6)
fp=[(.30,-10.3),(.62,-10.9),(.66,-12.0),(.52,-13.6),(.2,-14.3)]
fl_=[C.hull(C.rod((XR+a,168.75,b),(XR+a,177.95,b),.17,8),C.rod((XR+c,168.75 if i<3 else 169.2,d),(XR+c,177.95 if i<3 else 177.5,d),.17,10)) for i,((a,b),(c,d)) in enumerate(zip(fp,fp[1:]))]
webs=[C.hull(C.Y(y0,y0+.35,PV[0],PV[2],.4,14),C.Y(y0,y0+.35,XR+.35,-10.6,.25,10)) for y0 in(168.8,176.4)]
hp=C.Y(168.47,178.13,PV[0],PV[2],.24,12)
ar=C.pipe([(PV[0]-.1,177.2,PV[2]-.2),(PV[0]-1.2,177.45,PV[2]-1.6),(PV[0]-2.4,177.6,PV[2]-3.4),(RL[0]+.6,177.55,RL[2]+.4),RL],.26,8,2)
arm_=[C.Y(176.9,177.8,PV[0],PV[2],.34,12),C.Y(177.05,177.95,RL[0],RL[2],.36,14)]
g=C.union([C.paint(C.union(fl_),'d_paint')]+webs+[hp]+[C.paint(C.union([ar]+arm_),'zinc')])
g=C.cut(g,[C.Y(176,179,RL[0],RL[2],.15,10)])
add('door_outer_handle_lever',g,'d_hard',40,PV);thin('door_outer_handle_lever',700,40);thin('door_outer_handle',1380,36);thin('door_speaker',2280,36);thin('door_trim_cup_holder',800,40);thin('door_trim_handle_pull',1330,40,lambda p:np.linalg.norm(p-SWP-SWL*np.clip((p-SWP)@SWL,-.45,.45)-SWN*((p-SWP)@SWN))<SWS[0]/2+.02 and abs((p-SWP)@SWN)<1.5);thin('door_trim_handle_pull_r',860,40)
for i,(x,y,z) in enumerate((h1,h2)):add(f'door_outer_handle_nut_{i+1}',C.cut(C.paint(C.union([C.rod((x-.0,y,z),(x-.12,y,z),.7,20),C.rod((x-.1,y,z),(x-.62,y,z),.58,6)]),'zinc'),[C.X(x+1,x-3,y,z,.27,12)]),'zinc',36,(x,y,z))

# ================================================================ joints
JN=[]
def j(id,a,b,ty,at_,dr,size,src,bolts=None):
    q=dict(id='trim_'+id,a=a,b=b,type=ty,at=[round(float(c),3) for c in at_],dir=[float(c) for c in dr],size=size,src=src)
    if bolts:q['bolts']=bolts
    JN.append(q)
SH='door_shell';TR='door_trim'
j('hook',SH,TR,'hook',(70.8,142,1.2),(0,0,1),[3.6,89],'manual 4565, hooks over the panel top; tabs B 1-3 in the slots tab_1..3')
for i in(1,2,3):j(f'tab_{i}',SH,TR,'hook',at(f'tab_{i}'),OUT,[2.2,.7],'manual 4565 tab B')
for n,p in CL:i=n[5:];j(f'clip_{i}',TR,'door_trim_'+n,'press',(68.76,*p[1:]),(1,0,0),[.78],'manual 4565 clip A');j(f'clip_{i}_panel',SH,'door_trim_'+n,'press',p,OUT,[.85],'manual 4565 clip A')
j('screw_pull',SH,'door_trim_screw_pull','screw',S1,OUT,[.5],'manual 4565');j('pull_top',TR,'door_trim_handle_pull','seat',(XM,yt,zt),OUT,[3.4],'manual 4565, 4566',['door_trim_screw_pull']);j('pull_top_r',TR,'door_trim_handle_pull_r','seat',(-XM,yt,zt),(1,0,0),[3.4],'manual 4565, 4566; passenger door, given mirrored: door_trim stands for the mirrored trim');JN[-1]['side']='r'
j('pull_cover','door_trim_handle_pull','door_trim_pull_cover','press',(cx,yt,zt),OUT,[2.3],'manual 4565')
j('pull_foot','door_trim_switch_panel','door_trim_handle_pull','seat',(64.6,FY,za(FY)+.6),(0,0,1),[1.6,2.4],'manual 4566')
j('screw_holder',SH,'door_trim_screw_holder','screw',S2,OUT,[.5],'manual 4565');j('holder',TR,'door_trim_cup_holder','seat',(CUPX,CUPY,ZT),(0,0,1),[8.4],'manual 4566',['door_trim_screw_holder'])
j('armrest',TR,'door_trim_armrest','seat',(64.8,157,za(157)),(0,0,1),[4,42],'manual 4566',['door_trim_screw_inner_1','door_trim_screw_inner_2'])
j('switch_panel',TR,'door_trim_switch_panel','seat',(64.8,129,za(129)),(0,0,1),[4,17],'manual 4566',['door_trim_screw_inner_3'])
for i,(x,y) in enumerate(scr):j(f'inner_{i+1}',TR,f'door_trim_screw_inner_{i+1}','screw',(x,y,za(y)-.3),(0,0,-1),[.4],'count manual 4566, place estimate')
j('grille',TR,'door_speaker_grille','press',(gx,SPY,SPZ),OUT,[15.9],'estimate')
j('handle',SH,'door_inner_handle','seat',(69,HY,HZ),OUT,[13.2,6.9],'manual 3076 item 1',['door_inner_handle_screw']);j('handle_screw','door_inner_handle','door_inner_handle_screw','screw',(68.55,hs[1],hs[2]),OUT,[.5],'manual 3076')
j('lever','door_inner_handle','door_inner_handle_lever','pivot',(PX,PY,-8.6),(0,0,1),[.34],'estimate');JN[-1]['range_deg']=[0,-35];j('knob','door_inner_handle','door_inner_lock_knob','pivot',(PX,PY,-6.4),(0,0,1),[.34],'estimate');JN[-1]['range_deg']=KNOB
j('handle_cover',TR,'door_inner_handle_cover','press',(fx,HY,HZ),OUT,[13.2,6.3],'manual 4565 tabs A and B',['door_trim_screw_handle']);j('screw_handle','door_inner_handle','door_trim_screw_handle','screw',(66.85,by,bz),OUT,[.42],'manual 4565')
j('screw_cover','door_inner_handle_cover','door_trim_handle_screw_cover','press',(66.4,by,bz),OUT,[7.2,5.2],'manual 4565')
j('speaker',SH,'door_speaker','seat',O,OUT,[16.1],'manual 4613',[f'door_speaker_screw_{i}' for i in(1,2,3,4)])
for i,q in enumerate(sc):j(f'speaker_{i+1}',SH,f'door_speaker_screw_{i+1}','screw',q,OUT,[.5],'manual 4613')
j('speaker_plug','door_speaker','door_speaker_connector','connector',(71,TY,tz-.12),(0,0,-1),[1.84,1.25],'manual 4613');j('speaker_wire',SH,'door_speaker_connector','clip',(69.17,CLP[1],CLP[2]),(1,0,0),[.8],'estimate')
for k,P_,LL in(('a',PA,LA),('b',PB,LB)):
    c=np.array(P_).mean(0);j('pad_'+k,SH,'door_pad_'+k,'seat',(69,*c),OUT,[float(np.ptp([p[0] for p in P_])),float(np.ptp([p[1] for p in P_]))],'manual 3076',[f'door_pad_{k}_bolt_{i}' for i in(1,2)])
    for i,l in enumerate(LL):j(f'pad_{k}_{i+1}',SH,f'door_pad_{k}_bolt_{i+1}','bolt',(69,l[0],l[1]),OUT,[.5],'one drawn, two lugs drawn, manual 3076')
j('screen',SH,'door_screen','glue',(69,142,-24),OUT,[76,43],'manual 3076 item 2')
j('outer',SH,'door_outer_handle','seat',(XR,OY,OZ),(1,0,0),[18.5,7.6],'manual 3076 item 14',['door_outer_handle_nut_1','door_outer_handle_nut_2']);j('outer_lever','door_outer_handle','door_outer_handle_lever','pivot',PV,(0,1,0),[.48],'estimate')
for i,q in enumerate((h1,h2)):j(f'outer_nut_{i+1}','door_outer_handle',f'door_outer_handle_nut_{i+1}','nut',q,OUT,[.6],'manual 3076')
adj={}
for d in JN:adj.setdefault(d['a'],set()).add(d['b']);adj.setdefault(d['b'],set()).add(d['a'])
seen={SH};todo=[SH]
while todo:
    for n in adj.get(todo.pop(),()):
        if n not in seen:seen.add(n);todo.append(n)
assert set(KEEP)<=seen,('no chain to the shell',set(KEEP)-seen);assert all(set((d['a'],d['b']))-{SH}<=set(KEEP) for d in JN);assert len({d['id'] for d in JN})==len(JN);print('CHAIN ok:',len(KEEP),'objects,',len(JN),'joints')
miss=set(KEEP)-{q for d in JN for q in(d['a'],d['b'])};assert not miss,miss
json.dump(JN,open(ROOT+'/spec/x_trim.json','w'),indent=1)

save('trim')
if '--check' in sys.argv:
    W={}
    for k,o in KEEP.items():
        g=C.solid(o);W[k]=g.translate(tuple(o.location))
    ex={}
    for f in('shell','mech'):
        q=f'{WORK}/x_{f}.blend'
        if not os.path.exists(q):continue
        with bpy.data.libraries.load(q) as(a,b):b.objects=list(a.objects)
        for o in b.objects:
            if o and o.type=='MESH' and 'switch' not in o.name:
                try:ex[o.name]=C.solid(o).transform(np.array(o.matrix_basis)[:3])
                except Exception as x:print('not solid',o.name)
    n=list(W)
    for i,a in enumerate(n):
        if len(W[a].decompose())>1:print('PIECES',a,len(W[a].decompose()),[round(q.volume(),3) for q in W[a].decompose()][:8])
        for b in n[i+1:]+list(ex):
            g=W[a]^(W.get(b) or ex.get(b));v=g.volume()
            if v>.004:
                print(f'{a} x {b}: {v:.3f}',[round(c,1) for c in g.bounding_box()])
                if a+b in('door_trimdoor_screen','door_trimdoor_trim_handle_pull','door_trimdoor_trim_cup_holder'):print('     ',[(round(q.volume(),3),[round(c,1) for c in q.bounding_box()]) for q in sorted(g.decompose(),key=lambda q:-q.volume())[:5]])

    # travel of lever and knob
    U={**W,**ex}
    for nm,degs in(('door_inner_handle_lever',range(0,-36,-5)),('door_inner_lock_knob',range(-20,31,5))):
        for d in degs:
            g=W[nm].translate((-PX,-PY,0)).rotate((0,0,d)).translate((PX,PY,0));hit={k:round((g^q).volume(),4) for k,q in U.items() if k!=nm and (g^q).volume()>2e-4};print('SWING',nm,d,hit or 'clear')
    g=C.X(69,67.85,*LOCKNUT,.8,24);print('LOCK NUT',{k:round((g^q).volume(),4) for k,q in W.items() if (g^q).volume()>1e-4} or 'free')
    for y,z,a in NUTS:
        for R_ in(.82,1.1):
            g=C.X(69,68.22 if R_==1.1 else 67.9,y,z,R_ if R_==1.1 else .4,16);v={k:round((g^W[k]).volume(),4) for k in('door_screen','door_trim','door_trim_cup_holder') if (g^W[k]).volume()>1e-4}
            if v:print('NUT',y,z,R_,v)
