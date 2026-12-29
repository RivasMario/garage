import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit import *
import nose                                                                                                   # nose.py + nose.json beside this file: the seam round the lamp
start('headlamps')
# colours of the insert: smoked chrome bezel, black projector bore, its ball lens, facets (hard edges), amber of the turn signal
base.mat('lamp_clear',(70,74,78),.05,0,alpha=.07,coat=1);MATS['lamp_clear'].use_backface_culling=True
base.mat('lamp_smoke',(50,50,53),.2,.9,coat=.3);base.mat('lamp_bore',(13,13,15),.22,.3,coat=.6);base.mat('lens_dark',(9,10,13),.06,0,coat=1);base.mat('lamp_facet',(222,225,228),.16,1);base.mat('lamp_amber',(226,96,8),.22,.1,coat=1)
base.mat('headlamp_lens',(150,155,160),.08,0,alpha=.12,coat=1);base.mat('reflector',(205,207,210),.12,1)
MATS['headlamp_lens'].use_backface_culling=True                                                                        # one looks through one layer of glass, not through its inner side too
# Both lamps are made as the driver's one (x+); the passenger's one is mirrored at the end.
# Lens axes: e = outboard along the lens, u = up along it, w = out of its surface. Lamp axes behind it: a = outboard, b = forward, z = up
TH=.55;E=np.array([math.cos(TH),math.sin(TH),0]);F=np.array([math.sin(TH),-math.cos(TH),0]);UP=np.array([0,0,1.])
P=lambda a,b,z:E*a+F*b+UP*z
N=48
_l=nose.car(nose.curve('lamp'));_l=np.r_[_l,_l[:1]];_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_l,axis=0),axis=1))]
_q=np.linspace(0,_s[-1],401)[:-1];_d=np.array([np.interp(_q,_s,_l[:,i]) for i in range(3)]).T
for _ in range(12):_d=(np.roll(_d,1,0)+2*_d+np.roll(_d,-1,0))/4
_t=np.roll(_d,-2,0)-np.roll(_d,2,0);_t/=np.linalg.norm(_t,axis=1)[:,None];_k=np.linalg.norm(np.roll(_t,-4,0)-np.roll(_t,4,0),axis=1)/(8*_q[1])
for _ in range(30):_k=(np.roll(_k,1)+2*_k+np.roll(_k,-1))/4
_w=np.r_[0,np.cumsum(1+9*_k)];_d=np.r_[_d,_d[:1]];LOOP=np.array([np.interp(np.arange(N)/N*_w[-1],_w,_d[:,i]) for i in range(3)]).T        # points closer together round the tight ends
C0=LOOP.mean(0);_v=np.linalg.svd(LOOP-C0)[2];LE=_v[0]*np.sign(_v[0][0]);LN=_v[2]*-np.sign(_v[2][1]);LU=np.cross(LN,LE)
if LU[2]<0:LU=-LU
OUT=np.c_[(LOOP-C0)@LE,(LOOP-C0)@LU];HT=(LOOP-C0)@LN
if (OUT[:,0]*np.roll(OUT[:,1],-1)-np.roll(OUT[:,0],-1)*OUT[:,1]).sum()<0:OUT=OUT[::-1];HT=HT[::-1]
_A=lambda e,u:np.stack([np.ones_like(e),e,u,e*e,e*u,u*u,e**3,e*e*u,e*u*u,u**3,e**4],-1)
_c=np.linalg.lstsq(_A(OUT[:,0],OUT[:,1]),HT,rcond=None)[0]
CEN=np.array([-.3,-.5]);_g=np.arctan2(*(OUT-CEN).T[::-1]);_o=np.argsort(_g);_r=np.hypot(*(OUT-CEN).T)
BULGE=2.0
def S(e,u):
    """height of the lens over its middle plane: through the seam all round, bulging with the body between"""
    e=np.asarray(e,float);u=np.asarray(u,float);k=np.hypot(e-CEN[0],u-CEN[1])/np.interp(np.arctan2(u-CEN[1],e-CEN[0]),_g[_o],_r[_o],period=2*math.pi);return _A(e,u)@_c+BULGE*(1-np.minimum(k,1.15)**2)
t_=np.roll(OUT,-1,0)-np.roll(OUT,1,0);t_/=np.linalg.norm(t_,axis=1)[:,None];INN=np.c_[-t_[:,1],t_[:,0]]
def lay(q,w):q=np.atleast_2d(np.array(q,float));h=S(q[:,0],q[:,1])+w;return C0+LE*q[:,:1]+LU*q[:,1:]+LN*h[:,None]
ring=lambda i,w,k=1:lay(CEN+(OUT+INN*i-CEN)*k,w)
def ylens(x,z,w=0):
    """y at which the line straight ahead through x, z lies w over the lens"""
    lo,hi=-75.,0.
    for _ in range(40):
        m_=(lo+hi)/2;d=np.array([x,m_,z])-C0;lo,hi=(m_,hi) if d@LN-S(d@LE,d@LU)>w else (lo,m_)
    return hi
def sweep(prof,mat,every=1):
    """closed profile (inset, height over the lens) carried round the whole outline"""
    R=np.array([ring(i,w)[::every] for i,w in prof]);K=len(prof);N=R.shape[1];v=R.reshape(-1,3);f=[]
    for i in range(K):
        for j in range(N):
            a,b=i*N+j,i*N+(j+1)%N;c,d=(i+1)%K*N+j,(i+1)%K*N+(j+1)%N;f+=[(a,b,d),(a,d,c)]
    f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(csg.m.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return paint(g,mat)
def box(a,b,z,mat=None,bev=.12):
    """box in lamp axes, each a (from, to)"""
    i=[(a[0]+bev,a[1]-bev,z[0]+bev,z[1]-bev,b[0],b[1]),(a[0],a[1],z[0]+bev,z[1]-bev,b[0]+bev,b[1]-bev),(a[0]+bev,a[1]-bev,z[0],z[1],b[0]+bev,b[1]-bev)]
    g=M.hull_points(np.array([P(x,y,w) for x0,x1,z0,z1,b0,b1 in i for x in(x0,x1) for y in(b0,b1) for w in(z0,z1)]));return paint(g,mat) if mat else g
def tube(c,prof,mat=None,n=36):
    """turned round the axis straight ahead: (radius, y)"""
    g=rev([(r,-y) for r,y in prof],(c[0],0,c[1]),(0,-1,0),n);return paint(g,mat) if mat else g
xz=lambda e,u,w=-3:lay((e,u),w)[0][[0,2]]
MIDL=xz(-1.7,-.1);OUTL=xz(10.2,-.7);TURN=xz(-12.4,.9)                                                         # middles (x, z) of projector, outer lamp and turn signal; they look straight ahead
C_LOW=(63.1,-18.0);C_HIGH=(53.1,-17.6)                                                                        # and of the covers behind them
INNER=at('body.headlamps.4');OUTER=at('body.headlamps.6')                                                     # faces of the two mounting tabs
def front(c,r,w):return max(ylens(c[0]+r*math.cos(t),c[1]+r*math.sin(t),w) for t in np.arange(0,2*math.pi,.3))
YM=front(MIDL,3.7,-.75);YO=front(OUTL,3.85,-.75);YT=front(TURN,2.75,-.75);print('fronts',MIDL,YM,OUTL,YO,TURN,YT)
def cover(c,y,r,mat='plastic'):
    """twist-on cap with collar, grip lugs and a rubber boot"""
    g=[tube(c,[(0,y-1.2),(r+.12,y-1.2),(r+.12,y-.35),(r+.3,y-.25),(r+.3,y+.3),(r-.1,y+.45),(r-.2,y+1.35),(r-.55,y+1.7),(0,y+1.72)],mat,24)]
    for k in range(6):
        t=k*math.pi/3+.3;d=np.array([math.cos(t),0,math.sin(t)]);q=np.array([c[0],0,c[1]])+d*(r-.2);g.append(M.hull_points(np.array([q+d*u+np.cross(d,(0,1,0))*s+[0,h,0] for u,h,s_ in((-.4,y+1.5,.34),(-.1,y+1.5,.34),(.4,y+.55,.4),(.4,y+.35,.46),(-.4,y+.35,.46)) for s in(-s_,s_)])))
    g.append(tube(c,[(0,y+1),(r-1.5,y+1),(r-1.6,y+2.05),(r-2.1,y+1.9),(r-2.3,y+2.2),(0,y+2.2)],'rubbersh',20));return g
# ---- shell behind the seam: runs straight back, so its top is the black shelf one sees behind the lens
RIM=ring(1.55,-1.5);BACK=56.2
def sec(t,grow=0):
    """section of the shell, t 0 = at the seam, 1 = back"""
    th=t*1.35;f,s=math.sin(th)/math.sin(1.35),(1-math.cos(th))/(1-math.cos(1.35));a,b,z=RIM@E,RIM@F,RIM[:,2]
    a1=30.5+(a-26)*.70;z1=-17.6+(z+16.6)*np.where(z>-16.6,.84,.70);a=a+(a1-a)*s;z=z+(z1-z)*s;b=b+(np.minimum(b-1.5,BACK)-b)*f
    q=np.c_[a,z];m_=q.mean(0);d=q-m_;q=q+d/np.linalg.norm(d,axis=1)[:,None]*grow;return E*q[:,:1]+F*(b-grow*.8*f)[:,None]+UP*q[:,1:]
DIMP=[(lay(q_,-1.35)[0],np.array([.12,-.9,.42])) for q_ in((-1.6,5.35),(.7,5.5),(3.0,5.6))]
def housing(sock):
    TT=(0,.16,.4,.64,.86,1)
    shell=loft([q for q in [ring(.8,-1.45,k) for k in(.25,.5,.75)]+[ring(.8,-1.45),ring(.75,-1.05),ring(.7,-.75),ring(.42,-.75),ring(.5,-1.0),ring(.78,-1.4),ring(.88,-1.5),RIM]+[sec(t) for t in TT[1:]]+[sec(1)*.5+sec(1).mean(0)*.5]])
    big=loft([sec(t,.5)[::2] for t in TT])
    base_=[shell,Y(-30,-27.6,*C_LOW,4.35,32),Y(-37,-32.6,*C_HIGH,3.95,32),tube(C_LOW,[(4,-29.15),(4.6,-29.1),(4.6,-28.9),(4,-28.85)],None,32),tube(C_HIGH,[(3.6,-34.0),(4.2,-33.95),(4.2,-33.75),(3.6,-33.7)],None,32)]
    behind=loft([q[::2] for q in [ring(1.55,-1.6,k) for k in(.3,.7)]+[ring(1.55,-1.6)]+[sec(t,1.6*min(1,t*5)) for t in TT[1:]]])                                                # jackets round barrels and dimples stay inside this
    base_+=[g_^behind for g_ in [Y(YO+1,-27.6,*OUTL,4.2,32),Y(YM+3,-34,*MIDL,4.1,32)]]
    for a in(17.5,21.5,31.0,33.6):base_.append(box((a-.14,a+.14),(54,66),(-28,-10),None,.05)^big)            # stiffening ribs round the back
    for z in(-20.6,-14.6):base_.append(box((10,45),(54,66),(z-.13,z+.13),None,.05)^big)
    g=union(base_).simplify(.05)
    # chrome insert: narrow dark edge, then a bright face close behind the lens with a shelf on top and a deep mirror floor below the step
    face=paint(loft([ring(1.15,-2.2,k) for k in(.3,.8)]+[ring(1.15,-1.4),ring(1.15,-1.32),ring(1.35,-1.22),ring(2.2,-1.35)]+[ring(2.2,-1.35,k) for k in(.86,.68,.4)]),'reflector')
    g=union([g,sweep([(.75,-1.3),(.75,-1.0),(1.2,-1.0),(1.25,-1.75),(1.0,-1.6)],'metalblk'),face])
    c2=np.array([.5,-1.2]);q=OUT+INN*1.95;top=4.25-.012*np.maximum(0,q[:,0]-6)**2;top=np.minimum(top,4.25)
    d=q-c2;k=np.where((q[:,1]>top)&(d[:,1]>0),(top-c2[1])/np.maximum(d[:,1],1e-6),1);q=c2+d*k[:,None]
    for _ in range(1):q=(np.roll(q,1,0)+3*q+np.roll(q,-1,0))/5
    pr=lambda s,w,o=0:lay(c2+(q-c2)*s,w)
    room=loft([q for q in [ring(1.75,4,k) for k in(.3,.7)]+[ring(1.75,4),ring(1.75,-1.4)]+[sec(t,-.4) for t in TT[1:]]+[sec(1,-.4)*.5+sec(1,-.4).mean(0)*.5]])   # leaves a wall
    g=g-paint(room^loft([pr(.3,3),pr(.65,3),pr(1.0,3),pr(1.0,-1.3),pr(.98,-1.8),pr(.92,-2.9),pr(.83,-3.9),pr(.7,-4.6),pr(.5,-4.95),pr(.25,-5)]),'reflector')
    inside=loft([ring(1.2,-9,k) for k in(.3,.7,1)]+[ring(1.2,-.62,k) for k in(1,.7,.3)])                      # nothing of the insert comes nearer to the lens than this
    # barrels of the lamps
    deep=tube(OUTL,[(0,YO+5),(3.85,YO+5),(3.85,YO+.12),(3.75,YO),(0,YO)],'reflector',32)
    A=[deep,tube(MIDL,[(0,YM+7),(3.7,YM+7),(3.7,YM+.12),(3.6,YM),(0,YM)],'reflector',32),tube(TURN,[(0,YT+5),(2.75,YT+5),(2.75,YT+.1),(2.67,YT),(0,YT)],'reflector',32)]
    A+=[Y(front(xz(*q_),1.2,-2.6)+5,front(xz(*q_),1.2,-2.6),*xz(*q_),1.15,14) for q_ in((-7.3,1.0),(4.35,.1))]
    g=union([g]+[paint(x,'reflector')^inside^room for x in A])
    cutm=[tube(MIDL,[(0,YM-9),(2.95,YM-9),(2.95,YM+.35),(2.8,YM+.45),(2.8,YM+4.2),(0,YM+4.2)],'metalblk',32),tube(OUTL,[(0,YO-9),(3.2,YO-9),(3.2,YO+.3),(3.05,YO+.42),(2.9,YO+2.2),(0,YO+3.0)],'metalblk',32),
        tube(TURN,[(0,YT-6),(2.45,YT-6),(2.42,YT+.2),(2.1,YT+1.4),(1.5,YT+2.3),(0,YT+2.7)],'reflector',32)]
    for q_ in((-7.3,1.0),(4.35,.1)):y=front(xz(*q_),1.2,-2.6);cutm.append(tube(xz(*q_),[(0,y-5),(.85,y-5),(.85,y+.1),(.7,y+1.0),(0,y+1.0)],'metalblk',16))
    g=cut(g,[x^room for x in cutm])
    # projector: chrome shroud and thick front glass. Outer lamp: flat domed glass over a dark bowl. Turn signal: amber cap
    g=union([g,tube(MIDL,[(0,YM+4.6),(2.55,YM+4.6),(2.35,YM+2.2),(2.3,YM+1.75),(2.05,YM+1.7),(2.0,YM+2.2),(0,YM+2.2)],'alu',32),
        tube(MIDL,[(0,YM+2.4),(2.06,YM+2.4),(2.06,YM+1.9)]+[(2.02*math.cos(t),YM+1.85-1.25*math.sin(t)) for t in np.linspace(.12,1.4,5)]+[(0,YM+.6)],'glass',32),
        tube(OUTL,[(0,YO+4),(1.0,YO+4),(1.0,YO+2.0),(.8,YO+1.6),(0,YO+1.45)],'glass',28),
        tube(OUTL,[(3.15,YO+.75)]+[(3.1*math.cos(t)+.0,YO+.62-.85*math.sin(t)) for t in np.linspace(.0,1.42,4)]+[(0,YO-.24),(0,YO-.04)]+[(2.95*math.cos(t),YO+.82-.85*math.sin(t)) for t in np.linspace(1.42,0,4)],'headlamp_lens',28),
        tube(TURN,[(0,YT+3),(1.75,YT+3),(1.75,YT+1.0)]+[(1.7*math.cos(t),YT+.9-.6*math.sin(t)) for t in np.linspace(.1,1.4,4)]+[(0,YT+.3)],'orange',26)])
    g=g.simplify(.03)
    # clear lens: bulging pane with a rounded edge, its skirt stands in the channel of the housing
    ks=(.35,.75);lens=paint(loft([ring(.5,0,k) for k in ks]+[ring(.5,0),ring(.3,-.02),ring(.22,-.09),ring(.2,-.2),ring(.3,-.4),ring(.5,-.56),ring(.6,-1.2),ring(.74,-1.2),ring(.72,-.5),ring(.84,-.32)]+[ring(.84,-.32,k) for k in(.7,.3)]),'lamp_clear')
    L=[g,sweep([(.79,-1.44),(.6,-1.0),(.6,-.8),(.8,-.8),(.9,-1.44)],'plastic')]
    # bulb covers and sockets
    L+=cover(C_LOW,-26.9,4.3)+cover(C_HIGH,-32.0,3.85)+sock
    # two aiming screws, socket of the turn bulb, sleeve at the bottom
    L+=[rod(P(27.0,60,-20.6),P(27.0,54.4,-20.9),1.15,14),rod(P(27.0,54.5,-20.9),P(27.0,54.25,-20.9),1.26,14)]
    for a,z in((37.9,-14.0),(21.4,-15.2)):
        c=lambda b:P(a,b,z);L+=[rod(c(60),c(55.6),1.05,14),rod(c(55.7),c(54.5),.42,14)]
        gear=[(r*math.cos(t),r*math.sin(t)) for k in range(7) for r,t in((.6,k*2*math.pi/7),(.8,k*2*math.pi/7+.2),(.8,k*2*math.pi/7+.45),(.6,k*2*math.pi/7+.65))]
        L.append(paint(cut(prism(gear,.75,c(55.1),-F,UP),[hull(*[rod(c(54.2)+u*s,c(54.75)+u*s*.5,.07,4) for s in(-.3,.3)]) for u in(E,UP)]),'cloud'))
    T=lambda b:P(17.4,b,-17.9)
    L+=[rod(T(61),T(56.6),1.35,14),paint(union([rod(T(56.8),T(56.0),1.2,18),rod(T(56.1),T(55.2),.95,14),box((16.8,18.0),(53.7,55.4),(-18.4,-17.4),None,.1),box((15.8,19.0),(56.0,56.5),(-18.05,-17.75),None,.05)]),'connector')]
    # inner tab: flat five-cornered plate with a raised edge round the bolt, a ribbed web leads down to the shell
    t=.42;x,y,z=INNER;pl=[(-1.9,1.5),(-1.3,-1.9),(1.6,-2.9),(4.0,-1.5),(3.9,.7),(.8,2.1)]
    plate=lambda o,z0,z1:M.extrude(cs(pl).offset(o,csg.m.JoinType.Round,2,14),z1-z0).translate((x,y,z0))
    A=[plate(0,z,z+t),plate(0,z+t-.1,z+t+.22)-plate(-.32,z,z+3)+M.cube((.1,.1,.1)).translate((x+2.0,y-.5,z+.1)),rod(INNER+UP*(t-.1),INNER+UP*(t+.08),1.05,16)]
    ends_=[(np.array([x+3.0,y-2.2,0]),np.array([x+3.75,y+.7,0])),(np.array([41.0,-48.0,0]),np.array([41.6,-43.6,0]))]
    web=lambda s,h0,h1,g0=0:M.hull_points(np.array([[*(q0+(q1-q0)*k_)[:2],zz+h] for (q0,q1),zz in zip(ends_,(z,-16.6)) for k_ in s for h in((h0,h1) if zz==z else (h0-g0,h1))]))
    A+=[web((0,1),.02,t)]+[web((k_-.03,k_+.03),-.0,t+.42,1.2) for k_ in(.06,.5,.94)]
    # outer tab: long ribbed arm that rises from the shelf to the panel
    x,y,z=OUTER;way=[(x,y,z),(x-.05,-20.8,z),(x-.1,-23.9,z-1.4),(x-.9,-28.2,-10.1),(x-1.3,-32.5,-11.6)];wd=(2.1,2.25,2.4,2.8,3.0)      # stays under the hood
    bar=lambda o0,o1,h0,h1,i=0:[hull(*[M.cube((o1*w_-o0*w_,.12,h1-h0)).translate((q[0]+o0*w_,q[1]-.06,q[2]+h0)) for q,w_ in(p_,q__)]) for p_,q__ in list(zip(zip(way,wd),zip(way[1:],wd[1:])))[i:]]
    A+=bar(-1,1,0,t)+[Z(z,z+t,x,y,2.1,24),rod(OUTER+UP*(t-.1),OUTER+UP*(t+.08),1.15,16)]
    rb=[M.hull_points(np.array([[q[0]+o*w_+s,q[1]+(-1.9 if i==0 else 0),q[2]+h] for i,(q,w_) in ((i_,j_),(i_+1,k_)) for s in(-.13,.13) for h in(t-.1,t+(.05 if i==0 else .28))])) for o in(-.93,-.33,.33,.93) for i_,(j_,k_) in enumerate(zip(list(zip(way,wd))[:-1],list(zip(way,wd))[1:]))]
    A+=rb+[M.hull_points(np.array([[q[0]+s*w_*.97+d_,q[1],q[2]+h] for q,w_,h0 in((way[2],wd[2],0),(way[3],wd[3],-1.2),(way[4],wd[4],-1.3)) for d_ in(-.12,.12) for h in(h0,.1)])) for s in(-1,1)]
    A.append(hull(M.cube((7.4,.5,.3)).translate((x-4.7,-29.0,-10.45)),M.cube((8.4,1.4,3.4)).translate((x-5.3,-33.2,-14.4))))      # step where the arm leaves the shelf
    A=cut(union(A).simplify(.015),[loft([ring(1.2,-1.3,k) for k in(.3,.7,1)]+[ring(1.2,9,k) for k in(1,.7,.3)])])
    v0=np.array([xz(-7.3,1.0)[0]-.6,front(xz(-7.3,1.0),1.2,-2.6)+.8,xz(-7.3,1.0)[1]]);yb=-(BACK-.5227*v0[0])/.8525;vent=[v0*[1,0,1]+[0,yb+h,0] for h in(-.6,.9,1.0)];L+=[rod(vent[0],vent[1],.35,14),rod(vent[1]-[0,.35,0],vent[1],.42,14,.35)]     # breather
    A=cut(union([g,cut(union(L[1:]+[A]).simplify(.045),[room])]),[rod(v0,vent[2],.15,8)]).simplify(.02);g=cut(A,[Z(q[2]-1.2,q[2]+1.2,q[0],q[1],.35,14) for q in(OUTER,INNER)])
    return union([q for q in union([g,lens]).decompose() if q.volume()>.5])
MX=np.array([-1,1,1.]);RB=float(np.array([61.89,-22.155,-21.826])@F)                                  # depth of the high beam plug's mouth
def socket(i,w,h,deep,mat='connector',flip=False):
    """connector housing whose mouth lies on the plug of the harness"""
    p=at(i)*(MX if flip else 1);a,z=p@E,p[2];b=RB
    return [box((a-w/2,a+w/2),(b,b+3.2),(z-h/2,z+h/2),mat,.12),box((a-w/2-.22,a+w/2+.22),(b+1.0,b+1.3),(z-h/2-.22,z+h/2+.22),mat,.08),box((a-.35,a+.35),(b+.1,b+1.1),(z+h/2-.1,z+h/2+.2),mat,.06),
        hull(box((a-w/2+.2,a+w/2-.2),(b+3.0,b+3.2),(z-h/2+.2,z+h/2-.2),None,.05),box((a-w/2+.1,a+w/2-.1),(b+deep-.2,b+deep),(z-h/2+1.0,z+h/2+1.2),None,.05))]
# ---------------------------------------------------------------- factory insert: read from photos of the car, cm in the driver's lamp
SM,BO,CH,FA,AM='lamp_smoke','lamp_bore','reflector','lamp_facet','lamp_amber'
LOW,RL,YL=(63.55,-16.0),4.6,-28.9                                                                             # projector bore: middle (x, z), radius, floor (y)
HI,RX,RZ,YH=(54.25,-16.65),4.72,4.4,-39.6                                                                      # high beam: middle, half width and height, y where the bowl starts
BULB=(44.7,-16.7)                                                                                             # amber turn signal bulb
PAN=-2.0                                                                                                      # bezel lies this far under the outside of the lens
def space(grow,i,front=1.2):
    """room behind the lens: the housing's own room, `grow` from its outside, i = inset where it starts"""
    TT=(.16,.4,.64,.86,1);return union([loft([ring(i,4,k) for k in(.3,.7)]+[ring(i,4),ring(i,-1.4)]+[sec(t,grow) for t in TT]+[sec(1,grow)*.5+sec(1,grow).mean(0)*.5]),loft([ring(front,-1.32,k) for k in(.3,.7,1)]+[ring(front,3,k) for k in(1,.7,.3)])])
def slab(G,v,mat):
    """solid between a grid of points and the same grid moved by v"""
    G=np.array(G,float);n,m_=G.shape[:2];p=np.vstack([G.reshape(-1,3),(G+np.array(v,float)).reshape(-1,3)]);K=n*m_;i=lambda a,b:a*m_+b;f=[]
    for a in range(n-1):
        for b in range(m_-1):q=(i(a,b),i(a,b+1),i(a+1,b+1),i(a+1,b));f+=[(q[0],q[1],q[2]),(q[0],q[2],q[3]),(q[2]+K,q[1]+K,q[0]+K),(q[3]+K,q[2]+K,q[0]+K)]
    e=[i(0,b) for b in range(m_)]+[i(a,m_-1) for a in range(1,n)]+[i(n-1,b) for b in range(m_-2,-1,-1)]+[i(a,0) for a in range(n-2,0,-1)]
    for a,b in zip(e,e[1:]+e[:1]):f+=[(b,a,a+K),(b,a+K,b+K)]
    f=np.array(f)
    if (np.cross(p[f[:,1]],p[f[:,2]])*p[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(csg.m.Mesh64(p,f.astype('uint64')));assert not g.is_empty(),g.status();return paint(g,mat)
def oval(c,rx,rz,y,n=60,a0=0):
    a=np.arange(n)*2*math.pi/n+a0;return np.c_[c[0]+rx*np.cos(a),np.full(n,1.)*y,c[1]+rz*np.sin(a)]
PRO=[(1.2,-1.32),(1.6,-1.40),(1.72,-1.47),(1.76,-1.62),(2.15,-1.80),(2.25,-1.84),(2.3,PAN)]                      # (inset, height) of the bezel from the edge inwards
def on(x,z,up=0):
    """point of the bezel straight ahead at x, z"""
    w=PAN
    for _ in range(4):
        p=np.array([x,ylens(x,z,w),z]);q=np.array([(p-C0)@LE,(p-C0)@LU]);a=OUT;b=np.roll(OUT,-1,0);t=np.clip(((q-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1);w=np.interp(np.linalg.norm(a+(b-a)*t[:,None]-q,axis=1).min(),*np.array(PRO).T)
    return np.array([x,ylens(x,z,w+up),z])
def low():
    """projector: deep black bore with a big ball lens. -> (cutters, parts)"""
    C=[tube(LOW,[(0,-62),(RL,-62),(RL,YL-.9),(RL-.25,YL-.3),(RL-.7,YL),(0,YL)],BO,72)]
    ball=[(3.3*math.cos(t),-31.75-2.95*math.sin(t)) for t in np.linspace(.0,1.45,9)]
    A=[tube(LOW,[(0,YL+.6),(3.95,YL+.6),(3.95,YL-.5),(3.8,YL-.75),(3.62,YL-.8),(3.62,-31.3),(3.55,-31.45),(3.4,-31.5),(0,-31.5)],SM,44),
       tube(LOW,[(0,-31.2),(3.3,-31.2)]+ball+[(0,-34.7)],'lens_dark',44)]
    return C,A
def high():
    """high beam: ribbed bore, chrome arch over and under, facetted bowl with the bulb behind its cap"""
    gro=[(0,-62),(1,-62)]
    for y in np.arange(-47.4,YH-.3,.65):gro+=[(1,y),(1.011,y+.12),(1.011,y+.53)]
    gro+=[(1,YH-.1),(1,YH+.02)];R=[oval(HI,RX*.4,RZ*.4,-62)]+[oval(HI,RX*k,RZ*k,y) for k,y in gro[1:]]+[oval(HI,RX*.4,RZ*.4,YH+.02)];C=[paint(loft(R),SM)]
    I=(HI[0]-.2,HI[1]+.25);IX,IZ=4.15,3.3;K=5;N_=60;R=[oval(HI,RX*.4,RZ*.4,YH-.03),oval(HI,RX,RZ,YH-.03)]
    for k in range(1,K+1):
        t=k/K;q=oval(HI,RX,RZ,YH,N_)*(1-t)+oval(I,IX,IZ,YH+1.5,N_)*t;a=np.arange(N_)*2*math.pi/N_
        if k<K:q[:,1]+=np.where(np.sin(a)<-.1,.085*(1-2*((np.arange(N_)+k)%2)),0)-.18*math.sin(math.pi*t)
        R.append(q)
    b=loft(R+[oval(I,IX*.4,IZ*.4,YH+1.5)]);up=M.cube((40,40,40)).translate((HI[0]-20,-60,HI[1]-.45));C+=[paint(b^up,CH),paint(b-up,FA)]
    Y1=YH+1.48;C.append(paint(loft([oval(I,IX*.4,IZ*.4,Y1),oval(I,IX,IZ,Y1),oval(HI,3.75,3.35,Y1+.2),oval(HI,3.62,3.3,Y1+.3),oval(HI,1,1,Y1+.3)]),SM))
    nf=26;pr=[(3.58,.25),(3.3,.85),(2.9,1.4),(2.4,1.85),(1.75,2.2),(1.1,2.4)];C.append(paint(loft([oval(HI,1,1,Y1+.25,nf)]+[oval(HI,r,min(r,3.27),Y1+h,nf,(i%2)*math.pi/nf) for i,(r,h) in enumerate(pr)]+[oval(HI,.4,.4,Y1+2.4,nf)]),FA))
    A=[tube(HI,[(0,Y1+3),(1.15,Y1+3),(1.15,Y1+2.2),(1.0,Y1+2.1),(.62,Y1+2.1),(.62,Y1+.6),(0,Y1+.6)],CH,28),                    # neck and bulb
       tube(HI,[(0,Y1+.9),(1.32,Y1+.9),(1.40,Y1+.8),(1.40,Y1+.32),(1.32,Y1+.22),(1.2,Y1+.2),(1.14,Y1+.3)]+[(1.12*math.cos(t),Y1+.3-.32*math.sin(t)) for t in(.35,.7,1.05,1.35)]+[(0,Y1-.02)],SM,40),
       tube(HI,[(1.2,Y1+.7),(1.5,Y1+.7),(1.5,Y1+.3),(1.42,Y1+.2),(1.3,Y1+.2)],CH,40)]
    for a in(.5,2.64,4.71):                                                                                   # three thin arms hold the cap
        d=np.array([math.cos(a),0,math.sin(a)]);n=np.cross(d,(0,1,0));c=np.array([HI[0],0,HI[1]]);A.append(paint(M.hull_points(np.array([c+d*r+n*s+[0,y,0] for r,ys in((1.3,(Y1+.45,Y1+.75)),(2.75,(Y1+1.2,Y1+1.75))) for y in ys for s in(-.09,.09)])),SM))
    return C,A
def arch():
    """bright lip round the mouth of the high beam's bore, thick above and below, ending at the projector"""
    T_=np.radians(np.linspace(4,356,65));K_=[(abs(math.sin(t)),.10+(.27 if t<math.pi else .22)*abs(math.sin(t))**1.3) for t in T_];Q_=np.array([[HI[0]+(RX-.06+h)*math.cos(t),0,HI[1]+(RZ-.06+h)*math.sin(t)] for t,(k,h) in zip(T_,K_)]);y=np.array([on(q[0],q[2])[1] for q in Q_])
    for _ in range(12):y=np.minimum(y,np.r_[y[0],(y[:-2]+y[2:])/2,y[-1]])                                      # bridges the step at the edge of the bezel
    for _ in range(6):y[1:-1]=(y[:-2]+2*y[1:-1]+y[2:])/4
    Q_[:,1]=y;R=[[q+np.array([math.cos(t),0,math.sin(t)])*h*math.cos(a)-np.array([0,1,0])*(.07+.14*k+(.25 if math.sin(a)<-.1 else 0))*math.sin(a) for a in np.arange(9)*2*math.pi/9+.1] for q,t,(k,h) in zip(Q_,T_,K_)]
    return [paint(loft(R),CH)-tube(LOW,[(0,-62),(RL,-62),(RL,YL),(0,YL)],BO,72)]
def turnsig():
    """turn signal in the narrow tip: ribbed reflector, amber round the bulb, clear ribbed cover"""
    q=ring(2.15,-1.4)[:,[0,2]];o=cs(q);o=o-cs(oval(HI,RX+.75,RZ+.75,0)[:,[0,2]])-csg.m.CrossSection.square((40,40)).translate((48.7,-40));o=max(o.decompose(),key=lambda c:c.area()).offset(-.4,csg.m.JoinType.Round,2,24).offset(.4,csg.m.JoinType.Round,2,24)
    ext=lambda g:M.extrude(g,40).transform(np.array([[1,0,0,0],[0,0,1,-70.],[0,1,0,0]]))
    X_=np.linspace(37.5,48.5,45);Z_=np.linspace(-22.4,-12.4,12);dish=lambda x,z:-41.4-.075*((x-BULB[0])**2+(z+17.3)**2)
    G=[[(x,dish(x,z)+(.13 if i%2 else -.13)+(.05 if j%2 else -.05),z) for i,x in enumerate(X_)] for j,z in enumerate(Z_)]
    c=slab(G,(0,-24,0),FA)^ext(o);am=M.cube((9,60,9)).translate((X_[16]+.0,-80,Z_[4]))                            # amber zone, its edges lie on facet edges
    C=[paint(c-am,FA),paint(c^am,AM)]
    X_=np.linspace(37,49,37);Z_=np.linspace(-22.6,-12,6);G=[[(x,ylens(x,z,PAN+.12)+(.05 if i%2 else -.05),z) for i,x in enumerate(X_)] for z in Z_]
    pane=paint(slab(G,(0,.16,0),'lamp_clear')^ext(o.offset(.12,csg.m.JoinType.Round,2,24)),'lamp_clear')-paint(rod((46.6,-60,-18.8),(46.6,-30,-18.8),.05,6),'lamp_clear')       # with a pin hole: a closed hollow would be dropped
    y0=dish(*BULB);A=[tube(BULB,[(0,y0+1.2),(.95,y0+1.2),(.95,y0-.35),(.85,y0-.45),(0,y0-.45)],CH,24),tube(BULB,[(0,y0),(.5,y0),(.52,y0-.5),(.8,y0-1.15)]+[(.86*math.cos(t),y0-1.6-.86*math.sin(t)) for t in(.0,.35,.7,1.05,1.35)]+[(0,y0-2.46)],AM,26)]
    return C,A,[pane]
def insert(wall):
    lim=paint(space(-.45,1.85),SM);ci=np.array([.5,-1.2])
    pan=PRO;body=paint(loft([ring(1.0,-30,k) for k in(.3,.7,1)]+[ring(1.0,-1.6)]+[ring(i,w) for i,w in pan]+[ring(2.3,PAN,k) for k in(.85,.65,.45,.25)]),SM)
    body=union([body,tube(LOW,[(0,-26),(RL+1.7,-26),(RL+1.0,YL+.7),(RL+.45,YL-.1),(RL+.24,YL-.38),(RL+.12,YL-.43),(0,YL-.43)],SM,72)])
    lw=paint(pipe([np.minimum(on(LOW[0]+(RL+.03)*math.cos(t),LOW[1]+(RL+.03)*math.sin(t),.02),[99,YL-.43,99]) for t in np.radians(np.linspace(20,380,73))[:-1]],lambda s:.085,6,1,raw=True),CH);body=union([body,lw])
    c1,a1=low();c2,a2=high();c3,a3,top=turnsig()
    lf=paint(lim,FA);g=cut(body,[c^lim for c in c1+c2]+[c^lf for c in c3]);g=union([g]+a1+a2+a3+arch());g=g^paint(wall,SM)
    line=sweep([(1.2,-1.45),(1.2,-1.22),(1.27,-1.14),(1.38,-1.13),(1.46,-1.2),(1.46,-1.5)],CH);z0=paint(M.hull_points(np.array([[x,y,z] for x in(30,80) for y in(-80,0) for z in(-60,-20.6)])),CH)
    low_=paint(line^z0,SM);return union([g,line-z0,low_]+[p^wall for p in top])
def refit(h):
    """old insert out, new one in. The outside, the lens and its edge are not touched"""
    h=h.simplify(.024);under=loft([ring(1.2,-30,k) for k in(.3,.7,1)]+[ring(1.2,-.62,k) for k in(1,.7,.3)]);old=under^space(-.4,1.75);wall=under^space(-.2,1.62)
    f=insert(wall).simplify(.006);g=union([cut(h,[paint(old,SM)]),f]);v0=np.array([xz(-7.3,1.0)[0]-.6,0,xz(-7.3,1.0)[1]]);yb=-(BACK-.5227*v0[0])/.8525
    g=cut(g,[paint(union([rod((v0[0],-40.3,v0[2]),(v0[0],yb+1,v0[2]),.15,8),rod((48.1,-43.6,v0[2]),(v0[0],-40.2,v0[2]),.14,8)]),BO)]).simplify(.008)                                  # breather, starts in the turn signal
    return g
# ---------------------------------------------------------------- low beam socket on a short lead out of the bulb cover
def lowsocket(x0):
    """mouth straight up at (x0, -23.62, -15.9); block, collar and latch nub fit lamp_low_plug. Driver's side, x0 > 0"""
    o=np.array([x0,-23.62,-15.9]);W,H=1.0,1.45
    def sl(w,h,r,z0,z1,mat,b=.04):
        q=lambda i:csg.m.CrossSection.square((w-2*r,h-2*r),True).offset(r-i,csg.m.JoinType.Round,2,16);e=.001
        return paint(hull(M.extrude(q(b),z1-z0).translate((0,0,z0)),M.extrude(q(0),z1-z0-2*b).translate((0,0,z0+b))).translate(tuple(o)),mat)
    bx=lambda x,y,z,mat:paint(M.cube((x[1]-x[0],y[1]-y[0],z[1]-z[0])).translate((o[0]+x[0],o[1]+y[0],o[2]+z[0])),mat)
    b=union([sl(W,H,.12,-2.0,0,'plastic',.05),sl(W+.3,H+.3,.15,-1.15,-.95,'plastic'),sl(W-.1,H-.35,.2,-2.35,-1.9,'plastic',.1),paint(hull(*[M.cube((.56,d,z)).translate((o[0]-.28,o[1]+H/2-.05,o[2]+z0)) for d,z,z0 in((.21,.5,-.75),(.1,.7,-.85))]),'plastic')])
    b=cut(b,[bx((-W/2+.13,W/2-.13),(v-.22,v+.22),(-.6,1),'bore') for v in(.34,-.34)]);b=union([b]+[bx((-.05,.05),(v-.12,v+.12),(-.7,-.08),'steel') for v in(.34,-.34)])
    c=np.array([C_LOW[0],0,C_LOW[1]]);p=[(62.6,-25.1,-17.8),(61.6,-24.62,-17.75),(60.3,-24.55,-17.7),(58.2,-25.2,-17.75),(55.0,-26.1,-18.1),(51.6,-26.1,-18.75),(x0+1.35,-25.1,-19.3),(x0+.25,-23.95,-19.15),(x0,-23.62,-18.6),(x0,-23.62,-18.0)]
    w=spline(p,5)
    return [b,paint(pipe(w,.36,12,1,raw=True),'loom'),paint(pipe([w[1],w[3],w[5],w[7],w[9]],lambda s:.78-.32*s,14,1,raw=True),'rubbersh'),paint(rod(w[-9],w[-1],.44,16),'tapeblk')]
H=[housing(socket('headlamps.front_harness_left_fittings',2.7,2.6,9)),housing(socket('headlamps.front_harness_right_fittings',3.0,2.6,9,flip=True))]
print('housing',[g.num_tri() for g in H]);R=[refit(h) for h in H];R=[union([g]+lowsocket(x)) for g,x in zip(R,(48.0,48.5))]
R=[union([q for q in g.decompose() if q.volume()>.02]) for g in R];print('pieces',[[round(q.volume(),3) for q in g.decompose()] for g in R])
for q in R[:1]:
    m6=q.to_mesh64();print('triangles by colour',{COL.get(i):0 for i in m6.run_original_id} and __import__('collections').Counter(sum(([COL.get(i,'plastic')]*int((m6.run_index[k+1]-m6.run_index[k])//3) for k,i in enumerate(m6.run_original_id)),[])))
ob=add('headlamps',[R[0],R[1].mirror((1,0,0))],'plastic',tol=.001)
# the lamp's upper part was lowered by up to .6 in the app, so that the closed hood clears it: same shift here
sm_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));me=ob.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=.6*sm_(35,38,abs(v[:,0]))*sm_(31,34,-v[:,1])*sm_(-17.5,-14.3,v[:,2]);me.vertices.foreach_set('co',v.ravel());me.update()
import bmesh;bm=bmesh.new();bm.from_mesh(me);ids={i for i,m_ in enumerate(me.materials) if m_.name in(FA,AM)}                          # facets keep hard edges, also at small angles
for e in bm.edges:
    if len(e.link_faces)==2 and all(f.material_index in ids for f in e.link_faces) and e.calc_face_angle(0)>.09 and min(v.co.y for v in e.verts)>-70 and not all(abs(abs(v.co.x)-BULB[0])<.9 and abs(v.co.z-BULB[1])<.9 for v in e.verts):e.smooth=False
bm.to_mesh(me);bm.free()
B=[]
for s in(1,-1):
    for p,m_ in((INNER,'metalblk'),(OUTER,'zinc')):p=p*[s,1,1];h=p+UP*.5;q=lambda x:h+UP*x;B+=[union([paint(union([rod(q(0),q(.12),.88,14),rod(q(.12),q(.2),.88,14,.7),rod(q(.15),q(.62),.577,6),rod(q(.62),q(.7),.577,6,.48)])-rod(q(.62),q(.8),.27,10,.36),m_),paint(union([rod(q(.05),p-UP*1.35,.3,8),rod(p-UP*1.3,p-UP*1.55,.3,8,.2)]),'steel')])]
add('headlamp_bolts',B,'zinc')
finish()
