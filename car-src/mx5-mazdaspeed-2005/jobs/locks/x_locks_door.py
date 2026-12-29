"""Door lock parts of the driver's door: latch with claw and pawl, actuator, rods, cables, bellcrank, key cylinder, striker, lock switch.
Places come from spec/anchors_locks_door.json, shape from manual 3076, 4419, 4459, 4461, 4564. Sizes not in the manual are estimates.
Run:  python3 model/x_locks_door.py   -> work/x_locks_door.blend, work/x_locks_door.tris.json"""
import sys
from base import *
from csg import *
import manifold3d as mf
A=json.load(open(ROOT+'/spec/anchors_locks_door.json'))
def at(i):
    j=A[i];p=np.array(j['at'],float);return p+at(j['on']) if j['on'] else p
def pads(i):return [at(i)+np.array(q) for q in A[i]['pads']]
begin('x_locks')
mat('wire_redk',(177,30,34),.45);mat('wire_blue',(46,84,170),.45);mat('wire_violet',(118,72,160),.45);mat('wire_lg',(136,196,120),.45);mat('wire_red',(178,28,32),.45);mat('wire_yellow',(226,190,48),.45);mat('wire_black',(26,26,28),.5);mat('wire_white',(208,208,200),.5)
mat('plug_grey',(136,140,142),.5,0,'rubber',.12,uvs=.3);mat('clip_white',(206,204,192),.42,0,'rubber',.1,uvs=.3);mat('coat_blk',(30,31,33),.42,.1,'rubber',.1,uvs=.3);mat('seal_blue',(70,110,150),.5)
# ---------------------------------------------------------------- flat shapes
def fil(pts,r=.15,n=4):
    """round the corners of an outline; a point may carry its own radius as third number"""
    o=[];N=len(pts)
    for i,p in enumerate(pts):
        R=p[2] if len(p)>2 else r;p,a,b=[np.array(q[:2],float) for q in(p,pts[i-1],pts[(i+1)%N])];u,w=a-p,b-p;lu,lw=np.linalg.norm(u),np.linalg.norm(w);u/=lu;w/=lw
        t=math.acos(np.clip(u@w,-1,1))
        if R<=1e-6 or t>3.1:o.append(p);continue
        d=min(R/math.tan(t/2),.48*lu,.48*lw);R=d*math.tan(t/2);k=u+w;k/=np.linalg.norm(k);c=p+k*(R/math.sin(t/2));s,e=p+u*d-c,p+w*d-c;m_=max(2 if R>.12 else 1,int((n+1)*(math.pi-t)/1.57+.8));f=math.acos(np.clip(s@e/R/R,-1,1))
        for q in range(m_+1):o.append(c+(s*math.sin(f*(1-q/m_))+e*math.sin(f*q/m_))/math.sin(f))
    return [tuple(q) for q in o]
def pr(pts,h,p,d,up,bev=0):
    """plate of any outline with chamfered edges"""
    P=np.array(cs(pts).to_polygons()[0]);n=len(P)
    if not bev:return prism(P,h,p,d,up)
    e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];nr=np.c_[-e[:,1],e[:,0]];a,b=np.roll(nr,1,0),nr;k=a+b;k/=np.maximum(.35,(1+(a*b).sum(1)))[:,None];I=P+k*bev
    v=np.vstack([np.c_[q,np.full(n,z)] for q,z in((I,0),(P,bev),(P,h-bev),(I,h))]);f=[]
    for r in range(3):
        for i in range(n):x,y=r*n+i,r*n+(i+1)%n;f+=[(x,y,y+n),(x,y+n,x+n)]
    t=mf.triangulate([P]);f+=[(c,b_,a_) for a_,b_,c in t]+[(a_+3*n,b_+3*n,c+3*n) for a_,b_,c in t]
    g=M(mf.Mesh64(v,np.array(f).astype('uint64')));assert not g.is_empty(),g.status();return place(g,p,d,up)
def oy(pts,a,b,bev=0):return pr([(x,-z) for x,z in pts],b-a,(0,a,0),(0,1,0),(1,0,0),bev)       # outline x,z between two y
def ox(pts,a,b,bev=0):return pr(pts,b-a,(a,0,0),(1,0,0),(0,1,0),bev)                               # outline y,z between two x
def oz(pts,a,b,bev=0):return pr(pts,b-a,(0,0,a),(0,0,1),(1,0,0),bev)                               # outline x,y between two z
def rr(cx,cy,w,h,r=.2,n=4):return fil([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],r,n)
def dc(*c,n=20):return [tuple(q) for q in disc_outline(c,n)]
def circ(x,y,r,n=20):return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
# ---------------------------------------------------------------- wire, rods, cables
def bent(pts,R=.35,n=5):
    """bent wire: straight pieces with a round bend at every corner"""
    p=[np.array(q,float) for q in pts];o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,w=a-b,c-b;lu,lw=np.linalg.norm(u),np.linalg.norm(w);u/=lu;w/=lw;t=math.acos(np.clip(u@w,-1,1))
        if t>3.05:o.append(b);continue
        d=min(R/math.tan(t/2),.46*lu,.46*lw);r=d*math.tan(t/2);k=u+w;k/=np.linalg.norm(k);ce=b+k*r/math.sin(t/2);s,e=b+u*d-ce,b+w*d-ce;f=math.acos(np.clip(s@e/r/r,-1,1));m_=max(2,int(n*f/1.2+.99))
        for q in range(m_+1):o.append(ce+(s*math.sin(f*(1-q/m_))+e*math.sin(f*q/m_))/math.sin(f))
    return o+[p[-1]]
def rodwire(p,r,n=10):
    """solid round wire with chamfered ends"""
    p=[np.array(q,float) for q in p];a=(p[0]-p[1])/np.linalg.norm(p[0]-p[1]);b=(p[-1]-p[-2])/np.linalg.norm(p[-1]-p[-2]);c=.3*r
    q=[p[0],p[0]-a*c]+p[1:-1]+[p[-1]-b*c,p[-1]];N=len(q)-1;return pipe(q,lambda t:r*(.68 if t<.5/N or t>1-.5/N else 1),n,raw=True)
def wire(ps,r,n=6,k=5):return pipe(ps,r,n,k)
def striped(ps,r,m1,m2):
    """wire with a thin coloured stripe along it"""
    p=spline(ps,5);q=p+np.array((0,-.76,.2))*r;return union([paint(pipe(p,r,7,raw=True),m1),paint(pipe(q,r*.42,5,raw=True),m2)])
def coil(c,ax,R,r,turns,pitch,n=10,up=None):
    c=np.array(c,float);B=basis(ax,up);k=int(turns*n);return pipe([c+B@np.array((R*math.cos(2*math.pi*i/n),R*math.sin(2*math.pi*i/n),pitch*i/n)) for i in range(k+1)],r,5,raw=True)
def rclip(hook,ax,side,rdir,r,mt='clip_white',L=.95):
    """plastic rod clip: collar on the hook, at 'side' along the hook axis, and a jaw that snaps on the rod, which runs along rdir"""
    h=np.array(hook,float);ax=np.array(ax,float);s=h+ax*side;rd=np.array(rdir,float);rd/=np.linalg.norm(rd)
    return paint(union([rod(s-ax*.11,s+ax*.11,r*1.95,16),hull(rod(s-ax*.11,s+ax*.11,r*1.5,14),rod(s+rd*L*.7-ax*.11,s+rd*L*.7+ax*.11,r*1.2,12))]),mt)
def sheath(ps,mt,r=.25):
    """cable cover: spline through the points, long pieces where it is straight"""
    p=spline(ps,4);return paint(pipe(p,r,8,raw=True),mt)
def ferrule(p,d,r=.25,mt='steel'):
    """metal end sleeve with the groove that sits in its fork. p = middle of the groove, d = out of the cover, towards the bare wire"""
    p=np.array(p,float);d=np.array(d,float);R=r*1.42
    return paint(rev([(0,-.95),(R*.88,-.95),(R,-.87),(R,-.14),(r,-.13),(r,.13),(R,.14),(R,.42),(R*.62,.62),(R*.62,.86),(0,.86)],p,d,16),mt)
def barrel(p,ax,r=.28,l=.64,mt='zinc'):
    p=np.array(p,float);ax=np.array(ax,float);return paint(rev([(0,-l/2),(r*.82,-l/2),(r,-l/2+.05),(r,l/2-.05),(r*.82,l/2),(0,l/2)],p,ax,14),mt)
def rivet(p,d,r,h=.12,mt='steel'):
    """riveted pivot head, seated at p, facing d"""
    p=np.array(p,float);d=np.array(d,float);return paint(rev([(0,-.02),(r,-.02),(r,h*.4),(r*.9,h*.8),(r*.68,h),(0,h)],p,d,18),mt)
def screwhead(p,d,r,mt='zinc',cross=.6):
    """pan head with cross recess, seated at p"""
    p=np.array(p,float);d=np.array(d,float);B=basis(d);g=rev([(0,-.02),(r,-.02),(r,.1),(r*.9,.2),(r*.6,.26),(0,.27)],p,d,18);w=r*cross
    return paint(cut(g,[place(M.cube((2*w,r*.26,.3),True).translate((0,0,.27)),p,d),place(M.cube((r*.26,2*w,.3),True).translate((0,0,.27)),p,d)]),mt)
def star(r,n=6,k=8):return [(r*(1+.17*math.cos(n*a)-.08)*math.cos(a),r*(1+.17*math.cos(n*a)-.08)*math.sin(a)) for a in np.arange(n*k)*2*math.pi/(n*k)]
OUTL=[];TRI={}
def add(name,g,mt,origin,late=None,simp=.0035):
    """object with its origin on its joint or turning axis"""
    o=make(name,g.simplify(simp),mt,lib.col,MATS);p=V([float(q) for q in origin]);o.data.transform(Matrix.Translation(-p));o.location=p;o['sys']='x_locks'
    if late:o['late']=late
    finalize(o)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);b2=bm.copy()
    bmesh.ops.dissolve_degenerate(b2,dist=2e-4,edges=b2.edges);bmesh.ops.triangulate(b2,faces=[f for f in b2.faces if len(f.verts)>3])
    ok=all(len(e.link_faces)==2 for e in b2.edges) and all(v.is_manifold for v in b2.verts);(b2 if ok else bm).to_mesh(o.data);bm.free();b2.free()
    o.data.set_sharp_from_angle(angle=math.radians(44));w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=90;app(o)      # large faces stay flat, small chamfers catch the light
    TRI[name]=len(o.data.polygons);OUTL.append(o);return o
# ---------------------------------------------------------------- latch
SC=pads('latch.mount');YP=at('latch.mount')[1];SLOT=at('claw.striker');CP=at('latch.claw');PP=at('latch.pawl');sz=SLOT[2]
X1,X2=at('handle_rod.latch')[0]-.08,at('handle_rod.latch')[0]+.08                                    # outboard levers, x from .. to
def flat_lever(cs_,a,b,holes,mt='zinc'):
    """stamped lever in a y-z plane from circles (y,z,r) in a chain; holes (y,z,r)"""
    g=union([ox(dc(p,q,n=18),a,b,.03) for p,q in zip(cs_,cs_[1:])]);return paint(cut(g,[X(a-1,b+1,y,z,r,16) for y,z,r in holes]),mt)
def latch():
    g=[];t=.2;y0,y1=YP-t,YP
    pl=fil([(70.5,-14.3,.3),(73.0,-14.0,.5),(76.7,-15.2,.7),(77.95,-15.9,.7),(78.0,-22.4,.8),(76.2,-25.6,.9),(71.3,-25.8,.5),(70.5,-24.6,.4),(70.5,sz-1.75,.25),(71.7,sz-.86,.5),(74.4,sz-.86,.1),(74.75,sz-1.95,.35),(75.95,sz-1.95,.35),(75.95,sz-.4,.4),(75.2,sz+.86,.5),(71.7,sz+.86,.5),(70.5,sz+1.7,.25)])
    plate=oy(pl,y0,y1,.035)
    col=[Y(y0-.75,y0+.05,p[0],p[2],.5,22) for p in SC]                                             # drawn collars for the screws
    q=lambda x,z,x2,z2,w=.17:hull(ball((x,y1-.08,z),w,10),ball((x2,y1-.08,z2),w,10))                  # pressed ribs, on the shut face side they stay under .1
    beads=[q(76.95,-19.2,76.95,-21.9),q(74.3,-24.9,75.6,-24.4)]
    sh=[Y(y0-2,y1+1,p[0],p[2],.262,16) for p in SC]+[rod((p[0],YP-.21,p[2]),(p[0],YP+.02,p[2]),.262,24,.485) for p in SC]
    # outboard flange with the outer levers, inboard flange with the cable fork
    fo=fil([(y1,-16.3,.05),(187.2,-16.3,.4),(186.5,-17.6,.6),(186.4,-21.4,.6),(187.4,-22.3,.5),(y1,-22.3,.05)]);fl=ox(fo,77.8,78.0,.03);web=[X(77.5,78.5,188.9,-19.2,.5,24)]
    st=at('cable_open.latch_stop')
    fi=fil([(y1,-14.7,.05),(183.2,-14.7,.4),(st[1]-.1,-15.0,.15),(st[1]-.1,-16.9,.2),(184.0,-17.2,.5),(185.0,-18.6,.5),(187.3,-18.6,.4),(188.4,-17.4,.5),(y1,-17.2,.05)]);fi_=union([ox(fi,70.48,70.66,.03),hull(ball((70.57,184.0,-15.95),.18,10),ball((70.57,187.4,-15.95),.18,10))])
    fk=oy(fil([(70.5,-15.0,.05),(71.55,-15.0,.25),(71.75,-16.2,.25),(71.4,-16.75,.25),(70.5,-16.8,.05)]),st[1]-.1,st[1]+.1,.025)
    fk=cut(fk,[hull(Y(st[1]-1,st[1]+1,st[0],st[2],.264,18),Y(st[1]-1,st[1]+1,st[0]+.0,st[2]+2,.22,18))])
    steel=paint(union([cut(union([plate]+col),sh),cut(fl,web),fi_,fk]+beads),'zinc');g.append(steel)
    # black body, with the room for claw and pawl and the way of the striker
    bo=fil([(70.72,-14.62,.3),(73.0,-14.4,.4),(76.5,-15.45,.6),(77.6,-16.1,.5),(77.6,-22.2,.7),(75.9,-25.2,.8),(71.5,-25.4,.4),(70.72,-24.4,.4)])
    b=oy(bo,187.0,y0+.01,.09)
    cv=[(CP[0]+r*math.cos(a),CP[2]+r*math.sin(a)) for r,a in[(3.72,rad_(q)) for q in range(188,226,6)]+[(4.82,rad_(q)) for q in range(228,312,6)]+[(1.56,rad_(q)) for q in range(330,480,15)]]
    cav=oy(cv,188.85,y0+.02);cav2=union([oy(dc((PP[0],PP[2],.95),(75.9,-20.9,.75),(75.7,-22.0,.72)),188.85,y0+.02),oy(dc((PP[0],PP[2],1.12),(72.2,-22.4,.6)),188.85,y0+.02)])
    way=oy(fil([(69,sz-.8,.01),(75.0,sz-.8,.4),(75.0,sz+.8,.4),(69,sz+.8,.01)]),187.8,y0+.02)
    # moulded front: rim, ribs, pockets
    pk=[oy(p,186.5,187.3,0) for p in(fil([(73.9,-14.95),(75.0,-15.9),(75.4,-17.0),(73.9,-17.0)],.2),fil([(75.7,-16.1),(77.2,-16.7),(77.2,-18.4),(75.7,-18.4)],.2),fil([(73.9,-17.25),(75.45,-17.25),(75.45,-19.0),(73.9,-19.0)],.2))]
    b=cut(b,[cav,cav2,way]+pk+[Y(y0-.85,y0+1,p[0],p[2],.54,22) for p in SC]+[Y(188.0,y0+1,p[0],p[2],.33,16) for p in SC])
    lp=at('bellcrank_rod.latch');LP=(186.1,-17.7)                                                    # inner lock lever, between two ears
    ear=lambda a,c:ox(fil([(187.05,-16.5,.02),(186.3,-16.9,.35),(185.6,-17.5,.4),(185.7,-18.1,.4),(187.05,-18.95,.02)]),a,c,.03)
    g.append(paint(union([b,ear(72.05,72.3),ear(73.05,73.3)]),'plastic'))
    # pivots of claw and pawl, heads on the plate
    for p,r in((CP,.35),(PP,.3)):g+=[paint(Y(188.4,y1+.02,p[0],p[2],r,20),'steel'),rivet((p[0],y1,p[2]),(0,1,0),r*1.6,.09)]
    # rubber stop at the end of the striker's way
    g.append(paint(oy(rr(75.05,sz,.24,1.2,.1),188.1,188.7,0),'rubber'))
    # outer levers: handle above, key/lock behind
    R1=(187.4,-20.9);h=at('handle_rod.latch');g.append(flat_lever([(R1[0],R1[1],.55),(186.2,-20.7,.42),(h[1],h[2],.4)],X1,X2,[(h[1],h[2],.195)]))
    g.append(flat_lever([(R1[0],R1[1],.5),(188.3,-21.6,.32)],X1,X2,[]));g.append(paint(ox(rr(188.35,-21.6,.5,.62,.1),77.0,X2,.03),'zinc'))
    K1=(188.1,-17.7);k=at('key_rod.latch');g.append(flat_lever([(K1[0],K1[1],.52),(187.1,-17.2,.38),(k[1],k[2],.4)],X1,X2,[(k[1],k[2],.195)]))
    for q in(R1,K1):g+=[paint(X(77.4,X2+.04,q[0],q[1],.24,16),'steel'),paint(X(77.98,X1+.01,q[0],q[1],.36,16),'steel'),rivet((X2,q[0],q[1]),(1,0,0),.36,.1)]
    g.append(paint(union([coil((X2+.02+.05,R1[0],R1[1]),(1,0,0),.45,.05,2.6,.125),pipe([(X2+.12,R1[0]-.45,R1[1]),(X2+.06,R1[0]-.7,R1[1]-.1),(X2+.03,186.3,-20.95)],.05,6,3)]),'steel'))
    # inner release lever for the open cable
    e=at('cable_open.latch');O=(186.0,-17.9);xa,xb=e[0]-.07,e[0]+.07
    g.append(flat_lever([(O[0],O[1],.5),(186.2,-16.9,.33),(e[1],e[2],.42)],xa,xb,[(e[1],e[2],.285)]));g+=[paint(X(70.52,xb+.04,*O,.22,16),'steel'),paint(X(70.62,xa+.01,*O,.36,16),'steel'),rivet((xb,*O),(1,0,0),.35,.1)]
    g.append(paint(ox(dc((O[0],O[1],.4),(187.12,-18.2,.3)),xa,xb,.03),'zinc'))
    # inner lock lever for the bellcrank rod
    la,lb=lp[0]-.07,lp[0]+.07;g.append(flat_lever([(*LP,.5),(lp[1],lp[2],.38)],la,lb,[(lp[1],lp[2],.175)]));g+=[paint(X(71.95,73.4,*LP,.2,16),'steel'),rivet((73.3,*LP),(1,0,0),.32,.1),rivet((72.05,*LP),(-1,0,0),.32,.1)]
    g.append(paint(coil((lb+.06,*LP),(1,0,0),.3,.045,2.0,.1),'steel'))
    return union(g)
rad_=math.radians
def claw():
    a0,a1=rad_(-126),rad_(-61);P=lambda r,a:(CP[0]+r*math.cos(a),CP[2]+r*math.sin(a));na=math.atan2(SLOT[2]-CP[2],SLOT[0]-CP[0]);d=np.array((math.cos(na),math.sin(na)))
    base=[P(1.35,rad_(q)) for q in(15,45,75,105,135,165,195)]+[P(2.4,rad_(-134))]+[P(3.6,rad_(q)) for q in(-127,-121,-115,-109,-103,-97,-91,-85,-79,-73.5)]+[P(4.65,rad_(q)) for q in(-72,-67,-62)]+[P(3.4,rad_(-57)),P(2.0,rad_(-42))]
    base=fil([(*p,.12) for p in base],.12,3);B=np.array((SLOT[0],SLOT[2]))
    slot=lambda w,a,b:oy(disc_outline([(*B,w),(*(B+d*3),w*1.22)],24),a,b)
    steel=cut(oy(base,189.05,189.88,.05),[slot(.60,188,191),Y(188,191,CP[0],CP[2],.55,24)])
    # plastic cover round the notch and the hub, it quiets the striker
    c=mf.CrossSection([np.array(base if cs(base).area()>0 else base[::-1])]);
    lin=cut(oy(disc_outline([(*B,.86),(*(B+d*.95),.9)],24),188.96,189.97,.04),[slot(.525,188,191),oy([P(8,rad_(q)) for q in(-160,-140,-120,-100,-80,-60,-40)]+[P(3.62,rad_(q)) for q in(-40,-60,-70,-80,-90,-100,-110,-120,-140,-160)],188,191)])
    hub=cut(Y(188.94,189.99,CP[0],CP[2],.86,28),[Y(188,191,CP[0],CP[2],.37,24)])
    return union([paint(steel,'steel'),paint(lin,'coat_blk'),paint(hub,'coat_blk')])
def pawl():
    c=at('claw.pawl');u=np.array((c[0]-PP[0],c[2]-PP[2]));L=np.linalg.norm(u);u/=L;w=np.array((-u[1],u[0]));e=np.array((PP[0],PP[2]));q=lambda a,b:tuple(e+u*a+w*b)
    o=fil([(*q(L-.06,.33),.06),(*q(L-.06,-.42),.1),(*q(L-1.0,-.52),.5),(*q(.3,-.62),.3),(*q(-.75,-.75),.25),(*q(-.95,-.3),.25),(*q(-.55,.3),.3),(*q(.15,.55),.35),(*q(L-1.1,.2),.6)],.1)
    g=cut(oy(o,189.05,189.88,.05),[Y(188,191,PP[0],PP[2],.32,22)]);h=cut(Y(188.94,189.99,PP[0],PP[2],.52,22),[Y(188,191,PP[0],PP[2],.32,22)]);return union([paint(g,'steel'),paint(h,'coat_blk')])
def latch_screws():
    g=[]
    for p in SC:
        y=at('latch.screw_heads')[1]+.05;x,z=p[0],p[2]
        h=rev([(0,0),(.47,0),(.5,-.04),(.5,-.07),(.25,-.33),(.25,-.45),(0,-.45)],(x,y,z),(0,1,0),20)
        s=.13;h=cut(h,[place(union([M.cube((.62,s,.4),True),M.cube((s,.62,.4),True),M.cylinder(.4,.17,.17,12,True)]),(x,y,z),(0,1,0))])
        g+=[paint(h,'zinc'),thread((x,y-.4,z),(x,y-1.75,z),.25,.27,'zinc',8),paint(rod((x,y-1.74,z),(x,y-1.95,z),.2,10,.12),'zinc')]
    return union(g)
# ---------------------------------------------------------------- actuator and its plug
APD=pads('latch.actuator');AP=at('actuator.plug')
def actuator():
    f=at('latch.actuator')[1];b=[];o=fil([(70.75,-19.35,.45),(76.75,-19.35,.45),(76.75,-24.4,.6),(75.7,-25.35,.5),(70.75,-25.35,.45)]);ins=np.array(cs(o).offset(-.17,mf.JoinType.Round,2,16).to_polygons()[0])
    b+=[oy(ins,185.55,f,.05),oy(o,185.6,185.92,.05),oy(ins,184.75,185.65,.12)]                    # two shells and the rim where they meet
    b+=[oy(o,185.34,185.55,.05)]
    # motor and worm housing, a long barrel
    mx,my=72.76,184.45;b+=[Z(-24.9,-19.75,mx,my,1.32,28),Z(-25.15,-24.85,mx,my,1.0,28),Z(-19.8,-19.5,mx,my,.72,24),oz(fil([(mx-1.32,my),(mx+1.32,my),(mx+1.32,185.4),(mx-1.32,185.4)],0),-24.9,-19.75)]
    b+=[Z(z-.09,z+.09,mx,my,1.4,28) for z in(-20.6,-22.3,-24.0)]
    # wheel housing with web
    b+=[Y(184.35,184.8,75.05,-21.7,1.25,32),Y(184.2,184.4,75.05,-21.7,.55,24)]+[hull(rod((75.05,184.72,-21.7),(75.05,184.72,-21.71),.09,8),rod((75.05+1.55*math.cos(a),184.72,-21.7+1.55*math.sin(a)),(75.05+1.55*math.cos(a),184.72,-21.71+1.55*math.sin(a)),.09,8)) for a in rad_(1)*np.array((-60,-120,60,120))]
    # screw ears
    for p in APD:b.append(Y(184.95,f,p[0],p[2],.5,22))
    # socket, open down
    sx,sy=AP[0],AP[1];z1=AP[2]-.1
    b+=[oz(rr(sx,sy,2.95,1.75,.42),z1,-25.0,.05),oz(rr(sx,sy,3.12,1.92,.45),-26.05,-25.8,.05),oz(rr(sx,sy,2.6,1.5,.3),-25.4,-24.6)]
    b+=[oz(rr(sx+s*.55,sy-.95,.16,.42,.05),z1,-25.5,.03) for s in(-1,1)]                              # guides of the tab
    g=union(b);cav=oz(rr(sx,sy,2.62,1.42,.3),z1-1,-25.75)
    g=paint(cut(g,[cav]),'plastic');pins=[paint(oz(rr(sx+d,sy,.22,.07,.02),-26.75,-25.6),'brass') for d in(-.78,0)]
    wedge=paint(oz(rr(sx,sy-1.02,.5,.26,.05),-26.35,-26.05,.04),'plastic')
    # output lever towards the lock lever of the latch
    k=[paint(Z(-19.4,-19.02,75.05,186.0,.32,18),'steel'),paint(oz(dc((75.05,186.0,.4),(74.0,185.35,.26)),-19.02,-18.86,.03),'zinc'),paint(Z(-18.9,-18.45,74.0,185.35,.15,12),'steel')]
    sc=[screwhead((p[0],184.95,p[2]),(0,-1,0),.36) for p in APD]+[screwhead((x,184.75,z),(0,-1,0),.27) for x,z in((74.35,-24.7),(76.25,-23.0))]
    return union([g,wedge]+pins+k+sc)
def loomclip(p,out,along,r,mt='clip_white'):
    """push clip in the panel at p with a band round the loom; returns (solid, middle of the loom)"""
    p=np.array(p,float);out=np.array(out,float);al=np.array(along,float);c=p+out*(.3+r)
    k=[rod(p-out*.55,p+out*.05,.2,12),rod(p-out*.55,p-out*.3,.12,12,.27),rod(p,p+out*.1,.48,20,.4),rod(p+out*.08,p+out*.32,.24,12)]
    band=cut(rod(c-al*.22,c+al*.22,r+.09,20),[rod(c-al,c+al,r-.02,18)]);s=np.cross(al,out);lk=place(M.cube((.42,.3,.36),True),c+s*(r+.18),al,out)
    return paint(union(k+[band,lk]),mt),c
def loom(pts,r,k=4):
    """taped loom: shallow windings, closed blunt ends"""
    p=spline(pts,k);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(6,int(L[-1]/.21));s=np.linspace(0,L[-1],n+1);q=np.c_[[np.interp(s,L,p[:,i]) for i in range(3)]].T
    return paint(pipe(q,lambda t:r*(1 if int(round(t*n))%3 else .93)*(.8 if t<.5/n or t>1-.5/n else 1),9,raw=True),'tapeblk')
def actuator_plug():
    sx,sy,z1=AP;b=[oz(rr(sx,sy,2.46,1.26,.24),z1-.55,-25.95,.05),oz(rr(sx,sy,2.86,1.66,.36),z1-1.5,z1-.2,.07)]
    # tab over the front, with its thumb pad
    b+=[oz(rr(sx,sy-1.27,.62,.12,.04),z1-1.2,-25.85,.03),oz(rr(sx,sy-1.0,.62,.6,.04),z1-1.25,z1-1.0,.03),oz(rr(sx,sy-1.33,.86,.18,.05),z1-1.25,z1-.8,.04)]
    b+=[oz(rr(sx+s*.62,sy-.95,.12,.5,.04),z1-1.4,z1-.3,.03) for s in(-1,1)]
    g=cut(union(b),[oz(rr(sx+d,sy,.3,.14,.03),-27.2,-25) for d in(-.78,0,.78)]+[Z(z1-2.5,z1-1.2,sx+d,sy,.24,14) for d in(-.78,0,.78)])
    o=[paint(g,'plug_grey')]
    clip,c=loomclip(at('plug.loom_clip'),(1,0,0),(0,.94,.34),.3);zb=z1-1.5
    o+=[paint(Z(zb-.12,zb+.4,sx+d,sy,.245,14),'seal_blue') for d in(-.78,0,.78)]
    lp=[c+np.array((.25,2.4,1.0)),c+np.array((0,1.0,.37)),c,c-np.array((0,1.2,.42)),c-np.array((.02,3.0,1.0))];o+=[clip,loom(lp,.3)]
    e=lp[0]-np.array((.05,.35,.15))
    o.append(striped([(sx-.78,sy,zb+.1),(sx-.78,sy,zb-.6),(sx-1.35,sy-.45,zb-1.35),(sx-2.1,183.3,(zb+e[2])/2-1.0),e+(.02,0,-.1)],.1,'wire_red','wire_yellow'))                       # lock wire, cavity A
    o.append(paint(wire([(sx,sy,zb+.1),(sx,sy,zb-.6),(sx-.75,sy-.3,zb-1.55),(sx-1.7,183.4,(zb+e[2])/2-1.25),e+(.1,0,.12)],.1,7),'wire_lg'))                                          # unlock wire, cavity B
    return union(o)
# ---------------------------------------------------------------- rods
def rod_handle():
    a,b=at('handle_rod.handle'),at('handle_rod.latch');r=.18
    p=[a-(.42,0,0),a+(.42,0,0),(a[0]+.42,177.55,-17.5),(78.98,180.4,-19.5),(78.95,b[1]-.5,b[2]),(78.95,b[1],b[2]),(b[0]-.3,b[1],b[2])]
    p=[a-(.42,0,0),a+(.42,0,0),(a[0]+.42,177.55,-17.5),(78.98,180.4,-19.55),(78.92,b[1],b[2]),(b[0]-.28,b[1],b[2])]
    return union([paint(rodwire(bent(p,.36),r),'zinc'),rclip(b,(1,0,0),.24,np.array(p[3])-p[4],r),rclip(a,(1,0,0),.13,(0,.02,-1),r)])
def rod_key():
    a,b=at('key_rod.cylinder'),at('key_rod.latch');r=.18
    p=[a+(.26,0,0),a-(.42,0,0),(79.3,183.4,-14.95),(79.0,185.2,-16.4),(78.92,b[1],b[2]),(b[0]-.28,b[1],b[2])];p=[a+(.26,0,0),(79.28,a[1],a[2]),(79.2,184.1,-15.1),(78.94,b[1],b[2]),(b[0]-.28,b[1],b[2])]
    return union([paint(rodwire(bent(p,.32),r),'zinc'),rclip(b,(1,0,0),.24,np.array(p[2])-p[3],r,L=.8),rclip(a,(1,0,0),-.22,np.array(p[2])-p[1],r,L=.8)])
def rod_bellcrank():
    a,b=at('bellcrank_rod.bellcrank'),at('bellcrank_rod.latch');r=.16
    p=[a-(.26,0,0),a+(.5,0,0),a+(.52,0,-1.6),(72.2,184.42,-13.4),(72.2,b[1],b[2]),b+(.26,0,0)]
    return union([paint(rodwire(bent(p,.32),r),'zinc'),rclip(a,(1,0,0),.22,(0,0,-1),r),rclip(b,(1,0,0),-.22,(0,0,1),r)])
# ---------------------------------------------------------------- cables
def cable(name,mid):
    h,s=at(name+'.handle'),at(name+'.handle_stop');far='latch' if name=='cable_open' else 'bellcrank';e,q=at(f'{name}.{far}'),at(f'{name}.{far}_stop');x=np.array((1.,0,0));y=np.array((0,1.,0))
    pts=[s+y*.8,s+y*3]+[np.array(p,float) for p in mid]+[q-y*2.6,q-y*.8]
    g=[sheath(pts,'coat_blk'),ferrule(s,-y),ferrule(q,y),paint(pipe([h,s-y*.6],.075,7,1),'steel'),barrel(h,x),paint(pipe([q+y*.6,q+y*1.2,e],.075,7,3),'steel'),barrel(e,x)]
    c=pts[0];g+=[paint(rev([(0,-.1),(.31,-.1),(.33,0),(.33,.5),(.27,.62),(0,.62)],c,y,14),'plastic'),paint(rev([(0,-.1),(.31,-.1),(.33,0),(.33,.5),(.27,.62),(0,.62)],pts[-1],-y,14),'plastic')]
    # flat eye that the barrel turns in, crimped on the wire
    for p,d in((h,y),(e,np.array(q)+y*1.2-e)):
        d=d/np.linalg.norm(d);g.append(paint(rod(p+d*.2,p+d*.85,.15,10),'zinc'))
    return union(g)
# ---------------------------------------------------------------- bellcrank
def bellcrank():
    S=at('bellcrank.mount');r_=at('bellcrank_rod.bellcrank');c=at('cable_lock.bellcrank');q=at('cable_lock.bellcrank_stop');P=(182.0,r_[2]+.25);x0=S[0];xa,xb=c[0]-.07,c[0]+.07
    pl=fil([(177.75,-6.0,.35),(178.85,-5.95,.35),(180.6,-7.5,1),(182.0,-8.2,.7),(182.6,-8.6,.5),(182.6,-9.6,.5),(181.6,-9.9,.8),(180.4,-9.95,.6),(179.55,-9.2,.5),(179.0,-8.0,.8),(177.75,-7.7,.35)])
    g=[paint(ox(pl,x0,x0+.16,.03),'zinc')]
    # pressed rib and the bent-over fork for the cable
    g.append(paint(hull(ball((x0+.14,179.3,-7.6),.14,10),ball((x0+.14,181.6,-9.0),.14,10)),'zinc'))
    fk=oy(fil([(x0+.05,-6.05,.02),(71.0,-6.05,.3),(71.15,-7.2,.3),(70.8,-7.65,.25),(x0+.05,-7.65,.02)]),q[1]-.1,q[1]+.1,.025);g.append(paint(cut(fk,[hull(Y(q[1]-1,q[1]+1,q[0],q[2],.264,18),Y(q[1]-1,q[1]+1,q[0],q[2]+2,.22,18))]),'zinc'))
    g.append(paint(ox(fil([(177.75,-7.6),(178.9,-7.6),(178.4,-8.0)],.1),x0,x0+.16),'zinc'))
    # lever with two arms on its rivet
    g.append(flat_lever([(c[1],c[2],.42),(P[0]-.05,(P[1]+c[2])/2,.34),(*P,.55),(r_[1],r_[2],.38)],xa,xb,[(c[1],c[2],.285),(r_[1],r_[2],.175)]))
    g+=[paint(X(x0+.02,xb+.03,*P,.2,16),'steel'),paint(X(x0+.12,xa+.01,*P,.36,18),'clip_white'),rivet((xb,*P),(1,0,0),.35,.11),rivet((x0+.03,*P),(-1,0,0),.02,.02)]
    # welded stud through the panel
    n=at('bellcrank.nut');g+=[paint(X(x0+.1,x0+.24,S[1],S[2],.45,20),'steel'),paint(X(68.95,x0+.12,S[1],S[2],.245,14),'steel'),thread((68.97,S[1],S[2]),(67.95,S[1],S[2]),.245,.17,'steel',10),paint(X(67.96,67.85,S[1],S[2],.2,10,.14),'steel')]
    return union(g)
def bellcrank_nut():
    s=at('bellcrank.nut_seat');d=np.array((-1.,0,0));r=.58;q=lambda h:s+d*h
    g=union([rod(q(0),q(.12),.78,28),rod(q(.1),q(.2),.72,28,.62),rod(q(.12),q(.55),r,6),rod(q(.55),q(.62),r,6,r*.86)]);return paint(cut(g,[rod(q(-1),q(1),.262,14),rod(q(.5),q(.65),.25,14,.38)]),'zinc')
# ---------------------------------------------------------------- key cylinder and switch
KC=at('key_cylinder.handle')
def key_cylinder():
    x,y,z=KC;D=np.array((1.,0,0));q=lambda h:np.array((x+h,y,z))
    face=rev([(0,-.5),(1.29,-.5),(1.29,-.02),(1.24,.05),(1.12,.1),(.98,.1),(.9,.03),(0,.03)],KC,D,40);pl=rev([(0,-.3),(.83,-.3),(.83,.02),(.78,.07),(0,.07)],KC,D,32)
    face=cut(face,[rev([(.83,-.2),(.9,-.2),(.9,1),(.83,1)],KC,D,32)])
    pl=cut(pl,[ox(rr(y,z,.22,.92,.05,2),x-.25,x+1),ox(rr(y,z,.34,1.02,.08,2),x+.035,x+1)]);sl=paint(ox(rr(y,z,.4,1.0,.05,2),x-.27,x-.2),'bore')
    shut=paint(ox(rr(y,z,.14,.84,.03,2),x-.24,x-.12),'steel')
    b=rev([(0,-3.02),(.86,-3.02),(.86,-2.72),(1.02,-2.66),(1.02,-2.46),(.9,-2.44),(.9,-2.3),(1.02,-2.28),(1.12,-2.2),(1.12,-1.62),(1.0,-1.6),(1.0,-1.44),(1.12,-1.42),(1.12,-.72),(1.24,-.6),(1.24,-.45),(0,-.45)],KC,D,30)
    keyway=[ox(rr(y+s*1.2,z,.3,.42,.05,2),x-1.4,x-.6,.03) for s in(1,)]
    g=[paint(face,'metalblk'),paint(pl,'steel'),sl,shut,paint(union([b]+keyway),'clamp')]
    # retaining clip: open spring ring in its groove, with two ears
    cx=x-1.52;ring_=cut(X(cx-.06,cx+.06,y,z,1.5,28),[X(cx-1,cx+1,y,z,1.01,28),ox([(y-.62,z),(y-.95,z+3),(y+.95,z+3),(y+.62,z)],cx-1,cx+1)])
    ear=[ox(rr(y+s*1.12,z+1.08,.5,.42,.12),cx-.06,cx+.3,.02) for s in(-1,1)];g.append(paint(union([ring_]+ear),'steel'))
    # arm for the rod, square on the tail, held by a small ring
    e=at('key_rod.cylinder');t=.075;arm=union([ox(dc((y,z,1.08),(y+.75,z-.72,.55),n=24),e[0]-t,e[0]+t,.025),ox(dc((y+.75,z-.72,.55),(e[1],e[2],.4)),e[0]-t,e[0]+t,.025)])
    g.append(paint(cut(arm,[X(70,90,e[1],e[2],.195,16)]),'zinc'))
    # tail that drives the switch
    g+=[paint(X(x-3.55,x-2.9,y,z,.42,18),'steel'),paint(ox(rr(y,z,.26,.62,.04,2),x-3.8,x-3.4),'steel')]
    return union(g)
def key_switch():
    x,y,z=KC;D=np.array((1.,0,0));o=np.array((79.6,y,z))
    b=rev([(0,-1.12),(.55,-1.12),(.62,-1.05),(1.0,-1.05),(1.1,-.95),(1.1,-.52),(1.17,-.48),(1.17,-.34),(1.1,-.3),(1.1,0),(0,0)],o,D,30)
    b=cut(b,[X(o[0]-.72,o[0]+.1,y,z,.47,18)])
    # three hooks that snap over the collar of the cylinder; the way of the arm stays free
    hk=[]
    for a in(110,190,20):
        a=rad_(a);u=np.array((0,math.cos(a),math.sin(a)));w=np.array((0,-math.sin(a),math.cos(a)));B=np.c_[D,w,u]
        bx=lambda s,c:M.cube(s,True).transform(np.c_[B,o+B@np.array(c)]);hk+=[bx((1.3,.5,.12),(.3,0,1.19)),bx((.22,.5,.2),(-.3,0,1.08))]
    ribs=[X(o[0]-1.0,o[0]-.3,y+1.08*math.cos(a),z+1.08*math.sin(a),.07,6) for a in np.arange(0,2*math.pi,math.pi/6)]
    a=np.array((0,math.cos(rad_(62)),math.sin(rad_(62))));ex=o+a*1.0-(.66,0,0);box_=M.cube((.62,.95,.9),True).transform(np.c_[np.c_[D,np.cross(a,D),a],ex+a*.2])
    g=[paint(union([b,box_]+hk+ribs),'plastic')]
    # pigtail over the latch to the inner panel
    m_=at('key_switch.plug');s=ex+a*.55
    for k,mt in((-.17,'wire_black'),(.17,'wire_white')):
        off=np.array((k,0,0));p=[s+off,s+a*.6+off,(78.2+k*.8,183.7,-11.0+k*.3),(76.6,185.4,-9.8+k*.55),(74.4,185.9,-8.6+k*.5),(72.5,185.6+k*.4,-7.6),(71.3,184.8+k*1.5,-6.6),(m_[0],m_[1]+k*2.2,m_[2]-1.15),(m_[0],m_[1]+k*2.2,m_[2]-.8)]
        g.append(paint(wire(p,.085,7,5),mt) if k<0 else striped(p,.085,'wire_redk','wire_blue'))
    # tape round the pair, and its small connector
    p=spline([s+a*.6,(78.2,183.7,-11.0),(76.6,185.4,-9.8),(74.4,185.9,-8.6),(72.5,185.6,-7.6),(71.3,184.8,-6.6)],5);g.append(loom([p[i] for i in(5,8,11,14,17,20)],.21,3))
    c=oz(rr(m_[0],m_[1],.62,1.14,.1),m_[2]-1.0,m_[2]+.55,.04);c=union([c,oz(rr(m_[0]+.4,m_[1],.1,.34,.03),m_[2]-.85,m_[2]+.35,.02),oz(rr(m_[0]+.33,m_[1],.2,.34,.03),m_[2]-.1,m_[2]+.05,.02)])
    c=cut(c,[oz(rr(m_[0],m_[1]+d,.12,.2,.02),m_[2]-.2,m_[2]+1) for d in(-.374,0,.374)]+[Z(m_[2]-2,m_[2]-.8,m_[0],m_[1],.12,10)]);g.append(paint(c,'clip_white'))
    return union(g)
def key_switch_plug():
    m_=at('key_switch.plug');f=at('key_switch_plug.clip');z0,z1=m_[2]-.1,m_[2]+1.75;b=cut(oz(rr(m_[0],m_[1],1.16,1.6,.16),z0,z1,.05),[oz(rr(m_[0]+.05,m_[1],.96,1.36,.1),z0-1,m_[2]+.75)])
    pins=[paint(oz(rr(m_[0],m_[1]+d,.05,.1,.01,2),m_[2]+.0,m_[2]+.9),'brass') for d in(-.374,.374)]
    foot=union([rod(f-(.5,0,0),f+(.05,0,0),.2,12),rod(f-(.5,0,0),f-(.28,0,0),.12,12,.27),X(f[0],f[0]+.09,f[1],f[2],.45,20),X(f[0]+.05,f[0]+.4,f[1],f[2],.26,14)])
    clip,c=loomclip(at('key_switch_plug.loom_clip'),(1,0,0),(0,-1,-.09),.24)
    lp=[(71.2,183.0,-1.75),(70.6,181.2,-1.5),(70.0,179.2,-2.1),c+(0,1.0,.25),c,c+(0,-.8,-.05),c+(0,-1.7,-.15)];e=np.array(lp[0])+(0,-.35,.02)
    o=[paint(b,'plastic'),paint(foot,'plastic'),clip,loom(lp,.24)]+pins
    for d in(-.374,.374):
        p=[(m_[0],m_[1]+d,z1-.2),(m_[0],m_[1]+d*.9-.1,z1+.55),(m_[0],m_[1]-.75+d*.35,z1+.95+d*.15),e+(0,d*.2,d*.2)];o.append(paint(wire(p,.085,7),'wire_black') if d<0 else striped(p,.085,'wire_redk','wire_blue'))   # signal red/blue, violet on the passenger's side (x_locks.py)
    return union(o)
# ---------------------------------------------------------------- striker, screws, pillar
PF=at('striker.pillar')[1];SP=pads('striker.pillar')
def striker():
    y0=PF-.4;L=[74.0,71.45];b=[];out=dc(*[(p[0],p[2],1.18) for p in SP],(74.1,sz,1.25),(71.3,sz,1.25),n=28)
    pl=oy(out,y0,PF,.07);d=oy(dc((74.05,sz,.92),(71.4,sz,.92),n=24),y0-.16,y0+.05,.05)                       # raised seat of the bar
    r=.45;bar=paint(pipe(bent([(L[0],PF-.1,sz),(L[0],188.45,sz),(L[1],188.45,sz),(L[1],PF-.1,sz)],.5,8),r,16,raw=True),'steel')
    foot=[rod((x,y0-.36,sz),(x,y0-.1,sz),r+.02,24,r+.24) for x in L]
    g=cut(union([pl,d]+foot),[Y(180,200,p[0],p[2],.44,20) for p in SP]+[rod((p[0],y0-.01,p[2]),(p[0],y0+.34,p[2]),.83,36,.44) for p in SP]);return union([paint(g,'steel'),bar])
def striker_screws():
    g=[]
    for p in SP:
        y=PF-.4;h=rev([(0,-.02),(.68,-.02),(.755,.04),(.4,.37),(.4,.55),(0,.55)],(p[0],y,p[2]),(0,1,0),28);h=cut(h,[prism(star(.33),.42,(p[0],y-.1,p[2]),(0,1,0),(1,0,0))])
        g+=[paint(h,'zinc'),thread((p[0],y+.5,p[2]),(p[0],y+1.75,p[2]),.39,.25,'zinc',10),paint(rod((p[0],y+1.74,p[2]),(p[0],y+1.95,p[2]),.32,12,.22),'zinc')]
    return union(g)
def pillar():
    t=.16;x0,x1=69.6,78.6;zt,zb=-13.6,-25.4;o=fil([(x0,zt),(x1,zt),(x1,zb),(x0,zb)],.9,3);inn=np.array(cs(o).offset(-t,mf.JoinType.Round,2,24).to_polygons()[0]);dp=2.4
    pan=cut(oy(o,PF,PF+dp,.1),[oy(inn,PF+t,PF+dp+1)])                                                  # pressed face with its folded edge all round
    lip=cut(oy(np.array(cs(o).offset(.55,mf.JoinType.Round,2,24).to_polygons()[0]),PF+dp-t,PF+dp),[oy(inn,PF,PF+9)])
    bead=[hull(ball((x,PF+.02,zt-1.0),.16,8),ball((x,PF+.02,zb+2.6),.16,8)) for x in(77.3,)]
    tap=oy(dc(*[(p[0],p[2],1.0) for p in SP],n=22),PF+t-.02,PF+t+.42,.04)                                 # tapping plate behind the face
    g=cut(union([pan,lip]+bead),[Y(PF-1,PF+t+.01,p[0],p[2],.5,22) for p in SP]);tap=cut(tap,[Y(PF-1,PF+3,p[0],p[2],.40,18) for p in SP])
    gr=cut(g,[Y(PF-1,PF+1,x,z,.45,20) for x,z in((77.3,-24.1),)]);plugs=[paint(union([Y(PF-.08,PF+.03,x,z,.62,22),Y(PF,PF+.35,x,z,.44,20)]),'rubber') for x,z in((77.3,-24.1),)]
    return union([paint(gr,'body'),paint(tap,'zinc')]+plugs)
# ---------------------------------------------------------------- lock switch
def switch():
    """built lying flat (x into the pull, -y its upper end), then turned into the seat in the driver's pull. The wires leave through the slanted hole in the floor of the seat"""
    d=A['switch.seat'];xa=-np.array(d['dir'],float);xa/=np.linalg.norm(xa);ya=-np.array(d['pads'][0],float);ya-=xa*(ya@xa);ya/=np.linalg.norm(ya)
    ell=lambda a,b,n=32:[(a*math.cos(2*math.pi*i/n),b*math.sin(2*math.pi*i/n)) for i in range(n)];X_=lambda o,a,b,v=0:ox(o,a,b,v)
    bez=cut(union([X_(ell(1.6,1.1),-.16,0,.06),X_(ell(1.3,.86),-.02,.35)]),[X_(ell(1.18,.72),-1,.3)])
    # rocker, dished, the lock side pressed in
    rk=cut(X_(ell(1.12,.66),-.3,.32,.05),[rod((-2.05,0,-3),(-2.05,0,3),1.9,48)])
    lay=rk.translate((-.014,0,0));yl=-.62                                                             # mark printed on the rocker: closed padlock at the lock end only (owner's manual)
    pad_=lambda c:[X_(rr(c,-.13,.36,.28,.04,2),-.6,.1),cut(X_([(c+.14*math.cos(a),.05+.17*math.sin(a)) for a in np.arange(16)*math.pi/8],-.6,.1),[X_([(c+.08*math.cos(a),.05+.11*math.sin(a)) for a in np.arange(12)*math.pi/6],-1,1)])]
    mk=[paint(union(pad_(yl))^lay,'markw')]
    body=[X_(ell(1.18,.76),.28,.8,.04),X_(ell(.86,.6),.75,1.32,.04)]
    sn=[X_(fil([(k*1.05,-.3),(k*1.3,-.24),(k*1.3,.24),(k*1.05,.3)],.05),.2,.5,.04) for k in(-1,1)]
    g=[paint(bez,'plastic'),paint(rk,'dome'),paint(union(body+sn),'plastic')]+mk
    g=[union(g).transform(np.c_[xa,ya,np.cross(xa,ya),at('switch.seat')])]
    # wires: out at the end of the body, up inside the pull to its foot, through the trim to the plug on its back
    W=lambda x,y,z=0:at('switch.seat')+xa*x+ya*y+np.cross(xa,ya)*z;a,b=np.array((62.996,116.411,-15.489)),np.array((67.2,115.875,-13.94));u=(b-a)/np.linalg.norm(b-a);w=at('switch.loom_clip')
    p=w+(.62,0,0);g.append(loom([W(1.0,-.78),W(1.2,-.98),a+u*.1,W(1.38,-1.5),W(1.4,-2.0),W(1.5,-2.5),W(1.75,-3.0),W(2.5,-3.42),W(3.6,-3.6),b,b+(.5,-.5,-.45),(67.75,114.6,-15.2),(67.4,113.1,-16.5),p+(0,1.9,.15)],.11,3))
    for k,mt in((-.2,'wire_black'),(.2,'wire_violet')):
        for e in(1,-1):g.append(paint(wire([p+(0,e*2.0,.15*(e>0)+k*.3),p+(0,e*1.5,k*.7),p+(0,e*1.1,k),p+(0,e*.7,k)],.08,7),mt))
    c=union([M.cube((.84,1.7,1.0),True).translate(p),M.cube((.96,.5,1.12),True).translate(p),M.cube((.34,.62,.12),True).translate(p+(0,.5,.55)),rod(w+(.02,0,0),w+(.3,0,0),.24,14),X(w[0],w[0]+.1,w[1],w[2],.46,20),X(w[0]-.12,w[0]+.05,w[1],w[2],.12,10)]);g.append(paint(c,'clip_white'))
    g.append(loom([p+(0,-1.9,0),p+(.1,-2.6,.2),p+(.35,-3.6,.9),p+(.6,-4.4,1.9)],.17))
    return union(g)
# ---------------------------------------------------------------- all of them
c_=lambda i:at(i)
add('lock_latch',latch(),'plastic',at('latch.mount'));add('lock_latch_claw',claw(),'steel',CP);add('lock_latch_pawl',pawl(),'steel',PP);add('lock_latch_screws',latch_screws(),'zinc',at('latch.screw_heads'),1)
add('lock_actuator',actuator(),'plastic',at('latch.actuator'));add('lock_actuator_plug',actuator_plug(),'plug_grey',AP,1)
add('lock_rod_handle',rod_handle(),'zinc',at('handle_rod.latch'));add('lock_rod_key',rod_key(),'zinc',at('key_rod.latch'));add('lock_rod_bellcrank',rod_bellcrank(),'zinc',at('bellcrank_rod.latch'))
add('lock_cable_open',cable('cable_open',[(70.45,131.5,-9.9),(70.4,140,-10.5),(70.35,157,-10.7),(70.4,166,-11.6),(70.8,174,-14.0)]),'coat_blk',at('cable_open.latch'))
add('lock_cable_lock',cable('cable_lock',[(70.4,131.5,-8.0),(70.35,137.5,-9.35),(70.3,141.5,-9.6),(70.3,157,-9.6),(70.3,170.0,-9.55),(70.35,174.2,-9.2)]),'coat_blk',at('cable_lock.bellcrank'))
add('lock_bellcrank',bellcrank(),'zinc',at('bellcrank.mount'));add('lock_bellcrank_nut',bellcrank_nut(),'zinc',at('bellcrank.nut_seat'),1)
add('lock_key_cylinder',key_cylinder(),'metalblk',KC);add('lock_key_switch',key_switch(),'plastic',at('key_switch.cylinder'),1);add('lock_key_switch_plug',key_switch_plug(),'plastic',at('key_switch.plug'),2)
add('lock_striker',striker(),'steel',at('striker.pillar'));add('lock_striker_screws',striker_screws(),'zinc',at('striker.screws'),1);add('lock_pillar',pillar(),'body',at('striker.pillar'))
add('lock_switch',switch(),'plastic',at('switch.seat'))
f=WORK+'/x_locks_door.blend';bpy.data.libraries.write(f,set(OUTL),fake_user=True)
for n,t in TRI.items():print(f'{n:24s}{t:7d}')
print('TOTAL',sum(TRI.values()),'triangles',len(TRI),'objects ->',f);json.dump(TRI,open(WORK+'/x_locks_door.tris.json','w'))
