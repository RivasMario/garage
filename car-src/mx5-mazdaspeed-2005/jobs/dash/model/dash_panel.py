"""Center panel, radio, heater panel, transceiver, airbag switch, lighter and the frame that carries them.
Everything is built flat in panel coordinates (u passenger side, v down, w out: stored as x=u, y=-v, z=w) as exact solids and then set on the panel plane.
Numbers for faces come from the photos, straightened onto the panel plane (work/panel/rect.py)."""
import os;os.environ['DASH_FIRST']='panel'                                         # stays in the first model's coordinates, see place.py
from dashlib import *
import manifold3d as mf
begin()
CS=mf.CrossSection;RD=mf.JoinType.Round;PC=csg.paint;UN=csg.union;CUT=csg.cut
mat('radiogrip',(33,34,36),.62,0,'rubber',.8,uvs=.9);mat('trx',(66,69,74),.5,0,'rubber',.25,uvs=.5);mat('trxside',(58,61,66),.5,0,'rubber',.2,uvs=.5);mat('key',(98,101,106),.45);mat('btn',(26,27,29),.42,0,'rubber',.06,uvs=.3)
mat('natural',(214,209,192),.5);mat('lampgreen',(96,122,84),.4);mat('printgrey',(150,152,150),.5);mat('powergreen',(90,200,170),.5);mat('knobgrey',(92,95,99),.42,.3);mat('mirror',(120,118,112),.25,1)
mat('wgy',(128,130,132),.5);mat('wbk',(24,24,26),.5);mat('wlg',(140,206,96),.5);mat('ww',(224,224,220),.5);mat('wred',(186,30,36),.5);mat('wyel',(232,190,40),.5);mat('coil',(150,84,60),.5,.6)
mat('duct',(27,28,30),.7,0,'rubber',.3,uvs=.2);mat('galv',(120,122,124),.45,.7,'cast',.2,uvs=.4)
LW=Matrix.LocRotScale(PO,PR.to_quaternion(),None)                       # panel coordinates -> car
def lc(p):q=LW.inverted()@V(p);return (q.x,-q.y,q.z)                       # car point -> (u, v, w)
def jt(i):return lc(at(i))
GEO={}
# ---------------------------------------------------------------- shapes
def flat(pts):return CS([[(float(a),-float(b)) for a,b in pts][::-1]]) if area(pts)>0 else CS([[(float(a),-float(b)) for a,b in pts]])
def area(p):return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
def rr(u,v,w,h,r=.1,n=4):return flat([(u+a,v+b) for a,b in rrect(w,h,min(r,w/2-1e-3,h/2-1e-3),n)])
def sq(u,v,w,h):return flat([(u-w/2,v-h/2),(u+w/2,v-h/2),(u+w/2,v+h/2),(u-w/2,v+h/2)])
def circ(u,v,r,n=32):return CS.circle(r,n).translate((u,-v))
def off(c,d,n=12):return c.offset(d,RD,2,n)
def ex(c,w0,w1):return c.extrude(w1-w0).translate((0,0,w0))
E3=1e-3
def slab(c,w0,w1,rt=.1,rb=0,n=2):
    """convex plate with rounded front (rt) and back (rb) edges"""
    L=[]
    for r,s,w in((rb,1,w0),(rt,-1,w1)):
        if not r:L.append(ex(c,w if s>0 else w-E3,w+E3 if s>0 else w));continue
        for i in range(n+1):
            a=math.pi/2*i/n;d=r*(1-math.sin(a));h=r*(1-math.cos(a));z=w+s*h
            L.append(ex(off(c,-d) if d>1e-4 else c,min(z,z+s*E3),max(z,z+s*E3)))
    return csg.hull(*L)
def flare(c,w0,w1,r=.1,n=2):
    """cutter for a hole through a surface at w1, with a rounded mouth"""
    G=[ex(c,w0,w1+.5)]
    st=[(r*(1-math.cos(math.pi/2*i/n)),r*(1-math.sin(math.pi/2*(n-i)/n)) if 0 else r*(1-math.sin(math.pi/2*i/n))) for i in range(n+1)]   # (growth outwards, depth)
    q=[(g,w1-d) for g,d in st]
    for (g0,z0),(g1,z1) in zip(q[:-1],q[1:]):G.append(csg.hull(ex(off(c,g0) if g0 else c,z0-E3,z0),ex(off(c,g1),z1,z1+E3)))
    G.append(ex(off(c,r),w1,w1+.5));return UN(G)
def bx(u0,u1,v0,v1,w0,w1,r=.05,rt=None,rb=None):
    if not r and not rt and not rb:return mf.Manifold.cube((u1-u0,v1-v0,w1-w0)).translate((u0,-v1,w0))
    k=1 if r<=.03 else 2;c=rr((u0+u1)/2,(v0+v1)/2,u1-u0,v1-v0,max(r,.001),k);rt=r if rt is None else rt;rb=r if rb is None else rb;return slab(c,w0,w1,rt,rb,k)
def cy(u,v,w0,w1,r,n=24,r2=-1):return csg.rod((u,-v,w0),(u,-v,w1),r,max(8,int(n*.7)),r2)
def sp(u,v,pts,n=32):
    """profile (radius, w) spun about the axis at u, v"""
    return csg.rev(pts,(u,-v,0),(0,0,1),max(12,int(n*.72)))
def gear(u,v,r0,r1,n,w0,w1,duty=.42):
    """fluted ring: n teeth between r0 and r1"""
    p=[]
    for i in range(n):
        for a,r in((-duty,r0),(-duty*.7,r1),(duty*.7,r1),(duty,r0)):t=(i+a*.8)*2*math.pi/n;p.append((u+r*math.cos(t),v+r*math.sin(t)))
    return ex(flat(p),w0,w1)
def pipe(ps,r,n=8,k=6):return csg.pipe([(p[0],-p[1],p[2]) for p in ps],r,n,k)
def turn(g,u,v,deg):return g.translate((-u,v,0)).rotate((0,0,deg)).translate((u,-v,0))
def world(g):return g.transform(np.array(LW.inverted())[:3])                # solid made in car coordinates -> panel coordinates
def wbox(x,y,z,m=None):return world(mf.Manifold.cube((x[1]-x[0],y[1]-y[0],z[1]-z[0])).translate((x[0],y[0],z[0])))
def stroke(pts,w,n=6):
    return UN2([CS.batch_hull([CS.circle(w/2,n).translate((a[0],-a[1])),CS.circle(w/2,n).translate((b[0],-b[1]))]) for a,b in zip(pts[:-1],pts[1:])])
def UN2(l):return CS.batch_boolean(list(l),mf.OpType.Add)
def arc(u,v,r,a0,a1,w,n=None):
    n=n or max(2,int(abs(a1-a0)/12));A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
    return flat([(u+(r+w/2)*math.cos(a),v-(r+w/2)*math.sin(a)) for a in A]+[(u+(r-w/2)*math.cos(a),v-(r-w/2)*math.sin(a)) for a in A[::-1]])
FI='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
# ---------------------------------------------------------------- printed marks: flat faces .012 above their surface
DEC=[]
def ink(c,w,m='printw'):
    q=ex(c,0,.1).to_mesh64();vs=np.array(q.vert_properties)[:,:3];t=np.array(q.tri_verts);t=t[(vs[t][:,:,2]>.05).all(1)]
    u,i=np.unique(t,return_inverse=True);p=vs[u];p[:,2]=w+.012;DEC.append(obj('n',p.tolist(),i.reshape(-1,3).tolist(),m))
def word(s,u,v,w,size,m='printw',sx=1,font=None,res=2,width=None,bold=0,deg=0):
    c=bpy.data.curves.new('n','FONT');c.body=s;c.size=size*(1.2 if width else 1.08);c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=res;c.offset=bold
    font=font or FI;c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('n',c);lib.col.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    if width:x=[a.co.x for a in me.vertices];sx=width/(max(x)-min(x))
    me.transform(Matrix.Translation((u,-v,w+.012))@Matrix.Rotation(math.radians(deg),4,'Z')@Matrix.Diagonal((sx,1,1,1)))
    if me.polygons and me.polygons[0].normal.z<0:me.flip_normals()
    me.materials.clear();me.materials.append(MATS[m]);q=bpy.data.objects.new('n',me);lib.col.objects.link(q);DEC.append(q)
def tidy(o,g=2.9):
    """a coarse grid keeps every edge short enough for the baked shading, flat areas become single faces inside its cells"""
    bm=bmesh.new();bm.from_mesh(o.data);lim=math.radians(.4);S_={'MATERIAL','SEAM'}
    bmesh.ops.dissolve_limit(bm,angle_limit=lim,use_dissolve_boundaries=False,verts=bm.verts,edges=bm.edges,delimit=S_)
    for ax in range(3):
        c=[q.co[ax] for q in bm.verts];lo,hi=min(c),max(c);n=math.ceil((hi-lo)/g)
        for k in range(1,n):
            p=[0,0,0];p[ax]=lo+(hi-lo)*k/n;d=[0,0,0];d[ax]=1
            es={e for e in bm.edges if e.calc_length()>2.95 and abs(e.verts[0].co[ax]-e.verts[1].co[ax])>.5};fs={f for e in es for f in e.link_faces}
            if fs:
                geom=list(fs)+list({e for f in fs for e in f.edges})+list({q for f in fs for q in f.verts});r=bmesh.ops.bisect_plane(bm,geom=geom,plane_co=p,plane_no=d,dist=1e-4)
                for e in r['geom_cut']:
                    if isinstance(e,bmesh.types.BMEdge):e.seam=True
    bmesh.ops.dissolve_limit(bm,angle_limit=lim,use_dissolve_boundaries=False,verts=bm.verts,edges=bm.edges,delimit=S_)
    for e in bm.edges:e.seam=False
    bm.to_mesh(o.data);bm.free();o.data.set_sharp_from_angle(angle=math.radians(44))
def out(name,g,m,org,bend=None,ang=44):
    """solid + its prints -> one object standing on the panel plane; org = joint id or (u,v,w) of its origin"""
    global DEC
    g=UN(g) if isinstance(g,list) else g;g=g.simplify(4e-4 if name.startswith('dash_center_panel') or name.startswith('dash_airbag_switch') else 4e-3 if name=='dash_center_frame' else 1.5e-3);GEO[name]=g
    o=csg.make(name,g,m,lib.col,MATS,ang)
    if bend:bend(o)
    tidy(o)
    o=join(name,[o]+DEC);DEC=[];o.data.transform(LW);p=at(org) if isinstance(org,str) else LW@V((org[0],-org[1],org[2]));origin(o,p)
    print(f'{name:28s}{sum(len(f.vertices)-2 for f in o.data.polygons):7d}');return o
# ================================================================ center panel
def HW(v):return 11.6-2.3*max(0,(v-7)/16.5)**2                               # half width: photos and manual 4688 show it narrow towards the console
TOP,BOT=-2.7,23.5
def outline():
    r=2.2;p=[(11.6-r+r*math.cos(a),TOP+r-r*math.sin(a)) for a in [math.pi/2*i/8 for i in range(8,-1,-1)]]
    p+=[(HW(v),v) for v in (7,9,11,13,15,17,19,21,22.2)];h=HW(23);p+=[(h-.08,23.0),(h-.25,23.33),(h-.6,BOT)]
    return flat(p+[(-a,b) for a,b in p[::-1]])
OUT=outline();OPEN=rr(0,7.6,20,17.8,.45,4)
def B(v):
    """how far the surface stands out of the plane at v: a hair more at the switch, then a lip that curls out to the console"""
    t=min(1,max(0,(v-15)/4));s=.1*t*t*(3-2*t);return s+.5*(min(1,max(0,(v-21.9)/1.6)))**2
def bendpanel(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    for v in list(np.arange(15,19.01,1.0))+list(np.linspace(21.9,23.5,6)):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-float(v),0),plane_no=(0,1,0),dist=1e-4)
    for q in bm.verts:q.co.z+=B(-q.co.y)
    bm.to_mesh(o.data);bm.free();o.data.set_sharp_from_angle(angle=math.radians(44))
SU,SV,SW=jt('panel.airbag_switch');LU,LV,LWJ=jt('panel.lighter')
def swface(d=0,n=4):
    """outline of the switch plate (manual 2942): left end leans in and is well rounded at the bottom"""
    q=[(-5.8,-2.2,.5),(5.3,-2.2,.45),(5.8,2.2,.5),(-4.3,2.2,1.7)];o=[]
    for i,(x,y,r) in enumerate(q):
        a=V((q[i-1][0]-x,q[i-1][1]-y)).normalized();b=V((q[(i+1)%4][0]-x,q[(i+1)%4][1]-y)).normalized();h=a.angle(b)/2;c=V((x,y))+(a+b).normalized()*r/math.sin(h)
        p=V((x,y))+a*r/math.tan(h);e=V((x,y))+b*r/math.tan(h);a0=math.atan2(p.y-c.y,p.x-c.x);a1=math.atan2(e.y-c.y,e.x-c.x);d_=(a1-a0+math.pi)%(2*math.pi)-math.pi
        o+=[(SU+c.x+r*math.cos(a0+d_*k/n),SV+c.y+r*math.sin(a0+d_*k/n)) for k in range(n+1)]
    c=flat(o);return off(c,d) if d else c
CLIPS=[(j,)+jt('panel.clip_'+j) for j in('a1','a2','a3','a4','b1','b2')]
TONGUE=lambda:mf.Manifold.cube((18.84,3.0,.5)).translate((-9.42,1.02,-1.43))      # room of the upper dash's lip that holds the clips B
def clip_a(u,v,w):
    """nylon arrow clip: straight neck in the slot, two springy barbs behind it (manual 4514, A)"""
    s=lambda h,w0,w1,h2=None:csg.hull(bx(u-.15,u+.15,v-h,v+h,w1-.01,w1,0),bx(u-.15,u+.15,v-(h2 or h),v+(h2 or h),w0,w0+.01,0))
    g=UN([s(.38,w-.16,w+.24),s(.6,w-1.25,w-.42,.2),csg.hull(bx(u-.15,u+.15,v-.38,v+.38,w-.16,w-.15,0),bx(u-.15,u+.15,v-.6,v+.6,w-.43,w-.42,0)),bx(u-.23,u+.23,v-.62,v+.62,w+.17,w+.3,.04)])
    return PC(CUT(g,[bx(u-.3,u+.3,v-.07,v+.07,w-1.05,w-.1,.0)]),'natural')
def clip_b(u,v,w):
    """straight tongue (manual 4514, B)"""
    q=[(-.45,-.15),(.45,-.15),(.45,.15),(-.45,.15)];t=lambda s,z:ex(flat([(u+a*s,v+b*s) for a,b in q]),z,z+.01)
    return UN([csg.hull(t(1,w+.6),t(1,w-1.0),t(.7,w-1.35)),csg.hull(t(.3,w-.62),t(.3,w-.3)).translate((0,.09,0)),bx(u-.06,u+.06,v+.1,v+.42,w+.12,w+.6,0)])
def screwear(s):
    u,v,w=jt('panel.screw_l' if s<0 else 'panel.screw_r');b=B(24)                 # everything under the lip is bent out by b later
    c=UN2([CS.batch_hull([circ(u,v,.78,20),rr(u+s*.55,23.2,2.6,.5,.1)])]);g=[ex(c,w-.25-b,w-b),bx(u-1.05*1,u-.9,23.2,24.3,w-.55-b,w-.05-b,.03),bx(u+.9,u+1.05,23.2,24.3,w-.55-b,w-.05-b,.03)]
    g+=[bx(min(u+s*.5,s*8.6),max(u+s*.5,s*8.6),23.15,23.45,-.9-b*.2,w-b+.02,.02)]
    return CUT(UN(g),[cy(u,v,-2,1,.27,20),bx(u-.27,u+.27,24.1,24.1+.27,-2,1,0)])
def panel(cutout):
    body=slab(OUT,-.9,0,.34,0,4);IN=off(OUT,-.3)
    cav=[ex(IN,-2,-.3)];g=CUT(body,cav)
    g=UN([g,CUT(ex(OUT,-.35,-.25),[])]) if 0 else g
    A=[g,ex(off(OPEN,.25),-1.05,-.2)];C=[flare(OPEN,-3,0,.16,3)]
    # stiffening ribs between the wall and the lip of the opening
    for v in(-.4,4.2,6.6,9.2,10.7,14.6):
        for s in(-1,1):A.append(bx(min(s*10.2,s*(HW(v)-.2)),max(s*10.2,s*(HW(v)-.2)),v-.08,v+.08,-.8,-.25,0))
    for u in(-8.2,-2.6,0,2.6,8.2):A.append(bx(u-.08,u+.08,-2.5,-1.4,-.8,-.25,0))
    for j,u,v,w in CLIPS:
        if j[0]=='a':
            s=1 if u>0 else -1;q=min(HW(v)-.05,abs(u)+.55);A+=[bx(min(s*10.15,s*q),max(s*10.15,s*q),v-.66,v+.66,-.92,-.25,.04)];q=min(q,HW(v)-.36);A.append(bx(min(s*10.15,s*q),max(s*10.15,s*q),v-.66,v+.66,-1.196,-.8,0))      # foot on the frame, clear of the flange of the lower dash
        else:A.append(bx(u-.6,u+.6,v-.3,v+.75,-.8,-.25,.04))
    if not cutout:
        P=swface(.05);A.append(ex(swface(.42),-.66,-.25));C+=[ex(P,-.285,1),ex(swface(-.4),-3,1)]
        for d in(-3.1,1.1):C.append(bx(SU+d-.85,SU+d+.85,SV-2.02,SV+2.02,-3,1,0))      # room for the snap tabs
        w=-LWJ                                                                                  # these are bent out by .1 later
        A.append(CUT(sp(LU,LV,[(0,-.9),(1.8,-.9),(1.86,-.84),(1.86,-.05),(2.2,-.05),(2.19,.06),(2.12,.17),(2.0,.25),(1.86,.28),(0,.28)],56),[]))
        C+=[cy(LU,LV,-3,2,1.45,56),sp(LU,LV,[(0,.19),(1.72,.19),(1.76,.23),(1.82,.29),(1.82,1),(0,1)],56),bx(LU-.2,LU+.2,LV-1.62,LV+1.62,-3,2,0)]
        for s in(-1,1):A.append(bx(min(s*9.6,s*8.0),max(s*9.6,s*8.0),19.92,20.08,-.8,-.25,0)) if s<0 else A.append(bx(8.3,9.7,19.92,20.08,-.8,-.25,0))
        for u in(-7,-4.4,-1.8,.8,6.6):
            A.append(bx(u-.08,u+.08,16.7,SV-2.3 if u<5 else LV-1.7,-.8,-.25,0));A.append(bx(u-.08 if u>-7 else -5.98,u+.08 if u>-7 else -5.82,SV+2.3 if u<5 else LV+1.7,23.25,-.8,-.25,0))
        A.append(bx(3.75,3.91,16.7,23.25,-.8,-.25,0))
        c=rr(0,24.25,11.6,2.0,.35);b=B(24);A.append(ex(c,.28-b-.28,.28-b));A.append(bx(-5.6,5.6,23.2,23.45,-.7,.3-b,.03))             # the step under the console's lip
        for u in(-4,0,4):C.append(ex(rr(u,25.1,1.6,.7,.15),-2,2))
    A+=[screwear(-1),screwear(1)];C.append(TONGUE())
    if cutout:                                                                   # hand-made cut: the lower face is gone between two narrow rails
        rng=np.random.RandomState(4);n=15;V_=np.linspace(16.0,23.62,n);L=[-8.92+.05*rng.randn()+(.12 if i in(5,6) else 0) for i in range(n)];R=[8.88+.05*rng.randn()-(.1 if i==9 else 0) for i in range(n)]
        hole=flat([(a,b) for a,b in zip(L,V_)]+[(a,b) for a,b in list(zip(R,V_))[::-1]]);C.append(ex(hole,-3,3).translate((0,0,0)))
    g=CUT(UN(A),C)
    if cutout:g=max(g.decompose(),key=lambda s:s.volume())
    g=PC(g,'panelblk');K=[clip_a(u,v,w) if j[0]=='a' else PC(clip_b(u,v,w),'panelblk') for j,u,v,w in CLIPS]
    return UN([g]+K)
for n,c in(('dash_center_panel',0),('dash_center_panel_cut',1)):
    o=out(n,panel(c),'panelblk',(0,10.4,0),bendpanel)
G=[]
for k in('panel.screw_l','panel.screw_r'):
    u,v,w=jt(k);h=sp(u,v,[(0,w+.01),(.52,w+.01),(.54,w+.05),(.45,w+.155),(.25,w+.235),(0,w+.25)],28);R_=.34
    x=UN([csg.hull(ex(rr(u,v,.1,.52,.01,1),w+.12,w+.13),ex(rr(u,v,.12,.66,.01,1),w+.3,w+.31)),csg.hull(ex(rr(u,v,.52,.1,.01,1),w+.12,w+.13),ex(rr(u,v,.66,.12,.01,1),w+.3,w+.31))])
    th=csg.thread((u,-v,w+.02),(u,-v,w-1.35),.235,.27,'steelblk',8);tip=cy(u,v,w-1.62,w-1.33,.06,12,.19);G.append(PC(UN([CUT(h,[x]),th,tip]),'zinc'))
out('dash_center_panel_screws',G,'zinc',(0,)+jt('panel.screw_l')[1:])
# ================================================================ radio
PLU,PLV,PLW=jt('plug.radio');PLUGS=((PLU-.72,3.0,8),(PLU+1.62,1.4,4))      # middle, width, places in a row of the two sockets: 16-way, 8-way
def radio():
    RU,RV,_=jt('panel.radio');RV0=RV-5;f=lambda u:RU+u;y=lambda v:RV0+v
    case=PC(CUT(bx(f(-8.75),f(8.75),y(.15),y(9.85),-5.05,-.8,.06),[bx(f(-7.5+i*2.7),f(-6.1+i*2.7),y(9.5),y(10),-3.8,-2.2,.0) for i in range(6)]),'galv')
    nose=PC(CUT(slab(rr(f(0),y(5),17.8,10,.12),-.85,0,.06),[bx(f(-7.88),f(8.5),y(.22),y(8.92),-.12,1,.0)]),'gloss')
    scr=PC(slab(rr(f(.31),y(4.57),16.34,8.66,.05),-.14,-.05,.03),'screen')
    strip=PC(slab(flat([(f(-7.85),y(9.0)),(f(8.35),y(9.0)),(f(8.72),y(9.82)),(f(-7.85),y(9.82))]),-.05,.05,.03),'trxside')
    # button column with its bright zigzag line
    z=[(-8.82,.12),(-8.18,.55),(-8.08,.75),(-8.08,2.95),(-8.18,3.2),(-8.72,3.85),(-8.8,4.2),(-8.8,6.0),(-8.7,6.3),(-8.14,6.85),(-8.08,7.05),(-8.08,9.2),(-8.18,9.45),(-8.84,9.88)]
    col=PC(ex(flat([(f(a),y(b)) for a,b in [(-8.87,.1)]+[(p[0]-.03,p[1]) for p in z]+[(-8.87,9.9)]]),-.05,.07),'gloss')
    zl=PC(UN([csg.hull(cy(f(a[0]),y(a[1]),-.05,.085,.032,6),cy(f(b[0]),y(b[1]),-.05,.085,.032,6)) for a,b in zip(z[:-1],z[1:])]),'silver')
    zl2=PC(UN([csg.hull(cy(f(a[0]+.09),y(a[1]),-.05,.05,.02,6),cy(f(b[0]+.09),y(b[1]),-.05,.05,.02,6)) for a,b in zip(z[:-1],z[1:])]),'silver')
    ku,kv=f(-8.43),y(5.28);knob=PC(sp(ku,kv,[(0,-.05),(.52,-.05),(.52,.3),(.6,.34),(.63,.4),(.63,.78),(.585,.84),(0,.79)],32),'chrome');kn=PC(UN([turn(bx(ku+.61,ku+.655,kv-.03,kv+.03,.4,.74,0),ku,kv,a) for a in range(0,360,30)]),'mirror')
    kf=PC(sp(ku,kv,[(0,.78),(.55,.78),(.55,.846),(.52,.85),(.47,.815),(0,.80)],36),'mirror')
    # back: fins, connector block, aerial socket, vents
    bk=[PC(bx(f(3.8+i*.76),f(4.07+i*.76),y(1),y(6.4),-5.75,-5.0,0),'steelblk') for i in range(6)]+[PC(bx(f(3.6),f(8.1),y(.9),y(6.5),-5.2,-5.0,.03),'steelblk')]
    cn=PC(CUT(bx(PLU-2.5,PLU+2.5,PLV-1.2,PLV+1.2,PLW,-5.0,.06),[ex(rr(u,PLV,w+.08,2.0,.08,1),PLW-1,-5.2) for u,w,n in PLUGS]+[bx(u-.32,u+.32,PLV-1.3,PLV-.9,PLW-1,-5.7,0) for u,w,n in PLUGS]),'btn')
    pins=[PC(bx(u+(i-(n-1)/2)*.35-.045,u+(i-(n-1)/2)*.35+.045,PLV+v-.045,PLV+v+.045,-6.0,-5.15,0),'brass') for u,w,n in PLUGS for i in range(n) for v in(-.42,.42)]
    ant=PC(CUT(cy(f(1.4),y(2.2),-5.9,-5.0,.62,24),[cy(f(1.4),y(2.2),-7,-5.3,.42,20)]),'steel');jk=[]
    for i,c in enumerate(('wred','ww','wbk','wyel')):jk.append(PC(CUT(cy(f(-.9+i*1.5),y(7.6),-5.7,-5.0,.42,17),[cy(f(-.9+i*1.5),y(7.6),-7,-5.2,.3,12)]),c));jk.append(PC(cy(f(-.9+i*1.5),y(7.6),-5.6,-5.1,.12,8),'brass'))
    # prints
    ink(CUTC(circ(f(-8.63),y(1.3),.155,20),circ(f(-8.63),y(1.3),.125,20)),.07);ink(rr(f(-8.63),y(1.28),.09,.17,.045,2),.07);ink(arc(f(-8.63),y(1.31),.08,190,350,.02),.07)
    word('MODE',f(-8.6),y(2.68),.07,.17,width=.44,font=FO,res=1)
    ink(UN2([arc(f(-8.45),y(4.05),.085,-230,50,.022),rr(f(-8.45),y(3.99),.022,.11,.005,1)]),-.05);ink(UN2([flat([(f(-8.55),y(4.3)),(f(-8.5),y(4.3)),(f(-8.42),y(4.23)),(f(-8.42),y(4.42)),(f(-8.5),y(4.35)),(f(-8.55),y(4.35))]),stroke([(f(-8.37),y(4.28)),(f(-8.29),y(4.38))],.02,4),stroke([(f(-8.29),y(4.28)),(f(-8.37),y(4.38))],.02,4)]),-.05)
    for v,s_ in((7.58,1),(8.9,-1)):
        for d in(-.1,.1):ink(flat([(f(-8.58+d-s_*.09),y(v-.08)),(f(-8.58+d+s_*.09),y(v)),(f(-8.58+d-s_*.09),y(v+.08))]),.07)
    word('DCPA724W',f(-6.25),y(9.4),.05,.26,width=1.62,font=FO);ink(rr(f(-.28),y(9.38),.62,.6,.03,2),.05);word('Dual',f(-.28),y(9.39),.063,.36,'btn',width=.52,font=FA)
    ink(rr(f(5.25),y(9.4),1.05,.24,.03,2),.05);word('MOSFET',f(5.25),y(9.4),.063,.19,'btn',width=.9,font=FO,res=1);ink(rr(f(6.4),y(9.4),.19,.3,.095,4),.05);ink(stroke([(f(6.35),y(9.35)),(f(6.45),y(9.45)),(f(6.4),y(9.5)),(f(6.4),y(9.3)),(f(6.45),y(9.35)),(f(6.35),y(9.45))],.018,4),.063,'trxside')
    word('Bluetooth',f(7.12),y(9.4),.05,.27,width=1.12)
    return out('dash_radio',[case,nose,scr,strip,col,zl,zl2,knob,kn,kf,cn,ant]+bk+pins+jk,'btn',(RU,RV,0))
def CUTC(a,*b):return CS.batch_boolean([a]+list(b),mf.OpType.Subtract)
radio()
def trim():
    o=rr(0,4.87,19.88,12.16,.35,4);i=rr(0,5,17.96,10.16,.16,3);g=CUT(slab(o,-1.1,.12,.12,.03,3),[flare(i,-3,.12,.14,3),ex(rr(0,4.87,19.3,11.6,.2),-3,-.25)])
    g=UN([g,CUT(ex(off(i,.2),-1.0,-.2),[ex(i,-3,1)])]+[CUT(UN([bx(u-.06,u+.06,-1.0,10.9,-.9,-.2,.01)]),[ex(off(i,.1),-3,1)]) for u in(-6,0,6)]+[CUT(bx(-9.75,9.75,v-.06,v+.06,-.9,-.2,.01),[ex(off(i,.1),-3,1)]) for v in(5,)])
    for s in(-1,1):g=UN([g,bx(*sorted((s*9.5,s*9.92)),3.85,5.35,-1.195,-.3,0),CUT(UN([cy(s*9.75,4.6,-1.5,-1.18,.27,14),cy(s*9.75,4.6,-1.9,-1.47,.2,14,.38)]),[bx(s*9.75-.05,s*9.75+.05,4,5.2,-2,-1.25,0)])])
    return out('dash_radio_trim',PC(CUT(g,[TONGUE()]),'radiogrip'),'radiogrip',(0,5,0))
trim()
# ================================================================ heater panel
def pointer(u,v,r,deg,w0,mark=1):
    """round base with a waisted bar handle and a white mark at one end; deg = where the mark points"""
    b=sp(u,v,[(0,w0),(r,w0),(r,w0+.28),(r-.06,w0+.36),(r*.8,w0+.42),(0,w0+.42)],34)
    q=lambda k,h,w:slab(rr(u,v,2*r*k,h,h/2-.01,5),w0+.3,w,.16,0,3)
    h=csg.hull(slab(rr(u,v,2*r*.99,.78,.38,4),w0+.36,w0+.4,.02),slab(rr(u,v,2*r*.93,.4,.19,4),w0+.4,w0+1.25,.14,0,3))
    m=PC(slab(rr(u+r*.62,v,r*.56,.17,.08,3),w0+1.2,w0+1.262,.02),'printw')
    return PC(UN([turn(h,u,v,deg),b]),'btn'),turn(m,u,v,deg)
def hx(U):return (U+.25)*.98
def person(u,v,s=1,flip=1):
    f=lambda a,b:(u+flip*a*s,v+b*s);return UN2([circ(*f(.02,-.17),.055*s,8),stroke([f(.0,-.06),f(-.02,.12),f(.14,.12),f(.14,.26)],.07*s,4)])
def arrow(u,v,deg,s=.12):
    a=math.radians(deg);d=V((math.cos(a),-math.sin(a)));n=V((-d.y,d.x));p=V((u,v));return flat([tuple(p+d*s),tuple(p-d*s*.3+n*s*.75),tuple(p-d*s*.3-n*s*.75)])
def shield(u,v,s=1,rect=0,m=1):
    f=lambda a,b:(u+a*s,v+b*s);o=[(-.3,-.2),(-.15,-.245),(.15,-.245),(.3,-.2),(.2,.17),(-.2,.17)] if not rect else [(-.32,-.22),(.32,-.22),(.32,.2),(-.32,.2)]
    c=flat([f(a,b) for a,b in o]);r=CUTC(c,off(c,-.045*s));wv=[stroke([f(x+.03,.24),f(x-.03,.12),f(x+.03,0),f(x-.02,-.12)],.045*s,4) for x in(-.13,0,.13)];return UN2([r]+wv)
def car(u,v,rec):
    f=lambda a,b:(u+a,v+b);b=[f(-.4,.1),f(-.4,-.02),f(-.22,-.05),f(-.1,-.17),f(.13,-.17),f(.24,-.04),f(.4,.0),f(.4,.1)]
    w=[CUTC(circ(u+x,v+.1,.08,10),circ(u+x,v+.1,.04,8)) for x in(-.22,.22)];g=[stroke(b+[b[0]],.035,4)]+w
    a=stroke([f(-.1,-.0),f(.1,0),f(.1,-.08),f(-.02,-.08)],.03,4) if rec else stroke([f(-.42,-.2),f(-.05,-.05)],.03,4);h=arrow(u-.06,v-.08,180,.07) if rec else arrow(u+.0,v-.03,-22,.08)
    return UN2(g+[a,h])
def heater():
    HU,HV,_=jt('panel.heater');F=0.0;t=lambda U,Vv:(hx(U)+HU,Vv-13.8+HV)
    face=rr(HU,HV,16.86,5.4,.12,2);pl=slab(face,-.45,F,.07);ends=[]
    cu,cv=t(-3.0,13),0
    base=slab(rr(HU,HV,18.4,5.4,.08,2),-1.12,-.38,.04,.03)
    box=UN([bx(HU-8.45,HU+8.45,HV-2.45,HV+2.45,-6.3,-1.0,.03),csg.hull(bx(HU-8.0,HU+8.0,HV-2.3,HV+2.3,-6.4,-6.2,.05),bx(HU-7.4,HU+7.4,HV-2.0,HV+.9,-8.6,-8.5,.05))]);G=[];C=[]
    dials=[(t(-6.58,13.75),2.3,1.45),(t(-.32,13.15),1.52,.86),(t(5.98,13.75),2.42,1.45)]
    for (u,v),R_,k in dials:C.append(cy(u,v,-.3,2,R_-.02,42))
    slots=[]
    for U in(-3.02,2.44):
        u,v=t(U,13);C.append(ex(rr(u,v,1.56,3.36,.42,4),-.3,2))
    su,sv=t(-.33,15.77);C.append(ex(rr(su,sv,7.8,1.28,.2,4),-.13,2));C.append(ex(rr(t(-.4,0)[0],t(0,15.72)[1],5.3,.46,.08,3),-.75,2))
    sl=[]
    for s in(-1,1):                                                          # end strips: slots of the missing covers
        e=HU+s*8.82
        for v,h,wd in((-1.85,.26,.2),(-1.05,.42,.22),(1.05,.5,.22),(1.75,.24,.2)):C.append(bx(e-wd+s*.06,e+wd+s*.06,HV+v-h/2,HV+v+h/2,-.95,1,.0))
        for v in(-2.4,2.4):G.append(PC(CUT(sp(e+s*.05,HV+v,[(0,-.4),(.18,-.4),(.18,-.33),(.12,-.26),(0,-.26)],12),[bx(e+s*.05-.03,e+s*.05+.03,HV+v-.1,HV+v+.1,-.31,0,0)]),'steel'))
        C.append(bx(e-.12,e+.12,HV-.35,HV+.35,-.6,1,.05))
    b=PC(CUT(UN([pl,base]),C),'panelblk');G+=[b,PC(box,'btn')]
    fu_,fv_=dials[1][0];G.append(PC(sp(fu_,fv_,[(0,-.32),(1.46,-.32),(1.46,.02),(1.43,.07),(1.38,.08),(1.34,.05),(1.32,-.04),(.94,-.06),(.94,-.12),(0,-.12)],39),'panelblk'))
    for (u,v),R_,k in (dials[0],dials[2]):G.append(PC(sp(u,v,[(0,-.32),(R_-.06,-.32),(R_-.06,.03),(R_-.11,.1),(R_-.2,.11),(R_-.42,-.02),(k+.08,-.06),(k+.08,-.12),(0,-.12)],42),'panelblk'))
    for (d,dg) in zip(dials,(228,138,-20)):G+=pointer(d[0][0],d[0][1],d[2],dg,-.13)
    # dial prints lie on the shallow floor between knob and rim
    def on(R_,k,r):a,b_=R_-.42,k+.08;t_=(r-b_)/(a-b_);return -.06+.04*min(1,max(0,t_)) if r<=a else -.02+(r-a)/.18*.12
    (u,v),R_,k=dials[0];r=1.76;w=on(R_,k,r)+.012
    A=[226,199,172,146,122,103,91]
    for a0,a1 in zip(A[:-1],A[1:]):ink(arc(u,v,r,a0-1,a1+1,.17,3),w,'printblue')
    A=[91,72,58,45,30,12,-10,-28,-46]
    for a0,a1 in zip(A[:-1],A[1:]):ink(arc(u,v,r,a0-1,a1+1,.17,3),w,'printred')
    (u,v),R_,k=dials[1]
    for i,a in enumerate((152,120,90,60,28)):q=math.radians(a);word(str(i),u+1.12*math.cos(q),v-1.12*math.sin(q),-.045,.3)
    q=math.radians(176);fu,fv=u+1.12*math.cos(q),v-1.12*math.sin(q);ink(UN2([CS.batch_hull([circ(fu,fv,.03,6),circ(fu+.1*math.cos(a),fv+.1*math.sin(a),.048,8)]) for a in(.5,.5+math.pi/2,.5+math.pi,.5+1.5*math.pi)]),-.045)
    (u,v),R_,k=dials[2];r=1.76;w=.0
    for a0,a1 in((136,146),(43,2),(-23,-72),(-113,-152)):ink(arc(u,v,r,a0,a1,.12),w)
    P=lambda a,rr_=1.8:(u+rr_*math.cos(math.radians(a)),v-rr_*math.sin(math.radians(a)))
    ink(shield(*P(121,1.95),.95),.03);ink(arrow(*P(147,1.74),225,.13),w)
    a=P(56,1.9);ink(UN2([person(a[0]+.05,a[1],.95),arrow(a[0]-.17,a[1]-.05,0,.1)]),.02);a=P(-10,1.72);ink(UN2([person(a[0],a[1],.95),arrow(a[0]-.17,a[1]-.05,0,.09),arrow(a[0]-.05,a[1]+.24,-60,.09)]),w)
    a=P(-93,1.72);ink(UN2([person(a[0],a[1],.95),arrow(a[0]-.08,a[1]+.22,-60,.1)]),w);a=P(-172,1.78);ink(shield(a[0],a[1]-.18,.7),w,'printgrey');ink(UN2([person(a[0]-.02,a[1]+.27,.8),arrow(a[0]-.2,a[1]+.3,-60,.08)]),w)
    # push buttons: tilted cap with lamp window and grip dots above, printed key below
    for U,lm,kind in((-3.02,'lampgreen',0),(2.44,'amber',1)):
        u,v=t(U,13)
        cap=csg.hull(slab(rr(u,v-.83,1.36,1.5,.36,3),-.3,.1,.08),slab(rr(u,v-.28,1.34,.4,.1,3),-.3,.34,.08));key=slab(rr(u,v+.87,1.38,1.42,.3,3),-.3,.03,.07)
        G+=[PC(CUT(cap,[ex(rr(u,v-.62,.62,.28,.05,2),.1,1)]),'btn'),PC(key,'panelblk'),PC(slab(rr(u,v-.62,.56,.22,.04,2),0,.2,.02),lm)]
        for i in range(9):
            for j_ in range(3):ink(sq(u-.44+i*.11,v-.3+j_*.1,.06,.055),.345,'printgrey')
        if kind:ink(shield(u,v+.87,1.05,1),.03)
        else:word('A/C',u,v+.87,.03,.52,width=.92)
    u,v=t(-3.72,15.62);ink(car(u,v,1),-.13);u,v=t(3.05,15.62);ink(car(u,v,0),-.13)
    for d in(-2.92,2.52):G.append(PC(bx(t(d,0)[0]-.02,t(d,0)[0]+.02,sv-.6,sv+.6,-.14,-.09,0),'btn'))
    u,v=t(.98,15.78);G+=[PC(UN([slab(rr(u,v,1.72,1.12,.18,3),-.1,.78,.16,0,3),bx(u-.5,u+.5,v-.2,v+.12,-.72,0,.03)]),'btn')]
    for i in range(9):
        for j_ in range(4):ink(sq(u-.4+i*.1,v+.02+j_*.09,.06,.05),.78,'printgrey')
    # behind: seam of the two housing halves, screws, levers, two cables clamped with their sheaths
    G.append(PC(CUT(bx(HU-8.53,HU+8.53,HV-2.53,HV+2.53,-3.3,-3.0,0),[bx(HU-8.3,HU+8.3,HV-2.3,HV+2.3,-9,0,0)]),'btn'))
    for s in(-1,1):
        for v in(-1.6,1.6):G.append(PC(UN([bx(HU+s*8.1-.3,HU+s*8.1+.3,HV+v-.3,HV+v+.3,-6.55,-6.2,.05),cy(HU+s*8.1,HV+v,-6.7,-6.5,.2,14)]),'btn'))
    G.append(PC(CUT(bx(-1.2,2.4,HV-1.5,HV-.3,-9.3,-8.4,.05),[bx(-1.05,2.25,HV-1.35,HV-.45,-10,-8.6,0)]),'natural'))
    d0=[lc((2.4,66.0,-18.2)),lc((-4.4,66.0,-17.4))]
    for s,e in((-1,d0[0]),(1,d0[1])):
        x=-3.0 if s<0 else 4.3;G.append(PC(UN([bx(x-.5,x+.5,HV-1.2,HV+.3,-8.75,-8.3,.04),bx(x-.32,x+.32,HV-.95,HV-.5,-9.0,-8.6,.05)]),'steelblk'))
        ev=np.array(e);wv=np.array((W2[0],-W2[1],W2[2]));cp=[(x,HV-.72,-8.7),(x,HV-.74,-9.7),(x+(e[0]-x)*.4,HV-3.2,-11.1),tuple(ev+wv*1.6),tuple(ev+wv*.25)]
        G.append(PC(csg.pipe([tuple(q) for q in lib.spline([V((p[0],-p[1],p[2])) for p in cp],1.0)],.2,7,1,raw=True),'rubbersh'))
        G.append(PC(csg.rod(np.array((e[0],-e[1],e[2]))+np.array(W2)*.015,tuple(np.array((e[0],-e[1],e[2]))+np.array(W2)*.45),.36,14,.26),'rubbersh'))
    return out('dash_heater_panel',G,'panelblk','panel.heater')
W2=np.array(PR.transposed()@V((0,1,0)))                                       # car's rear direction in panel coordinates (x,y,z of storage)
heater()
def covers():
    G=[]
    for k in('panel.hole_cover_l','panel.hole_cover_r'):
        u,v,w=jt(k);s=1 if u>0 else -1;c=rr(u+s*0,v,.62,5.3,.12,3);g=[CUT(slab(c,-.24,w,.12,0,3),[bx(u-.21,u+.21,v-2.5,v+2.5,-1,-.02,0)])]
        for d in(-1.05,1.05):
            q=u+s*.08;g+=[bx(q-.1,q+.1,v+d-.13,v+d+.13,-.86,0,0),csg.hull(bx(q-.1,q+.1,v+d+.1,v+d+.18,-.8,-.55,0),bx(q-.1,q+.1,v+d+.1,v+d+.12,-.86,-.45,0))]
        g.append(bx(u+s*.08-.09,u+s*.08+.09,v+1.67,v+1.83,-.6,0,.02));G.append(PC(UN(g),'panelblk'))
    return out('dash_heater_covers',G,'panelblk',(0,)+jt('panel.hole_cover_l')[1:])
covers()
# ================================================================ transceiver
def trx():
    TU,TV,_=jt('panel.transceiver');F=1.5;T=lambda U,V_:(TU+(U-.05)*.949,TV+(V_-20.12)*.93);G=[];C=[]
    o=flat([(TU+a,TV+b) for a,b in [(-8.1,-2.9),(7.6,-2.9),(7.95,-2.72),(8.08,-2.35),(8.35,2.35),(8.28,2.75),(8.0,2.9),(-8.05,2.9),(-8.3,2.68),(-8.35,2.35),(-8.35,-2.55),(-8.27,-2.8)]])
    shell_=UN([slab(o,.35,F,.2,.05,3),slab(off(o,-.16),-.9,.4,.0,.08),slab(rr(TU,TV+.1,14.8,4.6,.3),-2.0,-.8,.0,.1)])
    btns=[(-7.8,18.17,1.05,.6),(-7.85,19.4,.95,.46),(-7.85,20.57,.95,.46),(-5.55,20.15,.82,.46),(3.0,17.52,.8,.42),(2.72,18.55,.78,.42),(2.98,21.2,.78,.42),(3.72,22.35,.8,.46)]+[(u,22.45,1.05,.5) for u in(-3.9,-2.25,-.42,1.42)]
    for U,V_,w,h in btns:u,v=T(U,V_);C.append(ex(rr(u,v,w+.12,h+.12,.2,2),F-.22,3))
    LC=[T(-4.72,17.6),T(1.65,21.68)];lu,lv=(LC[0][0]+LC[1][0])/2,(LC[0][1]+LC[1][1])/2;lw,lh=LC[1][0]-LC[0][0],LC[1][1]-LC[0][1]
    C.append(flare(rr(lu,lv,lw,lh,.18,3),F-.2,F,.13,3))
    g1=T(-6.95,20)[0];C.append(bx(g1-.045,g1+.045,TV-2.75,TV+2.75,F-.07,3,0));jk=T(-7.85,22.05);C.append(cy(*jk,-.4,3,.2,16));C.append(ex(rr(*T(-7.8,22.98),1.2,.07,.02,1),F-.05,3))
    # corner fields of the band keys
    C.append(ex(rr(*T(7.2,17.25),.84,.46,.1,3),F-.2,3));C.append(ex(rr(*T(8.05,22.5),.8,.5,.1,3),F-.2,3));C.append(bx(TU-4.6,TU-1.2,TV+1.2,TV+2.0,-2.5,-1.85,0))
    pu,pv,pw=jt('plug.transceiver');C.append(cy(pu,pv,-3,-1.2,.5,20))
    C+=[bx(u-.6,u+.6,TV+1.45,TV+1.95,-2.5,-1.55,0) for u in(TU-2.9,TU+2.9)];G.append(PC(CUT(shell_,C),'trx'))
    G.append(PC(CUT(slab(off(rr(lu,lv,lw,lh,.18,3),.17),F-.05,F+.045,.04),[flare(rr(lu,lv,lw,lh,.18,3),F-.3,F+.045,.06)]),'btn'));G.append(PC(ex(rr(lu,lv,lw-.02,lh-.02,.15,3),F-.25,F-.1),'lcd'))
    for i,(U,V_,w,h) in enumerate(btns):
        u,v=T(U,V_);dk=i in(0,1,2,3);G.append(PC(CUT(slab(rr(u,v,w,h,.15,2),F-.24,F+.1,.06,0,1),[ex(rr(u,v,w*.55,.1,.04,2),F+.07,3)] if i in(1,2,3) else []),'btn' if dk or i>7 else 'key'))
    for (U,V_),s,(w,h) in(((7.2,17.25),1,(.74,.36)),((8.05,22.5),-1,(.7,.4))):u,v=T(U,V_);G.append(PC(slab(rr(u,v,w,h,.08,3),F-.21,F+.08,.05),'key'));ink(flat([(u-.13,v+s*.08),(u+.13,v+s*.08),(u,v-s*.1)]),F+.08,'btn')
    G.append(PC(CUT(sp(*jk,[(0,F-.03),(.47,F-.03),(.47,F+.05),(.43,F+.09),(.36,F+.04),(.27,F+.02),(0,F+.02)],22),[cy(*jk,-2,3,.19,16)]),'btn'));G.append(PC(CUT(cy(*jk,F-1.2,F-.1,.2+.03,14),[cy(*jk,F-1.1,3,.15,14)]),'brass'))
    # small double knob: fluted skirt, smooth top
    def small(u,v,top):
        a=PC(UN([sp(u,v,[(0,F-.02),(.6,F-.02),(.6,F+.5),(.55,F+.58),(0,F+.58)],26)]+[gear(u,v,.585,.66,12,F+.04,F+.52)]),'btn')
        if top:return [a,PC(CUT(sp(u,v,[(0,F+.5),(.45,F+.5),(.44,F+1.1),(.38,F+1.18),(0,F+1.2)],30),[]),'btn'),PC(bx(u-.03,u+.03,v-.4,v-.05,F+1.15,F+1.215,.01),'powergreen')]
        r=CUT(a,[sp(u,v,[(0,F+.12),(.44,F+.12),(.44,F+2),(0,F+2)],30)]);return [PC(r,'btn'),PC(cy(u,v,F,F+.75,.2,16),'brass'),PC(CUT(sp(u,v,[(0,F),(.34,F),(.34,F+.5),(0,F+.5)],20),[sp(u,v,[(0,F+.3),(.27,F+.3),(.27,F+2),(0,F+2)],20)]),'btn'),PC(turn(CUT(bx(u-.45,u+.45,v-.05,v+.05,F+.1,F+.45,0),[cy(u,v,F,3,.33,20)]),u,v,40),'btn')]
    k1=T(-5.92,18.45);k2=T(-5.85,22.05);G+=small(*k1,1)+small(*k2,0)
    for (u,v),R_ in((k1,.84),(k2,.84)):
        for a in range(0,360,40):q=math.radians(a+90);ink(circ(u+R_*math.cos(q),v-R_*math.sin(q),.028,6),F)
    # main tuning knob: rubber grip ring, spun face, finger dimple
    u,v=T(6.25,19.8);ku,kv=u+.85,v-.42;fa=F+1.62
    ring_=UN([sp(u,v,[(0,F+.03),(2.35,F+.03),(2.35,F+.95),(2.28,F+1.05),(0,F+1.05)],40)]+[gear(u,v,2.33,2.43,24,F+.16,F+.92)])
    top=CUT(sp(u,v,[(0,F+1),(2.02,F+1),(1.98,F+1.45),(1.93,F+1.56),(1.84,fa),(0,fa)],54),[sp(ku,kv,[(0,fa-.38),(.3,fa-.36),(.74,fa-.27),(.74,fa+.5),(0,fa+.5)],40),CUT(sp(u,v,[(0,fa-.03),(1.8,fa-.03),(1.8,fa+1),(0,fa+1)],66),[sp(u,v,[(0,fa-1),(1.77,fa-1),(1.77,fa+2),(0,fa+2)],66)])])
    dm=PC(CUT(sp(ku,kv,[(0,fa-.5),(.735,fa-.5),(.735,fa+.02),(.7,fa+.05),(.64,fa+.02),(.58,fa-.12),(.36,fa-.28),(0,fa-.33)],40),[]),'btn')
    G+=[PC(ring_,'btn'),PC(top,'knobgrey'),dm]
    # lamps RX TX
    for U,V_,c in((3.35,19.32,'lampgreen'),(3.35,19.87,'amber')):G.append(PC(slab(rr(*T(U-.35,V_+.17),.16,.08,.03,2),F-.05,F+.03,.02),c))
    W_=lambda s,U,V_,h,wd,m='printw',w=0:word(s,*T(U,V_),F+w,h,m,width=wd,res=1)
    word('ICOM',*T(-7.93,17.38),F,.4,width=.98,font=FM,res=1);ink(CUTC(circ(*T(-8.42,17.12),.1,12),circ(*T(-8.42,17.12),.065,10)),F)
    W_('POWER',-7.8,18.17,.25,.82,'powergreen',.1);W_('P.AMP/ATT',-7.82,18.86,.24,1.2);W_('TUNER/CALL',-7.82,20.0,.24,1.28);W_('PHONES',-7.85,21.28,.24,1.0)
    W_('AF-',-6.45,17.24,.23,.36);W_('-RF/SQL',-5.5,17.24,.23,.95);W_('RIT/',-6.42,20.0,.23,.42);W_('SUB',-6.42,20.29,.23,.4);W_('M-CH-',-6.42,20.76,.23,.56);W_('-SHIFT',-5.45,20.76,.23,.72)
    for U,V_ in((-6.12,17.24),(-5.97,20.76)):ink(UN2([CUTC(circ(*T(U,V_),.085,10),circ(*T(U,V_),.055,8)),circ(*T(U,V_),.025,6)]),F)
    W_('HF/VHF/UHF TRANSCEIVER',-3.0,17.13,.21,3.05);W_('IC-706MKIIG',.55,17.1,.25,1.95);W_('MODE',3.0,17.1,.22,.62);W_('TS',2.6,18.13,.22,.28);W_('RX',2.6,19.27,.22,.3);W_('TX',2.6,19.8,.22,.3);W_('DISPLAY',2.98,20.75,.22,.82);W_('LOCK',3.82,21.88,.22,.55);W_('BAND',8.0,17.62,.2,.5)
    ink(stroke([T(2.98,22.4),T(2.98,21.88),T(3.3,21.88)],.03,4),F)
    for s,U in(('MENU',-3.9),('F-1',-2.25),('F-2',-.42),('F-3',1.42)):W_(s,U,22.45,.26,.66 if s=='MENU' else .38,'printw',.1);ink(rr(*T(U,21.98),.03,.22,.01,1),F)
    # back: label and the jack of the control cable
    G.append(PC(CUT(cy(pu,pv,-2.0,-1.1,.5-.01,20),[cy(pu,pv,-3,-1.3,.4,18)]),'btn'));G.append(PC(slab(rr(TU+1.8,TV-.2,5.2,2.4,.1),-2.012,-1.99,0),'silver'))
    for s in(-1,1):
        for q in(-1,1):G.append(PC(cy(TU+s*7.0,TV+q*1.85+.1,-2.05,-1.9,.2,10),'zinc'))
    return out('dash_transceiver',G,'trx',(TU,TV,.9))
trx()
def trx_bracket():
    TU,TV,_=jt('panel.transceiver');b,t=-1.61,-1.465                          # foot lies on the back of the frame's lower rail
    p=CUT(UN([bx(TU-3.6,TU+3.6,TV-1.3,22.96,-2.17,-2.03,.03),bx(TU-3.6,TU+3.6,22.82,22.96,-2.17,t,.03),bx(TU-3.6,TU+3.6,22.82,24.0,b,t,.03)]),[ex(rr(TU,TV+1.1,4.4,2.2,.4),-3,0)]+[cy(u,TSV,-3,0,.13,12) for u in TSU])
    col=[CUT(cy(u,TSV,b-.22,b+.02,.27,14),[cy(u,TSV,-3,0,.13,12)]) for u in TSU]        # drawn collars the screws bite into
    rv=[sp(u,TV-.6,[(0,-2.42),(.2,-2.4),(.3,-2.27),(.3,-2.1),(0,-2.1)],16) for u in TSU]
    sd=[bx(TU-3.6,TU-3.46,TV-1.2,22.9,-2.6,-2.05,.03),bx(TU+3.46,TU+3.6,TV-1.2,22.9,-2.6,-2.05,.03)]
    tg=[bx(u-.5,u+.5,TV+1.55,TV+1.65,-2.17,-1.65,0) for u in TSU]+[bx(u-.5,u+.5,TV+1.55,TV+1.8,-1.74,-1.65,0) for u in TSU]
    out('dash_transceiver_bracket',[PC(UN([p]+col+sd+tg),'steelblk')]+[PC(q,'zinc') for q in rv],'steelblk',(TU,TSV,t));G=[]
    for u in TSU:
        w=-1.2;h=sp(u,TSV,[(0,w+.005),(.31,w+.005),(.32,w+.04),(.28,w+.13),(0,w+.2)],17);x=[csg.hull(ex(rr(u,TSV,a,c,.01,1),w+.07,w+.08),ex(rr(u,TSV,a*1.25,c*1.25,.01,1),w+.24,w+.25)) for a,c in((.07,.3),(.3,.07))]
        G.append(PC(UN([CUT(h,x),csg.thread((u,-TSV,w+.02),(u,-TSV,w-.85),.145,.21,'zinc',7)]),'zinc'))
    return out('dash_transceiver_screws',G,'zinc',(TU,TSV,-1.2))
TSV=23.35;TSU=[jt('panel.transceiver')[0]+q*2.9 for q in(-1,1)]
trx_bracket()
CG=lc((7.2,71.0,-31.9))
def trx_cable():
    u,v,w=jt('plug.transceiver');G=[PC(UN([cy(u,v,w-.02,w+.55,.36,20),cy(u,v,w-1.25,w-.02,.5,24)]+[turn(bx(u+.47,u+.53,v-.05,v+.05,w-1.1,w-.3,.0),u,v,a) for a in range(0,360,60)]),'btn'),PC(cy(u,v,w-1.75,w-1.2,.24,14,.36),'rubbersh')]
    P_=[(u,v,w-1.5),(u,v+.05,w-2.6),(u-.4,v+.5,w-4.6),(CG[0]+.0,CG[1]-1.8,CG[2]+1.2),(CG[0],CG[1]-.8,CG[2]+.1),(CG[0],CG[1]+.35,CG[2]-.15)]
    G.append(PC(pipe(P_,.24,9,4),'rubbersh'));up=np.array(PR.transposed()@V((0,0,1)));c=np.array((CG[0],-CG[1],CG[2]))
    G.append(PC(CUT(UN([csg.rod(c-up*.35,c+up*.05,.44,18),csg.rod(c+up*.03,c+up*.22,.62,18,.5),csg.rod(c+up*.2,c+up*.5,.42,16,.3)]),[]),'rubbersh'))
    return out('dash_transceiver_cable',G,'rubbersh','plug.transceiver')
trx_cable()
# ================================================================ passenger airbag switch
def coil(p,q,c,s=None):return [PC(pipe(p,q,6,3),c)]+([PC(pipe([(a[0]+q*.75,a[1]-q*.45,a[2]) for a in p],q*.42,3,3),s)] if s else [])
CELL=[(-.93,-.33,'wgy','wred'),(-.31,-.33,'wbk','wred'),(.31,-.33,None,None),(.93,-.33,'wbk','wyel'),(-.93,.33,'wlg',None),(-.31,.33,None,None),(.31,.33,'ww',None),(.93,.33,'wred','wbk')]   # S1-06, manual 3617
KC=(SU-2.55,SV+.12);KF=SW+.09
def switch():
    F=KF;G=[];C=[];r=lambda x,y=0:(SU+x,SV+y)
    face=slab(swface(-.0),-.13,F,.1,.02,3);kc=KC;lp=r(.72,.12);wn=r(3.1,.12)
    C+=[cy(*kc,-.02,2,1.27,40),cy(*lp,-1,2,.64,28),ex(rr(*wn,2.62,1.1,.1,3),F-.1,2)]
    neck=ex(swface(-.5),-1.35,-.05);box=bx(SU-4.7,SU+4.85,SV-1.66,SV+1.66,-4.4,-1.1,.07);sd=bx(SU-5.0,SU-4.4,SV-1.2,SV+.9,-3.4,-1.1,.05)
    for d in(-3.1,1.1):
        for s in(-1,1):
            y0=SV+s*1.2;C.append(bx(SU+d-.86,SU+d+.86,min(y0,y0+s*.9),max(y0,y0+s*.9),-2.35,-.14,0))
    for d,wd in((-1.0,1.0),(3.4,1.2)):C.append(bx(SU+d-wd/2,SU+d+wd/2,SV-2,SV-1.55,-3.4,-1.7,0))
    C+=[cy(*kc,-.72,3,.845,32),cy(*kc,KF-.22,3,1.02,40)];G.append(PC(CUT(UN([face,neck,box,sd]),C),'panelblk'))
    # four sprung tabs: hinge at the back, step behind the panel
    for d in(-3.1,1.1):
        for s in(-1,1):
            y=lambda h:SV+s*h;f=lambda h0,h1,h2,h3,w0,w1:csg.hull(ex(rr(SU+d,(y(h0)+y(h1))/2,1.3,h1-h0,.0,1),w0,w0+E3),ex(rr(SU+d,(y(h2)+y(h3))/2,1.3,h3-h2,.0,1),w1-E3,w1))
            G.append(PC(UN([f(1.3,1.44,1.6,1.74,-2.45,-.75),f(1.6,1.74,1.62,1.76,-.76,-.2),f(1.68,1.78,1.68,1.99,-1.5,-.66)]),'panelblk'))
    # key cylinder
    G.append(PC(CUT(sp(*kc,[(0,-.05),(1.24,-.05),(1.24,F-.03),(1.2,F+.05),(1.1,F+.08),(1.0,F+.05),(.89,F-.05),(0,F-.05)],40),[cy(*kc,-3,3,.845,32),cy(*kc,F-.22,3,1.02,40)]),'btn'))
    # OFF lamp and window
    G+=[PC(CUT(sp(*lp,[(0,-.05),(.62,-.05),(.62,F+.03),(.58,F+.06),(.47,F+.05),(.44,F-.02),(0,F-.02)],32),[]),'btn'),PC(sp(*lp,[(0,F-.03),(.43,F-.03),(.42,F+.02),(.3,F+.05),(0,F+.06)],28),'amber')]
    word('OFF',*lp,F+.055,.27,'btn',width=.5);G.append(PC(CUT(slab(rr(*wn,2.56,1.04,.08,3),F-.12,F-.02,.02),[]),'gloss'))
    word('PASSENGER',wn[0]-.02,wn[1]-.24,F-.02,.32,width=2.28);word('AIR BAG',wn[0]+.35,wn[1]+.24,F-.02,.32,width=1.55)
    word('ON',kc[0],SV-1.52,F,.36,width=.52,res=4);word('OFF',kc[0]+1.62,kc[1]-.02,F,.34,width=.58,res=4)
    # back: two bulb holders turned in, cap of the lock switch
    for u,v,q in((SU+.6,SV-.2,.52),(SU+3.1,SV-.2,.42)):
        G.append(PC(UN([sp(u,v,[(0,-4.72),(q-.05,-4.72),(q,-4.66),(q,-4.38),(0,-4.38)],24),bx(u-q*.8,u+q*.8,v-.06,v+.06,-4.86,-4.7,.02)]),'natural'))
    G.append(PC(sp(*kc,[(0,-4.6),(1.0,-4.6),(1.05,-4.55),(1.05,-4.38),(0,-4.38)],20),'btn'))
    # pigtail
    u,v,w=jt('plug.airbag_switch');hs=CUT(UN([bx(u-1.42,u+1.42,v-.87,v+.87,w,w+1.45,.06),bx(u-.45,u+.45,v-1.08,v-.8,w,w+.75,.04)]),[bx(u-1.27,u+1.27,v-.72,v+.72,w-1,w+1.05,0),bx(u-.34,u+.34,v-.98,v-.7,w-1,w+.55,0)]);G.append(PC(hs,'natural'))
    for a,b,c,s in CELL:
        G.append(PC(bx(u+a-.05,u+a+.05,v+b-.03,v+b+.03,w+.25,w+1.1,0),'brass'))
        if c:
            e=(SU-.75-a*.18,SV-.95+b*.4,-4.42);G+=coil([(u+a*.8,v+b*.8,w+1.42),(u+a*.75,v+b*.7,w+1.72),(u-.9+a*.35,v-.9+b*.3,w+2.0),(e[0],e[1]+.1,-4.85),(e[0],e[1],-4.38)],.085,c,s)
    G.append(PC(CUT(bx(SU-1.25,SU-.25,SV-1.4,SV-.5,-4.55,-4.38,.04),[]),'btn'))
    return out('dash_airbag_switch',G,'panelblk','panel.airbag_switch')
switch()
def switchkey():
    """turning lock cylinder in the ON place: the slot and the white mark point up to ON"""
    F=KF;G=[PC(CUT(sp(*KC,[(0,-.7),(.76,-.7),(.82,-.64),(.82,F+.08),(.77,F+.13),(0,F+.13)],36),[ex(rr(*KC,.17,.66,.03,2),F-.22,3),sp(*KC,[(0,F+.1),(.5,F+.1),(.5,3),(0,3)],30)]),'chrome'),PC(ex(rr(*KC,.15,.64,.02,2),F-.27,F-.19),'bore'),PC(CUT(sp(*KC,[(0,F-.2),(1.0,F-.2),(1.0,F+.01),(.97,F+.04),(0,F+.04)],32),[cy(*KC,-3,3,.8,32)]),'btn')]
    ink(arc(*KC,.895,81,99,.12),F+.04)
    return out('dash_airbag_switch_key',G,'chrome',(KC[0],KC[1],F))
switchkey()
ZU=np.array(PR.transposed()@V((0,0,1)));ZU=(ZU[0],-ZU[1],ZU[2])                # car's up as (du, dv, dw)
def loom_end(x,y,z,s):return lc((s*10.86,y,z))
def grommet(e,s,r=.42):
    c=np.array((e[0],-e[1],e[2]));d=np.array((s,0,0));return PC(UN([csg.rod(c-d*.11,c+d*.26,r+.02,18),csg.rod(c+d*.14,c+d*.28,r+.22,18,r+.16),csg.rod(c+d*.25,c+d*.6,r+.04,16,r-.1)]),'rubbersh')   # d points to the middle (u = -x)
def tape(ps,r,n=9,d=1.05):
    """taped loom: the turns of the tape show as fine steps"""
    q=lib.spline([V((p[0],-p[1],p[2])) for p in ps],d);N=len(q)-1;return PC(csg.pipe([tuple(p) for p in q],lambda t:r*(1+.03*(round(t*N)%2)),n,1,raw=True),'tapeblk')
def swplug():
    u,v,w=jt('plug.airbag_switch');G=[]
    b=CUT(UN([bx(u-1.22,u+1.22,v-.67,v+.67,w-.05,w+.92,.04),bx(u-1.42,u+1.42,v-.87,v+.87,w-1.35,w-.02,.07),bx(u-.28,u+.28,v-.92,v-.6,w-.9,w+.45,.04),bx(u-.4,u+.4,v-1.1,v-.95,w-1.3,w-.15,.05),bx(u-.3,u+.3,v-1.0,v-.8,w-.5,w-.2,.02)]),[bx(u+a-.2,u+a+.2,v+b_-.2,v+b_+.2,w+.2,w+2,0) for a,b_,c,s in CELL]+[bx(u+a-.22,u+a+.22,v+b_-.22,v+b_+.22,w-2,w-1.1,0) for a,b_,c,s in CELL])
    G.append(PC(b,'natural'));h=jt('harness.airbag');z=ZU;up=lambda t:tuple(h[i]+z[i]*t for i in range(3));mrg=(-2.35,19.9,-10.05)
    for a,b_,c,s in CELL:
        if c:G+=coil([(u+a,v+b_,w-1.0),(u+a*.95,v+b_*.95,w-1.7),(u-.45+a*.45,v-.15+b_*.45,w-2.45),(mrg[0]+a*.14,mrg[1]+b_*.2,mrg[2]+a*.05),(mrg[0]-.35+a*.1,mrg[1]-.6+b_*.2,mrg[2]-.02)],.1,c,s)
    e=lc((10.86,69.0,-19.0));G.append(tape([(mrg[0]-.05,mrg[1]-.1,mrg[2]+.0),(mrg[0]-.6,mrg[1]-1.1,mrg[2]+.05),lc((6.9,74.0,-27.7)),lc((9.4,72.9,-26.9)),up(-.5),h,up(.6),lc((9.75,70.6,-21.6)),lc((9.55,69.3,-19.6)),(e[0]+.7,e[1],e[2]),e],.36));G.append(grommet(e,1,.42))
    return out('dash_airbag_switch_plug',G,'natural','plug.airbag_switch')
swplug()
def radioplug():
    """the two plug housings in the back of the radio (dash_radio_plug); their wires and the taped loom with a loop of spare length and the push clip in the tab of the frame's side plate (dash_radio_loom). All of it passes the radio opening when the radio slides out"""
    G=[];L_=[];W=PLW;ends=[];CW=('wyel','wred','wbk','wgy','ww','wlg','wbk','ww')
    for (u,wd,n),m in zip(PLUGS,('btn','natural')):
        h=UN([bx(u-wd/2,u+wd/2,PLV-.96,PLV+.96,-5.42 if 0 else W-.05,W+.62,.04),bx(u-wd/2-.03,u+wd/2+.03,PLV-1.12,PLV+1.12,W-1.05,W-.03,.07),bx(u-.28,u+.28,PLV-1.09,PLV-.9,W-.3,W+.42,.03),csg.hull(bx(u-.24,u+.24,PLV-1.36,PLV-1.1,W-1.0,W-.75,.03),bx(u-.24,u+.24,PLV-1.2,PLV-1.08,W-.3,W-.12,.03))])
        P_=[(u+(i-(n-1)/2)*.35,PLV+v) for i in range(n) for v in(-.42,.42)]
        G.append(PC(CUT(h,[bx(a-.08,a+.08,b-.08,b+.08,W-.1,W+1,0) for a,b in P_]+[bx(u-wd/2+.12,u+wd/2-.12,PLV+v-.24,PLV+v+.24,W-2,W-.85,0) for v in(-.42,.42)]),m))
        for k,(a,b) in enumerate(P_):
            if (n==8 and k in(5,12)) or (n==4 and k in(3,)):continue             # empty places
            ends.append((a,b,CW[(k*3+n)%8]))
    e=sorted((u-wd/2,u+wd/2) for u,wd,n in PLUGS);G.append(PC(bx(e[0][1]-.06,e[1][0]+.06,PLV-.3,PLV+.3,W-.62,W-.34,0),'btn'))   # rib that ties the two housings
    c0=(PLU+.35,PLV+.45,W-2.75)
    H_=UN(list(G))                                                               # the wires are trimmed to the housings
    for a,b,c in ends:
        q=[(a,b,W-.87),(a,b,W-1.0),(a,b,W-1.14),(c0[0]+(a-c0[0])*.16,c0[1]+(b-c0[1])*.3,c0[2]+.15),(c0[0]+.42+(a-c0[0])*.08,c0[1]+.18+(b-c0[1])*.2,c0[2]-.18)];L_.append(PC(pipe(q,.08,4,2)-H_,c))
    h=HR;up=lambda t:tuple(h[i]+ZU[i]*t for i in range(3));R=.42
    path=[(c0[0]+.05,c0[1]+.03,c0[2]+.02),(c0[0]+.75,c0[1]+.38,c0[2]-.35),(.4,6.3,-9.55),(2.5,4.9,-9.8),(2.4,2.7,-9.95),(.4,1.5,-10.0),(-2.4,1.7,-10.0),lc((5.6,68.0,-12.7)),lc((8.4,68.8,-12.9)),up(.9),h,up(-.6)]
    L_.append(tape(path,R,9,1.05))
    c=np.array((h[0],-h[1],h[2]));z=np.array((ZU[0],-ZU[1],ZU[2]));f=CLW
    L_.append(PC(UN([csg.rod(c-z*.24,c+z*.24,R+.1,18),bx(h[0]-.2,h[0]+.2,h[1]-.26,h[1]+.26,f+.03,h[2]-R,.03),sp(h[0],h[1],[(0,f+.005),(.42,f+.005),(.4,f+.09),(0,f+.11)],14),cy(h[0],h[1],f-.75,f+.05,.13,10)]+[cy(h[0],h[1],f-d-.2,f-d,.12,8,.25) for d in(.2,.45)]),'natural'))
    out('dash_radio_loom',L_,'tapeblk',HR);return out('dash_radio_plug',G,'tapeblk','plug.radio')
CLW=jt('harness.radio')[2];HR=(*jt('harness.radio')[:2],CLW+.72)                                                # front of the frame's tab that takes the clip
radioplug()
# ================================================================ cigarette lighter
def lighter():
    u,v=LU,LV;M_=jt('panel.lighter_plug')[2];cw=jt('plug.lighter')[2]
    sleeve=CUT(UN([sp(u,v,[(0,-3.5),(1.4,-3.45),(1.4,.31),(1.68,.31),(1.71,.35),(1.7,.43),(1.62,M_-.01),(1.25,M_),(1.18,M_),(0,M_)],44)]),[cy(u,v,-3.3,2,1.13,40)]+[bx(u-2,u+2,v-.62,v-.5,-2.6,-.75,0),bx(u-2,u+2,v+.5,v+.62,-2.6,-.75,0)])
    tabs=[csg.hull(bx(*sorted((u+s*1.36,u+s*1.42)),v-.42,v+.42,-1.9,-1.85,0),bx(*sorted((u+s*1.36,u+s*1.68)),v-.42,v+.42,-.98,-.95,0)) for s in(-1,1)]
    key=[bx(u-.17,u+.17,v-1.6,v-1.3,-.7,.32,.03),bx(u-.17,u+.17,v+1.3,v+1.6,-.7,.32,.03)]
    G=[PC(UN([sleeve]+tabs+key),'btn'),PC(CUT(sp(u,v,[(0,-3.6),(1.125,-3.6),(1.125,.38),(1.17,.42),(1.14,.46),(1.05,.4),(0,.4)],40),[cy(u,v,-3.15,2,1.06,40)]),'chrome')]
    G+=[PC(UN([turn(bx(u-.32,u+.32,v-.98,v-.86,-3.2,-1.9,.02),u,v,a) for a in(0,120,240)]+[cy(u,v,-3.2,-3.0,.3,12)]),'brass')]
    # back end: threaded cup, insulator and the two blades that the connector covers
    G+=[PC(sp(u,v,[(0,-3.9),(.95,-3.9),(1.0,-3.85),(1.0,-3.45),(0,-3.45)],28),'galv'),PC(sp(u,v,[(0,cw+.0),(.55,cw+.0),(.55,-3.85),(0,-3.85)],20),'btn'),PC(bx(u-.32,u+.32,v-.25,v-.18,cw-.75,-3.9,.01),'brass'),PC(bx(u-.05,u+.02,v+.05,v+.45,cw-.75,-3.9,.01),'brass')]
    return out('dash_lighter_socket',G,'btn','panel.lighter')
lighter()
def lplug():
    u,v,w=jt('panel.lighter_plug');G=[PC(sp(u,v,[(0,w-.35),(.98,w-.35),(.98,w+.02),(1.17,w+.03),(1.22,w+.08),(1.22,w+.2),(1.12,w+.3),(1.06,w+.62),(1.06,w+.78),(1.0,w+.88),(.9,w+.9),(.82,w+.87),(.78,w+.79),(0,w+.78)],44),'btn'),PC(CUT(sp(u,v,[(0,w-2.3),(.82,w-2.3),(.86,w-2.25),(.86,w-1.5),(.92,w-1.45),(.92,w-.3),(0,w-.3)],36),[cy(u,v,w-3,w-2.0,.76,28)]+[turn(bx(u+.7,u+1.2,v-.12,v+.12,w-1.2,w-.6,0),u,v,a) for a in range(0,360,90)]),'chrome')]
    sp_=[];n=28
    for i in range(n+1):a=i/n*3.4*2*math.pi;r=.1+.6*i/n;sp_.append((u+r*math.cos(a),-(v+r*math.sin(a)),w-2.16))
    G+=[PC(csg.pipe(sp_,.06,4,1,raw=True),'coil'),PC(cy(u,v,w-2.2,w-1.95,.12,10),'steel'),PC(cy(u,v,w-2.03,w-1.95,.77,24),'dark')]
    f=w+.785;ink(UN2([rr(u-.1,v+.13,.62,.1,.02,1),rr(u+.32,v+.13,.12,.1,.01,1)]),f);ink(stroke([(u+.3,v),(u+.26,v-.1),(u+.34,v-.2),(u+.3,v-.32)],.045,4),f);ink(stroke([(u+.42,v),(u+.38,v-.1),(u+.46,v-.2)],.045,4),f)
    return out('dash_lighter_plug',G,'btn','panel.lighter_plug')
lplug()
def lconn():
    u,v,w=jt('plug.lighter');G=[PC(CUT(UN([bx(u-.62,u+.62,v-.75,v+.12,w-1.3,w-.02,.06),bx(u-.4,u+.42,v+.0,v+.8,w-1.3,w-.02,.06),bx(u-.2,u+.2,v-.95,v-.7,w-1.2,w-.1,.04)]),[bx(u-.36,u+.36,v-.29,v-.14,w-.85,1,0),bx(u-.09,u+.06,v+.01,v+.49,w-.85,1,0)]),'natural')]
    h=jt('harness.lighter');up=lambda t:tuple(h[i]+ZU[i]*t for i in range(3));m_=(5.35,19.5,-8.6)
    for b,c in((-.3,'wyel'),(.32,'wbk')):G+=coil([(u,v+b,w-1.1),(u,v+b*.9,w-1.9),(u-.4,v-.1+b*.5,w-2.9),(m_[0]+.05,m_[1]+b*.35,m_[2]),(m_[0]-.3,m_[1]-.6+b*.3,m_[2]-.35)],.11,c)
    e=lc((-10.86,69.0,-19.0));G.append(tape([(m_[0]+.02,m_[1]-.05,m_[2]-.02),(m_[0]-.45,m_[1]-1.0,m_[2]-.55),lc((-8.6,73.5,-27.4)),up(-.5),h,up(.6),lc((-9.85,70.6,-21.6)),lc((-9.7,69.3,-19.6)),(e[0]-.7,e[1],e[2]),e],.24,8));G.append(grommet(e,-1,.3))
    return out('dash_lighter_connector',G,'natural','plug.lighter')
lconn()
# ================================================================ frame behind it
def frame_():
    G=[];w1,w0=-1.2,-1.46;st='steelblk';bx=lambda *a:globals()['bx'](*a[:6],a[6] if len(a)>6 and a[6]>.03 else 0)
    # front plate: one sheet with the openings, folded back into the side plates
    o=flat([(-11.0,-1.5),(11.0,-1.5),(11.0,24.9),(-11.0,24.9)]);c=[rr(0,5.05,18.0,10.3,.2,3),rr(0,13.8,17.2,5.1,.15,3),rr(0,20.0,17.8,5.4,.3,3)];C=[ex(q,-4,2) for q in c]
    pl=ex(o,w0,w1);S=[pl]
    for j,u,v,w in CLIPS:
        if j[0]=='a':S.append(bx(*sorted((u*1.028,u*.92)),v-.95,v+.95,w0-.0,w1,0));C.append(ex(rr(u,v,.42,1.0,.05,2),-6,2))
    # side plates in car directions; pockets behind the clips stay open
    r=lambda v,w:V(LW@V((0,-v,w)));yz=lambda v,w:(r(v,w).y,r(v,w).z);prof=[yz(-1.5,w0+.05),yz(24.9,w0+.05),(82.0,-32.35),(80.0,-32.2),(59.4,-32.2),(59.4,-7.3)]
    for s in(-1,1):
        q=mf.CrossSection([prof]);q=q if q.area()>0 else mf.CrossSection([prof[::-1]]);p=q.extrude(.26);M_=np.array([[0,0,1,(10.73 if s>0 else -10.99)],[1,0,0,0],[0,1,0,0]],float);p=world(p.transform(M_))
        emb=UN([bx(*sorted((-s*10.62,-s*10.8)),4.2,10.8,-4.2,-2.6,.05),bx(*sorted((-s*10.62,-s*10.8)),14.6,21.5,-4.6,-3.2,.05)])
        G.append(p);S.append(emb)
        for v in(2,12.5):C.append(bx(*sorted((-s*10.2,-s*10.96)),v-.85,v+.85,-3.2,w0+.0,0))
        # pocket of the clip closed on the outside
        # rails the radio slides on, heater shelf
        S+=[bx(*sorted((-s*8.95,-s*9.1)),6.6,10.15,-5.4,w0+.1,.03),bx(*sorted((-s*8.62,-s*10.8)),16.42,16.56,-6.2,w0+.1,.03)]
        for w_ in(-3.6,):G.append(PC(csg.rod((-s*9.08,-8.3,w_),(-s*9.3,-8.3,w_),.3,14,.22),'zinc'))
    # cross pieces: folded lips of the front plate
    S+=[bx(-9.0,9.0,16.72,16.86,-2.4,w0+.1,.03),bx(-9.0,-4.0,22.75,22.9,-3.4,w0+.1,.03),bx(3.6,9.0,22.75,22.9,-3.4,w0+.1,.03),bx(-10.8,10.8,24.75,24.9,-3.6,w0+.1,.03),bx(-9.2,9.2,-.36,-.22,-2.6,w0+.1,.03)]
    # seats of the two panel screws: raised towers with a threaded plate
    for k in('panel.screw_l','panel.screw_r'):
        u,v,w=jt(k);S+=[csg.hull(bx(u-1.0,u+1.0,v-.75,v+.75,w1-.06,w1-.02,.0),bx(u-.62,u+.62,v-.42,v+.6,w-.4,w-.345,.0)),cy(u,v,-2.6,w1,.45,12)];C.append(cy(u,v,-1.6,1,.2,14));C.append(cy(u,v,-3,-1.5,.21,14))
    for s in(-1,1):C.append(cy(jt('panel.transceiver')[0]+s*2.9,TSV,-4,-1.0,.17,12))
    for q in((-9.75,4.6),(9.75,4.6)):C.append(cy(*q,-2.2,1,.32 if q[1]>0 else .22,14))
    S+=[ex(rr(s*9.95,21.3,.55,2.6,.27,3),w1-.02,w1+.07) for s in(-1,1)]
    # the cavity is open to the front: side plates, top and bottom strip. Flat pads inside the side plates (x 10.65) take the amplifier's bracket
    ha,hl=jt('harness.airbag'),jt('harness.lighter');S+=[wbox(tuple(sorted((s*10.65,s*10.8))),(59.4,67.9),(-20.6,-17.2)) for s in(-1,1)]
    hr=HR;S.append(CUT(UN([bx(-10.8,hr[0]+.75,hr[1]-.7,hr[1]+.7,CLW-.14,CLW,0),bx(-10.8,-10.58,hr[1]-.7,hr[1]+.7,CLW-1.1,CLW,0)]),[cy(hr[0],hr[1],CLW-1,CLW+1,.2,14)]))      # tab on the driver's side plate for the clip of the radio loom
    fr=UN([CUT(UN(S+[g for g in G if 0]),C)]);sides=[CUT(g,[bx(*sorted((-s*10.2,-s*10.96)),v-.85,v+.85,-3.2,w0+.05,0) for s in(-1,1) for v in(2,12.5)]) for g in (G[0],G[2])]
    e1=[lc((s*10.86,69.0,-19.0)) for s in(1,-1)]
    sides=[CUT(sides[0] if 1 else 0,[]),sides[1]]
    A=UN([fr]+sides);hz=[TONGUE()]+[bx(*sorted((-s*9.5,-s*12)),22.15,26,-2.75,0,0) for s in(-1,1)]
    for e,r_ in zip(e1,(.42,.3)):hz.append(csg.rod((e[0]-.6,-e[1],e[2]),(e[0]+.6,-e[1],e[2]),r_+.03,18))
    # floor, roof
    fl=[wbox((-10.8,10.8),(62.0,82.2),(-32.2,-31.95)),wbox((-10.8,10.8),(62.0,73.9),(-7.5,-7.3))]
    for s in(-1,1):
        fl+=[bx(*sorted((s*5.2,s*10.8)),9.855,10.0,-4.6,w1,0),bx(*sorted((s*5.2,s*8.98)),9.855,10.4,w0,w1,0)]
        m_=bx(*sorted((s*8.754,s*8.82)),3.4,6.6,-2.5,-2.3,0);fl+=[csg.hull(bx(*sorted((s*8.98,s*9.1)),3.4,6.6,w0,-1.3,0),m_),csg.hull(m_,bx(*sorted((s*8.92,s*8.98)),3.4,6.6,-3.6,-3.5,0))]
    for u in(-4.6,0,4.6):
        m_=bx(u-1.2,u+1.2,.08,.146,-2.5,-2.3,0);fl+=[csg.hull(bx(u-1.2,u+1.2,-.2,-.08,w0,-1.3,0),m_),csg.hull(m_,bx(u-1.2,u+1.2,-.08,-.02,-3.6,-3.5,0))]
    g=np.array((CG[0],-CG[1],CG[2]));up=np.array(PR.transposed()@V((0,0,1)));hz.append(csg.rod(g-up*.8,g+up*.8,.46,18))
    import place;I_=np.linalg.inv(place.M('panel'))                                   # nicks for the ribs of the dash beside the frame (places in the car)
    for s in(-1,1):
        for x0,x1,y0,y1,z0,z1 in((10.62,11.1,117.92,118.2,-27.6,-26.78),(9.64,10.27,117.8,118.1,-26.46,-25.33)):hz.append(world(mf.Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((min(s*x0,s*x1),y0,z0)).transform(I_[:3])))
    A=PC(CUT(UN([A]+fl),hz),st);out_=[A]+[G[1],G[3]]
    for h,r_ in((ha,.42),(hl,.295)):
        c=np.array((h[0],-h[1],h[2]));z=np.array((ZU[0],-ZU[1],ZU[2]));q=1 if h[0]>0 else -1;k=CUT(UN([csg.rod(c-z*.32,c+z*.32,r_+.13,14)]),[csg.rod(c-z,c+z,r_,14)]);foot=[wbox(tuple(sorted((-q*(abs(h[0])+r_+.03),-q*10.76))),(y_-a,y_+a),(z_-.32,z_+.32)) for y_,z_ in((LW@V((h[0],-h[1],h[2]))).yz,) for a in(.27,)]+[wbox(tuple(sorted((-q*10.65,-q*10.76))),(y_-.5,y_+.5),(z_-.42,z_+.42)) for y_,z_ in((LW@V((h[0],-h[1],h[2]))).yz,)];out_.append(PC(CUT(UN([k]+foot),[csg.rod(c-z,c+z,r_,14)]),'natural'))
    for k in('panel.screw_l','panel.screw_r'):u,v,w=jt(k);out_.append(PC(CUT(bx(u-.52,u+.52,v-.42,v+.62,w-.36,w-.262,.02),[cy(u,v,-3,1,.2,14)]),'galv'))
    return out('dash_center_frame',out_,st,(0,10.4,w1))
frame_()
# ================================================================ checks and shading
if __name__=='__main__':
    J_={}
    def bent(n):
        g=GEO[n]
        return g if not n.startswith('dash_center_panel') or n.endswith('screws') else g.refine_to_length(.8).warp(lambda p:(p[0],p[1],p[2]+B(-p[1])))
    S_={n:bent(n) for n in GEO};cut_=S_.pop('dash_center_panel_cut');car={k:v for k,v in S_.items() if k not in('dash_center_panel','dash_airbag_switch','dash_lighter_socket','dash_lighter_plug','dash_heater_covers')};car['dash_center_panel_cut']=cut_
    new={k:v for k,v in S_.items() if not k.startswith('dash_transceiver')}
    for t,D in(('new',new),('car now',car)):
        k=sorted(D)
        for i,a in enumerate(k):
            for b in k[i+1:]:
                x=(D[a]^D[b])
                if x.volume()>.0015:bb=x.bounding_box();print(f'OVERLAP {t}: {a} x {b} {x.volume():.3f} cm3 u {bb[0]:.2f}..{bb[3]:.2f} v {-bb[4]:.2f}..{-bb[1]:.2f} w {bb[2]:.2f}..{bb[5]:.2f}')
    asm=UN([S_[k] for k in('dash_center_panel','dash_airbag_switch','dash_lighter_socket')]);rest=UN([S_[k] for k in('dash_center_frame','dash_radio','dash_radio_trim','dash_heater_panel')])
    print('pull out',[(d,round((asm.translate((0,0,d))^rest).volume(),3)) for d in(0,.3,.6,1,2,3,4,6,8)]);print('switch out of panel',[(d,round((S_['dash_airbag_switch'].translate((0,0,d))^S_['dash_center_panel']).volume(),3)) for d in(0,.2,.5,.8,1.5,3,5,7,9)])
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    finalize(o);w=o.modifiers.new('n','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=60;app(o)
for n in('dash_center_panel','dash_center_panel_cut'):                          # the front face carries the true normals of its curve
    me=bpy.data.objects[n].data;I=LW.inverted();o_=bpy.data.objects[n].location;Q=LW.to_3x3();N=[c.vector.copy() for c in me.corner_normals];P_=[I@(q.co+o_) for q in me.vertices]
    for f in me.polygons:
        fn=Q.transposed()@f.normal
        for l in f.loop_indices:
            q=P_[me.loops[l].vertex_index];v=-q.y;t=V((0,(B(v+.02)-B(v-.02))/.04 if v<23.45 else .62,1)).normalized()
            if abs(q.z-B(v))<.004 and fn.angle(t)<math.radians(12):N[l]=Q@t
    me.normals_split_custom_set(N)
print('TRIANGLES',sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons))
end('panel')
