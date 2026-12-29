"""Front (23 mm) and rear (14 mm) stabilizer bars with bushings, brackets, bolts, links and link nuts.  Driver's side; the bars themselves run across the whole car."""
from ch import *
from csg import union,cut,rod,X,hull,ball,rev,prism,place,basis,loft,thread,paint,make
import numpy as np,json,manifold3d as m
mat('bars_zinc',(168,170,168),.42,.8,'cast',.10,uvs=.4);mat('bars_stud',(150,150,146),.36,.9)
A=lambda *q:np.array(q,float)
LUG={'front':.45,'rear':.4}                                              # plate thickness of the lugs on the lower arms (built by farm / rarm, middle at hp lug)
def unit(v):v=np.array(v,float);return v/np.linalg.norm(v)
def fillet(P,R,step=12):
    """polyline with circular bends; P[i] corner points, R[i] bend radius of corner i"""
    P=[np.array(p,float) for p in P];o=[P[0]]
    for i in range(1,len(P)-1):
        a,b=unit(P[i-1]-P[i]),unit(P[i+1]-P[i]);th=math.acos(np.clip(a@b,-1,1));L=R[i]/math.tan(th/2);h=unit(a+b);c=P[i]+h*R[i]/math.sin(th/2);s=P[i]+a*L-c;e=P[i]+b*L-c;w=math.pi-th
        assert L<np.linalg.norm(P[i-1]-P[i]) and L<np.linalg.norm(P[i+1]-P[i]),(i,L)
        n=max(2,math.ceil(math.degrees(w)/step))
        for k in range(n+1):t=k/n;o.append(c+(s*math.sin((1-t)*w)+e*math.sin(t*w))/math.sin(w))
    return o+[P[-1]]
def bar(name,B,P,R,eye_r,eye_t,trans,mt,collar,n=26):
    """P: corner points from the middle of the car to the eye. The last leg lies in the plane x = eye x, so the eye faces along x"""
    r=B['d']/2;E=A(*B['eye']);T=unit(E-A(*P[-1]));c=fillet([*P,E],R);last=c[-2];k=math.ceil((c[1]-c[0])[0]/2.85);c=[c[0]+(c[1]-c[0])*i/k for i in range(k)]+c[1:];L=np.linalg.norm(E-last);assert trans+eye_r*.75<L,(trans,L)
    s=lambda u:u*u*(3-2*u);sec=[(q,r,r,2.) for q in c[:-1]]
    for t in np.linspace(0,1,7)[1:]:u=s(t);sec.append((E-T*(trans*(1-t)+eye_r*.75),r+(eye_t/2*1.12-r)*u,r+(eye_r-r)*u,2+1.2*u))
    sec=[q for q in sec if True]
    w0=eye_r
    for t in np.linspace(0,1,9)[1:]:
        d=-eye_r*.75+t*(eye_r*1.75-.02);w=w0 if d<0 else math.sqrt(max(eye_r**2-d*d,.02));sec.append((E+T*d,eye_t/2*1.12,w,3.2))
    c=np.array([q[0] for q in sec]);G=np.gradient(c,axis=0);G=np.array([unit(g) for g in G]);G[0]=(1,0,0);x=A(1,0,0);x=unit(x-T*(x@T));fr=[None]*len(c)
    for i in range(len(c)-1,-1,-1):x=unit(x-G[i]*(x@G[i]));fr[i]=x
    a=np.arange(n)*2*math.pi/n;rings=[]
    for (p,h,w,k),x,g in zip(sec,fr,G):
        y=np.cross(g,x);co,si=np.cos(a),np.sin(a);e=2/k
        rings.append(p+(h*np.sign(co)*np.abs(co)**e)[:,None]*x+(w*np.sign(si)*np.abs(si)**e)[:,None]*y)
    mi=[q*A(-1,1,1) for q in rings]
    g=loft(mi[:0:-1]+rings);cu=[];ad=[]
    for sx in(1,-1):
        ex=sx*E[0]
        for d in(1,-1):w=np.cross(T,(d,0,0));cu.append(prism([(-eye_r-.12,0),(9,0),(9,3),(-eye_r-1.55,3),(-eye_r-1.4,.88)],18,A(ex+d*eye_t/2,E[1],E[2])-w*9,w,T).simplify(1e-6))   # forged flat, running out in a slope
        cu.append(X(ex-2,ex+2,E[1],E[2],.54,28))
        if collar:
            x1,w,h=collar;q=A(sx*x1,*B['bush'][1:]);ad.append(rev([(r-.1,0),(r+h-.07,0),(r+h,.07),(r+h,w-.12),(r+h-.12,w),(r-.1,w)],q,(-sx,0,0),n))
    return make(name,cut(union([g,*ad]),cu),mt,COL_,MAT_),c
COL_=bpy.context.scene.collection;MAT_=bpy.data.materials
def mount(pre,B,off,nz,uz,Rg,w,wb,t,bu,sr,fl=.3,k=.42,wa=1.36):
    """bushing, bracket, bolts. off: bar middle to the mounting plane along nz; uz: direction of the two feet; Rg: groove radius; w, wb: widths of rubber and bracket"""
    c=A(*B['bush']);nz=A(*nz);uz=A(*uz);r=B['d']/2;ax=A(1,0,0);J=lambda pts,h,mid=0:prism(pts,h,c+ax*(mid-h/2),ax,uz)
    def D(R,n=28):return [(R,off)]+[(R*math.cos(q),R*math.sin(q)) for q in np.linspace(0,-math.pi,n)]+[(-R,off)]
    gr=J(D(Rg),w);fw=(w-wb)/2-.02;ends=[]
    for s in(1,-1):ends.append(prism(D(Rg+fl),fw,c+ax*(s*(w/2-fw/2)-fw/2),ax,uz,.09))
    ru=union([gr,*ends]);bore=rod(c-ax*3,c+ax*3,r,32)
    ch=[rev([(0,-.01),(r+.12,-.01),(r-.02,.13),(0,.13)],c+ax*s*w/2,-ax*s,32) for s in(1,-1)]
    slit=J([(0,-.03),(9,-.03),(9,.03),(0,.03)],w+1)       # the cut that lets the rubber open round the bar
    make(pre+'_bushing',cut(ru,[bore,slit,*ch]),'bushrub',COL_,MAT_)
    # pressed steel saddle: strip swept along its middle line
    R=Rg+t/2;f=bu+wb/2;zf=off-t/2;mid=[(f,zf)]+[(R+k-k*math.sin(q),zf-k+k*math.cos(q)) for q in np.linspace(0,math.pi/2,7)]
    mid+=[(R*math.cos(q),R*math.sin(q)) for q in np.linspace(0,-math.pi/2,17)];mid=np.array(mid+[(-a,b) for a,b in mid[-2::-1]]);T=np.gradient(mid,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,1],T[:,0]]*t/2
    g=J(list(mid+N)+list((mid-N)[::-1]),wb)
    def Pn(u,v,h):return c+uz*u+ax*v+nz*h
    plan=[prism([(-R-.3,-wb/2),(R+.3,-wb/2),(R+.3,wb/2),(-R-.3,wb/2)],12,Pn(0,0,-7),nz,uz)]
    for s in(1,-1):plan.append(hull(rod(Pn(s*bu,0,-7),Pn(s*bu,0,5),wb/2,32),prism([(-.2,-wb/2),(.2,-wb/2),(.2,wb/2),(-.2,wb/2)],12,Pn(s*R,0,-7),nz,uz)))
    g=g^union(plan);h=sr+.05
    holes=[rod(Pn(bu,0,-9),Pn(bu,0,9),h,24),hull(*[rod(Pn(-bu+d,0,-9),Pn(-bu+d,0,9),h,24) for d in(-.09,.09)])]   # one round hole, one slot
    make(pre+'_bracket',cut(g,holes),'bars_zinc',COL_,MAT_)
    bo=[]
    for s in(1,-1):
        p=Pn(s*bu,0,off-t);bo+=[csg.bolt(p,-nz,sr*1.62,washer=wa,mat='zinc'),thread(p-nz*.05,p+nz*(t+1.75),sr,.17,'zinc',8)]
        bo.append(rod(p+nz*(t+1.72),p+nz*(t+1.95),sr*.8,12,sr*.55))
    g=union(bo);make(pre+'_bracket_bolts',g,'zinc',COL_,MAT_)
    return dict(plane=c+nz*off,bolts=[Pn(s*bu,0,off) for s in(1,-1)],heads=[Pn(s*bu,0,off-t) for s in(1,-1)])
SR=.5                                                 # M10 link studs
def joint_end(p,d,S,reach):
    """ball joint: housing middle p, stud along d, shoulder face S from p, stud end at reach from p"""
    p=A(*p);d=A(*d);H=1.2;q=lambda s:p+d*s
    hs=rev([(0,-1.0),(.62,-1.0),(.70,-.93),(.86,-.93),(.98,-.90),(1.13,-.78),(H,-.62),(H,-.1),(H-.05,-.04),(H-.05,.12),(H,.17),(H,.30),(H-.06,.36),(0,.36)],p,d,28)
    e=S-.16                                            # shoulder of the stud
    bt=rev([(0,.2),(1.02,.2),(1.08,.33),(1.36,.36),(1.46,.45),(1.46,.54),(1.38,.63),(1.10,.78),(1.10,.84),(1.14,.90),(1.02,e-.13),(.86,e-.05),(.84,e+.03),(0,e+.03)],p,d,24) if S>1.2 else rev([(0,.2),(1.02,.2),(1.08,.33),(1.36,.36),(1.46,.45),(1.45,.55),(1.32,.66),(1.05,e-.12),(.86,e-.02),(.84,e+.03),(0,e+.03)],p,d,24)
    sh=rev([(0,e-.1),(.74,e-.1),(.78,e+.02),(.78,S-.03),(.75,S),(0,S)],p,d,24)
    st=union([rod(q(S-.1),q(S+.24),SR*.98,20),thread(q(S+.2),q(reach-.12),SR,.15,'bars_stud',10),rod(q(reach-.14),q(reach),SR*.84,16,SR*.7)])-rod(q(reach-.45),q(reach+.2),.27,6)
    return [paint(bt,'bushrub'),paint(sh,'bars_stud'),paint(st,'bars_stud')],hs
def link(pre,B,eye_t):
    lt=LUG[pre.split('_')[0]]
    U,Lw=A(*B['link_up']),A(*B['link_low']);d=unit(Lw-U);S1=U[0]-B['eye'][0]-eye_t/2;S2=B['lug'][0]-Lw[0]-lt/2;nh=1.0
    a,h1=joint_end(U,(-1,0,0),S1,S1+eye_t+nh+.42);b,h2=joint_end(Lw,(1,0,0),S2,S2+lt+nh+.42)
    r=.46
    Ln=np.linalg.norm(Lw-U);nk=[(1.0,.70),(1.25,.62),(1.6,.53),(2.0,.475),(2.4,r)]
    shank=rev([(0,.8),(.72,.8)]+[(q,h) for h,q in nk]+[(q,Ln-h) for h,q in nk[::-1]]+[(.72,Ln-.8),(0,Ln-.8)],U,d,20)
    make(pre+'_link',union([h1,h2,shank,*a,*b]).simplify(.003),'armblk',COL_,MAT_)
    N=[]
    for p,dr,s in((U,A(-1,0,0),S1+eye_t),(Lw,A(1,0,0),S2+lt)):
        o=p+dr*s;af=.808                               # 14 mm across flats
        g=union([rev([(0,0),(1.06,0),(1.1,.05),(1.1,.13),(.8,.27),(0,.27)],o,dr,32),rod(o+dr*.15,o+dr*nh,af,6)])^rev([(0,0),(1.2,0),(1.2,.3),(.82,.6),(.82,nh-.12),(.70,nh),(0,nh)],o,dr,32)
        N.append(cut(g,[rod(o-dr*.1,o+dr*(nh+.1),SR,20),rod(o+dr*(nh-.1),o+dr*(nh+.01),SR,20,SR+.1),rod(o-dr*.01,o+dr*.1,SR+.1,20,SR)]))
    make(pre+'_link_nuts',union(N),'zinc',COL_,MAT_);return S1,S2,nh
# ================= front
B=hp.F_BAR;b,E=A(*B['bush']),A(*B['eye']);FT=.6;WF=3.6
c1,c2,c3=b+A(5.2,0,0),A(b[0]+8.1,b[1]+6.5,0),A(E[0],E[1]-7.4,0)
def heights(P,z0,z1):
    s=np.r_[0,np.cumsum([np.linalg.norm((q-p)[:2]) for p,q in zip(P[:-1],P[1:])])]
    for p,t in zip(P,s/s[-1]):p[2]=z0+(z1-z0)*t
E1=E.copy();heights([c1,c2,c3,E1],b[2],E[2])
# the middle bows forward, round the crankshaft pulley and the lower radiator hose
_,FP=bar('front_stabilizer',B,[A(0,b[1]-4.6,b[2]),A(26,b[1]-4.6,b[2]),A(33.5,b[1],b[2]),c1,c2,c3],[0,4.5,4.5,3.8,5.5,4.4],1.6,FT,2.2,'barred',(b[0]-WF/2,.9,.24))
FM=mount('front_stabilizer',B,B['mount_z']-b[2],(0,0,1),(0,1,0),1.4,WF,1.7,.25,B['bolts_y']/2,.4,.3,.22,1.1)
FL=link('front_stabilizer',B,FT)
# ================= rear: the feet lie on a rearward facing plane of the subframe, bolts go forward
B=hp.R_BAR;b,E=A(*B['bush']),A(*B['eye']);RT=.5;WR=3.2;ROFF=1.4
c1,c2=b+A(13.3,0,0),A(E[0],E[1]+4.6,0);heights([c1,c2,E.copy()],b[2],E[2])
_,RP=bar('rear_stabilizer',B,[A(0,b[1],b[2]),c1,c2],[0,3.6,6.0],1.15,RT,2.4,'barred',None,20)
RM=mount('rear_stabilizer',B,ROFF,(0,-1,0),(0,0,1),1.35,WR,1.9,.25,2.75,.4,.26)
RL=link('rear_stabilizer',B,RT)
# ================= clearances of the bar middle lines (cm between surfaces)
def segd(p,a,b):a,b=A(*a),A(*b);t=np.clip((p-a)@(b-a)/max((b-a)@(b-a),1e-9),0,1);return np.linalg.norm(p-a-t*(b-a))
def fine(P):return np.vstack([np.linspace(a,b,12) for a,b in zip(P[:-1],P[1:])])
for n,P,r,L in(('front',FP,1.15,[('tie rod',hp.F_TIE_IN,hp.F_TIE['ball'],1.2),('rack boot end',hp.F_TIE_IN,hp.F_TIE_IN,2.9),('shock',hp.F_SHOCK['top'],hp.F_SHOCK['eye'],5.8),('low arm bush',A(*hp.F_LOW['front'])-A(0,3,0),A(*hp.F_LOW['front'])+A(0,3,0),2.5),('up arm bush',A(*hp.F_UP['front'])-A(0,3,0),A(*hp.F_UP['front'])+A(0,3,0),2.3),('low arm line',hp.F_LOW['front'],hp.F_LBJ['ball'],2.5),('up arm line',hp.F_UP['front'],hp.F_UBJ['ball'],2.5)]),
    ('rear',RP,.7,[('shock',hp.R_SHOCK['top'],hp.R_SHOCK['eye'],5.8),('low arm bush',A(*hp.R_LOW['rear'])-A(0,3,0),A(*hp.R_LOW['rear'])+A(0,3,0),2.5),('low arm line',hp.R_LOW['rear'],hp.R_LOW['out'],2.5),('up arm line',hp.R_UP['rear'],hp.R_UP['out'],2.5)])):
    for k,a,b2,q in L:print(n,'bar to',k,round(min(segd(p,a,b2) for p in fine(P))-r-q,2))
# ================= joints
J={}
def j(k,a,b,ty,at,d,s,src,by):J['bars.'+k]=dict(a=a,b=b,type=ty,at=[round(float(v),3) for v in at],dir=[float(v) for v in d],size=s,src=src,by=by)
for pre,B,Mt,S,holder,arm,nz,t,et,src in(('front',hp.F_BAR,FM,FL,'body','front_lower_arm',A(0,0,1),.25,FT,'manual 582564920'),('rear',hp.R_BAR,RM,RL,'rear_subframe','rear_lower_arm',A(0,-1,0),.25,RT,'estimate')):
    n=pre+'_stabilizer';U,Lw=A(*B['link_up']),A(*B['link_low']);x=A(1,0,0);s2='manual 582564920' if pre=='front' else 'manual 584153706'
    j(pre+'_bracket',holder,n+'_bracket','face',Mt['bolts'][0],-nz,2.1,src,[n+'_bracket_bolts'])
    j(pre+'_bracket_bolts',holder,n+'_bracket_bolts','thread',Mt['bolts'][0],-nz,.8,src,'itself')
    j(pre+'_bushing',n,n+'_bushing','clamp',B['bush'],x,B['d'],src,'itself')
    j(pre+'_bar',n+'_bracket',n,'clamp',B['bush'],x,B['d'],src,[n+'_bracket_bolts'])
    j(pre+'_link_arm',arm,n+'_link','bore',Lw+x*S[1],-x,1.0,s2,[n+'_link_nuts'])
    j(pre+'_link_bar',n,n+'_link','bore',U-x*S[0],x,1.0,s2,[n+'_link_nuts'])
    j(pre+'_link_nuts',n+'_link',n+'_link_nuts','thread',Lw+x*(S[1]+LUG[pre]),x,1.0,s2,'itself')
json.dump(J,open(os.path.abspath(os.path.join(os.path.dirname(__file__),'../../joints/bars.json')),'w'),indent=1)
print('front plane/bolts',FM,'\nrear',RM,FL,RL)
save('bars')
