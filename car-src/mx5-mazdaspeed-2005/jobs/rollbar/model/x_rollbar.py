"""Hard Dog M2 Sport roll bar with double diagonals, its plates and fasteners, the padding, and the stock parts that are cut or moved for it.
Run:  ./b.sh jobs/rollbar/model/x_rollbar.py      writes jobs/rollbar/x_rollbar.blend
Driver's side is drawn, the passenger's parts are its mirror image (_r). Joints: jobs/rollbar/anchors.json, written by mkanchors.py from the numbers here.
Every number of the bar is in PLACE. Tube size, plates and fasteners are the maker's; the bends and the outline of the plates are estimates."""
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));SRC=os.path.dirname(os.path.dirname(os.path.dirname(HERE)));sys.path[:0]=[SRC+'/model',HERE]
from base import *
import csg,bmesh
from csg import M,union,cut,rod,rev,hull,pipe,paint,spline
from place import *
from tex_here import tex_here
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
mat('barblack',(27,28,30),.36,0,'cast',.06,uvs=.25,coat=.35);mat('foam',(30,30,31),.82,0,'rubber',.55,uvs=.5);mat('capblk',(25,25,26),.45,0,'rubber',.2,uvs=.4)
UP=ar(0,0,1);OUT=[]
def done(n,o,p,twin=True,late=0):
    """origin of the part = its joint. The passenger's twin shares the mesh"""
    p=V([float(v) for v in p]);o.name=o.data.name=n;o.data.transform(Matrix.Translation(-p)@o.matrix_world);o.matrix_world=Matrix.Translation(p);OUT.append(o)
    if late:o['late']=late
    if twin:
        t=o.copy();t.name=n+'_r';t.location=(-p.x,p.y,p.z);t.scale=(-1,1,1);col.objects.link(t);OUT.append(t)
    return o
def solid(n,g,m,p,twin=True,late=0):return done(n,csg.make(n,g.simplify(.003),m,col,MATS),p,twin,late)
mir=lambda g:g.mirror((1,0,0))
# ------------------------------------------------ the bar
wall=lambda pts,h,y,bev=0:csg.prism([(x,-z) for x,z in pts],h,(0,y,0),(0,1,0),(1,0,0),bev)                    # outline (x, z) of a plate that stands across the car, from y rearward
def dense(p,h=.1):
    p=np.array(p,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return np.stack([np.interp(np.arange(0,L[-1],h),L,p[:,i]) for i in range(3)],1)
def bead(ps,r=.27):
    """weld bead along a line: a smooth, low seam with faint ripples"""
    p=dense(spline(ps,6),.15);return pipe(p,lambda t:r*(1+.045*math.cos(t*len(p)*2*math.pi/4)),14,raw=True)
def saddle(a,d,other,r0,r=TUBE):
    """where a tube through a along d meets the surface of the centre line `other` (radius r0): the ring of its weld"""
    d=ar(*d)/np.linalg.norm(d);B=csg.basis(d);ps=[]
    for t in np.linspace(0,2*math.pi,33):
        o=ar(*a)+(B[:,0]*math.cos(t)+B[:,1]*math.sin(t))*r;lo,hi=0,8
        dist=lambda s:np.min(np.linalg.norm(other-(o+d*s),axis=1))
        ss=np.linspace(0,8,161);k=[s for s in ss if dist(s)<r0+.02];ps.append(o+d*(k[-1] if k else 0))
    return ps
def bar():
    h=hoop();leg=rear_leg();dg=diagonal();T=lambda p:pipe(p,TUBE,28,raw=True)
    half=[T(leg),T(dg)]
    H=dense(np.vstack([h,(h*ar(-1,1,1))[::-1]]));Lg=dense(leg)
    half.append(paint(bead(saddle(leg[0],leg[4]-leg[0],H,TUBE)),'barblack'))
    half.append(bead(saddle(dg[0],dg[-1]-dg[0],H,TUBE)));half.append(bead(saddle(dg[-1],dg[0]-dg[-1],Lg,TUBE)))
    f=wall(FRONT_PLATE,PL,FY,.03);f=cut(f,[rod((x,FY-1,z),(x,FY+2,z),.5,20) for x,z in FRONT_HOLES])
    rb=csg.prism([(y,-x) for x,y in REAR_PLATE],PL,(0,0,0),(0,0,1),(0,1,0),.03);rb=cut(rb,[rod((x,y,-1),(x,y,2),.5,20) for x,y in REAR_HOLES]);rb=rb.transform(SHELF)
    up=csg.prism([(y,-x) for x,y in UPPER_PLATE],PL,(0,0,UZ),(0,0,1),(0,1,0),.03);up=cut(up,[rod((*q,UZ-1),(*q,UZ+2),r,24) for q,r in((TOWER_BOLT,.6),(GUIDE_BOLT,.52))])
    t=csg.prism(REEL_TAB,PL,(TX,0,0),(1,0,0),(0,1,0),.03);t=cut(t,[rod((TX-1,REEL_BOLT[1],REEL_BOLT[2]),(TX+2,REEL_BOLT[1],REEL_BOLT[2]),.6,24)])
    half+=[f,rb,up,t]
    # welds of the plates: both sides of the leg on the front plate, round the rear leg, along the neck of the upper plate
    a=lambda z,s:(hoop_x(z)+s*1.2,FY-.32,z)
    half+=[bead([a(z,s) for z in np.linspace(HOOP_END+.3,FRONT_TOP-.3,6)],.38) for s in(-1,1)]
    foot=leg[-1];half.append(bead([shelf(foot[0]+math.cos(t)*TUBE*1.04,foot[1]+math.sin(t)*TUBE*1.12,PL+.05) for t in np.linspace(0,2*math.pi,25)]))
    half.append(bead([(hoop_x(UZ)+x,198+y,UZ+PL+.05) for x,y in((1.95,.2),(1.7,1.0),(1.1,1.65),(.3,1.95))],.28))
    half.append(bead([(TX-.04,FY+PL+.12,z) for z in np.linspace(-26.0,-24.3,5)],.2))
    g=union([T(h)]+half);g=union([g,mir(g)]);keep=M.cube((400,400,400)).translate((-200,0,-200))
    return g
B_=bar();solid('rollbar',B_.as_original(),'barblack',HOOP_AT,False)
# ------------------------------------------------ padding: split foam sleeve on the top tube, held by itself, seam underneath
def padding():
    h=hoop();p=np.vstack([h,(h*ar(-1,1,1))[::-1][1:]]);k=[q for q in p if q[2]>=PAD_LOW];g=[]
    body=pipe(k,PAD,32,raw=True)-pipe(p,TUBE+.02,32,raw=True)
    out=[]
    for e,q in((k[0],k[1]),(k[-1],k[-2])):d=ar(*q)-ar(*e);d/=np.linalg.norm(d);out.append(rod(e-d*2,e+d*.02,PAD*1.2,24))
    body=cut(body,out)
    # room for the diagonals and the rear legs, and the slit it was put on through
    leg=rear_leg();dg=diagonal();c=[pipe(q,TUBE+.35,20,raw=True) for q in(leg,dg)];c+=[mir(x) for x in c]
    slit=[M.cube((PAD_X*2,.22,3)).translate((-PAD_X,197.89,TOP-TUBE-2.9))]
    return cut(body,c+slit)
solid('rollbar_padding',padding().as_original(),'foam',(0,198,TOP+TUBE),False)
# ------------------------------------------------ fasteners. size in cm: bolt 3/8 = .476 radius, 7/16 = .556
hexr=lambda af:af/math.sqrt(3)
def hbolt(p,d,r,af,L):
    """hex bolt, head seated at p and facing d, shank L the other way, thread at its end"""
    p=ar(*p);d=ar(*d)/np.linalg.norm(d);q=lambda s:p+d*s;R=hexr(af);h=af*.62
    hd=rod(q(0),q(h),R,6)^rev([(0,-.1),(R*1.01,-.1),(R*1.01,h-.1),(R*.85,h),(0,h)],p,d,24)
    return union([paint(hd,'zinc'),paint(rod(q(.05),q(-max(.2,L-2.6)),r,20),'zinc'),csg.thread(q(-max(.15,L-2.65)),q(-L),r,.16,'zinc',14)])
def washer(p,d,ri,ro,t=.17):return paint(rev([(ri,0),(ro,0),(ro,t),(ri,t)],p,d,24),'zinc')
def locknut(p,d,af,r,flange=True):
    """nut seated at p, grows along d: flange, hexagon, crimped collar"""
    p=ar(*p);d=ar(*d)/np.linalg.norm(d);q=lambda s:p+d*s;R=hexr(af);return paint(union([rod(q(0),q(.12),R*1.28,24) if flange else rod(q(0),q(.1),R,6),rod(q(.1),q(.28),R*1.2,24,R*.95),rod(q(0),q(.75),R,6),rod(q(.7),q(1.0),R*.8,20,R*.72)])-rod(q(-1),q(2),r*.97,18),'zinc')
R38,A38=.476,1.43;R716,A716=.556,1.59
D=(0,-1,0)
g=[];n=[]
for x,z in FRONT_HOLES:
    g+=[washer((x,FY,z),D,.5,1.0),hbolt((x,FY-.17,z),D,R38,A38,3.18)];n+=[locknut((x,BY+BK,z),(0,1,0),A38,R38)]
solid('rollbar_front_bolts',union(g),'zinc',(FRONT_HOLES[0][0],FY,FRONT_HOLES[0][1]))
solid('rollbar_front_nuts',union(n),'zinc',(FRONT_HOLES[0][0],BY+BK,FRONT_HOLES[0][1]))
b=cut(wall(FRONT_BACKUP,BK,BY,.03),[rod((x,BY-1,z),(x,BY+2,z),.5,20) for x,z in FRONT_HOLES])
x1=max(p[0] for p in FRONT_BACKUP);b=union([b,csg.prism([(BY,-31.4),(BY+2.6,-31.4),(BY+2.6,-26.7),(BY,-26.7)],BK,(x1-BK,0,0),(1,0,0),(0,1,0),.03)])      # its outer edge is bent rearward along the side wall
solid('rollbar_front_backup',b,'barblack',(FRONT_HOLES[0][0],BY,FRONT_HOLES[0][1]))
g=[];n=[];N=SHELF[:3,2]
for x,y in REAR_HOLES:
    g+=[washer(shelf(x,y,PL),N,.5,.92),hbolt(shelf(x,y,PL+.17),N,R38,A38,3.18)];n+=[locknut(shelf(x,y,-SH-BK),-N,A38,R38)]
solid('rollbar_rear_bolts',union(g),'zinc',shelf(*REAR_HOLES[0],PL));solid('rollbar_rear_nuts',union(n),'zinc',shelf(*REAR_HOLES[0],-SH-BK))
b=csg.prism([(y,-x) for x,y in REAR_BACKUP],BK,(0,0,-SH-BK),(0,0,1),(0,1,0),.03);solid('rollbar_rear_backup',cut(b,[rod((x,y,-3),(x,y,1),.5,20) for x,y in REAR_HOLES]).transform(SHELF),'barblack',shelf(*REAR_HOLES[0],-SH))
# tower: spacer under the plate, bolt with its cap washer, snap cap
tz=TOWER_TOP
solid('rollbar_tower_spacer',rev([(.6,0),(1.1,0),(1.1,UZ-tz),(.6,UZ-tz)],(*TOWER_BOLT,tz),UP,32),'zinc',(*TOWER_BOLT,tz))
def capw(p,d):return paint(rev([(.62,0),(1.45,0),(1.45,.12),(1.3,.3),(1.2,.3),(1.2,.14),(.62,.14)],p,d,32),'capblk')
def cap(p,d):return rev([(0,.95),(1.0,.95),(1.36,.72),(1.5,.3),(1.52,.02),(1.47,.02),(1.36,.32),(1.24,.62),(.9,.82),(0,.82)],p,d,36)
solid('rollbar_tower_bolt',union([capw((*TOWER_BOLT,UZ+PL),UP),hbolt((*TOWER_BOLT,UZ+PL+.14),UP,R716,A716,5.7)]),'zinc',(*TOWER_BOLT,UZ+PL))
capat=(*TOWER_BOLT,UZ+PL+.13)
CAPH=1.35
def bigcap(p):
    p=ar(*p);return rev([(0,CAPH),(.95,CAPH),(1.32,CAPH-.25),(1.46,.4),(1.48,.0),(1.4,.0),(1.24,CAPH-.4),(.9,CAPH-.13),(0,CAPH-.13)],p,UP,36)
solid('rollbar_tower_cap',bigcap(capat),'capblk',capat,late=1)
solid('rollbar_reel_bolt',union([washer((TX,*REEL_BOLT[1:]),(-1,0,0),.58,1.2),hbolt((TX-.17,*REEL_BOLT[1:]),(-1,0,0),R716,A716,3.18)]),'zinc',(TX,*REEL_BOLT[1:]))
# ------------------------------------------------ stock parts that are moved or cut: taken from their finished files
def stock(f,*names):
    with bpy.data.libraries.load(f'{SRC}/jobs/{f}.blend') as(s,d):d.objects=list(names)
    for o in d.objects:col.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:o.data=o.data.copy();o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);o.name='stock_'+o.name
    return d.objects
GONE=[]
def boolean(o,cutters,op='DIFFERENCE'):
    """exact cut that keeps the texture places of the finished part"""
    c=csg.make('cutter',union(cutters),'capblk',col,MATS);c.data.materials.clear();c.data.materials.append(o.data.materials[0])
    m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.solver='EXACT';m.use_self=True;m.object=c;dep=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep)
    o.modifiers.clear();o.data=me;me.set_sharp_from_angle(angle=.7);bpy.data.objects.remove(c);return o
def twin_of(o):c=o.copy();c.data=o.data.copy();col.objects.link(c);return c
def loose(o,small=0):
    """drops the offcuts: keeps the largest piece, and the clips and feet that belong to the part (up to `small` cm)"""
    bm=bmesh.new();bm.from_mesh(o.data);seen=set();G=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];seen.add(v);g=[]
        while st:
            a=st.pop();g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen:seen.add(b);st.append(b)
        G.append(g)
    size=lambda g:np.ptp([x.co[:] for x in g],axis=0).max();top=max(G,key=size)
    bmesh.ops.delete(bm,geom=[v for g in G if g is not top and size(g)>small for v in g],context='VERTS');bm.to_mesh(o.data);bm.free();return o
box=lambda lo,hi:M.cube(tuple(float(b-a) for a,b in zip(lo,hi))).translate(tuple(float(v) for v in lo))
# belt guide: the same part, its web filed at the side, on a bushing between two washers, bolted to the inboard ear of the upper plate (maker's figure 3)
gd,wb,tg,qt,bz=stock('interior/x_interior','belt_guide','belt_webbing','belt_tongue','trim_quarter','belt_bezel');rm,=stock('interior/x_interior','trim_rear_mat')
gd.data.transform(Matrix.Translation((GUIDE_BOLT[0]-STOCK_GUIDE[0],GUIDE_BOLT[1]-STOCK_GUIDE[1],GUIDE_Z-STOCK_GUIDE[2])))
gz=GUIDE_Z
gd=boolean(gd,[box((30,203.0,-5),(60,220,gz+.004)),rod((*GUIDE_BOLT,gz-1),(*GUIDE_BOLT,gz+3),.73,32),box((GUIDE_BOLT[0]+1.95,GUIDE_BOLT[1]-3.2,gz-1),(60,GUIDE_BOLT[1]+4,gz+1.2))]);loose(gd)
w=csg.make('washer',washer((*GUIDE_BOLT,UZ+PL),UP,.5,1.25,WASH),'zinc',col,MATS)
with bpy.context.temp_override(active_object=gd,selected_editable_objects=[gd,w]):bpy.ops.object.join()
done('rollbar_belt_guide',gd,(*GUIDE_BOLT,UZ+PL))
q=lambda h:(*GUIDE_BOLT,h)
solid('rollbar_guide_bolt',union([paint(rev([(.5,0),(.7,0),(.7,.22),(.5,.22)],q(gz),UP,24),'brass'),washer(q(gz+.22),UP,.5,1.25),capw(q(gz+.39),UP),hbolt(q(gz+.53),UP,R38,A38,2.54),locknut(q(UZ),-UP,A38,R38,False)]),'zinc',q(gz+.2))
solid('rollbar_guide_cap',bigcap(q(gz+.52)),'capblk',q(gz+.52),late=1)
# ------------------------------------------------ belt: its two ends stay as they are, the way between them is new
exec(open(HERE+'/belt.py').read())
# ------------------------------------------------ side trim in two pieces, its slot open to the edge; slot frame with the inner end cut off
h=hoop();clear=[pipe(h,TUBE+.45,20,raw=True),wall(grow(FRONT_PLATE,.35),1.6,FY-.5),csg.prism(grow(REEL_TAB,.35),1.3,(TX-.5,0,0),(1,0,0),(0,1,0)),SLOT]
a=twin_of(qt);boolean(a,clear+[box((40,CUT_Y,-60),(80,230,20))]);loose(a,1.8);done('rollbar_trim_front',a,(66.05,195.5,-12),late=2)
boolean(qt,clear+[box((40,150,-60),(80,CUT_Y+.12,20))]);loose(qt,1.8);done('rollbar_trim_rear',qt,(60.5,214.3,6),late=2)
boolean(bz,[SLOT,box((50,195,-5),(70,204.35,20))]);loose(bz);done('rollbar_belt_bezel',bz,(60.5,204.9,6.9),late=2)
# rear mat: notched round the two front plates
fp=wall(grow(FRONT_PLATE,.5),6,FY-3);bot=box((min(p[0] for p in FRONT_PLATE)-.5,FY-3,-40),(75,FY+3,-28));boolean(rm,[fp,bot,mir(fp),mir(bot)]);loose(rm);done('rollbar_rear_mat',rm,(0,200.5,-23.5),False,2)
# fuel tank cover: notched at its rear corners round the rear legs
if os.path.exists(f'{SRC}/jobs/rear-body/x_rear_floor.blend'):
    try:
        tc,=stock('rear-body/x_rear_floor','fuel_tank_cover')
    except Exception:tc=None
    if tc:
        n=box((NOTCH[0],NOTCH[1],-20),(70,230,-10));boolean(tc,[n,mir(n)]);loose(tc);done('rollbar_tank_cover',tc,(0,212,-14.35),False,1)
for o in list(bpy.data.objects):
    if o not in OUT:bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True)
tex_here()                                               # finished parts bring the texture places of another computer
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'{SRC}/jobs/rollbar/x_rollbar.blend',compress=True)
os.makedirs(SRC+'/work',exist_ok=True)
print('SAVED',len(OUT),'objects',sum(len(o.data.polygons) for o in OUT),'faces')
