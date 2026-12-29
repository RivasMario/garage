"""Front lower arm, upper arm, ball joints and their bolts, driver's side."""
from ch import *
from csg import *
from csg import bolt as fbolt
import json
from scipy.interpolate import PchipInterpolator as PI
A=np.array;S=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));u3=lambda v:A(v,float)/np.linalg.norm(v)
mat('farm_boot',(24,25,26),.5,0,'rubber',.2,uvs=.3)
def clear(g):
    """keep the arm .2 clear of the crossmember's ears and of the bolt heads and nuts outside them (body: incoming/body/second)"""
    with bpy.data.libraries.load(ROOT+'/../nb/second/body.blend') as(x,y):y.objects=['subframe']
    o=y.objects[0];me=o.data;me.calc_loop_triangles();v=np.array([o.matrix_world@w.co for w in me.vertices],float)-np.array(hp.MOVE)-np.array((0,DY,0));t=np.array([q.vertices[:] for q in me.loop_triangles])
    bpy.data.objects.remove(o);q=m.Mesh64(v,t.astype('uint64'));q.merge();s=m.Manifold(q);assert not s.is_empty();u=.2
    g=cut(g,[s.translate(d) for d in((0,0,0),(u,0,0),(0,u,0),(0,-u,0),(0,0,u),(0,0,-u),(u,u,0),(u,-u,0))])
    for F_,R in((hp.F_LOW,2.05),(hp.F_UP,2.35)):
        for e in('front','rear'):
            c=F_[e];y1=c[1]+F_['sleeve']/2+(.35 if (F_,e)!=(hp.F_UP,'rear') else 0);g=cut(g,[rod((c[0],y1,c[2]),(c[0],y1+3,c[2]),R,32)])
    return max(g.simplify(.015).decompose(),key=lambda s:s.volume())
def loop(ps,n=5):
    q=[A(p,float) for p in ps];o=[];N=len(q)
    for i in range(N):
        a,b,c,d=q[i-1],q[i],q[(i+1)%N],q[(i+2)%N]
        for k in range(n):t=k/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return A(o)
def quad(g,n):
    """fewer triangles by quadric collapse, still closed"""
    w=g.to_mesh64();me=bpy.data.meshes.new('q');me.from_pydata(np.array(w.vert_properties)[:,:3].tolist(),[],np.array(w.tri_verts).tolist());o=bpy.data.objects.new('q',me);col.objects.link(o)
    k=o.modifiers.new('d','DECIMATE');k.ratio=min(1,n/g.num_tri());e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());b=bpy.data.meshes.new_from_object(e);o2=bpy.data.objects.new('q2',b)
    try:r=solid(o2)
    except AssertionError:print('quad failed',n);r=g
    bpy.data.objects.remove(o);bpy.data.objects.remove(o2);print('quad',g.num_tri(),'->',r.num_tri());return max(r.decompose(),key=lambda s:s.volume())
def rail(P,sec,z):
    """closed band along a closed outline; sec = (outwards, up) corners"""
    P=A(P);R_=[np.c_[offset(P,a),z+b] if a else np.c_[P,z+b] for a,b in sec];N,K=len(P),len(sec);v=np.stack(R_,1).reshape(-1,3);f=[]
    for i in range(N):
        for j in range(K):
            a,b,c,d=i*K+j,i*K+(j+1)%K,((i+1)%N)*K+(j+1)%K,((i+1)%N)*K+j;f+=[(a,b,c),(a,c,d)]
    f=np.array(f)
    if np.einsum('ij,ij->i',np.cross(v[f[:,0]],v[f[:,1]]),v[f[:,2]]).sum()<0:f=f[:,::-1]
    q=M(m.Mesh64(v,f.astype('uint64')));assert not q.is_empty(),q.status();return q
class Plate:
    """pressed box section: outline and windows in plan, own top and bottom height at every point"""
    def __init__(s,out,win,top,bot,step,lo,hi):s.out,s.win,s.top,s.bot,s.step,s.lo,s.hi=out,win,top,bot,step,lo,hi
    def d2(s,p):
        d=poly2(p,s.out)
        for w in s.win:d=np.maximum(d,-poly2(p,w))
        return d
    def f(s,fn):
        def g(q):
            nz=int(np.argmax(np.any(q[:,:2]!=q[0,:2],1)));p=q[::nz,:2];d=s.d2(p);return fn(np.repeat(d,nz),q[:,2],np.repeat(s.top(p,d),nz),np.repeat(s.bot(p,d),nz))
        return g
    def solid(s,fn,tol,step=None):return field([(s.f(fn),.1)],s.lo,s.hi,step or s.step,tol)
def slab(d,z,t,b,r):
    a=d+r;c=np.maximum(z-t,b-z)+r;return np.minimum(np.maximum(a,c),0)+np.hypot(np.maximum(a,0),np.maximum(c,0))-r
def bead(ps,r=.17,step=.42,n=5):
    """weld bead with ripples along a polyline"""
    p=A(ps,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=max(4,int(L[-1]/step));t=np.linspace(0,L[-1],k)
    q=np.stack([np.interp(t,L,p[:,i]) for i in range(3)],1);return pipe(q,lambda t:r*(1+.16*(-1)**int(round(t*(k-1))))*(.6 if t in(0.,1.) else 1),n,raw=True)
def offset(P,d):
    n=np.roll(P,-1,0)-np.roll(P,1,0);n/=np.linalg.norm(n,axis=1)[:,None];s=np.sign((P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum());return P+s*d*np.c_[n[:,1],-n[:,0]]
def bush(c,L,tl,tr,br,flange=0):
    """steel tube, rubber, steel sleeve, axis y. flange: +-1 = rubber collar with steel washer lip at that end"""
    c=A(c);h=tl/2;H=L/2;w=.32;sr=br+.42;o=c-A([0,H,0]);y=(0,1,0);a=H-h;b=H+h
    tube_=rev([(tr-w,a),(tr-.07,a),(tr,a+.07),(tr,b-.07),(tr-.07,b),(tr-w,b)],o,y,28)
    e0=(a+.02,a-.16,a-.16);r=[(sr-.02,a-.16),(sr+.42,a-.2),(tr-w-.22,a+.0),(tr-w+.02,a+.2),(tr-w+.02,b-.2),(tr-w-.22,b),(sr+.42,b+.2),(sr-.02,b+.16)]
    g=[tube_,paint(rev(r,o,y,26),'bushrub'),paint(rev([(br,.05),(br+.05,0),(sr-.05,0),(sr,.05),(sr,L-.05),(sr-.05,L),(br+.05,L),(br,L-.05)],o,y,20),'zinc')]
    if flange:
        m=lambda q:[(r,y_ if flange<0 else L-y_) for r,y_ in q]
        g+=[paint(rev(m([(tr-w-.1,a+.05),(tr+.14,a+.0),(tr+.2,a-.05),(tr+.2,a-.13),(tr+.14,a-.17),(tr-w-.1,a-.17)]),o,y,28),'zinc')]
    return g
def nut(p,d,r,stud):
    p=A(p,float);d=u3(d);q=lambda h:p+d*h;return union([paint(union([rod(q(-.05*r),q(.18*r),r*1.3,20),rod(q(.15*r),q(1.2*r),r,6),rod(q(1.2*r),q(1.34*r),r,6,r*.82)]),'zinc'),thread(q(1.25*r),q(1.2*r+stud*1.5),stud,.2,n=12)])
def castle(p,d,r=.6,af=1.8,pin=(1,0,0)):
    """castle nut on face p, stud along d, cotter pin through it"""
    p=A(p,float);d=u3(d);q=lambda h:p+d*h;R=af/2/math.cos(math.pi/6);pin=u3(A(pin)-d*(A(pin)@d));s=np.cross(d,pin)
    b=(rod(q(0),q(1.0),R,6)^rod(q(-.35),q(1.0),R*1.32,28,R*.9))^rod(q(0),q(1.45),R*1.32,28,R*.78)
    b=union([b,rod(q(.95),q(1.5),af*.44,28),rod(q(0),q(.12),af*.5+.12,28)]);sl=[]
    for i in range(3):
        a=math.pi*i/3;v=pin*math.cos(a)+s*math.sin(a);sl.append(place(M.cube((3,.3,.9),True),q(1.52),d,v))
    b=paint(cut(b,sl+[rod(q(-.3),q(2),r-.01,14)]),'zinc')
    c=q(1.27);e=af*.44+.12
    legs=[[c-pin*(e+.12),c+pin*e+s*.06*k,c+pin*(e+.12)+s*(.16*k),c+pin*(e+.1)+s*(.75*k)+d*.05] for k in(1,-1)]
    P=union([pipe(l,.105,8,5) for l in legs]+[pipe([c-pin*(e+.05)+s*.05,c-pin*(e+.22)+s*.17,c-pin*(e+.42)+s*.1,c-pin*(e+.46),c-pin*(e+.42)-s*.1,c-pin*(e+.22)-s*.17,c-pin*(e+.05)-s*.05],.105,8,4)]).simplify(.01)
    return union([b,paint(P,'steel')]),cut(union([P.scale((1,1,1)),rod(c-pin*1.0,c+pin*1.0,.18,12)]),[])
def ballparts(J,z_top,hr,t0,t1):
    """boot and stud. s=+1 stud up. z_top = height along the stud from the ball where the housing ends"""
    B=A(J['ball']);d=u3(J['stud']);bc=A(J['boss']);t=(bc-B)@d;h0=t-J['boss_h']/2;h1=t+J['boss_h']/2;H=h0-z_top
    bo=[(.6,z_top-.15),(hr-.24,z_top-.15),(hr-.2,z_top+.05),(hr-.32,z_top+.14),(hr-.17,z_top+.2*H+.08),(hr-.12,z_top+.36*H),(hr-.2,z_top+.52*H),(hr-.42,z_top+.68*H),(hr-.72,z_top+.8*H),(hr-.95,h0-.17),(hr-.9,h0-.13),(hr-.9,h0-.04),(hr-1.0,h0),(.6,h0)]
    boot=paint(rev(bo,B,d,32),'farm_boot');ring=paint(rev([(hr-.3,z_top+.02),(hr-.17,z_top+.05),(hr-.17,z_top+.13),(hr-.3,z_top+.16)],B,d,32),'steel')
    st=[paint(rev([(0,0),(t0,0),(t0,h0),(t1,h1-.1),(.6,h1-.02),(0,h1-.02)],B,d,24),'steel')]
    a=B+d*(h1-.05);st.append(thread(a,B+d*(h1+1.62),.6,.24,n=12));return boot,ring,st,B+d*h1,d
# ================================================================= lower arm
L=hp.F_LOW;fx,fy,fz=L['front'];ry=L['rear'][1];E=A(hp.F_SHOCK['eye']);ex,ey,ez=E;eh=hp.F_SHOCK['eye_sleeve']/2;LB=A(hp.F_LBJ['ball']);lug=A(hp.F_BAR['lug'])
hx=(fx+7.6,fy+4.6)                                                     # big access hole
low=loop([(58.4,13.5),(57.3,12.7),(54.0,12.5),(49,12.0),(44.5,12.0),(40.5,12.35),(37.2,12.5),(36.6,14.5),(37.2,16.4),(39.4,17.0),(40.7,19.2),(41.3,24),(41.5,30),(41.3,36),(40.9,41.5),(40.1,45.2),(38.4,46.6),(36.6,46.8),(36.6,48.5),(36.8,50.2),(39.4,50.5),(42.3,49.5),(44.4,46.6),(45.5,42.0),(46.2,37.8),(47.4,34.0),(49.6,30.8),(52.6,28.2),(55.6,26.2),(57.2,24.4),(57.9,22.4),(58.4,20.0),(58.6,18),(58.6,15)],5)
zc=PI([30,38,45,52,58,70],[fz,fz,-58.85,-59.15,-59.3,-59.35]);hh=PI([30,38,45,52,58,70],[1.75,1.75,1.75,1.8,1.7,1.6])
rh=lambda p:np.hypot(p[:,0]-hx[0],p[:,1]-hx[1])
def swage(p,d):                                                        # long pressed channel of the rear leg, running out towards the shock
    w=S((p[:,1]-23.5)/3)*S((45.5-p[:,1])/2.5);return w*S((-d-1.15)/.6)
def ring(p,R):r=rh(p);return S((R+.75-r)/.5)
def ltop(p,d):return zc(p[:,0])+hh(p[:,0])*(1+.12*S((p[:,1]-26)/8))-.42*swage(p,d)+.2*ring(p,1.5)
def lbot(p,d):return zc(p[:,0])-hh(p[:,0])*(1+.12*S((p[:,1]-26)/8))+.36*swage(p,d)-.2*ring(p,1.5)
LP=Plate(low,[],ltop,lbot,.2,(35.6,10.6,-62.4),(61.8,51.6,-55.6))
seam=lambda t,b:(t+b)/2-.1
body=LP.solid(lambda d,z,t,b,r=.75:np.minimum(np.maximum(slab(d,z,t,b,r),seam(t,b)-.25-z),slab(d+.26,z,t-.3,b,r)),.008)
body=quad(body,5400)
inner=LP.solid(lambda d,z,t,b:slab(d+.62,z,t-.34,b+.34,.45),.03,.4)
inner=quad(inner,500)
# shock pocket and ball joint fork: one U-shaped plate
y0,y1=ey-eh,ey+eh;T=.45;JY=LB[1]+.2;fw=2.0;bx,bz=60.2,-58.5;FL=-59.6;xb=51.4
pin_=[(xb,y0+.9),(xb+.9,y0),(57.0,y0),(58.8,JY-fw),(63.2,JY-fw),(63.2,JY+fw),(58.55,JY+fw),(57.0,y1),(xb+.9,y1),(xb,y1-.9)]
pin_=[(xb,y0+.9),(xb+.26,y0+.26)]+pin_[1:-1]+[(xb+.26,y1-.26)]+[(xb,y1-.9)]
def off(P,d):return m.CrossSection([[tuple(map(float,q)) for q in P]]).offset(d,m.JoinType.Miter,3,0)
def vert(c,a,b):return c.extrude(b-a).translate((0,0,a))
cin=m.CrossSection([pin_]);cin=cin if not cin.is_empty() else m.CrossSection([pin_[::-1]])
cou=cin.offset(T,m.JoinType.Round,2,16);keep=lambda a,b:M.cube((b-a,30,30)).translate((a,0,-70))
side=[(-1,-60.15),(xb-1,-56.75),(xb+.4,-56.6),(ex-2.0,-55.5)]+[(ex+1.75*math.cos(a),ez+1.75*math.sin(a)) for a in np.linspace(math.radians(152),math.radians(28),18)]+[(57.3,-56.0),(59.0,-57.05),(bx-.2,-57.12)]+[(bx+.15+1.35*math.cos(a),bz+1.4*math.sin(a)) for a in np.linspace(math.radians(75),math.radians(-88),12)]+[(xb-1,-60.05)]
side=side[1:]
prof=prism([(z,-x) for x,z in side],14,(0,ey-8,0),(0,1,0),(0,0,1))
prof=place(cs([(x,z) for x,z in side]).extrude(14),(0,ey+7,0),(0,-1,0),(1,0,0))   # x stays x, across = d x up
plate=vert(cou,-60.05,-50)^prof;assert not plate.is_empty()
pocket=vert(cin,FL,-48)
walls=cut(plate,[pocket])
inner=cut(inner,[vert(cou.offset(.0),-60.05,-50),Y(fy-4,fy+4,fx,fz,L['tube_r']+.35),Y(ry-4,ry+4,fx,fz,L['tube_r']+.35)]+[])
wn=(57.8,JY+1.35);wnut=Z(-60.9,FL-.1,*wn,.95,20);inner=cut(inner,[wnut,Z(-63,-55,*hx,1.5+.3,28)]);inner=max(inner.decompose(),key=lambda s:s.volume())
flange_=[]                                                              # rolled collar in the big hole
P0h=A([[hx[0],hx[1]]]);dt=float(ltop(P0h,A([-5.]))[0]);db=float(lbot(P0h,A([-5.]))[0])
small=[(44.0,41.0,.55),(43.4,33.5,.4),(48.5,21.5,.45),(51.0,25.4,.4)]
drain=[(45.3,30.6,.6),(43.0,43.6,.4),(54.2,13.7,.35),(50.4,20.4,1.35)]
def topz(x,y):p=A([[x,y]]);return float(ltop(p,LP.d2(p))[0])
def botz(x,y):p=A([[x,y]]);return float(lbot(p,LP.d2(p))[0])
arm=cut(union([body]),[inner])
sm_=offset(low,-.09);zz=lambda q:(topz(*q)+botz(*q))/2-.1-.27
def runs(P,ok):
    o=[];c=[]
    for q in list(P)+[P[0]]:
        if ok(q):c.append(q)
        elif c:o.append(c);c=[]
    if c:o.append(c)
    return [c for c in o if len(c)>3]
wl=[bead([(q[0],q[1],zz(q)) for q in c],.17) for c in runs(sm_,lambda q:q[0]>fx+2.7 and q[0]<59.4)]
# weld between the shock bracket and the top shell
co=np.array(cou.offset(.02).to_polygons()[0]);cc=[]
for i in range(len(co)):
    a,b=co[i-1],co[i];k=max(1,int(np.linalg.norm(b-a)/.3));cc+=[a+(b-a)*j/k for j in range(k)]
i0=int(np.argmax([q[0] for q in cc]));cc=cc[i0:]+cc[:i0]
wl+=[bead([(q[0],q[1],topz(*q)+.03) for q in c],.21,.36) for c in runs(cc,lambda q:q[0]<57.7 and LP.d2(A([q]))[0]<-.85)]
# welds round the leg ends at the two tubes
for cy,sg in((fy,1),(ry,1)):
    r=L['tube_r'];yy=(cy-2.0,cy+1.95);a0=math.radians(42);zq=lambda a:(fx+(r+.03)*math.cos(a),fz+(r+.03)*math.sin(a))
    arc=[(zq(a)[0],yy[0]+.0,zq(a)[1]) for a in np.linspace(-a0,a0,8)]
    for s in(-1,1):wl.append(bead([(zq(s*a0)[0],y,zq(s*a0)[1]) for y in np.linspace(yy[0]+.15,yy[1]-.15,9)],.19))
# lug for the stabilizer link: plate in the y-z plane, foot bent onto the shell
lt=.45;lp=prism(disc_outline([(0,0,1.25),(4.7,-2.0,.3),(4.3,-3.2,.35),(3.3,-3.9,.35),(1.0,-1.6,.6)],28),lt,(lug[0]-lt/2,lug[1],lug[2]),(1,0,0),(0,1,0),.05)
tz=lambda y:topz(lug[0]+.5,y);foot=hull(*[Z(tz(y)-.25,tz(y)+.24,lug[0]+x,y,.35,12) for x in(.2,.55) for y in(13.75,14.4)])
wl+=[bead([(lug[0]-lt/2-.02,y,topz(lug[0],y)+.02) for y in np.linspace(13.55,14.55,6)],.14),bead([(lug[0]+.91,y,tz(y)+.03) for y in np.linspace(13.6,14.65,6)],.12)]
wl+=[bead([(lug[0]+k*(lt/2+.02),12.72,z) for z in np.linspace(-59.35,-58.35,6)],.14) for k in(-1,1)]
rw=y1+T+.0;lugc=[X(lug[0]-1,lug[0]+1,lug[1],lug[2],.52,22)]
g=union([cut(arm,[pocket]),walls,cut(wnut,[pocket]),lp,cut(foot,[pocket])]+[cut(w,[pocket]) for w in wl])
holes=[Z(-63,-54,*hx,1.5,36)]+[Z(topz(x,y)-1.2,topz(x,y)+1,x,y,r,20) for x,y,r in small]+[Z(botz(x,y)-1,botz(x,y)+1.2,x,y,r,28 if r>1 else 20) for x,y,r in drain if r<1]
holes+=[Z(botz(50.4,20.4)-1,botz(50.4,20.4)+.6,48.6,20.6,1.15,28)]
holes+=[Y(ey-6,ey+6,ex,ez,hp.F_SHOCK['bolt']/2+.03,24),Y(JY-4,JY+4,bx,bz,.62,24),Z(-61.5,-59,*wn,.5,18)]+lugc
holes+=[Y(cy-2.6,cy+2.6,fx,fz,L['tube_r']-.31,44) for cy in(fy,ry)]
g=cut(g,holes)
g=union([g]+[b for c in(L['front'],L['rear']) for b in bush(c,L['sleeve'],L['tube_len'],L['tube_r'],L['bolt']/2+.02)])
g=max(g.decompose(),key=lambda s:s.volume()).simplify(.004);g=clear(g);make('front_lower_arm',g,'armblk',col,MATS,34)
# ================================================================= lower ball joint: forged, tongue in the fork
J=hp.F_LBJ;Hr=2.35;d=u3(J['stud']);zt=.85;nk=[(bx+.5,JY,-58.7),(62.6,JY-.05,-59.75),(LB[0],LB[1],-60.9)]
fb=field([(f_rev([(0,-2.0),(1.5,-2.0),(2.05,-1.75),(Hr,-1.1),(Hr,zt-.2),(Hr-.15,zt),(0,zt)],LB,d,.02),.1),(f_chain(nk,[1.05,1.15,1.35]),.9),(f_prism([(-1.7,-1.98),(1.3,-1.98),(1.3,1.98),(-1.7,1.98)],2.25,(bx,JY,FL-.0),(0,0,1),(1,0,0),.25),.8),
  (f_prism([(-1.35,-1.05),(2,-1.05),(2,1.05),(-1.35,1.05)],1.5,(wn[0]+.05,wn[1]-.1,FL),(0,0,1),(1,0,0),.3),.5)],(56.2,11.5,-63.6),(69.8,19.6,-56.2),.15,.008)
fb=quad(fb,1900)
box_=cin.offset(0,m.JoinType.Miter,3,0)
fork=vert(cou.offset(.3),-64,-50)^M.cube((8.0,30,30)).translate((54.8,0,-70));inside=vert(cin.offset(-.0),FL,-50)
fb=cut(fb,[cut(fork,[inside])])
fb=cut(fb,[Y(JY-4,JY+4,bx,bz,.62,24),Z(-61,-55,*wn,.5,18)]+[Z(FL+1.5,-55,*wn,1.13,22)])
boot,rg,st,LN,Ld=ballparts(J,zt,Hr,.86,.72);cap=paint(rev([(0,-2.12),(1.35,-2.12),(1.45,-2.0),(1.45,-1.8),(0,-1.8)],LB,d,32),'zinc')
nutL,pinL=castle(LN,Ld,pin=(1,.35,0))
g=union([fb,boot,rg,cap]+[cut(q,[pinL]) for q in st]);make('front_lower_ball_joint',max(g.decompose(),key=lambda s:s.volume()).simplify(.002),'castiron',col,MATS)
make('front_lower_ball_joint_nut',nutL.simplify(.003),'zinc',col,MATS)
def cbolt(a,b,d,r,af,nutside=True):
    """head outside a, nut outside b, shank between"""
    a=A(a,float);b=A(b,float);R=af/2/math.cos(math.pi/6);d=u3(b-a);G=[fbolt(a,-d,R,mat='zinc'),paint(rod(a-d*.05,b+d*.1,r-.02,20),'zinc')]
    if nutside:G+=[nut(b,d,R,r)]
    return G
b1=cbolt((bx,JY-fw-T,bz),(bx,JY+fw+T,bz),0,.6,1.7);p2=A([*wn,FL+1.5])
b2=[fbolt(p2,(0,0,1),.81,washer=1.1),paint(rod(p2+A([0,0,.05]),p2-A([0,0,1.4]),.48,18),'zinc'),thread(p2-A([0,0,1.3]),p2-A([0,0,2.7]),.5,.24)]
make('front_lower_ball_joint_bolts',union(b1).simplify(.003)+union(b2).simplify(.003),'zinc',col,MATS)
# ================================================================= cam bolts
def cam(c,head):
    """head = -1: head in front"""
    c=A(c);y=A([0,1.,0])*-head;h=L['sleeve']/2;ear=.4;G=[];r=L['bolt']/2
    for s in(-1,1):                                                      # s=-1 head end
        q=c+y*s*(h+ear);o=y*s;ec=q+A([0,0,-.42]);n=32;pl=rod(ec,ec+o*.34,1.75,n);k=[]
        k=[]
        for i in range(-6,7):
            a=math.radians(-90+i*12);v=A([math.cos(a),0,math.sin(a)]);l=.5 if i==0 else .34 if i%3==0 else .22
            k.append(place(M.cube((l*2,.055,.12),True),ec+v*1.75+o*.34,o,v))
        pl=cut(pl,k);G.append(paint(pl,'zinc'));f=q+o*.33
        if s<0:G.append(fbolt(f,o,.98,washer=1.2))
        else:G+=[nut(f,o,.98,r)]
    G.append(paint(rod(c-y*(h+ear+.1),c+y*(h+ear+.5),r-.0,24),'zinc'));return union(G).simplify(.003)
make('front_lower_arm_bolts',cam(L['front'],-1)+cam(L['rear'],1),'zinc',col,MATS)
# ================================================================= upper arm
U=hp.F_UP;ux,uy,uz=U['front'];uy2=U['rear'][1];UB=A(hp.F_UBJ['ball']);W_=hp.F_UP_WINDOW;wx0,wx1=W_['x'];wy=W_['at'][1];wh=W_['half_y'];tx,ty,tz=UB
up=loop([(tx+2.75,ty),(tx+2.0,ty-2.0),(tx,ty-2.85),(58.4,ty-3.8),(54.0,12.6),(49,10.7),(44.5,8.6),(41,7.2),(38,6.95),(36.2,7.1),(36.0,9),(36.2,10.9),(38.6,11.3),(41.0,12.6),(42.7,15),(43.6,18),(43.7,21),(43.2,24),(41.8,26.7),(39.6,28.6),(37.4,29.05),(36.2,29.2),(36.0,31),(36.2,32.9),(38.4,33.1),(42,32.6),(46,31.6),(51,30.0),(55.4,28.0),(58.6,25.2),(61.0,22.4),(tx+1.9,ty+2.1)],5)
win=loop([(wx0-.35,wy),(wx0-.2,wy-wh+.6),(wx0+1.4,wy-wh-.55),(53,wy-wh-.3),(57.0,wy-wh-.05),(wx1+.1,wy-wh+1.5),(wx1+.25,wy),(wx1+.1,wy+wh-1.5),(57.0,wy+wh+.05),(53,wy+wh+.3),(wx0+1.4,wy+wh+.55),(wx0-.2,wy+wh-.6)],4)
uc=PI([30,36,42,49,55,59,tx,70],[uz,uz,-42.0,-40.2,-38.1,-36.5,-35.6,-35.5]);uh=PI([30,37,44,52,58,tx,70],[1.6,1.6,1.45,1.35,1.05,.72,.7])
dw=lambda p:poly2(p,win);do=lambda p:poly2(p,up)
def usw(p,d):return S((-d-.7)/.85)*S((p[:,0]-38.8)/1.5)*S((57.5-p[:,0])/2)
def rim(p):return .22*S((.85-dw(p))/.7)*S((58.6-p[:,0])/1.5)
def utop(p,d):return uc(p[:,0])+uh(p[:,0])-.36*usw(p,d)+rim(p)*(S((dw(p)-.0)/.01))
def ubot(p,d):return uc(p[:,0])-uh(p[:,0])+.3*usw(p,d)
UP=Plate(up,[win],utop,ubot,.14,(34.9,5.6,-45),(66,34.6,-33.2))
def ush(d,z,t,b,r=.55):
    return slab(d+.3,z,t,b,r)
ubody=quad(UP.solid(ush,.005),5500);uinner=UP.solid(lambda d,z,t,b:slab(d+.62,z,t-.32,b+.36,.4),.03,.35)
uinner=quad(uinner,450)
uinner=cut(uinner,[Y(c-4,c+4,ux,uz,U['tube_r']+.35) for c in(uy,uy2)]+[M.cube((9,30,30)).translate((57.6,0,-60))]);uinner=[s for s in uinner.decompose() if s.volume()>1]
utz=lambda x,y:float(utop(A([[x,y]]),UP.d2(A([[x,y]])))[0]);ubz=lambda x,y:float(ubot(A([[x,y]]),UP.d2(A([[x,y]])))[0])
uw=[rail(up,[(-.5,.02),(-.03,.02),(0,.07),(0,.37),(-.03,.42),(-.5,.42)],ubot(up,np.zeros(len(up)))).simplify(.012)]
for c in(uy,uy2):
    r=U['tube_r'];a0=math.radians(40)
    for s in(-1,1):uw.append(bead([(ux+(r+.03)*math.cos(s*a0),y,uz+(r+.03)*math.sin(s*a0)) for y in np.linspace(c-1.75,c+1.75,9)],.18))
us=offset(up,-.3);uw+=[bead([(q[0],q[1],ubz(*q)+.45) for q in c],.13,.45,4) for c in runs(us,lambda q:39<q[0]<57.6)]
UJ=hp.F_UBJ;ud=u3(UJ['stud']);ur=2.05;ut=1.25
hous=rev([(0,-1.95),(1.35,-1.95),(1.62,-1.82),(1.75,-1.55),(1.75,-1.2),(ur,-1.05),(ur,ut-.12),(ur-.12,ut),(0,ut)],UB,ud,40)
crimp=paint(rev([(0,-1.98),(.9,-1.98),(1.12,-2.06),(1.3,-2.06),(1.42,-1.97),(1.42,-1.8),(0,-1.8)],UB,ud,28),'zinc')
wr=bead([UB-ud*(1.0-0)+(ur+.0)*(math.cos(a)*basis(ud)[:,0]+math.sin(a)*basis(ud)[:,1]) for a in np.linspace(0,2*math.pi,60)],.12,.36)
boot,rg,st,UN,Ud=ballparts(UJ,ut,ur,.80,.67);nutU,pinU=castle(UN,Ud,pin=(1,-.4,0))
g=cut(union([ubody]),uinner)
uh_=[Z(utz(x,y)-1,utz(x,y)+1,x,y,r,18) for x,y,r in((45.5,15.0,.4),(45.5,27.4,.4))]+[Z(ubz(x,y)-1,ubz(x,y)+1,x,y,r,18) for x,y,r in((41.5,9.6,.45),(41.8,30.6,.45),(52,28.0,.35),(52,13.6,.35))]
g=union([g]+uw+[hous,wr]);g=cut(g,uh_+[Y(c-2.6,c+2.6,ux,uz,U['tube_r']-.31,44) for c in(uy,uy2)])
bb=bush(U['front'],U['sleeve'],U['tube_len'],U['tube_r'],U['bolt']/2+.02,-1)+bush(U['rear'],U['sleeve'],U['tube_len'],U['tube_r'],U['bolt']/2+.02,1)
g=union([g,crimp,boot,rg]+[cut(q,[pinU]) for q in st]+bb);g=clear(g);make('front_upper_arm',max(g.decompose(),key=lambda s:s.volume()).simplify(.002),'armblk',col,MATS,34)
make('front_upper_ball_joint_nut',nutU.simplify(.003),'zinc',col,MATS)
# ---- long bolt from the front
ya=uy-U['sleeve']/2;yb=uy2+U['sleeve']/2;r=U['bolt']/2;yv=(0,1,0);R=2.1/2/math.cos(math.pi/6);o=lambda y:(ux,y,uz);wd=lambda y:rev([(r-.05,0),(2.15,0),(2.22,.06),(2.22,.26),(2.15,.32),(r-.05,.32)],o(y),yv,32)
y9=yb+.32
hd=union([rod(o(ya-.32),o(ya-1.2),R,6)^rod(o(ya-.32+.4),o(ya-1.2),R*1.4,28,R*.9)])
spr=cut(rod(o(y9-.01),o(y9+.35),1.22,32),[place(M.cube((1.5,.12,1.2),True),(ux+1.05,y9+.17,uz),(0,.92,.4),(1,0,0))])
nt=(rod(o(y9+.34),o(y9+1.55),R,6)^rod(o(y9+.2-.5),o(y9+1.55),R*1.5,28,R*.88))
g=union([paint(union([wd(ya-.32),hd,rod(o(ya-.7),o(yb-1.5),r,16),wd(yb)]),'zinc'),paint(spr,'steel'),paint(nt,'zinc'),thread(o(yb-1.6),o(max(U['bolt_y'][1],y9+1.85)),r-.005,.27,n=14)])
make('front_upper_arm_bolt',g.simplify(.003),'zinc',col,MATS)
# ================================================================= joints
def jn(a,b,t,at,dr,size,src,by):return dict(a=a,b=b,type=t,at=[round(float(v),3) for v in at],dir=[round(float(v),4) for v in u3(dr)],size=size,src=src,by=by)
la,ua,lj=['front_lower_arm','front_upper_arm','front_lower_ball_joint'];D={}
for k,H_,n in((la,L,'front_lower_arm_bolts'),(ua,U,'front_upper_arm_bolt')):
    for e in('front','rear'):D[f'{k}.{e}']=jn('subframe',k,'bore',H_[e],(0,1,0),H_['bolt'],'manual 580398473' if k==ua else 'manual 581320886',[n])
D['front_lower_arm_bolts.subframe']=jn('subframe','front_lower_arm_bolts','clamp',(fx,fy-L['sleeve']/2-.4,fz),(0,-1,0),L['bolt'],'estimate','itself')
D['front_upper_arm_bolt.subframe']=jn('subframe','front_upper_arm_bolt','clamp',(ux,uy+U['sleeve']/2,uz),(0,1,0),U['bolt'],'manual 580398473','itself')
D['front_lower_ball_joint.arm']=jn(la,lj,'clamp',(bx,JY-fw,bz),(0,1,0),1.2,'photo',['front_lower_ball_joint_bolts'])
D['front_lower_ball_joint_bolts.arm']=jn(la,'front_lower_ball_joint_bolts','thread',(*wn,FL-.1),(0,0,1),1.0,'photo','itself')
D['front_lower_ball_joint_nut.stud']=jn(lj,'front_lower_ball_joint_nut','thread',LN,Ld,1.2,'manual 288448921','itself')
D['front_upper_ball_joint_nut.stud']=jn(ua,'front_upper_ball_joint_nut','thread',UN,Ud,1.2,'manual 580398473','itself')
os.makedirs(os.path.join(ROOT,'../joints'),exist_ok=True);json.dump(D,open(os.path.join(ROOT,'../joints/farm.json'),'w'),indent=1)
assert len(g.decompose())==1
if '--count' in sys.argv:
    for n,q in dict(body=body,inner=inner,wl=union(wl),fb=fb,ubody=ubody,uinner=union(uinner),uw=union(uw),hous=hous,boot=boot,st=union(st),bb=union(bb)).items():print(n,q.num_tri())
save('farm')
