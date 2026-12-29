"""aftermarket_headlamps: the housing, lens, tabs and sockets of `headlamps` (taken unchanged from build.py beside this file) with the insert of the
aftermarket lamps: projector and reflector lamp with light rings, small turn lamp, black brow with three LEDs, faceted outer corner, ribbed tip.
Run:  LAMPS=FOLDER python3 build_aftermarket.py   (see README.md)
Places were read from the photo with a camera fitted to the seam; all numbers below are cm in the driver's lamp (x+), the other one is mirrored."""
import os;HERE=os.path.dirname(os.path.abspath(__file__));os.makedirs(os.environ['LAMPS']+'/groups/aftermarket_headlamps',exist_ok=True)
_s=open(HERE+'/build.py').read().split("left=housing(")[0];assert "start('headlamps')" in _s
_s=_s.replace('for o,d_ in DIMP:','for o,d_ in ():').replace("for k in(.86,.68,.4)]),'reflector')","for k in(.86,.68,.4)]),'metalblk')")                                                               # the old lamp's dimples also stood in the edge
exec(compile(_s.replace("start('headlamps')","start('aftermarket_headlamps');__import__('kit')._delta('headlamps')"),'build.py','exec'))
from scipy.spatial import cKDTree
base.mat('halo',(214,219,224),.32,0,coat=.6);_b=MATS['halo'].node_tree.nodes['Principled BSDF'];_b.inputs['Emission Color'].default_value=(.80,.88,1,1);_b.inputs['Emission Strength'].default_value=.22
base.mat('lens_dark',(9,10,13),.06,0,coat=1)                                                                  # projector lens, seen from outside nearly black and glossy
base.mat('led',(236,236,226),.3,0,coat=.6)                                                                    # LEDs in the brow, off: white
CH,BK='reflector','metalblk'
FACET=[]                                                                                                      # edges that must stay sharp although they are flat
arc=lambda cr,ch,r,a0,a1,n:[(cr+r*math.cos(math.radians(a)),ch+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def ahead(toe=0,up=0):t,p=math.radians(toe),math.radians(up);return np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)])
def turn(o,d,prof,mat,n=64):return paint(rev(prof,o,d,n),mat)                                                 # (radius, height along d)
def frame(d):s=np.cross(d,UP);s/=np.linalg.norm(s);s=s*np.sign(s[0]);return s,np.cross(s,d) if np.cross(s,d)[2]>0 else np.cross(d,s)         # outboard, up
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
def sharp(*lines):
    for l in lines:
        l=np.array(l,float)
        for a,b in zip(l[:-1],l[1:]):k=max(2,int(np.linalg.norm(b-a)/.05));FACET.extend(a+(b-a)*t for t in np.linspace(0,1,k))
def seat(p,d,r,w):
    """slides p along d until the round front of radius r keeps w to the lens"""
    s,u=frame(d);lo,hi=-14.,6.
    ok=lambda h:all((lambda q:q@LN-S(q@LE,q@LU))(p+d*h+(s*math.cos(t)+u*math.sin(t))*r-C0)<w for t in np.arange(0,6.28,.2))
    for _ in range(40):m_=(lo+hi)/2;lo,hi=(m_,hi) if ok(m_) else (lo,m_)
    return p+d*lo
# ---- places: a point on the axis (its depth is found by seat), axis, outer radius
D1=ahead(4);D2=ahead(6);D3=ahead(12)
L1=seat(np.array([63.27,-33.2,-16.75]),D1,3.95,-.72);L2=seat(np.array([54.76,-40.5,-16.75]),D2,3.95,-.72);L3=seat(np.array([45.4,-45.2,-17.5]),D3,3.12,-.72)
ZB=-13.15;ZF=-20.85;WB=-7.0                                                                                  # lower edge of the brow, floor under the lamps, back of the black body
print('lamps',L1.round(2),L2.round(2),L3.round(2))
def barrel(o,d,r,rf,l):
    """chrome tube with rounded mouth and a flange that runs out into the body"""
    return turn(o,d,[(0,-l-2),(rf,-l-2),(rf,-l-.1),(rf-.12,-l)]+[(r+.28-.28*math.sin(a),-l+.31-.28*math.cos(a)) for a in np.linspace(.2,1.5,3)]+[(r,-.3),(0,-.3)],CH,38)
FOOT=(-126,-68)                                                                                               # light ring: smooth foot between these angles (0 outboard, 90 up)
def halo(o,d,ri=3.1,ro=3.70,teeth=54):
    s,u=frame(d);c=(ri+ro)/2;a0,a1=FOOT[1],FOOT[0]+360;n=int(teeth*(a1-a0)/360);R=[]
    for k in range(2*n+1):
        t=math.radians(a0+1+(a1-a0-2)*(k+(.6 if k%2 else 0))/(2*n));h=0 if k%2 else -.12         # saw teeth: long flank and short steep one
        R.append([o+(s*math.cos(t)+u*math.sin(t))*r+d*z for r,z in((ri,-.45),(ri,-.15),(ri+.15,h),(ro-.17,h*.8),(ro,-.16+h*.3),(ro,-.45))])
    g=[paint(loft(R),'halo')];R=[]
    for t in np.radians(np.linspace(FOOT[0]+.6,FOOT[1]-.6,8)):R.append([o+(s*math.cos(t)+u*math.sin(t))*r+d*z for r,z in((ri-.05,-.5),(ri-.05,-.07),(ri+.02,.0),(ro-.06,.0),(ro+.02,-.07),(ro+.02,-.5))])
    f=paint(loft(R),'halo')
    for a in(FOOT[0]+13,FOOT[1]-13):
        t=math.radians(a);q=o+(s*math.cos(t)+u*math.sin(t))*c;f=union([f-paint(rod(q-d*.1,q+d*.2,.13,8),'halo'),paint(rod(q-d*.3,q-d*.04,.085,6),'alu')])
    return g+[f]
def bezel(o,d,r0,r1,h,mat='glass'):return turn(o,d,[(r0,-.6)]+arc((r0+r1)/2,h-.12,(r1-r0)/2,150,30,3)+[(r1,-.6)],mat,36)
def insert():
    I=[];late=[]
    # ---- barrels, light rings
    for o,d in((L1,D1),(L2,D2)):
        b=barrel(o,d,3.9,4.55,2.5);I.append(cut(b,[turn(o,d,[(0,-2.3),(2.72,-2.3),(2.72,-1.2),(3.06,-.5),(3.06,1),(0,1)],BK,36)]));I+=halo(o,d)+[bezel(o,d,3.75,3.95,.0)]
    # 1: projector, domed dark lens in a black bowl
    I+=[turn(L1,D1,[(0,-2.6),(2.76,-2.6),(2.76,-1.34),(2.56,-1.34),(0,-1.34)],BK,32),turn(L1,D1,[(0,-2.5),(2.6,-2.5),(2.6,-1.42)]+[(2.6*math.cos(t),-1.42+1.12*math.sin(t)) for t in np.linspace(.12,1.3,4)]+[(0,-.3)],'lens_dark',36)]
    # 2: chrome bowl, bulb behind a round cap on a double arm
    s,u=frame(D2);bowl=[(2.66*math.sqrt(t),-3.3+2.2*t) for t in np.linspace(.12,1,5)]
    b=turn(L2,D2,[(0,-5),(2.76,-5),(2.76,-1.1)]+bowl[::-1][1:]+[(0,-3.0)],CH,36)
    I.append(cut(b,[turn(L2,D2,[(0,-4.2),(.95,-4.2),(1.02,-2.9),(1.02,0),(0,0)],BK,24)]))
    I+=[turn(L2,D2,[(0,-4.4),(.46,-4.4),(.46,-1.5),(0,-1.5)],'glass',14),turn(L2,D2,[(0,-2.0),(.86,-2.0),(.93,-1.9),(.93,-1.35)]+[(.93*math.cos(t),-1.35+.5*math.sin(t)) for t in np.linspace(.3,1.35,4)]+[(0,-.85)],CH,26)]
    I.append(paint(turn(L2,D2,[(1.32,-2.95),(1.62,-2.95),(1.62,-1.98),(1.47,-1.92),(1.32,-1.98)],CH,24),CH))           # collar round the bulb
    for a,off in((-122,.2),(-122,-.2),(28,0),(122,0)):
        t=math.radians(a);e=s*math.cos(t)+u*math.sin(t);f=np.cross(e,D2)*off;w=np.cross(e,D2);far=2.45 if a==-122 else 1.5
        I.append(paint(M.hull_points(np.array([L2+e*r+f+w*k+D2*h for r,h0,h1 in((.7,-1.95,-1.55),(far,-2.4 if far>2 else -2.3,-1.4 if far>2 else -1.95)) for h in(h0,h1) for k in(-.075,.075)])),CH))
    # 3: turn lamp, faceted chrome bowl, amber bulb, clear front glass in a thin ring
    s,u=frame(D3);b=barrel(L3,D3,3.0,3.6,2.4);NF=12;pr=[(2.82,.3),(2.80,-.3),(2.58,-1.0),(2.05,-1.62),(1.3,-2.1),(.62,-2.35)]
    pt=lambda k,i:L3+(s*math.cos((k+(i%2)*.5)*2*math.pi/NF)+u*math.sin((k+(i%2)*.5)*2*math.pi/NF))*pr[i][0]/math.cos(math.pi/NF*(.0 if i<2 else .45))+D3*pr[i][1]
    rings_=[[pt(k/3,0)*0+L3+(s*math.cos(k*2*math.pi/(NF*3))+u*math.sin(k*2*math.pi/(NF*3)))*pr[i][0]+D3*pr[i][1] for k in range(NF*3)] for i in(0,1)]
    v=[p for r in rings_ for p in r];core=M.hull_points(np.array(v));facet=M.hull_points(np.array([pt(k,i) for i in range(1,6) for k in range(NF)]))
    I.append(cut(b,[paint(union([core,facet^turn(L3,D3,[(0,-4),(2.80,-4),(2.80,0),(0,0)],CH,NF*3)]),CH)]))
    fm=facet.to_mesh64();fv=fm.vert_properties[:,:3];sharp(*[(fv[a],fv[b_]) for t in fm.tri_verts for a,b_ in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))])
    I+=[turn(L3,D3,[(0,-3.4),(.6,-3.4),(.6,-2.3),(.5,-2.2),(0,-2.2)],'alu',14),turn(L3,D3,[(0,-2.4),(.36,-2.4),(.4,-2.1),(.58,-1.75)]+[(.62*math.cos(t),-1.35+.68*math.sin(t)) for t in np.linspace(-.35,1.3,5)]+[(0,-.67)],'orange',18)]
    I+=[bezel(L3,D3,2.76,3.12,.04),turn(L3,D3,[(2.80,-.2),(2.80,-.02)]+[(2.78*math.cos(t),-.02+.30*math.sin(t)) for t in np.linspace(.2,1.3,3)]+[(0,.28),(0,.18)]+[(2.7*math.cos(t),-.12+.30*math.sin(t)) for t in (.8,)]+[(2.7,-.2)],'headlamp_lens',36)-paint(rod(L3-u*2.4-D3*.3,L3-u*2.4+D3*.6,.035,5),'headlamp_lens')]
    # ---- small chrome cups between the lamps
    for e,z,w in CUPS:
        o=lay(e,w)[0];d=ahead(6);I.append(cut(turn(o,d,[(0,-5),(1.12,-5),(1.12,-.07),(1.02,0),(0,0)],CH,24),[turn(o,d,[(0,-1.3),(.66,-1.2),(.86,-.05),(.88,.3),(0,.3)],BK,24)]))
    # ---- black brow over the lamps with slanting chrome lines and three LEDs
    X_=np.linspace(41,72,20);Zr=[(ZB,.3),(ZB+.03,.13),(ZB+.1,.04),(ZB+.22,0)]+[(z,0) for z in np.linspace(ZB+1,-9.0,4)]
    brow=slab([[(x,ylens(x,z,-1.35)+b,z) for x in X_] for z,b in Zr],(0,7,0),BK)
    for q in LINES:I.append(paint(pipe([lay(q[0]+(q[1]-q[0])*t,-1.34)[0] for t in np.linspace(0,1,3)],.065,4,1,raw=True),CH)-paint(union([rod(lay(e,-1.3)[0]+ahead(16)*-3,lay(e,-1.3)[0]+ahead(16)*3,.86,20) for e in LEDS]),CH))
    for e in LEDS:
        d=ahead(16);o=seat(lay(e,-1.3)[0],d,.9,-.72);c=turn(o,d,[(0,-2.6),(.9,-2.6),(.9,-.06),(.84,0),(0,0)],CH,24)
        I.append(cut(c,[turn(o,d,[(0,-.95),(.3,-.95),(.6,-.6),(.79,-.05),(.79,.4),(0,.4)],CH,20)]));I.append(paint(rod(o-d*1.05,o-d*.72,.17,10,.12),'led'))
        s_,u_=frame(d);I.append(turn(o,d,[(.82,-.16),(.82,-.06)]+[(.8*math.cos(t),-.05+.42*math.sin(t)) for t in (.25,1.0)]+[(0,.37),(0,.31)]+[(.74*math.cos(t),-.1+.4*math.sin(t)) for t in (.6,)]+[(.74,-.16)],'headlamp_lens',16)-paint(rod(o+s_*.6-d*.14,o+s_*.6+d*.7,.035,5),'headlamp_lens'))                 # small notch: a closed hollow would be dropped by the kit
        brow=cut(brow,[paint(rod(o-d*1.5,o+d*3,.86,24),BK)])
    I.append(brow)
    # ---- chrome floor: from under the lamps down to the lower edge of the lens
    q=OUT+INN*1.2;low=q[q[:,1]>-99];lz=lay(q,-1.3);bot=[j for j in range(N) if lz[j,2]<-18.5];bot=sorted(bot,key=lambda j:q[j,0]);Eb=q[bot,0];Ub=q[bot,1]
    G=[]
    for w in(-1.1,-1.6,-2.2,-2.8,-3.4,-3.9,-6.5):
        r=[]
        for e in np.linspace(Eb[0],Eb[-1],16):
            p=lay((e,np.interp(e,Eb,Ub)),w)[0];t=min(1,max(0,(-1.3-w)/2.6));t=t*t*(3-2*t);p0=lay((e,np.interp(e,Eb,Ub)),-1.3)[0][2]-.05;p[2]=p0+(max(p0,ZF)-p0)*t;r.append(p)
        G.append(r)
    I.append(slab(G,(0,0,-5),CH))
    I.append(sweep([(1.12,-1.45),(1.14,-1.25),(1.78,-1.29),(1.8,-1.5)],CH)-paint(M.cube((200,200,50)).translate((-100,-150,ZB-.02)),CH))                 # chrome ledge round everything below the brow
    # ---- outer corner: chrome facets fanning out from the first barrel to the edge of the lens
    rim=ring(1.7,-1.42);o_=[j for j in range(N) if (OUT[j,0]>12)];o_=sorted(o_,key=lambda j:rim[j,2]);Zo=rim[o_,2];Re=lambda z:np.array([np.interp(z,Zo,rim[o_,k]) for k in range(3)])
    s,u=frame(D1);zs=np.linspace(-21.0,-12.6,8);zi=np.linspace(-20.2,-13.4,8);G=[]
    for k in range(7):
        for z,zz,f in((zs[k]+.005,zi[k]+.005,0),(zs[k+1]-.005,zi[k+1]-.005,.42)):
            a=Re(z);h=zz-L1[2];b=L1+s*math.sqrt(max(.1,4.5**2-h*h))-D1*2.55+UP*h;m_=a*.55+b*.45+D1*(-.55 if k%2 else -.15);G.append([a-D1*.05+(a-b)/np.linalg.norm(a-b)*.6,a-D1*(.35-f*.5),m_+D1*f,b+D1*f*.6,b-s*1.2-D1*.3])
    I.append(slab(G,-D1*6,CH));sharp(*G);sharp(*np.array(G).transpose(1,0,2)[1:4])
    # ---- inner tip: chrome trough with ribs running into the corner, a round lip at its start
    o_=sorted([j for j in range(N) if OUT[j,0]<-12],key=lambda j:rim[j,2]);Zt=rim[o_,2];Rt=lambda z:np.array([np.interp(z,Zt,rim[o_,k]) for k in range(3)])
    G=[];K=5;Q=5
    for i in range(K*Q+1):
        t=i/(K*Q);b=.20*abs(math.sin(math.pi*K*t))**.7;a=lay(TIP0+(TIP1-TIP0)*t,-4.3)[0];z=lay(TIPE0+(TIPE1-TIPE0)*t,-1.5)[0]
        G.append([a-LN*1.4+LE*.15]+[a+(z-a)*k+LN*(b*(1-.45*k)-.75*math.sin(math.pi*k)*.6) for k in(0,.33,.67,1)]+[z+(z-a)*.25+LN*.1])
    I.append(slab(G,-LN*3.5,CH))
    I.append(paint(pipe([lay(TIP0+(TIP1-TIP0)*t+np.array([.45*math.sin(math.pi*t),0]),-4.25)[0]+LN*.1 for t in np.linspace(-.03,1.03,15)],.17,10,1,raw=True),CH))
    return I
# places in lens axes (outboard, up), read from the photo
CUPS=[((4.9,1.5),0,-4.0),((-6.6,2.7),0,-4.0)]
LEDS=[np.array(q) for q in((4.51,4.60),(2.42,4.66),(.46,4.86))]
LINES=[np.array(q) for q in(((17.12,5.0),(16.45,4.45)),((15.54,5.5),(14.57,4.15)),((13.76,5.76),(12.43,3.8)),((11.92,5.92),(10.38,3.57)),((10.04,5.91),(8.36,3.38)),((8.08,5.94),(6.4,3.44)),((6.21,5.89),(4.67,3.5)),((4.09,5.87),(2.62,3.66)),((1.89,5.76),(.59,3.91)),((-.2,5.79),(-1.33,4.22)),((-2.41,5.75),(-3.3,4.59)))]
TIP0,TIP1=np.array([-16.99,.64]),np.array([-16.87,4.35]);TIPE0,TIPE1=np.array([-19.87,.06]),np.array([-18.6,3.2])
TT=(0,.16,.4,.64,.86,1)
def space(grow,i):
    """room behind the lens: the housing's own room, `grow` from its outside, i = inset where it starts; in front of the black shelf up to inset 1.2"""
    return union([loft([ring(i,4,k) for k in(.3,.7)]+[ring(i,4),ring(i,-1.4)]+[sec(t,grow) for t in TT[1:]]+[sec(1,grow)*.5+sec(1,grow).mean(0)*.5]),loft([ring(1.2,-1.32,k) for k in(.3,.7,1)]+[ring(1.2,3,k) for k in(1,.7,.3)])])
def refit(h):
    """old insert out, new one in. The outside, the lens and its edge are not touched"""
    h=h.simplify(.024)
    under=loft([ring(1.2,-30,k) for k in(.3,.7,1)]+[ring(1.2,-.62,k) for k in(1,.7,.3)]);old=under^space(-.4,1.75);wall=under^space(-.2,1.62)
    cav=loft([ring(1.0,WB,k)[::2] for k in(.5,1)]+[ring(1.0,3,k)[::2] for k in(1,.5)]);cav=union([cav]+[turn(o,d,[(0,-l),(r,-l),(r+.1,3),(0,3)],BK,48)^loft([ring(1.2,-30,k) for k in(.3,.7,1)]+[ring(1.2,0,k) for k in(1,.7,.3)]) for o,d,r,l in((L1,D1,4.75,2.7),(L2,D2,4.7,2.7),(L3,D3,3.9,2.7))])
    I=insert();PIECES[:]=[(COL.get(q.to_mesh64().run_original_id[0]),q.num_tri(),(q^wall).simplify(TOL).num_tri(),np.round(q.bounding_box()[:3],1)) for q in I];PIECES.append(('wall',(wall-cav).simplify(TOL).num_tri(),h.num_tri(),cut(h,[old]).num_tri()));fill=union([paint(wall-cav,BK)]+[(q^wall).simplify(TOL) for q in I])
    fill=fill.simplify(TOL);g=union([cut(h,[paint(old,BK)]),fill]);v0=np.array([xz(-7.3,1.0)[0]-.6,0,xz(-7.3,1.0)[1]]);yb=-(BACK-.5227*v0[0])/.8525
    g=cut(g,[paint(union([rod((v0[0],-40.3,v0[2]),(v0[0],yb+1,v0[2]),.15,8),rod(lay(VENT,-6.5)[0],(v0[0],-40.2,v0[2]),.14,8)]),BK)]).simplify(.01)        # breather: starts in the black wall beside the turn lamp
    return union([q for q in g.decompose() if q.volume()>.3]),g
PIECES=[];VENT=(-5.6,.3);TOL=.015
if __name__=='__main__':
    H=[housing(socket('headlamps.front_harness_left_fittings',2.7,2.6,9)+socket('headlamps.headlamp_relay_harness_fittings.2',2.7,2.4,8.5)+d2s()),
       housing(socket('headlamps.front_harness_right_fittings',3.0,2.6,9,flip=True)+socket('headlamps.headlamp_relay_harness_fittings.1',2.7,2.4,8.5,flip=True)+d2s())]
    R=[refit(h) for h in H];print('pieces',[[round(q.volume(),3) for q in g.decompose()] for _,g in R])
    ob=add('aftermarket_headlamps',[R[0][0],R[1][0].mirror((1,0,0))],'plastic',tol=.001)
    # flat facets keep their hard edges, also where they meet at a small angle
    import bmesh;me=ob.data;bm=bmesh.new();bm.from_mesh(me);kd=cKDTree(np.array(FACET));ch=[i for i,m_ in enumerate(me.materials) if m_.name==CH][0];n_=0
    for e in bm.edges:
        if len(e.link_faces)==2 and e.smooth and all(f.material_index==ch for f in e.link_faces) and e.calc_face_angle(0)>.09:
            p=[(abs(v.co.x),v.co.y,v.co.z) for v in e.verts];m_=[(a+b)/2 for a,b in zip(*p)]
            if max(kd.query(p+[m_])[0])<.05:e.smooth=False;n_+=1
    bm.to_mesh(me);bm.free();print('hard facet edges',n_)
    # the upper part is up to .6 lower, like the factory lamp's, so that the closed hood clears it
    sm_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=.6*sm_(35,38,abs(v[:,0]))*sm_(31,34,-v[:,1])*sm_(-17.5,-14.3,v[:,2]);me.vertices.foreach_set('co',v.ravel());me.update()
    if 'pieces' in sys.argv:[print(*q) for q in PIECES]
    finish()
